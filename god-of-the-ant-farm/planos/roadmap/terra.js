// terra.js — o pintor do formigueiro: a terra, o que as formigas cavaram nela e a luz das lamparinas.
// Não sabe nada do jogo: recebe uma cena (só números) e devolve um canvas. A cavidade é uma conta (uma profundidade por ponto), por isso
// câmaras e túneis em qualquer número se fundem uns nos outros. As fotografias ficam POR BAIXO do canvas, vistas pelos buracos dele:
// chegam quando chegarem, e nada se repinta.
//
// A cena, em px de CSS:
//   w, h; folha (quantos px mede uma folha de terra); chao (altura da superfície; acima dela é o céu) ou null
//   faixas   [{ y, terra: 0…7, luz: [r, g, b] }]                         de cima para baixo; `luz` é a do ambiente, sem lamparina
//   camaras  [{ x, y, w, h, tipo: 'aberta' | 'agora' | 'afresco', brilho, aberto, lado, sem }]   x, y = o centro
//   tuneis   [{ p: [[x, y], …], r, luz, folga }]                          o que já foi cavado (folga: quanto ele alarga e aperta pelo caminho)
//   trilhas  [{ p: [[x, y], …] }]                                         o caminho que ainda se vai cavar
//   lampadas [{ x, y, f, r }]                                             fora as das câmaras
//   calmos   [{ x, y, w, h, f }]                                          onde há letras por cima: a terra fica mais escura e quieta
//   achados  [{ i, x, y, t, g, sem }], objetos: a folha deles             coisas meio enterradas (i = a casa da folha, t = o tamanho, g = a inclinação)
(function () {
  'use strict';
  const T = (window.TERRA = {});
  const { min, max, abs, floor, ceil, round, sqrt, exp, hypot, PI } = Math;
  const lim = (a, b, x) => (x < a ? a : x > b ? b : x);
  const suave = (a, b, x) => {
    x = lim(0, 1, (x - a) / (b - a));
    return x * x * (3 - 2 * x);
  };

  // ---- o acaso de cada coisa sai da sua semente, nunca de um sorteio: a página é igual todas as vezes
  T.semente = s => {
    let h = 2166136261;
    for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619);
    return h >>> 0;
  };
  T.sorte = a => () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };

  // ---- um ruído macio que se repete a cada 64 unidades, lido 4 vezes por unidade
  const LADO = 64,
    NB = 256;
  let R = null;
  function ruidoPronto() {
    if (R) return R;
    const s = T.sorte(7),
      g = new Float32Array(LADO * LADO);
    for (let i = 0; i < g.length; i++) g[i] = s() * 2 - 1;
    R = new Float32Array(NB * NB);
    for (let y = 0; y < NB; y++)
      for (let x = 0; x < NB; x++) {
        const gx = x / 4,
          gy = y / 4,
          ix = floor(gx),
          iy = floor(gy);
        let fx = gx - ix,
          fy = gy - iy;
        fx = fx * fx * (3 - 2 * fx);
        fy = fy * fy * (3 - 2 * fy);
        const a = g[iy * LADO + ix],
          b = g[iy * LADO + ((ix + 1) % LADO)],
          c = g[((iy + 1) % LADO) * LADO + ix],
          d = g[((iy + 1) % LADO) * LADO + ((ix + 1) % LADO)];
        R[y * NB + x] = (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy;
      }
    return R;
  }
  function ru(x, y) {
    x *= 4;
    y *= 4;
    const ix = floor(x),
      iy = floor(y),
      fx = x - ix,
      fy = y - iy,
      a = (iy & 255) * NB,
      b = ((iy + 1) & 255) * NB,
      c = ix & 255,
      d = (ix + 1) & 255;
    const p = R[a + c],
      q = R[b + c];
    return (p + (R[a + d] - p) * fx) * (1 - fy) + (q + (R[b + d] - q) * fx) * fy;
  }
  T.ru = (x, y) => {
    ruidoPronto();
    return ru(x, y);
  };

  // ---- a forma de uma sala: o chão reto, o teto em abóbada. Distância até a parede, positiva dentro
  function sala(u, v, a, b, rt, rb) {
    const r = v < 0 ? rt : rb,
      x = abs(u) - a + r,
      y = abs(v) - b + r;
    return r - min(max(x, y), 0) - (x > 0 ? (y > 0 ? hypot(x, y) : x) : y > 0 ? y : 0);
  }
  // as medidas de uma câmara: a boca (no vidro) e a janela (ao fundo, onde fica a imagem)
  T.medidas = c => {
    const m = min(c.w, c.h),
      an = m * (c.tipo === 'afresco' ? 0.06 : 0.095);
    return { an, jan: { x: c.x - c.w / 2 + an, y: c.y - c.h / 2 + an * 0.8, w: c.w - an * 2, h: c.h - an * 2.5 }, fundo: m * 0.3 };
  };
  // onde fica a lamparina de uma câmara: pousada no chão, no canto de onde se vem
  T.lamparina = c => {
    const m = T.medidas(c);
    return { x: c.x - c.lado * (c.w / 2 - m.an * 2.1), y: c.y + c.h / 2 - m.an * 0.55, h: m.an * 2.3 };
  };

  const tela = (w, h) => {
    const c = document.createElement('canvas');
    c.width = max(1, w);
    c.height = max(1, h);
    return c;
  };
  T.tela = tela;
  let guarda = null; // (as contas grandes reaproveitam a mesma memória)
  function memoria(n) {
    if (!guarda || guarda.n < n) guarda = { n, Z: new Float32Array(n), D: new Float32Array(n), I: new Float32Array(n), K: new Float32Array(n) };
    guarda.Z.fill(0, 0, n);
    guarda.D.fill(-99, 0, n);
    guarda.I.fill(0, 0, n);
    guarda.K.fill(1, 0, n);
    return guarda;
  }

  // ---- a borda ondulada entre duas terras
  const onda = (x, i) => ru(x / 61 + i * 7.7, i * 3.1) * 5 + ru(x / 17 + i * 3.3, i * 9.7) * 1.7;
  // a superfície: quase reta, com o montinho de terra solta da entrada
  T.superficie = (cena, x) => {
    ruidoPronto();
    const m = cena.monte,
      u = m ? (x - m.x) / m.w : 9;
    return (
      cena.chao +
      ru(x / 47, 5.5) * 2.2 +
      ru(x / 9, 2.5) * 0.8 -
      (m && abs(u) < 3 ? m.h * (exp(-u * u) * 1.25 - exp(-u * u * 26) * 0.3) * (1 + 0.1 * ru(x / 3, 8)) : 0)
    );
  };
  function caminho(ctx, cena, i, v) {
    // o contorno do topo da faixa i, em px do canvas, fechado por baixo
    const s = v.s,
      f = cena.faixas[i],
      a = cena.ondas == null ? 1 : cena.ondas;
    ctx.beginPath();
    ctx.moveTo(-9, v.h * s + 9);
    for (let x = -4; x <= v.w + 6; x += 3)
      ctx.lineTo(x * s, ((i === 0 ? (cena.chao == null ? -9 + v.y : T.superficie(cena, x + v.x)) : f.y + onda(x + v.x, i) * a) - v.y) * s);
    ctx.lineTo(v.w * s + 9, v.h * s + 9);
    ctx.closePath();
  }

  // ---- as contas: a profundidade Z, a distância até a boca D (positiva dentro), a claridade própria K de cada farelo, a luz I
  function cavar(cena, v, M, W, H) {
    const { Z, D } = M,
      s = v.s;
    const poe = (i, d, z) => {
      if (d > D[i]) D[i] = d;
      if (z > 0) {
        const o = Z[i];
        if (o <= 0) Z[i] = z;
        else {
          const k = min(z, o) * 0.9,
            h = lim(0, 1, 0.5 + (0.5 * (z - o)) / k);
          Z[i] = o + (z - o) * h + k * h * (1 - h) * 0.5;
        }
      }
    };
    for (const t of cena.tuneis || [])
      for (let j = 1; j < t.p.length; j++) {
        const [ax, ay] = t.p[j - 1],
          [bx, by] = t.p[j],
          r = t.r,
          m = r * 1.35 + 5,
          dx = bx - ax,
          dy = by - ay,
          l2 = dx * dx + dy * dy || 1e-6;
        const x0 = max(0, floor((min(ax, bx) - m - v.x) * s)),
          x1 = min(W, ceil((max(ax, bx) + m - v.x) * s)),
          y0 = max(0, floor((min(ay, by) - m - v.y) * s)),
          y1 = min(H, ceil((max(ay, by) + m - v.y) * s));
        for (let y = y0; y < y1; y++)
          for (let x = x0; x < x1; x++) {
            const px = v.x + (x + 0.5) / s,
              py = v.y + (y + 0.5) / s,
              q = lim(0, 1, ((px - ax) * dx + (py - ay) * dy) / l2),
              e = hypot(px - ax - dx * q, py - ay - dy * q);
            const n = ru(px / (r * 0.55) + 9, py / (r * 0.55)),
              g = r * (1 + 0.24 * ru(px / (r * 1.7), py / (r * 1.7)) + 0.09 * n + (t.folga ? t.folga * ru(px / (r * 5.3) + 3, py / (r * 5.3)) : 0)),
              d = g - e;
            if (d > -6) poe(y * W + x, d, d > 0 ? sqrt(g * g - e * e) * (1.05 + 0.13 * n) : 0);
          }
      }
    for (const c of cena.camaras) {
      if (c.tipo === 'afresco') continue;
      const m = T.medidas(c),
        a = c.w / 2,
        b = c.h / 2,
        k = min(c.w, c.h),
        of = c.sem % 97,
        j = m.jan,
        jx = j.x + j.w / 2 - c.x,
        jy = j.y + j.h / 2 - c.y,
        sobra = 7 + k * 0.082; // (o mais que a borda quebrada passa da medida: sem isto, uma câmara grande sai cortada a régua)
      const x0 = max(0, floor((c.x - a - sobra - v.x) * s)),
        x1 = min(W, ceil((c.x + a + sobra - v.x) * s)),
        y0 = max(0, floor((c.y - b - sobra - v.y) * s)),
        y1 = min(H, ceil((c.y + b + sobra - v.y) * s));
      const rt = min(a, b) * 0.96,
        rb = k * 0.17,
        frente = c.tipo === 'agora';
      for (let y = y0; y < y1; y++)
        for (let x = x0; x < x1; x++) {
          const px = v.x + (x + 0.5) / s,
            py = v.y + (y + 0.5) / s,
            u = px - c.x,
            w = py - c.y,
            calmo = 1 - 0.7 * suave(0.28, 0.42, w / c.h);
          const n1 = ru(px / (k * 0.3) + of, py / (k * 0.3)),
            n2 = ru(px / (k * 0.085), py / (k * 0.085) + of),
            e = (n1 * 0.062 + n2 * 0.02) * k * calmo;
          let dO = sala(u, w, a, b, rt, rb) + e,
            dI = sala(u - jx, w - jy, j.w / 2, j.h / 2, min(j.w, j.h) * 0.46, rb * 0.6) + e * 0.55;
          const pe = suave(0.3, 0.46, w / c.h); // (a beira do chão, contra o vidro, esfarela mais do que o resto)
          if (pe) dO += pe * k * (ru(px / (k * 0.13) + of * 3, 4.5) * 0.026 + ru(px / (k * 0.043), 9.5) * 0.009);
          if (frente) {
            const f = boca(c, px, py, k);
            dO = min(dO, f);
            dI = min(dI, f - m.an * 1.15);
          }
          if (dO < -6) continue;
          let z = 0;
          if (dO > 0) {
            const q = dI >= 0 ? 1 : dO / (dO - dI);
            z = m.fundo * (1 - (1 - q) * (1 - q));
            if (q < 1) z += m.an * (n2 * 0.3 + ru(px / (k * 0.034), py / (k * 0.034)) * 0.11) * min(1, q * 3);
            if (z < 0.01) z = 0.01;
          }
          poe(y * W + x, dO, z);
        }
    }
  }
  // até onde se cavou, numa câmara de agora: uma mordida redonda que avança com as partes prontas
  function boca(c, px, py, k) {
    const x = (px - c.x) * c.lado,
      y = (py - c.y - c.h * 0.08) / c.h;
    return (
      (c.w * (c.aberto - 0.5) - x - y * y * k * 0.75) * 0.93 +
      (ru(px / (k * 0.17) + 3, py / (k * 0.17)) * 0.08 + ru(px / (k * 0.055), py / (k * 0.055) + 7) * 0.036) * k
    );
  }
  T.boca = (c, px, py) => {
    ruidoPronto();
    return boca(c, px, py, min(c.w, c.h));
  };

  // os farelos: torrões da mesma terra, no chão e no pé de onde se cava. São relevo, por isso a luz trata deles
  function farelos(cena, v, M, W, H) {
    const { Z, D, K } = M,
      s = v.s;
    for (const c of cena.camaras) {
      if (c.tipo === 'afresco') continue;
      const r = T.sorte(c.sem),
        m = T.medidas(c),
        k = min(c.w, c.h),
        ag = c.tipo === 'agora',
        ab = ag ? c.aberto : 1,
        n = round(9 + (c.w / k) * 8 + (ag ? 20 : 0));
      for (let i = 0; i < n; i++) {
        const junto = ag && i > n * 0.42,
          a = k * (0.008 + 0.03 * r() * r() * r()) * (junto ? 1.4 : 1);
        let u = m.an * 1.2 + r() * max(4, c.w * ab - m.an * 3.2);
        if (junto) {
          const q = r();
          u = c.w * ab - m.an * (0.7 + 3.6 * q * q);
        }
        const x = c.x + c.lado * (u - c.w / 2),
          y = c.y + c.h / 2 - m.an * (0.25 + 1.0 * r() * (junto ? 1.5 : 1)),
          cl = 1.0 + 0.7 * r(),
          f1 = r() * 6,
          f2 = r() * 6;
        if (a * s < 0.45) continue;
        const x0 = max(0, floor((x - a * 1.7 - v.x) * s)),
          x1 = min(W, ceil((x + a * 1.7 - v.x) * s)),
          y0 = max(0, floor((y - a * 1.7 - v.y) * s)),
          y1 = min(H, ceil((y + a * 1.9 - v.y) * s));
        if (x0 >= x1 || y0 >= y1) continue;
        const base = Z[min(H - 1, max(0, round((y - v.y) * s))) * W + min(W - 1, max(0, round((x - v.x) * s)))];
        for (let Y = y0; Y < y1; Y++)
          for (let X = x0; X < x1; X++) {
            const i2 = Y * W + X,
              dx = v.x + (X + 0.5) / s - x,
              dy = (v.y + (Y + 0.5) / s - y) * 1.12,
              an = Math.atan2(dy, dx),
              g = a * (1 + 0.17 * Math.sin(an * 3 + f1) + 0.1 * Math.sin(an * 5 + f2)),
              e = hypot(dx, dy);
            if (e < g) {
              Z[i2] = min(Z[i2], max(0.01, base - sqrt(g * g - e * e) * 1.15));
              K[i2] = cl;
              D[i2] = max(D[i2], 0.4);
            } else if (e < g * 1.6 && dy > -g * 0.3) K[i2] *= 0.62 + (0.38 * (e / g - 1)) / 0.6; // (e a sombra que cada um deita)
          }
      }
    }
  }

  function lampadas(cena) {
    const q = (cena.lampadas || []).slice();
    for (const c of cena.camaras)
      if (c.tipo !== 'afresco') {
        const l = T.lamparina(c),
          k = min(c.w, c.h),
          b = c.brilho == null ? 1 : c.brilho;
        q.push({ x: l.x, y: l.y - l.h * 0.8, f: 0.95 * b, r: max(k * 1.05, c.w * 0.62), z: -k * 0.03 });
        if (c.tipo === 'agora') q.push({ x: c.x + c.lado * c.w * (c.aberto - 0.62), y: c.y + c.h * 0.02, f: 0.85 * b, r: k * 0.95, z: -k * 0.06 });
      }
    for (const t of cena.tuneis || [])
      if (t.luz) {
        let e = t.r * 3,
          n = 0;
        for (let j = 1; j < t.p.length; j++) {
          const [ax, ay] = t.p[j - 1],
            [bx, by] = t.p[j],
            l = hypot(bx - ax, by - ay);
          for (; e < l; e += t.r * (8 + (t.folga ? 5 * ru(n * 3.7, 1.5) : 0))) {
            const f = 0.55 * t.luz * (t.folga ? 1 + 0.7 * ru(n * 2.3, 6.5) : 1);
            q.push({ x: ax + ((bx - ax) * e) / l, y: ay + ((by - ay) * e) / l - t.r * 0.25, f, r: t.r * 4.2, z: -t.r * 0.2 });
            n++;
          }
          e -= l;
        }
      } // um túnel cavado tem as suas luzinhas
    return q;
  }

  function acender(v, M, W, H, ls) {
    const { Z, D, I } = M,
      s = v.s;
    for (const l of ls) {
      const r = l.r * 1.7,
        r2 = r * r,
        lz = l.z == null ? -1 : l.z,
        x0 = max(1, floor((l.x - r - v.x) * s)),
        x1 = min(W - 1, ceil((l.x + r - v.x) * s)),
        y0 = max(1, floor((l.y - r - v.y) * s)),
        y1 = min(H - 1, ceil((l.y + r - v.y) * s));
      for (let y = y0; y < y1; y++)
        for (let x = x0, i = y * W + x0; x < x1; x++, i++) {
          const d = D[i];
          if (d < -1.5) continue;
          const dx = l.x - v.x - (x + 0.5) / s,
            dy = l.y - v.y - (y + 0.5) / s,
            q2 = dx * dx + dy * dy;
          if (q2 >= r2) continue;
          const z = Z[i],
            dz = z - lz,
            q = (q2 + dz * dz) / r2,
            f = (l.f * (1 - q2 / r2) * (1 - q2 / r2)) / (0.55 + 7 * q);
          if (d <= 0) {
            I[i] += f * 0.95 * (1 + d / 1.5);
            continue;
          } // a borda quebrada apanha a luz
          const gx = lim(-2.2, 2.2, (Z[i + 1] - Z[i - 1]) * 0.5 * s),
            gy = lim(-2.2, 2.2, (Z[i + W] - Z[i - W]) * 0.5 * s),
            g = sqrt(gx * gx + gy * gy + 1),
            e = sqrt(q2 + dz * dz) + 1e-3;
          I[i] += f * max(0, ((gx * dx + gy * dy + dz) / (g * e)) * 0.76 + 0.24);
        }
    }
  }

  // o clarão que passa para a terra em volta de cada câmara acesa: numa grade grossa, lida macia
  function clarao(cena, v) {
    const p = 6,
      w = ceil(v.w / p) + 2,
      h = ceil(v.h / p) + 2,
      G = new Float32Array(w * h);
    const soma = (x, y, a, b, f, m) => {
      for (let j = max(0, floor((y - b - m - v.y) / p)); j < min(h, (y + b + m - v.y) / p); j++)
        for (let i = max(0, floor((x - a - m - v.x) / p)); i < min(w, (x + a + m - v.x) / p); i++) {
          const d = max(0, -sala(v.x + i * p - x, v.y + j * p - y, a, b, min(a, b) * 0.9, min(a, b) * 0.5));
          if (d < m) G[j * w + i] += f * exp(-Math.pow(d / (m * 0.34), 1.15)) * (1 - d / m);
        }
    };
    for (const c of cena.camaras)
      if (c.tipo !== 'afresco') {
        const k = min(c.w, c.h),
          b = c.brilho == null ? 1 : c.brilho,
          ag = c.tipo === 'agora',
          q = ag ? c.aberto : 1;
        soma(c.x - (c.lado * c.w * (1 - q)) / 2, c.y, (c.w * q) / 2, c.h / 2, (ag ? 0.74 : 0.46) * b, k * (ag ? 1.15 : 0.8));
      }
    for (const l of cena.lampadas || []) soma(l.x, l.y, 2, 2, l.f * 0.55, l.r);
    // os lugares calmos, na mesma grade: quanto a terra escurece debaixo das letras
    let C = null;
    for (const q of cena.calmos || []) {
      const m = 40,
        a = q.w / 2,
        b = q.h / 2,
        x = q.x + a,
        y = q.y + b;
      if (y - b - m > v.y + v.h || y + b + m < v.y) continue;
      C = C || new Float32Array(w * h).fill(1);
      for (let j = max(0, floor((y - b - m - v.y) / p)); j < min(h, (y + b + m - v.y) / p); j++)
        for (let i = max(0, floor((x - a - m - v.x) / p)); i < min(w, (x + a + m - v.x) / p); i++) {
          const X = v.x + i * p,
            Y = v.y + j * p,
            d = max(0, -sala(X - x, Y - y, a, b, min(a, b) * 0.6, min(a, b) * 0.6) + ru(X / 46, Y / 46) * 13 + ru(X / 19, Y / 19) * 5);
          C[j * w + i] = min(C[j * w + i], 1 - (q.f || 0.4) * (1 - suave(0, m, d)));
        }
    }
    const le = (Q, X, Y) => {
      X /= p;
      Y /= p;
      const ix = min(w - 2, floor(X)),
        iy = min(h - 2, floor(Y)),
        fx = X - ix,
        fy = Y - iy,
        a = iy * w + ix;
      return (Q[a] + (Q[a + 1] - Q[a]) * fx) * (1 - fy) + (Q[a + w] + (Q[a + w + 1] - Q[a + w]) * fx) * fy;
    };
    return { claro: (X, Y) => le(G, X, Y), calmo: C && ((X, Y) => le(C, X, Y)) };
  }

  // a luz inteira: o que escurece a terra (multiplica) e o que a passa da sua cor de dia (o que a lamparina dá a mais). A máscara do cavado vai junto
  const AMBAR = [1.0, 0.66, 0.34],
    GANHO = [2.3, 1.18, 1.0, 0.95, 1.6, 2.0, 1.0, 1.5];
  function mapaDeLuz(cena, v, M, W, H) {
    const { D, I, Z, K } = M,
      s = v.s,
      { claro: cl, calmo } = clarao(cena, v),
      A = new ImageData(W, H),
      B = new ImageData(W, H),
      C = new ImageData(W, H),
      a = A.data,
      b = B.data,
      m = C.data,
      fs = cena.faixas;
    let forte = false,
      cavado = false;
    for (let y = 0, i = 0, o = 0; y < H; y++) {
      const py = v.y + (y + 0.5) / s;
      let k = 0;
      while (k < fs.length - 1 && py > fs[k + 1].y) k++;
      const f = fs[k],
        g = fs[k + 1],
        u = fs[k - 1],
        t = g ? suave(g.y - 12, g.y + 12, py) : 0,
        q = u ? 1 - suave(f.y - 12, f.y + 12, py) : 0,
        e = [0, 1, 2].map(j => f.luz[j] + (g ? (g.luz[j] - f.luz[j]) * t : 0) + (u ? (u.luz[j] - f.luz[j]) * q : 0)),
        G = GANHO[f.terra % 8];
      for (let x = 0; x < W; x++, i++, o += 4) {
        const d = D[i];
        let am, L;
        if (d > 0) {
          // dentro: o alto da boca faz sombra, o chão apanha um resto da luz de fora
          const gy = y > 0 && y < H - 1 ? lim(-1.6, 1.6, (Z[i + W] - Z[i - W]) * 0.5 * s) : 0;
          am = (0.22 - gy * 0.2) * (1 - 0.55 * exp(-d / 1.8) * (gy > 0 ? 1 : 0)) * K[i];
          L = 1.42 * (1 - exp(-I[i] * 0.95)) * G * K[i] * (gy > 0 ? 1 - 0.34 * min(1.4, gy) : 1);
          m[o + 3] = min(1, d * s * 0.9) * 255;
          cavado = true;
        } else {
          am = d > -8 ? 1 - 0.5 * exp(d / 2.4) : 1;
          L = 0.9 * (1 - exp(-I[i])) * (1 + (G - 1) * 0.5) + cl((x + 0.5) / s, (y + 0.5) / s) * (d > -8 ? 1 - 0.45 * exp(d / 1.8) : 1);
        }
        if (calmo && d <= 0) am *= calmo((x + 0.5) / s, (y + 0.5) / s);
        for (let j = 0; j < 3; j++) {
          const F = e[j] * am + L * AMBAR[j];
          if (F <= 1) a[o + j] = F * 255;
          else {
            a[o + j] = 255;
            b[o + j] = min(0.8, 1 - 1 / F) * 255;
            forte = true;
          }
        }
        a[o + 3] = b[o + 3] = 255;
      }
    }
    const faz = im => {
      const c = tela(W, H);
      c.getContext('2d').putImageData(im, 0, 0);
      return c;
    };
    return { escuro: faz(A), claro: forte ? faz(B) : null, cavado: cavado ? faz(C) : null };
  }

  // ---- a janela de uma câmara: o buraco por onde se vê a imagem, e a sombra que a abóbada deita nela
  function janela(ctx, cena, c, v) {
    const s = v.s,
      m = T.medidas(c),
      k = min(c.w, c.h),
      af = c.tipo === 'afresco',
      g = af ? 5 : 2,
      x0 = floor((c.x - c.w / 2 - g - v.x) * s),
      y0 = floor((c.y - c.h / 2 - g - v.y) * s),
      W = ceil((c.w + g * 2) * s),
      H = ceil((c.h + g * 2) * s);
    if (x0 >= v.w * s || y0 >= v.h * s || x0 + W <= 0 || y0 + H <= 0) return;
    const A = new ImageData(W, H),
      S = new ImageData(W, H),
      a = A.data,
      b = S.data,
      j = m.jan,
      jx = j.x + j.w / 2,
      jy = j.y + j.h / 2,
      rb = k * 0.17,
      of = c.sem % 97,
      l = T.lamparina(c),
      br = c.brilho == null ? 1 : c.brilho;
    for (let y = 0, o = 0; y < H; y++)
      for (let x = 0; x < W; x++, o += 4) {
        const px = v.x + (x0 + x + 0.5) / s,
          py = v.y + (y0 + y + 0.5) / s;
        let alfa = 0,
          som = 0,
          q = 0;
        if (af) {
          // o que ficou de uma pintura presa na terra: a beirada comida, umas falhas, um pó por cima
          const n1 = ru(px / (k * 0.26) + of, py / (k * 0.26)),
            n2 = ru(px / (k * 0.085), py / (k * 0.085) + of),
            n3 = ru(px / (k * 0.026) + of, py / (k * 0.026)),
            d = sala(px - c.x, py - c.y, c.w / 2, c.h / 2, k * 0.2, k * 0.16) + (n1 * 0.085 + n2 * 0.06 + n3 * 0.022) * k - k * 0.085;
          const falha = suave(0.62, 0.8, n2 * 0.75 + n1 * 0.3 + n3 * 0.28) * suave(k * 0.42, k * 0.1, d);
          alfa = suave(-0.35, 0.55, d) * (1 - falha);
          const po = 0.16 + 0.3 * suave(-0.1, 0.8, n1 + n3 * 0.5) + 0.4 * exp(-max(d, 0) / (k * 0.055));
          alfa *= 1 - po * (1.15 - br);
          som = 1 - br * (1 - 0.55 * exp(-max(d, 0) / (k * 0.035)));
          if (alfa < 0.02) {
            som = d > -4 ? 0.55 * exp(min(0, d) / 1.5) * (1 - alfa) : 0;
          }
          b[o] = 8;
          b[o + 1] = 10;
          b[o + 2] = 16;
        } else {
          const u = px - c.x,
            w = py - c.y,
            calmo = 1 - 0.7 * suave(0.28, 0.42, w / c.h),
            e = (ru(px / (k * 0.3) + of, py / (k * 0.3)) * 0.062 + ru(px / (k * 0.085), py / (k * 0.085) + of) * 0.02) * k * calmo;
          let d = sala(px - jx, py - jy, j.w / 2, j.h / 2, min(j.w, j.h) * 0.46, rb * 0.6) + e * 0.55,
            f = 0;
          if (c.tipo === 'agora') {
            f = boca(c, px, py, k) - m.an * 1.15;
            d = min(d, f);
          }
          alfa = suave(-0.2, 0.9, d * max(1, 40 / k));
          const r = hypot(px - l.x, (py - l.y) * 1.2) / k;
          q = 0.2 * exp(-r * r * 5);
          som = lim(0, 0.92, 0.78 * exp(-d / (k * 0.026)) + 0.26 * exp(-d / (k * 0.1)) + 0.16 * suave(0.05, -0.48, w / c.h) + (1 - br) * 0.8);
          b[o] = 14;
          b[o + 1] = 6;
          b[o + 2] = 2;
          if (q > 0.02) {
            const z = q * (1 - som),
              t = som + z;
            b[o] = (14 * som + 255 * z) / t;
            b[o + 1] = (6 * som + 168 * z) / t;
            b[o + 2] = (2 * som + 78 * z) / t;
            som = t;
          }
          if (alfa < 0.02) som = 0;
        }
        a[o + 3] = alfa * 255;
        b[o + 3] = som * 255 * (alfa > 0.02 ? min(1, alfa * 1.2) : 1);
      }
    const ca = tela(W, H),
      cb = tela(W, H);
    ca.getContext('2d').putImageData(A, 0, 0);
    cb.getContext('2d').putImageData(S, 0, 0);
    ctx.globalCompositeOperation = 'destination-out';
    ctx.drawImage(ca, x0, y0);
    ctx.globalCompositeOperation = 'source-over';
    ctx.drawImage(cb, x0, y0);
  }

  // ---- a lamparina de uma câmara acesa, pousada no chão, com a chama virada para dentro
  function pousada(ctx, c, v, im) {
    const s = v.s,
      l = T.lamparina(c),
      t = lim(9, 66, l.h * 1.25),
      x = (l.x - v.x) * s,
      y = (l.y - v.y) * s;
    if (x + t * s < 0 || x - t * s > v.w * s || y < 0 || y - t * s > v.h * s) return;
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(c.lado > 0 ? -s : s, s);
    ctx.fillStyle = 'rgba(10,3,0,.5)';
    ctx.beginPath();
    ctx.ellipse(t * 0.02, 0, t * 0.4, t * 0.07, 0, 0, 7);
    ctx.fill();
    ctx.globalAlpha = 0.45 + 0.55 * (c.brilho == null ? 1 : c.brilho);
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(im, -t / 2, -t * 0.8, t, t);
    ctx.restore();
  }

  // ---- uma coisa meio enterrada: um lado dela some na terra, com a beirada comida; à volta, a sombra de onde está encaixada
  function achado(ctx, a, v, folha, cor) {
    const s = v.s,
      n = ceil(a.t * s),
      x = round((a.x - v.x) * s),
      y = round((a.y - v.y) * s),
      CASA = 120,
      r = n * 0.75;
    if (n < 6 || y + r < 0 || y - r > v.h * s || x + r < 0 || x - r > v.w * s) return;
    const c = tela(n, n),
      g = c.getContext('2d');
    g.imageSmoothingQuality = 'high';
    g.translate(n / 2, n / 2);
    g.rotate(a.g);
    g.drawImage(folha, (a.i % 6) * CASA, floor(a.i / 6) * CASA, CASA, CASA, -n / 2, -n / 2, n, n);
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.globalCompositeOperation = 'source-atop';
    g.fillStyle = `rgba(${cor.map(q => round(q * 0.7)).join()},.26)`;
    g.fillRect(0, 0, n, n);
    const M = new ImageData(n, n),
      m = M.data,
      of = a.sem % 91;
    for (let j = 0, o = 3; j < n; j++)
      for (let i = 0; i < n; i++, o += 4) {
        const X = i / n,
          Y = j / n,
          d = Y - 0.56 + (X - 0.5) * 0.3 + ru(X * 4 + of, Y * 4) * 0.11 + ru(X * 13 + of, Y * 13) * 0.055 + ru(X * 34, Y * 34 + of) * 0.022;
        m[o] = 255 * suave(-0.012, 0.012, d);
      }
    const e = tela(n, n);
    e.getContext('2d').putImageData(M, 0, 0);
    g.globalCompositeOperation = 'destination-out';
    g.drawImage(e, 0, 0);
    ctx.save();
    ctx.shadowColor = 'rgba(0,0,0,.75)';
    ctx.shadowBlur = n * 0.09;
    ctx.shadowOffsetY = n * 0.012;
    ctx.drawImage(c, x - (n >> 1), y - (n >> 1));
    ctx.shadowBlur = n * 0.02;
    ctx.drawImage(c, x - (n >> 1), y - (n >> 1));
    ctx.restore();
  }

  // ---- o caminho que falta cavar: o rasto de cheiro que as formigas deixam para as outras
  function trilha(ctx, t, v, cor) {
    const s = v.s;
    let sobra = 0,
      n = 0;
    for (let j = 1; j < t.p.length; j++) {
      const [ax, ay] = t.p[j - 1],
        [bx, by] = t.p[j],
        l = hypot(bx - ax, by - ay);
      let q = sobra;
      for (; q < l; q += t.passo || 5) {
        const f = q / l,
          x = (ax + (bx - ax) * f + ru(n * 0.7, 3) * 0.9 - v.x) * s,
          y = (ay + (by - ay) * f + ru(n * 0.7, 9) * 0.9 - v.y) * s,
          r = (t.r || 0.95) * s * (0.75 + 0.35 * abs(ru(n, 1)));
        n++;
        ctx.fillStyle = 'rgba(0,0,0,.45)';
        ctx.beginPath();
        ctx.arc(x + r * 0.3, y + r * 0.7, r * 1.35, 0, 7);
        ctx.fill();
        ctx.fillStyle = cor;
        ctx.beginPath();
        ctx.arc(x, y, r, 0, 7);
        ctx.fill();
      }
      sobra = q - l;
    }
  }

  // ---- tudo junto. `folhas(i, grande)` dá a imagem da terra i (ou null: fica a cor dela)
  T.CORES = [
    [74, 50, 32],
    [160, 74, 44],
    [206, 152, 74],
    [190, 176, 138],
    [88, 110, 96],
    [84, 48, 40],
    [186, 158, 178],
    [34, 86, 140],
  ];
  T.pinta = function (cena, v, folhas, cv) {
    ruidoPronto();
    const s = v.s,
      W = round(v.w * s),
      H = round(v.h * s);
    cv = cv || tela(W, H);
    if (cv.width !== W || cv.height !== H) {
      cv.width = W;
      cv.height = H;
    }
    const ctx = cv.getContext('2d');
    ctx.globalCompositeOperation = 'source-over';
    ctx.clearRect(0, 0, W, H);
    const F = cena.faixas,
      M = memoria(W * H);
    cavar(cena, v, M, W, H);
    farelos(cena, v, M, W, H);
    acender(v, M, W, H, lampadas(cena));
    const L = mapaDeLuz(cena, v, M, W, H);
    const terra = (g, dentro) =>
      F.forEach((f, i) => {
        if ((F[i + 1] && F[i + 1].y + 9 < v.y) || f.y - 9 > v.y + v.h) return;
        const im = folhas(f.terra);
        caminho(g, cena, i, v);
        g.fillStyle = `rgb(${T.CORES[f.terra % 8].join()})`;
        g.fill();
        if (im) {
          const k = (cena.folha * (dentro ? 0.62 : 1) * s) / im.width,
            X = ((v.x + ((i * 137 + dentro * 71) % cena.folha)) * s) / k,
            Y = ((v.y + ((i * 211 + dentro * 113) % cena.folha)) * s) / k;
          g.save();
          g.clip();
          g.scale(k, k);
          g.translate(-X, -Y);
          g.fillStyle = g.createPattern(im, 'repeat');
          g.fillRect(X, Y, W / k, H / k);
          g.restore();
        }
        if (i && !dentro) {
          caminho(g, cena, i, v);
          g.strokeStyle = 'rgba(0,0,0,.16)';
          for (const e of [7, 4, 1.4]) {
            g.lineWidth = e * s;
            g.stroke();
          }
        } // uma terra assenta na outra
      });
    terra(ctx, 0);
    if (cena.objetos) for (const a of cena.achados || []) achado(ctx, a, v, cena.objetos, T.CORES[F[0].terra % 8]);
    if (L.cavado) {
      const c = tela(W, H),
        g = c.getContext('2d');
      terra(g, 1);
      g.globalCompositeOperation = 'destination-in';
      g.drawImage(L.cavado, 0, 0);
      ctx.drawImage(c, 0, 0);
    } // (a parede de dentro é outro pedaço da mesma terra)
    ctx.globalCompositeOperation = 'multiply';
    ctx.drawImage(L.escuro, 0, 0);
    if (L.claro) {
      ctx.globalCompositeOperation = 'color-dodge';
      ctx.drawImage(L.claro, 0, 0);
    }
    ctx.globalCompositeOperation = 'source-over';
    for (const c of cena.camaras) janela(ctx, cena, c, v);
    if (cena.lampara) for (const c of cena.camaras) if (c.tipo !== 'afresco') pousada(ctx, c, v, cena.lampara);
    const cor = y => {
      let k = 0;
      while (k < F.length - 1 && y > F[k + 1].y) k++;
      return T.CORES[F[k].terra % 8];
    };
    for (const t of cena.trilhas || [])
      trilha(
        ctx,
        t,
        v,
        `rgba(${cor(t.p[0][1])
          .map(q => round(min(255, q * 0.55 + 120)))
          .join()},${t.alfa || 0.5})`,
      );
    if (cena.chao != null) {
      ctx.globalCompositeOperation = 'destination-in';
      caminho(ctx, cena, 0, v);
      ctx.fillStyle = '#000';
      ctx.fill();
      ctx.globalCompositeOperation = 'source-over';
    }
    return cv;
  };
  T.solta = () => {
    guarda = null;
  };
})();
