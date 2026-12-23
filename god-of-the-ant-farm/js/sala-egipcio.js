'use strict';
// ============================================================
//  The noble rooms, the Egyptian's: the recipe of its halls of
//  power — G.Sala3D (js/sala3d.js) runs it, with the pieces of
//  its pack js/nobre-egipcio.js (made by arte/nobre/povos/egipcio.py).
//  The contract and the art direction: planos/vitrine.md.
//  Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const LADOS = ['fundo', 'dir', 'frente', 'esq'];
  // the cut of the walls of the great storey [m]: the black foot, the palace façade, the marsh, the signs, the procession — above it each hall its own
  const Y = { foot: 0.25, nicho: 1.3, ceu: 5.6, signo: 6.2, procissao: 7.8 };
  const GOLA = (h, s) => { const q = []; for (let i = 0; i <= 8; i++) { const t = i / 8 * Math.PI / 2; q.push([0.02 + (s - 0.02) * (1 - Math.cos(t)), h * 0.86 * Math.sin(t)]); } q.push([s, h * 0.88], [s, h], [0, h]); return q; };
  const TORO = (h, s) => { const q = [[0, 0]]; for (let i = 0; i <= 8; i++) { const t = i / 8 * Math.PI; q.push([0.012 + (s - 0.012) * Math.sin(t), h * (0.5 - 0.5 * Math.cos(t))]); } q.push([0, h]); return q; };
  // a mural that runs on along a side, panel after panel, one of them beginning at ini [m from the side's middle]: its foot at y0, cut at y1, never stretched
  function corrido(S, K, k, nome, y0, y1, ini, q) {
    const F = S.lados[k], M = G.Nobre3D.mural(S.povo, nome); if (!F || F.aberto || !M) return; const L = M.m[0], a = (q && q.u0) === undefined ? -F.len / 2 : q.u0, b = (q && q.u1) === undefined ? F.len / 2 : q.u1;
    for (let p = ini - Math.ceil((ini - a) / L) * L; p < b - 0.01; p += L) { const u0 = Math.max(a, p), u1 = Math.min(b, p + L), w = u1 - u0; if (w < 0.01) continue; K.parede(k, Object.assign({ sai: 0.02 }, q, { de: y0, ate: y1, u0, u1, mural: nome, ax: L - w > 1e-3 ? (u0 - p) / (L - w) : 0.5, ay: 0 })); }
  }
  // a strip read from right to left: its people walk the other way (nothing in it is writing)
  function aoContrario(S, K, k, nome, y, h, sai) {
    const F = S.lados[k], T = G.Nobre3D.trim(S.povo, nome); if (!T) return; const L = F.len, r = L / (T.len * h / T.h), n = Math.abs(Math.round(r) / r - 1) < 0.08 ? Math.max(1, Math.round(r)) : r;
    K.superficie({ trim: nome, nu: 12, nv: 1, f: (u, v) => { const s = (u - 0.5) * L; return [F.o[0] + F.u[0] * s + F.n[0] * sai, y + v * h, F.o[1] + F.u[1] * s + F.n[1] * sai]; }, uv: (u, v) => [-(u - 0.5) * n, T.v[0] + (T.v[1] - T.v[0]) * (0.004 + 0.992 * v)], sh: u => 1 - 0.3 * Math.exp(-Math.min(u, 1 - u) * L / 0.2) });
  }
  const temVao = (K, k, y0, y1) => K.vaos(k).some(v => v.y1 + 0.2 > y0 && v.y0 - 0.2 < y1);
  // the frames: a door under its own roll and cavetto; a high window with its grille of stone
  function vaos(S, K) {
    for (const k of LADOS) { const F = S.lados[k]; if (F.aberto) continue; const ry = Math.atan2(F.n[0], F.n[1]);
      for (const v of K.vaos(k)) { const w = v.u1 - v.u0, h = v.y1 - v.y0, m = (v.u0 + v.u1) / 2;
        if (v.tipo === 'janela') { K.moldura(k, v, { trim: 'batente', w: 0.18, sai: 0.07 }); const q = h / w < 1.3 ? 'grade-quadrada' : 'grade', H = q === 'grade' ? 1.6 : 1; K.modelo(q, { p: [F.o[0] + F.u[0] * m, v.y0, F.o[1] + F.u[1] * m], ry, k: [w, h / H, 1], corte: 'olho' }); }
        else { const e = 0.3; K.moldura(k, v, { trim: 'batente', w: e, sai: 0.09 }); if (v.y1 + e + 0.6 < S.H) { const a = Math.max(-F.len / 2 + 0.01, v.u0 - e - 0.03), b = Math.min(F.len / 2 - 0.01, v.u1 + e + 0.03); K.linha('toro', { lados: [k], de: a, ate: b, y: v.y1 + e, perfil: TORO(0.11, 0.12) }); K.linha('gola', { lados: [k], de: a, ate: b, y: v.y1 + e + 0.11, perfil: GOLA(0.38, 0.24) }); } } } }
  }
  // the walls up to the procession's head: marsh — where one of its pictures begins on each side —, and which sides the procession walks on
  function paredes(S, K, o) {
    K.linha('rodape', { y: 0, sai: 0.06 }); K.linha('nichos', { y: Y.foot, sai: 0.045 });
    for (const k of LADOS) { if (S.lados[k].aberto) continue; corrido(S, K, k, 'pantano', Y.nicho, Y.ceu, (o.ini && o.ini[k]) || 0, { cor: o.cor }); }
    K.linha('signos', { y: Y.ceu, sai: 0.04 });
    for (const k of LADOS) { if (S.lados[k].aberto) continue; if (temVao(K, k, Y.signo, Y.procissao) || (o.calmo && o.calmo.includes(k))) K.parede(k, { de: Y.signo, ate: o.topo[k], tile: 'reboco', sai: 0.025, cor: '#e2b878' });
      else if (k === 'dir') aoContrario(S, K, k, 'procissao', Y.signo, 1.6, 0.03); else K.linha('procissao', { lados: [k], y: Y.signo, sai: 0.03 }); }
  }
  // the plan's furniture of state in the people's own shapes
  const PECAS = { trono: 'trono', 'trono-estado': 'trono', estatua: 'estatua', 'braseiro-estado': 'braseiro', lampadario: 'lampadario', 'banco-corte': 'banco-corte', 'mesa-conselho': 'mesa-conselho', 'cadeira-alta': 'cadeira-alta' };
  const AJUSTA = { 'banco-corte': 1, 'mesa-conselho': 1 };
  const pecas = (S, K) => { for (const it of S.itens) if (PECAS[it.kind]) K.item(it, PECAS[it.kind], { ajusta: !!AJUSTA[it.kind] }); };
  // the dais of alabaster on the plan's own steps, a frieze of lotus on each riser
  function estrado(S, K) {
    const e = S.itens.find(q => q.kind === 'estrado-trono'); if (!e) return null; const n = 3, h = e.h / n, p = 0.3, x0 = e.x - e.w / 2, x1 = e.x + e.w / 2, z0 = e.z - e.d / 2, z1 = e.z + e.d / 2; K.toma(e);
    for (let k = 0; k < n; k++) { const zf = z1 - p * k; K.bloco([x0, h * k + 0.01, k === n - 1 ? z0 : zf - p - 0.02, x1, h * (k + 1) + 0.012, zf], { trim: 'degrau', topo: 'alabastro', faces: 'xXZY', corte: 'trama' }); }
    K.bloco([x0 + 0.002, 0.01, z0, x1 - 0.002, h * (n - 1) + 0.02, z1 - p * (n - 1)], { trim: 'degrau', faces: 'xX', corte: 'trama' });
    return { x0, x1, z0, z1, h: e.h };
  }
  // a picture on a ceiling, its head toward the door: who comes in reads it right
  const noTeto = (K, nome, x, y, z, w, d) => K.superficie({ mural: nome, nu: 4, nv: 2, vira: 0, f: (u, v) => [x + (u - 0.5) * w, y, z + (v - 0.5) * d] });
  function trono(S, K) {
    const W = S.W / 2, D = S.D / 2, cs = S.colunas, xs = [...new Set(cs.map(c => Math.round(c.x * 10) / 10))].filter(x => Math.abs(x) > 1).sort((a, b) => a - b);
    // the ceiling: the nave high under the stars, between two deep architraves on the columns; the aisles lower, in spirals
    const yN = S.H - 0.2, yA = 8.5, e = 0.5, yV = 8.2; const nx = xs.length === 2 ? Math.min(-xs[0], xs[1]) - e : W;
    K.teto({ tile: 'estrelas', y: yN, r: [-nx, -D, nx, D] }); for (const z of [-2.2, 0.6, 3.4]) noTeto(K, 'abutre', 0, yN - 0.012, z * D / 4.7, 2.4, 1.2);
    if (xs.length === 2) for (const x of xs) { const s = Math.sign(x);
      K.bloco([x - e, yV, -D, x + e, yN + 0.02, D], { trim: 'signos', corte: 'olho', faces: 'y', teto: 1 }); // (its soffit, the signs along it)
      K.bloco([x - e, yV, -D, x + e, yV + 0.3, D], { trim: 'batente', corte: 'olho', faces: 'xX', teto: 1 }); K.bloco([x - e, yV + 0.3, -D, x + e, yN, D], { tile: 'reboco', corte: 'olho', faces: 'xX', teto: 1 });
      K.teto({ tile: 'espirais', y: yA, r: s < 0 ? [-W, -D, x - e, D] : [x + e, -D, W, D] });
      }
    for (const c of cs) K.coluna(c, { ate: yV + 0.012, ry: S.dado(c.id) < 0.5 ? 0 : Math.PI });
    // the crown of the nave: the roll and the cavetto all round, over the architraves and the two end walls
    const volta = [[nx, D], [nx, -D], [-nx, -D], [-nx, D]].map(p => [p[0], 0, p[1]]); const anda = y => volta.map(p => [p[0], y, p[2]]);
    K.varre(TORO(0.13, 0.1).map(p => [-p[0], p[1]]), anda(yN - 0.7), { trim: 'toro', fechado: true, corte: 'olho' }); K.varre(GOLA(0.57, 0.3).map(p => [-p[0], p[1]]), anda(yN - 0.57), { trim: 'gola', fechado: true, corte: 'olho' });
    paredes(S, K, { ini: { fundo: -7.4, frente: -4.9, esq: -3, dir: -2.6 }, calmo: ['fundo', 'frente'], topo: { fundo: yN - 0.6, frente: yN - 0.6, esq: Y.procissao, dir: Y.procissao } });
    for (const k of ['fundo', 'frente']) K.linha('kheker', { lados: [k], de: -nx, ate: nx, y: Y.procissao + 0.06, sai: 0.035 });
    // (the aisles' own cornice, under their lower ceiling)
    for (const k of LADOS) for (const [a, b] of k === 'fundo' || k === 'frente' ? [[-W, -W + (W - nx - 2 * e)], [W - (W - nx - 2 * e), W]] : [[-D, D]]) { K.linha('toro', { lados: [k], de: a, ate: b, y: Y.procissao, perfil: TORO(0.13, 0.1) }); K.linha('gola', { lados: [k], de: a, ate: b, y: Y.procissao + 0.13, perfil: GOLA(yA - Y.procissao - 0.13, 0.26) }); }
    vaos(S, K);
    // the screen behind the throne: the night behind the gold, the canopy, over it the falcon in its frame
    const es = estrado(S, K), t = S.itens.find(q => q.as === 'trono'), F = S.lados.fundo; const livre = a => !F.aberto && !F.vaos.some(v => v.u1 > -a && v.u0 < a);
    if (t && Math.abs(t.x) < 0.3 && livre(2.8)) {
      const y0 = es ? es.h : 0; K.modelo('dossel', { p: [t.x, y0 + 0.012, -D + 0.005] }); K.parede('fundo', { u0: t.x - 1.28, u1: t.x + 1.28, de: y0, ate: y0 + 3.2, tile: 'estrelas', sai: 0.055 });
      K.parede('fundo', { u0: -2.5, u1: 2.5, de: 5.2, ate: 7.8, mural: 'falcao', sai: 0.07 });
      for (const s of [-1, 1]) if (es) K.modelo('leque', { p: [t.x + s * 1.6, y0 + 0.012, -D + 0.16] });
    }
    pecas(S, K); if (t) K.modelo('escabelo', { p: [t.x, t.y + 0.012, t.z + 0.75] });
    // the floor: alabaster, and on it the painted way from the door to the dais
    const z0 = es ? es.z1 : -D + 1; K.piso({ tile: 'alabastro' }); K.medalhao('passadeira', { x: 0, z: Math.min(D - 3.05, z0 + 0.1 + 3) });
    K.fachos();
  }
  Sa.estilo('egipcio', { trono });
})(window.G);
