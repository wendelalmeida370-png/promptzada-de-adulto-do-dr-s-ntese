'use strict';
// ============================================================
//  The noble rooms, the Roman's: the recipe of its halls of
//  power — G.Sala3D (js/sala3d.js) runs it, with the pieces of
//  its pack js/nobre-romano.js (made by arte/nobre/povos/romano*.py).
//  «The lesson of marble». The throne: a barrel of gilt eight-sided
//  coffers over the nave, sprung from the entablature the two rows
//  of columns carry round the hall; the sun through the three
//  lights over the portal; the apse with its gilded shell behind
//  the throne; the walls faced in the order of the marbles — a
//  plinth of porphyry, a dado of serpentine, the great panels of
//  yellow between the candelabra —; a floor of discs and squares,
//  the wheel before the dais. The council: the same marbles under a
//  lower, warmer vault. The audience, calmer; the banquet and the
//  chambers, a garden painted round them.
//  The contract and the art direction: planos/vitrine.md.
//  Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const LADOS = ['fundo', 'dir', 'frente', 'esq'], CAL = '#fbf3e4';
  const paredeDe = (S, k) => !S.lados[k].aberto, giro = F => Math.atan2(F.n[0], F.n[1]), em = (F, u, y, d) => [F.o[0] + F.u[0] * u + F.n[0] * d, y, F.o[1] + F.u[1] * u + F.n[1] * d];
  const MJ = 0.20, MP = 0.28; // (the frames of a window, of a door)
  // the cornice of the brackets, unrolled in its strip: dentils, eggs, the soffit with its brackets lying flat, the crown ([out, up]; the picture runs along it by its length)
  const MODILHAO = [[0, 0], [0.006, 0], [0.008, 0.055], [0.018, 0.060], [0.060, 0.100], [0.066, 0.104], [0.236, 0.112], [0.236, 0.118], [0.246, 0.122], [0.246, 0.172], [0.254, 0.178], [0.272, 0.208], [0.300, 0.250], [0.302, 0.262]], HM = 0.262;
  const secaoM = k => MODILHAO.map(q => q.map(c => c * k));
  const CLARO = [1.5, 1.45, 1.36]; // (the vaults a tone and a half lighter than their sheet: by day they get only what the floor gives back)
  const CAIXAO = { tile: 'caixao-oito', cor: CLARO, oito: { octo: [[0.428, 0.27], [0.381, 0.55], [0.3265, 1]], losango: [[0.1426, 0.24], [0.106, 0.5]] } };
  function molduras(S, K, o) { o = o || {}; for (const k of LADOS) if (paredeDe(S, k)) for (const v of K.vaos(k)) if (v.tipo === 'janela') K.moldura(k, v, { trim: v.y0 > 5 ? 'ovos' : 'batente', w: v.y0 > 5 ? 0.12 : MJ, sai: 0.075 }); else K.moldura(k, v, { trim: 'batente', w: MP, sai: 0.09 }); }
  // a panel of marble on a wall: its stone, and round it the carved frame that stands out of the white (q.miolo: a second stone in it, framed too)
  function painel(K, F, u0, u1, y0, y1, tile, q) {
    q = q || {}; const w = Math.min(q.w || 0.10, (u1 - u0) / 4, (y1 - y0) / 4), s = q.sai || 0.034; if (u1 - u0 < 0.24 || y1 - y0 < 0.2) return false;
    if (q.mural) K.parede(F, { u0: u0 + w * 0.6, u1: u1 - w * 0.6, de: y0 + w * 0.6, ate: y1 - w * 0.6, mural: q.mural, sai: s }); else K.parede(F, { u0: u0 + w * 0.6, u1: u1 - w * 0.6, de: y0 + w * 0.6, ate: y1 - w * 0.6, tile, sai: s, cor: q.cor || (tile === 'amarelo' ? '#eee5d8' : undefined) });
    K.moldura(F, { u0: u0 + w, u1: u1 - w, y0: y0 + w, y1: y1 - w }, { trim: q.trim || 'moldura', w, perfil: [[s, 0, 0.004], [s + w * 0.2, w * 0.45, 0.45], [s + w * 0.18, w * 0.95, 0.95], [0.018, w, 0.996]] }); return true;
  }
  // the free stretches of a side between two heights: whole columns of wall between its openings (their frames on) and the runs kept (corta: [[u0, u1], …]),
  // and what is left over and under each opening — [u0, u1, y0, y1]
  function campos(S, K, F, y0, y1, corta) {
    const L = F.len / 2, V = F.vaos.map(v => { const m = v.tipo === 'janela' ? (v.y0 > 5 ? 0.12 : MJ) : MP; return { u0: v.u0 - m, u1: v.u1 + m, y0: v.y0 > 0.05 ? v.y0 - m : -1, y1: v.y1 + m }; }).filter(v => v.y1 > y0 && v.y0 < y1);
    const out = []; let livre = [[-L, L]]; const tira = (R, a, b) => R.flatMap(([p, q]) => [[p, Math.min(q, a)], [Math.max(p, b), q]]).filter(r => r[1] - r[0] > 0.05);
    for (const c of corta || []) livre = tira(livre, c[0], c[1]); let cheio = livre; for (const v of V) cheio = tira(cheio, v.u0, v.u1); for (const [a, b] of cheio) out.push([a, b, y0, y1]);
    for (const v of V) for (const [a, b] of livre) { const p = Math.max(a, v.u0), q = Math.min(b, v.u1); if (q - p < 0.1) continue; if (v.y0 - y0 > 0.1) out.push([p, q, y0, v.y0]); if (y1 - v.y1 > 0.1) out.push([p, q, v.y1, y1]); }
    return out;
  }
  // the order of the marbles, from the floor up: a plinth of porphyry, the dado of serpentine in its panels, the white ground above it
  function lambri(S, K, yL, sem) {
    K.linha('rodape', { y: 0, h: 0.30, perfil: [[0.05, 0], [0.05, 0.185], [0.068, 0.203], [0.070, 0.265], [0.05, 0.285], [0, 0.295]], sem });
    for (const k of LADOS) if (paredeDe(S, k)) { const F = S.lados[k]; K.parede(k, { de: 0.26, ate: yL - 0.06, tile: 'pavonazzetto', sai: 0.02 }); for (const [a, b] of campos(S, K, F, 0.36, yL - 0.16, sem && sem[k] ? sem[k].filter(q => q.y0 < yL).map(q => [q.u0, q.u1]) : null).filter(q => q[2] < 0.4 && q[3] > yL - 0.2)) { const n = Math.max(1, Math.round((b - a) / 1.5)), p = (b - a) / n; for (let i = 0; i < n; i++) painel(K, S.lados[k], a + p * i + 0.05, a + p * (i + 1) - 0.05, 0.37, yL - 0.19, 'serpentina', { w: 0.075 }); } }
    K.linha('moldura', { y: yL - 0.14, h: 0.14, sem, perfil: [[0.02, 0], [0.045, 0.02], [0.062, 0.06], [0.085, 0.09], [0.085, 0.135], [0.02, 0.14]] });
  }
  // the entablature round the walls, its foot at y: three fasciae, the garlands, the cornice of brackets; → its top
  function entablamento(S, K, y, o) {
    o = o || {}; const e = o.e || 1, ha = 0.24 * e, hf = 0.46 * e; K.linha('arquitrave', { y, h: ha, sai: 0.05, sem: o.sem }); K.linha('friso', { y: y + ha, h: hf, sai: 0.03, sem: o.sem }); K.linha('modilhao', { y: y + ha + hf, perfil: secaoM(e), sem: o.sem }); return y + ha + hf + HM * e;
  }
  // the panels of the wall's main storey: the great ones yellow — an inner frame of porphyry with the wreath, or the niche with its statue —,
  // the small ones porphyry and serpentine by turns
  function paineis(S, K, k, y0, y1, corta, o) {
    o = o || {}; const F = S.lados[k]; let n = 0, i = 0;
    for (const [a, b, c, d] of campos(S, K, F, y0, y1, corta)) { const w = b - a, h = d - c, m = Math.min(0.12, w * 0.1); if (w < 0.34 || h < 0.3) continue; const u = (a + b) / 2, u0 = a + m, u1 = b - m, v0 = c + m, v1 = d - m;
      // (a wide blind wall in three: the niche between two tall panels; the eagle where it is the axis)
      if (w > 3 && h > 2.9) { const l = Math.min(1.05, w * 0.25); painel(K, F, u0, u0 + l, v0, v1, 'porfiro', { w: 0.10 }); painel(K, F, u1 - l, u1, v0, v1, 'porfiro', { w: 0.10 }); painel(K, F, u0 + l + 0.12, u1 - l - 0.12, v0, v1, 'amarelo', { w: 0.12 }); if (o.eixo) miolo(S, K, F, u, c, d, w * 0.6); else nicho(S, K, k, u, (n++ & 1) ^ (k === 'dir' ? 1 : 0), y1); }
      else if (w > 1.55 && h > 2.9) { painel(K, F, u0, u1, v0, v1, 'amarelo', { w: 0.12 }); if (o.nicho) { nicho(S, K, k, u, o.troca ? 1 - (n & 1) : n & 1, y1); n++; } else miolo(S, K, F, u, c, d, w); }
      else if (w > 0.95 && h > 1.6) { painel(K, F, u0, u1, v0, v1, 'amarelo', { w: 0.10 }); if (o.miolo !== false) painel(K, F, u0 + 0.26, u1 - 0.26, v0 + 0.30, v1 - 0.30, 'porfiro', { w: 0.05, sai: 0.044, trim: 'ovos' }); }
      else painel(K, F, u0, u1, v0, v1, (i++ & 1) ? 'serpentina' : 'porfiro', { w: 0.08 }); }
  }
  function miolo(S, K, F, u, y0, y1, w) { const l = Math.min(0.62, w * 0.3), ym = (y0 + y1) / 2; painel(K, F, u - l, u + l, ym - Math.min(l * 1.35, (y1 - y0) / 2 - 0.4), ym + Math.min(l * 1.35, (y1 - y0) / 2 - 0.4), 'porfiro', { w: 0.07, sai: 0.044, trim: 'ovos' }); aguia(S, K, F, u, ym + 0.03, l * 1.5); }
  // (the eagle in its wreath, d across, its middle at y; nearer the wall within a body's reach: law 1)
  const aguia = (S, K, F, u, y, d) => K.modelo('aguia', { p: em(F, u, y + 0.05 * d / 1.23, 0.045), ry: giro(F), k: [d / 1.23, d / 1.23, y - d / 2 < 2.65 ? Math.min(d / 1.23, 0.4) : d / 1.23], corte: 'olho' });
  // (the niche on its corbels, over where a body walks, and in it the Victory or the trophy)
  function nicho(S, K, k, u, qual, y1) {
    const F = S.lados[k], ry = giro(F), e = Math.min(0.86, (y1 - 2.57 - 0.08) / 3.2), y = 2.57; if (e < 0.55 || !K.modelo('nicho', { p: em(F, u, y, 0.036), ry, k: e, corte: 'olho' })) return; const s = 0.80 * e;
    K.modelo(qual ? 'estatua-trofeu' : 'estatua-vitoria', { p: em(F, u, y + 0.422 * e, 0.036 + (qual ? 0.215 : 0.235) * e), ry, k: [s, s, s * 0.6], corte: 'olho' });
  }
  // (the pilaster of the candelabrum, standing on the dado; its picture never out of its shape)
  const candelabro = (S, K, k, u, y0, y1) => { const h = y1 - y0, w = 0.8 * h / 4; K.parede(k, { u0: u - w / 2, u1: u + w / 2, de: y0, ate: y1, mural: 'candelabro', sai: 0.05 }); return [u - w / 2, u + w / 2]; };

  // the plan's furniture of state in the people's own shapes
  const PECAS = { trono: 'trono', 'trono-estado': 'trono', estatua: 'estatua', 'braseiro-estado': 'braseiro', lampadario: 'lampadario', 'banco-corte': 'banco-corte', 'mesa-conselho': 'mesa-conselho', 'cadeira-alta': 'cadeira-alta', banco: 'banco-corte' };
  const AJUSTA = { 'banco-corte': 1, banco: 1, 'mesa-conselho': 1 };
  const pecas = (S, K) => { for (const it of S.itens) if (PECAS[it.kind]) K.item(it, PECAS[it.kind], { ajusta: !!AJUSTA[it.kind] }); };
  // the dais: its steps' faces the strip of porphyry and serpentine, its treads white; a plinth of its height along the wall to both sides, for the apse to stand on
  function estrado(S, K, larg) {
    const e = S.itens.find(q => q.kind === 'estrado-trono'); if (!e) return null; const n = 3, h = e.h / n, p = 0.3, x0 = e.x - e.w / 2, x1 = e.x + e.w / 2, z0 = e.z - e.d / 2, z1 = e.z + e.d / 2; K.toma(e);
    for (let k = 0; k < n; k++) { const zf = z1 - p * k; K.bloco([x0, h * k + 0.01, k === n - 1 ? z0 : zf - p - 0.02, x1, h * (k + 1) + 0.012, zf], { trim: 'degrau', topo: 'pavonazzetto', faces: 'xXZY', corte: 'trama' }); }
    K.bloco([x0 + 0.002, 0.01, z0, x1 - 0.002, h * (n - 1) + 0.02, z1 - p * (n - 1)], { trim: 'degrau', faces: 'xX', corte: 'trama' });
    if (larg) for (const s of [-1, 1]) for (let k = 0; k < n; k++) { const a = s < 0 ? -larg : x1 - 0.01, b = s < 0 ? x0 + 0.01 : larg; K.bloco([a, h * k + 0.01, z0, b, h * (k + 1) + 0.012, z0 + 0.59], { trim: 'degrau', topo: 'pavonazzetto', faces: k === n - 1 ? 'xXZY' : 'xXZ', corte: 'olho' }); }
    return { x0, x1, z0, z1, h: e.h };
  }
  // the pavement: slabs of veined marble at the sides, and down the middle the discs and squares in their braided border, the wheel among them
  function chao(S, K, r, roda, o) {
    o = o || {}; const W = S.W / 2, D = S.D / 2, b = 0.4; if (r[0] - -W > 0.02 || o.lajes) for (const q of [[-W, -D, r[0], D], [r[2], -D, W, D], [r[0], -D, r[2], r[1]], [r[0], r[3], r[2], D]]) if (q[2] - q[0] > 0.02 && q[3] - q[1] > 0.02) K.piso({ tile: 'pavonazzetto', r: q });
    K.cercadura('borda-piso', { r, w: b, y: 0.018 }); const m = [r[0] + b, r[1] + b, r[2] - b, r[3] - b]; K.piso({ tile: o.tile || 'piso', r: m, cor: o.cor });
    if (roda) { const k = Math.min(1.25, (m[2] - m[0]) / 3.2, (m[3] - m[1]) / 3.2); if (k > 0.4) K.medalhao('emblema', { x: roda[0], z: Math.max(m[1] + 1.6 * k, Math.min(m[3] - 1.6 * k, roda[1])), k, y: 0.021 }); }
  }

  function trono(S, K) {
    const W = S.W / 2, D = S.D / 2, cs = S.colunas, xs = [...new Set(cs.map(c => Math.round(c.x * 10) / 10))].filter(x => Math.abs(x) > 1).sort((a, b) => a - b); if (xs.length !== 2 || S.H < 8) return simples(S, K);
    const e = 0.32, x0 = xs[0] + e, x1 = xs[1] - e, xm = (x0 + x1) / 2, a = (x1 - x0) / 2 - 0.02, fu = 0.13, yV = Math.min(6.2, S.H - 0.05 - fu - a), yE = yV - 0.98, yT = Math.min(S.H - 0.3, 7.96), LF = S.lados.frente, FD = S.lados.fundo;
    molduras(S, K);
    // (over the portal the entablature gives way to the three lights: it stops at the columns' own)
    const altas = LF.vaos.some(v => v.tipo === 'janela' && v.y0 > 4.6 && Math.abs((v.u0 + v.u1) / 2) < x1); const sem = {}; if (altas) sem.frente = [{ u0: -x1 + 0.02, u1: -x0 - 0.02, y0: yE - 0.4, y1: S.H }];
    const ab = G.Nobre3D.modelo(S.povo, 'abside'), t = S.itens.find(q => q.as === 'trono'), livre = !FD.aberto && !FD.vaos.some(v => v.u0 < 2.7 && v.u1 > -2.7), comAbside = ab && t && livre && Math.abs(t.x) < 0.3;
    if (comAbside) sem.fundo = [{ u0: -2.3, u1: 2.3, y0: -1, y1: 4.0 }];
    lambri(S, K, 1.4, sem);
    for (const k of LADOS) if (paredeDe(S, k)) { const F = S.lados[k]; K.parede(F, { de: 1.34, ate: S.H, tile: 'pavonazzetto', sai: 0.018 }); }
    entablamento(S, K, yE, { sem });
    // the side walls answer the columns: a candelabrum before each, a niche in each bay that is free
    for (const k of ['esq', 'dir']) if (paredeDe(S, k)) { const F = S.lados[k], s = k === 'esq' ? -1 : 1, us = cs.filter(c => c.x * s > 1).map(c => c.z * F.u[1]).sort((p, q) => p - q), c = []; for (const u of us) if (F.vaos.every(v => u + 0.38 < v.u0 - MP + 0.03 || u - 0.38 > v.u1 + MP - 0.03)) c.push(candelabro(S, K, k, u, 1.41, yE + 0.005)); c.push([-F.len / 2, -F.len / 2 + 0.16], [F.len / 2 - 0.16, F.len / 2]); paineis(S, K, k, 1.44, yE, c, { nicho: true, troca: k === 'dir' }); }
    for (const k of ['fundo', 'frente']) if (paredeDe(S, k)) paineis(S, K, k, 1.44, altas && k === 'frente' ? yE - 0.42 : yE, xs.map(x => [Math.min(x * S.lados[k].u[0] - e, x * S.lados[k].u[0] + e), x * S.lados[k].u[0] + e]).concat(k === 'fundo' && comAbside ? [[-2.42, 2.42]] : []));
    // the attic over the entablature, in the aisles, and their flat coffers
    const lat = [[-W, xs[0] - e], [xs[1] + e, W]];
    for (const k of LADOS) if (paredeDe(S, k)) { const F = S.lados[k], fr = k === 'fundo' || k === 'frente', c = fr ? [[-e - xs[1], xs[1] + e]] : []; for (const [p, q, y0, y1] of campos(S, K, F, yV + 0.06, yT - 0.16, c)) { const n = Math.max(1, Math.round((q - p) / 2.3)), l = (q - p) / n; if (y1 - y0 > 0.6) for (let i = 0; i < n; i++) painel(K, F, p + l * i + 0.12, p + l * (i + 1) - 0.12, y0 + 0.14, y1 - 0.12, i & 1 ? 'porfiro' : 'serpentina', { w: 0.10 }); } }
    const nave = { u0: -x1 - e, u1: x1 + e, y0: yV, y1: S.H }; K.linha('ovos', { y: yT - 0.12, h: 0.12, sem: { fundo: [nave], frente: [nave] }, perfil: [[0.02, 0], [0.05, 0.02], [0.085, 0.08], [0.1, 0.12]] });
    for (const r of lat) K.abobada(Object.assign({}, CAIXAO, { r: [r[0], -D, r[1], D], y: yT - 0.02, flecha: 0.03, fundo: 0.12, nu: 2, nv: Math.round(S.D / ((r[1] - r[0]) / 2)) }));
    // the entablature on the columns, on its two faces, the attic over the aisles
    for (const x of xs) { const s = x < 0 ? 1 : -1; K.bloco([x - e, yE, -D, x + e, yE + 0.24, D], { trim: 'arquitrave', base: 'pavonazzetto', faces: 'xXy', corte: 'olho', teto: 1 }); for (const c of cs) if (Math.abs(c.x - x) < 0.3) { const p = cs.filter(q => Math.abs(q.x - x) < 0.3 && q.z > c.z + 0.5).sort((q, w) => q.z - w.z)[0]; if (p) K.cercadura('moldura', { r: [x - e + 0.07, c.z + 0.66, x + e - 0.07, p.z - 0.66], w: 0.10, y: yE - 0.008, teto: 1 }); }
      K.bloco([x - e + 0.015, yE + 0.24, -D, x + e - 0.015, yE + 0.70, D], { trim: 'friso', faces: 'xX', corte: 'olho', teto: 1 });
      // (its cornice turns back before a tall window it would cross)
      const g = q => LF.vaos.some(v => v.tipo === 'janela' && v.y1 > yE + 0.6 && v.y0 < yV && -v.u1 < q + 0.32 && -v.u0 > q - 0.32) ? D - 0.68 : D;
      for (const d of [-1, 1]) { const a = x + d * (e - 0.015), y = yE + 0.70, zf = g(a), C = [[a, y, zf], [a, y, -D]]; if (zf < D) C.unshift([x, y, zf]); K.varre(MODILHAO, d > 0 ? C : C.reverse(), { trim: 'modilhao', corte: 'olho' }); }
      const F = { lado: 'atico', len: S.D, o: [x - s * (e - 0.05), 0], u: [0, -s], n: [-s, 0], h: S.H, vaos: [] }; K.parede(F, { de: yV - 0.04, ate: yT + 0.2, tile: 'pavonazzetto', sai: 0.004 }); for (let i = 0; i < 4; i++) painel(K, F, -D + S.D / 4 * i + 0.12, -D + S.D / 4 * (i + 1) - 0.12, yV + 0.20, yT - 0.28, i & 1 ? 'porfiro' : 'serpentina', { w: 0.10 }); }
    for (const c of cs) K.coluna(c, { kBase: 0.96, ate: yE + 0.012, ry: Math.floor(S.dado(c.z * 10 + c.x) * 4) * Math.PI / 2 });
    // the vault, its archivolts on the two lunettes
    K.abobada(Object.assign({}, CAIXAO, { r: [xm - a - 0.02, -D, xm + a + 0.02, D], y: yV, fundo: fu, nu: 7, nv: 7 }));
    if (altas) { K.linha('acantos', { lados: ['frente'], de: -x1, ate: -x0, y: yE - 0.36, h: 0.36, sai: 0.05, vaos: false }); K.linha('moldura', { lados: ['frente'], de: -x1, ate: -x0, y: yE, h: 0.14, sai: 0.09, vaos: false });
      const js = LF.vaos.filter(v => v.tipo === 'janela' && v.y0 > 4.6 && Math.abs((v.u0 + v.u1) / 2) < x1); for (let i = 0; i + 1 < js.length; i++) { const p = js[i].u1 + 0.13, q = js[i + 1].u0 - 0.13, m = (p + q) / 2, h = js[i].y1 - js[i].y0 + 0.2, l = Math.min(q - p, h / 5); if (l > 0.2) K.parede(LF, { u0: m - l / 2, u1: m + l / 2, de: js[i].y0 - 0.1, ate: js[i].y0 - 0.1 + l * 5, mural: 'candelabro', sai: 0.04 }); } }
    const es = estrado(S, K, comAbside ? 2.39 : 0);
    // (the apse: its cornice runs on into the entablature's)
    if (comAbside) { const y0 = es ? es.h + 0.012 : 0.012, k = (yV - y0) / 6.1, F = FD; K.modelo('abside', { p: [0, y0, -D + 0.01], k: [k, k, 0.78], corte: 'olho' }); K.parede(F, { u0: -2.1, u1: 2.1, de: y0, ate: y0 + 3.25, tile: 'pavonazzetto', sai: 0.03 }); painel(K, FD, -1.55, 1.55, y0 + 0.88, y0 + 2.95, 'serpentina', { w: 0.14, sai: 0.05 }); painel(K, FD, -1.55, 1.55, y0 + 0.12, y0 + 0.77, 'porfiro', { w: 0.09, sai: 0.05 });
      aguia(S, K, F, 0, yV + 1.18, 1.72); }
    // the lunettes: porphyry under an archivolt, the eagle of the state in the one over the throne
    if (paredeDe(S, 'fundo')) K.parede(FD, { u0: -xm - a, u1: -xm + a, de: yV - 0.02, ate: yV + a, tile: 'porfiro', sai: 0.028 });
    for (const k of ['fundo', 'frente']) if (paredeDe(S, k)) K.arco(k, { u: xm * S.lados[k].u[0], y: yV, raio: a - 0.15, w: 0.14, trim: 'moldura', sai: 0.05 });
    for (const it of S.itens) { const n = PECAS[it.kind]; if (!n) continue; const s = it.kind === 'lampadario' && comAbside && Math.abs(it.x) > 1.6 && Math.abs(it.x) < 1.9 ? Object.assign({}, it, { x: Math.sign(it.x) * 1.56, z: it.z + 0.12 }) : it; K.item(s, n, { ajusta: !!AJUSTA[it.kind] }); }
    if (t) { const z = t.z + 0.82; if (es) K.modelo('escabelo', { p: [t.x, t.y + 0.012, z] }); }
    const z0 = es ? es.z1 + 0.10 : -D + 1; chao(S, K, [xs[0] + 0.62, z0, xs[1] - 0.62, D - 0.10], [0, z0 + 2.1]); K.fachos();
  }
  function simples(S, K) { return conselho(S, K); }

  // the lesser rooms, all from the same order: the dado, the panels between candelabra, a lighter entablature under a vault or a flat ceiling
  function sala(S, K, o) {
    const W = S.W / 2, D = S.D / 2, baixa = S.H < 6.5, yL = baixa ? 0.95 : 1.2; let tJ = 0; for (const k of LADOS) for (const v of K.vaos(k)) if (v.y1 < S.H - 0.5) tJ = Math.max(tJ, v.y1 + (v.tipo === 'janela' ? MJ : MP));
    molduras(S, K); lambri(S, K, yL);
    const a = W, fu = 0.12; let yC, teto = 0; // (the vault along the room, sprung over the windows; where they leave it no room, flat coffers)
    if (!baixa) { const y = Math.max(o.yV || 6.4, tJ + 0.33), fl = Math.min(a * (o.arco || 0.62), S.H - 0.05 - fu - y); if (fl > 0.6) { const R = (a * a + fl * fl) / (2 * fl), arc = 2 * R * Math.asin(Math.min(1, a / R)); const nu = Math.max(2, Math.round(arc / 1.36)); K.abobada(Object.assign({}, CAIXAO, { r: [-W, -D, W, D], y, flecha: fl, fundo: fu, nu, nv: Math.max(1, Math.round(S.D / (arc / nu))) })); yC = y; teto = 'a'; ob(S).fl = fl; } }
    if (!teto) { const nu = Math.max(1, Math.round(S.W / 1.3)); yC = S.H - 0.05 - fu - 0.02; K.abobada(Object.assign({}, CAIXAO, { r: [-W, -D, W, D], y: yC, flecha: 0.02, fundo: fu, nu, nv: Math.max(1, Math.round(S.D / (S.W / nu))) })); }
    const e = baixa ? 0.62 : 0.8, yE = yC - 0.98 * e + (teto ? 0 : 0.03); return { W, D, baixa, yL, yC, yE, e, teto, tJ };
  }
  const OB = new WeakMap(), ob = S => { let q = OB.get(S); if (!q) OB.set(S, q = {}); return q; };
  // the walls of a room from the dado to its entablature: white marble, and the panels in one storey or, in a tall one, two, a band of acanthus between
  function muro(S, K, A) {
    for (const k of LADOS) if (paredeDe(S, k)) K.parede(k, { de: A.yL - 0.06, ate: S.H, tile: 'pavonazzetto', sai: 0.018 }); entablamento(S, K, A.yE, { e: A.e });
  }
  const PIL = 0.72; // (a pilaster's width)
  function ordem(S, K, A, o) {
    o = o || {}; const y0 = A.yL + 0.03, alto = A.yE - y0, dois = alto > 4.6, y1 = dois ? y0 + 3.62 : A.yE, y2 = dois ? y1 + 0.36 : 0;
    if (dois) K.linha('acantos', { y: y1, h: 0.36, sai: 0.045 });
    for (const k of LADOS) if (paredeDe(S, k)) { const F = S.lados[k], c = [], w = 0.8 * (y1 - y0) / 4;
      // a candelabrum in the middle of every pier wide enough, and at the ends of a blind wall; the panels take what is left
      for (const [a, b, p, q] of campos(S, K, F, y0, y1)) if ((!o.cand || o.cand.includes(k)) && p === y0 && q === y1 && b - a > w + 0.08) { const l = b - a, us = l < 1.5 ? [(a + b) / 2] : l > 3.4 ? (o.eixo === k ? [-1, 1].map(s => (a + b) / 2 + s * Math.min(l / 2 - w / 2 - 0.05, 1.55)) : [a + w / 2 + 0.05, b - w / 2 - 0.05]) : []; for (const u of us) c.push(candelabro(S, K, k, u, y0, y1)); }
      paineis(S, K, k, y0, y1, c, { eixo: o.eixo === k });
      if (dois) for (const [a, b, p, q] of campos(S, K, F, y2, A.yE)) { const n = Math.max(1, Math.round((b - a) / 2.2)), l = (b - a) / n; for (let i = 0; i < n; i++) painel(K, F, a + l * i + 0.1, a + l * (i + 1) - 0.1, p + 0.1, q - 0.1, (i + LADOS.indexOf(k)) & 1 ? 'porfiro' : 'serpentina', { w: 0.10 }); } }
  }
  const tapete = (S, K, A, o) => chao(S, K, [-A.W + 0.02, -A.D + 0.02, A.W - 0.02, A.D - 0.02], null, o);
  // the council: the great table its hero; the same marbles under a vault that comes lower, the eagle behind the head seat
  function conselho(S, K) {
    if (S.H < 6.5) return aposento(S, K); const A = sala(S, K, { arco: 0.62, yV: 6.0 }), h = S.itens.find(q => q.kind === 'cadeira-alta' && Math.abs(q.z + S.D / 2) < 2 && Math.abs(q.x) < 0.4); muro(S, K, A); ordem(S, K, A, { eixo: h ? 'fundo' : null, cand: ['fundo', 'frente'] }); pecas(S, K); lunetas(S, K, A);
    // (a quiet floor under the table: the veined slabs, a border round the room and another round the table and its seats)
    tapete(S, K, A, { tile: 'pavonazzetto' }); const m = S.itens.find(q => q.kind === 'mesa-conselho'); if (m) { const g = Math.abs(Math.sin(m.ry || 0)) > 0.7, a = (g ? m.d : m.w) / 2 + 1.0, b = (g ? m.w : m.d) / 2 + 0.75, R = [Math.max(-A.W + 0.5, m.x - a), Math.max(-A.D + 0.5, m.z - b), Math.min(A.W - 0.5, m.x + a), Math.min(A.D - 0.5, m.z + b)]; K.cercadura('borda-piso', { r: R, w: 0.4, y: 0.021 }); K.piso({ tile: 'serpentina', r: [R[0] + 0.4, R[1] + 0.4, R[2] - 0.4, R[3] - 0.4], y: 0.020 }); }
    K.fachos({ k: 0.8 });
  }
  // the audience: calmer — the same walls, the wheel in the floor before who hears
  function audiencia(S, K) {
    const A = sala(S, K, { arco: 0.62, yV: 6.0 }); muro(S, K, A); ordem(S, K, A, { eixo: 'fundo', cand: ['fundo'] }); pecas(S, K); lunetas(S, K, A);
    const m = Math.min(1.1, A.W - 1.1); chao(S, K, [-Math.min(A.W - 0.9, 2.3), -A.D + 1.0, Math.min(A.W - 0.9, 2.3), A.D - 1.0], m > 0.6 && S.W > 5 ? [0, 0] : null); K.fachos();
  }
  const vestibulo = conselho;
  // (the end walls under a vault: porphyry, an archivolt, the eagle; calma: a chamber's, plain serpentine)
  function lunetas(S, K, A, calma) {
    const fl = ob(S).fl; if (!A.teto || !fl) return; const R = (A.W * A.W + fl * fl) / (2 * fl), c = A.yC + fl - R; for (const k of ['fundo', 'frente']) if (paredeDe(S, k)) { const F = S.lados[k]; if (F.vaos.some(v => v.y1 > A.yC - 0.05)) continue; K.parede(F, { de: A.yC - 0.02, ate: S.H, tile: calma ? 'serpentina' : 'porfiro', sai: 0.028 }); const f = Math.asin(Math.min(1, (A.W - 0.02) / R)); K.arco(k, { u: 0, y: c, raio: R - 0.13, w: 0.12, trim: 'moldura', sai: 0.05, de: Math.PI / 2 - f, ate: Math.PI / 2 + f }); const d = Math.min(1.5, fl * 0.62); if (d > 0.5 && !calma) aguia(S, K, F, 0, A.yC + fl * 0.46, d); }
  }
  // (a bed: the court's couches laid side by side, as many as its width holds — the ivory, the lion's feet, the purple —, at the height one lies)
  function leito(S, K, it) {
    const M = G.Nobre3D.modelo(S.povo, 'banco-corte'); if (!M) return; const b = M.box, bw = b[3] - b[0], bd = b[5] - b[2], n = Math.max(1, Math.round(it.w / bd)), l = it.w / n, a = it.ry || 0, c = Math.cos(a), s = Math.sin(a);
    let ok = true; for (let i = 0; i < n; i++) { const o = (i + 0.5) * l - it.w / 2; ok = K.modelo('banco-corte', { p: [it.x + c * o, (it.y || 0) + 0.012, it.z - s * o], ry: a + Math.PI / 2, k: [it.d / bw, it.h / b[4], l / bd] }) && ok; } if (ok) K.toma(it);
  }
  // the banquet and the chambers: a garden painted round the room, over the dado, under the entablature
  function comJardim(S, K, o) {
    const A = sala(S, K, { arco: 0.55, yV: 6.0 }); muro(S, K, A); const y0 = A.yL - 0.01, y1 = Math.min(A.yE, y0 + 3), y2 = y1 + 0.36; jardim(S, K, y0, y1);
    if (A.yE - y1 > 0.5) { K.linha('acantos', { y: y1, h: 0.36, sai: 0.045 }); for (const k of LADOS) if (paredeDe(S, k)) for (const [a, b, p, q] of campos(S, K, S.lados[k], y2, A.yE)) { const n = Math.max(1, Math.round((b - a) / 2.2)), l = (b - a) / n; for (let i = 0; i < n; i++) painel(K, S.lados[k], a + l * i + 0.1, a + l * (i + 1) - 0.1, p + 0.1, q - 0.1, i & 1 ? 'serpentina' : 'amarelo', { w: 0.10 }); } }
    pecas(S, K); for (const it of S.itens) if (it.kind === 'cama' || it.kind === 'cama-casal') leito(S, K, it); lunetas(S, K, A, true); if (o.festa) tapete(S, K, A); else tapete(S, K, A, { tile: 'pavonazzetto' }); K.fachos({ k: 0.7 });
  }
  // (a table of the plan in marble: a slab with a carved edge on two trestles of yellow, what is laid on it where it was)
  function mesaPedra(S, K, it) {
    const g = Math.abs(Math.sin(it.ry || 0)) > 0.7, w = (g ? it.d : it.w) / 2, d = (g ? it.w : it.d) / 2, x = it.x, z = it.z, y = it.y || 0, h = y + it.h, e = 0.07; K.toma(it);
    K.bloco([x - w, h - e, z - d, x + w, h, z + d], { trim: 'moldura', topo: 'pavonazzetto', base: 'pavonazzetto', faces: 'xXzZyY', corte: 'trama' });
    for (const s of [-1, 1]) { const c = g ? z + s * d * 0.62 : x + s * w * 0.62, B = (a, l, y0, y1, q) => K.bloco(g ? [x - l, y0, c - a, x + l, y1, c + a] : [c - a, y0, z - l, c + a, y1, z + l], Object.assign({ faces: 'xXzZY', corte: 'trama' }, q)); const l = (g ? w : d); B(0.07, l * 0.86, y + 0.012, y + 0.09, { tile: 'pavonazzetto', topo: 'pavonazzetto' }); B(0.045, l * 0.72, y + 0.09, h - e, { tile: 'amarelo' }); }
  }
  function banquete(S, K) { for (const it of S.itens) if (it.kind === 'mesa') mesaPedra(S, K, it); comJardim(S, K, { festa: 1 }); }
  function aposento(S, K) { comJardim(S, K, {}); }
  // the painted garden round a room, from the dado up: whole repeats a side, the sky cut by what is over it
  function jardim(S, K, y0, y1) { for (const k of LADOS) if (paredeDe(S, k)) { const F = S.lados[k], n = Math.max(1, Math.round(F.len / 6)), l = F.len / n; for (let i = 0; i < n; i++) K.parede(k, { u0: -F.len / 2 + l * i, u1: -F.len / 2 + l * (i + 1), de: y0, ate: y1, mural: 'jardim', ay: 0, sai: 0.03 }); } }
  Sa.estilo('romano', { trono, conselho, audiencia, banquete, vestibulo, aposento });
})(window.G);
