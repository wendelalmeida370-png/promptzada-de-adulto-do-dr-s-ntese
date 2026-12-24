'use strict';
// ============================================================
//  The noble rooms, the Egyptian's palace as it is lived in: the
//  feast, the study, the treasury, the ruler's chamber, the
//  family's room and the guests' — G.Sala3D (js/sala3d.js) runs
//  them, with the second group of the people's pack
//  (js/nobre-egipcio-corte*.js: arte/nobre/povos/egipcio_festa.py,
//  egipcio_corte_plano.py, egipcio_estado.py) and the bench of its
//  halls (js/sala-egipcio.js). «The night of stars over the
//  papyrus», indoors: rooms 4.6 m high, one hero in each —
//   · the banquet: an arbour. The vine sags between its poles over
//     the whole room, the feast is painted along the walls, the
//     pool lies between the two rows of chairs, the sun spreads
//     its wings behind who gives the feast;
//   · the study: white walls, hung with mats; the baboon of the
//     scribes sits in his niche over the ruler's chair;
//   · the treasury: a white coffer under a vault of night, what it
//     keeps painted round it in two registers;
//   · the chamber: the vault of stars low over the bed, the ducks
//     rising from the reeds where the day comes in.
//  The place of every piece is the plan's (S.itens). Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa || !Sa.oficina || !Sa.oficina.egipcio) return;
  const { GOLA, TORO, NOITE, CLARO, DIA, corrido, esteiras, arca, movel } = Sa.oficina.egipcio;
  const LADOS = ['fundo', 'dir', 'frente', 'esq'], PE = 0.25, DADO = 0.8, MJ = 0.13, MP = 0.2, TERRA = '#7d3424', JUNCO = [0.62, 0.80, 0.42], CEU = [1.55, 1.5, 1.42]; // (CEU: a ceiling is lit only by what the floor gives back — its painter's colours lifted, or the night has no stars)
  const parede = (S, k) => !S.lados[k].aberto, giro = F => Math.atan2(F.n[0], F.n[1]), em = (F, u, y, d) => [F.o[0] + F.u[0] * u + F.n[0] * d, y, F.o[1] + F.u[1] * u + F.n[1] * d], uDe = (F, it) => (it.x - F.o[0]) * F.u[0] + (it.z - F.o[1]) * F.u[1], longeDe = (F, it) => (it.x - F.o[0]) * F.n[0] + (it.z - F.o[1]) * F.n[1];
  const mol = v => (v.tipo === 'janela' ? MJ : MP);
  // (the free runs of a side between two heights, the frames of its openings out)
  function livres(S, K, k, y0, y1) { const L = S.lados[k].len / 2; let out = [[-L, L]]; for (const v of K.vaos(k)) { const m = mol(v); if (v.y1 + m < y0 || (v.y0 > 0.1 ? v.y0 - m : 0) > y1) continue; out = out.flatMap(([a, b]) => [[a, Math.min(b, v.u0 - m)], [Math.max(a, v.u1 + m), b]]).filter(q => q[1] - q[0] > 0.02); } return out; }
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
  // the vine laid over its poles: each bay hangs by its weight between two of them; the picture has a pole every metre and a half, and a true
  // one lies under each. Its bunches (the pack's 'cacho') hang free under the leaves. → the lowest place of it
  function latada(S, K) {
    const W = S.W / 2, D = S.D / 2, n = Math.max(1, Math.round(S.D / 1.5)), p = S.D / n, y = S.H - 0.09, f = 0.14, furos = pocos(S, true), r = 0.052, alto = z => { const v = (z + D) / p; return y - f * Math.sin(Math.PI * (v - Math.floor(v + 1e-9))); };
    for (let i = 0; i < n; i++) for (const c of sobra([-W, -D + p * i, W, -D + p * (i + 1)], furos)) { const w = c[2] - c[0], d = c[3] - c[1], z0 = -D + p * i; K.superficie({ tile: 'parreira', cor: CEU, nu: Math.max(2, Math.round(w / 0.5)), nv: 10, f: (u, v) => { const z = c[1] + v * d, t = Math.max(0, Math.min(1, (z - z0) / p)); return [c[0] + u * w, y - f * Math.sin(Math.PI * t), z]; }, uv: (u, v) => [(c[0] + u * w) / 3, 0.25 + 0.5 * (i + (c[1] + v * d - z0) / p)], sh: (u, v) => { const z = c[1] + v * d, x = c[0] + u * w; return 1 - 0.3 * Math.exp(-(W - Math.abs(x)) / 0.3) - 0.22 * Math.exp(-Math.min(z - z0, z0 + p - z) / 0.12); } }); }
    const C = []; for (let i = 0; i <= 14; i++) { const a = Math.PI * 2 * i / 14; C.push([r * Math.cos(a), r * Math.sin(a)]); }
    for (let i = 0; i <= n; i++) { const z = Math.max(-D + 0.05, Math.min(D - 0.05, -D + p * i)); for (const c of sobra([-W, z - 0.03, W, z + 0.03], furos)) if (c[3] - c[1] > 0.05) K.varre(C, [[c[0], y - 0.035, z], [c[2], y - 0.035, z]], { trim: 'toro', corte: 'olho' }); }
    for (const h of furos) boca(S, K, h, y - f - 0.03);
    if (K.tem('modelo', 'cacho')) { const m = Math.min(30, Math.round(S.D * 2.8)); for (let i = 0; i < m; i++) { const x = (((i * 0.618 + S.dado(61)) % 1) * 2 - 1) * (W - 0.32), z = -D + 0.25 + (i + 0.5 + (S.dado(700 + i) - 0.5) * 0.8) * (S.D - 0.5) / m; if (furos.some(h => x > h[0] - 0.25 && x < h[2] + 0.25 && z > h[1] - 0.25 && z < h[3] + 0.25)) continue; K.modelo(S.dado(900 + i) < 0.5 && K.tem('modelo', 'cacho-2') ? 'cacho-2' : 'cacho', { p: [x, alto(z) + 0.02, z], ry: S.dado(800 + i) * 6.28, k: 0.85 + 0.35 * S.dado(850 + i), sombra: false }); } }
    return y - f;
  }

  // ------------------------------ the bands of figures ------------------------------
  // (the feast is 12.8 m that do not come round, and is only cut where nobody sits: each free run of a wall takes the stretch that fits it best, what is over a post of red earth at both its ends)
  const VAGOS = [0, 2.4, 5.45, 6.4, 7.15, 8.05, 9.7];
  function festa(S, K, y, h) {
    const vs = VAGOS.flatMap(v => [v, v + 12.8, v + 25.6]); let at = 0; if (!K.tem('trim', 'festa')) return;
    for (const k of ['esq', 'fundo', 'dir', 'frente']) if (parede(S, k)) for (const [a, b] of livres(S, K, k, y + 0.01, y + h - 0.01)) {
      const L = b - a; let m = null; for (const v0 of VAGOS) for (const v1 of vs) { const d = v1 - v0; if (d < 0.5 || d > L + 0.06) continue; const c = Math.abs(L - d) + (Math.abs((v0 - at + 6.4 + 12.8) % 12.8 - 6.4)) * 0.03; if (!m || c < m.c) m = { c, v0, v1, d }; }
      if (!m) { ponta(K, k, a, b, y, h); continue; }
      const g = Math.max(0, (L - m.d) / 2), u0 = a + (g > 0.03 ? g : 0), u1 = b - (g > 0.03 ? g : 0); at = m.v1 % 12.8; K.linha('festa', { lados: [k], de: u0, ate: u1, y, h, sai: 0.03, mais: ['festa-2'], cor: [1.34, 1.23, 1.02], fase: (m.v0 + m.v1) / 2 / 6.4 });
      if (g > 0.03) for (const [x0, x1] of [[a, u0], [u1, b]]) ponta(K, k, x0, x1, y, h); }
  }
  // (what is over at its ends: red earth where it is a hand wide, else a mat of reeds between two posts of it)
  function ponta(K, k, a, b, y, h) { const w = b - a < 0.16 ? (b - a) / 2 : 0.045, P = (u0, u1) => K.parede(k, { u0, u1, de: y, ate: y + h, tile: 'liso-fora', sai: 0.036, cor: TERRA }); if (b - a < 0.16) { P(a, b); return; } P(a, a + w); P(b - w, b); K.parede(k, { u0: a + w, u1: b - w, de: y, ate: y + h, tile: 'esteira', sai: 0.028, cor: '#c9c2b4' }); }

  // ------------------------------ the walls ------------------------------
  // the foot of black stone and over it the painted doors, to 1.05 m
  function pe(S, K, q) { const T = G.Nobre3D.trim(S.povo, 'rodape'), n = T ? 2 * (S.W + S.D) / T.len : 1; if (Math.abs(n / Math.max(1, Math.round(n)) - 1) < 0.1) K.linha('rodape', { y: 0, sai: 0.06 }); else for (const k of LADOS) K.linha('rodape', { lados: [k], y: 0, sai: 0.06 }); /* (round a small room the ring would pull it out of its measure) */ if (!q || q.dado !== false) K.linha('nichos', { y: PE, h: DADO, sai: 0.045, cor: (q && q.cor) || [1.06, 1, 0.96] }); }
  // the crown: khekers, the roll and the cavetto, their top at y; behind them the night, to the ceiling. → the khekers' foot
  function coroa(S, K, y, q) { q = q || {}; const g = q.gola === undefined ? 0.24 : q.gola, t = 0.085, hk = q.kheker === undefined ? 0.42 : q.kheker, yk = y - g - t - hk; if (g) K.linha('gola', { y: y - g, perfil: GOLA(g, 0.17) }); K.linha('toro', { y: y - g - t, perfil: TORO(t, 0.075) }); if (hk) K.linha('kheker', { y: yk, h: hk, sai: 0.035 });
    for (const k of LADOS) if (parede(S, k)) K.parede(k, { de: yk, ate: S.H - 0.004, tile: 'reboco', sai: 0.014, cor: NOITE }); return yk; }
  const cal = (S, K, k, y0, y1) => K.parede(k, { de: y0, ate: y1, tile: 'reboco', sai: 0.012, cor: CLARO });
  // the stems of papyrus that carry the arbour's poles, half out of the wall, from y0 up to y1
  function hastes(S, K, y0, y1) { const n = Math.max(1, Math.round(S.D / 1.5)), p = S.D / n, h = y1 - y0; if (h < 0.7) return; for (const k of ['esq', 'dir']) if (parede(S, k)) { const F = S.lados[k]; for (let i = 1; i < n; i++) { const z = -S.D / 2 + p * i, u = (z - F.o[1]) * F.u[1]; if (F.vaos.some(v => v.u1 + mol(v) + 0.1 > u && v.u0 - mol(v) - 0.1 < u && v.y1 + mol(v) + (v.tipo === 'janela' ? 0 : 0.34) > y0)) continue; const q = em(F, u, y0, 0.03);
      K.torno([[0, 0], [0.062, 0], [0.066, 0.03], [0.05, 0.055], [0.034, 0.07], [0.043, 0.13], [0.040, 0.24], [0.033, h * 0.6], [0.028, h - 0.25]], { p: q, n: 18, tile: 'liso-fora', cor: '#24503c' });
      for (const [y, c] of [[0.27, '#8e2f1f'], [0.30, '#c08a34'], [0.33, '#27497d'], [h - 0.33, '#8e2f1f'], [h - 0.30, '#c08a34'], [h - 0.27, '#27497d']]) K.torno([[0.030, 0], [0.043, 0.004], [0.043, 0.024], [0.030, 0.028]], { p: [q[0], y0 + y, q[2]], n: 16, tile: 'liso-fora', cor: c });
      K.torno([[0.028, 0], [0.034, 0.05], [0.056, 0.12], [0.092, 0.165], [0.096, 0.18], [0, 0.18]], { p: [q[0], y1 - 0.185, q[2]], n: 20, tile: 'liso-fora', cor: '#2f6a45' }); } } }

  // ------------------------------ the floor ------------------------------
  function chao(S, K, folga, w, cor) { const furos = pocos(S), W = S.W / 2 - folga, D = S.D / 2 - folga; for (const r of sobra(inteira(S), furos)) K.piso({ tile: 'alabastro', cor: cor || [1.15, 1.18, 1.28], r }); if (w && !furos.length) K.cercadura('borda-piso', { r: [-W, -D, W, D], w, y: 0.019 }); }
  // a mat of coloured reed on the floor, a finger thick
  function tapete(S, K, r, cor) { const W = S.W / 2 - 0.08, D = S.D / 2 - 0.08, q = [Math.max(-W, r[0]), Math.max(-D, r[1]), Math.min(W, r[2]), Math.min(D, r[3])]; if (q[2] - q[0] < 0.4 || q[3] - q[1] < 0.4) return; K.bloco([q[0], 0.013, q[1], q[2], 0.027, q[3]], { tile: 'liso-fora', topo: 'esteira', faces: 'xXzZY', cor: cor || '#d8d2c8' }); }
  // the pools: down the middle of the floor, in each stretch between what stands there that has the room for one whole, never pulled out of its shape
  function tanques(S, K) {
    const M = G.Nobre3D.mural(S.povo, 'tanque-chao'); if (!M) return; const cs = S.itens.filter(q => q.kind === 'cadeira-leao'), z0 = Math.min(...cs.map(q => q.z)) + 0.55, z1 = Math.max(...cs.map(q => q.z)) - 0.1; if (!cs.length || z1 - z0 < 2) return;
    let livre = [[z0, z1]]; for (const it of S.itens) { const v = Math.abs(Math.sin(it.ry)) > 0.7, w = (v ? it.d : it.w) / 2, d = (v ? it.w : it.d) / 2; if (Math.abs(it.x) - w > 0.9) continue; livre = livre.flatMap(([a, b]) => [[a, Math.min(b, it.z - d - 0.12)], [Math.max(a, it.z + d + 0.12), b]]).filter(q => q[1] - q[0] > 1); }
    const lado = Math.min(...[-1, 1].map(s => Math.min(S.W / 2, ...cs.filter(q => q.x * s > S.W / 4).map(q => q.x * s - q.d / 2)))); for (const [a, b] of livre) { const n = Math.max(1, Math.floor((b - a) / (M.m[1] * 0.86))), k = Math.min(1, lado * 2 / M.m[0] - 0.06, ((b - a) / n - 0.1) / M.m[1]); if (k < 0.7) continue; for (let i = 0; i < n; i++) K.medalhao('tanque-chao', { x: 0, z: a + (b - a) * (i + 0.5) / n, k, y: 0.021 }); }
  }

  // ------------------------------ the pieces ------------------------------
  const PECAS = { 'cadeira-leao': 'cadeira-leao', cadeira: 'cadeira-leao', 'mesinha-banquete': 'mesinha-banquete', 'jarros-pe': 'jarros-pe', 'aparador-tacas': 'aparador-tacas', harpa: 'harpa', lampadario: 'lampadario', 'braseiro-estado': 'braseiro', 'mesa-gabinete': 'mesa-gabinete', 'mesa-mapa': 'mesa-mapa', 'mesa-escriba': 'mesa-escriba', 'estante-arquivo': 'estante-arquivo', 'estante-tesouro': 'estante-tesouro', cofre: 'cofre', oratorio: 'oratorio', 'cama-casal': 'cama-leoes', cama: 'cama', 'cadeira-alta': 'cadeira-alta', 'banco-corte': 'banco-corte' };
  const MOVEIS = { mesa: 0, 'mesa-banquete': 0, banco: 1, 'banco-cama': 1 };
  function pecas(S, K) { for (const it of S.itens) if (PECAS[it.kind]) K.item(it, PECAS[it.kind], { ajusta: it.kind === 'banco-corte', cor: it.kind === 'cadeira-alta' ? [1.5, 1.5, 1.5] : null }); else if (it.kind === 'arca') arca(S, K, it); else if (it.kind in MOVEIS) movel(S, K, it, !!MOVEIS[it.kind]); else if (it.kind === 'esteira-comer') { K.toma(it); tapete(S, K, [it.x - it.w / 2, it.z - it.d / 2, it.x + it.w / 2, it.z + it.d / 2]); } }
  // (the treasury's one door is the one between it and the study: the strong leaf, asked for by both rooms that see it)
  function portaForte(S, K) { for (const k of LADOS) for (const v of K.vaos(k, 'porta')) { const d = S.p.doors.find(q => q.id === v.porta); if (d && (d.rooms || []).some(r => { const m = S.p.rooms.find(q => q.id === r); return m && m.fn === 'tesouro'; })) K.porta(v, 'folha-tesouro'); } }
  // the places of a side where a tall piece stands before the wall [[u0, u1]]
  const tapados = (S, k, alto) => { const F = S.lados[k]; return S.itens.filter(it => it.h > (alto || 1.2) && it.w > 0.7 && longeDe(F, it) < 0.7).map(it => { const u = uDe(F, it), w = (Math.abs(Math.cos(it.ry - giro(F))) > 0.7 ? it.w : it.d) / 2; return [u - w, u + w]; }); };

  // ------------------------------ the rooms ------------------------------
  // the feast under the arbour
  function banquete(S, K) {
    const yV = latada(S, K), yk = coroa(S, K, yV - 0.01), y0 = PE + DADO, h = 1.5, y1 = y0 + h; pe(S, K); festa(S, K, y0, h); for (const k of LADOS) if (parede(S, k)) cal(S, K, k, y1 - 0.01, yk + 0.02);
    K.linha('toro', { y: y1 - 0.02, perfil: TORO(0.06, 0.07) }); hastes(S, K, y1 + 0.03, yk + 0.42); vaos(S, K, yk); K.pedra({ tile: 'reboco', cor: CLARO });
    // (behind who gives the feast, the sun with its wings on the evening's blue — on the end with no window and no door in the way)
    const c = S.itens.filter(q => q.kind === 'cadeira-leao' && Math.abs(q.x) < S.W / 4), k = c.length ? (c[0].z < 0 ? 'fundo' : 'frente') : 'fundo', F = S.lados[k]; if (parede(S, k) && K.tem('modelo', 'sol-alado')) { const v = F.vaos.filter(q => q.y1 + mol(q) > y1), w = Math.min(3.1, F.len - 0.5), e = w / 4.374; if (!v.some(q => q.u0 < w / 2 && q.u1 > -w / 2)) { const y = (y1 + yk) / 2 - 0.575 * e; K.parede(k, { de: y1, ate: yk + 0.01, tile: 'reboco', sai: 0.02, cor: NOITE }); K.modelo('sol-alado', { p: em(F, 0, y, 0.02), ry: giro(F), k: e, corte: 'olho', sombra: false }); } }
    pecas(S, K); chao(S, K, 0.1, 0.34); tanques(S, K); K.fachos({ k: 1 });
  }
  banquete.grupo = 'corte';

  // white walls hung with mats, the painted shelf over them; the baboon over the ruler's chair
  function gabinete(S, K) {
    const yV = teto(S, K, 'espirais', { cor: CEU }), yk = coroa(S, K, yV), g = 0.45, yg = Math.min(yk - g - 0.12, 2.98); pe(S, K, { dado: false }); K.linha('degrau', { y: PE, sai: 0.03 }); for (const k of LADOS) if (parede(S, k)) cal(S, K, k, PE + 0.14, yk + 0.02); K.linha('gavetas', { y: yg, h: g, sai: 0.036 }); vaos(S, K, yg); K.pedra({ tile: 'reboco', cor: CLARO });
    const c = S.itens.find(q => q.kind === 'cadeira-alta'); let nk = null, nu = [0, 0]; if (c && K.tem('mural', 'babuino')) { nk = LADOS.filter(k => parede(S, k)).sort((a, b) => longeDe(S.lados[a], c) - longeDe(S.lados[b], c))[0]; const F = S.lados[nk], w = 1.16, run = livres(S, K, nk, 1.5, 2.8).find(r => r[1] - r[0] > w + 0.3 && uDe(F, c) > r[0] && uDe(F, c) < r[1]); if (run) { const u = Math.max(run[0] + w / 2 + 0.14, Math.min(run[1] - w / 2 - 0.14, uDe(F, c))), y = 1.62; nu = [u - w / 2 - 0.2, u + w / 2 + 0.2]; K.parede(nk, { u0: u - w / 2, u1: u + w / 2, de: y, ate: y + w, mural: 'babuino', sai: 0.03 }); K.moldura(nk, { tipo: 'janela', u0: u - w / 2, u1: u + w / 2, y0: y, y1: y + w }, { trim: 'batente', w: 0.11, perfil: [[0.028, 0, 0.02], [0.07, 0.004, 0.1], [0.085, 0.03, 0.4], [0.085, 0.08, 0.7], [0.05, 0.106, 0.95], [0.012, 0.11, 0.99]] }); } else nk = null; }
    for (const k of LADOS) if (parede(S, k)) esteiras(S, K, k, 0.5, yg - 0.14, [...tapados(S, k), ...(k === nk ? [nu] : [])], JUNCO, 0.62);
    pecas(S, K); const mp = S.itens.find(q => q.kind === 'mesa-mapa'); if (mp && K.mapa) K.mapa(mp, { y: 0.862, margem: 0.1, modelo: 'mesa-mapa' }); portaForte(S, K); chao(S, K, 0.12, 0.34); K.fachos({ k: 1 });
  }
  gabinete.grupo = 'corte';
  // the flat ceilings: a picture between beams of painted wood across the room. → the beams' foot
  function teto(S, K, tile, q) { q = q || {}; const y = S.H - 0.03, hv = 0.17, lv = 0.2, furos = pocos(S, true), W = S.W / 2, D = S.D / 2, n = Math.max(1, Math.round(S.D / 1.8)), p = S.D / n; for (const r of sobra(inteira(S), furos)) K.teto({ tile, r, y, cor: q.cor }); for (let i = 1; i < n; i++) { const z = -D + p * i; for (const c of sobra([-W, z - lv / 2, W, z + lv / 2], furos)) if (c[3] - c[1] > lv * 0.9) K.bloco([c[0], y - hv, c[1], c[2], y + 0.02, c[3]], { trim: 'batente', base: { trim: 'batente' }, corte: 'olho', faces: 'zZy', teto: 1 }); } for (const h of furos) boca(S, K, h, y - hv); return y - hv; }
  // the vault of the night, its springing at y, along the room's long way — flat where a high window stands in its way. → the crown of its walls
  function noite(S, K, flecha, cor) { const z = S.D >= S.W, f = Math.min(flecha, (z ? S.W : S.D) / 3), y = S.H - 0.06 - f; if ((z ? ['esq', 'dir'] : ['fundo', 'frente']).some(k => K.vaos(k).some(v => v.y1 + 0.1 > y))) { K.teto({ tile: 'estrelas', y: S.H - 0.04, cor }); return S.H - 0.05; } K.abobada({ tile: 'estrelas', eixo: z ? 'z' : 'x', flecha: f, y, cor }); return y + 0.02; }

  // a white coffer under the night: what it keeps, painted round it in two registers
  function tesouro(S, K) {
    const yV = noite(S, K, 0.62, CEU), yk = coroa(S, K, yV, { gola: 0, kheker: 0.4 }), g = 0.48; pe(S, K, { dado: false }); K.linha('degrau', { y: PE, sai: 0.03 }); for (const k of LADOS) if (parede(S, k)) cal(S, K, k, PE + 0.14, yk + 0.02);
    for (const y of [1.2, 2.06]) K.linha('gavetas', { y, h: g, sai: 0.036 }); for (const y of [1.72, 2.58]) K.linha('degrau', { y, h: 0.12, sai: 0.03 }); vaos(S, K, yk); K.pedra({ tile: 'reboco', cor: CLARO }); lua(S, K, yV); pecas(S, K); portaForte(S, K); chao(S, K, 0.12, 0); K.fachos({ k: 1 });
  }
  tesouro.grupo = 'corte';
  // (the sun with its wings in the half-moon at the head of a vault)
  function lua(S, K, yV) { const k = S.D >= S.W ? 'fundo' : 'esq', F = S.lados[k]; if (!parede(S, k) || !K.tem('modelo', 'sol-alado')) return; const h = S.H - yV, e = Math.min(F.len * 0.5 / 4.374, h * 0.8 / 0.86); K.modelo('sol-alado', { p: em(F, 0, yV + h * 0.44 - 0.575 * e, 0.016), ry: giro(F), k: e, corte: 'olho', sombra: false }); }

  // where the marsh begins on a wall: the way that fewest of its great figures — the cat, the two herons — are cut by an opening or by a corner
  // (their places along the picture, in parts of it, and how much each weighs)
  const VULTOS = [[0.28, 0.45, 2], [0.5, 0.63, 2], [0.86, 1.01, 3], [0.1, 0.27, 1], [0.66, 0.85, 1]];
  function rumo(S, K, k, e) {
    const F = S.lados[k], M = G.Nobre3D.mural(S.povo, 'pantano'); if (!M) return 0; const L = M.m[0] * e - 0.04 * e, h = F.len / 2, V = K.vaos(k).map(v => [v.u0 - 0.14, v.u1 + 0.14]).concat([[-1e3, -h], [h, 1e3]]); let melhor = 0, conta = 1e9;
    for (let i = 0; i < 32; i++) { const ini = -h + L * i / 32; let c = 0; for (let p = ini - L; p < h; p += L) for (const [a, b, peso] of VULTOS) { const x0 = p + a * L, x1 = p + b * L; if (x1 < -h || x0 > h) continue; let t = 0; for (const v of V) t += Math.max(0, Math.min(x1, v[1]) - Math.max(x0, v[0])); c += t > 0.02 ? peso * (0.3 + t) : -0.4 * peso; } if (c < conta - 1e-6) { conta = c; melhor = ini; } }
    return melhor;
  }

  // the ruler's chamber: the stars low over the bed, the ducks rising from the reeds on the sides the day comes in by, the others white, with their mats
  function aposento(S, K) {
    const cc = S.itens.some(q => q.kind === 'cama-casal'), yV = noite(S, K, 0.78, CEU), yk = coroa(S, K, yV, { gola: 0, kheker: 0.38 }), y0 = PE + DADO, e = Math.min(1, Math.max(0.6, (yk + 0.02 - y0) / 3.3)); pe(S, K); const luz = LADOS.filter(k => parede(S, k) && K.vaos(k, 'janela').length); if (!luz.length) luz.push('fundo');
    LADOS.forEach(k => { if (!parede(S, k)) return; if (luz.includes(k)) corrido(S, K, k, 'pantano', y0, yk + 0.02, rumo(S, K, k, e), { cor: DIA, escala: e }); else { cal(S, K, k, y0, yk + 0.02); esteiras(S, K, k, y0 + 0.1, yk - 0.16, tapados(S, k), JUNCO, 0.95); } }); vaos(S, K, yk); K.pedra({ tile: 'reboco', cor: CLARO }); if (cc) lua(S, K, yV);
    pecas(S, K); chao(S, K, 0.12, 0.34); const b = S.itens.find(q => q.kind === 'cama-casal'); if (b) { const v = Math.abs(Math.sin(b.ry)) > 0.7, n = [Math.sin(b.ry), Math.cos(b.ry)], w = (v ? b.d : b.w) / 2 + 0.42, d = (v ? b.w : b.d) / 2 + 0.42; tapete(S, K, [b.x - w + n[0] * 0.3, b.z - d + n[1] * 0.3, b.x + w + n[0] * 0.3, b.z + d + n[1] * 0.3]); } K.fachos({ k: 1 });
  }
  aposento.grupo = 'corte';

  // where the family sits and eats, and where a guest sleeps: white, a garland of lotus over the openings, the spirals overhead
  function clara(S, K, q) {
    const yV = teto(S, K, q.teto, { cor: CEU }), yk = coroa(S, K, yV), y0 = PE + DADO, yb = Math.min(yk - 0.52, 2.98); pe(S, K); for (const k of LADOS) if (parede(S, k)) { cal(S, K, k, y0, yk + 0.02); if (k === q.pantano) corrido(S, K, k, 'pantano', y0, yb, rumo(S, K, k, 0.6), { cor: DIA, escala: 0.6 }); else esteiras(S, K, k, y0 + 0.1, yb - 0.14, tapados(S, k), JUNCO, 0.95); } K.linha('borda-piso', { y: yb, h: 0.4, sai: 0.034 }); vaos(S, K, yb); K.pedra({ tile: 'reboco', cor: CLARO }); pecas(S, K); chao(S, K, 0.12, 0.34); K.fachos({ k: 1 });
  }
  // (the side with the most whole wall between the dado and the garland: there the marsh is painted)
  const cheia = (S, K) => { const m = k => Math.max(0, ...livres(S, K, k, 1.1, 2.9).map(q => q[1] - q[0])); return LADOS.filter(k => parede(S, k)).sort((a, b) => m(b) - m(a))[0]; };
  function familia(S, K) { clara(S, K, { teto: 'espirais', pantano: cheia(S, K) }); } familia.grupo = 'corte';
  function hospedes(S, K) { clara(S, K, { teto: 'estrelas', pantano: cheia(S, K) }); } hospedes.grupo = 'corte';

  Sa.estilo('egipcio', { banquete, gabinete, tesouro, aposento, familia, hospedes });
})(window.G);
