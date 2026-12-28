'use strict';
// ============================================================
//  Esqueleto: the bones of a person and their measures, in one
//  place (patch G, contract 4.1; D-1461 to D-1463). Two tables:
//   · HOJE — the 45 bones the game is drawn with today and today's
//     measures (the shoulders 47 cm apart, the hips at 0.88): read
//     by the rig (people3d.js), the stride (anim-gait.js), the
//     animator, the shape (feicao.js), the body's shader
//     (body3d.js), the clay in Python (arte/esqueleto.py asks this
//     very file for its JSON) and the proofs. No other file writes
//     one of these numbers by hand (rule 907);
//   · the 96 places of the new body beside it (N, OSSOS, I, MED,
//     juntas, ajuda, passa, aluga): made, proven and not drawn yet.
//     A new bone answers by its new name and by today's nickname.
//  Pure: no world, no chance, no three.js, no DOM. The mesh, the
//  clip or the pack made for another VERSAO is refused by name.
//    node js/esqueleto.js        → both tables as JSON
//    node qa/visual/esqueleto.js → the proof
// ============================================================
(function (G) {
  const E = G.Esqueleto = {};
  E.VERSAO = 1; // (up at every change of the 96: a place, a parent, an order)
  const VEZES = new Map(); E.negadas = []; E.vezes = x => VEZES.get(x) || 0; const nega = (nome, por) => { const x = `${nome}: ${por}`, n = VEZES.get(x) || 0; if (!n && E.negadas.length < 200) E.negadas.push(x); if (n || VEZES.size < 200) VEZES.set(x, n + 1); return false; };
  const sm = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  const r9 = x => Math.round(x * 1e9) / 1e9; // (a sum of measures says the number one would write)

  // ------------------------------ today's: 45 bones and their measures (metres, a body of 1.75 m) ------------------------------
  const H = E.HOJE = { N: 45, VERSAO: 2 }; // (VERSAO: js/bodymesh.js's own v)
  const M = H.MED = {
    altura: 1.75,
    bacia: 0.92, tronco: 0.06, pescoco: 0.56,             // the pelvis off the ground; up to the trunk's joint; from there to the head's
    ombroX: 0.235, ombroDY: 0.46, ombroZ: 0.03,           // the shoulder in the trunk's frame: out, up; how far it slides forward as the arm goes up
    braco: 0.3, antebraco: 0.29, roll: 0.6,               // the arm's two bones; how far the arms are open as modelled (radians)
    no: 0.092, palmaX: 0.027, palmaY: 0.076,              // the wrist to the knuckles; the middle of the closed fist, from the wrist
    polegar: [0.0076, 0.0238, 0.0324],                    // the thumb's joint: across, down, toward the front
    quadrilX: 0.095, quadrilDY: -0.04,                    // the hip in the pelvis's frame
    coxa: 0.44, canela: 0.4, tornozeloZ: 0.02,            // the leg's two bones; the ankle a hair forward of the shin's line
    sola: 0.044, calcanhar: 0.062, bola: 0.122,           // from the ankle: down to the sole, back to the heel, forward to the ball
    ponta: 0.118, pontaY: -0.035, dedos: 0.07,            // from the ankle to the toes' joint; the toes' length
    axila: 1.305,                                         // a crutch's pad under the arm, off the ground
    capaZ: 0.11, capa: 0.45, carga: [0.3, 0.26],          // the cloak's joint behind the shoulders and its lower one; a load before the chest
  };
  M.peito = r9(M.bacia + M.tronco); M.cabeca = r9(M.peito + M.pescoco); M.ombroY = r9(M.peito + M.ombroDY);
  M.quadrilY = r9(M.bacia + M.quadrilDY); M.perna = r9(M.coxa + M.canela); M.tornozelo = r9(M.quadrilY - M.perna);
  M.bracoTodo = r9(M.braco + M.antebraco); M.troncoTodo = r9(M.tronco + M.pescoco); M.topo = r9(M.altura - M.cabeca); M.pe = r9(M.calcanhar + M.bola);
  // the bones, in the order of js/bodymesh.js: [name, the frame it hangs from, its joint in that frame] — the left ones; a right one
  // is its left one mirrored
  const SIDE = (n, p, j) => [[n + 'L', p, j], [n + 'R', p.endsWith('L') ? p.slice(0, -1) + 'R' : p, [-j[0], j[1], j[2]]]];
  const HL = [['pel', null, [0, M.bacia, 0]], ['spine', 'pel', [0, M.tronco, 0]], ['chest', 'pel', [0, M.tronco, 0]], ['neck', 'chest', [0, M.pescoco, 0]], ['head', 'chest', [0, M.pescoco, 0]],
    ...SIDE('sh', 'chest', [M.ombroX, M.ombroDY, 0]), ...SIDE('shH', 'chest', [M.ombroX, M.ombroDY, 0]), ...SIDE('fa', 'shL', [0, -M.braco, 0]), ...SIDE('elH', 'shL', [0, -M.braco, 0]),
    ...SIDE('hd', 'faL', [0, -M.antebraco, 0]), ...SIDE('fg', 'hdL', [0, -M.no, 0]), ...SIDE('tb', 'hdL', [-M.polegar[0], -M.polegar[1], M.polegar[2]]),
    ...SIDE('th', 'pel', [M.quadrilX, M.quadrilDY, 0]), ...SIDE('hpH', 'pel', [M.quadrilX, M.quadrilDY, 0]), ...SIDE('sn', 'thL', [0, -M.coxa, 0]), ...SIDE('knH', 'thL', [0, -M.coxa, 0]),
    ...SIDE('ft', 'snL', [0, -M.canela, M.tornozeloZ]), ...SIDE('toe', 'ftL', [0, M.pontaY, M.ponta]),
    ['skF', 'pel', [0, M.quadrilDY, 0]], ['skB', 'pel', [0, M.quadrilDY, 0]], ...SIDE('sk', 'pel', [M.quadrilX, M.quadrilDY, 0]),
    ['clk1', 'chest', [0, M.ombroDY, -M.capaZ]], ['clk2', 'clk1', [0, -M.capa, 0]], ['torch', 'hdL', [0, 0, 0]], ['tool', 'hdR', [M.palmaX, -M.palmaY, 0]], ['carry', 'chest', [0, M.carga[0], M.carga[1]]],
    // (the face's: turned from the head, their hinges the mesh's own — BODYMESH.face)
    ['jaw', 'head', null], ['lidUL', 'head', null], ['lidUR', 'head', null], ['lidLL', 'head', null], ['lidLR', 'head', null]];
  H.I = {}; HL.forEach((b, i) => { H.I[b[0]] = i; });
  // where each joint is as modelled: standing, the arms open by the roll — of the grown one, or of a body with a child's proportions (the
  // lengths along the bones stretched, as the rig does: the width of the hips and the hand keep theirs)
  H.lugares = prop => {
    const pr = prop || { perna: 1, braco: 1, tronco: 1 }, S = Math.sin(M.roll), C = Math.cos(M.roll), arm = /^(sh|shH|fa|elH|hd|fg|tb)[LR]$/, out = [];
    const K = n => (n === 'pel' || /^(sn|knH|ft)[LR]$/.test(n) ? pr.perna : /^(fa|elH|hd)[LR]$/.test(n) ? pr.braco : /^(spine|chest|neck|head|sh[LR]|shH[LR]|clk1)$/.test(n) ? pr.tronco : 1);
    for (const [nome, pai, j] of HL) { if (!j) { out.push(null); continue; }
      const k = pai === null ? [0, 0, 0] : out[H.I[pai]], a = pai && arm.test(pai) ? (/R$/.test(pai) ? -1 : 1) : 0, jy = j[1] * K(nome);
      out.push([r9(k[0] + (a ? C * j[0] - a * S * jy : j[0])), r9(k[1] + (a ? a * S * j[0] + C * jy : jy)), r9(k[2] + j[2])]); }
    return out; };
  { const lug = H.lugares(); H.OSSOS = HL.map(([nome, pai, j], i) => ({ i, nome, pai, lado: /R$/.test(nome) ? 1 : /L$/.test(nome) ? 0 : -1, j, p: lug[i] })); }
  // a child's proportions against a grown one of the same scale, by the years (D-639): the head bigger, the legs and the arms shorter,
  // the trunk as long as keeps the height
  // (the head by what is measured in children: 1.55 at three, 1.34 at six, 1.17 at nine, 1.05 at twelve — with 1.3 at birth and gone by thirteen a child of nine had a small man's head, and read as one: D-1429)
  H.proporcao = idade => { const ch = 1 - sm(0, 15, idade); const cabeca = 1 + 0.8 * Math.pow(1 - Math.min(1, idade / 15), 1.7), perna = 1 - 0.22 * ch, braco = 1 - 0.12 * ch;
    return { cabeca, perna, braco, tronco: (M.altura - M.bacia * perna - M.topo * cabeca) / M.troncoTodo }; };

  // ------------------------------ the 96 places of the new body ------------------------------
  // Its measures (1.75 m): the shoulders 35.5 cm apart, the hips 5 cm higher, the shin as long as the thigh
  const W = E.MED = {
    altura: 1.75, bacia: 0.97, lombar: 1.03, dorso: 1.16, peito: 1.29, pescoco: 1.475, pescoco2: 1.54, cabeca: 1.605,
    ombroX: 0.1775, ombroY: 1.44, claviculaX: 0.022, claviculaZ: 0.035, escapulaX: 0.15, escapulaZ: -0.035,
    braco: 0.325, antebraco: 0.255, roll: 0.6, cotovelo: 15 * Math.PI / 180,
    no: 0.09, palmaX: 0.027, palmaY: 0.076, dedo: [0.045, 0.026], curva: [0.3, 0.42, 0.28], // (a finger's first two bones; how far each of the three is curled at rest)
    quadrilX: 0.09, quadrilY: 0.93, coxa: 0.43, canela: 0.43, tornozelo: 0.07, tornozeloZ: 0, ponta: 0.125, pontaY: -0.045,
    sola: 0.074, calcanhar: 0.062, bola: 0.129, olho: 0.012, olhoX: 0.032, olhoY: 1.7,
  };
  // the places of the skin a hand goes to — what a clip's contact is kept by (js/tradutor.js): [the bone that carries it, where it is on
  // today's body, where it is on the new one], standing at rest; to its left where it is not in the middle, the right one mirrored.
  // Today's are measured on the mesh; the new ones are the proportions until that body is sculpted — then measured on it
  E.MARCOS = {
    boca: ['cabeca', [0, 1.6145, 0.11], [0, 1.633, 0.098]], olhos: ['cabeca', [0, 1.7036, 0.107], [0, 1.7, 0.091]], testa: ['cabeca', [0, 1.74, 0.1], [0, 1.732, 0.088]],
    face: ['cabeca', [0.07, 1.64, 0.07], [0.062, 1.66, 0.06]], queixo: ['cabeca', [0, 1.57, 0.095], [0, 1.592, 0.084]], nuca: ['cabeca', [0, 1.6, -0.075], [0, 1.6, -0.078]], alto: ['cabeca', [0, 1.75, 0], [0, 1.75, -0.008]],
    ombro: ['peito', [0.2, 1.46, 0.02], [0.155, 1.462, 0.01]], peito: ['peito', [0, 1.33, 0.1], [0, 1.33, 0.095]], estomago: ['peito', [0, 1.14, 0.1], [0, 1.16, 0.092]], dorso: ['peito', [0, 1.28, -0.11], [0, 1.28, -0.115]],
    ventre: ['bacia', [0, 1, 0.105], [0, 1.045, 0.095]], cintura: ['bacia', [0.155, 1.02, 0], [0.14, 1.065, 0]], rins: ['bacia', [0, 1.04, -0.1], [0, 1.08, -0.1]],
    virilha: ['coxa', [0.095, 0.88, 0.075], [0.09, 0.93, 0.07]], joelho: ['coxa', [0.095, 0.44, 0.06], [0.09, 0.5, 0.055]],
  };
  E.N = 96;
  const G0 = 'guiado', AJ = 'ajudante', CO = 'coisa', AL = 'alugado';
  // [new name, today's nickname, parent, level, way, joint: its place in the body at rest]; a pair (E, D) by the left one's place
  const L = []; const um = (...a) => L.push(a), par = (n, ap, pai, nv, jt, p) => { for (const s of ['E', 'D']) L.push([n + s, ap && ap + (s === 'E' ? 'L' : 'R'), pai && pai.replace(/\*$/, s), nv, jt, s === 'E' ? p : [-p[0], p[1], p[2]]]); };
  const SR = Math.sin(W.roll), CR = Math.cos(W.roll), SC = Math.sin(W.cotovelo), CC = Math.cos(W.cotovelo);
  const OM = [W.ombroX, W.ombroY, 0], noBraco = t => [OM[0] + SR * t, OM[1] - CR * t, 0], CT = noBraco(W.braco);
  // (the forearm at rest bent forward by the elbow: a place in its frame — across, along, toward the front — in the body)
  const noAnte = (x, y, z) => { const v = CC * y + SC * z, f = CC * z - SC * y; return [CT[0] + CR * x - SR * v, CT[1] + SR * x + CR * v, CT[2] + f]; };
  const PU = -W.antebraco;
  um('bacia', 'pel', null, 2, G0, [0, W.bacia, 0]); um('lombar', 'spine', 'bacia', 0, G0, [0, W.lombar, -0.01]); um('dorso', null, 'lombar', 1, G0, [0, W.dorso, -0.02]); um('peito', 'chest', 'dorso', 2, G0, [0, W.peito, -0.025]);
  um('pescoco1', 'neck', 'peito', 1, G0, [0, W.pescoco, -0.03]); um('pescoco2', null, 'pescoco1', 0, G0, [0, W.pescoco2, -0.018]); um('cabeca', 'head', 'pescoco2', 2, G0, [0, W.cabeca, -0.008]); um('mandibula', 'jaw', 'cabeca', 0, G0, [0, 1.655, -0.002]);
  par('olho', null, 'cabeca', 0, G0, [W.olhoX, W.olhoY, 0.079]);
  par('clavicula', null, 'peito', 0, AJ, [W.claviculaX, W.ombroY - 0.008, W.claviculaZ]); par('escapula', 'shH', 'clavicula*', 0, AJ, [W.escapulaX, W.ombroY + 0.005, W.escapulaZ]);
  par('braco', 'sh', 'escapula*', 2, G0, OM); par('torcaoBraco', null, 'braco*', 0, AJ, noBraco(W.braco * 0.35)); par('cotovelo', 'elH', 'braco*', 0, AJ, CT);
  par('antebraco', 'fa', 'braco*', 2, G0, CT); par('giro', null, 'antebraco*', 0, AJ, noAnte(0, PU * 0.6, 0)); par('mao', 'hd', 'antebraco*', 2, G0, noAnte(0, PU, 0)); par('palma', null, 'mao*', 0, G0, noAnte(0, PU - 0.055, -0.018));
  // (the fingers, thumb to little, three bones each: across the hand by z, a little shorter to the outside)
  { const F = [['indicador', 0.027, 0], ['medio', 0.0085, 0.003], ['anelar', -0.0095, 0], ['minimo', -0.026, -0.009]], c = W.curva;
    for (const [s, sd] of [['E', 1], ['D', -1]]) {
      const at = (x, y, z) => { const q = noAnte(x, y, z); return [q[0] * sd, q[1], q[2]]; };
      const tb = [[-0.006, PU - 0.02, 0.026], [-0.012, PU - 0.05, 0.047], [-0.016, PU - 0.078, 0.058]];
      tb.forEach((q, k) => um('polegar' + (k + 1) + s, k ? null : 'tb' + (sd > 0 ? 'L' : 'R'), k ? 'polegar' + k + s : 'mao' + s, k ? 0 : 1, G0, at(...q)));
      for (const [n, z, e] of F) { let x = 0, y = PU - W.no - e, a = 0;
        for (let k = 0; k < 3; k++) { um(n + (k + 1) + s, k || n !== 'medio' ? null : 'fg' + (sd > 0 ? 'L' : 'R'), k ? n + k + s : 'palma' + s, !k && (n === 'indicador' || n === 'medio') ? 1 : 0, G0, at(x, y, z)); if (k < 2) { a += c[k]; const l = W.dedo[k] * (n === 'minimo' ? 0.78 : n === 'medio' ? 1.06 : 1); x -= Math.sin(a) * l; y -= Math.cos(a) * l; } } } } }
  const QD = [W.quadrilX, W.quadrilY, 0], JO = [QD[0], QD[1] - W.coxa, 0], TO = [JO[0], JO[1] - W.canela, W.tornozeloZ];
  par('quadril', 'hpH', 'bacia', 0, AJ, QD); par('coxa', 'th', 'bacia', 2, G0, QD); par('torcaoCoxa', null, 'coxa*', 0, AJ, [QD[0], QD[1] - W.coxa * 0.4, 0]); par('joelho', 'knH', 'coxa*', 0, AJ, JO);
  par('canela', 'sn', 'coxa*', 2, G0, JO); par('pe', 'ft', 'canela*', 2, G0, TO); par('ponta', 'toe', 'pe*', 0, G0, [TO[0], TO[1] + W.pontaY, TO[2] + W.ponta]); par('dedao', null, 'pe*', 0, G0, [TO[0] - 0.024, TO[1] + W.pontaY, TO[2] + W.ponta + 0.008]);
  um('costelas', null, 'dorso', 0, AJ, [0, 1.25, 0.01]); um('barriga', null, 'lombar', 0, AJ, [0, 1.06, 0.03]);
  { const pm = s => { const q = noAnte(-W.palmaX, PU - W.palmaY, 0); return [q[0] * s, q[1], q[2]]; };
    um('coisaD', 'tool', 'maoD', 1, CO, pm(-1)); um('coisaE', 'torch', 'maoE', 1, CO, pm(1)); }
  um('carga', 'carry', 'peito', 0, CO, [0, 1.28, 0.26]); um('costas', null, 'peito', 0, CO, [0, 1.25, -0.16]);
  um('saiaF', 'skF', 'bacia', 2, AL, [0, W.quadrilY, 0]); um('saiaT', 'skB', 'bacia', 2, AL, [0, W.quadrilY, 0]); um('saiaE', 'skL', 'bacia', 1, AL, QD); um('saiaD', 'skR', 'bacia', 1, AL, [-QD[0], QD[1], 0]);
  um('capa1', 'clk1', 'peito', 2, AL, [0, W.ombroY, -0.11]); um('capa2', 'clk2', 'capa1', 0, AL, [0, W.ombroY - 0.45, -0.11]);
  for (let k = 0; k < 10; k++) um('aluga' + k, null, 'cabeca', 0, AL, [0, W.cabeca, -0.008]); // (whose they are, and where from, their renter says: E.aluga, P.pai)

  // ------------------------------ quaternions, by hand: [x, y, z, w] in flat arrays ------------------------------
  // (o = a · b: b first, then a)
  function mul(o, i, a, j, b, k) { const ax = a[j], ay = a[j + 1], az = a[j + 2], aw = a[j + 3], bx = b[k], by = b[k + 1], bz = b[k + 2], bw = b[k + 3];
    o[i] = aw * bx + ax * bw + ay * bz - az * by; o[i + 1] = aw * by - ax * bz + ay * bw + az * bx; o[i + 2] = aw * bz + ax * by - ay * bx + az * bw; o[i + 3] = aw * bw - ax * bx - ay * by - az * bz; return o; }
  // (o = a · b⁻¹, and o = a⁻¹ · b)
  const T1 = new Float64Array(4), T2 = new Float64Array(4), S1 = new Float64Array(4), S2 = new Float64Array(4);
  const inv = (o, a, j) => { o[0] = -a[j]; o[1] = -a[j + 1]; o[2] = -a[j + 2]; o[3] = a[j + 3]; return o; };
  const mulInv = (o, i, a, j, b, k) => mul(o, i, a, j, inv(T1, b, k), 0), invMul = (o, i, a, j, b, k) => mul(o, i, inv(T1, a, j), 0, b, k);
  // (a vector turned by the quaternion at q[j])
  function gira(o, i, q, j, x, y, z) { const qx = q[j], qy = q[j + 1], qz = q[j + 2], qw = q[j + 3]; const tx = 2 * (qy * z - qz * y), ty = 2 * (qz * x - qx * z), tz = 2 * (qx * y - qy * x);
    o[i] = x + qw * tx + qy * tz - qz * ty; o[i + 1] = y + qw * ty + qz * tx - qx * tz; o[i + 2] = z + qw * tz + qx * ty - qy * tx; return o; }
  // (a turn made k times as big, about its own axis)
  function parte(o, i, q, j, k) { let x = q[j], y = q[j + 1], z = q[j + 2], w = q[j + 3]; if (w < 0) { x = -x; y = -y; z = -z; w = -w; } const s = Math.hypot(x, y, z); if (s < 1e-9) { o[i] = o[i + 1] = o[i + 2] = 0; o[i + 3] = 1; return o; }
    const a = Math.atan2(s, w) * k, f = Math.sin(a) / s; o[i] = x * f; o[i + 1] = y * f; o[i + 2] = z * f; o[i + 3] = Math.cos(a); return o; }
  // (Euler's three, in the rig's order: Y, then X, then Z)
  function euler(o, i, x, y, z) { const a = Math.sin(x / 2), A = Math.cos(x / 2), b = Math.sin(y / 2), B = Math.cos(y / 2), c = Math.sin(z / 2), C = Math.cos(z / 2);
    o[i] = a * B * C + A * b * c; o[i + 1] = A * b * C - a * B * c; o[i + 2] = A * B * c - a * b * C; o[i + 3] = A * B * C + a * b * c; return o; }
  E.Q = { mul, mulInv, invMul, gira, parte, euler };

  // ------------------------------ the list, its names, its rest ------------------------------
  E.I = {}; E.OSSOS = L.map(([nome, ap, pai, nivel, jeito, p], i) => { E.I[nome] = i; if (ap) E.I[ap] = i; return { i, nome, apelido: ap || null, pai: pai === null ? -1 : E.I[pai], lado: /E$/.test(nome) ? 0 : /D$/.test(nome) ? 1 : -1, p: p.map(r9), q: [0, 0, 0, 1], nivel, jeito }; });
  const I = E.I, OS = E.OSSOS, N = E.N;
  // (the frames at rest: upright and facing +z; the arms' open by the roll, from the elbow down bent forward, the fingers' curled)
  { const c = W.curva; for (const b of OS) { const sd = b.lado === 1 ? -1 : 1, q = b.q;
      if (/^(braco|torcaoBraco|cotovelo|antebraco|giro|mao|palma|polegar\d|indicador\d|medio\d|anelar\d|minimo\d|coisa)[ED]$/.test(b.nome)) {
        const el = /^(braco|torcaoBraco)/.test(b.nome) ? 0 : b.nome.startsWith('cotovelo') ? W.cotovelo / 2 : W.cotovelo; const a = new Float64Array(4), f = new Float64Array(4);
        euler(a, 0, 0, 0, sd * W.roll); euler(f, 0, -el, 0, 0); mul(q, 0, a, 0, f, 0);
        const d = b.nome.match(/^(indicador|medio|anelar|minimo)(\d)/); if (d) { let z = 0; for (let k = 0; k < +d[2]; k++) z += c[k]; euler(f, 0, 0, 0, -sd * z); mul(a, 0, q, 0, f, 0); for (let k = 0; k < 4; k++) q[k] = a[k]; }
        if (b.jeito === CO) { euler(f, 0, Math.PI / 2, 0, 0); mul(a, 0, q, 0, f, 0); for (let k = 0; k < 4; k++) q[k] = a[k]; } } // (a thing's frame: its haft through the fist, D-337)
      for (let k = 0; k < 4; k++) q[k] = r9(q[k]); } }
  const PAI = Int16Array.from(OS, b => b.pai), JUN = new Float32Array(N * 3), GIR = new Float64Array(N * 4); OS.forEach((b, i) => { JUN.set(b.p, i * 3); GIR.set(b.q, i * 4); });
  // (an arm's turn is counted in the chest, its place carried by the blade: the blade's share of a raise moves the shoulder, never the
  // hand's own turn — a clip says where the arm goes, the helpers how the shoulder gets there)
  const GPAI = PAI.slice(); for (const s of ['E', 'D']) GPAI[I['braco' + s]] = I.peito;
  E.PAI = PAI; E.GIRO_PAI = GPAI;
  E.NIVEIS = [96, 30, 18]; // (up to 10 m, up to 26, beyond: how many bones a level writes of its own)

  // ------------------------------ this person's joints ------------------------------
  // eixos: what the shape says of the bones — { idade (years), ombro, bacia, pernaTronco, maosPes, gordura, pescoco (in deviations, −2.5 to 2.5), nanismo
  // (0 or 1), prop: { cabeca, perna, braco, tronco } (instead of the years') }: E.EIXOS, what this door reads and what each one moves; the others of a
  // person's shape (the height is the row's scale; the muscle, the belly, the face) move no bone, and a number that is none is refused by name —; null: the grown one of the table. { hoje: true, prop }: today's body, its
  // places under the new names (the waist, the neck and the shoulder one joint each, as it has them) and its own frames at rest
  // (out.giros). The places as modelled, metres, for a body of 1.75 m: the size is the row's scale
  E.EIXOS = { idade: 'a proporção dos anos', ombro: 'a largura dos ombros', bacia: 'a largura dos quadris', pernaTronco: 'as pernas contra o tronco', maosPes: 'o tamanho das mãos e dos pés', gordura: 'os braços e as coxas mais afastados', pescoco: 'o comprimento do pescoço', nanismo: 'os membros curtos' };
  const cl = x => Math.max(-2.5, Math.min(2.5, +x || 0));
  const PERNA = new Set(['quadril', 'coxa', 'torcaoCoxa', 'joelho', 'canela', 'pe', 'ponta', 'dedao', 'saia'].flatMap(n => ['E', 'D', 'F', 'T'].map(s => I[n + s])).filter(i => i !== undefined));
  const CABECA = new Set(['cabeca', 'mandibula', 'olhoE', 'olhoD'].map(n => I[n]).concat([...Array(10)].map((_, k) => 86 + k))), MAO = i => i >= I.maoE && i <= I.minimo3D && i !== undefined || i === I.coisaD || i === I.coisaE;
  const BRACO = i => (i >= I.bracoE && i <= I.giroD) || MAO(i);
  E.juntas = function (eixos, out) {
    out = out || new Float32Array(N * 3); if (eixos && eixos.hoje) return velho(out, eixos.prop || null); out.giros = null; out.med = W;
    if (!eixos) { out.set(JUN); out.prop = null; return out; }
    for (const k in E.EIXOS) if (eixos[k] !== undefined && eixos[k] !== null && !Number.isFinite(+eixos[k])) nega(`o eixo ${k}`, 'sem número: fica no meio');
    // (the short limbs — nanismo —: against a body of the same scale, three quarters of the grown one's, the leg two thirds and the arm four fifths: the
    // hand still reaches the mouth and the forehead, and the hip just about, as a person's of that body does; whoever sculpts it measures it again)
    const id = Number.isFinite(parseFloat(eixos.idade)) ? +eixos.idade : 30, an = eixos.nanismo ? 1 : 0, pt = cl(eixos.pernaTronco), P = eixos.prop || H.proporcao(id), c = P.cabeca * (1 + 0.12 * an), pe = P.perna * (1 + 0.012 * pt) * (1 - 0.32 * an), br = P.braco * (1 - 0.18 * an);
    // (the trunk takes what is left of the height, or the row's scale would lie about it)
    const tr = (W.altura - W.quadrilY * pe - (W.altura - W.cabeca) * c) / (W.cabeca - W.quadrilY), mp = 1 + 0.02 * cl(eixos.maosPes), ho = W.quadrilY * pe;
    // (a long neck in the same height: the shoulders' line lower, all the trunk a little shorter)
    const nk = 0.0048 * cl(eixos.pescoco), y = q => { if (q < W.quadrilY) return q * pe; const h = ho + (q - W.quadrilY) * tr; return !nk || q >= W.cabeca ? h : h - nk * (q <= W.pescoco ? (q - W.quadrilY) / (W.pescoco - W.quadrilY) : (W.cabeca - q) / (W.cabeca - W.pescoco)); }, dx = 0.006 * cl(eixos.ombro) + 0.002 * cl(eixos.gordura), qx = 0.004 * cl(eixos.bacia) + 0.002 * cl(eixos.gordura);
    for (let i = 0; i < N; i++) { const o = i * 3, X = JUN[o], Y = JUN[o + 1], Z = JUN[o + 2], sd = X < 0 ? -1 : 1;
      if (CABECA.has(i)) { out[o] = X * c; out[o + 1] = y(W.cabeca) + (Y - W.cabeca) * c; out[o + 2] = Z * c; }
      else if (BRACO(i)) { const sx = sd * W.ombroX, n = MAO(i) ? I['mao' + (sd < 0 ? 'D' : 'E')] * 3 : -1, k = br * mp; // (the hand by its own size from the wrist, the arm from the shoulder)
        const ax = n < 0 ? X : JUN[n], ay = n < 0 ? Y : JUN[n + 1], az = n < 0 ? Z : JUN[n + 2]; out[o] = sx + sd * dx + (ax - sx) * br + (X - ax) * k; out[o + 1] = y(W.ombroY) + (ay - W.ombroY) * br + (Y - ay) * k; out[o + 2] = az * br + (Z - az) * k; }
      else { const lat = PERNA.has(i) && Math.abs(X) > 0.01 ? sd * qx : i >= I.claviculaE && i <= I.escapulaD ? sd * dx * Math.abs(X) / W.ombroX : 0; out[o] = X + lat; out[o + 1] = y(Y); out[o + 2] = Z * (i >= I.peE && i <= I.dedaoD ? mp : 1); } }
    out.prop = { cabeca: c, perna: pe, braco: br, tronco: tr }; return out;
  };
  // (today's body in the 96's clothes: each new bone on the old joint it stands for, for the translator to be judged on it)
  const DE = { lombar: 'chest', dorso: 'chest', peito: 'chest', costelas: 'chest', barriga: 'chest', costas: 'chest', pescoco1: 'head', pescoco2: 'head', cabeca: 'head', mandibula: 'head', olho: 'head', aluga: 'head',
    clavicula: 'sh', escapula: 'sh', torcaoBraco: 'sh', giro: 'fa', palma: 'hd', polegar: 'tb', indicador: 'fg', medio: 'fg', anelar: 'fg', minimo: 'fg', torcaoCoxa: 'th', dedao: 'toe' };
  function velho(out, prop) {
    const lug = H.lugares(prop), gi = new Float64Array(N * 4), S = Math.sin(M.roll), C = Math.cos(M.roll);
    for (let i = 0; i < N; i++) { const b = OS[i], sd = b.lado === 1 ? -1 : 1, o = i * 3; const de = DE[b.nome.replace(/\d?[ED]?$/, '')] || DE[b.nome], nome = de ? (/^(chest|head)$/.test(de) ? de : de + (sd < 0 ? 'R' : 'L')) : b.apelido;
      if (b.jeito === CO && b.lado >= 0) { const h = lug[H.I[sd < 0 ? 'hdR' : 'hdL']]; out[o] = h[0] - sd * (C * M.palmaX - S * M.palmaY); out[o + 1] = h[1] - S * M.palmaX - C * M.palmaY; out[o + 2] = h[2]; }
      else { const p = lug[H.I[nome]]; out[o] = p[0]; out[o + 1] = p[1]; out[o + 2] = p[2]; }
      const arm = b.i >= I.bracoE && b.i <= I.minimo3D || b.jeito === CO && b.lado >= 0; euler(S1, 0, 0, 0, arm ? sd * M.roll : 0); if (b.jeito === CO && b.lado >= 0) { euler(S2, 0, Math.PI / 2, 0, 0); mul(gi, i * 4, S1, 0, S2, 0); } else gi.set(S1, i * 4); }
    out.giros = gi; out.med = M; out.prop = prop || { cabeca: 1, perna: 1, braco: 1, tronco: 1 }; return out;
  }

  // ------------------------------ a pose ------------------------------
  // P: q — each bone's own turn in its parent's frame (absolute: the rest is one pose among others; the arm's in the chest's) —, v — how
  // far its joint has slid from its place, in the frame its turn is counted in (a shoulder going forward, the breath) —, the root (x, y, z, yaw — 0
  // looks along +z —, and tomba, a turn of the whole body about the ground: lying), s the body's size, folego the breath, clavL and
  // clavR a shrug (radians, optional), pai: whose each rented bone is now (E.pendura writes it, the rest gives it back). A pose starts at rest
  const QR = new Float64Array(N * 4); for (let i = 0; i < N; i++) { const g = GPAI[i]; if (g < 0) { QR.set([0, 0, 0, 1], 0); continue; } invMul(QR, i * 4, GIR, g * 4, GIR, i * 4); }
  E.pose = function () { return E.repouso({ q: new Float64Array(N * 4), v: new Float64Array(N * 3), g: new Float64Array(N * 4), l: new Float64Array(N * 3), pai: Int16Array.from(PAI), x: 0, y: 0, z: 0, yaw: 0, tomba: null, s: 1, folego: 0, clavL: 0, clavR: 0, versao: E.VERSAO }); };
  E.repouso = function (P) { P.q.set(QR); P.pai.set(PAI); P.v.fill(0); P.x = P.y = P.z = P.yaw = 0; P.tomba = null; P.s = 1; P.folego = 0; P.clavL = P.clavR = 0; return P; };
  // the helpers, filled from the guided ones (never by a clip, rule 901): run again, the same answer
  const DA = new Float64Array(3);
  // (a turn's part about the bone's own length, its Y; what is left is the swing)
  const torce = (o, q, j) => { const y = q[j + 1], w = q[j + 3], n = Math.hypot(y, w); o[0] = o[2] = 0; if (n < 1e-9) { o[1] = 0; o[3] = 1; } else { o[1] = y / n; o[3] = w / n; } return o; };
  E.CLAVICULA = 1 / 6; E.ESCAPULA = 1 / 3; // (of an arm's raise in the chest: the collarbone's, and the blade's with it — a third, the arm the other two)
  E.ajuda = function (P) {
    const q = P.q; for (let k = 0; k < 2; k++) { E.ajudaBraco(P, k); E.ajudaPerna(P, k); }
    const f = P.folego || 0, c = I.costelas * 3, b = I.barriga * 3; P.v[c + 1] = 0.003 * f; P.v[c + 2] = 0.006 * f; P.v[b + 2] = 0.004 * f;
    parte(q, I.costelas * 4, q, I.peito * 4, 0.5); parte(q, I.barriga * 4, q, I.dorso * 4, 0.5);
    return P;
  };
  // (one arm's, one leg's: who moves only that limb)
  E.ajudaBraco = function (P, k) {
      const q = P.q, sd = k ? -1 : 1, br = I.bracoE + k, cl = I.claviculaE + k, es = I.escapulaE + k, hd = I.maoE + k;
      // (the raise: from where the arm is modelled to where it is, the shortest way)
      const rx = sd * SR, ry = -CR; gira(DA, 0, q, br * 4, 0, -1, 0); const w = 1 + rx * DA[0] + ry * DA[1], alto = w < 0.5 ? (1 - w * 2) * (1 - w * 2) * (1 + w * 4) * 0.6 : 0; let cx = ry * DA[2], cy = -rx * DA[2], cz = rx * DA[1] - ry * DA[0];
      // (an arm over the head: every way up is as short there, and the shoulder flipped from one to another within a degree — it goes the way arms go, out and forward)
      cx -= 0.5 * alto; cz += 0.87 * sd * alto; const n = Math.hypot(cx, cy, cz, w);
      if (n < 1e-6) { S1[0] = 0; S1[1] = 0; S1[2] = 1; S1[3] = 0; } else { S1[0] = cx / n; S1[1] = cy / n; S1[2] = cz / n; S1[3] = w / n; }
      parte(q, cl * 4, S1, 0, E.CLAVICULA); const shrug = k ? P.clavR : P.clavL; if (shrug) { euler(S2, 0, 0, 0, sd * shrug); mul(T2, 0, S2, 0, q, cl * 4); for (let j = 0; j < 4; j++) q[cl * 4 + j] = T2[j]; }
      parte(q, es * 4, S1, 0, E.ESCAPULA - E.CLAVICULA);
      torce(S2, q, br * 4); parte(q, (I.torcaoBracoE + k) * 4, S2, 0, -0.5); // (near the shoulder the skin turns half as much about the arm)
      parte(q, (I.cotoveloE + k) * 4, q, (I.antebracoE + k) * 4, 0.5);
      torce(S2, q, hd * 4); parte(q, (I.giroE + k) * 4, S2, 0, 0.5);
  };
  E.ajudaPerna = function (P, k) { const q = P.q, cx = I.coxaE + k; parte(q, (I.quadrilE + k) * 4, q, cx * 4, 0.5); torce(S2, q, cx * 4); parte(q, (I.torcaoCoxaE + k) * 4, S2, 0, -0.5); parte(q, (I.joelhoE + k) * 4, q, (I.canelaE + k) * 4, 0.5); };
  // each bone's frame in the world (P.g the turn, P.l its joint's place) for this person's joints — the chain every other answer reads
  const RT = new Float64Array(4), V = new Float64Array(3);
  // (so: a list of bones, E.abaixo's, whose parents stand where they stood — one arm, one leg —: only those are walked)
  E.anda = function (P, juntas, so) {
    const J = juntas || JUN, R = J.giros || GIR, g = P.g, l = P.l, s = P.s, q = P.q, v = P.v, M = so ? so.length : N;
    euler(RT, 0, 0, P.yaw, 0); let ox = P.x, oy = P.y, oz = P.z;
    if (P.tomba && (!so || !so[0])) { const t = P.tomba; gira(V, 0, RT, 0, t.x || 0, t.y || 0, t.z || 0); ox += V[0]; oy += V[1]; oz += V[2]; mul(T2, 0, RT, 0, t.q, 0); RT.set(T2); }
    for (let n = 0; n < M; n++) { const i = so ? so[n] : n, a = i >= 86 ? P.pai[i] : PAI[i], b = a < 0 ? -1 : GPAI[i] === PAI[i] ? a : GPAI[i], o = i * 3;
      if (a < 0) { mul(g, 0, RT, 0, q, 0); gira(V, 0, RT, 0, J[0] + v[0], J[1] + v[1], J[2] + v[2]); l[0] = ox + s * V[0]; l[1] = oy + s * V[1]; l[2] = oz + s * V[2]; continue; }
      mul(g, i * 4, g, b * 4, q, i * 4);
      // (its place: the parent's frame carries the way between the two joints as modelled)
      const A = a * 4; V[0] = J[o] - J[a * 3]; V[1] = J[o + 1] - J[a * 3 + 1]; V[2] = J[o + 2] - J[a * 3 + 2]; if (R[A + 3] !== 1) { inv(T1, R, A); gira(V, 0, T1, 0, V[0], V[1], V[2]); } gira(V, 0, g, A, V[0], V[1], V[2]); let x = V[0], y = V[1], z = V[2];
      if (v[o] || v[o + 1] || v[o + 2]) { gira(V, 0, g, b * 4, v[o], v[o + 1], v[o + 2]); x += V[0]; y += V[1]; z += V[2]; }
      l[o] = l[a * 3] + s * x; l[o + 1] = l[a * 3 + 1] + s * y; l[o + 2] = l[a * 3 + 2] + s * z; }
    return P;
  };
  // (a bone and all that hangs from it, in order; ate: only down to that bone — an arm to its hand, without the fingers)
  const BAIXO = {}; E.abaixo = function (raiz, ate) { const n = raiz + ' ' + ate; if (BAIXO[n]) return BAIXO[n]; const r = []; for (let i = raiz; i <= (ate === undefined ? 85 : ate); i++) { let a = i; while (a > raiz) a = PAI[a]; if (a === raiz) r.push(i); } return BAIXO[n] = Int16Array.from(r); };
  // the pose into a row (contract 4.4): 96 bones × 2 texels — the turn from the rest, and the place with the scale —: a point p of the mesh
  // goes to  place + scale · (turn · p). nivel 0, 1, 2 (near, middle, far): a bone out of the level repeats its nearest parent in it. The middle one's
  // hand is of three groups — the thumb, the forefinger, the other three —, each one stiff finger with the mean turn of the bones it stands for: a closed
  // hand stays closed
  const GRUPOS = []; for (const s of ['E', 'D']) for (const [de, dd] of [['polegar', ['polegar']], ['indicador', ['indicador']], ['medio', ['medio', 'anelar', 'minimo']]]) { const o = []; for (const d of dd) for (let k = 0; k < 3; k++) o.push([I[d + (k + 1) + s], [0.5, 0.29, 0.21][k]]); GRUPOS.push([I[de + '1' + s], o]); }
  const SO = new Float64Array(4);
  function grupo(P, J, R, linha, [i, ossos]) {
    SO.fill(0); for (const [b, w] of ossos) { mulInv(T2, 0, P.g, b * 4, R, b * 4); const f = SO[0] * T2[0] + SO[1] * T2[1] + SO[2] * T2[2] + SO[3] * T2[3] < 0 ? -w : w; for (let k = 0; k < 4; k++) SO[k] += f * T2[k]; }
    const n = Math.hypot(SO[0], SO[1], SO[2], SO[3]) || 1; for (let k = 0; k < 4; k++) SO[k] /= n; gira(V, 0, SO, 0, J[i * 3], J[i * 3 + 1], J[i * 3 + 2]);
    for (const [b] of ossos) { const o = b * 8; for (let k = 0; k < 4; k++) linha[o + k] = SO[k]; for (let k = 0; k < 3; k++) linha[o + 4 + k] = P.l[i * 3 + k] - P.s * V[k]; linha[o + 7] = P.s; }
  }
  E.passa = function (P, juntas, linha, nivel, andada) { // (andada: true from who has just walked it, as js/tradutor.js leaves it)
    if (P.versao !== E.VERSAO) throw new Error(`uma pose do esqueleto ${P.versao}, este é o ${E.VERSAO}`);
    const J = juntas || JUN, R = J.giros || GIR; linha = linha || new Float32Array(N * 8); if (!andada) E.anda(P, J); nivel = nivel | 0;
    for (let i = 0; i < N; i++) { const o = i * 8; if (nivel && OS[i].nivel < nivel) { let a = P.pai[i]; while (OS[a].nivel < nivel) a = P.pai[a]; for (let k = 0; k < 8; k++) linha[o + k] = linha[a * 8 + k]; continue; }
      mulInv(T2, 0, P.g, i * 4, R, i * 4); gira(V, 0, T2, 0, J[i * 3], J[i * 3 + 1], J[i * 3 + 2]);
      linha[o] = T2[0]; linha[o + 1] = T2[1]; linha[o + 2] = T2[2]; linha[o + 3] = T2[3]; linha[o + 4] = P.l[i * 3] - P.s * V[0]; linha[o + 5] = P.l[i * 3 + 1] - P.s * V[1]; linha[o + 6] = P.l[i * 3 + 2] - P.s * V[2]; linha[o + 7] = P.s; }
    if (nivel === 1) for (const x of GRUPOS) grupo(P, J, R, linha, x);
    return linha;
  };
  // ------------------------------ the rented ten (86 to 95) ------------------------------
  // A person's ten free bones: the tail of the hair, the tip of a shawl, a bag, an ornament that swings. E.aluga(dono, n, nome): dono the person's
  // drawing (the object that is hers: its own ten), nome what is hung ('cabelo', 'xale'), n how many; asked again by the same name, the same places —
  // more of them, where they fit —, another name, others. Without a name a person has one renter only: a second asking for another n is refused, or
  // two things would write the same bones. They are given back by E.devolve(dono, nome) — the thing taken
  // off —, by E.devolve(dono) — the person gone, or her drawing's record used for another —, or by themselves with the object
  const CASA = new WeakMap(); const DE0 = 86, ATE = 95;
  const deQuem = (dono, nome) => (dono && typeof dono === 'object' ? [dono, nome === undefined || nome === null ? '' : String(nome)] : null);
  function aluga(dono, n, nome) {
    const d = deQuem(dono, nome); if (!d) return nega(`alugar para «${typeof dono === 'symbol' ? '?' : dono}»`, 'o dono é o desenho da pessoa, um objeto') || null; if (!(n >= 1) || n > 10) return nega(`alugar ${n} ossos`, 'são de 1 a 10') || null; n = Math.ceil(n);
    let A = CASA.get(d[0]); if (!A) CASA.set(d[0], A = []); const t = A.find(a => a.nome === d[1]); if (t) { const q = t.ate - t.de + 1; if (!d[1] && q !== n) return nega(`alugar ${n} ossos sem nome`, `a mesma pessoa já tem ${q}: diga o nome do que aluga`) || null; if (q >= n) return { de: t.de, ate: t.de + n - 1 }; A.splice(A.indexOf(t), 1); }
    A.sort((a, b) => a.de - b.de); let de = DE0; for (const a of A) { if (a.de - de >= n) break; de = a.ate + 1; } if (de + n - 1 > ATE) { if (t) A.push(t); return null; }
    A.push({ nome: d[1], de, ate: de + n - 1 }); return { de, ate: de + n - 1 };
  }
  Object.assign(E, { aluga }); // (written so: rule 61 of the guard looks for a house's rent being set)
  E.devolve = function (dono, nome) { const d = deQuem(dono, nome), A = d && CASA.get(d[0]); if (!A) return; if (d[1] === '') { CASA.delete(d[0]); return; } const k = A.findIndex(a => a.nome === d[1]); if (k >= 0) A.splice(k, 1); };
  // a rented bone hung: on the bone pai (one of the eighty-six, or a rented one before it: a chain), its joint at ponto — a place of this person's body
  // at rest, metres; without it, the parent's own joint — and at rest there, whatever way that bone is modelled. The one door that writes a pose's pai
  // (rule 909): called at each new pose — E.repouso hangs them on the head again —, before the turn of the bone is given (a turn on top of this one)
  E.pendura = function (P, juntas, i, pai, ponto) {
    pai = typeof pai === 'string' ? I[pai] : pai; if (!(i >= DE0 && i <= ATE)) return nega(`pendurar o osso ${i}`, 'só os alugados, 86 a 95'); if (!(pai >= 0 && pai < i)) return nega(`pendurar o osso ${i} em ${pai}`, 'o pai vem antes dele'); if (!juntas || juntas === JUN) return nega(`pendurar o osso ${i}`, 'sem as juntas da pessoa (E.juntas)');
    const J = juntas, R = J.giros || GIR, o = i * 3, a = pai * 3; P.pai[i] = pai; for (let k = 0; k < 3; k++) J[o + k] = ponto ? ponto[k] : J[a + k]; P.v[o] = P.v[o + 1] = P.v[o + 2] = 0; invMul(P.q, i * 4, R, a / 3 * 4, R, i * 4); return true;
  };
  // a mesh, a clip or a pack says the version it was made for: another one is refused, by name. (E.negadas: what was refused, each once —
  // E.vezes how many times: a thing asked at every frame is one line, not ten thousand)
  E.aceita = (nome, versao) => versao === E.VERSAO || nega(nome, `feito para o esqueleto ${versao}, este é o ${E.VERSAO}`);

  // both tables, for who is not JavaScript (arte/esqueleto.py)
  E.dados = () => ({ versao: E.VERSAO, n: N, med: W, ossos: OS, hoje: { versao: H.VERSAO, med: M, ossos: H.OSSOS } });
  if (typeof module !== 'undefined' && module.exports) { module.exports = E; if (require.main === module) process.stdout.write(JSON.stringify(E.dados())); }
})(typeof window !== 'undefined' && window.G || {});
