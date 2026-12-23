'use strict';
// ============================================================
//  passo: the walk of a person, from the ground up and from what
//  the person is. Pure: numbers in, places and turns out — no
//  page, no chance, no memory made per frame.
//    Passo.jeito(causas)        the way of walking: each number with its cause
//    Passo.prepara(causas, v)   one whole stride solved for a speed (once; ~20 ms)
//    Passo.pose(W, s, out)      every part at s metres of the way walked
//  Metres, seconds, radians; +y up, walking toward +z, +x the
//  person's left. A bone's frame is the world's when the body
//  stands straight with the arms hanging: legs and arms go
//  down -y from their joint, the spine goes up +y.
//  Phase f: one stride (two steps), 0 = the left heel strikes.
//  How it is made:
//   1 the ground: where each heel strikes, how the foot rolls;
//   2 the hips, as smooth as they can be and as high as the leg
//     under them asks, the knee being the one a person has there;
//   3 the free leg, from the push-off's own angles and speeds;
//   4 the trunk, from what weighs on it: its lean is a balance
//     (a sack, a belly, a round back), not a number written;
//   5 the arms, two pendulums hung from the shoulders, swung;
//   6 whatever is soft (belly, girdle, hands, tunic) answers to
//     what moves it, late, each by its own spring.
// ============================================================
(function (raiz, faz) { if (typeof module === 'object' && module.exports) module.exports = faz(); else raiz.Passo = faz(); })(typeof self !== 'undefined' ? self : this, function () {
  const Passo = {}, TAU = Math.PI * 2, G = Math.PI / 180, GRAV = 9.81;
  const { sin, cos, tan, sqrt, abs, max, min, atan2, asin, acos, hypot, floor, exp } = Math;
  const cl = (x, a, b) => (x < a ? a : x > b ? b : x), lerp = (a, b, t) => a + (b - a) * t, sst = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

  // ------------------------------ the parts ------------------------------
  const PARTES = ['bacia', 'lombar', 'dorso', 'peito', 'pescoco1', 'pescoco2', 'cabeca', 'claviculaE', 'claviculaD', 'bracoE', 'bracoD', 'antebracoE', 'antebracoD', 'maoE', 'maoD', 'dedosE', 'dedosD',
    'coxaE', 'coxaD', 'canelaE', 'canelaD', 'peE', 'peD', 'pontaE', 'pontaD', 'barriga', 'carga'];
  const I = {}; PARTES.forEach((n, i) => { I[n] = i; }); const NP = PARTES.length;
  Passo.PARTES = PARTES; Passo.I = I; Passo.LINHA = 7; // (per part: x y z, and the turn as a quaternion x y z w)
  // the tunic's skirt: sectors round the body and rings down to the hem
  const SET = Passo.SETORES = 28, ANE = Passo.ANEIS = 7; const NS = NP * 7 + SET * ANE * 3;
  // (dedos.0, dedos.1: how far the fingers are closed, rad — the forefinger's hour and the little one's)
  // what is soft and changes its shape, in numbers: the sack flattened on the shoulder and its two ends hung lower (m), the palm pressed into it (m), the
  // cloth of the trunk wrung by the shoulders (rad), the cloth heaped over the belt (m), the belly's own fall and swing aside (m), the hem thrown open (rad), the sack's
  // knot swung (rad)
  const MOLES = Passo.MOLES = ['sacoAmassa', 'sacoFrente', 'sacoTras', 'aperta', 'torcao', 'bolsa', 'barrigaY', 'barrigaX', 'roda', 'dedosE0', 'dedosE1', 'dedosD0', 'dedosD1', 'sacoNo']; Passo.TAM = NS + MOLES.length;

  // ------------------------------ a noise with no memory ------------------------------
  // (the same step of the same person is always the same step: a hash of the seed, the channel and the place)
  function caos(a, b, c) { let h = Math.imul(a ^ 0x9e3779b9, 0x85ebca6b) ^ Math.imul(b + 0x7ed55d16, 0xc2b2ae35) ^ Math.imul(c + 0x165667b1, 0x27d4eb2f); h ^= h >>> 15; h = Math.imul(h, 0x2c1b3c6d); h ^= h >>> 12; h = Math.imul(h, 0x297a2d39); h ^= h >>> 15; return (h >>> 0) / 2147483648 - 1; }
  function ruido(s, ch, x) { const i = floor(x), t = x - i, w = t * t * t * (t * (6 * t - 15) + 10); return lerp(caos(s, ch, i), caos(s, ch, i + 1), w); }

  // ------------------------------ small mathematics ------------------------------
  // a curve through keys, monotone between them; s0, s1: its slopes at the ends
  function curva(P, s0, s1) {
    const n = P.length, h = [], d = [], m = []; for (let i = 0; i < n - 1; i++) { h.push(P[i + 1][0] - P[i][0]); d.push((P[i + 1][1] - P[i][1]) / h[i]); }
    m.push(s0 === undefined ? d[0] : s0); for (let i = 1; i < n - 1; i++) { const a = 2 * h[i] + h[i - 1], b = h[i] + 2 * h[i - 1]; m.push(d[i - 1] * d[i] <= 0 ? 0 : (a + b) / (a / d[i - 1] + b / d[i])); } m.push(s1 === undefined ? d[n - 2] : s1);
    return x => { let i = 0; while (i < n - 2 && x > P[i + 1][0]) i++; const t = cl((x - P[i][0]) / h[i], 0, 1), q = t * t, c = q * t; return (2 * c - 3 * q + 1) * P[i][1] + (c - 2 * q + t) * h[i] * m[i] + (3 * q - 2 * c) * P[i + 1][1] + (c - q) * h[i] * m[i + 1]; };
  }
  const N = 128; Passo.N = N; // (a stride's samples)
  const volta = fn => { const t = new Float64Array(N + 1); for (let i = 0; i <= N; i++) t[i] = fn(i / N); return t; };
  const le = (t, u) => { u -= floor(u); const x = u * N, i = min(N - 1, x | 0); return t[i] + (t[i + 1] - t[i]) * (x - i); };
  const media = t => { let m = 0; for (let i = 0; i < N; i++) m += t[i]; return m / N; };
  // a periodic curve seen through a machine: each harmonic k of the stride multiplied by the complex number H(k)
  const NH = 14;
  function passa(t, H) {
    const o = new Float64Array(N + 1); for (let k = 0; k <= NH; k++) { let a = 0, b = 0; for (let i = 0; i < N; i++) { a += t[i] * cos(TAU * k * i / N); b -= t[i] * sin(TAU * k * i / N); } a *= (k ? 2 : 1) / N; b *= (k ? 2 : 1) / N; const h = H(k), x = a * h[0] - b * h[1], y = a * h[1] + b * h[0]; for (let i = 0; i <= N; i++) o[i] += x * cos(TAU * k * i / N) - y * sin(TAU * k * i / N); } return o;
  }
  // a mass on a spring that follows its place (freq f0 in Hz, damping z), at fs strides a second: it arrives late, and passes
  const mola = (fs, f0, z) => k => { const r = k * fs / f0, a = 1 - r * r, b = 2 * z * r, d = a * a + b * b; return [a / d, -b / d]; };
  // how far the same mass is left behind by its anchor (its place less the anchor's)
  const fica = (fs, f0, z) => { const m = mola(fs, f0, z); return k => { const h = m(k); return [k ? h[0] - 1 : 0, h[1]]; }; };
  const acel = fs => k => [-((TAU * k * fs) ** 2), 0]; // (twice derived)

  // what rings when a heel strikes: lowest (-1) at the phase `quando` after each strike, then back past its rest and still again; e, d: how hard on each side
  function sino(fs, quando, f0, z, e, d) { const w0 = TAU * f0, w = w0 * sqrt(1 - z * z), tp = atan2(sqrt(1 - z * z), z) / w, pk = exp(-z * w0 * tp) * sin(w * tp), ini = quando - tp * fs;
    const t = volta(u => { let r = 0; for (let n = -2; n < 7; n++) { const x = (u + n / 2 - ini) / fs; if (x > 0) r -= (n & 1 ? d : e) * exp(-z * w0 * x) * sin(w * x) / pk; } return r; }); return passa(t, k => [k ? 1 : 0, 0]); }
  Passo.sino = sino;

  // quaternions, in place: O is a Float64Array, o an offset
  function euler(O, o, y, x, z) { const cy = cos(y / 2), sy = sin(y / 2), cx = cos(x / 2), sx = sin(x / 2), cz = cos(z / 2), sz = sin(z / 2); // Ry · Rx · Rz
    O[o] = cy * sx * cz + sy * cx * sz; O[o + 1] = sy * cx * cz - cy * sx * sz; O[o + 2] = cy * cx * sz - sy * sx * cz; O[o + 3] = cy * cx * cz + sy * sx * sz; }
  function mul(O, o, A, a, B, b) { const ax = A[a], ay = A[a + 1], az = A[a + 2], aw = A[a + 3], bx = B[b], by = B[b + 1], bz = B[b + 2], bw = B[b + 3]; O[o] = aw * bx + ax * bw + ay * bz - az * by; O[o + 1] = aw * by - ax * bz + ay * bw + az * bx; O[o + 2] = aw * bz + ax * by - ay * bx + az * bw; O[o + 3] = aw * bw - ax * bx - ay * by - az * bz; }
  // O[o..] = P[p..] + the turn Q[q..] of (x, y, z)
  function ponto(O, o, P, p, Q, q, x, y, z) { const a = Q[q], b = Q[q + 1], c = Q[q + 2], w = Q[q + 3], tx = 2 * (b * z - c * y), ty = 2 * (c * x - a * z), tz = 2 * (a * y - b * x); O[o] = P[p] + x + w * tx + b * tz - c * ty; O[o + 1] = P[p + 1] + y + w * ty + c * tx - a * tz; O[o + 2] = P[p + 2] + z + w * tz + a * ty - b * tx; }
  function eixos(O, o, xx, xy, xz, yx, yy, yz) { // from the x and y axes (unit, square to one another)
    const zx = xy * yz - xz * yy, zy = xz * yx - xx * yz, zz = xx * yy - xy * yx, t = xx + yy + zz; let s, a, b, c, w;
    if (t > 0) { s = sqrt(t + 1) * 2; w = s / 4; a = (yz - zy) / s; b = (zx - xz) / s; c = (xy - yx) / s; } else if (xx > yy && xx > zz) { s = sqrt(1 + xx - yy - zz) * 2; w = (yz - zy) / s; a = s / 4; b = (yx + xy) / s; c = (zx + xz) / s; } else if (yy > zz) { s = sqrt(1 + yy - xx - zz) * 2; w = (zx - xz) / s; a = (yx + xy) / s; b = s / 4; c = (zy + yz) / s; } else { s = sqrt(1 + zz - xx - yy) * 2; w = (xy - yx) / s; a = (zx + xz) / s; b = (zy + yz) / s; c = s / 4; }
    O[o] = a; O[o + 1] = b; O[o + 2] = c; O[o + 3] = w; }
  Passo.mat = { euler, mul, ponto };

  // ------------------------------ the bodies ------------------------------
  // A grown body of 1.75 m is the contract's (4.1); a person's is that, by their height, and by their own proportions where these are not a
  // grown one's: p.prop. hip: the joints' height standing; the foot: from under the ankle back to the heel, on to the ball, the toes' length
  function corpo(p) {
    const e = p.alt / 1.75, q = p.prop || {}, c = {};
    c.quadril = q.quadril || .93 * e; c.tornozelo = q.tornozelo || .07 * e; const perna = c.quadril - c.tornozelo; c.coxa = perna * .5; c.canela = perna * .5; c.quadrilX = q.quadrilX || .088 * e;
    const pe = q.pe || .256 * e; c.calcanhar = pe * .20; c.bola = pe * .50; c.ponta = pe * .23; c.pe = pe; c.rCalc = pe * .125; c.hBola = pe * .075;
    const tr = (q.tronco || .665 * e); c.lombarY = tr * .15; c.dorsoY = tr * .20; c.peitoY = tr * .21; c.pescoY = tr * .305; const cr = p.anos < 14 ? 1 : 0; c.pesco2Y = tr * (.068 - .022 * cr); c.cabecaY = tr * (.067 - .015 * cr); // (hip to the skull's joint)
    c.ombroX = q.ombroX || .177 * e; c.ombroY = q.ombroY || tr * .20; // (over the chest's joint)
    c.braco = q.braco || .325 * e; c.antebraco = q.antebraco || .255 * e; c.mao = q.mao || .185 * e; c.cabeca = q.cabeca || .236 * e; c.escala = c.quadril / .93; c.alt = p.alt;
    // the girths (radii): what is over a lean body goes to the belly, the hips, the thighs
    const g = p.anos < 14 ? 0 : cl((p.kg / (p.alt * p.alt) - 25) / 16, 0, 1.3), w = c.quadrilX / .088; c.gordo = g; c.flanco = (.142 + .062 * g) * w; c.rCoxa = (.076 + .034 * g) * w; c.rJoelho = (.051 + .012 * g) * w; c.ancaX = (.158 + .045 * g) * w; c.ancaZ = (.108 + .052 * g) * w; c.cintoX = (.134 + .072 * g) * w; c.cintoZ = (.098 + .045 * g) * w; c.cintoF = (.100 + .115 * g) * w; c.cintoFora = .008; c.barrigaZ = (.045 + .085 * g) * w; { const ve = cl((p.anos - 48) / 32, 0, 1.2); c.pescoY -= (.018 * g + .022 * ve) * e; c.ombroX *= 1 - .17 * ve; c.ombroY -= .026 * ve * e; } c.folga = .010; c.saia = c.lombarY * .85 + c.coxa * (p.anos < 14 ? 1.04 : .97); c.dedo = (29.5 - 8 * cl((p.anos - 48) / 32, 0, 1.2) - 3 * cr - 4 * g) * G; return c; // (dedo: how far the toes bend)
  }
  Passo.corpo = corpo;

  // ------------------------------ the way of walking, from its causes ------------------------------
  // p: { alt, kg, anos, forca 0..1 (1 a labourer's), carga: { kg, lado: 1 left | -1 right }, solto (how loose: temper), semente, prop }
  function jeito(p, v) {
    const c = corpo(p), J = { c, p }, k = sqrt(c.escala), n = v / k, velho = cl((p.anos - 48) / 32, 0, 1.2), cri = cl((14 - p.anos) / 8, 0, 1), imc = p.kg / (p.alt * p.alt), gordo = p.anos < 14 ? 0 : cl((imc - 25) / 16, 0, 1.3), peso = p.carga ? p.carga.kg / p.kg : 0, solto = p.solto === undefined ? .5 : p.solto;
    J.velho = velho; J.cri = cri; J.gordo = gordo; J.peso = peso; J.n = n; J.k = k; const vigor = J.vigor = cl((38 - p.anos) / 12, 0, 1) * (1 - cri) * cl(.55 + .75 * (p.forca || .5), 0, 1) * (1 - gordo); // (what strength is over: it goes into the push, the chest, the arms)
    // the cadence of a leg that long at that speed (a pendulum's: quicker for a short one); years, a load and a wide body shorten the step
    const cad = 117 * Math.pow(max(n, .3) / 1.4, .42) / k * (1 + .13 * velho + .14 * peso + .05 * gordo + .02 * cri); J.fs = cad / 120; J.T = v / J.fs; const q = J.q = cl(J.T / c.escala / 1.42, 0, 1.3);
    // both feet on the ground: more when slow, old, heavy or laden
    J.D = cl(.615 + .055 * (1.45 - n) + .024 * velho + .022 * gordo + .055 * peso, .58, .72);
    // the feet: how far apart their lines are (thick thighs push them apart, an old body wants a base), turned out, and the free leg swung round the other
    J.base = (.078 + .078 * velho + .115 * gordo + .150 * peso + .046 * cri) * lerp(1, c.escala, .5); J.abre = (6 + 10 * velho + 8 * gordo + 3 * peso + 1.5 * cri) * G; J.roda = .024 * gordo + .004 + .006 * cri; // (a child of seven still wants a base under it)
    J.p0 = -(3.5 + 15 * q) * G * (1 - .62 * velho) * (1 - .25 * peso) * (1 - .12 * gordo); // (the heel's strike: the foot's own pitch)
    J.sola = .013 - .004 * velho + .003 * cri; J.pula = .058 * q - .022 * velho - .008 * cri * q; // (what the toe clears passing the other leg, and how high it springs as it leaves)
    // the knee on the ground: at the strike, how much it gives under the weight, how straight it gets, as the foot leaves; and how it folds, free
    J.j0 = (5.6 + 7 * velho + 9 * peso + 2 * cri + 1.5 * gordo) * G; J.cede = (2.2 + 9 * q) * (1 - .35 * velho + .25 * peso + .15 * cri - .1 * gordo) * G; J.jm = (4.5 + 6.5 * velho + 7 * peso + 1.5 * cri) * G; J.j5 = J.jm + (6 + 2 * peso) * G; J.jt = (19 + 14.5 * q - 1 * velho + 5 * cri) * G; J.dobra = (50 + 11.5 * q + 3 * cri - 19 * velho - 2 * gordo - 5 * peso) * G;
    // the pelvis: turning with the step, dropping on the free side (weak hips drop it more; a wide base less), and how much more than the balance needs it sways
    J.gira = 5 * q * (1 - .25 * velho + .1 * gordo - .45 * peso + .1 * cri) * G; J.cai = (4.6 * cl(q, .55, 1.1)) * (1 + .1 * velho - .12 * gordo + .1 * peso + .1 * cri) * G; J.balanca = 1.75 - .72 * velho - .35 * gordo - 1.6 * peso; J.pende = .278; J.onda = (.9 + 1.2 * q) * (1 + .5 * peso + .15 * gordo) * G; J.basc = (7 - 9 * velho + 4 * gordo + 2 * peso) * G;
    // the trunk: how much it turns against the pelvis, rocks over the standing foot; the back's roundness; the head's place
    J.contra = (3.9 + 2.0 * vigor) * q * (1 - .35 * velho - .15 * gordo - 1.9 * peso + .25 * cri) * (.8 + .4 * solto) * G; J.tomba = (1.05 + 2.3 * velho + 3.1 * gordo - .3 * peso + .4 * cri) * G; J.peito = 5 * vigor * G; J.corcova = (30 * velho) * G; J.eixo = 1.2 * G + .6 * G * n * (1 - gordo); J.vontade = vigor; // (what it has over goes into going somewhere: the whole body a little before its feet, and more so as it pushes)
    // the arms: how far the upper arm goes behind and before the vertical, the elbow there; held off by the flanks; the left never as the right
    const am = cl(.25 + .75 * n / 1.4, .2, 1.35) * (1 - .55 * velho) * (1 + .04 * gordo) * (.72 + .56 * solto); J.atras = (19.5 * am + 1 * vigor + 15.5 * velho + 5 * cri) * G; J.frente = (11 * am - 5 * cri - 4 * gordo - 11 * velho) * G; // (a round back carries the shoulders forward: the arms hang behind them)
    J.cot0 = (11 - 3 * vigor + 16 * velho + 12 * cri * solto + 8 * gordo) * G; J.cot1 = (J.cot0 / G + 21 * am * (1 - .55 * cri)) * G;
    J.flanco = asin(cl((c.flanco + .040 * (1 + .22 * gordo) * c.quadrilX / .088 - c.ombroX) / (.78 * c.braco), 0, .6)); J.fora = max((8.5 + 14 * cri * solto + 5 * velho) * G, J.flanco); // (an arm hangs until a flank stops it)
    J.dentro = 6 * G; J.impar = .075 + .17 * velho; // (impar: how unlike the two arms are)
    J.canhoto = p.mao || (caos(p.semente, 91, 0) > .6 ? 1 : -1);
    if (peso) { J.atras *= 1.25; J.frente = J.frente * 1.2 + 3 * G; J.fora += 9 * G; } // (the free arm pays for the turn the shoulders do not make)
    // where it looks: how often (s), how fast the head goes, stays and comes back, how far aside and down (degrees). An old woman looks to the ground, a child to everything
    J.olho = cri ? { cada: 3.1, vai: .36, fica: 1.05, mais: .35, volta: .95, y: 25, dy: 5, x: 0, dx: 0 } : velho > .3 ? { cada: 3.5, vai: .42, fica: .42, mais: .2, volta: .68, y: 4, dy: 5, x: 15, dx: 2 } : { cada: 3.9 + .3 * peso, vai: .42, fica: .7, mais: .3, volta: .95, y: 18, dy: 4 - 3 * gordo - 6 * peso, x: 1.5, dx: 4 };
    J.vida = .024 * (1 + .5 * velho + .6 * cri); J.varia = .062 * (1 + .45 * velho + .1 * cri); J.manca = cl(velho * 1.35, 0, 1); J.torto = .024 + .062 * velho; // (varia: how unlike the last a step is; manca: the right leg, the worse one, is trusted less)
    J.baque = min(1, gordo); J.nivel = .010 * c.escala * (1 - .45 * velho - .3 * cri); J.conta = cri ? 0 : 1; // (baque: how much of the fall of the hips is a weight landing, not a wave; nivel: how unlike each other their heights are, step by step; conta: now and then a step falls short)
    J.quica = (.014 * cri + .006 * vigor) * c.escala; J.salta = cri * (.35 + solto); J.solto = solto; return J;
  }
  Passo.jeito = jeito;

  // ------------------------------ the foot on the ground ------------------------------
  // A foot pitched by p (plus: the toes down) about where it touches: rolling on the round of the heel, or on the ball with the toes flat,
  // and at the last on the toes' tip. PE: the ankle's z and y (from under the ankle of the flat foot), how far the toes bend, the toes' own pitch
  const PE = new Float64Array(4);
  function rola(c, p) {
    if (p <= 0) { const R = c.rCalc, a = c.tornozelo - R, b = c.calcanhar - R, s = sin(p), k = cos(p); PE[0] = -b + R * p + a * s + b * k; PE[1] = R + a * k - b * s; PE[2] = 0; PE[3] = p - 5.6 * G * min(1, -p / .12); return; } // (R: the heel is a ball that rolls)
    const DOBRA = c.dedo, x = p / DOBRA, d = DOBRA * (x < .5 ? x : x > 1.5 ? 1 : x - (x - .5) * (x - .5) / 2), t = max(0, p - min(d, p)), a = c.tornozelo - c.hBola, s = sin(p), k = cos(p); // (d: the toes bend with the foot, and stop where this person's stop: c.dedo)
    let by = c.hBola, bz = c.bola; if (t > 0) { by += c.ponta * sin(t); bz += c.ponta * (1 - cos(t)) + c.hBola * t; } PE[0] = bz + a * s - c.bola * k; PE[1] = by + a * k + c.bola * s; PE[2] = p - t; PE[3] = t;
  }
  Passo.rola = (c, p, out) => { rola(c, p); out.set(PE); return out; };

  // ------------------------------ one stride, solved ------------------------------
  // small least squares: rows gathered in A (n × n+1), solved into X
  function resolve(A, n, X) { const M = n + 1; for (let i = 0; i < n; i++) { let p = i; for (let j = i + 1; j < n; j++) if (abs(A[j * M + i]) > abs(A[p * M + i])) p = j; if (p !== i) for (let k = i; k < M; k++) { const t = A[i * M + k]; A[i * M + k] = A[p * M + k]; A[p * M + k] = t; } for (let j = 0; j < n; j++) if (j !== i) { const m = A[j * M + i] / A[i * M + i]; if (m) for (let k = i; k < M; k++) A[j * M + k] -= m * A[i * M + k]; } } for (let i = 0; i < n; i++) X[i] = A[i * M + n] / A[i * M + i]; }

  function prepara(p, v) {
    const J = jeito(p, v), c = J.c, W = { J, c, p, v, T: J.T, fs: J.fs, D: J.D }, { T, fs, D } = J, t = W.t = {}, w0 = GRAV / c.quadril;
    // 1 — the hips' smooth ways (left at +x). Aside: the weight falls from foot to foot, a pendulum upside down over the feet's push (its answer
    // to that push, harmonic by harmonic), and the hips go further than the weight does
    const push = volta(u => { const h = f => sst(-.02, D - .5 + .02, f) * (1 - sst(.48, D + .02, f)); return (h(u) + h(u - 1)) - (h(u + .5) + h(u - .5)); });
    t.x = passa(push, k => { const w = (TAU * k * fs) ** 2; return [k ? w0 / (w0 + w) * J.base / 2 * J.balanca + .1 * J.base / (1 + k * k) : 0, 0]; });
    { const o = t.x.slice(), q = t.x.indexOf(max(...t.x)) / N; t.x = volta(u => le(o, u + (q - J.pende) + .010 * (sin(2 * TAU * (u - .02)) - sin(2 * TAU * (J.pende - .02))))); } // (the weight is taken quickly and given up slowly: furthest before the middle of the step, on its way back well before the other foot is down)
    const meia = (P, s) => { const f = curva(P, s, -s); return volta(u => { u -= floor(u); return u < .5 ? f(u) : -f(u - .5); }); }; // (what one side does, the other does half a stride later the other way)
    const macio = passa; // (the corners off)
    t.gira = macio(meia([[0, -.97], [.13, -.62], [.27, .05], [.4, .74], [.5, .97]], 1.2), k => { const m = mola(fs, 9, .7)(k); return m; }); for (let i = 0; i <= N; i++) t.gira[i] *= J.gira;
    t.cai = macio(meia([[0, .22], [.06, .72], [.13, 1], [.24, .66], [.36, .14], [.5, -.22]], 9), mola(fs, 10, .8)); for (let i = 0; i <= N; i++) t.cai[i] *= J.cai;
    const surge = .065 * v / (4 * Math.PI * fs); t.z = volta(u => -surge * sin(2 * TAU * (u - .3)) - .15 * surge * sin(4 * TAU * (u - .26))); // (it slows going up over the leg and gains coming down)
    // a hip joint from the middle of the pelvis: [x, y, z] for the left one (the right one is it, half a stride later, mirrored)
    const hip = (u, o) => { const y = le(t.gira, u), r = le(t.cai, u), X = c.quadrilX; o[0] = X * cos(y) * cos(r) + le(t.x, u); o[1] = X * sin(r); o[2] = -X * sin(y) * cos(r) + le(t.z, u); return o; }, HH = [0, 0, 0];

    // 2 — the ground: the foot's pitch and the knee's bend round the stance
    const A = c.coxa, B = c.canela, LL = A * A + B * B, AB = 2 * A * B, r2 = g => LL + AB * cos(g), RM = r2(1.6 * G), off = 36.5 + 27 * J.q - 19 * J.velho - 7 * J.cri;
    const tCalc = .30 + .09 * (1 - J.q * .55) - .03 * J.cri; // (when the heel leaves: a child is up on its toes early)
    const pit = curva([[0, J.p0], [.045, J.p0 * (.42 - .14 * J.baque)], [.09 - .02 * J.baque, 0], [tCalc, 0], [.5, (2 + 13 * J.q) * G], [D, off * G]], -12 * J.p0, 1.4), joe = curva([[0, J.j0], [.135, J.j0 + J.cede], [.22, lerp(J.jm, J.j0 + J.cede, .5)], [.3, J.jm + 1.5 * G], [.39, J.jm], [.5, J.j5], [D, J.jt]], J.cede * 11);
    const sobre = (u, zf, p, g2) => { rola(c, p); hip(u, HH); const dz = zf - T * u + PE[0] - HH[2], dx = J.base / 2 - HH[0], q = g2 - dz * dz - dx * dx; return q > 0 ? PE[1] + sqrt(q) - HH[1] : 0; };
    let lo = 0, hi = .75 * c.escala; for (let i = 0; i < 22; i++) { const m = (lo + hi) / 2; if (sobre(0, m, J.p0, r2(J.j0)) > sobre(.5, m, pit(.5), r2(J.j5))) lo = m; else hi = m; } let zf = (lo + hi) / 2; // (where the heel strikes: at first, where both legs ask the same height)
    // the hips' height: a wave of the step, a few harmonics, near what the knee asks and never above the leg's reach
    const nh = 4, nc = 2 * nh + 1, X = new Float64Array(nc), row = new Float64Array(nc), linha = u => { row[0] = 1; for (let j = 1; j <= nh; j++) { row[2 * j - 1] = cos(2 * j * TAU * u); row[2 * j] = sin(2 * j * TAU * u); } return row; }, onda = u => { linha(u); let y = 0; for (let j = 0; j < nc; j++) y += X[j] * row[j]; return y; };
    // (a heavy body does not ride a wave: it stays up as long as the leg behind reaches, drops onto the one in front — half of the fall in its last twentieth —, sinks on
    // while that knee gives, stays down a moment, and is slow to rise)
    const QUEDA = curva([[.29, 0], [.36, -.07], [.42, -.25], [.46, -.45], [.48, -.60], [.50, -.79], [.52, -.95], [.54, -1], [.57, -.965], [.60, -.83], [.64, -.59], [.70, -.27], [.75, -.07], [.79, 0]], 0, 0); let hB = 0, hT = 0;
    const cai1 = u => QUEDA(u - floor((u - .29) * 2) / 2), alt = u => { const y = onda(u); return J.baque > 0 ? lerp(y, hT + hB * cai1(u), J.baque) : y; };
    // (then it is moved until the knee in front, under the hips as they really pass, is the one it should be; the leg behind answers with its heel)
    for (let volt = 0; volt < 7; volt++) {
      const S = []; for (let i = 0; i <= N * .56; i++) { const u = i / N, y = sobre(u, zf, pit(u), r2(joe(u))), teto = sobre(u, zf, u > tCalc - .03 ? pit(u) + 0.03 + (.055 * J.cri + .030 * J.vigor) * sst(tCalc - .03, .40, u) : pit(u), RM); if (y > 0) S.push([u, y + J.quica * Math.exp(-(((u - .385) / .075) ** 2)), (u > .5 ? .15 : u < .1 ? 3 : 1) / (.02 + .2 * sin(joe(u))) ** 2, teto, 0]); }
      for (let it = 0; it < 12; it++) { const Q = new Float64Array(nc * (nc + 1)), soma = (y, w) => { for (let i = 0; i < nc; i++) { const q = w * row[i]; for (let j = 0; j < nc; j++) Q[i * (nc + 1) + j] += q * row[j]; Q[i * (nc + 1) + nc] += q * y; } }; for (const o of S) { linha(o[0]); soma(o[1], o[2]); if (o[4]) soma(o[3] - .0006, o[4]); } for (let j = 1; j <= nh; j++) for (let k = 0; k < 2; k++) { const i = 2 * j - 1 + k; Q[i * (nc + 1) + i] += S.length * .25 * j ** 4; } resolve(Q, nc, X); let any = 0; for (const o of S) if (alt(o[0]) > o[3]) { o[4] = (o[4] || o[2] * 3) * 2; any = 1; } if (!any) break; }
      if (J.baque > 0) { let m = 0, n = 0; hB = .46 * T * T / (32 * (A + B)); for (const o of S) if (o[0] > .22 && o[0] < .40) { m += min(o[1], o[3]) - hB * cai1(o[0]); n++; } hT = m / n; }
      rola(c, J.p0); hip(0, HH); const dy = alt(0) + HH[1] - PE[1], dx = J.base / 2 - HH[0], q = r2(J.j0) - dy * dy - dx * dx; zf += .7 * (sqrt(max(.0004, q)) + HH[2] - PE[0] - zf);
    } W.zf = zf;
    t.y = volta(alt);
    // the stance as the leg over it has it: the heel comes down as the knee gives; it rises just as far as the knee stays its own; the last of the push is the stride's
    const pt = new Float64Array(N + 1), kt = new Float64Array(N + 1), th = new Float64Array(N + 1), nd = W.nd = Math.ceil(N * D) - 1, SG = [0, 0];
    const ossos = (dz, dn) => { const r = min(hypot(dz, dn), sqrt(r2(.4 * G))), g = acos(cl((r * r - LL) / AB, -1, 1)); SG[0] = atan2(-dz, dn) - asin(cl(B * sin(g) / r, -1, 1)); SG[1] = g; };
    const pisa = (u, p) => { rola(c, p); hip(u, HH); const dx = J.base / 2 - HH[0], dy = le(t.y, u) + HH[1] - PE[1]; ossos(zf - T * u + PE[0] - HH[2], hypot(dy, dx)); return SG; };
    const acha = (u, p, g) => { let a = 0, b = 1.3; const alvo = pg => pisa(u, pg)[1] > g; if (!(pisa(u, 0)[1] < g)) return 0; for (let i = 0; i < 16; i++) { const m = (a + b) / 2; if (alvo(m)) b = m; else a = m; } return (a + b) / 2; };
    for (let i = 0; i <= nd; i++) { const u = i / N, a = pit(u); pt[i] = u < tCalc - .1 ? a : acha(u, a, joe(u)); }
    for (let r = 0; r < 3; r++) for (let i = floor(N * (tCalc - .06)); i < nd - 1; i++) pt[i] = max(0, (pt[i - 1] + 2 * pt[i] + pt[i + 1]) / 4); // (no corner in it)
    for (let i = 0; i <= nd; i++) { pisa(i / N, pt[i]); th[i] = SG[0]; kt[i] = SG[1]; }
    const pD = acha(D, 0, J.jt), vp = (pD - pt[nd - 1]) / (D - (nd - 1) / N); pisa(D, pD); const th1 = SG[0], k1 = SG[1], de = D - (nd - 1) / N, vt = (th1 - th[nd - 1]) / de, vk = (k1 - kt[nd - 1]) / de;
    // 3 — the free leg: the thigh thrown forward and held, the knee folded by the throw and let straight late, the toes lifted, the heel put down
    const em = x => D + x * (1 - D), frente = th[0] - (1.5 + 2.5 * J.q) * G * (1 - .5 * J.velho);
    const thS = curva([[D, th1], [em(.22), lerp(th1, frente, .54)], [em(.45), lerp(th1, frente, .90)], [em(.70), frente], [em(.88), lerp(frente, th[0], .45)], [1, th[0]]], vt, (th[1] - th[0]) * N * .5);
    const knS = curva([[D, k1], [em(.27), max(J.dobra, k1 + .12)], [em(.47), J.dobra * .86], [em(.63), J.dobra * .52], [em(.77), J.dobra * .16 + J.j0 * .3], [em(.89), max(J.j0 + .6 * G, 4 * G)], [1, kt[0]]], vk, (kt[1] - kt[0]) * N * .55);
    const peS = curva([[D, pD], [em(.035), pD + .012], [em(.13), pD * (.73 + .10 * J.cri)], [em(.27), pD * (.47 + .17 * J.cri)], [em(.43), pD * (.24 + .10 * J.cri) - .02 * J.velho], [em(.58), 0], [em(.74), J.p0 * .62], [em(.88), J.p0 * 1.02], [1, J.p0]], vp, 0); // (the foot's own pitch: steepest as the big toe lets go; from there the shin draws the toes up at once, and it is flat as it passes the standing leg)
    const ergue = W.ergue = x => 14 * G * sst(.16, .42, x) * (1 - .6 * sst(.8, 1, x)), solta = W.larga = x => exp(-Math.pow(x / .13, 1.7)); // (the toes let go of their bend, and are lifted, passing)
    // (the lowest point of the free foot — the toe, then the heel —: it springs clear, passes low once, beside the standing leg, and the heel comes down)
    rola(c, pD); const tD = PE[3], n1 = 64, az = new Float64Array(n1 + 1), ay = new Float64Array(n1 + 1), ap = new Float64Array(n1 + 1), VAO = curva([[0, 0], [.07, J.pula * .56], [.16, J.pula], [.29, lerp(J.sola, J.pula, .50)], [.43, J.sola], [.60, J.sola + .009], [.80, J.sola + .008], [1, 0]], J.pula * 1.5, -.10);
    const macioMin = (a, b) => { const k = .006, h = max(k - abs(a - b), 0) / k; return min(a, b) - h * h * k * .25; }, livre = i => { const x = i / n1, s = sin(ap[i]), k = cos(ap[i]), y = ay[i] - c.tornozelo * k, tp = ap[i] - (pD - tD) * solta(x) - ergue(x), b = y - c.bola * s + c.hBola * k; return macioMin(macioMin(y - c.bola * s, b - c.hBola * cos(tp) - c.ponta * sin(tp)), ay[i] - (c.rCalc + (c.tornozelo - c.rCalc) * k - (c.calcanhar - c.rCalc) * s)); };
    rola(c, pD); const z0 = zf + PE[0], y0 = PE[1]; rola(c, J.p0); const z1 = zf + T + PE[0], y1 = PE[1];
    for (let i = 0; i <= n1; i++) { const x = i / n1, u = em(x), a = thS(u), g = knS(u); hip(u, HH); ap[i] = peS(u); ay[i] = 0; ay[i] = VAO(x) - livre(i); const e = cl((le(t.y, u) + HH[1] - ay[i] - A * cos(a)) / B, cos(1.5), 1), dy = le(t.y, u) + HH[1] - ay[i], dx = J.base / 2 - HH[0], q = max(1e-5, r2(g) - dy * dy - dx * dx); az[i] = T * u + HH[2] + (x < .55 ? -A * sin(a) - B * sin(acos(e)) : sqrt(q)); }
    { const a = floor(n1 * .44), b = Math.ceil(n1 * .69), h = b - a, va = (az[a] - az[a - 2]) / 2 * h, vb = (az[b + 2] - az[b]) / 2 * h, za = az[a], zb = az[b]; for (let i = a + 1; i < b; i++) { const x = (i - a) / h, q = x * x, k = q * x; az[i] = (2 * k - 3 * q + 1) * za + (k - 2 * q + x) * va + (3 * q - 2 * k) * zb + (k - q) * vb; } } // (while the shin hangs plumb neither says it well: the ankle just goes on)
    // (the thigh and the height say where the shin is at first; near the end the ankle is where the knee, let straight in time, puts it)
    const e0z = az[0] - z0, e1z = az[n1] - z1, e0y = ay[0] - y0, e1y = ay[n1] - y1; for (let i = 0; i <= n1; i++) { const x = i / n1, a = 1 - sst(0, .5, x), b = sst(.5, 1, x); az[i] = (az[i] - e0z * a - e1z * b - z0) / (z1 - z0); ay[i] -= e0y * a + e1y * b; }
    { const m = (az[n1] - az[n1 - 2]) / 2 * n1 * .30; for (let i = floor(n1 * .72); i < n1; i++) { const x = i / n1; hip(em(x), HH); const dy = le(t.y, em(x)) + HH[1] - ay[i], dx = J.base / 2 - HH[0], teto = (T * em(x) + HH[2] + sqrt(max(1e-5, r2(min(J.j0, 3.6 * G)) - dy * dy - dx * dx)) - z0) / (z1 - z0), y = az[i] + m * (1 - x) * sst(.72, 1, x), k = .006; az[i] = y > teto - k ? min(y, max(az[i], teto - k + k * (1 - exp(-(y - teto + k) / k)))) : y; } } // (the heel is held back as it comes down: it lands almost still over the ground)
    W.solto = { az, ay, ap, n: n1, y0, y1 }; t.pe = pt; t.joelho = kt; W.pD = pD; W.vp = vp;

    // 4 — what sways over the hips. The chest turns against the pelvis, and later: a mass turned by the spine (a spring of 2.8 strides)
    const lado = p.carga ? p.carga.lado : 0, pe = min(1, J.peso / .4), eC = lado === 1 ? 1.35 : .8, dC = lado === -1 ? 1.35 : .8; if (lado) for (let i = 0; i <= N; i++) { const u = i / N - (lado === 1 ? 0 : .5), x = u - floor(u + .5); t.y[i] -= .0075 * pe * c.escala * exp(-(((x - .145) / .075) ** 2)); } // (the knee under the load gives more than the other)
    const f0 = 3.4 - .4 * J.velho; t.torce = passa(volta(u => { u -= floor(u); return J.contra * (cos(TAU * u) + .10 * cos(3 * TAU * u)); }), mola(fs, f0, .5)); // (left heel strikes: the right shoulder is in front — the chest turned to the left)
    // it rocks over the foot that stands, a little after the weight has come there, and starts back before the other foot is down
    t.tomba = passa(push, k => { const m = mola(fs, 2.4 + .9 * J.gordo, .6)(k), a = -J.tomba * (k === 1 ? .86 : .45 / k), w = 0, x = m[0] * a, y = m[1] * a; return k ? [x * cos(w) - y * sin(w), x * sin(w) + y * cos(w)] : [0, 0]; });
    { const o = t.tomba.slice(), q = o.indexOf(min(...o.subarray(0, N))) / N; t.tomba = volta(u => le(o, u + q - J.pende - .026)); } // (the trunk a little after the hips, the head after the trunk)
    if (J.manca) for (let i = 0; i <= N; i++) { const u = i / N - .5, b = m => { const x = u - floor(u - m + .5); return x - m; }, g = exp(-((b(.215) / .095) ** 2)); t.tomba[i] += 4.4 * G * J.manca * g; t.y[i] -= .009 * J.manca * c.escala * exp(-((b(.13) / .07) ** 2)); t.cai[i] -= 3.2 * G * J.manca * exp(-((b(.17) / .10) ** 2)); } // (over the worse leg the hip gives, and the trunk falls to that side to spare it)
    t.empurra = passa(volta(u => { const x = u - floor(2 * u) / 2; return exp(-(((x - .04) / .05) ** 2)) + exp(-(((x - .54) / .05) ** 2)); }), k => [k ? 1 : 0, 0]); // (both feet down, the one behind pushing)
    const azz = passa(t.z, acel(fs)); t.acena = passa(azz, k => { const m = mola(fs, 3.4, .45)(k), a = -.007 * (1 + .5 * J.gordo + .4 * J.cri); return [m[0] * a, m[1] * a]; });
    // the strike itself, going up the back joint by joint (read later and later: 5 % at the pelvis, 11 % at the chest)
    t.onda = sino(fs, .05, 2.3, .34, 1, 1);
    // the drop: the chest comes down after the hips, by the back's bend, and not quite so far; the shoulders after the chest; the belly after all
    const yy = passa(t.y, k => (k ? [1, 0] : [0, 0])), junto = .22 * (1 - J.velho); t.senta = passa(yy, k => { const h = fica(fs, 5.2 - .6 * J.velho, .5)(k); return [h[0] * .6 - (k ? junto : 0), h[1]]; });
    t.nuca = volta(u => 0); if (J.baque) for (let i = 0; i <= N; i++) { const u = i / N, a = le(yy, u - .032); t.senta[i] = lerp(t.senta[i], a * .9 - yy[i], J.baque); t.nuca[i] = J.baque * (le(yy, u - .075) - a) * .5; } t.nica = sino(fs, .15, 2.3, .4, 1, 1); // (a weight that lands comes down in order: hips, chest, belly, head)
    { const a = sino(fs, .115, 2.6, .45, 1, 1), b = passa(passa(yy, mola(fs, 5.2, .42)), fica(fs, 3.9 - .5 * J.solto, .38)); t.ombro = volta(u => le(b, u) * .6 + le(a, u) * .0035 * (1 + J.gordo) * c.escala); }
    t.barrY = sino(fs, .135, 2.7, .26, .0235, .0235); t.barrX = passa(t.x, fica(fs, 2.1, .32)); { let m = 0; for (let i = 0; i < N; i++) m = max(m, abs(t.barrX[i])); for (let i = 0; i <= N; i++) t.barrX[i] *= .019 / m; } t.barrZ = passa(sino(fs, .16, 2.7, .26, .010, .010), k => [1, 0]);
    if (lado) { // (the load: the shoulder under it gives, the sack goes on when the shoulder has stopped, its ends when the sack has; each comes back once)
      t.cOmbro = sino(fs, .075, 2.7, .5, .0135 * pe * eC, .0135 * pe * dC); t.saco = sino(fs, .10, 3.2, .36, .0135 * pe * eC, .0135 * pe * dC); t.pontas = sino(fs, .135, 4.4, .33, .022 * pe * eC, .022 * pe * dC); t.pontaT = sino(fs, .165, 4.2, .30, .028 * pe * eC, .028 * pe * dC); t.no = sino(fs, .205, 4.0, .26, 9 * G, 7 * G); t.balanco = passa(sino(fs, .20, 3.0, .36, 2.4 * G * eC, 2.4 * G * dC), k => [1, 0]); t.aperta = sino(fs, .085, 2.6, .55, 1, 1); t.pesa = volta(u => cos(TAU * (u - (lado === 1 ? .125 : .625)))); }
    // the cloth of the trunk: wrung after the shoulders, heaped over the belt as the body drops
    t.torcao = passa(volta(u => le(t.torce, u) - le(t.gira, u)), k => { const w = -TAU * k * .045; return [cos(w), sin(w)]; }); t.bolsa = sino(fs, .10, 2.4, .5, -1, -1);
    W.barr = min(1, J.gordo) + .08; W.equ = { pit: 0, rol: 0, dx: 0, dz: 0 };
    W.passo2 = 0; for (const k of ['x', 'y', 'z', 'gira', 'cai', 'torce', 'tomba']) W['m_' + k] = media(t[k]); W.yBaixo = 9; for (let i = 0; i < N; i++) W.yBaixo = min(W.yBaixo, t.y[i]);
    W.nu = 1; W.O = new Float64Array(Passo.TAM);
    // the balance: the weight of all the parts, with the sack and the belly, stays over the feet — the trunk leans until it does, and the hips
    // give the rest aside
    bracoParado(W); for (let r = 0; r < 7; r++) { const m = peso(W); W.equ.rol = cl(W.equ.rol + m[0] / m[3] * .75, -.3, .3); W.equ.dx = cl(W.equ.dx - m[0] * .25, -.03, .03); W.equ.pit = cl(W.equ.pit - (m[2] - (.008 + .010 * J.cri + .044 * J.velho + .082 * J.peso - .006 * J.gordo) * c.escala) / m[3] * .7, -.2, .35); }
    bracos(W); saia(W); W.nu = 0; saiaPulo(W); return W;
  }
  Passo.prepara = prepara;

  // ------------------------------ the weight ------------------------------
  // (each part's share of a lean body — anatomy's own, rounded —, where it is in the part; what is over a lean body's weight hangs from the
  // belly, the trunk and the thighs)
  const PESO = [['bacia', .125, .04, 0], ['lombar', .085, .05, .01], ['dorso', .08, .06, .01], ['peito', .165, .09, .005], ['cabeca', .078, .06, .015], ['bracoE', .028, -.14, 0], ['bracoD', .028, -.14, 0], ['antebracoE', .022, -.16, 0], ['antebracoD', .022, -.16, 0], ['coxaE', .125, -.18, 0], ['coxaD', .125, -.18, 0], ['canelaE', .045, -.18, 0], ['canelaD', .045, -.18, 0], ['peE', .0135, -.04, .04], ['peD', .0135, -.04, .04]];
  const PM = new Float64Array(3);
  function peso(W) {
    const { p, c, J, O } = W, magro = min(p.kg, 23.5 * p.alt * p.alt), gordura = p.kg - magro, e = c.escala; let x = 0, z = 0, M = 0, n = 16;
    const poe = (i, m, a, b, d) => { ponto(PM, 0, O, i * 7, O, i * 7 + 3, a, b, d); x += m * PM[0]; z += m * (PM[2] - s0); M += m; }; let s0 = 0;
    for (let q = 0; q < n; q++) { s0 = W.T * q / n; pose(W, s0, O, true); for (const [nome, f, y, zz] of PESO) poe(I[nome], magro * f, 0, y * e, zz * e); if (gordura > 0) { poe(I.barriga, gordura * .5, 0, 0, .02); poe(I.dorso, gordura * .2, 0, .06, 0); poe(I.coxaE, gordura * .15, 0, -.15, 0); poe(I.coxaD, gordura * .15, 0, -.15, 0); } if (p.carga) poe(I.carga, p.carga.kg, 0, 0, 0); }
    return [x / M, 0, z / M, .27 * e];
  }

  // ------------------------------ the arms: two pendulums, one hung from the other ------------------------------
  function bracoParado(W) { const J = W.J, a = (J.frente - J.atras) / 2, e = (J.cot0 + J.cot1) / 2, f = x => { const t = new Float64Array(N + 1); t.fill(x); return t; }; W.b = [0, 1].map(() => ({ a: f(a), f: f(a + e), m: f(a + e + .1), d: f(a + e + .3), q: f(0) })); }
  function bracos(W) {
    const { J, c, t, fs, O } = W, sol = [new Float64Array(3 * (N + 1)), new Float64Array(3 * (N + 1))];
    for (let i = 0; i <= N; i++) { pose(W, W.T * i / N, O, true); for (let l = 0; l < 2; l++) for (let k = 0; k < 3; k++) sol[l][k * (N + 1) + i] = O[(I.bracoE + l) * 7 + k] - (k === 2 ? W.T * i / N : 0); }
    const cortado = fs2 => k => { const w = -((TAU * k * fs2) ** 2) / (1 + (k / 7) ** 4); return [w, 0]; };
    const mb = .028, ma = .022, L = c.braco, lb = .44 * L, La = c.antebraco + c.mao * .5, la = La * .52, Ib = mb * (.30 * L) ** 2, Ia = ma * (.32 * La) ** 2, M11 = Ib + mb * lb * lb + ma * L * L, M22 = Ia + ma * la * la, gb = mb * lb + ma * L;
    for (let l = 0; l < 2; l++) {
      const lado = l ? -1 : 1, dir = lado === J.canhoto ? 1 : -1; if (W.p.carga && W.p.carga.lado === lado) continue; // (that arm holds the sack)
      const ax = passa(sol[l].subarray(2 * (N + 1)), cortado(fs)), ay = passa(sol[l].subarray(N + 1, 2 * (N + 1)), cortado(fs));
      // (the years let one arm still go behind the back, and hold the other before the thigh)
      const preso = J.velho * max(0, -dir), solto = J.velho * max(0, dir), va = (J.atras + J.frente) * .22 * preso, tras = -J.atras * (1 + J.impar * dir) + va - 5 * G * solto, fr = J.frente * (1 + J.impar * dir) - va - 3 * G * solto, e0 = J.cot0 * (1 - .07 * dir) - 3.5 * J.velho * dir * G - 3 * G * solto, e1 = J.cot1 * (1 - .03 * dir) - 3.5 * J.velho * dir * G - va, quando = (l ? .5 : 0) + .062 + .024 * J.cri + .012 * J.gordo + .008 * dir; // (when it is furthest behind: a little after its own side's heel strikes)
      const wb = TAU * (1.5 + .3 * J.velho), wa = TAU * (2.1 + .4 * J.velho), Kb = M11 * wb * wb, Cb = 2 * .28 * M11 * wb, Ka = M22 * wa * wa, Ca = 2 * .3 * M22 * wa;
      let m = (tras + fr) / 2, a = (fr - tras) / 2, em = (e0 + e1) / 2, ea = (e1 - e0) / 2, fase = quando - .1; const amp = a, eam = ea, A = new Float64Array(N + 1), B = new Float64Array(N + 1), sub = 10, dt = 1 / (fs * N * sub);
      let q1 = m, q2 = m + em, v1 = 0, v2 = 0; for (let it = 0; it < 14; it++) { // (each trial goes on from the last, so that the end of the stride meets its beginning)
        const nv = it < 13 ? 3 : 14; for (let i = 0; i < N * nv; i++) { const j = i % N; if (i >= N * (nv - 1)) { A[j] = q1; B[j] = q2; }
          for (let r = 0; r < sub; r++) { const u = (j + r / sub) / N, x = u * N, zz = ax[j] + (ax[j + 1] - ax[j]) * (r / sub), y = GRAV + ay[j] + (ay[j + 1] - ay[j]) * (r / sub), w = cos(TAU * (u - fase)), alvo = m - a * w, e = q2 - q1, ealvo = em - ea * cos(TAU * (u - fase - .115 - .05 * J.cri));
            const t2 = Ka * (ealvo - e) - Ca * (v2 - v1) + (e < .09 ? Ka * 9 * (.09 - e) - Ca * 2 * (v2 - v1) : 0), t1 = Kb * (alvo - q1) - Cb * v1, M12 = ma * L * la * cos(q1 - q2), s = ma * L * la * sin(q1 - q2);
            const F1 = t1 - t2 - s * v2 * v2 - gb * (y * sin(q1) + zz * cos(q1)), F2 = t2 + s * v1 * v1 - ma * la * (y * sin(q2) + zz * cos(q2)), d = M11 * M22 - M12 * M12; v1 += dt * (F1 * M22 - F2 * M12) / d; v2 += dt * (F2 * M11 - F1 * M12) / d; q1 += dt * v1; q2 += dt * v2; } }
        if (J.vontade > 0 && it === 13) for (let i = 0; i < N; i++) { let d = i / N - quando - .035; d -= Math.round(d); const x = 3 * G * J.vontade * exp(-((d / .05) ** 2)); A[i] -= x; B[i] -= x * .6; } // (a strong shoulder throws the arm back a little past its swing, and lets it go)
        A[N] = A[0]; B[N] = B[0]; let a0 = 9, a1 = -9, b0 = 9, b1 = -9, C = 0, Sn = 0; for (let i = 0; i < N; i++) { a0 = min(a0, A[i]); a1 = max(a1, A[i]); const e = B[i] - A[i]; b0 = min(b0, e); b1 = max(b1, e); C += A[i] * cos(TAU * i / N); Sn += A[i] * sin(TAU * i / N); }
        const ph = atan2(-Sn, -C) / TAU; let df = quando - ph; df -= Math.round(df); fase += df * .8; m += ((tras + fr) - (a0 + a1)) / 2 * .8; a *= Math.pow(cl(2 * amp / max(.02, a1 - a0), .5, 2), .7); em += ((e0 + e1) - (b0 + b1)) / 2 * .7; ea *= Math.pow(cl(2 * eam / max(.02, b1 - b0), .5, 2), .6); ea = min(ea, .6);
      }
      const mm = passa(B, mola(fs, 3.6, .5)), mb0 = media(B); let b0 = 9, b1 = -9; for (let i = 0; i < N; i++) { b0 = min(b0, mm[i]); b1 = max(b1, mm[i]); }
      // (a loose hand hangs from the forearm: left behind while the arm goes, thrown on when the arm stops; an old one hardly moves. The fingers after it: they open as
      // the arm stops before, and close as it comes back)
      const lar = (b1 - b0) / 2, solta = 10 * G * (1 - .45 * J.velho) * (1 + .2 * J.cri) * cl(lar / (18 * G), .3, 1), vai = u => { const d = .012; return (le(mm, u + d) - le(mm, u - d)) / (2 * d) / TAU / lar; }, h = volta(u => le(B, u) * .90 + mb0 * .02 - solta * vai(u - .012) - (2 + 14 * J.velho) * G);
      const q = passa(volta(u => -(le(mm, u - .035) - (b0 + b1) / 2) / lar), k => [k < 5 ? 1 : 0, 0]); W.b[l] = { a: A.slice(), f: B.slice(), m: h, d: passa(h, mola(fs, 3.6, .45)), q };
    }
  }

  // ------------------------------ the pose ------------------------------
  // where the body is when the heel of step k strikes (even: the left), in metres of the way: every step a little its own, the left never the right
  // Now and then (five, six, seven steps apart) one falls short, and the next two make it good
  const CADA = 6, curto = (W, k) => { const b = floor(k / CADA); return k - b * CADA - (caos(W.J.p.semente, 61, b) > 0 ? 1 : 0); }; // (0: the short one is step k)
  // its share (0..1) at the phase f, in what the trunk does: up at once, let down over the two after
  function freia(W, f) { if (!W.J.conta) return 0; const g = 2 * f, k = floor(g); let r = 0; for (let j = 0; j < 3; j++) if (curto(W, k - j) === 0) { const x = g - k + j; r = max(r, sst(.05, .7, x) * (1 - sst(1.1, 2.8, x))); } return r; }
  // How high the hips are, step by step: never the same top nor the same bottom twice (n·golden never comes near itself), and from one to the next smoothly
  function nivel(W, f) { const s = W.J.p.semente, g = (f - .32) * 2, n = floor(g), x = g - n, q = m => { const a = m * .6180339887 + caos(s, 71, 0); return (a - floor(a)) * 2 - 1; }, top = m => .5 * q(m) + .08, baixo = m => -.34 * q(m + 57) - .38; return W.J.nivel * (x < .52 ? lerp(top(n), baixo(n), sst(0, .52, x)) : lerp(baixo(n), top(n + 1), sst(.52, 1, x))); }
  // The load is hitched up now and then (six or seven steps apart): the shoulder throws it up in a quarter of a second, and it comes down harder than it went
  function encolhe(W, s) { if (!W.J.peso || W.nu) return 0; const L = W.T * 3.25, b = floor(s / L), x = (s - L * (b + .3 + .12 * caos(W.J.p.semente, 81, b))) / W.v; return x < 0 || x > 1 ? 0 : sst(0, .25, x) * (1 - sst(.29, .50, x)) - .22 * sst(.42, .56, x) * (1 - sst(.60, .95, x)); }
  function marca(W, k) { const { J, T } = W; if (W.nu) return k * .5 * T; const s = J.p.semente, q = J.conta ? curto(W, k) : 9; return T * (.5 * k - (q === 1 ? .030 : q === 2 ? .014 : 0) + J.varia * .5 * (.8 * ruido(s, 1, k * .37) + .5 * caos(s, 2, k)) + (k & 1 ? J.torto : -J.torto) * .25) + atraso(W, k); }
  // A child beside grown people falls a little behind at every step and makes it good with a hop: the foot that stands leaves the ground and comes
  // down some way on. Three hops in each VEZ steps, after two, five or eight others, in an order that is never the last one's, none as high as
  // the one before; in each VEZ steps the lag and the hops cancel, so nothing need be remembered
  const VEZ = 16, SALTOS = [[3, 8, 5], [5, 3, 8], [8, 5, 3], [3, 5, 8], [5, 8, 3], [8, 3, 5]], HB = [0, 0, 0], HP = [0, 0, 0]; let hBloco = NaN, hSem = NaN;
  function bloco(W, b) { const s = W.J.p.semente; if (b === hBloco && s === hSem) return; hBloco = b; hSem = s; const q = SALTOS[floor(3 * (caos(s, 41, b) + 1)) % 6]; let k = b * VEZ + 1; for (let i = 0; i < 3; i++) { HB[i] = k; HP[i] = .36 * W.c.escala * min(1.2, W.J.salta) * (1 + (i === 1 ? -1 : 1) * .24 * (.6 + .4 * caos(s, 43 + i, b))); k += q[i]; } }
  function atraso(W, k) { if (!(W.J.salta > .3)) return 0; const b = floor(k / VEZ), j = k - b * VEZ; bloco(W, b); let r = 0; for (let i = 0; i < 3; i++) r += HP[i] * ((k > HB[i] ? 1 : 0) - j / VEZ - (k === HB[i] + 2 ? .16 : k === HB[i] + 3 ? .06 : 0)); return r; } // (and the step after it is short)
  const PULO = (W, k) => { bloco(W, floor(k / VEZ)); return k === HB[0] ? HP[0] : k === HB[1] ? HP[1] : HP[2]; };
  const pula = (W, k) => { if (!(W.J.salta > .3) || W.nu) return false; bloco(W, floor(k / VEZ)); return k === HB[0] || k === HB[1] || k === HB[2]; }; Passo.pula = pula;
  // THE HOP, by the part x of its own step that is gone (past 1, into the next): the leg folds to spring; the foot rolls to its toe and goes; the body is thrown and
  // falls as anything thrown does; the ball of the foot is down first, then the heel, and the knee pays; what is above comes down after, each part later than the one below
  const PY = curva([[0, .004], [.18, -.020], [.36, .074], [.47, .100], [.55, .087], [.62, .055], [.70, -.012], [.77, -.036], [.90, -.016], [1.06, 0]], 0, 0); // (the hips, over their lowest in a walk)
  const PCOXA = curva([[.2, 0], [.36, 47], [.49, 65], [.622, 62], [.77, 59], [.88, 46], [1, 25]], 0, 0), PJOE = curva([[.2, 52], [.36, 84], [.49, 91], [.622, 79], [.77, 76], [.88, 50], [.965, 16], [1, 7]], 0, 0), PPE = curva([[.2, 45], [.36, 36], [.5, 30], [.66, 16], [.80, 3], [.92, -14], [1, -19]], 0, 0); // (the thigh is held up through the landing; only when the hips are at their lowest does the shin open into the next step)
  const PAPOIO = curva([[.16, 0], [.24, 12], [.31, 38], [.36, 62], [.43, 56], [.53, 40], [.62, 31], [.69, 12], [.76, 0], [.86, 0], [.94, 6]], 0, 60), PVOA = curva([[.36, 0], [.44, .044], [.51, .050], [.57, .032], [.622, 0]], .75, -.8);
  const PTRONCO = curva([[0, 0], [.22, 4.6], [.36, 2.6], [.54, -2.8], [.62, -1.8], [.74, 2.4], [.87, 5.8], [1.08, 2], [1.4, 0]], 0, 0), PCABECA = curva([[.08, 0], [.30, .8], [.58, -5.5], [.74, -1.2], [.95, 4.5], [1.2, 1], [1.45, 0]], 0, 0), PBRACO = curva([[0, 0], [.22, -2.5], [.38, 9], [.54, 30], [.66, 32], [.80, 12], [.92, -4.5], [1.06, -2], [1.25, .8], [1.45, 0]], 0, 0);
  const HORA = curva([[0, 0], [.31, .36], [.56, .622], [.70, .77], [1, 1], [1.5, 1.5]], 1.1, 1); // (the clock of these curves: off and down again soon, and time left to let the free leg down)
  const pulo = { x: -1, cru: -1, m: 1, P: 0, h: 1, k: 0 }; // (the hop one is in: how far, how strong, how long)
  function noPulo(W, s, k, a, b) { pulo.x = -1; const v = pula(W, k) ? k : pula(W, k - 1) ? k - 1 : -1; if (v < 0) return; if (v !== k) { b = a; a = marca(W, v); } pulo.x = (s - a) / (b - a); pulo.k = v; pulo.P = PULO(W, v); pulo.m = pulo.P / (.36 * W.c.escala * min(1.2, W.J.salta)); pulo.cru = pulo.x; pulo.x = pulo.x > 1.45 ? -1 : HORA(pulo.x); }
  // how far out an arm is, at the moment h of the hop
  function abre(h, l) { const sobe = (pulo.k & 1) !== l; return PBRACO(max(0, h - (sobe ? .11 : 0))) * (sobe ? .60 : 1) * G * pulo.m; }
  // the hips in a hop, over where the walk has them
  function voo(W, x, yb) { if (x <= 0 || x >= 1.06) return 0; const w = sst(0, .14, x) * (1 - sst(.94, 1.06, x)), h = PY(x); return w * (W.yBaixo + W.c.escala * h * (h > 0 ? pulo.m : 1) - yb); }
  // now and then one looks at something: the head goes, the chest a little and later, and it comes back more slowly than it went. How often, how far
  // and at what is the person's: a child turns to everything and drifts that way; an old woman looks to the ground two metres on; a loaded man cannot turn to his sack
  const OL = { y: 0, x: 0, r: 0 };
  function olhar(W, s) { const J = W.J, o = J.olho, v = W.v, L = v * o.cada, s0 = J.p.semente, i = floor(s / L); OL.x = OL.y = OL.r = 0;
    for (let b = i - 1; b <= i; b++) { const t = (s - L * (b + .22 + .20 * caos(s0, 52, b))) / v, fica = o.fica + o.mais * (caos(s0, 53, b) + 1), g = caos(s0, 54, b), fim = o.vai + fica; if (t <= 0 || t > fim + o.volta) continue;
      const lado = J.p.carga ? -J.p.carga.lado : (b & 1 ? 1 : -1) * (caos(s0, 55, b) > -.6 ? 1 : -1), k = sst(0, o.vai, t) * (1 - sst(fim, fim + o.volta, t)), y = lado * (o.y + o.dy * g) * G * k; OL.y += y; OL.r -= .14 * y;
      OL.x += ((J.cri ? (g > 0 ? 8 : -9) : o.x + o.dx * g) * k + 6 * k * (1 - k)) * G; } // (a head that turns dips on its way)
    if (J.peso) { const P = 2.25 * W.T, b = floor(s / P), t = (s - P * (b + .3 + .2 * caos(s0, 56, b))) / v; OL.x += 5.5 * G * sst(0, .3, t) * (1 - sst(.5, 1.05, t)); } // (under a load one sees the ground every few steps, and no more)
    return OL; }
  const puxa = (W, s) => { let r = 0; for (let d = .5; d < 2.4; d += .3) r += olhar(W, s - W.v * d).y; return r * .022; }; // (a child goes where it looks, a little, and comes back)
  const F = { f: 0, k: 0, s0: 0, s1: 0, rit: 0 };
  function fase(W, s) { let k = floor(s / (W.T * .5)); while (marca(W, k) > s) k--; while (marca(W, k + 1) <= s) k++; const a = marca(W, k), b = marca(W, k + 1), h = b - a, x = (s - a) / h, m0 = 2 * h / (b - marca(W, k - 1)), m1 = 2 * h / (marca(W, k + 2) - a), x2 = x * x, x3 = x2 * x; noPulo(W, s, k, a, b); F.k = k; F.f = (k + (x3 - 2 * x2 + x) * m0 + (3 * x2 - 2 * x3) + (x3 - x2) * m1) / 2; return F; }
  Passo.fase = (W, s) => fase(W, s).f; Passo.marca = marca; Passo.olhar = (W, s) => { const o = olhar(W, s); return [o.y, o.x]; }; Passo.freia = (W, s) => freia(W, fase(W, s).f); Passo.encolhe = encolhe;
  const PG = [0, 0, 0]; // (a footprint: x, z of the place under the ankle, and its turn)
  function pegada(W, k) { const { J, c } = W, s = J.p.semente, l = k & 1 ? -1 : 1, n = W.nu ? 0 : 1, e = c.escala; PG[0] = l * (J.base / 2 + n * J.vida * .22 * e * caos(s, 3, k)) + n * desvio(W, marca(W, k)); PG[1] = marca(W, k) + W.zf - n * J.vida * .07 * e * (1 + caos(s, 4, k)); // (never further than the leg in front can reach)
    PG[2] = l * (J.abre + n * (J.vida * .9 * caos(s, 5, k) + (k & 1 ? .02 : -.015))); return PG; }
  const desvio = (W, s) => .024 * W.c.escala * ruido(W.J.p.semente, 6, s * .55) + (W.J.cri ? puxa(W, s) : 0); // (nobody walks a ruled line)
  const Q = new Float64Array(64), PT = new Float64Array(16), LE = new Float64Array(3);
  // a leg of two bones between two joints, its hinge as near as it can be to the heading's own: writes the two turns, the knee's place
  function perna(O, iC, iL, ax, ay, az, A, B, rumo, frente) {
    const q = iC * 7, dx = ax - O[q], dy = ay - O[q + 1], dz = az - O[q + 2]; let r = hypot(dx, dy, dz); const R = min(r, (A + B) * .99995), ux = dx / r, uy = dy / r, uz = dz / r; const hx0 = cos(rumo), hz0 = -sin(rumo), d = hx0 * ux + hz0 * uz; let hx = hx0 - d * ux, hy = -d * uy, hz = hz0 - d * uz; const hl = hypot(hx, hy, hz); hx /= hl; hy /= hl; hz /= hl;
    const ca = cl((A * A + R * R - B * B) / (2 * A * R), -1, 1), sa = sqrt(1 - ca * ca) * frente, fx = uy * hz - uz * hy, fy = uz * hx - ux * hz, fz = ux * hy - uy * hx, kx = O[q] + A * (ca * ux + sa * fx), ky = O[q + 1] + A * (ca * uy + sa * fy), kz = O[q + 2] + A * (ca * uz + sa * fz);
    eixos(O, q + 3, hx, hy, hz, (O[q] - kx) / A, (O[q + 1] - ky) / A, (O[q + 2] - kz) / A); const l = iL * 7, bx = ax - kx, by = ay - ky, bz = az - kz, bl = hypot(bx, by, bz); O[l] = kx; O[l + 1] = ky; O[l + 2] = kz; eixos(O, l + 3, hx, hy, hz, -bx / bl, -by / bl, -bz / bl);
  }
  // the foot's pitch as it leaves the ground at the end of step k: a long step takes the heel higher, a short one leaves it lower
  const QS = new Float64Array(8), HS = new Float64Array(3);
  function saida(W, k, l, torto, agora) {
    const { J, c, t, D } = W; if (W.nu) return W.pD; const sem = J.p.semente, f = k / 2 + D, V = J.vida; let a = marca(W, k + 1), b = marca(W, k + 2); for (let i = 0; i < 16; i++) { const m = (a + b) / 2; if (fase(W, m).f < f) a = m; else b = m; } const s = (a + b) / 2;
    const vx = 1 + V * 4 * ruido(sem, 11, f * 1.1), vg = 1 + V * 4 * ruido(sem, 12, f * 1.3); QS[0] = le(t.x, f) * vx + W.equ.dx + desvio(W, s); fase(W, s); QS[1] = le(t.y, f) + nivel(W, f); if (pulo.x > 0) QS[1] += voo(W, pulo.x, QS[1]); fase(W, agora); QS[2] = s + le(t.z, f); euler(QS, 3, le(t.gira, f) * vg, J.basc + .010 * sin(2 * TAU * (f - .05)), le(t.cai, f) + torto); ponto(HS, 0, QS, 0, QS, 3, (l ? -1 : 1) * c.quadrilX, 0, 0);
    pegada(W, k); const S = sin(PG[2]), C = cos(PG[2]), z = PG[1] + (pula(W, k) ? PULO(W, k) : 0), alvo = c.coxa * c.coxa + c.canela * c.canela + 2 * c.coxa * c.canela * cos(J.jt); let x0 = max(0, W.pD - .25), x1 = W.pD + .25;
    for (let i = 0; i < 13; i++) { const m = (x0 + x1) / 2; rola(c, m); const x = HS[0] - PG[0] - S * PE[0], y = HS[1] - PE[1], zz = HS[2] - z - C * PE[0]; if (x * x + y * y + zz * zz > alvo) x0 = m; else x1 = m; } return (x0 + x1) / 2;
  }
  // the spine's own line, standing: each part's lean to the vertical (a young back is a long S; the years fold it forward from the ribs up)
  const LINHA = [-.05, -.10, .10, .30, .16];
  function pose(W, s, O, semSaia) {
    const { J, c, t, T, D, equ } = W, sem = J.p.semente, viv = W.nu ? 0 : 1, V = J.vida * viv, fa = fase(W, s), f = fa.f, k = fa.k, fs = W.fs, hx0 = pulo.x, hop = hx0 > 0;
    // (each thing a little more or less at each step, each by its own slow noise)
    const vx = 1 + V * 4 * ruido(sem, 11, f * 1.1), vg = 1 + V * 4 * ruido(sem, 12, f * 1.3), vt = 1 + V * 5 * ruido(sem, 13, f * 1.2), va = 1 + V * 9.5 * ruido(sem, 14, f * 1.3), va2 = 1 + V * 9.5 * ruido(sem, 15, f * 1.3);
    const gira = le(t.gira, f) * vg, cai = le(t.cai, f), torce = le(t.torce, f - .004) * vt, tomba = le(t.tomba, f) * vx, yb = le(t.y, f) + (viv ? nivel(W, f) : 0), senta = le(t.senta, f), px = le(t.x, f) * vx + equ.dx + viv * desvio(W, s);
    const lerGira = d => le(t.gira, f - d) * vg, lerTorce = d => le(t.torce, f - d) * vt, lerTomba = d => le(t.tomba, f - d) * vx, lerCai = d => le(t.cai, f - d);
    // the strike, joint by joint up the back (forward = plus); an old back gives only at the top
    const on = d => -le(t.onda, f - d) * J.onda * vt, ve = J.velho, mudo = 1 - .75 * min(1, ve), lento = viv * (1.1 * ruido(sem, 25, s * .5) + 1.5 * ruido(sem, 26, s * .8 / T)) * G + J.vontade * 1.5 * G * (le(t.empurra, f - .02) + .3) - (viv ? 1.7 * G * freia(W, f) : 0), tr = hop ? PTRONCO(hx0) * G * pulo.m : 0, mira = viv ? olhar(W, s).y : 0, miraX = viv ? OL.x : 0, miraR = viv ? OL.r : 0, mira1 = viv ? olhar(W, s - W.v * .19).y : 0, mira1X = viv ? OL.x : 0, enc = viv ? encolhe(W, s) : 0;
    // the pelvis
    const vo = hop ? voo(W, hx0, yb) : 0, vo1 = hop ? cl((voo(W, hx0 - .07, yb) - vo) * .30, -.014, .014) : 0, torto = J.torto * 20 * .5 * G * viv; O[0] = px; O[1] = yb + vo; O[2] = s + le(t.z, f); euler(O, 3, gira, J.basc + on(0) * .75 * mudo + tr * .35 + .010 * sin(2 * TAU * (f - .05)), cai + torto);
    // the spine: from the pelvis's turn to the chest's, each joint a little after the one below; the lean that the balance asks; the round of the years
    const eixo = J.eixo + equ.pit + lento, cor = J.corcova, rol = equ.rol, sen = senta + vo1, pt = J.peito; let b = I.lombar * 7;
    ponto(O, b, O, 0, O, 3, 0, c.lombarY, -.012 * c.escala); O[b + 1] += sen * .3; euler(O, b + 3, lerp(lerGira(.008), torce, .16), LINHA[0] + eixo * .8 + on(.03) * 1.1 * mudo + tr * .55, lerp(lerCai(.01), lerTomba(-.01), .34) + rol * .55);
    let a = b; b = I.dorso * 7; ponto(O, b, O, a, O, a + 3, 0, c.dorsoY, 0); O[b + 1] += sen * .35; euler(O, b + 3, lerp(lerGira(.016), lerTorce(-.012), .6), LINHA[1] + eixo + cor * .36 - pt * .2 + on(.045) * 1.35 * (mudo + ve * .3) + tr * .8, lerp(lerCai(.02), lerTomba(0), .72) + rol * .9);
    a = b; b = I.peito * 7; ponto(O, b, O, a, O, a + 3, 0, c.peitoY, 0); O[b + 1] += sen * .35; const yP = torce + mira1 * .23, xP = LINHA[2] + eixo + cor * .97 - pt + on(.06) * 1.55 + le(t.acena, f - .024) + tr + mira1X * .13, rP = tomba + rol; euler(O, b + 3, yP, xP, rP);
    // the neck and the head: the head keeps the horizon — it nods against the body's rise, hardly turns, and its eyes' line wanders; an old neck pays back only half of what comes up the spine
    const lado = J.p.carga ? J.p.carga.lado : 0, olhoY = viv * (1.7 * ruido(sem, 21, s * .55) + .8 * ruido(sem, 22, s * 1.7)) * G + mira + viv * J.vigor * J.canhoto * 1.6 * G, olhoX = viv * (1.6 * ruido(sem, 23, s * .45) + .5 * ruido(sem, 24, s * 1.5)) * G, hy = (le(t.y, f - .015) - W.m_y + le(t.senta, f - .03)) / 1.15, cb = hop ? PCABECA(hx0) * G * pulo.m : 0;
    const yC = lerTorce(.05) * .16 + olhoY, xC = (-1 - 12 * ve + 2 * J.peso * 1.5) * G + hy + olhoX + miraX + on(.085) * (-.35 + 1.1 * ve) + cb - le(t.nica, f) * 1.5 * G * J.baque, rC = le(t.tomba, f - .05) * (.22 - .75 * min(1, J.gordo)) + rol * .35 + lado * J.peso * .16 + miraR;
    a = b; b = I.pescoco1 * 7; ponto(O, b, O, a, O, a + 3, 0, c.pescoY, .004 * c.escala); O[b + 1] += le(t.nuca, f); euler(O, b + 3, lerp(yP, yC, .35), LINHA[3] + eixo * .8 + cor * 1.38 - pt * 1.9 + on(.075) * .5 + tr * .6 + miraX * .22, lerp(rP, rC, .3) + lado * J.peso * .5);
    a = b; b = I.pescoco2 * 7; ponto(O, b, O, a, O, a + 3, 0, c.pesco2Y, 0); euler(O, b + 3, lerp(yP, yC, .7), LINHA[4] + eixo * .5 + cor * .62 - pt * .8 + hy * .5 + miraX * .60 + cb * .5, lerp(rP, rC, .7) + lado * J.peso * .42);
    a = b; b = I.cabeca * 7; ponto(O, b, O, a, O, a + 3, 0, c.cabecaY, 0); euler(O, b + 3, yC, xC, rC);

    // the girdle and the arms
    const ip = I.peito * 7, ob = le(t.ombro, f) + vo1 * 1.2, hp = hop ? 1 - sst(1.28, 1.45, hx0) : 0; // (the arms go out in a hop and come down last, the elbow first and the hand after it; the one over the knee that rises goes later and less: it is the other that keeps the balance)
    for (let l = 0; l < 2; l++) {
      const q = l ? -1 : 1, seg = J.p.carga && lado === q, B = W.b[l], vv = l ? va2 : va, asa = hp * abre(hx0, l), asa1 = hp * abre(hx0 - .11, l), asa2 = hp * abre(hx0 - .20, l), bA = seg ? 0 : le(B.a, f) * vv, ic = (I.claviculaE + l) * 7, ib = (I.bracoE + l) * 7, ia = (I.antebracoE + l) * 7, im = (I.maoE + l) * 7, idd = (I.dedosE + l) * 7, xc = .022 * c.escala, lc = c.ombroX - xc;
      // (the collar bone: a third of the arm's going forward and back, the shoulder's drop after the chest's, round shoulders carried forward; under a sack it is up, and gives at each step)
      ponto(O, ic, O, ip, O, ip + 3, q * xc, c.ombroY - .004, .012 * c.escala - .010 * J.vigor); euler(Q, 0, -q * (bA * .30 + ve * .40 - .05 - .06 * J.vigor), 0, q * ((ob + (seg ? le(t.cOmbro, f) + .021 * enc : 0)) / lc + (seg ? .15 : -.03 + .10 * ve) + (l ? -1 : 1) * (.012 + .055 * J.manca))); mul(O, ic + 3, O, ip + 3, Q, 0);
      ponto(O, ib, O, ic, O, ic + 3, q * lc, 0, 0);
      if (seg) { // the arm that holds the sack: the elbow before the ribs, the forearm up its outer side, the palm over its round and the fingers bent on the top; it tightens at each strike
        const g = I.carga * 7, ap = -le(t.aperta, f); carga(W, O, f, q, enc); ponto(LE, 0, O, g, O, g + 3, q * .160, -.012 - .012 * enc, .172 + .008 * enc); O[ib + 3] = 0; perna(O, I.bracoE + l, I.antebracoE + l, LE[0], LE[1], LE[2], c.braco, c.antebraco, q * (W.cotovelo || 3.4) + yP, 1); ponto(O, im, O, ia, O, ia + 3, 0, -c.antebraco, 0);
        const h = .42 + .06 * ap, ch = cos(h), sh = sin(h); eixos(Q, 0, ch, q * sh, 0, q * sh, -ch, 0); euler(Q, 4, 0, .22, 0); mul(Q, 8, Q, 0, Q, 4); mul(O, im + 3, O, g + 3, Q, 8); euler(Q, 0, 0, 0, -q * (.36 + .10 * ap)); mul(O, idd + 3, O, im + 3, Q, 0); ponto(O, idd, O, im, O, im + 3, 0, -c.mao * .52, 0); continue; }
      const fr = le(B.f, f) * vv, dob = hop ? .30 * max(0, asa) : 0, e = fr - bA + dob, mo = cl(le(B.m, f) * vv - fr, -.38, .16), de = cl(le(B.d, f) * vv - le(B.m, f) * vv, -.3, .3), av = cl((bA + J.atras) / (J.atras + J.frente), -.2, 1.2);
      const fora = J.fora * (1 + .10 * (1 - av) * (J.flanco > .1 ? .2 : 1)) + (J.flanco > .1 ? .06 * J.gordo * cl(-q * le(t.tomba, f - .03) / J.tomba, 0, 1) : 0) + (lado ? .08 * le(t.pesa, f) : 0) + V * 1.2 * ruido(sem, 31 + l, f * .8) + (l ? .01 : 0) + asa;
      euler(Q, 0, yP * .55 - q * .015, 0, q * fora); euler(Q, 4, 0, -bA - asa * .35, 0); mul(O, ib + 3, Q, 0, Q, 4); ponto(O, ia, O, ib, O, ib + 3, 0, -c.braco, 0);
      // (the palm looks at the thigh, and turns in a little as the arm comes forward)
      euler(Q, 0, -q * (J.dentro + .10 * av), 0, 0); euler(Q, 4, 0, -e, -q * (.02 + .09 * J.gordo + .22 * asa + .75 * (asa - asa1))); mul(Q, 8, Q, 0, Q, 4); mul(O, ia + 3, O, ib + 3, Q, 8); ponto(O, im, O, ia, O, ia + 3, 0, -c.antebraco, 0);
      euler(Q, 0, -q * (.02 + .12 * av + .42 * ve), 0, 0); euler(Q, 4, 0, -mo, -q * (.10 - .06 * ve + .10 * de + .9 * (asa1 - asa2))); mul(Q, 8, Q, 0, Q, 4); mul(O, im + 3, O, ia + 3, Q, 8); ponto(O, idd, O, im, O, im + 3, 0, -c.mao * .52, 0); euler(Q, 4, 0, -de * .5, -q * (.30 - .18 * ve - .2 * de)); mul(O, idd + 3, O, im + 3, Q, 4); // (at rest the fingers are bent: dedos is the knuckles; the joints beyond go with it)
    }
    // the belly: hung before the waist, after everything
    b = I.barriga * 7; a = I.lombar * 7; ponto(O, b, O, a, O, a + 3, le(t.barrX, f) * W.barr, c.dorsoY * .25 + le(t.barrY, f) * W.barr, c.barrigaZ + le(t.barrZ, f) * W.barr); euler(O, b + 3, lerp(gira, torce, .3), eixo * .5 - le(t.barrY, f - .02) * 2.6 * W.barr, lerp(cai, tomba, .3) + rol * .4);
    if (!lado) { O[I.carga * 7 + 1] = -9; O[I.carga * 7 + 6] = 1; }

    // the legs
    for (let l = 0; l < 2; l++) {
      const q = l ? -1 : 1, kc = ((k & 1) === l) ? k : k - 1, u = f - kc / 2, ic = I.coxaE + l, il = I.canelaE + l, ie = (I.peE + l) * 7, io = (I.pontaE + l) * 7; ponto(O, ic * 7, O, 0, O, 3, q * c.quadrilX, 0, 0); const hx = O[ic * 7], hh = O[ic * 7 + 1], hz = O[ic * 7 + 2];
      let px, pz, rumo, ax, ay, az, p, tp; pegada(W, kc); px = PG[0]; pz = PG[1]; rumo = PG[2]; const sal = hop && pulo.k === kc, ps = pula(W, kc) ? PULO(W, kc) * (sal ? sst(.366, .614, hx0) : 1) : 0; pz += ps;
      if (u < D) {
        p = u * N > W.nd ? lerp(t.pe[W.nd], W.pD, (u - W.nd / N) / (D - W.nd / N)) : le(t.pe, u);
        const S = sin(rumo), C = cos(rumo), dist = pp => { rola(c, pp); const x = hx - px - S * PE[0], y = hh - PE[1], z = hz - pz - C * PE[0]; return x * x + y * y + z * z; };
        // (the heel rises as far as the knee keeps its own bend, whatever the step's length was)
        if (u > .2) { const g = u * N > W.nd ? lerp(t.joelho[W.nd], J.jt, (u - W.nd / N) / (D - W.nd / N)) : le(t.joelho, u), alvo = c.coxa * c.coxa + c.canela * c.canela + 2 * c.coxa * c.canela * cos(g), w = sst(.2, .34, u); if (w > 0) { let x0 = max(0, p - .25), x1 = p + .25, pp; if (dist(x0) <= alvo) pp = x0; else { for (let i = 0; i < 13; i++) { const m = (x0 + x1) / 2; if (dist(m) > alvo) x0 = m; else x1 = m; } pp = (x0 + x1) / 2; } p = lerp(p, pp, w); } const teto = (c.coxa + c.canela) ** 2 * .9997; if (dist(p) > teto) { let x0 = p, x1 = p + .3; for (let i = 0; i < 12; i++) { const m = (x0 + x1) / 2; if (dist(m) > teto) x0 = m; else x1 = m; } p = x1; } }
        let ar = 0; if (sal && hx0 < 1) { p = lerp(p, PAPOIO(hx0) * G, sst(.10, .20, hx0) * (1 - sst(.86, .99, hx0))); ar = hx0 > .36 && hx0 < .622 ? PVOA(hx0) * pulo.m * c.escala / .618 : 0; }
        rola(c, p); ax = px + S * PE[0]; ay = PE[1] + ar; az = pz + C * PE[0]; tp = PE[3] + min(.35, ar * 9);
      } else {
        const L = W.solto, x = (u - D) / (1 - D), y = x * L.n, i = min(L.n - 1, y | 0), h = y - i, e = L.az[i] + (L.az[i + 1] - L.az[i]) * h; p = L.ap[i] + (L.ap[i + 1] - L.ap[i]) * h; ay = L.ay[i] + (L.ay[i + 1] - L.ay[i]) * h;
        const pX = saida(W, kc, l, torto, s); rola(c, pX); const t0 = PE[3], cede = 1 - sst(0, .5, x), ax0 = px + sin(rumo) * PE[0], az0 = pz + cos(rumo) * PE[0], r0 = rumo; p += (pX - W.pD) * cede; ay += (PE[1] - L.y0) * cede; if (viv && x < .7) ay += .0165 * (1 - .3 * J.velho) * (caos(sem, 71, kc) + .55) * sin(Math.PI * x / .7) ** 2; // (no two steps lift the foot alike)
        pegada(W, kc + 2); rola(c, J.p0); const ax1 = PG[0] + sin(PG[2]) * PE[0], az1 = PG[1] + cos(PG[2]) * PE[0]; az = lerp(az0, az1, e); ax = lerp(ax0, ax1, sst(0, 1, x)) + q * J.roda * sin(Math.PI * x) ** 2; rumo = lerp(r0, PG[2], sst(.1, .9, x)) + q * J.gordo * .06 * sin(Math.PI * x);
        if (hop && pulo.k === kc + 1 && hx0 < 1) { const h = sst(.23, .36, hx0) * (1 - sst(.90, 1, hx0)), a = PCOXA(hx0) * G * (.8 + .2 * pulo.m), g = PJOE(hx0) * G; if (h) { ay = lerp(ay, hh - c.coxa * cos(a) - c.canela * cos(a - g), h); az = lerp(az, hz + c.coxa * sin(a) + c.canela * sin(a - g), h); p = lerp(p, PPE(hx0) * G, h); } } // (the free knee goes up with it)
        if (x < .6) { const dx = ax - hx, dy = ay - hh, dz = az - hz, r = hypot(dx, dy, dz), M = c.coxa + c.canela, h = r - .975 * M; if (h > 0) { const r1 = .975 * M + .022 * M * (1 - exp(-h / (.022 * M))), k = (1 - r1 / r) * (1 - sst(.3, .6, x)); ax -= dx * k; ay -= dy * k; az -= dz * k; } } // (after a long step the toe is pulled along a little sooner)
        tp = p - (pX - t0) * W.larga(x) - W.ergue(x); if (hop && pulo.k === kc + 1) { const S = sin(p), C = cos(p), y = ay - c.tornozelo * C, b = y - c.bola * S + c.hBola * C, d = .018 * c.escala - min(y - c.bola * S, b - c.hBola * cos(tp) - c.ponta * sin(tp), y + c.calcanhar * S), m = .012; if (d > -m) ay += (d > m ? d : (d + m) * (d + m) / (4 * m)) * sst(.24, .42, hx0) * (1 - sst(.86, 1, hx0)); } // (the toes let go of their bend; in a hop the free knee goes up)
      }
      perna(O, ic, il, ax, ay, az, c.coxa, c.canela, .45 * gira + .55 * rumo, 1);
      O[ie] = ax; O[ie + 1] = ay; O[ie + 2] = az; euler(O, ie + 3, rumo, p, 0); ponto(O, io, O, ie, O, ie + 3, 0, c.hBola - c.tornozelo, c.bola); euler(O, io + 3, rumo, tp, 0);
    }
    if (!semSaia) { vesteSaia(W, s, f, O); let o = NS; if (lado) { O[o] = -le(t.saco, f); O[o + 1] = -le(t.pontas, f); O[o + 2] = -le(t.pontaT, f); O[o + 13] = -le(t.no, f); O[o + 3] = -le(t.aperta, f); } else O[o] = O[o + 1] = O[o + 2] = O[o + 3] = O[o + 13] = 0; O[o + 4] = le(t.torcao, f - .05) * vt + mira1 * .1; O[o + 5] = le(t.bolsa, f) * .010 * c.escala + (hop ? cl(-vo1, -.008, .012) : 0); O[o + 6] = le(t.barrY, f) * W.barr; O[o + 7] = le(t.barrX, f) * W.barr; O[o + 8] = 0;
      for (let l = 0; l < 2; l++) { const B = W.b[l], b = o + 9 + l * 2; if (lado === (l ? -1 : 1)) { const a = -le(t.aperta, f); O[b] = O[b + 1] = .12 * max(0, a) + .02 * a; continue; } const am = (8 - 4 * J.velho) * G, me = (6 * J.velho - 4 * J.gordo + 2 * J.cri + 4 * J.vigor) * G + viv * 3 * G * ruido(sem, 61 + l, s * .9), ab = hop ? -.25 * max(0, hp * abre(hx0 - .2, l)) : 0; O[b] = me + am * le(B.q, f) + ab; O[b + 1] = me + am * 1.15 * le(B.q, f - .025) + ab; } } return O;
  }
  Passo.pose = pose;
  // the sack: long, lying over the shoulder and against the neck: it goes on down when the shoulder has stopped, and rocks once behind it
  function carga(W, O, f, q, enc) { const { c, t } = W, ip = I.peito * 7, g = I.carga * 7, e = c.escala; ponto(O, g, O, ip, O, ip + 3, q * c.ombroX * .97, c.ombroY + .150 * e + le(t.ombro, f - .02) + le(t.cOmbro, f - .015) + le(t.saco, f) + .024 * enc, -.035 * e); euler(Q, 0, q * .10, .10 - le(t.balanco, f), q * (.10 - le(t.saco, f) * 2)); mul(O, g + 3, O, ip + 3, Q, 0); }

  // ------------------------------ the tunic's skirt ------------------------------
  // Linen hung from the belt: SET threads down, ANE rings, each point with its own weight, that falls, swings, is held back by the air, is pulled by its
  // neighbours (a thread gives nothing, a pleat opens and closes) and never goes into a thigh. It is hung once for a stride (and once for a hop) and read afterwards.
  const EX = new Float64Array(12);
  // how far from the belt's middle axis (x0, z0) the body goes at height y, toward (dx, dz)
  function fundo(W, O, y, x0, z0, dx, dz) {
    const c = W.c, fo = c.folga; let R = 0;
    { const h = (y - O[1]) / (c.coxa * .42); if (h > -1 && h < 1) { const w = sqrt(1 - h * h), a = c.ancaX * w, b = c.ancaZ * w, ox = x0 - O[0], oz = z0 - O[2], A = dx * dx / (a * a) + dz * dz / (b * b), B = ox * dx / (a * a) + oz * dz / (b * b), C = ox * ox / (a * a) + oz * oz / (b * b) - 1, d = B * B - A * C; if (d > 0) R = max(R, (-B + sqrt(d)) / A); } }
    for (let l = 0; l < 2; l++) { const a = (I.coxaE + l) * 7, b = (I.canelaE + l) * 7, t = cl((O[a + 1] - y) / max(.05, O[a + 1] - O[b + 1]), 0, 1.12); EX[l * 3] = O[a] + (O[b] - O[a]) * t; EX[l * 3 + 1] = O[a + 2] + (O[b + 2] - O[a + 2]) * t; EX[l * 3 + 2] = lerp(c.rCoxa, c.rJoelho, cl((t - .28) / .68, 0, 1)); }
    for (let i = 0; i < 5; i++) { const w = i / 4, x = lerp(EX[0], EX[3], w) - x0, z = lerp(EX[1], EX[4], w) - z0, r = lerp(EX[2], EX[5], w) * (i && i < 4 ? .93 : 1), B = x * dx + z * dz, d = r * r - (x * x + z * z - B * B); if (d > 0) R = max(R, B + sqrt(d)); }
    return R + fo;
  }
  const SX = new Float64Array(SET), SZ = new Float64Array(SET); for (let i = 0; i < SET; i++) { SX[i] = sin(TAU * i / SET); SZ[i] = cos(TAU * i / SET); } // (sector 0 before, then toward the left)
  Passo.sulco = [SX, SZ];
  const cinto = (c, i) => 1 / hypot(SX[i] / c.cintoX, SZ[i] / (SZ[i] > 0 ? c.cintoF : c.cintoZ));
  const NP3 = SET * ANE * 3;
  // m moments, one every dt seconds, poe(i) puts the body in W.O and says how far the way has come; the points in the belt's own frame go to `sai`, the first
  // `antes` moments being only a run-up
  // (what slows it: across, the still air; up and down, the belt it hangs from. A child's short linen has a heavy hem, or a hop would leave it in the air)
  function pende(W, m, dt, poe, sai, antes, veste) {
    const { c, O, J } = W, L = c.saia, X = new Float64Array(NP3), V = new Float64Array(NP3), A = [new Float64Array(NP * 7 + 5), new Float64Array(NP * 7 + 5)], n = SET, sub = 5, h = dt / sub, dl = L / (ANE - 1), fo = .008, C = new Float64Array(24);
    const corda = new Float64Array(n), larga = r => dl * r * tan((12 + 1 * J.vontade + 5 * J.cri - 2.5 * J.gordo) * G) * TAU / n; for (let i = 0; i < n; i++) { const e = (i + 1) % n, a = cinto(c, i), b = cinto(c, e); corda[i] = hypot(a * SX[i] - b * SX[e], a * SZ[i] - b * SZ[e]); }
    const quadro = (o, i) => { const s = poe(i); for (let k = 0; k < NP * 7; k++) o[k] = O[k]; for (let k = 0; k < NP; k++) o[k * 7 + 2] -= s; cintura(W, O); for (let k = 0; k < 5; k++) o[NP * 7 + k] = CN[k]; o[NP * 7 + 2] -= s; }, B = NP * 7, rep = r => sin((6.5 - 3 * J.gordo) * G) * r * dl;
    quadro(A[1], 0); for (let r = 0; r < ANE; r++) for (let i = 0; i < n; i++) { const R = cinto(c, i) + rep(r) + .02 * (r > 1), o = (r * n + i) * 3, a = A[1]; X[o] = a[B] + (a[B + 3] * SX[i] + a[B + 4] * SZ[i]) * R; X[o + 1] = a[B + 1] - r * dl; X[o + 2] = a[B + 2] + (a[B + 3] * SZ[i] - a[B + 4] * SX[i]) * R; }
    const fecha = (p, q, d, w, so) => { const x = X[q] - X[p], y = X[q + 1] - X[p + 1], z = X[q + 2] - X[p + 2], l = sqrt(x * x + y * y + z * z); if (so && l < d) return; const k = (l - d) / l, a = p < n * 3 ? 0 : .5 * w, b = p < n * 3 ? w : .5 * w; X[p] += x * k * a; X[p + 1] += y * k * a; X[p + 2] += z * k * a; X[q] -= x * k * b; X[q + 1] -= y * k * b; X[q + 2] -= z * k * b; };
    const Y = new Float64Array(NP3), osso = [I.coxaE, I.canelaE, I.coxaD, I.canelaD];
    for (let t = 1; t <= m; t++) { const g = A[0]; A[0] = A[1]; A[1] = g; quadro(A[1], t);
      for (let q = 1; q <= sub; q++) { const w = q / sub, P0 = A[0], P1 = A[1], M = k => P0[k] + (P1[k] - P0[k]) * w, bx = M(B), by = M(B + 1), bz = M(B + 2), vy = (P1[B + 1] - P0[B + 1]) / dt, cy = M(B + 3), sy = M(B + 4); Y.set(X);
        for (let i = 0; i < n; i++) { const R = cinto(c, i), o = i * 3; X[o] = bx + (cy * SX[i] + sy * SZ[i]) * R; X[o + 1] = by; X[o + 2] = bz + (cy * SZ[i] - sy * SX[i]) * R; }
        for (let r = 1; r < ANE; r++) for (let i = 0; i < n; i++) { const o = (r * n + i) * 3, R = cinto(c, i) + rep(r), k = 16 + 6 * J.gordo, d = 4 + 4 * J.gordo + 2 * J.cri, dx = cy * SX[i] + sy * SZ[i], dz = cy * SZ[i] - sy * SX[i], la = -60 * ((X[o] - bx) * dz - (X[o + 2] - bz) * dx), f = min(0, (X[o] - bx) * dx + (X[o + 2] - bz) * dz - R); // (its own stiffness holds the bell open; nothing holds it shut but its weight; and the weave keeps each thread on its own side of the body)
          V[o] += h * (-k * f * dx + la * dz - d * V[o]); V[o + 1] += h * (-GRAV * (1 + .9 * J.cri * r / ANE) - d * (V[o + 1] - vy)); V[o + 2] += h * (-k * f * dz - la * dx - d * V[o + 2] - .45 * W.v); X[o] += h * V[o]; X[o + 1] += h * V[o + 1]; X[o + 2] += h * V[o + 2]; }
        for (let l = 0; l < 2; l++) { const a = osso[l * 2] * 7, b = osso[l * 2 + 1] * 7, f = (I.peE + l) * 7; for (let k = 0; k < 3; k++) { C[l * 9 + k] = M(a + k); C[l * 9 + 3 + k] = M(b + k); C[l * 9 + 6 + k] = M(f + k); } } const p0 = M(0), p1 = M(1), p2 = M(2);
        for (let it = 0; it < 7; it++) {
          for (let r = 1; r < ANE; r++) for (let i = 0; i < n; i++) { const o = (r * n + i) * 3, e = (r * n + (i + 1) % n) * 3, u = o - n * 3; fecha(u, o, dl, 1, false); fecha(o, e, corda[i] + larga(r), .9, true); const mi = corda[i] * .80, x = X[e] - X[o], y = X[e + 1] - X[o + 1], z = X[e + 2] - X[o + 2], l = sqrt(x * x + y * y + z * z); if (l < mi) { const k = (mi - l) / l * .25; X[o] -= x * k; X[o + 1] -= y * k; X[o + 2] -= z * k; X[e] += x * k; X[e + 1] += y * k; X[e + 2] += z * k; }
            if (r > 1) { const v = u - n * 3, x = (X[v] + X[o]) / 2 - X[u], y = (X[v + 1] + X[o + 1]) / 2 - X[u + 1], z = (X[v + 2] + X[o + 2]) / 2 - X[u + 2], k = r < 4 ? 0 : .06 * (1 - .7 * J.cri); X[u] += x * k; X[u + 1] += y * k; X[u + 2] += z * k; if (r > 2) { X[v] -= x * k / 2; X[v + 1] -= y * k / 2; X[v + 2] -= z * k / 2; } X[o] -= x * k / 2; X[o + 1] -= y * k / 2; X[o + 2] -= z * k / 2; } }
          for (let r = 1; r < ANE; r++) for (let i = 0; i < n; i++) { const o = (r * n + i) * 3;
            { const x = (X[o] - p0) / (c.ancaX + fo), y = (X[o + 1] - p1) / (c.coxa * .42), z = (X[o + 2] - p2) / (c.ancaZ + fo), l = sqrt(x * x + y * y + z * z); if (l < 1 && l > .05) { X[o] = p0 + (X[o] - p0) / l; X[o + 2] = p2 + (X[o + 2] - p2) / l; } }
            for (let l = 0; l < 4; l++) { const a = (l >> 1) * 9 + (l & 1) * 3, ax = C[a + 3] - C[a], ay = C[a + 4] - C[a + 1], az = C[a + 5] - C[a + 2], x = X[o] - C[a], y = X[o + 1] - C[a + 1], z = X[o + 2] - C[a + 2], k = cl((x * ax + y * ay + z * az) / (ax * ax + ay * ay + az * az), 0, 1), R = (l & 1 ? c.rJoelho * (1 - .1 * k) : lerp(c.rCoxa, c.rJoelho, cl((k - .28) / .68, 0, 1))) + fo, ex = x - ax * k, ey = y - ay * k, ez = z - az * k, d = sqrt(ex * ex + ey * ey + ez * ez); if (d < R && d > 1e-6) { const f = (R - d) / d; X[o] += ex * f; X[o + 1] += ey * f; X[o + 2] += ez * f; } } }
        }
        // (linen never climbs above the thread it hangs from, nor slips to the wrong side of a thigh: without these two it can tangle, and never come out of it)
        for (let r = 1; r < ANE; r++) for (let i = 0; i < n; i++) { const o = (r * n + i) * 3, dx = cy * SX[i] + sy * SZ[i], dz = cy * SZ[i] - sy * SX[i]; X[o + 1] = min(X[o + 1], X[o - n * 3 + 1] - .12 * dl); if (q === sub) { const R = fundo(W, O, X[o + 1], CN[0], CN[2], dx, dz), a = (X[o] - bx) * dx + (X[o + 2] - bz) * dz; if (a < R) { X[o] += dx * (R - a); X[o + 2] += dz * (R - a); } } }
        for (let o = n * 3; o < NP3; o++) V[o] = cl((X[o] - Y[o]) / h, -4, 4);
      }
      if (t >= antes) { const o = (t - antes) * NP3, a = A[1], cy = a[B + 3], sy = a[B + 4]; for (let k = 0; k < NP3; k += 3) { const x = X[k] - a[B], z = X[k + 2] - a[B + 2]; sai[o + k] = x * cy - z * sy; sai[o + k + 1] = X[k + 1] - a[B + 1]; sai[o + k + 2] = x * sy + z * cy; } }
    }
  }
  function alisa(t, m, volta) { const q = new Float64Array(m + 1); for (let r = 0; r < 3; r++) for (let k = 0; k < NP3; k++) { for (let i = 0; i <= m; i++) { const a = volta ? (i + m - 1) % m : max(0, i - 1), b = volta ? (i + 1) % m : min(m, i + 1); q[i] = (t[a * NP3 + k] + 2 * t[(volta ? i % m : i) * NP3 + k] + t[b * NP3 + k]) / 4; } for (let i = 0; i <= m; i++) t[i * NP3 + k] = q[i]; } }
  function saia(W) {
    const { O, T, fs } = W, t = new Float64Array((2 * N + 1) * NP3), p = W.pano = new Float64Array((N + 1) * NP3); pende(W, 4 * N, 1 / (fs * N), i => { const s = T * i / N; pose(W, s, O, true); return s; }, t, 2 * N);
    for (let i = 0; i <= N; i++) for (let k = 0; k < NP3; k++) p[i * NP3 + k] = lerp(t[(i + N) * NP3 + k], t[i * NP3 + k], i / N); alisa(p, N, true); // (its last stride run into the one before: the end meets the beginning)
    // (where each ring hangs aside of the belt: the cloth is read again with the middle of it nearly under the belt still and the hem later, so that its side is a curve)
    const m = W.lado = new Float64Array((N + 1) * ANE); for (let i = 0; i <= N; i++) for (let r = 0; r < ANE; r++) { let x = 0; for (let k = 0; k < SET; k++) x += p[i * NP3 + (r * SET + k) * 3]; m[i * ANE + r] = x / SET; }
  }
  const MP = 64; // (the hop's own: MP moments from the strike to 1.45 of its step)
  function saiaPulo(W) { if (!(W.J.salta > .3)) return; const { O, T, fs, v } = W; let k = 9; while (!pula(W, k)) k++; const a = marca(W, k), d = (marca(W, k + 1) - a) * 1.45, dt = d / v / MP, pre = Math.ceil(1.2 * T / v / dt), p = W.panoPulo = new Float64Array((MP + 1) * NP3); W.paridade = k & 1; pende(W, MP + pre, dt, i => { const s = a + (i - pre) * dt * v; pose(W, s, O, true); return s; }, p, pre); alisa(p, MP, false); }
  const CN = new Float64Array(5); // (the belt: its middle, and its heading's cosine and sine)
  function cintura(W, O) { const c = W.c, a = I.lombar * 7; CN[0] = lerp(O[0], O[a], .6); CN[1] = lerp(O[1], O[a + 1], .85); CN[2] = lerp(O[2], O[a + 2], .6) + c.cintoFora; const y = atan2(2 * (O[3] * O[5] + O[4] * O[6]), 1 - 2 * (O[3] * O[3] + O[4] * O[4])); CN[3] = cos(y); CN[4] = sin(y); }
  const PL = [0, 0, 0];
  function vesteSaia(W, s, f, O) {
    const c = W.c, p = W.pano, h = W.panoPulo && pulo.x > 0 ? sst(0, .16, pulo.cru) * (1 - sst(1.08, 1.45, pulo.cru)) : 0, hx = pulo.cru / 1.45 * MP, hn = min(MP - 1, hx | 0), hw = hx - hn, vira = h > 0 && (pulo.k & 1) !== W.paridade; cintura(W, O); let o = NP * 7; const pesado = .45 + .55 * min(1, W.J.gordo), mede = (g, r) => { const y = (g - floor(g)) * N, a = min(N - 1, y | 0), b = W.lado; return lerp(b[a * ANE + r], b[(a + 1) * ANE + r], y - a); };
    for (let r = 0; r < ANE; r++) { const hr = r / (ANE - 1), baixo = hr * hr * (3 - 2 * hr), vai = pesado * (mede(f - .035 * hr, r) * lerp(.35, 1.12, baixo) - mede(f, r)); for (let i = 0; i < SET; i++) { const k = (r * SET + i) * 3;
      // (and a pleat moves a moment after the one before it: from the front round to the back)
      const g = f - hr * pesado * (.0065 * min(i, SET - i) + .008 * sin(i * 2.4)), v = (g - floor(g)) * N, n = min(N - 1, v | 0), w = v - n; for (let j = 0; j < 3; j++) PL[j] = lerp(p[n * NP3 + k + j], p[(n + 1) * NP3 + k + j], w); PL[0] += vai;
      if (h > 0) { const q = W.panoPulo, m = (r * SET + (vira ? (SET - i) % SET : i)) * 3; for (let j = 0; j < 3; j++) { const e = lerp(q[hn * NP3 + m + j], q[(hn + 1) * NP3 + m + j], hw); PL[j] = lerp(PL[j], j === 0 && vira ? -e : e, h); } }
      const X = PL[0] * CN[3] + PL[2] * CN[4], Z = PL[2] * CN[3] - PL[0] * CN[4], y = CN[1] + PL[1]; let R = hypot(X, Z); const dx = X / R, dz = Z / R; if (r) R = max(R, fundo(W, O, y, CN[0], CN[2], dx, dz)); O[o] = CN[0] + dx * R; O[o + 1] = y; O[o + 2] = CN[2] + dz * R; o += 3; } } // (whatever this step has of its own, no leg goes through)
  }

  // ------------------------------ the five of the proof ------------------------------
  Passo.GENTE = {
    jovem: { alt: 1.76, kg: 69, anos: 25, forca: .6, solto: .75, semente: 7, v: 1.45 },
    velha: { alt: 1.55, kg: 55, anos: 72, forca: .3, solto: .4, semente: 31, mao: -1, v: .8, prop: { quadril: .835, tronco: .575 } },
    crianca: { alt: 1.21, kg: 22, anos: 7, forca: .2, solto: .9, semente: 12, v: 1.15, prop: { quadril: .575, tornozelo: .05, quadrilX: .062, pe: .186, tronco: .490, ombroX: .118, ombroY: .092, braco: .212, antebraco: .172, mao: .13, cabeca: .202 } },
    gordo: { alt: 1.72, kg: 120, anos: 45, forca: .6, solto: .5, semente: 44, v: 1.15 },
    carga: { alt: 1.71, kg: 76, anos: 35, forca: 1, solto: .4, semente: 58, v: 1.2, carga: { kg: 30, lado: 1 } },
  };
  return Object.assign(Passo, { _: { le, passa, mola, volta, lerp, cl, sst, ruido, caos, marca, pegada, PG, floor } });
});
