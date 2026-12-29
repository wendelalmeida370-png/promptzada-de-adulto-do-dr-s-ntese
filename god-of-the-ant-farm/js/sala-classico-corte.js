'use strict';
// ============================================================
//  The rooms where the first cities' ruler lives, feasts, writes and
//  sleeps (the classical people): the recipes of the lived palace, with
//  the pieces of the group «corte» of the pack (js/nobre-classico-corte.js;
//  arte/nobre/povos/classico_festa.py, _festa_tacas.py, _festa_mao.py, _corte_plano.py, _estado.py).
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
  // the runs of a side between two heights, from one frame to the next: the frame's true breadth (one near a corner comes out narrower), and the run goes a hair under it
  const larg = (K, k, v) => Math.max(0, K.larguraDe(k, v, v.tipo === 'janela' ? MJ : MP, true) - 0.006);
  function livres(S, K, k, y0, y1) { const L = S.lados[k].len / 2; let out = [[-L, L]]; for (const v of K.vaos(k)) { const m = larg(K, k, v); if (v.y1 + m < y0 || (v.y0 > 0.1 ? v.y0 - m : 0) > y1) continue; out = out.flatMap(([a, b]) => [[a, Math.min(b, v.u0 - m)], [Math.max(a, v.u1 + m), b]]).filter(q => q[1] - q[0] > 0.02); } const c = S.coberto; if (c && c.k === k && y0 < c.y - 0.01) out = out.flatMap(([a, b]) => [[a, Math.min(b, c.a)], [Math.max(a, c.b), b]]).filter(q => q[1] - q[0] > 0.02); return out; }
  // (S.coberto: the stretch of a side that something of the room's own covers up to a height — the wall of cups —, { k, a, b, y }: nothing else is laid there. sem: the same, as the kit takes it for a
  // strip; trechos: what of a side is left, for a facing)
  const sem = S => (S.coberto ? { [S.coberto.k]: [{ u0: S.coberto.a, u1: S.coberto.b, y0: 0, y1: S.coberto.y }] } : undefined);
  const trechos = (S, k, y0) => { const c = S.coberto, L = S.lados[k].len / 2; return c && c.k === k && y0 < c.y - 0.01 ? [[-L, c.a], [c.b, L]].filter(q => q[1] - q[0] > 0.02) : [[undefined, undefined]]; };
  // the frames of the openings: roses, whole, a square of one at each corner (the small waves where a corner of the room leaves less than a rose's breadth); deep enough to stand before the board the world nails under a window. And a window on the
  // street is lined with the room's own plaster nearly through the wall: past the middle it was the front's, of another colour
  const vaos = (S, K, trim, w) => { for (const k of LADOS) if (parede(S, k)) for (const v of K.vaos(k)) { const j = v.tipo === 'janela', q = { trim: trim || 'batente', w: j ? MJ : w || MP, sai: j ? 0.082 : 0.09 }; if (q.trim === 'batente') { if (K.larguraDe(k, v, q.w, true) < 0.12) { q.trim = 'degrau'; q.w = 0.12; } else q.inteiras = 20; } K.moldura(k, v, q); if (j && v.rua && v.fundo > 0.05) K.ombreira(k, v, { fundo: Math.max(v.fundo, 2 * v.fundo - 0.07) }); } };
  // a painted country that runs on round the corners, the same line of hills all the way: where its picture begins on each side (l: its repeat). The one
  // corner where it does not close is the one behind whoever comes in
  const corre = (S, l) => { let s = 0; const r = {}; for (const k of RODA) { r[k] = -S.lados[k].len / 2 - (s % l); s += S.lados[k].len; } return r; };
  const pais = (S, K, tile, l, de, ate, cor, sai, base) => { const i = corre(S, l); for (const k of LADOS) if (parede(S, k)) for (const [u0, u1] of trechos(S, k, de)) K.parede(k, { tile, de, ate, u0, u1, base, sai: sai || 0.02, inicio: i[k], cor: typeof cor === 'function' ? cor(k) : cor }); };
  const liso = (S, K, de, ate, cor, ks) => { if (ate - de > 0.02) for (const k of ks || LADOS) if (parede(S, k)) for (const [u0, u1] of trechos(S, k, de)) K.parede(k, { de, ate, u0, u1, tile: 'gesso', cor, sai: 0.018 }); };
  // a thread of one colour round the room, three centimetres of it: what rules a plain field without a word
  const fio = (S, K, y, cor, h) => { for (const k of LADOS) if (parede(S, k)) K.parede(k, { de: y, ate: y + (h || 0.03), tile: 'gesso', cor: cor || VERM, sai: 0.024 }); };
  // the edge of the ceiling: the discs, and their own ochre behind them. cimo: where it begins — four hands under the ceiling, or over the frame of a window taller than that: the whole line
  // is then as much lower, for a row of discs that a frame cuts is a row of halves
  const cimo = (S, K) => { let y = S.H - 0.42; for (const k of LADOS) if (parede(S, k)) for (const v of K.vaos(k)) { const t = v.y1 + larg(K, k, v) + 0.006; if (t > y + 0.005 && t < S.H - 0.22) y = t; } return y; };
  const orla = (S, K, y, sai) => { liso(S, K, y, S.H - 0.01, [0.60, 0.40, 0.13]); K.linha('discos', { y, h: S.H - 0.02 - y, sai }); };
  // the foot of the walls: the dark plinth, the slabs up to h, a strip on them
  function pe(S, K, h, trim, ht, tile, cor) { K.linha('rodape', { y: 0, h: 0.24, perfil: 'rodape', sai: 0.06, sem: sem(S) }); for (const k of LADOS) if (parede(S, k)) for (const v of K.vaos(k)) if (v.y0 > 0.01 && v.y0 < 0.24) K.parede(k, { de: 0, ate: v.y0, u0: v.u0 - 0.1, u1: v.u1 + 0.1, tile: 'gesso', cor: CLARO, sai: 0.018 }); for (const k of LADOS) if (parede(S, k)) for (const [u0, u1] of trechos(S, k, 0)) K.parede(k, { de: 0.2, ate: h + 0.02, u0, u1, tile: tile || 'ortostato', cor, sai: 0.04 }); if (trim) { liso(S, K, h, h + ht + 0.02, cor || CLARO); K.linha(trim, { y: h, h: ht, sai: 0.055, sem: sem(S) }); } }
  // a floor or a ceiling goes round the wells of the stairs
  const sobra = (r, furos) => (furos.length ? Sa.fora(r, furos) : [r]).filter(q => q[2] - q[0] > 0.01 && q[3] - q[1] > 0.01), inteira = S => [-S.W / 2, -S.D / 2, S.W / 2, S.D / 2];
  // the ceiling: painted boards, the round beams of the house across the short way, each end of theirs in its painted sleeve
  function forro(S, K, o) {
    const y = S.H - 0.02, furos = Sa.pocos(S, true), sala = inteira(S), x = S.W <= S.D, L = x ? S.D : S.W, n = Math.max(2, Math.round(L / (o.passo || 1.05))), [w, h] = o.sec || [0.16, 0.18];
    const T = G.Nobre3D.tile(S.povo, o.tile || 'gesso'), M = T ? T.m : [1, 1], e = 0.004; for (const r of sobra(sala, furos)) K.teto({ tile: o.tile || 'gesso', r: [r[0] - e, r[1] - e, r[2] + e, r[3] + e], y, cor: o.tabua, fase: [(r[0] + r[2]) / 2 / M[0], -(r[1] + r[3]) / 2 / M[1]] }); // (round a stair's well it is of several pieces: a hair over one another, and one picture through them — dark dashes showed between two)
    K.vigas({ eixo: x ? 'x' : 'z', n, sec: [w, h], y, tile: 'gesso', cor: o.viga });
    if (o.mangas) for (let i = 0; i < n; i++) { const c = -L / 2 + L * (i + 0.5) / n, A = (x ? S.W : S.D) / 2; for (const s of [-1, 1]) { let a = A; for (const [l, cor, e] of o.mangas) { const p = Math.min(s * a, s * (a - l)), q = Math.max(s * a, s * (a - l)), g = w / 2 + e; K.bloco(x ? [p, y - h - e, c - g, q, y, c + g] : [c - g, y - h - e, p, c + g, y, q], { tile: 'gesso', cor, faces: 'xXzZy', corte: 'olho', teto: 1 }); a -= l; } } }
  }
  const MANGA = [[0.30, VERM, 0.014], [0.045, CREME, 0.02], [0.08, OCRE, 0.014], [0.045, CREME, 0.02]];
  // the floor: gypsum round it, and in the largest place the stairs leave the room's own pavement, whole squares of it (l metres), inside the running wave — each in pieces of a few squares, for a
  // floor of one piece was the longest work of the room, three times what a frame has to give. o: { tile, l, cor, tom (the pavement's), folga (the bare border at least), borda (false: none) } → the rectangle of the pavement
  function chao(S, K, o) {
    const PECA = 2.4, corta = (r, q) => { const n = Math.max(1, Math.ceil((r[2] - r[0]) / PECA)), m = Math.max(1, Math.ceil((r[3] - r[1]) / PECA)), w = (r[2] - r[0]) / n, d = (r[3] - r[1]) / m; for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) q([r[0] + i * w, r[1] + j * d, r[0] + (i + 1) * w, r[1] + (j + 1) * d]); };
    const gesso = r => corta(r, p => K.piso({ tile: 'gesso', r: p, y: 0.013, cor: o.cor || CHAO_COR, fase: [(p[0] + p[2]) / 4.8, -(p[1] + p[3]) / 4.8] }));
    const furos = Sa.pocos(S), g = 0.17, b = o.borda === false ? 0 : 0.3, tudo = sobra(inteira(S), furos);
    let r = inteira(S); for (const f of furos) r = [[r[0], r[1], f[0] - g, r[3]], [f[2] + g, r[1], r[2], r[3]], [r[0], r[1], r[2], f[1] - g], [r[0], f[3] + g, r[2], r[3]]].sort((p, q) => (q[2] - q[0]) * (q[3] - q[1]) - (p[2] - p[0]) * (p[3] - p[1]))[0];
    const l = o.l || 0.4, f = (o.folga === undefined ? 0.1 : o.folga) + b, nx = Math.floor((r[2] - r[0] - 2 * f) / l + 0.02), nz = Math.floor((r[3] - r[1] - 2 * f) / l + 0.02), cx = (r[0] + r[2]) / 2, cz = (r[1] + r[3]) / 2; if (nx < 2 || nz < 2 || !o.tile && !b) { tudo.forEach(gesso); return null; } const q = [cx - nx * l / 2, cz - nz * l / 2, cx + nx * l / 2, cz + nz * l / 2];
    const dentro = o.tile ? [q[0] - 0.02, q[1] - 0.02, q[2] + 0.02, q[3] + 0.02] : null; for (const t of tudo) for (const p of dentro ? Sa.fora(t, [dentro]) : [t]) gesso(p);
    if (o.tile) corta(q, p => K.piso({ tile: o.tile, r: p, y: 0.016, cor: o.tom, fase: [((p[0] + p[2]) / 2 - cx) / o.m + (nx % 2) * l / 2 / o.m, -((p[1] + p[3]) / 2 - cz) / o.m + (nz % 2) * l / 2 / o.m] })); if (b) K.cercadura('borda-piso', { r: [q[0] - b, q[1] - b, q[2] + b, q[3] + b], w: b, y: 0.017 }); return q;
  }
  // a stretch of one of the people's pictures, whole: c [x0, y0, x1, y1] its metres from the picture's own foot; on the side k, its middle at (u, y), w wide; a strip for a frame
  function recorte(S, K, k, tipo, nome, c, u, y, w, trim, cor) {
    const N = G.Nobre3D, M = N[tipo] && N[tipo](S.povo, nome); if (!M || !parede(S, k)) return false; const F = S.lados[k], h = w * (c[3] - c[1]) / (c[2] - c[0]); const uv = tipo === 'mural' ? (a, b) => [M.uv[0] + (M.uv[2] - M.uv[0]) * a / M.m[0], M.uv[1] + (M.uv[3] - M.uv[1]) * b / M.m[1]] : tipo === 'trim' ? (a, b) => [a / M.len, M.v[0] + (M.v[1] - M.v[0]) * b / M.h] : (a, b) => [a / M.m[0], b / M.m[1]];
    K.superficie({ [tipo]: nome, nu: 4, nv: 4, f: (a, b) => em(F, u + (a - 0.5) * w, y + (b - 0.5) * h, 0.03), uv: (a, b) => uv(c[0] + (c[2] - c[0]) * a, c[1] + (c[3] - c[1]) * b), cor }); if (trim) K.moldura(k, { tipo: 'janela', u0: u - w / 2 + 0.01, u1: u + w / 2 - 0.01, y0: y - h / 2 + 0.01, y1: y + h / 2 - 0.01 }, { trim, w: 0.09, sai: 0.05 }); return true;
  }
  // the runs of wall between two heights with no opening and no tall piece of the plan before them, the widest first (a picture is not hung behind a wardrobe)
  function vagas(S, K, y0, y1) {
    const out = []; for (const k of LADOS) if (parede(S, k)) { const F = S.lados[k], L = F.len / 2; let R = livres(S, K, k, y0, y1); for (const it of S.itens) { if ((it.y || 0) + it.h < y0 + 0.12 || /^(lampadario|braseiro)$/.test(it.kind)) continue; const x = it.x - F.o[0], z = it.z - F.o[1], de = Math.abs(Math.cos(it.ry) * F.u[0] - Math.sin(it.ry) * F.u[1]) > 0.7, w = (de ? it.w : it.d) / 2 + 0.10, d = (de ? it.d : it.w) / 2, u = x * F.u[0] + z * F.u[1]; if (x * F.n[0] + z * F.n[1] - d > 0.3) continue;
        const n = []; for (const [a, b] of R) { if (u + w <= a || u - w >= b) { n.push([a, b]); continue; } if (u - w > a + 0.05) n.push([a, u - w]); if (u + w < b - 0.05) n.push([u + w, b]); } R = n; } for (const [a, b] of R) if (a < L && b > -L) out.push({ k, a, b }); }
    return out.sort((p, q) => q.b - q.a - p.b + p.a);
  }
  // a frieze of beasts laid on the free runs of the walls: at each end of a run the painter's ground goes on to the corner or to the frame, but no bird is cut there nor stands within a hand and
  // a half of it, where there is a length of the picture that lets it. AVES: where the birds are in the two pictures one after the other, in metres of them (measured on the painter's own sheet);
  // h: the frieze's height (its own is 0.36)
  const AVES = [[0.117, 0.783], [1.083, 1.427], [1.443, 1.790], [1.883, 2.187], [2.290, 2.593], [3.173, 3.553], [3.610, 3.913], [4.067, 4.483], [4.943, 5.303], [5.370, 5.703]], VOLTA = 5.76;
  const folgaAve = x => { const q = ((x % VOLTA) + VOLTA) % VOLTA; return AVES.reduce((m, [a, b]) => Math.min(m, ...[-VOLTA, 0, VOLTA].map(t => (q > a + t && q < b + t ? -Math.min(q - a - t, b + t - q) : Math.max(a + t - q, q - b - t)))), 9); };
  function aves(S, K, y, h, cor) {
    const e = (h || 0.36) / 0.36; let n = S.id % 7; for (const k of RODA) if (parede(S, k)) for (const [a, b] of livres(S, K, k, y, y + 0.36 * e)) { const L = (b - a) / e; if (L < 0.2) continue; let m = null;
      for (let i = 0; i < 144; i++) { const g = ((i + n * 41) % 144) * VOLTA / 144, f = Math.min(folgaAve(g), folgaAve(g + L), 0.15 / e); if (!m || f > m.f + 1e-4) m = { f, g }; }
      n++; K.linha('perdizes', { y, h: 0.36 * e, lados: [k], de: a, ate: b, fase: (m.g + L / 2) / 2.88, sai: 0.03, cor, mais: ['perdizes-2'] }); }
  }
  // the strong leaf at every door that gives on the treasury, from both its sides
  const portaForte = (S, K) => { for (const k of LADOS) for (const v of K.vaos(k, 'porta')) { const d = S.p.doors.find(q => q.id === v.porta); if (d && (d.rooms || []).some(r => { const m = S.p.rooms.find(q => q.id === r); return m && m.fn === 'tesouro'; })) K.porta(v, 'folha-tesouro'); } };
  // ------------------------------ the doors ------------------------------
  // each leaf tells what is behind it: the birds of the frieze the feast, a dolphin the chamber, stars and fishes the children, the lily the family, the ships the guests, the
  // great shield the council. The griffin keeps the study's alone, where one governs (D-1095j: on every door it was a stamp). Painted boards: a picture over, the running
  // spiral under, the small waves between them, a turned knob in the middle. (faixas: rows of a band, l metres of it each, from; r: a cut of one picture, in its metres.)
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
      const y1 = topo - alto, y0 = y1 - 0.16, ym = 0.16; bl(0, 0, b, h, r, q.cor); bl(w - b, 0, w, h, r, q.cor); bl(b, 0, w - b, ym, r, q.cor); bl(b, y0, w - b, y1, r, q.cor); bl(b, topo, w - b, h, r, q.cor); faixa('degrau', 0.06, 0.8, b, y0 + 0.02, w - b, r + 0.003); fio(b, y1, w - b, topo, CREME);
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
  const guarda = K => K.guarda({ alto: 0.92, grosso: 0.09, tile: 'gesso', cor: CREME, faixa: 'espiral', y: 0.54, hFaixa: 0.30, capa: 'gesso', corCapa: VERM, hCapa: 0.07, beira: 0.02 });

  // (the wall of cups' own measures: its cornice's top; from one of its posts to the next — and from its middle to the grotto's; the pilaster of a corner; half a post; the light it is painted with)
  const TOPO = 2.92, EIXO = 0.65, CANTO = 0.18875, POSTE = 0.03875, LUZ_TACAS = [1.40, 1.35, 1.26];
  // the lamp of the feast: a dish of painted clay hung by three cords over the heads — before the grotto of the wall of cups, far enough from it to light the cups in the face and not from above;
  // over the tables in the room that has none —, lit with the nearest stand (as one lamp, K.item's outra): by the stand alone the cups were the darkest thing of the night. It hangs from the
  // beam that passes there, or from the boards between two. It throws no shade: its light burns within it, and the dish shut it off from everything under a man's reach — the cups too —, and drew
  // each cord on the wall a hand wide (L-2691n). x, z: where; g: how it is turned. → its wicks
  function candeia(S, K, x, z, g0) {
    const passo = S.fn === 'tesouro' ? 0.95 : 1.05, porX = S.W <= S.D, L = porX ? S.D : S.W, n = Math.max(2, Math.round(L / passo)), e = L / n, c = (Math.floor(((porX ? z : x) + L / 2) / e) + 0.5) * e - L / 2, viga = Math.abs((porX ? z : x) - c) < 0.62; if (viga) { if (porX) z = c; else x = c; }
    const y = 2.68, alto = y + 0.52, teto = S.H - (viga ? 0.20 : 0.02), t = (perfil, cor) => K.torno(perfil, { p: [x, y, z], tile: 'gesso', cor, n: 28, corte: 'trama', sombra: false, espelho: true }), fio = (a, b, r) => { const v = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], m = Math.max(2, Math.ceil(Math.hypot(...v) / 0.1)); K.varre([[r, 0], [0, r], [-r, 0], [0, -r], [r, 0]], Array.from({ length: m + 1 }, (_, i) => a.map((q, k) => q + v[k] * i / m)), { tile: 'gesso', cor: '#7a4a30', corte: 'trama', sombra: false }); };
    t([[0.001, -0.012], [0.055, -0.006], [0.115, 0.022]], VERM); t([[0.115, 0.022], [0.150, 0.048], [0.166, 0.070]], CREME); t([[0.166, 0.070], [0.180, 0.094], [0.176, 0.102], [0.160, 0.098]], VERM); t([[0.160, 0.098], [0.110, 0.060], [0.001, 0.046]], OCRE); const B = [], bola = (h, r, cor) => K.torno([[0.001, -r], [r * 0.85, -r * 0.55], [r, 0.0], [r * 0.85, r * 0.55], [0.001, r]], { p: [x, h, z], tile: 'gesso', cor, n: 12, corte: 'trama', sombra: false });
    for (let i = 0; i < 3; i++) { const g = i * Math.PI * 2 / 3 + 0.5; fio([x + Math.cos(g) * 0.168, y + 0.095, z + Math.sin(g) * 0.168], [x, alto, z], 0.0045); } fio([x, alto - 0.01, z], [x, teto, z], 0.007); bola(alto, 0.028, OCRE); bola(teto - 0.03, 0.036, VERM);
    for (let i = 0; i < 4; i++) { const g = i * Math.PI / 2 + g0 + Math.PI / 4; K.torno([[0.001, 0], [0.018, 0.004], [0.022, 0.018], [0.014, 0.026]], { p: [x + Math.cos(g) * 0.150, y + 0.082, z + Math.sin(g) * 0.150], tile: 'gesso', cor: CREME, n: 10, corte: 'trama', sombra: false }); B.push([x + Math.cos(g) * 0.150, y + 0.112, z + Math.sin(g) * 0.150]); } return B;
  }
  // where the lamp hangs — the feast's; the treasury's, over the middle of its floor: by the stand alone, in its corner, the half of the room was not to be read — and the stand that lights with it → { x, z, g, dono }, or null: no
  // such room, or none to light it
  function lume(S) {
    if (!/^(banquete|tesouro)$/.test(S.fn)) return null; const it = S.itens.find(i => i.kind === 'parede-tacas'), M = S.itens.filter(i => /^mesa-banquete/.test(i.kind)); let x, z, g = 0; if (it) { const c = Math.cos(it.ry), s = Math.sin(it.ry), d = it.d / 2 + 1.27; g = it.ry; x = it.x + EIXO * c + s * d; z = it.z - EIXO * s + c * d; } else if (M.length) { x = M.reduce((t, i) => t + i.x, 0) / M.length; z = M.reduce((t, i) => t + i.z, 0) / M.length; } else if (S.fn === 'tesouro') x = z = 0; else return null;
    const dono = S.itens.filter(i => i.kind === 'lampadario').sort((a, b) => Math.hypot(a.x - x, a.z - z) - Math.hypot(b.x - x, b.z - z))[0]; return dono ? { x, z, g, dono } : null;
  }
  // the plan's pieces with the group's models; what it has none for, as the halls of state draw it. Wool only where the people have it. (The griffins' chair is his who
  // governs, in the study: at the table he sits in the house's own. The guests' lampstand and the treasury's are against a wall: the bowl threw there, by its own light, a black triangle — across the bull's field, or as wide as two beds —, so these two throw none.) → the room with what is left
  const SEU = new Set(['cofre', 'estante-arquivo', 'oratorio', 'mesa-gabinete', 'mesa-mapa', 'mesa-escriba', 'mesa-casa', 'cama-casal', 'cama', 'berco', 'armario', 'arca', 'bau', 'estante-tesouro', 'parede-tacas', 'aparador-tacas', 'estrado-musico', 'mesa-banquete', 'banquinho', 'cadeira', 'banco', 'tear', 'esteira-comer', 'lampadario']);
  const LA = { 'cama-casal': ['cama-casal-roupa'], cama: ['cama-roupa', 'cama-roupa-2'], berco: ['berco-roupa'], banquinho: ['banquinho-almofada'], tear: ['tear-pano'] };
  function pecas(S, K) {
    const la = S.tem('la'), conta = {}, resto = [], alto = lume(S); let camas = 0;
    for (const it of S.itens) { const k = it.kind, nome = k === 'bau' ? 'arca' : k === 'cadeira-alta' && S.fn === 'banquete' ? 'cadeira' : k, M = G.Nobre3D.modelo(S.povo, nome);
      if (k === 'banco-cama' && G.Nobre3D.modelo(S.povo, k)) { const n = Math.max(1, Math.round(it.w / 0.70)), p = it.w / n, c = Math.cos(it.ry), s = Math.sin(it.ry); K.toma(it); for (let i = 0; i < n; i++) { const e = (i + 0.5) * p - it.w / 2, q = { p: [it.x + e * c, it.y + 0.012, it.z - e * s], ry: it.ry, k: [p / 0.70, 0.865, 1] }; /* (its mattress at 0.45 m, where the game lays them down) */ K.modelo(k, q); if (la) K.modelo('banco-cama-roupa' + (i % 2 ? '-2' : ''), q); } continue; }
      if (/^jarros/.test(k) && K.tem('modelo', 'jarro-chao')) { const n = Math.max(2, Math.round(it.w / 0.42)), p = it.w / n, h = Math.min(it.h / 1.0, it.d / 0.5, p / 0.5), c = Math.cos(it.ry), s = Math.sin(it.ry); K.toma(it); for (let i = 0; i < n; i++) { const e = (i + 0.5) * p - it.w / 2; K.modelo('jarro-chao', { p: [it.x + e * c, it.y + 0.012, it.z - e * s], ry: it.ry + i * 1.9, k: h * (i % 2 ? 0.86 : 1) }); } continue; }
      if (!SEU.has(nome) || !M || (k === 'banco' && Math.abs(it.w / 1.10 - 1) > 0.12)) { resto.push(it); continue; }
      if (k === 'mesa-casa' && it.d > 1.9) { const n = Math.round(it.d / 0.93), p = it.d / n, c = Math.cos(it.ry), s = Math.sin(it.ry); K.toma(it); for (let i = 0; i < n; i++) { const e = (i + 0.5) * p - it.d / 2; K.modelo(k, { p: [it.x + e * s, it.y + 0.012, it.z + e * c], ry: it.ry, k: [it.w / 1.25, 1, p] }); } continue; }
      if (k === 'cadeira') { const F = LADOS.map(l => S.lados[l]).find(F => parede(S, F.lado) && (it.x - F.o[0]) * F.n[0] + (it.z - F.o[1]) * F.n[1] < it.d / 2 + 0.03 && Math.sin(it.ry) * F.n[0] + Math.cos(it.ry) * F.n[1] > 0.7); if (F) { K.modelo(nome, { p: [it.x + F.n[0] * 0.022, it.y + 0.012, it.z + F.n[1] * 0.022], ry: it.ry }); K.toma(it); continue; } } // (its back leans out behind its own box: into the plaster)
      K.item(it, nome, nome === 'mesa-casa' ? { ajusta: 1 } : k === 'lampadario' ? { outra: alto && it === alto.dono ? candeia(S, K, alto.x, alto.z, alto.g) : null, sombra: !/^(hospedes|tesouro)$/.test(S.fn) } : k === 'parede-tacas' ? { cor: LUZ_TACAS } : {}); conta[k] = (conta[k] || 0) + 1; if (la && LA[k]) { const r = LA[k][k === 'cama' ? camas++ % 2 : 0]; if (K.tem('modelo', r)) K.item(it, r); } if (k === 'mesa-mapa') K.mapa(it, { y: 0.863, margem: 0.12, modelo: 'mesa-mapa' }); }
    return Object.assign({}, S, { itens: resto });
  }
  const mobilia = (S, K) => { portas(S, K); O.pecas(pecas(S, K), K); };

  // ------------------------------ the feast ------------------------------
  // the wall of a thousand cups: the plan's piece, and the wall it stands on made of the same from corner to corner (or from the corner to the frame of a door) — on either side of it as many
  // bays as there is room for, no deeper than a hand is wide, a column between two, a pilaster at the corner: whole ones, never stretched. Its cornice carries the frieze that runs round the room.
  // → the stretch it covers (S.coberto)
  function muralha(S, K, it) {
    const dist = q => { const F = S.lados[q]; return Math.abs((it.x - F.o[0]) * F.n[0] + (it.z - F.o[1]) * F.n[1]); }, k = LADOS.filter(q => parede(S, q)).sort((a, b) => dist(a) - dist(b))[0], F = S.lados[k], L = F.len / 2, u = (it.x - F.o[0]) * F.u[0] + (it.z - F.o[1]) * F.u[1], ry = giro(F), c = { k, a: u - it.w / 2, b: u + it.w / 2, y: TOPO };
    const poe = (nome, q) => K.modelo(nome, { p: em(F, q, 0.012, 0), ry, cor: LUZ_TACAS }); for (const s of [-1, 1]) { const beira = u + s * it.w / 2; let fim = s * L, quina = true; for (const v of K.vaos(k)) { const m = larg(K, k, v), q = s > 0 ? v.u0 - m : v.u1 + m; if ((v.u0 + v.u1) / 2 * s > u * s && q * s < fim * s) { fim = q; quina = false; } }
      const livre = (fim - beira) * s; if (livre < 0.02) continue; const eixo = fim - s * (quina ? CANTO : POSTE), n = Math.max(0, Math.floor(((eixo - beira) * s + POSTE + 0.005) / EIXO)), dentro = eixo - s * n * EIXO; if (!quina && !n) continue; if (quina) { if (CANTO - livre > 0.12) continue; poe('canto-tacas', fim - s * CANTO / 2); }
      for (let i = 0; i < n; i++) { poe(i % 2 ? 'asa-tacas' : 'asa-tacas-b', dentro + s * EIXO * (i + 0.5)); poe('pilar-tacas', dentro + s * EIXO * (i + 1)); } if (n && (dentro - beira) * s > -0.02) poe('pilar-tacas', dentro); if (s > 0) c.b = fim; else c.a = fim; }
    return c;
  }
  // the slabs and a line of small waves; over them, at the eyes of who sits, the partridges and the hoopoes in the myrtle, larger than life's half: the one band that speaks on these walls, and
  // over it the hills, ochre and cream; the running spiral at the height of the cornice of the cups; a plain field between two threads; the discs. The end wall is the cups', whole, and nothing
  // else is on it. In the second room, where there are none, the birds are larger still, right round the tables, and the lamp hangs over them
  function banquete(S, K) {
    const yT = cimo(S, K), tacas = S.itens.find(i => i.kind === 'parede-tacas'), h = tacas ? 0.58 : 0.72, y0 = 0.95, y1 = y0 + h; if (tacas && K.tem('modelo', 'asa-tacas')) S = Object.assign({}, S, { coberto: muralha(S, K, tacas) }); vaos(S, K); pe(S, K, 0.80, 'degrau', 0.15, null, CLARO);
    if (S.coberto) K.parede(S.coberto.k, { de: 0, ate: TOPO + 0.02, u0: S.coberto.a, u1: S.coberto.b, tile: 'gesso', cor: CREME, sai: 0.018 }); liso(S, K, y0, y1 + 0.02, CLARO); aves(S, K, y0, h, [1.14, 1.10, 1.04]); K.linha('degrau', { y: y1, h: 0.08, sai: 0.045, sem: sem(S) }); pais(S, K, 'ondas-fresco', 3.5, y1 + 0.06, TOPO + 0.03, [1.08, 1.02, 0.92], 0.02, y1 - 1.14);
    K.linha('espiral', { y: TOPO, h: 0.30, sai: 0.045 }); liso(S, K, TOPO + 0.28, yT + 0.02, [0.88, 0.80, 0.66]); /* (a tone under the cups': they are the lightest thing the door looks at) */ fio(S, K, TOPO + 0.40); fio(S, K, yT - 0.13); orla(S, K, yT, 0.06);
    forro(S, K, { tile: 'teto-espiral', tabua: [2.2, 2.0, 1.62], viga: AZUL, mangas: MANGA }); chao(S, K, { tile: 'ondas-chao', l: 0.6, m: 2.4, folga: 0.04 }); mobilia(S, K); K.fachos({ k: 0.8 });
  }
  banquete.estradoNu = true;

  // ------------------------------ the study ------------------------------
  // the meadow of the lilies all round, the reading chair with its two griffins; the land laid on its table; the strong door
  function gabinete(S, K) { jardim(pecas(S, K), K, { y: 0.8, folga: 0.5 }); portaForte(S, K); }

  // ------------------------------ the treasury ------------------------------
  // cold and dark: the mosaic of cones as high as the windows, the ceiling of a night with pale beams. Behind the chests one pale field in its frame, and on it
  // the head of the bull that keeps them; the guards' shields over the shelves. (The pale field asks that wall's openings before it takes its place: it stands on the run between two frames
  // that is nearest the chests, or — where none is wide enough — on the widest wall with nothing before it: L-2691i, in the largest palaces it crossed two windows)
  const CONES = [1.55, 1.47, 1.37];
  function tesouro(S, K) {
    const cofres = S.itens.filter(i => i.kind === 'cofre'), dist = k => { const F = S.lados[k]; return cofres.reduce((t, c) => t + Math.abs((c.x - F.o[0]) * F.n[0] + (c.z - F.o[1]) * F.n[1]), 0); }, perto = cofres.length ? LADOS.slice().sort((a, b) => dist(a) - dist(b))[0] : 'fundo', yT = cimo(S, K);
    const y1 = LADOS.reduce((y, k) => K.vaos(k, 'janela').reduce((t, v) => (v.y0 > 1.6 ? Math.min(t, v.y0 - MJ) : t), y), 2.4) - 0.17, frio = [1.02, 1.12, 1.14], pano = q => Object.assign({ tile: 'cones', de: 0.24, ate: y1 + 0.02, sai: 0.02, cor: CONES }, q); let P = null; vaos(S, K);
    if (parede(S, perto)) { const F = S.lados[perto], L = F.len / 2, us = cofres.map(c => (c.x - F.o[0]) * F.u[0] + (c.z - F.o[1]) * F.u[1]), u0 = us.length ? Math.min(...us) - 0.52 : -1, u1 = us.length ? Math.max(...us) + 0.52 : 1, m = (u0 + u1) / 2, T = livres(S, K, perto, 0.3, y1).map(([a, b]) => ({ a: a + (a < 0.01 - L ? 0.16 : 0.03), b: b - (b > L - 0.01 ? 0.16 : 0.03) })).filter(q => q.b - q.a > 1.05).sort((p, q) => Math.max(p.a - m, m - p.b, 0) - Math.max(q.a - m, m - q.b, 0))[0];
      if (T && T.a < u1 && T.b > u0) { P = { k: perto, a: Math.max(T.a, Math.min(u0, T.b - 1.05)), b: Math.min(T.b, Math.max(u1, T.a + 1.05)) }; if (P.b - P.a < 1.05) { P.a = T.a; P.b = T.b; } } }
    if (!P) { const v = vagas(S, K, 0.3, y1)[0]; if (v && v.b - v.a > 1.35) { const w = Math.min(1.8, v.b - v.a - 0.3), c = (v.a + v.b) / 2; P = { k: v.k, a: c - w / 2, b: c + w / 2 }; } }
    K.linha('rodape', { y: 0, h: 0.24, perfil: 'rodape', sai: 0.06 }); for (const k of LADOS) if (parede(S, k)) { if (!P || P.k !== k) K.parede(k, pano()); else { K.parede(k, pano({ u1: P.a, inicio: P.a })); K.parede(k, pano({ u0: P.b, inicio: P.b })); } }
    if (P) { K.parede(P.k, { tile: 'gesso', de: 0.24, ate: y1 + 0.02, u0: P.a, u1: P.b, sai: 0.018, cor: CLARO }); K.moldura(P.k, { tipo: 'janela', u0: P.a + 0.09, u1: P.b - 0.09, y0: 0.34, y1: y1 - 0.12 }, { trim: 'degrau', w: 0.09, sai: 0.045 });
      const malhado = K.tem('modelo', 'cabeca-boi-malhado'), boi = malhado ? 'cabeca-boi-malhado' : 'cabeca-boi', h = Math.min(0.75, y1 - 0.24 - 0.80), k = h / (malhado ? 0.93 : 1.365); if (k > 0.40 && K.tem('modelo', boi)) K.modelo(boi, { p: em(S.lados[P.k], (P.a + P.b) / 2, Math.max(0.82, (0.76 + y1 - 0.12 - h) / 2), 0.022), ry: giro(S.lados[P.k]), k }); }
    K.linha('espiral', { y: y1 - 0.02, h: 0.19, sai: 0.055 }); liso(S, K, y1, yT + 0.02, frio); orla(S, K, yT, 0.05); const cega = LADOS.filter(k => parede(S, k) && !K.vaos(k).some(v => v.y1 > y1)).sort((a, b) => S.lados[b].len - S.lados[a].len)[0]; if (cega) { if (S.tem('couro')) O.escudos(S, K, cega, (y1 + 0.17 + yT) / 2, 1.32); else O.paineis(S, K, y1 + 0.2, yT, 1.8, false, cega); }
    const porta = LADOS.find(k => k !== cega && parede(S, k) && K.vaos(k, 'porta').length && !K.vaos(k, 'janela').length); if (porta && S.tem('couro')) O.escudos(S, K, porta, (y1 + 0.17 + yT) / 2, 1.32); // (and on the wall one faces going out)
    forro(S, K, { tabua: [0.20, 0.33, 0.42], viga: CREME, mangas: MANGA, passo: 0.95 }); chao(S, K, { tile: 'rede', l: 0.4, m: 1.6, tom: [1.00, 1.12, 1.18], cor: [0.88, 0.96, 0.98], folga: 0.04 }); mobilia(S, K); portaForte(S, K); K.fachos({ k: 0.8 });
  }

  // ------------------------------ the chamber ------------------------------
  // the dolphins on its widest wall, over the running spiral; the sea for a floor, the woven spirals overhead. (No curtain at the bed's window: the plan's two
  // lamps burn a hand from its edges.) Its second room, where one dresses, is of the same walls, and the palm of the dates in the place of the dolphins
  // the woollen cloth of a window somebody sleeps under; no fall of it on a side where a flame stands within an arm of the jamb
  function cortinas(S, K) {
    if (!S.tem('la')) return; for (const k of LADOS) { if (!parede(S, k)) continue; const F = S.lados[k], pos = i => [(i.x - F.o[0]) * F.u[0] + (i.z - F.o[1]) * F.u[1], (i.x - F.o[0]) * F.n[0] + (i.z - F.o[1]) * F.n[1]], ha = (nome, longe, u0, u1) => S.itens.some(i => { const [u, d] = pos(i); return nome.test(i.kind) && d < longe && u > u0 && u < u1; });
      for (const v of K.vaos(k, 'janela')) if (v.y1 > 1.9 && ha(/^cama/, 1.25, v.u0 - 0.2, v.u1 + 0.2)) K.cortina(k, v, { tile: 'rede', cor: [0.44, 0.075, 0.050], laco: 'moldura', sem: [-1, 1].filter(d => { const u = d < 0 ? v.u0 : v.u1; return ha(/^lampadario/, 0.8, u - 0.42, u + 0.42); }) }); }
  }
  function aposento(S, K) {
    const cama = S.itens.some(i => /^cama/.test(i.kind)), y0 = 1.10, yT = cimo(S, K), y2 = Math.min(3.44, yT - 0.35); vaos(S, K); pe(S, K, 0.80, 'espiral', 0.30); liso(S, K, y0, y2 + 0.02, CAL); K.linha('degrau', { y: y2, h: 0.15, sai: 0.045 }); liso(S, K, y2 + 0.02, yT + 0.02, [0.62, 0.86, 0.94]); orla(S, K, yT, 0.05);
    const V = vagas(S, K, y0, y2), m = V[0], ym = (y0 + y2) / 2 + 0.02, hm = y2 - y0 - 0.24, quadro = (q, mural, w, h) => { const u = (q.a + q.b) / 2; if (!K.tem('mural', mural)) return; K.parede(q.k, { mural, u0: u - w / 2, u1: u + w / 2, de: ym - h / 2, ate: ym + h / 2, sai: 0.03 }); K.moldura(q.k, { tipo: 'janela', u0: u - w / 2 + 0.01, u1: u + w / 2 - 0.01, y0: ym - h / 2 + 0.01, y1: ym + h / 2 - 0.01 }, { trim: 'degrau', w: 0.10, sai: 0.05 }); };
    if (m) { const F = S.lados[m.k]; for (const i of S.itens) if (i.kind === 'lampadario' && (i.x - F.o[0]) * F.n[0] + (i.z - F.o[1]) * F.n[1] < 0.5) { const u = (i.x - F.o[0]) * F.u[0] + (i.z - F.o[1]) * F.u[1]; if (u < m.a + 0.8) m.a = Math.max(m.a, u + 0.30); else if (u > m.b - 0.8) m.b = Math.min(m.b, u - 0.30); } }
    if (m && cama && m.b - m.a > 2.4) { const w = Math.min(4.25, m.b - m.a - 0.5, hm * 2); quadro(m, 'golfinhos', w, w / 2); } else if (m && m.b - m.a > 1.35) quadro(m, 'palmeira', Math.min(2.08 * 0.833, m.b - m.a - 0.40), Math.min(2.08, hm));
    // (on the next run, wide enough and with nothing tall before it: one bush of lilies)
    for (const q of V.slice(1, 2)) { const w = Math.min(0.92, q.b - q.a - 0.34); if (w > 0.72) recorte(S, K, q.k, 'tile', 'jardim', [0.32, 0.12, 1.74, 2.82], (q.a + q.b) / 2, ym, w, 'degrau'); }
    forro(S, K, { tile: 'teto-espiral', tabua: [1.12, 1.04, 0.92], viga: CREME, mangas: MANGA }); chao(S, K, { tile: 'mar-chao', l: 0.4, m: 2.4, folga: 0.12 }); mobilia(S, K); cortinas(S, K); guarda(K); K.fachos({ k: 0.8 });
  }
  // ------------------------------ the family's room ------------------------------
  // a pavilion open on the garden: the blue country all round over a low foot, pale boards on red beams, the net of flowers underfoot
  function familia(S, K) {
    // (paler where the wall has the day behind it, and palest over the stairs, where no floor gives any light back)
    const P = Sa.pocos(S) || [], escada = k => { const F = S.lados[k]; return P.some(r => [[r[0], r[1]], [r[2], r[3]]].some(([x, z]) => Math.abs((x - F.o[0]) * F.n[0] + (z - F.o[1]) * F.n[1]) < 0.35)); };
    const yT = cimo(S, K); vaos(S, K); pe(S, K, 0.55, 'degrau', 0.15); pais(S, K, 'ondas-azul', 3.5, 0.68, yT - 0.28, k => (escada(k) ? [2.9, 2.72, 2.34] : [1.9, 1.8, 1.62]), 0.02, 0.43); colunata(S, K, 0.70, yT - 0.30); orla(S, K, yT, 0.05);
    forro(S, K, { tabua: [1.6, 1.48, 1.27], viga: VERM, mangas: [[0.30, AZUL, 0.014], [0.045, CREME, 0.02], [0.08, OCRE, 0.014], [0.045, CREME, 0.02]] }); chao(S, K, { tile: 'rede', l: 0.4, m: 1.6, folga: 0.12 }); mobilia(S, K); cortinas(S, K); guarda(K); K.fachos({ k: 0.8 });
  }
  // the children's: they sleep under the sea — its scales and its fishes, whole, up to a child's own height and a line of waves —, and over the waves is the air, with swallows alone in it, half as large
  // again as they are, one high and one low; at the top the red of the evening. (A swallow is the meadow's, cut out of that picture: the two are one plaster, and no edge shows)
  const ANDORINHA = [2.955, 2.665, 3.54, 3.13], CORPO = [[50, 59], [44, 60], [42, 60], [44, 59], [39, 66], [35, 70], [35, 76], [35, 82], [36, 88], [34, 94], [32, 94], [30, 58], [28, 58], [26, 59], [26, 59], [40, 49], [42, 49]]; // (its metres in the meadow's picture; and its body in them, from the tenth part of their length to the ninetieth: how low and how high it goes, in hundredths)
  // one swallow alone, its middle at (u, y), e times its size; vira: it goes to the left. The bird and a finger of plaster about it: the square it was painted in was seen over another hill
  function andorinha(S, K, k, u, y, e, vira, cor) {
    const M = G.Nobre3D.tile(S.povo, 'jardim'), F = S.lados[k], [x0, h0, x1, h1] = ANDORINHA, w = x1 - x0, h = h1 - h0; if (!M || !parede(S, k)) return; const p = (a, b) => { const i = (vira ? a : 1 - a) * 16, j = Math.max(0, Math.min(15, Math.floor(i))), c = [0, 1].map(e => CORPO[j][e] + (CORPO[j + 1][e] - CORPO[j][e]) * (i - j)); return [(2 + i) / 20, (c[0] + (c[1] - c[0]) * b) / 100]; };
    K.superficie({ tile: 'jardim', nu: 16, nv: 1, cor, f: (a, b) => { const q = p(a, b); return em(F, u + (vira ? q[0] - 0.5 : 0.5 - q[0]) * w * e, y + (q[1] - 0.5) * h * e, 0.026); }, uv: (a, b) => { const q = p(a, b); return [(x0 + q[0] * w) / M.m[0], (h0 + q[1] * h) / M.m[1]]; } });
  }
  // the bare hills under the sky, all round, from y0 to y1 — base: where the picture's own foot is —, and the swallows in them, e times their size (less where the run between two frames asks it),
  // one high and one low, one way and the other: max on a run at most
  function ceuAves(S, K, y0, y1, base, alturas, e, max, cor) {
    pais(S, K, 'ondas-fresco', 3.5, y0, y1, cor, 0.02, base); alturas = alturas.filter(h => h < y1 - 0.26); if (!K.tem('tile', 'jardim') || !alturas.length) return; const w = ANDORINHA[2] - ANDORINHA[0]; let n = S.id % 2;
    for (const k of RODA) if (parede(S, k)) for (const [a, b] of livres(S, K, k, Math.min(...alturas) - 0.3, Math.max(...alturas) + 0.3)) { const l = b - a - 0.16, q = Math.min(max, Math.max(1, Math.floor(l / (w * e + 0.35)))), g = Math.min(e, l / q / w); if (g < 1) continue; for (let j = 0; j < q; j++, n++) andorinha(S, K, k, a + (b - a) * (j + 0.5) / q, alturas[n % alturas.length], g, n % 3 === 1, cor); }
  }
  function filhos(S, K) {
    const y1 = 1.10, yT = cimo(S, K), y2 = Math.min(4.0, yT - 0.15); vaos(S, K, 'degrau', 0.22); K.linha('rodape', { y: 0, h: 0.24, perfil: 'rodape', sai: 0.06 }); pais(S, K, 'mar-chao', 2.4, 0, y1 + 0.02, CLARO, 0.032); liso(S, K, y1, y2 + 0.02, CLARO);
    ceuAves(S, K, y1, y2 + 0.02, y2 - 3.92, [2.20, 2.78], 1.5, 3, CLARO); K.linha('degrau', { y: y1, h: 0.15, sai: 0.055 }); K.linha('degrau', { y: y2, h: yT - y2 + 0.01, sai: 0.045 }); orla(S, K, yT, 0.05);
    forro(S, K, { tabua: [0.92, 1.12, 1.16], viga: OCRE, mangas: MANGA }); chao(S, K, { folga: 0.10 }); mobilia(S, K); brinquedos(S, K); guarda(K); K.fachos({ k: 0.8 });
  }
  // (what the children left when they were called, all of it on the floor, where nobody walks into it: a game half played — the draughts' two rows, the pebbles of one and the other —, and by it
  // a bird of baked clay on four wheels: D-1095i, the director's note 11. On the blanket of the middle bed the bird stood where the one who sleeps in it has his legs)
  function brinquedos(S, K) {
    const P = LADOS.flatMap(k => K.vaos(k).filter(v => v.y0 < 0.2).map(v => { const F = S.lados[k], u = (v.u0 + v.u1) / 2; return [F.o[0] + F.u[0] * u + F.n[0] * 0.5, F.o[1] + F.u[1] * u + F.n[1] * 0.5]; })), poco = Sa.pocos(S) || []; let m = null, a = null;
    // (how far a place is from the walls, the furniture, the doors and the stair's well)
    const folga = (x, z) => { let d = Math.min(S.W / 2 - Math.abs(x), S.D / 2 - Math.abs(z)); for (const i of S.itens) { const t = Math.abs(Math.sin(i.ry)) > 0.7, w = (t ? i.d : i.w) / 2, l = (t ? i.w : i.d) / 2; d = Math.min(d, Math.hypot(Math.max(0, Math.abs(x - i.x) - w), Math.max(0, Math.abs(z - i.z) - l))); } for (const q of P) d = Math.min(d, Math.hypot(x - q[0], z - q[1]) - 0.35); for (const r of poco) d = Math.min(d, Math.hypot(Math.max(r[0] - x, 0, x - r[2]), Math.max(r[1] - z, 0, z - r[3])) - 0.2); return d; };
    for (let x = -S.W / 2 + 0.45; x <= S.W / 2 - 0.45; x += 0.1) for (let z = -S.D / 2 + 0.45; z <= S.D / 2 - 0.45; z += 0.1) { const d = folga(x, z); if (!m || d > m.d + 1e-6) m = { d, x, z }; }
    if (!m || m.d < 0.3) return; const g = 0.42, co = Math.cos(g), si = Math.sin(g), em2 = (a, y, b) => [m.x + a * co + b * si, y, m.z - a * si + b * co]; K.bloco([m.x - 0.23, 0.0125, m.z - 0.15, m.x + 0.23, 0.0165, m.z + 0.15], { tile: 'gesso', cor: OCRE, ry: g, faces: 'xXzZY', corte: 'olho' });
    for (const l of [-1, 1]) K.superficie({ trim: 'moldura', nu: 1, nv: 1, f: (u, v) => em2((u - 0.5) * 0.42, 0.0172, l * 0.067 - (v - 0.5) * 0.12) });
    [[-0.15, 0.07, 0], [-0.03, 0.05, 0], [0.09, 0.075, 0], [-0.09, -0.06, 1], [0.03, -0.08, 1], [0.15, -0.055, 1], [0.29, 0.03, 0], [0.31, -0.06, 1], [-0.30, 0.05, 1]].forEach(([a, b, c]) => { const q = em2(a, Math.abs(a) > 0.23 ? 0.0122 : 0.0168, b); K.torno([[0.001, 0.0031], [0.008, 0.0028], [0.012, 0.0014], [0.012, 0]].reverse(), { p: q, tile: 'gesso', cor: c ? VERM : NEGRO, n: 10, corte: 'olho' }); });
    // (the bird: close by a bed, along its side or its foot, where a foot does not pass — a body keeps farther than that from a bed —, the nearest such place to the game)
    for (const i of S.itens) if (i.kind === 'cama') { const c = Math.cos(i.ry), s = Math.sin(i.ry), q = (u, w, g) => { const x = i.x + u * c + w * s, z = i.z - u * s + w * c, d = Math.hypot(x - m.x, z - m.z); if (d < 0.42 || Math.abs(x) > S.W / 2 - 0.2 || Math.abs(z) > S.D / 2 - 0.2 || P.some(p => Math.hypot(x - p[0], z - p[1]) < 0.6) || S.itens.some(o => { if (o === i) return false; const t = Math.abs(Math.sin(o.ry)) > 0.7; return Math.abs(x - o.x) < (t ? o.d : o.w) / 2 + 0.16 && Math.abs(z - o.z) < (t ? o.w : o.d) / 2 + 0.16; })) return; if (!a || d < a.d - 1e-6) a = { d, x, z, g }; };
      for (let e = -0.5; e <= 0.8; e += 0.1) for (const l of [-1, 1]) q(l * (i.w / 2 + 0.064), e * (i.d / 2 - 0.1), Math.atan2(-c, s)); for (let e = -0.6; e <= 0.6; e += 0.1) q(e * (i.w / 2 - 0.1), i.d / 2 + 0.064, i.ry); }
    if (a) ave(K, a.x, 0.0125, a.z, a.g, 0.85);
  }
  // the clay bird on its wheels, a hand and a half long, its foot at y, its head toward g, k times its size
  function ave(K, X, y, Z, g, k) {
    const co = Math.cos(g), si = Math.sin(g), ovo = (x, y0, z, rx, ry, rz, cor) => K.superficie({ tile: 'gesso', cor, corte: 'trama', nu: 10, nv: 6, f: (u, v) => { const a = u * Math.PI * 2, b = v * Math.PI, p = [x - rx * Math.cos(b), y0 + ry * Math.sin(b) * Math.cos(a), z + rz * Math.sin(b) * Math.sin(a)]; return [X + (p[0] * co + p[2] * si) * k, y + p[1] * k, Z + (p[2] * co - p[0] * si) * k]; }, uv: (u, v) => [u * 0.12, v * 0.08] });
    ovo(0, 0.108, 0, 0.098, 0.056, 0.052, CREME); ovo(-0.112, 0.130, 0, 0.052, 0.012, 0.032, AZUL); ovo(0.074, 0.152, 0, 0.026, 0.052, 0.024, CREME); ovo(0.088, 0.200, 0, 0.030, 0.025, 0.022, OCRE); ovo(0.124, 0.197, 0, 0.020, 0.008, 0.008, VERM); for (const l of [-1, 1]) { ovo(-0.014, 0.116, l * 0.016, 0.062, 0.036, 0.044, AZUL); for (const x of [-0.058, 0.058]) ovo(x, 0.033, l * 0.060, 0.033, 0.033, 0.011, VERM); } for (const x of [-0.058, 0.058]) ovo(x, 0.033, 0, 0.006, 0.006, 0.066, '#7a4a30');
  }
  // the guests': the harbour they came in by, half a metre of it at the eye's height; warm plaster under it, and over it the hills of the land behind and the air, with two or three swallows in it
  function hospedes(S, K) {
    const h = 0.50, y0 = 1.38, y1 = y0 + h, yT = cimo(S, K), y2 = yT - 0.15; vaos(S, K); K.linha('rodape', { y: 0, h: 0.24, perfil: 'rodape', sai: 0.06 }); liso(S, K, 0.22, y0 - 0.06, [1.24, 0.86, 0.54]); fio(S, K, 0.30); K.linha('degrau', { y: y0 - 0.08, h: 0.08, sai: 0.045 }); liso(S, K, y0 - 0.06, y1 + 0.04, CLARO); porto(S, K, y0, h); K.linha('degrau', { y: y1, h: 0.08, sai: 0.045 });
    ceuAves(S, K, y1 + 0.04, y2 + 0.02, y1 - 1.24, [2.80, 3.30], 1.35, 2, CLARO); K.linha('degrau', { y: y2, h: 0.16, sai: 0.045 }); orla(S, K, yT, 0.05); forro(S, K, { tabua: [1.6, 1.48, 1.27], viga: AZUL, mangas: MANGA }); chao(S, K, { tile: 'rede', l: 0.4, m: 1.6, folga: 0.12 }); mobilia(S, K); cortinas(S, K); guarda(K); K.fachos({ k: 0.8 });
  }
  // the harbour whole — its town, its quay and its two ships — on the widest run of wall; on every other run another of the painter's scenes, whole, never the
  // same across the room: the hill of the goats, the ship that comes in, the two ships at the oar. [picture, from, to] in metres of it
  const CENAS = [['porto-2', 1.30, 3.42], ['porto-2', 0.0, 0.84], ['porto', 1.88, 3.36], ['porto-2', 0.0, 1.28], ['porto-2', 0.72, 1.28]];
  function porto(S, K, y, h) {
    const e = h / 0.46, T = []; for (const k of RODA) if (parede(S, k)) for (const [a, b] of livres(S, K, k, y, y + h)) if (b - a > 0.1) T.push({ k, a, b, l: (b - a) / e }); const uso = new Map(); T.sort((p, q) => q.l - p.l);
    T.forEach((t, n) => { let c = ['porto', 0, 3.6]; if (n || t.l < 3) c = CENAS.slice().sort((p, q) => (uso.get(p) || 0) - (uso.get(q) || 0) || Math.abs(t.l - (p[2] - p[1])) - Math.abs(t.l - (q[2] - q[1])))[0]; uso.set(c, (uso.get(c) || 0) + 1);
      K.linha(c[0], { y, h, lados: [t.k], de: t.a, ate: t.b, sai: 0.03, fase: (c[1] + c[2]) / 7.2, mais: [c[0] === 'porto' ? 'porto-2' : 'porto'] }); });
  }
  Sa.oficina.classico.portas = portas;
  for (const f of [banquete, gabinete, tesouro, aposento, familia, filhos, hospedes]) f.grupo = 'corte';
  Sa.estilo('classico', { banquete, gabinete, tesouro, aposento, familia, filhos, hospedes, jantar: familia });
})(window.G);
