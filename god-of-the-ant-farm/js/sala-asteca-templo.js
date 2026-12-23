'use strict';
// ============================================================
//  The Aztec temple — «a montanha da água» (planos/vitrine.md
//  §7, §9): red terraces, each a calm slope under its framed
//  band of coiled serpents, shells and discs; the steep stair
//  between two plumed serpents, the braziers with the rain's
//  face at its head; the white shrine whose door is the mouth of
//  the earth, the smoke-bearers at its jambs, the frieze of
//  discs and stepped frets, the pierced crest under its shells;
//  four banners of plumes.
//  The pieces: arte/nobre/povos/asteca_templo.py → js/nobre-asteca-5.js
//  and the palace's. F and K: js/fachada3d.js. Only drawn; pure of F.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const VERM = '#a63525', SANGUE = '#7c2219', REB = '#efe6d2', TURQ = '#2a9d9a', OCRE = '#d79a35', CEDRO = '#6f3f24', PISO = '#d8c6a4', PEDRA = '#e4d8c6';
  const N3 = () => G.Nobre3D, ponto = (V, u, y, d) => [V.o[0] + V.u[0] * u + V.n[0] * d, V.y + y, V.o[1] + V.u[1] * u + V.n[1] * d], giro = V => Math.atan2(V.n[0], V.n[1]);
  // (a strip's picture over a face told by its metres: s along it, v across, larg its width)
  const ao = (nome, s, v, larg, fase) => { const T = N3().trim('asteca', nome); return T ? [(fase || 0) + s / (T.len * larg / T.h), T.v[0] + (T.v[1] - T.v[0]) * (0.004 + 0.992 * v)] : [s, v]; };
  const caixa = (s, h, p) => [[p || 0, 0], [s, 0], [s, h], [p || 0, h]];
  const liso = (cor, q) => Object.assign({ tile: 'reboco-fora', cor }, q);

  // a flat quad: p(u, v) over 0..1
  const chapa = (K, q, f, uv) => K.superficie(Object.assign({ nu: 1, nv: 1, f }, uv ? { uv } : null, q));
  // a strip along a face from u0 to u1, y0 to y1, d out of it
  const fita = (K, V, nome, u0, u1, y0, y1, d, corte) => chapa(K, { trim: nome, corte }, (a, c) => ponto(V, u0 + (u1 - u0) * a, y0 + (y1 - y0) * c, d), (a, c) => ao(nome, (u1 - u0) * (a - 0.5), c, y1 - y0));

  // a band along a face from a to b, standing d out of it, its ends going on round the corners; its ledges over and under
  function barra(K, V, q, a, b, y0, y2, d, o) { o = o || {}; const L = V.len / 2, e = t => (Math.abs(Math.abs(t) - L) < 1e-3 ? t + Math.sign(t) * d : t), A = e(a), B = e(b);
    if (q.trim) chapa(K, { trim: q.trim, corte: o.corte }, (u, v) => ponto(V, A + (B - A) * u, y0 + (y2 - y0) * v, d), (u, v) => ao(q.trim, A + (B - A) * u, v, y2 - y0, o.fase)); else chapa(K, Object.assign({ corte: o.corte }, q), (u, v) => ponto(V, A + (B - A) * u, y0 + (y2 - y0) * v, d));
    if (o.topo) chapa(K, liso(o.topo, { corte: o.corte }), (u, v) => ponto(V, A + (B - A) * u, y2, d * (1 - v))); if (o.base) chapa(K, liso(o.base, { corte: o.corte, vira: true }), (u, v) => ponto(V, A + (B - A) * u, y0, d * (1 - v)));
    if (o.lado) for (const [t, g] of [[A, 0], [B, 1]]) if (Math.abs(Math.abs(t) - L) > d + 1e-3) chapa(K, liso(o.lado, { corte: o.corte, vira: !g }), (u, v) => ponto(V, t, y0 + (y2 - y0) * v, d * (1 - u))); }

  const LARG = F => (F.escada ? Math.max(0.85, Math.min(1.08, (F.escada.x1 - F.escada.x0) * 0.21)) : 1);

  // ---- a terrace: the slope of white lime over a hand of bare stones, the framed band that stands out over it, its paved step; it opens where the
  // stair is cut into it
  function terraco(F, K, N, i, tem) {
    const h = N.y1 - N.y0, hs = h * 0.40, longe = F.longe, hb = 0.085, hf = h - hs - 2 * hb, x = 0.24, meio = F.escada ? F.escada.x1 + LARG(F) * 0.5 : 0;
    for (const k of N.lados) { const V = F.lados[k], L = V.len / 2, fr = V.n[1] > 0.5 && meio, T = fr ? [[-L, -meio], [meio, L]] : [[-L, L]];
      const s = v => 0.40 - 0.34 * v, tal = (a, b, tile, cor) => { for (const [c0, c1] of T) chapa(K, { tile, cor }, (u, v) => { const t = a + (b - a) * v, e = s(t), q = c => (Math.abs(Math.abs(c) - L) < 1e-3 ? c + Math.sign(c) * e : c); return ponto(V, q(c0) + (q(c1) - q(c0)) * u, hs * t, e); }, (u, v) => [(c0 + (c1 - c0) * u) / 2, hs * (a + (b - a) * v) / 2 + i * 0.37]); };
      if (longe) tal(0, 1, 'reboco-fora', REB); else { tal(0, 0.24, 'pedra-fora', PEDRA); tal(0.24, 0.30, 'reboco-fora', SANGUE); tal(0.30, 1, 'reboco-fora', REB); } // (the slopes are lime: the red is the friezes' and the stair's)
      for (const [a, b] of T) { barra(K, V, liso(REB), a, b, hs, hs + hb, x + 0.04, longe ? null : { topo: REB, base: SANGUE }); barra(K, V, { trim: tem.tablero ? 'tablero' : 'discos-fora' }, a, b, hs + hb, h - hb, x - 0.05, { fase: i * 0.31 }); barra(K, V, liso(REB), a, b, h - hb, h + 0.006, x + 0.08, longe ? null : { base: SANGUE }); }
      // (on the way up's side the suns of the band stand out of the wall: one plumed disc on every painted one, five metres that repeat)
      if (fr && !longe && hf > 0.35) { const Lr = 5 * hf / 0.60, kd = hf * 0.66; for (const f of [2.26, 4.78]) for (let n = -9; n < 9; n++) { const u = (f / 5 + n - i * 0.31) * Lr; if (Math.abs(u) > meio + 0.62 && Math.abs(u) < L - 0.40) K.modelo('disco-fora', { p: ponto(V, u, hs + hb + hf / 2 - 0.70 * kd, 0.03), ry: giro(V), k: kd, corte: 'trama', lod: 0 }); } }
    }
    // (its step: beaten stucco within a red border)
    const s1 = N.s + x + 0.08, s0 = N.dentro - 0.02, y = N.y1 + 0.006; for (const [a, b, cor] of longe ? [[s0, s1, PISO]] : [[s0, s1 - 0.34, PISO], [s1 - 0.34, s1, VERM]]) if (b - a > 0.05) for (const [ux, uz] of [[1, 0], [0, 1], [-1, 0], [0, -1]]) for (const g of uz > 0 && meio ? [-1, 1] : [0]) chapa(K, liso(cor), (u, v) => { const r = b + (a - b) * v, t = g ? (g > 0 ? meio + (r - meio) * u : -r + (r - meio) * u) : r * (2 * u - 1); return [t * uz + r * ux, y, r * uz - t * ux]; });
  }

  // ---- the brazier of clay with the rain's face, its fire at the rim
  function braseiro(F, K, x, y, z, k, ry, lod) { K.modelo('braseiro', { p: [x, y, z], ry: ry || 0, k, corte: 'trama', lod: F.longe ? 1 : lod || 0 }); if (K.fogo) K.fogo([x, y + 1.02 * k, z], { r: 0.30 * k, alto: 0.95 * k }); }

  // ---- a banner of plumes on its pole of cedar
  function estandarte(F, K, x, y, z, k, pe) {
    const n = F.longe ? 6 : 12; K.torno([[0.20, 0], [0.20, 0.10], [0.12, 0.16], [0.075, 0.18], [0.060, pe + 3.45 * k]], { p: [x, y, z - 0.09], tile: 'reboco-fora', cor: CEDRO, n }); if (!F.longe) for (const h of [0.55, 0.62, 0.69]) K.torno([[0.07, 0], [0.095, 0.02], [0.07, 0.05]], { p: [x, y + h, z - 0.09], tile: 'reboco-fora', cor: OCRE, n });
    K.modelo('estandarte', { p: [x, y + pe, z], k, corte: 'trama', lod: 1 });
  }

  // ---- the stair, cut into the terraces: red risers, white treads; the serpents' bodies come down on either side, their heads on the first step
  function escada(F, K) {
    const e = F.escada, longe = F.longe, w = LARG(F), kc = Math.min(1.10, w / 0.92 * 1.02), n1 = F.niveis[0], zf = e.z0, m0 = e.h / (e.z1 - e.z0), zb = (F.niveis[1] ? F.niveis[1].s : n1.s - 1.7) + 0.12, ya = e.h + 0.42, yb = n1.y1 + 1.42 * kc, yt = z => ya + (yb - ya) * (z - zf) / (zb - zf), pe = z => Math.max(0, e.h - m0 * (z - zf) - 0.3), Lr = Math.hypot(zb - zf, ya - yb);
    F.degraus.forEach((d, i) => { const y0 = i ? d.y - e.h / F.degraus.length : 0.01; chapa(K, liso(VERM), (u, v) => [d.x0 + (d.x1 - d.x0) * u, y0 + (d.y - 0.045 - y0) * v, d.z1]); K.bloco([d.x0, d.y - 0.045, d.z0 - 0.03, d.x1, d.y + 0.008, d.z1 + 0.025], liso(REB, { faces: longe ? 'ZY' : 'ZYy', topo: { tile: 'reboco-fora', cor: REB } })); if (!longe) chapa(K, liso(OCRE), (u, v) => [d.x0 + 0.08 + (d.x1 - d.x0 - 0.16) * u, d.y - 0.115 + 0.022 * v, d.z1 + 0.004]); });
    for (const s of [-1, 1]) { const x0 = s < 0 ? e.x0 - w : e.x1, x1 = x0 + w, cx = (x0 + x1) / 2;
      for (const x of [x0, x1]) chapa(K, { tile: 'reboco-fora', cor: SANGUE, corte: 'trama', vira: x === x0 }, (u, v) => { const z = zb + (zf - zb) * u; return [x, pe(z) + (yt(z) - 0.10 - pe(z)) * v, z]; });
      chapa(K, { trim: 'cobra-fora', corte: 'trama' }, (u, v) => [x0 - 0.05 + (w + 0.10) * u, yb + (ya - yb) * v + 0.02, zb + (zf - zb) * v], (u, v) => ao('cobra-fora', Lr * v, s < 0 ? 1 - u : u, w + 0.1));
      for (const g of [0, 1]) chapa(K, { trim: 'contas-fora', corte: 'trama', vira: !g }, (u, v) => { const z = zb + (zf - zb) * u; return [g ? x1 + 0.05 : x0 - 0.05, yt(z) + 0.02 - 0.16 * (1 - v), z]; }, (u, v) => ao('contas-fora', Lr * u, v, 0.16));
      // (the head: on its own base, which goes down before the first terrace; the cheek of the stair's cut beside it)
      const zp = Math.min(e.z1 + 0.33, F.D / 2 - 0.02), yp = n1.y1 + 0.10, B = (a, y0, y1, z1, q) => K.bloco([x0 - a, y0, zb - 0.2, x1 + a, y1, z1], Object.assign({ faces: 'xXZ', corte: 'trama' }, q)); B(0.0, 0.01, 0.20, zp, liso(SANGUE, { faces: 'xXZY' })); B(-0.04, 0.20, yp - 0.12, zp - 0.05, liso(VERM)); B(0.03, yp - 0.12, yp, zp, { trim: 'contas-fora', topo: { tile: 'reboco-fora', cor: REB }, faces: 'xXZYy' }); if (!longe) K.modelo('disco-fora', { p: [cx, (yp + 0.08) / 2 - 0.70 * 0.52 * n1.y1 / 1.1, zp - 0.046], k: 0.52 * n1.y1 / 1.1, corte: 'trama', lod: longe ? 1 : 0 });
      K.modelo('cabeca-serpente', { p: [cx, yp - 0.02, zb - 0.10], k: [kc * 1.02, kc * 1.04, Math.min(kc, (zp + 0.08 - zb) / 1.75)], corte: 'trama', lod: longe ? 1 : 0 });
      // (and on the terrace beside the head, outside the flight, a lower brazier: by night the fangs are lit from below)
      const n2 = F.niveis[1], fundo = n2 ? n1.s - n2.s : 0, kb = Math.min(0.80, (fundo - 0.30) / 1.25); if (kb > 0.5) { const bx = cx + s * (w / 2 + 0.16 + 0.62 * kb), bz = n1.s - 0.12 - 0.60 * kb, r = 0.44 * kb, ba = (d, y0, y1, q) => K.bloco([bx - r - d, n1.y1 + y0, bz - r - d, bx + r + d, n1.y1 + y1, bz + r + d], Object.assign({ faces: 'xXzZ', corte: 'trama' }, q)); ba(0, 0, 0.24, liso(TURQ)); ba(0.04, 0.24, 0.36, { trim: 'contas-fora', topo: { tile: 'reboco-fora', cor: REB }, faces: 'xXzZYy' }); braseiro(F, K, bx, n1.y1 + 0.36, bz, kb, 0, longe ? 1 : 0); }
      // (at its head the stepped block — three sizes, each its band — and the rain's brazier on it)
      const y = e.h, za = zf - 0.42, z1 = zf + w * 0.86, b = (a, y0, y1, q) => K.bloco([x0 - 0.10 + a, y0, za + a, x1 + 0.10 - a, y1, z1 - a], Object.assign({ faces: 'xXzZ', corte: 'trama' }, q)); const h1 = 1.02, h2 = 1.42;
      b(0, y - 0.9, y + h1 - 0.42, liso(VERM)); b(-0.03, y + h1 - 0.44, y + h1, { trim: 'grega-fora', topo: { tile: 'reboco-fora', cor: PISO }, faces: 'xXzZYy' }); b(0.14, y + h1, y + h2 - 0.12, liso(TURQ)); b(0.10, y + h2 - 0.12, y + h2, { trim: 'contas-fora', topo: { tile: 'reboco-fora', cor: REB }, faces: 'xXzZYy' }); if (!longe) K.modelo('disco-fora', { p: [cx, y - 0.02 + 0.02, z1 + 0.004], k: 0.40, corte: 'trama', lod: 1 });
      braseiro(F, K, cx, y + h2, (za + z1) / 2, 1.02 * Math.min(1.12, w / 0.90)); }
  }

  // ---- the shrine
  function cela(F, K, tem) {
    const longe = F.longe, C = F.cela, Vf = F.lados['cela-frente'], H = Vf.h, P = F.portais[0], y = C.y, lados = F.corpo; const kx = P ? P.w / 2 : 1, ky = P ? Math.min(P.h / 3.4, (H - 0.26) / 5.5) : 1, bu = 2.62 * kx, S = H / 6;
    const hc = 0.62 * S, yd = H - hc, hd = 1.28 * S, yq = yd - hd, y1 = 0.72 * S; // (the cornice; the frieze of discs and frets; the wall; the sloping foot)
    const vao = { u0: -bu, u1: bu, v0: 0, v1: 5.1 * ky };
    const troco = (V, y0) => (V === Vf && y0 < vao.v1 ? [[-V.len / 2, -bu], [bu, V.len / 2]] : [[-V.len / 2, V.len / 2]]);
    for (const k of lados) { const V = F.lados[k], L = V.len / 2, frente = V === Vf, ry = giro(V), sai = d => (a => (Math.abs(Math.abs(a) - L) < 1e-3 ? a + Math.sign(a) * d : a));
      const pano = (y0, y2, d0, d1, q) => { for (const [a, b] of troco(V, y0)) { const e0 = sai(d0), e1 = sai(d1); chapa(K, Object.assign({ corte: 'trama' }, q), (u, v) => ponto(V, (e0(a) + (e1(a) - e0(a)) * v) * (1 - u) + (e0(b) + (e1(b) - e0(b)) * v) * u, y0 + (y2 - y0) * v, d0 + (d1 - d0) * v), (u, v) => [(a + (b - a) * u) / 2, (y0 + (y2 - y0) * v) / 2]); } };
      const faixa = (nome, y0, y2, d, f) => { for (const [a, b] of troco(V, y0)) { const e = sai(d); fita(K, V, nome, e(a), e(b), y0, y2, d, 'trama'); if (f && !longe) { chapa(K, liso(OCRE, { corte: 'trama' }), (u, v) => ponto(V, e(a) + (e(b) - e(a)) * u, y2, d * (1 - v))); chapa(K, liso(SANGUE, { corte: 'trama', vira: true }), (u, v) => ponto(V, e(a) + (e(b) - e(a)) * u, y0, d * (1 - v))); } } };
      pano(0, y1, 0.26, 0.08, liso(VERM)); faixa('cordao-fora', y1, y1 + 0.13 * S, 0.12, 1); pano(y1 + 0.13 * S, yq, 0.025, 0.025, liso(REB)); 
      // (the frieze: discs of plumes on red over the turning fret; the cornice that leans out, plumes under discs)
      faixa('contas-fora', yq, yq + 0.11 * S, 0.10, 1); pano(yq + 0.11 * S, yd, 0.03, 0.03, liso(SANGUE));
      const hg = 0.42 * S, dy = yq + 0.11 * S + hg, kd = (yd - dy - 0.04) / 1.40, passo = 1.05 * S;
      for (const [a, b] of troco(V, yq)) { if (longe) { fita(K, V, 'grega-fora', a, b, yq + 0.11 * S, dy, 0.05, 'trama'); fita(K, V, 'discos-fora', a, b, dy, yd, 0.05, 'trama'); continue; }
        if (frente) { const n = Math.max(1, Math.round((b - a) / (0.62 * S))), w = (b - a) / n; for (let i = 0; i < n; i++) K.modelo('greca-coroa', { p: ponto(V, a + w * (i + 0.5), yq + 0.12 * S, 0.03), ry, k: [w / 1.06, (hg - 0.03) / 0.83, 0.75], corte: 'trama' }); } else fita(K, V, 'grega-fora', a, b, yq + 0.11 * S, dy, 0.05, 'trama');
        const n = Math.max(1, Math.round((b - a) / passo)), w = (b - a) / n; for (let i = 0; i < n; i++) K.modelo('disco-fora', { p: ponto(V, a + w * (i + 0.5), (dy + yd) / 2 - 0.70 * kd, 0.03), ry, k: [kd, kd, kd], corte: 'trama', lod: 1 }); }
      // (the corners: a band of turquoise frets up the white)
      if (!longe) for (const g of [-1, 1]) { const w = 0.44 * S, a = g * (L - w * 0.5 + 0.02), h0 = y1 + 0.13 * S, h1 = yq; chapa(K, { trim: 'grega-fora', corte: 'trama' }, (u, v) => ponto(V, a + (u - 0.5) * w, h0 + (h1 - h0) * v, 0.05), (u, v) => ao('grega-fora', (h1 - h0) * v, g > 0 ? u : 1 - u, w)); }
      // (behind and at the sides, one great serpent among flowers on the calm white)
      if (!frente && !(longe && V.n[1] < -0.5)) { const ks = Math.min(1.25 * S, (V.len - 1.6 * S) / 4.4, (yq - y1 - 0.5) / 1.96), n = Math.max(1, Math.floor((V.len - 1.4 * S) / (4.4 * ks + 0.5))); const ym = (y1 + 0.13 * S + yq) / 2 - 0.98 * ks; for (let i = 0; i < n; i++) { const u = (i - (n - 1) / 2) * (4.4 * ks + 0.4); K.modelo('painel-serpente' + (u > 0.01 ? '-2' : ''), { p: ponto(V, u, ym, 0.03), ry, k: ks, corte: 'trama', lod: 1 }); } }
    }
    K.linha('contas-fora', { lados, y: yd, h: 0.12 * S, perfil: caixa(0.16, 0.12 * S), corte: 'trama' }); K.linha('plumas-fora', { lados, y: yd + 0.11 * S, h: 0.27 * S, perfil: [[0.05, 0], [0.14, 0.10 * S], [0.26 * S, 0.27 * S]], corte: 'trama' }); K.linha('discos-fora', { lados, y: yd + 0.38 * S, h: 0.42 * S, perfil: [[0.02, 0], [0.32 * S, 0], [0.32 * S, 0.42 * S], [0, 0.42 * S]], corte: 'trama' });
    // (the roof: beaten stucco within its red border)
    const yr = y + yd + 0.80 * S - 0.03, r = 0.30 * S; for (const [a, dy, cor] of [[-r, 0, VERM], [0.6 * S, 0.012, PISO]]) chapa(K, liso(cor, { corte: 'trama' }), (u, v) => [C.x0 + a + (C.x1 - C.x0 - 2 * a) * u, yr + dy, C.z1 - a - (C.z1 - C.z0 - 2 * a) * v]);

    // ---- the door: the mouth of the earth, its leaves behind the fangs; the bearers of smoke who come to it
    if (P) { if (tem.boca) for (const q of ['boca-testa', 'boca-lado']) K.modelo(q, { p: [P.x, y, C.z1 + 0.01], k: [kx, ky, Math.min(kx, ky) * 1.05], corte: 'trama', lod: longe ? 1 : 0 }); K.fecha([P.x, P.y, P.z], 0, P.w, P.h, { lod: longe ? 1 : 0 });
      const livre = Vf.len / 2 - 0.44 * S - bu, nj = tem.jamba ? ['jamba', 'jamba-2'] : ['painel-onca', 'painel-onca-2'], [wj, hj] = tem.jamba ? [1.30, 3.0] : [1.72, 2.9], h0 = y1 + 0.13 * S, kj = Math.min((livre - 0.24 * S) / wj, (yq - h0 - 0.10 * S) / hj);
      if (kj > 0.35) for (const s of [-1, 1]) K.modelo(nj[s < 0 ? 0 : 1], { p: ponto(Vf, s * (bu + livre / 2 + 0.04 * S), h0 + Math.max(0.04, (yq - h0 - hj * kj) / 2), 0.03), ry: 0, k: kj, corte: 'trama', lod: longe ? 1 : 0 }); }

    // ---- the crest: pierced stone on its stepped foot, the shells along its edge (half as tall again as the form's: seen from the street, over the cornice, and nobody walks there)
    if (F.crista) { K.toma(F.crista); const q = F.crista, W = q.x1 - q.x0, z = (q.z0 + q.z1) / 2, hp = 0.42 * S, hs = 0.74 * S, Hc = (q.y1 - q.y0) * 1.5 - hs - 0.16 * S, e = (q.z1 - q.z0) / 2; const ce = (a, b, y0, y2, o) => K.bloco([q.x0 - a, y0, z - b, q.x1 + a, y2, z + b], Object.assign({ faces: 'xXzZY', corte: 'trama', topo: { tile: 'reboco-fora', cor: PISO } }, o));
      ce(0.16 * S, e + 0.24 * S, q.y0 + 0.10 * S, q.y0 + 0.44 * S + 0.10 * S, { trim: 'grega-fora' }); const yb = q.y0 + hp + 0.12 * S, hm = Hc - hp - 0.12 * S;
      if (tem.crista) K.modelo('crista-pedra', { p: [0, yb - 0.02, z], k: [W / 9.0, hm / 2.40, 1.05 * S], corte: 'trama', lod: longe ? 1 : 0 }); else ce(0, e * 0.8, yb, yb + hm, liso(VERM));
      ce(0.10 * S, e * 0.95, yb + hm - 0.03, yb + hm + 0.16 * S, { trim: 'contas-fora', faces: 'xXzZYy' }); const n = Math.max(5, Math.round(W / (0.86 * S))) | 1, w = W / n; for (let i = 0; i < n; i++) K.modelo('ameia', { p: [q.x0 + w * (i + 0.5), yb + hm + 0.15 * S, z], k: [w * 0.97, hs / 1.2 * (i === (n - 1) / 2 ? 1.25 : 1), 0.95], corte: 'trama', lod: longe ? 1 : 0 }); }
  }

  function templo(F, K) {
    const longe = F.longe, tem = { boca: K.tem('modelo', 'boca-testa'), jamba: K.tem('modelo', 'jamba'), crista: K.tem('modelo', 'crista-pedra'), tablero: K.tem('trim', 'tablero') }; K.toma(F.roupa); K.toma(F.degraus); K.toma(F.portais); K.toma(F.parapeitos); if (F.escada) K.toma(F.escada);
    F.niveis.forEach((N, i) => terraco(F, K, Object.assign({ dentro: i + 1 < F.niveis.length ? F.niveis[i + 1].s : F.cela.x1 }, N), i, tem));
    if (F.escada) escada(F, K);
    // ---- the platform before the shrine: beaten stucco, a turquoise line round it; the low walls with the serpent that runs
    const Q = F.quintal, y = F.cela.y + 0.056; if (Q) { chapa(K, liso(PISO), (u, v) => [Q.x0 + (Q.x1 - Q.x0) * u, y, Q.z1 - (Q.z1 - Q.z0) * v]); if (!longe) { const L = F.escada || { x0: -1.6, x1: 1.6 }; chapa(K, liso(VERM), (u, v) => [L.x0 + 0.12 + (L.x1 - L.x0 - 0.24) * u, y + 0.006, Q.z1 - 0.3 - (Q.z1 - Q.z0 - 0.6) * v]); for (const s of [0, 1]) chapa(K, { trim: 'contas-fora' }, (u, v) => [(s ? L.x1 - 0.12 : L.x0 + 0.02) + 0.10 * u, y + 0.010, Q.z1 - 0.3 - (Q.z1 - Q.z0 - 0.6) * v], (u, v) => ao('contas-fora', (Q.z1 - Q.z0) * v, u, 0.10)); } }
    for (const e of F.parapeitos) { K.bloco([e.x0 - 0.02, e.y0, e.z0 - 0.02, e.x1 + 0.02, e.y1 - 0.14, e.z1 + 0.02], { trim: 'cobra-fora', faces: 'xXzZ', corte: 'trama' }); K.bloco([e.x0 - 0.06, e.y1 - 0.14, e.z0 - 0.06, e.x1 + 0.06, e.y1 + 0.02, e.z1 + 0.06], { trim: 'contas-fora', topo: { tile: 'reboco-fora', cor: REB }, faces: 'xXzZYy', corte: 'trama' }); }
    cela(F, K, tem);
    // ---- the altars' fires: a stepped stand, the rain's face over it
    for (const it of F.itens) if (it.kind === 'altar') { K.toma(it); const b = (r, y0, y1, q) => K.bloco([it.x - r, it.y + y0, it.z - r, it.x + r, it.y + y1, it.z + r], Object.assign({ faces: 'xXzZY', corte: 'trama', topo: { tile: 'reboco-fora', cor: PISO } }, q)); b(0.36, 0.05, 0.36, { trim: 'grega-fora' }); b(0.30, 0.36, 0.46, { trim: 'contas-fora' }); braseiro(F, K, it.x, it.y + 0.46, it.z, 0.74, it.x > 0 ? -0.35 : 0.35, 1); }
    // ---- four banners: two at the corners of the platform's wall, two on the shrine's roof before the crest
    const S = F.lados['cela-frente'].h / 6, C = F.cela, yr = C.y + F.lados['cela-frente'].h + 0.2 * S; for (const s of [-1, 1]) { estandarte(F, K, s * (C.x1 - 0.62 * S), yr, C.z1 - 0.9 * S, 0.78 * S, 1.0 * S); if (Q) estandarte(F, K, s * (Q.x1 - 0.55), Q.y, Q.z1 - 0.62, 0.84 * Math.min(1, S * 1.1), 1.6); }
  }

  Sa.estilo('asteca', { templo });
})(window.G);
