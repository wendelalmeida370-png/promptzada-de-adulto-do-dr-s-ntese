'use strict';
// ============================================================
//  The noble rooms, the Norse's lived palace: where who governs
//  sleeps, writes, keeps and feasts — with the pieces of the group
//  js/nobre-nordico-corte*.js (arte/nobre/povos/nordico_festa.py,
//  nordico_estado.py, nordico_corte_plano.py) and the carpenter's
//  bench of js/sala-nordico.js.
//  «The carved forest», lived in: pine scrubbed pale over a dado of
//  painted boards, a painted wall behind each room's hero. The
//  chamber: the inside of a ship turned over — lapped strakes, ribs,
//  keel —, the closed beds as its jewels on a wall of deep blue, the
//  long wool of the dance and of the bride's wagon down its side. The
//  study: the great tree carved on a red wall, the tallies on their
//  pegs. The treasury: a hold of round logs between carved timbers,
//  the painted chest on its own step before red boards. The family's, the guests', the
//  household's: the same pine, plainer.
//  What a people has not it does not hang: no wool, the boards are
//  bare; no hide, the straw is what one lies on. The contract and the art
//  direction: planos/vitrine.md, planos/interiores-3-onda-a.md.
//  Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D, B = Sa && Sa.oficina && Sa.oficina.nordico && Sa.oficina.nordico.sala; if (!B) return;
  const { LADOS, paredeDe, em, MP, MJ, R0, FESTA, livres, rit, estaca, pano, pelego, poste, caixa, noMovel, leito, paredes, fila, historia, telhado, plano, inteiro, festa, forra, arco, sorte } = B;
  // (the paints over the pine, as the colour that makes them: ochre red, woad blue, green earth, lime, yellow ochre; the pine itself, scrubbed)
  const VERM = [0.86, 0.17, 0.17], AZUL = [0.26, 0.80, 2.1], VERDE = [0.22, 0.52, 0.55], CAL = [1.75, 2.3, 3.3], OCRE = [1.45, 1.25, 0.65], PINHO = [1.22, 1.24, 1.3], LEITE = [1.42, 1.55, 1.8], CLARA = [1.95, 2.05, 2.25], CAIADA = [2.7, 2.9, 3.2];
  const PI = Math.PI, lim = (v, a, b) => Math.max(a, Math.min(b, v));

  // ------------------------------ the stairs' wells ------------------------------
  // (a flight that goes up from the room leaves its ceiling by a well, one that comes into it comes through its floor: neither is boarded over — [x0, z0, x1, z1] in the room's own frame)
  function pocos(S, teto) { const r = S.area, cx = (r[0] + r[2]) / 2, cz = (r[1] + r[3]) / 2, ez = [Math.sin(S.yaw), Math.cos(S.yaw)], ex = [ez[1], -ez[0]], at = (x, z) => [(x - cx) * ex[0] + (z - cz) * ex[1], (x - cx) * ez[0] + (z - cz) * ez[1]];
    return (S.p.stairs || []).filter(s => s.hole && (teto ? s.lv0 : s.lv1) === S.lv).map(s => { const a = at(s.hole[0], s.hole[1]), b = at(s.hole[2], s.hole[3]); return [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[0], b[0]), Math.max(a[1], b[1])]; }).filter(h => h[2] > -S.W / 2 && h[0] < S.W / 2 && h[3] > -S.D / 2 && h[1] < S.D / 2); }
  const sobra = (r, furos) => (furos.length ? Sa.fora(r, furos) : [r]).filter(q => q[2] - q[0] > 0.01 && q[3] - q[1] > 0.01), inteira = S => [-S.W / 2, -S.D / 2, S.W / 2, S.D / 2];

  // ------------------------------ the walls ------------------------------
  // a stave of the lived rooms: plain pine, its head alone carved — the vines are the doors' and the windows'
  function ripa(S, K, k, u, y0, y1, cor) { const F = S.lados[k], up = [F.n[0], 0, F.n[1]], h = 0.26, c = cor || [1.6, 1.56, 1.5], p = (y, d) => em(F, u, y, d); K.trave(p(y0, 0.045), p(y1 - h, 0.045), [0.15, 0.062], { tile: 'tabua-teto', cor: c, cima: up }); for (const s of [-1, 1]) K.trave(em(F, u + s * 0.048, y0 + 0.03, 0.074), em(F, u + s * 0.048, y1 - h - 0.02, 0.074), [0.014, 0.014], { tile: 'tabua-teto', cor: c.map(q => q * 0.55), cima: up }); K.trave(p(y1 - h, 0.05), p(y1, 0.05), [0.19, 0.085], { trim: 'entalhe', cima: up, pontas: 1, cor: [1.5, 1.42, 1.3] }); }
  // the sill of stone; a dado of boards painted o.barra, a rope over it; the pine over them — or o.campo's paint on the sides it names —, let into
  // staves; the plate at yT, where the ceiling is, the boards on up behind it to the ceiling's own (the night showed over them)
  function armar(S, K, yT, o) {
    o = o || {}; const yR = o.yR || 0.98, hF = 0.26; K.pedra({ tile: 'pinho', cor: o.pinho || PINHO }); K.linha('soleira', { y: 0, sai: 0.07 });
    for (const k of LADOS) if (paredeDe(S, k)) { for (const v of K.vaos(k)) K.moldura(k, v, { trim: 'batente', w: v.tipo === 'janela' ? MJ : MP, sai: v.tipo === 'janela' ? 0.07 : 0.085 });
      const c = o.campo && o.campo[k]; K.parede(k, { de: 0.29, ate: yR + 0.02, tile: 'pinho', sai: 0.03, cor: o.barra || VERM }); K.parede(k, { de: yR + 0.06, ate: o.sobe ? S.H - 0.01 : Math.min(S.H - 0.005, yT + 0.185), tile: 'pinho', sai: 0.02, cor: c || o.pinho || PINHO }); }
    K.linha('cordao', { y: yR - 0.025, h: 0.1, sai: 0.055 }); K.linha('frechal', { y: yT - hF, h: hF, sai: 0.1 }); if (!o.lisa) K.linha('cordao', { y: yT - hF - 0.09, h: 0.1, sai: 0.05 });
    if (o.faixa) K.linha(o.faixa, { y: yT - hF - 0.09 - 0.34, h: 0.35, sai: 0.05, lados: o.faixaEm });
    const est = {}, y1 = yT - hF - 0.08; for (const k of LADOS) if (paredeDe(S, k)) { est[k] = []; const L = S.lados[k].len / 2, us = [-L + R0 * 0.7, ...rit(L * 2, o.passo || 1.9), L - R0 * 0.7]; for (const u of us) if (!((o.sem || {})[k] || []).some(q => u > q[0] - R0 && u < q[1] + R0) && livres(S, K, k, 0.3, y1).some(q => u - R0 > q[0] - 0.06 && u + R0 < q[1] + 0.06)) { ripa(S, K, k, u, yR + 0.07, y1, o.ripa); est[k].push(u); } }
    return { yB: y1, yR, est };
  }

  // ------------------------------ the ceilings ------------------------------
  // a low ceiling of boards on carved beams, its foot at the height told back; round a stair's well the boards stop at the storey's own
  function forro(S, K, y, o) {
    o = o || {}; const furos = pocos(S, true), h = 0.2; if (furos.length) y = S.H - 0.03; for (const r of sobra(inteira(S), furos)) K.teto({ tile: 'tabua-teto', r, y, cor: o.cor || LEITE });
    const x = S.W <= S.D, L = x ? S.D : S.W, l = (x ? S.W : S.D) / 2, n = Math.max(1, Math.round(L / (o.passo || 1.25))); for (let i = 0; i < n; i++) { const c = -L / 2 + L * (i + 0.5) / n; for (const q of sobra(x ? [-l, c - 0.09, l, c + 0.09] : [c - 0.09, -l, c + 0.09, l], furos)) if ((x ? q[3] - q[1] : q[2] - q[0]) > 0.17) K.bloco([q[0], y - h, q[1], q[2], y + 0.01, q[3]], o.simples ? { tile: 'tabua-teto', base: 'tabua-teto', faces: x ? 'zZy' : 'xXy', corte: 'olho', teto: 1, cor: [1.5, 1.46, 1.4] } : { trim: 'entalhe', base: 'tabua-teto', faces: x ? 'zZy' : 'xXy', corte: 'olho', teto: 1, cor: o.viga || [1.5, 1.42, 1.3] }); }
    return y - h;
  }
  // the inside of a ship turned over: lapped strakes from plate to plate, a carved rib every metre and a half, the keel down the middle
  function casco(S, K, y0, o) {
    o = o || {}; const lz = S.D >= S.W, W = (lz ? S.W : S.D) / 2, D = (lz ? S.D : S.W) / 2, f = S.H - 0.05 - y0, R = (W * W + f * f) / (2 * f), A = Math.asin(Math.min(1, W / R)), at = (x, y, z) => (lz ? [x, y, z] : [z, y, x]), P = (t, d) => { const a = (t * 2 - 1) * A, r = R - d; return [Math.sin(a) * r, y0 + f - R + Math.cos(a) * r]; };
    const m = Math.max(3, Math.round(A * R / 0.23)), n = m * 2; for (let i = 0; i < n; i++) { const s = i < m ? 0 : 1, f0 = sorte(S, i + 700); // (each strake laps the one under it, toward the walls)
      K.superficie({ tile: 'tabua-teto', cor: o.cor || LEITE, nu: 4, nv: Math.ceil(D * 1.2), vira: !lz, f: (a, b) => { const e = s ? 1 - a : a, d = e < 0.07 ? 0.003 + 0.027 * e / 0.07 : 0.03 - 0.025 * (e - 0.07) / 0.93, q = P((i + a) / n, d); return at(q[0], q[1], -D + b * D * 2); }, uv: (a, b) => [f0 + b * D * 2 / 2.4, i * 0.137 + a * A * R / m / 2.4], sh: (a, b) => { const e = s ? 1 - a : a, z = Math.min(b, 1 - b) * D * 2; return (e < 0.07 ? 0.5 : 0.8 + 0.2 * Math.min(1, (1 - e) * 5)) * (1 - 0.22 * Math.exp(-z / 0.25)) * (0.9 + 0.16 * f0); } }); }
    const q = Math.max(2, Math.round(D * 2 / (o.passo || 1.45))), C = arco(0.085, 0.1); for (let i = 0; i <= q; i++) { const z = lim(-D + D * 2 * i / q, -D + 0.075, D - 0.075), f0 = sorte(S, i + 760), L = A * R * 2; // (the ribs: bare wood, a red fillet along the belly of each)
      K.superficie({ tile: 'tabua-teto', nu: 6, nv: 16, vira: lz, cor: o.costela || [1.7, 1.66, 1.6], f: (a, b) => { const c = P(b, 0.012 + Math.sin(a * PI) * 0.1); return at(c[0], c[1], z - Math.cos(a * PI) * 0.085); }, uv: (a, b) => [f0 + L * b / 2.4, f0 * 3 + C.L * a / 2.4], sh: a => 0.7 + 0.3 * Math.sin(a * PI) });
      K.superficie({ tile: 'tabua-teto', nu: 1, nv: 16, vira: lz, corte: 'olho', cor: [1.5, 0.34, 0.28], f: (a, b) => { const c = P(b, 0.115); return at(c[0], c[1], z - 0.02 + a * 0.04); }, uv: (a, b) => [f0 + L * b / 2.4, f0 + a * 0.016] }); }
    K.trave(at(0, S.H - 0.13, -D), at(0, S.H - 0.13, D), [0.2, 0.17], { trim: 'frechal' });
    for (const e of [0.012, 0.988]) { const c = P(e, 0.03); K.trave(at(c[0], c[1], -D), at(c[0], c[1], D), [0.08, 0.08], { trim: 'cordao' }); } // (the stringer the strakes stand on: it covers where they meet the wall)
  }

  // ------------------------------ on the walls ------------------------------
  // a length of the second tapestry: as large as the run lets it be, from x0 of its picture on, never more than what is told
  function longo(S, K, k, a, b, y, e, nome, x0, x1) { if (!S.tem('la') || !K.tem('trim', nome) || !paredeDe(S, k)) return false; const L = b - a - 0.24, w = x1 - x0; e = Math.min(e, L / w); if (e < 0.8) return false; pano(S, K, k, nome, x0, x1, (a + b) / 2, y, e); return true; }
  // a hanging of the household's wool behind a long seat: on its own rod, over the wall's rail, its foot behind the seat's back edge
  function dorsal(S, K, it, y1, tom) {
    if (!S.tem('la') || !K.tem('tile', 'trama')) return; const c = Math.cos(it.ry), s = Math.sin(it.ry), L = it.w - 0.1, y0 = it.h + 0.03, z = Math.min(...[S.W / 2 - Math.abs(it.x) , S.D / 2 - Math.abs(it.z)]) , d0 = -z + 0.075, at = (x, y, d) => [it.x + x * c + d * s, y, it.z - x * s + d * c], dobra = (a, b) => (0.017 * Math.sin(a * L * 19 + 1.3 * Math.sin(a * L * 2.3)) + 0.009 * Math.sin(a * L * 41)) * (0.35 + 0.65 * Math.min(1, (1 - b) * 3));
    K.superficie({ tile: 'trama', dupla: 1, nu: Math.ceil(L * 32), nv: 5, f: (a, b) => at((a - 0.5) * L, y0 + (y1 - y0) * b, d0 + 0.045 + dobra(a, b)), uv: (a, b) => [b * (y1 - y0) / 0.64 + 0.13, (a - 0.5) * L * 1.12 / 0.32], cor: tom, sh: (a, b) => (0.86 + 8 * dobra(a, b)) * (0.78 + 0.22 * Math.min(1, b * 4)) }); K.trave(at(-L / 2 - 0.09, y1 + 0.012, d0), at(L / 2 + 0.09, y1 + 0.012, d0), [0.045, 0.045], { trim: 'cordao', pontas: 1 });
  }
  // the tallies of what is owed and paid, on their pegs along a rail: notched staves, each with its band of paint; no two alike
  function talhas(S, K, k, a, b, y) { const L = b - a; if (L < 0.5) return; const u0 = (a + b) / 2, n = Math.floor((L - 0.16) / 0.105); K.trave(em(S.lados[k], a, y, 0.05), em(S.lados[k], b, y, 0.05), [0.05, 0.07], { trim: 'cordao', pontas: 1 });
    for (let i = 0; i < n; i++) { const r = j => sorte(S, i * 5 + j + 820), u = u0 + (i - (n - 1) / 2) * 0.105, h = 0.34 + 0.3 * r(0), w = 0.036 + 0.012 * r(1), tom = [PINHO, LEITE, OCRE][Math.floor(r(2) * 3)], g = 9 + Math.floor(r(3) * 6), y1 = y - 0.045; if (r(4) < 0.12) continue;
      K.superficie({ tile: 'pinho', cor: tom, dupla: 1, corte: 'olho', nu: 2, nv: g * 3, f: (p, q) => { const t = q * g, c = t % 1, e = q > 0.2 && q < 0.86 && Math.floor(t) % 4 !== 3 && c > 0.3 && c < 0.72 ? 0.36 : 0; return em(S.lados[k], u + (p - 0.5) * 2 * w / 2 * (1 - (p > 0.5 ? e : 0)), y1 - h * (1 - q), 0.062 + 0.008 * Math.sin(p * PI)); }, uv: (p, q) => [(u + p * w) / 1.92 + r(1), q * h / 1.92], sh: (p, q) => (q > 0.88 ? 1 : 0.92) });
      K.trave(em(S.lados[k], u - w / 2 - 0.002, y1 - h * 0.1, 0.066), em(S.lados[k], u + w / 2 + 0.002, y1 - h * 0.1, 0.066), [0.022, 0.05], { tile: 'pinho', cor: [VERM, AZUL, VERDE][i % 3] }); } }
  // (the free wall a picture w wide by h tall has at its foot y: the middle of the run, by the side asked first; null)
  function lugar(S, K, lados, w, y, h) { for (const k of lados) if (paredeDe(S, k)) { const q = livres(S, K, k, y + 0.02, y + h).filter(r => r[1] - r[0] >= w).sort((a, b) => (b[1] - b[0]) - (a[1] - a[0]))[0]; if (q) return { k, u: (q[0] + q[1]) / 2 }; } return null; }

  // ------------------------------ the furniture ------------------------------
  const PECAS = { 'estante-tesouro': 'estante-tesouro', 'mesa-gabinete': 'mesa-gabinete', 'mesa-escriba': 'mesa-escriba', armario: 'armario', 'mesa-casa': 'mesa-casa', barril: 'barril' }, ARCAS = ['arca', 'arca-2', 'arca-3'], TOM = { armario: [1.1, 1.08, 1.05] };
  // (what lies on a piece stands where the piece does, turned as it)
  const sobre = (K, it, nome, x, z, q) => K.modelo(nome, Object.assign({ p: noMovel(it, x || 0, it.y || 0, z || 0), ry: it.ry }, q || {}));
  // the closed bed: who governs behind the carved leaves; the others' with its ship on the side
  function fechada(S, K, it, n) {
    if (n % 2 && K.tem('modelo', 'cama-fechada-2')) { K.item(it, 'cama-fechada-2'); if (S.tem('la')) sobre(K, it, 'cama-la-2'); else if (S.tem('couro')) sobre(K, it, 'cama-peles'); return; }
    if (!K.item(it, 'cama-fechada')) { leito(S, K, it); return; } if (S.tem('la') && S.tem('couro')) sobre(K, it, n ? 'cama-roupa-2' : 'cama-roupa'); else if (S.tem('la')) sobre(K, it, 'cama-la-2'); else if (S.tem('couro')) sobre(K, it, 'cama-peles');
  }
  // the long bench one sits on by day and sleeps on by night: as many of the carpenter's as go in its length, a fleece or a blanket at each place
  function longoBanco(S, K, it) {
    const n = Math.floor(it.w / 2.1 + 0.02), m = Math.round((it.w - n * 2.1) / 0.7), L = n * 2.1 + m * 0.7, P = []; if (!K.tem('modelo', 'banco-cama') || Math.abs(L - it.w) > 0.2) { K.toma(it); caixa(K, it, [-it.w / 2, 0.012, -it.d / 2, it.w / 2, it.h, it.d / 2], { tile: 'pinho', topo: 'pinho' }); return; }
    K.toma(it); let x = -L / 2; for (let i = 0; i < n; i++) { sobre(K, it, 'banco-cama', x + 1.05); for (const e of [-0.7, 0, 0.7]) P.push(x + 1.05 + e); x += 2.1; } for (let i = 0; i < m; i++) { sobre(K, it, 'banco-cama-m', x + 0.35); P.push(x + 0.35); x += 0.7; }
    if (S.tem('la')) for (const q of P) travesseiro(S, K, it, q, 0.27, -it.d / 2 + 0.17, it.h + 0.012, 0.11); if (S.tem('couro')) P.forEach((q, i) => { if ((i + Math.floor(sorte(S, 90) * 2)) % 2 === 0) couro(S, K, it, q, [[1.3, 1.22, 1.1], [0.66, 0.5, 0.38], [0.95, 0.82, 0.68]][Math.floor(i / 2) % 3], i); });
  }
  // a bolster of raw wool across a bed: its middle x, half its length l, its axis z, its foot y, its thickness h
  const crua = (l, h) => (a, b) => [0.62 + a * l / 0.64, b * h / 0.32]; // (the raw stretch of the cloth, between two of its bands: 51 cm)
  const travesseiro = (S, K, it, x, l, z, y, h) => K.superficie({ tile: 'trama', cor: [1.3, 1.28, 1.24], nu: 10, nv: 10, corte: 'trama', f: (a, b) => { const u = a * 2 - 1, g = b * PI * 2, e = Math.max(0.12, 1 - Math.abs(u) ** 5) ** 0.5; return noMovel(it, x + u * l, y + h / 2 + Math.sin(g) * h / 2 * e, z - Math.cos(g) * h * 0.85 * e); }, uv: crua(Math.min(0.48, l * 2), 0.32), sh: (a, b) => 0.72 + 0.28 * Math.max(0, Math.sin(b * PI * 2)) });
  // a whole hide thrown over a long seat: the beast's outline, its spine across the seat, its hind part falling over the front in a soft bend
  function couro(S, K, it, x, cor, n) {
    const f0 = sorte(S, n + 95) * 6, R = 0.03, zf = it.d / 2 + 0.012, h = it.h + 0.012, perna = (t, a, l, w) => l * Math.exp(-((((t - a + PI * 3) % (PI * 2) - PI) / w) ** 2)), r = t => 0.62 * (0.46 + 0.20 * Math.abs(Math.sin(t)) ** 1.4 + perna(t, 0.80, 0.20, 0.22) + perna(t, PI - 0.76, 0.18, 0.24) + perna(t, -0.9, 0.18, 0.24) + perna(t, PI + 0.94, 0.17, 0.22) + 0.018 * Math.sin(t * 5 + f0) + 0.012 * Math.sin(t * 19 + f0));
    K.superficie({ tile: 'pele', dupla: 1, corte: 'trama', nu: 56, nv: 8, cor, f: (a, b) => { const t = a * PI * 2, q = r(t) * b, lx = Math.cos(t) * q, s = Math.max(-it.d / 2 + 0.05, 0.10 + Math.sin(t) * q * 1.02) - (zf - R), g = lim(s / R, 0, PI / 2), e = 0.007 * (1 - b ** 6) + 0.003; return noMovel(it, x + lx, s < 0 ? h + e : h - R + (R + e) * Math.cos(g) - Math.max(0, s - R * PI / 2), s < 0 ? zf - R + s : zf - R + (R + e) * Math.sin(g) + 0.006 * Math.sin(lx * 22 + f0) * Math.max(0, s) * 6); }, uv: (a, b) => { const t = a * PI * 2, q = r(t) * b; return [Math.cos(t) * q / 0.62, Math.sin(t) * q / 0.62]; }, sh: (a, b) => 0.55 + 0.45 * Math.min(1, (1 - b) * 6 + 0.1) });
  }
  // a plain cot of the household's: a box of pine on four posts, straw under a blanket, a bolster
  function catre(S, K, it, n) {
    const w = it.w / 2, d = it.d / 2, h = it.h, la = S.tem('la'), PA = la ? 'trama' : S.tem('couro') ? 'pele' : 'junco', dobrada = la && n % 4 === 3, TONS = [[1.05, 1.02, 0.98], [0.6, 0.5, 0.42], [0.82, 0.86, 0.92]]; K.toma(it); const at = (x, y, z) => noMovel(it, x, y, z);
    for (const s of [-1, 1]) caixa(K, it, [s > 0 ? w - 0.04 : -w, 0.14, -d + 0.03, s > 0 ? w : -w + 0.04, h - 0.04, d - 0.03], { tile: 'pinho', faces: 'xXYy', cor: PINHO }); caixa(K, it, [-w + 0.02, 0.14, d - 0.05, w - 0.02, h + 0.02, d], { tile: 'pinho', faces: 'zZYy', cor: [VERM, VERDE, AZUL, OCRE][n % 4] }); caixa(K, it, [-w + 0.02, 0.14, -d, w - 0.02, h + 0.30, -d + 0.05], { tile: 'pinho', faces: 'zZYy', cor: [VERM, VERDE, AZUL, OCRE][n % 4] });
    for (const x of [-w + 0.04, w - 0.04]) for (const [z, y] of [[-d + 0.03, h + 0.32], [d - 0.03, h + 0.04]]) { caixa(K, it, [x - 0.036, 0.012, z - 0.036, x + 0.036, y, z + 0.036], { tile: 'pinho', cor: LEITE }); K.torno([[0.044, 0], [0.047, 0.012], [0.024, 0.026], [0.026, 0.034], [0.042, 0.058], [0.040, 0.078], [0.022, 0.096], [0.002, 0.1]], { p: at(x, y - 0.002, z), n: 10, tile: 'pinho', cor: LEITE }); } // (each post turned off to a small knob)
    const L = w - 0.045, z0 = -d + 0.06, z1 = d - 0.06, topo = (a, b) => h - 0.03 + 0.06 * Math.sin(PI * lim(a, 0.02, 0.98)) ** 0.5 + 0.006 * Math.sin(b * 11 + a * 4 + n);
    K.superficie({ tile: 'junco', cor: [2.5, 1.95, 1.0], nu: 8, nv: 8, corte: 'trama', f: (a, b) => at((a * 2 - 1) * (L + 0.018), topo(a, b) - 0.014, z1 + 0.012 + (z0 - z1 - 0.012) * b) }); // (the straw: gold, a finger of it at the edges)
    if (la) K.superficie({ tile: 'trama', cor: [1.25, 1.23, 1.18], nu: 8, nv: 6, corte: 'trama', f: (a, b) => at((a * 2 - 1) * L, topo(a, b) - 0.002, z1 - 0.015 + (z0 + 0.03 - z1) * b), uv: (a, b) => [1.36 - (1 - b) * (z1 - z0 - 0.05) / 0.64, a * L * 2 / 0.32] }); // (its raw stretch where the blanket leaves it bare)
    if (dobrada) K.superficie({ tile: 'trama', cor: TONS[1], nu: 16, nv: 12, corte: 'trama', f: (a, b) => { const g = -b * PI * 2, c = Math.cos(g), q = Math.sin(g), u = a * 2 - 1, e = Math.sqrt(Math.max(0, 1 - Math.abs(u) ** 9)); return at(u * L * 0.9, h + 0.075 + Math.sign(q) * Math.abs(q) ** 0.6 * 0.055 * e, z1 - 0.24 - Math.sign(c) * Math.abs(c) ** 0.5 * 0.19 * (0.9 + 0.1 * e)); }, uv: (a, b) => [b * 1.45 + 0.2, a * L * 1.8 / 0.32] });
    else K.superficie({ tile: PA, cor: PA === 'trama' ? TONS[n % 3] : [1.2, 1.1, 1], nu: 14, nv: 14, corte: 'trama', f: (a, b) => { const u = (a * 2 - 1) * 1.15, cai = Math.max(0, Math.abs(u) - 0.98); return at(Math.sign(u) * Math.min(Math.abs(u), 1.0) * (L + (cai ? 0.052 : 0)), topo(a, b) + 0.008 - cai * L * 1.25 - 0.012 * Math.sin(b * 9 + n) * (cai ? 1 : 0), z1 + (z0 + 0.42 - z1) * b); }, uv: PA === 'trama' ? (a, b) => [b * (z1 - z0 - 0.42) / 0.64 + 0.22, (a * 2 - 1) * L * 1.15 / 0.32] : undefined });
    K.superficie({ tile: la ? 'trama' : 'junco', cor: la ? [1.35, 1.32, 1.26] : [2.3, 1.8, 0.95], nu: 10, nv: 8, corte: 'trama', f: (a, b) => { const u = a * 2 - 1, v = 1 - b * 2, e = Math.max(0, (1 - u ** 4) * (1 - v ** 4)); return at(u * L * 0.86, h + 0.0 + 0.11 * e ** 0.5, z0 + 0.2 + v * 0.15); }, uv: la ? (a, b) => [0.62 + b * 0.46 / 0.64, a * L * 1.72 / 0.32] : undefined });
  }
  // the loom: with the wool that is on it, or — a people with none — its bare frame, leaning on its feet
  function tear(S, K, it) { if (S.tem('la')) return K.item(it, 'tear'); K.toma(it); const w = it.w / 2 - 0.05, q = { tile: 'tabua-teto', cor: LEITE, pontas: 1 }, p = (x, y, z) => noMovel(it, x, y, z), z1 = -it.d / 2 + 0.06, z0 = Math.min(it.d / 2 - 0.05, z1 + 0.28), at = (x, y) => p(x, y, z0 + (z1 - z0) * y / 1.5);
    for (const s of [-1, 1]) { K.trave(at(s * (w - 0.04), 0.03), at(s * (w - 0.04), 1.5), [0.07, 0.06], q); K.trave(p(s * (w - 0.04), 0.035, -it.d / 2 + 0.03), p(s * (w - 0.04), 0.035, it.d / 2 - 0.02), [0.07, 0.05], q); } K.trave(at(-w, 1.47), at(w, 1.47), [0.075, 0.075], q); for (const y of [0.28, 0.78]) K.trave(at(-w + 0.04, y), at(w - 0.04, y), [0.035, 0.035], q); return true; }
  function moveis(S, K) {
    let a = Math.floor(sorte(S, 12) * 3), c = 0, t = 0; const resto = []; const dono = q => (q.it && q.it.papel === 'governante' ? 0 : 1), camas = S.itens.filter(q => q.kind === 'cama-fechada').sort((p, q) => dono(p) - dono(q) || p.z - q.z);
    for (const it of S.itens) { if (it.kind === 'cama-fechada') fechada(S, K, it, camas.indexOf(it)); else if (it.kind === 'arca' && K.item(it, ARCAS[a % 3])) a++; else if (it.kind === 'banco-cama') longoBanco(S, K, it); else if (it.kind === 'catre') catre(S, K, it, t++); else if (it.kind === 'berco' && K.item(it, 'berco')) { if (S.tem('la')) sobre(K, it, 'berco-la'); } else if (it.kind === 'tear' && tear(S, K, it)) c++; else if (it.kind === 'banco' && it.w < 2.2 && K.item(it, 'banco', { k: [Math.min(1.05, it.w / 1.1), 1, 1] })) { if (S.tem('la')) forra(S, K, it); } else if (PECAS[it.kind] && K.item(it, PECAS[it.kind], { cor: S.fn === 'tesouro' ? [2.5, 2.4, 2.25] : TOM[it.kind] })) c++; else if (it.kind === 'cofre' && K.item(it, 'cofre', { cor: S.fn === 'tesouro' ? [2, 1.94, 1.84] : undefined })) c++; else if (it.kind === 'braseiro' && K.item(it, 'braseiro', { k: it.h / 1.1 })) c++; else if (it.kind === 'mesa-mapa') { B.tabuleiro(S, K, it); if (K.mapa) K.mapa(it, { y: it.h + 0.012, margem: 0.1 }); } else resto.push(it); }
    B.pecas(Object.assign({}, S, { itens: resto }), K); void c;
  }
  // (the door the treasury and the study share: iron over oak, the same leaf asked by both)
  function portaForte(S, K) { for (const k of LADOS) for (const v of K.vaos(k, 'porta')) { const d = S.p.doors.find(q => q.id === v.porta); if (d && (d.rooms || []).some(r => { const m = S.p.rooms.find(q => q.id === r); return m && m.fn === 'tesouro'; })) K.porta(v, 'folha-tesouro'); } }
  // (the boards of a floor, scrubbed; the wool down its middle, a braid round it — clear of the walls' furniture)
  function chao(S, K, cor, r) { for (const q of sobra(inteira(S), pocos(S))) K.piso({ tile: 'tabua-chao', cor: cor || [1.55, 1.5, 1.42], r: q }); if (r && S.tem('la') && !pocos(S).length) { K.piso({ tile: 'la', r, y: 0.019, corte: 'olho' }); K.cercadura('degrau', { r, w: 0.1, y: 0.021 }); } }

  // ------------------------------ the rooms ------------------------------
  // the lord's own chamber: a ship turned over it; the closed beds against the blue; down the side with no window the dance, the bride's wagon and the sea
  function aposento(S, K) {
    const lz = S.D >= S.W, cab = lz ? ['fundo', 'frente'] : ['esq', 'dir'], lon = lz ? ['dir', 'esq'] : ['fundo', 'frente'], furos = pocos(S, true).length || S.telhado, yT = furos ? S.H - 0.06 : 3.62; const A = armar(S, K, yT, { sobe: 1, barra: VERM, campo: { [cab[0]]: AZUL, [cab[1]]: AZUL }, passo: 1.95 });
    if (S.telhado) telhado(S, K); else if (furos) forro(S, K, S.H - 0.03); else casco(S, K, yT - 0.03);
    const y1 = 3.04; let q = null; for (const k of lon) if (paredeDe(S, k)) for (const r of livres(S, K, k, 1.7, y1 + 0.05)) if (!q || r[1] - r[0] > q.b - q.a) q = { k, a: r[0], b: r[1] }; if (q) longo(S, K, q.k, q.a + 0.1, q.b, y1, 1.46, 'tapete-festa-2', 2.98, 6.4);
    for (const it of S.itens) if (it.kind === 'banco-cama') dorsal(S, K, it, 1.5, [0.62, 0.95, 1.5]);
    if (q) { const k = lon.find(e => e !== q.k), o = paredeDe(S, k) && livres(S, K, k, 1.75, y1 + 0.05).filter(e => e[1] - e[0] > 1.9).sort((a, b) => (b[1] - b[0]) - (a[1] - a[0]))[0]; if (o) longo(S, K, k, o[0], o[1], y1, 1.3, 'tapete-longo-2', 3.28, 4.78); }
    const r = lz ? [-0.6, -S.D / 2 + 2.5, 0.6, S.D / 2 - 2.5] : [-S.W / 2 + 2.5, -0.6, S.W / 2 - 2.5, 0.6]; chao(S, K, null, Math.max(r[2] - r[0], r[3] - r[1]) > 2 ? r : null);
    S.itens.filter(i => /^cama/.test(i.kind)).forEach((c, i) => { const p = noMovel(c, 0.05, 0, c.d / 2 + 0.62); pelego(S, K, p[0], p[2], c.ry + 0.3 - i, 0.7, i ? [0.62, 0.46, 0.35] : [1.3, 1.24, 1.14], 0.026); }); moveis(S, K); K.fachos({ k: 1 });
  }
  aposento.grupo = 'corte';

  // the study: the great tree on a wall of red, over against who comes in; the tallies on their pegs; a low ceiling
  function gabinete(S, K) {
    const yT = S.telhado || pocos(S, true).length ? S.H - 0.06 : 3.6, porta = LADOS.find(k => K.vaos(k, 'porta').some(v => { const d = S.p.doors.find(q => q.id === v.porta); return d && (d.rooms || []).some(r => { const m = S.p.rooms.find(q => q.id === r); return m && /patio|vestibulo|portico/.test(m.fn || ''); }); })), OP = { fundo: 'frente', frente: 'fundo', esq: 'dir', dir: 'esq' };
    const p = lugar(S, K, [...new Set([OP[porta], 'fundo', 'dir', 'esq', 'frente'].filter(Boolean))], 1.62, 0.34, 2.4), sem = p ? { [p.k]: [[p.u - 0.8, p.u + 0.8]] } : {}; const A = armar(S, K, yT, { barra: VERDE, campo: p ? { [p.k]: VERM } : {}, sem, passo: 1.6, pinho: CLARA });
    if (S.telhado) telhado(S, K); else forro(S, K, yT + 0.17, { passo: 1.1 }); if (p) K.parede(p.k, { mural: 'arvore', u0: p.u - 0.8, u1: p.u + 0.8, de: 0.34, ate: 2.74, sai: 0.06, cor: [2.5, 2.25, 2.0] });
    const luz = S.itens.filter(q => q.kind === 'lampadario'), deLuz = (k, u) => luz.some(q => { const F = S.lados[k], x = q.x - F.o[0], z = q.z - F.o[1]; return x * F.n[0] + z * F.n[1] < 0.6 && Math.abs(x * F.u[0] + z * F.u[1] - u) < 1.1; }); // (tallies are wood: none by a flame)
    let n = 0; for (const k of LADOS) if (paredeDe(S, k) && !(p && k === p.k)) for (const r of livres(S, K, k, 1.4, 2.2)) { const w = Math.min(1.5, r[1] - r[0] - 0.3); if (n < 2 && w > 0.55 && !deLuz(k, (r[0] + r[1]) / 2)) { talhas(S, K, k, (r[0] + r[1] - w) / 2, (r[0] + r[1] + w) / 2, 2.16); n++; } }
    chao(S, K); const c = S.itens.find(q => q.kind === 'mesa-gabinete'); if (c) { const m = noMovel(c, 0, 0, 0.55); pelego(S, K, lim(m[0], -S.W / 2 + 1.1, S.W / 2 - 1.1), lim(m[2], -S.D / 2 + 1.1, S.D / 2 - 1.1), c.ry, 0.95, [0.62, 0.46, 0.35], 0.02); } moveis(S, K); portaForte(S, K); K.fachos({ k: 1 }); void A;
  }
  gabinete.grupo = 'corte';

  // the treasury: small and thick, a ship's hold — round logs laid one on the other, straps of iron down them, the chest against its red boards
  function tesouro(S, K) {
    const yT = S.telhado || pocos(S, true).length ? S.H - 0.05 : 3.3, h = 0.27, n = Math.round((yT - 0.02) / h), p = (yT - 0.02) / n; K.pedra({ tile: 'pinho', cor: CAIADA });
    for (const k of LADOS) if (paredeDe(S, k)) for (const v of K.vaos(k)) K.moldura(k, v, { trim: 'batente', w: v.tipo === 'janela' ? MJ : MP, sai: 0.105 });
    // (what stands against a wall — the chest, the shelf — has flat boards behind it, never a log through its back: the logs stop at its sides, and at its head)
    const encosta = {}, co = S.itens.find(q => q.kind === 'cofre'); let quadro = null; for (const it of S.itens) if (it.h > 0.3 && !/^lamp|^bras/.test(it.kind)) for (const k of LADOS) { if (!paredeDe(S, k)) continue; const F = S.lados[k], x = it.x - F.o[0], z = it.z - F.o[1], c = Math.sin(it.ry) * F.n[0] + Math.cos(it.ry) * F.n[1], d = x * F.n[0] + z * F.n[1] - (Math.abs(c) > 0.7 ? it.d : it.w) / 2; if (d > (it === co ? 0.5 : 0.14)) continue;
      const u = x * F.u[0] + z * F.u[1], l = (Math.abs(c) > 0.7 ? it.w : it.d) / 2, L = F.len / 2; if (it !== co) { (encosta[k] = encosta[k] || []).push([u - l - 0.04, u + l + 0.04, it.h + 0.05]); continue; }
      if (c < 0.7) continue; const w = Math.min(1.06, F.len - 0.2), m = lim(u, -L + w / 2 + 0.09, L - w / 2 - 0.09), vs = K.vaos(k).filter(v => v.u1 + 0.1 > m - w / 2 && v.u0 - 0.1 < m + w / 2); if (vs.some(v => v.y0 < 1)) continue; const y = Math.min(2.2, ...vs.map(v => v.y0 - 0.42)); quadro = { k, u: m, w, y }; (encosta[k] = encosta[k] || []).push([m - w / 2 - 0.07, m + w / 2 + 0.07, y + 0.3]); }
    const C = arco(p / 2, 0.082), solto = (k, a, b, y) => (encosta[k] || []).filter(q => y < q[2]).reduce((rs, q) => rs.flatMap(r => [[r[0], Math.min(r[1], q[0])], [Math.max(r[0], q[1]), r[1]]].filter(e => e[1] - e[0] > 0.06)), [[a, b]]); for (const k of LADOS) if (paredeDe(S, k)) { K.parede(k, { de: 0.0, ate: Math.min(S.H - 0.005, yT + 0.185), tile: 'pinho', sai: 0.012, cor: CLARA });
      for (let i = 0; i < n; i++) { const y = 0.02 + p * i; for (const q of livres(S, K, k, y + 0.01, y + p - 0.01)) for (const [a, b] of solto(k, q[0], q[1], y)) { const L = b - a, f0 = sorte(S, i * 9 + LADOS.indexOf(k) + 60), t = 0.92 + 0.2 * sorte(S, i * 5 + LADOS.indexOf(k) + 30); K.superficie({ tile: 'tabua-teto', cor: CAIADA.map(c => c * t), nu: Math.max(2, Math.ceil(L * 1.5)), nv: 8, f: (u, v) => { const g = (v - 0.5) * PI * 0.94; return em(S.lados[k], a + u * L, y + p / 2 + Math.sin(g) * p / 2, 0.014 + Math.cos(g) * 0.082); }, uv: (u, v) => [f0 + u * L / 2.4, f0 * 3 + C.em(0.03 + 0.94 * v) * C.L / 2.4], sh: (u, v) => 0.45 + 0.55 * Math.cos((v - 0.5) * PI * 0.94) ** 0.6 }); } }
      for (const u of [-S.lados[k].len / 2 + R0 * 0.5, S.lados[k].len / 2 - R0 * 0.5, ...rit(S.lados[k].len, 1.5)]) if (!(encosta[k] || []).some(q => u > q[0] - 0.09 && u < q[1] + 0.09) && livres(S, K, k, 0.1, yT - 0.3).some(q => u - 0.05 > q[0] - 0.09 && u + 0.05 < q[1] + 0.09)) K.trave(em(S.lados[k], u, 0.02, 0.075), em(S.lados[k], u, yT - 0.2, 0.075), [0.15, 0.1], { trim: 'batente', cima: [S.lados[k].n[0], 0, S.lados[k].n[1]], cor: [1.6, 1.5, 1.4] }); }
    // (the chest's own place: red boards in a carved frame behind it, under the window if there is one, a step of oak at its feet)
    if (quadro) { const { k, u, w, y } = quadro; K.parede(k, { u0: u - w / 2, u1: u + w / 2, de: 0.02, ate: y, tile: 'pinho', cor: [1.5, 0.44, 0.38], sai: 0.05 }); K.linha('entalhe', { lados: [k], de: u - w / 2 - 0.06, ate: u + w / 2 + 0.06, y: y - 0.02, h: 0.3, sai: 0.09 }); for (const s of [-1, 1]) K.trave(em(S.lados[k], u + s * (w / 2 + 0.02), 0.02, 0.055), em(S.lados[k], u + s * (w / 2 + 0.02), y - 0.01, 0.055), [0.09, 0.1], { trim: 'batente', cima: [S.lados[k].n[0], 0, S.lados[k].n[1]] }); }
    K.linha('frechal', { y: yT - 0.24, h: 0.26, sai: 0.14 }); if (S.telhado) telhado(S, K); else forro(S, K, yT + 0.17, { passo: 0.8, cor: LEITE }); if (co) { const c = Math.abs(Math.cos(co.ry)) > 0.5, w = (c ? co.w : co.d) / 2 + 0.16, d = (c ? co.d : co.w) / 2 + 0.16; K.cercadura('degrau', { r: [co.x - w, co.z - d, co.x + w, co.z + d], w: 0.12, y: 0.02 }); }
    chao(S, K, [2, 1.95, 1.85]); moveis(S, K); portaForte(S, K); K.fachos({ k: 0.7 });
  }
  tesouro.grupo = 'corte';

  // where others of the house sleep: the same pine, a dado and a wall of its own paint, a low boarded ceiling
  function quarto(S, K, o) {
    const alto = S.telhado || pocos(S, true).length, yT = alto ? S.H - 0.06 : 3.6, k0 = S.D >= S.W ? 'fundo' : 'esq'; armar(S, K, yT, { barra: o.barra, campo: o.campo ? { [k0]: o.campo } : {}, pinho: o.pinho, passo: 2.1, lisa: o.simples }); if (S.telhado) telhado(S, K); else forro(S, K, yT + 0.17, { cor: o.teto, simples: o.simples });
    if (o.pano) { let q = null; for (const k of LADOS) if (paredeDe(S, k)) for (const r of livres(S, K, k, 1.7, 2.9)) if (!q || r[1] - r[0] > q.b - q.a) q = { k, a: r[0], b: r[1] }; if (q) longo(S, K, q.k, q.a, q.b, 2.8, 1.3, ...o.pano); }
    for (const it of S.itens) if (it.kind === 'banco-cama') dorsal(S, K, it, 1.5); chao(S, K, o.chao, o.tapete && Math.min(S.W, S.D) > 2.8 ? [-S.W / 2 + 1.1, -S.D / 2 + 1.1, S.W / 2 - 1.1, S.D / 2 - 1.1] : null); moveis(S, K); K.fachos({ k: 0.9 });
  }
  function familia(S, K) { quarto(S, K, { barra: AZUL, campo: OCRE, pano: ['tapete-festa', 0.1, 2.52], tapete: 1 }); }
  function hospedes(S, K) { quarto(S, K, { barra: VERDE, campo: VERM, pano: ['tapete-longo', 1.22, 4.02], tapete: 1 }); }
  // the household's: whitewashed boards, their four cots each with its colour, the cupboard
  function servico(S, K) { quarto(S, K, { simples: 1, barra: OCRE, pinho: LEITE, chao: [1.4, 1.36, 1.3] }); }
  familia.grupo = hospedes.grupo = servico.grupo = 'corte';

  // the feast, in the houses with a room of its own: shields to a man's height, the second tapestry over them, rushes on the floor, the tables where the plan sets them
  function banquete(S, K) {
    const A = paredes(S, K, S.H, { faixa: 'corvos' }), furos = pocos(S, true); if (S.telhado) telhado(S, K); else if (furos.length) forro(S, K, S.H - 0.03); else plano(S, K, { passo: 1.05 });
    chao(S, K, [1.3, 1.25, 1.16]); const r = inteiro(S, 0.5); if (!pocos(S).length) { K.piso({ tile: 'junco', r, y: 0.018, cor: '#c9aa84' }); K.cercadura('degrau', { r, w: 0.13, y: 0.02 }); } fila(S, K, A.est, 1.12, 0.86); historia(S, K, A, A.yB - 0.06, FESTA); moveis(S, K); festa(S, K); K.fachos(); void poste;
  }
  banquete.grupo = 'corte';

  Sa.estilo('nordico', { banquete, gabinete, tesouro, aposento, familia, hospedes, servico });
})(window.G);
