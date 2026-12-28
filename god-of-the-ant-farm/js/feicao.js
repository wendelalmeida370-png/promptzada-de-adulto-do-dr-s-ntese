'use strict';
// ============================================================
//  Feicao: the shape and the colours a person is drawn with
//  (22a, SOCIEDADE.md §3.2, D-542, D-552 to D-555) — from their
//  genome (G.Genoma), their age, and what the world does to the
//  body. The skin, the hair and the eyes are the genome's colours
//  (the choice B' of the study: v.skin and v.hair are born as ever
//  and are only the seed of the colour of who was born before the
//  genome); the height is the genome's, about the height of their
//  age and sex. The shape is a sum of «targets» (ALVOS): smooth
//  fields of displacement over the body as modelled — the face of
//  the genes (the jaw, the nose, the cheekbones, the lips…), the
//  face of the years (the child's, the old one's), the body (fat,
//  thin, strong, the shoulders, the belly of a pregnancy, a limb
//  lost) and the face's movements (a smile, a frown) — each one
//  the same field on every mesh (the skin, the hair, the hats,
//  the clothes): what sits on the head follows the head, what is
//  worn follows the body. Only seen: nothing here is saved,
//  nothing changes the world, nothing draws a chance — one answer
//  a person, kept while what it reads is the same. A person with
//  no genome (a proof's bare person) is drawn as before: of(v)
//  gives null.
// ============================================================
(function (G) {
  const F = G.Feicao = {};
  const MEMO = new Map(); G.worldHooks.push(() => MEMO.clear());
  const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
  const sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

  // ------------------------------ the places of the face and the body (the bind pose, metres; the head grown 1.06) ------------------------------
  const EYE = [0.0371, 1.7036, 0.089], MY = 1.6145, TIP = [0, 1.6603, 0.127], BRIDGE = [0, 1.70, 0.104], NOSTRIL = [0.0146, 1.6561, 0.115];
  const CHEEK = [0.053, 1.6716, 0.07], CHIN = [0, 1.567, 0.098], JAWA = [0.062, 1.592, 0.012], BROW = [0.03, 1.731, 0.094], EAR = [0.093, 1.681, -0.013];
  const TEMPLE = [0.072, 1.722, 0.03], CORNER = [0.024, 1.6145, 0.104];
  const MD = G.Esqueleto.HOJE.MED, ROLL = MD.roll, SH = [MD.ombroX, MD.ombroY, 0], AD = [Math.sin(ROLL), -Math.cos(ROLL), 0]; // (the arm in the bind: from the shoulder, opened by the roll)
  F.PLACES = { EYE, MY, TIP, CHIN, EAR };
  const g2 = (dx, dy, dz, r) => Math.exp(-(dx * dx + dy * dy + dz * dz) / (r * r));
  // a gaussian blob, mirrored on the two sides when c is off the middle: the point moves by d (its x mirrored on the right)
  function blob(o, x, y, z, c, r, d, k) {
    const w0 = g2(x - c[0], y - c[1], z - c[2], r), w1 = c[0] ? g2(x + c[0], y - c[1], z - c[2], r) : 0;
    k = k === undefined ? 1 : k; o[0] += (d[0] * w0 - d[0] * w1) * k; o[1] += d[1] * (w0 + w1) * k; o[2] += d[2] * (w0 + w1) * k;
  }
  // a blob that scales about its centre (mirrored likewise)
  function swell(o, x, y, z, c, r, s, k) {
    k = k === undefined ? 1 : k;
    for (const sd of c[0] ? [1, -1] : [1]) { const cx = c[0] * sd, w = g2(x - cx, y - c[1], z - c[2], r) * s * k; o[0] += (x - cx) * w; o[1] += (y - c[1]) * w; o[2] += (z - c[2]) * w; }
  }
  // how much a point is of the face (in front of the ears, between the brow and the chin) and of the head
  const faceK = (x, y, z) => sm(-0.02, 0.03, z) * sm(1.5, 1.545, y) * sm(1.79, 1.74, y);
  const headK = y => sm(1.52, 1.58, y);
  // out from a limb's axis (a to b), within reach r of it, between its ends: the distance pushed out by f(t) (t 0 at a, 1 at b)
  function limb(o, x, y, z, a, b, r, f) {
    const ab0 = b[0] - a[0], ab1 = b[1] - a[1], ab2 = b[2] - a[2], L2 = ab0 * ab0 + ab1 * ab1 + ab2 * ab2;
    const t = ((x - a[0]) * ab0 + (y - a[1]) * ab1 + (z - a[2]) * ab2) / L2; if (t < -0.15 || t > 1.15) return;
    const tc = clamp(t, 0, 1), q0 = x - (a[0] + ab0 * tc), q1 = y - (a[1] + ab1 * tc), q2 = z - (a[2] + ab2 * tc); const d = Math.hypot(q0, q1, q2);
    if (d > r || d < 1e-5) return; const k = f(t) * sm(r, r * 0.6, d) / d; o[0] += q0 * k; o[1] += q1 * k; o[2] += q2 * k;
  }
  const ARM = sd => [[SH[0] * sd, SH[1], 0], [(SH[0] + AD[0] * MD.bracoTodo) * sd, SH[1] + AD[1] * MD.bracoTodo, 0]];
  const LEG = sd => [[MD.quadrilX * sd, MD.quadrilY, 0], [MD.quadrilX * sd, 0.08, 0.01]];
  // the trunk's girth: out from its middle (an ellipse), more at the belly in front
  function trunk(o, x, y, z, k, belly) {
    if (y < 0.72 || y > 1.52) return; const a = sm(0.72, 0.86, y) * sm(1.52, 1.4, y); const d = Math.hypot(x, z * 1.2); if (d < 1e-4 || d > 0.3) return;
    const armpit = Math.abs(x) > 0.17 && y < 1.4 ? sm(0.2, 0.17, Math.abs(x)) : 1; // (not the arms hanging by it)
    const w = a * armpit * k * sm(0.3, 0.2, d); o[0] += x / d * w; o[2] += (z * 1.2) / d * w;
    if (belly) o[2] += belly * g2(x * 0.7, y - 1.02, 0, 0.16) * sm(-0.02, 0.06, z) * armpit;
  }
  // a child's trunk (D-1428, L-2816, L-2819): a straight tunic of a body — as wide at the middle as at the chest and the hips, as deep, the back's
  // hollow filled; no waist, no chest's V, no shoulders yet. The girth at each height is told by how much of the grown one's it keeps, so
  // nothing swells: rings pushed out from the middle made a pear of it, that read as a pregnancy on a girl of fourteen.
  // (from 1.54 m down, every eight centimetres of the grown body: the side, the front, the back; a smooth curve through them)
  const MENINO = [[1, 1, 1], [1, 1, 1], [1.017, 0.903, 0.952], [1.013, 0.861, 0.928], [0.866, 0.968, 0.914], [1.083, 1.044, 1.088], [1.121, 0.969, 1.162], [1.036, 0.962, 1.073], [0.917, 0.95, 0.915], [0.956, 1.008, 1.011], [1, 1, 1]];
  const curva = (T, u, k) => { const i = clamp(Math.floor(u), 0, T.length - 2), f = clamp(u - i, 0, 1), b = T[i][k], c = T[i + 1][k], a = i ? T[i - 1][k] : b, d = i < T.length - 2 ? T[i + 2][k] : c; return b + 0.5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a))); };
  function menino(o, x, y, z) {
    if (y < 0.5) { const l = LEG(x < 0 ? -1 : 1); return limb(o, x, y, z, l[0], l[1], 0.12, t => -0.01 * g2(t - 0.72, 0, 0, 0.13)); } // (the calf is a grown man's muscle)
    if (y < 0.72 || y > 1.62) return; const ax = Math.abs(x);
    const u = (1.54 - y) / 0.08, kf = curva(MENINO, u, 1), kb = curva(MENINO, u, 2);
    const t = (ax - SH[0]) * AD[0] + (y - SH[1]) * AD[1], q = Math.hypot(ax - SH[0] - AD[0] * t, y - SH[1] - AD[1] * t); // (along the arm, and off its axis)
    const lado = sm(0.27, 0.22, ax) * (ax > 0.1 && y < 1.44 ? sm(0.05, 0.085, q) : 1); // (not the arms hanging by it)
    o[0] += x * (curva(MENINO, u, 0) - 1) * lado; o[2] += z * (kb + (kf - kb) * sm(-0.03, 0.03, z) - 1) * lado;
    // (the shoulders in and down, the whole arm with them: by where they are to be with the arm hanging — the bind holds it away from the body, and a push straight in
    // there lifted the shoulder's ball over the neck's slope as it came down; and little by little from the chest to the arm: beginning at one line, it folded the chest on itself
    // beside the armpit — a dark smudge there, L-2832)
    const sd = Math.sign(x), fora = q < 0.16 ? sm(0.16, 0.1, q) * (1 - 0.35 * sm(0.3, 0.6, t)) : 0, br = fora * sm(0.07, 0.18, ax), solto = sm(-0.05, 0.05, t), c = 1 + (Math.cos(ROLL) - 1) * solto, n = Math.sin(ROLL) * solto;
    const w = Math.max(br * sm(-0.1, 0.0, t), sm(0.1, 0.24, ax) * sm(1.24, 1.38, y) * sm(1.6, 1.5, y));
    o[0] -= sd * w * (OMBRO[0] * c - OMBRO[1] * n); o[1] -= w * (OMBRO[0] * n + OMBRO[1] * c);
    limb(o, x, y, z, [0, 1.46, -0.012], [0, 1.545, 0], 0.085, () => -0.011);
    o[1] += 0.02 * sm(1.36, 1.465, y) * sm(1.56, 1.47, y) * sm(0.2, 0.08, ax) * sm(-0.09, -0.02, z); // (and a short one: the flesh of the shoulders comes up to it)
    if (ax > 0.12) limb(o, x, y, z, [sd * SH[0], SH[1], z * 0], [sd * (SH[0] + AD[0] * 0.54), SH[1] + AD[1] * 0.54, 0], 0.09, f => -0.007 - 0.012 * sm(0.55, 0.1, f)); // (no grown man's arms)
    if (ax > 0.3) { const a = ARM(sd); limb(o, x, y, z, a[0], a[1], 0.09, f => -0.006 * g2(f - 0.66, 0, 0, 0.12)); }
  }
  const OMBRO = [0.055, 0.012]; // (how far in, how far down)
  // (and the grown man's chest taken out of it, as it is seen with the arms hanging: the breast's edge by the armpit, the shoulder's ball and the dip between it and the neck, the shoulder blades — by places, as the face below)
  const TRONCO = [
    [59, 1559, 8, 0, 0, 0], [37, 1559, 82, 0, 0, 0], [43, 1546, -57, 0, 0, 0], [91, 1521, -8, 0, 0, 0], [42, 1505, -71, -0.5, -0.5, 2.5], [133, 1503, 0, -3.5, -5, -3.5], [91, 1496, 10, -1, -1.5, -3],
    [135, 1491, -56, -4, -4, 5], [204, 1489, -15, 1.5, 6, 0], [233, 1489, 15, 0.5, -2.5, -1], [266, 1487, -20, 0, 0, 0], [16, 1484, -75, 1, 1.5, -6.5], [291, 1460, 44, 1, 1.5, 1.5],
    [72, 1459, 23, 2.5, 3.5, 7], [0, 1451, 58, 0, 0, 0], [125, 1446, 23, -1.5, 1.5, 7], [76, 1444, -71, 2, 3, -8], [32, 1441, -87, 0.5, 1.5, -4.5], [107, 1440, 31, 1.5, 1.5, 3],
    [65, 1438, 50, 3, 1.5, 1], [138, 1433, 30, -4, 1, 7.5], [327, 1430, 32, -3.5, -1.5, -1.5], [104, 1427, 52, 0.5, -1.5, -6], [78, 1419, 67, 0, -1.5, -5], [189, 1418, 33, 0, 0, 1.5],
    [162, 1418, 31, 1, 0.5, 10], [152, 1417, -71, -1.5, -1, -8], [224, 1417, 57, 2, 0.5, -3], [133, 1412, 52, -5.5, -3, 5], [104, 1411, 65, -6, -3.5, -3.5], [157, 1400, 46, 3.5, -1.5, 11],
    [108, 1392, -106, -1, -0.5, 12.5], [124, 1388, 69, -8, -4, 11], [62, 1388, 88, -0.5, -0.5, -1.5], [96, 1386, 83, -5.5, -2, -3], [185, 1385, -56, 1, 0, -0.5], [0, 1384, -117, 0, -0.5, 5],
    [151, 1381, 53, 8.5, -2.5, 12.5], [86, 1380, -114, -2, -1, 10.5], [137, 1375, -99, -11.5, -7, -1.5], [143, 1371, 65, 6, -3, 11], [165, 1367, 39, 11, -1, 8], [190, 1366, 8, 1, 0, 0.5],
    [83, 1364, 100, -1.5, 0, -9], [114, 1363, 93, -2.5, 0, -9], [328, 1362, 53, 3, 1, 3.5], [156, 1359, 53, 8.5, -2.5, 7.5], [334, 1356, -50, 2, 0.5, -3], [135, 1355, 85, -3, -3, -3.5],
    [90, 1348, 107, -2, 0, -11], [119, 1345, 100, -4.5, -1, -11.5], [240, 1342, -26, 1.5, 1, 0.5], [159, 1340, 38, 9, -0.5, 5], [153, 1339, 73, -3, -4.5, -1], [16, 1337, 105, 0, 0, 1.5],
    [178, 1334, -11, 12.5, 1, 1], [140, 1333, 90, -8.5, -3.5, -9.5], [71, 1332, 113, -2.5, 0, -8], [113, 1330, -116, -5, -0.5, 14], [113, 1328, 106, -7, -1.5, -14], [0, 1328, -118, 0, 0, -3.5],
    [180, 1327, -53, 1.5, 0, -0.5], [157, 1323, 61, -2.5, -2.5, -2], [133, 1315, 95, -8.5, -2, -11.5], [97, 1314, 110, -5.5, -1, -10], [144, 1305, 80, -8, -1, -9.5],
    [145, 1302, -106, -13.5, -0.5, 18.5], [123, 1297, 95, -6, -0.5, -9], [169, 1296, -85, -16, -1, 13], [102, 1294, 105, -5, -0.5, -7.5], [361, 1289, 52, 0, 0, 0], [73, 1286, 109, -2.5, -0.5, -5],
    [132, 1272, 71, 1.5, 0, 1.5], [170, 1261, 11, 1, 0, 0.5], [104, 1243, 83, 3.5, 0, 7], [154, 1236, 36, 10.5, 0, 7], [0, 1235, -125, 0, 0, -2], [23, 1224, 105, 0, 0, 0],
    [179, 1219, -39, 2.5, 0, -0.5], [109, 1217, -117, -2.5, 0, 6], [160, 1200, 10, 13, -1, 3.5], [123, 1172, 50, 9.5, -0.5, 9], [160, 1170, -53, -10, 1, 5], [139, 1162, 21, 6, -0.5, 2],
    [74, 1156, 84, 0, 0, 0], [133, 1150, -77, -10.5, 2, 12], [130, 1122, -43, -2, 0.5, 1], [451, 1110, -49, 0, 0, 0], [92, 1099, -71, 0.5, 0, -1], [103, 1070, 78, -1, 0, -1.5],
    [156, 973, 0, 0, 0, 0], [33, 955, 111, 0, 0, 0], [595, 954, 22, 0, 0, 0], [13, 953, -109, 0, 0, 0]];
  // a child's face (L-2829), by its places: where each place of the grown head goes on a child of four — [x, y, z of the place, and how far it goes], in millimetres, the
  // two sides alike. By the growth tables (the face's height, the nose, the mouth, the eyes against the skull): the skull is nearly grown and the face under it is not — so
  // the eyes come down to the middle of the head, the forehead is high and round, the nose short and low, the mouth small and near it, the chin next to nothing, the cheeks full
  // and low, the jaw's corner gone, and the head sits low on the neck
  const INFANTE = [
    [0, 1825, -5, 0, -20, 0], [0, 1795, 55, 0, -19, 4], [0, 1765, 84, 0, -19, 5], [0, 1745, 104, 0, -19.5, 6], [0, 1725, 113, 0, -21.5, -1], [0, 1708, 118, 0, -28, -9], [0, 1688, 127, 0, -26, -15],
    [0, 1660, 143, 0, -17, -17], [0, 1645, 114, 0, -13, -7], [0, 1630, 114, 0, -10, -5], [0, 1620, 116, 0, -8, -4], [0, 1614.5, 112, 0, -7.5, -4.5], [0, 1607, 112, 0, -6.5, -5],
    [0, 1592, 106, 0, -3, -6], [0, 1572, 109, 0, 2, -13], [0, 1550, 88, 0, 8, -9], [0, 1545, 60, 0, 5, -4], [0, 1530, 57, 0, 1, -2], [0, 1500, 55, 0, 0, 0], [16, 1729, 108, -1, -18, -3],
    [36, 1738, 98, -2.5, -20.5, -3], [62, 1732, 75, -4, -22.5, -1], [35, 1760, 82, 0, -19, 5], [82, 1735, 25, 1, -21, 1], [90, 1755, -20, 4, -20, 0], [55, 1808, -10, 3, -20, 0],
    [55, 1680, 75, -4, -24, -4], [80, 1685, 40, -6, -22, -2], [92, 1680, 0, -1, -18, 2], [104, 1690, -20, -1, -18, 2], [94, 1655, -5, 0, -15, 2], [37, 1672, 90, -3, -22, -5],
    [55, 1645, 76, 0, -16, 3], [60, 1620, 62, 2, -9, 7], [55, 1598, 60, 1, -3, 4], [80, 1605, 5, -7, -4, 2], [60, 1575, 45, -9, 3, -3], [22, 1562, 95, -4, 4, -11], [32, 1640, 98, -2, -14, -1],
    [18.5, 1655, 117, -3, -16, -9], [12, 1648, 117, -2, -14, -8], [24, 1614.5, 104, -4, -7, -2], [36, 1614.5, 92, -2, -7, 2], [28, 1595, 94, -3, -3, -3], [14, 1680, 112, -2, -25, -9],
    [17, 1700, 99, -3.5, -28, -5], [0, 1620, -85, 0, -10, 2], [0, 1570, -60, 0, -3, 0], [0, 1530, -71, 0, 0, 0], [0, 1690, -122, 0, -19, -2], [0, 1760, -112, 0, -20, -2], [55, 1530, 0, 0, 0, 0],
    [60, 1560, 0, -2, -1, 0], [72, 1600, -30, -4, -7, 0], [85, 1640, -45, -2, -14, 0], [85, 1700, -70, 2, -19, -1]];
  // (and the bones it has not yet: the cheekbone, the hollow under it, the fold by the nose, the jaw's edge taken out, the cheeks filled — it keeps this face until the body grows, at fifteen or so)
  const MACIO = [
    [57.5, 1597, 73.5, 3.5, -0.5, 2.5], [56, 1643, 89.5, 1.5, -1, 2], [81, 1627, 43, 2, -0.5, 1], [30, 1603.5, 95.5, 1, 0, 1.5], [81, 1654, 62.5, 1, -0.5, 0], [67.5, 1629, 68, 4, -1, 2.5],
    [67.5, 1673, 94.5, -0.5, 0, -1], [51, 1619, 84.5, 2.5, -0.5, 3], [71, 1605, 55, 3, -0.5, 1.5], [56.5, 1577, 61.5, 1, -0.5, 0.5], [27, 1652, 108.5, 1.5, -1, 2], [85, 1660, 42.5, 1, 0, 0],
    [72, 1653.5, 81.5, 1, -0.5, 1], [76.5, 1601, 36.5, 1, -0.5, 0.5], [49, 1575.5, 77.5, 1, -0.5, 0.5], [46.5, 1601, 85, 2.5, 0, 3], [80, 1644.5, 50, 2, -0.5, 0.5], [65, 1589.5, 56.5, 1.5, -1, 0.5],
    [85.5, 1639, 34.5, 1, 0, 0.5], [81.5, 1664.5, 77.5, -1, 0.5, -0.5], [37.5, 1617.5, 94, 1, -0.5, 2], [24.5, 1666.5, 110.5, 1, 1, 1.5], [62.5, 1609.5, 70, 3.5, -0.5, 2.5],
    [59.5, 1629.5, 79, 3.5, -1.5, 3], [73, 1591.5, 27.5, 0, 0, 0], [33.5, 1630.5, 100.5, 0, 0, 0], [16.5, 1679.5, 111.5, 0, 0, 0], [90.5, 1645.5, 21, 0, 0, 0], [48, 1654.5, 100, 0, 0, 0],
    [86.5, 1670.5, 60.5, 0, 0, 0], [71, 1689.5, 86.5, 0, 0, 0], [41, 1674, 103.5, 0, 0, 0], [39, 1578.5, 94, 0, 0, 0], [17.5, 1658, 127.5, 0, 0, 0], [37.5, 1558.5, 82.5, 0, 0, 0],
    [88.5, 1622.5, 20, 0, 0, 0], [88.5, 1680.5, 31.5, 0, 0, 0], [10, 1598.5, 107, 0, 0, 0], [9.5, 1636, 110, 0, 0, 0], [46.5, 1560.5, 46, 0, 0, 0], [81, 1604.5, 6.5, 0, 0, 0],
    [85, 1696, 45.5, 0, 0, 0], [6.5, 1696.5, 121, 0, 0, 0], [19.5, 1569.5, 105, 0, 0, 0], [56, 1565.5, 25, 0, 0, 0], [25.5, 1546.5, 57, 0, 0, 0], [69, 1715.5, 70, 0, 0, 0], [0, 1718.5, 113, 0, 0, 0],
    [0, 1545, 61, 0, 0, 0], [55, 1733.5, 96.5, 0, 0, 0], [80.5, 1722.5, 46, 0, 0, 0], [89.5, 1726.5, 19, 0, 0, 0]];
  const INFEYE = [-0.004, -0.029, -0.004], INFOLHO = 0.22; // (the eyes, whole; and a fifth greater: a child's ball is nearly a grown one's)
  // a smooth web through the places of a list (a multiquadric and the turn and stretch of the whole): what each goes by, and all between them
  function teia(T, c) {
    const P = []; for (const q of T) { const t = q.map(v => v / 1000); P.push(t); if (q[0]) P.push([-t[0], t[1], t[2], -t[3], t[4], t[5]]); }
    const n = P.length, N = n + 4, M = P.map((a, i) => { const r = P.map(b => Math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2 + c * c)); r.push(1, a[0], a[1], a[2], a[3], a[4], a[5]); return r; });
    for (let k = 0; k < 4; k++) { const r = P.map(b => (k ? b[k - 1] : 1)); r.push(0, 0, 0, 0, 0, 0, 0); M.push(r); }
    for (let i = 0; i < N; i++) { let p = i; for (let j = i + 1; j < N; j++) if (Math.abs(M[j][i]) > Math.abs(M[p][i])) p = j; [M[i], M[p]] = [M[p], M[i]]; for (let j = 0; j < N; j++) { if (j === i) continue; const f = M[j][i] / M[i][i]; if (f) for (let k = i; k < N + 3; k++) M[j][k] -= f * M[i][k]; } }
    const C = new Float64Array(n * 6), L = M.slice(n).map((r, i) => [0, 1, 2].map(k => r[N + k] / r[n + i])); P.forEach((a, i) => { for (let k = 0; k < 3; k++) { C[i * 6 + k] = a[k]; C[i * 6 + 3 + k] = M[i][N + k] / M[i][i]; } });
    return (o, x, y, z) => { let a = L[0][0] + L[1][0] * x + L[2][0] * y + L[3][0] * z, b = L[0][1] + L[1][1] * x + L[2][1] * y + L[3][1] * z, d = L[0][2] + L[1][2] * x + L[2][2] * y + L[3][2] * z;
      for (let i = 0; i < C.length; i += 6) { const r = Math.sqrt((x - C[i]) ** 2 + (y - C[i + 1]) ** 2 + (z - C[i + 2]) ** 2 + c * c); a += C[i + 3] * r; b += C[i + 4] * r; d += C[i + 5] * r; } o[0] = a; o[1] = b; o[2] = d; };
  }
  const INFW = teia(INFANTE, 0.012), MACW = teia(MACIO, 0.012), TROW = teia(TRONCO, 0.02), IW = [0, 0, 0];
  function tronco(o, x, y, z) {
    const ax = Math.abs(x), t = (ax - SH[0]) * AD[0] + (y - SH[1]) * AD[1]; const k = sm(0.98, 1.06, y) * sm(1.56, 1.53, y) * (ax > 0.16 ? sm(0.2, 0.13, t) : 1); if (!k) return;
    TROW(IW, x, y, z); for (let i = 0; i < 3; i++) o[i] += IW[i] * k;
  }
  function macio(o, x, y, z) { const k = sm(-0.01, 0.02, z) * sm(1.54, 1.56, y) * sm(1.725, 1.7, y); if (!k) return; MACW(IW, x, y, z); for (let i = 0; i < 3; i++) o[i] += IW[i] * k; }
  function infante(o, x, y, z) {
    const k = sm(1.49, 1.53, y); if (!k) return; INFW(IW, x, y, z);
    const sd = x >= 0 ? 1 : -1, e = sm(0.040, 0.022, Math.hypot(x - EYE[0] * sd, y - EYE[1], z - EYE[2])); // (round each eye all of one piece with it: its lids lie on this flesh)
    o[0] += (IW[0] + (INFEYE[0] * sd - IW[0]) * e) * k; o[1] += (IW[1] + (INFEYE[1] - IW[1]) * e) * k; o[2] += (IW[2] + (INFEYE[2] - IW[2]) * e) * k;
    cova(o, x - EYE[0] * sd, y - EYE[1], z - EYE[2], sd, COVA); swell(o, x, y, z, EYE, 0.026, INFOLHO * k);
    const l = Math.hypot(o[0], o[1], o[2]); if (l > 0.033) { const q = (0.033 + 0.0018 * (1 - Math.exp((0.033 - l) / 0.0018))) / l; o[0] *= q; o[1] *= q; o[2] *= q; } // (no place goes further than 3.5 cm: the foot of the pocket under the lid, unseen, asked for a millimetre more)
  }
  // the socket filled: the modelled one is a grown man's — the brow's flesh ends at the ball's equator and leaves the whole dome of the lid bare, with a hollow over it: heavy, tired
  // eyes on a child, and on the grown ones no lid but a bare dome, half shut (L-2831). The skin's ring comes round the ball to near the lid's edge, and what is left bare is a lid's few
  // millimetres (d: from the eye's middle; the ball grows with olhoTam; what lies behind the ball is never seen and left alone). COVA is the child's, over its own face; DOBRA the grown one's
  const COVA = { cima: 48, baixo: 60, dentro: 68, fora: 90, raio: 0.0224, fim: 0.033, anel: 0.0185 }, DOBRA = { cima: 46, baixo: 58, dentro: 70, fora: 88, raio: 0.0209, fim: 0.032, anel: 0.0185 };
  function cova(o, dx, dy, dz, sd, K) {
    const r = Math.hypot(dx, dy, dz); if (r < 0.0145 || r > K.fim) return;
    const psi = Math.acos(clamp(dz / r, -1, 1)), h = Math.hypot(dx, dy) || 1e-6, c = dx * sd / h, up = dy / h, alvo = ((c > 0 ? K.fora : K.dentro) * c * c + (up > 0 ? K.cima : K.baixo) * up * up) * Math.PI / 180; if (psi <= alvo) return;
    const f = clamp((K.fim - r) / (K.fim - K.anel), 0, 1), w = (f + sm(0, 1, f)) / 2, s = sm(0.0145, 0.0151, r) * sm(2.2, 2.0, psi), p2 = psi + (alvo - psi) * w * s, r2 = r + (K.fim - (K.fim - K.raio) * f - r) * s * sm(0, 0.2, psi - alvo); // (the ball's own radius little by little too: begun at one line, it left a step under the eye, a child's skin folded over it — L-2876)
    o[0] += dx / h * Math.sin(p2) * r2 - dx; o[1] += dy / h * Math.sin(p2) * r2 - dy; o[2] += Math.cos(p2) * r2 - dz;
  }
  // the stump of a lost limb: what is past the cut closes in a round end at it
  function stump(o, x, y, z, a, b, at, r0, rFar) {
    const ab0 = b[0] - a[0], ab1 = b[1] - a[1], ab2 = b[2] - a[2], L = Math.hypot(ab0, ab1, ab2), u0 = ab0 / L, u1 = ab1 / L, u2 = ab2 / L;
    const t = (x - a[0]) * u0 + (y - a[1]) * u1 + (z - a[2]) * u2; const cut = L * at; if (t <= cut - 0.01) return;
    const q0 = x - (a[0] + u0 * t), q1 = y - (a[1] + u1 * t), q2 = z - (a[2] + u2 * t); const d = Math.hypot(q0, q1, q2); if (d > (t > cut + 0.06 ? rFar : r0 * 1.6)) return; // (past the cut the hand, the foot: wider than the limb)
    const s = t - (cut - 0.01); const cap = 0.045; const tt = Math.min(s, cap); const shrink = Math.sqrt(Math.max(0, 1 - (tt / cap) * (tt / cap)));
    const nt = cut - 0.01 + tt * 0.8, nd = Math.min(d, r0) * shrink; const k = d > 1e-6 ? nd / d : 0;
    o[0] += a[0] + u0 * nt + q0 * k - x; o[1] += a[1] + u1 * nt + q1 * k - y; o[2] += a[2] + u2 * nt + q2 * k - z;
  }

  // ------------------------------ the targets ------------------------------
  // [name, kind, field(out, x, y, z), the box it reaches (lo, hi), eye: how the eyeballs and their lids follow — 'move' (as the
  // field at the eye's centre: they move whole), 'scale' (the field itself: they grow), none (the eyes stay as they are); olho: what they grow by as they move whole]
  const FACEBOX = [[-0.13, 1.48, -0.06], [0.13, 1.84, 0.16]], HEADBOX = [[-0.16, 1.5, -0.16], [0.16, 1.9, 0.17]], BODYBOX = [[-0.75, -0.05, -0.3], [0.75, 1.62, 0.36]];
  const A = [
    // the face of the genes (each a gene — or two, for the finer turns — about the middle of every people); the main lines of the
    // face (the skull, the length, the jaw, the chin, the cheekbones, the brow ridge, the nose, the forehead) reach far enough to be
    // told apart at a few steps, not only up close (the first sheet of five faces)
    ['cranio', 'id', (o, x, y, z) => { const k = headK(y) * sm(1.6, 1.7, y) * (1 - 0.85 * sm(0.03, 0.075, z)); o[0] += x * 0.1 * k; o[2] -= z * 0.022 * k; }, HEADBOX], // (the skull wider at the temples and behind, not the face round the eyes: the lids stay over them)
    ['rostoLongo', 'id', (o, x, y, z) => { o[1] -= Math.max(0, 1.70 - y) * 0.16 * sm(-0.03, 0.02, z) * sm(1.47, 1.53, y); }, FACEBOX],
    ['mandibula', 'id', (o, x, y, z) => blob(o, x, y, z, JAWA, 0.03, [0.017, -0.003, 0]), FACEBOX],
    ['queixo', 'id', (o, x, y, z) => blob(o, x, y, z, CHIN, 0.022, [0, -0.005, 0.013]), FACEBOX],
    ['macas', 'id', (o, x, y, z) => blob(o, x, y, z, CHEEK, 0.022, [0.0085, 0.0035, 0.0085]), FACEBOX],
    ['arcada', 'id', (o, x, y, z) => blob(o, x, y, z, BROW, 0.022, [0, 0.0015, 0.009]), FACEBOX],
    ['narizLongo', 'id', (o, x, y, z) => blob(o, x, y, z, TIP, 0.017, [0, -0.0085, 0.0135]), FACEBOX],
    ['narizLargo', 'id', (o, x, y, z) => blob(o, x, y, z, NOSTRIL, 0.012, [0.0075, 0, 0]), FACEBOX],
    ['narizPonte', 'id', (o, x, y, z) => blob(o, x, y, z, BRIDGE, 0.016, [0, 0, 0.01]), FACEBOX],
    ['labios', 'id', (o, x, y, z) => { const w = g2(x * 0.7, y - MY, z - 0.11, 0.016); o[1] += (y - MY) * 0.5 * w; o[2] += 0.004 * w; }, FACEBOX],
    ['olhosAfast', 'id', (o, x, y, z) => blob(o, x, y, z, EYE, 0.024, [0.0035, 0, 0]), FACEBOX, 'move'],
    ['olhoTam', 'id', (o, x, y, z) => swell(o, x, y, z, EYE, 0.026, 0.1), FACEBOX, 'scale'],
    ['palpebra', 'id', (o, x, y, z) => { for (const sd of [1, -1]) { const w = g2(x - EYE[0] * sd, y - EYE[1], z - EYE[2], 0.022); o[1] += (x * sd - EYE[0]) * 0.12 * w; } }, FACEBOX],
    ['orelhas', 'id', (o, x, y, z) => swell(o, x, y, z, EAR, 0.028, 0.2), HEADBOX],
    ['bocaLarga', 'id', (o, x, y, z) => blob(o, x, y, z, CORNER, 0.011, [0.004, 0, 0]), FACEBOX],
    ['testa', 'id', (o, x, y, z) => { const k = sm(1.72, 1.77, y) * sm(0.02, 0.07, z) * headK(y); o[2] += 0.008 * k; o[1] += 0.005 * k; }, HEADBOX],
    ['narizPonta', 'id', (o, x, y, z) => blob(o, x, y, z, TIP, 0.012, [0, 0.004, -0.001]), FACEBOX],
    ['olhosFundos', 'id', (o, x, y, z) => blob(o, x, y, z, EYE, 0.02, [0, 0, -0.0035]), FACEBOX, 'move'],
    ['queixoLargo', 'id', (o, x, y, z) => { const w = g2(x * 0.6, y - CHIN[1], z - CHIN[2], 0.022); o[0] += x * 0.4 * w; }, FACEBOX],
    ['bochechas', 'id', (o, x, y, z) => blob(o, x, y, z, [0.055, 1.62, 0.05], 0.03, [0.01, 0, 0.005]), FACEBOX],
    // the face of the years (the identity stays under them: the same person at five and at seventy)
    // (a child's face, L-2821, L-2829: the grown one's places taken to where a child of four has them; nearly all of it at six, four fifths at nine, half at twelve, a fifth at fifteen)
    ['infancia', 'idade', (o, x, y, z) => infante(o, x, y, z), HEADBOX, 'move', (o, x, y, z) => swell(o, x, y, z, EYE, 0.026, INFOLHO)],
    // (the fold of the lid, L-2831: of everyone, as the child's own goes away)
    ['dobra', 'idade', (o, x, y, z) => { const sd = x >= 0 ? 1 : -1; cova(o, x - EYE[0] * sd, y - EYE[1], z - EYE[2], sd, DOBRA); }, FACEBOX],
    ['adolescente', 'idade', (o, x, y, z) => { swell(o, x, y, z, TIP, 0.02, 0.1); blob(o, x, y, z, JAWA, 0.03, [-0.002, 0, 0]); }, FACEBOX],
    ['maduro', 'idade', (o, x, y, z) => { blob(o, x, y, z, [0.03, 1.64, 0.1], 0.012, [0, 0, -0.0015]); blob(o, x, y, z, [0.05, 1.64, 0.07], 0.02, [0, -0.002, 0]); blob(o, x, y, z, [EYE[0], 1.716, 0.1], 0.011, [0, -0.0015, 0]); }, FACEBOX],
    // (22a wave 2, D-637: the skin that gives — the jowls and the chin's fold down, the cheeks down and hollow under the bone, the
    // temples in, the brows and the lids down, the bags under the eyes —, read a few steps off)
    ['velho', 'idade', (o, x, y, z) => {
      blob(o, x, y, z, [0.048, 1.58, 0.06], 0.022, [0.0035, -0.006, 0.0015]); const w = g2(x * 0.7, y - MY, z - 0.11, 0.016); o[1] -= (y - MY) * 0.3 * w; o[2] -= 0.002 * w;
      blob(o, x, y, z, [0, 1.545, 0.035], 0.02, [0, -0.002, 0.006]); blob(o, x, y, z, [0.05, 1.63, 0.07], 0.02, [0, -0.005, 0]);
      blob(o, x, y, z, TIP, 0.016, [0, -0.004, 0.003]); swell(o, x, y, z, EAR, 0.028, 0.12); blob(o, x, y, z, TEMPLE, 0.02, [-0.0045, 0, -0.003]);
      blob(o, x, y, z, [0.045, 1.726, 0.08], 0.016, [0, -0.0045, 0]); blob(o, x, y, z, [0.045, 1.64, 0.075], 0.016, [-0.003, 0, -0.0045]); blob(o, x, y, z, [EYE[0], 1.716, 0.1], 0.011, [0, -0.0035, 0]);
      blob(o, x, y, z, [EYE[0], 1.683, 0.085], 0.009, [0, -0.001, 0.0015]); }, HEADBOX],
    ['anciao', 'idade', (o, x, y, z) => {
      blob(o, x, y, z, [0.048, 1.575, 0.06], 0.024, [0.002, -0.006, 0]); blob(o, x, y, z, CHIN, 0.02, [0, 0.002, -0.003]); const w = g2(x * 0.7, y - MY, z - 0.11, 0.016); o[2] -= 0.003 * w;
      blob(o, x, y, z, TIP, 0.016, [0, -0.002, 0.002]); swell(o, x, y, z, EAR, 0.028, 0.08); blob(o, x, y, z, [0.045, 1.64, 0.075], 0.016, [-0.002, 0, -0.002]); }, HEADBOX],
    // the body (the genome's, a little moved by the life: hunger thins, heavy work builds the muscle)
    // (22a wave 2, D-643: the fat, the thin and the strong read a few tens of steps off — the outline, not only the near shape)
    ['gordo', 'corpo', (o, x, y, z) => {
      trunk(o, x, y, z, 0.027, 0.054);
      for (const sd of [1, -1]) { const a = ARM(sd); limb(o, x, y, z, a[0], a[1], 0.09, t => 0.013 * sm(1.1, 0.5, t) + 0.008 * sm(0.18, 0.4, t) * sm(1.1, 0.5, t)); const l = LEG(sd); limb(o, x, y, z, l[0], l[1], 0.12, t => 0.024 * sm(0.75, 0.25, t) + 0.007); }
      blob(o, x, y, z, [0, 1.55, 0.05], 0.025, [0, -0.007, 0.006]); blob(o, x, y, z, [0.055, 1.6, 0.05], 0.028, [0.009, 0, 0.004]); limb(o, x, y, z, [0, 1.44, -0.01], [0, 1.56, 0], 0.08, () => 0.011); }, BODYBOX],
    ['magro', 'corpo', (o, x, y, z) => {
      trunk(o, x, y, z, -0.026, -0.022);
      for (const sd of [1, -1]) { const a = ARM(sd); limb(o, x, y, z, a[0], a[1], 0.09, t => -0.011 * sm(1.1, 0.5, t)); const l = LEG(sd); limb(o, x, y, z, l[0], l[1], 0.12, t => -0.018 * sm(0.75, 0.25, t)); }
      blob(o, x, y, z, [0.045, 1.635, 0.07], 0.018, [-0.002, 0, -0.003]); blob(o, x, y, z, TEMPLE, 0.018, [-0.002, 0, -0.001]); }, BODYBOX],
    ['musculo', 'corpo', (o, x, y, z) => {
      blob(o, x, y, z, [0.215, 1.43, 0], 0.06, [0.018, 0.006, 0]); blob(o, x, y, z, [0.08, 1.3, 0.1], 0.06, [0.003, 0, 0.016]); blob(o, x, y, z, [0.1, 1.475, -0.02], 0.045, [0.006, 0.009, 0]);
      for (const sd of [1, -1]) { const a = ARM(sd); limb(o, x, y, z, a[0], a[1], 0.09, t => (t < 0.55 ? 0.017 : 0.009)); const l = LEG(sd); limb(o, x, y, z, l[0], l[1], 0.12, t => 0.016 * sm(0.75, 0.3, t) + 0.009 * g2(t - 0.7, 0, 0, 0.12)); } }, BODYBOX],
    ['ombros', 'corpo', (o, x, y, z) => { const ax = Math.abs(x); if (y < 1.0) return; o[0] += Math.sign(x) * 0.027 * sm(0.08, 0.22, ax) * sm(1.2, 1.36, y) * sm(1.6, 1.5, y); }, BODYBOX],
    ['crianca', 'corpo', (o, x, y, z) => { menino(o, x, y, z); tronco(o, x, y, z); macio(o, x, y, z); }, [BODYBOX[0], [0.75, 1.725, 0.36]]],
    ['gestante', 'corpo', (o, x, y, z) => { o[2] += 0.15 * g2(x * 0.85, (y - 1.03) * 0.85, 0, 0.13) * sm(-0.03, 0.07, z); o[1] -= 0.02 * g2(x, y - 0.98, 0, 0.12) * sm(0.0, 0.08, z); }, BODYBOX],
    ['cotoBracoE', 'corpo', (o, x, y, z) => { if (x < 0.15) return; const a = ARM(1); stump(o, x, y, z, a[0], a[1], 0.42, 0.045, 0.13); }, BODYBOX],
    ['cotoBracoD', 'corpo', (o, x, y, z) => { if (x > -0.15) return; const a = ARM(-1); stump(o, x, y, z, a[0], a[1], 0.42, 0.045, 0.13); }, BODYBOX],
    ['cotoPernaE', 'corpo', (o, x, y, z) => { if (x < 0.005 || y > 0.9) return; const l = LEG(1); stump(o, x, y, z, l[0], l[1], 0.42, 0.065, 0.24); }, BODYBOX],
    ['cotoPernaD', 'corpo', (o, x, y, z) => { if (x > -0.005 || y > 0.9) return; const l = LEG(-1); stump(o, x, y, z, l[0], l[1], 0.42, 0.065, 0.24); }, BODYBOX],
    // the face's movements (the channels of G.Rosto as the drawing shows them, D-556)
    ['sorrisoE', 'rosto', (o, x, y, z) => { if (x < -0.004) return; const w = g2(x - CORNER[0], y - CORNER[1], z - CORNER[2], 0.013); o[0] += 0.003 * w; o[1] += 0.005 * w; o[2] -= 0.003 * w; const c = g2(x - 0.04, y - 1.645, z - 0.08, 0.018); o[1] += 0.003 * c; o[2] += 0.002 * c; }, FACEBOX],
    ['sorrisoD', 'rosto', (o, x, y, z) => { if (x > 0.004) return; const w = g2(x + CORNER[0], y - CORNER[1], z - CORNER[2], 0.013); o[0] -= 0.003 * w; o[1] += 0.005 * w; o[2] -= 0.003 * w; const c = g2(x + 0.04, y - 1.645, z - 0.08, 0.018); o[1] += 0.003 * c; o[2] += 0.002 * c; }, FACEBOX],
    ['tristeza', 'rosto', (o, x, y, z) => { blob(o, x, y, z, CORNER, 0.012, [0, -0.004, 0]); blob(o, x, y, z, CHIN, 0.016, [0, 0.002, 0.001]); }, FACEBOX],
    ['sobeSobr', 'rosto', (o, x, y, z) => blob(o, x, y, z, BROW, 0.022, [0, 0.005, 0]), FACEBOX],
    ['franze', 'rosto', (o, x, y, z) => blob(o, x, y, z, [0.016, 1.728, 0.096], 0.016, [-0.002, -0.004, 0.001]), FACEBOX],
    ['tristeSobr', 'rosto', (o, x, y, z) => blob(o, x, y, z, [0.016, 1.73, 0.096], 0.014, [0, 0.004, 0]), FACEBOX],
    ['nojo', 'rosto', (o, x, y, z) => blob(o, x, y, z, [0.012, 1.636, 0.112], 0.01, [0, 0.004, 0.001]), FACEBOX],
    ['bico', 'rosto', (o, x, y, z) => { const w = g2(x * 0.8, y - MY, z - 0.11, 0.016); o[0] -= x * 0.25 * w; o[2] += 0.006 * w; }, FACEBOX],
    ['aperta', 'rosto', (o, x, y, z) => { const w = g2(x * 0.7, y - MY, z - 0.11, 0.015); o[1] -= (y - MY) * 0.4 * w; o[2] -= 0.001 * w; }, FACEBOX],
    ['estica', 'rosto', (o, x, y, z) => blob(o, x, y, z, CORNER, 0.012, [0.005, -0.001, -0.002]), FACEBOX],
  ];
  F.ALVOS = Object.freeze(A.map(([name, kind, field, box, eye, olho], i) => Object.freeze({ i, name, kind, field, box, eye: eye || null, olho: olho || null })));
  F.NT = F.ALVOS.length;
  F.IDX = Object.freeze(Object.fromEntries(F.ALVOS.map(a => [a.name, a.i])));
  // (the drawing reads the targets of a kind in one run of the list: the shadow pass only the body's)
  F.KIND = Object.freeze(Object.fromEntries(['id', 'idade', 'corpo', 'rosto'].map(k => { const l = F.ALVOS.filter(a => a.kind === k); return [k, [l[0].i, l[l.length - 1].i + 1]]; })));
  // a target's displacement at one point of the body as modelled (pure)
  const O3 = [0, 0, 0];
  F.at = function (k, x, y, z) { O3[0] = O3[1] = O3[2] = 0; const a = F.ALVOS[k]; const b = a.box; if (x < b[0][0] || y < b[0][1] || z < b[0][2] || x > b[1][0] || y > b[1][1] || z > b[1][2]) return O3; a.field(O3, x, y, z); return O3; };

  // ------------------------------ a person's shape ------------------------------
  const PH = new Float32Array(G.Genoma ? G.Genoma.NG : 29);
  // a gene as a standard score about the middle of every people (the alleles of a founder spread ±9 about 32: the mean of two, ≈ ±6.4)
  const zs = p => clamp((p - 0.5) / 0.1, -2.5, 2.5);
  // (the amplitude of each gene's target at one spread of the people: what keeps a face a face)
  // (22a wave 2, D-636: more of what reads a few steps off — the nose, the chin, the cheekbones, the jaw's width, the face's length,
  // the skull —, inside the box of the verifier at the edges of a people: a face, never a caricature)
  const AMP = { cranio: 0.45, rostoLongo: 0.42, mandibula: 0.56, queixo: 0.6, macas: 0.6, arcada: 0.45, narizLongo: 0.6, narizLargo: 0.55, narizPonte: 0.56, labios: 0.45, olhosAfast: 0.4, olhoTam: 0.35, palpebra: 0.45, orelhas: 0.35 };
  // (how far a skirt is kept off the body — the shape's own number, the same in the drawing and in the proofs)
  F.girth = w => { const X = F.IDX; return 1 + 0.2 * w[X.gordo] - 0.09 * w[X.magro] + 0.08 * Math.max(0, w[X.musculo]) + 0.25 * w[X.gestante]; };
  F.of = function (v) {
    const Ge = G.Genoma; if (!v || !Ge || !Ge.valid(v.genoma)) return null;
    const age = v.age || 0; const lost = v.lost || null, preg = v.preg > 0 ? v.preg : 0;
    // (what the world does to the body, read slowly: the hunger of the days, the work the trade asks of the hands)
    const r1 = x => Math.round(x * 10) / 10; // (the hunger and the health as the save keeps them, to a tenth: a load must not thin anyone, L-1672)
    const hungry = r1(v.hunger || 0) >= 95 && (v.hp === undefined ? 100 : r1(v.hp)) < 80 ? 1 : 0, heavy = HEAVY.has(v.role) ? 1 : 0; // (starving: the hunger at its top and the body paying for it)
    const sig = v.genoma + (v.g === 'f' ? 'f' : 'm') + Math.floor(age * 4) + '|' + (preg ? Math.ceil(preg / 8) : 0) + '|' + (lost ? (lost.armL ? 1 : 0) + (lost.armR ? 2 : 0) + (lost.leg ? 4 : 0) : 0) + '|' + hungry + heavy;
    let o = MEMO.get(v.id); if (o && o.sig === sig) return o;
    const aQ = Math.floor(age * 4) / 4; // (the age by its quarter-years, as the memo keys it: the drawn shape is a function of what it is keyed by)
    const P = Ge.pheno(v.genoma, PH), I = Ge.I;
    o = { sig };
    // (the colours: the skin by the melanin and the undertone, the hair by its colour and its red, the iris)
    o.skin = Ge.skinHex(P[I.melanina], P[I.subtom]);
    o.hair = Ge.hairHex(P[I.cabeloCor], P[I.cabeloRuivo]);
    const ir = Ge.irisRGB(P[I.olhoCor]); o.iris = '#' + ir.map(x => Math.round(clamp(x, 0, 1) * 255).toString(16).padStart(2, '0')).join('');
    // (the height: ±8% at the edges of the people's spread about the height of the age and sex — a child grows into it)
    const grow = clamp(0.4 + aQ / 16 * 0.6, 0.4, 1);
    o.alt = 1 + clamp(0.027 * zs(P[I.altura]), -0.08, 0.08) * grow;
    // (the shape: one weight a target — the face of the genes, firming from a baby's to a grown one's; the years over it)
    const w = o.w = new Float32Array(F.NT), X = F.IDX, idK = clamp(0.4 + aQ / 16 * 0.6, 0.4, 1);
    for (const n in AMP) w[X[n]] = zs(P[I[n]]) * AMP[n] * idK;
    w[X.bocaLarga] = (zs(P[I.labios]) - zs(P[I.mandibula])) * 0.25 * idK; w[X.testa] = (zs(P[I.cranio]) - zs(P[I.arcada])) * 0.32 * idK;
    w[X.narizPonta] = (zs(P[I.narizPonte]) - zs(P[I.narizLongo])) * 0.25 * idK; w[X.olhosFundos] = (zs(P[I.arcada]) - zs(P[I.olhoTam])) * 0.22 * idK;
    w[X.queixoLargo] = (zs(P[I.mandibula]) - zs(P[I.queixo])) * 0.22 * idK; w[X.bochechas] = (zs(P[I.macas]) + zs(P[I.massa])) * 0.2 * idK;
    w[X.infancia] = 1 - sm(5, 19, aQ); w[X.dobra] = 1 - w[X.infancia]; w[X.olhoTam] = clamp(w[X.olhoTam], -0.9, 1.4); w[X.adolescente] = sm(11, 15, aQ) * (1 - sm(17, 22, aQ));
    w[X.maduro] = sm(32, 50, aQ); w[X.velho] = sm(52, 74, aQ); w[X.anciao] = sm(72, 90, aQ);
    // (the body: the genes, and a little of the life — never «the rich are fat»: the house plays no part, D-548)
    const grown = sm(10, 18, aQ); const mass = zs(P[I.massa]) * 0.45 - hungry * 0.45, musc = zs(P[I.musculo]) * 0.4 + heavy * 0.35 * grown - (aQ > 65 ? 0.25 : 0);
    w[X.gordo] = clamp(mass, 0, 1.2) * (0.22 + 0.78 * sm(15, 22, aQ)) + 0.2 * (1 - sm(3, 7, aQ)); w[X.magro] = clamp(-mass, 0, 1) * (0.5 + 0.5 * grown);
    w[X.musculo] = clamp(musc, -0.4, 1.1) * grown * (v.g === 'f' ? 0.75 : 1); w[X.ombros] = zs(P[I.ombros]) * 0.4 * grown; w[X.crianca] = 1 - sm(v.g === 'f' ? 16.5 : 14.5, 19, aQ); // (a small child's softness, gone by seven; the genes' fat comes with the years: its belly under a girl's tunic was read as another thing; a girl keeps the plain trunk until the woman's form is hers, at eighteen: between the two there was a grown man's chest — L-2819)
    // (a pregnancy: the belly grows over its half-day — 0.55 of a day, villagers.js)
    w[X.gestante] = preg ? clamp(1 - Math.ceil(preg / 8) * 8 / ((G.DAY_LEN || 200) * 0.55), 0, 1) * 0.85 + 0.15 : 0;
    // (a limb lost: the stump, only where the world has the cause — v.lost; which leg, by the id, as the god's view draws it)
    if (lost) { if (lost.armL) w[X.cotoBracoE] = 1; if (lost.armR) w[X.cotoBracoD] = 1; if (lost.leg) w[(v.id || 0) % 2 ? X.cotoPernaD : X.cotoPernaE] = 1; }
    // (the hair's kind — 0 straight, 1 wavy, 2 curly, 3 tight curls —, how early it goes from the temples, how thick the beard)
    o.paint = [clamp((P[I.sardas] - 0.45) / 0.35, 0, 1), clamp(P[I.sobrancelha], 0, 1) * (1 - 0.7 * w[X.infancia])]; // (the freckles, the brows' weight: the paint of the genes)
    const tx = P[I.cabeloTextura]; o.tex = tx < 0.42 ? 0 : tx < 0.52 ? 1 : tx < 0.62 ? 2 : 3; o.calv = zs(P[I.calvicie]); o.barba = zs(P[I.barbaDens]);
    // (the grey of the years, D-635: from the age the gene says — a spread either way is eight years —, salt and pepper and then
    // white over twenty-two years; by whole years, as the look is kept)
    // (a child's proportions, D-639: against a grown one of the same scale, the head bigger and the legs and arms shorter, the trunk
    // as long as keeps the height the age gives — the rig (22c) poses the bones by them: the head's frame (headK, as before), the
    // legs and the arms along their bones, the trunk; the numbers here, the shape's)
    o.prop = G.Esqueleto.HOJE.proporcao(aQ);
    o.cinza = 46 + 8 * zs(P[I.grisalho]); o.greyT = clamp((Math.floor(age) - o.cinza) / 22, 0, 0.92);
    // (the hair as it is now: salt and pepper toward a grey, then toward white — the 3D and the god's view paint this one, D-640)
    { const h0 = G.hex2rgb(o.hair), t = o.greyT, salt = [h0[0] + (150 - h0[0]) * 0.55, h0[1] + (146 - h0[1]) * 0.55, h0[2] + (140 - h0[2]) * 0.55];
      const mix = (a, b, k) => [0, 1, 2].map(i => a[i] + (b[i] - a[i]) * k), c = !t ? h0 : t < 0.45 ? mix(h0, salt, t / 0.45) : mix(salt, [226, 223, 216], (t - 0.45) / 0.55);
      o.hairNow = '#' + c.map(q => Math.round(clamp(q, 0, 255)).toString(16).padStart(2, '0')).join(''); }
    o.girth = F.girth(w); // (how far a skirt is kept off the body)
    MEMO.set(v.id, o); if (MEMO.size > 4000 + 2 * (G.S && G.S.villagers ? G.S.villagers.size : 0)) MEMO.clear(); // (the god's view asks for everyone it draws, each frame: a cap under the people would make it all again each frame)
    return o;
  };
  // (the trades whose days are heavy work of the arms and the back: the body shows the years of it — the muscle, a little)
  const HEAVY = new Set(['ferreiro', 'construtor', 'mineiro', 'guerreiro', 'lenhador', 'pedreiro', 'carregador', 'estivador', 'lavrador', 'agricultor', 'pescador', 'remador', 'foguista']);
})(window.G);
