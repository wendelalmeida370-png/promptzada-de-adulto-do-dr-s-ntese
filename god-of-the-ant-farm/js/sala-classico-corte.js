'use strict';
// ============================================================
//  The rooms where the first cities' ruler lives, feasts, writes and
//  sleeps (the classical people): the recipes of the lived palace, with
//  the pieces of the group «corte» of the pack (js/nobre-classico-corte.js;
//  arte/nobre/povos/classico_corte.py, _festa.py, _pinturas.py).
//  «The house by the sea». The feast: the wall of a thousand cups under
//  the hills and the partridges, on a pavement of painted squares. The
//  study: the meadow, the two griffins on the chair, the sea on the table.
//  The treasury: the mosaic of cones, and one pale field with the bull
//  over the golden octopuses. The chamber: the dolphins; the palm where
//  one dresses. The family's room: a pavilion open on a garden. The
//  children sleep under the sea; the guests under the harbour they came
//  in by. Each door is painted with what is behind it.
//  The halls of state are in js/sala-classico.js. The brief: planos/vitrine.md.
//  Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D, O = Sa && Sa.oficina && Sa.oficina.classico; if (!O) return;
  const { em, giro, jardim } = O, LADOS = ['fundo', 'dir', 'frente', 'esq'];
  const VERM = '#c4493a', CREME = '#fff6e4', AZUL = '#5d93ad', OCRE = '#e6ab55', CHAO_COR = '#ece4d6', NEGRO = '#33302f', CAL = [1.0, 0.94, 0.84], CLARO = [1.16, 1.12, 1.04];
  const parede = (S, k) => !S.lados[k].aberto, MJ = 0.18, MP = 0.28; // (the frames of a window, of a door)
  const RODA = ['esq', 'fundo', 'dir', 'frente']; // (the sides as the eye that comes in goes round them, left to right)

  // ------------------------------ what every room of the house is made of ------------------------------
  // the runs of a side between two heights, from one frame to the next — a frame near a corner comes out narrower (K.moldura), and what stops where the wide one would have
  // been leaves a hole in the wall: the frame's true breadth, and the run goes a hair under it
  const larg = (S, k, v) => { const F = S.lados[k], j = v.tipo === 'janela', w0 = j ? MJ : MP; let w = Math.min(w0, F.len / 2 - Math.abs(v.u0) - 0.03, F.len / 2 - Math.abs(v.u1) - 0.03, S.H - v.y1 - 0.03); if (j) w = Math.min(w, v.y0 - 0.02); for (const q of F.vaos) if (q !== v && q.y1 > v.y0 - w0 && q.y0 < v.y1 + w0) { const g = q.u0 >= v.u1 ? q.u0 - v.u1 : v.u0 - q.u1; if (g >= 0) w = Math.min(w, g / 2 - 0.01); } return Math.max(0, w - 0.006); };
  function livres(S, K, k, y0, y1) { const L = S.lados[k].len / 2; let out = [[-L, L]]; for (const v of K.vaos(k)) { const m = larg(S, k, v); if (v.y1 + m < y0 || (v.y0 > 0.1 ? v.y0 - m : 0) > y1) continue; out = out.flatMap(([a, b]) => [[a, Math.min(b, v.u0 - m)], [Math.max(a, v.u1 + m), b]]).filter(q => q[1] - q[0] > 0.02); } return out; }
  // the frames of the openings
  const vaos = (S, K, trim, w) => { for (const k of LADOS) if (parede(S, k)) for (const v of K.vaos(k)) { const j = v.tipo === 'janela'; K.moldura(k, v, { trim: trim || 'batente', w: j ? MJ : w || MP, sai: j ? 0.06 : 0.08 }); } };
  // a painted country that runs on round the corners, the same line of hills all the way: where its picture begins on each side (l: its repeat). The one
  // corner where it does not close is the one behind whoever comes in
  const corre = (S, l) => { let s = 0; const r = {}; for (const k of RODA) { r[k] = -S.lados[k].len / 2 - (s % l); s += S.lados[k].len; } return r; };
  const pais = (S, K, tile, l, de, ate, cor, sai) => { const i = corre(S, l); for (const k of LADOS) if (parede(S, k)) K.parede(k, { tile, de, ate, sai: sai || 0.02, inicio: i[k], cor: typeof cor === 'function' ? cor(k) : cor }); };
  const liso = (S, K, de, ate, cor, ks) => { if (ate - de > 0.02) for (const k of ks || LADOS) if (parede(S, k)) K.parede(k, { de, ate, tile: 'gesso', cor, sai: 0.018 }); };
  // the foot of the walls: the dark plinth, the slabs up to h, a strip on them
  function pe(S, K, h, trim, ht, tile, cor) { K.linha('rodape', { y: 0, h: 0.24, perfil: 'rodape', sai: 0.06 }); for (const k of LADOS) if (parede(S, k)) K.parede(k, { de: 0.2, ate: h + 0.02, tile: tile || 'ortostato', cor, sai: 0.04 }); if (trim) K.linha(trim, { y: h, h: ht, sai: 0.055 }); }
  // a floor or a ceiling goes round the wells of the stairs
  const sobra = (r, furos) => (furos.length ? Sa.fora(r, furos) : [r]).filter(q => q[2] - q[0] > 0.01 && q[3] - q[1] > 0.01), inteira = S => [-S.W / 2, -S.D / 2, S.W / 2, S.D / 2];
  // the ceiling: painted boards, the round beams of the house across the short way, each end of theirs in its painted sleeve
  function forro(S, K, o) {
    const y = S.H - 0.02, furos = Sa.pocos(S, true), sala = inteira(S), x = S.W <= S.D, L = x ? S.D : S.W, n = Math.max(2, Math.round(L / (o.passo || 1.05))), [w, h] = o.sec || [0.16, 0.18];
    for (const r of sobra(sala, furos)) K.teto({ tile: o.tile || 'gesso', r, y, cor: o.tabua }); K.vigas({ eixo: x ? 'x' : 'z', n, sec: [w, h], y, tile: 'gesso', cor: o.viga });
    if (o.mangas) for (let i = 0; i < n; i++) { const c = -L / 2 + L * (i + 0.5) / n, A = (x ? S.W : S.D) / 2; for (const s of [-1, 1]) { let a = A; for (const [l, cor, e] of o.mangas) { const p = Math.min(s * a, s * (a - l)), q = Math.max(s * a, s * (a - l)), g = w / 2 + e; K.bloco(x ? [p, y - h - e, c - g, q, y, c + g] : [c - g, y - h - e, p, c + g, y, q], { tile: 'gesso', cor, faces: 'xXzZy', corte: 'olho', teto: 1 }); a -= l; } } }
  }
  const MANGA = [[0.30, VERM, 0.014], [0.045, CREME, 0.02], [0.08, OCRE, 0.014], [0.045, CREME, 0.02]];
  // the floor: gypsum from wall to wall, and in the largest place the stairs leave the room's own pavement, whole squares of it (l metres), inside the running
  // wave. o: { tile, l, cor, folga (the bare border at least), borda (false: none) } → the rectangle of the pavement
  function chao(S, K, o) {
    const furos = Sa.pocos(S), g = 0.17, b = o.borda === false ? 0 : 0.3; for (const r of sobra(inteira(S), furos)) K.piso({ tile: 'gesso', r, y: 0.013, cor: o.cor || CHAO_COR });
    let r = inteira(S); for (const f of furos) r = [[r[0], r[1], f[0] - g, r[3]], [f[2] + g, r[1], r[2], r[3]], [r[0], r[1], r[2], f[1] - g], [r[0], f[3] + g, r[2], r[3]]].sort((p, q) => (q[2] - q[0]) * (q[3] - q[1]) - (p[2] - p[0]) * (p[3] - p[1]))[0];
    const l = o.l || 0.4, f = (o.folga === undefined ? 0.1 : o.folga) + b, nx = Math.floor((r[2] - r[0] - 2 * f) / l + 0.02), nz = Math.floor((r[3] - r[1] - 2 * f) / l + 0.02), cx = (r[0] + r[2]) / 2, cz = (r[1] + r[3]) / 2; if (nx < 2 || nz < 2) return null; const q = [cx - nx * l / 2, cz - nz * l / 2, cx + nx * l / 2, cz + nz * l / 2];
    if (o.tile) K.piso({ tile: o.tile, r: q, y: 0.016, fase: [(nx % 2) * l / 2 / o.m, (nz % 2) * l / 2 / o.m] }); if (b) K.cercadura('borda-piso', { r: [q[0] - b, q[1] - b, q[2] + b, q[3] + b], w: b, y: 0.017 }); return q;
  }
  // a stretch of one of the people's pictures, whole: c [x0, y0, x1, y1] its metres from the picture's own foot; on the side k, its middle at (u, y), w wide; a strip for a frame
  function recorte(S, K, k, tipo, nome, c, u, y, w, trim, cor) {
    const N = G.Nobre3D, M = N[tipo] && N[tipo](S.povo, nome); if (!M || !parede(S, k)) return false; const F = S.lados[k], h = w * (c[3] - c[1]) / (c[2] - c[0]); const uv = tipo === 'mural' ? (a, b) => [M.uv[0] + (M.uv[2] - M.uv[0]) * a / M.m[0], M.uv[1] + (M.uv[3] - M.uv[1]) * b / M.m[1]] : tipo === 'trim' ? (a, b) => [a / M.len, M.v[0] + (M.v[1] - M.v[0]) * b / M.h] : (a, b) => [a / M.m[0], b / M.m[1]];
    K.superficie({ [tipo]: nome, nu: 4, nv: 4, f: (a, b) => em(F, u + (a - 0.5) * w, y + (b - 0.5) * h, 0.03), uv: (a, b) => uv(c[0] + (c[2] - c[0]) * a, c[1] + (c[3] - c[1]) * b), cor }); if (trim) K.moldura(k, { tipo: 'janela', u0: u - w / 2 + 0.01, u1: u + w / 2 - 0.01, y0: y - h / 2 + 0.01, y1: y + h / 2 - 0.01 }, { trim, w: 0.12, sai: 0.05 }); return true;
  }
  // the runs of wall between two heights with no opening and no tall piece of the plan before them, the widest first (a picture is not hung behind a wardrobe)
  function vagas(S, K, y0, y1) {
    const out = []; for (const k of LADOS) if (parede(S, k)) { const F = S.lados[k], L = F.len / 2; let R = livres(S, K, k, y0, y1); for (const it of S.itens) { if ((it.y || 0) + it.h < y0 + 0.12 || /^(lampadario|braseiro)$/.test(it.kind)) continue; const x = it.x - F.o[0], z = it.z - F.o[1], de = Math.abs(Math.cos(it.ry) * F.u[0] - Math.sin(it.ry) * F.u[1]) > 0.7, w = (de ? it.w : it.d) / 2 + 0.10, d = (de ? it.d : it.w) / 2, u = x * F.u[0] + z * F.u[1]; if (x * F.n[0] + z * F.n[1] - d > 0.3) continue;
        const n = []; for (const [a, b] of R) { if (u + w <= a || u - w >= b) { n.push([a, b]); continue; } if (u - w > a + 0.05) n.push([a, u - w]); if (u + w < b - 0.05) n.push([u + w, b]); } R = n; } for (const [a, b] of R) if (a < L && b > -L) out.push({ k, a, b }); }
    return out.sort((p, q) => q.b - q.a - p.b + p.a);
  }
  // a frieze of beasts laid on the free runs of the walls so that none is cut: it begins and it ends where the painter left air between two. GAPS: those places,
  // in metres of the two pictures one after the other; h: its height (its own is 0.36)
  const ARES = [0, 0.84, 1.86, 2.88, 3.58, 4.02, 4.86, 5.36], VOLTA = 5.76;
  function aves(S, K, y, h, cor) {
    const e = (h || 0.36) / 0.36; let n = S.id % ARES.length; for (const k of RODA) if (parede(S, k)) for (const [a, b] of livres(S, K, k, y, y + 0.36 * e)) { const L = (b - a) / e; if (L < 0.3) continue; let m = null;
      ARES.forEach((g, i) => { const f = (g + L) % VOLTA, d = ARES.concat(VOLTA).reduce((t, q) => (Math.abs(q - f) < Math.abs(t) ? q - f : t), 9), p = Math.abs(d) + 0.012 * ((i + ARES.length - n) % ARES.length); if (!m || p < m.p) m = { p, i, g: g + d / 2 }; });
      n = m.i + 3; K.linha('perdizes', { y, h: 0.36 * e, lados: [k], de: a, ate: b, fase: (m.g + L / 2) / 2.88, sai: 0.03, cor, mais: ['perdizes-2'] }); }
  }
  // the strong leaf at every door that gives on the treasury, from both its sides
  const portaForte = (S, K) => { for (const k of LADOS) for (const v of K.vaos(k, 'porta')) { const d = S.p.doors.find(q => q.id === v.porta); if (d && (d.rooms || []).some(r => { const m = S.p.rooms.find(q => q.id === r); return m && m.fn === 'tesouro'; })) K.porta(v, 'folha-tesouro'); } };
  // ------------------------------ the doors ------------------------------
  // each leaf tells what is behind it: the birds of the frieze the feast, a dolphin the chamber, stars and fishes the children, the lily the family, the ships the guests, the
  // great shield the council. The griffin keeps the study's alone, where one governs (D-1095j: on every door it was a stamp). Painted boards: a picture over, the running
  // spiral under, the checker between them, a turned knob in the middle. (faixas: rows of a band, l metres of it each, from; r: a cut of one picture, in its metres.)
  // From inside, a door that gives on the court or on a passage has the cornice's discs and no beast
  const SINAL = {
    banquete: { cor: VERM, fundo: AZUL, faixas: [['perdizes', 1.01], ['perdizes', 1.86], ['perdizes', 0.01], ['perdizes-2', 1.13]], l: 0.855 }, hospedes: { cor: AZUL, fundo: VERM, faixas: [['porto', 1.885], ['porto', 2.67]], l: 0.68 }, conselho: { cor: '#a33227', fundo: AZUL, trim: 'escudos', r: [1.60, 0.02, 2.32, 1.28] },
    aposento: { cor: AZUL, fundo: VERM, mural: 'golfinhos', r: [2.795, 0.14, 3.47, 1.54] }, filhos: { cor: OCRE, fundo: AZUL, tile: 'mar-chao', r: [0.25, 0, 1.35, 2.2] }, familia: { cor: VERM, fundo: OCRE, tile: 'ondas-azul', r: [0.03, 0.02, 1.17, 2.3] }
  }, FORA = { cor: VERM, fundo: AZUL, faixas: [['discos', 0], ['discos', 0.4], ['discos', 0], ['discos', 0.4]], l: 0.8 }; SINAL.jantar = SINAL.familia;
  function folha(K, povo, w, h, frente, verso) {
    const N = G.Nobre3D, b = 0.085, t = 0.022, r = 0.034, g = 0.02; K.bloco([0, 0, -t, w, h, t], { tile: 'gesso', cor: VERM, faces: 'xXyY', corte: 'trama' });
    for (const [q, s] of [[frente, 1], [verso, -1]]) { const P = (x, y, z) => [s > 0 ? x : w - x, y, z * s], bl = (x0, y0, x1, y1, z1, cor) => K.bloco(s > 0 ? [x0, y0, t - 0.004, x1, y1, z1] : [w - x1, y0, -z1, w - x0, y1, 0.004 - t], { tile: 'gesso', cor, faces: s > 0 ? 'xXyYZ' : 'xXyYz' });
      const rt = (x0, y0, x1, y1, z, T, uv) => K.superficie(Object.assign({ nu: 1, nv: 1, f: (a, c) => P(x0 + (x1 - x0) * a, y0 + (y1 - y0) * c, z), uv }, T)), liso = (x0, y0, x1, y1, cor) => rt(x0, y0, x1, y1, t, { tile: 'gesso', cor }, (a, c) => [(x0 + (x1 - x0) * a) / 2.4 + (s > 0 ? 0.1 : 0.6), (y0 + (y1 - y0) * c) / 2.4]);
      const faixa = (nome, m0, e, x0, y0, x1, z) => { const T = N.trim(povo, nome); if (T) rt(x0, y0, x1, y0 + T.h * e, z, { trim: nome }, (a, c) => [(m0 + (x1 - x0) / e * a) / T.len, T.v[0] + (T.v[1] - T.v[0]) * (0.004 + 0.992 * c)]); }; const fio = (x0, y0, x1, y1, cor) => { const f = 0.016, z = r + 0.004; bl(x0, y0, x1, y0 + f, z, cor); bl(x0, y1 - f, x1, y1, z, cor); bl(x0, y0 + f, x0 + f, y1 - f, z, cor); bl(x1 - f, y0 + f, x1, y1 - f, z, cor); };
      // (the picture: rows of a frieze at one scale, or the cut of a picture as wide as the panel; the rest of the leaf is the panel below)
      const pw = w - 2 * b, topo = h - 0.12, max = h * 0.57; let alto; if (q.faixas) { const T = N.trim(povo, q.faixas[0][0]), e = pw / q.l, l = T ? T.h * e : 0.3, n = Math.max(1, Math.min(q.faixas.length, Math.floor((max + g) / (l + g)))); alto = n * l + (n - 1) * g; liso(b, topo - alto, w - b, topo, CREME); for (let i = 0; i < n; i++) faixa(q.faixas[i][0], q.faixas[i][1], e, b, topo - l - i * (l + g), w - b, t + 0.003); }
      else { const e = pw / (q.r[2] - q.r[0]); alto = Math.min(max, (q.r[3] - q.r[1]) * e); const M = q.trim ? N.trim(povo, q.trim) : q.tile ? N.tile(povo, q.tile) : N.mural(povo, q.mural); if (M) rt(b, topo - alto, w - b, topo, t + 0.003, q.trim ? { trim: q.trim } : q.tile ? { tile: q.tile } : { mural: q.mural }, (a, c) => { const x = q.r[0] + pw / e * a, y = q.r[1] + alto / e * c; return q.trim ? [x / M.len, M.v[0] + (M.v[1] - M.v[0]) * y / M.h] : [x / M.m[0], y / M.m[1]]; }); }
      const y1 = topo - alto, y0 = y1 - 0.16, ym = 0.16; bl(0, 0, b, h, r, q.cor); bl(w - b, 0, w, h, r, q.cor); bl(b, 0, w - b, ym, r, q.cor); bl(b, y0, w - b, y1, r, q.cor); bl(b, topo, w - b, h, r, q.cor); faixa('moldura', 0.06, 1, b, y0 + 0.02, w - b, r + 0.003); fio(b, y1, w - b, topo, CREME);
      liso(b, ym, w - b, y0, q.fundo); fio(b, ym, w - b, y0, CREME); if (y0 - ym > 0.4) faixa('espiral', 0.3, 1, b + 0.016, (ym + y0) / 2 - 0.15, w - b - 0.016, t + 0.004);
      K.torno([[0.001, -0.030], [0.021, -0.021], [0.030, 0], [0.021, 0.021], [0.001, 0.030]], { p: P(w / 2, y1 - 0.08, r + 0.020), tile: 'gesso', cor: OCRE, n: 12, corte: 'olho' }); }
  }
  // (a door between two of these rooms is told once, by the first of them; with the council, by the other — it does not wait for the group. The study's and the treasury's
  // have the leaves of their own)
  function portas(S, K) {
    for (const k of LADOS) for (const v of K.vaos(k, 'porta')) { const d = S.p.doors.find(q => q.id === v.porta), o = d && S.p.rooms.find(q => q.id !== S.m.id && (d.rooms || []).includes(q.id)), fn = o ? o.fn : '', eu = SINAL[S.fn], ele = SINAL[fn]; if (!eu || /^(gabinete|tesouro)$/.test(fn)) continue;
      if (ele && (S.fn === 'conselho' || (fn !== 'conselho' && o.id < S.m.id))) continue; K.porta(v, (k2, w, h) => folha(k2, S.povo, w, h, ele || (S.fn === 'conselho' ? eu : FORA), eu)); }
  }
  // the house's column, slender and half sunk in the wall: red, wider upward, from a white ring to a black cushion under its slab; from y0 to y1 at u of the side k. Never
  // more than a hand out of the wall
  function coluna(S, K, k, u, y0, y1) {
    const F = S.lados[k], p = em(F, u, y0, 0.008), H = y1 - y0, t = (perfil, cor) => K.torno(perfil, { p, tile: 'gesso', cor, n: 18, corte: 'trama', espelho: true }), c = em(F, u, 0, 0.03), l = [Math.abs(F.u[0]) * 0.125 + Math.abs(F.n[0]) * 0.085, Math.abs(F.u[1]) * 0.125 + Math.abs(F.n[1]) * 0.085];
    t([[0.001, 0.0], [0.094, 0.0], [0.098, 0.022], [0.094, 0.045], [0.070, 0.055]], CREME); t([[0.066, 0.05], [0.067, 0.15], [0.0765, H / 2]], VERM); t([[0.0765, H / 2], [0.086, H - 0.235], [0.087, H - 0.225]], VERM); t([[0.087, H - 0.232], [0.098, H - 0.222], [0.098, H - 0.205], [0.086, H - 0.196]], OCRE);
    t([[0.084, H - 0.20], [0.105, H - 0.165], [0.114, H - 0.12], [0.105, H - 0.075], [0.084, H - 0.05]], NEGRO); K.bloco([c[0] - l[0], y1 - 0.055, c[2] - l[1], c[0] + l[0], y1, c[2] + l[1]], { tile: 'gesso', cor: CREME, faces: 'xXzZyY', corte: 'trama' });
  }
  // a row of them round a room, one on each side of every opening and at the corners' bays, under a painted beam at y1
  function colunata(S, K, y0, y1) {
    K.linha('viga', { y: y1, h: 0.30, sai: 0.10 }); for (const k of LADOS) if (parede(S, k)) for (const [a, b] of livres(S, K, k, y0, y1)) { const L = S.lados[k].len / 2, l = b - a; if (l < 0.34) continue; const ca = a < 0.02 - L, cb = b > L - 0.02; // (a corner has no column of its own)
      if (l < 0.75) { coluna(S, K, k, ca ? b - 0.15 : cb ? a + 0.15 : (a + b) / 2, y0, y1); continue; } if (!ca) coluna(S, K, k, a + 0.15, y0, y1); if (!cb) coluna(S, K, k, b - 0.15, y0, y1); }
  }
  // the well of a stair: a low white wall with the running spiral, under a red rail
  const guarda = K => K.guarda({ alto: 0.92, grosso: 0.09, tile: 'gesso', cor: CREME, faixa: 'espiral', y: 0.34, hFaixa: 0.30, capa: 'gesso', corCapa: VERM, hCapa: 0.07, beira: 0.02 });

  // the lamp of the wall of cups: a dish of painted clay hung before its grotto by three cords, over the heads, lit with the nearest stand (as one lamp, K.item's outra):
  // by the stand alone the cups were the darkest thing of the night. → its wicks
  function candeia(S, K, it) {
    const c = Math.cos(it.ry), s = Math.sin(it.ry), d = it.d / 2 + 0.74, x = it.x + s * d, z = it.z + c * d, y = 2.68, alto = y + 0.52, t = (perfil, cor) => K.torno(perfil, { p: [x, y, z], tile: 'gesso', cor, n: 28, corte: 'trama', espelho: true }), fio = (a, b, r) => { const v = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], n = Math.max(2, Math.ceil(Math.hypot(...v) / 0.1)); K.varre([[r, 0], [0, r], [-r, 0], [0, -r], [r, 0]], Array.from({ length: n + 1 }, (_, i) => a.map((q, k) => q + v[k] * i / n)), { tile: 'gesso', cor: '#7a4a30', corte: 'trama' }); };
    t([[0.001, -0.012], [0.055, -0.006], [0.115, 0.022]], VERM); t([[0.115, 0.022], [0.150, 0.048], [0.166, 0.070]], CREME); t([[0.166, 0.070], [0.180, 0.094], [0.176, 0.102], [0.160, 0.098]], VERM); t([[0.160, 0.098], [0.110, 0.060], [0.001, 0.046]], OCRE); const B = [];
    for (let i = 0; i < 3; i++) { const g = i * Math.PI * 2 / 3 + 0.5; fio([x + Math.cos(g) * 0.168, y + 0.095, z + Math.sin(g) * 0.168], [x, alto, z], 0.0045); } fio([x, alto - 0.01, z], [x, S.H - 0.02, z], 0.007); K.torno([[0.001, -0.03], [0.022, -0.016], [0.026, 0.0], [0.022, 0.016], [0.001, 0.03]], { p: [x, alto, z], tile: 'gesso', cor: OCRE, n: 12, corte: 'trama' });
    for (let i = 0; i < 4; i++) { const g = i * Math.PI / 2 + it.ry + Math.PI / 4; K.torno([[0.001, 0], [0.018, 0.004], [0.022, 0.018], [0.014, 0.026]], { p: [x + Math.cos(g) * 0.150, y + 0.082, z + Math.sin(g) * 0.150], tile: 'gesso', cor: CREME, n: 10, corte: 'trama' }); B.push([x + Math.cos(g) * 0.150, y + 0.112, z + Math.sin(g) * 0.150]); } return B;
  }
  // the plan's pieces with the group's models; what it has none for, as the halls of state draw it. Wool only where the people have it. (The griffins' chair is his who
  // governs, in the study: at the table he sits in the house's own.) → the room with what is left
  const SEU = new Set(['cofre', 'estante-arquivo', 'oratorio', 'mesa-gabinete', 'mesa-mapa', 'mesa-escriba', 'mesa-casa', 'cama-casal', 'cama', 'berco', 'armario', 'arca', 'bau', 'estante-tesouro', 'parede-tacas', 'aparador-tacas', 'estrado-musico', 'mesa-banquete', 'banquinho', 'cadeira', 'banco', 'tear', 'esteira-comer', 'lampadario']);
  const LA = { 'cama-casal': ['cama-casal-roupa'], cama: ['cama-roupa', 'cama-roupa-2'], berco: ['berco-roupa'], banquinho: ['banquinho-almofada'], tear: ['tear-pano'] };
  function pecas(S, K) {
    const la = S.tem('la'), conta = {}, resto = [], tacas = S.itens.find(i => i.kind === 'parede-tacas'), dono = tacas && S.itens.filter(i => i.kind === 'lampadario').sort((a, b) => Math.hypot(a.x - tacas.x, a.z - tacas.z) - Math.hypot(b.x - tacas.x, b.z - tacas.z))[0]; let camas = 0;
    for (const it of S.itens) { const k = it.kind, nome = k === 'bau' ? 'arca' : k === 'cadeira-alta' && S.fn === 'banquete' ? 'cadeira' : k, M = G.Nobre3D.modelo(S.povo, nome);
      if (k === 'banco-cama' && G.Nobre3D.modelo(S.povo, k)) { const n = Math.max(1, Math.round(it.w / 0.70)), p = it.w / n, c = Math.cos(it.ry), s = Math.sin(it.ry); K.toma(it); for (let i = 0; i < n; i++) { const e = (i + 0.5) * p - it.w / 2, q = { p: [it.x + e * c, it.y + 0.012, it.z - e * s], ry: it.ry, k: [p / 0.70, 1, 1] }; K.modelo(k, q); if (la) K.modelo('banco-cama-roupa' + (i % 2 ? '-2' : ''), q); } continue; }
      if (!SEU.has(nome) || !M || (k === 'banco' && Math.abs(it.w / 1.10 - 1) > 0.12)) { resto.push(it); continue; }
      if (k === 'mesa-casa' && it.d > 1.9) { const n = Math.round(it.d / 0.93), p = it.d / n, c = Math.cos(it.ry), s = Math.sin(it.ry); K.toma(it); for (let i = 0; i < n; i++) { const e = (i + 0.5) * p - it.d / 2; K.modelo(k, { p: [it.x + e * s, it.y + 0.012, it.z + e * c], ry: it.ry, k: [it.w / 1.25, 1, p] }); } continue; }
      K.item(it, nome, nome === 'mesa-casa' ? { ajusta: 1 } : k === 'lampadario' && it === dono ? { outra: candeia(S, K, tacas) } : k === 'parede-tacas' ? { cor: [1.34, 1.30, 1.22] } : {}); conta[k] = (conta[k] || 0) + 1; if (la && LA[k]) { const r = LA[k][k === 'cama' ? camas++ % 2 : 0]; if (K.tem('modelo', r)) K.item(it, r); } if (k === 'mesa-mapa') K.mapa(it, { y: 0.863, margem: 0.12, modelo: 'mesa-mapa' }); }
    return Object.assign({}, S, { itens: resto });
  }
  const mobilia = (S, K) => { portas(S, K); O.pecas(pecas(S, K), K); };

  // ------------------------------ the feast ------------------------------
  // the slabs and a line of small waves; the hills, ochre and cream, all round; the partridges under the ceiling's edge; the discs, and blue beams on them. The wall of
  // cups is the plan's: nothing on the walls speaks as loud. In its second room, where there are no cups, the birds come down to the eyes of who sits — the partridges and
  // the hoopoes in the myrtle, two and a half times as large, right round the tables — and the running spiral takes their place above
  function banquete(S, K) {
    const yT = S.H - 0.42, yP = 3.04, tacas = S.itens.some(i => i.kind === 'parede-tacas'), h = 0.90; vaos(S, K); pe(S, K, 0.80, 'degrau', 0.15, null, CLARO);
    if (tacas) { pais(S, K, 'ondas-fresco', 3.5, 0, yP - 0.08, CLARO); aves(S, K, yP); }
    else { const i = corre(S, 3.5); for (const k of LADOS) if (parede(S, k)) K.parede(k, { tile: 'ondas-fresco', de: 0.93, ate: yP - 0.08, base: -0.19, inicio: i[k], sai: 0.02, cor: [1.44, 1.38, 1.24] }); aves(S, K, 0.94, h, [1.26, 1.22, 1.14]); K.linha('moldura', { y: 0.93 + h, h: 0.12, sai: 0.05 }); K.linha('espiral', { y: yP, h: 0.36, sai: 0.03 }); }
    K.linha('moldura', { y: yP - 0.12, h: 0.12, sai: 0.05 }); K.linha('degrau', { y: yP + 0.36, h: 0.13, sai: 0.045 }); liso(S, K, yP + 0.47, yT - 0.26, CLARO); K.linha('viga', { y: yT - 0.28, h: 0.28, sai: 0.045 }); K.linha('discos', { y: yT, h: 0.40, sai: 0.06 });
    forro(S, K, { tabua: [1.34, 1.04, 0.62], viga: AZUL, mangas: MANGA }); chao(S, K, { tile: 'ondas-chao', l: 0.6, m: 2.4, folga: 0.04 }); mobilia(S, K); K.fachos({ k: 0.8 });
  }
  banquete.estradoNu = true;

  // ------------------------------ the study ------------------------------
  // the meadow of the lilies all round, the reading chair with its two griffins; the land laid on its table; the strong door
  function gabinete(S, K) { jardim(pecas(S, K), K, { y: 0.8, folga: 0.5 }); portaForte(S, K); }

  // ------------------------------ the treasury ------------------------------
  // cold and dark: the mosaic of cones as high as the windows, the ceiling of a night with pale beams. Behind the chests one pale field in its frame, and on it
  // the head of the bull that keeps them; the guards' shields over the shelves
  const CONES = [1.32, 1.26, 1.18];
  function tesouro(S, K) {
    const cofres = S.itens.filter(i => i.kind === 'cofre'), dist = k => { const F = S.lados[k]; return cofres.reduce((t, c) => t + Math.abs((c.x - F.o[0]) * F.n[0] + (c.z - F.o[1]) * F.n[1]), 0); }, claro = cofres.length ? LADOS.slice().sort((a, b) => dist(a) - dist(b))[0] : 'fundo';
    const y1 = LADOS.reduce((y, k) => K.vaos(k, 'janela').reduce((t, v) => (v.y0 > 1.6 ? Math.min(t, v.y0 - MJ) : t), y), 2.4) - 0.17, frio = [0.86, 0.98, 1.03]; vaos(S, K);
    K.linha('rodape', { y: 0, h: 0.24, perfil: 'rodape', sai: 0.06 }); for (const k of LADOS) if (parede(S, k) && k !== claro) K.parede(k, { tile: 'cones', de: 0.24, ate: y1 + 0.02, sai: 0.02, cor: CONES });
    if (parede(S, claro)) { const F = S.lados[claro], L = F.len / 2, us = cofres.map(c => (c.x - F.o[0]) * F.u[0] + (c.z - F.o[1]) * F.u[1]), a = Math.max(0.16 - L, us.length ? Math.min(...us) - 0.52 : -1), b = Math.min(L - 0.16, us.length ? Math.max(...us) + 0.52 : 1), q = { tile: 'cones', de: 0.24, ate: y1 + 0.02, sai: 0.02, cor: CONES }; K.parede(claro, Object.assign({ u1: a, inicio: a }, q)); K.parede(claro, Object.assign({ u0: b, inicio: b }, q));
      K.parede(claro, { tile: 'gesso', de: 0.24, ate: y1 + 0.02, u0: a, u1: b, sai: 0.018, cor: CLARO }); K.moldura(claro, { tipo: 'janela', u0: a + 0.11, u1: b - 0.11, y0: 0.36, y1: y1 - 0.14 }, { trim: 'moldura', w: 0.12, sai: 0.045 });
      const h = Math.min(0.99, y1 - 0.24 - 0.78), k = h / 1.365; if (k > 0.45 && K.tem('modelo', 'cabeca-boi')) K.modelo('cabeca-boi', { p: em(F, (a + b) / 2, 0.78, 0.022), ry: giro(F), k }); }
    K.linha('espiral', { y: y1 - 0.02, h: 0.19, sai: 0.055 }); const yT = S.H - 0.42; liso(S, K, y1 + 0.15, yT + 0.02, frio); K.linha('discos', { y: yT, h: 0.40, sai: 0.05 }); const cega = LADOS.filter(k => parede(S, k) && !K.vaos(k).some(v => v.y1 > y1)).sort((a, b) => S.lados[b].len - S.lados[a].len)[0]; if (cega) { if (S.tem('couro')) O.escudos(S, K, cega, (y1 + 0.17 + yT) / 2, 1.32); else O.paineis(S, K, y1 + 0.2, yT, 1.8, false, cega); }
    const porta = LADOS.find(k => k !== cega && parede(S, k) && K.vaos(k, 'porta').length && !K.vaos(k, 'janela').length); if (porta && S.tem('couro')) O.escudos(S, K, porta, (y1 + 0.17 + yT) / 2, 1.32); // (and on the wall one faces going out)
    forro(S, K, { tabua: [0.20, 0.33, 0.42], viga: CREME, mangas: MANGA, passo: 0.95 }); chao(S, K, { cor: [0.62, 0.68, 0.70], folga: 0.12 }); mobilia(S, K); portaForte(S, K); K.fachos({ k: 0.8 });
  }

  // ------------------------------ the chamber ------------------------------
  // the dolphins on its widest wall, over the running spiral; the sea for a floor, the woven spirals overhead. (No curtain at the bed's window: the plan's two
  // lamps burn a hand from its edges.) Its second room, where one dresses, is of the same walls, and the palm of the dates in the place of the dolphins
  function aposento(S, K) {
    const cama = S.itens.some(i => /^cama/.test(i.kind)), y0 = 1.10, y2 = 3.44, yT = S.H - 0.42; vaos(S, K, 'batente'); pe(S, K, 0.80, 'espiral', 0.30); liso(S, K, y0, y2 + 0.02, CAL); K.linha('degrau', { y: y2, h: 0.15, sai: 0.045 }); liso(S, K, y2 + 0.13, yT + 0.02, [0.62, 0.86, 0.94]); K.linha('discos', { y: yT, h: 0.40, sai: 0.05 });
    const V = vagas(S, K, y0, y2), m = V[0], ym = (y0 + y2) / 2 + 0.02, quadro = (q, mural, w, h) => { const u = (q.a + q.b) / 2; if (!K.tem('mural', mural)) return; K.parede(q.k, { mural, u0: u - w / 2, u1: u + w / 2, de: ym - h / 2, ate: ym + h / 2, sai: 0.03 }); K.moldura(q.k, { tipo: 'janela', u0: u - w / 2 + 0.01, u1: u + w / 2 - 0.01, y0: ym - h / 2 + 0.01, y1: ym + h / 2 - 0.01 }, { trim: 'moldura', w: 0.12, sai: 0.05 }); };
    if (m && cama && m.b - m.a > 2.4) { const w = Math.min(4.25, m.b - m.a - 0.5); quadro(m, 'golfinhos', w, w / 2); } else if (m && m.b - m.a > 1.35) quadro(m, 'palmeira', 2.08 * 0.507, 2.08);
    // (on the next run, wide enough and with nothing tall before it: one bush of lilies)
    for (const q of V.slice(1, 2)) { const w = Math.min(0.92, q.b - q.a - 0.34); if (w > 0.72) recorte(S, K, q.k, 'tile', 'jardim', [0.32, 0.12, 1.74, 2.82], (q.a + q.b) / 2, ym, w, 'moldura'); }
    forro(S, K, { tile: 'teto-espiral', tabua: [1.12, 1.04, 0.92], viga: CREME, mangas: MANGA }); chao(S, K, { tile: 'mar-chao', l: 0.4, m: 2.4, folga: 0.12 }); mobilia(S, K); guarda(K); K.fachos({ k: 0.8 });
  }
  // ------------------------------ the family's room ------------------------------
  // a pavilion open on the garden: the blue country all round over a low foot, pale boards on red beams, the net of flowers underfoot
  function familia(S, K) {
    // (paler where the wall has the day behind it, and palest over the stairs, where no floor gives any light back)
    const P = Sa.pocos(S) || [], escada = k => { const F = S.lados[k]; return P.some(r => [[r[0], r[1]], [r[2], r[3]]].some(([x, z]) => Math.abs((x - F.o[0]) * F.n[0] + (z - F.o[1]) * F.n[1]) < 0.35)); };
    const yT = S.H - 0.42; vaos(S, K, 'batente'); pe(S, K, 0.55, 'degrau', 0.15); pais(S, K, 'ondas-azul', 3.5, 0.68, yT - 0.28, k => (escada(k) ? [2.6, 2.45, 2.1] : K.vaos(k, 'janela').length ? [1.9, 1.8, 1.62] : [1.55, 1.48, 1.38])); colunata(S, K, 0.70, yT - 0.30); K.linha('discos', { y: yT, h: 0.40, sai: 0.05 });
    forro(S, K, { tabua: [1.6, 1.48, 1.27], viga: VERM, mangas: [[0.30, AZUL, 0.014], [0.045, CREME, 0.02], [0.08, OCRE, 0.014], [0.045, CREME, 0.02]] }); chao(S, K, { tile: 'rede', l: 0.4, m: 1.6, folga: 0.12 }); mobilia(S, K); guarda(K); K.fachos({ k: 0.8 });
  }
  // the children's: they sleep under the sea — its scales and its fishes, whole, up to a line of waves —, and over the waves is the air, with swallows alone in it,
  // and the red of the evening at the top. (A swallow is the meadow's: that picture and the bare hills are one plaster, to the hundredth, so the wall is laid in stones
  // of one and of the other, flush, and no edge shows. Each stretch between two frames has its own, one low and one high, all going the same way round the room)
  const ANDORINHA = [2.955, 2.665, 3.54, 3.13]; // (its metres in the meadow's picture)
  function filhos(S, K) {
    const y1 = 2.16, yT = S.H - 0.42, y2 = Math.min(4.0, yT - 0.15), base = y2 - 3.8, i = corre(S, 3.5), [x0, h0, x1, h1] = ANDORINHA, w = x1 - x0, h = h1 - h0, FILAS = [y1 + 0.17, y1 + 0.18 + h]; vaos(S, K, 'degrau', 0.22); K.linha('rodape', { y: 0, h: 0.24, perfil: 'rodape', sai: 0.06 }); pais(S, K, 'mar-chao', 2.4, 0, y1 + 0.02, CLARO, 0.032); let n = S.id % 2;
    for (const k of LADOS) if (parede(S, k)) { const L = S.lados[k].len / 2, aves = [[], []], ceu = (de, ate, u0, u1) => { if (u1 - u0 > 0.004) K.parede(k, { tile: 'ondas-fresco', de, ate, u0, u1, base, inicio: i[k], sai: 0.02, cor: CLARO }); };
      if (K.tem('tile', 'jardim')) for (const [a, b] of livres(S, K, k, FILAS[0], FILAS[1] + h)) { const q = Math.min(3, Math.floor((b - a - 0.1) / (w + 0.12))); for (let j = 0; j < q; j++) aves[n++ % 2].push(a + (b - a) * (j + 0.5) / q - w / 2); }
      ceu(y1, FILAS[0], -L, L); ceu(FILAS[0] + h, FILAS[1], -L, L); ceu(FILAS[1] + h, y2 + 0.02, -L, L); aves.forEach((us, f) => { let a = -L; const y = FILAS[f]; for (const u of us.sort((p, q) => p - q)) { ceu(y, y + h, a, u); K.parede(k, { tile: 'jardim', de: y, ate: y + h, u0: u, u1: u + w, base: y - h0, inicio: u - x0, sai: 0.02, cor: CLARO }); a = u + w; } ceu(y, y + h, a, L); }); }
    K.linha('degrau', { y: y1, h: 0.15, sai: 0.055 }); K.linha('degrau', { y: y2, h: yT - y2 + 0.01, sai: 0.045 }); K.linha('discos', { y: yT, h: 0.40, sai: 0.05 });
    forro(S, K, { tabua: [0.92, 1.12, 1.16], viga: OCRE, mangas: MANGA }); chao(S, K, { folga: 0.10 }); mobilia(S, K); brinquedos(S, K); guarda(K); K.fachos({ k: 0.8 });
  }
  // (what the children left when they were called: a bird of baked clay on four wheels, on the blanket of the middle bed, and a game half played on the floor where nobody
  // walks into it — the draughts' two rows, the pebbles of one and the other: D-1095i, the director's note 11)
  function brinquedos(S, K) {
    const camas = S.itens.filter(i => i.kind === 'cama').sort((a, b) => Math.abs(a.x) - Math.abs(b.x)), it = camas[0]; if (it) { const c = Math.cos(it.ry), s = Math.sin(it.ry), M = G.Nobre3D.modelo(S.povo, S.tem('la') ? 'cama-roupa' : 'cama'), A = M && M.anc && M.anc.apoio1, y = (it.y || 0) + 0.012 + (A ? A[1] : 0.45), X = it.x + 0.14 * c + 0.52 * s, Z = it.z - 0.14 * s + 0.52 * c, g = it.ry + 2.2, co = Math.cos(g), si = Math.sin(g);
      const ovo = (x, y0, z, rx, ry, rz, cor) => K.superficie({ tile: 'gesso', cor, corte: 'trama', nu: 10, nv: 6, f: (u, v) => { const a = u * Math.PI * 2, b = v * Math.PI, p = [x - rx * Math.cos(b), y0 + ry * Math.sin(b) * Math.cos(a), z + rz * Math.sin(b) * Math.sin(a)]; return [X + p[0] * co + p[2] * si, y + p[1], Z - p[0] * si + p[2] * co]; }, uv: (u, v) => [u * 0.12, v * 0.08] });
      ovo(0, 0.108, 0, 0.098, 0.056, 0.052, CREME); ovo(-0.112, 0.130, 0, 0.052, 0.012, 0.032, AZUL); ovo(0.074, 0.152, 0, 0.026, 0.052, 0.024, CREME); ovo(0.088, 0.200, 0, 0.030, 0.025, 0.022, OCRE); ovo(0.124, 0.197, 0, 0.020, 0.008, 0.008, VERM); for (const l of [-1, 1]) { ovo(-0.014, 0.116, l * 0.016, 0.062, 0.036, 0.044, AZUL); for (const x of [-0.058, 0.058]) ovo(x, 0.033, l * 0.060, 0.033, 0.033, 0.011, VERM); } for (const x of [-0.058, 0.058]) ovo(x, 0.033, 0, 0.006, 0.006, 0.066, '#7a4a30'); }
    // (the floor's place: as far from the furniture and from the doors as it can be)
    const P = LADOS.flatMap(k => K.vaos(k).filter(v => v.y0 < 0.2).map(v => { const F = S.lados[k], u = (v.u0 + v.u1) / 2; return [F.o[0] + F.u[0] * u + F.n[0] * 0.5, F.o[1] + F.u[1] * u + F.n[1] * 0.5]; })), poco = Sa.pocos(S) || []; let m = null;
    for (let x = -S.W / 2 + 0.45; x <= S.W / 2 - 0.45; x += 0.1) for (let z = -S.D / 2 + 0.45; z <= S.D / 2 - 0.45; z += 0.1) { let d = Math.min(S.W / 2 - Math.abs(x), S.D / 2 - Math.abs(z)); for (const i of S.itens) { const t = Math.abs(Math.sin(i.ry)) > 0.7, w = (t ? i.d : i.w) / 2, l = (t ? i.w : i.d) / 2; d = Math.min(d, Math.hypot(Math.max(0, Math.abs(x - i.x) - w), Math.max(0, Math.abs(z - i.z) - l))); } for (const q of P) d = Math.min(d, Math.hypot(x - q[0], z - q[1]) - 0.35); for (const r of poco) d = Math.min(d, Math.hypot(Math.max(r[0] - x, 0, x - r[2]), Math.max(r[1] - z, 0, z - r[3])) - 0.2); if (!m || d > m.d + 1e-6) m = { d, x, z }; }
    if (!m || m.d < 0.3) return; const g = 0.42, co = Math.cos(g), si = Math.sin(g), em2 = (a, y, b) => [m.x + a * co + b * si, y, m.z - a * si + b * co]; K.bloco([m.x - 0.23, 0.0125, m.z - 0.15, m.x + 0.23, 0.0165, m.z + 0.15], { tile: 'gesso', cor: OCRE, ry: g, faces: 'xXzZY', corte: 'olho' });
    for (const l of [-1, 1]) K.superficie({ trim: 'moldura', nu: 1, nv: 1, f: (u, v) => em2((u - 0.5) * 0.42, 0.0172, l * 0.067 - (v - 0.5) * 0.12) });
    [[-0.15, 0.07, 0], [-0.03, 0.05, 0], [0.09, 0.075, 0], [-0.09, -0.06, 1], [0.03, -0.08, 1], [0.15, -0.055, 1], [0.29, 0.03, 0], [0.31, -0.06, 1], [-0.30, 0.05, 1]].forEach(([a, b, c]) => { const q = em2(a, Math.abs(a) > 0.23 ? 0.0122 : 0.0168, b); K.torno([[0.001, 0.0031], [0.008, 0.0028], [0.012, 0.0014], [0.012, 0]].reverse(), { p: q, tile: 'gesso', cor: c ? VERM : NEGRO, n: 10, corte: 'olho' }); });
  }
  // the guests': the harbour they came in by, a small frieze at the eye's height; warm plaster under it, roses strewn over it
  function hospedes(S, K) {
    const y0 = 1.42, y1 = 1.88, yT = S.H - 0.42; vaos(S, K, 'batente'); K.linha('rodape', { y: 0, h: 0.24, perfil: 'rodape', sai: 0.06 }); liso(S, K, 0.22, y0 - 0.10, [1.24, 0.86, 0.54]); K.linha('moldura', { y: y0 - 0.12, h: 0.12, sai: 0.05 }); liso(S, K, y0 - 0.12, yT + 0.02, CLARO); porto(S, K, y0); K.linha('moldura', { y: y1, h: 0.12, sai: 0.05 }); K.linha('discos', { y: yT, h: 0.40, sai: 0.05 });
    rosas(S, K, y1 + 0.36, yT - 0.18); forro(S, K, { tabua: [1.3, 1.2, 1.02], viga: AZUL, mangas: MANGA }); chao(S, K, { tile: 'rede', l: 0.4, m: 1.6, folga: 0.12 }); mobilia(S, K); guarda(K); K.fachos({ k: 0.8 });
  }
  // the harbour whole — its town, its quay and its two ships — on the widest run of wall; on every other run another of the painter's scenes, whole, never the
  // same across the room: the hill of the goats, the ship that comes in, the two ships at the oar. [picture, from, to] in metres of it
  const CENAS = [['porto-2', 1.30, 3.42], ['porto-2', 0.0, 0.84], ['porto', 1.88, 3.36], ['porto-2', 0.0, 1.28], ['porto-2', 0.72, 1.28]];
  function porto(S, K, y) {
    const T = []; for (const k of RODA) if (parede(S, k)) for (const [a, b] of livres(S, K, k, y, y + 0.46)) if (b - a > 0.1) T.push({ k, a, b, l: b - a }); const uso = new Map(); T.sort((p, q) => q.l - p.l);
    T.forEach((t, n) => { let c = ['porto', 0, 3.6]; if (n || t.l < 3) c = CENAS.slice().sort((p, q) => (uso.get(p) || 0) - (uso.get(q) || 0) || Math.abs(t.l - (p[2] - p[1])) - Math.abs(t.l - (q[2] - q[1])))[0]; uso.set(c, (uso.get(c) || 0) + 1);
      K.linha(c[0], { y, h: 0.46, lados: [t.k], de: t.a, ate: t.b, sai: 0.03, fase: (c[1] + c[2]) / 7.2, mais: [c[0] === 'porto' ? 'porto-2' : 'porto'] }); });
  }
  // the roses strewn on a wall: small painted discs, one row between the other's
  function rosas(S, K, y0, y1) {
    const M = G.Nobre3D.trim(S.povo, 'batente'); if (!M) return; const r = 0.092, l = 0.70, n = Math.max(1, Math.round((y1 - y0) / 0.48)), passo = M.len / 20, vm = (M.v[0] + M.v[1]) / 2, kv = (M.v[1] - M.v[0]) / M.h, e = 0.100 / r;
    for (const k of LADOS) if (parede(S, k)) { const F = S.lados[k], L = F.len / 2; for (let j = 0; j <= n; j++) { const y = y0 + (y1 - y0) * j / n; for (const [a, b] of livres(S, K, k, y - r - 0.04, y + r + 0.04)) { const m = Math.floor((b - a - 0.3) / l + 0.5), p = (b - a) / Math.max(1, m); for (let i = 0; i < m; i++) { const u = a + p * (i + (j % 2 ? 0.75 : 0.25)); if (u - r < a + 0.03 || u + r > b - 0.03 || Math.abs(u) + r > L - 0.05) continue;
      K.superficie({ trim: 'batente', nu: 14, nv: 1, corte: 'trama', f: (s, t) => { const g = -s * Math.PI * 2; return em(F, u + Math.cos(g) * r * t, y + Math.sin(g) * r * t, 0.026); }, uv: (s, t) => { const g = -s * Math.PI * 2; return [(passo * 0.5 + Math.cos(g) * r * e * t) / M.len, vm + Math.sin(g) * r * e * t * kv]; } }); } } } }
  }

  Sa.oficina.classico.portas = portas;
  for (const f of [banquete, gabinete, tesouro, aposento, familia, filhos, hospedes]) f.grupo = 'corte';
  Sa.estilo('classico', { banquete, gabinete, tesouro, aposento, familia, filhos, hospedes, jantar: familia });
})(window.G);
