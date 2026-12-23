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
//  pillars, the prow of a ship. The contract and the art direction: planos/vitrine.md.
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

  // the walls of a storey h high: the sill of stone, the tarred planks, the carved band over the windows, the wall-plate under the roof; and, bay by
  // bay, the half-round staves the planks are let into, carved with the running vine
  function paredes(S, K, h, o) {
    o = o || {}; const alto = h > 6, yF = h - 0.36, yB = alto ? 3.42 : yF - 0.42; // (a hall two storeys high keeps the low wall's order to a man's reach, and goes on over it in pine)
    for (const k of LADOS) if (paredeDe(S, k)) for (const v of K.vaos(k)) if (v.tipo === 'janela') K.moldura(k, v, { trim: 'batente', w: MJ, sai: 0.07 }); else K.moldura(k, v, { trim: 'batente', w: MP, sai: 0.085 });
    // (the hall is tarred; a small room is boarded in pale pine over a tarred dado, a carved rail between: what two windows and a few flames can light)
    const T = { tile: 'prancha', sai: 0.02, cor: [1.22, 1.16, 1.08] }, PI = { tile: 'tabua-teto', sai: 0.02, cor: [1.22, 1.13, 1.0] }, yR = 0.92; K.pedra(o.pinho ? PI : T); K.linha('soleira', { y: 0, sai: 0.07 });
    for (const k of LADOS) if (paredeDe(S, k)) if (o.pinho) { K.parede(k, Object.assign({ de: 0.29, ate: yR + 0.02 }, o.pinho > 1 ? PI : T)); K.parede(k, Object.assign({ de: yR + 0.28, ate: h }, PI)); } else { K.parede(k, Object.assign({ de: 0.29, ate: alto ? 4.22 : h }, T)); if (alto) K.parede(k, Object.assign({ de: 4.2, ate: h }, PI)); }
    if (o.pinho) K.linha('entalhe', { y: yR, h: 0.3, sai: 0.05 });
    if (alto) { K.linha('frechal', { y: 3.84, sai: 0.1 }); K.linha('entalhe', { y: yF - 0.42, h: 0.4, sai: 0.06 }); }
    K.linha(o.faixa || 'entalhe', { y: yB, h: 0.4, sai: 0.06 }); K.linha('frechal', { y: yF, sai: 0.13 });
    const est = {}; for (const k of LADOS) if (paredeDe(S, k)) { est[k] = []; const L = S.lados[k].len / 2, us = o.est && o.est[k] ? o.est[k] : rit(L * 2, 2.35); for (const u of us) if (Math.abs(u) < L - 0.05 && livres(S, K, k, 0.3, yB).some(q => u - R0 > q[0] - 0.01 && u + R0 < q[1] + 0.01)) { estaca(S, K, k, u, o.pinho ? yR + 0.3 : 0.29, yB); est[k].push(u); } }
    return { yF, yB, est };
  }
  const R0 = 0.115, rit = (L, passo) => { const n = Math.max(1, Math.round(L / passo)); return Array.from({ length: n - 1 }, (_, i) => -L / 2 + L * (i + 1) / n); };
  function estaca(S, K, k, u, y0, y1) { const T = G.Nobre3D.trim(S.povo, 'batente'), F = S.lados[k]; if (!T) return; const f0 = S.dado(Math.round(u * 10) + 41); K.superficie({ trim: 'batente', nu: 6, nv: 5, f: (a, b) => em(F, u - Math.cos(a * Math.PI) * R0, y0 + (y1 - y0) * b, 0.018 + Math.sin(a * Math.PI) * 0.068), uv: (a, b) => [f0 + (y1 - y0) * b / T.len, T.v[0] + (T.v[1] - T.v[0]) * (0.02 + 0.96 * a)], sh: (a, b) => 0.72 + 0.28 * Math.sin(a * Math.PI) - 0.2 * Math.exp(-b * 12) }); }
  // a length of the woven story, from x0 to x1 of its picture [m], hung on a side by its middle u, its head at y, k times its size: its folds a finger deep, its rod over it
  function pano(S, K, k, nome, x0, x1, u, y, e) {
    const T = G.Nobre3D.trim(S.povo, nome), F = S.lados[k]; if (!T || !paredeDe(S, k)) return; const L = (x1 - x0) * e, h = T.h * e, f0 = S.dado(Math.round(x0 * 10) + 3) * 6; const f = (a, b) => 0.108 + 0.011 * Math.sin(a * L * 5.2 + f0) * (1.05 - b) + 0.004 * Math.sin(a * L * 11 + f0 * 2);
    K.superficie({ trim: nome, dupla: 1, nu: Math.ceil(L * 9), nv: 3, f: (a, b) => em(F, u + (a - 0.5) * L, y - h + b * h, f(a, b)), uv: (a, b) => [(x0 + a * (x1 - x0)) / T.len, T.v[0] + (T.v[1] - T.v[0]) * (0.004 + 0.992 * b)], sh: (a, b) => 0.88 + 0.12 * Math.sin(a * L * 5.2 + f0) * (1 - b) });
    const p = q => em(F, u + q * (L / 2 + 0.1), y - 0.015, 0.105); K.trave(p(-1), p(1), [0.045, 0.045], { trim: 'cordao', cor: '#8a7a66' });
  }
  // (a shield on a wall, its boss flatter where a body passes — law 1)
  function escudo(S, K, k, u, y, d, n, z) { const F = S.lados[k]; K.modelo('escudo-' + (1 + n % 4), { p: em(F, u, y, 0.022 + (z || 0)), ry: giro(F), k: [d / 0.9, d / 0.9, y - d / 2 < 2.4 ? 0.5 : d / 0.9], corte: 'olho', cor: '#d6cdbf' }); }
  // the war band's shields as on a ship's side: in every bay between two staves a row, each lapped over the next, two by two of a colour
  function fila(S, K, est, y, d, o) { o = o || {}; let n = 0; const passo = d * 0.74; for (const k of o.lados || LADOS) if (paredeDe(S, k)) { let B = livres(S, K, k, y - d / 2, y + d / 2); for (const u of est[k] || []) B = B.flatMap(([a, b]) => [[a, Math.min(b, u - R0)], [Math.max(a, u + R0), b]]).filter(q => q[1] - q[0] > 0.02);
      for (const [a, b] of B) { if (o.fora && o.fora(k, a, b)) continue; const m = Math.floor((b - a - 0.1 - d) / passo) + 1; if (m < 1) continue; const c = n++; for (let i = 0; i < m; i++) escudo(S, K, k, (a + b) / 2 + (i - (m - 1) / 2) * passo, y, d, (i + c) % 2 ? 0 : 2, i % 2 ? 0.034 : 0); } } }

  // the sail of the lord's ship, hung from its yard behind the high seat
  function vela(S, K, x, L, y0, y1) { const z = -S.D / 2, on = (a, b) => 0.15 + 0.055 * Math.sin(Math.PI * Math.min(1, b * 1.1)) * (1 - 0.6 * Math.abs(2 * a - 1) ** 3) + 0.012 * Math.sin(a * L * 10.5) * (0.4 + 0.6 * Math.abs(2 * b - 1));
    K.superficie({ tile: 'vela', dupla: 1, nu: Math.ceil(L * 9), nv: 8, f: (a, b) => [x + (a - 0.5) * L, y0 + b * (y1 - y0) - 0.05 * Math.sin(Math.PI * a) * (1 - b), z + on(a, b)], uv: (a, b) => [(a - 0.5) * L / 2.4 + 0.0625, b * (y1 - y0) / 2.4], sh: (a, b) => 0.9 + 0.1 * Math.sin(a * L * 10.5) });
    K.trave([x - L / 2 - 0.22, y1 + 0.02, z + 0.19], [x + L / 2 + 0.22, y1 + 0.02, z + 0.19], [0.12, 0.12], { trim: 'cordao', pontas: 1 }); }
  // a hide on the floor: a beast's own outline, its hairs from the spine; k its size, ry where its head points (0: to the door)
  function pelego(S, K, x, z, ry, k, cor, y) { const c = Math.cos(ry), s = Math.sin(ry), y0 = y === undefined ? 0.017 : y; const perna = (t, a, l, w) => l * Math.exp(-((((t - a + Math.PI * 3) % (Math.PI * 2) - Math.PI) / w) ** 2)); const r = t => (0.50 + 0.26 * Math.abs(Math.sin(t)) ** 1.5 + perna(t, 0.72, 0.34, 0.17) + perna(t, Math.PI - 0.72, 0.34, 0.17) + perna(t, -0.80, 0.38, 0.17) + perna(t, Math.PI + 0.80, 0.38, 0.17) + perna(t, Math.PI / 2, 0.22, 0.24) + 0.012 * Math.sin(t * 23) + 0.009 * Math.sin(t * 41)) * k;
    K.superficie({ tile: 'pele', dupla: 1, nu: 72, nv: 4, cor, f: (a, b) => { const t = a * Math.PI * 2, q = r(t) * b, lx = Math.cos(t) * q, lz = Math.sin(t) * q; return [x + lx * c + lz * s, y0 + 0.007 * (1 - b ** 6), z - lx * s + lz * c]; }, uv: (a, b) => { const t = a * Math.PI * 2, q = r(t) * b; return [Math.cos(t) * q / 1.2, Math.sin(t) * q / 1.2]; }, sh: (a, b) => 0.75 + 0.25 * Math.min(1, (1 - b) * 5) }); }

  // a carved post at one of the plan's columns: its shafts whole, one on the other, as many as reach; what is over goes to a plain drum under the capital
  function poste(S, K, c, topo, n) {
    const y0 = 0.012, hb = 0.62, hf = 3.30, hc = 1.02, m = Math.max(1, Math.floor((topo - y0 - hb - hc) / hf + 0.02)), resto = topo - y0 - hb - hc - m * hf, k = Math.abs(resto) < 0.07 * m ? 1 + resto / (m * hf) : 1; const p = (y, ry, nome, e) => K.modelo(nome, { p: [c.x, y, c.z], ry, k: [1, e || 1, 1], cor: '#dad0c4' });
    p(y0, 0, 'coluna-base'); for (let i = 0; i < m; i++) p(y0 + hb + i * hf * k, (n + i) % 4 * Math.PI / 2, 'coluna-fuste', k); if (k === 1 && resto > 0.02) K.bloco([c.x - 0.31, topo - hc - resto, c.z - 0.31, c.x + 0.31, topo - hc, c.z + 0.31], { trim: 'frechal', faces: 'xXzZy' }); p(topo - hc, 0, 'coluna-capitel'); K.toma(c.it);
  }

  // the plan's furniture of state in the people's own shapes
  const PECAS = { trono: 'trono', 'trono-estado': 'trono', estatua: 'estatua', 'braseiro-estado': 'braseiro', lampadario: 'lampadario', 'banco-corte': 'banco-corte', 'mesa-conselho': 'mesa-conselho', 'cadeira-alta': 'cadeira-alta', 'fogo-comprido': 'lar' };
  // (a box in a piece's own frame: its middle turned with the piece)
  const caixa = (K, it, b, q) => { const c = Math.cos(it.ry), s = Math.sin(it.ry), mx = (b[0] + b[3]) / 2, mz = (b[2] + b[5]) / 2, x = it.x + mx * c + mz * s, z = it.z - mx * s + mz * c, w = (b[3] - b[0]) / 2, d = (b[5] - b[2]) / 2; K.bloco([x - w, b[1], z - d, x + w, b[4], z + d], Object.assign({ ry: it.ry }, q)); };
  const noMovel = (it, x, y, z) => { const c = Math.cos(it.ry), s = Math.sin(it.ry); return [it.x + x * c + z * s, y, it.z - x * s + z * c]; };
  // a bed as a ship's: the sides carved, a dragon at each post of its head; the fleece, the red blanket, a hide over the foot
  function leito(S, K, it) {
    const w = it.w / 2, d = it.d / 2, h = it.h; K.toma(it); for (const s of [-1, 1]) caixa(K, it, [s > 0 ? w - 0.05 : -w, 0.16, -d + 0.04, s > 0 ? w : -w + 0.05, h - 0.03, d - 0.04], { trim: 'entalhe', topo: 'prancha', faces: 'xXYy' });
    caixa(K, it, [-w + 0.03, 0.16, d - 0.06, w - 0.03, h + 0.12, d], { trim: 'entalhe', topo: 'prancha', faces: 'zZY' }); caixa(K, it, [-w + 0.03, 0.16, -d, w - 0.03, 1.0, -d + 0.06], { tile: 'prancha', faces: 'zZY' }); caixa(K, it, [-w + 0.06, h + 0.06, -d + 0.055, w - 0.06, h + 0.40, -d + 0.075], { trim: 'corvos', faces: 'Z' });
    for (const s of [-1, 1]) { const x = s * (w - 0.045); caixa(K, it, [x - 0.05, 0.012, -d - 0.005, x + 0.05, 1.12, -d + 0.095], { trim: 'frechal', topo: 'prancha' }); caixa(K, it, [x - 0.045, 0.012, d - 0.08, x + 0.045, h + 0.2, d + 0.005], { trim: 'frechal', topo: 'prancha' }); K.modelo('cabeca-dragao', { p: noMovel(it, x, 1.17, -d + 0.02), ry: it.ry, k: 0.32 }); }
    const at = (x, y, z) => noMovel(it, x, y, z), L = w - 0.055, z0 = -d + 0.07, z1 = d - 0.07, topo = (a, b, e) => h + 0.015 + e + 0.045 * Math.sin(Math.PI * Math.min(1, Math.max(0, a))) ** 0.5 + 0.006 * Math.sin(b * 9 + a * 5);
    K.superficie({ tile: 'pele', cor: [1.5, 1.48, 1.42], nu: 8, nv: 6, f: (a, b) => at((a * 2 - 1) * L, topo(a, b, 0), z0 + 0.75 * (1 - b)), corte: 'trama' }); // (the fleece at its head)
    K.superficie({ tile: 'la', nu: 10, nv: 10, f: (a, b) => at((a * 2 - 1) * L, topo(a, b, 0.012), z1 + (z0 + 0.52 - z1) * b), corte: 'trama', uv: (a, b) => [(a * 2 - 1) * L / 1.2, b * (z1 - z0 - 0.52) / 1.2 + 0.12] });
    const n = it.w > 1.2 ? 2 : 1; for (let i = 0; i < n; i++) { const cx = n > 1 ? (i - 0.5) * L : 0, lx = L / n * 0.86; K.superficie({ tile: 'la', cor: [1.1, 1.5, 2.2], nu: 10, nv: 8, corte: 'trama', f: (a, b) => { const u = a * 2 - 1, v = 1 - b * 2, e = Math.max(0, (1 - u ** 4) * (1 - v ** 4)); return at(cx + u * lx, h + 0.03 + 0.12 * e ** 0.5, z0 + 0.24 + v * 0.17); }, uv: (a, b) => [a * lx * 1.6, 0.75 + b * 0.14] }); } // (its pillows, of the blanket's black band)
    K.superficie({ tile: 'pele', cor: [0.42, 0.31, 0.24], dupla: 1, nu: 14, nv: 6, corte: 'trama', f: (a, b) => { const u = (a * 2 - 1) * 1.16, x = u * w, cai = Math.max(0, Math.abs(u) - 0.98) * w; return at(Math.sign(u) * Math.min(Math.abs(x), w + 0.012), topo(a, b, 0.032) - cai * 1.3, d * 0.86 - (0.62 + 0.05 * Math.sin(a * 13)) * b); } }); // (the hide over the foot)
  }
  // a chest: its sides carved, iron straps round it, a lid of one plank with the ravens on its edge
  function arcaz(S, K, it) {
    const w = it.w / 2, d = it.d / 2, h = it.h, lz = it.d > it.w, e = 0.02; K.toma(it); caixa(K, it, [-w + e, 0.07, -d + e, w - e, h - 0.13, d - e], { trim: 'entalhe', faces: 'xXzZ' }); caixa(K, it, [-w, h - 0.13, -d, w, h, d], { trim: 'corvos', topo: 'prancha', base: 'prancha' });
    for (const s of [-1, 1]) { const c = s * (lz ? d : w) * 0.62; caixa(K, it, lz ? [-w + 0.005, 0.03, c - 0.03, w - 0.005, h + 0.008, c + 0.03] : [c - 0.03, 0.03, -d + 0.005, c + 0.03, h + 0.008, d - 0.005], { tile: 'prancha', topo: 'prancha', cor: '#4a4642' }); caixa(K, it, lz ? [-w, 0.012, s * (d - 0.09) - 0.05, w, 0.08, s * (d - 0.09) + 0.05] : [s * (w - 0.09) - 0.05, 0.012, -d, s * (w - 0.09) + 0.05, 0.08, d], { tile: 'prancha' }); }
  }
  // a board on two carved trestles (the scribes', the feast's), its height the plan's: what the world lays on it lies on it
  function tabuleiro(S, K, it, runner) {
    const w = it.w / 2, d = it.d / 2, h = it.h, lz = it.d > it.w; K.toma(it); caixa(K, it, [-w, h - 0.055, -d, w, h, d], { trim: 'degrau', topo: 'tabua-chao', base: 'prancha' }); const L = (lz ? d : w) - 0.14, l = (lz ? w : d) - 0.07;
    for (const s of [-1, 1]) { caixa(K, it, lz ? [-l, 0.06, s * L - 0.035, l, h - 0.05, s * L + 0.035] : [s * L - 0.035, 0.06, -l, s * L + 0.035, h - 0.05, l], { trim: 'entalhe' }); caixa(K, it, lz ? [-l - 0.03, 0.012, s * L - 0.06, l + 0.03, 0.075, s * L + 0.06] : [s * L - 0.06, 0.012, -l - 0.03, s * L + 0.06, 0.075, l + 0.03], { tile: 'prancha' }); }
    caixa(K, it, lz ? [-0.035, 0.2, -L, 0.035, 0.32, L] : [-L, 0.2, -0.035, L, 0.32, 0.035], { trim: 'batente' });
  }
  const pecas = (S, K) => { for (const it of S.itens) { if (PECAS[it.kind]) K.item(it, PECAS[it.kind]); else if (/^cama/.test(it.kind)) leito(S, K, it); else if (it.kind === 'arca' || it.kind === 'cofre') arcaz(S, K, it); else if (it.kind === 'mesa' || it.kind === 'mesa-escriba') tabuleiro(S, K, it); } };
  // the dais on the plan's own steps: a braid on each riser, boards on its treads
  function estrado(S, K) {
    const e = S.itens.find(q => q.kind === 'estrado-trono'); if (!e) return null; const n = 3, h = e.h / n, p = 0.3, x0 = e.x - e.w / 2, x1 = e.x + e.w / 2, z0 = e.z - e.d / 2, z1 = e.z + e.d / 2; K.toma(e);
    for (let k = 0; k < n; k++) { const zf = z1 - p * k; K.bloco([x0, h * k + 0.01, k === n - 1 ? z0 : zf - p - 0.02, x1, h * (k + 1) + 0.012, zf], { trim: 'degrau', topo: 'tabua-chao', faces: 'xXZY', corte: 'trama' }); }
    K.bloco([x0 + 0.002, 0.01, z0, x1 - 0.002, h * (n - 1) + 0.02, z1 - p * (n - 1)], { trim: 'degrau', faces: 'xX', corte: 'trama' }); return { x0, x1, z0, z1, h: e.h };
  }

  // the roof over the hall: the boards on their rafters, the purlins on the posts, a truss over each pair of rows, the lantern
  function telhado(S, K) {
    const Te = S.telhado, D = S.D / 2, W = S.W / 2, cs = S.colunas; K.aguas({ tile: 'tabua-teto', empena: 'prancha', cor: CLARO }); K.caibros({ tile: 'tabua-teto', cor: '#c9ae94', passo: 1.15, sec: [0.13, 0.2], trimCume: 'frechal', secCume: [0.26, 0.34] });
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
  function passadeira(S, K, t, e, w) { const p = 0.3, h = e.h / 3, g = 0.022, P = [[e.h + g, t.z + 0.5], [e.h + g, e.z1 - 2 * p + 0.012], [2 * h + g, e.z1 - 2 * p + 0.022], [2 * h + g, e.z1 - p + 0.012], [h + g, e.z1 - p + 0.022], [h + g, e.z1 + 0.012], [g, e.z1 + 0.022], [g, e.z1 + 0.75]]; const C = [0]; for (let i = 1; i < P.length; i++) C.push(C[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); const T = C[C.length - 1];
    for (let i = 1; i < P.length; i++) { const a = P[i - 1], b = P[i]; K.superficie({ tile: 'la', dupla: 1, nu: 4, nv: 2, f: (u, v) => [t.x + (u - 0.5) * w, b[0] + (a[0] - b[0]) * v, b[1] + (a[1] - b[1]) * v], uv: (u, v) => [((T - C[i]) + (C[i] - C[i - 1]) * v) / 1.2, Math.abs(u - 0.5) * w / 1.2 + 0.546], sh: () => (i % 2 ? 1 : 0.8) }); } }

  function trono(S, K) {
    const D = S.D / 2, W = S.W / 2, e = estrado(S, K), t = S.itens.find(q => q.as === 'trono'), zs = [...new Set(S.colunas.map(c => c.z))].filter(z => Math.abs(z) < D - 0.8), xs = [...new Set(S.colunas.map(c => Math.round(c.x * 100) / 100))]; const X = W - 0.2;
    const nave = xs.length ? xs.concat(xs.map(x => Math.sign(x) * (Math.abs(x) + W) / 2)) : rit(S.W, 2.6); const A = paredes(S, K, S.H, zs.length ? { est: { fundo: nave, frente: nave.map(x => -x), dir: zs, esq: zs.map(z => -z) } } : {}); if (S.telhado) telhado(S, K); else plano(S, K);
    K.piso({ tile: 'tabua-chao' });
    // (behind the high seat the sail, the prow out of it, the two pillars at its sides)
    const meio = t && e && Math.abs(t.x) < 0.3; if (meio) { vela(S, K, t.x, 4.7, e.h + 0.02, S.H - 0.1); K.modelo('proa', { p: [t.x, e.h, -D + 0.05], k: [1.12, 1.1, 1.05], cor: [2.5, 2.2, 1.8] }); for (const s of [-1, 1]) K.modelo('poste-alto', { p: [t.x + s * 1.12, e.h + 0.012, -D + 0.26], ry: -s * 0.12 }); passadeira(S, K, t, e, 1.2); }
    fila(S, K, A.est, 1.12, 0.86, { fora: (k, a, b) => meio && k === 'fundo' && a < 2.4 && b > -2.4 });
    const y = 3.0, poe = (k, L) => livres(S, K, k, 2.05, 3.05).filter(q => q[1] - q[0] > (L || 1.4)); const P = [['tapete-longo', 2.40, 5.47], ['tapete-longo-2', 0, 3.35], ['tapete-longo', 5.47, 8.0], ['tapete-longo-2', 5.05, 8.0], ['tapete-longo', 0, 2.42]]; let n = 0;
    for (const k of ['dir', 'esq', 'frente']) if (paredeDe(S, k)) for (const [a, b] of poe(k)) { const L = b - a - 0.24; if (L > 5.5 && L < 9) { const e1 = Math.min(1.08, L / 8); pano(S, K, k, k === 'dir' ? 'tapete-longo-2' : 'tapete-longo', 0, 8, (a + b) / 2, y, e1); continue; } let q = P[n++ % P.length]; const e1 = Math.min(1.08, L / (q[2] - q[1])); if (e1 > 0.6) pano(S, K, k, q[0], q[1], q[2], (a + b) / 2, y, e1); else pano(S, K, k, 'tapete-longo-2', 5.05, 5.05 + L / 1.05, (a + b) / 2, y, 1.05); }
    // (the hides before the high seat and by the fire; the rushes in the aisles, inside a sill of oak)
    if (meio) { pelego(S, K, t.x - 1.95, e.z1 + 1.35, 0.55, 1.22, [0.30, 0.22, 0.17]); pelego(S, K, t.x + 1.95, e.z1 + 1.4, -0.6, 1.15, [1.5, 1.5, 1.55]); }
    const f = S.itens.find(q => q.kind === 'fogo-comprido'); if (f) { const lx = Math.abs(Math.sin(f.ry)) > 0.5 ? f.d / 2 : f.w / 2, lz = Math.abs(Math.sin(f.ry)) > 0.5 ? f.w / 2 : f.d / 2, m = 0.36; K.cercadura('soleira', { r: [f.x - lx - m, f.z - lz - m, f.x + lx + m, f.z + lz + m], w: m + 0.03, y: 0.022 }); }
    // (the great door's own jambs: the row of windows over it leaves its frame no width)
    if (paredeDe(S, 'frente')) for (const v of K.vaos('frente')) if (v.tipo !== 'janela' && v.u1 - v.u0 > 1.5 && Math.min(...K.vaos('frente').filter(q => q !== v && q.y0 > 1).map(q => q.y0), 9) < v.y1 + 0.3) for (const s of [-1, 1]) estaca(S, K, 'frente', s < 0 ? v.u0 - R0 - 0.02 : v.u1 + R0 + 0.02, 0.02, v.y1 - 0.12);
    if (xs.length) for (const s of [-1, 1]) { const a = Math.max(...xs) + 0.42, b = W - 0.1, r = s < 0 ? [-b, -D + 0.1, -a, D - 0.1] : [a, -D + 0.1, b, D - 0.1]; K.piso({ tile: 'junco', r, y: 0.018, cor: '#cfc4ad' }); K.cercadura('degrau', { r, w: 0.12, y: 0.02 }); }
    pecas(S, K); K.fachos(); void X;
  }
  // (a flat ceiling: the boards on carved beams)
  function plano(S, K, o) { o = o || {}; K.teto({ tile: 'tabua-teto', cor: o.cor || CLARO }); K.vigas({ eixo: S.W < S.D ? 'x' : 'z', passo: o.passo || 1.2, sec: [0.2, 0.24], trim: 'frechal' }); for (const [i, c] of S.colunas.entries()) poste(S, K, c, S.H - 0.27, i); }

  // the woven story round a room under its band, a different part of it on every free wall wide enough
  const CENAS = { navios: ['tapete-longo', 2.40, 5.47], mesnada: ['tapete-longo', 5.47, 8.0], casa: ['tapete-longo', 0, 2.42], arvore: ['tapete-longo-2', 2.17, 4.75], caca: ['tapete-longo-2', 0, 3.35], bardo: ['tapete-longo-2', 5.05, 8.0] };
  function historia(S, K, y, cenas, lados) { let n = 0; for (const k of lados || LADOS) if (paredeDe(S, k)) for (const [a, b] of livres(S, K, k, y - 0.95, y + 0.05)) { const L = b - a - 0.24; if (L < 1.4) continue; if (L > 5.5) { const c = CENAS[cenas[n++ % cenas.length]][0], e = Math.min(1.08, L / 8); pano(S, K, k, c, 0, 8, (a + b) / 2, y, e); continue; }
    let [nome, x0, x1] = CENAS[cenas[n++ % cenas.length]]; let e = L / (x1 - x0); if (e < 0.66) { const m = (x0 + x1) / 2; x0 = m - L / 2; x1 = m + L / 2; e = 1; } pano(S, K, k, nome, x0, x1, (a + b) / 2, y, Math.min(1.08, e)); } }
  // (a picture of the great beast on a wall, w wide, its middle at u, its foot at y — where nothing opens)
  function bicho(S, K, k, u, y, w) { const h = w * 1.6 / 2.4, F = S.lados[k]; if (!paredeDe(S, k)) return false; u = Math.max(-F.len / 2 + w / 2 + 0.06, Math.min(F.len / 2 - w / 2 - 0.06, u)); if (F.vaos.some(v => v.u1 + MP > u - w / 2 && v.u0 - MP < u + w / 2 && v.y0 - MJ < y + h && v.y1 + MP > y)) return false; return K.parede(k, { mural: 'grande-bicho', u0: u - w / 2, u1: u + w / 2, de: y, ate: y + h, sai: 0.06 }); }
  const inteiro = (S, m) => [-S.W / 2 + m, -S.D / 2 + m, S.W / 2 - m, S.D / 2 - m];

  // the council: the ravens round it, who hear everything; behind the head of the table the great beast; rushes under the feet, a bear's hide at the head
  // (under each window of the long sides, between the rail and its frame: what hangs there)
  function sobJanela(S, K, poe) { for (const k of ['dir', 'esq']) if (paredeDe(S, k)) for (const v of K.vaos(k)) if (v.tipo === 'janela') poe(k, (v.u0 + v.u1) / 2); }
  function conselho(S, K) {
    const A = paredes(S, K, S.H, { faixa: 'corvos', pinho: 1 }); if (S.telhado) telhado(S, K); else plano(S, K, { passo: 1.05 }); K.piso({ tile: 'tabua-chao' }); const r = inteiro(S, 0.34); K.piso({ tile: 'junco', r, y: 0.018, cor: '#cfc4ad' }); K.cercadura('degrau', { r, w: 0.13, y: 0.02 });
    const m = S.itens.find(q => q.kind === 'mesa-conselho'), cab = S.itens.filter(q => q.kind === 'cadeira-alta').sort((a, b) => a.z - b.z)[0]; const b = bicho(S, K, 'fundo', cab ? cab.x : 0, 0.62, Math.min(2.4, S.W - 1.2)); if (!b) bicho(S, K, 'frente', 0, 0.9, Math.min(2.4, S.W - 1));
    if (cab) pelego(S, K, cab.x - 0.2, cab.z + 0.05, 0.1, 0.92, [0.30, 0.22, 0.17], 0.026); void m;
    historia(S, K, 2.98, ['navios', 'mesnada', 'bardo'], ['dir', 'esq']); fila(S, K, A.est, 1.95, 0.9, { lados: ['frente'] }); sobJanela(S, K, (k, u) => { for (const s of [-1, 1]) if (livres(S, K, k, 1.3, 2.1).some(q => q[0] < u + s * 0.34 - 0.42 && q[1] > u + s * 0.34 + 0.42)) escudo(S, K, k, u + s * 0.34, 1.72, 0.8, s > 0 ? 2 : 0, s > 0 ? 0.02 : 0); }); pecas(S, K); K.fachos();
  }
  // the lord's own room: the bed as a ship, the great tree with the deer over it, hides on the boards; no shield, no weapon
  function aposento(S, K) {
    paredes(S, K, S.H, { faixa: 'corvos', pinho: 2 }); if (S.telhado) telhado(S, K); else plano(S, K, { passo: 1.3 }); K.piso({ tile: 'tabua-chao', cor: [1.35, 1.32, 1.26] }); historia(S, K, 2.98, ['arvore', 'caca', 'casa'], ['esq', 'dir']); sobJanela(S, K, (k, u) => bicho(S, K, k, u, 1.24, 1.44));
    const F = S.lados.frente; if (paredeDe(S, 'frente') && !F.vaos.length) { const L = Math.min(2.4, F.len - 0.9), y1 = 2.98, y0 = 0.95; K.superficie({ tile: 'la', dupla: 1, nu: 18, nv: 4, f: (a, b) => em(F, (a - 0.5) * L, y0 + (y1 - y0) * b, 0.108 + 0.012 * Math.sin(a * L * 6) * (1.1 - b)), uv: (a, b) => [(a - 0.5) * L / 1.2, b * (y1 - y0) / 1.2 + 0.1], sh: a => 0.9 + 0.1 * Math.sin(a * L * 6) }); K.trave(em(F, -L / 2 - 0.12, y1, 0.105), em(F, L / 2 + 0.12, y1, 0.105), [0.05, 0.05], { trim: 'cordao', pontas: 1 }); }
    const r = [-0.62, -S.D / 2 + 2.6, 0.62, S.D / 2 - 1.3]; if (S.D > 6 && S.W > 2.6) { K.piso({ tile: 'la', r, y: 0.019, corte: 'olho' }); K.cercadura('degrau', { r, w: 0.1, y: 0.021 }); } const c = S.itens.find(q => q.kind === 'cama-casal'); if (c) pelego(S, K, c.x + c.w / 2 + 0.5, c.z + c.d / 2 + 0.2, 0.7, 0.95, [1.5, 1.5, 1.55], 0.026); pecas(S, K); K.fachos();
  }
  // where people wait and are heard: calm planks, the story of the ships, one row of shields; a seat, where there is one, between the two pillars
  function audiencia(S, K) {
    const A = paredes(S, K, S.H), e = estrado(S, K), t = S.itens.find(q => q.as === 'trono'); if (S.telhado) telhado(S, K); else plano(S, K); K.piso({ tile: 'tabua-chao' }); if (t && e) { for (const s of [-1, 1]) K.modelo('poste-alto', { p: [t.x + s * 1.12, e.h + 0.012, -S.D / 2 + 0.26], ry: -s * 0.12 }); passadeira(S, K, t, e, 1.2); }
    if (t) bicho(S, K, 'fundo', t.x, (e ? e.h : 0) + 1.2, 2.1); historia(S, K, 2.98, ['navios', 'casa', 'mesnada']); if (!t) fila(S, K, A.est, 1.15, 0.86, { lados: ['frente'] }); pecas(S, K); K.fachos();
  }
  // the feast: the liveliest walls — shields all round, the bard, the wagon and the hunt over them, the ravens over all; rushes on the floor
  function banquete(S, K) {
    const A = paredes(S, K, S.H, { faixa: 'corvos' }); if (S.telhado) telhado(S, K); else plano(S, K, { passo: 1.05 }); K.piso({ tile: 'tabua-chao' }); const r = inteiro(S, 0.5); K.piso({ tile: 'junco', r, y: 0.018, cor: '#cfc4ad' }); K.cercadura('degrau', { r, w: 0.13, y: 0.02 }); fila(S, K, A.est, 1.12, 0.86); historia(S, K, 2.98, ['bardo', 'caca', 'arvore', 'navios']); pecas(S, K); K.fachos();
  }
  // the way in: the boards bare, the shields of the house at a hand's reach, one length of the story
  function vestibulo(S, K) { const A = paredes(S, K, S.H); if (S.telhado) telhado(S, K); else plano(S, K); K.piso({ tile: 'tabua-chao' }); fila(S, K, A.est, 1.12, 0.86); historia(S, K, 2.98, ['casa', 'mesnada', 'navios'], ['fundo', 'esq', 'dir']); pecas(S, K); K.fachos(); }

  Sa.estilo('nordico', { trono, conselho, audiencia, banquete, vestibulo, aposento });
})(window.G);
