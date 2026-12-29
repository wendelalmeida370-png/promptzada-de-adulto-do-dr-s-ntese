'use strict';
// ============================================================
//  The rest of the noble rooms' kit (js/sala3d.js): what is
//  curved, slanted or open to the roof — a coffered barrel vault,
//  an arch on a wall, any curved face, a beam between two points,
//  the slopes of a hall open to its rafters, a piece set at any
//  tilt. The same rules: written down as work (faz), gathered one
//  mesh a set, in the room's own frame, in metres (D-1244).
//   · K.modelo(name, { m }): the piece by its whole matrix —
//     K.posto(p, { z, y, k }): one, its front toward z, its head to y;
//   · K.superficie({ tile | mural | trim, f(u, v) → [x, y, z], ... });
//   · K.abobada({ r, y, flecha, tile, fundo, oito, ... }): over the nave;
//   · K.arco(side, { u, y, raio, trim, ... }): an archivolt;
//   · K.trave(a, b, [w, h], { trim | tile }): a beam at any slant;
//   · K.grade(side, window, { cor, passo, faixa }): bars across a window;
//   · K.cortina(side, window, { tile, cor, laco, sem }): the cloth of one;
//   · S.telhado (null under a ceiling) and K.aguas({ tile, ... }),
//     K.caibros({ passo, sec, ... }): the hall open to its rafters;
//   · S.lanternas: the openings to the sky over the hearth (none: []),
//     K.lanterna({ tile, trim, ... }): the shaft and the frame round
//     each, K.emVolta(r, f, folga): what is left of r round them —
//     K.aguas and K.caibros leave them open by themselves (D-1245).
//  Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa || !Sa.MAIS) return;
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], cruz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], pto = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const un = v => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; };

  // the underside of the roof over a room open to its rafters (the plan's abertos, D-1221), in the room's frame: { ao — the axis the ridge
  // runs along, 'x' | 'z' —, y(x, z) its height there, cume the ridge's, at — where the ridge is across, u0, u1, v0, v1 along and across }
  // — and of a hall whose recipe asks for it (fn.aberta) under a shell's plain gable, which the engine leaves open over it (a temple's nave)
  Sa.telhado = function (p, m, S) {
    const In = G.Interiors, fn = Sa.receita && Sa.receita(S.povo, m.fn), sh = p.shell, R = (sh && sh.roof) || {}; const casca = fn && fn.aberta && sh.kind === 'rect' && R.kind === 'duas-aguas' && !sh.court && !p.levels.some(l => l.lv > m.lv) ? { ao: R.along === 'z' ? 'z' : 'x', r: sh.r, y0: sh.eave, h: R.h } : null; const q = (p.abertos || []).find(a => a.room === m.id) || casca; if (!q || !In.wingUnder) return null; const l = p.levels.find(e => e.lv === m.lv) || { y: 0 };
    const ez = [Math.sin(S.yaw), Math.cos(S.yaw)], ex = [ez[1], -ez[0]]; const cx = (m.r[0] + m.r[2]) / 2, cz = (m.r[1] + m.r[3]) / 2; const y = (x, z) => In.wingUnder(q, cx + ex[0] * x + ez[0] * z, cz + ex[1] * x + ez[1] * z) - l.y;
    const lx = Math.abs(ex[0]) > 0.5; const ao = (q.ao === 'x') === lx ? 'x' : 'z'; const rx = (q.r[0] + q.r[2]) / 2 - cx, rz = (q.r[1] + q.r[3]) / 2 - cz; const at = ao === 'x' ? rx * ez[0] + rz * ez[1] : rx * ex[0] + rz * ex[1];
    const W = S.W / 2, D = S.D / 2; return { ao, y, at, cume: ao === 'x' ? y(0, at) : y(at, 0), u0: ao === 'x' ? -W : -D, u1: ao === 'x' ? W : D, v0: ao === 'x' ? -D : -W, v1: ao === 'x' ? D : W };
  };

  // the lanterns over a room (the plan's lanternas, D-1245), in its frame, heights over its floor: [{ x0, z0, x1, z1 — the opening, plumb from
  // the ceiling to the sill —, y — its lower rim: the ceiling's, or the open slopes' at its two sides across the ridge —, y1 — the sill —, yc —
  // the cap's underside: between the two the sides are open —, aba — how far the cap reaches out of the opening }]
  Sa.lanternas = function (p, m, S) {
    const l = p.levels.find(e => e.lv === m.lv) || { y: 0 }, ez = [Math.sin(S.yaw), Math.cos(S.yaw)], ex = [ez[1], -ez[0]], cx = (m.r[0] + m.r[2]) / 2, cz = (m.r[1] + m.r[3]) / 2; const loc = (x, z) => [(x - cx) * ex[0] + (z - cz) * ex[1], (x - cx) * ez[0] + (z - cz) * ez[1]];
    return (p.lanternas || []).filter(q => q.room === m.id).map(q => { const a = loc(q.r[0], q.r[1]), b = loc(q.r[2], q.r[3]); return { x0: Math.min(a[0], b[0]), z0: Math.min(a[1], b[1]), x1: Math.max(a[0], b[0]), z1: Math.max(a[1], b[1]), y: q.y - l.y, y1: q.y1 - l.y, yc: q.yc - l.y, aba: q.aba || 0 }; });
  };

  // the wells of the stairs in a room, in its frame: the ones that come up through its floor, or (teto) go up through its ceiling: [[x0, z0, x1, z1, stair], …]
  Sa.pocos = function (S, teto) {
    const r = S.area, cx = (r[0] + r[2]) / 2, cz = (r[1] + r[3]) / 2, ez = [Math.sin(S.yaw), Math.cos(S.yaw)], ex = [ez[1], -ez[0]], loc = (x, z) => [(x - cx) * ex[0] + (z - cz) * ex[1], (x - cx) * ez[0] + (z - cz) * ez[1]], W = S.W / 2, D = S.D / 2;
    return ((S.p && S.p.stairs) || []).filter(s => s.hole && (teto ? s.lv0 : s.lv1) === S.lv).map(s => { const a = loc(s.hole[0], s.hole[1]), b = loc(s.hole[2], s.hole[3]); return [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[0], b[0]), Math.max(a[1], b[1]), s]; }).filter(q => q[0] < W - 0.05 && q[2] > 0.05 - W && q[1] < D - 0.05 && q[3] > 0.05 - D);
  };

  Sa.MAIS.push(function (K, S, ob, f) {
    const { faz, malha, pinta, secao, cortes, lim, mix, linCor, pt, nor, lado } = f;
    const metros = (T, w, h) => (T.tile ? [T.tile.m[0], T.tile.m[1]] : T.mural ? [w, h] : [T.trim.len, T.trim.h]);

    // ---- a piece at any tilt
    const deitado = K.modelo;
    K.modelo = function (nome, q) {
      if (!q || !q.m) return deitado(nome, q); if (!deitado(nome, Object.assign({}, q, { p: [0, 0, 0], ry: 0, k: 1 }))) return false;
      const I = ob.inst.get(nome + '|' + (q.corte === undefined ? 'trama' : q.corte) + '|' + (q.lod === undefined ? '' : q.lod) + (q.sombra === false ? '|s' : '')); I.list[I.list.length - 1].m = q.m; return true;
    };
    // ---- the guard round the well of a stair that comes up through this floor, in the place of the house's posts and rails (build3d.js: B3.guardaDe — the
    // same sides —; Sa.entra hides them, D-1095g). q: a function of its own — f(lances, poco), lances [{ a, b, n, segue }]: from a to b [x, z] at the well's edge, n
    // out of it, segue when the next begins where this one ends —; or a low wall: { alto, grosso, tile, cor, faixa (a strip on its faces, at y), hFaixa,
    // capa (the coping's tile), corCapa, hCapa, beira (how far the coping stands out) }
    K.guarda = function (q) {
      const l = S.p && S.p.levels.find(e => e.lv === S.lv), B3 = G.Build3D; if (!l || !B3 || !B3.guardaDe) return false; let n = 0; const r = S.area, ez = [Math.sin(S.yaw), Math.cos(S.yaw)], ex = [ez[1], -ez[0]], gira = (x, z) => [x * ex[0] + z * ex[1], x * ez[0] + z * ez[1]], loc = p => gira(p[0] - (r[0] + r[2]) / 2, p[1] - (r[1] + r[3]) / 2);
      for (const poco of Sa.pocos(S)) { const L = B3.guardaDe(S.p, poco[4], l).map(([a, b, o]) => ({ a: loc(a), b: loc(b), n: gira(o[0], o[1]) })); if (!L.length) continue; for (const t of L) t.segue = L.some(e => e !== t && Math.hypot(e.a[0] - t.b[0], e.a[1] - t.b[1]) < 0.02);
        if (typeof q === 'function') q(L, poco); else mureta(L, q || {}); (ob.guardas = ob.guardas || new Set()).add(poco[4].id); n++; }
      return n > 0; };
    function mureta(L, q) {
      const g = q.grosso || 0.1, H = q.alto || 0.94, hc = q.hCapa === undefined ? 0.07 : q.hCapa, e = q.beira === undefined ? 0.022 : q.beira, O = 0.004;
      for (const t of L) { const d = [t.b[0] - t.a[0], t.b[1] - t.a[1]].map(c => (Math.abs(c) < 0.01 ? 0 : Math.sign(c))), ao = Math.abs(d[0]) > 0.5, fim = t.segue ? g : 0; const p = [t.a, [t.b[0] + d[0] * fim, t.b[1] + d[1] * fim]].flatMap(c => [c, [c[0] + t.n[0] * g, c[1] + t.n[1] * g]]); const x0 = Math.min(...p.map(c => c[0])), x1 = Math.max(...p.map(c => c[0])), z0 = Math.min(...p.map(c => c[1])), z1 = Math.max(...p.map(c => c[1]));
        const caixa = (y0, y1, s, o) => K.bloco([x0 - (ao ? 0 : s), y0, z0 - (ao ? s : 0), x1 + (ao ? 0 : s), y1, z1 + (ao ? s : 0)], Object.assign({ corte: 'trama', faces: 'xXzZ' }, o));
        caixa(O, H - hc, 0, { tile: q.tile, cor: q.cor }); if (q.faixa) { const h = q.hFaixa || 0.15, y = q.y === undefined ? (H - hc - h) / 2 : q.y; caixa(y, y + h, 0.006, { trim: q.faixa, cor: q.corFaixa, faces: ao ? 'zZ' : 'xX' }); } if (hc) caixa(H - hc, H, e, { tile: q.capa || q.tile, cor: q.corCapa, faces: 'xXzZyY' }); }
    }
    // (its matrix: standing at p, its front (+Z) toward z, its head (+Y) as near y as it goes, k times its size)
    K.posto = function (p, q) { q = q || {}; const z = un(q.z || [0, 0, 1]); let x = cruz(q.y || [0, 1, 0], z); if (Math.hypot(...x) < 1e-4) x = cruz([0, 0, 1], z); x = un(x); const y = cruz(z, x), k = q.k === undefined ? [1, 1, 1] : Array.isArray(q.k) ? q.k : [q.k, q.k, q.k];
      return [x[0] * k[0], x[1] * k[0], x[2] * k[0], 0, y[0] * k[1], y[1] * k[1], y[2] * k[1], 0, z[0] * k[2], z[1] * k[2], z[2] * k[2], 0, p[0], p[1], p[2], 1]; };

    // ---- any face told by f(u, v), both of 0..1: nu × nv cells, its normal by its own slope (vira: the other side), its picture by uv(u, v)
    // [in repeats] or by its metres along its two middles; tem(i, j): is the cell there
    K.superficie = function (q) {
      const T = pinta(q); if (!T || !q.f) return false; const cor = linCor(q.cor), corte = q.corte === undefined ? 'olho' : q.corte;
      return faz(() => { const M = malha(T.set, corte, q.dupla); if (corte === 'trama') M.sombra = true; const nu = q.nu || 8, nv = q.nv || 8; const F = q.f, e = 1e-3, sg = q.vira ? -1 : 1;
        const comp = g => { const L = [0]; for (let i = 1; i <= 24; i++) L.push(L[i - 1] + Math.hypot(...sub(g(i / 24), g((i - 1) / 24)))); return L; }; const lu = comp(t => F(t, 0.5)), lv = comp(t => F(0.5, t)); const le = (L, t) => { const x = lim(t, 0, 1) * 24, i = Math.min(23, Math.floor(x)); return mix(L[i], L[i + 1], x - i); };
        const m = metros(T, lu[24], lv[24]); const conta = (L, p) => { const n = Math.max(1, Math.round(L / p)); return q.inteiro || Math.abs(L / n / p - 1) < 0.1 ? L / n : p; }; const mu = conta(lu[24], m[0]), mv = conta(lv[24], m[1]);
        const uv = q.uv || (T.trim ? (u, v) => [(le(lu, u) - lu[24] / 2) / (T.trim.len * lv[24] / T.trim.h), mix(T.trim.v[0], T.trim.v[1], lim(v, 0.004, 0.996))] : T.mural ? (u, v) => [mix(T.mural.uv[0], T.mural.uv[2], u), mix(T.mural.uv[1], T.mural.uv[3], v)] : (u, v) => [(le(lu, u) - lu[24] / 2) / mu, le(lv, v) / mv]);
        M.grade(nu + 1, nv + 1, (i, j) => { const u = i / nu, v = j / nv, p = F(u, v); const du = sub(F(Math.min(1, u + e), v), F(Math.max(0, u - e), v)), dv = sub(F(u, Math.min(1, v + e)), F(u, Math.max(0, v - e))); let n = cruz(du, dv);
          // (where the surface closes on itself — a leaf's tip, a cone's — the direction is that of the nearest place inside where it has one: at one step of 2 % only,
          // the tips of the leaves of the Egyptian arbour stayed without any, and a normal of zero is «not a number» on the card: L-2489)
          for (let d = 0.02; Math.hypot(...n) < 1e-12 && d < 0.5; d *= 1.6) { const u2 = lim(u, d, 1 - d), v2 = lim(v, d, 1 - d); n = cruz(sub(F(u2 + e, v2), F(u2 - e, v2)), sub(F(u2, v2 + e), F(u2, v2 - e))); }
          n = un(n).map(c => c * sg); const t = uv(u, v); return [p, n, t[0], t[1], q.sh ? q.sh(u, v, p) : 1]; }, q.tem, cor); }); };

    // ---- the vault: a barrel over the rectangle r, its springing at y, its rise flecha (half its span: a half circle), its axis along z (or
    // eixo 'x'); with fundo, coffers in it — as K.caixoes' —, their steps up into the masonry; without, the tile over its bare face.
    // Its crown, coffers and all, never over the ceiling: it springs lower
    K.abobada = function (q) {
      q = q || {}; const T = pinta(q.tile || q.mural ? q : Object.assign({ tile: 'caixao' }, q)); if (!T || T.trim) return false; const r = q.r || [-S.W / 2, -S.D / 2, S.W / 2, S.D / 2], z = (q.eixo || 'z') === 'z'; const cor = linCor(q.cor), corte = q.corte === undefined ? 'olho' : q.corte;
      const a = (z ? r[2] - r[0] : r[3] - r[1]) / 2, L = z ? r[3] - r[1] : r[2] - r[0], c0 = z ? (r[0] + r[2]) / 2 : (r[1] + r[3]) / 2, l0 = z ? r[1] : r[0]; const fl = Math.min(q.flecha || a, a), R = (a * a + fl * fl) / (2 * fl), fu = q.fundo || 0; const y = Math.min(q.y === undefined ? 1e9 : q.y, S.H - 0.04 - fu - fl), yc = y + fl - R, tm = Math.asin(lim(a / R, 0, 1)); const arc = 2 * tm * R;
      const P = (t, s, h) => { const c = c0 + (R + h) * Math.sin(t), o = yc + (R + h) * Math.cos(t); return z ? [c, o, l0 + s] : [l0 + s, o, c]; }, N = t => (z ? [-Math.sin(t), -Math.cos(t), 0] : [0, -Math.cos(t), -Math.sin(t)]), Tg = t => (z ? [Math.cos(t), -Math.sin(t), 0] : [0, -Math.sin(t), Math.cos(t)]), E = z ? [0, 0, 1] : [1, 0, 0];
      ob.abobada = { y, yc, R, flecha: fl, cume: y + fl, r };
      const m = T.tile ? T.tile.m : T.mural.m; const beira = t => 1 - 0.34 * Math.exp(-(tm - Math.abs(t)) * R / 0.3);
      if (!fu) return faz(() => { const M = malha(T.set, corte); const nt = Math.max(12, Math.ceil(arc / 0.3)), ts = Array.from({ length: nt + 1 }, (_, i) => -tm + 2 * tm * i / nt), ss = cortes(0, L, 1.0); const conta = (l, p) => { const n = Math.max(1, Math.round(l / p)); return Math.abs(l / n / p - 1) < 0.1 ? l / n : p; }; /* (whole repeats only where they keep the figure's measure: a small vault pulled its stars half as long again, L-2334) */ const mu = T.tile ? conta(arc, m[0]) : arc, mv = T.tile ? conta(L, m[1]) : L, du = T.tile ? (Math.round(arc / mu) - arc / mu) / 2 : 0; const U = T.mural ? T.mural.uv : [0, 0, 1, 1];
        M.grade(ts.length, ss.length, (i, j) => { const u = (ts[i] + tm) * R / mu + du, v = 1 - ss[j] / mv; return [P(ts[i], ss[j], 0), N(ts[i]), T.mural ? mix(U[0], U[2], u) : u, T.mural ? mix(U[1], U[3], v) : v, beira(ts[i])]; }, null, cor); });
      let nu = q.nu || Math.max(1, Math.round(arc / m[0])); if (!q.nu && nu % 2 === 0) nu += arc / m[0] > nu ? 1 : -1; const nv = q.nv || Math.max(1, Math.round(L / (arc / nu))); const cw = 2 * tm / nu, cd = L / nv; // (an odd number across: a coffer at the crown)
      // (octagons: oito = { octo: [[apothem, depth], ...], losango: the same for the coffer that four corners make, by its distance from the corner },
      // from the rib inward — from there in, the ground lies that deep —, in parts of the tile and of fundo; every corner is a point of the
      // barrel, so that nothing gapes)
      if (q.oito) { const oc = q.oito.octo, lo = q.oito.losango || [], K8 = Math.tan(Math.PI / 8), r2 = Math.SQRT2, tom = n => 0.82 + 0.05 * n;
        const gira = (x, y, k) => { x -= 0.5; y -= 0.5; for (let n = 0; n < k; n++) [x, y] = [-y, x]; return [x + 0.5, y + 0.5]; }, canto = (a, k) => (k & 1 ? gira(0.5 + a * K8, 0.5 + a, k >> 1) : gira(0.5 + a, 0.5 + a * K8, k >> 1));
        for (let j = 0; j < nv; j++) faz(() => { const M = malha(T.set, corte);
          for (let i = 0; i < nu; i++) { const t0 = -tm + i * cw, s0 = j * cd, at = (p, h) => P(t0 + p[0] * cw, s0 + p[1] * cd, h * fu), luz = (p, c) => c * beira(t0 + p[0] * cw);
            const meio = (a, b, t) => [mix(a[0], b[0], t), mix(a[1], b[1], t)]; // (each side in two, its middle on the barrel as well: half a metre of straight chord hangs a centimetre under it)
            const chapa = (a, b, c, d, h, k) => { const v = [a, b, meio(a, c, 0.5), meio(b, d, 0.5), c, d]; M.grade(2, 3, (x, y) => { const p = v[y * 2 + x]; return [at(p, h), N(t0 + p[0] * cw), p[0], 1 - p[1], luz(p, k)]; }, null, cor); };
            const degrau = (a, b, h0, h1, para, k) => { const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], nn = N(t0 + m[0] * cw), e = sub(at(para, h1), at(m, h1)), f = pto(e, nn), n = un(e.map((x, q) => x - nn[q] * f)); M.grade(3, 2, (x, y) => { const p = meio(a, b, x / 2), d = y ? 0.05 : 0; return [at(p, y ? h1 : h0), n, mix(p[0], para[0], d), 1 - mix(p[1], para[1], d), luz(p, y ? k * 0.7 : k)]; }, null, cor); };
            const a0 = oc[0][0], l0_ = lo.length ? lo[0][0] * r2 : 0; for (let k = 0; k < 4; k++) { const V1 = canto(a0, 2 * k), V2 = canto(a0, 2 * k + 1), g = (x, y) => gira(x, y, k), C1 = g(1, 1 - l0_), C2 = g(1 - l0_, 1); chapa(g(0.5 + a0, 0.5), g(1, 0.5), V1, C1, 0, 1); if (k & 1) chapa(C1, V1, C2, V2, 0, 1); else chapa(V1, C1, V2, C2, 0, 1); // (cut the way that spans less of the curve)
              chapa(V2, C2, g(0.5, 0.5 + a0), g(0.5, 1), 0, 1);
              lo.forEach((q, n) => { const Z = g(1, 1), l = q[0] * r2, a = g(1, 1 - l), b = g(1 - l, 1), x = lo[n + 1]; degrau(a, b, n ? lo[n - 1][1] : 0, q[1], Z, 0.95 - 0.08 * n); if (x) chapa(a, g(1, 1 - x[0] * r2), b, g(1 - x[0] * r2, 1), q[1], tom(n)); else chapa(a, Z, b, Z, q[1], tom(n)); }); }
            oc.forEach((q, n) => { const x = oc[n + 1], c = [0.5, 0.5]; for (let k = 0; k < 8; k++) { const a = canto(q[0], k), b = canto(q[0], (k + 1) % 8); degrau(a, b, n ? oc[n - 1][1] : 0, q[1], c, 0.95 - 0.08 * n); if (x) chapa(a, canto(x[0], k), b, canto(x[0], (k + 1) % 8), q[1], tom(n)); else chapa(a, c, b, c, q[1], tom(n)); } }); } });
        if (q.modelo) for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const t = -tm + (i + 0.5) * cw; K.modelo(q.modelo, { m: K.posto(P(t, (j + 0.5) * cd, fu), { z: N(t), y: E, k: q.kModelo }), corte, cor: q.corModelo }); }
        return true; }
      const bq = q.quadro === undefined ? 0.13 : q.quadro, dg = q.degrau === undefined ? 0.05 : q.degrau; const TR = q.trim ? pinta({ trim: q.trim }) : null; const D0 = 0, D1 = fu * 0.5, D2 = fu;
      for (let j = 0; j < nv; j++) faz(() => { const M = malha(T.set, corte), MR = TR ? malha(TR.set, corte) : M;
        for (let i = 0; i < nu; i++) { const t0 = -tm + i * cw, s0 = j * cd; const at = (x, w, h) => P(t0 + x * cw, s0 + w * cd, h), uv = q.metro ? (x, w) => [(i + x) * cw * R / m[0], -(j + w) * cd / m[1]] : (x, w) => [x, 1 - w]; /* (metro: plain stone in its own metres, L-2337) */ const luz = x => beira(t0 + x * cw);
          const chapa = (x0, x1, w0, w1, h, c) => { const n = Math.max(1, Math.ceil((x1 - x0) * cw * R / 0.24)); M.grade(n + 1, 2, (u, v) => { const x = mix(x0, x1, u / n), w = v ? w1 : w0, t = uv(x, w); return [at(x, w, h), N(t0 + x * cw), t[0], t[1], c * luz(x)]; }, null, cor); };
          const anel = (p, s, h, c) => { chapa(p, 1 - p, p, s, h, c); chapa(p, 1 - p, 1 - s, 1 - p, h, c); chapa(p, s, s, 1 - s, h, c); chapa(1 - s, 1 - p, s, 1 - s, h, c); }; anel(0, bq, D0, 1); anel(bq, bq + dg, D1, 0.76);
          { const p = bq + dg, n = 5; M.grade(n, n, (u, v) => { const x = mix(p, 1 - p, u / (n - 1)), w = mix(p, 1 - p, v / (n - 1)), e = Math.min(u, n - 1 - u, v, n - 1 - v); const t = uv(x, w); return [at(x, w, D2), N(t0 + x * cw), t[0], t[1], [0.54, 0.82, 0.94][e] * luz(x)]; }, null, cor); }
          // (the steps' sides, facing the coffer's middle)
          const degrau = (p, h0, h1, c0v, c1v) => { for (const k of [0, 1]) { const x = k ? 1 - p : p, tg = Tg(t0 + x * cw), nn = tg.map(c => (k ? -c : c)), l = (1 - 2 * p) * cd;
              MR.grade(2, 2, (u, v) => { const w = u ? 1 - p : p; const t = TR ? [(u ? 0.5 : -0.5) * l / (TR.trim.len * (h1 - h0) / TR.trim.h), mix(TR.trim.v[0], TR.trim.v[1], v ? 0.99 : 0.01)] : [x + (k ? -1 : 1) * (v ? 0.035 : 0), 1 - w]; return [at(x, w, v ? h1 : h0), nn, t[0], t[1], v ? c1v : c0v]; }, null, cor);
              const w = k ? 1 - p : p, n = Math.max(1, Math.ceil((1 - 2 * p) * cw * R / 0.24)), la = (1 - 2 * p) * cw * R, ne = E.map(c => (k ? -c : c));
              MR.grade(n + 1, 2, (u, v) => { const x2 = mix(p, 1 - p, u / n); const t = TR ? [(u / n - 0.5) * la / (TR.trim.len * (h1 - h0) / TR.trim.h), mix(TR.trim.v[0], TR.trim.v[1], v ? 0.99 : 0.01)] : [x2, 1 - w - (k ? -1 : 1) * (v ? 0.035 : 0)]; return [at(x2, w, v ? h1 : h0), ne, t[0], t[1], v ? c1v : c0v]; }, null, cor); } };
          degrau(bq, D0, D1, 0.95, 0.62); degrau(bq + dg, D1, D2, 0.85, 0.5); } });
      if (q.modelo) for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const t = -tm + (i + 0.5) * cw; K.modelo(q.modelo, { m: K.posto(P(t, (j + 0.5) * cd, D2), { z: N(t), y: E, k: q.kModelo }), corte, cor: q.corModelo }); }
      return true; };

    // ---- an arch on a side: the strip round a centre (u, y), its foot at the radius raio, w wide, out sai, from the angle de to ate (0 the right
    // of who looks at the wall, π the left: a half circle), its section as K.moldura's — [[out, across, (v)], ...]
    K.arco = function (lf, q) {
      const F = lado(lf), T = pinta({ trim: q.trim }); if (!F || !T) return false; const w = q.w || T.trim.h, sai = q.sai === undefined ? 0.08 : q.sai, a0 = q.de === undefined ? 0 : q.de, a1 = q.ate === undefined ? Math.PI : q.ate, R = q.raio, cor = linCor(q.cor), corte = q.corte === undefined ? 'olho' : q.corte;
      return faz(() => { const M = malha(T.set, corte); const s0 = q.fundo || 0; const E = q.perfil ? q.perfil.map(p => p.slice()) : [[s0, 0, 0.004], [sai, 0, 0.01], [sai, w, 0.99], [0, w, 1]]; let comp = 0; const LL = [0]; for (let i = 1; i < E.length; i++) { comp += Math.hypot(E[i][0] - E[i - 1][0], E[i][1] - E[i - 1][1]); LL.push(comp); }
        const V = i => mix(T.trim.v[0], T.trim.v[1], E[i][2] === undefined ? LL[i] / comp : E[i][2]); const Lm = (a1 - a0) * (R + w / 2), len0 = T.trim.len * w / T.trim.h, k = Math.max(1, Math.round(Lm / len0)), len = Math.abs(Lm / k / len0 - 1) < 0.14 ? Lm / k : len0; const n = q.n || Math.max(6, Math.ceil(Lm / 0.16));
        for (let g = 0; g + 1 < E.length; g++) { const p = E[g], s = E[g + 1]; const ds = s[0] - p[0], da = s[1] - p[1], l = Math.hypot(ds, da); if (l < 1e-5) continue; const ns = da / l, na = -ds / l;
          M.grade(n + 1, 2, (i, j) => { const e = j ? s : p, t = mix(a0, a1, i / n), c = Math.cos(t), z = Math.sin(t), ra = R + e[1]; return [pt(F, q.u + c * ra, q.y + z * ra, e[0]), nor(F, c * na, z * na, ns), ((i / n) - 0.5) * Lm / len, V(g + j), na < -0.5 ? 0.72 : 1]; }, null, cor); } }); };

    // ---- a beam from a to b, its section [w, h] (h the way of cima), a strip or a tile along it; pontas: its two ends closed
    K.trave = function (a, b, sec, q) {
      q = q || {}; const T = pinta(q); if (!T) return false; const cor = linCor(q.cor), corte = q.corte === undefined ? 'olho' : q.corte;
      return faz(() => { const M = malha(T.set, corte); if (corte === 'trama') M.sombra = true; const d = sub(b, a), L = Math.hypot(...d), t = un(d); let r = cruz(t, q.cima || (Math.abs(t[1]) > 0.95 ? [0, 0, 1] : [0, 1, 0])); r = un(r); const u = cruz(r, t); const w = sec[0] / 2, h = sec[1] / 2;
        const C = [[r, w, u, h], [u, h, r.map(c => -c), w], [r.map(c => -c), w, u.map(c => -c), h], [u.map(c => -c), h, r, w]]; const ts = cortes(0, L, 1.0);
        for (const [n, dn, v, dv] of C) { const H = dv * 2; const uv = T.trim ? (s, k) => [(s - L / 2) / (T.trim.len * H / T.trim.h), mix(T.trim.v[0], T.trim.v[1], k ? 0.996 : 0.004)] : T.mural ? (s, k) => [mix(T.mural.uv[0], T.mural.uv[2], s / L), mix(T.mural.uv[1], T.mural.uv[3], k)] : (s, k) => [s / T.tile.m[0], (k * H + dn) / T.tile.m[1]];
          M.grade(ts.length, 2, (i, j) => { const s = ts[i], k = j ? dv : -dv, e = uv(s, j); return [[0, 1, 2].map(c => a[c] + t[c] * s + n[c] * dn + v[c] * k), n, e[0], e[1], n[1] < -0.5 ? 0.82 : 1]; }, null, cor); }
        if (q.pontas) for (const [o, s] of [[a, -1], [b, 1]]) M.grade(2, 2, (i, j) => { const e = [0, 1, 2].map(c => o[c] + r[c] * (i ? w : -w) + u[c] * (j ? h : -h)); const k = T.trim ? [i * 0.05, mix(T.trim.v[0], T.trim.v[1], j ? 0.7 : 0.3)] : T.mural ? [i, j] : [i * sec[0] / T.tile.m[0], j * sec[1] / T.tile.m[1]]; return [e, t.map(c => c * s), k[0], k[1], 0.9]; }, null, cor); }); };

    // ---- bars across a window (never a door), in the thickness of its wall, where no arm goes by: upright every passo, a flat band every faixa of
    // height; the metal is the recipe's cor (iron only where its people has iron)
    K.grade = function (lf, v, q) {
      const F = lado(lf); q = q || {}; if (!F || !v || v.tipo !== 'janela' || !pinta({ tile: q.tile || 'liso' })) return false; const e = (q.sec || 0.026) / 2, f = q.fundo || 0.09, L = v.u1 - v.u0, H = v.y1 - v.y0, n = Math.max(2, Math.round(L / (q.passo || 0.2))), m = Math.max(2, Math.round(H / (q.faixa || 0.6)));
      const bar = (u0, u1, y0, y1, r, faces) => { const a = pt(F, u0, y0, -f - r), b = pt(F, u1, y1, -f + r), x = Math.abs(F.n[0]) > 0.5; K.bloco([Math.min(a[0], b[0]), y0, Math.min(a[2], b[2]), Math.max(a[0], b[0]), y1, Math.max(a[2], b[2])], { tile: q.tile || 'liso', cor: q.cor, corte: 'olho', faces: faces === 'alto' ? 'xXzZ' : x ? 'xXyY' : 'zZyY' }); };
      for (let i = 1; i < n; i++) { const u = v.u0 + L * i / n; bar(u - e, u + e, v.y0, v.y1, e, 'alto'); } for (let j = 1; j < m; j++) { const y = v.y0 + H * j / m; bar(v.u0, v.u1, y - e * 1.5, y + e * 1.5, e * 0.6); }
      (ob.grades = ob.grades || []).push({ lado: lf, vao: v, fundo: f, sec: e * 3 }); return true;
    };
    // ---- the cloth of a window somebody sleeps under (a window alone, never a door; whoever asks for it has the wool: S.tem('la')): a valance caught up in swags at the lintel and, on each
    // side, a fall of the same, gathered in folds and tied back to the jamb — all of it inside the opening, whose middle half stays free to the light. q: tile and cor, the cloth; escala: how
    // many times smaller its figure is than on a wall; ate: how low the falls come; laco: the strip of the tie; sem: the sides with no fall (-1, 1), where a flame stands (D-1095n)
    K.cortina = function (f, v, q) {
      const F = lado(f); q = Object.assign({ escala: 1.9, ate: 0.92 }, q); const T = pinta(q); if (!F || !v || v.tipo !== 'janela' || !T || !T.tile) return false;
      const L = v.u1 - v.u0 - 0.03, y1 = v.y1 - 0.012, pe = Math.max(v.y0 + 0.02, q.ate), h = y1 - pe, uv = (l, y) => [l * q.escala / T.tile.m[0], y * q.escala / T.tile.m[1]], n = Math.max(2, Math.round(L / 0.5)), cai = a => Math.abs(Math.sin(Math.PI * n * a));
      K.superficie({ tile: q.tile, cor: q.cor, nu: n * 12, nv: 7, dupla: true, f: (a, b) => pt(F, v.u0 + 0.015 + a * L, y1 - (0.17 + 0.17 * cai(a) ** 0.7) * (1 - b), -0.038 + 0.030 * Math.sin(Math.PI * (1 - b) * 0.8) * cai(a) + 0.005 * Math.sin((1 - b) * 17 + cai(a) * 3) * cai(a)), uv: (a, b) => uv(a * L * 1.15, b * 0.42) });
      const no = pe + h * 0.27, w1 = Math.min(0.33, L * 0.22), w0 = w1 * 0.4, larga = y => w0 + (y > no ? (w1 - w0) * ((y - no) / (y1 - no)) ** 0.8 : w0 * 0.7 * ((no - y) / (no - pe)) ** 0.7);
      if (h > 0.8) for (const d of [1, -1]) { if (q.sem && q.sem.includes(-d)) continue; const u0 = d > 0 ? v.u0 + 0.012 : v.u1 - 0.012, u = a => (d > 0 ? a : 1 - a); // (d: which way the fall comes out of its jamb)
        K.superficie({ tile: q.tile, cor: q.cor, nu: 40, nv: 12, dupla: true, f: (a, b) => { const y = pe + b * h, w = larga(y); return pt(F, u0 + d * u(a) * w, y, -0.085 + (0.008 + 0.055 * w) * Math.sin(a * Math.PI * 11 + (y > no ? 0 : 0.5))); }, uv: (a, b) => uv(a * w1 * 1.9, b * h) });
        if (q.laco) K.superficie({ trim: q.laco, nu: 6, nv: 1, f: (a, b) => pt(F, u0 + d * u(a) * w0 * 1.09, no - 0.022 + b * 0.044 + 0.03 * (1 - u(a)), -0.079 + 0.034 * Math.sin(Math.PI * a)), uv: (a, b) => { const t = pinta({ trim: q.laco }).trim; return [a * 0.142 / t.len, mix(t.v[0], t.v[1], 0.35 + b * 0.3)]; } }); }
      (ob.cortinas = ob.cortinas || []).push({ lado: F.lado, vao: v }); return true;
    };

    // ---- the hall open to its rafters: the two slopes from the walls to the ridge, the walls' faces taken up to them over the eaves
    if (S.telhado === undefined) S.telhado = S.p && S.m ? Sa.telhado(S.p, S.m, S) : null; const Te = S.telhado; const Pt = (u, y, v) => (Te.ao === 'x' ? [u, y, v] : [v, y, u]), hT = v => (Te.ao === 'x' ? Te.y(0, v) : Te.y(v, 0));
    // (the lanterns: their openings along the ridge and across it — [u0, v0, u1, v1] —, for the slopes and the rafters)
    if (S.lanternas === undefined) S.lanternas = S.p && S.m ? Sa.lanternas(S.p, S.m, S) : []; const Lz = S.lanternas, vao = l => (Te && Te.ao === 'z' ? [l.z0, l.x0, l.z1, l.x1] : [l.x0, l.z0, l.x1, l.z1]);
    // (tile: the planks, their own way along the slope — v up it —; desce: a hair under what the shell draws; empena: the tile of the gables and of
    // the knees over the eaves)
    K.aguas = function (q) {
      q = q || {}; if (!Te) return false; const T = pinta(q); if (!T || T.trim) return false; const cor = linCor(q.cor), corte = q.corte === undefined ? 'olho' : q.corte, dn = q.desce === undefined ? 0.05 : q.desce;
      faz(() => { const M = malha(T.set, corte), m = T.tile ? T.tile.m : T.mural.m; for (const s of [-1, 1]) { const vb = s < 0 ? Te.v0 : Te.v1, yb = hT(vb), dv = Te.at - vb, dy = Te.cume - yb, L = Math.hypot(dv, dy); let n = [0, 0, 0]; { const k = Pt(0, -Math.abs(dv) / L, (dy * Math.sign(dv)) / L); n = k; }
          const H = Lz.map(l => { const q = vao(l), e = [q[1], q[3]].map(v => lim((v - vb) / dv, 0, 1) * L); return [q[0], Math.min(...e), q[2], Math.max(...e)]; }); const us = cortes(Te.u0, Te.u1, 1.0, H.flatMap(h => [h[0], h[2]])), ks = cortes(0, L, 1.0, H.flatMap(h => [h[1], h[3]]));
          M.grade(us.length, ks.length, (i, j) => { const t = ks[j] / L; return [Pt(us[i], yb + dy * t - dn, vb + dv * t), n, us[i] / m[0], ks[j] / m[1], 1 - 0.3 * Math.exp(-ks[j] / 0.4) - 0.18 * Math.exp(-(L - ks[j]) / 0.5)]; }, H.length ? (i, j) => { const u = (us[i] + us[i + 1]) / 2, k = (ks[j] + ks[j + 1]) / 2; return !H.some(h => u > h[0] && u < h[2] && k > h[1] && k < h[3]); } : null, cor); } });
      const Tg = q.empena === false ? null : pinta({ tile: q.empena || q.tile }); if (Tg && Tg.tile) faz(() => { const M = malha(Tg.set, corte), m = Tg.tile.m, s0 = q.sai === undefined ? 0.02 : q.sai;
        // (each gable: its field up from the eaves in standing strips, cut by the slope)
        for (const e of [-1, 1]) { const u = (e < 0 ? Te.u0 : Te.u1) - e * s0, n = Pt(-e, 0, 0); const vs = cortes(Te.v0, Te.v1, 0.6, [Te.at]); M.grade(vs.length, 2, (i, j) => { const v = vs[i], y = j ? Math.max(S.H, hT(v) - dn + 0.01) : S.H; return [Pt(u, y, v), n, -e * v / m[0], y / m[1], j ? 0.82 : 1]; }, null, cor); }
        for (const e of [-1, 1]) { const v = (e < 0 ? Te.v0 : Te.v1) - e * s0, y1 = hT(e < 0 ? Te.v0 : Te.v1) - dn; if (y1 < S.H + 0.02) continue; const us = cortes(Te.u0, Te.u1, 1.0); M.grade(us.length, 2, (i, j) => [Pt(us[i], j ? y1 : S.H, v), Pt(0, 0, -e), us[i] / m[0], (j ? y1 : S.H) / m[1], 0.9], null, cor); } });
      return true; };
    // (the rafters under them, a pair every passo metres — or at the places us along the ridge —, and the ridge's own beam)
    K.caibros = function (q) {
      q = q || {}; if (!Te) return false; const sec = q.sec || [0.12, 0.16], L = Te.u1 - Te.u0; const n = Math.max(1, Math.round(L / (q.passo || 1.2))), us = q.us || Array.from({ length: n + 1 }, (_, i) => Te.u0 + 0.1 + (L - 0.2) * i / n), dn = (q.desce === undefined ? 0.05 : q.desce) + sec[1] / 2; let ok = true;
      // (at a lantern the rafters end at the trimmers round it — two along the ridge's way, a pair down the slopes at its ends —, and the ridge's beam too)
      const o = { tile: q.tile, trim: q.trim, cor: q.cor, corte: q.corte }, H = Lz.map(vao), e = sec[0] / 2; const viga = (a, b, s, w) => { ok = K.trave(a, b, s, w) && ok; };
      for (const u of us) { const h = H.find(p => u > p[0] - sec[0] * 1.5 && u < p[2] + sec[0] * 1.5); for (const vb of [Te.v0, Te.v1]) { const v = h ? (vb < Te.at ? h[1] - e : h[3] + e) : Te.at; viga(Pt(u, hT(vb) - dn, vb), Pt(u, (h ? hT(v) : Te.cume) - dn, v), sec, o); } }
      for (const h of H) { for (const v of [h[1] - e, h[3] + e]) viga(Pt(h[0] - sec[0], hT(v) - dn, v), Pt(h[2] + sec[0], hT(v) - dn, v), sec, o); for (const u of [h[0] - e, h[2] + e]) for (const v of [h[1] - e, h[3] + e]) viga(Pt(u, hT(v) - dn, v), Pt(u, Te.cume - dn, Te.at), sec, o); }
      if (q.cumeeira !== false) { const y = Te.cume - dn - sec[1] * 0.7; let a = Te.u0; const w = Object.assign({}, o, q.trimCume ? { trim: q.trimCume, tile: undefined } : {}); for (const [b, c] of H.slice().sort((p, k) => p[0] - k[0]).map(h => [h[0] - e, h[2] + e]).concat([[Te.u1, 0]])) { viga(Pt(a, y, Te.at), Pt(b, y, Te.at), q.secCume || [sec[0] * 1.8, sec[1] * 1.8], w); a = c; } }
      return ok; };
    // ---- the lantern: its shaft's four faces, from the ceiling — or the open slopes — up to the sill, in a tile or a wall's painting (tile, cor); a
    // band under the sill (faixa: a strip, hFaixa its height, corFaixa); a frame of four beams round its rim, under the ceiling (trim or
    // tileAro, corTrim, sec [across, down])
    const borda = (x, z) => (Te ? (Te.ao === 'x' ? hT(z) : hT(x)) : S.H);
    K.lanterna = function (q) {
      q = q || {}; if (!Lz.length) return false; let ok = false; const corte = q.corte === undefined ? 'olho' : q.corte, dn = q.desce === undefined ? 0.03 : q.desce, i0 = 0.012;
      for (const l of Lz) { const xm = (l.x0 + l.x1) / 2, zm = (l.z0 + l.z1) / 2; const a = l.x0 + i0, b = l.x1 - i0, c = l.z0 + i0, d = l.z1 - i0; const T = pinta(q), cor = linCor(q.cor), Fx = q.faixa ? pinta({ trim: q.faixa }) : null, hf = q.hFaixa || 0.3;
        const lados = [[[a, c], [b, c], [0, 0, 1]], [[b, c], [b, d], [-1, 0, 0]], [[b, d], [a, d], [0, 0, -1]], [[a, d], [a, c], [1, 0, 0]]];
        if (T && !T.trim) { ok = true; faz(() => { const M = malha(T.set, corte); for (const [p, e, n] of lados) { const L = Math.hypot(e[0] - p[0], e[1] - p[1]), us = cortes(0, L, 0.6, [L / 2]), P = u => [p[0] + (e[0] - p[0]) * u / L, p[1] + (e[1] - p[1]) * u / L]; const m = T.tile ? T.tile.m : null, U = T.mural ? T.mural.uv : null, H = l.y1 - l.y;
            M.grade(us.length, 5, (i, j) => { const [x, z] = P(us[i]), y0 = borda(x, z) - dn, y = mix(y0, l.y1, j / 4); return [[x, y, z], n, m ? us[i] / m[0] : mix(U[0], U[2], us[i] / L), m ? (y - l.y) / m[1] : mix(U[1], U[3], lim((y - l.y) / H, 0, 1)), 1 - 0.1 * (1 - j / 4)]; }, null, cor); } }); }
        if (Fx) { ok = true; faz(() => { const M = malha(Fx.set, corte), cf = linCor(q.corFaixa); for (const [p, e, n] of lados) { const L = Math.hypot(e[0] - p[0], e[1] - p[1]), n0 = Math.max(1, Math.round(L / (Fx.trim.len * hf / Fx.trim.h))); M.grade(2, 2, (i, j) => [[mix(p[0], e[0], i) + n[0] * 0.01, l.y1 - (j ? 0.02 : hf + 0.02), mix(p[1], e[1], i) + n[2] * 0.01], n, i * n0, mix(Fx.trim.v[0], Fx.trim.v[1], j ? 0.996 : 0.004), 1], null, cf); } }); }
        if (q.trim || q.tileAro) { const sec = q.sec || [0.2, 0.16], w = sec[0] / 2, h = sec[1] / 2, o = { trim: q.trim, tile: q.trim ? undefined : q.tileAro, cor: q.corTrim, corte, pontas: 1 }; const A = [l.x0 - w, l.z0 - w, l.x1 + w, l.z1 + w], y = (x, z) => borda(x, z) - dn - h; const linha = pts => { for (let k = 0; k + 1 < pts.length; k++) ok = K.trave([pts[k][0], y(...pts[k]), pts[k][1]], [pts[k + 1][0], y(...pts[k + 1]), pts[k + 1][1]], sec, o) || ok; };
          // (the beams across the slopes break at the ridge; the two along it go over their ends)
          const rx = Te && Te.ao === 'x'; for (const x of [A[0], A[2]]) linha(rx ? [[x, A[1] + w], [x, zm], [x, A[3] - w]] : [[x, A[1] - w], [x, A[3] + w]]); for (const z of [A[1], A[3]]) linha(rx || !Te ? [[rx ? A[0] - w : A[0] + w, z], [rx ? A[2] + w : A[2] - w, z]] : [[A[0] + w, z], [xm, z], [A[2] - w, z]]); } }
      return ok; };
    // (what is left of the rectangle r — a ceiling's field, a panel — round the lanterns, a margin folga round each, piece by piece to f)
    K.emVolta = function (r, f, folga) { const e = folga || 0, L = Sa.fora(r, Lz.map(l => [l.x0 - e, l.z0 - e, l.x1 + e, l.z1 + e])); if (f) for (const q of L) f(q); return L; };
    void nor; void secao; void pto;
  });
})(window.G);
