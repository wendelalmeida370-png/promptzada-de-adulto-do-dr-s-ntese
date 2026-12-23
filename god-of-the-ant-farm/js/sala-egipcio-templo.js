'use strict';
// ============================================================
//  The Egyptian temple seen from the street — the house of the god
//  (planos/vitrine.md §9; D-1290): the recipe `templo` (js/fachada3d.js,
//  D-1286). Where the palace is one broad painted front, the temple is
//  two narrow white towers standing free over a lower wall: on each, cut
//  straight into the courses, the king offers to a god on his throne —
//  incense to the ibis of the moon, the tall jar to the lioness of noon —;
//  between them the gate, the same offerings in small on its lintel, the
//  winged sun of gilt bronze in its cornice; four masts with red and
//  white ribbons, two needles of rose granite at the ends of the wall.
//  Inside, the court of the feast: the procession along its walls, the
//  painted columns, the beds of lotus laid in the floor, the two altars
//  that burn; behind it the hall, its crown of reeds, its stone grilles.
//  The pieces: js/nobre-egipcio-5.js (arte/nobre/povos/egipcio_templo.py)
//  and the palace's. F.longe: the same things taken, fewer triangles.
//  Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const AZUL = '#1f3a7a', VERM = '#a4452c', OCRE = '#d9a441', CEDRO = '#8a5230', BRONZE = '#7d5a34', OURO = '#c9983f', PEDRA = '#e2d8c0', TERRA = '#cdbb96', GRANITO = '#96584a', LIN = '#efe6d0', ESCURO = '#17131a';
  const ponto = (V, u, y, d) => [V.o[0] + V.u[0] * u + V.n[0] * d, V.y + y, V.o[1] + V.u[1] * u + V.n[1] * d], liso = (cor, o) => Object.assign({ tile: 'liso-fora', cor }, o);
  const gola = (s, h, n) => { const P = [[0, 0]]; for (let i = 0; i <= n; i++) { const a = i / n * Math.PI / 2; P.push([0.02 + (s - 0.02) * (1 - Math.cos(a)), h * 0.78 * Math.sin(a)]); } P.push([s, h * 0.78], [s + 0.01, h], [0, h]); return P; };
  const toro = (r, n) => { const P = []; for (let i = 0; i <= n; i++) { const a = -Math.PI / 2 + i / n * Math.PI; P.push([r * Math.cos(a) * 1.05, r + r * Math.sin(a)]); } return P; };
  const roda = (r, n) => Array.from({ length: n + 1 }, (_, i) => [Math.cos(i / n * Math.PI * 2) * r, Math.sin(i / n * Math.PI * 2) * r]);
  const CW = 5.0, CH = 6.2; // (a scene of the pack, in metres)

  // a wall of white courses with its scenes cut in it: q { pos(x, y, out), y0, y1, x0(y), x1(y), c: how much of a metre up the face is height, k: the
  // size of a course (and of the scenes), cenas [{ nome, x, y }], z, y: which way the face looks and climbs }. The tile runs on from each scene's
  // own ground: no edge between them
  function muro(F, K, q) {
    const c = q.c || 1, k = q.k, tile = K.tem('tile', 'bloco-templo') ? 'bloco-templo' : 'bloco-fora', S = q.cenas || [];
    const face = (a, b, y0, y1, fx, fy) => { if (y1 - y0 < 0.01) return; const f = (u, v) => { const y = y0 + (y1 - y0) * v, xa = a(y); return q.pos(xa + (b(y) - xa) * u, y, 0); }; K.superficie({ tile, cor: q.cor, corte: 'olho', nu: 1, nv: 1, f, uv: (u, v) => { const y = y0 + (y1 - y0) * v, xa = a(y); return [fx(xa + (b(y) - xa) * u) / (3 * k), (y - fy) / c / (1.5 * k)]; } }); };
    if (!S.length) { face(q.x0, q.x1, q.y0, q.y1, x => x, q.fy === undefined ? q.y0 : q.fy); return; }
    S.forEach((s, i) => { const l = CW * k / 2, ya = s.y, yb = s.y + CH * k * c, vira = s.nome.endsWith('-2'), fx = vira ? x => l - (x - s.x) : x => l + (x - s.x), m = j => (S[j].x + S[j + 1].x) / 2; const a = i ? () => m(i - 1) : q.x0, b = i + 1 < S.length ? () => m(i) : q.x1;
      const e = () => s.x - l, d = () => s.x + l; face(a, e, q.y0, q.y1, fx, ya); face(d, b, q.y0, q.y1, fx, ya); face(e, d, q.y0, ya, fx, ya); face(e, d, yb, q.y1, fx, ya);
      K.modelo(s.nome, { m: K.posto(q.pos(s.x, ya, 0), { z: q.z, y: q.y || [0, 1, 0], k: [k, k, k] }), corte: 'olho', lod: s.lod === undefined ? 1 : s.lod }); });
  }
  const cena = (qual, espelho) => 'cena-' + qual + (espelho ? '-2' : '');

  // a trim along a leaning face, its picture as long as it should be
  function faixa(K, nome, pos, a, b, ya, yb, d) { const T = G.Nobre3D.trim('egipcio', nome); if (!T) return; K.superficie({ trim: nome, nu: 1, nv: 1, f: (u, v) => { const y = ya + (yb - ya) * v, xa = a(y); return pos(xa + (b(y) - xa) * u, y, d); }, uv: (u, v) => [(a(ya) + (b(ya) - a(ya)) * u) / (T.len * (yb - ya) / T.h), T.v[0] + (T.v[1] - T.v[0]) * (0.004 + 0.992 * v)] }); }

  // a flag mast of cedar: its foot in bronze, its rings, its gilt point, two long ribbons, the red and the white
  function mastro(F, K, x, z, alto, cai, k, vento) {
    const longe = F.longe, em = y => [x, y, z - cai * y], n = longe ? 6 : 12; K.torno([[0.25, 0], [0.25, 0.10], [0.20, 0.15], [0.17, 0.80], [0.19, 0.83], [0.19, 0.90], [0.14, 0.93]].map(p => [p[0] * k, p[1]]), { p: [x, 0.01, z], tile: 'liso-fora', cor: BRONZE, n: longe ? 8 : 18 });
    K.varre(roda(0.125 * k, n), [em(0.8), em(alto * 0.6)], liso(CEDRO)); K.varre(roda(0.095 * k, n), [em(alto * 0.6), em(alto)], liso(CEDRO)); if (!longe) for (const t of [0.22, 0.40, 0.6, 0.78, 0.95]) { const r = (t < 0.6 ? 0.125 : 0.10) * k; K.torno([[r, 0], [r + 0.03, 0.02], [r + 0.03, 0.14], [r, 0.16]], { p: em(alto * t), tile: 'liso-fora', cor: t > 0.9 ? OURO : BRONZE, n: 12 }); }
    const p = em(alto); K.torno([[0.10, 0], [0.16, 0.05], [0.15, 0.14], [0.05, 0.46], [0.005, 0.74]].map(q => [q[0] * k, q[1]]), { p, tile: 'liso-fora', cor: OURO, n: longe ? 6 : 14 });
    [[VERM, 0.30], [LIN, 0.26]].forEach(([cor, h], i) => { const a = vento + i * 0.62, w = 0.62 * k; K.pano({ tile: 'liso-fora', cor, x: p[0] + Math.cos(a) * w * 0.62, y: p[1] - 0.10 - i * 0.12, z: p[2] - Math.sin(a) * w * 0.62 + 0.06, ry: a, w, h: alto * h, ondas: 0.9, dobras: 0.10 }); });
  }

  // a door's or a window's frame: jambs and lintel of signs, the bound torus, a small cornice
  function moldura(F, K, V, v, b, sai, hg) {
    const longe = F.longe, porta = v.tipo === 'porta', ya = porta ? 0.02 : v.y0 - 0.10, yb = v.y1, S0 = G.Nobre3D.trim('egipcio', 'signos-fora'); for (const s of [-1, 1]) { const m = s < 0 ? v.u0 - b / 2 : v.u1 + b / 2; K.superficie({ trim: 'signos-fora', nu: 1, nv: 1, f: (a, c) => ponto(V, m + b * (a - 0.5), ya + (yb - ya) * c, sai), uv: (a, c) => (S0 ? [c * (yb - ya) / (S0.len * b / S0.h), S0.v[0] + (S0.v[1] - S0.v[0]) * (0.996 - 0.992 * a)] : [a, c]) }); for (const g of [-1, 1]) K.superficie(liso(PEDRA, { nu: 1, nv: 1, f: (a, c) => ponto(V, m + g * b / 2, ya + (yb - ya) * c, g > 0 ? sai * (1 - a) : sai * a) })); }
    const h = b * 1.05, r = b * 0.17, y = yb + h, L = { lados: [V.k], de: v.u0 - b, ate: v.u1 + b }; K.linha('signos-fora', Object.assign({ y: yb, h, sai }, L)); K.linha('toro-fora', Object.assign({}, L, { de: L.de - 0.03, ate: L.ate + 0.03, y: y - 0.01, h: r * 2, perfil: toro(r, longe ? 3 : 6).map(p => [p[0] + sai, p[1]]).concat([[0, r * 2]]) })); K.linha('gola-fora', Object.assign({ y: y + r * 2 - 0.02, h: hg, perfil: gola(sai + hg * 0.42, hg, longe ? 3 : 8) }, L)); return y + r * 2 + hg; }

  function templo(F, K) {
    const longe = F.longe, lod = longe ? 1 : 0, Hp = F.cela.y, Hw = F.H; const nm = longe ? 3 : 8;
    K.toma(F.roupa); K.toma(F.degraus); K.toma(F.portais); K.toma(F.cornijas); K.toma(F.torres); K.toma(F.mastros); K.toma(F.colunas); if (F.disco) K.toma(F.disco); for (const i of F.itens) K.toma(i);
    for (const k in F.lados) F.lados[k].k = k;
    const T = F.torres.slice().sort((a, b) => a.x0 - b.x0).filter(t => t.y1 - t.y0 > 3), rua = F.portais.find(p => p.rua), ouro = K.tem('modelo', 'sol-templo') ? 'sol-templo' : 'sol-alado', tile = K.tem('tile', 'bloco-templo') ? 'bloco-templo' : 'bloco-fora'; const grande = F.D > 28, pequeno = F.D < 20;
    for (const e of F.els) if ((e.k === 'bloco' || e.k === 'faixa') && T.length && (e.y0 >= T[0].y1 - 0.01 || (e.k === 'bloco' && e.x0 < -0.9 && e.x1 > 0.9 && e.x1 < 3 && e.y0 > Hp + 4))) K.toma(e); // (the towers' plain slabs; the plain beam between them)
    const EY = { z: [0, 0, 1] };

    // ---- the platform and the flight
    const lat = F.podio.filter(k => k !== 'podio-frente'); K.linha('signos-fora', { lados: lat, y: 0, h: Math.max(0.2, Hp - 0.22), sai: 0.05 }); K.linha('toro-fora', { lados: lat, y: Hp - 0.22, h: 0.22, perfil: toro(0.11, longe ? 3 : 7) });
    for (const d of F.degraus) { K.bloco([d.x0, 0.01, d.z0 - 0.02, d.x1, d.y - 0.03, d.z1], { trim: 'signos-fora', faces: 'xXZ' }); K.bloco([d.x0 - 0.03, d.y - 0.03, d.z0 - 0.02, d.x1 + 0.03, d.y + 0.012, d.z1 + 0.02], liso(PEDRA, { faces: 'xXZY' })); }

    // ---- a painted crown for a wall: the signs, the bundled reeds, the torus, the feathered cornice
    const coroa = (lados, h, k, plena) => { if (plena) K.linha('signos-fora', { lados, y: h - 1.62 * k, h: 0.50 * k, sai: 0.06 }); K.linha('kheker-fora', { lados, y: h - 0.94 * k, h: 0.78 * k, sai: 0.06 }); K.linha('toro-fora', { lados, y: h - 0.16 * k, h: 0.22 * k, perfil: toro(0.11 * k, longe ? 3 : 7).map(p => [p[0] + 0.03, p[1]]) }); K.linha('gola-fora', { lados, y: h + 0.05 * k, h: 0.82 * k, perfil: gola(0.42 * k, 0.82 * k, nm), corte: 'trama' }); };
    const pe = (lados, h) => K.linha('toro-fora', { lados, y: h, h: 0.12, perfil: toro(0.06, longe ? 3 : 5).map(p => [p[0] + 0.05, p[1]]) }), rodape = (lados, h) => { for (const k of lados) K.parede(k, { de: 0, ate: h, tile: 'liso-fora', cor: GRANITO, sai: 0.09 }); pe(lados, h); };
    const canto = (k, h, r) => { const V = F.lados[k]; if (V.cantos[1] === -1) K.varre(roda(r, longe ? 5 : 10), [ponto(V, V.len / 2 + 0.02, 0.02, 0.02), ponto(V, V.len / 2 + 0.02, h, 0.02)], { trim: 'toro-fora' }); };

    // ---- the hall: white courses with the offerings cut in them, its four sides
    const kc = Hw / 7, hr = 0.55 * kc, yb = Hw - 1.62 * kc; rodape(F.corpo, hr);
    for (const k of F.corpo) { const V = F.lados[k], L = V.len / 2, frente = k === 'cela-frente', jan = V.vaos.filter(v => v.tipo === 'janela'), porta = V.vaos.find(v => v.tipo === 'porta'), alto = Math.min(yb, jan.length ? Math.min(...jan.map(v => v.y0)) - 0.32 : yb); const n = [V.n[0], 0, V.n[1]], pos = (x, y, d) => ponto(V, x, y - V.y, 0.045 + d), y0 = V.y + hr + 0.1, y1 = V.y + alto; const ks = Math.min((y1 - y0 - 0.12) / CH, 1.05); K.parede(k, { de: hr, ate: yb + 0.05, tile, sai: 0.025 });
      if (porta) { const a = porta.u1 + 0.95 * kc; for (const s of [-1, 1]) { const xa = s < 0 ? -L : a, xb = s < 0 ? -a : L, w = xb - xa, q = Math.min(ks, w / (CW + 0.4)); muro(F, K, Object.assign({ pos, x0: () => xa, x1: () => xb, y0, y1, k: q, cenas: [{ nome: cena(s < 0 ? 'leoa' : 'ibis', s > 0), x: s * Math.max(a + CW * q / 2 + 0.1, Math.min((a + L) / 2, a + CW * q / 2 + 0.9)), y: y0 + 0.04, lod }] }, { z: n })); } }
      else { const m = longe && grande ? 2 : Math.max(1, Math.floor(V.len / (CW * ks + 0.7))), nc = Math.min(m, 4), passo = V.len / nc; muro(F, K, { pos, x0: () => -L, x1: () => L, y0, y1, k: ks, z: n, cenas: Array.from({ length: nc }, (_, i) => ({ nome: cena((i + (k === 'cela-dir' ? 1 : 0)) % 2 ? 'leoa' : 'ibis', nc > 1 ? i >= nc / 2 : k === 'cela-dir'), x: -L + passo * (i + 0.5), y: y0 + 0.04 })) }); if (alto < yb - 0.2) K.linha('toro-fora', { lados: [k], y: alto - 0.02, h: 0.10, perfil: toro(0.05, 4).map(p => [p[0] + 0.03, p[1]]) }); }
      canto(k, Hw - 0.05, 0.13 * kc);
      for (const v of V.vaos) { const w = v.u1 - v.u0, h = v.y1 - v.y0, u = (v.u0 + v.u1) / 2, ry = Math.atan2(V.n[0], V.n[1]); if (v.tipo === 'porta') { const b = 0.40 * kc, hg = 0.72 * kc; moldura(F, K, V, v, b, 0.20, hg); K.modelo(ouro, { p: ponto(V, u, v.y1 + b * 1.05 + 0.10, 0.36), ry, k: (w + 2 * b) / 4.5, corte: 'trama', lod }); }
        else if (!longe) { if (v.pintada) K.toma(v); moldura(F, K, V, v, 0.14, 0.11, 0.24); if (v.pintada) K.superficie(liso(ESCURO, { nu: 1, nv: 1, f: (a, c) => ponto(V, v.u0 + w * a, v.y0 + h * c, 0.02) })); if (K.tem('modelo', 'grade-quadrada')) K.modelo('grade-quadrada', { p: ponto(V, u, v.y0, v.pintada ? 0.04 : -0.06), ry, k: [w, h, 1], corte: 'trama', lod: 1 }); } } }
    coroa(F.corpo, Hw, kc, true);
    // (its flat roof, sunk behind the cornice; the hood that brings the light down to the god)
    { const c = F.cela, y = c.y + Hw + 0.05 + 0.82 * kc * 0.98, o = 0.40 * kc, x = c.x0, w = c.x1 - c.x0, d = c.z1 - c.z0; K.superficie(liso(TERRA, { corte: 'trama', nu: 1, nv: 1, f: (u, v) => [x - o + (w + 2 * o) * u, y, c.z1 + o - (d + 2 * o) * v] })); const a = w * 0.17, z0 = c.z0 + d * 0.12, z1 = c.z0 + d * 0.62, h = 1.35 * kc; K.bloco([-a, y - 0.02, z0, a, y + h, z1], { tile, topo: { tile: 'liso-fora', cor: TERRA }, faces: 'xXzZY' });
      const volta = [[-a, y + h - 0.05, z1], [a, y + h - 0.05, z1], [a, y + h - 0.05, z0], [-a, y + h - 0.05, z0]]; K.varre(toro(0.07, 4), volta.map(p => [p[0], p[1] - 0.09, p[2]]), { trim: 'toro-fora', fechado: true }); K.varre(gola(0.22, 0.42, nm), volta, { trim: 'gola-fora', fechado: true }); K.superficie(liso(TERRA, { nu: 1, nv: 1, f: (u, v) => [-a - 0.22 + (2 * a + 0.44) * u, y + h + 0.365, z1 + 0.22 - (z1 - z0 + 0.44) * v] })); }

    // ---- the wall round the court: outside and inside, the procession of the feast on its white courses
    const hm = F.muro.length ? F.lados[F.muro[0]].h : 0, km = hm / 5.5; if (hm) {
      for (const [L, dentro] of [[F.muro, 0], [F.patio, 1]]) { if (!L.length) continue; const hp = (dentro ? 2.10 : 1.75) * km, y0 = (dentro ? 0.72 : 1.05) * km; for (const k of L) K.parede(k, { de: 0.40 * km, ate: hm - 0.9 * km, tile, sai: 0.03 }); rodape(L, 0.45 * km); K.linha('procissao', { lados: L, y: y0, h: hp, sai: 0.05 }); for (const y of [y0 - 0.09, y0 + hp - 0.02]) K.linha('toro-fora', { lados: L, y, h: 0.11, perfil: toro(0.055, longe ? 3 : 5).map(p => [p[0] + 0.03, p[1]]) }); if (!longe) K.linha('signos-fora', { lados: L, y: y0 + hp + 0.28 * km, h: 0.46 * km, sai: 0.045 }); coroa(L, hm, km * 0.86, false); if (!dentro) for (const k of L) canto(k, hm - 0.05, 0.11 * km); }
      const y = Hp + hm + 0.05 * km * 0.86 + 0.82 * km * 0.86 - 0.01, m = F.lados[F.muro[0]], C = F.muro.map(k => F.lados[k]); // (its coping)
      for (const V of C) { const e = 0.30, q = V.len / 2 + 0.30; K.superficie(liso(TERRA, { corte: 'trama', nu: 1, nv: 1, f: (u, v) => { const p = ponto(V, -q + 2 * q * u, 0, 0.34 - (e + 0.68) * v); return [p[0], y, p[2]]; } })); } }

    // ---- the floor of the court: pale slabs, the painted way from the gate to the god, the beds of lotus on its either side
    if (F.quintal) { const Q = F.quintal, zt = T.length ? T[0].z0 : Q.z1, y = F.patio.length ? Q.y + 0.055 : Q.y + 0.01; K.bloco([Q.x0 + 0.1, Q.y, Q.z0, Q.x1 - 0.1, y, Q.z1 - 0.1], { tile: K.tem('tile', 'alabastro') ? 'alabastro' : 'liso-fora', cor: '#f0e6d2', faces: 'Y' }); const d = Q.z1 - 0.35 - Q.z0, kp = Math.min((d - 0.15) / 6.0, (rua ? rua.w : 3) / 2.3); K.medalhao('passadeira', { x: 0, z: Q.z0 + 0.1 + 3.0 * kp, y: y + 0.008, k: kp });
      const dz = zt - Q.z0 - 0.5, col = F.colunas.length ? Math.min(...F.colunas.map(c => Math.abs(c.x) - c.r)) - 0.4 : Q.x1 - 0.6, xa = Math.max(3.2, 1.1 * kp + 0.4), nb = Math.max(1, Math.floor((col - xa) / (dz * 0.92))), kt = Math.min(dz, (col - xa) / nb - 0.2) / 4; for (const s of [-1, 1]) for (let i = 0; i < nb; i++) K.medalhao('tanque', { x: s * (xa + (col - xa) * (i + 0.5) / nb), z: Q.z0 + 0.25 + dz / 2, y: y + 0.008, k: kt, ry: i % 2 ? Math.PI / 2 : 0 }); }

    // ---- the painted columns of the court: a dark foot, sheaths, the procession round them, bonds, the open papyrus
    for (const c of F.colunas) { const r = c.r, h = c.h, n = longe ? 8 : 22, p = [c.x, c.y, c.z], k = r / 0.525, hc = 1.35 * k, hb = 0.35 * k, yc = h - hc, an = (a, b, q, o) => K.torno([[r * a, q[0]], [r * b, q[1]]], Object.assign({ p, n }, o)); if (K.tem('modelo', 'coluna-base')) K.modelo('coluna-base', { p, k, lod }); else K.torno([[r * 1.3, 0], [r * 1.3, hb]], { p, tile: 'liso-fora', cor: GRANITO, n });
      const e = (yc - hb) / 3.5; let y = hb; an(0.92, 1.03, [y, y + 0.70 * e], { trim: 'gola-fora' }); y += 0.70 * e; an(1.03, 1.02, [y, y + 0.30 * e], { trim: 'toro-fora' }); y += 0.30 * e; an(1.02, 1.0, [y, y + 1.42 * e], { trim: 'procissao' }); y += 1.42 * e; an(1.0, 1.0, [y, y + 0.36 * e], { trim: 'signos-fora' }); y += 0.36 * e; an(1.0, 0.98, [y, yc - 0.28 * e], { tile, cor: '#ffffff' }); if (!longe) for (let i = 0; i < 4; i++) K.torno([[r * 0.97, 0], [r * 1.05, 0.030 * e], [r * 0.97, 0.062 * e]], { p: [c.x, c.y + yc - 0.28 * e + i * 0.065 * e, c.z], tile: 'liso-fora', cor: [AZUL, OCRE, VERM, OCRE][i], n });
      if (K.tem('modelo', 'coluna-capitel')) K.modelo('coluna-capitel', { p: [c.x, c.y + yc, c.z], k, lod }); else K.torno([[r, 0], [r * 1.1, hc * 0.5], [r * 1.8, hc * 0.94], [r * 1.8, hc]], { p: [c.x, c.y + yc, c.z], trim: 'gola-fora', n }); K.bloco([c.x - r * 0.95, c.y + h - 0.02, c.z - r * 0.95, c.x + r * 0.95, c.y + h + 0.26, c.z + r * 0.95], { trim: 'signos-fora', topo: 'liso-fora' }); }

    // ---- the altars: a small shrine's foot with its cornice, the bronze cup, the incense
    for (const i of F.itens) { const w = 0.335, y = i.y, h = 0.72, x = i.x, z = i.z; K.bloco([x - w, y, z - w, x + w, y + 0.12, z + w], liso(GRANITO)); K.bloco([x - w + 0.05, y + 0.12, z - w + 0.05, x + w - 0.05, y + h - 0.2, z + w - 0.05], { trim: 'signos-fora' }); const V = [[-1, 1], [1, 1], [1, -1], [-1, -1]].map(p => [x + p[0] * (w - 0.05), y + h - 0.22, z + p[1] * (w - 0.05)]); K.varre(gola(0.075, 0.22, longe ? 3 : 6), V, { trim: 'gola-fora', fechado: true }); K.bloco([x - w - 0.01, y + h - 0.02, z - w - 0.01, x + w + 0.01, y + h, z + w + 0.01], liso(PEDRA, { faces: 'Y' }));
      if (!longe && K.tem('modelo', 'braseiro')) { K.modelo('braseiro', { p: [x, y + h, z], k: 0.96, corte: 'trama', lod }); K.fogo([x, y + h + 0.98, z], { r: 0.31, alto: 0.75 }); } else { K.torno([[0.2, 0], [0.06, 0.1], [0.05, 0.6], [0.3, 0.9], [0.33, 0.98], [0.02, 0.85]], { p: [x, y + h, z], tile: 'liso-fora', cor: BRONZE, n: longe ? 10 : 20 }); K.fogo([x, y + h + 0.98, z], { r: 0.31, alto: 0.75 }); } }

    // ---- the two towers, white, each leaning back from the street on its own feet
    if (T.length === 2 && rua) { const zw = rua.z, topo = T[0].y1, kt = Math.min(1.45, (topo - Hp) / 12), zA = zw + 0.19, zt = T[0].z1 - 0.5 + 0.05, cai = (zA - zt) / topo, c = 1 / Math.hypot(1, cai), incl = [0, cai, 1], up = [0, 1, -cai], b0 = T[0].z0 - 0.05, rt = 0.14 * kt, e = 0.5; const Zf = y => zA - cai * y, Zb = y => b0 + e * Math.max(0, y - Hp) / (topo - Hp); const yc = topo + 0.02;
      T.forEach((t, i) => { const s = i ? 1 : -1, X0 = y => t.x0 - 0.05 + (e - 0.02) * y / topo, X1 = y => t.x1 + 0.05 - (e - 0.02) * y / topo, xm = (t.x0 + t.x1) / 2; const pos = (x, y, d) => [x, y + cai * d, Zf(y) + d]; const meio = topo * 0.62, larg = X1(meio) - X0(meio), xM = larg / 2 - 0.42 * kt, k = Math.min((2 * xM - 0.36 * kt) / CW, (topo - 1.2) * 0.62 / CH), alto = CH * k * c, ys = topo - 0.55 * kt - alto;
        const q = i ? 'leoa' : 'ibis', outra = i ? 'ibis' : 'leoa'; muro(F, K, { pos, x0: X0, x1: X1, y0: 0, y1: topo, c, k, z: incl, y: up, cenas: [{ nome: cena(q, i), x: xm, y: ys, lod }] });
        for (const g of [-1, 1]) K.superficie({ tile, corte: 'olho', nu: 1, nv: 1, f: (u, v) => { const y = topo * v, za = g > 0 ? Zf(y) : Zb(y), zb = g > 0 ? Zb(y) : Zf(y); return [g > 0 ? X1(y) : X0(y), y, za + (zb - za) * u]; }, uv: (u, v) => { const y = topo * v; return [(g > 0 ? -1 : 1) * ((g > 0 ? u : 1 - u) * (Zf(y) - Zb(y))) / (3 * k), (y - ys) / c / (1.5 * k)]; } });
        // (its back, that the court sees: the other god, higher than the wall)
        const kb = Math.min(k * 0.92, (topo - Hp - 2.2) / CH), cb = e / (topo - Hp), posB = (x, y, d) => [-x, y + cb * d, Zb(y) - d]; muro(F, K, { pos: posB, x0: y => -X1(y), x1: y => -X0(y), y0: Hp, y1: topo, k: kb, z: [0, cb, -1], y: [0, 1, cb], cenas: [{ nome: cena(outra, !i), x: -xm, y: topo - 0.55 * kt - CH * kb, lod }] });
        // (a foot of granite, the bound torus on the four corners and round the head, the feathered cornice, the roof)
        const hr = 0.62 * kt; K.superficie(liso(GRANITO, { nu: 1, nv: 1, f: (u, v) => pos(X0(hr * v) - 0.02 + (X1(hr * v) - X0(hr * v) + 0.04) * u, hr * v, 0.05) })); faixa(K, 'toro-fora', pos, X0, X1, hr, hr + 0.13, 0.07); if (!longe) faixa(K, 'signos-fora', pos, y => X0(y) + rt, y => X1(y) - rt, hr + 0.24 * kt, hr + 0.80 * kt, 0.012);
        const pau = roda(rt, longe ? 5 : 12); for (const [X, Z, ya] of [[X0, Zf, 0.01], [X1, Zf, 0.01], [X0, Zb, Hp], [X1, Zb, Hp]]) K.varre(pau, [[X(ya), ya, Z(ya)], [X(topo), topo, Z(topo)]], { trim: 'toro-fora' });
        const V = [[X0(topo), Zf(topo)], [X1(topo), Zf(topo)], [X1(topo), Zb(topo)], [X0(topo), Zb(topo)]], gs = 0.52 * kt, gh = 1.0 * kt; K.varre(toro(0.13 * kt, longe ? 4 : 8), V.map(p => [p[0], topo - 0.13 * kt, p[1]]), { trim: 'toro-fora', fechado: true }); K.varre(gola(gs, gh, nm + 2), V.map(p => [p[0], topo + 0.11 * kt, p[1]]), { trim: 'gola-fora', fechado: true }); const yt = topo + 0.11 * kt + gh - 0.01, o = gs - 0.02; K.superficie(liso(TERRA, { corte: 'trama', nu: 1, nv: 1, f: (u, v) => [V[0][0] - o + (V[1][0] - V[0][0] + 2 * o) * u, yt, V[0][1] + o - (V[0][1] - V[3][1] + 2 * o) * v] }));
        // the masts at its two ends, bound to the wall by cedar clamps shod with bronze
        for (const g of [-1, 1]) { const x = xm + g * xM, km = pequeno ? 0.72 : kt, z = zA + 0.05 + 0.26 * km; mastro(F, K, x, z, topo + (g * s < 0 ? 3.4 : 2.4) * kt, cai, km, 0.30 - 0.25 * g * s + F.dado(60 + i * 2 + g) * 0.3); if (!longe) for (const y of [topo * 0.36, topo * 0.88]) { const zz = Zf(y); K.bloco([x - 0.20 * km, y - 0.08, zz - 0.05, x + 0.20 * km, y + 0.10, zz + 0.05 + 0.44 * km], liso(CEDRO)); K.bloco([x - 0.23 * km, y - 0.05, zz + 0.05 + 0.36 * km, x + 0.23 * km, y + 0.07, zz + 0.08 + 0.44 * km], liso(BRONZE)); } } });

      // ---- the gate between them: its jambs of signs, the lintel with the two offerings, the winged sun in the hollow of its cornice
      const f = F.els.find(e => e.k === 'bloco' && e.x0 < -0.9 && e.x1 > 0.9 && e.x1 < 3 && e.y0 > Hp + 4), yT = f ? f.y1 + 0.12 : rua.y + rua.h + 3, w = rua.w / 2, b = 0.62 * Math.min(1.25, kt) * (pequeno ? 0.85 : 1), W = w + b, zg = zw + 0.33, yg = rua.y + rua.h, hs = 0.62 * kt, hc = 1.30 * kt, rg = 0.11 * kt, kl = Math.min((W - 0.12) / CW, (yT - hc - 2 * rg - yg - hs) / CH), y1 = yT - hc - 2 * rg; const pg = (x, y, d) => [x, y, zg + d];
      for (const s of [-1, 1]) { const a = s < 0 ? -W : w, d = s < 0 ? -w : W; K.bloco([a, 0.01, zw - 0.05, d, yg + 0.01, zg], { tile, faces: 'xXZ' }); const S0 = G.Nobre3D.trim('egipcio', 'signos-fora'), bw = b * 0.72, ya = Hp + 0.62 * kt, hh = yg - 0.12 - ya, m = s * (w + b / 2); K.superficie({ trim: 'signos-fora', nu: 1, nv: 1, f: (u, v) => pg(m - bw / 2 + bw * u, ya + hh * v, 0.014), uv: (u, v) => (S0 ? [v * hh / (S0.len * bw / S0.h), S0.v[0] + (S0.v[1] - S0.v[0]) * (0.996 - 0.992 * u)] : [u, v]) }); K.bloco([a - 0.03, 0.01, zw, d + 0.03, Hp + 0.42 * kt, zg + 0.04], liso(GRANITO, { faces: 'xXZY' })); K.varre(roda(rg * 0.8, longe ? 6 : 10), [pg(s * W, 0.02, 0), pg(s * W, y1, 0)], { trim: 'toro-fora' }); }
      K.bloco([-W, yg, zw - 0.35, W, y1, zg - 0.002], { tile, base: 'liso-fora', faces: 'xXzy' }); K.bloco([-W, yg, zg - 0.05, W, yg + hs, zg + 0.03], { trim: 'signos-fora', base: 'liso-fora', topo: 'liso-fora', faces: 'ZyY' }); const yl = yg + hs, sob = y1 - yl - CH * kl; muro(F, K, { pos: pg, x0: () => -W, x1: () => W, y0: yl, y1, k: kl, z: EY.z, cenas: [-1, 1].map(s => ({ nome: cena(s < 0 ? 'ibis' : 'leoa', s > 0), x: s * CW * kl / 2, y: yl + sob / 2, lod: longe || pequeno ? 1 : 0 })) });
      const tr = f ? f.z0 - 0.05 : zw - 2; if (f) K.bloco([-w - 0.35, f.y0 - 0.04, tr, w + 0.35, yT - hc, zw - 0.34], { tile, base: 'liso-fora', faces: 'zy' }); K.varre(toro(rg, longe ? 4 : 8), [[-W - 0.03, y1, zg], [W + 0.03, y1, zg]], { trim: 'toro-fora' }); const sg = 0.62 * kt; K.varre(gola(sg, hc, nm + 4), [[-W, y1 + 2 * rg, zg], [W, y1 + 2 * rg, zg]], { trim: 'gola-fora' }); K.varre(gola(sg * 0.5, hc * 0.6, nm), [[w + 0.35, yT - hc * 0.6, tr], [-w - 0.35, yT - hc * 0.6, tr]], { trim: 'gola-fora' }); K.bloco([-W, y1, tr, W, yT - 0.01, zg], { tile, faces: 'xXzZ' }); K.superficie(liso(TERRA, { nu: 1, nv: 1, f: (u, v) => [-W + 2 * W * u, yT, zg + sg - (zg + sg - tr + sg * 0.5) * v] }));
      // (the cornice's two ends, closed)
      for (const s of [-1, 1]) { const P = gola(sg, hc, nm); K.superficie(liso(PEDRA, { nu: P.length - 1, nv: 1, vira: s < 0, f: (u, v) => { const p = P[Math.round(u * (P.length - 1))]; return [s * W, y1 + 2 * rg + p[1], zg + p[0] * (1 - v)]; } })); }
      K.modelo(ouro, { m: K.posto([0, y1 + 2 * rg + 0.02 * kt, zg + 0.15 * kt], { z: [0, -0.34, 1], y: [0, 1, 0.34], k: Math.min((2 * W - 0.1) / 4.4, hc / 1.06) }), corte: 'trama', lod });

      // ---- the needles of rose granite at the wall's two ends, against the sky; the fires on either side of the way up
      const F0 = F.podio.includes('podio-frente') ? F.lados['podio-frente'] : null, xM = F.cela.x1, livre = F.D / 2 + (F.el ? 0 : 0); const faixaZ = livre > zw + 0.5 ? livre - zw : (pequeno ? 0.75 : 1.25), kb = Math.min(0.90, faixaZ - 0.16) / 0.90; for (const s of [-1, 1]) { const x = s * (Math.max(Math.abs(T[0].x0), T[1].x1) + xM) / 2; const zo = zw + 0.10 + 0.45 * kb; if (K.tem('modelo', 'obelisco')) K.modelo('obelisco', { p: [x, 0, zo], k: [kb, Math.min(1.12, 0.90 + 0.16 * kt * 0.9), kb], corte: 'trama', lod });
        const xf = pequeno ? s * (T[1].x0 + T[1].x1) / 2 : s * (F.escada ? F.escada.x1 + 0.52 : W + 0.4), kf = pequeno ? 0.80 : 1, hf = pequeno ? 0.42 : 0.62, wf = 0.30 * kf, zf = pequeno ? zA + 0.30 : zw + Math.min(faixaZ - 0.36, 1.05); K.bloco([xf - wf, 0.01, zf - wf, xf + wf, hf, zf + wf], liso(GRANITO, { faces: 'xXzZY' })); K.varre(gola(0.05, 0.14, longe ? 3 : 5), [[-1, 1], [1, 1], [1, -1], [-1, -1]].map(p => [xf + p[0] * wf, hf - 0.13, zf + p[1] * wf]), { trim: 'gola-fora', fechado: true });
        if (K.tem('modelo', 'braseiro')) { K.modelo('braseiro', { p: [xf, hf, zf], k: kf, corte: 'trama', lod }); K.fogo([xf, hf + 1.02 * kf, zf], { r: 0.32 * kf, alto: 0.85 * kf }); } } }

    // ---- the leaves of the two doors
    for (const p of F.portais) K.fecha([p.x, p.y, p.z + (p.rua ? 0.012 : 0)], Math.atan2(p.n ? p.n[0] : 0, p.n ? p.n[1] : 1), p.w, p.h, { lod });
  }
  Sa.estilo('egipcio', { templo });
})(window.G);
