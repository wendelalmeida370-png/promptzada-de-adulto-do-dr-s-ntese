'use strict';
// ============================================================
//  The noble rooms, the Egyptian's palace as it is lived in: the
//  feast, the study, the treasury, the ruler's chamber, the
//  family's room and the guests' — G.Sala3D (js/sala3d.js) runs
//  them, with the second group of the people's pack
//  (js/nobre-egipcio-corte*.js: arte/nobre/povos/egipcio_festa.py,
//  egipcio_corte_plano.py, egipcio_estado.py, egipcio_vivido.py) and the bench of its
//  halls (js/sala-egipcio.js). «The night of stars over the
//  papyrus», indoors: rooms 4.6 m high, one hero in each —
//   · the banquet: an arbour. The vine hangs between its poles over
//     the whole room, the sky through its lattice, its shoots and its
//     bunches in the round under it, the feast is painted along the walls, the
//     pool lies between the two rows of chairs, the sun spreads
//     its wings behind who gives the feast;
//   · the study: white walls, hung with mats; the baboon of the
//     scribes sits in his niche over the ruler's chair;
//   · the treasury: a white coffer under a vault of night, what it
//     keeps painted round it, high; over the chests the two who watch;
//   · the chamber: the vault of stars low over the bed, the ducks
//     rising from the reeds where the day comes in;
//   · the family at its game over a ceiling of mats, the guest in
//     an orchard by the water.
//  The place of every piece is the plan's (S.itens). Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa || !Sa.oficina || !Sa.oficina.egipcio) return;
  const { GOLA, TORO, NOITE, CLARO, DIA, corrido, arca, movel } = Sa.oficina.egipcio;
  const LADOS = ['fundo', 'dir', 'frente', 'esq'], PE = 0.25, DADO = 0.8, MJ = 0.13, MP = 0.2, TERRA = '#7d3424', CEU = [1.55, 1.5, 1.42], LATADA = [1.95, 1.9, 1.8], TARDE = [0.62, 1.12, 1.62]; // (CEU, LATADA: a ceiling is lit only by what the floor gives back — its painter's colours lifted, or the night has no stars)
  const parede = (S, k) => !S.lados[k].aberto, giro = F => Math.atan2(F.n[0], F.n[1]), em = (F, u, y, d) => [F.o[0] + F.u[0] * u + F.n[0] * d, y, F.o[1] + F.u[1] * u + F.n[1] * d], uDe = (F, it) => (it.x - F.o[0]) * F.u[0] + (it.z - F.o[1]) * F.u[1], longeDe = (F, it) => (it.x - F.o[0]) * F.n[0] + (it.z - F.o[1]) * F.n[1];
  const mol = v => (v.tipo === 'janela' ? MJ : MP);
  // (the free runs of a side between two heights, the frames of its openings out)
  function livres(S, K, k, y0, y1) { const L = S.lados[k].len / 2; let out = [[-L, L]]; for (const v of K.vaos(k)) { const m = K.larguraDe(k, v, mol(v)); if (v.y1 + m < y0 || (v.y0 > 0.1 ? v.y0 - m : 0) > y1) continue; out = out.flatMap(([a, b]) => [[a, Math.min(b, v.u0 - m)], [Math.max(a, v.u1 + m), b]]).filter(q => q[1] - q[0] > 0.02); } return out; }
  // the frames: a window's plain; a door's under its own roll and cavetto, where there is room for them under y
  function vaos(S, K, y) {
    for (const k of LADOS) if (parede(S, k)) for (const v of K.vaos(k)) { K.moldura(k, v, { trim: 'batente', w: mol(v), sai: 0.07 }); const L = S.lados[k].len / 2, w = Math.min(MP, L - Math.abs(v.u0) - 0.03, L - Math.abs(v.u1) - 0.03); /* (the frame's own width near a corner: K.moldura) */ if (v.tipo === 'janela' || w < 0.05 || v.y1 + w + 0.31 > y) continue; const a = Math.max(-L + 0.01, v.u0 - w - 0.02), b = Math.min(L - 0.01, v.u1 + w + 0.02); if (K.vaos(k, 'janela').some(j => j.u1 + MJ > a && j.u0 - MJ < b && j.y0 - MJ < v.y1 + w + 0.3)) continue;
      K.linha('toro', { lados: [k], de: a, ate: b, y: v.y1 + w - 0.005, perfil: TORO(0.075, 0.09) }); K.linha('gola', { lados: [k], de: a, ate: b, y: v.y1 + w + 0.07, perfil: GOLA(0.23, 0.17) }); }
  }

  // ------------------------------ the stairs' wells ------------------------------
  // (a flight that goes up from the room leaves its ceiling by a well, one that comes into it comes through its floor: neither is painted over — [x0, z0, x1, z1] in the room's own frame)
  function pocos(S, teto) { const r = S.area, cx = (r[0] + r[2]) / 2, cz = (r[1] + r[3]) / 2, ez = [Math.sin(S.yaw), Math.cos(S.yaw)], ex = [ez[1], -ez[0]], at = (x, z) => [(x - cx) * ex[0] + (z - cz) * ex[1], (x - cx) * ez[0] + (z - cz) * ez[1]];
    return (S.p.stairs || []).filter(s => s.hole && (teto ? s.lv0 : s.lv1) === S.lv).map(s => { const a = at(s.hole[0], s.hole[1]), b = at(s.hole[2], s.hole[3]); return [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[0], b[0]), Math.max(a[1], b[1])]; }).filter(h => h[2] > -S.W / 2 && h[0] < S.W / 2 && h[3] > -S.D / 2 && h[1] < S.D / 2); }
  const sobra = (r, furos) => (furos.length ? Sa.fora(r, furos) : [r]).filter(q => q[2] - q[0] > 0.01 && q[3] - q[1] > 0.01), inteira = S => [-S.W / 2, -S.D / 2, S.W / 2, S.D / 2];
  // (the board round a well: from the ceiling's lowest place to the storey's boards)
  function boca(S, K, h, y) { const W = S.W / 2, D = S.D / 2, c = [[h[0], h[1]], [h[2], h[1]], [h[2], h[3]], [h[0], h[3]]]; for (let i = 0; i < 4; i++) { const a = c[i], b = c[(i + 1) % 4], x = Math.abs(a[0] - b[0]) < 0.01; if (x ? Math.abs(a[0]) > W - 0.05 : Math.abs(a[1]) > D - 0.05) continue; const lim = (v, L) => Math.max(-L, Math.min(L, v)), e = 0.03, m = [(h[0] + h[2]) / 2, (h[1] + h[3]) / 2], s = x ? Math.sign(a[0] - m[0]) : Math.sign(a[1] - m[1]);
      K.bloco(x ? [Math.min(a[0], a[0] + s * e), y, lim(Math.min(a[1], b[1]), D), Math.max(a[0], a[0] + s * e), S.H - 0.005, lim(Math.max(a[1], b[1]), D)] : [lim(Math.min(a[0], b[0]), W), y, Math.min(a[1], a[1] + s * e), lim(Math.max(a[0], b[0]), W), S.H - 0.005, Math.max(a[1], a[1] + s * e)], { trim: 'batente', corte: 'olho', faces: x ? 'xXy' : 'zZy', teto: 1 }); } }

  // ------------------------------ the arbour ------------------------------
  // the vine laid over its poles: each bay hangs by its weight between two of them, a hand and a half deep, and no two alike across the room;
  // the picture has a pole every metre and a half, and a true one lies under each. From the poles the shoots spring and bow (the pack's
  // 'ramo'), beside them the bunches hang by twos and threes ('cacho'), the longest shoots down by the walls. → the lowest place of it
  // (the picture goes along the bay by the length it hangs, not by the floor under it: by the floor, the leaves near the poles of a wide bay were a fifth longer)
  function latada(S, K) {
    const W = S.W / 2, D = S.D / 2, n = Math.max(1, Math.round(S.D / 1.5)), p = S.D / n, y = S.H - 0.09, f = Math.min(0.23, 0.35 - p * 0.085), a2 = (Math.PI * f / p) ** 2, corda = t => t + a2 / (8 * Math.PI * (1 + a2 / 4)) * Math.sin(2 * Math.PI * t), furos = pocos(S, true), r = 0.052, fz = S.dado(60) * 6, cai = (x, i, t) => y - f * Math.sin(Math.PI * t) * (1 + 0.13 * Math.sin(x * 2.3 + i * 2.4 + fz)), alto = (x, z) => { const v = (z + D) / p, i = Math.min(n - 1, Math.max(0, Math.floor(v + 1e-9))); return cai(x, i, Math.min(1, Math.max(0, v - i))); };
    for (let i = 0; i < n; i++) for (const c of sobra([-W, -D + p * i, W, -D + p * (i + 1)], furos)) { const w = c[2] - c[0], d = c[3] - c[1], z0 = -D + p * i; K.superficie({ tile: 'parreira', cor: LATADA, nu: Math.max(2, Math.round(w / 0.4)), nv: 10, f: (u, v) => { const z = c[1] + v * d, x = c[0] + u * w; return [x, cai(x, i, Math.max(0, Math.min(1, (z - z0) / p))), z]; }, uv: (u, v) => [(c[0] + u * w) / 3, 0.25 + 0.5 * (i + corda(Math.max(0, Math.min(1, (c[1] + v * d - z0) / p))))], sh: (u, v) => { const z = c[1] + v * d, x = c[0] + u * w; return 1 - 0.3 * Math.exp(-(W - Math.abs(x)) / 0.3) - 0.22 * Math.exp(-Math.min(z - z0, z0 + p - z) / 0.12); } }); }
    const C = []; for (let i = 0; i <= 14; i++) { const a = Math.PI * 2 * i / 14; C.push([r * Math.cos(a), r * Math.sin(a)]); }
    const fora = (x, z) => furos.some(h => x > h[0] - 0.25 && x < h[2] + 0.25 && z > h[1] - 0.25 && z < h[3] + 0.25), farto = S.W * S.D < 50 ? 1 : 0.36, ha = m => K.tem('modelo', m); let q = 0; // (farto: the room's budget of triangles is one, however long its arbour)
    for (let i = 0; i <= n; i++) { const z = Math.max(-D + 0.05, Math.min(D - 0.05, -D + p * i)); for (const c of sobra([-W, z - 0.03, W, z + 0.03], furos)) if (c[3] - c[1] > 0.05) K.varre(C, [[c[0], y - 0.035, z], [c[2], y - 0.035, z]], { trim: 'toro', corte: 'olho' });
      const ponta = i === 0 || i === n, g = Math.max(2, Math.round(S.W * (ponta ? 0.5 : 0.75) * farto));
      if (ha('ramo')) { const m = Math.max(2, Math.round(S.W * 1.25 * farto)); for (let j = 0; j < m; j++) { const e = S.dado(500 + ++q), x = -W + S.W * (j + 0.25 + 0.5 * e) / m, l = e < 0.5 ? 1 : -1, zr = ponta ? z + (i === 0 ? 1 : -1) * 0.12 : z + l * 0.02; if (fora(x, z)) continue; const rumo = ponta ? (i === 0 ? 1 : -1) * Math.PI / 2 * -1 + (e - 0.5) : l * Math.PI / 2 + (S.dado(540 + q) - 0.5) * 1.6; K.modelo('ramo', { p: [x, y - 0.05, zr], ry: rumo, k: 0.85 + 0.4 * S.dado(580 + q), cor: LATADA, sombra: false }); }
        if (!ponta && ha('ramo-2') && (farto === 1 || i % 2)) for (const s of [-1, 1]) if (parede(S, s < 0 ? 'esq' : 'dir') && !fora(s * (W - 0.2), z)) K.modelo('ramo-2', { p: [s * (W - 0.17), y - 0.05, z + s * 0.12], ry: (s < 0 ? -1 : 1) * Math.PI / 2 + (S.dado(620 + ++q) - 0.5), k: 0.9 + 0.25 * S.dado(640 + q), cor: LATADA, sombra: false }); }
      if (ha('cacho')) for (let j = 0; j < g; j++) { const x0 = -W + 0.3 + (S.W - 0.6) * (j + 0.2 + 0.6 * S.dado(700 + ++q)) / g, m = farto === 1 && S.dado(720 + q) < 0.45 ? 3 : 2; for (let k = 0; k < m; k++) { const x = x0 + (k - (m - 1) / 2) * 0.21, z1 = Math.max(-D + 0.14, Math.min(D - 0.14, z + (k % 2 ? -1 : 1) * (0.09 + 0.12 * S.dado(740 + q * 3 + k)) * (ponta ? (i === 0 ? 1 : -1) * (k % 2 ? -1 : 1) : 1))); if (Math.abs(x) > W - 0.16 || fora(x, z1)) continue; K.modelo((k === 1 || farto < 1) && ha('cacho-2') ? 'cacho-2' : 'cacho', { p: [x, alto(x, z1) + 0.015 - 0.07 * (k === 1 ? 1 : 0), z1], ry: S.dado(800 + q * 3 + k) * 6.28, k: 0.84 + 0.3 * S.dado(860 + q * 3 + k), cor: LATADA, sombra: false }); } } }
    for (const h of furos) boca(S, K, h, y - f - 0.05);
    return y - f * 1.13;
  }

  // ------------------------------ the bands of figures ------------------------------
  // (the feast is 12.8 m that do not come round, and is only cut where nobody sits: each free run of a wall takes the stretch that fits it best, what is over a post of red earth at both its ends)
  const VAGOS = [0, 2.4, 5.45, 6.4, 7.15, 8.05, 9.7];
  function festa(S, K, y, h) {
    const vs = VAGOS.flatMap(v => [v, v + 12.8, v + 25.6]); let at = 0; const postos = []; if (!K.tem('trim', 'festa')) return;
    // (a table of guests is dear where it is already, dearest on the wall across from it: nobody dines before a mirror)
    const visto = (k, v0, v1) => { let c = 0; for (const [q, a, b] of postos) for (const s of [-12.8, 0, 12.8, 25.6, -25.6]) c += Math.max(0, Math.min(v1, b + s) - Math.max(v0, a + s)) * ((q === 'esq' && k === 'dir') || (q === 'fundo' && k === 'frente') ? 0.55 : q === k ? 0.4 : 0.25); return c; };
    for (const k of ['esq', 'fundo', 'dir', 'frente']) if (parede(S, k)) for (const [a, b] of livres(S, K, k, y + 0.01, y + h - 0.01)) {
      const L = b - a; let m = null; for (const v0 of VAGOS) for (const v1 of vs) { const d = v1 - v0; if (d < Math.min(L - 0.95, 6) || d < 0.5 || d > L + 0.06) continue; const c = Math.abs(L - d) + (Math.abs((v0 - at + 6.4 + 12.8) % 12.8 - 6.4)) * 0.01 + visto(k, v0, v1); if (!m || c < m.c) m = { c, v0, v1, d }; }
      if (!m) { ponta(K, k, a, b, y, h); continue; }
      const g = Math.max(0, (L - m.d) / 2), u0 = a + (g > 0.03 ? g : 0), u1 = b - (g > 0.03 ? g : 0); at = m.v1 % 12.8; postos.push([k, m.v0, m.v1]); K.linha('festa', { lados: [k], de: u0, ate: u1, y, h, sai: 0.03, mais: ['festa-2'], cor: [1.34, 1.23, 1.02], fase: (m.v0 + m.v1) / 2 / 6.4 });
      if (g > 0.03) for (const [x0, x1] of [[a, u0], [u1, b]]) ponta(K, k, x0, x1, y, h); }
  }
  // (what is over at its ends: red earth where it is a hand wide, else the sky of the feast between two posts of it)
  function ponta(K, k, a, b, y, h) { const w = b - a < 0.2 ? (b - a) / 2 : 0.05, P = (u0, u1) => K.parede(k, { u0, u1, de: y, ate: y + h, tile: 'liso-fora', sai: 0.036, cor: TERRA }); if (b - a < 0.2) { P(a, b); return; } P(a, a + w); P(b - w, b); K.parede(k, { u0: a + w, u1: b - w, de: y, ate: y + h, tile: 'reboco', sai: 0.026, cor: [1.12, 1.25, 1.02] }); }

  // ------------------------------ the walls ------------------------------
  // the foot of black stone and over it the painted doors, to 1.05 m
  function pe(S, K, q) { const sem = atras(S), T = G.Nobre3D.trim(S.povo, 'rodape'), n = T ? 2 * (S.W + S.D) / T.len : 1; if (Math.abs(n / Math.max(1, Math.round(n)) - 1) < 0.1) K.linha('rodape', { y: 0, sai: 0.06, sem }); else for (const k of LADOS) K.linha('rodape', { lados: [k], y: 0, sai: 0.06, sem }); /* (round a small room the ring would pull it out of its measure) */ if (!q || q.dado !== false) K.linha('nichos', { y: PE, h: DADO, sai: 0.045, sem, cor: (q && q.cor) || [1.06, 1, 0.96] }); }
  // (what stands tight against a wall has no strip behind it: the paint of the foot came through the backs of the tall pieces)
  const atras = S => { const o = {}; for (const k of LADOS) { const F = S.lados[k]; if (F.aberto) continue; o[k] = S.itens.filter(it => it.h > 0.6 && it.w > 0.55 && !/^cadeira|^jarros|^lampad|^harpa/.test(it.kind)).map(it => { const reto = Math.abs(Math.cos(it.ry - giro(F))) > 0.7; return { it, w: (reto ? it.w : it.d) / 2, d: (reto ? it.d : it.w) / 2 }; }).filter(q => longeDe(F, q.it) - q.d < 0.09).map(q => ({ u0: uDe(F, q.it) - q.w + 0.03, u1: uDe(F, q.it) + q.w - 0.03, y0: -0.01, y1: q.it.h - 0.05 })); } return o; };
  // the crown: khekers, the roll and the cavetto, their top at y; behind them the night, to the ceiling. → the khekers' foot
  function coroa(S, K, y, q) { q = q || {}; const g = q.gola === undefined ? 0.24 : q.gola, t = 0.085, hk = q.kheker === undefined ? 0.42 : q.kheker, yk = y - g - t - hk; if (g) K.linha('gola', { y: y - g, perfil: GOLA(g, 0.17) }); K.linha('toro', { y: y - g - t, perfil: TORO(t, 0.075) }); if (hk) K.linha('kheker', { y: yk, h: hk, sai: 0.035 });
    for (const k of LADOS) if (parede(S, k)) K.parede(k, { de: yk, ate: S.H - 0.004, tile: 'reboco', sai: 0.014, cor: q.ceu || NOITE }); return yk; }
  // (behind a tall piece the foot of the wall has no painted dado: plaster — on a side with a picture too: beside a press it was seen that there was nothing, L-2691d)
  const porTras = (S, K, k, y0, cor) => { for (const q of atras(S)[k] || []) K.parede(k, { u0: q.u0, u1: q.u1, de: 0.01, ate: y0, tile: 'reboco', sai: 0.012, cor: cor || CLARO }); };
  const cal = (S, K, k, y0, y1, cor) => { K.parede(k, { de: y0, ate: y1, tile: 'reboco', sai: 0.012, cor: cor || CLARO }); porTras(S, K, k, y0, cor); };
  // the stems of papyrus that carry the arbour's poles, half out of the wall, from y0 up to y1, as thick as an arm
  function hastes(S, K, y0, y1) { const n = Math.max(1, Math.round(S.D / 1.5)), p = S.D / n, h = y1 - y0; if (h < 0.7) return; for (const k of ['esq', 'dir']) if (parede(S, k)) { const F = S.lados[k]; for (let i = 1; i < n; i++) { const z = -S.D / 2 + p * i, u = (z - F.o[1]) * F.u[1]; if (F.vaos.some(v => v.u1 + mol(v) + 0.1 > u && v.u0 - mol(v) - 0.1 < u && v.y1 + mol(v) + (v.tipo === 'janela' ? 0 : 0.34) > y0)) continue; const q = em(F, u, y0, 0.03);
      K.torno([[0, 0], [0.085, 0], [0.090, 0.03], [0.070, 0.055], [0.048, 0.07], [0.066, 0.15], [0.062, 0.26], [0.052, h * 0.6], [0.044, h - 0.25]], { p: q, n: 14, tile: 'liso-fora', cor: '#24503c' });
      for (const [y, c] of [[0.27, '#8e2f1f'], [0.30, '#c08a34'], [0.33, '#27497d'], [h - 0.33, '#8e2f1f'], [h - 0.30, '#c08a34'], [h - 0.27, '#27497d']]) K.torno([[0.040, 0], [0.066, 0.004], [0.066, 0.024], [0.040, 0.028]], { p: [q[0], y0 + y, q[2]], n: 12, tile: 'liso-fora', cor: c });
      K.torno([[0.044, 0], [0.052, 0.05], [0.080, 0.12], [0.128, 0.165], [0.134, 0.18], [0, 0.18]], { p: [q[0], y1 - 0.185, q[2]], n: 16, tile: 'liso-fora', cor: '#2f6a45' });
      // (the sheath at its foot: long leaves, that open away from the stem)
      for (const [a, l] of [[-1.25, 0.40], [1.25, 0.40], [-0.45, 0.54], [0.5, 0.50]]) { const c = Math.cos(a), s = Math.sin(a), X = F.u[0] * s + F.n[0] * c, Z = F.u[1] * s + F.n[1] * c, tx = Z, tz = -X; K.superficie({ tile: 'liso-fora', cor: Math.abs(a) > 1 ? '#3f7d4e' : '#5c9150', nu: 2, nv: 5, dupla: true, f: (u, v) => { const w = 0.050 * Math.sin(Math.PI * Math.min(1, v * 0.8 + 0.22)) ** 0.8, o = 0.062 + 0.11 * v * v - 0.012 * Math.abs(u * 2 - 1), t = (u - 0.5) * 2 * w; return [q[0] + X * o + tx * t, y0 + 0.05 + l * v - 0.05 * v * v, q[2] + Z * o + tz * t]; } }); } } } }

  // ------------------------------ the floor ------------------------------
  function chao(S, K, folga, w, cor) { const furos = pocos(S), W = S.W / 2 - folga, D = S.D / 2 - folga; for (const r of sobra(inteira(S), furos)) K.piso({ tile: 'alabastro', cor: cor || [1.15, 1.18, 1.28], r }); if (w && !furos.length) K.cercadura('borda-piso', { r: [-W, -D, W, D], w, y: 0.019 }); }
  // a mat of coloured reed on the floor, a finger thick
  function tapete(S, K, r, cor, tile) { const W = S.W / 2 - 0.08, D = S.D / 2 - 0.08, q = [Math.max(-W, r[0]), Math.max(-D, r[1]), Math.min(W, r[2]), Math.min(D, r[3])]; if (q[2] - q[0] < 0.4 || q[3] - q[1] < 0.4) return; K.bloco([q[0], 0.013, q[1], q[2], 0.027, q[3]], { tile: 'liso-fora', topo: tile || 'esteira-junco', faces: 'xXzZY', cor: cor || [1.25, 1.2, 1.1] }); }
  // the mats that hang on a white wall, two at the most and air between them: the rushes of the pack's 'esteira-junco', a rod above and one below
  // that keeps the foot straight, the mat a little off the wall and never quite flat
  function juncos(S, K, k, y0, y1, fora, max) {
    const F = S.lados[k], w = 1.2, h = Math.min(1.8, y1 - y0); if (F.aberto || h < 0.9 || !K.tem('tile', 'esteira-junco')) return; const cheio = [[-1e3, -F.len / 2 + 0.12], [F.len / 2 - 0.12, 1e3], ...(fora || []), ...F.vaos.filter(v => v.y1 + 0.4 > y0 && v.y0 - 0.25 < y1).map(v => [v.u0 - 0.36, v.u1 + 0.36])].sort((a, b) => a[0] - b[0]);
    const vagas = []; let de = cheio[0][1]; for (const [a, b] of cheio.slice(1)) { if (a - de > w + 0.1) vagas.push([de, a]); de = Math.max(de, b); } vagas.sort((a, b) => (b[1] - b[0]) - (a[1] - a[0])); const L = []; for (const [a, b] of vagas) { const n = b - a > 2 * w + 1.4 ? 2 : 1; for (let i = 0; i < n && L.length < (max || 2); i++) L.push(a + (b - a) * (i + 0.5) / n); }
    L.forEach((u, i) => { const fz = S.dado(660 + i + LADOS.indexOf(k) * 7) * 6, sai = (a, v) => 0.030 + 0.012 * (1 - v) * Math.sin(a * 5.2 + fz) + 0.006 * Math.sin(v * 7 + fz); K.superficie({ tile: 'esteira-junco', cor: [1.35, 1.3, 1.2], nu: 10, nv: 8, corte: 'olho', f: (a, v) => em(F, u + (a - 0.5) * w, y1 - h + v * h, sai(a, v)), uv: (a, v) => [a, 0.0 + v * h / 1.2] });
      for (const [y, r] of [[y1 - 0.02, 0.06], [y1 - h - 0.02, 0.045]]) K.linha('toro', { lados: [k], de: u - w / 2 - 0.05, ate: u + w / 2 + 0.05, y, perfil: TORO(r, r * 1.1) }); });
  }
  // what is soft: a cushion, or a mattress, w × d × h at p, its corners and its sides full; and a blanket thrown over a bed, that falls over its two sides
  // (the weave lies on it evenly, by the place and not by the net's own steps, which close up at the edges: along a couch of four metres the pattern was near twice as wide in the middle)
  function almofada(K, p, w, d, h, ry, q) { const c = Math.cos(ry || 0), s = Math.sin(ry || 0), e = t => (t < 0 ? -1 : 1) * (1 - (1 - Math.abs(t)) ** 1.7); q = q || {}; K.superficie({ tile: 'manta', cor: q.cor || [1.15, 1.08, 0.98], corte: 'trama', nu: 10, nv: 10, f: (a, b) => { const x = e(a * 2 - 1), z = e(1 - b * 2), g = Math.max(0, (1 - Math.abs(x) ** 5) * (1 - Math.abs(z) ** 5)) ** 0.42, u = x * w / 2, v = z * d / 2; return [p[0] + u * c + v * s, p[1] + h * g * (1 - (q.funda || 0) * (1 - x * x) * (1 - z * z)), p[2] - u * s + v * c]; }, uv: (a, b) => [(1 + e(a * 2 - 1)) / 2 * w / 1.2, (q.v0 === undefined ? 0.45 : q.v0) + (1 - e(1 - b * 2)) / 2 * Math.min(d / 1.2, q.dv || 9)] }); }
  function manta(K, it, y, z0, z1, w, cai) { const c = Math.cos(it.ry), s = Math.sin(it.ry), m = w / 2 + cai, id = (it.x * 3.1 + it.z * 1.7) % 6; K.superficie({ tile: 'manta', cor: [1.12, 1.05, 0.95], corte: 'trama', dupla: true, nu: 18, nv: 8, f: (a, b) => { const l = (a * 2 - 1) * m, al = Math.abs(l), lado = Math.sign(l), r = 0.045, passa = Math.max(0, al - (w / 2 - r)), t = Math.min(passa / r, Math.PI / 2), x = lado * (Math.min(al, w / 2 - r) + Math.sin(t) * r), cair = (1 - Math.cos(t)) * r + Math.max(0, passa - r * Math.PI / 2), v = z0 + (z1 - z0) * b, onda = 0.010 * Math.sin(v * 21 + id) * Math.min(1, cair / 0.08) + 0.0045 * Math.sin(l * 9 + v * 13 + id) - 0.016 * Math.cos(l / w * Math.PI) * (passa ? 0 : 1); const X = x + (passa ? lado * (0.012 + onda) : 0), Y = y + (passa ? -cair : onda + 0.016) , Z = v + 0.02 * Math.sin(a * 9 + id); return [it.x + X * c - Z * -s, it.y + Y, it.z - X * s + Z * c]; }, uv: (a, b) => [a * 2 * m / 1.2, (1 - b) * (z1 - z0) / 1.2 + 0.0] }); }
  // the pools: down the middle of the floor, in each stretch between what stands there that has the room for one whole, never pulled out of its shape
  function tanques(S, K, largo) {
    const M = G.Nobre3D.mural(S.povo, 'tanque-chao'); if (!M) return; const X = largo ? 'z' : 'x', Z = largo ? 'x' : 'z', LW = largo ? S.D : S.W, cs = S.itens.filter(q => q.kind === 'cadeira-leao'), z0 = Math.min(...cs.map(q => q[Z])) + 0.55, z1 = Math.max(...cs.map(q => q[Z])) - 0.1; if (!cs.length || z1 - z0 < 2) return;
    let livre = [[z0, z1]]; for (const it of S.itens) { const v = (Math.abs(Math.sin(it.ry)) > 0.7) !== !!largo, w = (v ? it.d : it.w) / 2, d = (v ? it.w : it.d) / 2; if (Math.abs(it[X]) - w > 0.9) continue; livre = livre.flatMap(([a, b]) => [[a, Math.min(b, it[Z] - d - 0.12)], [Math.max(a, it[Z] + d + 0.12), b]]).filter(q => q[1] - q[0] > 1); }
    const lado = Math.min(...[-1, 1].map(s => Math.min(LW / 2, ...cs.filter(q => q[X] * s > LW / 4).map(q => q[X] * s - q.d / 2)))); for (const [a, b] of livre) { const n = Math.max(1, Math.floor((b - a) / (M.m[1] * 0.86))), k = Math.min(1, lado * 2 / M.m[0] - 0.06, ((b - a) / n - 0.1) / M.m[1]); if (k < 0.7) continue; for (let i = 0; i < n; i++) { const m = a + (b - a) * (i + 0.5) / n; K.medalhao('tanque-chao', { x: largo ? m : 0, z: largo ? 0 : m, ry: largo ? Math.PI / 2 : 0, k, y: 0.021 }); } }
  }

  // ------------------------------ the pieces ------------------------------
  const PECAS = { 'cadeira-leao': 'cadeira-leao', cadeira: 'cadeira-leao', 'mesinha-banquete': 'mesinha-banquete', 'jarros-pe': 'jarros-pe', 'aparador-tacas': 'aparador-tacas', harpa: 'harpa', lampadario: 'lampadario', 'braseiro-estado': 'braseiro', 'mesa-gabinete': 'mesa-gabinete', 'mesa-mapa': 'mesa-mapa', 'mesa-escriba': 'mesa-escriba', 'estante-arquivo': 'estante-arquivo', 'estante-tesouro': 'estante-tesouro', cofre: 'cofre', oratorio: 'oratorio', 'cama-casal': 'cama-leoes', cama: 'cama', 'cadeira-alta': 'cadeira-alta', 'banco-corte': 'banco-corte' };
  const MOVEIS = { mesa: 0, 'mesa-banquete': 0, 'mesa-casa': 0, banco: 1, 'banco-cama': 1 };
  function pecas(S, K) { for (const it of S.itens) if (PECAS[it.kind]) K.item(it, PECAS[it.kind], { ajusta: it.kind === 'banco-corte', cor: it.kind === 'cadeira-alta' ? [1.5, 1.5, 1.5] : null }); else if (it.kind === 'arca') arca(S, K, it); else if (it.kind in MOVEIS) { movel(S, K, it, !!MOVEIS[it.kind]); const v = Math.abs(Math.sin(it.ry)) > 0.7, w = (v ? it.d : it.w) / 2, d = (v ? it.w : it.d) / 2, n = [Math.sin(it.ry), Math.cos(it.ry)];
      // (a table's top: a border let into it round the plain wood. A couch: a mattress of wool, and cushions along its back)
      if (!MOVEIS[it.kind]) { if (Math.min(w, d) > 0.26) K.cercadura('borda-piso', { r: [it.x - w + 0.03, it.z - d + 0.03, it.x + w - 0.03, it.z + d - 0.03], w: 0.095, y: it.y + it.h + 0.0025, corte: 'trama' }); }
      else if (it.kind === 'banco-cama') { const t = it.y + it.h, m = Math.max(2, Math.round(it.w / 0.95)); almofada(K, [it.x, t, it.z], it.w - 0.06, it.d - 0.05, 0.11, it.ry, { funda: 0.12 }); for (let i = 0; i < m; i++) { const u = (i + 0.5) / m * it.w - it.w / 2; almofada(K, [it.x + n[1] * u - n[0] * it.d * 0.26, t + 0.075, it.z - n[0] * u - n[1] * it.d * 0.26], 0.66, 0.36, 0.17, it.ry + (S.dado(670 + i) - 0.5) * 0.22, { v0: 0.02, dv: 0.30, cor: i % 2 ? [1.0, 0.8, 0.62] : [1.15, 1.08, 0.98] }); } } }
    else if (it.kind === 'berco') berco(K, it); else if (it.kind === 'esteira-comer') { K.toma(it); tapete(S, K, [it.x - 1.2, it.z - 0.9, it.x + 1.2, it.z + 0.9], [1.3, 1.22, 1.1]); K.bloco([it.x - it.w / 2, 0.028, it.z - it.d / 2, it.x + it.w / 2, 0.04, it.z + it.d / 2], { tile: 'liso-fora', topo: 'manta', faces: 'xXzZY', cor: [1.1, 1.02, 0.9] }); } if (K.tem('tile', 'manta')) for (const it of S.itens) { const c = COBRE[it.kind]; if (c) manta(K, it, c[0], c[1] * it.d, c[2] * it.d, it.w - c[3], c[4]); } }
  // (the blankets over the beds: how high the bed is there, from where to where along it, how much narrower than the piece, how far they fall)
  const COBRE = { 'cama-casal': [0.500, -0.02, 0.40, 0.10, 0.20], cama: [0.50, -0.02, 0.40, 0.08, 0.16] };
  // the cradle: an oval basket of rush on four feet, a fold of blanket in it
  function berco(K, it) {
    K.toma(it); const c = Math.cos(it.ry), s = Math.sin(it.ry), W = it.w / 2, D = it.d / 2, y0 = 0.16, y1 = it.h, P = (x, y, z) => [it.x + x * c + z * s, it.y + y, it.z - x * s + z * c], pau = { tile: 'liso-fora', cor: '#6f3d22' }, sup = (a, e) => [Math.sign(Math.sin(a)) * Math.abs(Math.sin(a)) ** 0.75 * W * e, Math.sign(Math.cos(a)) * Math.abs(Math.cos(a)) ** 0.75 * D * e];
    const borda = v => y1 + 0.07 * Math.max(0, -Math.cos(v)) ** 3; // (its head stands higher)
    for (const dentro of [0, 1]) K.superficie({ tile: 'esteira-junco', cor: dentro ? [0.8, 0.72, 0.6] : [1.2, 1.1, 0.95], corte: 'trama', nu: 28, nv: 4, vira: !!dentro, f: (a, b) => { const t = a * Math.PI * 2, [x, z] = sup(t, (dentro ? 0.93 : 0.97) - 0.13 * (1 - b)); return P(x, y0 + (borda(t) - y0) * b, z); }, uv: (a, b) => [a * 2.5, 0.30 + b * 0.32] });
    const fio = []; for (let i = 0; i < 28; i++) { const t = i / 28 * Math.PI * 2, [x, z] = sup(t, 0.95); fio.push(P(x, borda(t), z)); } const C = []; for (let i = 0; i <= 8; i++) C.push([0.017 * Math.cos(i * Math.PI / 4), 0.017 * Math.sin(i * Math.PI / 4)]); K.varre(C, fio, { trim: 'toro', fechado: true });
    for (const a of [-1, 1]) for (const b of [-1, 1]) { K.trave(P(a * W * 0.72, 0.05, b * D * 0.74), P(a * W * 0.60, y0 + 0.05, b * D * 0.64), [0.045, 0.045], pau); K.trave(P(a * W * 0.74, 0, b * D * 0.76), P(a * W * 0.72, 0.055, b * D * 0.74), [0.062, 0.070], { tile: 'liso-fora', cor: '#b98a4a' }); } for (const a of [-1, 1]) { K.trave(P(a * W * 0.64, y0 - 0.012, -D * 0.72), P(a * W * 0.64, y0 - 0.012, D * 0.72), [0.032, 0.032], pau); K.trave(P(-W * 0.72, y0 - 0.01, a * D * 0.62), P(W * 0.72, y0 - 0.01, a * D * 0.62), [0.030, 0.030], pau); }
    almofada(K, P(0, y1 - 0.20, 0), it.w * 0.86, it.d * 0.86, 0.12, it.ry, { funda: 0.18 }); almofada(K, P(0, y1 - 0.11, D * 0.26), it.w * 0.84, it.d * 0.42, 0.09, it.ry, { v0: 0.02, dv: 0.34, cor: [1.15, 1.0, 0.85] }); almofada(K, P(0, y1 - 0.12, -D * 0.60), it.w * 0.52, it.d * 0.18, 0.08, it.ry);
  }
  // (the treasury's one door is the one between it and the study: the strong leaf, asked for by both rooms that see it)
  function portaForte(S, K) { for (const k of LADOS) for (const v of K.vaos(k, 'porta')) { const d = S.p.doors.find(q => q.id === v.porta); if (d && (d.rooms || []).some(r => { const m = S.p.rooms.find(q => q.id === r); return m && m.fn === 'tesouro'; })) K.porta(v, 'folha-tesouro'); } }
  // the places of a side where a tall piece stands before the wall [[u0, u1]]
  const tapados = (S, k, alto) => { const F = S.lados[k]; return S.itens.filter(it => it.h > (alto || 1.2) && it.w > 0.7 && longeDe(F, it) < 0.7).map(it => { const u = uDe(F, it), w = (Math.abs(Math.cos(it.ry - giro(F))) > 0.7 ? it.w : it.d) / 2; return [u - w, u + w]; }); };

  // ------------------------------ the rooms ------------------------------
  // the feast under the arbour
  function banquete(S, K) {
    const yV = latada(S, K), yk = coroa(S, K, yV - 0.01, { ceu: TARDE }), y0 = PE + DADO, h = 1.5, y1 = y0 + h; pe(S, K); festa(S, K, y0, h); for (const k of LADOS) if (parede(S, k)) cal(S, K, k, y1 - 0.01, yk + 0.02, TARDE);
    K.linha('toro', { y: y1 - 0.02, perfil: TORO(0.06, 0.07) }); hastes(S, K, y1 + 0.03, yk + 0.42); vaos(S, K, yk); K.pedra({ tile: 'reboco', cor: CLARO });
    // (behind who gives the feast, the sun with its wings on the evening's blue — on the end with no window and no door in the way; in a room wider than it is deep they sit along its width)
    const largo = S.W > S.D * 1.3, c = S.itens.filter(q => q.kind === 'cadeira-leao' && (largo ? Math.abs(q.z) < S.D / 4 && Math.abs(q.x) > S.W / 4 : Math.abs(q.x) < S.W / 4)), k = c.length ? (largo ? (c[0].x < 0 ? 'esq' : 'dir') : c[0].z < 0 ? 'fundo' : 'frente') : 'fundo', F = S.lados[k]; if (parede(S, k) && K.tem('modelo', 'sol-alado')) { const v = F.vaos.filter(q => q.y1 + mol(q) > y1), w = Math.min(3.1, F.len - 0.5), e = w / 4.374; if (!v.some(q => q.u0 < w / 2 && q.u1 > -w / 2)) { const y = (y1 + yk) / 2 - 0.575 * e; K.parede(k, { de: y1, ate: yk + 0.01, tile: 'reboco', sai: 0.02, cor: NOITE }); K.modelo('sol-alado', { p: em(F, 0, y, 0.02), ry: giro(F), k: e, corte: 'olho', sombra: false }); } }
    pecas(S, K); chao(S, K, 0.1, 0.34); tanques(S, K, largo); K.fachos({ k: 1 });
  }
  banquete.grupo = 'corte';

  // white walls hung with mats, the painted shelf over them; the baboon over the ruler's chair
  function gabinete(S, K) {
    const yV = teto(S, K, 'espirais', { cor: CEU }), yk = coroa(S, K, yV), g = 0.45, yg = Math.min(yk - g - 0.12, 2.98); pe(S, K, { dado: false }); K.linha('degrau', { y: PE, sai: 0.03, sem: atras(S) }); for (const k of LADOS) if (parede(S, k)) cal(S, K, k, PE + 0.14, yk + 0.02); K.linha('gavetas', { y: yg, h: g, sai: 0.036 }); vaos(S, K, yg); K.pedra({ tile: 'reboco', cor: CLARO });
    const c = S.itens.find(q => q.kind === 'cadeira-alta'); let nk = null, nu = [0, 0]; if (c && K.tem('mural', 'babuino')) { nk = LADOS.filter(k => parede(S, k)).sort((a, b) => longeDe(S.lados[a], c) - longeDe(S.lados[b], c))[0]; const F = S.lados[nk], w = 1.16, run = livres(S, K, nk, 1.5, 2.8).find(r => r[1] - r[0] > w + 0.3 && uDe(F, c) > r[0] && uDe(F, c) < r[1]); if (run) { const u = Math.max(run[0] + w / 2 + 0.14, Math.min(run[1] - w / 2 - 0.14, uDe(F, c))), y = 1.62; nu = [u - w / 2 - 0.2, u + w / 2 + 0.2]; K.parede(nk, { u0: u - w / 2, u1: u + w / 2, de: y, ate: y + w, mural: 'babuino', sai: 0.03 }); K.moldura(nk, { tipo: 'janela', u0: u - w / 2, u1: u + w / 2, y0: y, y1: y + w }, { trim: 'batente', w: 0.11, perfil: [[0.028, 0, 0.02], [0.07, 0.004, 0.1], [0.085, 0.03, 0.4], [0.085, 0.08, 0.7], [0.05, 0.106, 0.95], [0.012, 0.11, 0.99]] }); } else nk = null; }
    for (const k of LADOS) if (parede(S, k)) juncos(S, K, k, 0.62, yg - 0.16, [...tapados(S, k), ...(k === nk ? [nu] : [])]);
    pecas(S, K); const mp = S.itens.find(q => q.kind === 'mesa-mapa'); if (mp && K.mapa) K.mapa(mp, { y: 0.862, margem: 0.1, modelo: 'mesa-mapa' }); portaForte(S, K); chao(S, K, 0.12, 0.34); K.fachos({ k: 1 });
  }
  gabinete.grupo = 'corte';
  // the flat ceilings: a picture between beams of painted wood across the room. → the beams' foot
  function teto(S, K, tile, q) { q = q || {}; const y = S.H - 0.03, hv = 0.17, lv = 0.2, furos = pocos(S, true), W = S.W / 2, D = S.D / 2, n = Math.max(1, Math.round(S.D / 1.8)), p = S.D / n; for (const r of sobra(inteira(S), furos)) K.teto({ tile, r, y, cor: q.cor }); for (let i = 1; i < n; i++) { const z = -D + p * i; for (const c of sobra([-W, z - lv / 2, W, z + lv / 2], furos)) if (c[3] - c[1] > lv * 0.9) K.bloco([c[0], y - hv, c[1], c[2], y + 0.02, c[3]], { trim: 'batente', base: { trim: 'batente' }, corte: 'olho', faces: 'zZy', teto: 1 }); } for (const h of furos) boca(S, K, h, y - hv); return y - hv; }
  // the vault of the night, its springing at y, along the room's long way — flat where a high window stands in its way. → the crown of its walls
  function noite(S, K, flecha, cor) { const z = S.D >= S.W, f = Math.min(flecha, (z ? S.W : S.D) / 3), y = S.H - 0.06 - f; if ((z ? ['esq', 'dir'] : ['fundo', 'frente']).some(k => K.vaos(k).some(v => v.y1 + 0.1 > y))) { K.teto({ tile: 'estrelas', y: S.H - 0.04, cor }); return S.H - 0.05; } K.abobada({ tile: 'estrelas', eixo: z ? 'z' : 'x', flecha: f, y, cor }); return y + 0.02; }

  // a white coffer under the night: what it keeps, painted round it over the shelves, no wall beginning where the last did; over the chests the two who watch
  function tesouro(S, K) {
    const yV = noite(S, K, 0.62, [1.95, 1.85, 1.7]), yk = coroa(S, K, yV, { gola: 0, kheker: 0.4 }), g = 0.48, yg = 2.34, sem = atras(S); pe(S, K, { dado: false }); K.linha('degrau', { y: PE, sai: 0.03, sem }); for (const k of LADOS) if (parede(S, k)) cal(S, K, k, PE + 0.14, yk + 0.02);
    const c = S.itens.filter(q => q.kind === 'cofre'); let nk = null, nu = [0, 0]; if (c.length && K.tem('mural', 'chacais')) { const m = { x: c.reduce((a, q) => a + q.x, 0) / c.length, z: c.reduce((a, q) => a + q.z, 0) / c.length }; for (const k of LADOS.filter(k => parede(S, k)).sort((a, b) => longeDe(S.lados[a], m) - longeDe(S.lados[b], m))) { const F = S.lados[k], r = livres(S, K, k, 1.0, 2.2).filter(r => !tapados(S, k).some(t => t[0] < r[1] && t[1] > r[0])).sort((a, b) => (b[1] - b[0]) - (a[1] - a[0]))[0]; if (!r || r[1] - r[0] < 1.3) continue; const w = Math.min(2.1, r[1] - r[0] - 0.24), h = w / 2, u = Math.max(r[0] + w / 2 + 0.12, Math.min(r[1] - w / 2 - 0.12, uDe(F, m))), y = 2.16 - h; nk = k; nu = [u - w / 2 - 0.14, u + w / 2 + 0.14]; K.parede(k, { u0: u - w / 2, u1: u + w / 2, de: y, ate: y + h, mural: 'chacais', escala: w / 2, sai: 0.03, cor: [1.35, 1.3, 1.25] }); K.moldura(k, { tipo: 'janela', u0: u - w / 2, u1: u + w / 2, y0: y, y1: y + h }, { trim: 'batente', w: 0.1, sai: 0.075 }); break; } }
    LADOS.forEach((k, i) => { if (!parede(S, k)) return; K.linha('gavetas', { lados: [k], y: yg, h: g, sai: 0.036, fase: i * 0.37 + S.dado(30) }); juncos(S, K, k, 0.62, yg - 0.18, [...tapados(S, k), ...(k === nk ? [nu] : [])], 1); }); for (const y of [yg - 0.12, yg + g]) K.linha('degrau', { y, h: 0.12, sai: 0.03 }); vaos(S, K, yk); K.pedra({ tile: 'reboco', cor: CLARO }); lua(S, K, yV); pecas(S, K); portaForte(S, K); chao(S, K, 0.12, 0, [1.4, 1.36, 1.3]); K.fachos({ k: 1 });
  }
  tesouro.grupo = 'corte';
  // (the sun with its wings in the half-moon at the head of a vault)
  function lua(S, K, yV) { const k = S.D >= S.W ? 'fundo' : 'esq', F = S.lados[k]; if (!parede(S, k) || !K.tem('modelo', 'sol-alado')) return; const h = S.H - yV, e = Math.min(F.len * 0.5 / 4.374, h * 0.8 / 0.86); K.modelo('sol-alado', { p: em(F, 0, yV + h * 0.44 - 0.575 * e, 0.016), ry: giro(F), k: e, corte: 'olho', sombra: false }); }

  // where the marsh begins on a wall: the way that fewest of its great figures — the cat, the two herons — are cut by an opening or by a corner
  // (their places along the picture, in parts of it, and how much each weighs)
  const VULTOS = [[0.28, 0.45, 2], [0.5, 0.63, 2], [0.86, 1.01, 3], [0.1, 0.27, 1], [0.66, 0.85, 1]];
  function rumo(S, K, k, e, postos) { // (postos: where its figures stand already: the same cat twice round one corner is dear)
    const F = S.lados[k], M = G.Nobre3D.mural(S.povo, 'pantano'); if (!M) return 0; const L = M.m[0] * e - 0.04 * e, h = F.len / 2, V = K.vaos(k).map(v => [v.u0 - 0.14, v.u1 + 0.14]).concat([[-1e3, -h], [h, 1e3]]); let melhor = 0, conta = 1e9;
    for (let i = 0; i < 32; i++) { const ini = -h + L * i / 32; let c = 0; for (let p = ini - L; p < h; p += L) for (const [a, b, peso] of VULTOS) { const x0 = p + a * L, x1 = p + b * L; if (x1 < -h || x0 > h) continue; let t = 0; for (const v of V) t += Math.max(0, Math.min(x1, v[1]) - Math.max(x0, v[0])); c += t > 0.02 ? peso * (0.3 + t) : -0.4 * peso; if (postos && t < (x1 - x0) * 0.7) { const q = em(F, (x0 + x1) / 2, 0, 0); for (const o of postos) if (o[0] === a) { const d = Math.hypot(o[1] - q[0], o[2] - q[2]); c += d < 2.6 ? 5 * peso : d < 4 ? peso : 0; } } } if (c < conta - 1e-6) { conta = c; melhor = ini; } }
    if (postos) for (let p = melhor - L; p < h; p += L) for (const [a, b] of VULTOS) { const u = p + (a + b) / 2 * L, q = em(F, u, 0, 0); if (Math.abs(u) < h) postos.push([a, q[0], q[2]]); }
    return melhor;
  }

  // the ruler's chamber: the stars low over the bed, the ducks rising from the reeds on the sides the day comes in by, the others white, with their mats
  function aposento(S, K) {
    const cc = S.itens.some(q => q.kind === 'cama-casal'), yV = noite(S, K, 0.78, CEU), yk = coroa(S, K, yV, { gola: 0, kheker: 0.38 }), y0 = PE + DADO, e = Math.min(1, Math.max(0.6, (yk + 0.02 - y0) / 3.3)); pe(S, K); const luz = LADOS.filter(k => parede(S, k) && K.vaos(k, 'janela').length); if (!luz.length) luz.push('fundo');
    const postos = []; LADOS.forEach(k => { if (!parede(S, k)) return; if (luz.includes(k)) { corrido(S, K, k, 'pantano', y0, yk + 0.02, rumo(S, K, k, e, postos), { cor: DIA, escala: e }); porTras(S, K, k, y0); } else { cal(S, K, k, y0, yk + 0.02); juncos(S, K, k, y0 + 0.2, yk - 0.2, tapados(S, k)); } }); vaos(S, K, yk); K.pedra({ tile: 'reboco', cor: CLARO }); if (cc) lua(S, K, yV);
    pecas(S, K); chao(S, K, 0.12, 0.34); const b = S.itens.find(q => q.kind === 'cama-casal'); if (b) { const v = Math.abs(Math.sin(b.ry)) > 0.7, n = [Math.sin(b.ry), Math.cos(b.ry)], w = (v ? b.d : b.w) / 2 + 0.42, d = (v ? b.w : b.d) / 2 + 0.42; tapete(S, K, [b.x - w + n[0] * 0.3, b.z - d + n[1] * 0.3, b.x + w + n[0] * 0.3, b.z + d + n[1] * 0.3]); } K.fachos({ k: 1 });
  }
  aposento.grupo = 'corte';

  // where the family sits and eats, and where a guest sleeps: white, a garland of lotus over the openings; the side with the most whole wall has
  // the room's own picture — one framed (quadro), or one that runs along it (paisagem) —, the others a mat or two
  function clara(S, K, q) {
    const yV = teto(S, K, q.teto, { cor: q.ceu || CEU }), yk = coroa(S, K, yV), y0 = PE + DADO, yb = Math.min(yk - 0.52, 2.98), nk = cheia(S, K); pe(S, K); K.linha('borda-piso', { y: yb, h: 0.4, sai: 0.034 });
    for (const k of LADOS) if (parede(S, k)) { cal(S, K, k, y0, yk + 0.02); const M = k === nk && G.Nobre3D.mural(S.povo, q.quadro || q.paisagem); if (M && q.paisagem) { const l = S.lados[k].len, r = l / M.m[0]; let e = (yb - y0) / (M.m[1] - 0.05); if (r > e && r < e * 1.08) e = r; /* (it begins at the gap between two trees, and a wall just longer than it takes it once) */ corrido(S, K, k, q.paisagem, y0, yb, -l / 2 - M.m[0] * e * 0.972, { cor: DIA, escala: e }); continue; }
      let nu = []; if (M) { const r = livres(S, K, k, 1.2, 2.9).filter(r => !tapados(S, k).some(t => t[0] < r[1] && t[1] > r[0])).sort((a, b) => (b[1] - b[0]) - (a[1] - a[0]))[0]; if (r && r[1] - r[0] > 1.3) { const w = Math.min(M.m[0] * 1.1, r[1] - r[0] - 0.36, (yb - y0 - 0.34) * M.m[0] / M.m[1]), h = w * M.m[1] / M.m[0], u = (r[0] + r[1]) / 2, y = (y0 + yb - h) / 2; K.parede(k, { u0: u - w / 2, u1: u + w / 2, de: y, ate: y + h, mural: q.quadro, escala: w / M.m[0], sai: 0.03, cor: [1.7, 1.65, 1.6] }); K.moldura(k, { tipo: 'janela', u0: u - w / 2, u1: u + w / 2, y0: y, y1: y + h }, { trim: 'batente', w: 0.1, sai: 0.075 }); nu = [[u - w / 2 - 0.3, u + w / 2 + 0.3]]; } }
      juncos(S, K, k, y0 + 0.14, yb - 0.16, [...tapados(S, k), ...nu], M ? 1 : 2); }
    vaos(S, K, yb); K.pedra({ tile: 'reboco', cor: CLARO }); pecas(S, K); chao(S, K, 0.12, 0.34, q.chao); K.fachos({ k: 1 });
  }
  // (the side with the most whole wall between the dado and the garland)
  const cheia = (S, K) => { const m = k => Math.max(0, ...livres(S, K, k, 1.1, 2.9).map(q => q[1] - q[0])); return LADOS.filter(k => parede(S, k)).sort((a, b) => m(b) - m(a))[0]; };
  function familia(S, K) { clara(S, K, { teto: 'esteira-junco', ceu: [1.75, 1.68, 1.5], quadro: 'jogo', chao: [1.45, 1.22, 0.98] }); } familia.grupo = 'corte';
  function hospedes(S, K) { clara(S, K, { teto: 'estrelas', paisagem: 'pomar' }); } hospedes.grupo = 'corte';

  Sa.estilo('egipcio', { banquete, gabinete, tesouro, aposento, familia, hospedes });
})(window.G);
