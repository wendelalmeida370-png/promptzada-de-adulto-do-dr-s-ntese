'use strict';
// ============================================================
//  The Greek grand library seen from the street — «a estoa pintada»
//  (planos/vitrine.md §9; D-1298): the recipe `saber` (js/fachada3d.js,
//  D-1286). A long porch, open to whoever wants to listen: eight slender
//  columns with volutes, over them the architrave in three steps and the
//  procession of who knows things — the ones who read, measure, play and
//  look at the sky — right round the building; the dentils, the long eave
//  of fired tiles with a palmette at the end of every other row, an owl
//  at each end of the ridge. In its shade the wall is painted: two great
//  pictures framed in marble between the three doors, blue coffers over
//  the walk, a carpet of pebbles under it. The walls behind: fluted
//  pilasters, high windows with bronze lattices (the books want the light
//  and fear the sun). In the yard, the olives in their rings of marble and
//  an owl of ivory on a votive column. The pieces are the palace's and the
//  library's own (js/nobre-grego*.js); what one pack has not, another
//  stands in for. F.longe: the same things taken, fewer triangles. Only
//  seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const BRONZE = '#6e4a22', CLARO = '#efe6d4';
  const giro = n => Math.atan2(n[0], n[1]), vezes = (P, k) => P.map(q => [q[0] * k, q[1] * k]);
  const ponto = (V, u, y, d) => [V.o[0] + V.u[0] * u + V.n[0] * d, V.y + y, V.o[1] + V.u[1] * u + V.n[1] * d];

  // a column with volutes: its base, its shaft drawn out, its head
  function jonica(K, x, y, z, h, k, longe, lod) {
    const hb = 0.45 * k, hc = 0.75 * k; if (longe) K.torno(vezes([[0.484, 0], [0.47, 0.16], [0.36, 0.45]], k), { p: [x, y, z], tile: 'liso', n: 12 }); else K.modelo('coluna-base', { p: [x, y, z], k, corte: 'trama', lod });
    K.modelo('coluna-fuste', { p: [x, y + hb, z], k: [k, h - hb - hc, k], corte: 'trama', lod }); K.modelo('coluna-capitel', { p: [x, y + h - hc, z], k, corte: 'trama', lod });
  }

  // a painting on the porch's wall: the picture, and round it a frame of marble whose four strips meet at the corners
  function quadro(K, lado, u0, u1, y0, y1, mural) {
    const m = 0.16; K.parede(lado, { u0: u0 - m, u1: u1 + m, de: y0 - m, ate: y1 + m, tile: 'liso', sai: 0.045, corte: 'trama' }); K.parede(lado, { u0, u1, de: y0, ate: y1, mural, sai: 0.06, corte: 'trama' });
    for (const y of [y0 - m, y1]) K.linha('moldura', { lados: [lado], de: u0 - m, ate: u1 + m, y, h: m, sai: 0.10, corte: 'trama' });
  }

  function saber(F, K) {
    const longe = F.longe, lod = longe ? 1 : 0, Hp = F.cela.y, g = Sa.oficina.grego, C = F.cela, Q = F.quintal, L = F.escada, T = F.telhados[0], E = F.entablamentos[0]; if (!T || !E) return;
    K.toma(F.roupa); K.toma(F.degraus); K.toma(F.portais); K.toma(F.telhados); K.toma(F.entablamentos); K.toma(F.parapeitos); K.toma(F.colunas);
    const He = E.y1 - E.y0, ya = E.y0, yf = ya + He * 0.32, yc = yf + He * 0.42, yt = E.y1, teto = ya + He * 0.34, alto = teto - Hp; // (the architrave, the frieze, the cornice; the porch's ceiling)
    const xs = [...new Set(F.colunas.map(c => c.x))].sort((a, b) => a - b), zP = Math.max(...F.colunas.map(c => c.z)), V = F.lados['cela-frente'], zW = V.o[1];

    // ---- the platform, its paving: the walk under the porch a carpet of pebbles, the way in between two borders of flowers
    for (const k of F.podio) K.parede(k, { de: 0.20, ate: Hp - 0.17, tile: 'bloco', sai: 0.03 }); K.linha('rodape', { lados: F.podio, y: 0, h: 0.22, perfil: 'rodape', sai: 0.10 }); K.linha('moldura', { lados: F.podio, y: Hp - 0.18, h: 0.17, sai: 0.09 });
    const y = Hp + 0.05, zB = zP + 0.62; // (the yard's own slab is five centimetres over the platform)
    K.bloco([C.x0, y, zW, C.x1, y + 0.012, zB], { tile: 'marmore', faces: 'Y' }); if (Q) K.bloco([Q.x0, y, zB, Q.x1, y + 0.009, Q.z1], { tile: 'liso', cor: CLARO, faces: 'Y' });
    if (!longe) { const r = [C.x0 + 0.35, zW + 0.32, C.x1 - 0.35, zP - 0.55]; K.bloco([r[0] + 0.3, y, r[1] + 0.3, r[2] - 0.3, y + 0.016, r[3] - 0.3], { tile: 'seixo', faces: 'Y' }); K.cercadura('borda-ondas', { r, w: 0.30, y: y + 0.018, corte: 'trama' });
      if (Q && L) K.cercadura('borda-flores', { r: [L.x0 + 0.5, zB + 0.12, L.x1 - 0.5, Q.z1 - 0.18], w: 0.55, y: y + 0.015, corte: 'trama' }); }

    // ---- the low flight, and at its sides two bowls of bronze on their blocks (the world lights them)
    for (const d of F.degraus) K.bloco([d.x0, 0.01, d.z0 - 0.025, d.x1, d.y + 0.012, d.z1], { trim: 'degrau', topo: 'liso', faces: 'xXZY' });
    if (L) for (const s of [-1, 1]) { const x = s > 0 ? L.x1 + 0.62 : L.x0 - 0.62, z0 = L.z0 + 0.02, z1 = L.z1 - 0.04, h = L.h + 0.10; const cx = (a, y0, y1, q) => K.bloco([x - 0.46 - a, y0, z0, x + 0.46 + a, y1, z1 + a], q);
      cx(0.06, 0.01, 0.18, { trim: 'rodape', topo: 'liso', faces: 'xXZY' }); cx(0, 0.18, h - 0.15, { tile: 'liso', faces: 'xXZ' }); cx(0.07, h - 0.15, h, { trim: 'moldura', topo: 'liso', faces: 'xXZYy' });
      const k = 0.82, zm = (z0 + z1) / 2; if (!longe && K.tem('modelo', 'braseiro')) { K.modelo('braseiro', { p: [x, h, zm], k, corte: 'trama', lod }); K.fogo([x, h + 1.02 * k, zm], { r: 0.34 * k, alto: 0.72 }); }
      else { K.torno(vezes([[0.26, 0], [0.26, 0.05], [0.10, 0.12], [0.07, 0.30], [0.13, 0.38], [0.30, 0.46], [0.43, 0.60], [0.48, 0.74], [0.54, 0.77], [0.54, 0.81], [0.47, 0.81], [0.38, 0.64], [0.02, 0.56]], k), { p: [x, h, zm], tile: 'liso', cor: BRONZE, n: 24 }); K.fogo([x, h + 0.66 * k, zm], { r: 0.38 * k, alto: 0.72 }); } }

    // ---- the walls of the hall: dark orthostates, drafted marble, a belt under the high windows, fluted pilasters at the corners and between
    const fora = F.corpo.filter(k => k !== 'cela-frente'), hA = ya - Hp; // (up to the architrave)
    for (const k of fora) { K.parede(k, { de: 0.20, ate: 1.20, tile: 'ortostato', sai: 0.05 }); K.parede(k, { de: 1.30, ate: hA + 0.05, tile: 'bloco', sai: 0.02 }); } K.linha('rodape', { lados: F.corpo, y: 0, perfil: 'rodape', sai: 0.10, corte: 'trama' }); K.linha('moldura', { lados: F.corpo, y: 1.19, h: 0.14, sai: 0.09, corte: 'trama' });
    for (const k of fora) {
      const W = F.lados[k], js = W.vaos.filter(v => v.tipo === 'janela'), ry = giro(W.n); if (js.length) K.linha('moldura', { lados: [k], y: js[0].y0 - 0.36, h: 0.15, sai: 0.08 });
      const us = [-1, 1].map(s => s * (W.len / 2 - 0.30)), m = js.map(v => (v.u0 + v.u1) / 2); for (let i = 0; i + 1 < m.length; i++) us.push((m[i] + m[i + 1]) / 2);
      if (!longe) for (const u of us) { K.modelo('coluna-fuste', { p: ponto(W, u, 1.44, 0.01), ry, k: [0.78, hA - 0.30 - 1.44, 0.38], corte: 'olho', lod: 1 }); K.linha('moldura', { lados: [k], de: u - 0.32, ate: u + 0.32, y: 1.33, h: 0.16, sai: 0.17 }); K.linha('ovos', { lados: [k], de: u - 0.32, ate: u + 0.32, y: hA - 0.32, h: 0.15, sai: 0.17 }); K.linha('meandro', { lados: [k], de: u - 0.30, ate: u + 0.30, y: hA - 0.17, h: 0.17, sai: 0.15 }); }
      for (const v of js) { const w = 0.20, u = (v.u0 + v.u1) / 2, h = v.y1 - v.y0; K.moldura(k, v, { trim: 'batente', w, sai: 0.11 }); if (longe) continue; K.linha('denticulo', { lados: [k], de: v.u0 - w, ate: v.u1 + w, y: v.y1 + w - 0.01, h: 0.09, sai: 0.12 });
        const q = { tile: 'bloco', cor: BRONZE }, d = -0.05; for (const x of [-1 / 6, 1 / 6]) K.trave(ponto(W, u + x * (v.u1 - v.u0), v.y0, d), ponto(W, u + x * (v.u1 - v.u0), v.y1, d), [0.035, 0.035], q); for (let i = 1; i < 4; i++) K.trave(ponto(W, v.u0, v.y0 + h * i / 4, d), ponto(W, v.u1, v.y0 + h * i / 4, d), [0.03, 0.03], q); }
    }

    // ---- the porch's wall: the slabs, the marble, a picture in its frame between each two doors, the meander and the eggs under the ceiling
    { const k = 'cela-frente', ps = V.vaos.filter(v => v.tipo === 'porta'), wB = v => (v.u1 - v.u0) * (v.u1 - v.u0 > 1.7 ? 0.15 : 0.18), yM = alto - 0.46; K.parede(k, { de: 0.20, ate: 1.20, tile: 'ortostato', sai: 0.05, corte: 'trama' }); K.parede(k, { de: 1.30, ate: yM + 0.04, tile: 'bloco', sai: 0.02, corte: 'trama' });
      K.linha('meandro', { lados: [k], y: yM, h: 0.30, sai: 0.04, corte: 'trama' }); K.linha('ovos', { lados: [k], y: yM + 0.30, h: 0.14, perfil: longe ? undefined : 'cornija', sai: 0.09, corte: 'trama' });
      for (const v of ps) { const w = wB(v), y1 = v.y1 + w; K.moldura(k, v, { trim: 'batente', w, sai: 0.12, corte: 'trama' }); K.linha('denticulo', { lados: [k], de: v.u0 - w, ate: v.u1 + w, y: y1, h: 0.10, sai: 0.13, corte: 'trama' }); K.linha('cornija', { lados: [k], de: v.u0 - w - 0.08, ate: v.u1 + w + 0.08, y: y1 + 0.10, h: v.u1 - v.u0 > 1.7 ? 0.24 : 0.20, perfil: longe ? undefined : 'cornija', sai: 0.20, corte: 'trama' }); }
      const nomes = ['painel-sabios', 'painel-mapa'].map((n, i) => (K.tem('mural', n) ? n : ['mar', 'painel-trono'].find((m, j) => j >= i && K.tem('mural', m)) || 'painel-trono')); let i = 0;
      for (let j = 0; j + 1 < ps.length; j++) { const a = ps[j].u1 + wB(ps[j]) + 0.36, b = ps[j + 1].u0 - wB(ps[j + 1]) - 0.36, h = Math.min(yM - 0.26 - 1.62, (b - a) / 1.5), w = Math.min(b - a, h * 1.5), c = (a + b) / 2; if (w > 1.4) quadro(K, k, c - w / 2, c + w / 2, 1.62, 1.62 + h, nomes[i++ % 2]); }
      for (const p of F.portais) K.fecha([p.x, p.y, p.z], giro(p.n), p.w, p.h, { lod: longe || p.w < 1.7 ? 1 : 0 }); const p = F.portais.reduce((a, q) => (q.w > a.w ? q : a), F.portais[0]); if (p) for (const s of [-1, 1]) K.modelo('console', { p: [p.x + s * (p.w / 2 + p.w * 0.15 + 0.08), p.y + p.h - 0.06, p.z + 0.11], ry: 0, k: 0.92, corte: 'trama', lod }); }

    // ---- over the walk: the inner face of the beam on the columns, the coffers
    { const w = 0.62; K.bloco([E.x0, ya, E.z1 - w, E.x1, teto, E.z1], { trim: 'arquitrave', base: 'liso', faces: 'zy' }); for (const s of [-1, 1]) K.bloco(s < 0 ? [E.x0, ya, zW, E.x0 + w * 0.8, teto, E.z1 - w] : [E.x1 - w * 0.8, ya, zW, E.x1, teto, E.z1 - w], { trim: 'arquitrave', base: 'liso', faces: s < 0 ? 'Xy' : 'xy' });
      const r = [E.x0 + w * 0.8, zW, E.x1 - w * 0.8, E.z1 - w]; if (longe || !K.caixoes({ r, y: teto + 0.22, fundo: 0.22, desce: 0, corte: 'trama' })) K.bloco([r[0], teto, r[1], r[2], teto + 0.04, r[3]], { tile: 'caixao', faces: 'y' }); }

    // ---- the columns
    for (const c of F.colunas) jonica(K, c.x, c.y + 0.055, c.z, c.h - 0.055, c.r / 0.355, longe, longe || Math.abs(c.x) > 3.6 ? 1 : 0);

    // ---- over them, right round: the architrave, the procession, the dentils, the cornice
    const volta = (h, d) => [[E.x0 - d, h, E.z1 + d], [E.x1 + d, h, E.z1 + d], [E.x1 + d, h, E.z0 - d], [E.x0 - d, h, E.z0 - d]]; K.bloco([E.x0, ya, E.z0, E.x1, yf, E.z1], { trim: 'arquitrave', faces: 'xXzZ' }); if (!longe) K.varre([[0, -0.08], [0.03, -0.08], [0.06, -0.01], [0, -0.01]], volta(yf, 0), { trim: 'ovos', fechado: true, corte: 'trama' });
    { const sab = K.tem('trim', 'friso-saber'), A = sab ? ['friso-saber', 'friso-saber-2'] : ['friso', 'friso-2'], TT = G.Nobre3D.trim(F.povo, A[0]), h = yc - yf, le = TT ? TT.len * h / TT.h : 3; // (the strip goes on round the corners: each face takes it up where the last one left it)
      const f = 0.02, S0 = [[[E.x0 + f, E.z1 - f], [E.x1 - f, E.z1 - f]], [[E.x1 - f, E.z1 - f], [E.x1 - f, E.z0 + f]], [[E.x1 - f, E.z0 + f], [E.x0 + f, E.z0 + f]], [[E.x0 + f, E.z0 + f], [E.x0 + f, E.z1 - f]]]; const tot = S0.reduce((a, [p, q]) => a + Math.hypot(q[0] - p[0], q[1] - p[1]), 0), n = Math.max(2, Math.round(tot / le / 2) * 2), passo = tot / n; let s = 0;
      for (const [p, q] of S0) { const D = Math.hypot(q[0] - p[0], q[1] - p[1]); let t = 0; while (t < D - 1e-4) { const i = Math.floor((s + t) / passo + 1e-6), e = Math.min(D, (i + 1) * passo - s), a0 = (s + t) / passo - i, a1 = (s + e) / passo - i, t0 = t, nome = K.tem('trim', A[i % 2]) ? A[i % 2] : A[0], Tn = G.Nobre3D.trim(F.povo, nome); if (e - t < 0.004) break;
          K.superficie({ trim: nome, corte: 'trama', nu: 1, nv: 1, f: (u, v) => { const r = (t0 + (e - t0) * u) / D; return [p[0] + (q[0] - p[0]) * r, yf + h * v, p[1] + (q[1] - p[1]) * r]; }, uv: Tn ? (u, v) => [a0 + (a1 - a0) * u, Tn.v[0] + (Tn.v[1] - Tn.v[0]) * (0.004 + 0.992 * v)] : undefined }); t = e; } s += D; } }
    { const h = yt - yc; K.varre([[-0.02, 0], [0.05, 0], [0.05, h * 0.06], [0.13, h * 0.06], [0.13, h * 0.42], [0.02, h * 0.42]], volta(yc, -0.02), { trim: 'denticulo', fechado: true, corte: 'trama' }); K.varre([[0, h * 0.40], [0.16, h * 0.40], [0.34, h * 0.50], [0.36, h * 0.74], [0.42, h * 0.94], [0.42, h], [-0.02, h]], volta(yc, -0.02), { trim: 'gola', fechado: true, corte: 'trama' }); }

    // ---- the roof of fired tiles along the street, its two gables at the sides, an owl at each end of the ridge
    g.telhado(F, K, Object.assign({}, T, { ov: 0.44 }), { ponta: 0.30 }); for (const q of F.empenas) g.empena(F, K, q, { campo: 'bloco', escudo: 1.05, sai: 0.40, alto: 0.24, ov: 0.12, palma: 0.80, fino: !longe });
    const cor = K.tem('modelo', 'coruja') ? 'coruja' : null; if (cor && !longe) for (const s of [-1, 1]) K.modelo(cor, { p: [s * (T.x1 + 0.02), T.y1 + 0.16, (T.z0 + T.z1) / 2], ry: s * 0.5, k: 1.05, corte: 'trama', lod: 1 });

    // ---- the yard's wall: panels between piers, a coping of eggs
    for (const q of F.parapeitos) g.muro(F, K, q);

    // ---- the olives (the world's) in their rings of marble; the pedestal, on it a votive column and the owl of ivory
    for (const it of F.itens) {
      if (it.kind === 'oliveira') { const r = 0.34; K.torno([[r, 0], [r, 0.06], [r - 0.03, 0.10], [r - 0.03, 0.30], [r + 0.01, 0.34], [r + 0.01, 0.40], [r - 0.10, 0.40], [r - 0.10, 0.30], [0.02, 0.30]], { p: [it.x, y, it.z], tile: 'liso', n: longe ? 12 : 26 }); }
      else if (it.kind === 'estatua') { const b = F.els.find(q => q.id === it.ids[0]), e = F.els.find(q => q.id === it.ids[1]); if (!b || b.k !== 'bloco') continue; K.toma(b); const q = (a, y0, y1, o) => K.bloco([b.x0 - a, y0, b.z0 - a, b.x1 + a, y1, b.z1 + a], o); q(0.05, b.y0, b.y0 + 0.13, { trim: 'rodape', topo: 'liso' }); q(-0.02, b.y0 + 0.13, b.y1 - 0.14, { tile: 'liso', faces: 'xXzZ' }); q(0.05, b.y1 - 0.14, b.y1, { trim: 'moldura', topo: 'liso', base: 'liso', faces: 'xXzZYy' });
        if (e && K.tem('modelo', 'coluna-capitel')) { K.toma(e); const k = 0.62, he = 0.86, y1 = e.y1 - he, bx = 0.26; jonica(K, it.x, b.y1, it.z, y1 - 0.08 - b.y1, k, longe, 1); K.bloco([it.x - bx, y1 - 0.08, it.z - bx, it.x + bx, y1, it.z + bx], { trim: 'moldura', topo: 'liso', base: 'liso', faces: 'xXzZyY' });
          if (cor) K.modelo(cor, { p: [it.x, y1, it.z], ry: 0, k: he / 0.72, corte: 'trama', lod }); else K.modelo('estatua', { p: [it.x, y1, it.z], ry: 0, k: he / 1.88, corte: 'trama', lod: 1 }); } } }
  }
  Sa.estilo('grego', { saber });
})(window.G);
