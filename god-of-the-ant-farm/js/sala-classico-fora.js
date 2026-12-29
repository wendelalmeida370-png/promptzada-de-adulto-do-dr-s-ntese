'use strict';
// ============================================================
//  The first cities' palace seen from the street — «o salão do
//  grifo» (planos/vitrine.md §9): the recipe `fora`
//  (js/fachada3d.js). Terraces crowned with horns of stone over a
//  row of beam ends; walls of lime between piers, on slabs of
//  gypsum over the dark blocks of the terrace; red columns that
//  widen upward, under black cushions; over the porch the two
//  griffins at their column; beside the flight the two winged bulls
//  and the bowls of fire; in the court the shields, the jars, the
//  basin; on the roof the lantern of the hearth, a small porch of
//  its own. The pieces: js/nobre-classico-3.js, made by
//  arte/nobre/povos/classico_fora.py (and, when they are there, the
//  hall's column and its great jar). F.longe: the same things
//  taken, fewer triangles. Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const PI = Math.PI, VERM = '#a63a2a', OCRE = '#d9a441', PRETO = '#26211e', AZUL = '#2e6c8e', CREME = '#fff8ea', ROSA = '#d49a82', TERRA = '#c9a27c', BRONZE = '#8a5c2c', ESCURO = '#15161b', LENHO = '#6a3324', DEGRAU = '#cdbb9f'; // (the treads: gypsum many feet have walked on — new white over the dark blocks reads as stripes)
  const GR = { w: 5.1, h: 3.0 }; // (the griffins' stone, its picture's metres; its outline as arte/nobre/povos/classico_fora.py cuts it)
  const fronte = x => { const t = Math.max(0, Math.min(1, (Math.abs(x) - 0.42) / (GR.w / 2 - 0.52))), X = [0, 0.25, 0.5, 0.75, 0.97, 1], Y = [3.0, 2.64, 2.12, 1.46, 0.62, 0.36]; let i = 0; while (i < 4 && t > X[i + 1]) i++; return Y[i] + (Y[i + 1] - Y[i]) * (t - X[i]) / (X[i + 1] - X[i]); };
  // (a place on a face: along it, its height from the face's foot, out from it)
  const ponto = (V, u, y, d) => [V.o[0] + V.u[0] * u + V.n[0] * d, V.y + y, V.o[1] + V.u[1] * u + V.n[1] * d], vira = V => Math.atan2(V.n[0], V.n[1]);

  // the column that widens upward: the hall's own where its pieces are there (in their second level: a front has a dozen and more); else a disc of gypsum, the red shaft between its fillets, the
  // black cushion between two rings, the blue slab. c: { x, z }, from y0 to y1, r at the head
  function coluna(K, c, y0, y1, r, o) {
    o = o || {}; const k = r / 0.45, n = o.n || 28, h = y1 - y0, hb = 0.20 * k, hc = 0.72 * k, at = y => [c.x, y, c.z], L = q => q.map(p => [p[0] * k, p[1] * k]); const T = K.tem;
    if (!o.curta && !o.longe && T('modelo', 'coluna-fuste') && T('modelo', 'coluna-capitel') && T('modelo', 'coluna-base')) { K.modelo('coluna-base', { p: at(y0), k, corte: 'trama', lod: 1 }); K.modelo('coluna-fuste', { p: at(y0 + hb), k: [k, (h - hb - 0.75 * k), k], corte: 'trama', lod: 1 }); K.modelo('coluna-capitel', { p: at(y1 - 0.75 * k), k, corte: 'trama', lod: 1 }); return; }
    if (o.longe) { const H = h - 0.86 * k; K.torno(L([[0.56, 0], [0.56, 0.16], [0.36, 0.18]]), { p: at(y0), tile: 'gesso-fora', n }); K.torno([[0.36 * k, 0], [0.45 * k, H]], { p: at(y0 + 0.16 * k), tile: 'reboco-fora', cor: VERM, n }); const yc = y1 - 0.72 * k; K.torno(L([[0.45, 0], [0.62, 0.12], [0.64, 0.28], [0.46, 0.44]]), { p: at(yc), tile: 'reboco-fora', cor: PRETO, n }); K.bloco([c.x - 0.62 * k, yc + 0.44 * k, c.z - 0.62 * k, c.x + 0.62 * k, y1, c.z + 0.62 * k], { tile: 'reboco-fora', cor: AZUL, faces: 'xXzZy' }); return; }
    K.torno(L([[0.56, 0], [0.58, 0.03], [0.58, 0.13], [0.55, 0.17], [0.30, 0.20]]), { p: at(y0), tile: 'gesso-fora', n });
    const H = h - hb - hc, f = t => 0.355 + 0.095 * t; const fuste = (a, b, cor, sai) => K.torno([[f(a) * k + sai, H * a], [f((a + b) / 2) * k + sai * 1.02, H * (a + b) / 2], [f(b) * k + sai, H * b]], { p: at(y0 + hb), tile: 'reboco-fora', cor, n });
    if (o.curta) fuste(0, 1, VERM, 0); else { fuste(0, 0.075, PRETO, 0.004); fuste(0.070, 0.082, OCRE, 0.012); fuste(0.08, 0.955, VERM, 0); fuste(0.95, 0.966, OCRE, 0.012); fuste(0.964, 1, PRETO, 0.004); }
    const yc = y1 - hc; K.torno(L([[0.44, 0], [0.50, 0.015], [0.52, 0.05], [0.50, 0.085], [0.44, 0.10]]), { p: at(yc), tile: 'reboco-fora', cor: OCRE, n }); K.torno(L([[0.43, 0.09], [0.54, 0.115], [0.615, 0.17], [0.645, 0.24], [0.635, 0.31], [0.58, 0.375], [0.46, 0.41]]), { p: at(yc), tile: 'reboco-fora', cor: PRETO, n }); K.torno(L([[0.44, 0.395], [0.52, 0.41], [0.54, 0.445], [0.52, 0.48], [0.42, 0.495]]), { p: at(yc), tile: 'reboco-fora', cor: OCRE, n });
    const a = 0.60 * k; K.bloco([c.x - a, yc + 0.48 * k, c.z - a, c.x + a, yc + 0.60 * k, c.z + a], { tile: 'reboco-fora', cor: AZUL, faces: 'xXzZyY' }); K.bloco([c.x - a - 0.04 * k, yc + 0.595 * k, c.z - a - 0.04 * k, c.x + a + 0.04 * k, yc + 0.72 * k, c.z + a + 0.04 * k], { tile: 'reboco-fora', cor: CREME, faces: 'xXzZyY' });
  }

  // a terrace: the trodden clay between its walls, holes left where the building has them (buraco: [x0, z0, x1, z1])
  function terraco(K, r, y, buraco, q) {
    const [x0, z0, x1, z1] = r, m = Object.assign({ tile: 'reboco-fora', cor: TERRA, faces: 'Y' }, q); const p = (a, b, c, d) => { if (c - a > 0.02 && d - b > 0.02) K.bloco([a, y - 0.1, b, c, y, d], m); };
    if (!buraco) return p(x0, z0, x1, z1); const [a, b, c, d] = buraco; p(x0, z0, x1, b); p(x0, d, x1, z1); p(x0, b, a, d); p(c, b, x1, d);
  }

  // the horns along an edge: from a to b ([x, z]), their faces to ry, about `passo` apart
  function chifres(K, a, b, y, ry, o) {
    o = o || {}; const L = Math.hypot(b[0] - a[0], b[1] - a[1]), k = o.k || 0.8, n = Math.max(1, Math.round((L - (o.folga || 0)) / ((o.passo || 1.9)))); for (let i = 0; i < n; i++) { const t = ((o.folga || 0) / 2 + (L - (o.folga || 0)) * (i + 0.5) / n) / L; K.modelo('chifres', { p: [a[0] + (b[0] - a[0]) * t, y, a[1] + (b[1] - a[1]) * t], ry, k: [k, k, k * 1.05], corte: 'trama', lod: o.lod }); }
  }

  function fora(F, K) {
    const vasto = F.tipo !== 'palacio', colosso = F.tipo === 'palacio_colossal', longe = F.longe, lod = longe ? 1 : 0, H = F.H, T = K.tem;
    K.toma(F.roupa); K.toma(F.degraus); K.toma(F.cornijas); K.toma(F.portais); K.toma(F.telhados); K.toma(F.entablamentos); K.toma(F.parapeitos); if (F.frontao) K.toma(F.frontao); for (const e of F.els) if (e.k === 'disco') K.toma(e);
    const faces = [...F.corpo, ...F.patio], nobre = k => k.startsWith('frente') || k.startsWith('patio'), topo = H + 0.70, base = (F.lados[F.corpo[0]] || { y: 1.5 }).y, yT = base + topo; // (topo: the terrace's floor over the walls)
    // (a section that comes back to the wall tells no height of the picture there: the picture's length is its face's alone, and a disc stays round)
    const solta = q => (q && q.perfil && q.perfil.length > 3 ? Object.assign({}, q, { perfil: q.perfil.map((p, i, A) => ((!i && p[0] < A[1][0]) || (i === A.length - 1 && p[0] < A[i - 1][0]) ? [p[0], p[1]] : p)) }) : q), linha = (t, q) => K.linha(t, solta(q));
    const livre = (V, a, b, y0, y1, g) => V.vaos.every(v => b < v.u0 - g || a > v.u1 + g || y1 < v.y0 - g || y0 > v.y1 + g);
    const caixa = (x, z, w, d, y0, y1, q) => K.bloco([x - w, y0, z - d, x + w, y1, z + d], q);

    // ---- the terrace the house stands on: dark blocks, a ledge of gypsum
    { const h = (F.lados[F.podio[0]] || { h: 1.5 }).h; for (const k of F.podio) K.parede(k, { de: 0.16, ate: h - 0.14, tile: 'pedra-fora', sai: 0.03 }); linha('viga-fora', { lados: F.podio, y: 0, h: 0.18, cor: '#6d665f', perfil: longe ? [[0.13, 0, 0.004], [0.13, 0.17, 0.7], [0, 0.18, 1]] : [[0.13, 0, 0.004], [0.13, 0.12, 0.6], [0.06, 0.18, 0.996], [0, 0.18, 1]] });
      if (T('trim', 'rodape-fora')) linha('rodape-fora', { lados: F.podio, y: h - 0.17, h: 0.17, perfil: longe ? [[0, 0, 0.14], [0.11, 0.01, 0.20], [0.11, 0.17, 0.70], [0, 0.17, 0.79]] : [[0, 0, 0.14], [0.09, 0.012, 0.18], [0.11, 0.03, 0.22], [0.11, 0.15, 0.70], [0.09, 0.17, 0.78], [0, 0.17, 0.79]] }); }

    // ---- the walls: the slabs of gypsum, lime between the piers, the spirals, the beam ends, the cornice, the parapet
    const yD = 1.10, yE = H - 0.94, yV = yE + 0.60, yC = yV + 0.56, yM = 4.62, p1 = topo + 0.42;
    linha('rodape-fora', { lados: faces, y: 0, h: yD, sai: 0.10 });
    for (const k of faces) K.parede(k, { de: yD - 0.02, ate: yE + 0.03, tile: 'reboco-fora', cor: k.startsWith('patio') ? CREME : ROSA, sai: 0.02 });
    // (the court is the house's garden: the hills of colour with their lilies go round it, from the slabs to the first beam — seen through the porch)
    const horto = !longe && T('tile', 'jardim'); if (horto) for (const k of F.patio) K.parede(k, { de: yD - 0.01, ate: yM + 0.02, tile: 'jardim', sai: 0.035 });
    linha('espiral-fora', { lados: faces, y: yE, h: 0.62, sai: 0.10, vaos: false });
    linha('vigas-fora', { lados: faces, y: yV, h: 0.56, vaos: false, perfil: longe ? [[0.24, 0, 0.004], [0.24, 0.56, 0.996], [0.10, 0.56, 1]] : [[0.10, 0, 0.002], [0.24, 0, 0.004], [0.24, 0.083, 0.148], [0.215, 0.090, 0.160], [0.215, 0.470, 0.840], [0.24, 0.477, 0.852], [0.24, 0.56, 0.996], [0, 0.56, 1]] });
    linha('viga-fora', { lados: faces, y: yC - 0.01, h: p1 - 0.40 - yC, vaos: false, perfil: [[0.15, 0, 0.02], [0.15, p1 - 0.40 - yC, 0.98]] });
    linha('meias-fora', { lados: faces, y: p1 - 0.42, h: 0.30, vaos: false, perfil: longe ? [[0.15, 0, 0.002], [0.33, 0, 0.004], [0.38, 0.30, 0.996], [0, 0.30, 1]] : [[0.15, 0, 0.002], [0.33, 0, 0.004], [0.33, 0.225, 0.745], [0.38, 0.232, 0.77], [0.38, 0.30, 0.996], [0, 0.30, 1]] });
    linha('rodape-fora', { lados: faces, y: p1 - 0.12, h: 0.12, vaos: false, perfil: longe ? [[0.30, 0, 0.16], [0.43, 0, 0.20], [0.43, 0.12, 0.52], [-0.24, 0.12, 0.78]] : [[0.10, 0, 0.16], [0.43, 0, 0.20], [0.43, 0.10, 0.52], [0.41, 0.12, 0.58], [-0.24, 0.12, 0.78], [-0.24, -0.45, 0.24]] });
    const nobres = faces.filter(nobre), meio = !(colosso && longe); if (meio) linha('vigas-fora', { lados: nobres, y: yM, h: 0.46, perfil: longe ? undefined : [[0.02, 0, 0.002], [0.15, 0, 0.004], [0.15, 0.068, 0.148], [0.12, 0.071, 0.154], [0.12, 0.389, 0.846], [0.15, 0.392, 0.852], [0.15, 0.46, 0.996], [0, 0.46, 1]], sai: 0.13 });

    // (the piers: at the corners and where the wall stands plain between its openings; a hand of lime out of the wall)
    const onde = {}; for (const k of faces) { const V = F.lados[k]; if (V.len < 3) continue; const w = V.len < 6 ? 0.56 : 0.78, us = [-V.len / 2 + w / 2, V.len / 2 - w / 2]; const cs = V.vaos.filter(v => v.visto !== false || v.rua).map(v => (v.u0 + v.u1) / 2).sort((a, b) => a - b).filter((u, i, A) => !i || u - A[i - 1] > 0.8);
      for (let i = 0; i + 1 < cs.length; i++) { const d = cs[i + 1] - cs[i], m = Math.max(2, Math.round(d / 3.4)); for (let j = 1; j < (d < 5.4 ? 2 : m); j++) us.push(cs[i] + d * j / (d < 5.4 ? 2 : m)); }
      onde[k] = us.filter(u => livre(V, u - w / 2, u + w / 2, 0, H, 0.30)).map(u => [u - w / 2, u + w / 2]); if (longe && (vasto || !nobre(k))) continue;
      for (const [a, b] of onde[k]) { K.parede(k, { de: horto && k.startsWith('patio') ? yM + 0.44 : yD, ate: yE + 0.02, u0: a, u1: b, tile: 'reboco-fora', cor: CREME, sai: 0.13 }); if (!longe && !colosso) { linha('viga-fora', { lados: [k], de: a - 0.03, ate: b + 0.03, y: yE - 0.16, h: 0.17, sai: 0.17 }); const u = (a + b) / 2, q = !(k.startsWith('patio') || vasto) || k === 'patio-fundo'; if (T('modelo', 'cabeca-boi') && q) K.modelo('cabeca-boi', { p: ponto(V, u, yE - 1.26, 0.13), ry: vira(V), k: Math.min(0.80, (b - a) * 1.25), corte: 'trama', lod: k.startsWith('frente') ? 0 : 1 }); } } }

    // (the openings: the frame of rosettes, the sill, the bars of red timber)
    for (const k of faces) { const V = F.lados[k]; for (const v of V.vaos) { if (v.pintada) K.toma(v); const pobre = longe && vasto && !nobre(k), porta = v.tipo === 'porta', grande = porta && v.u1 - v.u0 > 2, w = grande ? 0.42 : 0.28, sai = grande ? 0.24 : 0.17, h = v.y1 - v.y0, u = (v.u0 + v.u1) / 2, W = v.u1 - v.u0;
      // (a court's opening is only painted till one is inside: the kit lines none of those, and from the room the frame's lip, seventeen centimetres of it, was a hair of its picture drawn out in streaks — L-2691o)
      const tres = longe || (vasto && !grande && !nobre(k)), forra = v.pintada && !tres, corte = [[0, -0.006, 0.004], [sai, 0, 0.02], [sai, w * 0.145, 0.146], [sai - 0.03, w * 0.150, 0.152], [sai - 0.03, w * 0.85, 0.848], [sai, w * 0.855, 0.854], [sai, w, 0.99], [0, w, 1]];
      if (!pobre && !(longe && colosso && !porta)) { K.moldura(k, v, { trim: 'rosas-fora', w, sai, perfil: tres ? [[sai, 0, 0.02], [sai, w, 0.99], [0, w, 1]] : forra ? corte.slice(1) : corte }); if (forra) K.ombreira(k, v, { tile: 'reboco-fora', cor: CREME, fundo: 0 }); }
      if (!porta && v.y0 > 0.5 && (!longe || (nobre(k) && !vasto))) linha('rodape-fora', { lados: [k], de: v.u0 - w - 0.06, ate: v.u1 + w + 0.06, y: v.y0 - w - 0.10, h: 0.12, perfil: [[0, 0, 0.2], [0.24, 0, 0.24], [0.24, 0.10, 0.52], [0.22, 0.12, 0.58], [0, 0.12, 0.7]] });
      // (a court's opening that is only there with the inside drawn: till then its leaf, or the dark behind its bars)
      if (v.visto === false && porta && (longe || vasto)) K.folhas.superficie({ tile: 'reboco-fora', cor: LENHO, nu: 1, nv: 1, f: (a, c) => ponto(V, v.u0 + W * a, v.y0 + h * c, 0.03), uv: (a, c) => [a, c] }); else if (v.visto === false && porta) K.fecha(ponto(V, u, v.y0, 0), vira(V), W, h, { lod: 1 });
      if (v.pintada && !porta) K.folhas.superficie({ tile: 'reboco-fora', cor: ESCURO, nu: 1, nv: 1, f: (a, c) => ponto(V, v.u0 + W * a, v.y0 + h * c, 0.012), uv: (a, c) => [a, c] });
      if (v.tipo === 'janela' && !longe) { const d = v.pintada ? 0.045 : -0.05, q = { trim: 'viga-fora' }; K.trave(ponto(V, u, v.y0, d), ponto(V, u, v.y1, d), [0.11, 0.09], q); if (!(vasto && !nobre(k))) { const n = h > 4 ? 3 : 2; for (let i = 1; i < n; i++) K.trave(ponto(V, v.u0, v.y0 + h * i / n, d - 0.01), ponto(V, v.u1, v.y0 + h * i / n, d - 0.01), [0.10, 0.08], q); if (!vasto && nobre(k)) for (const g of [-1, 1]) for (let i = 1; i < 4; i++) K.trave(ponto(V, u + g * W / 2 * i / 4, v.y0, d - 0.02), ponto(V, u + g * W / 2 * i / 4, v.y1, d - 0.02), [0.035, 0.035], q); } } } }

    // (under a window that comes down into the dado: a low slab of its own)
    for (const k of faces) for (const v of F.lados[k].vaos) if (v.tipo !== 'porta' && v.y0 > 0.7 && v.y0 - 0.30 < yD) linha('rodape-fora', { lados: [k], de: v.u0 - 0.28, ate: v.u1 + 0.28, y: 0, h: v.y0 - 0.37, sai: 0.10 });

    // (the shields on the court's wall, either side of the door)
    { const V = F.lados.fundo; if (V && !longe && T('modelo', 'escudo-fora') && livre(V, -0.9, 0.9, 1.4, 5.4, 0.25)) K.modelo('escudo-fora', { p: ponto(V, 0, 2.55, 0.02), ry: vira(V), k: 1.6, corte: 'trama', lod }); } // (the back's blank bay)
    if (T('modelo', 'escudo-fora') && !(longe && vasto)) for (const k of F.patio) { const V = F.lados[k]; if (k !== 'patio-fundo') continue; const us = [...new Set([-V.len / 2, V.len / 2, ...V.vaos.filter(v => v.y0 < 3.4).flatMap(v => [v.u0 - 0.40, v.u1 + 0.40])])].sort((a, b) => a - b); for (let i = 0; i + 1 < us.length; i++) { const a = us[i], b = us[i + 1], u = (a + b) / 2; if (b - a < 1.2 || b - a > 4 || !livre(V, u - 0.55, u + 0.55, 1.4, 3.7, 0.25)) continue; K.modelo('escudo-fora', { p: ponto(V, u, 1.62, 0.045), ry: vira(V), k: Math.min(1.5, (b - a) / 1.25), corte: 'trama', lod }); } }

    // ---- the terraces and their horns
    const M = F.telhados.find(t => t.ao === 'x'), la = F.els.filter(e => e.e && e.e.lanterna), oco = la.find(e => e.e.oco), cx = oco ? (oco.x0 + oco.x1) / 2 : 0, cz = oco ? (oco.z0 + oco.z1) / 2 : 0, rO = oco ? (oco.x1 - oco.x0) / 2 - (oco.e.oco || 0.24) : 0;
    for (const t of F.telhados) { const dono = oco && cx > t.x0 && cx < t.x1 && cz > t.z0 && cz < t.z1; terraco(K, [t.x0, t.z0, t.x1, t.z1], yT + 0.04, dono ? [cx - rO, cz - rO, cx + rO, cz + rO] : null); }
    if (T('modelo', 'chifres')) for (const k of faces) { const V = F.lados[k]; if (V.len < 3 || (longe && vasto && !(!colosso && nobre(k)))) continue; const f = k.startsWith('frente'), a = ponto(V, -V.len / 2, 0, 0.02), b = ponto(V, V.len / 2, 0, 0.02); chifres(K, [a[0], a[2]], [b[0], b[2]], base + topo + 0.41, vira(V), { k: f ? 0.95 : 0.82, passo: f ? (longe && vasto ? 2.6 : 1.55) : vasto ? (longe ? 4.4 : 3.2) : 2.35, folga: f ? 0.2 : 0.9, lod: f && !longe && !colosso ? 0 : 1 }); }

    // (the upper storey round the hearth's shaft, and the lantern over it: four red columns a side, a flat roof with its beam ends, its horns)
    if (oco) { for (const e of la) K.toma(e); const bx = Math.min(5.2, (M ? (M.x1 - M.x0) / 2 : 9) - 1), bz = Math.min(3.0, M ? Math.min(cz - M.z0, M.z1 - cz) - 0.9 : 3), y0 = yT, y1 = oco.y0 + 0.30, y2 = oco.y1, r = [cx - bx, cz - bz, cx + bx, cz + bz], w = (a, b, q) => K.bloco([r[0] - a, b, r[1] - a, r[2] + a, q.y, r[3] + a], q);
      w(0, y0 - 0.02, { y: y1, tile: 'reboco-fora', cor: ROSA, faces: 'xXzZ' }); w(0.03, y0, { y: y0 + 0.22, trim: 'viga-fora', faces: 'xXzZ' }); w(0.10, y1 - 0.62, { y: y1 - 0.10, trim: 'vigas-fora', faces: 'xXzZy', base: 'reboco-fora' }); w(0.20, y1 - 0.11, { y: y1 + 0.14, trim: 'meias-fora', faces: 'xXzZy', base: 'reboco-fora' }); terraco(K, [r[0] - 0.2, r[1] - 0.2, r[2] + 0.2, r[3] + 0.2], y1 + 0.14, [cx - rO, cz - rO, cx + rO, cz + rO]);
      if (T('modelo', 'chifres')) for (const [a, b, ry] of [[[r[0], r[3]], [r[2], r[3]], 0], [[r[0], r[1]], [r[2], r[1]], PI], [[r[2], r[1]], [r[2], r[3]], PI / 2], [[r[0], r[1]], [r[0], r[3]], -PI / 2]]) chifres(K, a, b, y1 + 0.13, ry, { k: 0.72, passo: longe ? 3.4 : 2.0, folga: 0.5, lod: 1 });
      // (the curb: four walls round the shaft, faced within and without; the sill of gypsum)
      const t = 0.24, R = rO + t, cb = (a, b, c, d) => K.bloco([cx + a, y0, cz + b, cx + c, y2, cz + d], { tile: 'reboco-fora', cor: VERM, faces: 'xXzZ' }); cb(-R, rO, R, R); cb(-R, -R, R, -rO); cb(-R, -rO, -rO, rO); cb(rO, -rO, R, rO); if (!longe) K.bloco([cx - R - 0.012, y2 - 0.62, cz - R - 0.012, cx + R + 0.012, y2 - 0.12, cz + R + 0.012], { trim: 'espiral-fora', faces: 'xXzZ' });
      for (const [a, b, c, d] of [[-R - 0.07, rO - 0.02, R + 0.07, R + 0.07], [-R - 0.07, -R - 0.07, R + 0.07, -rO + 0.02], [-R - 0.07, -rO, -rO + 0.02, rO], [rO - 0.02, -rO, R + 0.07, rO]]) K.bloco([cx + a, y2 - 0.12, cz + b, cx + c, y2 + 0.02, cz + d], { tile: 'gesso-fora', faces: 'xXzZyY' });
      const tampaL = la.find(e => e.y0 > y2 + 0.5 && e.k === 'bloco') || { y0: y2 + 1.7 }, yc = tampaL.y0, p = rO + t / 2; const cs = [[-1, -1], [1, -1], [-1, 1], [1, 1], [0, -1], [0, 1], [-1, 0], [1, 0]]; for (const [a, b] of cs) coluna(K, { x: cx + a * p, z: cz + b * p }, y2 + 0.02, yc, 0.15, { n: longe ? 6 : 12, curta: 1, longe });
      const q = R + 0.12, ql = (m, a, b, o) => K.bloco([cx - m, a, cz - m, cx + m, b, cz + m], o); ql(q, yc, yc + 0.36, { trim: 'vigas-fora', base: { tile: 'reboco-fora' }, faces: 'xXzZy' }); ql(q + 0.12, yc + 0.35, yc + 0.52, { trim: 'meias-fora', topo: { tile: 'reboco-fora' }, base: { tile: 'reboco-fora' }, faces: 'xXzZyY' });
      if (T('modelo', 'chifres')) for (const [x, z, ry] of [[0, 1, 0], [0, -1, PI], [1, 0, PI / 2], [-1, 0, -PI / 2]]) K.modelo('chifres', { p: [cx + x * q * 0.92, yc + 0.51, cz + z * q * 0.92], ry, k: 0.98, corte: 'trama', lod: 1 }); }

    // ---- the flight, and at its sides the winged bulls on their blocks
    for (const d of F.degraus) { if (!(longe && vasto)) K.bloco([d.x0, 0.01, d.z0 - 0.025, d.x1, d.y - 0.05, d.z1 - 0.035], { tile: 'pedra-fora', faces: 'xXZ' }); K.bloco([d.x0, longe && vasto ? 0.01 : d.y - 0.05, d.z0 - 0.045, d.x1, d.y + 0.012, d.z1], { tile: 'gesso-fora', cor: DEGRAU, faces: longe && vasto ? 'ZY' : 'xXZYy' }); }
    const e = F.escada; if (e) for (const s of [-1, 1]) { const k = 0.95, x = s > 0 ? e.x1 + 0.92 : e.x0 - 0.92, z0 = e.z0 + 0.05, z1 = Math.min(z0 + 2.30, F.D ? F.D / 2 - 0.03 : 1e9), z = (z0 + z1) / 2, yb = 0.52, bl = (a, y0, y1, q) => K.bloco([x - 0.66 - a, y0, z0 - (a > 0 ? 0.02 : 0), x + 0.66 + a, y1, z1 + a], q);
      bl(0.06, 0.01, 0.12, { tile: 'pedra-fora', faces: 'xXZY' }); bl(0, 0.10, yb - 0.07, { trim: 'meias-fora', topo: 'gesso-fora', faces: 'xXZ' }); bl(0.05, yb - 0.08, yb, { tile: 'gesso-fora', faces: 'xXZYy' });
      if (T('modelo', 'estatua-touro')) K.modelo('estatua-touro', { p: [x, yb - 0.01, z], ry: 0, k: [k, k, k * 0.98], corte: 'trama', lod: colosso ? 1 : lod }); }

    // ---- the fires of the door: a bowl of bronze on an altar with hollow sides (the world lights them: K.fogo)
    if (e && K.fogo) for (const s of [-1, 1]) { const x = s > 0 ? e.x1 + 2.85 : e.x0 - 2.85, z = e.z0 + 1.10, n = longe ? 12 : 36; const lado4 = (y0, y1, w0, wm, w1, cor) => { const m = longe ? 3 : 9; for (let i = 0; i < 4; i++) { const a = i * PI / 2, c = Math.cos(a), d = Math.sin(a); K.superficie({ tile: 'gesso-fora', cor, corte: 'trama', nu: 2, nv: m, f: (u, v) => { const t = 2 * v - 1, w = t < 0 ? wm + (w0 - wm) * t * t : wm + (w1 - wm) * t * t, U = (u - 0.5) * 2 * w; return [x + c * U + d * w, y0 + (y1 - y0) * v, z - d * U + c * w]; } }); } };
      caixa(x, z, 0.60, 0.60, 0.01, 0.18, { tile: 'pedra-fora', faces: 'xXzZY' }); caixa(x, z, 0.52, 0.52, 0.18, 0.32, { tile: 'reboco-fora', cor: VERM, faces: 'xXzZY' }); lado4(0.32, 1.28, 0.46, 0.28, 0.46, CREME); caixa(x, z, 0.50, 0.50, 1.28, 1.36, { tile: 'reboco-fora', cor: PRETO, faces: 'xXzZy' }); caixa(x, z, 0.56, 0.56, 1.35, 1.50, { tile: 'gesso-fora', faces: 'xXzZYy' });
      if (!longe && T('modelo', 'medalha')) for (let i = 0; i < 4; i++) { const a = i * PI / 2; K.modelo('medalha', { p: [x + Math.sin(a) * 0.31, 0.57, z + Math.cos(a) * 0.31], ry: a, k: 0.56, corte: 'trama', lod: i === 2 ? 1 : 0 }); }
      if (!longe && F.tem('bronze') && T('modelo', 'braseiro')) { const k = 1.12; K.modelo('braseiro', { p: [x, 1.49, z], k, corte: 'trama', lod: 0 }); K.fogo([x, 1.49 + 1.02 * k, z], { r: 0.30 * k, alto: 0.95 * k }); continue; }
      const m = { p: [x, 0.01, z], tile: 'reboco-fora', n, cor: F.tem('bronze') ? BRONZE : '#5a4a40' }; K.torno([[0.26, 1.49], [0.24, 1.54], [0.15, 1.60], [0.15, 1.66], [0.269, 1.685], [0.403, 1.74], [0.526, 1.83], [0.61, 1.94], [0.655, 2.05], [0.672, 2.12], [0.717, 2.135], [0.734, 2.165], [0.717, 2.195], [0.627, 2.19], [0.58, 2.10], [0.50, 1.99], [0.02, 1.92]], m); K.fogo([x, 2.07, z], { r: 0.34, alto: 1.0 }); }

    // (the great jars before the walls: the hall's, or turned here, a band of spirals round the belly)
    const jarro = (x, y, z, k, l) => { if (T('modelo', 'jarro-chao')) return K.modelo('jarro-chao', { p: [x, y, z], ry: F.dado ? F.dado('jarro' + Math.round(x * 7)) * 6 : 0, k: k * 1.25, corte: 'trama', lod: l }); const m = { p: [x, y, z], n: longe ? 12 : 28 }, t = (q, o) => K.torno(q.map(p => [p[0] * k, p[1] * k]), Object.assign({}, m, o)); t([[0.24, 0], [0.26, 0.03], [0.36, 0.28], [0.45, 0.52]], { tile: 'reboco-fora', cor: '#c98a5e' }); t([[0.45, 0.51], [0.505, 0.68], [0.50, 0.86]], { trim: 'espiral-fora' }); t([[0.50, 0.85], [0.44, 1.02], [0.31, 1.16], [0.24, 1.22], [0.25, 1.28], [0.33, 1.33], [0.33, 1.37], [0.25, 1.37], [0.22, 1.20]], { tile: 'reboco-fora', cor: '#c98a5e' }); };
    if (!(longe && vasto)) for (const k of F.podio) { const V = F.lados[k]; if (!e || V.n[1] < 0.9) continue; for (const s of [-1, 1]) { const x = s > 0 ? e.x1 + 4.55 : e.x0 - 4.55; if (Math.abs(x) < V.len / 2 - 0.6) for (const [dx, kk] of [[0, 1.0], [s * 1.25, 0.82]]) if (Math.abs(x + dx) < V.len / 2 - 0.4) jarro(x + dx, 0.01, V.o[1] + V.n[1] * 0.78, kk, 1); } }

    // ---- the porch: its columns, the beam with the ends of its joists, the horns, the two griffins at their column
    const E = F.entablamentos[0]; for (const c of F.colunas) { K.toma(c); coluna(K, c, c.y, Math.min(c.y + c.h, E ? E.y0 : 1e9), c.r, { n: longe ? (colosso ? 6 : 12) : vasto ? 16 : 30, longe, lod: longe || vasto || c.z < -1 ? 1 : 0 }); }
    for (const q of F.entablamentos) { const y = q.y0, h = q.y1 - y, b = (a, y0, y1, o) => K.bloco([q.x0 - a, y + y0, q.z0 - a, q.x1 + a, y + y1, q.z1 + a], o); b(0, 0, 0.20, { trim: 'viga-fora', base: { tile: 'reboco-fora', cor: AZUL }, faces: 'xXzZy' }); b(0.05, 0.19, 0.68, { trim: 'vigas-fora', base: { tile: 'reboco-fora' }, faces: 'xXzZy' }); b(0.16, 0.67, h, { trim: 'meias-fora', base: { tile: 'reboco-fora', cor: VERM }, topo: { tile: 'reboco-fora', cor: TERRA }, faces: 'xXzZyY' }); }
    if (E) { const L = (E.x1 - E.x0) / 2, xm = (E.x0 + E.x1) / 2, k = Math.min(1.7, Math.max(1.15, L / 5.4)), y = E.y1, zf = E.z1 - 0.10, zb = E.z0 + 0.10, w = GR.w * k, gr = T('modelo', 'relevo-porta');
      if (gr) { K.modelo('relevo-porta', { p: [xm, y, zf - 0.20], ry: 0, k: [k, k, 1.25], corte: 'trama', lod }); if (!(colosso && longe)) K.modelo('relevo-porta', { p: [xm, y, zb + 0.20], ry: PI, k: [k, k, 1], corte: 'trama', lod: 1 });
        const N = longe ? 10 : 30; K.superficie({ tile: 'gesso-fora', corte: 'trama', nu: N, nv: 1, f: (u, v) => { const x = (0.5 - u) * GR.w; return [xm + x * k, y + fronte(x) * k, zb + 0.12 + (zf - zb - 0.24) * v]; } }); for (const s of [-1, 1]) K.bloco([s > 0 ? xm + w / 2 - 0.05 : xm - w / 2, y, zb + 0.14, s > 0 ? xm + w / 2 : xm - w / 2 + 0.05, y + 0.36 * k, zf - 0.14], { tile: 'gesso-fora', faces: 'xX' }); }
      if (T('modelo', 'chifres')) for (const s of [-1, 1]) { const a = xm + s * (w / 2 + 0.1), b = xm + s * (L - (L < 7 ? 0.1 : 0)); chifres(K, [Math.min(a, b), (E.z0 + E.z1) / 2 + 0.12], [Math.max(a, b), (E.z0 + E.z1) / 2 + 0.12], y - 0.01, 0, { k: 1.0, passo: 1.75, lod }); } }

    // ---- the great door: its two leaves; over the lintel the bull's head between two horns
    const dono = F.portais.reduce((a, p) => (!a || Math.abs(p.x) + Math.abs(p.z + 0.9) * 0.2 < Math.abs(a.x) + Math.abs(a.z + 0.9) * 0.2 ? p : a), null);
    for (const p of F.portais) { const ry = Math.atan2(p.n ? p.n[0] : 0, p.n ? p.n[1] : 1), c = Math.cos(ry), s = Math.sin(ry); if (longe && p !== dono) { const x = p.x + s * 0.04, z = p.z + c * 0.04; K.folhas.superficie({ tile: 'reboco-fora', cor: LENHO, nu: 1, nv: 1, f: (u, v) => [x + c * (u - 0.5) * p.w, p.y + v * p.h, z - s * (u - 0.5) * p.w], uv: (u, v) => [u, v] }); continue; } K.fecha([p.x, p.y, p.z], ry, p.w, p.h, { lod: longe || p !== dono ? 1 : 0 }); }

    // ---- the court: the basin with its step of gypsum and the bulls that hold the bowl, the cypresses in their jars
    for (const q of F.els) { const x = (q.x0 + q.x1) / 2, z = (q.z0 + q.z1) / 2, r = (q.x1 - q.x0) / 2, y = q.y0;
      if (q.k === 'bacia') { const m = { p: [x, y, z], n: longe ? 16 : 40 }; K.torno([[r + 0.42, 0], [r + 0.42, 0.10], [r + 0.38, 0.13], [r + 0.06, 0.13]], Object.assign({ tile: 'gesso-fora' }, m)); K.torno([[r + 0.04, 0.12], [r + 0.05, 0.50]], Object.assign({ trim: 'espiral-fora' }, m)); K.torno([[r + 0.04, 0.50], [r + 0.14, 0.51], [r + 0.15, 0.58], [r + 0.12, 0.63], [r - 0.12, 0.63], [r - 0.12, 0.48]], Object.assign({ tile: 'gesso-fora' }, m)); }
      else if (q.k === 'coluna' && r < 0.2 && q.y1 - q.y0 < 2) { K.toma(q); const m = { p: [x, y, z], n: longe ? 12 : 28 }; coluna(K, { x, z }, y, y + 1.10, 0.24, { n: m.n, curta: 1, longe }); K.torno([[0.20, 1.09], [0.52, 1.18], [0.70, 1.34], [0.72, 1.42], [0.64, 1.42], [0.50, 1.30], [0.02, 1.24]], Object.assign({ tile: 'gesso-fora' }, m)); }
      else if (q.k === 'bola' && q.y1 - q.y0 > 3) { const y0 = F.quintal ? F.quintal.y : 1.5; const m = { p: [x, y0, z], n: longe ? 12 : 28 }; K.torno([[r * 0.72, 0], [r * 0.74, 0.04], [r * 0.90, 0.16]], Object.assign({ tile: 'reboco-fora', cor: '#c98a5e' }, m)); K.torno([[r * 0.90, 0.15], [r * 1.06, 0.60]], Object.assign({ trim: 'espiral-fora' }, m)); K.torno([[r * 1.06, 0.59], [r * 1.16, 0.62], [r * 1.16, 0.72], [r * 0.92, 0.72], [r * 0.82, 0.62], [0.02, 0.60]], Object.assign({ tile: 'reboco-fora', cor: '#c98a5e' }, m)); }
      else if (q.k === 'estatua') { K.toma(q); caixa(x, z, 0.72, 1.16, y, y + 0.12, { tile: 'pedra-fora', faces: 'xXzZY' }); caixa(x, z, 0.64, 1.10, y + 0.12, y + 0.92, { trim: 'espiral-fora', faces: 'xXzZ' }); caixa(x, z, 0.70, 1.15, y + 0.90, y + 1.02, { tile: 'gesso-fora', faces: 'xXzZYy' }); if (!(colosso && longe)) K.modelo('estatua-touro', { p: [x, y + 1.01, z], ry: 0, k: 0.92, corte: 'trama', lod: 1 }); } }

    // ---- between the columns: the low walls, horns and rosettes on both their faces
    for (const q of F.parapeitos) { const m = { mural: 'laje-dois' }; if (T('mural', 'laje-dois') && !longe) K.bloco([q.x0, q.y0, q.z0, q.x1, q.y1 - 0.06, q.z1], Object.assign({ faces: 'zZ' }, m)); else K.bloco([q.x0, q.y0, q.z0, q.x1, q.y1 - 0.06, q.z1], { tile: 'reboco-fora', cor: AZUL, faces: 'zZ' }); K.bloco([q.x0, q.y0, q.z0, q.x1, q.y1 - 0.06, q.z1], { tile: 'reboco-fora', cor: VERM, faces: 'xX' }); K.bloco([q.x0 - 0.03, q.y1 - 0.08, q.z0 - 0.05, q.x1 + 0.03, q.y1 + 0.03, q.z1 + 0.05], { tile: 'gesso-fora', faces: 'xXzZYy' }); }
  }
  Sa.estilo('classico', { fora });
  Sa.oficina = Sa.oficina || {}; Sa.oficina.classico = Object.assign(Sa.oficina.classico || {}, { coluna, terraco, chifres, fronte }); // (for the people's other buildings: the column that widens upward, the terrace of clay, the horns along an edge, the griffins' outline)
})(window.G);
