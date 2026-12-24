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
  const { emPe, caixa } = Sa.oficina.asteca;
  const LADOS = ['fundo', 'dir', 'frente', 'esq'], PE = 0.25, MJ = 0.13, MP = 0.2, CAL = [1.2, 1.17, 1.11], CEDRO = [1.3, 1.22, 1.12];
  const parede = (S, k) => !S.lados[k].aberto, giro = F => Math.atan2(F.n[0], F.n[1]), em = (F, u, y, d) => [F.o[0] + F.u[0] * u + F.n[0] * d, y, F.o[1] + F.u[1] * u + F.n[1] * d], uDe = (F, it) => (it.x - F.o[0]) * F.u[0] + (it.z - F.o[1]) * F.u[1], longeDe = (F, it) => (it.x - F.o[0]) * F.n[0] + (it.z - F.o[1]) * F.n[1];
  const mol = v => (v.tipo === 'janela' ? MJ : MP), meia = (F, it) => (Math.abs(Math.cos((it.ry || 0) - giro(F))) > 0.7 ? [it.w / 2, it.d / 2] : [it.d / 2, it.w / 2]); // (half of a piece along a side and across it)

  // ------------------------------ what a wall has free ------------------------------
  // (the runs of a side between two heights, the frames of its openings out, and what is told in fora [[u0, u1]])
  function livres(S, K, k, y0, y1, fora) { const L = S.lados[k].len / 2; let out = [[-L, L]]; const tira = (a, b) => { out = out.flatMap(([p, q]) => [[p, Math.min(q, a)], [Math.max(p, b), q]]).filter(q => q[1] - q[0] > 0.02); }; for (const v of K.vaos(k)) { const m = mol(v); if (v.y1 + m < y0 || (v.y0 > 0.1 ? v.y0 - m : 0) > y1) continue; tira(v.u0 - m, v.u1 + m); } for (const q of fora || []) tira(q[0], q[1]); return out; }
  // (where a piece taller than alto stands before it)
  const tapados = (S, k, alto) => { const F = S.lados[k]; return S.itens.filter(it => it.h > (alto || 1.2) && it.w > 0.7 && longeDe(F, it) - meia(F, it)[1] < 0.3).map(it => { const u = uDe(F, it), w = meia(F, it)[0]; return [u - w, u + w]; }); };
  // (what stands tight against a wall has no strip behind it: it would come through its back)
  const atras = S => { const o = {}; for (const k of LADOS) { const F = S.lados[k]; if (F.aberto) continue; o[k] = S.itens.filter(it => it.h > 0.6 && it.w > 0.55 && !/^cadeira|^jarros|^lampad|^biombo|^assento/.test(it.kind)).filter(it => longeDe(F, it) - meia(F, it)[1] < 0.09).map(it => { const w = meia(F, it)[0], u = uDe(F, it); return { u0: u - w + 0.03, u1: u + w - 0.03, y0: -0.01, y1: it.h - 0.05 }; }); } return o; };

  // ------------------------------ the walls ------------------------------
  const cal = (S, K, k, y0, y1, q) => K.parede(k, Object.assign({ de: y0, ate: y1, tile: 'reboco-branco', sai: 0.012, cor: CAL }, q));
  // the foot of a wall up to yd, of the tile given: under a low window it goes on up to its frame
  function dado(S, K, k, yd, tile, cor, sem) { const q = { de: PE, tile, sai: 0.024, cor }; for (const [a, b] of livres(S, K, k, 0.3, yd, (sem[k] || []).map(q => [q.u0, q.u1]))) K.parede(k, Object.assign({ u0: a, u1: b, ate: yd }, q)); for (const v of K.vaos(k, 'janela')) { const y = v.y0 - MJ; if (y > PE + 0.12 && y <= yd) K.parede(k, Object.assign({ u0: v.u0 - MJ, u1: v.u1 + MJ, ate: y }, q)); } }
  // a stroke of red (of the red plaster between its lines: a long one goes to and fro in one of its squares)
  function risco(S, K, k, a, b, c, d) { const F = S.lados[k], w = 0.022, x = b - a > d - c, L = x ? b - a : d - c; if (L < 0.005) return; const n = Math.max(1, Math.ceil(L / 0.9)), g = L / n / 2.4, z = q => 0.05 + (Math.round(q * n) % 2 ? g : 0); K.superficie({ tile: 'reboco-polido', nu: x ? n : 1, nv: x ? 1 : n, f: (p, q) => em(F, a + (b - a) * p, c + (d - c) * q, 0.018), uv: (p, q) => (x ? [z(p), 0.12 + q * w / 2.4] : [0.12 + p * w / 2.4, z(q)]), cor: [1.5, 1.1, 1.05] }); }
  // a line of red drawn round a field of the white, its corners stepped as the people steps everything
  function filete(S, K, k, u0, u1, y0, y1) {
    const w = 0.022, s = 0.075, P = (a, b, c, d) => risco(S, K, k, a, b, c, d); if (u1 - u0 < 0.35 || y1 - y0 < 0.35) return;
    for (const [y, e] of [[y0, 1], [y1, -1]]) { const a = Math.min(y, y + e * w), b = Math.max(y, y + e * w); P(u0 + s, u1 - s, a, b); for (const [u, d] of [[u0, 1], [u1, -1]]) { P(Math.min(u, u + d * (s + w)), Math.max(u, u + d * (s + w)), a + e * s, b + e * s); P(Math.min(u + d * s, u + d * (s + w)), Math.max(u + d * s, u + d * (s + w)), Math.min(y, y + e * s), Math.max(y, y + e * s)); } }
    for (const [u, d] of [[u0, 1], [u1, -1]]) P(Math.min(u, u + d * w), Math.max(u, u + d * w), y0 + s + w, y1 - s - w);
  }
  // the white between two heights in such fields, none much wider than who stands before it
  function campos(S, K, k, y0, y1, fora, larg, cheio) { if (!parede(S, k)) return; for (const [a, b] of livres(S, K, k, y0, y1, fora)) { const L = b - a; if (L < 0.62) continue; const n = Math.max(1, Math.round(L / (larg || 1.25))), p = L / n; for (let i = 0; i < n; i++) { filete(S, K, k, a + p * i + 0.1, a + p * (i + 1) - 0.1, y0 + 0.1, y1 - 0.1); if (cheio) cheio(S.lados[k], a + p * (i + 0.5), (y0 + y1) / 2, p); } } }
  // the posts of the arbour: flowers from the frieze to the foot of every other beam, on the two walls the beams rest on. → { side: [[u0, u1]] }
  function postes(S, K, trim, w, y0, yV, lados, fora) {
    const o = {}, x = S.W <= S.D, L = x ? S.D : S.W, n = Math.max(2, Math.round(L / 1.2)); for (const k of LADOS) o[k] = []; if (!K.tem('trim', trim)) return o;
    for (const k of lados) { const F = S.lados[k]; if (F.aberto || (Math.abs(F.n[x ? 0 : 1]) < 0.7)) continue; const r = livres(S, K, k, y0 + 0.02, yV - 0.02, fora && fora[k]); for (let i = 0; i < n; i += 2) { const c = (i + 0.5) * L / n - L / 2, u = c * F.u[x ? 1 : 0]; if (!r.some(q => q[0] < u - w / 2 - 0.02 && q[1] > u + w / 2 + 0.02)) continue; emPe(S, K, k, trim, u, w, y0, yV + 0.01, 0.028); o[k].push([u - w / 2, u + w / 2]); } }
    return o;
  }
  // a frame round a picture, or round a field, of a side
  const quadro = (K, k, u0, u1, y0, y1, trim, w, sai) => K.moldura(k, { tipo: 'janela', u0, u1, y0, y1 }, { trim: trim || 'degrau', w: w || 0.1, sai: sai || 0.06 });
  const vaos = (S, K) => { K.pedra({ tile: 'reboco-branco', cor: CAL }); for (const k of LADOS) if (parede(S, k)) for (const v of K.vaos(k)) K.moldura(k, v, { trim: 'batente', w: mol(v), sai: v.tipo === 'janela' ? 0.06 : 0.08 }); };
  // the hummingbirds: the branch goes round once every 0.9 m, and each run of a wall takes a whole number of its turns, from ring to ring
  let volta = 0;
  function colibris(S, K, k, y, h, fora) {
    const T = G.Nobre3D.trim(S.povo, 'colibris'), F = S.lados[k]; if (!T || F.aberto) return; const e = h / T.h, m = T.len * e, p = m / 6;
    for (const [a, b] of livres(S, K, k, y + 0.01, y + h - 0.01, fora)) { const L = b - a, n = Math.floor(L / p + 0.07); if (n < 1) continue; const q = Math.min(p, L / n), g = (L - q * n) / 2, u0 = a + g, l = q * n, ini = volta; volta = (volta + n) % 6;
      K.superficie({ trim: 'colibris', nu: Math.max(2, Math.ceil(l)), nv: 1, f: (u, v) => em(F, u0 + u * l, y + v * h, 0.022), uv: (u, v) => [(ini + u * n) / 6, T.v[0] + (T.v[1] - T.v[0]) * (0.004 + 0.992 * v)], sh: (u, v) => 1 - 0.3 * Math.exp(-(F.len / 2 - Math.abs(u0 + u * l)) / 0.25), cor: [1.12, 1.1, 1.06] });
      if (g > 0.04) for (const [c, d] of [[a, u0], [b - g, b]]) { risco(S, K, k, c, d, y + 0.004, y + 0.026); risco(S, K, k, c, d, y + h - 0.026, y + h - 0.004); } }
  }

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
  // a mat of plaited reed, a finger thick, its hem sewn of dyed strips (cut to the room and to the wells)
  function petate(S, K, r, hem) { const W = S.W / 2 - 0.09, D = S.D / 2 - 0.09, q = [Math.max(-W, r[0]), Math.max(-D, r[1]), Math.min(W, r[2]), Math.min(D, r[3])]; if (q[2] - q[0] < 0.5 || q[3] - q[1] < 0.5 || pocos(S).some(h => h[0] < q[2] && h[2] > q[0] && h[1] < q[3] && h[3] > q[1])) return false; const t = K.tem('tile', 'petate') ? 'petate' : 'esteira';
    K.bloco([q[0], 0.013, q[1], q[2], 0.024, q[3]], { tile: t, topo: { tile: t }, faces: 'xXzZY', cor: [1.18, 1.14, 1.08] }); K.cercadura('degrau', { r: q, w: hem || 0.09, y: 0.0265, corte: 'trama' }); return true; }

  // ------------------------------ the pieces ------------------------------
  const PECAS = { biombo: 'biombo-festa', 'assento-junco': 'assento-junco', 'mesinha-banquete': 'mesinha-banquete', 'esteira-banquete': 'esteira-banquete', 'esteira-comer': 'esteira-comer', braseirinho: 'braseirinho', 'jarros-pe': 'jarros-pe', lampadario: 'lampadario', 'braseiro-estado': 'braseiro', braseiro: 'braseiro', cofre: 'cofre', arca: 'arca', bau: 'arca', 'estante-tesouro': 'estante-tesouro', 'estante-arquivo': 'estante-arquivo', 'mesa-gabinete': 'mesa-gabinete', 'mesa-mapa': 'mesa-mapa', 'mesa-escriba': 'mesa-escriba', 'cama-casal': 'cama-casal', oratorio: 'oratorio', berco: 'berco', armario: 'armario', 'mesa-casa': 'mesa-casa', cadeira: 'cadeira', banco: 'banco', tear: 'tear', 'cadeira-alta': 'cadeira-alta', 'banco-corte': 'banco-corte' };
  function pecas(S, K) {
    let camas = 0; const T = n => K.tem('modelo', n);
    for (const it of S.itens) { const nome = PECAS[it.kind];
      if (nome && T(nome)) { K.item(it, nome, it.kind === 'banco-corte' ? { ajusta: 1 } : it.kind === 'cadeira-alta' ? { k: 0.95 } : it.kind === 'arca' && it.w > 1.02 ? { ajusta: 1 } : {});
        // (the hide on the seat, the cloth on the table: only where the people has them)
        if (nome === 'assento-junco' && S.tem('couro')) K.item(it, 'assento-pele'); if (nome === 'mesinha-banquete' && S.tem('pano')) K.item(it, 'mesinha-toalha'); }
      else if (it.kind === 'cama') K.item(it, (camas++ + (S.dado(21) < 0.5 ? 1 : 0)) % 2 ? 'cama' : 'cama-2');
      else if (it.kind === 'mesa-banquete' || it.kind === 'mesinha') K.item(it, 'mesinha-banquete', { k: [it.w / 0.8, it.h / 0.45, Math.min(it.d / 0.45, it.w / 0.8 * 1.1)] });
      else if (it.kind === 'mesa') K.item(it, 'mesa-escriba', { ajusta: 1 });
      else if (it.kind === 'banco-cama' && T('banco-cama')) { const M = G.Nobre3D.modelo(S.povo, 'banco-cama'), l = M.box[3] - M.box[0], n = Math.max(1, Math.floor(it.w / l + 0.02)), p = it.w / n, c = Math.cos(it.ry), s = Math.sin(it.ry); K.toma(it); for (let i = 0; i < n; i++) { const e = (i + 0.5) * p - it.w / 2; K.modelo('banco-cama', { p: [it.x + e * c, it.y + 0.012, it.z - e * s], ry: it.ry, k: [Math.min(1.08, p / l), 1, 1] }); } }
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
    volta = Math.floor(S.dado(12) * 6); const yV = teto(S, K), yc = 2.05, hc = 0.62, ha = 0.75, yl = 0.61, dono = S.itens.find(q => q.kind === 'assento-junco') || S.itens.find(q => q.kind === 'biombo');
    // (the wall behind who gives the feast, and the one the lake has: the one he looks at, if it has the room; else the end one sees from the door)
    const kd = dono && LADOS.filter(k => parede(S, k)).sort((a, b) => longeDe(S.lados[a], dono) - longeDe(S.lados[b], dono))[0], n = dono ? [Math.sin(dono.ry), Math.cos(dono.ry)] : [0, 1]; const ordem = LADOS.filter(k => k !== kd && parede(S, k)).sort((a, b) => { const p = k => { const F = S.lados[k], r = livres(S, K, k, yl, yl + 2.6).reduce((m, q) => Math.max(m, q[1] - q[0]), 0); return r < 3.4 ? r - 10 : Math.min(r, 4.8) + (F.n[0] * n[0] + F.n[1] * n[1] < -0.9 ? 2 : 0) + (k === 'fundo' ? 1 : 0); }; return p(b) - p(a); });
    const M = G.Nobre3D.modelo(S.povo, 'disco'), escudo = M && ((F, u, y, p) => { const e = Math.min(1.35, 0.92 / (M.box[4] - M.box[1])); if (p > 1.4) K.modelo('disco', { p: em(F, u, y - (M.box[4] + M.box[1]) / 2 * e, 0.02 - M.box[2] * e), ry: giro(F), k: e }); }); // (between the posts, shields of the people's own feast)
    let kl = null, nl = null; for (const k of ordem) { nl = lago(S, K, k, yl, 1.08, 5.08); if (nl) { kl = k; break; } } const mar = LADOS.filter(k => k !== kl);
    K.linha('rodape', { y: 0, sai: 0.05 }); K.linha('ondas', { lados: mar, y: PE, h: ha, sai: 0.025, cor: [1.1, 1.08, 1.05] }); for (const k of mar) if (parede(S, k)) cal(S, K, k, PE + ha - 0.02, yV + 0.24); if (kl) { K.linha('batente', { lados: [kl], y: PE, h: yl - PE, sai: 0.045 }); cal(S, K, kl, yl, yV + 0.24); campos(S, K, kl, yl + 2.62, yV - 0.02, [], 2.2, escudo); }
    // (who gives the feast: a red wall behind the gold of the screen, up to the birds)
    let nd = []; if (kd) { const F = S.lados[kd], u = Math.max(-F.len / 2 + 1.12, Math.min(F.len / 2 - 1.12, uDe(F, dono))); if (longeDe(F, dono) < 1 && !K.vaos(kd).some(v => v.u1 + mol(v) > u - 1.1 && v.u0 - mol(v) < u + 1.1 && v.y0 < yc)) { K.parede(kd, { u0: u - 1.0, u1: u + 1.0, de: PE, ate: yc - 0.1, tile: 'reboco-polido', sai: 0.034, cor: [1.15, 1, 1] }); quadro(K, kd, u - 1.0, u + 1.0, PE + 0.1, yc - 0.12, 'degrau', 0.1, 0.055); nd = [[u - 1.12, u + 1.12]]; } }
    const pt = postes(S, K, 'borda-piso', 0.3, yc + hc, yV, mar); for (const k of mar) { colibris(S, K, k, yc, hc); campos(S, K, k, PE + ha + 0.02, yc, k === kd ? nd : [], 1.25); campos(S, K, k, yc + hc + 0.14, yV - 0.02, pt[k], 2.1, escudo); }
    vaos(S, K); chao(S, K, { cor: [1.12, 1.02, 1] });
    // (the mats the guests sit on, along the walls)
    for (const k of LADOS) { const F = S.lados[k], c = S.itens.filter(q => q.kind === 'esteira-banquete' && longeDe(F, q) < 0.75 && Math.abs(Math.cos(q.ry - giro(F))) > 0.7).map(q => uDe(F, q)).sort((a, b) => a - b); if (!c.length) continue; const g = [[c[0], c[0]]]; for (const u of c.slice(1)) if (u - g[g.length - 1][1] < 2.4) g[g.length - 1][1] = u; else g.push([u, u]);
      for (const [a, b] of g) { const p = em(F, a - 0.55, 0, 0.1), q = em(F, b + 0.55, 0, 1.12); petate(S, K, [Math.min(p[0], q[0]), Math.min(p[2], q[2]), Math.max(p[0], q[0]), Math.max(p[2], q[2])]); } }
    if (dono) { const c = Math.sin(dono.ry), s = Math.cos(dono.ry), m = [dono.x + c * 0.35, dono.z + s * 0.35], w = Math.abs(c) > 0.7 ? [0.85, 0.72] : [0.72, 0.85]; petate(S, K, [m[0] - w[0], m[1] - w[1], m[0] + w[0], m[1] + w[1]]); }
    pecas(S, K); K.fachos({ k: 1 });
  }
  banquete.grupo = 'corte';

  // the wheel of the beasts and the flowers: only its disc, laid on the wall of the side k at (u, y), r its radius, in a rim of plaster
  function roda(S, K, k, u, y, r) { const F = S.lados[k], R = 0.493; K.superficie({ mural: 'roda', nu: 48, nv: 3, f: (a, b) => em(F, u - Math.cos(a * 6.28318) * r * (1 - b) * -1, y + Math.sin(a * 6.28318) * r * (1 - b), 0.05), uv: (a, b) => [0.5 + Math.cos(a * 6.28318) * R * (1 - b), 0.5 + Math.sin(a * 6.28318) * R * (1 - b)], cor: [1.15, 1.12, 1.08] });
    K.superficie({ tile: 'reboco-polido', nu: 48, nv: 3, f: (a, b) => { const e = [[r - 0.004, 0.05], [r + 0.012, 0.066], [r + 0.04, 0.06], [r + 0.046, 0.0]][Math.round(b * 3)]; return em(F, u + Math.cos(a * 6.28318) * e[0], y + Math.sin(a * 6.28318) * e[0], e[1]); }, uv: (a, b) => [a * 2.3 + 0.1, 0.2 + b * 0.05] }); }
  function gabinete(S, K) {
    const yV = teto(S, K), sem = atras(S), hg = 0.62, yg = yV - hg - 0.05, yd = 0.98; K.linha('rodape', { y: 0, sai: 0.05, sem }); for (const k of LADOS) if (parede(S, k)) { cal(S, K, k, 0.01, yV + 0.24); dado(S, K, k, yd, 'reboco-polido', [1.15, 1, 1], sem); } K.linha('degrau', { y: yd - 0.01, sai: 0.04, sem });
    // (the wheel over the books, if the wall has the room; else over the chair of who governs)
    const es = S.itens.filter(q => q.kind === 'estante-arquivo'), ch = S.itens.find(q => q.kind === 'cadeira-alta'); let kr = null, nr = []; const r = Math.min(0.89, (yV - 0.12 - 2.12) / 2 - 0.05), poe = (k, u, y, e) => { const F = S.lados[k]; u = Math.max(-F.len / 2 + e + 0.12, Math.min(F.len / 2 - e - 0.12, u)); if (!parede(S, k) || F.len < 2 * e + 0.3 || !livres(S, K, k, y - e, y + e).some(q => q[0] < u - e - 0.05 && q[1] > u + e + 0.05)) return false; kr = k; nr = [[u - e - 0.1, u + e + 0.1]]; roda(S, K, k, u, y, e); return true; };
    if (K.tem('mural', 'roda')) { if (es.length) { const k = LADOS.filter(k => parede(S, k)).sort((a, b) => longeDe(S.lados[a], es[0]) - longeDe(S.lados[b], es[0]))[0], F = S.lados[k], d = es.filter(q => longeDe(F, q) < 0.5); poe(k, d.reduce((a, q) => a + uDe(F, q), 0) / d.length, yV - 0.12 - r, r); } if (!kr && ch) { const k = LADOS.filter(k => parede(S, k)).sort((a, b) => longeDe(S.lados[a], ch) - longeDe(S.lados[b], ch))[0]; poe(k, uDe(S.lados[k], ch), 2.4, 0.86); } }
    for (const k of LADOS) if (parede(S, k)) { if (k === kr) { K.parede(k, { de: yd + 0.13, ate: yV + 0.24, tile: 'reboco-polido', sai: 0.024, cor: [1.35, 1.1, 1.08] }); K.linha('degrau', { lados: [k], y: yV - 0.16, sai: 0.04 }); } else { K.linha('greca', { lados: [k], y: yg, h: hg, sai: 0.03, fase: LADOS.indexOf(k) * 0.3 }); campos(S, K, k, yd + 0.14, yg, tapados(S, k), 1.2); } }
    vaos(S, K); chao(S, K, { tile: 'reboco-claro', cor: [1.12, 1.1, 1.06] });
    const mg = S.itens.find(q => q.kind === 'mesa-gabinete'); if (mg) { const L = [mg, ch].filter(Boolean).map(q => { const v = Math.abs(Math.sin(q.ry)) > 0.7; return [q.x - (v ? q.d : q.w) / 2, q.z - (v ? q.w : q.d) / 2, q.x + (v ? q.d : q.w) / 2, q.z + (v ? q.w : q.d) / 2]; }); petate(S, K, [Math.min(...L.map(q => q[0])) - 0.3, Math.min(...L.map(q => q[1])) - 0.3, Math.max(...L.map(q => q[2])) + 0.3, Math.max(...L.map(q => q[3])) + 0.35], 0.11); }
    pecas(S, K); const mp = S.itens.find(q => q.kind === 'mesa-mapa'); if (mp && K.mapa) K.mapa(mp, { y: 0.863, margem: 0.12, modelo: 'mesa-mapa' }); portaForte(S, K); K.fachos({ k: 1 });
  }
  gabinete.grupo = 'corte';

  function tesouro(S, K) {
    const yV = teto(S, K, [1.7, 1.6, 1.45]), sem = atras(S), h = 0.4, ys = [1.02, 2.24, yV - h - 0.06]; K.linha('rodape', { y: 0, sai: 0.05, sem }); for (const k of LADOS) if (parede(S, k)) K.parede(k, { de: 0.01, ate: yV + 0.24, tile: 'reboco-polido', sai: 0.012, cor: [1.5, 1.25, 1.2] });
    // (over the chests the fan of plumes on a pale field, in a frame of shells)
    const c = S.itens.filter(q => /^(cofre|arca)/.test(q.kind)); let nk = null, nu = []; const M = G.Nobre3D.modelo(S.povo, 'penacho-relevo'); if (c.length && M) { const m = { x: c.reduce((a, q) => a + q.x, 0) / c.length, z: c.reduce((a, q) => a + q.z, 0) / c.length }; for (const k of LADOS.filter(k => parede(S, k)).sort((a, b) => longeDe(S.lados[a], m) - longeDe(S.lados[b], m))) { const F = S.lados[k], r = livres(S, K, k, 0.9, 3.3, tapados(S, k)).sort((a, b) => b[1] - b[0] - a[1] + a[0])[0]; if (!r || r[1] - r[0] < 1.7) continue; const w = Math.min(2.5, r[1] - r[0] - 0.3), u = Math.max(r[0] + w / 2 + 0.14, Math.min(r[1] - w / 2 - 0.14, uDe(F, m))), e = Math.min((w - 0.2) / 4.1, 0.56), y0 = 0.98, y1 = Math.min(ys[2] - 0.12, y0 + 3.12 * e + 0.42);
      nk = k; nu = [[u - w / 2 - 0.1, u + w / 2 + 0.1]]; K.parede(k, { u0: u - w / 2, u1: u + w / 2, de: y0, ate: y1, tile: 'reboco-branco', sai: 0.03, cor: [1.25, 1.2, 1.1] }); quadro(K, k, u - w / 2, u + w / 2, y0, y1, 'batente', 0.14, 0.07); K.modelo('penacho-relevo', { p: em(F, u, y0 + (y1 - y0 - 3.12 * e) / 2, 0.035), ry: giro(F), k: e }); break; } }
    for (const k of LADOS) if (parede(S, k)) for (let i = 0; i < 3; i++) for (const [a, b] of livres(S, K, k, ys[i], ys[i] + h, [...(k === nk && i < 2 ? nu : []), ...(i < 2 ? tapados(S, k).filter(() => ys[i] < 1.8) : [])])) if (b - a > 0.25) K.linha('discos', { lados: [k], de: a, ate: b, y: ys[i], h, sai: 0.04, fase: i * 0.3 });
    vaos(S, K); chao(S, K, { tile: 'reboco-claro', cor: [1.15, 1.12, 1.06] }, true); pecas(S, K); portaForte(S, K); K.fachos({ k: 1 });
  }
  tesouro.grupo = 'corte';

  // the white room over a dado of mats that the others are: → { yV, yd, sem }
  function clara(S, K, q) { const yV = teto(S, K, q && q.ceu), sem = atras(S), yd = 0.92; K.linha('rodape', { y: 0, sai: 0.045, sem }); for (const k of LADOS) if (parede(S, k)) { cal(S, K, k, 0.01, yV + 0.24); dado(S, K, k, yd, 'esteira', [1.3, 1.26, 1.16], sem); } return { yV, yd, sem }; }

  // the chamber of who governs
  function aposento(S, K) {
    const { yV, yd, sem } = clara(S, K), cama = S.itens.find(q => q.kind === 'cama-casal'), hf = 0.34, yf = yV - 0.8; let kn = null; if (cama) { const n = [Math.sin(cama.ry), Math.cos(cama.ry)]; kn = LADOS.filter(k => parede(S, k)).sort((a, b) => { const p = k => { const F = S.lados[k]; return F.n[0] * n[0] + F.n[1] * n[1]; }; return p(b) - p(a); })[0]; }
    const L = LADOS.filter(k => k !== kn); K.linha('degrau', { y: yd - 0.01, sai: 0.04, sem }); for (const k of L) if (parede(S, k)) K.parede(k, { de: yf + hf - 0.02, ate: yV + 0.24, tile: 'estrelas', sai: 0.026, cor: [1.5, 1.5, 1.45] }); K.linha('borda-piso', { lados: L, y: yf, h: hf, sai: 0.036 });
    // (the night behind the bed: flowers at its foot, the stars to the beams, and the moon with her rabbit where no window is in her place)
    let nl = null, ul = null; const M = G.Nobre3D.mural(S.povo, 'noite'), lua = (k, uc, y0, max, cor) => { const F = S.lados[k]; for (const [a, b] of livres(S, K, k, y0 + 0.05, y0 + 1.6, tapados(S, k)).sort((p, q) => q[1] - q[0] - p[1] + p[0])) { const w = Math.min(M.m[0], b - a - 0.36, (max - y0 - 0.14) * M.m[0] / M.m[1]), h = w * M.m[1] / M.m[0]; if (w < 1.9 || !livres(S, K, k, y0 - 0.1, y0 + h + 0.1, tapados(S, k)).some(q => q[0] <= a + 0.01 && q[1] >= b - 0.01)) continue; const u = Math.max(a + w / 2 + 0.16, Math.min(b - w / 2 - 0.16, uc === null ? (a + b) / 2 : uc)); K.parede(k, { u0: u - w / 2, u1: u + w / 2, de: y0, ate: y0 + h, mural: 'noite', sai: 0.036, cor: [1.35, 1.32, 1.28] }); quadro(K, k, u - w / 2, u + w / 2, y0, y0 + h, 'viga', 0.1, 0.07); nl = k; ul = [[u - w / 2 - 0.16, u + w / 2 + 0.16]]; return true; } return false; };
    if (kn) { K.parede(kn, { de: yd + 0.13, ate: yV + 0.24, tile: 'estrelas', sai: 0.026, cor: [1.5, 1.5, 1.45] }); K.linha('borda-piso', { lados: [kn], y: yd + 0.13, h: 0.36, sai: 0.04 }); if (M) lua(kn, uDe(S.lados[kn], cama), 1.62, yV - 0.05); }
    if (M && !nl && cama) for (const k of LADOS.filter(k => k !== kn && parede(S, k)).sort((a, b) => S.lados[b].len - S.lados[a].len)) if (lua(k, null, 1.36, yf - 0.12)) break;
    const nao = {}; for (const k of L) nao[k] = [...tapados(S, k), ...(k === nl ? ul : [])]; const pt = postes(S, K, 'borda-piso', 0.24, yd + 0.14, yf, L, nao); for (const k of L) campos(S, K, k, yd + 0.14, yf, [...nao[k], ...pt[k]], 1.25);
    vaos(S, K); chao(S, K, { tile: 'reboco-claro', cor: [1.15, 1.12, 1.06] });
    if (cama) { const v = Math.abs(Math.sin(cama.ry)) > 0.7, w = (v ? cama.d : cama.w) / 2 + 0.45, d = (v ? cama.w : cama.d) / 2 + 0.45, n = [Math.sin(cama.ry), Math.cos(cama.ry)]; petate(S, K, [cama.x - w + n[0] * 0.3, cama.z - d + n[1] * 0.3, cama.x + w + n[0] * 0.3, cama.z + d + n[1] * 0.3], 0.12); const m = S.itens.find(q => q.kind === 'mesa-banquete'); if (m) petate(S, K, [m.x - 0.75, m.z - 1.2, m.x + 0.75, m.z + 1.2], 0.1); }
    pecas(S, K); K.fachos({ k: 1 });
  }
  aposento.grupo = 'corte';

  // the family: the garden all round, at the height of who sits and of who plays
  function familia(S, K) {
    const { yV, yd, sem } = clara(S, K), yj = yd + 0.13, hj = 1.35, hf = 0.3; K.linha('degrau', { y: yd - 0.01, sai: 0.04, sem }); K.linha('jardim', { y: yj, h: hj, sai: 0.026, cor: [1.2, 1.17, 1.12], sem }); for (const k of LADOS) for (const v of K.vaos(k, 'janela')) { const h = v.y0 - MJ - yj; if (h > 0.2 && h < 0.7) K.linha('borda-piso', { lados: [k], de: v.u0 - MJ, ate: v.u1 + MJ, y: yj, h: Math.min(h, 0.45), sai: 0.026 }); } K.linha('discos', { y: yV - hf - 0.03, h: hf, sai: 0.035 }); for (const k of LADOS) campos(S, K, k, yj + hj, yV - hf - 0.03, [], 1.3);
    vaos(S, K); chao(S, K, { cor: [1.2, 1.08, 1.05] }); const e = S.itens.find(q => q.kind === 'esteira-comer' || q.kind === 'mesa-casa'); if (e) petate(S, K, [e.x - 1.15, e.z - 1.15, e.x + 1.15, e.z + 1.15], 0.12); pecas(S, K); K.fachos({ k: 1 });
  }
  familia.grupo = 'corte';

  // the guest: the far shore of the lake at the head of the bed, a mat, a white wall
  function hospedes(S, K) {
    volta = Math.floor(S.dado(13) * 6); const { yV, yd, sem } = clara(S, K), yc = yV - 0.66; K.linha('degrau', { y: yd - 0.01, sai: 0.04, sem }); let kl = null, nl = null; for (const k of LADOS.filter(k => parede(S, k)).sort((a, b) => S.lados[b].len - S.lados[a].len)) { nl = margem(S, K, k, yd + 0.24, yc - 0.1); if (nl) { kl = k; break; } }
    for (const k of LADOS) { if (!parede(S, k)) continue; colibris(S, K, k, yc, 0.62); campos(S, K, k, yd + 0.14, yc, [...tapados(S, k), ...(k === kl ? [nl] : [])], 1.25); }
    vaos(S, K); chao(S, K, { tile: 'reboco-claro', cor: [1.15, 1.12, 1.06] }); for (const c of S.itens.filter(q => /^cama/.test(q.kind))) { const n = [Math.sin(c.ry), Math.cos(c.ry)], v = Math.abs(n[0]) > 0.7, w = (v ? c.d : c.w) / 2 + 0.2, d = (v ? c.w : c.d) / 2 + 0.2; petate(S, K, [c.x - w + n[0] * 0.2, c.z - d + n[1] * 0.2, c.x + w + n[0] * 0.2, c.z + d + n[1] * 0.2], 0.09); } pecas(S, K); K.fachos({ k: 1 });
  }
  hospedes.grupo = 'corte';
  // (the shore with the heron, the cactus on its rocks and the garden's lady: from the bow of the boat on, round the picture's own seam)
  function margem(S, K, k, y0, y1) { const F = S.lados[k], M = G.Nobre3D.mural(S.povo, 'lago'); if (!M) return null; const h = Math.min(M.m[1] - 0.1, y1 - y0); let r = livres(S, K, k, y0, y0 + h, tapados(S, k)).sort((a, b) => b[1] - b[0] - a[1] + a[0])[0]; if (!r || r[1] - r[0] < 2.2) return null; const w = Math.min(2.62, r[1] - r[0] - 0.3), u = (r[0] + r[1]) / 2, x0 = 3.88, v0 = 0.03, m = M.uv; K.superficie({ mural: 'lago', nu: 4, nv: 3, f: (a, b) => em(F, u + (a - 0.5) * w, y0 + b * h, 0.032), uv: (a, b) => [m[0] + (m[2] - m[0]) * (x0 + a * w) / M.m[0], m[1] + (m[3] - m[1]) * (v0 + b * h / M.m[1])], cor: [1.16, 1.13, 1.08] }); quadro(K, k, u - w / 2, u + w / 2, y0, y0 + h, 'viga', 0.1, 0.075); return [u - w / 2 - 0.15, u + w / 2 + 0.15]; }

  // the children's room, and where the family eats when it eats apart: the same garden
  Sa.estilo('asteca', { banquete, gabinete, tesouro, aposento, familia, hospedes, filhos: familia, jantar: familia });
})(window.G);
