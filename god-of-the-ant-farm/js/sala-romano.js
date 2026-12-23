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
//  lower, warmer vault, the arms of the beaten in its lunettes. The
//  audience, calmer, the wreath of oak; the banquet and the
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
  const ALVO = [1.15, 1.72, 4.4]; // (the honey of the yellow marble washed to a pale alabaster: the field behind the throne)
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
      // (a wide blind wall in three: the niche between two tall panels; the wreath where it is the axis)
      if (w > 3 && h > 2.9) { const l = Math.min(1.05, w * 0.25); painel(K, F, u0, u0 + l, v0, v1, 'porfiro', { w: 0.10 }); painel(K, F, u1 - l, u1, v0, v1, 'porfiro', { w: 0.10 }); painel(K, F, u0 + l + 0.12, u1 - l - 0.12, v0, v1, 'amarelo', { w: 0.12 }); if (o.eixo) miolo(S, K, F, u, c, d, w * 0.6); else nicho(S, K, k, u, (n++ & 1) ^ (k === 'dir' ? 1 : 0), y1); }
      else if (w > 1.55 && h > 2.9) { painel(K, F, u0, u1, v0, v1, 'amarelo', { w: 0.12 }); if (o.nicho) { nicho(S, K, k, u, o.troca ? 1 - (n & 1) : n & 1, y1); n++; } else miolo(S, K, F, u, c, d, w); }
      else if (w > 0.95 && h > 1.6) { painel(K, F, u0, u1, v0, v1, 'amarelo', { w: 0.10 }); if (o.miolo !== false) painel(K, F, u0 + 0.26, u1 - 0.26, v0 + 0.30, v1 - 0.30, 'porfiro', { w: 0.05, sai: 0.044, trim: 'ovos' }); }
      else painel(K, F, u0, u1, v0, v1, (i++ & 1) ? 'serpentina' : 'porfiro', { w: 0.08 }); }
  }
  function miolo(S, K, F, u, y0, y1, w) { const l = Math.min(0.62, w * 0.3), ym = (y0 + y1) / 2; painel(K, F, u - l, u + l, ym - Math.min(l * 1.35, (y1 - y0) / 2 - 0.4), ym + Math.min(l * 1.35, (y1 - y0) / 2 - 0.4), 'porfiro', { w: 0.07, sai: 0.044, trim: 'ovos' }); coroa(K, F, u, ym, l * 1.55); }
  // (the wreath of oak of who saved a citizen, d tall, its middle at y; the arms of the peoples beaten, under a helmet, h tall, on their post. The eagle is the throne's alone)
  const coroa = (K, F, u, y, d) => K.modelo('coroa-templo', { p: em(F, u, y - d * 0.51, 0.05), ry: giro(F), k: [d / 0.77, d / 0.77, 1], corte: 'olho' });
  const armas = (K, F, u, y, h) => K.modelo('trofeu-fora', { p: em(F, u, y, 0.13), ry: giro(F), k: [h / 1.87, h / 1.87, 0.42], corte: 'olho' });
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
    if (roda) { const k = Math.min(1.25, (m[2] - m[0]) / 3.2, (m[3] - m[1]) / 3.2); if (k > 0.4) K.medalhao('emblema', { cor: '#b7b1a8', x: roda[0], z: Math.max(m[1] + 1.6 * k, Math.min(m[3] - 1.6 * k, roda[1])), k, y: 0.021 }); }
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
    for (const k of LADOS) if (paredeDe(S, k)) { const F = S.lados[k], u = 2.5 * (yV - 0.012 - ((S.itens.find(q => q.kind === 'estrado-trono') || { h: 0 }).h)) / 6.1 - 0.05, p = { de: 1.34, ate: S.H, tile: 'pavonazzetto', sai: 0.018 }; if (k !== 'fundo' || !comAbside) K.parede(F, p); else for (const q of [{ u1: -u }, { u0: u }, { u0: -u, u1: u, de: yV - 0.06 }, { u0: -1.7, u1: 1.7, de: 3.2, ate: yV - 0.05, sai: 0.006 }]) K.parede(F, Object.assign({}, p, q)); } // (behind the apse only the thinnest skin, for who looks up into the shell: the relief of its shoulders is thinner than a facing)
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
    for (const c of cs) K.coluna(c, { cor: [1.10, 1.02, 0.86], kBase: 0.96, ate: yE + 0.012, ry: Math.floor(S.dado(c.z * 10 + c.x) * 4) * Math.PI / 2 });
    // the vault, its archivolts on the two lunettes
    K.abobada(Object.assign({}, CAIXAO, { r: [xm - a - 0.02, -D, xm + a + 0.02, D], y: yV, fundo: fu, nu: 7, nv: 7 }));
    if (altas) { K.linha('acantos', { lados: ['frente'], de: -x1, ate: -x0, y: yE - 0.36, h: 0.36, sai: 0.05, vaos: false }); K.linha('moldura', { lados: ['frente'], de: -x1, ate: -x0, y: yE, h: 0.14, sai: 0.09, vaos: false });
      const js = LF.vaos.filter(v => v.tipo === 'janela' && v.y0 > 4.6 && Math.abs((v.u0 + v.u1) / 2) < x1); for (let i = 0; i + 1 < js.length; i++) { const p = js[i].u1 + 0.13, q = js[i + 1].u0 - 0.13, m = (p + q) / 2, h = js[i].y1 - js[i].y0 + 0.2, l = Math.min(q - p, h / 5); if (l > 0.2) K.parede(LF, { u0: m - l / 2, u1: m + l / 2, de: js[i].y0 - 0.1, ate: js[i].y0 - 0.1 + l * 5, mural: 'candelabro', sai: 0.04 }); } }
    const es = estrado(S, K, comAbside ? 2.39 : 0);
    // (the apse: its cornice runs on into the entablature's)
    // (behind who sits, the lightest wall of the hall: the throne is read against it from the door; the dark marbles only draw its edge)
    if (comAbside) { const y0 = es ? es.h + 0.012 : 0.012, k = (yV - y0) / 6.1, F = FD; K.modelo('abside', { p: [0, y0, -D + 0.022], k: [k, k, 0.78], corte: 'olho' }); K.parede(F, { u0: -2.1, u1: 2.1, de: y0, ate: y0 + 3.25, tile: 'pavonazzetto', sai: 0.03 }); painel(K, FD, -1.58, 1.58, y0 + 0.80, y0 + 2.98, 'serpentina', { w: 0.10, sai: 0.042 }); painel(K, FD, -1.36, 1.36, y0 + 1.02, y0 + 2.76, 'amarelo', { w: 0.09, sai: 0.056, cor: ALVO }); painel(K, FD, -1.58, 1.58, y0 + 0.12, y0 + 0.72, 'porfiro', { w: 0.09, sai: 0.05 }); }
    // (over the throne the eagle of the state, whole, its globe on the apse's cornice, its wings before the wreath of oak)
    if (paredeDe(S, 'fundo')) { const h = Math.min(1.9, a - 0.45), y = comAbside ? yV + 0.01 : yV + 0.2, zA = comAbside ? 0.27 : 0.16; K.modelo('coroa-templo', { p: [xm, y + h * 0.10, -D + 0.036], k: [h * 1.15, h * 1.15, 1.6], corte: 'olho' }); K.modelo('aguia-fora', { p: [xm, y, -D + zA], k: [h / 1.64, h / 1.64, h / 1.64 * (comAbside ? 0.95 : 0.5)], corte: 'olho' }); }
    // the lunettes: porphyry under an archivolt, 
    if (paredeDe(S, 'fundo')) K.parede(FD, { u0: -xm - a, u1: -xm + a, de: yV - 0.02, ate: yV + a, tile: 'porfiro', sai: 0.028 });
    for (const k of ['fundo', 'frente']) if (paredeDe(S, k)) K.arco(k, { u: xm * S.lados[k].u[0], y: yV, raio: a - 0.15, w: 0.14, trim: 'moldura', sai: 0.05 });
    for (const it of S.itens) { const n = PECAS[it.kind]; if (!n) continue; const s = it.kind === 'lampadario' && comAbside && Math.abs(it.x) > 1.6 && Math.abs(it.x) < 1.9 ? Object.assign({}, it, { x: Math.sign(it.x) * 1.56, z: it.z + 0.12 }) : it; K.item(s, n, { ajusta: !!AJUSTA[it.kind], cor: n === 'trono' ? [1.36, 1.30, 1.22] : undefined }); } // (the seat of the state a tone lighter than its sheet: it is what the door sees)
    if (t) { const z = t.z + 0.82; if (es) K.modelo('escabelo', { p: [t.x, t.y + 0.012, z] }); }
    const z0 = es ? es.z1 + 0.10 : -D + 1; chao(S, K, [xs[0] + 0.62, z0, xs[1] - 0.62, D - 0.10], [0, z0 + 2.1], { cor: '#c6c0b6' }); K.fachos();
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
    if (S.H < 6.5) return aposento(S, K); const A = sala(S, K, { arco: 0.62, yV: 6.0 }), h = S.itens.find(q => q.kind === 'cadeira-alta' && Math.abs(q.z + S.D / 2) < 2 && Math.abs(q.x) < 0.4); muro(S, K, A); ordem(S, K, A, { eixo: h ? 'fundo' : null, cand: ['fundo', 'frente'] }); pecas(S, K); lunetas(S, K, A, armas);
    // (a quiet floor under the table: the veined slabs, a border round the room and another round the table and its seats)
    tapete(S, K, A, { tile: 'pavonazzetto' }); const m = S.itens.find(q => q.kind === 'mesa-conselho'); if (m) { const g = Math.abs(Math.sin(m.ry || 0)) > 0.7, a = (g ? m.d : m.w) / 2 + 1.0, b = (g ? m.w : m.d) / 2 + 0.75, R = [Math.max(-A.W + 0.5, m.x - a), Math.max(-A.D + 0.5, m.z - b), Math.min(A.W - 0.5, m.x + a), Math.min(A.D - 0.5, m.z + b)]; K.cercadura('borda-piso', { r: R, w: 0.4, y: 0.021 }); K.piso({ tile: 'serpentina', r: [R[0] + 0.4, R[1] + 0.4, R[2] - 0.4, R[3] - 0.4], y: 0.020 }); }
    K.fachos({ k: 0.8 });
  }
  // the audience: calmer — the same walls, the wheel in the floor before who hears
  function audiencia(S, K) {
    const A = sala(S, K, { arco: 0.62, yV: 6.0 }); muro(S, K, A); ordem(S, K, A, { eixo: 'fundo', cand: ['fundo'] }); pecas(S, K); lunetas(S, K, A, coroa);
    const m = Math.min(1.1, A.W - 1.1); chao(S, K, [-Math.min(A.W - 0.9, 2.3), -A.D + 1.0, Math.min(A.W - 0.9, 2.3), A.D - 1.0], m > 0.6 && S.W > 5 ? [0, 0] : null); K.fachos();
  }
  const vestibulo = conselho;
  // (the end walls under a vault: porphyry, an archivolt, the room's sign; without one, a chamber's, plain serpentine)
  function lunetas(S, K, A, sinal) {
    const fl = ob(S).fl; if (!A.teto || !fl) return; const R = (A.W * A.W + fl * fl) / (2 * fl), c = A.yC + fl - R; for (const k of ['fundo', 'frente']) if (paredeDe(S, k)) { const F = S.lados[k]; if (F.vaos.some(v => v.y1 > A.yC - 0.05)) continue; K.parede(F, { de: A.yC - 0.02, ate: S.H, tile: sinal ? 'porfiro' : 'serpentina', sai: 0.028 }); const f = Math.asin(Math.min(1, (A.W - 0.02) / R)); K.arco(k, { u: 0, y: c, raio: R - 0.13, w: 0.12, trim: 'moldura', sai: 0.05, de: Math.PI / 2 - f, ate: Math.PI / 2 + f }); const d = Math.min(1.5, fl * 0.62); if (d > 0.5 && sinal) sinal(K, F, 0, A.yC + fl * (sinal === armas ? 0.08 : 0.46), sinal === armas ? fl * 0.80 : d); }
  }
  // the banquet and the chambers: a garden painted round the room, over the dado, under the entablature
  function comJardim(S, K, o) {
    const A = sala(S, K, { arco: 0.55, yV: 6.0 }); muro(S, K, A); const y0 = A.yL - 0.01, y1 = Math.min(A.yE, y0 + 3), y2 = y1 + 0.36; jardim(S, K, y0, y1);
    if (A.yE - y1 > 0.5) { K.linha('acantos', { y: y1, h: 0.36, sai: 0.045 }); for (const k of LADOS) if (paredeDe(S, k)) for (const [a, b, p, q] of campos(S, K, S.lados[k], y2, A.yE)) { const n = Math.max(1, Math.round((b - a) / 2.2)), l = (b - a) / n; for (let i = 0; i < n; i++) painel(K, S.lados[k], a + l * i + 0.1, a + l * (i + 1) - 0.1, p + 0.1, q - 0.1, i & 1 ? 'serpentina' : 'amarelo', { w: 0.10 }); } }
    pecas(S, K); lunetas(S, K, A); if (o.festa) tapete(S, K, A); else tapete(S, K, A, { tile: 'pavonazzetto' }); K.fachos({ k: 0.7 });
  }
  // (a table of the plan in marble: a slab with a carved edge on two trestles of yellow, what is laid on it where it was)
  function mesaPedra(S, K, it, cor) {
    const g = Math.abs(Math.sin(it.ry || 0)) > 0.7, w = (g ? it.d : it.w) / 2, d = (g ? it.w : it.d) / 2, x = it.x, z = it.z, y = it.y || 0, h = y + it.h, e = 0.07; K.toma(it);
    K.bloco([x - w, h - e, z - d, x + w, h, z + d], { trim: 'moldura', topo: 'pavonazzetto', base: 'pavonazzetto', faces: 'xXzZyY', corte: 'trama', cor });
    for (const s of [-1, 1]) { const c = g ? z + s * d * 0.62 : x + s * w * 0.62, B = (a, l, y0, y1, q) => K.bloco(g ? [x - l, y0, c - a, x + l, y1, c + a] : [c - a, y0, z - l, c + a, y1, z + l], Object.assign({ faces: 'xXzZY', corte: 'trama', cor }, q)); const l = (g ? w : d); B(0.07, l * 0.86, y + 0.012, y + 0.09, { tile: 'pavonazzetto', topo: 'pavonazzetto' }); B(0.045, l * 0.72, y + 0.09, h - e, { tile: 'amarelo' }); }
  }
  // (a bed of the plan: turned legs of bronze, rails with the laurel, a mattress under a cover of purple with its yellow hem, the pillow at
  //  a head of marble with its carved edge; the top of it where the plan's is)
  function leito(S, K, it) {
    const c = Math.round(Math.cos(it.ry || 0)), s = Math.round(Math.sin(it.ry || 0)), g = !!s, w = it.w / 2, d = it.d / 2, y = it.y || 0, h = it.h, at = (a, b) => [it.x + a * c + b * s, it.z - a * s + b * c]; if (!c === !s) return; K.toma(it);
    const B = (a0, y0, b0, a1, y1, b1, q) => { const [p, m] = at(a0, b0), [n, o] = at(a1, b1); K.bloco([Math.min(p, n), y + y0, Math.min(m, o), Math.max(p, n), y + y1, Math.max(m, o)], Object.assign({ faces: 'xXzZY', corte: 'trama' }, q)); }, pano = (cor, q) => Object.assign({ tile: 'liso-fora', topo: 'liso-fora', cor }, q);
    for (const a of [-1, 1]) for (const b of [-1, 1]) { const [x, z] = at(a * (w - 0.07), b * (d - 0.07)); K.torno([[0.045, 0], [0.055, 0.03], [0.022, 0.07], [0.048, 0.13], [0.026, 0.19], [0.05, h - 0.27]], { p: [x, y, z], tile: 'liso-fora', cor: '#8a6230', n: 14 }); }
    B(-w, h - 0.29, -d, w, h - 0.15, d, { trim: 'louro', topo: 'pavonazzetto', base: 'pavonazzetto', faces: 'xXzZyY' }); B(-w + 0.03, h - 0.15, -d + 0.07, w - 0.03, h - 0.02, d - 0.03, pano('#e9dcc2')); B(-w + 0.005, h - 0.13, -d + 0.52, w - 0.005, h, d - 0.005, pano('#6d2338')); B(-w, h - 0.135, -d + 0.52, w, h + 0.004, -d + 0.62, pano('#c99a44')); B(-w + 0.10, h - 0.03, -d + 0.09, w - 0.10, h + 0.07, -d + 0.42, pano('#8c3446'));
    B(-w, h - 0.29, -d, w, h + 0.36, -d + 0.06, { tile: 'amarelo', faces: 'xXzZ', cor: '#f6e6c8' }); B(-w - 0.02, h + 0.34, -d - 0.01, w + 0.02, h + 0.44, -d + 0.08, { trim: 'ovos', topo: 'pavonazzetto', base: 'pavonazzetto', faces: 'xXzZyY' });
  }
  // the temple's hall: a wide vault of coffers over pilasters of red marble, the rite carved at the two sides of the shrine — a pediment of
  // the she-wolf on two of them, under it the goddess, on her base —, the altar before her, benches of marble, the frieze of garlands
  // and the skulls of oxen all round. No eagle: that is the state's
  function nave(S, K) {
    const DIA = [1.4, 1.35, 1.24], // (a hall lit by its door alone: its walls a third lighter than their sheets)
       W = S.W / 2, D = S.D / 2; if (S.H < 7 || S.W < 7) return conselho(S, K);
    const fu = 0.14, fl = Math.min(2.5, W * 0.40), yV = S.H - 0.06 - fu - fl, yE = yV - 1.04, yL = 1.14, FD = S.lados.fundo, im = S.itens.find(q => q.kind === 'idolo'), al = S.itens.find(q => q.kind === 'altar'), LP = 0.56, xE = 1.66;
    const R = (W * W + fl * fl) / (2 * fl), arc = 2 * R * Math.asin(Math.min(1, W / R)), nu = Math.max(3, Math.round(arc / 1.55)); molduras(S, K); lambri(S, K, yL);
    for (const k of LADOS) if (paredeDe(S, k)) K.parede(k, { de: yL - 0.06, ate: S.H, tile: 'pavonazzetto', sai: 0.018, cor: DIA });
    K.linha('arquitrave', { y: yE, h: 0.24, sai: 0.06 }); K.linha(K.tem('trim', 'friso-templo') ? 'friso-templo' : 'friso', { y: yE + 0.24, h: 0.56, sai: 0.04 }); K.linha('modilhao', { y: yE + 0.80, perfil: secaoM(0.92) });
    K.abobada(Object.assign({}, CAIXAO, { r: [-W, -D, W, D], y: yV, flecha: fl, fundo: fu, nu, nv: Math.max(2, Math.round(S.D / (arc / nu))) }));
    // (a pilaster: its foot on the dado, one shaft of red breccia, the head of acanthus)
    const VEIO = K.tem('tile', 'brecha') ? 'brecha' : 'porfiro', pil = (k, u, topo) => { const F = S.lados[k], w = LP / 2, hc = 0.64, y = topo - hc; K.linha('ovos', { lados: [k], de: u - w - 0.06, ate: u + w + 0.06, y: yL, h: 0.20, sai: 0.115, vaos: false }); K.parede(k, { u0: u - w, u1: u + w, de: yL + 0.18, ate: y + 0.03, tile: VEIO, sai: 0.085, cor: '#fff4ee' }); K.modelo('capitel-pilastra-fora', { p: em(F, u, y, 0.05), ry: giro(F), k: [LP * 1.28 / 0.826, hc / 0.862, 1], corte: 'olho' }); return [u - w - 0.08, u + w + 0.08]; };
    const livre = (k, u) => K.vaos(k).every(v => u + LP / 2 + 0.06 < v.u0 - MP || u - LP / 2 - 0.06 > v.u1 + MP);
    for (const k of ['esq', 'dir']) if (paredeDe(S, k)) { const F = S.lados[k], n = Math.max(2, Math.round(S.D / 2.9)), P = []; for (let i = 0; i <= n; i++) { const u = (S.D / 2 - LP / 2 - 0.10) * (2 * i / n - 1); if (livre(k, u)) P.push(pil(k, u, yE + 0.01)); }
      let i = k === 'dir' ? 1 : 0; for (const [a, b] of campos(S, K, F, yL + 0.04, yE, P)) { const u = (a + b) / 2, w = b - a; if (w < 0.6) continue; painel(K, F, a + 0.04, b - 0.04, yL + 0.10, yE - 0.10, 'amarelo', { w: 0.11, cor: DIA }); if (i++ & 1) { const l = Math.min(0.72, w * 0.34); painel(K, F, u - l, u + l, 2.36, 2.36 + l * 2.5, 'porfiro', { w: 0.07, sai: 0.044, trim: 'ovos' }); coroa(K, F, u, 2.36 + l * 1.25, l * 1.5); } else nicho(S, K, k, u, (i >> 1) & 1, yE); } }
    for (const k of ['fundo', 'frente']) if (paredeDe(S, k)) { const F = S.lados[k], P = [], x = k === 'fundo' && im ? 2.62 : 0; for (const s of [-1, 1]) { const u = s * (W - LP / 2 - 0.10); if (livre(k, u)) P.push(pil(k, u, yE + 0.01)); if (x && livre(k, s * x)) P.push(pil(k, s * x, yE + 0.01)); else if (!x && F.vaos.length) { const v = Math.max(...F.vaos.map(q => Math.max(-q.u0, q.u1))) + MP + LP / 2 + 0.16; if (v < W - 1.2) P.push(pil(k, s * v, yE + 0.01)); } }
      if (x) P.push([-x, x]); for (const [a, b, c, d] of campos(S, K, F, yL + 0.04, yE, P)) { const w = b - a, u = (a + b) / 2; if (w < 0.6 || d - c < 0.4) continue; painel(K, F, a + 0.04, b - 0.04, c + 0.06, d - 0.10, d - c > 2 ? 'amarelo' : 'serpentina', { w: 0.11, cor: DIA }); const q = Math.min(1, (w - 0.62) / 3.5); if (d - c > 2.6 && q > 0.4) { const ym = c + (d - c) * 0.46; painel(K, F, u - 1.75 * q - 0.13, u + 1.75 * q + 0.13, ym - 0.66 * q - 0.13, ym + 0.66 * q + 0.13, 'serpentina', { w: 0.10, sai: 0.042 }); K.modelo(u < 0 === (k === 'fundo') ? 'rito-touro' : 'rito-carneiro', { p: em(F, u, ym - 0.651 * q, 0.03), ry: giro(F), k: [q, q, 0.62], corte: 'olho' }); } } }
    // the shrine: the goddess on her base, behind her green marble between two pilasters, over them the pediment
    if (im) { const y0 = 0.86, a = im.w / 2, d = im.d / 2, cx = (s, y, t, q) => K.bloco([im.x - a + s, y, im.z - d + s, im.x + a - s, t, im.z + d - s], Object.assign({ corte: 'trama', faces: 'xXZ' }, q)), ok = !FD.aberto && !FD.vaos.length, yT = yE - 0.02; K.toma(im);
      cx(0, 0.01, 0.14, { trim: 'moldura', topo: 'pavonazzetto', faces: 'xXZY' }); cx(0.05, 0.14, y0 - 0.14, { tile: 'porfiro' }); cx(0, y0 - 0.14, y0, { trim: 'moldura', topo: 'pavonazzetto', base: 'pavonazzetto', faces: 'xXZYy' }); coroa(K, { o: [im.x, im.z + d - 0.09], u: [1, 0], n: [0, 1] }, 0, y0 / 2, 0.50);
      const k = Math.min(1.2, (yT - 1.5 - y0) / 2.34); K.modelo('estatua-vitoria', { p: [im.x, y0, im.z + 0.04], k: [k, k, Math.min(k, 0.9)], corte: 'trama', lod: 0 });
      if (ok) { const yc = yT - 1.42; for (const s of [-1, 1]) pil('fundo', s * xE, yc); painel(K, FD, -xE + 0.34, xE - 0.34, yL + 0.06, yc - 0.06, 'serpentina', { w: 0.12, sai: 0.04 }); const lin = (n, y, h, q) => K.linha(n, Object.assign({ lados: ['fundo'], de: -xE - LP / 2 - 0.10, ate: xE + LP / 2 + 0.10, y, h, vaos: false }, q)); lin('arquitrave', yc, 0.22, { sai: 0.16 }); lin('ovos', yc + 0.22, 0.12, { sai: 0.24 }); const l = xE + LP / 2 + 0.10, q = 2 * l / 8.96; K.modelo('timpano-templo', { p: em(FD, 0, yc + 0.34, 0.0), ry: giro(FD), k: [q, q * 1.02, 0.5], corte: 'olho' });
        const hT = 1.763 * q * 1.02; for (const s of [-1, 1]) K.trave([s * (l + 0.10), yc + 0.36, -D + 0.17], [0, yc + 0.42 + hT, -D + 0.17], [0.13, 0.34], { trim: 'ovos', corte: 'olho' }); } }
    if (al) { const { x, z } = al, a = al.w / 2, d = al.d / 2, h = al.h, cx = (s, y, t, q) => K.bloco([x - a + s, y, z - d + s, x + a - s, t, z + d - s], Object.assign({ corte: 'trama', faces: 'xXzZ' }, q)); K.toma(al);
      cx(0, 0.01, 0.13, { trim: 'moldura', topo: 'pavonazzetto', faces: 'xXzZY' }); cx(0.06, 0.13, h - 0.14, { tile: 'pavonazzetto' }); cx(0, h - 0.14, h, { trim: 'moldura', topo: 'pavonazzetto', base: 'pavonazzetto', faces: 'xXzZyY' }); const m = (h - 0.27) / 1.302 * 0.98, r = (a - 0.06) / 1.75; K.modelo('rito-touro', { p: [x, 0.13 + (h - 0.27 - 1.302 * Math.min(m, r)) / 2, z + d - 0.075], k: [Math.min(m, r), Math.min(m, r), 0.45], corte: 'trama', lod: 0 });
      K.torno([[0.07, 0], [0.05, 0.02], [0.17, 0.08], [0.21, 0.12], [0.18, 0.12], [0.02, 0.05]], { p: [x, h, z], tile: 'liso-fora', cor: S.precioso === 'tinta' ? '#7a4a30' : '#b98a3c', n: 28 }); }
    for (const it of S.itens) if (it.kind === 'banco-fieis') mesaPedra(S, K, it, '#c4b7a4');
    pecas(S, K); ob(S).fl = fl; lunetas(S, K, { W, D: S.D / 2, yC: yV, teto: 'a' }, coroa); chao(S, K, [-Math.min(W - 0.5, 2.6), -D + 1.0, Math.min(W - 0.5, 2.6), D - 0.3], null); K.fachos();
  }
  function banquete(S, K) { for (const it of S.itens) if (it.kind === 'mesa') mesaPedra(S, K, it); comJardim(S, K, { festa: 1 }); }
  function aposento(S, K) { for (const it of S.itens) if (/^cama/.test(it.kind)) leito(S, K, it); comJardim(S, K, {}); }
  // the painted garden round a room, from the dado up: whole repeats a side, the sky cut by what is over it
  function jardim(S, K, y0, y1) { for (const k of LADOS) if (paredeDe(S, k)) { const F = S.lados[k], n = Math.max(1, Math.round(F.len / 6)), l = F.len / n; for (let i = 0; i < n; i++) K.parede(k, { u0: -F.len / 2 + l * i, u1: -F.len / 2 + l * (i + 1), de: y0, ate: y1, mural: 'jardim', ay: 0, sai: 0.03 }); } }
  Sa.estilo('romano', { trono, conselho, audiencia, banquete, vestibulo, aposento, nave });
})(window.G);
