'use strict';
// ============================================================
//  The Roman great temple seen from the street — «o mármore
//  vermelho, o bronze e o louro» (planos/vitrine.md §9; D-1291):
//  the recipe `templo` (js/fachada3d.js, D-1286). A podium with
//  its own deep moulding, on its front the two processions of the
//  rite; the flight between two cheeks with the basalt lions and
//  the bronze braziers; a deep porch of Corinthian columns of red
//  marble on white feet, half ones along the walls; over them a
//  gilt wreath at each axis, the frieze of the rite — garlands,
//  candelabra, the skulls of oxen — on green serpentine, the
//  gutter with its lions' heads; the pediment of the she-wolf and
//  the two rivers, a Victory on its head, eagles at its ends; the
//  roof of bronze tiles; in the porch the coffers with gilt roses,
//  two niches, the bronze door under its pierced grille; round the
//  precinct the wall of niches, the altars, the statues. The
//  pieces: the hall's, the palace front's and the temple's own
//  (js/nobre-romano-5.js, made by arte/nobre/povos/romano_templo.py).
//  F.longe: the same things taken, fewer triangles. Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const RUBRO = '#f3cfc0', BRONZE = '#6e4a22', SERPENTINA = '#4c7a62', DOURADO = '#a8772f', PI = Math.PI;
  const vezes = (P, k) => P.map(q => [q[0] * k, q[1] * k]);
  const ponto = (V, u, y, d) => [V.o[0] + V.u[0] * u + V.n[0] * d, V.y + y, V.o[1] + V.u[1] * u + V.n[1] * d], vira = V => Math.atan2(V.n[0], V.n[1]);
  // (the podium's foot: a plinth, a torus, a hollow; its crown: laurel, acanthus, a square lip)
  const PE = h => [[0.20, 0, 0.004], [0.20, h * 0.34, 0.30], [0.17, h * 0.40, 0.36], [0.19, h * 0.52, 0.5], [0.16, h * 0.66, 0.66], [0.09, h * 0.74, 0.76], [0.06, h, 0.99], [0, h, 1]];
  const COROA = h => [[0.02, 0, 0.004], [0.05, h * 0.08, 0.06], [0.07, h * 0.22, 0.20], [0.05, h * 0.36, 0.36], [0.07, h * 0.45, 0.46], [0.15, h * 0.80, 0.80], [0.19, h * 0.88, 0.89], [0.19, h, 0.99], [0, h, 1]];

  // the precinct's wall: niches under their shells between a foot and a coping, a pier at every few paces
  function muro(F, K, q) {
    const longe = F.longe, x = q.x1 - q.x0 > q.z1 - q.z0, a0 = x ? q.x0 : q.z0, a1 = x ? q.x1 : q.z1, m = x ? (q.z0 + q.z1) / 2 : (q.x0 + q.x1) / 2, e = (x ? q.z1 - q.z0 : q.x1 - q.x0) / 2, h = q.y1 - q.y0; const at = (l0, y0, l1, y1, w, o) => K.bloco(x ? [l0, q.y0 + y0, m - w, l1, q.y0 + y1, m + w] : [m - w, q.y0 + y0, l0, m + w, q.y0 + y1, l1], o), L = x ? 'zZ' : 'xX';
    at(a0, 0, a1, 0.13, e + 0.03, { trim: 'base-fora', topo: 'liso-fora', faces: 'xXzZY' }); at(a0, 0.13, a1, h - 0.15, e - 0.03, { trim: K.tem('trim', 'muro-templo') ? 'muro-templo' : 'friso-fora', faces: L }); at(a0, h - 0.15, a1, h, e + 0.05, { trim: 'louro-fora', topo: 'liso-fora', base: 'liso-fora', faces: 'xXzZYy' });
    const n = Math.max(1, Math.round((a1 - a0) / 3.2)); if (longe) return; for (let i = 0; i <= n; i++) { if ((i === 0 || i === n) && !x && F.parapeitos.length > 3) continue; const l = Math.min(a1 - 0.21, Math.max(a0 + 0.21, a0 + (a1 - a0) * i / n)); at(l - 0.21, 0, l + 0.21, h + 0.02, e + 0.05, { tile: 'liso-fora', faces: 'xXzZ' }); at(l - 0.27, h, l + 0.27, h + 0.12, e + 0.11, { trim: 'coroa-fora', topo: 'liso-fora', base: 'liso-fora', faces: 'xXzZYy' }); }
  }

  function templo(F, K) {
    const longe = F.longe, lod = longe ? 1 : 0, T = K.tem, C = F.cela, Hp = C.y, L = F.escada, Q = F.quintal, B = F.estilobata, zF = Math.max(...F.colunas.map(c => c.z)), vasto = F.D > 30, fino = (x, z) => (longe || z < zF - 0.6 || Math.abs(x) > (vasto ? 2.4 : 4.4) ? 1 : 0);
    K.toma(F.roupa); K.toma(F.degraus); K.toma(F.portais); K.toma(F.telhados); K.toma(F.entablamentos); K.toma(F.parapeitos); K.toma(F.colunas); if (F.disco) K.toma(F.disco);
    const E = F.entablamentos[0], He = E.y1 - E.y0, ya = E.y0, yf = ya + He * 0.31, yc = yf + He * 0.40, yt = E.y1, teto = ya + He * 0.30, mm = longe ? { tile: 'liso-fora', n: 10 } : { tile: 'liso-fora', n: 24 };
    const louro = (p, ry, k, l) => T('modelo', 'coroa-templo') && K.modelo('coroa-templo', { p, ry, k, corte: 'trama', lod: l === undefined ? 1 : l });

    // ---- the podium: its deep foot, courses of blocks between flat piers, its crown; the paving, a band of mosaic round it
    const hb = Hp * 0.17 + 0.04, hc = Hp * 0.13 + 0.03, J = T('trim', 'base-templo') ? 'base-templo' : 'sima-fora'; for (const k of F.podio) K.parede(k, { de: hb - 0.02, ate: Hp - hc + 0.02, tile: 'bloco-fora', sai: 0.03 });
    K.linha('base-fora', { lados: F.podio, y: 0, h: hb, perfil: PE(hb), sai: 0.20 }); K.linha(J, { lados: F.podio, y: Hp - hc, h: hc, perfil: longe ? undefined : COROA(hc), sai: 0.17 });
    const meia = L ? L.x1 + 1.40 : 0; for (const k of F.podio) { const V = F.lados[k], y0 = hb, y1 = Hp - hc; if (longe) break; const pilar = u => K.parede(k, { de: y0, ate: y1, u0: u - 0.24, u1: u + 0.24, tile: 'liso-fora', sai: 0.075 });
      if (k === 'podio-frente') { const a = meia + 0.10, b = V.len / 2 - 0.30, w = b - a, h = y1 - y0 - 0.12, q = Math.min(h / 1.302, (w - 0.62) / 3.5); for (const s of [-1, 1]) { pilar(s * (b)); if (w > 3) pilar(s * (a + 0.14)); if (q > 0.35 && T('modelo', 'rito-touro')) K.modelo(s < 0 ? 'rito-touro' : 'rito-carneiro', { p: ponto(V, s * ((a + b) / 2 - 0.02), (y0 + y1) / 2 - 0.651 * q, 0.03), ry: 0, k: [q, q, Math.max(0.8, q)], corte: 'trama', lod: 0 }); } continue; }
      const n = Math.max(2, Math.round((V.len - 0.6) / 3.4)); for (let i = 0; i <= n; i++) pilar((V.len / 2 - 0.30) * (2 * i / n - 1)); for (let i = 0; i < n; i++) louro(ponto(V, (V.len / 2 - 0.30) * ((2 * i + 1) / n - 1), (y0 + y1) / 2 - (y1 - y0) * 0.36, 0.05), vira(V), (y1 - y0) * 0.90 / 0.8); }
    K.bloco([B.x0, Hp, B.z0, B.x1, Hp + 0.014, B.z1], { tile: T('tile', 'piso') ? 'piso' : 'liso-fora', faces: 'Y' });
    if (Q) for (const r of [[Q.x0, B.z1, Q.x1, Q.z1], [Q.x0, Q.z0, Q.x1, B.z0], [Q.x0, B.z0, B.x0, B.z1], [B.x1, B.z0, Q.x1, B.z1]]) K.bloco([r[0], Hp, r[1], r[2], Hp + 0.010, r[3]], { tile: 'bloco-fora', cor: '#efe4d2', faces: 'Y' });
    if (!longe && T('trim', 'borda-piso')) K.cercadura('borda-piso', { r: [C.x0 + 0.55, C.z1 + 0.35, C.x1 - 0.55, B.z1 - 0.95], w: 0.40, y: Hp + 0.018, corte: 'trama' });

    // ---- the flight between its cheeks: on each the lion of basalt, behind it the brazier (the world lights it)
    for (const d of F.degraus) { K.bloco([d.x0, 0.01, d.z0 - 0.025, d.x1, d.y - 0.045, d.z1 - 0.045], { tile: 'liso-fora', faces: 'xXZ' }); K.bloco([d.x0, d.y - 0.045, d.z0 - 0.045, d.x1, d.y + 0.012, d.z1], { tile: 'liso-fora', topo: 'liso-fora', base: 'liso-fora', faces: 'xXZYy' }); }
    if (L) { const zp = F.lados['podio-frente'].o[1]; K.bloco([L.x0, Hp - hc - 0.03, zp - 0.02, L.x1, Hp + 0.015, zp + 0.205], { tile: 'liso-fora', topo: 'liso-fora', base: 'liso-fora', faces: 'ZYy' }); } // (the crown of the podium is not a step)
    const pira = (x, y, z, k) => { if (!longe && T('modelo', 'braseiro')) { K.modelo('braseiro', { p: [x, y, z], k, corte: 'trama', lod: 1 }); K.fogo([x, y + 1.02 * k, z], { r: 0.29 * k, alto: 0.85 * k }); return; }
      K.torno(vezes([[0.26, 0], [0.24, 0.06], [0.09, 0.14], [0.07, 0.42], [0.13, 0.52], [0.24, 0.66], [0.33, 0.86], [0.35, 1.02], [0.29, 1.02], [0.02, 0.90]], k), { p: [x, y, z], tile: 'liso-fora', cor: BRONZE, n: longe ? 12 : 22 }); K.fogo([x, y + 0.98 * k, z], { r: 0.29 * k, alto: 0.85 * k }); };
    if (L) for (const s of [-1, 1]) { const w = 0.60, x = s > 0 ? L.x1 + 0.74 : L.x0 - 0.74, z0 = L.z0 + 0.02, z1 = L.z1 - 0.04, y = L.h, fundo = z1 - z0; const cx = (a, y0, y1, q, Z0, Z1) => K.bloco([x - w - a, y0, (Z0 || z0), x + w + a, y1, (Z1 || z1) + a], q);
      cx(0.12, 0.01, hb * 0.86, { trim: 'base-fora', topo: 'liso-fora', faces: 'xXZY' }); cx(0, hb * 0.86, y - 0.22, { tile: 'bloco-fora', faces: 'xXZ' }); cx(0.10, y - 0.24, y + 0.02, { trim: J, topo: 'liso-fora', base: 'liso-fora', faces: 'xXZYy' }); louro([x, hb * 0.86 + 0.03, z1 + 0.01], 0, Math.min(1.30, (y - 0.30 - hb * 0.86) / 0.8), lod);
      if (fundo > 2.9 && T('modelo', 'estatua')) { const k = Math.min(1.12, 0.34 * fundo), zl = z1 - 0.96 * k - 0.04; cx(-0.05, y + 0.02, y + 0.17, { trim: 'louro-fora', topo: 'liso-fora', faces: 'xXzZY' }, zl - 0.96 * k, z1 - 0.02); K.modelo('estatua', { p: [x, y + 0.17, zl], ry: 0, k, corte: 'trama', lod: vasto ? 1 : lod }); pira(x, y + 0.02, z0 + (zl - 0.96 * k - z0) / 2 + 0.02, Math.min(1.25, 0.95 * fundo / 3.3)); }
      else { cx(-0.12, y + 0.02, y + 0.24, { trim: 'louro-fora', topo: 'liso-fora', faces: 'xXzZY' }, z0 + fundo / 2 - 0.42, z0 + fundo / 2 + 0.42); pira(x, y + 0.24, z0 + fundo / 2, 1.05); } }

    // ---- the walls: a dado of veined marble, blocks, the band of garlands under the eaves; within the porch two niches
    const alto = ya - Hp, yG = alto - 0.02 - 0.64, dado = 1.14; for (const k of F.corpo) { K.parede(k, { de: 0.20, ate: dado - 0.12, tile: T('tile', 'pavonazzetto') ? 'pavonazzetto' : 'liso-fora', sai: 0.05, corte: 'trama' }); K.parede(k, { de: dado, ate: yG + 0.02, tile: 'bloco-fora', sai: 0.025, corte: 'trama' }); K.parede(k, { de: alto - 0.03, ate: F.lados[k].h, tile: 'liso-fora', sai: 0.02, corte: 'trama' }); }
    K.linha('base-fora', { lados: F.corpo, y: 0, h: 0.24, perfil: longe ? undefined : [[0.17, 0, 0.004], [0.17, 0.08, 0.30], [0.14, 0.16, 0.66], [0.07, 0.24, 0.996], [0, 0.24, 1]], sai: 0.16, corte: 'trama' }); K.linha('louro-fora', { lados: F.corpo, y: dado - 0.13, h: 0.16, sai: 0.10, corte: 'trama' }); K.linha('guirlanda-fora', { lados: F.corpo, y: yG, h: 0.64, sai: 0.05, corte: 'trama' });
    const V = F.lados['cela-frente'], porta = V.vaos.find(v => v.tipo === 'porta'); if (porta && V.len > 12 && T('modelo', 'nicho')) for (const s of [-1, 1]) { const u = s * ((porta.u1 + 0.5 + V.len / 2 - 0.4) / 2), k = Math.min(1.30, (alto - 2.6) / 3.2), y = dado + 0.10; if (!longe) K.linha('modilhao', { lados: ['cela-frente'], de: u - 0.80 * k, ate: u + 0.80 * k, y: y - 0.10, h: 0.12, sai: 0.30, corte: 'trama' }); K.modelo('nicho', { p: ponto(V, u, y, 0.03), ry: vira(V), k, corte: 'trama', lod: 1 }); if (!longe && T('modelo', 'estatua-trofeu')) K.modelo(s > 0 ? 'estatua-trofeu' : 'estatua-vitoria', { p: ponto(V, u, y + 0.422 * k, 0.03 + 0.225 * k), ry: vira(V), k: [0.80 * k, 0.80 * k, 0.48 * k], corte: 'trama', lod: 1 }); }

    // ---- the columns: white feet, shafts of red marble, white heads; along the walls the same, half sunk, the beam stepping out over each
    // (a shaft is one piece of red breccia, polished, swelling a little; no two show the same face of the block)
    const VEIO = T('tile', 'brecha') ? 'brecha' : 'liso-fora', LINHA = [[0, 0.468], [0.012, 0.468], [0.022, 0.42], [0.30, 0.42], [0.62, 0.402], [0.935, 0.366], [0.957, 0.366], [0.965, 0.398], [0.985, 0.398], [1, 0.372]];
    const fuste = (c, k, y, h, l) => { const a0 = F.dado(Math.round(c.x * 10) * 7 + Math.round(c.z * 10) + 3), b0 = F.dado(Math.round(c.x * 10) + Math.round(c.z * 10) * 11 + 5), n = LINHA.length - 1, em = v => { const q = Math.min(n - 1e-6, Math.max(0, v) * n), i = Math.floor(q), f = q - i; return [0, 1].map(j => LINHA[i][j] + (LINHA[i + 1][j] - LINHA[i][j]) * f); };
      K.superficie({ tile: VEIO, cor: VEIO === 'brecha' ? '#fbf0ee' : RUBRO, corte: 'trama', nu: l ? 20 : 32, nv: n, f: (u, v) => { const [t, r] = em(v), a = u * PI * 2; return [c.x + Math.sin(a) * r * k, y + t * h, c.z + Math.cos(a) * r * k]; }, uv: (u, v) => [a0 + u * 2, b0 + em(v)[0] * h / 1.6] }); };
    const coluna = (c, l) => { const k = c.r / 0.45 * 0.98, at = y => [c.x, y, c.z], b = 0.42 * k, h = 0.95 * k, y1 = c.y + c.h; const parede = c.papel === 'parede';
      if (longe || l && (vasto || parede)) { K.bloco([c.x - 0.56 * k, c.y, c.z - 0.56 * k, c.x + 0.56 * k, c.y + 0.13 * k, c.z + 0.56 * k], { tile: 'liso-fora', faces: 'xXzZY' }); if (!longe) K.torno(vezes([[0.54, 0.13], [0.575, 0.18], [0.55, 0.23], [0.47, 0.30], [0.51, 0.35], [0.44, 0.42]], k), { p: at(c.y), tile: 'liso-fora', n: 14 }); } else K.modelo('coluna-base', { p: at(c.y + 0.005), k, corte: 'trama', lod: l });
      if (longe) K.torno([[0.52 * k, 0], [0.42 * k, 0.32 * k], [0.365 * k, c.h - b - h + 0.29 * k]], { p: at(c.y + 0.13 * k), tile: VEIO, cor: VEIO === 'brecha' ? '#ffffff' : RUBRO, n: 8 }); else fuste(c, k, c.y + b, c.h - b - h, l);
      if (longe && (vasto || c.z < zF - 0.1 || Math.abs(c.x) > 6)) K.torno(vezes([[0.36, 0], [0.38, 0.45], [0.50, 0.90]], k), { p: at(y1 - h), tile: 'liso-fora', n: 8 }); else K.modelo('coluna-capitel', { p: at(y1 - h), k, corte: 'trama', lod: 1 }); };
    for (const c of F.colunas) coluna(c, fino(c.x, c.z));
    if (!longe) for (const c of F.colunas) if (c.papel === 'parede') { const s = Math.sign(c.x), w = c.r + 0.08, x0 = s > 0 ? E.x1 - 0.05 : c.x - c.r - 0.06, x1 = s > 0 ? c.x + c.r + 0.06 : E.x0 + 0.05; K.bloco([x0, ya, c.z - w, x1, yf, c.z + w], { trim: 'arquitrave-fora', base: 'liso-fora', faces: s > 0 ? 'XzZy' : 'xzZy' }); K.bloco([x0, yf, c.z - w + 0.02, x1 - s * 0.02, yc, c.z + w - 0.02], { tile: 'liso-fora', cor: SERPENTINA, faces: s > 0 ? 'XzZ' : 'xzZ' }); louro([(s > 0 ? x1 : x0) + s * 0.005, yf + 0.02, c.z], s * PI / 2, (yc - yf - 0.04) / 0.8); }

    // ---- over the porch: the inner face of the beams, the coffers with their gilt roses
    const we = 0.62 * (F.colunas[0].r / 0.45) + 0.16, r = [E.x0 + we, C.z1, E.x1 - we, E.z1 - we]; K.bloco([E.x0, ya, r[3], E.x1, teto + 0.05, E.z1 - 0.01], { trim: 'arquitrave-fora', base: 'liso-fora', faces: 'zy' }); K.bloco([E.x0 + 0.01, ya, C.z1, r[0], teto + 0.05, r[3]], { trim: 'arquitrave-fora', base: 'liso-fora', faces: 'Xy' }); K.bloco([r[2], ya, C.z1, E.x1 - 0.01, teto + 0.05, r[3]], { trim: 'arquitrave-fora', base: 'liso-fora', faces: 'xy' });
    if (longe || !K.caixoes || !K.caixoes({ tile: 'caixao-oito', r, y: teto + 0.30, fundo: 0.30, desce: 0, corte: 'trama' })) K.bloco([r[0], teto, r[1], r[2], teto + 0.05, r[3]], { tile: T('tile', 'caixao-oito') ? 'caixao-oito' : 'liso-fora', faces: 'y' });

    // ---- the entablature: three fasciae with a wreath at every axis, the frieze of the rite, dentils, modillions, the gutter with its lions
    const volta = (y, d) => [[E.x0 - d, y, E.z1 + d], [E.x1 + d, y, E.z1 + d], [E.x1 + d, y, E.z0 - d], [E.x0 - d, y, E.z0 - d]], FR = T('trim', 'friso-templo') ? 'friso-templo' : 'friso-fora'; K.bloco([E.x0, ya, E.z0, E.x1, yf, E.z1], { trim: 'arquitrave-fora', base: 'liso-fora', faces: 'xXzZ' }); K.bloco([E.x0 + 0.02, yf - 0.02, E.z0 + 0.02, E.x1 - 0.02, yc + 0.02, E.z1 - 0.02], { trim: FR, faces: 'xXzZ' });
    { const h = yt - yc, a = h * 0.36, s = a + 0.02; K.varre([[0, 0], [0.09, 0.01], [0.09, a * 0.45], [0.15, a * 0.5], [0.19, a], [0, a]], volta(yc, -0.02), { trim: 'coroa-fora', fechado: true }); K.varre([[0.02, s, 0.004], [0.50, s, 0.02], [0.50, s + h * 0.16, 0.31], [0.54, s + h * 0.19, 0.36], [0.60, h, 0.94], [-0.06, h, 0.996]], volta(yc, -0.02), { trim: 'sima-fora', fechado: true });
      const cons = (x, z, ry, l) => K.modelo('modilhao-fora', { p: [x, yc + s - 0.19, z], ry, k: [0.95, 1.0, 1.0], corte: 'trama', lod: l }), px = vasto ? 0.62 : 0.46, nx = Math.round((E.x1 - E.x0) / px), nz = Math.round((E.z1 - E.z0) / (vasto ? 0.95 : 0.70)); for (let i = 0; i <= nx; i += longe ? 2 : 1) { const x = E.x0 + 0.10 + (E.x1 - E.x0 - 0.2) * i / nx; cons(x, E.z1 + 0.08, 0, longe || vasto || Math.abs(x) > 5 ? 1 : 0); if (!longe && i % 2 === 0) cons(x, E.z0 - 0.08, PI, 1); } if (!longe) for (let i = 0; i <= nz; i++) for (const g of [-1, 1]) cons(g > 0 ? E.x1 + 0.08 : E.x0 - 0.08, E.z0 + 0.1 + (E.z1 - E.z0 - 0.2) * i / nz, g * PI / 2, 1);
      if (!longe) { const m = Math.round((E.z1 - E.z0) / 2.05); for (let i = 0; i <= m; i++) for (const g of [-1, 1]) K.modelo('carranca-fora', { p: [(g > 0 ? E.x1 : E.x0) + g * 0.56, yt - h * 0.44, E.z0 + 0.25 + (E.z1 - E.z0 - 0.5) * i / m], ry: g * PI / 2, k: 0.92, corte: 'trama', lod: 1 }); } }
    if (!longe) for (const c of F.colunas) if (c.papel === 'portico') { if (c.z > zF - 0.1) louro([c.x, ya + He * 0.01, E.z1 + 0.055], 0, He * 0.30 / 0.8); if (Math.abs(c.x) > C.x1 - 0.8) louro([Math.sign(c.x) * (E.x1 + 0.055), ya + He * 0.01, c.z], Math.sign(c.x) * PI / 2, He * 0.30 / 0.8); }

    // ---- the gables, the roof of bronze; on the head of the front a Victory, at its ends the eagles
    const of = Sa.oficina && Sa.oficina.romano; if (F.frontao && of) { of.telhado(F, K, Object.assign({}, F.frontao, { quatro: false }), Object.assign({ ov: 0.58, antefixas: true }, T('tile', 'telha-templo') ? { tile: 'telha-templo', cor: '#ffffff', borda: DOURADO, capa: '#f2e6cf' } : {}));
      for (const q of F.empenas) { const f = q.n[1] > 0; if (f) K.modelo(T('modelo', 'timpano-templo') ? 'timpano-templo' : 'timpano-fora', { p: [q.c[0], q.y, q.c[1] + (T('modelo', 'timpano-templo') ? -0.12 : 0.01)], ry: 0, k: [q.w / 8.96, q.h / 1.7675, 1], corte: 'trama', lod }); of.empena(F, K, q, { campo: f ? null : 'bloco-fora', sai: f ? 0.56 : 0.34, ov: 0.44 }); if (!f && !longe) K.modelo('clipeo-fora', { p: [q.c[0], q.y + q.h * 0.14, q.c[1] - 0.03], ry: PI, k: q.h * 0.42, corte: 'trama', lod: 1 });
        if (longe && !f) continue; const z = q.c[1] + q.n[1] * 0.10, k = Math.max(0.72, q.h / 2.88), y = q.y + q.h + 0.10, cx = (x, w, y0, y1) => { K.bloco([x - w, y0, z - w * 0.8, x + w, y1 - 0.10, z + w * 0.8], { tile: 'liso-fora', faces: 'xXzZ' }); K.bloco([x - w - 0.05, y1 - 0.12, z - w * 0.8 - 0.05, x + w + 0.05, y1, z + w * 0.8 + 0.05], { trim: 'louro-fora', topo: 'liso-fora', base: 'liso-fora', faces: 'xXzZYy' }); };
        cx(q.c[0], 0.46 * k, y - 0.35 * k, y + 0.34 * k); for (const g of [-1, 1]) { const x = q.c[0] + g * (q.w / 2 - 0.02); cx(x, 0.42 * k, q.y - 0.05, q.y + 0.62 * k); if (f) K.modelo('aguia-fora', { p: [x, q.y + 0.62 * k, z], ry: g * 0.14, k: 0.98 * k, corte: 'trama', lod: vasto ? 1 : lod }); else K.modelo('palmeta-fora', { p: [x, q.y + 0.62 * k, z], ry: PI, k: 1.9 * k, corte: 'trama', lod: 1 }); }
        if (f) K.modelo('estatua-vitoria-fora', { p: [q.c[0], y + 0.34 * k, z], ry: 0, k: 1.28 * k, corte: 'trama', lod }); else K.modelo('palmeta-fora', { p: [q.c[0], y + 0.34 * k, z], ry: PI, k: 2.3 * k, corte: 'trama', lod: 1 }); } }

    // ---- the great door: its frame of laurel (a jamb of marble within it, over the painted casing of the wall when the door stands open), over it the pierced grille of bronze, the cornice on its two brackets, the people's leaves
    for (const p of F.portais) { if (!porta) break; const u = p.w / 2, w = Math.max(0.32, p.w * 0.15), hg = Math.min(0.95, Math.max(0, yG - p.h - 2 * w - 0.78)), top = porta.y1 + w; K.moldura('cela-frente', porta, { trim: 'batente-fora', w, sai: 0.17, corte: 'trama', perfil: longe ? undefined : [[-0.05, -0.17, 0.90], [0.035, -0.17, 0.92], [0.040, -0.01, 0.94], [0.06, 0, 0.95], [0.10, w * 0.435, 0.97], [0.104, w * 0.445, 0.45], [0.10, w * 0.74, 0.75], [0.17, w * 0.93, 0.92], [0.17, w, 0.99], [0, w, 1]] });
      const g = hg > 0.30, y0 = top + 0.02, y1 = y0 + hg; if (g) { K.parede('cela-frente', { de: y0, ate: y1, u0: -u, u1: u, tile: 'liso-fora', cor: '#1b1712', sai: 0.045, corte: 'trama' }); const q = { tile: 'liso-fora', cor: DOURADO, corte: 'trama' }, at = (a, y, d) => ponto(V, a, y, d), n = Math.max(3, Math.round(p.w / hg * (longe ? 1 : 1.5))), lw = p.w / n; for (const [a, b] of [[[-u, y0 + 0.04], [u, y0 + 0.04]], [[-u, y1 - 0.04], [u, y1 - 0.04]]]) K.trave(at(...a, 0.10), at(...b, 0.10), [0.08, 0.09], q);
        for (let i = 0; i <= n; i++) K.trave(at(-u + lw * i, y0, 0.10), at(-u + lw * i, y1, 0.10), [0.07, 0.07], q); if (!longe) for (let i = 0; i < n; i++) { const a = -u + lw * i, m = a + lw / 2, ym = (y0 + y1) / 2; for (const s of [-1, 1]) K.trave(at(a, ym - s * hg / 2, 0.09), at(a + lw, ym + s * hg / 2, 0.09), [0.035, 0.035], q); K.modelo('palmeta-fora', { p: at(m, ym - 0.13, 0.11), ry: vira(V), k: 0.52, corte: 'trama', lod: 1 }); } for (const s of [-1, 1]) K.parede('cela-frente', { de: y0, ate: y1, u0: s < 0 ? -u - w : u, u1: s < 0 ? -u : u + w, tile: 'liso-fora', sai: 0.13, corte: 'trama' }); }
      const y = g ? y1 : top, W = u + w + 0.30, li = (n, dy, h, q, m) => K.linha(n, Object.assign({ lados: ['cela-frente'], de: -W - (m || 0), ate: W + (m || 0), y: y + dy, h, corte: 'trama' }, q)); li('louro-fora', 0, 0.16, { sai: 0.14 }); li('coroa-fora', 0.16, 0.15, { sai: 0.20 }); li('sima-fora', 0.31, 0.26, { perfil: longe ? undefined : [[0.10, 0, 0.004], [0.38, 0, 0.02], [0.38, 0.08, 0.31], [0.46, 0.22, 0.88], [0.46, 0.26, 0.99], [0, 0.26, 1]], sai: 0.42 }, 0.10);
      for (const s of [-1, 1]) K.modelo('misula-fora', { p: ponto(V, s * (u + w + 0.16), y + 0.31 - 0.86, 0.03), ry: vira(V), k: [1.05, 1.12, 1.2], corte: 'trama', lod }); K.fecha([p.x, p.y, p.z], 0, p.w, p.h, { lod }); }

    // ---- the precinct: its wall, the altars with their wreaths and fires, the statues on their pedestals
    for (const q of F.parapeitos) muro(F, K, q);
    for (const it of F.itens) {
      if (it.kind === 'altar') { K.toma(it); const { x, y, z } = it, b = (a, y0, y1, q) => K.bloco([x - a, y + y0, z - a, x + a, y + y1, z + a], q); b(0.50, 0, 0.14, { trim: 'base-fora', topo: 'liso-fora', faces: 'xXzZY' }); b(0.40, 0.14, 0.86, { tile: 'liso-fora', faces: 'xXzZ' }); b(0.50, 0.84, 0.98, { trim: 'coroa-fora', topo: 'liso-fora', base: 'liso-fora', faces: 'xXzZYy' });
        for (let i = 0; i < (longe ? 1 : 4); i++) { const a = i * PI / 2; louro([x + Math.sin(a) * 0.405, y + 0.17, z + Math.cos(a) * 0.405], a, 0.82); } pira(x, y + 0.98, z, 0.78); }
      else if (it.kind === 'estatua') { const b = F.els.find(q => q.id === it.ids[0]), e = F.els.find(q => q.id === it.ids[1]); if (!b || b.k !== 'bloco') continue; K.toma(b); const q = (a, y0, y1, o) => K.bloco([b.x0 - a, y0, b.z0 - a, b.x1 + a, y1, b.z1 + a], o); q(0.08, b.y0, b.y0 + 0.16, { trim: 'base-fora', topo: 'liso-fora', faces: 'xXzZY' }); q(-0.02, b.y0 + 0.16, b.y1 - 0.15, { tile: 'liso-fora', cor: SERPENTINA, faces: 'xXzZ' }); q(0.07, b.y1 - 0.16, b.y1 + 0.02, { trim: 'coroa-fora', topo: 'liso-fora', base: 'liso-fora', faces: 'xXzZYy' }); if (!longe) louro([it.x, b.y0 + 0.19, b.z1 - 0.01], 0, Math.min(0.85, (b.y1 - b.y0 - 0.4) / 0.72));
        if (e) { const nome = 'estatua-vitoria'; if (T('modelo', nome)) { K.toma(e); K.modelo(nome, { p: [it.x, b.y1 + 0.02, it.z], ry: it.x < 0 ? 0.20 : -0.20, k: Math.min(1.62, (e.y1 - b.y1) / 2.2), corte: 'trama', lod: 1 }); } } } }
  }
  Sa.estilo('romano', { templo });
  Sa.oficina = Sa.oficina || {}; Sa.oficina.romano = Object.assign(Sa.oficina.romano || {}, { muro }); // (for the people's other buildings)
})(window.G);
