'use strict';
// ============================================================
//  Tradutor: today's gestures on the new body (patch G, contract
//  4.1, 4.7, 6.4 and 6.6; D-1463). A clip and a pose of today are
//  scalar channels of forty-five bones; here they become a pose of
//  the ninety-six (js/esqueleto.js), in quaternions.
//   · Tr.pose(pose, corpo, P): a frame — the channels the animator
//     mixed, and what the rig wants of the hands and the feet
//     (L.quer: the goals, never its answer) — into P;
//   · Tr.clipe(def): a clip whole — its turns sampled on its own
//     time, what it holds, and its CONTACTS as points, not angles;
//   · Tr.toca(c, u, w, P, corpo): that clip played into a pose.
//  On today's body (Tr.corpo({ hoje: true })) the answer is today's
//  pose, to the millimetre: qa/visual/tradutor.js proves it clip by
//  clip against the rig itself, which this file never calls. On the
//  new body — narrower shoulders, other lengths — an angle no longer
//  takes the hand where it went: the hand keeps its place on the skin
//  it touched (the lip, the forehead, the hip: E.MARCOS), on the
//  other hand, on the thing, on the ground or where the blow lands,
//  and the arm is solved again to it, its elbow as near the clip's
//  own as it can be.
//  Pure: no world, no chance, no three.js, no DOM.
// ============================================================
(function (G) {
  const E = G.Esqueleto, { mul, mulInv, invMul, gira, parte, euler } = E.Q, I = E.I, N = E.N, H = E.HOJE.MED; const Tr = G.Tradutor = {};
  const cl = (x, a, b) => (x < a ? a : x > b ? b : x), sm = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, HALF = Math.PI / 2;
  const f64 = n => new Float64Array(n);
  // the optional channels of the new clips (contract 4.7), in the clip's own units (degrees; mao and maoL 0..1): the right hand's hold and
  // the left one's, how far each forearm is turned, the right wrist's bend, each shoulder's shrug, the back's curl. A clip of today has none
  Tr.OPC = ['mao', 'maoL', 'pronL', 'pronR', 'pulso', 'clavL', 'clavR', 'espinha'];

  // ------------------------------ a body ------------------------------
  // o: { hoje, prop, eixos, s, x, y, z, yaw (as the rig's: 0 looks along +x), chao, gnd, quer, off, golpe, boca, livre, fem } → the joints of this person and where it stands.
  // hoje: today's body (the old joints, the shoulders 47 cm apart); else the new one, of the axes given
  Tr.corpo = function (o, c) {
    o = o || {}; c = c || {}; const pr = o.prop || null, J = c.J = E.juntas(o.hoje ? { hoje: true, prop: pr } : pr || o.eixos ? Object.assign({ prop: pr }, o.eixos) : null, c.J);
    c.hoje = !!o.hoje; c.prop = J.prop || { cabeca: 1, perna: 1, braco: 1, tronco: 1 }; c.med = J.med; c.s = o.s > 0 ? o.s : 1; c.x = o.x || 0; c.y = o.y || 0; c.z = o.z || 0; c.yaw = o.yaw === undefined ? HALF : o.yaw; c.chao = o.chao; c.gnd = o.gnd || null; c.quer = o.quer || null; c.off = o.off || null; c.golpe = o.golpe || null; c.boca = o.boca || null; c.livre = !!o.livre; c.fem = !!o.fem; // (all of it, each time: a record used again keeps nothing of who had it)
    // (today's twin of this person: where the clip's hands go on the body it was made for)
    c.velho = c.hoje ? null : Tr.corpo({ hoje: true, prop: pr || (o.eixos ? E.HOJE.proporcao(o.eixos.idade === undefined ? 30 : o.eixos.idade) : null), s: 1 }, c.velho || {}); return c;
  };
  const chaoDe = (c, X, Z) => { const g = c.gnd ? c.gnd(X, Z) : undefined; return Number.isFinite(g) ? g : c.chao; };

  // ------------------------------ the channels into turns ------------------------------
  const A = f64(4), B = f64(4), C = f64(4), D = f64(4), V = f64(3), U = f64(3), W = f64(3);
  const poe = (P, i, q) => { const o = i * 4; P.q[o] = q[0]; P.q[o + 1] = q[1]; P.q[o + 2] = q[2]; P.q[o + 3] = q[3]; };
  // how the back's bend is shared by the spine, and the head's by the neck: [bow, turn, tilt] of the lumbar and of the lower chest (the rest the
  // upper one's): the bow more in the loins, the turn more in the ribs. (Today's body bends at one joint: half and half there, as its skin asks)
  const ESPINHA = [[0.45, 0.12, 0.35], [0.3, 0.38, 0.35]], ESP_HOJE = [[0.5, 0.5, 0.5], [0.25, 0.25, 0.25]], NUCA = [0.5, 0.2];
  // the hand closed by g (0 the hand at rest, 1 a fist): the three bones of a finger, from straight. (Today's: one bone, one turn)
  const PUNHO = [1.1, 1.45, 0.85], DEDOS = ['E', 'D'].map(e => [1, 2, 3].map(j => ['indicador', 'medio', 'anelar', 'minimo'].map(n => I[n + j + e]))), POLEGAR = ['E', 'D'].map(e => I['polegar1' + e]), RETOS = ['E', 'D'].map(e => ['polegar2', 'polegar3', 'palma'].map(n => I[n + e])), RETO = [0, 0, 0, 1];
  function mao(P, c, k, g) {
    const sd = k ? -1 : 1, cu = E.MED.curva; for (let j = 0; j < 3; j++) { euler(A, 0, 0, 0, -sd * (c.hoje ? (j ? 0 : g * 0.95) : cu[j] + (PUNHO[j] - cu[j]) * g)); for (const i of DEDOS[k][j]) poe(P, i, A); }
    euler(A, 0, 0, -sd * g * 0.55, -sd * g * 0.25); poe(P, POLEGAR[k], A); for (const i of RETOS[k]) poe(P, i, RETO);
  }
  // (how closed a hand is: the new clips' own word for it, where there is one — on the new body —, or today's grip)
  const pega = (p, c, k) => { const n = c.hoje ? undefined : k ? p.mao : p.maoL; return n !== undefined ? n : k ? p.grip || 0 : p.gripL || p.grip || 0; };
  // the hips above the ground, body units: on today's body as the rig has them; on the new one the knees bent as much (the same share of
  // the leg's length), and the height of today's where the body sits — the seat is the world's
  function altura(pose, c) {
    const h0 = H.bacia - (pose.crouch || 0) * H.bacia + (pose.bob || 0), pk = c.prop.perna; if (c.hoje) return h0 * pk;
    const m = c.med, r = (h0 + H.quadrilDY - H.tornozelo) / H.perna, h1 = m.bacia - m.quadrilY + m.tornozelo + (m.coxa + m.canela) * r, seat = sm(0.9, 1.3, Math.min(-(pose.hipL || 0), -(pose.hipR || 0)));
    return (h1 + (h0 - h1) * seat) * pk;
  }
  const EIXO = [0, 0, 0];
  // (the whole body from the channels alone: the feet and the hands where the angles put them. br: the rig's own arms for what is held)
  function veste(pose, c, P, br, fecha, rxCoisa) {
    E.repouso(P); P.incl = 0; const s = c.s, deit = pose.lie > 0.01 ? pose.lie : 0; P.s = s; P.x = c.x; P.y = c.y; P.z = c.z; P.yaw = HALF - c.yaw; P.folego = pose.breath || 0;
    if (deit) { const a = (pose.prone ? 1 : -1) * deit * HALF, b = -c.med.bacia * s * deit; const q = euler(f64(4), 0, a, 0, 0); P.tomba = { q, x: 0, y: 0.16 * s * deit + b * Math.cos(a), z: b * Math.sin(a) }; }
    const pel = pose.pelY || 0, prl = pose.pelR || 0, tw = pose.twist || 0, sw = pose.sway || 0;
    P.v[0] = pose.shift || 0; P.v[1] = altura(pose, c) - c.J[1]; euler(A, 0, pose.pelP || 0, tw * 0.3 + pel, sw + prl); poe(P, I.bacia, A);
    // (the back: the whole turn of the chest in the hips is today's; the spine shares it)
    EIXO[0] = (pose.lean || 0) + (pose.espinha || 0); EIXO[1] = tw * 0.7 - pel * 1.7; EIXO[2] = -sw * 0.6 - prl * 0.8 + (pose.tilt || 0); const S = c.hoje ? ESP_HOJE : ESPINHA;
    euler(C, 0, EIXO[0], EIXO[1], EIXO[2]); euler(A, 0, EIXO[0] * S[0][0], EIXO[1] * S[0][1], EIXO[2] * S[0][2]); poe(P, I.lombar, A); euler(B, 0, EIXO[0] * S[1][0], EIXO[1] * S[1][1], EIXO[2] * S[1][2]); poe(P, I.dorso, B); mul(D, 0, A, 0, B, 0); invMul(A, 0, D, 0, C, 0); poe(P, I.peito, A);
    const nx = pose.neck || 0, ny = (pose.lookY || 0) - (tw - pel * 0.7) * 0.85, nz = pose.headR || 0; euler(C, 0, nx, ny, nz);
    euler(A, 0, nx * NUCA[0], ny * NUCA[0], nz * NUCA[0]); poe(P, I.pescoco1, A); const n2 = NUCA[1]; euler(B, 0, nx * n2, ny * n2, nz * n2); poe(P, I.pescoco2, B); mul(D, 0, A, 0, B, 0); invMul(A, 0, D, 0, C, 0); poe(P, I.cabeca, A);
    P.clavL = pose.clavL || 0; P.clavR = pose.clavR || 0;
    for (let k = 0; k < 2; k++) {
      const sd = k ? -1 : 1, b = br && br[k], sp = b ? b.sp : (k ? pose.shRp : pose.shLp) || 0, sr = b ? b.sr : (k ? pose.shRr : pose.shLr) || 0, el = b ? b.el : (k ? pose.elR : pose.elL) || 0;
      euler(A, 0, sp, (k ? pose.shRy : pose.shLy) || 0, sr + sd * (b ? b.abre : 0.05)); poe(P, I.bracoE + k, A); if (c.hoje) P.v[(I.bracoE + k) * 3 + 2] = cl(-sp, -1, 1) * H.ombroZ;
      euler(A, 0, -el, 0, 0); poe(P, I.antebracoE + k, A);
      euler(A, 0, (k ? pose.pulso : pose.wristL) || 0, sd * ((k ? pose.pronR : pose.pronL) || 0), 0); poe(P, I.maoE + k, A);
      mao(P, c, k, fecha ? fecha[k] : pega(pose, c, k));
      const hp = (k ? pose.hipR : pose.hipL) || 0, kn = (k ? pose.knR : pose.knL) || 0, an = (k ? pose.anR : pose.anL) || 0, ty = (k ? pose.tyR : pose.tyL) || 0;
      euler(A, 0, hp, (k ? pose.hyR : pose.hyL) || 0, (k ? 1 : -1) * ((k ? pose.adR : pose.adL) || 0)); if (ty) { euler(B, 0, 0, ty, 0); mul(C, 0, A, 0, B, 0); poe(P, I.coxaE + k, C); } else poe(P, I.coxaE + k, A);
      euler(A, 0, kn, 0, 0); poe(P, I.canelaE + k, A); poeP(P, k, an, -Math.max(0, an) * 0.8); P.perna[k * 2] = hp; P.perna[k * 2 + 1] = kn;
    }
    euler(A, 0, HALF + (rxCoisa !== undefined ? rxCoisa : pose.tool ? pose.wrist || 0 : 0), 0, 0); poe(P, I.coisaD, A); euler(A, 0, HALF, 0, 0); poe(P, I.coisaE, A);
    return P;
  }
  // the hips' part of a bow: the pelvis tips forward by a under the back and over the legs, which keep their own turns — a back that bends at three
  // joints would leave the shoulders behind where today's, bent at one, has them. (Undone first, where it was already tipped)
  const CURVA = 0.4; function inclina(P, a) { const d = a - (P.incl || 0); if (Math.abs(d) < 1e-6) return; P.incl = a; euler(A, 0, d, 0, 0); mul(B, 0, P.q, 0, A, 0); poe(P, 0, B); for (const i of [I.lombar, I.coxaE, I.coxaD]) { invMul(B, 0, A, 0, P.q, i * 4); poe(P, i, B); } }
  const quanto = (c, pose) => (c.hoje ? 0 : cl((pose.lean || 0) * CURVA, -0.15, 0.6) * (1 - sm(0.9, 1.3, Math.min(-(pose.hipL || 0), -(pose.hipR || 0)))) * (pose.lie > 0.01 ? 1 - Math.min(1, pose.lie) : 1));
  // (a foot's turn at the ankle and its toes')
  function poeP(P, k, an, toe) { euler(B, 0, an, 0, 0); poe(P, I.peE + k, B); euler(B, 0, toe, 0, 0); poe(P, I.pontaE + k, B); poe(P, I.dedaoE + k, B); P.pe[k] = an; }
  Tr.poseVazia = () => { const P = E.pose(); P.perna = f64(4); P.pe = f64(2); return P; };

  // (what hangs from a limb, for who moves only it: the arm to the hand, the arm whole, the leg whole and from the thigh down, the foot, the trunk above the hips)
  const lados = (a, b) => [0, 1].map(k => E.abaixo(I[a] + k, b === undefined ? undefined : I[b] + k)), BRACO = lados('claviculaE', 'maoE'), BRACOS = lados('claviculaE'), COXA = lados('coxaE'), PE = lados('peE'), QUADRIL = lados('quadrilE'), TRONCO = E.abaixo(I.lombar), PANOS = Int16Array.from([80, 81, 82, 83, 84, 85]), MEDE = Int16Array.from([...E.abaixo(0).filter(i => i <= I.maoD), I.coisaE, I.coisaD, ...lados('coxaE').flatMap(x => [...x])].filter((x, i, a) => a.indexOf(x) === i).sort((a, b) => a - b)); // (MEDE: all but the fingers, the face and the cloth: what a measure of today's body reads)
  const andaPerna = (P, c, k) => { E.ajudaPerna(P, k); E.anda(P, c.J, QUADRIL[k]); E.anda(P, c.J, COXA[k]); }, levanta = (P, d) => { const l = P.l; for (let i = 1; i < 288; i += 3) l[i] += d; }; // (levanta: the whole body up, nothing else)

  // ------------------------------ the legs to the ground ------------------------------
  // (a point of the world in a frame of P: turned back and brought to body units)
  const QI = f64(4); const naBase = (o, P, i, x, y, z, ox, oy, oz) => { const j = i * 4; QI[0] = -P.g[j]; QI[1] = -P.g[j + 1]; QI[2] = -P.g[j + 2]; QI[3] = P.g[j + 3]; return gira(o, 0, QI, 0, (x - ox) / P.s, (y - oy) / P.s, (z - oz) / P.s); };
  const vira = (o, P, i, x, y, z) => { gira(o, 0, P.g, i * 4, x, y, z); return o; }; // (a direction of a bone's frame in the world)
  // (a frame of three axes — its columns — as a quaternion)
  function deEixos(o, xx, xy, xz, yx, yy, yz, zx, zy, zz) {
    const t = xx + yy + zz; let s;
    if (t > 0) { s = Math.sqrt(t + 1) * 2; o[3] = s / 4; o[0] = (yz - zy) / s; o[1] = (zx - xz) / s; o[2] = (xy - yx) / s; }
    else if (xx > yy && xx > zz) { s = Math.sqrt(1 + xx - yy - zz) * 2; o[3] = (yz - zy) / s; o[0] = s / 4; o[1] = (yx + xy) / s; o[2] = (zx + xz) / s; }
    else if (yy > zz) { s = Math.sqrt(1 + yy - xx - zz) * 2; o[3] = (zx - xz) / s; o[0] = (yx + xy) / s; o[1] = s / 4; o[2] = (zy + yz) / s; }
    else { s = Math.sqrt(1 + zz - xx - yy) * 2; o[3] = (xy - yx) / s; o[0] = (zx + xz) / s; o[1] = (zy + yz) / s; o[2] = s / 4; }
    return o;
  }
  const osso = (c, a, b) => { const J = c.J; return Math.hypot(J[a * 3] - J[b * 3], J[a * 3 + 1] - J[b * 3 + 1]); };
  // the leg k reaching its ankle to a point of the world, its knee along the way given: two bones, the ankle a hair forward of the shin's line
  function perna(P, c, k, tx, ty, tz, dx, dy, dz) {
    const cx = I.coxaE + k, L1 = osso(c, cx, I.canelaE + k), Ly = osso(c, I.canelaE + k, I.peE + k), Lz = c.J[(I.peE + k) * 3 + 2] - c.J[(I.canelaE + k) * 3 + 2], L2 = Math.hypot(Ly, Lz), l = P.l, o = cx * 3;
    naBase(V, P, I.bacia, tx, ty, tz, l[o], l[o + 1], l[o + 2]); let d = Math.hypot(V[0], V[1], V[2]); if (d < 1e-5) { V[0] = 0; V[1] = -1; V[2] = 0; d = 1; }
    const ux = V[0] / d, uy = V[1] / d, uz = V[2] / d; d = cl(d, Math.abs(L1 - L2) + 0.02, (L1 + L2) * 0.9995);
    QI[0] = -P.g[0]; QI[1] = -P.g[1]; QI[2] = -P.g[2]; QI[3] = P.g[3]; gira(V, 0, QI, 0, dx, dy, dz); let n = V[0] * ux + V[1] * uy + V[2] * uz, px = V[0] - n * ux, py = V[1] - n * uy, pz = V[2] - n * uz; n = Math.hypot(px, py, pz); if (n < 1e-4) { px = 0; py = -uz; pz = uy; n = Math.hypot(py, pz) || 1; } px /= n; py /= n; pz /= n;
    const ca = cl((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1), sa = Math.sqrt(1 - ca * ca), ax = ca * ux + sa * px, ay = ca * uy + sa * py, az = ca * uz + sa * pz, zx = ca * px - sa * ux, zy = ca * py - sa * uy, zz = ca * pz - sa * uz; // (down the thigh; the knee's front)
    deEixos(A, -ay * zz + az * zy, -az * zx + ax * zz, -ax * zy + ay * zx, -ax, -ay, -az, zx, zy, zz); poe(P, cx, A);
    const kn = Math.PI - Math.acos(cl((L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2), -1, 1)) + Math.atan2(Lz, Ly); euler(A, 0, kn, 0, 0); poe(P, I.canelaE + k, A); P.perna[k * 2] = Math.atan2(-az, -ay); P.perna[k * 2 + 1] = kn;
  }
  // (where the ankle of a foot standing on its spot is, rolled to pitch p — on its heel, then on its ball, then over the tips of the toes)
  const dedosNoAr = p => (G.Gait && p > 0 ? G.Gait.toes(p) : 0);
  function rola(o, c, f, p) {
    const m = c.med, g = f.gp || 0, co = Math.cos(p), sn = Math.sin(p), s = c.s; let px = f.x, pz = f.z, py = f.y, oy, oz;
    if (p <= g) { oy = m.sola * co - m.calcanhar * sn; oz = m.sola * sn + m.calcanhar * co; }
    else { const b = (m.calcanhar + m.bola) * s; px += f.dx * b * Math.cos(g); pz += f.dz * b * Math.cos(g); py -= b * Math.sin(g); oy = m.sola * co + m.bola * sn; oz = m.sola * sn - m.bola * co; const t = f.tip ? dedosNoAr(p - g) : 0; if (t) { oy += G.Gait.TOE * Math.sin(t); oz += G.Gait.TOE * (1 - Math.cos(t)); } }
    o[0] = px + f.dx * oz * s; o[1] = py + oy * s; o[2] = pz + f.dz * oz * s; return o;
  }
  // (how much lower the hips must be for the leg to reach its foot with the knee a little bent)
  function desce(P, c, k, T) {
    const L1 = osso(c, I.coxaE + k, I.canelaE + k) / c.prop.perna, Ly = osso(c, I.canelaE + k, I.peE + k) / c.prop.perna, R = Math.sqrt(L1 * L1 + Ly * Ly + 0.0004 + 2 * L1 * Math.hypot(Ly, H.tornozeloZ) * Math.cos(0.1)) * c.prop.perna, o = (I.coxaE + k) * 3;
    naBase(V, P, I.bacia, T[0], T[1], T[2], P.l[o], P.l[o + 1], P.l[o + 2]); const h2 = V[0] * V[0] + V[2] * V[2]; if (V[1] * V[1] + h2 <= R * R) return 0; return h2 >= R * R ? -1 : -Math.sqrt(R * R - h2) - V[1];
  }
  const altPt = (P, i, x, y, z) => { gira(V, 0, P.g, i * 4, x, y, z); return P.l[i * 3 + 1] + P.s * V[1]; };
  const T0 = [f64(3), f64(3)];
  function pes(P, c, quer) {
    const m = c.med, s = c.s; let cai = 0;
    for (let k = 0; k < 2; k++) { const q = quer && quer.pes[k]; if (!q) continue; const T = T0[k];
      if (q.pe) rola(T, c, q.pe, q.p); else { T[0] = q.T[0]; T[1] = q.T[1] + (m.sola - H.sola) * s; T[2] = q.T[2]; }
      if (!q.livre) { const d = desce(P, c, k, T); if (d > 0) cai = Math.max(cai, d); } }
    if (cai > 0) { cai = Math.min(0.4, cai); P.v[1] -= cai; if (P.tomba) E.anda(P, c.J); else levanta(P, -cai * P.s); }
    for (let k = 0; k < 2; k++) {
      const q = quer && quer.pes[k], pe = I.peE + k, cx = I.coxaE + k; let an = P.pe[k], toe;
      if (q) {
        const T = T0[k]; if (q.dir) { W[0] = q.dir[0]; W[1] = 0; W[2] = q.dir[1]; } else vira(W, P, cx, 0, 0, 1);
        perna(P, c, k, T[0], T[1], T[2], W[0], W[1], W[2]); E.anda(P, c.J, COXA[k]); vira(U, P, pe, 0, 0, 1); const cur = Math.atan2(-U[1], Math.hypot(U[0], U[2])), p = cur + (q.p - cur) * q.w, g = q.pe ? q.pe.gp || 0 : 0;
        an += p - cur; toe = -Math.max(0, p - g) + (q.pe && q.pe.tip ? dedosNoAr(p - g) : 0); poeP(P, k, an, toe); andaPerna(P, c, k); continue;
      }
      // (a free foot: kept out of its own ground, its knee as it was; its heel or its ball set on it by the ankle)
      const o = pe * 3; let gy = chaoDe(c, P.l[o], P.l[o + 2]); if (gy === undefined) continue; vira(U, P, pe, 0, 0, 1);
      if (c.gnd) { const gb = chaoDe(c, P.l[o] + U[0] * m.bola * s, P.l[o + 2] + U[2] * m.bola * s); if (gb - gy > 0.05) gy = gb; }
      const min = gy + (m.sola + 0.003) * s;
      if (P.l[o + 1] < min) { vira(W, P, cx, 0, 0, 1); const antes = P.perna[k * 2] + P.perna[k * 2 + 1]; perna(P, c, k, P.l[o], min, P.l[o + 2], W[0], W[1], W[2]); an += antes - P.perna[k * 2] - P.perna[k * 2 + 1]; poeP(P, k, an, 0); E.anda(P, c.J, COXA[k]); }
      for (let it = 0; it < 2; it++) { const a = altPt(P, pe, 0, -m.sola, -m.calcanhar), b = altPt(P, pe, 0, -m.sola, m.bola), lo = Math.min(a, b); if (lo >= gy - 0.004) break;
        const t = Math.asin(cl((gy - lo) / s / (a < b ? 0.075 : 0.13), 0, 0.8)); an = cl(an + (a < b ? t : -t), -0.9, 1.1); poeP(P, k, an, 0); E.anda(P, c.J, PE[k]); }
      toe = -Math.max(0, an) * 0.8; poeP(P, k, an, toe); E.anda(P, c.J, PE[k]); const tt = altPt(P, I.pontaE + k, 0, -0.004, H.dedos); if (tt < gy) poeP(P, k, an, toe - Math.asin(cl((gy - tt) / s / H.dedos, 0, 0.9))); andaPerna(P, c, k);
    }
  }

  // ------------------------------ the arms to a point ------------------------------
  // an arm to what it holds (the rig's own goals: a load, a thing of two hands, the other of two, a crutch): the middle of the fist on the
  // point — given in the chest —, the elbow falling toward its pole; w: how much of it, from the pose's own arm
  const EL = { el: 0 };
  function aoPolo(P, c, k, sx, sy, sz, T, polo) {
    const sd = k ? -1 : 1, L1 = osso(c, I.bracoE + k, I.antebracoE + k), L2 = osso(c, I.antebracoE + k, I.maoE + k) + c.med.palmaY, ex = -sd * c.med.palmaX; let hx = 1, hy = 0, hz = 0, ax = 0, ay = -1, az = 0, bx = 0, by = -1, bz = 0;
    for (let it = 0; it < 2; it++) { // (the fist is off the arm's plane along the elbow's hinge: the hinge found, then used)
      const X = T[0] - ex * hx - sx, Y = T[1] - ex * hy - sy, Z = T[2] - ex * hz - sz; let d = Math.hypot(X, Y, Z); if (d < 1e-5) break; const ux = X / d, uy = Y / d, uz = Z / d; d = cl(d, Math.abs(L2 - L1) + 0.02, (L1 + L2) * 0.998);
      EL.el = Math.PI - Math.acos(cl((L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2), -1, 1)); let px = polo[0] * sd, py = polo[1], pz = polo[2], n = px * ux + py * uy + pz * uz; px -= n * ux; py -= n * uy; pz -= n * uz; n = Math.hypot(px, py, pz); if (n < 1e-5) { px = -uy; py = ux; pz = 0; n = Math.hypot(px, py) || 1; } px /= n; py /= n; pz /= n;
      const ca = cl((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1), sa = Math.sqrt(1 - ca * ca); ax = ca * ux + sa * px; ay = ca * uy + sa * py; az = ca * uz + sa * pz; bx = ux * d - ax * L1; by = uy * d - ay * L1; bz = uz * d - az * L1; n = Math.hypot(bx, by, bz) || 1; bx /= n; by /= n; bz /= n;
      hx = az * by - ay * bz; hy = ax * bz - az * bx; hz = ay * bx - ax * by; n = Math.hypot(hx, hy, hz); if (n < 1e-5) { hx = 1; hy = hz = 0; } else { hx /= n; hy /= n; hz /= n; } }
    // (the upper arm: Y up it, X the hinge, Z the way the forearm bends)
    const zx = hy * -az + hz * ay, zy = hz * -ax + hx * az, zz = hx * -ay + hy * ax; return deEixos(A, hx, hy, hz, -ax, -ay, -az, zx, zy, zz);
  }
  const PT = f64(3);
  function segura(P, c, k, T, w, polo) {
    const a = (I.antebracoE + k) * 4, el0 = 2 * Math.atan2(-P.q[a], P.q[a + 3]);
    for (let it = 0; it < (c.hoje ? 1 : 4); it++) {
      naBase(PT, P, I.peito, P.l[(I.bracoE + k) * 3], P.l[(I.bracoE + k) * 3 + 1], P.l[(I.bracoE + k) * 3 + 2], P.l[I.peito * 3], P.l[I.peito * 3 + 1], P.l[I.peito * 3 + 2]); let q = aoPolo(P, c, k, PT[0], PT[1], PT[2], T, polo);
      if (c.hoje) { // (today's shoulder goes a little forward with the arm)
        const j0 = P.v[(I.bracoE + k) * 3 + 2], sp = Math.asin(-cl(2 * (q[1] * q[2] - q[0] * q[3]), -1, 1)), j1 = cl(-sp, -1, 1) * H.ombroZ; if (Math.abs(j1 - j0) > 0.004) q = aoPolo(P, c, k, PT[0], PT[1], PT[2] + j1 - j0, T, polo); }
      if (w < 0.999) { const b = P.braco0[k]; slerp(A, b, A, w); euler(B, 0, -(el0 + (EL.el - el0) * w), 0, 0); } else euler(B, 0, -EL.el, 0, 0);
      poe(P, I.bracoE + k, A); poe(P, I.antebracoE + k, B); if (c.hoje) { const sp = Math.asin(-cl(2 * (A[1] * A[2] - A[0] * A[3]), -1, 1)); P.v[(I.bracoE + k) * 3 + 2] = cl(-sp, -1, 1) * H.ombroZ; }
      if (!c.hoje) E.ajudaBraco(P, k); E.anda(P, c.J, BRACO[k]);
    }
    E.anda(P, c.J, BRACOS[k]);
  }
  const A4 = f64(4), B4 = f64(4), slerpEm = (o, t, i, j, w) => { for (let k = 0; k < 4; k++) { A4[k] = t[i + k]; B4[k] = t[j + k]; } return slerp(o, A4, B4, w); };
  function slerp(o, a, b, w) { let d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3], sg = 1; if (d < 0) { d = -d; sg = -1; } let x, y; if (d > 0.9995) { x = 1 - w; y = w; } else { const t = Math.acos(d), n = Math.sin(t); x = Math.sin((1 - w) * t) / n; y = Math.sin(w * t) / n; }
    const q0 = x * a[0] + sg * y * b[0], q1 = x * a[1] + sg * y * b[1], q2 = x * a[2] + sg * y * b[2], q3 = x * a[3] + sg * y * b[3], n = Math.hypot(q0, q1, q2, q3) || 1; o[0] = q0 / n; o[1] = q1 / n; o[2] = q2 / n; o[3] = q3 / n; return o; }
  // the wrist to a point of the world, the hand turned as given (in the world), w of it — the elbow as near where it was as the reach lets it
  const M0 = f64(4), M1 = f64(4), M2 = f64(4), M3 = f64(4), OB = f64(3), R0 = f64(3), R1 = f64(3), PULSO = 0.7; // (how far a wrist gives, radians: past it the hand turns with the arm)
  function pulsoEm(P, c, k, alvo, w) {
    const D3 = alvo.d, br = I.bracoE + k, an = I.antebracoE + k, mo = I.maoE + k, L1 = osso(c, br, an), L2 = Math.hypot(osso(c, an, mo), c.J[mo * 3 + 2] - c.J[an * 3 + 2]), sd = k ? -1 : 1, px = -sd * c.med.palmaX, py = -c.med.palmaY; const q0 = copia4(Q0, P.q, br * 4), e0 = copia4(E0, P.q, an * 4), h0 = copia4(HM, P.q, mo * 4), full = CHEIO;
    // (the shoulder goes with the arm — the shoulder blade —, the arm starts from the shoulder: each answer moves the other. In a short arm they chase each
    // other for ever: the shoulder believed in is moved by what the last two misses say, Aitken's way)
    let om = 1; OB.fill(0); R0.fill(0);
    for (let it = 0; it < 7; it++) {
      // (the point is the middle of the fist: the wrist is where the hand, turned as it may, puts it)
      const o = mo * 4; if (it === 0) for (let j = 0; j < 4; j++) M2[j] = alvo.q[j]; else { invMul(M1, 0, P.g, an * 4, alvo.q, 0); invMul(M3, 0, h0, 0, M1, 0); const a = 2 * Math.acos(cl(Math.abs(M3[3]), 0, 1)); if (a > PULSO) { parte(M3, 0, M3, 0, PULSO / a); mul(M1, 0, h0, 0, M3, 0); } P.q.set(M1, o); mul(M2, 0, P.g, an * 4, M1, 0); }
      gira(U, 0, M2, 0, px + D3[0], py + D3[1], D3[2]); const x = alvo.p[0] - P.s * U[0], y = alvo.p[1] - P.s * U[1], z = alvo.p[2] - P.s * U[2];
      let R2 = 0, dd = 0, rd = 0; for (let j = 0; j < 3; j++) { const e = P.l[br * 3 + j] - OB[j], f = e - R0[j]; R2 += e * e; dd += f * f; rd += R0[j] * f; if (!it) OB[j] = P.l[br * 3 + j]; else R1[j] = e; }
      if (it) { if (it > 1 && dd > 1e-14) om = cl(-om * rd / dd, 0.1, 1.5); for (let j = 0; j < 3; j++) { OB[j] += om * R1[j]; R0[j] = R1[j]; } if (it > 2 && R2 < 1e-9) break; }
      naBase(V, P, I.peito, x, y, z, OB[0], OB[1], OB[2]); const d0 = Math.hypot(V[0], V[1], V[2]) || 1e-6, d = cl(d0, Math.abs(L1 - L2) + 0.02, (L1 + L2) * 0.9995), ce = cl((d * d - L1 * L1 - L2 * L2) / (2 * L1 * L2), -1, 1), el = Math.acos(ce);
      // (the shoulder's least turn that takes the bent arm's end to the point)
      const uy = -L1 - L2 * ce, uz = L2 * Math.sin(el); gira(W, 0, q0, 0, 0, uy / d, uz / d); arco(M1, W[0], W[1], W[2], V[0] / d0, V[1] / d0, V[2] / d0); mul(full, 0, M1, 0, q0, 0); P.q.set(full, br * 4); euler(B, 0, -el, 0, 0); P.q.set(B, an * 4); E.ajudaBraco(P, k); E.anda(P, c.J, BRACO[k]);
    }
    if (w < 0.999) { q3(P, br, q0, w); q3(P, an, e0, w); q3(P, mo, h0, w); E.ajudaBraco(P, k); } E.anda(P, c.J, BRACOS[k]);
  }
  const Q0 = f64(4), E0 = f64(4), HM = f64(4), CHEIO = f64(4), copia4 = (o, q, i) => { o[0] = q[i]; o[1] = q[i + 1]; o[2] = q[i + 2]; o[3] = q[i + 3]; return o; }, q3 = (P, i, de, w) => { copia4(B4, P.q, i * 4); slerp(A, de, B4, w); poe(P, i, A); };
  function arco(o, ax, ay, az, bx, by, bz) { const x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx, w = 1 + ax * bx + ay * by + az * bz, n = Math.hypot(x, y, z, w); if (n < 1e-7) { o[0] = 1; o[1] = o[2] = o[3] = 0; return o; } o[0] = x / n; o[1] = y / n; o[2] = z / n; o[3] = w / n; return o; }

  // ------------------------------ the contacts: a point, not an angle ------------------------------
  // What a hand touches in a gesture, measured on the body the gesture was made for: the head, the chest or the other hand (kept in the chest),
  // the hips, each thigh, and the world itself (the ground, where a blow lands: kept from the feet). Each: how much (w), the hand's turn and
  // the middle of its fist in that bone's frame — body units of the grown one, whatever the person's age
  const REF = ['cabeca', 'peito', 'bacia', 'coxaE', 'coxaD', 'mundo'], RI = [I.cabeca, I.peito, I.bacia, I.coxaE, I.coxaD, -1]; Tr.REF = REF;
  // (a person's proportion along each: the head's whole, the trunk's and the leg's lengths)
  // (a height out in the world, for a body of these proportions — and back: up to the hips it goes by the legs, up to the shoulders by the trunk, over them by the arms. By the
  // legs alone a short-legged person's axe over the head was at the shoulder, a baby's too: L-2870)
  const HQ = E.MED.quadrilY, HO = E.MED.ombroY, UP = [0, 0, 0], sobeEm = (pr, y) => { UP[0] = HQ * pr.perna; UP[1] = UP[0] + (HO - HQ) * pr.tronco; return y <= HQ ? y * pr.perna : y <= HO ? UP[0] + (y - HQ) * pr.tronco : UP[1] + (y - HO) * pr.braco; };
  const desceDe = (pr, y) => { sobeEm(pr, 0); return y <= UP[0] ? y / pr.perna : y <= UP[1] ? HQ + (y - UP[0]) / pr.tronco : HO + (y - UP[1]) / pr.braco; };
  const esc = (r, pr, o) => { const c = pr.cabeca, t = pr.tronco, p = pr.perna; o[0] = r === 0 ? c : 1; o[1] = r === 0 ? c : r === 1 ? t : r >= 3 ? p : 1; o[2] = r === 0 ? c : 1; return o; };
  // the marks of the skin in each bone's frame: where on today's body, and how far they have moved on the new one
  const MK = REF.map((r, j) => Object.values(E.MARCOS).flatMap(([b, a, n]) => { if (b !== r.replace(/[ED]$/, '')) return []; const i = RI[j], v = E.HOJE.OSSOS[E.HOJE.I[E.OSSOS[i].apelido]].p, q = E.OSSOS[i].p, one = sd => [a[0] * sd - v[0], a[1] - v[1], a[2] - v[2], (n[0] - a[0]) * sd - q[0] + v[0], n[1] - a[1] - q[1] + v[1], n[2] - a[2] - q[2] + v[2]];
    return r.startsWith('coxa') ? [one(j === 4 ? -1 : 1)] : a[0] ? [one(1), one(-1)] : [one(1)]; }));
  // (how far the skin near a point has moved: the marks around it, the nearest most)
  function moveu(o, r, x, y, z) { o[0] = o[1] = o[2] = 0; let n = 0; for (const m of MK[r]) { const w = 1 / (1e-4 + (x - m[0]) ** 2 + (y - m[1]) ** 2 + (z - m[2]) ** 2) ** 1.5; n += w; o[0] += w * m[3]; o[1] += w * m[4]; o[2] += w * m[5]; } if (n) { o[0] /= n; o[1] /= n; o[2] /= n; } return o; }
  const NC = REF.length, contatos0 = () => ({ w: f64(2 * NC), q: f64(2 * NC * 4), p: f64(2 * NC * 3), d: f64(8), apoio: f64(APOIO.length) }); // (d: of each hand, how much its contact is of the thing it holds, and that point from the fist in the hand's frame)
  // the points a body rests on, kneeling, sitting on the ground, lying: [the bone, the place in its frame on today's body, on the new one]
  const APOIO = [['canelaE', [0, 0, 0.055], [0, 0, 0.052]], ['canelaD', [0, 0, 0.055], [0, 0, 0.052]], ['coxaE', [0, 0.02, -0.12], [0, 0.03, -0.12]], ['coxaD', [0, 0.02, -0.12], [0, 0.03, -0.12]], ['peE', [0, -0.044, -0.062], [0, -0.074, -0.062]], ['peD', [0, -0.044, -0.062], [0, -0.074, -0.062]], ['peE', [0, -0.044, 0.122], [0, -0.074, 0.129]], ['peD', [0, -0.044, 0.122], [0, -0.074, 0.129]], ['pontaE', [0, -0.009, 0.05], [0, -0.029, 0.04]], ['pontaD', [0, -0.009, 0.05], [0, -0.029, 0.04]], ['maoE', [0, -0.12, 0], [0, -0.12, 0]], ['maoD', [0, -0.12, 0], [0, -0.12, 0]], ['cabeca', [0, 0.16, 0.1], [0, 0.1, 0.09]], ['peito', [0, 0.2, -0.12], [0, -0.05, -0.11]], ['peito', [0, 0.2, 0.11], [0, -0.05, 0.12]], ['bacia', [0, 0.03, -0.12], [0, 0.03, -0.12]]];
  Tr.APOIO = APOIO.map(a => a[0]);
  const BORDA = [0.058, 0.058, 0], BOCADO = [-1, 1].map(sd => Object.assign([sd * 0.03, -0.088, 0.018], { mao: 1 })), LABIO = E.MARCOS.boca[1].map((x, i) => x - E.HOJE.OSSOS[E.HOJE.I.head].p[i]); // (a cup's rim as the hand takes it: js/itemforma.js's mark; a mouthful in the fingers, as the rig draws it; the lips in the head's frame of today)
  const ES = [1, 1, 1], MV = f64(3);
  // P0: the pose on today's body (s 1, at the origin, looking along +z); golpe: how much of a blow's landing this moment is, for each hand
  function mede(P0, c0, golpe, o, boca) { // (boca: the rim of what each hand holds, in the thing's own frame, or null)
    o = o || contatos0(); o.w.fill(0); o.d.fill(0); const pr = c0.prop, m = H, l = P0.l;
    for (let k = 0; k < 2; k++) { const mo = I.maoE + k, sd = k ? -1 : 1; gira(V, 0, P0.g, mo * 4, -sd * m.palmaX, -m.palmaY, 0); o['m' + k] = [l[mo * 3] + V[0], l[mo * 3 + 1] + V[1], l[mo * 3 + 2] + V[2]]; }
    const dm = Math.hypot(o.m0[0] - o.m1[0], o.m0[1] - o.m1[1], o.m0[2] - o.m1[2]), juntas = 1 - sm(0.13, 0.22, dm);
    for (let k = 0; k < 2; k++) { const mp = o['m' + k], mo = I.maoE + k, sd = k ? -1 : 1;
      for (let r = 0; r < NC; r++) { const j = (k * NC + r) * 4, h = (k * NC + r) * 3; let w = 0;
        if (r === 5) { V[0] = mp[0]; V[1] = mp[1]; V[2] = mp[2]; o.q.set(P0.g.subarray(mo * 4, mo * 4 + 4), j); const c = Math.max(o.w[k * NC], o.w[k * NC + 1], o.w[k * NC + 2]); w = Math.max((golpe ? golpe[k] : 0) * (1 - c), 1 - sm(0.06, 0.12, mp[1])); } // (the hand at its own mouth is at the mouth, whatever moment the clip calls its contact)
        else { const b = RI[r]; naBase(V, P0, b, mp[0], mp[1], mp[2], l[b * 3], l[b * 3 + 1], l[b * 3 + 2]); invMul(A, 0, P0.g, b * 4, P0.g, mo * 4); o.q.set(A, j); }
        esc(r, pr, ES); const x = V[0] / ES[0], y = r === 5 ? desceDe(pr, V[1]) : V[1] / ES[1], z = V[2] / ES[2]; o.p[h] = x; o.p[h + 1] = y; o.p[h + 2] = z;
        // (how near the skin of that part the fist is: a ball for the head, an oval trunk, a round thigh — an arm hanging at the side touches nothing)
        if (r === 0) { const n = Math.hypot(x / 0.085, (y - 0.1) / 0.125, z / 0.1); w = 1 - sm(0.05, 0.12, (n - 1) * 0.1);
          // (or the lips on what the hand holds — the rim of its cup, the mouthful in its fingers: then the point kept is that one, not the fist)
          if (boca && boca[k]) { const q = boca[k], co = q.mao ? mo : k ? I.coisaD : I.coisaE; gira(U, 0, P0.g, co * 4, q[0], q[1], q[2]); const X = l[co * 3] + U[0], Y = l[co * 3 + 1] + U[1], Z = l[co * 3 + 2] + U[2]; naBase(W, P0, I.cabeca, X, Y, Z, l[I.cabeca * 3], l[I.cabeca * 3 + 1], l[I.cabeca * 3 + 2]);
            const b = 1 - sm(0.12, 0.2, Math.hypot(W[0] / ES[0] - LABIO[0], W[1] / ES[1] - LABIO[1], W[2] / ES[2] - LABIO[2])); naBase(W, P0, mo, X, Y, Z, l[mo * 3], l[mo * 3 + 1], l[mo * 3 + 2]); o.d[k * 4] = b; o.d[k * 4 + 1] = W[0] + sd * m.palmaX; o.d[k * 4 + 2] = W[1] + m.palmaY; o.d[k * 4 + 3] = W[2]; w = Math.max(w, b); } }
        else if (r === 1 || r === 2) { const alto = r === 1 ? y : y - 0.06, parte1 = sm(0.02, 0.14, alto), n = Math.hypot(x / 0.155, z / 0.105); w = alto < -0.12 || alto > 0.52 ? 0 : (1 - sm(0.055, 0.1, (n - 1) * 0.12)) * (r === 1 ? parte1 : 1 - parte1) * sm(0.02, 0.05, Math.abs(z)); if (r === 1) w = Math.max(w, juntas); }
        else if (r === 3 || r === 4) { gira(U, 0, P0.g, RI[r] * 4, 0, -1, 0); const erg = sm(0.35, 0.8, Math.acos(cl(-U[1], -1, 1))), q = Math.hypot(x, z); w = y > 0.02 || y < -0.5 ? 0 : (1 - sm(0.11, 0.16, q)) * erg; }
        o.w[k * NC + r] = w; } }
    for (let i = 0; i < APOIO.length; i++) { const a = APOIO[i], b = I[a[0]]; o.apoio[i] = altPt(P0, b, a[1][0], a[1][1], a[1][2]); }
    return o;
  }
  // the hands of the new body on what they touched: each contact's point on this body, the nearest ones weighed, the arm solved to it
  const ALVO = { p: f64(3), q: f64(4), d: f64(3) };
  function toca1(P, c, k, o, soMira) {
    let W0 = 0, S = 0, dela = 0; ALVO.p.fill(0); for (let i = 0; i < 3; i++) ALVO.d[i] = o.d[k * 4] * o.d[k * 4 + 1 + i]; let first = 1;
    for (let r = 0; r < NC; r++) { const w = o.w[k * NC + r]; if (!(w > 0.001)) continue; const h = (k * NC + r) * 3, j = (k * NC + r) * 4; let x = o.p[h], y = o.p[h + 1], z = o.p[h + 2];
      moveu(MV, r, x, y, z); x += MV[0]; y += MV[1]; z += MV[2];
      // (a child's bigger head takes along what is its own, the skin and the lips; how far off them the hand is belongs to the hand: on its way from the mouth it was put
      // half as far again, out of a short arm's reach, and let go from one frame to the next, L-2879)
      if (r === 0 && c.prop.cabeca !== 1) { gira(U, 0, o.q, j, ALVO.d[0], ALVO.d[1], ALVO.d[2]); const X = x + U[0], Y = y + U[1] - 0.1, Z = z + U[2], fora = Math.max(0, 1 - 1.12 / Math.hypot(X / 0.085, Y / 0.125, Z / 0.1)) * (1 - 1 / c.prop.cabeca); x -= X * fora; y -= Y * fora; z -= Z * fora; }
      esc(r, c.prop, ES); x *= ES[0]; y = r === 5 ? sobeEm(c.prop, y) : y * ES[1]; z *= ES[2];
      if (r === 5) { euler(M1, 0, 0, P.yaw, 0); gira(V, 0, M1, 0, x, y, z); V[0] = P.x + P.s * V[0]; V[1] = P.y + P.s * V[1]; V[2] = P.z + P.s * V[2]; mul(M2, 0, M1, 0, o.q, j); }
      else { const b = RI[r]; gira(V, 0, P.g, b * 4, x, y, z); V[0] = P.l[b * 3] + P.s * V[0]; V[1] = P.l[b * 3 + 1] + P.s * V[1]; V[2] = P.l[b * 3 + 2] + P.s * V[2]; mul(M2, 0, P.g, b * 4, o.q, j); }
      gira(U, 0, M2, 0, ALVO.d[0], ALVO.d[1], ALVO.d[2]); for (let i = 0; i < 3; i++) V[i] += P.s * U[i] * (r === 0 ? c.prop.cabeca : 1); // (a child's bigger head: the cup is at the lips it has)
      const f = w * w; S += f; if (r !== 5) dela += f; for (let i = 0; i < 3; i++) ALVO.p[i] += f * V[i]; W0 = Math.max(W0, w); if (first) { ALVO.q.set(M2); first = 0; } else slerp(ALVO.q, ALVO.q, M2, f / S); }
    if (!(W0 > 0.001)) return 0; for (let i = 0; i < 3; i++) ALVO.p[i] /= S; if (soMira) return W0;
    // (two hands together where these arms do not go — over the head, behind the neck —: both brought in alike, toward the shoulders, still together)
    const jt = P.junta, f = dela > 0 ? longe(P, c, k, ALVO.p) - 1 : 0; if (jt && jt.e < 1) for (let i = 0; i < 3; i++) ALVO.p[i] = jt.c[i] + (ALVO.p[i] - jt.c[i]) * jt.e;
    // (a place of one's own body these arms do not go to — a baby's, a short-limbed one's —: let go, the arm as the clip bends it, never held out stiff)
    if (dela > 0) { if (f > 0.03) { const so = dela / S * sm(0.03, 0.12, f) * (jt ? 1 - jt.j : 1); W0 *= 1 - so; if (P.solta) P.solta[k] = so; if (!(W0 > 0.001)) return 0; } }
    pulsoEm(P, c, k, ALVO, W0); (P.toque || (P.toque = [null, null]))[k] = { w: W0, p: Array.from(ALVO.p), d: Array.from(ALVO.d) }; return W0;
  }
  // (how far a point is for an arm, its own reach the unit)
  function longe(P, c, k, p) { const b = (I.bracoE + k) * 3, m = c.med; return Math.hypot(p[0] - P.l[b], p[1] - P.l[b + 1], p[2] - P.l[b + 2]) / ((m.braco + m.antebraco + m.palmaY) * c.prop.braco * P.s); }
  // (the two hands' contacts nearly in one place — clasped, clapping —, and out of reach: how far each may go from between the shoulders)
  function juntas2(P, c, o) {
    P.junta = null; if (!(o.w[1] > 0.3 && o.w[NC + 1] > 0.3)) return; const p = [0, 1].map(k => { toca1(P, c, k, o, true); return Array.from(ALVO.p); }), d = Math.hypot(p[0][0] - p[1][0], p[0][1] - p[1][1], p[0][2] - p[1][2]) / P.s, j = (1 - sm(0.18, 0.4, d)) * sm(0.3, 0.9, Math.min(o.w[1], o.w[NC + 1])); if (!(j > 0)) return;
    const a = I.bracoE * 3, C2 = [0, 1, 2].map(i => (P.l[a + i] + P.l[a + 3 + i]) / 2); let e = 1; for (let k = 0; k < 2; k++) { if (longe(P, c, k, p[k]) <= 0.985) continue; let lo = 0.3, hi = 1; for (let it = 0; it < 10; it++) { const m = (lo + hi) / 2; if (longe(P, c, k, C2.map((x, i) => x + (p[k][i] - x) * m)) > 0.985) hi = m; else lo = m; } e = Math.min(e, lo); }
    if (e < 1) P.junta = { c: C2, e: 1 - (1 - e) * j, j };
  }
  // the trunk's help: an arm that does not reach what its gesture reached — these shoulders are narrower — takes the back along, the loins and the
  // ribs turned that little toward it (never for what is on the trunk or the head, which come along)
  function estica(P, c, o, presa) { // (presa: how much of each hand a thing or a load holds already)
    // (the clip's own lead: a quick blow takes the trunk along before it lands, not in the instant it does)
    const g = o.guia, gn = g ? Math.hypot(g[0], g[1], g[2]) : 0; if (gn > 1e-4) { euler(M1, 0, 0, P.yaw, 0); gira(U, 0, M1, 0, g[0], g[1], g[2]); const sn = Math.sin(gn / 4) / gn; for (const j of [I.lombar, I.dorso]) { M1[0] = U[0] * sn; M1[1] = U[1] * sn; M1[2] = U[2] * sn; M1[3] = Math.cos(gn / 4); mul(M2, 0, M1, 0, P.g, j * 4); invMul(M3, 0, P.g, E.PAI[j] * 4, M2, 0); poe(P, j, M3); E.anda(P, c.J, TRONCO); } P.estica += gn; E.ajuda(P); E.anda(P, c.J, TRONCO); }
    if (o.anota) M0.set(P.g.subarray(I.dorso * 4, I.dorso * 4 + 4));
    for (let it = 0; it < 3; it++) { let mais = 0;
      for (let k = 0; k < 2; k++) { const f = k * NC; const deixa = (1 - presa[k]) * (1 - Math.max(o.w[f], o.w[f + 1], o.w[f + 2])); if (!(deixa > 0.001) || !(Math.max(o.w[f + 3], o.w[f + 4], o.w[f + 5]) > 0.001)) continue; const w = toca1(P, c, k, o, true) * deixa; if (!(w > 0.001)) continue;
        const b = (I.bracoE + k) * 3, l = P.l, m = c.med, sd = k ? -1 : 1; gira(V, 0, ALVO.q, 0, -sd * m.palmaX + ALVO.d[0], -m.palmaY + ALVO.d[1], ALVO.d[2]); const x = ALVO.p[0] - P.s * V[0] - l[b], y = ALVO.p[1] - P.s * V[1] - l[b + 1], z = ALVO.p[2] - P.s * V[2] - l[b + 2], d = Math.hypot(x, y, z), L = (m.braco + m.antebraco) * c.prop.braco * P.s * 0.985, falta = (d - L) * w; if (!(falta > 0.001)) continue; mais = Math.max(mais, falta);
        const j = (it & 1 ? I.dorso : I.lombar), rx = l[b] - l[j * 3], ry = l[b + 1] - l[j * 3 + 1], rz = l[b + 2] - l[j * 3 + 2], ux = x / d, uy = y / d, uz = z / d, ax = ry * uz - rz * uy, ay = rz * ux - rx * uz, az = rx * uy - ry * ux, n = Math.hypot(ax, ay, az); if (n < 1e-4) continue;
        const an = Math.min(0.22, falta * n / (n * n + 0.0025 * P.s * P.s)) / 2, sn = Math.sin(an) / n; M1[0] = ax * sn; M1[1] = ay * sn; M1[2] = az * sn; M1[3] = Math.cos(an); mul(M2, 0, M1, 0, P.g, j * 4); invMul(M3, 0, P.g, E.PAI[j] * 4, M2, 0); poe(P, j, M3); P.estica += 2 * an; E.anda(P, c.J, TRONCO); }
      if (!(mais > 0.001)) break; E.ajuda(P); E.anda(P, c.J, TRONCO); }
    if (o.anota) { mulInv(M1, 0, P.g, I.dorso * 4, M0, 0); const sg = M1[3] < 0 ? -1 : 1, n = Math.hypot(M1[0], M1[1], M1[2]), f = n > 1e-6 ? sg * 2 * Math.atan2(n, Math.abs(M1[3])) / n : 0; for (let i = 0; i < 3; i++) o.anota[i] = M1[i] * f; }
  }
  // (a body kneeling, seated on the ground or lying: raised or lowered so that what rested on the ground rests on it)
  // (a point near the ground counts more the nearer it is, so that a body going down onto it is taken over little by little)
  const pesa = (h, a, b) => 1 - sm(a, b, h);
  // (what the ground asks of a clip at this moment, whole: how far the body moves, how much each knee opens)
  const roda = (P, c, k, x) => { euler(A, 0, x, 0, 0); mul(B, 0, P.q, (I.canelaE + k) * 4, A, 0); poe(P, I.canelaE + k, B); P.perna[k * 2 + 1] += x; andaPerna(P, c, k); }, sobe = (P, c, d) => { if (P.tomba) P.tomba.y += d * P.s; else P.v[1] += d; levanta(P, d * P.s); };
  function assenta(P, c, o) {
    const S = P.solo || (P.solo = f64(3)); S.fill(0); let d = -9, W0 = 0; for (let i = 0; i < APOIO.length; i++) { const w = pesa(o.apoio[i], 0.03, 0.1); if (!(w > 0)) continue; const a = APOIO[i], h = (altPt(P, I[a[0]], a[2][0], a[2][1], a[2][2]) - P.y) / P.s; d = Math.max(d, o.apoio[i] - h - (1 - w) * 0.3); W0 = Math.max(W0, w); }
    if (d === -9) return; sobe(P, c, S[0] = d * W0);
    // (a foot that lay on the ground and now hangs over it — the knee no longer sinks —: the shin let down onto it, by the knee)
    for (let k = 0; k < 2; k++) { const w = [4, 6, 8].map(i => pesa(o.apoio[i + k], 0.045, 0.1)), quanto = Math.max(...w); if (!(quanto > 0.01)) continue;
      const alto = () => { let m = 9; for (let j = 0; j < 3; j++) { const i = 4 + j * 2 + k; if (w[j] > 0) m = Math.min(m, (altPt(P, I[APOIO[i][0]], ...APOIO[i][2]) - P.y) / P.s - Math.max(0, o.apoio[i]) + (1 - w[j]) * 0.3); } return m; };
      let h = alto(), g = 0;
      for (let it = 0; it < 4 && h > 0.002; it++) { roda(P, c, k, 0.03); const h1 = alto(), t = (h - h1) / 0.03; if (Math.abs(t) < 0.1) { roda(P, c, k, -0.03); break; } const x = cl(h1 / t, -0.2, 0.2), y = cl(g + 0.03 + x, -0.4, 0.4) - g - 0.03; roda(P, c, k, y); g += y + 0.03; h = alto(); }
      if (g && quanto < 1) { roda(P, c, k, -g * (1 - quanto)); g *= quanto; } S[1 + k] = g; }
  }
  // ------------------------------ a frame ------------------------------
  // pose: the animator's channels (radians, metres); c: a Tr.corpo with, where it plays, c.quer — what the rig wants (L.quer): { chao, bracos,
  // maos, fecha, coisa, pes } —, c.golpe ([left, right], 0..1: a blow landing now), c.livre (the feet free), c.boca (what each hand brings to the mouth: [left, right], a point of the thing's frame). Into P, ready for E.passa
  const N0 = {}; let P1 = null, CT = null;
  Tr.pose = function (pose, c, P) {
    P = P || Tr.poseVazia(); if (!P.perna) { P.perna = f64(4); P.pe = f64(2); } P.braco0 = P.braco0 || [f64(4), f64(4)]; const q = c.quer || N0;
    veste(pose, c, P, q.bracos, q.fecha, q.coisa); if (!c.hoje) { inclina(P, quanto(c, pose)); E.ajuda(P); } E.anda(P, c.J);
    let o = null; if (!c.hoje) { const v = c.velho; P1 = P1 || Tr.poseVazia(); veste(pose, v, P1, q.bracos, q.fecha, q.coisa); E.anda(P1, v.J, MEDE); o = CT = mede(P1, v, c.golpe || null, CT, c.boca || null); if (c.livre) assenta(P, c, o); }
    resolve(P, c, q, pose, o); return P;
  };
  function resolve(P, c, q, pose, o) {
    P.toque = null; P.cabo = undefined; P.estica = P.desliza = 0;
    if (q.chao || (!c.quer && c.chao !== undefined && !P.tomba)) pes(P, c, c.quer);
    if (!c.hoje && o) estica(P, c, o, [0, 1].map(k => (q.maos ? (q.maos[k] ? q.maos[k].w : 0) : !k && c.off ? pose.offW || 0 : 0)));
    if (!c.hoje && o) { (P.solta || (P.solta = f64(2))).fill(0); juntas2(P, c, o); }
    // (the right hand first: the thing in it places the other)
    for (let j = 0; j < 2; j++) { const k = 1 - j, a = q.maos ? q.maos[k] : null; let T = null, w = 0, polo = null;
      if (a) { w = a.w; polo = a.polo; if (a.de === 'coisa') { T = naCoisa(P, c, a.off); } else if (c.hoje) { T = a.T; } else if (a.de === 'trunk' || a.de === 'up') { esc(1, c.velho.prop, ES); const y = a.T[1] / ES[1]; moveu(MV, 1, 0, y, a.T[2]); T = [a.T[0], (y + MV[1]) * c.prop.tronco, a.T[2] + MV[2]]; } else { const b = I.peito * 3; naBase(V, P, I.peito, a.W[0], a.W[1], a.W[2], P.l[b], P.l[b + 1], P.l[b + 2]); T = [V[0], V[1], V[2]]; } }
      else if (!k && c.off && pose.offW > 0.001) { T = naCoisa(P, c, c.off); w = cl(pose.offW, 0, 1); polo = POLO2; }
      if (T) { const p0 = (I.bracoE + k) * 4; if (w < 0.999) semGiro(P.braco0[k], P.q, p0, pose, k, q.bracos); segura(P, c, k, T, w, polo); if (!c.hoje && w < 0.5 && o) toca1(P, c, k, o); }
      else if (!c.hoje && o) toca1(P, c, k, o); }
    panos(P, c, pose); E.anda(P, c.J, PANOS);
    // (how far the other hand came from its place on the thing of two hands)
    { const f = q.maos && q.maos[0] && q.maos[0].de === 'coisa' && q.maos[0].w > 0.999 ? q.maos[0].off : !q.maos && c.off && pose.offW > 0.999 ? c.off : null; if (f) { const m = meio(P, c, 0), t = I.coisaD; const e = 1 - (P.desliza || 0); gira(V, 0, P.g, t * 4, f[0] * e, f[1] * e, f[2] * e); P.cabo = Math.hypot(m[0] - P.l[t * 3] - P.s * V[0], m[1] - P.l[t * 3 + 1] - P.s * V[1], m[2] - P.l[t * 3 + 2] - P.s * V[2]); } }
  }
  const POLO2 = [0.7, -0.8, -0.25];
  // (where the thing in the right hand is taken by the other one, in the chest)
  function naCoisa(P, c, off) {
    const t = I.coisaD, b = I.peito * 3; let k = 1; gira(V, 0, P.g, t * 4, off[0], off[1], off[2]);
    // (on the new body a hand that does not reach its place on the haft slides along it toward the other one, as a hand does: up to four fifths of the way)
    if (!c.hoje) { const o = I.bracoE * 3, R = 0.985 * (osso(c, I.bracoE, I.antebracoE) + osso(c, I.antebracoE, I.maoE) + c.med.palmaY) * P.s, sx = P.l[t * 3] - P.l[o], sy = P.l[t * 3 + 1] - P.l[o + 1], sz = P.l[t * 3 + 2] - P.l[o + 2], s = P.s, a = s * s * (V[0] * V[0] + V[1] * V[1] + V[2] * V[2]), h = s * (sx * V[0] + sy * V[1] + sz * V[2]), e = sx * sx + sy * sy + sz * sz - R * R;
      if (a > 1e-8 && a + 2 * h + e > 0) { const q = h * h - a * e; k = cl(q > 0 ? (-h + Math.sqrt(q)) / a : -h / a, 0.2, 1); } }
    P.desliza = 1 - k; const x = P.l[t * 3] + P.s * V[0] * k, y = P.l[t * 3 + 1] + P.s * V[1] * k, z = P.l[t * 3 + 2] + P.s * V[2] * k; naBase(V, P, I.peito, x, y, z, P.l[b], P.l[b + 1], P.l[b + 2]); return [V[0], V[1], V[2]]; }
  // (the arm the blend starts from: the pose's swing and opening — the rig leaves its turn across the body out)
  function semGiro(o, Q, p0, pose, k, br) { const b = br && br[k], sd = k ? -1 : 1; if (b) euler(o, 0, b.sp, 0, b.sr + sd * b.abre); else euler(o, 0, (k ? pose.shRp : pose.shLp) || 0, 0, ((k ? pose.shRr : pose.shLr) || 0) + sd * 0.05); return o; }
  // the rented ones of the cloth, as the rig hangs them: the skirt after the thighs, the cloak (until the cloth has its own motion)
  function panos(P, c, pose) {
    const hl = P.perna[0], hr = P.perna[2], cp = pose.cloth || 0, cs = pose.clothS || 0, fk = a => a * (0.8 + 0.2 * cl((-a - 0.4) * 3, 0, 1)), sk = a => a * (0.75 + 0.25 * cl((-a - 0.4) * 3, 0, 1)), mn = Math.min(hl, hr, 0), lado = k => { gira(V, 0, P.q, (I.coxaE + k) * 4, 1, 0, 0); return V[1]; };
    const p = (n, x, z) => { euler(A, 0, x, 0, z); poe(P, I[n], A); }; p('saiaF', fk(mn) + Math.min(0, cp) * 0.5, cs * 0.3); p('saiaT', Math.max(hl + P.perna[1] * 0.5, hr + P.perna[3] * 0.5, 0) * 0.85 + Math.max(0, cp) * 0.5 - mn * (c.fem ? 0.2 : 0.12), cs * 0.3);
    p('saiaE', sk(hl) + cp * 0.3, cs * 0.4 + lado(0) * 0.6); p('saiaD', sk(hr) + cp * 0.3, cs * 0.4 + lado(1) * 0.6); p('capa1', Math.max(0, cp) * 0.6, cs * 0.3); p('capa2', Math.max(0, cp) * 0.5, cs * 0.3);
  }

  // ------------------------------ a clip, whole ------------------------------
  // the bones each channel moves; what is not a turn of a bone goes through as it is
  const MOVE = { lean: 'esp', espinha: 'esp', tilt: 'esp', twist: 'bacia esp cab', sway: 'bacia esp', pelY: 'bacia esp cab', pelR: 'bacia esp', pelP: 'bacia', shift: 'alt', bob: 'alt', crouch: 'alt', lie: 'alt', prone: 'alt', neck: 'cab', lookY: 'cab', headR: 'cab',
    shLp: 'bE', shLr: 'bE', shLy: 'bE', elL: 'aE', wristL: 'mE', pronL: 'mE', shRp: 'bD', shRr: 'bD', shRy: 'bD', elR: 'aD', pulso: 'mD', pronR: 'mD', hipL: 'cE', adL: 'cE', hyL: 'cE', tyL: 'cE', knL: 'nE', anL: 'pE', hipR: 'cD', adR: 'cD', hyR: 'cD', tyR: 'cD', knR: 'nD', anR: 'pD' };
  const GRUPO = { bacia: ['bacia'], esp: ['lombar', 'dorso', 'peito'], cab: ['pescoco1', 'pescoco2', 'cabeca'], alt: [], bE: ['bracoE'], aE: ['antebracoE'], mE: ['maoE'], bD: ['bracoD'], aD: ['antebracoD'], mD: ['maoD'], cE: ['coxaE'], nE: ['canelaE'], pE: ['peE', 'pontaE', 'dedaoE'], cD: ['coxaD'], nD: ['canelaD'], pD: ['peD', 'pontaD', 'dedaoD'] };
  // (moved bones whose angle is still asked by itself: the bow, for the hips' part of it; an arm's swing and opening, where a hold is eased in)
  const DIZ = new Set(['lean', 'shLp', 'shLr', 'shRp', 'shRr']);
  const LINHA = new Set(['shift', 'bob', 'crouch', 'lie', 'prone']), NS = 128, FEITOS = new WeakMap(); let PV = null, CV = null, PN = null, C1 = null;
  // def: a clip of the registry (Anim.CLIPS), or its bare definition ({ dur, keys… }, as Anim.clip takes it). The answer, made once: { versao, id, dur,
  // loop, base, feet, stance, bin, bout, events, item, period, beats, eyes, acts (as they were), N, ossos: the bones it moves, q: { bone: its turns — 4 a
  // sample, or 4 for the whole clip where they never change }, altura: [shift, crouch, bob, lie, prone] or null, canais: { what is no bone's turn: the
  // grips, the mouth, offW, the thing's wrist… }, contatos: { w, q, p: Tr.mede's, a sample each }, apoio, solo (it lies or rests on the ground), opc: the optional channels it has, or null }
  // (a clip takes some fifteen thousandths of a second to be made: who draws asks ahead — Tr.pede(def): the clip if it is made, else null, and in the
  // line it goes — and gives the line a little of each frame — Tr.adianta(stop): on, in slices of a fraction of a thousandth, until stop() says so or
  // nothing is left; it says how many are left. Tr.clipe makes it whole, now)
  const FILA = new Map();
  Tr.clipe = function (def) { if (FEITOS.has(def)) return FEITOS.get(def); const f = FILA.get(def) || faz(def); FILA.delete(def); let p; do p = f.next(); while (!p.done); return p.value; };
  Tr.pede = function (def) { if (FEITOS.has(def)) return FEITOS.get(def); if (def && !FILA.has(def)) FILA.set(def, faz(def)); return null; };
  Tr.adianta = function (para) { for (const [def, f] of FILA) { for (;;) { if (para && para()) return FILA.size; if (f.next().done) break; } FILA.delete(def); } return 0; };
  function* faz(def) {
    if (!def || (!def.tab && !def.keys)) return null; if (def.esq !== undefined && !E.aceita(`clipe ${def.id || '?'}`, def.esq)) return null;
    const d = def.tab ? def : G.Anim3D.amostra(def), own = d.ch.filter(j => d.mask.has(j) || Tr.OPC.includes(j)), tab = j => d.tab[d.ch.indexOf(j)];
    PV = PV || Tr.poseVazia(); PN = PN || Tr.poseVazia(); C1 = C1 || Tr.corpo({}); CV = CV || Tr.corpo({ hoje: true }); const base = G.Anim3D.POSE0 ? G.Anim3D.POSE0() : {}; if (G.Anim3D.pose) Object.assign(base, G.Anim3D.pose(d.base || 'idle', 0, 0));
    const grupos = new Set(own.flatMap(j => (MOVE[j] || '').split(' ').filter(Boolean))), ossos = [...grupos].flatMap(g => GRUPO[g]).map(n => I[n]).sort((a, b) => a - b);
    const out = { versao: E.VERSAO, id: d.id, dur: d.dur, loop: d.loop, base: d.base, feet: d.feet, stance: d.stance, bin: d.bin, bout: d.bout, events: d.events, item: d.item, period: d.period, beats: d.beats, eyes: d.eyes, acts: d.acts || null, N: NS, ossos, q: {}, altura: null, canais: {}, contatos: null, apoio: null, solo: false, opc: null };
    
    // (a quick gesture — a turn of more than 14° between two samples of its table — is taken at the half samples too)
    const rapido = own.some(j => { const t = tab(j); if (!MOVE[j] || LINHA.has(j)) return false; for (let n = 1; n <= NS; n++) if (Math.abs(t[n] - t[n - 1]) > 0.25) return true; return false; }), NQ = out.N = rapido ? NS * 2 : NS;
    for (const i of ossos) out.q[i] = new Float32Array((NQ + 1) * 4); const pose = Object.assign({}, base), W2 = new Float32Array((NS + 1) * 2 * NC), Q2 = new Float32Array((NS + 1) * 2 * NC * 4), P2 = new Float32Array((NS + 1) * 2 * NC * 3), D2 = new Float32Array((NS + 1) * 8), AP = new Float32Array((NS + 1) * APOIO.length); let algum = 0, ch = 0;
    const golpeia = !!(d.item || d.period) && d.events && d.events.contact >= 0, mao1 = !d.item || d.item.two ? -1 : (d.item.hand === 'outra') !== /~m$/.test(d.id || '') ? 0 : 1, GO = [0, 0], BO = d.item && !d.item.two && mao1 >= 0 ? (mao1 ? [null, BORDA] : [BORDA, null]) : own.includes('morsel') || own.includes('morselL') ? ['morselL', 'morsel'].map((j, k) => (own.includes(j) ? BOCADO[k] : null)) : null; let o = null; // (mao1: the one hand that has the thing; a twin's is the other)
    for (let n = 0; n <= NQ; n++) { if (n % 32 === 31) yield; for (const j of own) pose[j] = lin(tab(j), n / NQ, 1, 0); veste(pose, C1, PN); for (const i of ossos) out.q[i].set(PN.q.subarray(i * 4, i * 4 + 4), n * 4); }
    for (let n = 0; n <= NS; n++) { if (n % 8 === 0) yield;
      for (const j of own) pose[j] = tab(j)[n];
      veste(pose, CV, PV); E.anda(PV, CV.J, MEDE); if (golpeia) { const g = Tr.golpe(d, n / NS); for (let k = 0; k < 2; k++) GO[k] = mao1 < 0 || mao1 === k ? g : 0; } o = mede(PV, CV, GO, o, BO); W2.set(o.w, n * 2 * NC); Q2.set(o.q, n * 2 * NC * 4); P2.set(o.p, n * 2 * NC * 3); D2.set(o.d, n * 8); AP.set(o.apoio, n * APOIO.length); for (const w of o.w) if (w > 0.5) algum++; for (const h of o.apoio) if (h < 0.035) ch++;
    }
    for (const i of ossos) { const t = out.q[i]; let igual = true; for (let k = 4; k < t.length && igual; k++) if (Math.abs(t[k] - t[k & 3]) > 1e-7) igual = false; if (igual) out.q[i] = t.slice(0, 4); }
    if (grupos.has('alt')) { out.altura = {}; for (const j of ['shift', 'crouch', 'bob', 'lie', 'prone']) if (own.includes(j)) out.altura[j] = tab(j); }
    for (const j of own) { if (Tr.OPC.includes(j)) (out.opc = out.opc || {})[j] = tab(j); if (!MOVE[j] || DIZ.has(j)) out.canais[j] = tab(j); }
    // (a contact comes on and goes off over a third of a second, however quick the hand: kept, between, to where today's hand is at each moment)
    if (algum) alarga(W2, 2 * NC, 0, 1, d), alarga(D2, 8, 0, 4, d);
    // (at the mouth, or on the chest or the hip, the hand is there: where a blow or a toast lands waits its turn)
    if (algum) for (let n = 0; n <= NS; n++) for (let k = 0; k < 2; k++) { const i = (n * 2 + k) * NC; W2[i + 5] *= 1 - Math.max(W2[i], W2[i + 1], W2[i + 2]); }
    // (which part of it each hand touches: kept only for a hand the clip moves)
    if (algum) out.contatos = { w: W2, q: Q2, p: P2, d: D2 }; if (ch && d.feet === 'free') out.apoio = AP; out.solo = !!out.apoio || d.feet === 'free' && !!(out.altura && out.altura.lie); if (algum) out.guia = yield* guia(out, d, base); FEITOS.set(def, out); return out;
  };
  // (how the trunk leads: what its help comes to at each moment on the grown body — a turn, as a vector in the body's own axes —, spread over the
  // sixth of a second around each: the most of it, less the farther it is. null where no hand needs it)
  function* guia(t, d, base) {
    let ha = false; for (let i = 0; i < t.contatos.w.length && !ha; i++) if (i % NC > 2 && t.contatos.w[i] > 0.5) ha = true; if (!ha) return null;
    CG = CG || Tr.corpo({}); PG = PG || Tr.poseVazia(); const v = new Float32Array((NS + 1) * 3), out = new Float32Array((NS + 1) * 3), R = Math.max(1, Math.min(NS / 2, Math.ceil(0.18 / d.dur * NS))); let max = 0;
    OC = OC || contatos0(); const nt = f64(3); for (let n = 0; n <= NS; n++) { if (n % 6 === 0) yield; Tr.pose(base, CG, PG); nt.fill(0); OC.anota = nt; Tr.toca(t, t.loop && n === NS ? 0 : n / NS, 1, PG, CG, base); OC.anota = null; v.set(nt, n * 3); max = Math.max(max, Math.hypot(nt[0], nt[1], nt[2])); } if (max < 0.02) return null;
    for (let n = 0; n <= NS; n++) { let m = 0, x = 0, y = 0, z = 0; for (let q = -R; q <= R; q++) { let i = n + q; if (d.loop) i = ((i % NS) + NS) % NS; else if (i < 0 || i > NS) continue; const f = 1 - sm(0, 1, Math.abs(q) / R), a = v[i * 3], b = v[i * 3 + 1], e = v[i * 3 + 2]; m = Math.max(m, f * Math.hypot(a, b, e)); x += f * a; y += f * b; z += f * e; } const l = Math.hypot(x, y, z); if (l > 1e-6) { out[n * 3] = x * m / l; out[n * 3 + 1] = y * m / l; out[n * 3 + 2] = z * m / l; } }
    return out; }
  let CG = null, PG = null;
  // (a track of weights — n columns, every passo-th from ini — spread over the moments around each: the most of them, less the farther they are)
  function alarga(t, n, ini, passo, d) { const R = Math.max(1, Math.min(NS / 2, Math.ceil(0.32 / d.dur * NS))), v = new Float32Array(NS + 1);
    for (let j = ini; j < n; j += passo) { let tem = false; for (let i = 0; i <= NS; i++) if (t[i * n + j] > 0) { tem = true; break; } if (!tem) continue; v.fill(0);
      for (let i = 0; i <= NS; i++) for (let q = -R; q <= R; q++) { let m = i + q; if (d.loop) m = ((m % NS) + NS) % NS; else if (m < 0 || m > NS) continue; const w = t[m * n + j] * (1 - sm(0, 1, Math.abs(q) / R)); if (w > v[i]) v[i] = w; }
      for (let i = 0; i <= NS; i++) t[i * n + j] = v[i]; } }
  // (how much of the landing this moment of a clip is: whole at its contact, nothing a tenth of the clip away)
  Tr.golpe = function (d, u) { let x = Math.abs(u - d.events.contact); if (d.loop) x = Math.min(x, 1 - x); return 1 - sm(0.02, 0.1, x); };
  const nlerp = (o, t, u) => { if (t.length === 4) { o[0] = t[0]; o[1] = t[1]; o[2] = t[2]; o[3] = t[3]; return o; } const m = t.length / 4 - 1, x = u * m, i = Math.min(m - 1, x | 0), f = x - i, a = i * 4; let d = 0; for (let k = 0; k < 4; k++) d += t[a + k] * t[a + 4 + k]; const g = d < 0 ? -f : f; let n = 0; for (let k = 0; k < 4; k++) { o[k] = t[a + k] * (1 - f) + t[a + 4 + k] * g; n += o[k] * o[k]; } n = Math.sqrt(n) || 1; for (let k = 0; k < 4; k++) o[k] /= n; return o; };
  const lin = (t, u, m, j) => { const n = t.length / m - 1, x = u * n, i = Math.min(n - 1, x | 0), f = x - i; return t[i * m + j] * (1 - f) + t[(i + 1) * m + j] * f; };
  // a translated clip at u, w of it, over the pose P (a whole pose of the ninety-six on the body c): its bones, its height, then its contacts, what
  // it holds and the ground. pose: the channels under it, for what the clip does not say. Another version's clip is refused by name
  let OC = null; const OG = f64(3);
  Tr.toca = function (t, u, w, P, c, pose) {
    if (!t || !(w > 0) || t.versao !== E.VERSAO && !E.aceita('clipe ' + t.id, t.versao)) return P; w = Math.min(1, w); u = t.loop ? u - Math.floor(u) : cl(u, 0, 1); pose = pose || N0; if (!P.perna) { P.perna = f64(4); P.pe = f64(2); } P.braco0 = P.braco0 || [f64(4), f64(4)];
    if (!c.hoje && w < 1) return meiaToca(t, u, w, P, c, pose);
    const can = monta(t, u, w, P, c, pose); let o = null; if (P.antes) { P.antes.q.set(P.q); P.antes.v.set(P.v); }
    if (!c.hoje) { o = OC = OC || contatos0(); o.w.fill(0); o.d.fill(0); o.guia = null; if (t.guia) { o.guia = OG; for (let j = 0; j < 3; j++) OG[j] = lin(t.guia, u, 3, j); }
      if (t.contatos) { const K = t.contatos, x = u * NS, i = Math.min(NS - 1, x | 0); for (let i = 0; i < 8; i++) o.d[i] = lin(K.d, u, 8, i); for (let r = 0; r < 2 * NC; r++) { o.w[r] = lin(K.w, u, 2 * NC, r); if (!(o.w[r] > 0.001)) continue; for (let j = 0; j < 3; j++) o.p[r * 3 + j] = lin(K.p, u, 6 * NC, r * 3 + j); slerpEm(M3, K.q, (i * 2 * NC + r) * 4, ((i + 1) * 2 * NC + r) * 4, x - i); for (let j = 0; j < 4; j++) o.q[r * 4 + j] = M3[j]; } }
      if (t.apoio) { for (let i = 0; i < APOIO.length; i++) o.apoio[i] = lin(t.apoio, u, APOIO.length, i); assenta(P, c, o); } }
    resolve(P, c, c.quer || N0, can, o); return P;
  };
  // (a clip coming on or going off, w of it, on the new body: its turns w of the way, as on today's, and w of what the whole clip's answer adds to them —
  // its hands on what they touch, its trunk's help, what it rests on —, found on the whole clip. A contact or the ground asked of a body halfway, that is
  // elsewhere, buries one who faints and throws a hand twice as far)
  let PT1 = null; const TB = { q: f64(4), x: 0, y: 0, z: 0 };
  function meiaToca(t, u, w, P, c, pose) {
    if (!PT1) { PT1 = Tr.poseVazia(); PT1.antes = { q: f64(N * 4), v: f64(N * 3) }; } const Q = copia(PT1, P); if (Q.solo) Q.solo.fill(0); Tr.toca(t, u, 1, Q, c, pose); const can = monta(t, u, w, P, c, pose), q0 = Q.antes.q, v0 = Q.antes.v, a = P.q, b = Q.q;
    for (let o = 0; o < 344; o += 4) { if (q0[o] === b[o] && q0[o + 1] === b[o + 1] && q0[o + 2] === b[o + 2] && q0[o + 3] === b[o + 3]) continue; mulInv(M0, 0, b, o, q0, o); parte(M0, 0, M0, 0, w); mul(M3, 0, M0, 0, a, o); a[o] = M3[0]; a[o + 1] = M3[1]; a[o + 2] = M3[2]; a[o + 3] = M3[3]; }
    for (let i = 0; i < 258; i++) P.v[i] += (Q.v[i] - v0[i]) * w;
    if (P.tomba && Q.solo) P.tomba.y += Q.solo[0] * w * P.s; medePernas(P, can); E.ajuda(P); E.anda(P, c.J);
    // (nothing of a body halfway down goes under the ground deeper than the whole gesture itself does)
    if (t.solo) { let fundo = 0, lo = 9; for (const a of APOIO) { const i = I[a[0]], p = a[2]; fundo = Math.min(fundo, (altPt(Q, i, p[0], p[1], p[2]) - Q.y) / Q.s); lo = Math.min(lo, (altPt(P, i, p[0], p[1], p[2]) - P.y) / P.s); } if (lo < fundo * w) sobe(P, c, fundo * w - lo); }
    const tq = Q.toque, es = Q.estica; resolve(P, c, c.quer || N0, can, null); P.estica = es * w; if (tq) P.toque = tq.map(x => x && { w: x.w * w, p: x.p, d: x.d }); return P;
  }
  function copia(Q, P) { Q.q.set(P.q); Q.v.set(P.v); Q.pai.set(P.pai); Q.perna.set(P.perna); Q.pe.set(P.pe); Q.x = P.x; Q.y = P.y; Q.z = P.z; Q.yaw = P.yaw; Q.s = P.s; Q.folego = P.folego; Q.clavL = P.clavL; Q.clavR = P.clavR; Q.incl = P.incl || 0; Q.tomba = null; if (P.tomba) { TB.q.set(P.tomba.q); TB.x = P.tomba.x; TB.y = P.tomba.y; TB.z = P.tomba.z; Q.tomba = TB; } return Q; }
  // (the channels as they are with w of the clip over the pose)
  function canais(t, u, w, c, pose) {
    const can = Object.assign({}, pose); for (const j in t.canais) can[j] = lin(t.canais[j], u, 1, 0) * w + (pose[j] || 0) * (1 - w); if (t.altura) for (const j in t.altura) can[j] = lin(t.altura[j], u, 1, 0) * w + (pose[j] || 0) * (1 - w);
    if (!c.hoje) for (let k = 0; k < 2; k++) { const n = k ? 'mao' : 'maoL'; if (n in t.canais) can[n] = lin(t.canais[n], u, 1, 0) * w + pega(pose, c, k) * (1 - w); } return can; }
  // (each leg's bend and its foot's pitch, read off the bones)
  function medePernas(P, can) { const q = P.q; for (let k = 0; k < 2; k++) { const o = (I.canelaE + k) * 4, p = (I.peE + k) * 4, x = (I.coxaE + k) * 4; P.perna[k * 2 + 1] = 2 * Math.atan2(q[o], q[o + 3]); P.pe[k] = 2 * Math.atan2(q[p], q[p + 3]); gira(V, 0, q, x, 0, -1, 0); P.perna[k * 2] = Math.atan2(-V[2], -V[1]); can[k ? 'hipR' : 'hipL'] = P.perna[k * 2]; } }
  // (the clip's bones, its height and its grips, w of them over the pose: the answer is the channels as they are now)
  function monta(t, u, w, P, c, pose) {
    inclina(P, 0); const can = canais(t, u, w, c, pose);
    for (const i of t.ossos) { const o = i * 4; nlerp(C, t.q[i], u); if (w < 1) { for (let k = 0; k < 4; k++) A4[k] = P.q[o + k]; slerp(C, A4, C, w); } P.q[o] = C[0]; P.q[o + 1] = C[1]; P.q[o + 2] = C[2]; P.q[o + 3] = C[3]; }
    if (c.hoje) for (let k = 0; k < 2; k++) { P.v[(I.bracoE + k) * 3 + 2] = passo(t, k, u, w, P); }
    medePernas(P, can); P.clavL = can.clavL || 0; P.clavR = can.clavR || 0; if (t.altura) { P.v[0] = can.shift || 0; P.v[1] = altura(can, c) - c.J[1]; deita(P, c, can); }
    for (let k = 0; k < 2; k++) if ((k ? 'grip' : 'gripL') in t.canais || 'grip' in t.canais || !c.hoje && (k ? 'mao' : 'maoL') in t.canais) mao(P, c, k, pega(can, c, k));
    if ('tool' in t.canais || 'wrist' in t.canais) { euler(A, 0, HALF + (can.tool ? can.wrist || 0 : 0), 0, 0); poe(P, I.coisaD, A); }
    if (!c.hoje) { inclina(P, quanto(c, can)); E.ajuda(P); } E.anda(P, c.J); return can;
  }
  // (today's shoulder slides forward with the swing the clip keys: read from its own channel — a turn of the arm alone says it only up to a right angle)
  function passo(t, k, u, w, P) { const c = t.canais[k ? 'shRp' : 'shLp'], old = P.v[(I.bracoE + k) * 3 + 2]; if (!c) return old; const z = cl(-lin(c, u, 1, 0), -1, 1) * H.ombroZ; return old + (z - old) * w; }
  function deita(P, c, can) { const d = can.lie > 0.01 ? can.lie : 0; if (!d) { P.tomba = null; return; } const s = c.s, a = (can.prone ? 1 : -1) * d * HALF, b = -c.med.bacia * s * d; P.tomba = { q: euler(f64(4), 0, a, 0, 0), x: 0, y: 0.16 * s * d + b * Math.cos(a), z: b * Math.sin(a) }; }

  // ------------------------------ back to today's bones ------------------------------
  // (a frame of today's skin for each of its forty-five bones, from a pose on today's body: { q, p } by name — the half joints as the rig makes
  // them. The face's bones are the face's)
  const angulos = q => [Math.asin(-cl(2 * (q[1] * q[2] - q[0] * q[3]), -1, 1)), Math.atan2(2 * (q[0] * q[2] + q[1] * q[3]), 1 - 2 * (q[0] * q[0] + q[1] * q[1])), Math.atan2(2 * (q[0] * q[1] + q[2] * q[3]), 1 - 2 * (q[0] * q[0] + q[2] * q[2]))];
  Tr.volta = function (P) {
    const o = {}; for (const b of E.OSSOS) if (b.apelido && b.apelido !== 'jaw') o[b.apelido] = { q: Array.from(P.g.subarray(b.i * 4, b.i * 4 + 4)), p: Array.from(P.l.subarray(b.i * 3, b.i * 3 + 3)) };
    const meia = (n, pai, a, b) => { slerp(A, a, b, 0.5); mul(C, 0, P.g, pai * 4, A, 0); o[n].q = Array.from(C); }, UM = [0, 0, 0, 1];
    { invMul(B, 0, P.g, 0, P.g, I.peito * 4); const e = angulos(B); euler(A, 0, e[0] / 2, e[1] / 2, e[2] / 2); mul(C, 0, P.g, 0, A, 0); o.spine.q = Array.from(C); o.spine.p = o.chest.p.slice(); }
    { invMul(B, 0, P.g, I.peito * 4, P.g, I.cabeca * 4); const e = angulos(B); euler(A, 0, e[0] / 2, e[1] / 2, e[2] / 2); mul(C, 0, P.g, I.peito * 4, A, 0); o.neck.q = Array.from(C); }
    for (let k = 0; k < 2; k++) { const S = k ? 'R' : 'L', sd = k ? -1 : 1, b = I.bracoE + k; euler(D, 0, 0, 0, sd * H.roll); meia('shH' + S, I.peito, D, P.q.subarray(b * 4, b * 4 + 4)); gira(V, 0, P.g, I.peito * 4, 0, 0, -P.v[b * 3 + 2] / 2); o['shH' + S].p = o['sh' + S].p.map((x, i) => x + P.s * V[i]);
      meia('elH' + S, b, UM, P.q.subarray((b + 6) * 4, (b + 6) * 4 + 4)); meia('hpH' + S, I.bacia, UM, P.q.subarray((I.coxaE + k) * 4, (I.coxaE + k) * 4 + 4)); meia('knH' + S, I.coxaE + k, UM, P.q.subarray((I.canelaE + k) * 4, (I.canelaE + k) * 4 + 4)); }
    return o;
  };
  // (what the hands were taken to and how far from it they came — { w, erro, solta: how much of it these arms let go }, or null for a hand that touches nothing —, and the heights of the
  // points a body rests on: for the proofs and for who looks for the gestures to make again)
  Tr.alvos = (P, c) => [0, 1].map(k => { const a = P.toque && P.toque[k]; if (!a) return null; const m = meio(P, c, k, a.d); return { w: a.w, solta: P.solta ? P.solta[k] : 0, p: a.p, erro: Math.hypot(a.p[0] - m[0], a.p[1] - m[1], a.p[2] - m[2]) }; });
  const meio = (P, c, k, d) => { const mo = I.maoE + k; gira(V, 0, P.g, mo * 4, (k ? 1 : -1) * c.med.palmaX + (d ? d[0] : 0), -c.med.palmaY + (d ? d[1] : 0), d ? d[2] : 0); return [P.l[mo * 3] + P.s * V[0], P.l[mo * 3 + 1] + P.s * V[1], P.l[mo * 3 + 2] + P.s * V[2]]; };
  Tr.alturas = (P, c) => APOIO.map(a => altPt(P, I[a[0]], ...a[c.hoje ? 1 : 2]) - P.y);
  Object.assign(Tr, { mede, veste, meio });
  if (typeof module !== 'undefined' && module.exports) module.exports = Tr;
})(typeof window !== 'undefined' && window.G || {});
