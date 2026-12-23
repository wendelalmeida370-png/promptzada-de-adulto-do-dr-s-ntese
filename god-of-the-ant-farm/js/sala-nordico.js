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
  const MP = 0.26, MJ = 0.14, TORO = [[0, 0], [0.02, 0.001], [0.052, 0.018], [0.06, 0.04], [0.052, 0.062], [0.02, 0.079], [0, 0.08]]; // (the frames of a door and of a window; the rope's half round)
  // (the free runs of a side between two heights, their frames out)
  function livres(S, K, k, y0, y1) { const L = S.lados[k].len / 2; let out = [[-L, L]]; for (const v of K.vaos(k)) { const m = v.tipo === 'janela' ? MJ : MP; if (v.y1 + m < y0 || (v.y0 > 0.1 ? v.y0 - m : 0) > y1) continue; out = out.flatMap(([a, b]) => [[a, Math.min(b, v.u0 - m)], [Math.max(a, v.u1 + m), b]]).filter(q => q[1] - q[0] > 0.02); } return out; }

  // the walls of a storey h high: the sill of stone, the tarred planks, the carved band over the windows, the wall-plate under the roof; and, bay by
  // bay, the half-round staves the planks are let into, carved with the running vine
  function paredes(S, K, h, o) {
    o = o || {}; const yF = h - 0.36, yB = yF - 0.42;
    for (const k of LADOS) if (paredeDe(S, k)) for (const v of K.vaos(k)) if (v.tipo === 'janela') K.moldura(k, v, { trim: 'batente', w: MJ, sai: 0.07 }); else K.moldura(k, v, { trim: 'batente', w: MP, sai: 0.085 });
    K.pedra({ tile: 'prancha' }); K.linha('soleira', { y: 0, sai: 0.07 });
    for (const k of LADOS) if (paredeDe(S, k)) K.parede(k, { de: 0.29, ate: h, tile: 'prancha', sai: 0.02, cor: o.cor });
    K.linha(o.faixa || 'entalhe', { y: yB, h: 0.4, sai: 0.06 }); K.linha('frechal', { y: yF, sai: 0.13 });
    const est = {}; for (const k of LADOS) if (paredeDe(S, k)) { est[k] = []; const L = S.lados[k].len / 2, us = o.est && o.est[k] ? o.est[k] : rit(L * 2, 2.35); for (const u of us) if (Math.abs(u) < L - 0.05 && livres(S, K, k, 0.3, yB).some(q => u - R0 > q[0] - 0.01 && u + R0 < q[1] + 0.01)) { estaca(S, K, k, u, 0.29, yB); est[k].push(u); } }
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
  function vela(S, K, x, L, y0, y1) { const z = -S.D / 2, on = (a, b) => 0.055 + 0.055 * Math.sin(Math.PI * Math.min(1, b * 1.1)) * (1 - 0.6 * Math.abs(2 * a - 1) ** 3) + 0.012 * Math.sin(a * L * 10.5) * (0.4 + 0.6 * Math.abs(2 * b - 1));
    K.superficie({ tile: 'vela', dupla: 1, nu: Math.ceil(L * 9), nv: 8, f: (a, b) => [x + (a - 0.5) * L, y0 + b * (y1 - y0) - 0.05 * Math.sin(Math.PI * a) * (1 - b), z + on(a, b)], uv: (a, b) => [(a - 0.5) * L / 2.4 + 0.0625, b * (y1 - y0) / 2.4], sh: (a, b) => 0.9 + 0.1 * Math.sin(a * L * 10.5) });
    K.trave([x - L / 2 - 0.22, y1 + 0.02, z + 0.1], [x + L / 2 + 0.22, y1 + 0.02, z + 0.1], [0.12, 0.12], { trim: 'cordao', pontas: 1 }); }
  // a hide on the floor: a beast's own outline, its hairs from the spine; k its size, ry where its head points (0: to the door)
  function pelego(S, K, x, z, ry, k, cor, y) { const c = Math.cos(ry), s = Math.sin(ry), y0 = y === undefined ? 0.017 : y; const perna = (t, a, l, w) => l * Math.exp(-((((t - a + Math.PI * 3) % (Math.PI * 2) - Math.PI) / w) ** 2)); const r = t => (0.50 + 0.26 * Math.abs(Math.sin(t)) ** 1.5 + perna(t, 0.72, 0.34, 0.17) + perna(t, Math.PI - 0.72, 0.34, 0.17) + perna(t, -0.80, 0.38, 0.17) + perna(t, Math.PI + 0.80, 0.38, 0.17) + perna(t, Math.PI / 2, 0.22, 0.24) + 0.012 * Math.sin(t * 23) + 0.009 * Math.sin(t * 41)) * k;
    K.superficie({ tile: 'pele', dupla: 1, nu: 72, nv: 4, cor, f: (a, b) => { const t = a * Math.PI * 2, q = r(t) * b, lx = Math.cos(t) * q, lz = Math.sin(t) * q; return [x + lx * c + lz * s, y0 + 0.007 * (1 - b ** 6), z - lx * s + lz * c]; }, uv: (a, b) => { const t = a * Math.PI * 2, q = r(t) * b; return [Math.cos(t) * q / 1.2, Math.sin(t) * q / 1.2]; }, sh: (a, b) => 0.75 + 0.25 * Math.min(1, (1 - b) * 5) }); }

  // a carved post at one of the plan's columns: its shafts whole, one on the other, as many as reach; what is over goes to a plain drum under the capital
  function poste(S, K, c, topo, n) {
    const y0 = 0.012, hb = 0.62, hf = 3.30, hc = 1.02, m = Math.max(1, Math.floor((topo - y0 - hb - hc) / hf + 0.02)), resto = topo - y0 - hb - hc - m * hf, k = Math.abs(resto) < 0.07 * m ? 1 + resto / (m * hf) : 1; const p = (y, ry, nome, e) => K.modelo(nome, { p: [c.x, y, c.z], ry, k: [1, e || 1, 1], cor: '#dad0c4' });
    p(y0, 0, 'coluna-base'); for (let i = 0; i < m; i++) p(y0 + hb + i * hf * k, n * 1.9 + i * 2.4, 'coluna-fuste', k); if (k === 1 && resto > 0.02) K.bloco([c.x - 0.31, topo - hc - resto, c.z - 0.31, c.x + 0.31, topo - hc, c.z + 0.31], { trim: 'frechal', faces: 'xXzZy' }); p(topo - hc, 0, 'coluna-capitel'); K.toma(c.it);
  }

  // the plan's furniture of state in the people's own shapes
  const PECAS = { trono: 'trono', 'trono-estado': 'trono', estatua: 'estatua', 'braseiro-estado': 'braseiro', lampadario: 'lampadario', 'banco-corte': 'banco-corte', 'mesa-conselho': 'mesa-conselho', 'cadeira-alta': 'cadeira-alta', 'fogo-comprido': 'lar' };
  const pecas = (S, K) => { for (const it of S.itens) if (PECAS[it.kind]) K.item(it, PECAS[it.kind]); };
  // the dais on the plan's own steps: a braid on each riser, boards on its treads
  function estrado(S, K) {
    const e = S.itens.find(q => q.kind === 'estrado-trono'); if (!e) return null; const n = 3, h = e.h / n, p = 0.3, x0 = e.x - e.w / 2, x1 = e.x + e.w / 2, z0 = e.z - e.d / 2, z1 = e.z + e.d / 2; K.toma(e);
    for (let k = 0; k < n; k++) { const zf = z1 - p * k; K.bloco([x0, h * k + 0.01, k === n - 1 ? z0 : zf - p - 0.02, x1, h * (k + 1) + 0.012, zf], { trim: 'degrau', topo: 'tabua-chao', faces: 'xXZY', corte: 'trama' }); }
    K.bloco([x0 + 0.002, 0.01, z0, x1 - 0.002, h * (n - 1) + 0.02, z1 - p * (n - 1)], { trim: 'degrau', faces: 'xX', corte: 'trama' }); return { x0, x1, z0, z1, h: e.h };
  }

  // the roof over the hall: the boards on their rafters, the purlins on the posts, a truss over each pair of rows, the lantern
  function telhado(S, K) {
    const Te = S.telhado, D = S.D / 2, W = S.W / 2, cs = S.colunas; K.aguas({ tile: 'tabua-teto', empena: 'prancha' }); K.caibros({ tile: 'tabua-teto', cor: '#a08872', passo: 1.15, sec: [0.13, 0.2], trimCume: 'frechal', secCume: [0.26, 0.34] });
    K.lanterna({ tile: 'tabua-teto', trim: 'entalhe', sec: [0.24, 0.3], faixa: 'frechal', hFaixa: 0.34 });
    const zs = [...new Set(cs.map(c => c.z))].sort((a, b) => a - b), xs = [...new Set(cs.map(c => Math.round(c.x * 100) / 100))]; let n = 0; const alto = z => Math.min(Te.y(0, z) - 0.33, Math.abs(z) < 2.6 ? 8.26 : 4.94);
    for (const c of cs) { const t = alto(c.z); poste(S, K, c, t, n++);
      if (t < 6) K.modelo('cabeca-dragao', { p: [c.x, t - 0.49, c.z - Math.sign(c.z) * 0.3], ry: c.z < 0 ? 0 : Math.PI }); else K.modelo('cabeca-dragao', { p: [c.x - Math.sign(c.x) * 0.3, t - 0.49, c.z], ry: c.x < 0 ? Math.PI / 2 : -Math.PI / 2 }); }
    for (const z of zs) if (alto(z) > 6) K.trave([-W, alto(z) + 0.15, z], [W, alto(z) + 0.15, z], [0.26, 0.32], { trim: 'frechal' }); else K.trave([-W, 4.62, z], [W, 4.62, z], [0.22, 0.4], { trim: 'corvos' });
    for (const x of xs) K.modelo('tesoura', { p: [x, 4.94, (zs[0] + zs[zs.length - 1]) / 2], ry: Math.PI / 2 });
    // (the gables: the wall-plate goes on across them, a band at the collar's height; between, the great shields of the house)
    for (const e of [-1, 1]) { const k = e < 0 ? 'esq' : 'dir', F = S.lados[k], larg = y => { let a = 0; while (a < D && Te.y(0, a) > y + 0.1) a += 0.05; return a; }; for (const [y, t, h] of [[4.86, 'entalhe', 0.4], [7.3, 'corvos', 0.4]]) { const a = larg(y + h); if (a > 0.5) K.linha(t, { lados: [k], y, h, sai: 0.08, de: -a, ate: a, vaos: false }); }
      escudo(S, K, k, 0, 6.28, 1.7, e < 0 ? 0 : 2); for (const s of [-1, 1]) { escudo(S, K, k, s * 1.5, 6.0, 0.95, e < 0 ? 1 : 3); escudo(S, K, k, s * 2.5, 5.75, 0.72, e < 0 ? 2 : 1); } void F; }
  }

  // the red wool down the middle of the dais, from the seat's foot over its three steps to the floor
  function passadeira(S, K, t, e, w) { const p = 0.3, h = e.h / 3, g = 0.022, P = [[e.h + g, t.z + 0.5], [e.h + g, e.z1 - 2 * p + 0.012], [2 * h + g, e.z1 - 2 * p + 0.022], [2 * h + g, e.z1 - p + 0.012], [h + g, e.z1 - p + 0.022], [h + g, e.z1 + 0.012], [g, e.z1 + 0.022], [g, e.z1 + 0.75]]; const C = [0]; for (let i = 1; i < P.length; i++) C.push(C[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); const T = C[C.length - 1];
    for (let i = 1; i < P.length; i++) { const a = P[i - 1], b = P[i]; K.superficie({ tile: 'la', dupla: 1, nu: 2, nv: 2, f: (u, v) => [t.x + (u - 0.5) * w, b[0] + (a[0] - b[0]) * v, b[1] + (a[1] - b[1]) * v], uv: (u, v) => [((T - C[i]) + (C[i] - C[i - 1]) * v) / 1.2, (u - 0.5) * w / 1.2 + 0.654], sh: () => (i % 2 ? 1 : 0.8) }); } }

  function trono(S, K) {
    const D = S.D / 2, W = S.W / 2, e = estrado(S, K), t = S.itens.find(q => q.as === 'trono'), zs = [...new Set(S.colunas.map(c => c.z))].filter(z => Math.abs(z) < D - 0.8), xs = [...new Set(S.colunas.map(c => Math.round(c.x * 100) / 100))]; const X = W - 0.2;
    const nave = xs.length ? xs.concat(xs.map(x => Math.sign(x) * (Math.abs(x) + W) / 2)) : rit(S.W, 2.6); const A = paredes(S, K, S.H, zs.length ? { est: { fundo: nave, frente: nave.map(x => -x), dir: zs, esq: zs.map(z => -z) } } : {}); if (S.telhado) telhado(S, K); else plano(S, K);
    K.piso({ tile: 'tabua-chao' });
    // (behind the high seat the sail, the prow out of it, the two pillars at its sides)
    const meio = t && e && Math.abs(t.x) < 0.3; if (meio) { vela(S, K, t.x, 4.7, e.h + 0.02, A.yB - 0.08); K.modelo('proa', { p: [t.x, e.h, -D + 0.02] }); for (const s of [-1, 1]) K.modelo('poste-alto', { p: [t.x + s * 1.12, e.h + 0.012, -D + 0.26], ry: -s * 0.12 }); passadeira(S, K, t, e, 1.1); }
    fila(S, K, A.est, 1.12, 0.86, { fora: (k, a, b) => meio && k === 'fundo' && a < 2.4 && b > -2.4 });
    const y = 3.0, poe = (k, L) => livres(S, K, k, 2.05, 3.05).filter(q => q[1] - q[0] > (L || 1.4)); const P = [['tapete-longo', 2.40, 5.47], ['tapete-longo-2', 0, 3.35], ['tapete-longo', 5.47, 8.0], ['tapete-longo-2', 5.05, 8.0], ['tapete-longo', 0, 2.42]]; let n = 0;
    for (const k of ['dir', 'esq', 'frente']) if (paredeDe(S, k)) for (const [a, b] of poe(k)) { const L = b - a - 0.24; if (L > 5.5 && L < 9) { const e1 = Math.min(1.08, L / 8); pano(S, K, k, k === 'dir' ? 'tapete-longo-2' : 'tapete-longo', 0, 8, (a + b) / 2, y, e1); continue; } let q = P[n++ % P.length]; const e1 = Math.min(1.08, L / (q[2] - q[1])); if (e1 > 0.6) pano(S, K, k, q[0], q[1], q[2], (a + b) / 2, y, e1); else pano(S, K, k, 'tapete-longo-2', 5.05, 5.05 + L / 1.05, (a + b) / 2, y, 1.05); }
    // (the hides before the high seat and by the fire; the rushes in the aisles, inside a sill of oak)
    if (meio) { pelego(S, K, t.x - 2.35, e.z1 + 0.35, 0.5, 1.0, '#8a6b52'); pelego(S, K, t.x + 2.35, e.z1 + 0.4, -0.6, 0.95, '#b9b3aa'); }
    if (xs.length) for (const s of [-1, 1]) { const a = Math.max(...xs) + 0.42, b = W - 0.1, r = s < 0 ? [-b, -D + 0.1, -a, D - 0.1] : [a, -D + 0.1, b, D - 0.1]; K.piso({ tile: 'junco', r, y: 0.018 }); K.cercadura('degrau', { r, w: 0.12, y: 0.02 }); }
    pecas(S, K); K.fachos(); void X;
  }
  // (a flat ceiling: the boards on carved beams)
  function plano(S, K, o) { o = o || {}; K.teto({ tile: 'tabua-teto', cor: o.cor }); K.vigas({ eixo: S.W < S.D ? 'x' : 'z', passo: o.passo || 1.2, sec: [0.2, 0.24], trim: 'frechal' }); for (const [i, c] of S.colunas.entries()) poste(S, K, c, S.H - 0.27, i); }

  Sa.estilo('nordico', { trono });
})(window.G);
