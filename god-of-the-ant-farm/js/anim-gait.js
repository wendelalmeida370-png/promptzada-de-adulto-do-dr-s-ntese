'use strict';
// ============================================================
//  Gait: how a person walks, jogs and runs — the stride as real
//  people take it at each speed (20a, D-340). Pure: numbers in,
//  a pose out; no world, no chance, no drawing (it is in the
//  guard's list of what only is seen — rule 113).
//  The speed (m/s) gives the cadence (steps a minute) as gait
//  studies measure it — a walk of 1.4 m/s at ~115, a jog of
//  3 m/s at ~162 —, the stride is what that speed and cadence
//  leave (no cap), and the switch from the walk to the jog is
//  where people switch (~2.2 m/s), with a margin each way. A
//  body smaller than a grown one moves as a grown one would at
//  the same Froude number (v / √leg). The walk is solved from
//  the ground up (L-2860): the foot stands where it struck and
//  rolls — heel, sole, ball, the tips of the toes —, the hips
//  ride over it as high as the two legs let them, and the legs
//  join the two; the swing goes from the push-off's angles to
//  the strike's. The run's legs are the keys of real gait
//  curves, scaled until the foot on the ground travels under
//  the body exactly as far as the body goes over it. The
//  trunk, the arms and the head follow the phase directly —
//  computed every frame from it, never filtered.
//  Phase u: 0..1 per stride, 0 = the left heel striking; the
//  right leg half a stride behind.
// ============================================================
(function (G) {
  const Ga = G.Gait = {};
  const TAU = Math.PI * 2, D2R = Math.PI / 180;
  const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
  const lerp = (a, b, t) => a + (b - a) * t;
  const sstep = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

  // ------------------------------ cadence, stride, duty ------------------------------
  // (speeds normalized to a grown body: v̂ = v / √s, s = height / 1.75 — Froude similarity: a child at the same v̂ moves as an adult)
  // the walk: cadence rising with speed as people's does (≈ v^0.42: 95 at 0.8 m/s, 120 at 1.4, 136 at 1.9) — a twentieth more than a
  // person's own height would give, the rig's leg being a twentieth shorter than theirs (0.884 m to the hip at 1.75 m: the same
  // Froude number) —, and quicker still past 2 m/s, where the leg has no more length to give; the run: 158 at 2.5, 162 at 3, 183 at 6
  Ga.cadWalk = v => 119.5 * Math.pow(Math.max(v, 0.3) / 1.4, 0.42) + 30 * Math.max(0, v - 2);
  Ga.cadRun = v => 141 + 7 * v;
  // (the walk to the jog where people switch, ~2.2 m/s: up past 2.3, down under 2.05 — one stride's crossfade between)
  Ga.UP = 2.3; Ga.DOWN = 2.05;
  // the share of a stride each foot stands: the walk ~0.60 (more at a stroll), the run ~0.39 at a jog to 0.27 at a sprint
  Ga.dutyWalk = v => clamp(0.655 - 0.037 * v, 0.56, 0.655);
  Ga.dutyRun = v => clamp(0.47 - 0.033 * v, 0.25, 0.42);
  // steps a minute at speed v (m/s) for size s, the run's weight w (0 walk .. 1 run)
  Ga.cadence = (v, s, w) => { const k = Math.sqrt(s || 1), n = Math.max(0, v) / k; return lerp(Ga.cadWalk(n), Ga.cadRun(n), w || 0) / k; };
  // strides a second (one stride = two steps)
  Ga.freq = (v, s, w) => Ga.cadence(v, s, w) / 120;
  Ga.duty = (v, s, w) => { const n = Math.max(0, v) / Math.sqrt(s || 1); return lerp(Ga.dutyWalk(n), Ga.dutyRun(n), w || 0); };
  // the gait a speed is in, from the one it was in (the margin each way: no flicker at the edge)
  Ga.mode = (run, v, s) => { const n = v / Math.sqrt(s || 1); return run ? n > Ga.DOWN : n > Ga.UP; };

  // ------------------------------ the curves ------------------------------
  // The run's keys, in degrees through one leg's stride from its foot strike (the hip: minus is forward; the knee: its bend; the
  // foot: its pitch to the ground, plus is the toes down — the ankle is what makes it): it stands until 0.38 of it (the keys' own
  // toe-off: a speed's own duty is a warp of them) and flies between its steps. From gait laboratories' normative curves (the shape;
  // the numbers are the rig's). The walk has no keys: it is solved (walkTable)
  const K = {
    run: {
      hip: [[0, -30], [0.12, -15], [0.26, 4], [0.38, 19], [0.5, 10], [0.66, -26], [0.82, -44], [0.93, -36], [1, -30]],
      knee: [[0, 20], [0.11, 40], [0.25, 26], [0.38, 14], [0.5, 62], [0.62, 104], [0.74, 96], [0.86, 52], [0.95, 24], [1, 20]],
      foot: [[0, -6], [0.08, 0], [0.22, 4], [0.32, 18], [0.4, 44], [0.5, 32], [0.66, 6], [0.84, -8], [1, -6]],
      toe: 0.38,
    },
  };
  Ga.KEYS = K;
  // (each curve sampled round its cycle, radians — a periodic Catmull-Rom through its keys)
  const N = 256, T = {};
  for (const g in K) { T[g] = {}; for (const c of ['hip', 'knee', 'foot']) { const k = K[g][c]; const out = new Float32Array(N + 1);
    for (let i = 0; i <= N; i++) { const u = i / N; let j = 0; while (j < k.length - 2 && k[j + 1][0] <= u) j++;
      const P = q => k[(q + k.length - 1) % (k.length - 1)]; const p0 = P(j - 1), p1 = k[j], p2 = k[j + 1], p3 = P(j + 2);
      const t = (u - p1[0]) / Math.max(1e-6, p2[0] - p1[0]), t2 = t * t, t3 = t2 * t;
      out[i] = 0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3) * D2R; }
    T[g][c] = out; } }
  const cur = (A, u) => { u -= Math.floor(u); const x = u * N, i = x | 0, f = x - i; return A[i] + (A[i + 1] - A[i]) * f; };
  // (a speed's duty read as a warp of the keys' own: its toe-off lands on the keys' toe-off)
  const warp = (u, duty, toe) => { u -= Math.floor(u); return u < duty ? u * toe / duty : toe + (u - duty) * (1 - toe) / (1 - duty); };
  Ga.warp = warp;

  // ------------------------------ the legs' measures (the rig's own: People3D, BODYMESH) ------------------------------
  const MD = G.Esqueleto.HOJE.MED; // (D-1461)
  const LEG = Ga.LEG = { hipX: MD.quadrilX, hipY: MD.quadrilDY, L1: MD.coxa, L2: MD.canela, fz: MD.tornozeloZ, sole: MD.sola, heel: MD.calcanhar, ball: MD.bola, pel: MD.bacia };
  // the sagittal reach of a leg (the pelvis's frame, body units): the ankle, the heel and the ball for hip, knee, ankle angles
  // (the same chain the rig makes: hip → 0.44 → knee → 0.4 (+0.02 forward) → ankle → the sole under it)
  const FK = { ay: 0, az: 0, hy: 0, hz: 0, by: 0, bz: 0 };
  // (a point (0, y, z) of a frame pitched by a: y cos a − z sin a, y sin a + z cos a — the rig's Rx, plus is the toes down)
  function fk(hp, kn, an, pp) {
    const a1 = hp + pp, a2 = a1 + kn, a3 = a2 + an;
    const ky = LEG.hipY * Math.cos(pp) - LEG.L1 * Math.cos(a1), kz = LEG.hipY * Math.sin(pp) - LEG.L1 * Math.sin(a1);
    FK.ay = ky - LEG.L2 * Math.cos(a2) - LEG.fz * Math.sin(a2); FK.az = kz - LEG.L2 * Math.sin(a2) + LEG.fz * Math.cos(a2);
    const c = Math.cos(a3), s = Math.sin(a3); // (the foot's frame: the sole under the ankle, the heel behind it, the ball before)
    FK.hy = FK.ay - LEG.sole * c + LEG.heel * s; FK.hz = FK.az - LEG.sole * s - LEG.heel * c;
    FK.by = FK.ay - LEG.sole * c - LEG.ball * s; FK.bz = FK.az - LEG.sole * s + LEG.ball * c;
    return FK;
  }
  // (the pelvis's own tilt forward: a walk's few degrees, the run's more — the thighs hang from it)
  const pelPitch = (n, w) => lerp(0.03 + 0.01 * Math.min(n, 2.5), 0.1, w);
  Ga.pelPitch = pelPitch;
  Ga.fk = fk;

  // how a stride's hips turn (pel: toward the leg in front), drop (roll) and shift over the standing foot, and how far from the
  // line the body walks on each foot is set (width): the same numbers for the walk's solving and for the pose
  const HIPS = { pel: 0, roll: 0, shift: 0, width: 0 };
  function hipsOf(n, w) {
    HIPS.pel = lerp(0.035 + 0.04 * Math.min(n, 2.2), 0.07 + 0.012 * n, w); HIPS.roll = lerp(0.035 + 0.02 * Math.min(n, 2), 0.04, w);
    HIPS.shift = lerp(clamp(0.032 - 0.007 * n, 0.012, 0.03), 0.012, w); HIPS.width = lerp(0.045, 0.026, w); return HIPS;
  }
  // (the last of a push-off goes over the toes: past half a radian of the heel's rise the ball leaves the ground too and the foot turns
  // on the toes' tips — how far the toes are up from the ground, for a foot pitched by p; L-2860. The rig's feet ask it as well)
  Ga.TOE = 0.065; Ga.toes = p => 0.55 * sstep(0.55, 1.2, p);
  // (no legs go faster than this, m/s — and a stride never sets off from standing at more than a start gives: a place the world changes in
  // one frame — a door, a quay, a hitch of the page — is no speed: whoever it took at the start walked bent for eight seconds, L-2863)
  Ga.TOP = 9; Ga.START = 2.6;

  // ------------------------------ the walk, solved from the ground up ------------------------------
  // (L-2860: the walk was a set of joint curves, scaled — and the leg the rig then drew to the planted foot was another: the supporting
  // knee stayed bent, 27° where a person's is almost straight, because the foot stood too far ahead of the hips and the heel rose
  // late. Here the ground comes first)
  // A table for a speed n and a cadence k times its own: the thigh (to the vertical, minus forward), the knee's bend, the foot's pitch
  // and the hips' height (against standing) round one leg's stride, WN samples from its heel's strike
  const WN = 128, L2E = Math.hypot(LEG.L2, LEG.fz), BEND = Math.atan2(LEG.fz, LEG.L2), LL = LEG.L1 * LEG.L1 + L2E * L2E, L12 = 2 * LEG.L1 * L2E; // (BEND: the ankle is a hair ahead of the shin's line — a leg quite straight reads it)
  const leg2 = g => LL + L12 * Math.cos(g); // (hip to ankle, squared, the knee bent by g)
  // a smooth curve through keys [x, y], monotone between them (no overshoot); s0, s1: its slopes at the ends, where they are known
  function spline(P, s0, s1) {
    const n = P.length, h = [], d = [], m = [];
    for (let i = 0; i < n - 1; i++) { h.push(P[i + 1][0] - P[i][0]); d.push((P[i + 1][1] - P[i][1]) / h[i]); }
    m.push(s0 !== undefined ? s0 : d[0]); for (let i = 1; i < n - 1; i++) { const a = 2 * h[i] + h[i - 1], b = h[i] + 2 * h[i - 1]; m.push(d[i - 1] * d[i] <= 0 ? 0 : (a + b) / (a / d[i - 1] + b / d[i])); } m.push(s1 !== undefined ? s1 : d[n - 2]);
    let i = 0; return x => { while (i > 0 && x < P[i][0]) i--; while (i < n - 2 && x > P[i + 1][0]) i++; const t = clamp((x - P[i][0]) / h[i], 0, 1), t2 = t * t, t3 = t2 * t; return (2 * t3 - 3 * t2 + 1) * P[i][1] + (t3 - 2 * t2 + t) * h[i] * m[i] + (3 * t2 - 2 * t3) * P[i + 1][1] + (t3 - t2) * h[i] * m[i + 1]; };
  }
  // the hips' wave: a constant and NW harmonics of a step, by weighted least squares — its rows gathered (add) into the normal
  // equations, solved into WC
  const NW = 4, NC = 2 * NW + 1, WC = new Float64Array(NC), WR = new Float64Array(NC), BASE = new Float64Array(NC * (NC + 1)), SUM = new Float64Array(NC * (NC + 1));
  function wave(u) { const t = 2 * TAU * u; WR[0] = 1; for (let j = 1; j <= NW; j++) { WR[2 * j - 1] = Math.cos(j * t); WR[2 * j] = Math.sin(j * t); } return WR; }
  const waveAt = u => { wave(u); let v = 0; for (let j = 0; j < NC; j++) v += WC[j] * WR[j]; return v; };
  function add(A, r, y, w) { for (let i = 0; i < NC; i++) { const q = w * r[i], o = i * (NC + 1); for (let j = 0; j < NC; j++) A[o + j] += q * r[j]; A[o + NC] += q * y; } }
  function solveWave(A) {
    const M = NC + 1; for (let i = 0; i < NC; i++) { let p = i; for (let j = i + 1; j < NC; j++) if (Math.abs(A[j * M + i]) > Math.abs(A[p * M + i])) p = j;
      if (p !== i) for (let c = i; c < M; c++) { const t = A[i * M + c]; A[i * M + c] = A[p * M + c]; A[p * M + c] = t; }
      for (let j = 0; j < NC; j++) if (j !== i) { const m = A[j * M + i] / A[i * M + i]; if (m) for (let c = i; c < M; c++) A[j * M + c] -= m * A[i * M + c]; } }
    for (let i = 0; i < NC; i++) WC[i] = A[i * M + NC] / A[i * M + i];
  }
  // (the ankle over its foot, pitched by p: ahead of where the heel struck, AN[0], and above the ground, AN[1])
  const AN = [0, 0]; function ankleOf(p) { const c = Math.cos(p), s = Math.sin(p);
    if (p <= 0) { AN[0] = LEG.sole * s + LEG.heel * c; AN[1] = LEG.sole * c - LEG.heel * s; return; }
    const t = Ga.toes(p); AN[0] = LEG.heel + LEG.ball + LEG.sole * s - LEG.ball * c; AN[1] = LEG.sole * c + LEG.ball * s; if (t) { AN[0] += Ga.TOE * (1 - Math.cos(t)); AN[1] += Ga.TOE * Math.sin(t); } }
  // (the two bones from the hip to an ankle z ahead of it and d under it: the thigh and the knee's bend, as the rig reads them)
  const TB = [0, 0]; function bones(z, d) { const r = Math.min(Math.hypot(z, d), (LEG.L1 + L2E) * 0.9995), g = Math.acos(clamp((r * r - LL) / L12, -1, 1)); TB[0] = -Math.atan2(z, d) - Math.asin(clamp(L2E * Math.sin(g) / r, -1, 1)); TB[1] = g + BEND; }
  function walkTable(n0, kc) {
    const n = clamp(n0, 0.12, 4.2), duty = Ga.dutyWalk(n), T2 = Math.min(1.96, n / (Ga.freq(n, 1, 0) * kc)); // (the stride's length; past the leg's own no table can follow)
    const q = clamp(T2 / 1.406, 0, 1.25), pp = pelPitch(n, 0), { pel, roll, shift, width } = hipsOf(n, 0); // (q: how long the step is, against a free walk's 0.70 m)
    // the foot on the ground: on its heel, flat by a tenth of the stride, its heel rising from a third of it — a fifth of a right angle
    // when the other strikes, two thirds and more when it leaves —, all of it less in a short step
    const p0 = -(4 + 14.5 * q) * D2R, pit = spline([[0, p0], [0.05, p0 * 0.36], [0.1, 0], [0.41 - 0.075 * q, 0], [0.5, (2 + 14 * q) * D2R], [duty, (38 + 30 * q) * D2R]], -14 * p0);
    // the knee it would have: near straight at the strike, giving as it takes the weight, near straight again until the other strikes,
    // folding to leave
    const give = (2.5 + 6.5 * Math.min(q, 1.2)) * D2R, bend = spline([[0, 5.8 * D2R], [0.13, 5.8 * D2R + give], [0.3, 8 * D2R], [0.4, 5.8 * D2R], [0.5, 9 * D2R], [duty, (20 + 15 * q) * D2R]], give * 11);
    // (its hip: ahead of the pelvis's middle by the hips' turn, higher or lower by their drop, a little to the side of its foot)
    const hz = u => LEG.hipX * Math.sin(pel * Math.cos(TAU * u)) + LEG.hipY * Math.sin(pp), hy = u => LEG.hipX * Math.sin(roll * Math.sin(TAU * (u + 0.1))) + LEG.hipY * Math.cos(pp), hx = u => LEG.hipX + shift * Math.sin(TAU * u) - width;
    // (how high the pelvis is over a leg bent by g at u, its foot pitched by p, its heel struck xf ahead)
    const over = (u, xf, p, g) => { ankleOf(p); const z = xf - T2 * u + AN[0] - hz(u), x = hx(u), r2 = leg2(g) - z * z - x * x; return r2 > 0 ? AN[1] + Math.sqrt(r2) - hy(u) : 0; };
    // where the heel strikes: there the leg in front and the leg behind ask the same height of the hips
    let lo = -0.1, hi = 0.7; const p5 = pit(0.5), g5 = bend(0.5), g0 = bend(0); for (let i = 0; i < 14; i++) { const m = (lo + hi) / 2; if (over(0, m, p0, g0) > over(0.5, m, p5, g5)) lo = m; else hi = m; } const xf = (lo + hi) / 2;
    // the hips' height: a smooth wave twice a stride, as near as it can to what the leg under it asks — the straighter the leg, the more
    // a millimetre bends it —, never above what a leg reaches: where it would be, it is asked harder
    const S = []; BASE.fill(0);
    for (let i = 0; i <= WN * duty; i += 2) { const u = i / WN, p = pit(u), g = bend(u), y = over(u, xf, p, g); if (!(y > 0)) continue; const w = (u > 0.5 ? 0.2 : 1) / (0.012 + 0.21 * Math.sin(g)) ** 2; add(BASE, wave(u), Math.min(y, LEG.pel), w); S.push([u, Math.min(over(u, xf, p, 0.1), LEG.pel), w * 4, 0]); }
    for (let j = 1; j <= NW; j++) for (let k = 0; k < 2; k++) { const i = 2 * j - 1 + k; BASE[i * (NC + 1) + i] += S.length * 2 * j ** 4; } // (no more of the quick ones than it needs)
    for (let it = 0, any = 1; it < 7 && any; it++) { any = 0; SUM.set(BASE); for (const o of S) if (o[3]) add(SUM, wave(o[0]), o[1] - 4e-4, o[3]); solveWave(SUM); for (const o of S) if (waveAt(o[0]) - o[1] > 2e-4) { o[3] = (o[3] || o[2]) * 2.5; any = 1; } }
    let down = 0; for (const o of S) down = Math.max(down, waveAt(o[0]) - o[1]);
    const t = { th: new Float32Array(WN + 1), kn: new Float32Array(WN + 1), pit: new Float32Array(WN + 1), up: new Float32Array(WN + 1) }, H = new Float32Array(WN + 1);
    for (let i = 0; i <= WN; i++) { H[i] = i <= WN / 2 ? clamp(waveAt(i / WN) - down, 0.55, LEG.pel) : H[i - WN / 2]; t.up[i] = H[i] - LEG.pel; }
    // the stance: the foot rolls as the leg over it asks — on the heel, coming down as the knee gives; on the ball, the heel rising just
    // as far as the knee stays its own — and by the last of the push-off as the stride has it; then the two bones from the hip to the ankle
    const nd = WN * duty | 0; let last = p0;
    for (let i = 0; i <= nd + 1; i++) {
      const u = Math.min(i / WN, duty), h = i > nd ? H[nd] + (H[nd + 1] - H[nd]) * (duty * WN - nd) : H[i]; let p = pit(u);
      if (i && (u < 0.12 || u > 0.27)) { const y = h; let a = u < 0.12 ? p0 : 0, b = u < 0.12 ? 0 : 1.2; const g = bend(u); if (u < 0.12 ? over(u, xf, 0, g) > y : over(u, xf, 0, g) >= y) a = b = 0; else for (let it = 0; it < 9; it++) { const m = (a + b) / 2; if ((over(u, xf, m, g) > y) === (u > 0.2)) b = m; else a = m; }
        p = lerp((a + b) / 2, p, u < 0.12 ? 0 : sstep(0.47, 0.57, u)); }
      if (i <= nd) t.pit[i] = last = Math.max(last, p); else { last = p; }
      ankleOf(last); bones(xf - T2 * u + AN[0] - hz(u), Math.hypot(h + hy(u) - AN[1], hx(u))); if (i <= nd) { t.th[i] = TB[0]; t.kn[i] = TB[1]; }
    }
    // the swing: from the push-off's angles, as they were moving, through a free leg's — the thigh forward and held there, the knee folded
    // and let straight, the toes lifted — to the strike's
    const e = duty - nd / WN + 1e-4, th1 = TB[0], kn1 = TB[1], at1 = x => duty + x * (1 - duty), j = e > 0.4 / WN ? nd : nd - 1, de = duty - j / WN;
    const vT = (th1 - t.th[j]) / de, vK = (kn1 - t.kn[j]) / de, vP = (last - t.pit[j]) / de, fold = (50 + 13 * Math.min(q, 1.3)) * D2R, fwd = t.th[0] - (2 + 2.5 * q) * D2R;
    const thS = spline([[duty, th1], [at1(0.21), lerp(th1, fwd, 0.51)], [at1(0.47), lerp(th1, fwd, 0.87)], [at1(0.68), fwd], [at1(0.88), lerp(fwd, t.th[0], 0.3)], [1, t.th[0]]], vT);
    const knS = spline([[duty, kn1], [at1(0.25), Math.max(fold, kn1 + 0.1)], [at1(0.47), fold * 0.87], [at1(0.63), fold * 0.57], [at1(0.76), fold * 0.27], [at1(0.88), 9.5 * D2R], [1, t.kn[0]]], vK, 0);
    const piS = spline([[duty, last], [at1(0.2), lerp(last, p0, 0.25)], [at1(0.46), lerp(last, p0, 0.64)], [at1(0.64), lerp(last, p0, 0.88)], [at1(0.85), p0 * 1.06], [1, p0]], 0.3 * vP, 0);
    // (and clear of the ground, two fingers through the middle of the swing, the heel coming down only at the end: what a short step's
    // curves leave short, the ankle is raised — the two bones to it again)
    const lift = new Float32Array(WN + 1);
    for (let i = nd + 1; i < WN; i++) {
      const u = i / WN, a = t.th[i] = thS(u), k = t.kn[i] = knS(u), p = t.pit[i] = piS(u), x = (u - duty) / (1 - duty), c = Math.cos(p), sn = Math.sin(p);
      const y = H[i] + hy(u) - LEG.L1 * Math.cos(a) - LEG.L2 * Math.cos(a + k) - LEG.fz * Math.sin(a + k); lift[i] = Math.max(0, 0.02 * sstep(0.1, 0.4, x) * (1 - sstep(0.72, 1, x)) - Math.min(y - LEG.sole * c + LEG.heel * sn, y - LEG.sole * c - LEG.ball * sn));
    }
    for (let i = nd + 1; i < WN; i++) { let d = 0; for (let k = -4; k <= 4; k++) d += lift[clamp(i + k, 0, WN)] * (5 - Math.abs(k)) / 25; if (d < 2e-4) continue;
      const a = t.th[i], b = a + t.kn[i]; bones(-LEG.L1 * Math.sin(a) - LEG.L2 * Math.sin(b) + LEG.fz * Math.cos(b), LEG.L1 * Math.cos(a) + LEG.L2 * Math.cos(b) + LEG.fz * Math.sin(b) - d); t.th[i] = TB[0]; t.kn[i] = TB[1]; }
    t.th[WN] = t.th[0]; t.kn[WN] = t.kn[0]; t.pit[WN] = t.pit[0]; return t;
  }
  Ga.walkTable = walkTable;
  // (a table every 10 cm/s and every twentieth of the cadence, made once; between them, their mean. A table takes a third of a
  // millisecond: a frame makes a dozen at most — Ga.quota, the people's drawing sets it — and one past it goes by the nearest made)
  Ga.quota = Infinity;
  function tableOf(a, b) {
    const key = a + b * 100; let t = WALK.get(key); if (t) return t;
    if (Ga.quota <= 0) for (let d = 1; d < 9; d++) if ((t = WALK.get(key - d * 100) || WALK.get(key + d * 100) || WALK.get(key - d) || WALK.get(key + d))) return t;
    Ga.quota--; t = walkTable(a / NQ, b / KQ); WALK.set(key, t); return t;
  }
  const WALK = new Map(), NQ = 10, KQ = 20, WT = { t: [null, null, null, null], w: [0, 0, 0, 0] };
  function walkOf(n, kc) {
    const x = clamp(n, 0, 4.2) * NQ, i = Math.min(x | 0, 4.2 * NQ - 1 | 0), fx = clamp(x - i, 0, 1), y = kc * KQ, j = Math.floor(y + 1e-6), fy = Math.max(0, y - j);
    for (let c = 0; c < 4; c++) { const w = WT.w[c] = (c & 1 ? fx : 1 - fx) * (c & 2 ? fy : 1 - fy); if (w < 1e-4) { WT.t[c] = null; continue; } WT.t[c] = tableOf(i + (c & 1), j + (c >> 1)); }
    return WT;
  }
  const read = (W, ch, u) => { u -= Math.floor(u); const x = u * WN, i = x | 0, f = x - i; let v = 0; for (let c = 0; c < 4; c++) { const t = W.t[c]; if (t) { const A = t[ch]; v += W.w[c] * (A[i] + (A[i + 1] - A[i]) * f); } } return v; };

  // ------------------------------ the run's own scale ------------------------------
  // (how much of the keys' hip swing a speed needs: the foot standing on the ground travels under the body from the heel's
  // strike to the ball's push-off — the body must go, meanwhile, from over the one to over the other: v · duty / f)
  // (the hip's swing forward is not the stance's reach: the run's long stance needs the thigh far back and well forward at the strike,
  // but the swing's own peak in between is held to what people swing a thigh to, ~60°)
  const hipScale = (A, q) => { if (A <= 1.36) return A; const t = sstep(K.run.toe, K.run.toe + 0.12, q) * (1 - sstep(0.88, 1, q)); return lerp(A, 1.36, t); };
  // (the knee's swing folds more as the speed grows; the knee on the ground stays a spring of ~40°, whatever the speed)
  const kneeScale = (n, q) => lerp(clamp(0.92 + 0.03 * n, 0.95, 1.05), clamp(66 + 10 * n, 84, 118) / 104, sstep(K.run.toe - 0.06, K.run.toe + 0.08, q));
  const footScale = A => clamp(0.7 + 0.3 * A, 0.7, 1.15);
  function travel(A, n) {
    const C = T.run, toe = K.run.toe, pp = pelPitch(n, 1);
    const at = (u, heel) => { const hp = cur(C.hip, u) * A, kn = cur(C.knee, u) * kneeScale(n, u), pit = cur(C.foot, u) * footScale(A); fk(hp, kn, pit - hp - kn - pp, pp); return heel ? FK.hz : FK.bz; };
    return at(0, true) - at(toe, false) + LEG.heel + LEG.ball;
  }
  // the hip swing for normalized speed n (cached by 1 cm/s) at a cadence k times the speed's own (22c, D-595: the elder's, the
  // cold's quicker short steps; 1 the speed's own — the stride is what the speed and that cadence leave, the foot still under it)
  const AMP = new Map(); function amp(n, k) {
    const key = Math.round(n * 100) + (k === 1 ? 0 : Math.round(k * 50) * 100000); let A = AMP.get(key); if (A !== undefined) return A;
    const need = Math.max(0, n) * Ga.duty(n, 1, 1) / (Ga.freq(n, 1, 1) * k);
    let lo = 0, hi = 2.2; for (let i = 0; i < 30; i++) { const m = (lo + hi) / 2; if (travel(m, n) < need) lo = m; else hi = m; }
    A = (lo + hi) / 2; if (AMP.size > 2000) AMP.clear(); AMP.set(key, A); return A;
  }
  // the run's hips: in each moment of the stride as high as the leg on the ground, bent as its curve bends it, lets them be — no higher
  // than standing —; in the flight, an arc from the push-off to the next strike. A table a speed (the bend below standing: ≤ 0), made once
  const HT = new Map(), NH = 64;
  function heightTable(n, kc) {
    const C = T.run, A = amp(n, kc), fs = footScale(A), duty = Ga.duty(n, 1, 1), pp = pelPitch(n, 1);
    const need = new Float32Array(NH), has = new Uint8Array(NH), out = new Float32Array(NH + 1);
    for (let i = 0; i < NH; i++) {
      const u = i / NH; let lo = -1e9;
      for (let k = 0; k < 2; k++) {
        const uu = (u + k * 0.5) % 1; if (uu >= duty) continue;
        const q = warp(uu, duty, K.run.toe), hp = cur(C.hip, q) * hipScale(A, q), kn = cur(C.knee, q) * kneeScale(n, q), pit = cur(C.foot, q) * fs; has[i] = 1;
        fk(hp, kn, pit - hp - kn - pp, pp); lo = Math.max(lo, Math.min(FK.hy, FK.by - Ga.TOE * Math.sin(Ga.toes(pit)))); // (over the toes at the push-off)
      }
      need[i] = has[i] ? Math.min(0, -(LEG.pel + lo)) : 0;
    }
    // (no foot on the ground: an arc from the push-off's height to the next strike's, rising over it as a leap does)
    for (let i = 0; i < NH; i++) if (!has[i]) {
      let a = i, b = i; while (!has[(a + NH - 1) % NH] && a > i - NH) a--; while (!has[(b + 1) % NH] && b < i + NH) b++;
      const ha = need[(a - 1 + NH) % NH], hb = need[(b + 1) % NH], t = (i - a + 1) / (b - a + 2), fl = (b - a + 1) / NH / (Ga.freq(n, 1, 1) * kc);
      need[i] = Math.min(0, lerp(ha, hb, t) + 0.5 * 9.8 * fl * fl * t * (1 - t) * 0.5);
    }
    for (let i = 0; i < NH; i++) { let v = 0; for (let d = -2; d <= 2; d++) v += need[(i + d + NH) % NH] * [0.1, 0.2, 0.4, 0.2, 0.1][d + 2]; out[i] = v; }
    out[NH] = out[0]; return out;
  }
  // ------------------------------ the hips' height ------------------------------
  // in a stride of gait g ('walk', 'run') at speed n, phase u and a cadence k times its own: below standing (≤ 0)
  const cadK = k => (k > 0 ? Math.round(k * 50) / 50 : 1);
  Ga.height = function (g, n, u, k) {
    if (g === 'walk') return read(walkOf(n, k > 0 ? k : 1), 'up', u); k = cadK(k);
    const key = Math.round(n * 20) + (k === 1 ? 0 : Math.round(k * 50) * 10000); let t = HT.get(key); if (!t) { t = heightTable(Math.round(n * 20) / 20, k); if (HT.size > 400) HT.clear(); HT.set(key, t); }
    u -= Math.floor(u); const x = u * NH, i = x | 0, f = x - i; return t[i] + (t[i + 1] - t[i]) * f;
  };

  // ------------------------------ the pose of a stride ------------------------------
  // writes into `out` (a pose: People3D's POSE0 fields) the legs, the hips, the trunk, the arms and the head of a stride at
  // phase u, speed v (m/s), size s, the run's weight w (0..1, blended phase to phase); o: { lean, arms } extra (a load's
  // stillness of the arms: 0..1 of the swing kept; 22c, D-595: cad, the cadence a k times the speed's own — the steps shorter and
  // quicker, the stride the speed leaves at it —, and wide, metres more between the steps). Each leg's stance (stL, stR: 1 standing on it), its pitch to the ground
  // (pitL, pitR), how far its swing has come (swL, swR: 0 at the push-off .. 1 at the strike; −1 standing) for the rig's feet
  Ga.pose = function (out, u, v, s, w, o) {
    s = s || 1; w = clamp(w || 0, 0, 1); const n = Math.max(0, v) / Math.sqrt(s);
    const dW = Ga.dutyWalk(n), dR = Ga.dutyRun(n), duty = lerp(dW, dR, w);
    const kw = Ga.cad(o), kc = cadK(kw), AR = w > 0 ? amp(n, kc) : 0, W = w < 1 ? walkOf(n, kw) : null;
    const c1 = Math.cos(TAU * u), s1 = Math.sin(TAU * u);
    // (the hips: as high as the standing leg lets them; turning forward with the leg that swings forward; dropping on the side of
    // the swing; over the standing foot)
    const hW = w < 1 ? read(W, 'up', u) : 0, hR = w > 0 ? Ga.height('run', n, u, kc) : 0; const hips = hipsOf(n, w);
    out.bob = lerp(hW, hR, w);
    out.pelY = -hips.pel * c1; out.pelR = hips.roll * Math.sin(TAU * (u + 0.1)); out.shift = hips.shift * s1;
    out.pelP = pelPitch(n, w); out.rel = lerp(0.33, 0.5, w); // (the share of the swing in which the foot leaves its push-off's place)
    out.esw = w > 0.5 ? 0.93 : lerp(0.74, 0.9, clamp((n - 0.6) / 0.6, 0, 1)); // (how late in its swing a heel that meets the ground is a strike: a walk's near its end — a slow one's earlier, its short swing down sooner —; a run strikes on its stance)
    const pp = out.pelP, pw = w < 1 ? pelPitch(n, 0) : 0, width = hips.width + ((o && o.wide) || 0);
    for (let k = 0; k < 2; k++) {
      const uk = u + k * 0.5; let hp = 0, kn = 0, pit = 0;
      // (each gait on its own duty — their curves blended, phase to phase: a walk becoming a run never jumps its legs)
      if (w < 1) { hp = read(W, 'th', uk) - pw; kn = read(W, 'kn', uk); pit = read(W, 'pit', uk); }
      if (w > 0) { const q = warp(uk, dR, K.run.toe), C = T.run; hp = lerp(hp, cur(C.hip, q) * hipScale(AR, q), w); kn = lerp(kn, cur(C.knee, q) * kneeScale(n, q), w); pit = lerp(pit, cur(C.foot, q) * footScale(AR), w); }
      const uu = uk - Math.floor(uk), st = uu < duty ? 1 : 0, sw = st ? -1 : (uu - duty) / (1 - duty);
      // (the feet a little toed out, and set in toward the line the body walks on: the steps 9 cm apart walking, 5 running — the
      // hips are 19 cm apart; the leg turned in at the hip by what the hips' own shift and drop do not already do, the swing
      // leg a touch wider as it passes the other)
      const sd = k ? -1 : 1, off = sd * (width + (st ? 0 : 0.012 * Math.sin(Math.PI * sw))) - (out.shift + sd * LEG.hipX), roll = Math.asin(clamp(off / MD.perna, -0.35, 0.35));
      const ad = -sd * (roll - out.pelR);
      if (k) { out.hipR = hp; out.knR = kn; out.anR = pit - hp - kn - pp; out.stR = st; out.pitR = pit; out.swR = sw; out.pgR = st ? uu / duty : -1; out.adR = ad; out.hyR = -out.pelY; out.tyR = -0.07; }
      // (the leg's swing turned against the hips' own turn: it swings the way the body goes; the foot a little toed out, turned
      // about the thigh's own length)
      else { out.hipL = hp; out.knL = kn; out.anL = pit - hp - kn - pp; out.stL = st; out.pitL = pit; out.swL = sw; out.pgL = st ? uu / duty : -1; out.adL = ad; out.hyL = -out.pelY; out.tyL = 0.07; }
    }
    out.sway = 0; out.twist = 0; out.crouch = 0;
    // (the trunk: near upright over the hips, a hair forward with the speed, more in the run; the head kept level and still over it)
    const lean = lerp(0.008 + 0.014 * n, 0.12 + 0.025 * n, w) + ((o && o.lean) || 0);
    out.lean = lean + lerp(0.008, 0.02, w) * Math.cos(TAU * 2 * (u - 0.05));
    out.neck = -lean * 0.75 + 0.05;
    // (the arms against the legs, a beat behind, swinging more as the speed grows; the elbow never still — opening as the arm goes back,
    // bending as it comes forward, deepest a moment after the shoulder's own reach —, the hand half closed; the run's elbows bent near
    // a right angle, pumping, the hands toward the middle; who swings the arms wide swings them from the shoulder, the elbow bent no
    // more than anyone's: or the hand goes out before the body as if to take something)
    const kA = o && o.arms !== undefined ? o.arms : 1;
    const aw = lerp(0.1 + 0.155 * Math.min(n, 2.4), 0.45 + 0.05 * Math.min(n, 6), w) * kA, ab = lerp(0.11, 0.2, w);
    const aL = Math.cos(TAU * (u - 0.5 - 0.04)), aR = Math.cos(TAU * (u - 0.04));
    out.shLp = -aL * aw + ab; out.shRp = -aR * aw + ab;
    out.shLr = lerp(0.09, 0.08 - 0.06 * Math.max(0, aL), w); out.shRr = -lerp(0.09, 0.08 - 0.06 * Math.max(0, aR), w);
    const eW = 0.2 + 0.06 * n, eF = 0.3 * Math.min(n, 2.2) / 1.4 * Math.min(kA, 1), bL = Math.pow(0.5 + 0.5 * Math.cos(TAU * (u - 0.61)), 1.4), bR = Math.pow(0.5 + 0.5 * Math.cos(TAU * (u - 0.11)), 1.4);
    out.elL = lerp(eW + eF * bL, 1.4 + 0.25 * Math.max(0, aL) - 0.1 * Math.max(0, -aL), w);
    out.elR = lerp(eW + eF * bR, 1.4 + 0.25 * Math.max(0, aR) - 0.1 * Math.max(0, -aR), w);
    out.grip = lerp(0.35, 0.6, w); out.breath = Math.sin(TAU * u) * lerp(0.4, 1, w);
    return out;
  };
  // (the cadence a stride's options ask, as a factor of the speed's own — between 0.8 and 1.3: the animator advances the phase by it)
  Ga.cad = o => (o && o.cad > 0 ? clamp(o.cad, 0.8, 1.3) : 1);
  // (the phase at which a leg's swing begins: to start walking with that leg — 0 the left, 1 the right)
  Ga.startPhase = (k, v, s, w) => { const d = Ga.duty(v || 0.8, s, w || 0); return (d + (k ? 0.5 : 0)) % 1; };
})(window.G);
