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
  // the cut of the walls of the great storey [m]: the black foot, the palace façade, the marsh, the signs, the procession, the khekers
  const Y = { foot: 0.25, nicho: 1.3, ceu: 5.6, signo: 6.2, procissao: 7.8, kheker: 8.4 };
  const GOLA = (h, s) => { const q = []; for (let i = 0; i <= 8; i++) { const t = i / 8 * Math.PI / 2; q.push([0.02 + (s - 0.02) * (1 - Math.cos(t)), h * 0.86 * Math.sin(t)]); } q.push([s, h * 0.88], [s, h], [0, h]); return q; };
  const TORO = (h, s) => { const q = [[0, 0]]; for (let i = 0; i <= 8; i++) { const t = i / 8 * Math.PI; q.push([0.012 + (s - 0.012) * Math.sin(t), h * (0.5 - 0.5 * Math.cos(t))]); } q.push([0, h]); return q; };
  // a mural that runs on along a side, panel after panel, one of them beginning at ini [m from the side's middle]: its foot at y0, cut at y1,
  // never stretched — every panel at one size (escala: 1, the picture's own), and each a finger inside its ends, where its line would show the seam
  function corrido(S, K, k, nome, y0, y1, ini, q) {
    const F = S.lados[k], M = G.Nobre3D.mural(S.povo, nome); if (!F || F.aberto || !M) return; const e = (q && q.escala) || 1, m = 0.02 * e, L = M.m[0] * e - 2 * m, a = (q && q.u0) === undefined ? -F.len / 2 : q.u0, b = (q && q.u1) === undefined ? F.len / 2 : q.u1;
    for (let p = ini - Math.ceil((ini - a) / L) * L; p < b - 0.01; p += L) { const u0 = Math.max(a, p), u1 = Math.min(b, p + L), w = u1 - u0; if (w < 0.01) continue; K.parede(k, Object.assign({ sai: 0.02 }, q, { de: y0, ate: y1, u0, u1, mural: nome, escala: e, ax: (u0 - p + m) / (M.m[0] * e - w), ay: 0 })); }
  }
  // a strip read from right to left: its people walk the other way (nothing in it is writing)
  function aoContrario(S, K, k, nome, y, h, sai) {
    const F = S.lados[k], T = G.Nobre3D.trim(S.povo, nome); if (!T) return; const L = F.len, r = L / (T.len * h / T.h), n = Math.abs(Math.round(r) / r - 1) < 0.08 ? Math.max(1, Math.round(r)) : r;
    K.superficie({ trim: nome, nu: 12, nv: 1, f: (u, v) => { const s = (u - 0.5) * L; return [F.o[0] + F.u[0] * s + F.n[0] * sai, y + v * h, F.o[1] + F.u[1] * s + F.n[1] * sai]; }, uv: (u, v) => [-(u - 0.5) * n, T.v[0] + (T.v[1] - T.v[0]) * (0.004 + 0.992 * v)], sh: u => 1 - 0.3 * Math.exp(-Math.min(u, 1 - u) * L / 0.2) });
  }
  const temVao = (K, k, y0, y1) => K.vaos(k).some(v => v.y1 + 0.2 > y0 && v.y0 - 0.2 < y1);
  // the frames: a door under its own roll and cavetto; a high window with its grille of stone — the outside's own (js/sala-egipcio-fora.js):
  // a second one inside it cut the day down to a thread (L-2560a) —, or, where the towers of the gate stand before it, its own, blind
  function vaos(S, K) {
    for (const k of LADOS) { const F = S.lados[k]; if (F.aberto) continue; const ry = Math.atan2(F.n[0], F.n[1]);
      for (const v of K.vaos(k)) { const w = v.u1 - v.u0, h = v.y1 - v.y0, m = (v.u0 + v.u1) / 2;
        if (v.tipo === 'janela') { K.moldura(k, v, { trim: 'batente', w: 0.18, sai: 0.07 }); if (k !== 'frente' || !v.rua) continue; const q = h / w < 1.3 ? 'grade-quadrada' : 'grade', H = q === 'grade' ? 1.6 : 1; K.modelo(q, { p: [F.o[0] + F.u[0] * m, v.y0, F.o[1] + F.u[1] * m], ry, k: [w, h / H, 0.6], corte: 'olho', sombra: false }); }
        else { const e = 0.3; K.moldura(k, v, { trim: 'batente', w: e, sai: 0.09, fundo: v.u1 - v.u0 > 1.5 ? 0.3 : 0.16 }); /* (in to the leaf: the wall's white plaster stood round every shut door like a line of light) */ if (v.y1 + e + 0.6 < S.H) { const a = Math.max(-F.len / 2 + 0.01, v.u0 - e - 0.03), b = Math.min(F.len / 2 - 0.01, v.u1 + e + 0.03); K.linha('toro', { lados: [k], de: a, ate: b, y: v.y1 + e, perfil: TORO(0.11, 0.12) }); K.linha('gola', { lados: [k], de: a, ate: b, y: v.y1 + e + 0.11, perfil: GOLA(0.38, 0.24) }); } } } }
  }
  // the plaster of the night: the people's own plaster under a coat of blue — the high walls round the windows, and the ground the throne is seen on
  const NOITE = [0.03, 0.115, 0.92], FUNDO = [0.014, 0.05, 0.46], CLARO = [1.9, 2.0, 2.2], DIA = [2.1, 2.0, 2.0]; // (DIA: the paint of the lesser rooms, a paler coat — they have a window or two and no great fire)
  // the great mats of coloured reed that hang on the walls of the living rooms, from a rod: as many as there is room for between the openings
  // and what is told in fora [[u0, u1]], each 1.2 m wide (two of the four the picture has side by side), a whole number of its lozenges tall
  function esteiras(S, K, k, y0, y1, fora) {
    const F = S.lados[k], w = 1.2, vao = 0.34, h = Math.floor((y1 - y0) / 0.3) * 0.3; if (!F || F.aberto || h < 0.9) return; const cheio = [[-1e3, -F.len / 2 + 0.02], [F.len / 2 - 0.02, 1e3], ...(fora || []), ...F.vaos.filter(v => v.y1 + 0.8 > y0 && v.y0 - 0.25 < y1).map(v => [v.u0 - 0.36, v.u1 + 0.36])].sort((a, b) => a[0] - b[0]);
    let de = cheio[0][1]; for (const [a, b] of cheio.slice(1)) { const L = a - de, n = Math.floor((L - 0.1) / (w + 0.14)); if (n > 0) { const g = Math.min(vao, (L - n * w) / (n + 1)), x0 = (de + a) / 2 - (n * w + (n - 1) * g) / 2; for (let i = 0; i < n; i++) { const u = x0 + i * (w + g); K.parede(k, { u0: u, u1: u + w, de: y1 - h, ate: y1, tile: 'esteira', sai: 0.034, cor: '#d8d2c8' }); K.linha('toro', { lados: [k], de: u - 0.05, ate: u + w + 0.05, y: y1 - 0.01, perfil: TORO(0.07, 0.075) }); } } de = Math.max(de, b); }
  }
  // a quiet side of a lesser room: pale plaster; corte: the court bringing its gifts at the height of the eyes, the signs over it; where the wall is whole, the falcon
  function calma(S, K, k, o) {
    let y = Y.nicho; if (o.corte) { if (k === 'dir' && !temVao(K, k, y, y + 1.6)) aoContrario(S, K, k, 'procissao', y, 1.6, 0.03); else K.linha('procissao', { lados: [k], y, sai: 0.03 }); K.linha('signos', { lados: [k], y: y + 1.6, h: 0.34, sai: 0.04, cor: [1.5, 1.5, 1.5] }); K.parede(k, { de: y, ate: y + 1.62, tile: 'reboco', sai: 0.012, cor: CLARO }); y += 1.92; }
    K.parede(k, { de: y, ate: Y.ceu, tile: 'reboco', cor: CLARO }); const f = falcao(S, K, k, o.corte ? 3.3 : 2.4, o.corte ? 3.8 : 4.6); esteiras(S, K, k, y + 0.2, Y.ceu - 0.22, f && [[-f / 2 - 0.2, f / 2 + 0.2]]);
  }
  // the walls of a high storey, up to the khekers' heads: the marsh — where one of its pictures begins on each side —, the signs, over them the
  // procession where no window cuts it, else the starry night; the roll and the cavetto, their top at y1. calmo: sides with no marsh; noite: with no procession
  function paredes(S, K, o) {
    const topo = o.topo || Y.kheker + 0.1;
    K.linha('rodape', { y: 0, sai: 0.06 }); K.linha('nichos', { y: Y.foot, sai: 0.045, cor: o.claro ? [1.6, 1.55, 1.55] : '#e6e0dc' });
    for (const k of LADOS) { if (S.lados[k].aberto) continue; if (o.calmo && o.calmo.includes(k)) calma(S, K, k, o); else corrido(S, K, k, 'pantano', Y.nicho, Y.ceu, (o.ini && o.ini[k]) || 0, { cor: o.cor }); }
    K.linha('signos', { y: Y.ceu, sai: 0.04, cor: o.claro ? [1.5, 1.5, 1.5] : null });
    for (const k of LADOS) { if (S.lados[k].aberto) continue; if (temVao(K, k, Y.signo, Y.procissao) || (o.noite && o.noite.includes(k))) K.parede(k, { de: Y.signo, ate: topo, tile: 'estrelas', sai: 0.025, cor: '#d2d4e2' });
      else { K.parede(k, { de: Y.procissao - 0.02, ate: topo, tile: 'reboco', sai: 0.02, cor: NOITE }); if (k === 'dir') aoContrario(S, K, k, 'procissao', Y.signo, 1.6, 0.03); else K.linha('procissao', { lados: [k], y: Y.signo, sai: 0.03 }); } }
    K.linha('kheker', { y: Y.procissao, sai: 0.035 });
  }
  // the crown under a ceiling at y: the roll, and the cavetto out to it — all round the room, or on the one side from a to b
  const coroa = (K, y, h, s, q) => { K.linha('toro', Object.assign({ y: y - h - 0.12, perfil: TORO(0.13, s * 0.36) }, q)); K.linha('gola', Object.assign({ y: y - h, perfil: GOLA(h, s) }, q)); };
  // a chest, long whichever way the plan lays it, its lid's knobs toward the room
  function arca(S, K, it) { const B = (G.Nobre3D.modelo(S.povo, 'arca') || {}).box; if (!B) return; const v = it.w < it.d, L = v ? it.d : it.w, P = v ? it.w : it.d, r = v ? Math.PI / 2 : 0, a = it.ry + r; K.item(it, 'arca', { ry: r + (Math.sin(a) * it.x + Math.cos(a) * it.z > 0 ? Math.PI : 0), k: [L / (B[3] - B[0]), it.h / (B[4] - B[1]), P / (B[5] - B[2])] }); }
  // the small furniture of cedar: a table on four legs drawn in to the top, rods between them, a cavetto of leaves under the board; a bench the same, its seat of woven reed
  function movel(S, K, it, banco) {
    const v = Math.abs(Math.sin(it.ry)) > 0.7, w = (v ? it.d : it.w) / 2, d = (v ? it.w : it.d) / 2, h = it.h, x = it.x, z = it.z, y = it.y, g = { tile: 'liso-fora', cor: '#6f3d22' }, t = 0.024, gh = banco ? 0.05 : 0.085, e = 0.035; K.toma(it);
    const pe = (a, b, yy) => { const q = yy / h; return [x + a * (w - 0.035 - 0.045 * q), y + yy, z + b * (d - 0.035 - 0.045 * q)]; }, ye = h * (banco ? 0.40 : 0.30), yt = h - t - gh;
    for (const a of [-1, 1]) for (const b of [-1, 1]) { K.trave(pe(a, b, 0.05), pe(a, b, yt), [0.042, 0.042], g); K.trave(pe(a, b, 0), pe(a, b, 0.052), [0.052, 0.052], { tile: 'liso-fora', cor: '#efe6d0' }); }
    for (const a of [-1, 1]) { K.trave(pe(-1, a, ye), pe(1, a, ye), [0.026, 0.026], g); K.trave(pe(a, -1, ye), pe(a, 1, ye), [0.026, 0.026], g); }
    const W = w - 0.02 - e, D = d - 0.02 - e; K.bloco([x - W, y + yt - 0.02, z - D, x + W, y + h - t, z + D], Object.assign({ faces: 'xXzZy' }, g)); K.varre(GOLA(gh, e), [[-W, D], [W, D], [W, -D], [-W, -D]].map(p => [x + p[0], y + yt, z + p[1]]), { trim: 'gola', fechado: true });
    K.bloco([x - w, y + h - t, z - d, x + w, y + h, z + d], Object.assign({}, g, { faces: 'xXzZyY', cor: '#8a4f2c' })); if (banco && K.tem('tile', 'esteira')) K.superficie({ tile: 'esteira', nu: 1, nv: 1, f: (a, b) => [x + (a - 0.5) * 2 * (w - 0.03), y + h + 0.003, z - (b - 0.5) * 2 * (d - 0.03)], uv: (a, b) => (v ? [(b - 0.5) * 2 * d / 2.4, (a - 0.5) * 2 * w / 2.4] : [(a - 0.5) * 2 * w / 2.4, (b - 0.5) * 2 * d / 2.4]) });
  }
  // the plan's furniture of state in the people's own shapes
  const PECAS = { trono: 'trono', 'trono-estado': 'trono', estatua: 'estatua', 'braseiro-estado': 'braseiro', lampadario: 'lampadario', 'banco-corte': 'banco-corte', 'mesa-conselho': 'mesa-conselho', 'cadeira-alta': 'cadeira-alta', cama: 'cama', 'cama-casal': 'cama-casal' };
  const AJUSTA = { 'banco-corte': 1, 'mesa-conselho': 1 }, CLAREIA = { 'mesa-conselho': [1.7, 1.7, 1.75], 'cadeira-alta': [1.5, 1.5, 1.5] }; // (the dark wood of the council's, a paler oil)
  const pecas = (S, K) => { for (const it of S.itens) if (it.kind === 'arca' || it.kind === 'cofre') arca(S, K, it); else if (it.kind === 'mesa' || it.kind === 'mesa-escriba' || it.kind === 'banco') movel(S, K, it, it.kind === 'banco'); else if (PECAS[it.kind]) K.item(it, PECAS[it.kind], { ajusta: !!AJUSTA[it.kind], cor: CLAREIA[it.kind] }); };
  // the dais of alabaster on the plan's own steps, a frieze of lotus on each riser
  function estrado(S, K) {
    const e = S.itens.find(q => q.kind === 'estrado-trono'); if (!e) return null; const n = 3, h = e.h / n, p = 0.3, x0 = e.x - e.w / 2, x1 = e.x + e.w / 2, z0 = e.z - e.d / 2, z1 = e.z + e.d / 2; K.toma(e);
    for (let k = 0; k < n; k++) { const zf = z1 - p * k; K.bloco([x0, h * k + 0.01, k === n - 1 ? z0 : zf - p - 0.02, x1, h * (k + 1) + 0.012, zf], { trim: 'degrau', topo: 'alabastro', faces: 'xXZY', corte: 'trama' }); }
    K.bloco([x0 + 0.002, 0.01, z0, x1 - 0.002, h * (n - 1) + 0.02, z1 - p * (n - 1)], { trim: 'degrau', faces: 'xX', corte: 'trama' });
    return { x0, x1, z0, z1, h: e.h };
  }
  // a picture on a ceiling, its head toward the door: who comes in reads it right
  const noTeto = (K, nome, x, y, z, w, d) => K.superficie({ mural: nome, nu: 4, nv: 2, vira: 0, f: (u, v) => [x + (u - 0.5) * w, y, z + (v - 0.5) * d] });
  // a long pool painted on the floor over r = [x0, z0, x1, z1]: the water of the people's pond, its fish and its ducks at their own size — piece
  // after piece, each the last one's mirror: the water runs on —, a hand's shade under the kerb, the kerb of flowers round it
  function tanque(S, K, r, w) {
    const M = G.Nobre3D.mural(S.povo, 'tanque'); if (!M) return; const e = w || 0.22, a = r[0] + e, b = r[2] - e, c = r[1] + e, d = r[3] - e, W = b - a, D = d - c; if (W < 0.4 || D < 0.6) return;
    const fu = Math.min(0.56, W / M.m[0]), n = Math.max(1, Math.round(D / (0.56 * M.m[1]))), fv = Math.min(0.56, D / n / M.m[1]);
    K.superficie({ mural: 'tanque', cor: '#a9b4c4', nu: 6, nv: n * 8, vira: 1, f: (u, v) => [a + u * W, 0.019, c + v * D], uv: (u, v) => { const t = v * n, i = Math.min(n - 1, Math.floor(t + 1e-6)), f = t - i; return [0.5 + (u - 0.5) * fu, 0.5 + (i % 2 ? f - 0.5 : 0.5 - f) * fv]; }, sh: (u, v) => 1 - 0.4 * Math.exp(-Math.min(u * W, (1 - u) * W, v * D, (1 - v) * D) / 0.1) });
    K.cercadura('borda-piso', { r, w: e, y: 0.021 });
  }
  function trono(S, K) {
    const W = S.W / 2, D = S.D / 2, cs = S.colunas, xs = [...new Set(cs.map(c => Math.round(c.x * 10) / 10))].filter(x => Math.abs(x) > 1).sort((a, b) => a - b);
    // the ceiling: the nave high under the stars, between two deep architraves on the columns; the aisles lower, in spirals
    const yN = S.H - 0.18, yA = 8.96, e = 0.5, yV = 8.2, duas = xs.length === 2; const nx = duas ? Math.min(-xs[0], xs[1]) - e : W;
    K.teto({ tile: 'estrelas', y: yN, r: [-nx, -D, nx, D] }); for (const z of [-2.2, 0.6, 3.4]) noTeto(K, 'abutre', 0, yN - 0.012, z * D / 4.7, 2.4, 1.2);
    if (duas) for (const x of xs) { const s = Math.sign(x);
      K.bloco([x - e, yV, -D, x + e, yN + 0.02, D], { trim: 'signos', corte: 'olho', faces: 'y', teto: 1 }); // (its soffit, the signs along it)
      K.bloco([x - e, yV, -D, x + e, yV + 0.3, D], { trim: 'batente', corte: 'olho', faces: 'xX', teto: 1 }); K.bloco([x - e, yV + 0.3, -D, x + e, yN, D], { tile: 'reboco', corte: 'olho', faces: 'xX', teto: 1, cor: NOITE });
      K.teto({ tile: 'espirais', y: yA, r: s < 0 ? [-W, -D, x - e, D] : [x + e, -D, W, D], cor: '#b9b4bc' }); }
    // (the disc under each: no wider than a foot's room round the plan's own column)
    for (const c of cs) { const B = G.Nobre3D.modelo(S.povo, 'coluna-base'), k = B ? Math.min(1, (c.w / 2 + 0.12) / B.box[3]) : 1, h = B ? B.box[4] * k : 0; K.modelo('coluna-base', { p: [c.x, c.y + 0.012, c.z], k }); K.coluna(Object.assign({}, c, { y: c.y + h - 0.004 }), { base: null, ate: yV + 0.012, ry: S.dado(c.id) < 0.5 ? 0 : Math.PI }); }
    // the crown of the nave: the roll and the cavetto on its four sides, over the architraves and the two end walls — each side straight, wall to wall: they pass through each other in the corners
    const canto = [[-nx, D], [-nx, -D], [nx, -D], [nx, D], [-nx, D]], anda = (k, y) => [canto[k], canto[k + 1]].map(p => [p[0], y, p[1]]);
    for (let k = 0; k < 4; k++) { K.varre(TORO(0.13, 0.1), anda(k, yN - 0.6), { trim: 'toro', corte: 'olho' }); K.varre(GOLA(0.48, 0.3), anda(k, yN - 0.48), { trim: 'gola', corte: 'olho' }); }
    paredes(S, K, { ini: { fundo: -7.4, frente: -4.9, esq: -3, dir: -2.6 }, noite: ['fundo', 'frente'], topo: yN - 0.55, cor: [1.3, 1.26, 1.3] });
    if (duas) { const l = W - nx - 2 * e; for (const k of ['esq', 'dir']) coroa(K, yA, 0.46, 0.26, { lados: [k] }); for (const k of ['fundo', 'frente']) for (const [a, b] of [[-W, -W + l], [W - l, W]]) coroa(K, yA, 0.46, 0.26, { lados: [k], de: a, ate: b }); }
    vaos(S, K);
    // the screen behind the throne: the night, bare — the gold is seen on it —, the canopy, two great fans at the throne's shoulders, over it the falcon
    const es = estrado(S, K), t = S.itens.find(q => q.as === 'trono'), F = S.lados.fundo; const livre = a => !F.aberto && !F.vaos.some(v => v.u1 > -a && v.u0 < a);
    if (t && Math.abs(t.x) < 0.3 && livre(2.8)) {
      const y0 = es ? es.h : 0; K.modelo('dossel', { p: [t.x, y0 + 0.012, -D + 0.005] }); K.parede('fundo', { u0: t.x - 1.28, u1: t.x + 1.28, de: y0, ate: y0 + 3.2, tile: 'reboco', sai: 0.055, cor: FUNDO }); K.parede('fundo', { u0: t.x - 1.04, u1: t.x + 1.04, de: y0 + 1.96, ate: y0 + 3, mural: 'abutre', sai: 0.06 });
      K.parede('fundo', { u0: -2.5, u1: 2.5, de: 5.2, ate: 7.8, mural: 'falcao', sai: 0.07 });
      for (const s of [-1, 1]) K.modelo('leque', { p: [t.x + s * 0.86, y0 + 0.012, -D + 0.16], ry: s * 0.06 });
    }
    pecas(S, K); if (t) K.modelo('escabelo', { p: [t.x, t.y + 0.012, t.z + 0.7] });
    // the floor: alabaster, and on it the painted way from the door to the dais between two long pools
    const z0 = es ? es.z1 : -D + 1, z1 = Math.min(D - 0.3, z0 + 5.3); K.piso({ tile: 'alabastro', cor: '#dcdde6' }); const kp = 0.86; K.medalhao('passadeira', { x: 0, z: Math.min(z1 - 3 * kp, z0 + 0.14 + 3 * kp), k: kp });
    const xc = duas ? Math.min(-xs[0], xs[1]) - 0.7 : 3; for (const s of [-1, 1]) tanque(S, K, s < 0 ? [-xc, z0 + 0.4, -1.3, z1] : [1.3, z0 + 0.4, xc, z1], 0.2);
    K.fachos({ k: 2.5 }); // (the smoke of its incense: the morning stands in it, beam after beam)
  }
  // ---- the lesser rooms
  // their ceilings: narrow, a vault of stars; wide, spirals between beams painted with the signs; low, the stars flat. → the crown's top
  function ceu(S, K, o) {
    const W = S.W / 2, D = S.D / 2; if (S.H > 8 && Math.min(S.W, S.D) < 4.4) { const f = Math.min(0.56, S.H - 8.8), z = S.D >= S.W; K.abobada({ tile: 'estrelas', eixo: z ? 'z' : 'x', flecha: f, y: 8.8 }); for (const k of z ? ['fundo', 'frente'] : ['esq', 'dir']) K.parede(k, { de: 8.7, ate: S.H - 0.005, tile: 'reboco', sai: 0.012, cor: NOITE }); return 8.8; }
    const y = S.H - (S.H > 8 ? 0.42 : 0.04); if (S.H > 8) { K.teto({ tile: o.tile || 'espirais', y, cor: o.cor }); const x = S.D >= S.W; K.vigas({ trim: 'signos', base: { trim: 'batente' }, eixo: x ? 'x' : 'z', sec: [0.4, 0.5], passo: 2.6, y: y + 0.03 }); } else K.teto({ tile: 'estrelas', y });
    return y;
  }
  const altas = (S, K, o) => { const y1 = ceu(S, K, o); paredes(S, K, Object.assign({ cor: DIA, claro: 1 }, o)); coroa(K, y1, y1 - Y.kheker - 0.12, 0.26); vaos(S, K); };
  // the walls of a low storey: plain plaster over the painted doors, one side the marsh, or all of them, the others hung with their mats; the khekers under the cavetto
  function baixas(S, K, o) {
    const y1 = ceu(S, K, o), g = 0.34, yk = y1 - g - 0.12 - 0.5, n = Y.foot + 0.8; K.linha('rodape', { y: 0, sai: 0.06 }); K.linha('nichos', { y: Y.foot, h: 0.8, sai: 0.045, cor: [1.6, 1.55, 1.55] });
    for (const k of LADOS) { if (S.lados[k].aberto) continue; if (o.pantano === k || o.pantano === 'todos') corrido(S, K, k, 'pantano', n, yk + 0.02, (o.ini || 0) + (o.pantano === k ? 0 : LADOS.indexOf(k) * 1.7), { cor: DIA, escala: Math.min(1, Math.max(0.66, (yk - n) / 3.3)) }); else { K.parede(k, { de: n, ate: yk + 0.02, tile: 'reboco', cor: CLARO }); esteiras(S, K, k, n + 0.1, yk - 0.14); } K.parede(k, { de: yk + 0.02, ate: y1, tile: 'reboco', cor: NOITE, sai: 0.018 }); }
    K.linha('kheker', { y: yk, h: 0.5, sai: 0.035 }); coroa(K, y1, g, 0.2); vaos(S, K);
  }
  // their floor: alabaster in a border of flowers
  function chao(S, K, folga) { const W = S.W / 2 - folga, D = S.D / 2 - folga; K.piso({ tile: 'alabastro', cor: [1.15, 1.18, 1.28] }); K.cercadura('borda-piso', { r: [-W, -D, W, D], w: 0.4, y: 0.019 }); }
  // the falcon on a wall, whole, as wide as there is room: its frame painted in it. → its width, 0 where it has no place
  function falcao(S, K, k, y, larg) { const F = S.lados[k]; if (!F || F.aberto) return 0; const w = Math.min(5, larg, F.len - 0.24), h = w * 0.52; if (F.vaos.some(v => v.u1 > -w / 2 && v.u0 < w / 2 && v.y1 > y && v.y0 < y + h)) return 0; K.parede(k, { u0: -w / 2, u1: w / 2, de: y, ate: y + h, mural: 'falcao', sai: 0.065, cor: [1.35, 1.35, 1.35] }); return w; }
  // the side of a room the most of its marsh is seen on: no door in it, the fewest windows, the longest
  const inteiro = (S, K) => LADOS.filter(k => !S.lados[k].aberto).sort((a, b) => K.vaos(a).length - K.vaos(b).length || S.lados[b].len - S.lados[a].len)[0];
  function conselho(S, K) {
    if (S.H > 8) { altas(S, K, { ini: { fundo: -3.5, frente: -3.2, esq: -3, dir: -2.6 } }); falcao(S, K, 'fundo', 2.5, 5); } else { baixas(S, K, { pantano: inteiro(S, K) }); }
    pecas(S, K); chao(S, K, S.W < 5 ? 0.2 : 0.45); K.fachos({ k: 1.6 });
  }
  function audiencia(S, K) {
    if (S.H > 8) altas(S, K, { calmo: ['esq', 'dir', 'frente'], corte: 1, ini: { fundo: -3.4 } }); else baixas(S, K, { pantano: 'fundo' });
    pecas(S, K); chao(S, K, 0.45); if (Math.min(S.W, S.D) > 5.4 && !S.itens.some(i => Math.abs(i.x) < 1.8 && Math.abs(i.z) < 1.8)) K.medalhao('tanque', { x: 0, z: 0, k: 0.86, y: 0.021 }); K.fachos({ k: 1.6 }); // (the pool, where nothing stands on it)
  }
  function banquete(S, K) {
    if (S.H > 8) { altas(S, K, { tile: 'estrelas', ini: { fundo: -2.6, frente: -3.4, esq: -3, dir: -2.6 } }); } else baixas(S, K, { pantano: 'todos' });
    pecas(S, K); chao(S, K, 0.3); K.fachos({ k: 1.6 });
  }
  function aposento(S, K) {
    if (S.H > 8) altas(S, K, { calmo: ['esq', 'dir'], ini: { fundo: -1.8, frente: -2.6 } }); else baixas(S, K, { pantano: inteiro(S, K), ini: -2.6 });
    pecas(S, K); chao(S, K, 0.2); K.fachos({ k: 1.4 });
  }
  Sa.estilo('egipcio', { trono, conselho, audiencia, banquete, vestibulo: audiencia, aposento });
})(window.G);
