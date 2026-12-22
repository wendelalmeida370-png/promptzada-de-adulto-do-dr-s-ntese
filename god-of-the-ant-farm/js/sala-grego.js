'use strict';
// ============================================================
//  The noble rooms, the Greek's: the recipe of its halls of
//  power — G.Sala3D (js/sala3d.js) runs it, with the pieces of
//  its pack js/nobre-grego.js (made by arte/nobre/povos/grego.py).
//  «The ivory and the sea»: grey marble slabs and red stucco
//  drafted in blocks, the blue meander, a procession in relief
//  under the dentils, blue coffers with their gilded roses, a
//  carpet of pebbles down the nave to the throne in its aedicule.
//  The contract and the art direction: planos/vitrine.md.
//  Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const LADOS = ['fundo', 'dir', 'frente', 'esq'];
  // the walls, from the foot to the ceiling's soffit (y1): the heights of each band, by the height there is and the tops of the windows —
  // the procession runs whole over their frames
  function paredes(S, K, y1, o) {
    let topo = 0; for (const k of LADOS) for (const v of K.vaos(k)) if (v.y1 < y1 - 0.9) topo = Math.max(topo, v.y1 + (v.tipo === 'janela' ? 0.26 : 0.34));
    const alto = y1 > 6.2, friso = alto && o.friso !== false; const yC = y1 - 0.42, yD = yC - 0.3, yO = yD - 0.12;
    // (the procession right under the dentils where it clears the windows; where they climb too high, at the height one reads it best, stopped
    // at their frames, a pale course over it)
    const cabe = Math.min(1, yO - Math.max(6.2, topo)), junto = friso && cabe > 0.7, hF = junto ? cabe : 1, yF = !friso ? yO : junto ? yO - hF : Math.min(6.3, yO - 1.2), yA = alto ? yF - 0.5 : yF, porta = LADOS.reduce((a, k) => K.vaos(k).reduce((m, v) => (v.y0 < 0.1 && v.y1 < y1 - 2 ? Math.max(m, v.y1 + 0.33) : m), a), 0), yM = alto ? Math.max(3.6, Math.min(porta || 4.4, yA - 0.9)) : yA - 0.32; // (the meander over the doors' frames)
    K.linha('rodape', { y: 0, perfil: 'rodape', sai: 0.07 });
    for (const k of LADOS) { if (S.lados[k].aberto) continue;
      // (each facing runs on behind the band that covers its joint: over a door the band stops at, the wall is whole)
      K.parede(k, { de: 0.2, ate: 1.42, tile: 'ortostato', sai: 0.045 }); K.parede(k, { de: 1.42, ate: yM + (alto ? 0.31 : 0.34), tile: 'reboco', sai: 0.02 }); if (alto) K.parede(k, { de: yM + 0.31, ate: yO + 0.02, tile: 'marmore', sai: 0.02, cor: '#f6f1e8' });
      for (const v of K.vaos(k)) if (v.tipo === 'janela') K.moldura(k, v, { trim: 'batente', w: 0.24, sai: 0.075 }); else K.moldura(k, v, { trim: 'batente', w: 0.32, sai: 0.09 }); }
    K.linha('moldura', { y: 1.34, sai: 0.075, perfil: [[0, 0], [0.05, 0.005], [0.075, 0.03, 0.12], [0.075, 0.13, 0.92], [0.06, 0.155], [0, 0.16]] });
    K.linha('meandro', { y: yM, sai: 0.04 });
    if (alto) K.linha('arquitrave', { y: yA, sai: 0.07 }); if (friso) { K.linha('friso', { y: yF, h: hF, sai: 0.035 }); if (!junto) K.linha('moldura', { y: yF + hF, sai: 0.06 }); }
    K.linha('ovos', { y: yO, perfil: [[0, 0, 0], [0.045, 0.005, 0.04], [0.075, 0.04], [0.095, 0.085], [0.1, 0.12, 0.97], [0, 0.12, 1]] }); K.linha('denticulo', { y: yD, sai: 0.17 });
    K.linha('cornija', { y: yC, perfil: Sa.perfil('gola', 0.42, 0.38, 0.19) });
    return { yM, yA, yF, yC };
  }
  // the coffers over the whole room — or, with the plan's columns, over the nave and over each aisle, the architrave on the columns between
  function teto(S, K) {
    const cs = S.colunas, fundo = S.H > 6 ? 0.36 : 0.22, y1 = S.H - 0.03 - fundo; const xs = [...new Set(cs.map(c => Math.round(c.x * 10) / 10))].filter(x => Math.abs(x) > 1).sort((a, b) => a - b); const W = S.W / 2, D = S.D / 2;
    if (xs.length === 2) {
      const e = 0.42, hv = 0.5, sec = 2 * e; K.caixoes({ r: [-W, -D, xs[0] - e, D], fundo, trim: 'ovos' }); K.caixoes({ r: [xs[0] + e, -D, xs[1] - e, D], fundo, trim: 'ovos' }); K.caixoes({ r: [xs[1] + e, -D, W, D], fundo, trim: 'ovos' });
      for (const x of xs) { K.bloco([x - e, y1 - hv, -D, x + e, y1 + 0.05, D], { trim: 'arquitrave', corte: 'olho', faces: 'xXy', teto: 1 }); for (const s of [-1, 1]) K.varre([[0, 0], [0.05, 0.005], [0.09, 0.06], [0.1, 0.12], [0, 0.12]], s > 0 ? [[x + e, y1 - 0.12, D], [x + e, y1 - 0.12, -D]] : [[x - e, y1 - 0.12, -D], [x - e, y1 - 0.12, D]], { trim: 'ovos', corte: 'olho' }); }
      for (const c of cs) K.coluna(c, { ate: y1 - hv + 0.01 });
    } else K.caixoes({ fundo, trim: 'ovos' });
    return y1;
  }
  // the pavement: marble slabs, and down the middle a carpet of pebbles in its two borders, the emblem in it
  function chao(S, K, r, emblema) {
    const W = S.W / 2, D = S.D / 2; for (const q of [[-W, -D, r[0], D], [r[2], -D, W, D], [r[0], -D, r[2], r[1]], [r[0], r[3], r[2], D]]) if (q[2] - q[0] > 0.02 && q[3] - q[1] > 0.02) K.piso({ tile: 'marmore', r: q });
    const a = 0.3, b = a + 0.6; K.cercadura('borda-ondas', { r, w: a, y: 0.016 }); const largo = Math.min(r[2] - r[0], r[3] - r[1]) > 4.4, c = largo ? b : a; if (largo) K.cercadura('borda-flores', { r: [r[0] + a, r[1] + a, r[2] - a, r[3] - a], w: 0.6, y: 0.016 });
    const m = [r[0] + c, r[1] + c, r[2] - c, r[3] - c]; K.piso({ tile: 'seixo', r: m });
    if (emblema) { const k = Math.min(1.25, (m[2] - m[0] - 0.12) / 3.2, (m[3] - m[1] - 0.12) / 3.2); if (k > 0.5) { const z = Math.max(m[1] + 1.6 * k + 0.06, Math.min(m[3] - 1.6 * k - 0.06, emblema[1])); K.medalhao('emblema', { x: 0, z, k, y: 0.019 }); } }
  }
  // the plan's furniture of state in the people's own shapes
  const PECAS = { trono: 'trono', 'trono-estado': 'trono', estatua: 'estatua', 'braseiro-estado': 'braseiro', lampadario: 'lampadario', 'banco-corte': 'banco-corte', 'mesa-conselho': 'mesa-conselho', 'cadeira-alta': 'cadeira-alta' };
  const AJUSTA = { 'banco-corte': 1, 'mesa-conselho': 1 };
  const pecas = (S, K) => { for (const it of S.itens) if (PECAS[it.kind]) K.item(it, PECAS[it.kind], { ajusta: !!AJUSTA[it.kind] }); };
  // the dais: its steps' faces strips of marble, its treads and its top slabs — on the plan's own steps (three of fifteen centimetres,
  // their treads thirty)
  function estrado(S, K) {
    const e = S.itens.find(q => q.kind === 'estrado-trono'); if (!e) return null; const n = 3, h = e.h / n, p = 0.3, x0 = e.x - e.w / 2, x1 = e.x + e.w / 2, z0 = e.z - e.d / 2, z1 = e.z + e.d / 2; K.toma(e);
    for (let k = 0; k < n; k++) { const zf = z1 - p * k; K.bloco([x0, h * k + 0.01, k === n - 1 ? z0 : zf - p - 0.02, x1, h * (k + 1) + 0.012, zf], { trim: 'degrau', topo: 'marmore', faces: 'xXZY', corte: 'trama' }); }
    // (the sides under the steps behind: whole to the floor)
    K.bloco([x0 + 0.002, 0.01, z0, x1 - 0.002, h * (n - 1) + 0.02, z1 - p * (n - 1)], { trim: 'degrau', faces: 'xX', corte: 'trama' });
    return { x0, x1, z0, z1, h: e.h };
  }
  function trono(S, K) {
    const y1 = teto(S, K); paredes(S, K, y1, {}); const e = estrado(S, K); const D = S.D / 2, F = S.lados.fundo;
    // (behind the throne: the aedicule and in it the griffins — where the wall is whole; else, between two windows, the painting framed)
    const livre = a => !F.aberto && !F.vaos.some(v => v.u1 > -a && v.u0 < a && v.y0 < 6.3); const t = S.itens.find(q => q.kind === 'trono-estado' || q.kind === 'trono'), M = G.Nobre3D.modelo(S.povo, 'edicula');
    if (t && Math.abs(t.x) < 0.3 && M && livre(M.box[3])) { const y = 0; K.modelo('edicula', { p: [0, y, -D + 0.02], corte: 'olho' }); const c = (M.anc && M.anc.campo) || [0, 2.45, 0.06]; K.parede('fundo', { u0: c[0] - 1.5, u1: c[0] + 1.5, de: y + c[1] - 1.7, ate: y + c[1] + 1.7, mural: 'painel-trono', sai: Math.max(0.05, c[2] + 0.025) }); }
    else if (t && livre(0.9)) K.parede('fundo', { u0: -0.85, u1: 0.85, de: 2.3, ate: 4.2, mural: 'painel-trono', sai: 0.05 });
    pecas(S, K); if (t) { const z = t.z + t.d / 2 + 0.3; if (e) K.modelo('escabelo', { p: [t.x, t.y + 0.012, Math.min(z, e.z1 - 0.8)] }); }
    const xs = S.colunas.map(c => Math.abs(c.x)).filter(x => x > 1); const nx = xs.length ? Math.min(...xs) - 0.62 : 3.1; const z0 = e ? e.z1 + 0.12 : (t ? t.z + t.d / 2 + 0.7 : -D + 1); chao(S, K, [-nx, z0, nx, D - 0.35], [0, (z0 + D - 0.35) / 2]);
    K.fachos();
  }
  function conselho(S, K) { const y1 = teto(S, K); paredes(S, K, y1, { friso: false }); pecas(S, K); const W = S.W / 2, D = S.D / 2; chao(S, K, [-W + 0.5, -D + 0.5, W - 0.5, D - 0.5], null); K.fachos({ k: 0.8 }); }
  function audiencia(S, K) { const y1 = teto(S, K); paredes(S, K, y1, { friso: false }); pecas(S, K); const W = S.W / 2, D = S.D / 2; chao(S, K, [-W + 0.6, -D + 0.6, W - 0.6, D - 0.6], [0, 0]); K.fachos({ k: 0.8 }); }
  Sa.estilo('grego', { trono, conselho, audiencia });
})(window.G);
