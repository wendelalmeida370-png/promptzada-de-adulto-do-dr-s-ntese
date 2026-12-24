'use strict';
// ============================================================
//  The noble rooms, the Norse's: the recipe of its halls of
//  power — G.Sala3D (js/sala3d.js) runs it, with the pieces of
//  its pack js/nobre-nordico.js (made by arte/nobre/povos/nordico*.py).
//  «The carved forest». The throne: low walls of tarred planks
//  over a sill of dry stone, the shields of the war band in a row,
//  the long wool hung over them, a carved band, the wall-plate;
//  the roof open to its rafters on eight carved posts, trusses and
//  purlins, a dragon's head at each; the long hearth under the
//  smoke lantern, and behind the high seat, between its two
//  pillars, the prow of a ship. The god's house (nave): the same wood
//  open to a steeper roof, a stag gnawing at the great tree round the
//  one who stands in its gate. What a people has not it does not hang:
//  no wool, the story is cut in the board; no hide, no pelt lies on the
//  floor. The contract and the art direction: planos/vitrine.md.
//  Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const LADOS = ['fundo', 'dir', 'frente', 'esq'];
  const paredeDe = (S, k) => S.lados[k] && !S.lados[k].aberto, giro = F => Math.atan2(F.n[0], F.n[1]), em = (F, u, y, d) => [F.o[0] + F.u[0] * u + F.n[0] * d, y, F.o[1] + F.u[1] * u + F.n[1] * d];
  const CLARO = [1.28, 1.24, 1.16]; // (the boards under the roof, scrubbed: what the fire and the lantern light give back)
  const MP = 0.26, MJ = 0.14, TORO = [[0, 0], [0.02, 0.001], [0.052, 0.018], [0.06, 0.04], [0.052, 0.062], [0.02, 0.079], [0, 0.08]]; // (the frames of a door and of a window; the rope's half round)
  // (the free runs of a side between two heights, their frames out)
  function livres(S, K, k, y0, y1) { const L = S.lados[k].len / 2; let out = [[-L, L]]; for (const v of K.vaos(k)) { const m = v.tipo === 'janela' ? MJ : MP; if (v.y1 + m < y0 || (v.y0 > 0.1 ? v.y0 - m : 0) > y1) continue; out = out.flatMap(([a, b]) => [[a, Math.min(b, v.u0 - m)], [Math.max(a, v.u1 + m), b]]).filter(q => q[1] - q[0] > 0.02); } return out; }

  const LAVA = [1.9, 1.86, 1.84], PINT = [2.3, 2.2, 2.1]; // (the god's house: its pine scoured white with sand, its dark woods oiled, not tarred — a tall room lit by the altar, its lamps and the gate)
  // the walls of a storey h high: the sill of stone, the tarred planks, the carved band over the windows, the wall-plate under the roof; and, bay by
  // bay, the half-round staves the planks are let into, carved with the running vine
  function paredes(S, K, h, o) {
    o = o || {}; const alto = h > 6, yF = h - 0.36, yB = alto ? 3.42 : yF - 0.42; // (a hall two storeys high keeps the low wall's order to a man's reach, and goes on over it in pine)
    for (const k of LADOS) if (paredeDe(S, k)) for (const v of K.vaos(k)) if (v.tipo === 'janela') K.moldura(k, v, { trim: 'batente', w: MJ, sai: 0.07 }); else K.moldura(k, v, { trim: 'batente', w: MP, sai: 0.085 });
    // (the hall is tarred; a small room is boarded in pale pine over a tarred dado, a carved rail between: what two windows and a few flames can light)
    const T = { tile: 'prancha', sai: 0.02, cor: o.claro ? PINT : [1.22, 1.16, 1.08] }, PI = { tile: 'tabua-teto', sai: 0.02, cor: o.claro ? LAVA : [1.56, 1.5, 1.4] }, yR = 0.92; K.pedra(o.pinho ? PI : T); K.linha('soleira', { y: 0, sai: 0.07 });
    for (const k of LADOS) if (paredeDe(S, k)) if (o.pinho) { K.parede(k, Object.assign({ de: 0.29, ate: yR + 0.02 }, o.pinho > 1 ? PI : T)); K.parede(k, Object.assign({ de: yR + 0.28, ate: h }, PI)); } else { K.parede(k, Object.assign({ de: 0.29, ate: alto ? 4.22 : h }, T)); if (alto) K.parede(k, Object.assign({ de: 4.2, ate: h }, PI)); }
    if (o.pinho) K.linha('entalhe', { y: yR, h: 0.3, sai: 0.05 });
    if (alto) { K.linha('frechal', { y: 3.84, sai: 0.1 }); K.linha('entalhe', { y: yF - 0.42, h: 0.4, sai: 0.06 }); }
    K.linha(o.faixa || 'entalhe', { y: yB, h: 0.4, sai: 0.06 }); K.linha('frechal', { y: yF, sai: 0.13 });
    const est = {}; for (const k of LADOS) if (paredeDe(S, k)) { est[k] = []; const L = S.lados[k].len / 2, us = o.est && o.est[k] ? o.est[k] : rit(L * 2, 2.35); for (const u of us) if (Math.abs(u) < L - 0.05 && livres(S, K, k, 0.3, yB).some(q => u - R0 > q[0] - 0.01 && u + R0 < q[1] + 0.01)) { estaca(S, K, k, u, o.pinho ? yR + 0.3 : 0.29, yB); est[k].push(u); } }
    return { yF, yB, est };
  }
  const R0 = 0.115, rit = (L, passo) => { const n = Math.max(1, Math.round(L / passo)); return Array.from({ length: n - 1 }, (_, i) => -L / 2 + L * (i + 1) / n); };
  // (one of a hall's own chances, by a name and a place: S.dado gives every name the same — T-2238)
  const sorte = (S, k) => G.hash(S.id * 7919 + k * 104729 + 13);
  // (how far along the half round — A half its width, B its depth — each part of its turn is, and its whole length: a picture bent on it keeps its measure)
  function arco(A, B) { const L = [0], P = t => [-Math.cos(t * Math.PI) * A, Math.sin(t * Math.PI) * B]; for (let i = 1; i <= 48; i++) { const p = P((i - 1) / 48), q = P(i / 48); L.push(L[i - 1] + Math.hypot(q[0] - p[0], q[1] - p[1])); } return { L: L[48], em: t => { const x = Math.max(0, Math.min(1, t)) * 48, i = Math.min(47, Math.floor(x)); return (L[i] + (L[i + 1] - L[i]) * (x - i)) / L[48]; } }; }
  const MEIA = arco(R0, 0.068);
  function estaca(S, K, k, u, y0, y1) { const T = G.Nobre3D.trim(S.povo, 'batente'), F = S.lados[k]; if (!T) return; const f0 = S.dado(Math.round(u * 10) + 41); K.superficie({ trim: 'batente', nu: 6, nv: 5, f: (a, b) => em(F, u - Math.cos(a * Math.PI) * R0, y0 + (y1 - y0) * b, 0.018 + Math.sin(a * Math.PI) * 0.068), uv: (a, b) => [f0 + (y1 - y0) * b / T.len * T.h / MEIA.L, T.v[0] + (T.v[1] - T.v[0]) * (0.02 + 0.96 * MEIA.em(a))], sh: (a, b) => 0.72 + 0.28 * Math.sin(a * Math.PI) - 0.2 * Math.exp(-b * 12) }); }
  // a length of the woven story, from x0 to x1 of its picture [m], hung on a side by its middle u, its head at y, k times its size: its folds a finger deep, its rod over it
  function pano(S, K, k, nome, x0, x1, u, y, e) {
    const T = G.Nobre3D.trim(S.povo, nome), F = S.lados[k]; if (!T || !paredeDe(S, k)) return; const L = (x1 - x0) * e, h = T.h * e, f0 = S.dado(Math.round(x0 * 10) + 3) * 6; const f = (a, b) => 0.108 + 0.011 * Math.sin(a * L * 5.2 + f0) * (1.05 - b) + 0.004 * Math.sin(a * L * 11 + f0 * 2);
    K.superficie({ trim: nome, dupla: 1, nu: Math.ceil(L * 9), nv: 3, f: (a, b) => em(F, u + (a - 0.5) * L, y - h + b * h, f(a, b)), uv: (a, b) => [(x0 + a * (x1 - x0)) / T.len, T.v[0] + (T.v[1] - T.v[0]) * (0.004 + 0.992 * b)], sh: (a, b) => 0.88 + 0.12 * Math.sin(a * L * 5.2 + f0) * (1 - b) });
    const p = q => em(F, u + q * (L / 2 + 0.1), y - 0.015, 0.105); K.trave(p(-1), p(1), [0.045, 0.045], { trim: 'cordao', cor: '#8a7a66' });
  }
  // (a shield on a wall, its boss flatter where a body passes — law 1 —, turned as whoever hung it left it)
  function escudo(S, K, k, u, y, d, n, z) { const F = S.lados[k], g = Math.round((u * 7 + y * 3 + LADOS.indexOf(k) * 5) * 10), a = S.dado(g + 17) * 6.283, t = 0.88 + 0.2 * S.dado(g + 91); K.modelo('escudo-' + (1 + n % 4), { m: K.posto(em(F, u, y, 0.022 + (z || 0)), { z: [F.n[0], 0, F.n[1]], y: [F.u[0] * Math.sin(a), Math.cos(a), F.u[1] * Math.sin(a)], k: [d / 0.9, d / 0.9, y - d / 2 < 2.4 ? 0.5 : d / 0.9] }), corte: 'olho', cor: [0.68 * t, 0.61 * t, 0.52 * t] }); }
  // the war band's shields as on a ship's side: in every bay between two staves a row, each lapped over the next, no man's like his neighbour's
  function baias(S, K, k, est, y0, y1, folga) { let B = livres(S, K, k, y0, y1); for (const u of est[k] || []) B = B.flatMap(([a, b]) => [[a, Math.min(b, u - R0)], [Math.max(a, u + R0), b]]).filter(q => q[1] - q[0] > (folga || 0.02)); return B; }
  function fila(S, K, est, y, d, o) { o = o || {}; let n = 0, v = -1; const passo = d * 0.74; for (const k of o.lados || LADOS) if (paredeDe(S, k)) for (const [a, b] of baias(S, K, k, est, y - d / 2, y + d / 2)) { if (o.fora && o.fora(k, a, b)) continue; const m = Math.floor((b - a - 0.1 - d) / passo) + 1; if (m < 1) continue; for (let i = 0; i < m; i++) { v = (v + 1 + Math.floor(S.dado(300 + n++) * 3)) % 4; escudo(S, K, k, (a + b) / 2 + (i - (m - 1) / 2) * passo, y, d, v, i % 2 ? 0.034 : 0); } } }
  // two spears crossed flat on a wall, a shield over them: what a council hangs, one to a bay (their heads of iron, else of fire-hard wood)
  function trofeu(S, K, k, u, y, d, n) { const F = S.lados[k], ferro = S.tem('ferro'); let L = 0.98; const bate = l => F.vaos.some(v => v.u1 + MJ > u - l * 0.62 && v.u0 - MJ < u + l * 0.62 && v.y1 + MJ > y - l * 0.84 && (v.y0 > 0.1 ? v.y0 - MJ : 0) < y + l * 0.84); while (L > 0.6 && bate(L)) L -= 0.04; /* (shorter by a window) */ if (!bate(L)) for (const s of [-1, 1]) { const a = s * 0.62, z = s < 0 ? 0.03 : 0.046, pt = (t, l) => em(F, u + Math.sin(a) * t + Math.cos(a) * l, y + Math.cos(a) * t - Math.sin(a) * l, z); K.trave(pt(-L, 0), pt(L - 0.26, 0), [0.03, 0.024], { tile: 'tabua-teto', cor: '#a07a50', cima: [F.n[0], 0, F.n[1]] });
      K.superficie({ tile: 'prancha', cor: ferro ? '#8f9296' : '#6b4a30', dupla: 1, nu: 2, nv: 6, f: (p, q) => { const w = 0.042 * (q < 0.28 ? 0.35 + q / 0.28 * 0.65 : (1 - q) / 0.72), v = pt(L - 0.28 + q * 0.34, (p * 2 - 1) * w), e = 0.016 * (1 - Math.abs(p * 2 - 1)); return [v[0] + F.n[0] * e, v[1], v[2] + F.n[1] * e]; } }); K.trave(pt(L - 0.31, 0), pt(L - 0.26, 0), [0.042, 0.042], { trim: 'cordao', cor: '#b99a70' }); } escudo(S, K, k, u, y, d, n, 0.034); }

  // the sail of the lord's ship, hung from its yard behind the high seat
  // (flat to the boards behind the seat, its folds only at its two sides: nothing of it over the carved back)
  function vela(S, K, x, L, y0, y1) { const z = -S.D / 2, solto = a => { const t = Math.min(1, Math.max(0, (Math.abs(a - 0.5) * L - 0.78) / 0.3)); return t * t * (3 - 2 * t); }, on = (a, b) => 0.046 + solto(a) * (0.03 + 0.028 * Math.sin(Math.PI * Math.min(1, b * 1.1)) + 0.022 * Math.sin(a * L * 11) * (0.4 + 0.6 * Math.abs(2 * b - 1)));
    K.superficie({ tile: 'vela', dupla: 1, cor: [1.75, 1.68, 1.56], nu: Math.ceil(L * 12), nv: 6, f: (a, b) => [x + (a - 0.5) * L, y0 + b * (y1 - y0) - 0.04 * Math.sin(Math.PI * a) * (1 - b), z + on(a, b)], uv: (a, b) => [(a - 0.5) * L / 2.4 + 0.0625, b * (y1 - y0) / 2.4], sh: (a, b) => (0.9 + 0.1 * Math.sin(a * L * 11) * solto(a)) * (0.9 + 0.1 * b) });
    K.trave([x - L / 2 - 0.16, y1 + 0.01, z + 0.1], [x + L / 2 + 0.16, y1 + 0.01, z + 0.1], [0.085, 0.085], { trim: 'cordao', pontas: 1 }); }
  // a hide on the floor: a beast's own outline, its hairs from the spine, thick at the back and thin at its hem; k its size, ry where its head points (0: to the door)
  function pelego(S, K, x, z, ry, k, cor, y) { if (!S.tem('couro')) return; const c = Math.cos(ry), s = Math.sin(ry), y0 = y === undefined ? 0.0175 : y, f0 = S.dado(Math.round(x * 10 + z * 100)) * 6; const perna = (t, a, l, w) => l * Math.exp(-((((t - a + Math.PI * 3) % (Math.PI * 2) - Math.PI) / w) ** 2)); const r = t => (0.54 + 0.24 * Math.abs(Math.sin(t)) ** 1.4 + perna(t, 0.74, 0.24, 0.21) + perna(t, Math.PI - 0.70, 0.22, 0.23) + perna(t, -0.82, 0.27, 0.22) + perna(t, Math.PI + 0.86, 0.25, 0.20) + perna(t, Math.PI / 2, 0.15, 0.30) + 0.020 * Math.sin(t * 5 + f0) + 0.013 * Math.sin(t * 19 + f0) + 0.010 * Math.sin(t * 47)) * k; const m = S.W / 2 - 0.10, lim = v => Math.max(-m, Math.min(m, v));
    K.superficie({ tile: 'pele', dupla: 1, nu: 96, nv: 6, cor, f: (a, b) => { const t = a * Math.PI * 2, q = r(t) * b, lx = Math.cos(t) * q, lz = Math.sin(t) * q; return [lim(x + lx * c + lz * s), y0 + 0.005 * (1 - b ** 8) * (0.7 + 0.3 * Math.cos(lx * 6 / k)), z - lx * s + lz * c]; }, uv: (a, b) => { const t = a * Math.PI * 2, q = r(t) * b; return [Math.cos(t) * q / 0.62, Math.sin(t) * q / 0.62]; }, sh: (a, b) => 0.5 + 0.5 * Math.min(1, (1 - b) * 6 + 0.1) }); }

  // a carved post at one of the plan's columns: its shafts whole, one on the other, as many as reach; what is over goes to a plain drum under the capital
  function poste(S, K, c, topo, n, g, cor) {
    const y0 = 0.012, hb = 0.62, hf = 3.30, hc = 1.02, m = Math.max(1, Math.floor((topo - y0 - hb - hc) / hf + 0.07)), resto = topo - y0 - hb - hc - m * hf, k = Math.abs(resto) < 0.07 * m ? 1 + resto / (m * hf) : 1; const p = (y, ry, nome, e, lod) => K.modelo(nome, { p: [c.x, y, c.z], ry, lod, k: [nome === 'coluna-fuste' ? g || 1 : 1, e || 1, nome === 'coluna-fuste' ? g || 1 : 1], cor: cor || '#dad0c4' });
    p(y0, 0, 'coluna-base'); for (let i = 0; i < m; i++) p(y0 + hb + i * hf * k, (n + i) % 4 * Math.PI / 2, 'coluna-fuste', k, i ? 1 : undefined); if (k === 1 && resto > 0.02) K.bloco([c.x - 0.31, topo - hc - resto, c.z - 0.31, c.x + 0.31, topo - hc, c.z + 0.31], { trim: 'frechal', faces: 'xXzZy' }); p(topo - hc, 0, 'coluna-capitel'); K.toma(c.it);
  }

  // the plan's furniture of state in the people's own shapes
  const PECAS = { trono: 'trono', 'trono-estado': 'trono', estatua: 'estatua', 'braseiro-estado': 'braseiro', lampadario: 'lampadario', 'banco-corte': 'banco-corte', 'mesa-conselho': 'mesa-conselho', 'cadeira-alta': 'cadeira-alta', 'fogo-comprido': 'lar', lar: 'lar', banco: 'banco-corte', 'banco-fieis': 'banco-corte', idolo: 'estatua-deus' };
  const AJUSTA = { banco: 1, 'banco-fieis': 1, lar: 1 }, TOM = { lar: [1.75, 1.7, 1.62], trono: [1.3, 1.24, 1.14] }; // (the sill of the long fire, washed pale by its own ash; the high seat a tone over its sheet: it is what the door sees)
  // (a box in a piece's own frame: its middle turned with the piece)
  const caixa = (K, it, b, q) => { const c = Math.cos(it.ry), s = Math.sin(it.ry), mx = (b[0] + b[3]) / 2, mz = (b[2] + b[5]) / 2, x = it.x + mx * c + mz * s, z = it.z - mx * s + mz * c, w = (b[3] - b[0]) / 2, d = (b[5] - b[2]) / 2; K.bloco([x - w, b[1], z - d, x + w, b[4], z + d], Object.assign({ ry: it.ry }, q)); };
  const noMovel = (it, x, y, z) => { const c = Math.cos(it.ry), s = Math.sin(it.ry); return [it.x + x * c + z * s, y, it.z - x * s + z * c]; };
  // a bed as a ship's: the sides carved, a dragon at each post of its head; the fleece, the red blanket, a hide over the foot
  function leito(S, K, it) {
    const LA = S.tem('la') ? 'la' : S.tem('couro') ? 'pele' : 'junco', PE = S.tem('couro') ? 'pele' : LA; // (what a people has to sleep under)
    const w = it.w / 2, d = it.d / 2, h = it.h; K.toma(it); for (const s of [-1, 1]) caixa(K, it, [s > 0 ? w - 0.05 : -w, 0.16, -d + 0.04, s > 0 ? w : -w + 0.05, h - 0.03, d - 0.04], { trim: 'entalhe', topo: 'prancha', faces: 'xXYy' });
    caixa(K, it, [-w + 0.03, 0.16, d - 0.06, w - 0.03, h + 0.12, d], { trim: 'entalhe', topo: 'prancha', faces: 'zZY' }); caixa(K, it, [-w + 0.03, 0.16, -d, w - 0.03, 1.0, -d + 0.06], { tile: 'prancha', faces: 'zZY' }); caixa(K, it, [-w + 0.06, h + 0.06, -d + 0.055, w - 0.06, h + 0.40, -d + 0.075], { trim: 'corvos', faces: 'Z' });
    for (const s of [-1, 1]) { const x = s * (w - 0.045); caixa(K, it, [x - 0.05, 0.012, -d - 0.005, x + 0.05, 1.12, -d + 0.095], { trim: 'frechal', topo: 'prancha' }); caixa(K, it, [x - 0.045, 0.012, d - 0.08, x + 0.045, h + 0.2, d + 0.005], { trim: 'frechal', topo: 'prancha' }); K.modelo('cabeca-dragao', { p: noMovel(it, s * (w - 0.08), 1.17, -d + 0.02), ry: it.ry, k: 0.31 }); }
    const at = (x, y, z) => noMovel(it, x, y, z), L = w - 0.055, z0 = -d + 0.07, z1 = d - 0.07, topo = (a, b, e) => h + 0.015 + e + 0.045 * Math.sin(Math.PI * Math.min(1, Math.max(0, a))) ** 0.5 + 0.006 * Math.sin(b * 9 + a * 5);
    K.superficie({ tile: PE, cor: [1.5, 1.48, 1.42], nu: 8, nv: 6, f: (a, b) => at((a * 2 - 1) * L, topo(a, b, 0), z0 + 0.75 * (1 - b)), corte: 'trama' }); // (the fleece at its head)
    K.superficie({ tile: LA, nu: 10, nv: 10, f: (a, b) => at((a * 2 - 1) * L, topo(a, b, 0.012), z1 + (z0 + 0.52 - z1) * b), corte: 'trama', uv: (a, b) => [(a * 2 - 1) * L / 1.2, b * (z1 - z0 - 0.52) / 1.2 + 0.12] });
    const n = it.w > 1.2 ? 2 : 1; for (let i = 0; i < n; i++) { const cx = n > 1 ? (i - 0.5) * L : 0, lx = L / n * 0.86; K.superficie({ tile: LA, cor: [1.1, 1.5, 2.2], nu: 10, nv: 8, corte: 'trama', f: (a, b) => { const u = a * 2 - 1, v = 1 - b * 2, e = Math.max(0, (1 - u ** 4) * (1 - v ** 4)); return at(cx + u * lx, h + 0.03 + 0.12 * e ** 0.5, z0 + 0.24 + v * 0.17); }, uv: (a, b) => [a * lx * 1.6, 0.75 + b * 0.14] }); } // (its pillows, of the blanket's black band)
    K.superficie({ tile: PE, cor: [0.42, 0.31, 0.24], dupla: 1, nu: 14, nv: 6, corte: 'trama', f: (a, b) => { const u = (a * 2 - 1) * 1.16, x = u * w, cai = Math.max(0, Math.abs(u) - 0.98) * w; return at(Math.sign(u) * Math.min(Math.abs(x), w + 0.012), topo(a, b, 0.032) - cai * 1.3, d * 0.86 - (0.62 + 0.05 * Math.sin(a * 13)) * b); } }); // (the hide over the foot)
  }
  // a chest: its sides carved, iron straps round it, a lid of one plank with the ravens on its edge
  function arcaz(S, K, it) {
    const w = it.w / 2, d = it.d / 2, h = it.h, lz = it.d > it.w, e = 0.02; K.toma(it); caixa(K, it, [-w + e, 0.07, -d + e, w - e, h - 0.13, d - e], { trim: 'entalhe', faces: 'xXzZ' }); caixa(K, it, [-w, h - 0.13, -d, w, h, d], { trim: 'corvos', topo: 'prancha', base: 'prancha' });
    for (const s of [-1, 1]) { const c = s * (lz ? d : w) * 0.62; caixa(K, it, lz ? [-w + 0.005, 0.03, c - 0.03, w - 0.005, h + 0.008, c + 0.03] : [c - 0.03, 0.03, -d + 0.005, c + 0.03, h + 0.008, d - 0.005], { tile: 'prancha', topo: 'prancha', cor: S.tem('ferro') ? '#4a4642' : '#8a5a36' }); caixa(K, it, lz ? [-w, 0.012, s * (d - 0.09) - 0.05, w, 0.08, s * (d - 0.09) + 0.05] : [s * (w - 0.09) - 0.05, 0.012, -d, s * (w - 0.09) + 0.05, 0.08, d], { tile: 'prancha' }); }
  }
  // a board on two carved trestles (the scribes', the feast's), its height the plan's: what the world lays on it lies on it
  function tabuleiro(S, K, it, runner) {
    const w = it.w / 2, d = it.d / 2, h = it.h, lz = it.d > it.w; K.toma(it); caixa(K, it, [-w, h - 0.055, -d, w, h, d], { trim: 'degrau', topo: 'tabua-chao', base: 'prancha' }); const L = (lz ? d : w) - 0.14, l = (lz ? w : d) - 0.07;
    for (const s of [-1, 1]) { caixa(K, it, lz ? [-l, 0.06, s * L - 0.035, l, h - 0.05, s * L + 0.035] : [s * L - 0.035, 0.06, -l, s * L + 0.035, h - 0.05, l], { trim: 'entalhe' }); caixa(K, it, lz ? [-l - 0.03, 0.012, s * L - 0.06, l + 0.03, 0.075, s * L + 0.06] : [s * L - 0.06, 0.012, -l - 0.03, s * L + 0.06, 0.075, l + 0.03], { tile: 'prancha' }); }
    caixa(K, it, lz ? [-0.035, 0.2, -L, 0.035, 0.32, L] : [-L, 0.2, -0.035, L, 0.32, 0.035], { trim: 'batente' });
  }
  // the high seat: the state's whole, a hand taller, its back clear of the wall; a small lord's drawn to its own piece — never through the wall nor over the floor one walks
  function assento(S, K, it) { const M = G.Nobre3D.modelo(S.povo, 'trono'); if (!M) return false; const b = M.box, k = it.kind === 'trono-estado' ? [1, 1.1, 1] : Array(3).fill(Math.min(1, Math.max(it.w / (b[3] - b[0]), it.d / (b[5] - b[2])))); const fundo = -S.D / 2 + 0.075 - b[2] * k[2], perto = Math.abs(it.ry) < 0.1 && it.z < 0; return K.item(perto ? Object.assign({}, it, { z: Math.max(it.z, fundo) }) : it, 'trono', { k, cor: TOM.trono }); }
  // the feast's jars: three of turned wood on a carved stand
  function jarros(S, K, it) { const w = it.w / 2, d = it.d / 2, lz = it.d > it.w, L = Math.max(w, d), h = it.h - 0.42; K.toma(it); caixa(K, it, [-w, 0.012, -d, w, h, d], { trim: 'entalhe', topo: 'prancha' }); for (let i = -1; i <= 1; i++) { const q = i * L * 0.62, r = Math.min(w, d) * (0.62 + 0.12 * S.dado(i + 61)), a = 0.40 - 0.05 * (i & 1); K.torno([[r * 0.62, 0], [r * 0.95, a * 0.28], [r, a * 0.45], [r * 0.8, a * 0.72], [r * 0.5, a * 0.86], [r * 0.6, a], [r * 0.42, a], [r * 0.3, a * 0.8]], { p: noMovel(it, lz ? 0 : q, h, lz ? q : 0), tile: 'tabua-teto', cor: i ? '#a56a3c' : '#c08a52', n: 20 }); } }
  const pecas = (S, K) => { for (const it of S.itens) { if (it.as === 'trono') assento(S, K, it); else if (it.kind === 'idolo' && !K.tem('modelo', 'estatua-deus')) continue; else if (it.kind === 'banco' && it.w > 2.2 && K.tem('modelo', 'banco-festa')) K.item(it, 'banco-festa', { k: [it.w / 3, 1, 1] }); else if (PECAS[it.kind]) K.item(it, PECAS[it.kind], { ajusta: !!AJUSTA[it.kind], cor: TOM[PECAS[it.kind]] }); else if (it.kind === 'jarros') jarros(S, K, it); else if (/^cama/.test(it.kind)) leito(S, K, it); else if (it.kind === 'arca' || it.kind === 'cofre') arcaz(S, K, it); else if (it.kind === 'mesa' || it.kind === 'mesa-escriba') tabuleiro(S, K, it); } };
  // the dais on the plan's own steps: a braid on each riser, boards on its treads
  function estrado(S, K) {
    const e = S.itens.find(q => q.kind === 'estrado-trono'); if (!e) return null; const n = 3, h = e.h / n, p = 0.3, x0 = e.x - e.w / 2, x1 = e.x + e.w / 2, z0 = e.z - e.d / 2, z1 = e.z + e.d / 2; K.toma(e);
    for (let k = 0; k < n; k++) { const zf = z1 - p * k; K.bloco([x0, h * k + 0.01, k === n - 1 ? z0 : zf - p - 0.02, x1, h * (k + 1) + 0.012, zf], { trim: 'degrau', topo: 'tabua-chao', faces: 'xXZY', corte: 'trama' }); }
    K.bloco([x0 + 0.002, 0.01, z0, x1 - 0.002, h * (n - 1) + 0.02, z1 - p * (n - 1)], { trim: 'degrau', faces: 'xX', corte: 'trama' }); return { x0, x1, z0, z1, h: e.h };
  }

  // the roof over the hall: the boards on their rafters, the purlins on the posts, a truss over each pair of rows, the lantern
  function telhado(S, K) {
    const Te = S.telhado, D = S.D / 2, W = S.W / 2, cs = S.colunas; const dn = 0.19; K.aguas({ tile: 'tabua-teto', empena: 'prancha', cor: CLARO, desce: dn }); K.caibros({ desce: dn, tile: 'tabua-teto', cor: '#c9ae94', passo: 1.15, /* (under the shell's own rafters, 17 cm deep down this slope: they came through the boards, black) */ sec: [0.13, 0.2], trimCume: 'frechal', secCume: [0.26, 0.34] });
    K.lanterna({ tile: 'tabua-teto', trim: 'entalhe', sec: [0.24, 0.3], faixa: 'frechal', hFaixa: 0.34 });
    const zs = [...new Set(cs.map(c => c.z))].sort((a, b) => a - b), xs = [...new Set(cs.map(c => Math.round(c.x * 100) / 100))]; let n = 0; const alto = z => Math.min(Te.y(0, z) - 0.33, Math.abs(z) < 2.6 ? 8.26 : 4.94);
    for (const c of cs) { const t = alto(c.z); poste(S, K, c, t, n++);
      if (t < 6) K.modelo('cabeca-dragao', { p: [c.x, t - 0.49, c.z - Math.sign(c.z) * 0.3], ry: c.z < 0 ? 0 : Math.PI }); else K.modelo('cabeca-dragao', { p: [c.x - Math.sign(c.x) * 0.3, t - 0.49, c.z], ry: c.x < 0 ? Math.PI / 2 : -Math.PI / 2 }); }
    for (const z of zs) if (alto(z) > 6) K.trave([-W, alto(z) + 0.15, z], [W, alto(z) + 0.15, z], [0.26, 0.32], { trim: 'frechal' }); else K.trave([-W, 4.62, z], [W, 4.62, z], [0.22, 0.4], { trim: 'corvos' });
    // (two purlins on each slope between the posts' rows and the ridge, carved as the bands under them)
    for (const v of [-2.75, 2.75]) { const y = Te.y(0, v) - 0.36; if (y > 6) K.trave([-W, y, v], [W, y, v], [0.16, 0.26], { trim: 'entalhe', cima: [0, Math.abs(Te.cume - y), v] }); }
    for (const x of xs) K.modelo('tesoura', { p: [x, 4.94, (zs[0] + zs[zs.length - 1]) / 2], ry: Math.PI / 2 });
    // (the gables: the wall-plate goes on across them, a band at the collar's height; between, the great shields of the house)
    for (const e of [-1, 1]) { const k = e < 0 ? 'esq' : 'dir', F = S.lados[k], larg = y => { let a = 0; while (a < D && Te.y(0, a) > y + 0.1) a += 0.05; return a; }; for (const [y, t, h] of [[4.86, 'entalhe', 0.4], [7.3, 'corvos', 0.4]]) { const a = larg(y + h); if (a > 0.5) K.linha(t, { lados: [k], y, h, sai: 0.08, de: -a, ate: a, vaos: false }); }
      escudo(S, K, k, 0, 6.28, 1.7, e < 0 ? 0 : 2); for (const s of [-1, 1]) { escudo(S, K, k, s * 1.5, 6.0, 0.95, e < 0 ? 1 : 3); escudo(S, K, k, s * 2.5, 5.75, 0.72, e < 0 ? 2 : 1); } void F; }
  }

  // the red wool down the middle of the dais, from the seat's foot over its three steps to the floor
  function passadeira(S, K, t, e, w) { if (!S.tem('la')) return; const p = 0.3, h = e.h / 3, g = 0.022, P = [[e.h + g, t.z + 0.5], [e.h + g, e.z1 - 2 * p + 0.012], [2 * h + g, e.z1 - 2 * p + 0.022], [2 * h + g, e.z1 - p + 0.012], [h + g, e.z1 - p + 0.022], [h + g, e.z1 + 0.012], [g, e.z1 + 0.022], [g, e.z1 + 0.75]]; const C = [0]; for (let i = 1; i < P.length; i++) C.push(C[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); const T = C[C.length - 1];
    for (let i = 1; i < P.length; i++) { const a = P[i - 1], b = P[i]; K.superficie({ tile: 'la', dupla: 1, nu: 4, nv: 2, f: (u, v) => [t.x + (u - 0.5) * w, b[0] + (a[0] - b[0]) * v, b[1] + (a[1] - b[1]) * v], uv: (u, v) => [((T - C[i]) + (C[i] - C[i - 1]) * v) / 1.2, Math.abs(u - 0.5) * w / 1.2 + 0.546], sh: () => (i % 2 ? 1 : 0.8) }); } }

  function trono(S, K) {
    const D = S.D / 2, W = S.W / 2, e = estrado(S, K), t = S.itens.find(q => q.as === 'trono'), zs = [...new Set(S.colunas.map(c => c.z))].filter(z => Math.abs(z) < D - 0.8), xs = [...new Set(S.colunas.map(c => Math.round(c.x * 100) / 100))]; const X = W - 0.2;
    const nave = xs.length ? xs.concat(xs.map(x => Math.sign(x) * (Math.abs(x) + W) / 2)) : rit(S.W, 2.6); const A = paredes(S, K, S.H, zs.length ? { est: { fundo: nave, frente: nave.map(x => -x), dir: zs, esq: zs.map(z => -z) } } : {}); if (S.telhado) telhado(S, K); else plano(S, K);
    K.piso({ tile: 'tabua-chao' });
    // (behind the high seat the sail, the prow out of it, the two pillars at its sides)
    const meio = t && e && Math.abs(t.x) < 0.3, estado = meio && t.kind === 'trono-estado'; if (meio) { if (S.tem('la')) vela(S, K, t.x, 3.1, e.h + 0.02, A.yB - 0.05); else bicho(S, K, 'fundo', t.x, e.h + 1.0, 3.0); K.modelo('proa', { p: [t.x, e.h, -D + 0.05], k: [1.12, 1.1, 1.05], cor: [2.7, 2.35, 1.85] }); for (const s of [-1, 1]) K.modelo('poste-alto', { p: [t.x + s * 1.2, e.h + 0.012, -D + 0.30], ry: -s * 0.12, cor: [1.25, 1.18, 1.08] }); passadeira(S, K, t, e, estado ? 1.2 : 0.8); }
    fila(S, K, A.est, 1.12, 0.86, { fora: (k, a, b) => (meio && k === 'fundo' && a < 2.4 && b > -2.4) || (t && Math.abs(t.x) > S.W / 2 - 1.2 && k === (t.x < 0 ? 'esq' : 'dir') && Math.abs(em(S.lados[k], (a + b) / 2, 0, 0)[2] - t.z) < (b - a) / 2 + 0.6) });
    historia(S, K, A, A.yB - 0.06, emFesta(S) && K.tem('trim', 'tapete-festa') ? FESTA : ['navios', 'mesnada', 'caca', 'carro', 'cavaleiros', 'arvore', 'partida', 'luta'], ['dir', 'esq', 'frente']);
    // (the hides before the high seat and by the fire; the rushes in the aisles, inside a sill of oak)
    if (meio) { pelego(S, K, t.x - 1.95, e.z1 + 1.35, 0.55, 1.22, [0.52, 0.38, 0.29]); pelego(S, K, t.x + 1.95, e.z1 + 1.4, -0.6, 1.15, [1.25, 1.18, 1.08]); }
    const f = S.itens.find(q => q.kind === 'fogo-comprido'); if (f) { const lx = Math.abs(Math.sin(f.ry)) > 0.5 ? f.d / 2 : f.w / 2, lz = Math.abs(Math.sin(f.ry)) > 0.5 ? f.w / 2 : f.d / 2, m = 0.36; K.cercadura('soleira', { r: [f.x - lx - m, f.z - lz - m, f.x + lx + m, f.z + lz + m], w: m + 0.03, y: 0.022 }); }
    // (the great door's own jambs: the row of windows over it leaves its frame no width)
    if (paredeDe(S, 'frente')) for (const v of K.vaos('frente')) if (v.tipo !== 'janela' && v.u1 - v.u0 > 1.5 && Math.min(...K.vaos('frente').filter(q => q !== v && q.y0 > 1).map(q => q.y0), 9) < v.y1 + 0.3) for (const s of [-1, 1]) estaca(S, K, 'frente', s < 0 ? v.u0 - R0 - 0.02 : v.u1 + R0 + 0.02, 0.02, v.y1 - 0.12);
    if (xs.length) for (const s of [-1, 1]) { const a = Math.max(...xs) + 0.42, b = W - 0.1, r = s < 0 ? [-b, -D + 0.1, -a, D - 0.1] : [a, -D + 0.1, b, D - 0.1]; K.piso({ tile: 'junco', r, y: 0.018, cor: '#b39474' }); K.cercadura('degrau', { r, w: 0.12, y: 0.02 }); }
    pecas(S, K); festa(S, K); serve(S, K, e); K.fachos(); void X;
  }
  // (a flat ceiling: the boards on carved beams)
  function plano(S, K, o) { o = o || {}; K.teto({ tile: 'tabua-teto', cor: o.cor || CLARO }); K.vigas({ eixo: S.W < S.D ? 'x' : 'z', passo: o.passo || 1.2, sec: [0.2, 0.24], trim: 'frechal' }); for (const [i, c] of S.colunas.entries()) poste(S, K, c, S.H - 0.27, i); }

  // the woven story round a room, a scene to a bay: from one stave to the next, a man's height long, its foot over the shields; where there is no wool the great beast cut in the board
  const CENAS = { casa: ['tapete-longo', 0.32, 1.84], partida: ['tapete-longo', 1.22, 2.42], navios: ['tapete-longo', 2.42, 4.02], frota: ['tapete-longo', 3.98, 5.44], mesnada: ['tapete-longo', 5.36, 6.48], cavaleiros: ['tapete-longo', 6.46, 7.98], caca: ['tapete-longo-2', 0.04, 1.86], carro: ['tapete-longo-2', 1.92, 3.42], arvore: ['tapete-longo-2', 3.28, 4.78], luta: ['tapete-longo-2', 4.94, 6.04], bardo: ['tapete-longo-2', 6.02, 7.16], senhor: ['tapete-longo-2', 6.72, 7.92],
    // (the second tapestry's, the lived palace's: hung in the hall on a night of feast)
    chegada: ['tapete-festa', 0.1, 2.52], salao: ['tapete-festa', 3.1, 5.55], mar: ['tapete-festa-2', 0.1, 2.2], jogo: ['tapete-festa-2', 2.2, 3.0], danca: ['tapete-festa-2', 3.0, 5.1], boda: ['tapete-festa-2', 5.1, 6.4] }, FESTA = ['danca', 'mar', 'salao', 'boda', 'chegada', 'jogo'];
  function historia(S, K, A, y, cenas, lados) { const h = 0.9, E = Math.min(1.5, (y - 1.78) / h); let n = 0; for (const k of lados || LADOS) if (paredeDe(S, k)) for (const [a, b] of baias(S, K, k, A.est, y - h * E, y + 0.02, 0.9)) { const L = b - a - 0.16, u = (a + b) / 2; if (!S.tem('la')) { const w = Math.min(L, 1.5 * E * h); bicho(S, K, k, u, y - w / 1.5 - 0.04, w); n++; continue; }
    const c = CENAS[cenas[n++ % cenas.length]], w = c[2] - c[1]; let e = Math.min(E, L / w), m = (c[1] + c[2]) / 2, t = w; if (e < E * 0.8) { e = E * 0.8; t = L / e; } pano(S, K, k, c[0], Math.max(0, m - t / 2), Math.min(8, m + t / 2), u, y, e); } }
  // (a picture of the great beast on a wall, w wide, its middle at u, its foot at y — where nothing opens)
  function bicho(S, K, k, u, y, w) { const h = w * 1.6 / 2.4, F = S.lados[k]; if (!paredeDe(S, k)) return false; u = Math.max(-F.len / 2 + w / 2 + 0.06, Math.min(F.len / 2 - w / 2 - 0.06, u)); if (F.vaos.some(v => v.u1 + MP > u - w / 2 && v.u0 - MP < u + w / 2 && v.y0 - MJ < y + h && v.y1 + MP > y)) return false; return K.parede(k, { mural: 'grande-bicho', u0: u - w / 2, u1: u + w / 2, de: y, ate: y + h, sai: 0.06 }); }
  const inteiro = (S, m) => [-S.W / 2 + m, -S.D / 2 + m, S.W / 2 - m, S.D / 2 - m];

  // the council: the ravens round it, who hear everything; behind the head of the table the great beast; rushes under the feet, a bear's hide at the head
  function conselho(S, K) {
    const A = paredes(S, K, S.H, { faixa: 'corvos', pinho: 1 }); if (S.telhado) telhado(S, K); else plano(S, K, { passo: 1.05 }); K.piso({ tile: 'tabua-chao', cor: [1.15, 1.1, 1.02] }); const r = inteiro(S, 0.34); K.cercadura('degrau', { r, w: 0.13, y: 0.02 });
    const cab = S.itens.filter(q => q.kind === 'cadeira-alta').sort((a, b) => a.z - b.z)[0]; const b = bicho(S, K, 'fundo', cab ? cab.x : 0, 0.62, Math.min(2.4, S.W - 1.2)); if (!b) bicho(S, K, 'frente', 0, 0.9, Math.min(2.4, S.W - 1));
    if (cab) pelego(S, K, cab.x - 0.2, cab.z + 0.05, 0.1, 0.92, [0.52, 0.38, 0.29], 0.02); historia(S, K, A, A.yB - 0.06, ['navios', 'mesnada', 'bardo', 'frota', 'luta'], ['dir', 'esq']); let n = 0;
    for (const k of ['frente', 'dir', 'esq']) if (paredeDe(S, k)) for (const [a, c] of baias(S, K, k, A.est, 1.25, 2.25, 1.0)) { const u = (a + c) / 2; if (k !== 'frente' && !K.vaos(k).some(v => v.tipo === 'janela' && v.u0 - 0.6 < u && v.u1 + 0.6 > u)) continue; trofeu(S, K, k, u, 1.78, 0.74, n++ * 3 + 1); } pecas(S, K); K.fachos();
  }
  // where people wait and are heard: calm planks, the story of the ships, one row of shields; a seat, where there is one, between the two pillars
  function audiencia(S, K) {
    const A = paredes(S, K, S.H), e = estrado(S, K), t = S.itens.find(q => q.as === 'trono'); if (S.telhado) telhado(S, K); else plano(S, K); K.piso({ tile: 'tabua-chao' }); if (t && e) { for (const s of [-1, 1]) K.modelo('poste-alto', { p: [t.x + s * 1.12, e.h + 0.012, -S.D / 2 + 0.26], ry: -s * 0.12 }); passadeira(S, K, t, e, 1.2); }
    // (in the great palaces the one who hears sits on a step of his own: a braid on its edge, boards on it, the great beast behind)
    const d = S.itens.find(q => q.kind === 'estrado-audiencia'); if (d) { K.toma(d); caixa(K, d, [-d.w / 2, 0.01, -d.d / 2, d.w / 2, d.h + 0.006, d.d / 2], { trim: 'degrau', topo: 'tabua-chao', corte: 'trama' }); if (!t && S.lados.fundo && Math.abs(d.z + S.D / 2) < 1.4) bicho(S, K, 'fundo', d.x, d.h + 0.75, 2.1); }
    if (t) bicho(S, K, 'fundo', t.x, (e ? e.h : 0) + 1.2, 2.1); historia(S, K, A, A.yB - 0.06, ['navios', 'casa', 'mesnada', 'carro', 'arvore', 'cavaleiros']); if (!t) fila(S, K, A.est, 1.15, 0.86, { lados: ['frente'] }); pecas(S, K); K.fachos();
  }
  // the way in: the boards bare, the shields of the house at a hand's reach, one length of the story
  function vestibulo(S, K) { const A = paredes(S, K, S.H); if (S.telhado) telhado(S, K); else plano(S, K); K.piso({ tile: 'tabua-chao' }); fila(S, K, A.est, 1.12, 0.86); historia(S, K, A, A.yB - 0.06, ['casa', 'mesnada', 'navios', 'partida'], ['fundo', 'esq', 'dir']); pecas(S, K); K.fachos(); }

  // the god's house: the posts to the purlins of a steep roof, tied across; the altar with its bowl and the oath ring; behind it the one who stands in the gate the stag gnaws,
  // under the tree of the two harts; the great beasts between the staves of the two sides
  function nave(S, K) {
    const W = S.W / 2, D = S.D / 2, Te = S.telhado, H = S.H, im = S.itens.find(q => q.kind === 'idolo'), al = S.itens.find(q => q.kind === 'altar'), pt = S.itens.filter(q => q.kind === 'solido'), zs = [...new Set(pt.map(q => Math.round(q.z * 100) / 100))].sort((a, b) => a - b), xp = pt.length ? Math.abs(pt[0].x) : W * 0.5;
    const A = paredes(S, K, H, { pinho: 1, claro: 1, est: { dir: zs, esq: zs.map(z => -z), fundo: H > 5 ? [-2.12, 2.12] : [-W + 0.72, W - 0.72], frente: [] } }); K.piso({ tile: 'tabua-chao', cor: [2, 1.95, 1.9] }); const P = { tile: 'tabua-teto', cor: [1.25, 1.2, 1.15] };
    // (the roof: its boards, its rafters, a purlin on each row of posts and one over it; at each pair the tie, its king post, the two braces crossed under the ridge)
    if (Te) { const y = x => Te.y(x, 0), dn = 0.13; K.aguas({ tile: 'tabua-teto', empena: 'tabua-teto', cor: LAVA, desce: dn }); K.caibros(Object.assign({ desce: dn, passo: 1.05, sec: [0.12, 0.18], trimCume: 'frechal', secCume: [0.24, 0.32] }, P)); const yt = H + 0.42;
      for (const s of [-1, 1]) { K.trave([s * xp, y(xp) - dn - 0.33, -D], [s * xp, y(xp) - dn - 0.33, D], [0.24, 0.3], { trim: 'corvos' }); const x = xp * 0.45; K.trave([s * x, y(x) - dn - 0.28, -D], [s * x, y(x) - dn - 0.28, D], [0.16, 0.22], { trim: 'entalhe', cima: [0, 1, 0] }); }
      for (const [i, c] of pt.entries()) { poste(S, K, { x: c.x, z: c.z, it: c }, y(xp) - dn - 0.48, i, 1.08, PINT); }
      for (const z of zs) { K.trave([-W, yt, z], [W, yt, z], [0.2, 0.32], { trim: 'frechal' }); K.trave([0, yt + 0.16, z], [0, Te.cume - dn - 0.45, z], [0.18, 0.18], Object.assign({ pontas: 1 }, P)); for (const s of [-1, 1]) { const x1 = xp * 0.94, x0 = xp * 0.42; K.trave([s * x1, yt + 0.14, z + s * 0.1], [-s * x0, y(x0) - dn - 0.2, z + s * 0.1], [0.1, 0.16], { trim: 'batente' }); }
        for (const s of [-1, 1]) K.modelo('cabeca-dragao', { p: [s * (xp + (H > 5 ? 0.32 : 0.30)), yt - 0.02, z], ry: s * Math.PI / 2, k: 0.55 }); } } else plano(S, K);
    const eixo = (z, a, b) => { if (al && S.tem('la')) { K.piso({ tile: 'la', r: [-a, z, a, b], y: 0.019 }); K.cercadura('degrau', { r: [-a, z, a, b], w: 0.1, y: 0.021 }); } }; eixo((al ? al.z + al.d / 2 : 0) + 0.45, 0.55, D - 0.35);
    // (the shrine)
    const FD = S.lados.fundo, ok = paredeDe(S, 'fundo') && !FD.vaos.length, x = im ? im.x : 0; if (ok) { const k = Math.min(1.12, (A.yB - 0.1) / 3.8); K.modelo('portal-cervo', { p: em(FD, x, 0.012, 0.03), ry: giro(FD), k: [k, k, 0.9], corte: 'olho', cor: [1.9, 1.8, 1.65] }); K.superficie({ tile: 'prancha', cor: [2.5, 1.25, 1.2], nu: 2, nv: 2, f: (a, b) => em(FD, x + (a - 0.5) * 1.9 * k, 0.03 + b * 3.0 * k, 0.026), sh: (a, b) => 0.55 + 0.45 * b });
      const y0 = Te ? A.yB + 0.85 : 9, e = Math.min(1, (W - 0.5) / 4.6, Te ? (Te.cume - y0 - 0.9) / 4.92 : 0); if (e > 0.3) K.modelo('empena-cervos', { p: em(FD, 0, y0, 0.03), ry: giro(FD), k: [e, e, 1], corte: 'olho', cor: [1.4, 1.32, 1.2] }); for (const s of [-1, 1]) K.modelo('poste-alto', { p: em(FD, x + s * Math.min(W - 0.3, 1.96 * k + 0.12), 0.012, 0), ry: giro(FD), cor: [1.25, 1.18, 1.08], corte: 'olho' }); }
    if (al) { const c = (a, y, b, q) => caixa(K, al, [-al.w / 2 + a, y, -al.d / 2 + a, al.w / 2 - a, b, al.d / 2 - a], q), h = al.h; K.toma(al); c(0, 0.012, 0.13, { trim: 'soleira', topo: 'prancha' }); c(0.05, 0.13, h - 0.42, { tile: 'prancha', cor: [3.2, 1.7, 1.5] }); c(0.03, 0.17, 0.57 < h - 0.1 ? 0.57 : h - 0.1, { trim: 'entalhe' }); c(0.05, 0.57, h - 0.09, { tile: 'prancha', cor: [3.2, 1.7, 1.5] }); c(0, h - 0.1, h, { trim: 'degrau', topo: 'tabua-chao', base: 'prancha' });
      const o = S.precioso === 'tinta' ? '#6b4a30' : S.precioso === 'bronze' ? '#a06a36' : '#c9983f'; K.torno([[0.09, 0], [0.06, 0.02], [0.14, 0.05], [0.19, 0.1], [0.17, 0.1], [0.03, 0.045]], { p: noMovel(al, 0, h, 0), tile: 'prancha', cor: o, n: 24 }); const an = Array.from({ length: 11 }, (_, i) => { const t = i / 10 * Math.PI * 2; return [0.075 + 0.012 * Math.cos(t), 0.013 + 0.012 * Math.sin(t)]; }); K.torno(an, { p: noMovel(al, 0.4, h, 0.12), tile: 'prancha', cor: o, n: 24 }); }
    // (between the staves: by turns a length of the story and the great beast; the shields of those who swore here by the door)
    historia(S, K, A, Math.min(A.yB - 0.06, 3.4), ['arvore', 'caca', 'casa', 'frota'], ['dir', 'esq']); if (H > 5) for (const k of ['dir', 'esq']) for (const [a, b] of baias(S, K, k, A.est, 3.6, A.yB - 0.05, 1.5)) { const w = Math.min(b - a - 0.3, (A.yB - 3.75) * 1.5, 2.6); if (w > 1.2) bicho(S, K, k, (a + b) / 2, 3.66, w); }
    fila(S, K, { frente: [] }, 1.7, 0.86, { lados: ['frente'] }); pecas(S, K); K.fachos();
  }
  nave.aberta = true; // (its roof is the shell's own, open over it: Sa.telhado)

  // the night of feast (§9, D-1084): the boards on their trestles and the long benches the world has set up in the hall, a checked cloth over each bench. Without them, nothing
  const emFesta = S => S.itens.some(q => q.kind === 'mesa-cavalete' && q.d > 0.3);
  // what serves the feast, empty (D-1094): the cauldron drawn up on its chain over the third of the fire nearest the door — from a pole laid across the ties —; behind the lords, on the dais's back strip, the horns' rack and two pails
  function serve(S, K, e) {
    if (!emFesta(S) || !K.tem('modelo', 'caldeirao')) return; const f = S.itens.find(q => q.kind === 'fogo-comprido'), t = S.itens.find(q => q.as === 'trono');
    if (f && S.tem('ferro')) { const c = Math.abs(Math.sin(f.ry)) > 0.5, lz = (c ? f.w : f.d) / 2, z = f.z + lz * 0.55, y = 2.72, tr = S.telhado ? S.colunas.map(q => q.z) : [], a = Math.max(-S.D / 2, ...tr.filter(q => q < z)), b = Math.min(S.D / 2, ...tr.filter(q => q > z)), y1 = S.telhado ? 4.96 : S.H - 0.12; K.trave([f.x, y1, a], [f.x, y1, b], [0.13, 0.13], { tile: 'tabua-teto', cor: [1.1, 1.0, 0.9] });
      K.modelo('caldeirao', { p: [f.x, y, z], ry: 0.4 }); const topo = y + 0.915, n = Math.ceil((y1 - topo) / 1.0); for (let i = 0; i < n; i++) K.modelo('corrente', { p: [f.x, topo + (y1 - topo) * i / n, z], ry: 0.4, k: [1, (y1 - topo) / n, 1] }); }
    if (e && t) { let feito = 0; const F = S.lados.fundo, luz = S.itens.filter(q => q !== t && !/^estrado|^mesa|^banco/.test(q.kind) && q.z < -S.D / 2 + 0.8).map(q => [q.x - q.w / 2 - 0.05, q.x + q.w / 2 + 0.05]); for (const s of [1, -1]) {
      let q = null; const [x0, x1] = s > 0 ? [t.x + 1.4, e.x1 - 0.05] : [e.x0 + 0.05, t.x - 1.4]; for (const r of livres(S, K, 'fundo', 0.1, 1.5)) for (const v of luz.reduce((rs, l) => rs.flatMap(w => [[w[0], Math.min(w[1], l[0])], [Math.max(w[0], l[1]), w[1]]]), [[Math.max(r[0], x0), Math.min(r[1], x1)]])) if (!q || v[1] - v[0] > q[1] - q[0]) q = v; // (the longest stretch of the strip with no door and no lamp)
      if (!q || q[1] - q[0] < 0.4) continue; const u = (q[0] + q[1]) / 2, p = x => em(F, x, e.h + 0.012, 0.25); if (q[1] - q[0] < 1.0) K.modelo('balde', { p: p(u), ry: 0.6 * s }); else if (feito++) { for (const o of [-0.22, 0.24]) K.modelo('balde', { p: p(u + o), ry: 0.5 + o * 3 }); } else K.modelo('porta-cornos', { p: p(u) }); } }
  }
  function festa(S, K) {
    for (const it of S.itens) if (it.kind === 'mesa-cavalete') { if (it.d < 0.3) K.item(it, 'mesa-cavalete-guardada'); else K.item(it, 'mesa-cavalete', { k: [Math.min(1, it.w / 3), 1, Math.min(1, it.d / 0.79)] }); }
    if (emFesta(S) && S.tem('la')) for (const it of S.itens) if ((it.kind === 'banco' || it.kind === 'banco-corte') && it.w > 2) forra(S, K, it); else if (it.kind === 'mesa-cavalete' && it.d > 0.3) caminho(S, K, it);
  }
  // (the way along a cloth that falls over two edges q deep, 2w apart: its creases on the edges themselves — of n strips, c in each fall)
  const vinco = (t, n, c, w, q) => { const i = t * n; return i < c ? q * i / c : i > n - c ? q + w * 2 + q * (i - n + c) / c : q + w * 2 * (i - c) / (n - c * 2); };
  // (the banded wool down the middle of a feast's table: a hand from each edge, its two ends hanging, a little uneven — its blue and white band along the middle, a light on the dark boards)
  function caminho(S, K, it) {
    const w = it.w / 2 + 0.014, d = Math.min(0.2, it.d / 2 - 0.13), q = 0.26, T = w * 2 + q * 2, n = Math.round(w * 20) + 10, h = it.h + 0.02, f0 = sorte(S, Math.round(it.x * 10 + it.z * 100) + 3) * 6;
    K.superficie({ tile: 'la', cor: [1.75, 1.7, 1.55], dupla: 1, corte: 'trama', nu: n, nv: 6, f: (a, b) => { const s = vinco(a, n, 5, w, q), l = s < q ? -1 : 1, c = s < q ? q - s : Math.max(0, s - q - w * 2), x = Math.max(-w, Math.min(w, s - q - w)); return noMovel(it, x + l * (0.012 + 0.01 * Math.sin(b * 9 + f0)) * c / q, h - c * (1 + 0.05 * Math.sin(b * 5 + f0)) + (c ? 0 : 0.002 * Math.sin(s * 5 + b * 3 + f0)), (b * 2 - 1) * d + 0.008 * Math.sin(s * 2.3 + f0)); }, uv: (a, b) => [a * T / 1.2, (0.074 + (b * 2 - 1) * d) / 1.2], sh: (a, b) => { const s = a * T; return s < q || s > T - q ? 0.8 + 0.1 * Math.sin(b * 9 + f0) : 1; } });
  }
  trono.quer = (p, m) => { const n = p.items.filter(q => q.room === m.id && q.kind === 'mesa-cavalete' && q.d > 0.3).length; return n ? { grupo: 'corte', sinal: 'festa' + n } : null; };
  // (a cloth over a bench: laid on its seat, its two falls a hand long, a little uneven)
  function forra(S, K, it, tile) { const w = it.w / 2 - 0.09, d = it.d / 2 + 0.008, h = it.h + 0.021, q = 0.14, f0 = sorte(S, Math.round(it.x * 10 + it.z * 100)) * 6, T = d * 2 + q * 2; K.superficie({ tile: tile || (K.tem('tile', 'trama') ? 'trama' : 'la'), dupla: 1, corte: 'trama', nu: Math.max(8, Math.round(w * 10)), nv: 9, f: (a, b) => { const s = vinco(b, 9, 3, d, q) - q, e = 0.006 * Math.sin(a * w * 24 + f0), cai = s < 0 ? -s : s > d * 2 ? s - d * 2 : 0, z = s < 0 ? d + e * (cai / q) : s > d * 2 ? -d - e * (cai / q) : d - s; return noMovel(it, (a * 2 - 1) * w, h - cai * (1 + 0.1 * Math.sin(a * w * 9 + f0)), z); }, uv: tile ? undefined : (a, b) => [(a * 2 - 1) * w / 0.64 + 0.5, b * T / 0.32], sh: (a, b) => { const s = b * T; return s < q || s > T - q ? 0.82 + 0.1 * Math.sin(a * w * 24 + f0) : 1; } }); }

  // (the workshop's bench, for the people's lived rooms: js/sala-nordico-corte.js)
  Sa.oficina = Sa.oficina || {}; Sa.oficina.nordico = Object.assign(Sa.oficina.nordico || {}, { sala: { LADOS, paredeDe, em, giro, MP, MJ, R0, CLARO, FESTA, livres, rit, baias, paredes, estaca, pano, escudo, fila, historia, bicho, pelego, poste, PECAS, caixa, noMovel, leito, arcaz, tabuleiro, jarros, pecas, telhado, plano, inteiro, festa, forra, caminho, arco, sorte } });
  Sa.estilo('nordico', { nave, trono, conselho, audiencia, vestibulo });
})(window.G);
