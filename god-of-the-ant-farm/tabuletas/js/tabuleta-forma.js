'use strict';
// ============================================================
//  tabuleta-forma: a tábua (os cantos redondos, o chanfro, as quinas gastas),
//  a moeda da força e os cacos (a tábua partida de uma vez por todas: os mesmos
//  cortes servem à racha, que os mostra, e à quebra, que os separa).
//  Atributo «lado»: 0 a cara, 1 as costas, 2 a beira.
// ============================================================
(function (T) {
  const Tb = T.Tabuleta, F = Tb.Forma = {}, L = 1, A = 1.4, E = .075, R = .06, CH = .013;
  const h1 = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

  // o contorno, no sentido contrário ao do relógio, com a normal de fora
  function contorno(enc) {
    const p = [], r = R - enc * .6, w = L / 2 - enc, h = A / 2 - enc, q = 6, canto = (cx, cy, a0) => { for (let i = 0; i <= q; i++) { const a = a0 + i / q * Math.PI / 2;
      p.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r, Math.cos(a), Math.sin(a)]); } };
    const reta = (n, ax, ay, bx, by, nx, ny) => { for (let i = 1; i < n; i++) p.push([ax + (bx - ax) * i / n, ay + (by - ay) * i / n, nx, ny]); };
    canto(w - r, h - r, 0); reta(5, w - r, h, -w + r, h, 0, 1); canto(-w + r, h - r, Math.PI / 2); reta(7, -w, h - r, -w, -h + r, -1, 0);
    canto(-w + r, -h + r, Math.PI); reta(5, -w + r, -h, w - r, -h, 0, -1); canto(w - r, -h + r, Math.PI * 1.5); reta(7, w, -h + r, w, h - r, 1, 0); return p;
  }
  F.contorno = contorno;

  function monta(pos, nor, uv, lado, idx, mais) {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
      g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('lado', new THREE.Float32BufferAttribute(lado, 1));
    for (const k in mais || {}) g.setAttribute(k, new THREE.Float32BufferAttribute(mais[k], 1)); if (idx) g.setIndex(idx); g.computeBoundingSphere(); return g;
  }

  let tabua = null;
  F.tabua = function () {
    if (tabua) return tabua; const pos = [], nor = [], uv = [], lado = [], idx = [];
    const v = (x, y, z, n, l) => { pos.push(x, y, z); const m = Math.hypot(...n) || 1; nor.push(n[0] / m, n[1] / m, n[2] / m); uv.push(x + .5, (y + .7) / 1.4); lado.push(l); return pos.length / 3 - 1; };
    const Z = E / 2, P = contorno(0).length;
    // o gasto: as quinas perderam um pouco, nunca igual nas quatro
    const anel = (enc, z, nz, l, gasto) => { const o = pos.length / 3;
      contorno(enc).forEach((p, i) => { const c = Math.min(1, Math.abs(p[2] * p[3]) * 2.4), g = gasto * (.35 + c) * (.3 + h1(i * 3.7 + (z > 0 ? 1 : 9))) * .005;
        v(p[0] - p[2] * g, p[1] - p[3] * g, z - Math.sign(z) * g * .9, [p[2] * (1 - Math.abs(nz)), p[3] * (1 - Math.abs(nz)), nz], l); }); return o; };
    const liga = (a, b) => { for (let i = 0; i < P; i++) { const j = (i + 1) % P; idx.push(a + i, b + i, b + j, a + i, b + j, a + j); } };
    const tampa = (a, frente) => { const c = v(0, 0, frente ? Z : -Z, [0, 0, frente ? 1 : -1], frente ? 0 : 1); for (let i = 0; i < P; i++) { const j = (i + 1) % P;
      frente ? idx.push(c, a + i, a + j) : idx.push(c, a + j, a + i); } };
    tampa(anel(CH, Z, 1, 0, 0), true);
    const a = [anel(CH, Z, .92, 2, 0), anel(CH * .32, Z - CH * .28, .62, 2, 1), anel(0, Z - CH, .12, 2, .7), anel(0, -Z + CH, -.12, 2, .7), anel(CH * .32, -Z + CH * .28, -.62, 2, 1), anel(CH, -Z, -.92, 2, 0)];
    for (let i = 0; i < 5; i++) liga(a[i], a[i + 1]); tampa(anel(CH, -Z, -1, 1, 0), false);
    return (tabua = monta(pos, nor, uv, lado, idx));
  };

  // a moeda: um disco em relevo que gira; duas caras iguais (na volta, o número já é outro)
  let moeda = null;
  F.moeda = function () {
    if (moeda) return moeda; const pos = [], nor = [], uv = [], lado = [], idx = [], N = 26, r = .104, e = .013;
    const v = (x, y, z, nx, ny, nz, u, w, l) => { pos.push(x, y, z); nor.push(nx, ny, nz); uv.push(u, w); lado.push(l); return pos.length / 3 - 1; };
    for (const s of [1, -1]) { const q = .12, o = pos.length / 3; for (const [x, y] of [[-q, -q], [q, -q], [q, q], [-q, q]]) v(x * s, y, s * e, 0, 0, s, x / .24 + .5, y / .24 + .5, 0);
      idx.push(o, o + 1, o + 2, o, o + 2, o + 3); }
    const o = pos.length / 3; for (let i = 0; i <= N; i++) { const a = i / N * 2 * Math.PI, c = Math.cos(a), s = Math.sin(a); v(c * r, s * r, e * .96, c, s, .3, .5, .5, 2);
      v(c * r, s * r, -e * .96, c, s, -.3, .5, .5, 2); }
    for (let i = 0; i < N; i++) { const a = o + i * 2; idx.push(a, a + 1, a + 3, a, a + 3, a + 2); } return (moeda = monta(pos, nor, uv, lado, idx));
  };

  // o halo: um anel deitado no plano da tábua, um pouco atrás da cara; «uv» x corre pela beira, y sai dela
  let halo = null;
  F.halo = function () {
    if (halo) return halo; const pos = [], nor = [], uv = [], lado = [], idx = [], c = contorno(.008), P = c.length; let s = 0;
      const comp = c.map((p, i) => { const q = c[(i + 1) % P], d = Math.hypot(q[0] - p[0], q[1] - p[1]), a = s; s += d; return a; });
    for (let i = 0; i <= P; i++) { const p = c[i % P], u = i === P ? s : comp[i]; for (const [d, y] of [[-.045, -.25], [0, 0], [.2, 1]]) { pos.push(p[0] + p[2] * d, p[1] + p[3] * d, 0); nor.push(0, 0, 1);
      uv.push(u, y); lado.push(0); } }
    for (let i = 0; i < P; i++) for (let k = 0; k < 2; k++) { const a = i * 3 + k; idx.push(a, a + 3, a + 4, a, a + 4, a + 1); } return (halo = monta(pos, nor, uv, lado, idx));
  };

  // ------------------------------ os cacos ------------------------------
  // vinte pontos, mais juntos onde o golpe pega; cada caco é o que fica mais perto do seu ponto; os cortes tremem como em pedra e madeira
  const N = 20, conj = [];
  function corta(poly, ax, ay, bx, by) {                       // fica com o lado de A na mediatriz de A e B; cada lado do polígono lembra de quem é o corte
    const nx = bx - ax, ny = by - ay, d = (nx * (ax + bx) + ny * (ay + by)) / 2, f = p => nx * p.x + ny * p.y - d, r = [];
    for (let i = 0; i < poly.length; i++) { const p = poly[i], q = poly[(i + 1) % poly.length], a = f(p), b = f(q); if (a <= 0) r.push(p);
      if ((a <= 0) !== (b <= 0)) { const k = a / (a - b), m = { x: p.x + (q.x - p.x) * k, y: p.y + (q.y - p.y) * k, c: a <= 0 ? corta.quem : p.c }; r.push(m); } } return r;
  }
  function trem(a, b, sem, prof) {                             // de a a b, um corte que treme: sempre o mesmo, venha de que lado vier
    const v = a.x < b.x || (a.x === b.x && a.y < b.y), p = v ? a : b, q = v ? b : a; let l = [p, q];
    for (let k = 0; k < prof; k++) { const n = [l[0]]; for (let i = 0; i < l.length - 1; i++) { const u = l[i], w = l[i + 1], d = Math.hypot(w.x - u.x, w.y - u.y),
      j = (h1(sem * 1.73 + k * 13.1 + i * 3.37) - .5) * d * .30; n.push({ x: (u.x + w.x) / 2 - (w.y - u.y) / d * j, y: (u.y + w.y) / 2 + (w.x - u.x) / d * j }, w); } l = n; }
    return v ? l : l.reverse();
  }
  F.cacos = function (qual) {
    qual = (qual | 0) % 3; if (conj[qual]) return conj[qual]; const A0 = new T.Acaso(771 + qual * 97), alvo = [[.05, .12], [-.18, -.2], [.2, .34]][qual], S = [];
    for (let t = 0; S.length < N && t < 4000; t++) { const perto = S.length < 8, a = A0.um() * 6.283, r = perto ? .10 + A0.um() * .30 : 0, x = perto ? alvo[0] + Math.cos(a) * r : (A0.um() - .5) * .96,
      y = perto ? alvo[1] + Math.sin(a) * r : (A0.um() - .5) * 1.34; if (Math.abs(x) < .47 && Math.abs(y) < .67 && S.every(s => Math.hypot(s[0] - x, s[1] - y) > (perto ? .13 : .21) * (t > 1500 ? .7 : 1))) S.push([x,
        y]); }
    const borda = contorno(0).filter((_, i, l) => true).map(p => ({ x: p[0], y: p[1], c: -1 })), Z = E / 2, pos = [], nor = [], uv = [], lado = [], qualC = [], lista = [], cortes = [];
    S.forEach((s, i) => {
      let P = borda; S.forEach((o, j) => { if (j !== i) { corta.quem = j; P = corta(P, s[0], s[1], o[0], o[1]); } }); if (P.length < 3) return;
      const V = [], B = []; for (let k = 0; k < P.length; k++) { const p = P[k], q = P[(k + 1) % P.length];
        if (p.c >= 0) { const l = trem(p, q, Math.min(i, p.c) * 31 + Math.max(i, p.c), Math.hypot(p.x - q.x, p.y - q.y) > .12 ? 3 : 2); if (p.c > i) cortes.push(l);
          for (let m = 0; m < l.length - 1; m++) { V.push(l[m]); B.push(1); } } else { V.push(p); B.push(0); } }
      let cx = 0, cy = 0, ar = 0; for (let k = 0; k < V.length; k++) { const a = V[k], b = V[(k + 1) % V.length], c = a.x * b.y - b.x * a.y; ar += c; cx += (a.x + b.x) * c; cy += (a.y + b.y) * c; } cx /= 3 * ar;
        cy /= 3 * ar; const n = lista.length;
      const poe = (x, y, z, a, b, c, l) => { pos.push(x - cx, y - cy, z); nor.push(a, b, c); uv.push(x + .5, (y + .7) / 1.4); lado.push(l); qualC.push(n); };
      const tri = THREE.ShapeUtils.triangulateShape(V.map(p => new THREE.Vector2(p.x, p.y)), []);
      for (const t of tri) { for (const k of t) poe(V[k].x, V[k].y, Z, 0, 0, 1, 0); for (const k of [t[0], t[2], t[1]]) poe(V[k].x, V[k].y, -Z, 0, 0, -1, 1); }
      for (let k = 0; k < V.length; k++) { const a = V[k], b = V[(k + 1) % V.length], d = Math.hypot(b.x - a.x, b.y - a.y) || 1, nx = (b.y - a.y) / d, ny = -(b.x - a.x) / d, l = B[k] ? 3 : 2;
        if (l === 2) { for (const [p, z] of [[a, Z], [a, -Z], [b, -Z], [a, Z], [b, -Z], [b, Z]]) poe(p.x, p.y, z, nx, ny, 0, l); continue; }
        // a quebra não é um corte de faca: duas voltas no meio da espessura recuam cada uma o seu tanto, e a beira fica lascada
        const fundo = (p, j) => { const z = Z * [1, .42, -.30, -1][j], q = j % 3 ? .003 + .013 * h1(p.x * 91 + p.y * 57 + j * 7.3) : 0, g = Math.hypot(cx - p.x, cy - p.y) || 1; return [p.x + (cx - p.x) / g * q, p.y + (cy - p.y) / g * q, z, q]; };
        for (let j = 0; j < 3; j++) { const a0 = fundo(a, j), a1 = fundo(a, j + 1), b0 = fundo(b, j), b1 = fundo(b, j + 1), dz = a0[2] - a1[2], sobe = (a1[3] + b1[3] - a0[3] - b0[3]) / 2 / dz, nl = Math.hypot(1, sobe);
          for (const p of [a0, a1, b1, a0, b1, b0]) poe(p[0], p[1], p[2], nx / nl, ny / nl, -sobe / nl, l); } }
      const pts = V.filter((_, k) => k % Math.max(1, Math.floor(V.length / 7)) === 0).map(p => [p.x - cx, p.y - cy]);
        lista.push({ x: cx, y: cy, area: Math.abs(ar / 2), pts, raio: Math.max(...V.map(p => Math.hypot(p.x - cx, p.y - cy))) });
    });
    const geo = monta(pos, nor, uv, lado, null, { caco: qualC }); geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e4); return (conj[qual] = { geo, lista, cortes, alvo });
  };
  // as rachas como figura: o vermelho é a proximidade do corte (a racha), o verde a lasca em volta dele
  const riscos = [];
  F.racha = function (qual) {
    qual = (qual | 0) % 3; if (riscos[qual]) return riscos[qual]; const c = document.createElement('canvas'); c.width = 512; c.height = 716; const g = c.getContext('2d'), K = F.cacos(qual); g.fillStyle = '#000';
      g.fillRect(0, 0, 512, 716); g.lineCap = g.lineJoin = 'round'; g.globalCompositeOperation = 'lighter';
    for (const [w, cor] of [[13, '#000c00'], [9, '#001800'], [6, '#103000'], [4, '#300000'], [2.4, '#700000'], [1.2, '#800000']]) for (const l of K.cortes) { g.strokeStyle = cor;
      g.lineWidth = w * (.6 + h1(l.length + l[0].x * 9) * .8); g.beginPath(); l.forEach((p, i) => g[i ? 'lineTo' : 'moveTo']((p.x + .5) * 512, (.7 - p.y) / 1.4 * 716)); g.stroke(); }
    const t = new THREE.CanvasTexture(c); t.anisotropy = 4; return (riscos[qual] = t);
  };
})(window.T = window.T || {});
