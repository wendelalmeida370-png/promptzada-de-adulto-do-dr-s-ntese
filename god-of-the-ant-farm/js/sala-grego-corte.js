'use strict';
// ============================================================
//  The noble rooms, the Greek's palace as it is lived in: the
//  feast, the study, the treasury, the ruler's chamber, the
//  family's room and the guests' — G.Sala3D (js/sala3d.js) runs
//  them, with the second group of the people's pack
//  (js/nobre-grego-corte*.js: arte/nobre/povos/grego_festa.py,
//  grego_corte_plano.py, grego_estado.py). «The ivory and the
//  sea», indoors: rooms 4.6 m high, one hero in each —
//   · the banquet: a deep warm red between a pale dado and an
//     ivory entablature, the revellers going round over the heads
//     of who lies there, the bronze bowl of the wine alone before
//     the ship of pebbles;
//   · the study: the sea's blue, the painted harbour over the map,
//     the owls over the doors;
//   · the treasury: drafted stone, iron at its windows, one lamp;
//   · the chamber: ivory and blue, the bed at its end between two
//     hangings, the owls among the olive all round.
//  The place of every piece is the plan's (S.itens). Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const LADOS = ['fundo', 'dir', 'frente', 'esq'], MARFIM = '#fbf1dd', MARMORE = '#f6f1e8', VERMELHO = '#b8543a', FUNDO = '#9a4030', AZUL = '#2a4f8c', MAR = '#8fb2c9', CEU = '#cfdde2', OCRE = '#d9a45a', PEDRA = '#d3d3cc';
  const parede = (S, k) => !S.lados[k].aberto, em = (F, u, y, d) => [F.o[0] + F.u[0] * u + F.n[0] * d, y, F.o[1] + F.u[1] * u + F.n[1] * d], giro = F => Math.atan2(F.n[0], F.n[1]);
  const MJ = 0.15, MP = 0.2; // (the frames: a window's, a door's — narrower than the halls': these rooms are half as high)
  const mol = v => (v.tipo === 'janela' ? MJ : MP);
  function molduras(S, K, q) { for (const k of LADOS) if (parede(S, k)) for (const v of K.vaos(k)) if (!(q && q.sem && q.sem(v))) K.moldura(k, v, { trim: 'batente', w: mol(v), sai: 0.07 }); }
  // (the free runs of a side between two heights, the frames of its openings out)
  function livres(S, K, k, y0, y1) { const L = S.lados[k].len / 2; let out = [[-L, L]]; for (const v of K.vaos(k)) { const m = K.larguraDe(k, v, mol(v)); if (v.y1 + m < y0 || (v.y0 > 0.1 ? v.y0 - m : 0) > y1) continue; out = out.flatMap(([a, b]) => [[a, Math.min(b, v.u0 - m)], [Math.max(a, v.u1 + m), b]]).filter(q => q[1] - q[0] > 0.02); } return out; }
  const topo = (S, K, tipo, ate) => { let t = 0; for (const k of LADOS) if (parede(S, k)) for (const v of K.vaos(k)) if ((v.tipo === 'janela') === (tipo === 'janela') && v.y1 + mol(v) < ate) t = Math.max(t, v.y1 + mol(v)); return t; };

  // ------------------------------ the stairs' wells ------------------------------
  // (a flight that goes up from the room leaves its ceiling by a well, one that comes into it comes through its floor: neither is painted over — in the room's own frame)
  function pocos(S, teto) { const r = S.area, cx = (r[0] + r[2]) / 2, cz = (r[1] + r[3]) / 2, ez = [Math.sin(S.yaw), Math.cos(S.yaw)], ex = [ez[1], -ez[0]], at = (x, z) => [(x - cx) * ex[0] + (z - cz) * ex[1], (x - cx) * ez[0] + (z - cz) * ez[1]];
    return (S.p.stairs || []).filter(s => s.hole && (teto ? s.lv0 : s.lv1) === S.lv).map(s => { const a = at(s.hole[0], s.hole[1]), b = at(s.hole[2], s.hole[3]); return [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[0], b[0]), Math.max(a[1], b[1])]; }).filter(h => h[2] > -S.W / 2 && h[0] < S.W / 2 && h[3] > -S.D / 2 && h[1] < S.D / 2); }
  const sobra = (r, furos) => (furos.length ? Sa.fora(r, furos) : [r]).filter(q => q[2] - q[0] > 0.01 && q[3] - q[1] > 0.01);

  // ------------------------------ the walls ------------------------------
  // (a dado of drafted marble under a red-leaved cap, to y; the plinth)
  function lambri(S, K, y, cor) { K.linha('rodape', { y: 0, h: 0.2, perfil: 'rodape', sai: 0.06 }); for (const k of LADOS) if (parede(S, k)) K.parede(k, { de: 0.17, ate: y - 0.01, tile: 'muro', sai: 0.035, cor: cor || MARMORE }); /* (up behind the cap: under a low window's frame the cap stops — L-2691d) */
    K.linha('moldura', { y: y - 0.13, h: 0.13, perfil: [[0, 0], [0.045, 0.005], [0.062, 0.025, 0.12], [0.062, 0.105, 0.92], [0.05, 0.125], [0, 0.13]] }); }
  // (a line of paint along a rectangle of a wall, w wide)
  const filete = (K, k, u0, u1, y0, y1, w, sai) => K.moldura(k, { tipo: 'janela', u0: u0 + w, u1: u1 - w, y0: y0 + w, y1: y1 - w }, { trim: 'ovos', w, perfil: sai || [[0.024, 0, 0.04], [0.034, w * 0.12, 0.1], [0.034, w * 0.88, 0.9], [0.024, w, 0.96]] });
  // (a painted field between two heights, in panels as wide as they are pleasant to look at: each a deeper tone inside a thin carved fillet)
  function campos(S, K, y0, y1, q) { // (pinax: the small pictures hung in them, one after the other — in a long row not in every field)
    const onde = []; const g = q.folga === undefined ? 0.13 : q.folga; for (const k of LADOS) if (parede(S, k)) { K.parede(k, { de: y0 - 0.03, ate: y1 + 0.03, tile: 'liso', sai: 0.02, cor: q.cor });
      // (between the openings, and over and under them: what one of them breaks is left plain when it is too little for a panel)
      for (const [a, b] of livres(S, K, k, y0 + 0.02, y1 - 0.02)) { const L = b - a - g, n = Math.max(1, Math.round(L / (q.largo || 1.35))), w = L / n - g; if (w < 0.34) continue; for (let i = 0; i < n; i++) { const u = a + g + i * (w + g); if (q.sem && q.sem(k, u, u + w)) continue; K.parede(k, { u0: u + 0.02, u1: u + w - 0.02, de: y0 + g + 0.02, ate: y1 - g - 0.02, tile: 'liso', sai: 0.026, cor: q.dentro || q.cor }); filete(K, k, u, u + w, y0 + g, y1 - g, 0.045); if (q.pinax && w > 0.72 && (n < 3 || (n % 2 ? i % 2 === 1 : i > 0 && i < n - 1 && (n < 6 || i % 3 !== 0))) && !(q.livre && q.livre(k, u + w / 2))) onde.push([k, u + w / 2]); } } }
    // (two of them at the most in a room, never the same twice, as far one from the other as its walls let them)
    if (!onde.length) return; const y = q.alto || (y0 + y1) / 2 + 0.12, lugar = o => em(S.lados[o[0]], o[1], 0, 0), longe = (a, b) => { const p = lugar(a), r = lugar(b); return Math.hypot(p[0] - r[0], p[2] - r[2]); }; const i0 = Math.floor(S.dado(41) * q.pinax.length) % q.pinax.length;
    let par = [onde[0]], m = 1.8; for (let i = 0; i < onde.length; i++) for (let j = i + 1; j < onde.length; j++) { const d = longe(onde[i], onde[j]); if (d > m) { m = d; par = [onde[i], onde[j]]; } } par.forEach((o, i) => pinax(K, o[0], o[1], y, q.pinax[(i0 + i) % q.pinax.length]));
  }

  // (a small painted panel of wood hung in the middle of a field: what breaks a wall of one colour, and the room's wit)
  function pinax(K, k, u, y, nome, s) { const m = 'pinax-' + nome, a = 0.28; s = s || 0; // (its true size, its frame of pine 5 cm wide, a nail over it; s: hung over a field that already stands out)
    if (!K.tem('mural', m)) return false; K.parede(k, { u0: u - a, u1: u + a, de: y - a, ate: y + a, mural: m, sai: 0.042 + s }); K.moldura(k, { tipo: 'janela', u0: u - a, u1: u + a, y0: y - a, y1: y + a }, { tile: 'liso', w: 0.05, perfil: [[0.036, -0.001, 0.02], [0.054, 0.001, 0.06], [0.056, 0.012, 0.2], [0.066, 0.016, 0.3], [0.07, 0.03, 0.55], [0.066, 0.045, 0.85], [0.02, 0.05, 0.98]].map(q => [q[0] + s, q[1], q[2]]), cor: '#7a4c2c' }); return true; }

  // ------------------------------ the bands of figures ------------------------------
  // (a band is only cut where nobody stands: the places its painter left empty, in metres from its beginning; each free run of a wall takes the stretch
  // that fits it best, and what is over is a narrow post of ivory at both its ends)
  const KOMOS = { nomes: ['komos', 'komos-2'], ciclo: 8, vagos: [0, 0.55, 1.06, 1.51, 1.87, 2.36, 2.92, 4, 4.56, 5.16, 6.42, 6.97, 7.44] }, CORUJAS = { nomes: ['corujas'], ciclo: 4, vagos: [0, 0.455, 0.885, 1.335, 1.845, 2.23, 2.625, 3.125, 3.56] };
  function figuras(S, K, B, y, h, comeca) {
    if (!K.tem('trim', B.nomes[0])) return false; const vs = [...B.vagos, ...B.vagos.map(v => v + B.ciclo), ...B.vagos.map(v => v + B.ciclo * 2), ...B.vagos.map(v => v + B.ciclo * 3)]; let at = comeca || 0;
    for (const k of LADOS) if (parede(S, k)) for (const [a, b] of livres(S, K, k, y + 0.01, y + h - 0.01)) {
      const L = b - a; let m = null; for (const v0 of B.vagos) for (const v1 of vs) { const d = v1 - v0; if (d < 0.3 || d > L + 0.05) continue; const c = Math.abs(L - d) + (Math.abs(((v0 - at) % B.ciclo + B.ciclo * 1.5) % B.ciclo - B.ciclo / 2)) * 0.012; if (!m || c < m.c) m = { c, v0, v1, d }; }
      if (!m) { K.parede(k, { u0: a, u1: b, de: y, ate: y + h, tile: 'liso', sai: 0.04, cor: MARFIM }); continue; }
      const r = L - m.d, p = r > 0.05 ? r / 2 : 0, u0 = a + p, u1 = b - p; at = m.v1 % B.ciclo; K.linha(B.nomes[0], { lados: [k], de: u0, ate: u1, y, h, sai: 0.036, mais: B.nomes.slice(1), fase: m.v0 / 4 + (u1 - u0) / 8 - (r - p * 2) / 8 });
      if (p) for (const [x0, x1] of [[a, u0], [u1, b]]) K.parede(k, { u0: x0, u1: x1, de: y, ate: y + h, tile: 'liso', sai: 0.044, cor: MARFIM }); }
    return true;
  }

  // ------------------------------ the ceiling and the floor ------------------------------
  // the boards, painted with their daisies, between beams that cross the room's short way; the beams' foot is where the walls' cornice ends
  function forro(S, K, q) {
    q = q || {}; const W = S.W / 2, D = S.D / 2, y = S.H - 0.03, hv = q.viga || 0.2, lv = 0.19, furos = pocos(S, true), n = Math.max(1, Math.round(S.D / 1.42)), p = S.D / n; const tile = K.tem('tile', 'tabuado') ? 'tabuado' : 'liso';
    // (the rows of daisies stand free of the walls: a row on the room's axis, or one at each side of it)
    const fim = W - (0.35 + 0.7 * Math.floor((W - 0.35) / 0.7)), ax = fim < 0.25 ? 0.25 : 0; for (let i = 0; i < n; i++) { const r = [-W, -D + p * i, W, -D + p * (i + 1)], cz = (r[1] + r[3]) / 2; for (const c of sobra(r, furos)) K.teto({ tile, r: c, y, cor: q.cor, fase: [ax + (c[0] + c[2]) / 2 / 1.4, -((c[1] + c[3]) / 2 - cz) / 1.4] }); }
    for (let i = 1; i < n; i++) { const z = -D + p * i; for (const c of sobra([-W, z - lv / 2, W, z + lv / 2], furos)) if (c[3] - c[1] > lv * 0.9) K.bloco([c[0], y - hv, z - lv / 2, c[2], y + 0.02, z + lv / 2], { trim: q.trim || 'degrau', base: { tile: 'liso' }, corte: 'olho', faces: 'zZy', teto: 1 }); }
    return y - hv;
  }
  // (the wall over the frieze: an ivory ground, its cornice right under the beams)
  function cornija(S, K, y0, y1, q) { q = q || {}; const h = q.h || 0.22; K.linha('cornija', { y: y1 - h, h, perfil: Sa.perfil('gola', h, 0.16, 0.05) }); for (const k of LADOS) if (parede(S, k)) K.parede(k, { de: y0, ate: S.H - 0.02, tile: 'liso', sai: 0.02, cor: q.cor || MARFIM }); return y1 - h; }
  // (the wall between a band of figures and the cornice: a low register of paler fields under it, so that no ground goes bare from a corner to the next)
  function registro(S, K, y, yV, h, cor) { const yC = cornija(S, K, y - 0.02, yV, { h }); K.linha('ovos', { y, h: 0.07, sai: 0.05 }); if (yC - y > 0.55) campos(S, K, y + 0.05, yC + 0.03, { cor: MARFIM, dentro: cor, folga: 0.12 }); }
  // (slabs over the whole room; along its walls a paler course as wide as a couch is deep, a line of waves between)
  function chao(S, K, borda, q) {
    q = q || {}; const W = S.W / 2, D = S.D / 2, furos = pocos(S), r = [-W + borda, -D + borda, W - borda, D - borda]; const campo = (t, c) => (furos.length ? sobra(c, furos) : [c]).forEach(f => K.piso(Object.assign({ r: f }, t)));
    if (!borda) { campo({ tile: 'marmore', cor: q.cor }, [-W, -D, W, D]); return; }
    for (const c of [[-W, -D, W, r[1]], [-W, r[3], W, D], [-W, r[1], r[0], r[3]], [r[2], r[1], W, r[3]]]) campo({ tile: 'liso', cor: q.fora || '#ddd2bf' }, c); campo({ tile: 'marmore', cor: q.cor }, r); if (!furos.length) K.cercadura('borda-ondas', { r, w: 0.16, y: 0.018 });
  }
  // (a woven rug: the stripes across it, a finger thick)
  function tapete(S, K, x, z, w, d, ry) { if (!S.tem('la') || !K.tem('tile', 'listas') || w < 0.6 || d < 0.6) return; const t = 0.013; K.bloco([x - w / 2, 0.013, z - d / 2, x + w / 2, 0.013 + t, z + d / 2], { tile: 'listas', topo: 'listas', faces: 'xXzZY', ry: ry || 0 }); }

  // ------------------------------ the pieces ------------------------------
  const PECAS = { 'leito-banquete': 'leito-banquete', 'mesinha-banquete': 'mesinha-banquete', 'cratera-suporte': 'cratera-suporte', 'aparador-tacas': 'aparador-tacas', 'estrado-musico': 'estrado-musico', 'mesa-gabinete': 'mesa-gabinete', 'mesa-mapa': 'mesa-mapa', 'estante-arquivo': 'estante-arquivo', 'mesa-escriba': 'mesa-escriba', cofre: 'cofre', 'estante-tesouro': 'estante-tesouro', 'cama-casal': 'cama-casal', oratorio: 'oratorio', lampadario: 'lampadario', 'cadeira-alta': 'cadeira-alta', 'braseiro-estado': 'braseiro', 'banco-corte': 'banco-corte', banco: 'banco-corte', berco: 'berco' };
  // (what a house keeps its things in and eats at, cut to the plan's measure from the state's own: the coffer lower and longer, the archive's shelves, the desk)
  const CORTADA = { arca: ['cofre', 0.55 / 0.692], armario: ['estante-tesouro', 0.967], 'mesa-casa': ['mesa-gabinete', 0.98], mesa: ['mesa-gabinete', 0.98] }, AJUSTA = { banco: 1, 'banco-corte': 1 };
  // (what one lies on is of wool where its people has sheep; of tanned hide where it has only herds; of plaited reed where neither)
  const ROUPA = { 'leito-banquete': 'leito-roupa', 'cama-casal': 'cama-roupa', berco: 'berco-roupa' }, tinto = S => (S.tem('la') ? undefined : S.tem('couro') ? '#a8794f' : '#cbb27c');
  function deita(S, K, it, nome, q) { const r = K.item(it, nome, q), m = ROUPA[nome]; if (r && K.tem('modelo', m)) K.item(it, m, Object.assign({}, q, { cor: tinto(S) })); return r; }
  function pecas(S, K) {
    for (const it of S.itens) { const m = PECAS[it.kind]; if (it.kind === 'cratera-suporte' && S.fn === 'banquete' && S.W > 3.2) continue; if (ROUPA[m]) deita(S, K, it, m); else if (m) K.item(it, m, { ajusta: !!AJUSTA[it.kind] });
      else if (CORTADA[it.kind]) K.item(it, CORTADA[it.kind][0], { ajusta: true, k: [1, CORTADA[it.kind][1], 1] });
      else if (it.kind === 'cama') deita(S, K, it, 'leito-banquete', { ry: Math.PI / 2, k: [0.88, 1, 0.88] }); // (one sleeps on what one dines on: the couch, a size smaller)
      else if (it.kind === 'banco-cama') diva(S, K, it);
      else if (it.kind === 'mesa-banquete') K.item(it, 'mesinha-banquete', { k: 1.12 });
      else if (it.kind === 'cadeira') K.item(it, 'cadeira-alta', { k: [0.86, 0.7, 0.92] }); }
  }
  // (the family's long seat: one couch drawn out, or two end to end where the wall is longer — their two heads at its two ends)
  function diva(S, K, it) { const L = 2.2, n = it.w > 3.1 ? 2 : 1, k = [it.w / n / L, 0.92, 0.94]; if (n === 1) return deita(S, K, it, 'leito-banquete', { k }); const c = Math.cos(it.ry), s = Math.sin(it.ry); for (const e of [-1, 1]) { const at = Object.assign({}, it, { x: it.x + c * e * it.w / 4, z: it.z - s * e * it.w / 4 }); deita(S, K, at, 'leito-banquete', { k, ry: e < 0 ? Math.PI : 0 }); } return true; }
  const metal = S => S.tem('bronze') || S.tem('ouro');
  // (a bronze shield on a wall, where its people has the metal)
  // (the painting in its carved frame, on a wall)
  function quadro(S, K, k, u0, u1, y0, y1, mural) { if (!K.tem('mural', mural)) return false; K.parede(k, { u0, u1, de: y0, ate: y1, mural, sai: 0.034 }); filete(K, k, u0 - 0.07, u1 + 0.07, y0 - 0.07, y1 + 0.07, 0.08, [[0.03, 0, 0.02], [0.05, 0.006, 0.1], [0.062, 0.03, 0.38], [0.062, 0.05, 0.62], [0.045, 0.074, 0.94], [0.02, 0.08, 0.99]]); return true; }

  // ------------------------------ the rooms ------------------------------
  // the feast. The couches stand on the paler course along the walls; the bowl on the vine that frames the floor's picture, the ship right side up before
  // who comes in: they find it beyond the ship, alone
  function banquete(S, K) {
    const W = S.W / 2, D = S.D / 2, yV = forro(S, K), tP = topo(S, K, 'porta', 3.6), hF = 0.72, yF = Math.min(yV - 0.22 - hF - 0.04, Math.max(2.84, tP + 0.02)); K.pedra({ tile: 'liso', cor: MARMORE }); molduras(S, K); lambri(S, K, 0.98);
    campos(S, K, 0.98, yF, { cor: VERMELHO, dentro: FUNDO, pinax: ['uvas', 'cotabo'] }); figuras(S, K, KOMOS, yF, hF, 4); const y1 = yF + hF, yC = cornija(S, K, y1 - 0.02, yV); let y = y1;
    const hD = 0.22; if (yC - y > hD - 0.02) { const d = Math.min(hD, yC - y + 0.01); K.linha('denticulo', { y: yC - d, h: d, sai: 0.06 }); if (yC - d - y > 0.12) K.linha('arquitrave', { y, h: Math.min(0.5, yC - d - y), sai: 0.045 }); }
    pecas(S, K); chao(S, K, 0.62, { cor: '#e6ddcd' });
    // (the bowl stands on ivory: a round of pale marble under it, its line of leaves; the picture of pebbles between it and the door, clear of it)
    const c = S.itens.find(q => q.kind === 'cratera-suporte'); if (c && W > 1.6) { const x = Math.max(-W + 1.36, Math.min(W - 1.36, c.x)), z = c.z + 1.96; if (z + 1.32 < D) K.medalhao('mosaico-festa', { x, z, y: 0.022 }); rodela(S, K, c.x, c.z, Math.min(0.62, W - 0.62 - Math.abs(c.x))); K.item(c, 'cratera-suporte', { y: 0.075, cor: metal(S) ? [1.45, 1.36, 1.2] : undefined }); }
    K.fachos({ k: 1.2 });
  }
  // (a round of marble let into the floor, a plinth of two fingers in its middle, where the foot of the bowl stands)
  function rodela(S, K, x, z, r) { const p = [x, 0, z]; K.torno([[r, 0.012], [r - 0.004, 0.0195], [r - 0.075, 0.02]], { p, trim: 'ovos', cor: '#b8543a', corte: 'olho', n: 48 }); K.torno([[r - 0.075, 0.0195], [0.305, 0.02]], { p, tile: 'liso', cor: '#fffaf0', corte: 'olho', n: 48 }); K.torno([[0.30, 0.012], [0.30, 0.062], [0.292, 0.072], [0.02, 0.075]], { p, tile: 'liso', cor: '#fffaf0', n: 40 }); }
  banquete.grupo = 'corte';

  // the study
  function gabinete(S, K) {
    const W = S.W / 2, D = S.D / 2, yV = forro(S, K, { viga: 0.18 }), h = 0.34, tP = topo(S, K, 'porta', 3), yF = Math.max(2.84, tP + 0.02); K.pedra({ tile: 'liso', cor: MARMORE }); molduras(S, K); lambri(S, K, 0.94);
    // (the harbour over the map's table: on the wall the table stands by, under its windows)
    const mp = S.itens.find(q => q.kind === 'mesa-mapa'); let q = null; if (mp) { const k = [['esq', W + mp.x], ['dir', W - mp.x], ['fundo', D + mp.z], ['frente', D - mp.z]].filter(e => parede(S, e[0])).sort((a, b) => a[1] - b[1])[0][0], F = S.lados[k], u = mp.x * F.u[0] + mp.z * F.u[1]; let teto = yF - 0.12; const w0 = 0.8; for (const v of K.vaos(k)) if (v.u0 - MJ < u + w0 && v.u1 + MJ > u - w0) teto = Math.min(teto, v.y0 - MJ - 0.1);
      const run = livres(S, K, k, 1.0, teto).find(r => u > r[0] && u < r[1]); if (run && teto - 1.12 > 0.6) { const hq = Math.min(teto - 1.12, 1.5), wq = Math.min(hq * 2, (run[1] - run[0]) - 0.4), c = Math.max(run[0] + wq / 2 + 0.2, Math.min(run[1] - wq / 2 - 0.2, u)); q = { k, u0: c - wq / 2, u1: c + wq / 2, y0: teto - wq / 2, y1: teto }; } }
    campos(S, K, 0.94, yF, { cor: MAR, dentro: '#6f97b4', sem: (k, a, b) => q && k === q.k && b > q.u0 - 0.15 && a < q.u1 + 0.15 }); if (q) quadro(S, K, q.k, q.u0, q.u1, q.y0, q.y1, 'mar');
    figuras(S, K, CORUJAS, yF, h); registro(S, K, yF + h, yV, 0.18, CEU);
    pecas(S, K); if (mp && K.mapa) K.mapa(mp, { y: 0.8385 + 0.012, margem: 0.13, modelo: 'mesa-mapa' }); portaForte(S, K); chao(S, K, 0.34); K.fachos({ k: 0.8 });
  }
  gabinete.grupo = 'corte';
  // (the treasury's one door is the one between it and the study: the strong leaf, asked for by both rooms that see it)
  function portaForte(S, K) { for (const k of LADOS) for (const v of K.vaos(k, 'porta')) { const d = S.p.doors.find(q => q.id === v.porta); if (d && (d.rooms || []).some(r => { const m = S.p.rooms.find(q => q.id === r); return m && m.fn === 'tesouro'; })) K.porta(v, 'folha-tesouro'); } }

  // the treasury: no plaster, no picture — the wall itself; iron across the light
  function tesouro(S, K) {
    const yV = S.H - 0.03; K.pedra({ tile: 'liso', cor: PEDRA }); molduras(S, K, { sem: v => v.tipo === 'janela' }); for (const k of LADOS) if (parede(S, k)) for (const v of K.vaos(k, 'janela')) K.moldura(k, v, { trim: 'ovos', w: 0.085, sai: 0.07, cor: ferro(S) }); // (an iron band, its rivets round it)
    K.linha('rodape', { y: 0, h: 0.2, perfil: 'rodape', sai: 0.06 }); for (const k of LADOS) if (parede(S, k)) { K.parede(k, { de: 0.17, ate: 1.5, tile: 'muro', sai: 0.045, cor: '#dedcd2' }); K.parede(k, { de: 1.5, ate: S.H - 0.02, tile: 'bloco', sai: 0.03, cor: PEDRA }); }
    K.linha('ovos', { y: 1.46, h: 0.1, perfil: 'ovos', sai: 0.05, cor: MARMORE }); // (the great drafted slabs below, a string-course, the coursed blocks over it: one stone from floor to ceiling was a wall of cement)
    K.linha('moldura', { y: yV - 0.3, h: 0.3, perfil: Sa.perfil('gola', 0.3, 0.2, 0.05) }); for (const c of sobra([-S.W / 2, -S.D / 2, S.W / 2, S.D / 2], pocos(S, true))) K.teto({ tile: 'muro', r: c, y: yV, cor: MARMORE });
    grades(S, K);
    for (const it of S.itens) if (it.kind === 'cofre') { const c = Math.cos(it.ry), s = Math.sin(it.ry), w = Math.abs(c) > 0.5 ? it.w : it.d, d = Math.abs(c) > 0.5 ? it.d : it.w; K.bloco([it.x - w / 2 - 0.02, 0.012, it.z - d / 2, it.x + w / 2 + 0.02, 0.06, it.z + d / 2 + 0.02 * Math.abs(s)], { tile: 'liso', topo: 'liso', cor: PEDRA, faces: 'xXzZY' }); K.item(Object.assign({}, it, { x: it.x + s * 0.03, z: it.z + c * 0.03 }), 'cofre', { y: 0.06 }); }
    pecas(Object.assign({}, S, { itens: S.itens.filter(it => it.kind !== 'cofre') }), K); portaForte(S, K); K.piso({ tile: 'ortostato', cor: '#e8ecee' }); K.fachos({ k: 0.7 });
  }
  tesouro.grupo = 'corte';
  // (iron across its windows; bronze where there is no iron, dark oak where there is neither)
  const ferro = S => (S.tem('ferro') ? '#4a4b50' : metal(S) ? '#8a5a30' : '#5a3b26');
  function grades(S, K) { const cor = ferro(S); for (const k of LADOS) if (parede(S, k)) for (const v of K.vaos(k, 'janela')) K.grade(k, v, { cor, passo: (v.u1 - v.u0) / 6, faixa: (v.y1 - v.y0) / Math.max(3, Math.round((v.y1 - v.y0) / 0.5)) }); } // (bar behind bar of the front's own lattice, js/sala-grego-fora.js: at another pace the two crossed each other)

  // the rooms one sleeps in: a dado, a field, the band over the doors, ivory over it under the painted boards
  function quarto(S, K, q) {
    const W = S.W / 2, D = S.D / 2, yV = forro(S, K, { viga: 0.18, cor: q.teto }), h = 0.34, tP = Math.max(topo(S, K, 'porta', 3), topo(S, K, 'janela', 3)), yF = Math.max(2.8, tP + 0.02); K.pedra({ tile: 'liso', cor: MARMORE }); molduras(S, K); lambri(S, K, 0.94, q.lambri);
    campos(S, K, 0.94, yF, { cor: q.cor, dentro: q.dentro, pinax: q.pinax, livre: (k, u) => atras(S, k, u) }); if (q.faixa) K.linha(q.faixa, { y: yF, h: 0.3, sai: 0.036 }); else figuras(S, K, CORUJAS, yF, h); const y1 = yF + (q.faixa ? 0.3 : h); registro(S, K, y1, yV, 0.2, q.alta || '#f3e8d2');
    pecas(S, K); chao(S, K, 0.34, { cor: q.chao }); return { W, D, yF };
  }
  // (a tall piece stands before this place of the wall: nothing is hung behind it)
  const atras = (S, k, u) => { const F = S.lados[k]; return S.itens.some(it => (it.h > 1.3 || it.kind === 'cama-casal') && it.w > 0.7 && Math.abs((it.x - F.o[0]) * F.u[0] + (it.z - F.o[1]) * F.u[1] - u) < it.w / 2 + (it.kind === 'cama-casal' ? 0.85 : 0.3) && Math.abs((it.x - F.o[0]) * F.n[0] + (it.z - F.o[1]) * F.n[1]) < 1.7); };
  // the ruler's chamber: the bed between two hangings, the rug at its foot
  function aposento(S, K) {
    const A = quarto(S, K, { cor: MARFIM, dentro: '#e4e6da', lambri: '#b9cfda', alta: '#f5ead4', pinax: ['barco', 'lira', 'perdiz'] }), b = S.itens.find(q => q.kind === 'cama-casal'); if (b) cama(S, K, b, A); K.fachos({ k: 1.1 });
  }
  aposento.grupo = 'corte';
  const LONGE = 0.36; // (how far from a lamp's flames a cloth hangs)
  // (what frames a great bed: a hanging of striped wool at each side of its head, from a rail, against the wall behind it; the rug it gives on)
  function cama(S, K, b, A) {
    const n = [Math.sin(b.ry), Math.cos(b.ry)], F = Object.values(S.lados).find(f => f.n[0] * n[0] + f.n[1] * n[1] > 0.9 && Math.abs((b.x - f.o[0]) * f.n[0] + (b.z - f.o[1]) * f.n[1] - b.d / 2) < 0.4); const lar = Math.min(b.w + 0.5, 2.0), z = b.d / 2 + 0.62; tapete(S, K, b.x + n[0] * z, b.z + n[1] * z, Math.abs(n[1]) > 0.5 ? lar : 1.0, Math.abs(n[1]) > 0.5 ? 1.0 : lar);
    if (!F || F.aberto || !S.tem('la') || !K.tem('tile', 'listas')) return; const u = b.x * F.u[0] + b.z * F.u[1], y = A.yF - 0.04, w = 0.42, cs = []; for (const e of [-1, 1]) {
      // (each hanging beside the bed, clear of an opening and inside the wall — narrower where the wall has no more to give, none in a sliver)
      let a = u + e * (b.w / 2 + 0.24) - w / 2, c = a + w; for (const v of F.vaos) if (c > v.u0 - MJ && a < v.u1 + MJ) { if (e < 0) { c = v.u0 - 0.03; a = c - w; } else { a = v.u1 + 0.03; c = a + w; } }
      a = Math.max(a, 0.04 - F.len / 2); c = Math.min(c, F.len / 2 - 0.04); for (const l of S.itens) if (l.kind === 'lampadario') { const lu = (l.x - F.o[0]) * F.u[0] + (l.z - F.o[1]) * F.u[1]; if ((l.x - F.o[0]) * F.n[0] + (l.z - F.o[1]) * F.n[1] < 0.55 && lu > a - LONGE && lu < c + LONGE) { if (lu > (a + c) / 2) c = lu - LONGE; else a = lu + LONGE; } } if (c - a < 0.18) continue; cs.push([a, c]); const p = em(F, (a + c) / 2, y, 0.095); K.pano({ tile: 'listas', x: p[0], y, z: p[2], ry: giro(F), w: c - a, h: y - 0.12, ondas: 0.006, dobras: 0.022 }); }
    // (no window behind it: between the two hangings the wall is the evening's blue, the owl over who sleeps)
    const m = Math.min(b.w / 2 + 0.14, F.len / 2 - Math.abs(u) - 0.05), kF = LADOS.find(k => S.lados[k] === F); if (!F.vaos.some(v => v.u0 - MJ < u + m && v.u1 + MJ > u - m)) { K.parede(kF, { u0: u - m, u1: u + m, de: 0.93, ate: A.yF + 0.02, tile: 'liso', sai: 0.058, cor: AZUL }); pinax(K, kF, u, (A.yF + 1.9) / 2, 'coruja', 0.024); }
    const L = F.len / 2 - 0.05, lim = p => [F.o[0] + F.u[0] * Math.max(-L, Math.min(L, p)) + F.n[0] * 0.095, y + 0.012, F.o[1] + F.u[1] * Math.max(-L, Math.min(L, p)) + F.n[1] * 0.095];
    const vara = (a, c) => K.varre([[-0.013, -0.013], [0.013, -0.013], [0.013, 0.013], [-0.013, 0.013], [-0.013, -0.013]], [lim(a), lim(c)], { tile: 'liso', cor: metal(S) ? '#8a5a30' : '#5a3b26' });
    // (one rod for the two; over a window between them, a short one each)
    if (!cs.length) return; const x0 = Math.min(...cs.map(q => q[0])) - 0.1, x1 = Math.max(...cs.map(q => q[1])) + 0.1; if (F.vaos.some(v => v.u0 < x1 && v.u1 > x0 && v.y1 > y)) cs.forEach(q => vara(q[0] - 0.02, q[1] + 0.02)); else vara(x0, x1);
  }
  // where the family sits and eats: the warmest of them, ochre under the sea's waves
  function familia(S, K) { quarto(S, K, { cor: '#f7e9cc', dentro: '#f3dcae', faixa: 'batente', pinax: ['perdiz', 'uvas', 'barco'] }); K.fachos({ k: 1 });
    // (the rug before their long seat, as far from it as feet are, clear of a stair's well)
    const b = S.itens.find(q => q.kind === 'banco-cama'); if (!b) return; const n = [Math.sin(b.ry), Math.cos(b.ry)], w = 1.15, l = Math.min(2.3, b.w - 0.3), x = b.x + n[0] * (b.d / 2 + 0.12 + w / 2), z = b.z + n[1] * (b.d / 2 + 0.12 + w / 2), dx = Math.abs(n[0]) > 0.5 ? w : l, dz = Math.abs(n[0]) > 0.5 ? l : w; if (!pocos(S).some(h => h[0] < x + dx / 2 && h[2] > x - dx / 2 && h[1] < z + dz / 2 && h[3] > z - dz / 2)) tapete(S, K, x, z, dx, dz); }
  familia.grupo = 'corte';
  // the guests' room: the pale blue of a morning at sea
  function hospedes(S, K) { const A = quarto(S, K, { cor: '#dbe6ea', dentro: '#b3cbd8', faixa: 'arquitrave', pinax: ['barco', 'lira', 'perdiz'] }), b = S.itens.find(q => q.kind === 'cama-casal'); if (b) cama(S, K, b, A); K.fachos({ k: 0.7 }); }
  hospedes.grupo = 'corte';

  Sa.estilo('grego', { banquete, gabinete, tesouro, aposento, familia, hospedes });
})(window.G);
