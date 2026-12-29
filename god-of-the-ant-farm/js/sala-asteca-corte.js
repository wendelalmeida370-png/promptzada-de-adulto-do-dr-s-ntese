'use strict';
// ============================================================
//  The noble rooms, the Aztec's palace as it is lived in: the
//  feast, the study, the treasury, the ruler's chamber, the
//  family's room and the guests' — G.Sala3D (js/sala3d.js) runs
//  them, with the second group of the people's pack
//  (js/nobre-asteca-corte*.js: arte/nobre/povos/asteca_festa.py,
//  asteca_corte_plano.py, asteca_estado.py) and the bench of its
//  halls (js/sala-asteca.js). «The jaguar and the plumes» at home:
//  white lime commands still, and a garden comes indoors —
//   · the banquet: an island. The lake breaks at the foot of the
//     white walls and opens whole at the end of the room, the
//     hummingbirds drink over the heads of who eats; who gives the
//     feast sits on reeds before his golden screen, on a red wall;
//     the guests on mats all round a red floor;
//   · the study: red to the height of the table, white over it, the
//     stepped fret under the beams; the wheel of the beasts and the
//     flowers over the painted books;
//   · the treasury: a red room, rows of discs and shells round it,
//     the carved chest under the fan of plumes;
//   · the chamber: the night with its stars behind the bed, flowers
//     at its foot, mats, cedar;
//   · the family in its garden; the guest by the water.
//  The place of every piece is the plan's (S.itens). Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa || !Sa.oficina || !Sa.oficina.asteca) return;
  const { caixa } = Sa.oficina.asteca;
  const LADOS = ['fundo', 'dir', 'frente', 'esq'], PE = 0.25, MJ = 0.13, MP = 0.2, CAL = [1.2, 1.17, 1.11], CEDRO = [1.3, 1.22, 1.12], AVES = [1.2, 1.18, 1.14], DISCOS = 9, MANTAS = [[1.05, 0.66, 0.52], [0.52, 0.84, 0.86], [1.12, 0.94, 0.58]];
  const parede = (S, k) => !S.lados[k].aberto, giro = F => Math.atan2(F.n[0], F.n[1]), em = (F, u, y, d) => [F.o[0] + F.u[0] * u + F.n[0] * d, y, F.o[1] + F.u[1] * u + F.n[1] * d], uDe = (F, it) => (it.x - F.o[0]) * F.u[0] + (it.z - F.o[1]) * F.u[1], longeDe = (F, it) => (it.x - F.o[0]) * F.n[0] + (it.z - F.o[1]) * F.n[1];
  const mol = v => (v.tipo === 'janela' ? MJ : MP), meia = (F, it) => (Math.abs(Math.cos((it.ry || 0) - giro(F))) > 0.7 ? [it.w / 2, it.d / 2] : [it.d / 2, it.w / 2]); // (half of a piece along a side and across it)

  // ------------------------------ what a wall has free ------------------------------
  // (the runs of a side between two heights, the frames of its openings out, and what is told in fora [[u0, u1]])
  function livres(S, K, k, y0, y1, fora) { const L = S.lados[k].len / 2; let out = [[-L, L]]; const tira = (a, b) => { out = out.flatMap(([p, q]) => [[p, Math.min(q, a)], [Math.max(p, b), q]]).filter(q => q[1] - q[0] > 0.02); }; for (const v of K.vaos(k)) { const m = K.larguraDe(k, v, mol(v)); if (v.y1 + m < y0 || (v.y0 > 0.1 ? v.y0 - m : 0) > y1) continue; tira(v.u0 - m, v.u1 + m); } for (const q of fora || []) tira(q[0], q[1]); return out; }
  // (where a piece taller than alto stands before it)
  const tapados = (S, k, alto) => { const F = S.lados[k]; return S.itens.filter(it => it.h > (alto || 1.2) && it.w > 0.7 && longeDe(F, it) - meia(F, it)[1] < 0.3).map(it => { const u = uDe(F, it), w = meia(F, it)[0]; return [u - w, u + w]; }); };
  // (what stands tight against a wall has no strip behind it: it would come through its back — but a table is open under its top, and its wall is seen)
  const atras = S => { const o = {}; for (const k of LADOS) { const F = S.lados[k]; if (F.aberto) continue; o[k] = S.itens.filter(it => it.h > 0.6 && it.w > 0.55 && !/^cadeira|^jarros|^lampad|^biombo|^assento|^mesa/.test(it.kind)).filter(it => longeDe(F, it) - meia(F, it)[1] < 0.09).map(it => { const w = meia(F, it)[0], u = uDe(F, it); return { u0: u - w + 0.03, u1: u + w - 0.03, y0: -0.01, y1: it.h - 0.05 }; }); } return o; };

  // ------------------------------ the walls ------------------------------
  const cal = (S, K, k, y0, y1, q) => K.parede(k, Object.assign({ de: y0, ate: y1, tile: 'reboco-branco', sai: 0.012, cor: CAL }, q));
  // the foot of a wall up to yd, of the tile given: under a low window it goes on up to its frame
  function dado(S, K, k, yd, tile, cor, sem) { const q = { de: PE, tile, sai: 0.024, cor }; for (const [a, b] of livres(S, K, k, 0.3, yd, (sem[k] || []).map(q => [q.u0, q.u1]))) K.parede(k, Object.assign({ u0: a, u1: b, ate: yd }, q)); for (const v of K.vaos(k, 'janela')) { const y = v.y0 - MJ; if (y > PE + 0.12 && y <= yd) K.parede(k, Object.assign({ u0: v.u0 - MJ, u1: v.u1 + MJ, ate: y }, q)); } }
  // the painters' figures, whole: which stretch of which picture of the halls holds each (metres of it), nothing cut at its edge
  const FIG = { onca: ['mural', 'codice', 4.66, 6.98, 0.6, 3.2], mantos: ['trim', 'tributos', 1.87, 3.54, 0.1, 1.86], cestos: ['trim', 'tributos', 3.67, 5.33, 0.1, 1.86], veado: ['trim', 'jardim', 1.68, 2.52, 0.02, 1.33], garca: ['trim', 'jardim', 3.98, 4.8, 0.02, 1.33] };
  // the garden of the family, by its beds: the maguey under the tree in flower, the deer, the maize with the cacao, the cactus with the heron
  const CANTEIROS = [-0.3, 1.7, 2.46, 3.98, 5.1];
  // a stretch of a picture on the side k, its middle at (u, y), w wide, in a stepped frame. → [[u0, u1]], what it takes of the wall
  function pintura(S, K, k, f, u, y, w, trim, cor) {
    const [tipo, nome, x0, x1, y0, y1] = f, N = G.Nobre3D, M = tipo === 'mural' ? N.mural(S.povo, nome) : N.trim(S.povo, nome); if (!M) return []; const F = S.lados[k], h = w * (y1 - y0) / (x1 - x0), uv = tipo === 'mural' ? (a, b) => [M.uv[0] + (M.uv[2] - M.uv[0]) * a / M.m[0], M.uv[1] + (M.uv[3] - M.uv[1]) * b / M.m[1]] : (a, b) => [a / M.len, M.v[0] + (M.v[1] - M.v[0]) * b / M.h];
    K.superficie(Object.assign({ nu: 4, nv: 3, f: (a, b) => em(F, u + (a - 0.5) * w, y + (b - 0.5) * h, 0.034), uv: (a, b) => uv(x0 + (x1 - x0) * a, y0 + (y1 - y0) * b), cor: cor || [1.18, 1.15, 1.1] }, tipo === 'mural' ? { mural: nome } : { trim: nome })); quadro(K, k, u - w / 2, u + w / 2, y - h / 2, y + h / 2, trim || 'batente', 0.12, 0.07); return [[u - w / 2 - 0.16, u + w / 2 + 0.16]];
  }
  // a field of colour sunk in its stepped frame, as the people's own stairs of stone wear theirs
  const CORAL = [1.16, 0.62, 0.46], LAGOA = [0.42, 0.86, 0.9], MILHO = [1.38, 1.13, 0.68];
  function campo(S, K, k, u0, u1, y0, y1, cor) { if (u1 - u0 < 0.5 || y1 - y0 < 0.32) return; K.parede(k, { u0: u0 + 0.08, u1: u1 - 0.08, de: y0 + 0.08, ate: y1 - 0.08, tile: 'reboco-branco', sai: 0.02, cor }); quadro(K, k, u0 + 0.1, u1 - 0.1, y0 + 0.1, y1 - 0.1, 'degrau', 0.1, 0.055); }
  // the garland of the feast along a side, from nail to nail, a drop with its plumes at each nail: u0..u1 the run, y its nails
  function festoes(S, K, k, y, fora, sem) {
    if (!K.tem('modelo', 'festao') || !parede(S, k)) return; const F = S.lados[k], ry = giro(F);
    for (const [a, b] of livres(S, K, k, y - 0.4, y, fora)) { const L = b - a - 0.16; if (L < 0.7) continue; const n = Math.max(1, Math.round(L / 1.2)), p = L / n, e = p / 1.2;
      for (let i = 0; i < n; i++) K.modelo('festao', { p: em(F, a + 0.08 + (i + 0.5) * p, y, 0.028), ry, k: [e, Math.min(1.1, e), 1] });
      if (!sem) for (let i = 0; i <= n; i++) { const u = a + 0.08 + i * p; if (!livres(S, K, k, y - 0.85, y, fora).some(q => q[0] < u - 0.06 && q[1] > u + 0.06)) continue; K.modelo('festao-queda', { p: em(F, u, y + 0.03, 0.034), ry, k: 0.92 }); } }
  }
  // a frame round a picture, or round a field, of a side
  const quadro = (K, k, u0, u1, y0, y1, trim, w, sai) => K.moldura(k, { tipo: 'janela', u0, u1, y0, y1 }, { trim: trim || 'degrau', w: w || 0.1, sai: sai || 0.06 });
  const vaos = (S, K) => { K.pedra({ tile: 'reboco-branco', cor: CAL }); for (const k of LADOS) if (parede(S, k)) for (const v of K.vaos(k)) K.moldura(k, v, { trim: 'batente', w: mol(v), sai: v.tipo === 'janela' ? 0.06 : 0.08 }); };
  // the runs of some sides dressed between two heights: the figures told, each on the widest run it fits (one a side), and beside them and where none
  // goes fields of colour, none wider than a man's two arms. figs: [{ f, w, min, trim }]; cores: the fields' colours, by turns
  function vestidas(S, K, ks, y0, y1, fora, figs, cores) {
    const R = []; for (const k of ks) if (parede(S, k)) for (const [a, b] of livres(S, K, k, y0, y1, fora && fora[k])) R.push([k, a, b]); R.sort((p, q) => (q[2] - q[1]) - (p[2] - p[1])); const usada = {}, resta = figs.slice(), cheio = (k, a, b) => { const L = b - a; if (L < 0.62) return; const n = Math.max(1, Math.round(L / 1.7)); for (let i = 0; i < n; i++) campo(S, K, k, a + L * i / n, a + L * (i + 1) / n, y0, y1, cores[(LADOS.indexOf(k) + i) % cores.length]); };
    for (const [k, a, b] of R) { const L = b - a, i = usada[k] ? -1 : resta.findIndex(q => L >= q.min + 0.4); if (i < 0) { cheio(k, a, b); continue; } const q = resta.splice(i, 1)[0], g = (q.f[3] - q.f[2]) / (q.f[5] - q.f[4]), w = Math.min(q.w, L - 0.4, (y1 - y0 - 0.26) * g); usada[k] = 1; const nu = pintura(S, K, k, q.f, (a + b) / 2, (y0 + y1) / 2, w, q.trim); if (!nu.length) { cheio(k, a, b); continue; } cheio(k, a, nu[0][0]); cheio(k, nu[0][1], b); }
  }
  // the garden on a side: between two openings as many whole beds as the run holds, in a frame of their own (let out or drawn in by a tenth)
  function jardins(S, K, k, y, h, fora, ini) {
    const T = G.Nobre3D.trim(S.povo, 'jardim'), C = CANTEIROS, n = C.length - 1; if (!T || !parede(S, k)) return; const p = i => C[((i % n) + n) % n] + T.len * Math.floor(i / n), F = S.lados[k];
    for (const [a, b] of livres(S, K, k, y, y + h, fora)) { const L = b - a - 0.24; if (L < 0.62) continue; let m = null; for (let i = 0; i < n; i++) for (let j = 1; j <= n * 2; j++) { const w = p(i + ini + j) - p(i + ini), e = Math.abs(Math.log(L / w * h / T.h)); if (!m || e < m.e - 0.02) m = { e, x: p(i + ini), w }; } ini += 1;
      K.superficie({ trim: 'jardim', nu: Math.max(2, Math.ceil(L)), nv: 2, f: (u, v) => em(F, a + 0.12 + u * L, y + v * h, 0.03), uv: (u, v) => [(m.x + u * m.w) / T.len, T.v[0] + (T.v[1] - T.v[0]) * v], cor: [1.22, 1.19, 1.13] }); quadro(K, k, a + 0.12, b - 0.12, y, y + h, 'viga', 0.1, 0.065); }
  }

  // the hummingbirds, over the heads of the doors and the windows, so that the branch runs from corner to corner: a side takes a whole number of its
  // bends, drawn in or let out by a tenth at the most; what an opening cuts begins and ends between two birds
  let volta = 0;
  function colibris(S, K, k, y, h) {
    const T = G.Nobre3D.trim(S.povo, 'colibris'), F = S.lados[k]; if (!T || F.aberto) return; const voltas = Math.max(1, Math.round(T.len / 0.9)), p = 0.9 * h / T.h;
    for (const [a, b] of livres(S, K, k, y + 0.01, y + h - 0.01)) { const L = b - a; if (L < 0.7) { K.linha('degrau', { lados: [k], de: a, ate: b, y: y + h / 2 - 0.075, sai: 0.03 }); continue; } const n = Math.max(1, Math.round(L / p)), ini = volta; volta = (volta + n) % voltas;
      K.superficie({ trim: 'colibris', nu: Math.max(2, Math.ceil(L)), nv: 1, f: (u, v) => em(F, a + u * L, y + v * h, 0.022), uv: (u, v) => [(ini + u * n) / voltas, T.v[0] + (T.v[1] - T.v[0]) * (0.004 + 0.992 * v)], cor: AVES }); }
  }
  // the band of the discs, whole ones only
  function discos(S, K, k, a, b, y, h) { const L = b - a, T = G.Nobre3D.trim(S.povo, 'discos'), F = S.lados[k]; if (!T || L < 0.3) return; const p = T.len / DISCOS * h / T.h; let n = Math.max(1, Math.round(L / p)); if (n * p / L > 1.12 && n > 1) n -= 1; const l = Math.abs(n * p / L - 1) > 0.12 ? Math.min(L, n * p) : L, a0 = a + (L - l) / 2; // (a run that no whole number of them fills has them in its middle, never swollen)
    K.superficie({ trim: 'discos', nu: Math.max(1, Math.ceil(l / 1.5)), nv: 1, f: (u, v) => em(F, a0 + u * l, y + v * h, 0.035), uv: (u, v) => [u * n / DISCOS, T.v[0] + (T.v[1] - T.v[0]) * v] }); K.linha('degrau', { lados: [k], de: a, ate: b, y: y - 0.03, h: 0.05, sai: 0.045 }); K.linha('degrau', { lados: [k], de: a, ate: b, y: y + h - 0.02, h: 0.05, sai: 0.045 }); }
  // the board that hides where the wall meets the ceiling and lets no light through the joint
  const cimalha = (S, K) => K.linha('viga', { y: S.H - 0.05 - 0.1, h: 0.1, sai: 0.075, cor: CEDRO });

  // ------------------------------ the ceiling, the floor, the wells of the stairs ------------------------------
  // (a flight that goes up from the room leaves its ceiling by a well, one that comes into it comes through its floor: neither is painted over)
  function pocos(S, teto) { const r = S.area, cx = (r[0] + r[2]) / 2, cz = (r[1] + r[3]) / 2, ez = [Math.sin(S.yaw), Math.cos(S.yaw)], ex = [ez[1], -ez[0]], at = (x, z) => [(x - cx) * ex[0] + (z - cz) * ex[1], (x - cx) * ez[0] + (z - cz) * ez[1]], W = S.W / 2, D = S.D / 2;
    return (S.p.stairs || []).filter(s => s.hole && (teto ? s.lv0 : s.lv1) === S.lv).map(s => { const a = at(s.hole[0], s.hole[1]), b = at(s.hole[2], s.hole[3]); return [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[0], b[0]), Math.max(a[1], b[1])]; }).filter(h => h[2] > -W && h[0] < W && h[3] > -D && h[1] < D); }
  const sobra = (r, furos) => (furos.length ? Sa.fora(r, furos) : [r]).filter(q => q[2] - q[0] > 0.01 && q[3] - q[1] > 0.01), inteira = S => [-S.W / 2, -S.D / 2, S.W / 2, S.D / 2];
  // painted boards on cedar beams across the room's short way, a beam an arm's reach from the next. → the beams' foot
  function teto(S, K, cor) {
    const W = S.W / 2, D = S.D / 2, x = S.W <= S.D, L = x ? S.D : S.W, y = S.H - 0.05, sec = [0.2, 0.22], n = Math.max(2, Math.round(L / 1.2)), furos = pocos(S, true);
    for (const r of sobra(inteira(S), furos)) K.superficie({ tile: 'tabuas', nu: Math.max(2, Math.ceil((r[2] - r[0]) / 0.8)), nv: Math.max(2, Math.ceil((r[3] - r[1]) / 0.8)), f: (u, v) => [r[0] + (r[2] - r[0]) * u, y, r[1] + (r[3] - r[1]) * v], uv: (u, v) => { const a = (r[0] + W + (r[2] - r[0]) * u) / 2.4, b = (r[1] + D + (r[3] - r[1]) * v) / 2.4; return x ? [b, a] : [a, b]; }, sh: () => 0.96, cor: cor || [1.5, 1.42, 1.3] });
    for (let i = 0; i < n; i++) { const c = (i + 0.5) * L / n - L / 2; for (const r of sobra(x ? [-W, c - sec[0] / 2, W, c + sec[0] / 2] : [c - sec[0] / 2, -D, c + sec[0] / 2, D], furos)) if ((x ? r[3] - r[1] : r[2] - r[0]) > sec[0] * 0.9) K.bloco([r[0], y - sec[1], r[1], r[2], y + 0.01, r[3]], { trim: 'viga', base: { trim: 'viga' }, corte: 'olho', faces: x ? 'zZy' : 'xXy', teto: 1, cor: CEDRO }); }
    for (const h of furos) { const c = [[h[0], h[1]], [h[2], h[1]], [h[2], h[3]], [h[0], h[3]]], m = [(h[0] + h[2]) / 2, (h[1] + h[3]) / 2], lim = (v, l) => Math.max(-l, Math.min(l, v)), e = 0.04; // (the board round the well)
      for (let i = 0; i < 4; i++) { const a = c[i], b = c[(i + 1) % 4], z = Math.abs(a[0] - b[0]) < 0.01; if (z ? Math.abs(a[0]) > W - 0.05 : Math.abs(a[1]) > D - 0.05) continue; const s = z ? Math.sign(a[0] - m[0]) : Math.sign(a[1] - m[1]); K.bloco(z ? [Math.min(a[0], a[0] + s * e), y - sec[1] - 0.02, lim(Math.min(a[1], b[1]), D), Math.max(a[0], a[0] + s * e), S.H - 0.005, lim(Math.max(a[1], b[1]), D)] : [lim(Math.min(a[0], b[0]), W), y - sec[1] - 0.02, Math.min(a[1], a[1] + s * e), lim(Math.max(a[0], b[0]), W), S.H - 0.005, Math.max(a[1], a[1] + s * e)], { trim: 'viga', base: { trim: 'viga' }, corte: 'olho', faces: z ? 'xXy' : 'zZy', teto: 1, cor: CEDRO }); } }
    return y - sec[1];
  }
  function chao(S, K, q, borda) { const furos = pocos(S), W = S.W / 2 - 0.1, D = S.D / 2 - 0.1; for (const r of sobra(inteira(S), furos)) K.piso(Object.assign({ tile: 'reboco-polido', r }, q)); if (borda && !furos.length) K.cercadura(borda === true ? 'borda-piso' : borda, { r: [-W, -D, W, D], w: 0.26, y: 0.019 }); }
  // a mat of plaited reed, lower than the small ones laid on it, its hem sewn of dyed strips (cut to the room and to the wells)
  function petate(S, K, r, hem) { const W = S.W / 2 - 0.09, D = S.D / 2 - 0.09, q = [Math.max(-W, r[0]), Math.max(-D, r[1]), Math.min(W, r[2]), Math.min(D, r[3])]; if (q[2] - q[0] < 0.5 || q[3] - q[1] < 0.5 || pocos(S).some(h => h[0] < q[2] && h[2] > q[0] && h[1] < q[3] && h[3] > q[1])) return false; const t = K.tem('tile', 'petate') ? 'petate' : 'esteira';
    K.bloco([q[0], 0.008, q[1], q[2], 0.0165, q[3]], { tile: t, topo: { tile: t }, faces: 'xXzZY', cor: [1.18, 1.14, 1.08] }); K.cercadura('degrau', { r: q, w: hem || 0.09, y: 0.0185, corte: 'trama' }); return true; }

  // ------------------------------ the pieces ------------------------------
  const PECAS = { biombo: 'biombo-festa', 'assento-junco': 'assento-junco', 'mesinha-banquete': 'mesinha-banquete', 'esteira-banquete': 'esteira-banquete', 'esteira-comer': 'esteira-comer', braseirinho: 'braseirinho', 'jarros-pe': 'jarros-pe', lampadario: 'lampadario', 'braseiro-estado': 'braseiro', braseiro: 'braseiro', cofre: 'cofre', arca: 'arca', bau: 'arca', 'estante-tesouro': 'estante-tesouro', 'estante-arquivo': 'estante-arquivo', 'mesa-gabinete': 'mesa-gabinete', 'mesa-mapa': 'mesa-mapa', 'mesa-escriba': 'mesa-escriba', 'cama-casal': 'cama-casal', oratorio: 'oratorio', berco: 'berco', armario: 'armario', 'mesa-casa': 'mesa-casa', cadeira: 'cadeira', banco: 'banco', tear: 'tear', 'cadeira-alta': 'cadeira-alta', 'banco-corte': 'banco-corte' };
  function pecas(S, K, guarda) {
    let camas = 0; const T = n => K.tem('modelo', n), pano = S.tem('pano'), roupa = (it, n, q) => { if (pano && T(n)) K.item(it, n, q); }, dono = S.itens.find(q => q.kind === 'assento-junco');
    // (a screen between who gives the feast and the room is the low one: over it his face is seen)
    const naFrente = it => dono && (it.x - dono.x) * Math.sin(dono.ry) + (it.z - dono.z) * Math.cos(dono.ry) > 0.6;
    for (const it of S.itens) { let nome = PECAS[it.kind]; if (nome === 'lampadario' && !guarda && T('fogareiro')) nome = 'fogareiro'; if (nome === 'biombo-festa' && naFrente(it) && T('biombo-baixo')) nome = 'biombo-baixo';
      if (nome && T(nome)) { K.item(it, nome, it.kind === 'banco-corte' ? { ajusta: 1 } : it.kind === 'cadeira-alta' ? { k: 0.95 } : it.kind === 'arca' && it.w > 1.02 ? { ajusta: 1 } : {});
        // (the hide on the seat, the cloth on the table: only where the people has them)
        if (nome === 'assento-junco' && S.tem('couro')) K.item(it, 'assento-pele'); if (nome === 'mesinha-banquete' && pano) K.item(it, 'mesinha-toalha'); if (nome === 'cama-casal' || nome === 'berco') roupa(it, nome + '-roupa'); }
      else if (it.kind === 'cama') { K.item(it, 'cama'); roupa(it, (camas++ + (S.dado(21) < 0.5 ? 1 : 0)) % 2 ? 'cama-roupa' : 'cama-roupa-2'); }
      else if (it.kind === 'jarros') K.item(it, 'jarros-pe', { k: [it.w / 1.15, Math.min(1, it.h / 0.99), Math.min(1, it.d / 0.43)] });
      // (the stand of the cups: low tables over low tables, as the people builds)
      else if (it.kind === 'aparador-tacas' && T('mesinha-banquete')) { const n = Math.max(1, Math.round(it.w / 0.72)), p = it.w / n, c = Math.cos(it.ry), s = Math.sin(it.ry), a = it.h / 2; K.toma(it); for (let j = 0; j < 2; j++) for (let i = 0; i < n; i++) { const e = (i + 0.5) * p - it.w / 2; K.modelo('mesinha-banquete', { p: [it.x + e * c, it.y + 0.012 + j * (a - 0.006), it.z - e * s], ry: it.ry, k: [p / 0.8, a / 0.45, Math.min(1, it.d / 0.46)] }); } }
      else if (it.kind === 'mesa-banquete' || it.kind === 'mesinha') K.item(it, 'mesinha-banquete', { k: [it.w / 0.8, it.h / 0.45, Math.min(it.d / 0.45, it.w / 0.8 * 1.1)] });
      else if (it.kind === 'mesa') K.item(it, 'mesa-escriba', { ajusta: 1 });
      else if (it.kind === 'banco-cama' && T('banco-cama')) { const M = G.Nobre3D.modelo(S.povo, 'banco-cama'), l = M.box[3] - M.box[0], n = Math.max(1, Math.floor(it.w / l + 0.02)), p = it.w / n, c = Math.cos(it.ry), s = Math.sin(it.ry); K.toma(it); for (let i = 0; i < n; i++) { const e = (i + 0.5) * p - it.w / 2; const q = { p: [it.x + e * c, it.y + 0.012, it.z - e * s], ry: it.ry, k: [Math.min(1.08, p / l), 1, 1] }; K.modelo('banco-cama', q); if (pano && T('banco-cama-roupa')) K.modelo('banco-cama-roupa', Object.assign({ cor: MANTAS[i % 3] }, q)); } }
      else if (it.kind === 'estrado-musico') { K.toma(it); caixa(K, it, 0, it.h - 0.03, 0.03, { trim: 'degrau' }); caixa(K, it, it.h - 0.05, it.h, 0, { trim: 'viga', topo: { tile: 'petate' }, base: { trim: 'viga' }, faces: 'xXzZyY', cor: CEDRO }); }
    }
  }
  // (the treasury's one door is the one between it and the study: the strong leaf, asked for by both rooms that see it)
  function portaForte(S, K) { for (const k of LADOS) for (const v of K.vaos(k, 'porta')) { const d = S.p.doors.find(q => q.id === v.porta); if (d && (d.rooms || []).some(r => { const m = S.p.rooms.find(q => q.id === r); return m && m.fn === 'tesouro'; })) K.porta(v, 'folha-tesouro'); } }

  // ------------------------------ the rooms ------------------------------
  // the lake on a wall, true to its size, its foot at y: the stretch that keeps whole the boat of flowers, its two people and the heron. → [u0, u1] or null
  function lago(S, K, k, y, x0, x1, fora) {
    const M = G.Nobre3D.mural(S.povo, 'lago'); if (!M || !parede(S, k)) return null; const h = M.m[1], r = livres(S, K, k, y + 0.02, y + h - 0.02, fora).sort((a, b) => b[1] - b[0] - a[1] + a[0])[0]; if (!r) return null; const L = Math.min(r[1] - r[0], x1 - x0 + 1.02), inteiro = L > r[1] - r[0] - 0.02 ? 0 : 0.1; if (L < 3.2) return null;
    const c = (x0 + x1) / 2, a = Math.max(0, Math.min(M.m[0] - L, c - L / 2)), u = (r[0] + r[1]) / 2; K.parede(k, { u0: u - L / 2, u1: u + L / 2, de: y, ate: y + h, mural: 'lago', escala: 1, ax: M.m[0] - L > 0.001 ? a / (M.m[0] - L) : 0, ay: 0, sai: 0.03, cor: [1.14, 1.12, 1.08] }); if (inteiro) quadro(K, k, u - L / 2, u + L / 2, y, y + h, 'degrau', 0.1); return [u - L / 2 - inteiro, u + L / 2 + inteiro];
  }
  // the feast on the island
  function banquete(S, K) {
    volta = Math.floor(S.dado(12) * 6); const yV = teto(S, K), hc = 0.62, yc = yV - hc - 0.02, ha = 0.75, yl = 0.61, yr = 2.12, yf = yc - 0.13, dono = S.itens.find(q => q.kind === 'assento-junco') || S.itens.find(q => q.kind === 'biombo'); cimalha(S, K);
    // (the wall behind who gives the feast, and the one the lake has: the one he looks at, if it has the room; else the end one sees from the door)
    const kd = dono && LADOS.filter(k => parede(S, k)).sort((a, b) => longeDe(S.lados[a], dono) - longeDe(S.lados[b], dono))[0], n = dono ? [Math.sin(dono.ry), Math.cos(dono.ry)] : [0, 1]; const ordem = LADOS.filter(k => k !== kd && parede(S, k)).sort((a, b) => { const p = k => { const F = S.lados[k], r = livres(S, K, k, yl, yl + 2.6).reduce((m, q) => Math.max(m, q[1] - q[0]), 0); return r < 3.4 ? r - 10 : Math.min(r, 4.8) + (F.n[0] * n[0] + F.n[1] * n[1] < -0.9 ? 2 : 0) + (k === 'fundo' ? 1 : 0); }; return p(b) - p(a); });
    let kl = null; for (const k of ordem) if (lago(S, K, k, yl, 1.08, 5.08)) { kl = k; break; } const mar = LADOS.filter(k => k !== kl);
    K.linha('rodape', { y: 0, sai: 0.05 }); K.linha('ondas', { lados: mar, y: PE, h: ha, sai: 0.025, cor: [1.1, 1.08, 1.05] }); for (const k of mar) if (parede(S, k)) cal(S, K, k, PE + ha - 0.02, yV + 0.24); if (kl) { K.linha('batente', { lados: [kl], y: PE, h: yl - PE, sai: 0.045 }); cal(S, K, kl, yl, yV + 0.24); }
    // (red over the water to the height of a man, white over the red, and there the garlands; over them, from corner to corner, the birds)
    for (const k of mar) if (parede(S, k) && k !== kd) { K.parede(k, { de: PE + ha - 0.01, ate: yr, tile: 'reboco-polido', sai: 0.018, cor: [1.55, 1.2, 1.12] }); K.linha('degrau', { lados: [k], y: yr - 0.01, sai: 0.045 }); }
    for (const k of LADOS) if (parede(S, k)) { colibris(S, K, k, yc, hc); K.linha('viga', { lados: [k], y: yc - 0.07, h: 0.08, sai: 0.05, cor: CEDRO }); if (k !== kd) festoes(S, K, k, yf, [], k === kl); }
    // (who gives the feast: his whole wall red, and on it over his seat an arch of flowers with the sun's shield in it)
    if (kd) { const F = S.lados[kd], N = G.Nobre3D, A = N.modelo(S.povo, 'arco-flores'), D = N.modelo(S.povo, 'disco'); K.parede(kd, { de: PE + ha - 0.01, ate: yc - 0.05, tile: 'reboco-polido', sai: 0.02, cor: [1.65, 1.15, 1.08] }); let feito = false;
      if (A) for (const e of [1.12, 1, 0.86]) { const u = Math.max(-F.len / 2 + 0.86 * e, Math.min(F.len / 2 - 0.86 * e, uDe(F, dono))), y = 1.24 + 0.42 * e, y1 = y + 0.82 * e; if (feito || !livres(S, K, kd, y - 0.8 * e, y1).some(q => q[0] < u - 0.8 * e && q[1] > u + 0.8 * e)) continue; feito = true; K.modelo('arco-flores', { p: em(F, u, y, 0.024), ry: giro(F), k: [e, e, 1] }); if (D) { const g = 0.86 * e / (D.box[4] - D.box[1]); K.modelo('disco', { p: em(F, u, y + 0.03 - (D.box[4] + D.box[1]) / 2 * g, 0.026), ry: giro(F), k: [g, g, Math.min(g, 0.085 / D.box[5])] }); } }
      festoes(S, K, kd, yf, [], true); }
    vaos(S, K); chao(S, K, { cor: [1.12, 1.02, 1] });
    // (the mats the guests sit on, along the walls)
    for (const k of LADOS) { const F = S.lados[k], c = S.itens.filter(q => q.kind === 'esteira-banquete' && longeDe(F, q) < 0.75 && Math.abs(Math.cos(q.ry - giro(F))) > 0.7).map(q => uDe(F, q)).sort((a, b) => a - b); if (!c.length) continue; const g = [[c[0], c[0]]]; for (const u of c.slice(1)) if (u - g[g.length - 1][1] < 2.4) g[g.length - 1][1] = u; else g.push([u, u]);
      for (const [a, b] of g) { const p = em(F, a - 0.55, 0, 0), q = em(F, b + 0.55, 0, 1.14); petate(S, K, [Math.min(p[0], q[0]), Math.min(p[2], q[2]), Math.max(p[0], q[0]), Math.max(p[2], q[2])], 0.07); } }
    if (dono) { const c = Math.sin(dono.ry), s = Math.cos(dono.ry), m = [dono.x + c * 0.35, dono.z + s * 0.35], w = Math.abs(c) > 0.7 ? [0.85, 0.72] : [0.72, 0.85]; petate(S, K, [m[0] - w[0], m[1] - w[1], m[0] + w[0], m[1] + w[1]]); }
    pecas(S, K); K.fachos({ k: 1 });
  }
  banquete.grupo = 'corte';

  // (the rim's section, [out from the disc, off the wall]: drawn as a line — a stair of points gives the surface no direction, L-2683)
  const ARO = [[-0.004, 0.05], [0.012, 0.066], [0.04, 0.06], [0.046, 0]];
  // the wheel of the beasts and the flowers: only its disc, laid on the wall of the side k at (u, y), r its radius, in a rim of plaster
  function roda(S, K, k, u, y, r) { const F = S.lados[k], R = 0.493; K.superficie({ mural: 'roda', nu: 48, nv: 3, f: (a, b) => em(F, u - Math.cos(a * 6.28318) * r * (1 - b) * -1, y + Math.sin(a * 6.28318) * r * (1 - b), 0.05), uv: (a, b) => [0.5 + Math.cos(a * 6.28318) * R * (1 - b), 0.5 + Math.sin(a * 6.28318) * R * (1 - b)], cor: [1.15, 1.12, 1.08] });
    K.superficie({ tile: 'reboco-polido', nu: 48, nv: 3, f: (a, b) => { const i = Math.min(2, Math.floor(b * 3)), t = b * 3 - i, e = [0, 1].map(o => ARO[i][o] * (1 - t) + ARO[i + 1][o] * t); return em(F, u + Math.cos(a * 6.28318) * (r + e[0]), y + Math.sin(a * 6.28318) * (r + e[0]), e[1]); }, uv: (a, b) => [a * 2.3 + 0.1, 0.2 + b * 0.05] }); }
  function gabinete(S, K) {
    cimalha(S, K); const yV = teto(S, K), sem = atras(S), hg = 0.62, yg = yV - hg - 0.05, yd = 0.98; K.linha('rodape', { y: 0, sai: 0.05, sem }); for (const k of LADOS) if (parede(S, k)) { cal(S, K, k, 0.01, yV + 0.24); dado(S, K, k, yd, 'reboco-polido', [1.15, 1, 1], sem); } K.linha('degrau', { y: yd - 0.01, sai: 0.04, sem });
    // (the wheel over the books, if the wall has the room; else over the chair of who governs)
    const es = S.itens.filter(q => q.kind === 'estante-arquivo'), ch = S.itens.find(q => q.kind === 'cadeira-alta'); let kr = null, nr = []; const r = Math.min(0.89, (yV - 0.12 - 2.12) / 2 - 0.05), poe = (k, u, y, e) => { const F = S.lados[k]; u = Math.max(-F.len / 2 + e + 0.12, Math.min(F.len / 2 - e - 0.12, u)); if (!parede(S, k) || F.len < 2 * e + 0.3 || !livres(S, K, k, y - e, y + e).some(q => q[0] < u - e - 0.05 && q[1] > u + e + 0.05)) return false; kr = k; nr = [[u - e - 0.1, u + e + 0.1]]; roda(S, K, k, u, y, e); return true; };
    if (K.tem('mural', 'roda')) { if (es.length) { const k = LADOS.filter(k => parede(S, k)).sort((a, b) => longeDe(S.lados[a], es[0]) - longeDe(S.lados[b], es[0]))[0], F = S.lados[k], d = es.filter(q => longeDe(F, q) < 0.5); poe(k, d.reduce((a, q) => a + uDe(F, q), 0) / d.length, yV - 0.12 - r, r); } if (!kr && ch) { const k = LADOS.filter(k => parede(S, k)).sort((a, b) => longeDe(S.lados[a], ch) - longeDe(S.lados[b], ch))[0]; poe(k, uDe(S.lados[k], ch), 2.4, 0.86); } }
    for (const k of LADOS) if (parede(S, k)) { if (k === kr) { K.parede(k, { de: yd + 0.13, ate: yV + 0.24, tile: 'reboco-polido', sai: 0.024, cor: [1.35, 1.1, 1.08] }); K.linha('degrau', { lados: [k], y: yV - 0.16, sai: 0.04 }); } else { K.linha('greca', { lados: [k], y: yg, h: hg, sai: 0.03, fase: LADOS.indexOf(k) * 0.3 }); } }
    const nao = {}; for (const k of LADOS) nao[k] = tapados(S, k); vestidas(S, K, LADOS.filter(k => k !== kr), yd + 0.16, yg - 0.03, nao, [{ f: FIG.onca, w: 2.06, min: 1.8, trim: 'viga' }, { f: FIG.cestos, w: 1.45, min: 1.2 }], [LAGOA, MILHO]);
    vaos(S, K); chao(S, K, { tile: 'reboco-claro', cor: [1.12, 1.1, 1.06] });
    const mg = S.itens.find(q => q.kind === 'mesa-gabinete'); if (mg) { const L = [mg, ch].filter(Boolean).map(q => { const v = Math.abs(Math.sin(q.ry)) > 0.7; return [q.x - (v ? q.d : q.w) / 2, q.z - (v ? q.w : q.d) / 2, q.x + (v ? q.d : q.w) / 2, q.z + (v ? q.w : q.d) / 2]; }); petate(S, K, [Math.min(...L.map(q => q[0])) - 0.3, Math.min(...L.map(q => q[1])) - 0.3, Math.max(...L.map(q => q[2])) + 0.3, Math.max(...L.map(q => q[3])) + 0.35], 0.11); }
    pecas(S, K); const mp = S.itens.find(q => q.kind === 'mesa-mapa'); if (mp && K.mapa) K.mapa(mp, { y: 0.863, margem: 0.12, modelo: 'mesa-mapa' }); portaForte(S, K); K.fachos({ k: 1 });
  }
  gabinete.grupo = 'corte';

  function tesouro(S, K) {
    cimalha(S, K); const yV = teto(S, K, [1.7, 1.6, 1.45]), sem = atras(S), h = 0.4, ys = [1.02, 2.24, yV - h - 0.06]; K.linha('rodape', { y: 0, sai: 0.05, sem }); for (const k of LADOS) if (parede(S, k)) K.parede(k, { de: 0.01, ate: yV + 0.24, tile: 'reboco-polido', sai: 0.012, cor: [1.5, 1.25, 1.2] });
    // (over the chests the fan of plumes on a pale field, in a frame of shells: no deeper than a wall's relief may be)
    const c = S.itens.filter(q => /^(cofre|arca)/.test(q.kind)); let nk = null, nu = []; const M = G.Nobre3D.modelo(S.povo, 'penacho-relevo'); if (c.length && M) { const m = { x: c.reduce((a, q) => a + q.x, 0) / c.length, z: c.reduce((a, q) => a + q.z, 0) / c.length }; for (const k of LADOS.filter(k => parede(S, k)).sort((a, b) => longeDe(S.lados[a], m) - longeDe(S.lados[b], m))) { const F = S.lados[k], r = livres(S, K, k, 0.9, 3.3, tapados(S, k)).sort((a, b) => b[1] - b[0] - a[1] + a[0])[0]; if (!r || r[1] - r[0] < 1.7) continue; const w = Math.min(2.5, r[1] - r[0] - 0.3), u = Math.max(r[0] + w / 2 + 0.14, Math.min(r[1] - w / 2 - 0.14, uDe(F, m))), e = Math.min((w - 0.2) / 4.1, 0.56), y0 = 0.98, y1 = Math.min(ys[2] - 0.12, y0 + 3.12 * e + 0.42);
      nk = k; nu = [[u - w / 2 - 0.1, u + w / 2 + 0.1]]; K.parede(k, { u0: u - w / 2, u1: u + w / 2, de: y0, ate: y1, tile: 'reboco-branco', sai: 0.03, cor: [1.25, 1.2, 1.1] }); quadro(K, k, u - w / 2, u + w / 2, y0, y1, 'batente', 0.14, 0.07); K.modelo('penacho-relevo', { p: em(F, u, y0 + (y1 - y0 - 3.12 * e) / 2, 0.026), ry: giro(F), k: [e, e, Math.min(e, 0.27)] }); break; } }
    for (const k of LADOS) if (parede(S, k)) for (let i = 0; i < 3; i++) for (const [a, b] of livres(S, K, k, ys[i], ys[i] + h, [...(k === nk && i < 2 ? nu : []), ...(i < 2 ? tapados(S, k).filter(() => ys[i] < 1.8) : [])])) discos(S, K, k, a, b, ys[i], h);
    vaos(S, K); chao(S, K, { tile: 'reboco-claro', cor: [1.15, 1.12, 1.06] }, true); pecas(S, K, true); portaForte(S, K); K.fachos({ k: 1 });
  }
  tesouro.grupo = 'corte';

  // the white room over a dado of mats that the others are: → { yV, yd, sem }
  function clara(S, K, q) { cimalha(S, K); const yV = teto(S, K, q && q.ceu), sem = atras(S), yd = 0.92; K.linha('rodape', { y: 0, sai: 0.045, sem }); for (const k of LADOS) if (parede(S, k)) { cal(S, K, k, 0.01, yV + 0.24); dado(S, K, k, yd, 'esteira', [1.3, 1.26, 1.16], sem); } return { yV, yd, sem }; }

  // the chamber of who governs
  function aposento(S, K) {
    const { yV, yd, sem } = clara(S, K), cama = S.itens.find(q => q.kind === 'cama-casal'), hf = 0.34, yf = yV - 0.8; let kn = null; if (cama) { const n = [Math.sin(cama.ry), Math.cos(cama.ry)]; kn = LADOS.filter(k => parede(S, k)).sort((a, b) => { const p = k => { const F = S.lados[k]; return F.n[0] * n[0] + F.n[1] * n[1]; }; return p(b) - p(a); })[0]; }
    const L = LADOS.filter(k => k !== kn); K.linha('degrau', { y: yd - 0.01, sai: 0.04, sem }); for (const k of L) if (parede(S, k)) K.parede(k, { de: yf + hf - 0.02, ate: yV + 0.24, tile: 'estrelas', sai: 0.026, cor: [1.5, 1.5, 1.45] }); K.linha('borda-piso', { lados: L, y: yf, h: hf, sai: 0.036 });
    // (the night behind the bed: flowers at its foot, the stars to the beams, and the moon with her rabbit where no window is in her place)
    let nl = null, ul = null; const M = G.Nobre3D.mural(S.povo, 'noite'), lua = (k, uc, y0, max, cor) => { const F = S.lados[k]; for (const [a, b] of livres(S, K, k, y0 + 0.05, y0 + 1.6, tapados(S, k)).sort((p, q) => q[1] - q[0] - p[1] + p[0])) { const w = Math.min(M.m[0], b - a - 0.36, (max - y0 - 0.14) * M.m[0] / M.m[1]), h = w * M.m[1] / M.m[0]; if (w < 1.9 || !livres(S, K, k, y0 - 0.1, y0 + h + 0.1, tapados(S, k)).some(q => q[0] <= a + 0.01 && q[1] >= b - 0.01)) continue; const u = Math.max(a + w / 2 + 0.16, Math.min(b - w / 2 - 0.16, uc === null ? (a + b) / 2 : uc)); K.parede(k, { u0: u - w / 2, u1: u + w / 2, de: y0, ate: y0 + h, mural: 'noite', sai: 0.036, cor: [1.35, 1.32, 1.28] }); quadro(K, k, u - w / 2, u + w / 2, y0, y0 + h, 'viga', 0.1, 0.07); nl = k; ul = [[u - w / 2 - 0.16, u + w / 2 + 0.16]]; return true; } return false; };
    if (kn) { K.parede(kn, { de: yd + 0.13, ate: yV + 0.24, tile: 'estrelas', sai: 0.026, cor: [1.5, 1.5, 1.45] }); K.linha('borda-piso', { lados: [kn], y: yd + 0.13, h: 0.36, sai: 0.04 }); if (M) lua(kn, uDe(S.lados[kn], cama), 1.62, yV - 0.05); }
    if (M && !nl && cama) for (const k of LADOS.filter(k => k !== kn && parede(S, k)).sort((a, b) => S.lados[b].len - S.lados[a].len)) if (lua(k, null, 1.36, yf - 0.12)) break;
    const nao = {}; for (const k of L) nao[k] = [...tapados(S, k), ...(k === nl ? ul : [])]; vestidas(S, K, L, yd + 0.16, yf - 0.02, nao, cama ? [{ f: FIG.veado, w: 1.1, min: 0.95 }, { f: FIG.garca, w: 1.1, min: 0.95 }] : [{ f: FIG.mantos, w: 1.62, min: 1.4, trim: 'viga' }, { f: FIG.cestos, w: 1.45, min: 1.2 }], cama ? [LAGOA, CORAL] : [CORAL, MILHO]);
    vaos(S, K); chao(S, K, { tile: 'reboco-claro', cor: [1.15, 1.12, 1.06] });
    if (cama) { const v = Math.abs(Math.sin(cama.ry)) > 0.7, w = (v ? cama.d : cama.w) / 2 + 0.45, d = (v ? cama.w : cama.d) / 2 + 0.45, n = [Math.sin(cama.ry), Math.cos(cama.ry)]; petate(S, K, [cama.x - w + n[0] * 0.3, cama.z - d + n[1] * 0.3, cama.x + w + n[0] * 0.3, cama.z + d + n[1] * 0.3], 0.12); const m = S.itens.find(q => q.kind === 'mesa-banquete'); if (m) petate(S, K, [m.x - 0.75, m.z - 1.2, m.x + 0.75, m.z + 1.2], 0.1); }
    pecas(S, K); K.fachos({ k: 1 });
  }
  aposento.grupo = 'corte';

  // the family: the garden all round, at the height of who sits and of who plays
  function familia(S, K) {
    const { yV, yd, sem } = clara(S, K), yj = yd + 0.21, hj = 1.35, hf = 0.3, ya = yj + hj + 0.16, yb = yV - hf - 0.05; K.linha('degrau', { y: yd - 0.01, sai: 0.04, sem }); let ini = Math.floor(S.dado(14) * 4);
    // (between the openings the garden, by whole beds; under a sill the water of its ditch; over all of it a wall of ripe maize with the garlands of the house)
    for (const k of LADOS) if (parede(S, k)) { jardins(S, K, k, yj, hj, tapados(S, k), ini); ini += 2; for (const v of K.vaos(k, 'janela')) campo(S, K, k, v.u0 - 0.06, v.u1 + 0.06, yd + 0.14, v.y0 - MJ - 0.02, LAGOA); K.parede(k, { de: ya, ate: yb + 0.02, tile: 'reboco-branco', sai: 0.02, cor: MILHO }); K.linha('viga', { lados: [k], y: ya - 0.05, h: 0.1, sai: 0.055 }); for (const [a, b] of livres(S, K, k, yb + 0.01, yb + hf)) discos(S, K, k, a, b, yb, hf); festoes(S, K, k, yb - 0.1); }
    vaos(S, K); chao(S, K, { cor: [1.2, 1.08, 1.05] }); const e = S.itens.find(q => q.kind === 'esteira-comer' || q.kind === 'mesa-casa'); if (e) petate(S, K, [e.x - 1.15, e.z - 1.15, e.x + 1.15, e.z + 1.15], 0.12); pecas(S, K); K.fachos({ k: 1 });
  }
  familia.grupo = 'corte';

  // the guest: the far shore of the lake at the head of the bed, a mat, a white wall
  function hospedes(S, K) {
    volta = Math.floor(S.dado(13) * 6); const { yV, yd, sem } = clara(S, K), yc = yV - 0.66; K.linha('degrau', { y: yd - 0.01, sai: 0.04, sem }); let kl = null, nl = null; for (const k of LADOS.filter(k => parede(S, k)).sort((a, b) => S.lados[b].len - S.lados[a].len)) { nl = margem(S, K, k, yd + 0.24, yc - 0.1); if (nl) { kl = k; break; } }
    for (const k of LADOS) { if (!parede(S, k)) continue; colibris(S, K, k, yc, 0.62); K.linha('viga', { lados: [k], y: yc - 0.08, h: 0.09, sai: 0.05, cor: CEDRO }); }
    const nao = {}; for (const k of LADOS) nao[k] = [...tapados(S, k), ...(k === kl ? [nl] : [])]; vestidas(S, K, LADOS, yd + 0.16, yc - 0.1, nao, [{ f: FIG.veado, w: 1.1, min: 0.95 }], [LAGOA, CORAL]);
    vaos(S, K); chao(S, K, { tile: 'reboco-claro', cor: [1.15, 1.12, 1.06] }); for (const c of S.itens.filter(q => /^cama/.test(q.kind))) { const n = [Math.sin(c.ry), Math.cos(c.ry)], v = Math.abs(n[0]) > 0.7, w = (v ? c.d : c.w) / 2 + 0.2, d = (v ? c.w : c.d) / 2 + 0.2; petate(S, K, [c.x - w + n[0] * 0.2, c.z - d + n[1] * 0.2, c.x + w + n[0] * 0.2, c.z + d + n[1] * 0.2], 0.09); } pecas(S, K); K.fachos({ k: 1 });
  }
  hospedes.grupo = 'corte';
  // (the shore with the heron, the cactus on its rocks and the garden's lady: from the bow of the boat on, round the picture's own seam)
  function margem(S, K, k, y0, y1) { const F = S.lados[k], M = G.Nobre3D.mural(S.povo, 'lago'); if (!M) return null; const h = Math.min(M.m[1] - 0.1, y1 - y0); let r = livres(S, K, k, y0, y0 + h, tapados(S, k)).sort((a, b) => b[1] - b[0] - a[1] + a[0])[0]; if (!r || r[1] - r[0] < 2.2) return null; const w = Math.min(2.62, r[1] - r[0] - 0.3), u = (r[0] + r[1]) / 2, x0 = 3.88, v0 = 0.03, m = M.uv; K.superficie({ mural: 'lago', nu: 4, nv: 3, f: (a, b) => em(F, u + (a - 0.5) * w, y0 + b * h, 0.032), uv: (a, b) => [m[0] + (m[2] - m[0]) * (x0 + a * w) / M.m[0], m[1] + (m[3] - m[1]) * (v0 + b * h / M.m[1])], cor: [1.16, 1.13, 1.08] }); quadro(K, k, u - w / 2, u + w / 2, y0, y0 + h, 'viga', 0.1, 0.075); return [u - w / 2 - 0.15, u + w / 2 + 0.15]; }

  // the children's room, and where the family eats when it eats apart: the same garden
  Sa.estilo('asteca', { banquete, gabinete, tesouro, aposento, familia, hospedes, filhos: familia, jantar: familia });
})(window.G);
