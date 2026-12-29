'use strict';
// ============================================================
//  The rooms where the first cities' ruler lives, feasts, writes and
//  sleeps (the classical people): the recipes of the lived palace, with
//  the pieces of the group «corte» of the pack (js/nobre-classico-corte.js;
//  arte/nobre/povos/classico_corte.py, _festa.py, _pinturas.py).
//  «The house by the sea». The feast: the wall of a thousand cups under
//  the hills and the partridges, on a pavement of painted squares. The
//  study: the meadow, the two griffins on the chair, the sea on the table.
//  The treasury: the mosaic of cones, and one pale wall with the golden
//  octopuses before it. The chamber: the dolphins. The family's room: a
//  pavilion open on a garden. The children sleep under the sea; the guests
//  under the harbour they came in by.
//  The halls of state are in js/sala-classico.js. The brief: planos/vitrine.md.
//  Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D, O = Sa && Sa.oficina && Sa.oficina.classico; if (!O) return;
  const { livres, em, giro, jardim } = O, LADOS = ['fundo', 'dir', 'frente', 'esq'];
  const VERM = '#c4493a', CREME = '#fff6e4', AZUL = '#5d93ad', OCRE = '#e6ab55', CHAO_COR = '#ece4d6', NEGRO = '#33302f', CAL = [1.0, 0.94, 0.84], CLARO = [1.16, 1.12, 1.04];
  const parede = (S, k) => !S.lados[k].aberto, MJ = 0.18, MP = 0.28; // (the frames of a window, of a door)
  const RODA = ['esq', 'fundo', 'dir', 'frente']; // (the sides as the eye that comes in goes round them, left to right)

  // ------------------------------ what every room of the house is made of ------------------------------
  // the frames of the openings
  const vaos = (S, K, trim, w) => { for (const k of LADOS) if (parede(S, k)) for (const v of K.vaos(k)) { const j = v.tipo === 'janela'; K.moldura(k, v, { trim: trim || 'batente', w: j ? MJ : w || MP, sai: j ? 0.06 : 0.08 }); } };
  // a painted country that runs on round the corners, the same line of hills all the way: where its picture begins on each side (l: its repeat). The one
  // corner where it does not close is the one behind whoever comes in
  const corre = (S, l) => { let s = 0; const r = {}; for (const k of RODA) { r[k] = -S.lados[k].len / 2 - (s % l); s += S.lados[k].len; } return r; };
  const pais = (S, K, tile, l, de, ate, cor, sai) => { const i = corre(S, l); for (const k of LADOS) if (parede(S, k)) K.parede(k, { tile, de, ate, sai: sai || 0.02, inicio: i[k], cor }); };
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
  // a frieze of beasts laid on the free runs of the walls so that none is cut: it begins and it ends where the painter left air between two. GAPS: those places,
  // in metres of the two pictures one after the other
  const ARES = [0, 0.84, 1.86, 2.88, 3.58, 4.02, 4.86, 5.36], VOLTA = 5.76;
  function aves(S, K, y) {
    let n = S.id % ARES.length; for (const k of RODA) if (parede(S, k)) for (const [a, b] of livres(S, K, k, y, y + 0.36)) { const L = b - a; if (L < 0.3) continue; let m = null;
      ARES.forEach((g, i) => { const f = (g + L) % VOLTA, e = ARES.concat(VOLTA).reduce((t, q) => (Math.abs(q - f) < Math.abs(t) ? q - f : t), 9), p = Math.abs(e) + 0.012 * ((i + ARES.length - n) % ARES.length); if (!m || p < m.p) m = { p, i, g: g + e / 2 }; });
      n = m.i + 3; K.linha('perdizes', { y, h: 0.36, lados: [k], de: a, ate: b, fase: (m.g + L / 2) / 2.88, sai: 0.03, mais: ['perdizes-2'] }); }
  }
  // the strong leaf at every door that gives on the treasury, from both its sides
  const portaForte = (S, K) => { for (const k of LADOS) for (const v of K.vaos(k, 'porta')) { const d = S.p.doors.find(q => q.id === v.porta); if (d && (d.rooms || []).some(r => { const m = S.p.rooms.find(q => q.id === r); return m && m.fn === 'tesouro'; })) K.porta(v, 'folha-tesouro'); } };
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
  // the plan's pieces with the group's models; what it has none for, as the halls of state draw it. Wool only where the people have it. → the room with what is left
  const SEU = new Set(['cofre', 'estante-arquivo', 'oratorio', 'mesa-gabinete', 'mesa-mapa', 'mesa-escriba', 'mesa-casa', 'cama-casal', 'cama', 'berco', 'armario', 'arca', 'bau', 'estante-tesouro', 'parede-tacas', 'aparador-tacas', 'estrado-musico', 'mesa-banquete', 'banquinho', 'cadeira', 'banco', 'tear', 'esteira-comer', 'lampadario']);
  const LA = { 'cama-casal': ['cama-casal-roupa'], cama: ['cama-roupa', 'cama-roupa-2'], berco: ['berco-roupa'], banquinho: ['banquinho-almofada'], tear: ['tear-pano'] };
  function pecas(S, K) {
    const la = S.tem('la'), conta = {}, resto = [], tacas = S.itens.find(i => i.kind === 'parede-tacas'), dono = tacas && S.itens.filter(i => i.kind === 'lampadario').sort((a, b) => Math.hypot(a.x - tacas.x, a.z - tacas.z) - Math.hypot(b.x - tacas.x, b.z - tacas.z))[0]; let camas = 0;
    for (const it of S.itens) { const k = it.kind, nome = k === 'bau' ? 'arca' : k, M = G.Nobre3D.modelo(S.povo, nome);
      if (k === 'banco-cama' && G.Nobre3D.modelo(S.povo, k)) { const n = Math.max(1, Math.round(it.w / 0.70)), p = it.w / n, c = Math.cos(it.ry), s = Math.sin(it.ry); K.toma(it); for (let i = 0; i < n; i++) { const e = (i + 0.5) * p - it.w / 2, q = { p: [it.x + e * c, it.y + 0.012, it.z - e * s], ry: it.ry, k: [p / 0.70, 1, 1] }; K.modelo(k, q); if (la) K.modelo('banco-cama-roupa' + (i % 2 ? '-2' : ''), q); } continue; }
      if (!SEU.has(k) || !M || (k === 'banco' && Math.abs(it.w / 1.10 - 1) > 0.12)) { resto.push(it); continue; }
      if (k === 'mesa-casa' && it.d > 1.9) { const n = Math.round(it.d / 0.93), p = it.d / n, c = Math.cos(it.ry), s = Math.sin(it.ry); K.toma(it); for (let i = 0; i < n; i++) { const e = (i + 0.5) * p - it.d / 2; K.modelo(k, { p: [it.x + e * s, it.y + 0.012, it.z + e * c], ry: it.ry, k: [it.w / 1.25, 1, p] }); } continue; }
      K.item(it, nome, nome === 'mesa-casa' ? { ajusta: 1 } : k === 'lampadario' && it === dono ? { outra: candeia(S, K, tacas) } : {}); conta[k] = (conta[k] || 0) + 1; if (la && LA[k]) { const r = LA[k][k === 'cama' ? camas++ % 2 : 0]; if (K.tem('modelo', r)) K.item(it, r); } if (k === 'mesa-mapa') K.mapa(it, { y: 0.863, margem: 0.12, modelo: 'mesa-mapa' }); }
    return Object.assign({}, S, { itens: resto });
  }
  const mobilia = (S, K) => O.pecas(pecas(S, K), K);

  // ------------------------------ the feast ------------------------------
  // the slabs and a line of small waves; the hills, ochre and cream, all round; the partridges under the ceiling's edge; the discs, and blue beams on them. The wall of
  // cups is the plan's: nothing on the walls speaks as loud
  function banquete(S, K) {
    const yT = S.H - 0.42, yP = 3.04; vaos(S, K); pe(S, K, 0.80, 'degrau', 0.15, null, CLARO); pais(S, K, 'ondas-fresco', 3.5, 0, yP - 0.08, CLARO);
    K.linha('moldura', { y: yP - 0.12, h: 0.12, sai: 0.05 }); aves(S, K, yP); K.linha('degrau', { y: yP + 0.36, h: 0.13, sai: 0.045 }); liso(S, K, yP + 0.47, yT - 0.26, CLARO); K.linha('viga', { y: yT - 0.28, h: 0.28, sai: 0.045 }); K.linha('discos', { y: yT, h: 0.40, sai: 0.06 });
    forro(S, K, { tabua: [1.34, 1.04, 0.62], viga: AZUL, mangas: MANGA }); chao(S, K, { tile: 'ondas-chao', l: 0.6, m: 2.4, folga: 0.04 }); mobilia(S, K); K.fachos({ k: 0.8 });
  }
  banquete.estradoNu = true;

  // ------------------------------ the study ------------------------------
  // the meadow of the lilies all round, the reading chair with its two griffins; the land laid on its table; the strong door
  function gabinete(S, K) { jardim(pecas(S, K), K, { y: 0.8, folga: 0.5 }); portaForte(S, K); }

  // ------------------------------ the treasury ------------------------------
  // cold and dark: the mosaic of cones as high as the windows, the ceiling of a night with pale beams. Behind the chests one pale field in its frame, and on it
  // the head of the bull that keeps them; the guards' shields over the shelves
  function tesouro(S, K) {
    const cofres = S.itens.filter(i => i.kind === 'cofre'), dist = k => { const F = S.lados[k]; return cofres.reduce((t, c) => t + Math.abs((c.x - F.o[0]) * F.n[0] + (c.z - F.o[1]) * F.n[1]), 0); }, claro = cofres.length ? LADOS.slice().sort((a, b) => dist(a) - dist(b))[0] : 'fundo';
    const y1 = LADOS.reduce((y, k) => K.vaos(k, 'janela').reduce((t, v) => (v.y0 > 1.6 ? Math.min(t, v.y0 - MJ) : t), y), 2.4) - 0.17, frio = [0.70, 0.80, 0.84]; vaos(S, K);
    K.linha('rodape', { y: 0, h: 0.24, perfil: 'rodape', sai: 0.06 }); for (const k of LADOS) if (parede(S, k) && k !== claro) K.parede(k, { tile: 'cones', de: 0.24, ate: y1 + 0.02, sai: 0.02 });
    if (parede(S, claro)) { const F = S.lados[claro], L = F.len / 2, us = cofres.map(c => (c.x - F.o[0]) * F.u[0] + (c.z - F.o[1]) * F.u[1]), a = Math.max(0.16 - L, us.length ? Math.min(...us) - 0.52 : -1), b = Math.min(L - 0.16, us.length ? Math.max(...us) + 0.52 : 1), q = { tile: 'cones', de: 0.24, ate: y1 + 0.02, sai: 0.02 }; K.parede(claro, Object.assign({ u1: a, inicio: a }, q)); K.parede(claro, Object.assign({ u0: b, inicio: b }, q));
      K.parede(claro, { tile: 'gesso', de: 0.24, ate: y1 + 0.02, u0: a, u1: b, sai: 0.018, cor: CLARO }); K.moldura(claro, { tipo: 'janela', u0: a + 0.11, u1: b - 0.11, y0: 0.36, y1: y1 - 0.14 }, { trim: 'moldura', w: 0.12, sai: 0.045 });
      const h = Math.min(0.99, y1 - 0.24 - 0.78), k = h / 1.365; if (k > 0.45 && K.tem('modelo', 'cabeca-boi')) K.modelo('cabeca-boi', { p: em(F, (a + b) / 2, 0.78, 0.022), ry: giro(F), k }); }
    K.linha('espiral', { y: y1 - 0.02, h: 0.19, sai: 0.055 }); const yT = S.H - 0.42; liso(S, K, y1 + 0.15, yT + 0.02, frio); K.linha('discos', { y: yT, h: 0.40, sai: 0.05 }); const cega = LADOS.filter(k => parede(S, k) && !K.vaos(k).some(v => v.y1 > y1)).sort((a, b) => S.lados[b].len - S.lados[a].len)[0]; if (cega) { if (S.tem('couro')) O.escudos(S, K, cega, (y1 + 0.17 + yT) / 2, 1.32); else O.paineis(S, K, y1 + 0.2, yT, 1.8, false, cega); }
    forro(S, K, { tabua: [0.20, 0.33, 0.42], viga: CREME, mangas: MANGA, passo: 0.95 }); chao(S, K, { cor: [0.62, 0.68, 0.70], folga: 0.12 }); mobilia(S, K); portaForte(S, K); K.fachos({ k: 0.8 });
  }

  // ------------------------------ the chamber ------------------------------
  // the dolphins on its widest wall, over the running spiral; the sea for a floor, the woven spirals overhead. (No curtain at the bed's window: the plan's two
  // lamps burn a hand from its edges.) Its second room, where one dresses: the lilies
  function aposento(S, K) {
    if (!S.itens.some(i => /^cama/.test(i.kind))) { jardim(pecas(S, K), K, { y: 0.8, folga: 0.5 }); guarda(K); return; }
    const y0 = 1.10, y2 = 3.44, yT = S.H - 0.42; vaos(S, K, 'batente'); pe(S, K, 0.80, 'espiral', 0.30); liso(S, K, y0, y2 + 0.02, CAL); K.linha('degrau', { y: y2, h: 0.15, sai: 0.045 }); liso(S, K, y2 + 0.13, yT + 0.02, [0.62, 0.86, 0.94]); K.linha('discos', { y: yT, h: 0.40, sai: 0.05 });
    let m = null; for (const k of LADOS) if (parede(S, k)) for (const [a, b] of livres(S, K, k, y0, y2)) if (!m || b - a > m.b - m.a + 0.01) m = { k, a, b };
    if (m) { const w = Math.min(4.25, m.b - m.a - 0.5), h = w / 2, u = (m.a + m.b) / 2, y = (y0 + y2) / 2 + 0.02; if (w > 1.9 && K.tem('mural', 'golfinhos')) { K.parede(m.k, { mural: 'golfinhos', u0: u - w / 2, u1: u + w / 2, de: y - h / 2, ate: y + h / 2, sai: 0.03 }); K.moldura(m.k, { tipo: 'janela', u0: u - w / 2 + 0.01, u1: u + w / 2 - 0.01, y0: y - h / 2 + 0.01, y1: y + h / 2 - 0.01 }, { trim: 'moldura', w: 0.12, sai: 0.05 }); }
      // (between two windows, over the cradle: one bush of lilies)
      for (const k of LADOS) if (parede(S, k)) for (const [a, b] of livres(S, K, k, y0, y2)) { if (k === m.k && a === m.a) continue; const l = b - a, w = Math.min(0.92, l - 0.34); if (w > 0.55) recorte(S, K, k, 'tile', 'jardim', [0.32, 0.12, 1.74, 2.82], (a + b) / 2, (y0 + y2) / 2 + 0.02, w, 'moldura'); } }
    forro(S, K, { tile: 'teto-espiral', tabua: [1.12, 1.04, 0.92], viga: CREME, mangas: MANGA }); chao(S, K, { tile: 'mar-chao', l: 0.4, m: 2.4, folga: 0.12 }); mobilia(S, K); guarda(K); K.fachos({ k: 0.8 });
  }
  // ------------------------------ the family's room ------------------------------
  // a pavilion open on the garden: the blue country all round over a low foot, pale boards on red beams, the net of flowers underfoot
  function familia(S, K) {
    const yT = S.H - 0.42; vaos(S, K, 'batente'); pe(S, K, 0.55, 'degrau', 0.15); pais(S, K, 'ondas-azul', 3.5, 0.68, yT - 0.28, [1.26, 1.24, 1.2]); colunata(S, K, 0.70, yT - 0.30); K.linha('discos', { y: yT, h: 0.40, sai: 0.05 });
    forro(S, K, { tabua: [1.3, 1.2, 1.02], viga: VERM, mangas: [[0.30, AZUL, 0.014], [0.045, CREME, 0.02], [0.08, OCRE, 0.014], [0.045, CREME, 0.02]] }); chao(S, K, { tile: 'rede', l: 0.4, m: 1.6, folga: 0.12 }); mobilia(S, K); guarda(K); K.fachos({ k: 0.8 });
  }
  // the children's: they sleep under the sea — its scales and its fishes, whole, up to a line of waves —, and over the waves is the shore: the heads of the papyrus, the
  // swallows, the red of the evening
  function filhos(S, K) {
    const y1 = 2.16, yT = S.H - 0.42, y2 = Math.min(4.0, yT - 0.15), i = corre(S, 3.5); vaos(S, K, 'degrau', 0.22); K.linha('rodape', { y: 0, h: 0.24, perfil: 'rodape', sai: 0.06 }); pais(S, K, 'mar-chao', 2.4, 0, y1 + 0.02, CLARO, 0.032);
    for (const k of LADOS) if (parede(S, k)) K.parede(k, { tile: 'jardim', de: y2 - 3.8, ate: y2 + 0.02, sai: 0.02, inicio: i[k], cor: CLARO }); K.linha('degrau', { y: y1, h: 0.15, sai: 0.055 }); K.linha('degrau', { y: y2, h: yT - y2 + 0.01, sai: 0.045 }); K.linha('discos', { y: yT, h: 0.40, sai: 0.05 });
    forro(S, K, { tabua: [0.92, 1.12, 1.16], viga: OCRE, mangas: MANGA }); chao(S, K, { folga: 0.10 }); mobilia(S, K); guarda(K); K.fachos({ k: 0.8 });
  }
  // the guests': the harbour they came in by, a small frieze at the eye's height; warm plaster under it, roses strewn over it
  function hospedes(S, K) {
    const y0 = 1.42, y1 = 1.88, yT = S.H - 0.42; vaos(S, K, 'batente'); K.linha('rodape', { y: 0, h: 0.24, perfil: 'rodape', sai: 0.06 }); liso(S, K, 0.22, y0 - 0.10, [1.24, 0.86, 0.54]); K.linha('moldura', { y: y0 - 0.12, h: 0.12, sai: 0.05 }); liso(S, K, y1, yT + 0.02, CLARO); porto(S, K, y0); K.linha('moldura', { y: y1, h: 0.12, sai: 0.05 }); K.linha('discos', { y: yT, h: 0.40, sai: 0.05 });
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
    const M = G.Nobre3D.trim(S.povo, 'batente'); if (!M) return; const r = 0.092, l = 0.70, n = Math.max(1, Math.round((y1 - y0) / 0.48)), passo = M.len / 16, vm = (M.v[0] + M.v[1]) / 2, kv = (M.v[1] - M.v[0]) / M.h, e = 0.112 / r;
    for (const k of LADOS) if (parede(S, k)) { const F = S.lados[k], L = F.len / 2; for (let j = 0; j <= n; j++) { const y = y0 + (y1 - y0) * j / n; for (const [a, b] of livres(S, K, k, y - r - 0.04, y + r + 0.04)) { const m = Math.floor((b - a - 0.3) / l + 0.5), p = (b - a) / Math.max(1, m); for (let i = 0; i < m; i++) { const u = a + p * (i + (j % 2 ? 0.75 : 0.25)); if (u - r < a + 0.03 || u + r > b - 0.03 || Math.abs(u) + r > L - 0.05) continue;
      K.superficie({ trim: 'batente', nu: 14, nv: 1, corte: 'trama', f: (s, t) => { const g = -s * Math.PI * 2; return em(F, u + Math.cos(g) * r * t, y + Math.sin(g) * r * t, 0.026); }, uv: (s, t) => { const g = -s * Math.PI * 2; return [(passo * 0.5 + Math.cos(g) * r * e * t) / M.len, vm + Math.sin(g) * r * e * t * kv]; } }); } } } }
  }

  for (const f of [banquete, gabinete, tesouro, aposento, familia, filhos, hospedes]) f.grupo = 'corte';
  Sa.estilo('classico', { banquete, gabinete, tesouro, aposento, familia, filhos, hospedes, jantar: familia });
})(window.G);
