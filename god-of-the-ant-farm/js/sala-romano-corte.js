'use strict';
// ============================================================
//  The noble rooms, the Roman's palace as it is lived in: the
//  feast, the study, the treasury, the ruler's chamber, the
//  family's room and the guests' — G.Sala3D (js/sala3d.js) runs
//  them, with the second group of the people's pack
//  (js/nobre-romano-corte*.js: arte/nobre/povos/romano_festa.py,
//  romano_estado.py, romano_corte_plano.py) and the marbles of the
//  halls (js/sala-romano.js). «The hall of marble», at home: rooms
//  4.6 m high, wealth that smiles, one hero in each —
//   · the banquet: the summer triclinium. Three couches round a low
//     table on a floor a joker of a mosaicist left unswept; behind a
//     fence of marble a garden goes on, painted, on every side; the
//     theatre's masks look down over it;
//   · the study: black walls, an architecture of gold thread on
//     them, a small landscape in the middle; the pale marble desk;
//   · the treasury: the great blocks clamped with iron, slabs on
//     beams of stone overhead, the chest that faces the door;
//   · the chamber: yellow and white, and at its end the alcove, a
//     low coffered vault over the bed behind its two pilasters;
//   · the family: white walls, red breccia, two landscapes;
//   · the guests: the green marble, the lamp-stands carved white.
//  The place of every piece is the plan's (S.itens). Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const LADOS = ['esq', 'fundo', 'dir', 'frente']; // (as who stands in the middle and turns to the right sees them)
  const parede = (S, k) => !S.lados[k].aberto, giro = F => Math.atan2(F.n[0], F.n[1]), em = (F, u, y, d) => [F.o[0] + F.u[0] * u + F.n[0] * d, y, F.o[1] + F.u[1] * u + F.n[1] * d];
  const CAL = '#f6eddb', ESTUQUE = '#fff8ea', VIVO = [1.28, 1.24, 1.16], QUENTE = [1.12, 1.0, 0.8]; // (the lime of a wall; the stucco of a ceiling; the same a tone lighter: it gets only what the floor gives back; the lime of the room one sleeps in, warmer: by night it has two lamps to live on)
  const OCRE = [0.97, 1.02, 1.5]; // (the honey of the yellow marble, washed: a wall of it, not a jewel)
  const PISO = '#e9dfcd', PALHA = '#f1e0b8', SALVIA = '#d5e0cf';
  const MOLD = 0.20; const ouro = S => S.precioso === 'ouro' || S.precioso === 'dourado', bronze = S => ouro(S) || S.precioso === 'bronze' || S.tem('bronze');

  // ------------------------------ the walls ------------------------------
  // (how wide the frame of an opening comes out: narrower beside a corner; a window whose sill is a step from the floor is framed as a door is)
  const baixa = v => v.tipo === 'janela' && v.y0 > 0 && v.y0 < 0.25, mol = (S, k, v) => { const L = S.lados[k].len / 2; let w = Math.min(MOLD, L - Math.abs(v.u0) - 0.03, L - Math.abs(v.u1) - 0.03, S.H - v.y1 - 0.03); if (v.y0 >= 0.25) w = Math.min(w, v.y0 - 0.02); return Math.max(0, w); };
  function molduras(S, K, o) { o = o || {}; for (const k of LADOS) if (parede(S, k)) for (const v of K.vaos(k)) { const b = baixa(v); K.moldura(k, b ? Object.assign({}, v, { y0: 0 }) : v, { trim: o.trim || 'batente', w: MOLD, cor: o.cor, sai: v.tipo === 'janela' ? 0.075 : 0.09 }); if (b) K.parede(k, { u0: v.u0, u1: v.u1, de: 0, ate: v.y0 - 0.004, tile: 'liso-fora', sai: 0.05, cor: CAL }); if (v.tipo === 'janela' && !o.trim) K.ombreira(k, v, { tile: 'pavonazzetto', cor: '#fff6ea' }); } }
  // (the free runs of a side between two heights, the frames of its openings out)
  function livres(S, K, k, y0, y1) { const L = S.lados[k].len / 2; let out = [[-L, L]]; for (const v of K.vaos(k)) { const m = mol(S, k, v); if (v.y1 + m < y0 || (v.y0 >= 0.25 ? v.y0 - m : 0) > y1) continue; out = out.flatMap(([a, b]) => [[a, Math.min(b, v.u0 - m)], [Math.max(a, v.u1 + m), b]]).filter(q => q[1] - q[0] > 0.02); } return out; }
  // (what stands with its back to a side, taller than y and so near that a moulding sai deep would come through it: the moulding stops a hand's
  // breadth on either side of it. How tall and how deep its model is, not the plan's box)
  const ALTO = { 'cama-casal': [1.17, 0.97], oratorio: [1.56, 0.225], 'estante-arquivo': [2.16, 0.24], armario: [1.8, 0.25], 'aparador-tacas': [1.08, 0.227], cama: [0.66, 0.975] };
  function atras(S, k, y, sai) { const F = S.lados[k]; return S.itens.filter(it => { const n = [Math.sin(it.ry || 0), Math.cos(it.ry || 0)], A = ALTO[it.kind] || [it.h, it.d / 2]; return F.n[0] * n[0] + F.n[1] * n[1] > 0.9 && A[0] > y && (it.x - F.o[0]) * F.n[0] + (it.z - F.o[1]) * F.n[1] - A[1] < sai; }).map(it => { const u = (it.x - F.o[0]) * F.u[0] + (it.z - F.o[1]) * F.u[1], w = it.w / 2 + 0.04; return { u0: u - w, u1: u + w, y0: y - 0.2, y1: y + 0.2, atras: 1 }; }); }
  const semAtras = (trechos, Q) => Q.reduce((out, q) => out.flatMap(([a, b]) => [[a, Math.min(b, q.u0)], [Math.max(a, q.u1), b]]).filter(t => t[1] - t[0] > 0.02), trechos);
  // (the frame of a rectangle: a carved strip w wide round it, standing sai out)
  const quadro = (K, k, u0, u1, y0, y1, w, o) => { o = o || {}; const s = o.sai || 0.034; return K.moldura(k, { tipo: 'janela', u0: u0 + w, u1: u1 - w, y0: y0 + w, y1: y1 - w }, { trim: o.trim || 'moldura', w, cor: o.cor, perfil: [[s, -0.001, 0.004], [s + 0.014, 0.001, 0.01], [s + 0.022, w * 0.5, 0.5], [s + 0.014, w * 0.985, 0.985], [0.018, w, 0.996]] }); };
  function painel(K, k, u0, u1, y0, y1, T, o) { o = o || {}; const w = o.w || 0.08; if (u1 - u0 < w * 3 || y1 - y0 < w * 3) return false; K.parede(k, Object.assign({ u0: u0 + w * 0.6, u1: u1 - w * 0.6, de: y0 + w * 0.6, ate: y1 - w * 0.6, sai: (o.sai || 0.034) - 0.006 }, typeof T === 'string' ? { tile: T, cor: o.campo || o.cor } : T)); return quadro(K, k, u0, u1, y0, y1, w, o); }
  // (a run between two heights in panels about as wide as largo, a gap g between them; f says what each is)
  function fila(S, K, k, y0, y1, largo, g, f) { let n = 0; for (const [a, b] of livres(S, K, k, y0 + 0.02, y1 - 0.02)) { const L = b - a - g, m = Math.max(1, Math.round(L / largo)), w = L / m - g; if (w < 0.24) continue; for (let i = 0; i < m; i++) { const u = a + g + i * (w + g); f(u, u + w, n++, m, i); } } }
  // (and what an opening leaves under it and over it)
  function restos(S, K, k, y0, y1, f) { for (const v of K.vaos(k)) { const m = mol(S, k, v), a = v.u0 - m, b = v.u1 + m; if (v.y0 >= 0.25 && v.y0 - m - y0 > 0.12) f(a, b, y0, Math.min(y1, v.y0 - m), v); if (y1 - v.y1 - m > 0.12) f(a, b, Math.max(y0, v.y1 + m), y1, v); } }
  const rodape = (S, K, h) => K.linha('rodape', { y: 0, h: h || 0.24, sai: 0.055 });
  const cimalha = (S, K, y, h) => K.linha('moldura', { y, h, sem: Object.fromEntries(LADOS.filter(k => parede(S, k)).map(k => [k, atras(S, k, y + h / 2, 0.1)])), perfil: [[0.02, 0], [0.045, h * 0.14], [0.062, h * 0.43], [0.085, h * 0.64], [0.085, h * 0.96], [0.02, h]] });
  const cornija = (S, K, h) => { const y = S.H - 0.03 - h; K.linha('ovos', { y, h, perfil: Sa.perfil('gola', h, h * 0.9, 0.03) }); return y; };

  // the frieze of the masks: only cut where nothing hangs — the places its painter left to the ivy alone, in metres from its beginning —, each free
  // run of wall takes the stretch that fits it best, and what is over is a post of marble at both its ends
  const VAGOS = [0.12, 0.89, 1.355, 1.66, 1.90, 3.11, 3.43, 3.90];
  function mascaras(S, K, y) {
    const h = 0.4; if (!K.tem('trim', 'mascaras')) { K.linha('acantos', { y, h: 0.36, sai: 0.045 }); return; } let at = 0.12;
    for (const k of LADOS) if (parede(S, k)) for (const [a, b] of livres(S, K, k, y + 0.01, y + h - 0.01)) {
      const L = b - a; let m = null; for (const v0 of VAGOS) for (let c = 0; c < 4; c++) for (const w of VAGOS) { const v1 = w + c * 4, d = v1 - v0; if (d < 0.3 || d > L + 0.02) continue; const e = Math.abs(((v0 - at) % 4 + 6) % 4 - 2), p = L - d + e * 0.02; if (!m || p < m.p) m = { p, v0, v1, d }; }
      const r = m ? (L - m.d) / 2 : L / 2, u0 = a + r, u1 = b - r; if (m) { K.linha('mascaras', { lados: [k], de: u0, ate: u1, y, h, sai: 0.036, fase: m.v0 / 4 + (u1 - u0) / 8 }); at = m.v1 % 4; }
      if (r > 0.015) for (const [x0, x1] of m ? [[a, u0], [u1, b]] : [[a, b]]) K.parede(k, { u0: x0, u1: x1, de: y, ate: y + h, tile: 'liso-fora', sai: 0.045, cor: CAL }); }
  }

  // ------------------------------ the ceilings ------------------------------
  // a pale ceiling of shallow squares, a carved edge down into each: flat, or on the slow curve of a barrel (flecha) that starts at y
  function estuque(S, K, o) {
    o = o || {}; const p = o.passo || 0.82, nu = Math.max(3, Math.round(S.W / p) | 1), nv = Math.max(3, Math.round(S.D / p) | 1), cor = o.cor || VIVO; const furos = pocos(S, true);
    if (o.flecha && !furos.length) K.abobada({ tile: 'liso-fora', metro: 1, trim: 'ovos', y: o.y, flecha: o.flecha, fundo: 0.06, nu, nv, cor });
    else for (const r of sobra([-S.W / 2, -S.D / 2, S.W / 2, S.D / 2], furos)) K.caixoes({ tile: 'liso-fora', metro: 1, trim: 'ovos', r, y: S.H - 0.03, fundo: 0.07, nu: Math.max(1, Math.round((r[2] - r[0]) / p)), nv: Math.max(1, Math.round((r[3] - r[1]) / p)), cor, sombra: 0.5 });
  }

  // ------------------------------ the stairs' wells ------------------------------
  // (a flight that leaves the room goes by a well in its ceiling, one that comes into it by one in its floor: neither is painted over — in the room's own frame)
  function pocos(S, teto) { const r = S.area, cx = (r[0] + r[2]) / 2, cz = (r[1] + r[3]) / 2, ez = [Math.sin(S.yaw), Math.cos(S.yaw)], ex = [ez[1], -ez[0]], at = (x, z) => [(x - cx) * ex[0] + (z - cz) * ex[1], (x - cx) * ez[0] + (z - cz) * ez[1]];
    return (S.p.stairs || []).filter(s => s.hole && (teto ? s.lv0 : s.lv1) === S.lv).map(s => { const a = at(s.hole[0], s.hole[1]), b = at(s.hole[2], s.hole[3]); return [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[0], b[0]), Math.max(a[1], b[1])]; }).filter(h => h[2] > -S.W / 2 && h[0] < S.W / 2 && h[3] > -S.D / 2 && h[1] < S.D / 2); }
  const sobra = (r, furos) => (furos.length ? Sa.fora(r, furos) : [r]).filter(q => q[2] - q[0] > 0.01 && q[3] - q[1] > 0.01);

  // ------------------------------ the floors ------------------------------
  // (a field of one stone, a course of another along the walls, a line of inlay between them)
  function chao(S, K, borda, o) {
    o = o || {}; const W = S.W / 2, D = S.D / 2, furos = pocos(S), r = [-W + borda, -D + borda, W - borda, D - borda]; const campo = (t, c) => sobra(c, furos.concat(t.sem || [])).forEach(f => K.piso({ tile: t.tile, cor: t.cor, r: f }));
    for (const c of [[-W, -D, W, r[1]], [-W, r[3], W, D], [-W, r[1], r[0], r[3]], [r[2], r[1], W, r[3]]]) campo({ tile: 'liso-fora', cor: o.fora || PISO }, c);
    campo({ tile: o.tile || 'liso-fora', cor: o.cor || PISO, sem: o.sem }, r); if (!furos.length && o.fita !== false) K.cercadura(o.fita || 'borda-piso', { r, w: o.w || 0.2, y: 0.018 });
  }

  // ------------------------------ the pieces ------------------------------
  const PECAS = { lampadario: 'lampadario', berco: 'berco', 'leito-banquete': 'leito-banquete', 'mesa-banquete': 'mesa-banquete', 'mesinha-banquete': 'mesa-banquete', 'aparador-tacas': 'aparador-tacas', 'estrado-musico': 'estrado-musico', 'cadeira-alta': 'cadeira-alta', 'braseiro-estado': 'braseiro', 'banco-corte': 'banco-corte', banco: 'banco-corte', 'mesa-gabinete': 'mesa-gabinete', 'mesa-mapa': 'mesa-mapa', 'estante-arquivo': 'estante-arquivo', 'mesa-escriba': 'mesa-escriba', 'arca-ferro': 'arca-ferro', 'estante-tesouro': 'estante-tesouro', cofre: 'cofre', 'cama-casal': 'cama-casal', oratorio: 'oratorio', arca: 'arca-roupa', armario: 'roupeiro', cadeira: 'cadeira-alta' };
  const K_DE = { 'estante-arquivo': [1, 0.975, 0.92], cadeira: [0.87, 0.92, 0.87] }; // (a model a finger bigger than the plan's piece)
  // (a palace whose people never had iron: its gold sleeps in the coffer of wood and on open shelves)
  const SEM_FERRO = { 'arca-ferro': ['cofre', [1.42, 1, 1.05]], 'estante-tesouro': ['estante-arquivo', [1, 0.85, 1]] };
  const DEITA = { 'mesa-banquete': [1.006, 0.706] }; // (a table longer than deep, in a place of the plan told the other way round)
  // (what lies on a bed is a model of its own in the bed's place: dyed where the people has wool, the hide's or the reed's colour where it has not)
  const ROUPA = { 'leito-banquete': 'leito-roupa', 'cama-casal': 'cama-roupa', berco: 'berco-roupa' }, tinto = S => (S.tem('la') ? undefined : S.tem('couro') ? '#a8794f' : '#cbb27c');
  function deita(S, K, it, nome, o) { const q = Object.assign({}, o); if (!K.item(it, nome, q)) return; const m = ROUPA[nome]; if (m && K.tem('modelo', m)) K.item(it, m, Object.assign({}, q, { cor: tinto(S) })); }
  function pecas(S, K) { for (const it of S.itens) { let n = PECAS[it.kind]; const o = {}; if (K_DE[it.kind]) o.k = K_DE[it.kind]; if (SEM_FERRO[it.kind] && !S.tem('ferro')) [n, o.k] = SEM_FERRO[it.kind]; if (!n || !K.tem('modelo', n)) continue;
    if (DEITA[n] && (it.w < it.d)) o.ry = Math.PI / 2; if (it.kind === 'mesinha-banquete') o.k = 0.8; deita(S, K, it, n, o); if (n === 'leito-banquete') manta(S, K, it, honra(S, it) ? 'manta-honra' : 'manta-leito', it.ry || 0); }
    const of = Sa.oficina && Sa.oficina.romano; for (const it of S.itens) { if (it.kind === 'cama') leito(S, K, it); else if (it.kind === 'banco-cama') banco(S, K, it); else if (it.kind === 'jarros-pe') jarros(S, K, it); else if (/^mesa(-casa)?$/.test(it.kind) && of && of.mesaPedra) of.mesaPedra(S, K, it); } }
  // (a cover thrown on a couch, a cloth of its own in the couch's place: only wool is dyed so, and a people without it goes without)
  const manta = (S, K, it, nome, ry, k) => S.tem('la') && K.tem('modelo', nome) && K.modelo(nome, { p: [it.x, (it.y || 0) + 0.021, it.z], ry, k: k || 1, corte: 'trama' }); // (a finger's breadth over the wool that swells under it)
  // (the couch of honour: the middle one of its three, that none faces across the table)
  const honra = (S, it) => !S.itens.some(q => q !== it && q.kind === it.kind && Math.hypot(q.x - it.x, q.z - it.z) < 3.4 && Math.cos((q.ry || 0) - (it.ry || 0)) < -0.9);
  // (a box in the piece's own frame: a along its width, b along its depth, the front at +b)
  const caixa = (K, it) => { const c = Math.round(Math.cos(it.ry || 0)), s = Math.round(Math.sin(it.ry || 0)), y = it.y || 0, at = (a, b) => [it.x + a * c + b * s, it.z - a * s + b * c]; if (!c === !s) return null;
    return { at, B: (a0, y0, b0, a1, y1, b1, q) => { const [p, m] = at(a0, b0), [n, o] = at(a1, b1); K.bloco([Math.min(p, n), y + y0, Math.min(m, o), Math.max(p, n), y + y1, Math.max(m, o)], Object.assign({ faces: 'xXzZY', corte: 'trama' }, q)); } }; };
  // (a bed for one is the couch of the feast by another name, its scrolled end to the wall, a cover thrown over it; the family's bench along the
  // wall, where one sits by day and sleeps by night, as many times its model as there are sleepers)
  function leito(S, K, it) { if (!K.tem('modelo', 'leito-banquete')) return; const k = [0.91, 1, 0.99], ry = Math.PI / 2; deita(S, K, it, 'leito-banquete', { k, ry }); manta(S, K, it, 'manta-leito', (it.ry || 0) + ry, k); }
  function banco(S, K, it) { if (!K.tem('modelo', 'banco-cama')) return; const n = Math.max(1, Math.round(it.w / 2.1)), p = it.w / n, c = Math.cos(it.ry || 0), s = Math.sin(it.ry || 0); K.toma(it); for (let i = 0; i < n; i++) { const a = -it.w / 2 + p * (i + 0.5), q = { p: [it.x + a * c, (it.y || 0) + 0.012, it.z - a * s], ry: it.ry || 0, k: [p / 2.1 * 0.998, 1, it.d / 0.85], corte: 'trama' }; K.modelo('banco-cama', q); if (K.tem('modelo', 'banco-roupa')) K.modelo('banco-roupa', Object.assign({ cor: tinto(S) }, q)); } }
  // (the tall jars in their stand, the wine of the feast waiting in the next room: three of clay, a marble table with a hole for each)
  function jarros(S, K, it) {
    const C = caixa(K, it); if (!C) return; const { at, B } = C, w = it.w / 2, d = it.d / 2, y = it.y || 0; K.toma(it); for (const s of [-1, 1]) B(s * (w - 0.1) - 0.05, 0.012, -d + 0.05, s * (w - 0.1) + 0.05, 0.34, d - 0.05, { tile: 'amarelo' }); B(-w, 0.34, -d, w, 0.41, d, { trim: 'moldura', topo: 'pavonazzetto', base: 'pavonazzetto', faces: 'xXzZyY' });
    for (const [i, a] of [-0.36, 0, 0.36].entries()) { const [x, z] = at(a * it.w / 1.2, 0), k = i === 1 ? 1 : 0.94; K.torno([[0.02, 0.1], [0.05, 0.13], [0.1, 0.36], [0.155, 0.56], [0.165, 0.66], [0.14, 0.75], [0.06, 0.82], [0.052, 0.9], [0.075, 0.93], [0.07, 0.96], [0.04, 0.955], [0.03, 0.88]].map(q => [q[0], q[1] * k + 0.012]), { p: [x, y, z], tile: 'liso-fora', cor: i === 1 ? '#8f5238' : '#a06546', n: 20 }); }
  }
  const mapa = (S, K) => { const it = S.itens.find(q => q.kind === 'mesa-mapa'); if (it && K.mapa) K.mapa(it, { y: 0.85 + 0.012, margem: 0.12, modelo: 'mesa-mapa' }); };

  // ------------------------------ the banquet ------------------------------
  // the fence of white marble the garden stands behind: between its piers a trellis by turns with a panel of porphyry, a cap over all
  function cerca(S, K, y1) {
    rodape(S, K, 0.2); for (const k of LADOS) if (parede(S, k)) { const F = S.lados[k]; K.parede(k, { de: 0.17, ate: y1 - 0.04, tile: 'serpentina', sai: 0.012, cor: '#9fb7a4' });
      let j = 0; for (const [a, b] of livres(S, K, k, 0.2, y1)) { const n = Math.max(1, Math.round((b - a) / 1.3)), p = (b - a) / n, e = 0.07; for (let i = 0; i <= n; i++) { const u = a + p * i; K.parede(k, { u0: Math.max(a, u - (i ? e : 0) - (i === n ? e : 0)), u1: Math.min(b, u + (i < n ? e : 0) + (i ? 0 : e)), de: 0.17, ate: y1 - 0.04, tile: 'liso-fora', sai: 0.062, cor: CAL }); }
        for (let i = 0; i < n; i++) { const u0 = a + p * i + (i ? e : 2 * e), u1 = a + p * (i + 1) - (i < n - 1 ? e : 2 * e), v0 = 0.2, v1 = y1 - 0.06; if (u1 - u0 < 0.2) continue; if (j++ & 1) { painel(K, k, u0 - 0.01, u1 + 0.01, v0, v1, 'porfiro', { w: 0.1, sai: 0.026 }); K.modelo('palmeta-fora', { p: em(F, (u0 + u1) / 2, (v0 + v1) / 2 - 0.11, 0.03), ry: giro(F), k: [0.44, 0.44, 0.5], corte: 'olho', cor: ouro(S) ? undefined : CAL }); } else trelica(K, F, k, u0, u1, v0, v1); } } }
    cimalha(S, K, y1 - 0.09, 0.1);
  }
  // (a trellis cut in the marble: two rows of slats across one another in a plain frame)
  function trelica(K, F, k, u0, u1, y0, y1) {
    const f = 0.045; K.moldura(k, { tipo: 'janela', u0: u0 + f, u1: u1 - f, y0: y0 + f, y1: y1 - f }, { trim: 'moldura', w: f, sai: 0.045 }); u0 += f; u1 -= f; y0 += f; y1 -= f; const w = u1 - u0, h = y1 - y0, m = Math.max(3, Math.round(w / 0.17)), q = w / m;
    for (const s of [1, -1]) for (let i = -Math.ceil(h / q); i < m + Math.ceil(h / q); i++) { const c = (i + 0.5) * q; let a = s > 0 ? [c, 0] : [c + h, 0], b = s > 0 ? [c + h, h] : [c, h]; const corta = (P, Q) => { const t = x => (x - P[0]) / (Q[0] - P[0]); let t0 = 0, t1 = 1; const e0 = t(0), e1 = t(w); t0 = Math.max(t0, Math.min(e0, e1)); t1 = Math.min(t1, Math.max(e0, e1)); return t1 - t0 < 0.06 ? null : [t0, t1].map(x => [P[0] + (Q[0] - P[0]) * x, P[1] + (Q[1] - P[1]) * x]); }; const r = corta(a, b); if (!r) continue;
      const z = s > 0 ? 0.03 : 0.022; K.trave(em(F, u0 + r[0][0], y0 + r[0][1], z), em(F, u0 + r[1][0], y0 + r[1][1], z), [0.026, 0.014], { tile: 'liso-fora', cor: CAL, cima: [F.n[0], 0, F.n[1]], corte: 'olho' }); }
  }
  // the garden over the fence, its foot on the painted rail, its sky cut by what is over it. Each wall its own stretch: the marble bowl whole in the
  // middle of the end wall, once; a long wall begins past the bowl, the one across ends before it; one longer than that has it in its middle
  const BACIA = 3.51;
  function jardim(S, K, y0, y1) {
    const e = 1.04, P = 6 * e, b = BACIA * e, meia = 0.36 * e, fr = x => ((x % P) + P) % P, cv = (y1 - y0) / (3 * e), ay = Math.min(1, 0.246 / (1 - cv)); const ini = { fundo: L => b - L / 2, frente: L => b + P / 2 - L / 2, esq: L => (L < P - 2 * meia ? b + meia : b - L / 2), dir: L => (L < P - 2 * meia ? b - meia - L : b - L / 2) };
    for (const k of LADOS) if (parede(S, k)) { const L = S.lados[k].len, i0 = ini[k](L); let u = 0; while (u < L - 0.001) { const s = fr(i0 + u), w = Math.min(L - u, P - s); if (w > 0.01) { const cu = w / P; K.parede(k, { u0: -L / 2 + u, u1: -L / 2 + u + w, de: y0, ate: y1, mural: 'jardim', escala: e, ax: cu > 0.9999 ? 0.5 : s / P / (1 - cu), ay, sai: 0.03 }); } u += Math.max(w, 0.01); } }
  }
  // the vault of the summer room: an arbour. Its ribs the stucco's, in the squares by turns the green of the leaves and the blue behind them, on
  // the green a gilt palm, on the blue a wreath
  const VERDE = [0.20, 0.34, 0.25], AZUL = [0.36, 0.62, 0.70];
  function caramanchao(S, K, fl, yV) {
    const furos = pocos(S, true), W = S.W, D = S.D, nu = Math.max(3, Math.round(W / 0.82) | 1), nv = Math.max(3, Math.round(D / 0.82) | 1); if (furos.length) return estuque(S, K);
    K.abobada({ tile: 'liso-fora', metro: 1, trim: 'ovos', y: yV, flecha: fl, fundo: 0.06, nu, nv, cor: VIVO }); const a = W / 2, R = (a * a + fl * fl) / (2 * fl), y = Math.min(yV, S.H - 0.04 - 0.06 - fl), yc = y + fl - R, tm = Math.asin(a / R), cw = 2 * tm / nu, cd = D / nv;
    for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const verde = (i + j) & 1, m = 0.205, at = (u, v, h) => { const t = -tm + (i + m + (1 - 2 * m) * u) * cw; return [(R + h) * Math.sin(t), yc + (R + h) * Math.cos(t), -D / 2 + (j + m + (1 - 2 * m) * v) * cd]; };
      K.superficie({ tile: 'liso-fora', cor: verde ? VERDE : AZUL, nu: 3, nv: 2, f: (u, v) => at(u, v, 0.048), sh: (u, v) => 0.9 - 0.3 * Math.pow(Math.max(Math.abs(u - 0.5), Math.abs(v - 0.5)) * 2, 3) });
      const t = -tm + (i + 0.5) * cw, z = [-Math.sin(t), -Math.cos(t), 0], c = at(0.5, 0.5, 0.044), q = Math.min(cw * R, cd) * (1 - 2 * m) * 0.8; if (verde) K.modelo('palmeta-fora', { m: K.posto([c[0], c[1], c[2] + q * 0.5], { z, y: [0, 0, -1], k: q / 0.49 }), corte: 'olho' }); else K.modelo('coroa-templo', { m: K.posto([c[0], c[1], c[2] + q * 0.52], { z, y: [0, 0, -1], k: q / 0.78 }), corte: 'olho' }); }
  }
  function banquete(S, K) {
    const yC = 0.92, yJ = 3.1, mesa = S.itens.filter(q => q.kind === 'mesa-banquete'), fl = 0.34, yV = S.H - 0.10 - fl;
    K.pedra({ tile: 'liso-fora', cor: CAL }); molduras(S, K); cerca(S, K, yC); jardim(S, K, yC - 0.01, yJ + 0.02); mascaras(S, K, yJ);
    // (over the masks the lime of the wall and a garland of fruit carved along it, up to the vault)
    const hg = Math.min(0.62, yV - yJ - 0.5); for (const k of LADOS) if (parede(S, k)) { K.parede(k, { de: yJ + 0.38, ate: S.H, tile: 'liso-fora', sai: 0.02, cor: CAL }); if (hg > 0.3) K.linha('guirlanda-fora', { lados: [k], y: yJ + 0.42, h: hg, sai: 0.03 }); }
    K.linha('ovos', { lados: ['esq', 'dir'], y: yV - 0.05, h: 0.1, perfil: Sa.perfil('gola', 0.1, 0.09, 0.03) }); caramanchao(S, K, fl, yV);
    // (the floor the feast was left on, whole, once, its middle at the low table's — with two companies, the table deepest in the room, the host's —; round it the calm slabs)
    const E = 1.5, m = mesa.sort((p, q) => p.z - q.z)[0], lim = (v, a) => Math.max(-a, Math.min(a, v)); let furo = null; if (m && S.W > 3.06 && S.D > 3.4 && K.tem('mural', 'chao-da-festa')) { const x = lim(m.x, S.W / 2 - E - 0.02), z = lim(m.z, S.D / 2 - E - 0.02); if (!pocos(S).some(h => h[0] < x + E && h[2] > x - E && h[1] < z + E && h[3] > z - E)) { furo = [x - E, z - E, x + E, z + E]; K.medalhao('chao-da-festa', { x, z }); } }
    chao(S, K, 0.3, furo ? { sem: [furo], fita: false } : { tile: 'pavonazzetto', w: 0.22 });
    if (furo) for (const [a, b] of [[-S.D / 2 + 0.3, furo[1] - 0.25], [furo[3] + 0.25, S.D / 2 - 0.3]]) if (b - a > 1.6) { const w = Math.min(mesa.length > 1 ? 9 : 1.2, S.W / 2 - 0.5), r = [-w, a, w, b]; if (!pocos(S).length) { K.cercadura('borda-piso', { r, w: 0.24, y: 0.018 }); K.piso({ tile: 'pavonazzetto', r: [r[0] + 0.24, r[1] + 0.24, r[2] - 0.24, r[3] - 0.24], y: 0.0175 }); } }
    pecas(S, K); K.fachos({ k: 0.7 });
  }
  banquete.grupo = 'corte';

  // ------------------------------ the study ------------------------------
  // a stretch of the black wall: the great picture where it goes in whole (or an inch less), its candelabra at its sides, posts of porphyry for the rest
  function negros(S, K, k, y0, ob) {
    const h = 3.0, y1 = y0 + h; for (const [a, b] of livres(S, K, k, y0 + 0.02, y1 - 0.02)) { const L = b - a; let m = null; for (let g = 0; g < 5; g++) for (let l = 0; l < 7; l++) { const w = g * 2.4 + l * 0.6; if (!w || w > L + (g ? 0.13 : 0.02)) continue; const p = L - w + (l > g * 2 ? (l - g * 2) * 0.35 : 0) - (g && l === g + 1 ? 0.3 : 0); if (!m || p < m.p) m = { p, g, l, w }; }
      if (!m) { liso(K, k, a, b, y0, y1); continue; } const seq = []; let g = m.g, l = m.l; if (g) { const pontas = l - (g - 1) >= 2 ? 1 : 0, entre = pontas ? l - 2 : l; if (pontas) { seq.push(0.6); l--; } let e = entre; for (let i = 0; i < g; i++) { seq.push(2.4); if (i < g - 1 && e > 0) { seq.push(0.6); e--; l--; } } while (l-- > 0) seq.push(0.6); } else while (l-- > 0) seq.push(0.6);
      const falta = Math.max(0, L - m.w), corte = Math.max(0, m.w - L), post = falta / (seq.length + 1); let u = a; const P = (x0, x1) => { const l = x1 - x0, t = 0.05; if (l < 0.012) return; if (l < 0.16) { K.parede(k, { u0: x0, u1: x1, de: y0, ate: y1, tile: 'porfiro', sai: 0.034 }); return; } for (const [c, d] of [[x0, x0 + t], [x1 - t, x1]]) K.parede(k, { u0: c, u1: d, de: y0, ate: y1, tile: 'porfiro', sai: 0.034 }); liso(K, k, x0 + t, x1 - t, y0, y1, true); }; // (a wide one is black again, between two red edges)
      for (const w of seq) { P(u, u + post); u += post; const r = w > 1 ? w - corte / m.g : w; K.parede(k, { u0: u, u1: u + r, de: y0, ate: y1, mural: w > 1 ? 'negro' : 'negro-lado', escala: 1, ay: 0, sai: 0.024 }); if (w > 1 && ob.quadros++ & 1) vista(K, k, u + r / 2, y0 + 1.36, 'vista-bosque', 0.028); u += r; } P(u, b); }
  }
  // (the black alone, from the empty part of the picture, and its foot of flowers where it stands on the plinth)
  function liso(K, k, a, b, y0, y1, pe) { const w = b - a, h0 = pe ? 0.3 : 0; if (pe) { const n = Math.ceil(w / 2.4); for (let i = 0; i < n; i++) K.parede(k, { u0: a + w * i / n, u1: a + w * (i + 1) / n, de: y0, ate: y0 + h0, mural: 'negro', escala: 1, ay: 0, sai: 0.024 }); }
    const c = 0.44, d = 0.9, h = y1 - y0 - h0, e = Math.max(w / c, h / d, 1); K.parede(k, { u0: a, u1: b, de: y0 + h0, ate: y1, mural: 'negro', escala: e, ax: 0.30 / (2.4 - w / e), ay: 1.04 / (3 - h / e), sai: 0.024 }); }
  function vista(K, k, u, y, nome, s) { const w = 0.33, h = 0.22; s = s || 0.03; K.parede(k, { u0: u - w, u1: u + w, de: y - h, ate: y + h, mural: nome, sai: s }); K.moldura(k, { tipo: 'janela', u0: u - w, u1: u + w, y0: y - h, y1: y + h }, { trim: 'louro', w: 0.06, perfil: [[s, -0.001, 0.02], [s + 0.02, 0.008, 0.14], [s + 0.026, 0.026, 0.5], [s + 0.016, 0.054, 0.9], [0.02, 0.06, 0.99]] }); }
  function gabinete(S, K) {
    const y0 = 0.14, yF = y0 + 3.0; K.pedra({ tile: 'liso-fora', cor: CAL }); molduras(S, K); K.linha('degrau', { y: 0, h: 0.16, perfil: 'rodape', sai: 0.05 });
    // (which of the two landscapes: by turns with the picture's own)
    let n = Math.floor(S.dado(31) * 2);
    const ob = { quadros: n }; for (const k of LADOS) if (parede(S, k)) { negros(S, K, k, y0, ob); restos(S, K, k, y0, yF, (a, b, p, q) => { const pe = p < y0 + 0.02; liso(K, k, a, b, p, q, pe); if (q - p > 1.2 && b - a > 1.1) { quadro(K, k, a + 0.09, b - 0.09, p + 0.38, q - 0.08, 0.045, { trim: 'louro', sai: 0.026 }); vista(K, k, (a + b) / 2, 1.5, n++ & 1 ? 'vista-porto' : 'vista-bosque'); } else if (q - p > 0.9 && b - a > 0.55) { quadro(K, k, a + 0.09, b - 0.09, p + (pe ? 0.38 : 0.1), q - 0.08, 0.04, { trim: 'louro', sai: 0.026 }); coroa(S, K, k, (a + b) / 2, (p + q) / 2 + 0.12, 0.34); } }); }
    K.linha('acantos', { y: yF - 0.01, h: 0.36, sai: 0.045 }); K.linha('louro', { y: yF + 0.34, h: 0.08, sai: 0.06 });
    // (over a door as tall as the frieze the frieze stops at its frame, a hand under the laurel: lime there — L-2691d)
    for (const k of LADOS) if (parede(S, k)) for (const v of K.vaos(k)) { const m = K.larguraDe(k, v, MOLD), y = v.y1 + m; if (y > yF && y < yF + 0.36) K.parede(k, { u0: v.u0 - m, u1: v.u1 + m, de: y - 0.02, ate: yF + 0.36, tile: 'liso-fora', cor: CAL }); }
    // (over the frieze it is day again: lime, in slim fields)
    const yT = cornija(S, K, 0.2); for (const k of LADOS) if (parede(S, k)) { K.parede(k, { de: yF + 0.4, ate: S.H, tile: 'liso-fora', sai: 0.02, cor: CAL }); fila(S, K, k, yF + 0.5, yT - 0.04, 1.3, 0.1, (a, b) => quadro(K, k, a, b, yF + 0.52, yT - 0.08, 0.05, { trim: 'louro', sai: 0.02 })); }
    estuque(S, K, { passo: 0.72 }); pecas(S, K); mapa(S, K); portaForte(S, K); chao(S, K, 0.34, { tile: 'pavonazzetto', w: 0.18 }); K.fachos({ k: 0.7 });
  }
  gabinete.grupo = 'corte';
  // (the treasury's one door is the one between it and the study: the strong leaf, asked for by both rooms that see it)
  function portaForte(S, K) { if (!S.tem('ferro')) return; for (const k of LADOS) for (const v of K.vaos(k, 'porta')) { const d = S.p.doors.find(q => q.id === v.porta); if (d && (d.rooms || []).some(r => { const m = S.p.rooms.find(q => q.id === r); return m && m.fn === 'tesouro'; })) K.porta(v, 'folha-tesouro'); } }

  // ------------------------------ the treasury ------------------------------
  // (iron where the people has it, bronze where it has not, dark wood where it has neither)
  const ferro = S => (S.tem('ferro') ? '#4a4b50' : bronze(S) ? '#8a5a30' : '#5a3b26');
  function tesouro(S, K) {
    const PEDRA = '#cdbfa6', ABOBADA = [1.28, 1.2, 1.06]; K.pedra({ tile: 'liso-fora', cor: PEDRA }); molduras(S, K, { trim: 'batente-fora', cor: '#dccfb6' });
    for (const k of LADOS) if (parede(S, k)) { K.parede(k, Object.assign({ de: 0, ate: S.H - 0.02, sai: 0.02 }, S.tem('ferro') ? { tile: 'silhar', cor: [1.42, 1.34, 1.2] } : { tile: 'bloco-fora', cor: '#c8bb9f' })); for (const v of K.vaos(k)) { if (v.tipo === 'janela') K.grade(k, v, { tile: 'liso-fora', cor: ferro(S), passo: 0.2, faixa: 0.58 }); } }
    // (the ceiling: a vault of the same great blocks, sprung over the windows' heads, on ribs that come down on corbels; low and heavy: nobody comes in by the roof)
    const z = S.D <= S.W, vao = z ? S.D : S.W, L = z ? S.W : S.D, alto = Math.max(0, ...LADOS.filter(k => parede(S, k)).flatMap(k => K.vaos(k).map(v => v.y1 + MOLD))), fl = Math.max(0.22, Math.min(vao * 0.3, S.H - 0.06 - alto - 0.16)), y = S.H - 0.05 - fl, a = vao / 2, R = (a * a + fl * fl) / (2 * fl), tm = Math.asin(a / R); const pt = (c, h, l) => (z ? [l, h, c] : [c, h, l]);
    if (pocos(S, true).length) K.teto({ tile: 'bloco-fora', y: S.H - 0.03, cor: ABOBADA }); else {
      K.abobada({ tile: 'bloco-fora', eixo: z ? 'x' : 'z', y, flecha: fl, cor: ABOBADA }); const n = Math.max(2, Math.round(L / 1.5)); for (let i = 1; i < n; i++) { const l0 = -L / 2 + L * i / n, w = 0.17, dn = 0.13, arco = (u, h) => { const t = -tm + 2 * tm * u; return [(R - h) * Math.sin(t), y + fl - R + (R - h) * Math.cos(t)]; };
        const faz = (f, vira) => K.superficie({ tile: 'liso-fora', cor: '#e8dcc4', nu: 14, nv: 1, vira: vira ^ (z ? 1 : 0), f }); faz((u, v) => { const [c, h] = arco(u, dn); return pt(c, h, l0 - w + 2 * w * v); }, 0); faz((u, v) => { const [c, h] = arco(u, dn * v); return pt(c, h, l0 - w); }, 0); faz((u, v) => { const [c, h] = arco(u, dn * v); return pt(c, h, l0 + w); }, 1);
        for (const e of [-1, 1]) K.modelo('modilhao-fora', { p: pt(e * a * 0.995, y - 0.2 - 0.02, l0), ry: z ? (e > 0 ? Math.PI : 0) : (e > 0 ? -Math.PI / 2 : Math.PI / 2), k: [2.1, 1.25, 0.62], corte: 'olho', cor: '#e8dcc4' }); } }
    K.linha('ovos', { lados: z ? ['fundo', 'frente'] : ['esq', 'dir'], y: y - 0.05, h: 0.1, perfil: Sa.perfil('gola', 0.1, 0.07, 0.03), cor: '#ead9ba' });
    // (over the chest that faces the door the state's own shield, carved: who the gold belongs to)
    const arcas = S.itens.filter(q => q.kind === 'arca-ferro').sort((a, b) => Math.abs(a.x) - Math.abs(b.x)), A = arcas[0]; if (A) { const k = encosta(S, A); if (k) { const F = S.lados[k], u = (A.x - F.o[0]) * F.u[0] + (A.z - F.o[1]) * F.u[1], y0 = 1.02; if (K.vaos(k).every(v => v.u0 - MOLD > u + 0.5 || v.u1 + MOLD < u - 0.5 || v.y0 - mol(S, k, v) > y0 + 1.1)) K.modelo('clipeo-fora', { p: em(F, u, y0, 0.03), ry: giro(F), k: [1, 1, 0.8], corte: 'olho' }); } }
    pecas(S, K); portaForte(S, K); K.piso({ tile: 'bloco-fora', cor: '#c8c1b4' }); K.fachos({ k: 0.8 });
  }
  tesouro.grupo = 'corte';
  // (the side a piece stands with its back to: its own −z)
  function encosta(S, it) { const n = [Math.sin(it.ry || 0), Math.cos(it.ry || 0)]; let m = null; for (const k of LADOS) { const F = S.lados[k]; if (F.n[0] * n[0] + F.n[1] * n[1] < 0.9 || F.aberto) continue; const d = (it.x - F.o[0]) * F.n[0] + (it.z - F.o[1]) * F.n[1]; if (d < it.d / 2 + 0.5) m = k; } return m; }

  // ------------------------------ the chamber ------------------------------
  // (a pilaster: base, shaft of the yellow marble, head of acanthus; w wide, from the floor to y)
  function pilastra(S, K, k, u, w, y) { const F = S.lados[k], hc = w * 1.05; K.parede(k, { u0: u - w / 2 - 0.03, u1: u + w / 2 + 0.03, de: 0, ate: 0.3, tile: 'liso-fora', sai: 0.105, cor: CAL }); K.parede(k, { u0: u - w / 2, u1: u + w / 2, de: 0.3, ate: y - hc + 0.03, tile: 'pavonazzetto', sai: 0.085 }); K.modelo('capitel-pilastra-fora', { p: em(F, u, y - hc, 0.04), ry: giro(F), k: [w * 1.22 / 0.826, hc / 0.862, 0.5], corte: 'olho' }); }
  function campos(S, K, y0, y1) { // (yellow marble between white, a lamp-stand in relief on every white one that has the width)
    let i = 0; for (const k of LADOS) if (parede(S, k)) { K.parede(k, { de: y0 - 0.02, ate: y1 + 0.02, tile: 'liso-fora', sai: 0.02, cor: QUENTE }); for (const [a, b] of semAtras(livres(S, K, k, y0 + 0.02, y1 - 0.02), atras(S, k, 0.9, 0.062))) { const L = b - a; if (L < 0.3) continue; const g = 0.09, cw = 0.8 * (y1 - y0 - 0.16) / 4; const n = Math.max(0, Math.floor((L - g) / (1.35 + cw + 2 * g)));
        const am = (u0, u1) => painel(K, k, u0, u1, y0 + 0.08, y1 - 0.08, 'amarelo', { w: 0.07, trim: 'ovos', campo: OCRE, cor: CAL }) && u1 - u0 > 1.1 && quadro(K, k, u0 + 0.2, u1 - 0.2, y0 + 0.28, y1 - 0.28, 0.045, { trim: 'moldura', sai: 0.026 }), ca = u => { K.parede(k, { u0: u, u1: u + cw, de: y0 + 0.08, ate: y1 - 0.08, mural: 'candelabro', sai: 0.03 }); };
        if (!n) { if (L > cw + 2 * g && L < cw * 1.9) ca((a + b) / 2 - cw / 2); else am(a + g, b - g); continue; }
        const w = (L - g - n * (cw + g)) / (n + 1) - g; let u = a + g; for (let j = 0; j <= n; j++) { am(u, u + w); u += w + g; if (j < n) { ca(u); u += cw + g; } } i++; } } }
  function altos(S, K, y0, y1) { for (const k of LADOS) if (parede(S, k)) { K.parede(k, { de: y0 - 0.02, ate: S.H - 0.02, tile: 'liso-fora', sai: 0.02, cor: QUENTE }); if (y1 - y0 > 0.5) fila(S, K, k, y0 + 0.03, y1, 1.5, 0.12, (a, b) => quadro(K, k, a, b, y0 + 0.13, y1 - 0.09, 0.05, { trim: 'ovos', sai: 0.02 })); } }
  function aposento(S, K) {
    const W = S.W / 2, D = S.D / 2, y0 = 0.24, y1 = 2.86, cama = S.itens.find(q => q.kind === 'cama-casal'); K.pedra({ tile: 'liso-fora', cor: CAL });
    const ct = cama && encosta(S, cama), alc = ct === 'fundo' || ct === 'frente' ? ct : null, s = alc === 'fundo' ? -1 : 1, za = alc ? boca(S, s, cama.z - s * (cama.d / 2 + 0.5)) : null;
    molduras(S, K); rodape(S, K); campos(S, K, y0, y1); K.linha('friso-fora', { y: y1, h: 0.3, sai: 0.045 }); const yT = cornija(S, K, 0.22); altos(S, K, y1 + 0.3, yT); estuque(S, K); if (alc) alcova(S, K, s, za.z, za.livre, y1 + 0.3, yT);
    pecas(S, K); chao(S, K, 0.32, { w: 0.18 });
    // (a mat of inlay before the bed, a finger of stone in the slabs)
    if (cama && alc) { const z = za.z - s * 0.95, r = [-0.95, z - 0.62, 0.95, z + 0.62]; if (S.D > 5 && !pocos(S).length) { K.cercadura('borda-piso', { r, w: 0.2, y: 0.02 }); K.piso({ tile: 'pavonazzetto', r: [r[0] + 0.2, r[1] + 0.2, r[2] - 0.2, r[3] - 0.2], y: 0.0195 }); } }
    K.fachos({ k: 0.7 });
  }
  aposento.grupo = 'corte';
  // (where the alcove ends: half a metre past the bed's foot, or a little farther where its two pilasters find both walls free of windows and of pieces)
  function boca(S, s, z0) { const w = 0.34, livre = z => ['esq', 'dir'].every(k => { const F = S.lados[k], a = Math.min(z, z + s * w) - 0.04, b = Math.max(z, z + s * w) + 0.04; return F.vaos.every(v => { const p = F.o[1] + F.u[1] * v.u0, q = F.o[1] + F.u[1] * v.u1; return Math.max(p, q) + mol(S, k, v) < a || Math.min(p, q) - mol(S, k, v) > b; }) && S.itens.every(it => { const g = Math.abs(Math.sin(it.ry || 0)) > 0.7, hx = (g ? it.d : it.w) / 2, hz = (g ? it.w : it.d) / 2; return Math.abs(it.x - F.o[0]) - hx > 0.13 || it.z + hz < a || it.z - hz > b; }); });
    for (let i = 0; i < 30; i++) { const z = z0 - s * i * 0.05; if (S.D / 2 - Math.abs(z) < 0.9 && z * s < 0) break; if (livre(z)) return { z, livre: true }; } return { z: z0, livre: false }; }
  // the alcove: a pilaster on each long wall, a low arch from one to the other, behind it a barrel of coloured coffers over the bed
  function alcova(S, K, s, za, livre, yP, yT) {
    const W = S.W / 2, D = S.D / 2, w = 0.34, y = yP - 0.02, fl = Math.min(0.72, yT - y - 0.28), R = (W * W + fl * fl) / (2 * fl), tm = Math.asin(W / R);
    if (livre) for (const k of ['esq', 'dir']) { const F = S.lados[k]; pilastra(S, K, k, (za + s * w / 2 - F.o[1]) * F.u[1], w, yP - 0.02); }
    // (the arch's face to the room, its carved edge, its soffit; the barrel behind)
    const arco = t => [R * Math.sin(-tm + 2 * tm * t), y + fl - R + R * Math.cos(-tm + 2 * tm * t)]; K.superficie({ tile: 'liso-fora', cor: CAL, nu: 20, nv: 2, vira: s > 0 ? 1 : 0, f: (u, v) => { const [x, h] = arco(u); return [x, h + (S.H - 0.05 - h) * v, za]; } });
    K.superficie({ trim: 'moldura', nu: 20, nv: 3, vira: s > 0 ? 1 : 0, f: (u, v) => { const [x, h] = arco(u), c = 1 - x * x / (2 * R * R); return [x * (1 + v * 0.16 / R), h + v * 0.16 * c, za - s * (0.012 + 0.03 * Math.sin(v * Math.PI))]; } });
    const L = Math.abs(s * D - za); K.abobada({ tile: 'caixao-oito', oito: { octo: [[0.428, 0.27], [0.381, 0.55], [0.3265, 1]], losango: [[0.1426, 0.24], [0.106, 0.5]] }, cor: [1.75, 1.62, 1.42], r: s < 0 ? [-W, -D, W, za] : [-W, za, W, D], y, flecha: fl, fundo: 0.08, nu: 5, nv: Math.max(2, Math.round(L / 0.78)) });
    }

  // ------------------------------ the family's, the guests' ------------------------------
  // white walls over a dado of marble, a landscape hung in the widest fields; each room its own marble
  function casa(S, K, o) {
    const yL = 0.98, y1 = 2.9; K.pedra({ tile: 'liso-fora', cor: CAL }); molduras(S, K); rodape(S, K);
    for (const k of LADOS) if (parede(S, k)) { K.parede(k, { de: 0.2, ate: yL - 0.06, tile: 'liso-fora', sai: 0.02, cor: CAL }); fila(S, K, k, 0.3, yL - 0.12, 1.2, 0.09, (a, b) => painel(K, k, a, b, 0.3, yL - 0.14, o.pedra, { w: 0.06, trim: 'ovos' })); restos(S, K, k, 0.3, yL - 0.14, (a, b, p, q) => painel(K, k, a + 0.06, b - 0.06, p, q - 0.04, o.pedra, { w: 0.06, trim: 'ovos' })); K.parede(k, { de: yL - 0.04, ate: y1 + 0.02, tile: 'liso-fora', sai: 0.02, cor: CAL }); }
    cimalha(S, K, yL - 0.1, 0.11); let n = Math.floor(S.dado(33) * 2), postas = 0, lado = null; // (one a wall, each only once; where a third would hang, a wreath)
    for (const k of LADOS) if (parede(S, k)) fila(S, K, k, yL + 0.1, y1, 1.5, 0.12, (a, b, i, m, j) => { K.parede(k, { u0: a + 0.03, u1: b - 0.03, de: yL + 0.15, ate: y1 - 0.15, tile: 'liso-fora', sai: 0.024, cor: o.campo }); quadro(K, k, a, b, yL + 0.12, y1 - 0.12, 0.05, { trim: o.fio, sai: 0.026 }); const w = b - a; if (w > 1.2 && lado !== k && postas > 1 && !alta(S, k, (a + b) / 2, 0.4)) { coroa(S, K, k, (a + b) / 2, 1.9, 0.74); lado = k; } else if (w > 0.95 && lado !== k && postas < 2 && !alta(S, k, (a + b) / 2, 0.45)) { vista(K, k, (a + b) / 2, 1.78, n++ & 1 ? 'vista-porto' : 'vista-bosque', 0.03); postas++; lado = k; } else if (b - a > 0.5 && b - a < 0.95) { const w = 0.8 * (y1 - yL - 0.4) / 4; K.parede(k, { u0: (a + b) / 2 - w / 2, u1: (a + b) / 2 + w / 2, de: yL + 0.2, ate: y1 - 0.2, mural: 'candelabro', sai: 0.03 }); } else if (w > 0.95) coroa(S, K, k, (a + b) / 2, 1.9, 0.62); });
    K.linha(o.friso, { y: y1, h: o.hf, sai: 0.045 }); const yT = cornija(S, K, 0.2); altos(S, K, y1 + o.hf, yT); estuque(S, K, { passo: o.passo }); pecas(S, K); chao(S, K, 0.32, o.chao); K.fachos({ k: 0.7 });
  }
  // (a wreath of gilded oak on a wall, d across, its middle at y)
  const coroa = (S, K, k, u, y, d) => K.modelo('coroa-templo', { p: em(S.lados[k], u, y - d * 0.51, 0.03), ry: giro(S.lados[k]), k: [d / 0.77, d / 0.77, 0.8], corte: 'olho' });
  // (does a tall piece stand before that place of the wall)
  const alta = (S, k, u, w) => { const F = S.lados[k]; return S.itens.some(it => { if ((ALTO[it.kind] || [it.h])[0] < 0.9) return false; const d = (it.x - F.o[0]) * F.n[0] + (it.z - F.o[1]) * F.n[1], q = (it.x - F.o[0]) * F.u[0] + (it.z - F.o[1]) * F.u[1]; return d < 0.7 && Math.abs(q - u) < w + Math.max(it.w, it.d) / 2; }); };
  function familia(S, K) { casa(S, K, { pedra: K.tem('tile', 'brecha') ? 'brecha' : 'porfiro', campo: PALHA, fio: 'louro', friso: 'friso-fora', hf: 0.3, passo: 0.9, chao: { tile: 'bloco-fora', cor: PISO } }); }
  familia.grupo = 'corte';
  function hospedes(S, K) { casa(S, K, { pedra: 'serpentina', campo: SALVIA, fio: 'ovos', friso: 'batente', hf: 0.24, passo: 0.8, chao: { tile: 'pavonazzetto', w: 0.16 } }); }
  hospedes.grupo = 'corte';

  Sa.estilo('romano', { banquete, gabinete, tesouro, aposento, familia, hospedes });
})(window.G);
