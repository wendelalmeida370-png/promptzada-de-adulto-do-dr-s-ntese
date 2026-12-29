// formigas.js — as formigas que andam. Cada uma é uma mão que trabalha agora. O corpo avança exatamente o que o quadro do passo manda
// (a folha tem 12 quadros por passo; um passo vale meia formiga de chão), por isso nenhuma pata escorrega.
(function () {
  'use strict';
  const F = (window.FORMIGAS = {});
  const { min, max, floor, round, hypot, atan2, cos, sin, PI } = Math;
  const COLUNAS = 8,
    QW = 203,
    QH = 121,
    PX = 132,
    PE = [0.64, 0.315]; // um quadro da folha; quantos px mede a formiga; onde fica o meio dela (em formigas, do canto de cima)
  const PASSO = 0.5,
    QUADROS = 12,
    BOCA = [0.4, -0.1]; // o que ela leva vai à frente da boca
  F.CARGAS = ['torrao', 'folha', 'semente', 'moeda', 'ladrilho', 'tijolo', 'chave', 'lamparina', 'barro', 'pano', 'corda', 'feno'];
  let folha = null,
    cargas = null;
  const degraus = [];
  F.pronta = () => !!(folha && cargas);

  const abre = u =>
    new Promise(r => {
      const i = new Image();
      i.decoding = 'async';
      i.onload = () => r(i);
      i.onerror = () => r(null);
      i.src = u;
    });
  F.carrega = async () => {
    [folha, cargas] = await Promise.all([abre('arte/formigas.webp'), abre('arte/cargas.webp')]);
    if (!folha) return;
    let a = folha;
    degraus.push(a); // (metades sucessivas: uma formiga pequena não pode cintilar)
    for (let i = 0; i < 3; i++) {
      const c = copia(a, 0.5);
      degraus.push(i ? contorna(c, 0.12 + i * 0.07) : c);
      a = c;
    }
  };
  function copia(a, k, cor) {
    const c = document.createElement('canvas'),
      g = c.getContext('2d');
    c.width = a.width * k;
    c.height = a.height * k;
    g.imageSmoothingQuality = 'high';
    g.drawImage(a, 0, 0, c.width, c.height);
    if (cor) {
      g.globalCompositeOperation = 'source-atop';
      g.fillStyle = cor;
      g.fillRect(0, 0, c.width, c.height);
    }
    return c;
  }
  // pequena, a formiga some no chão aceso: ganha um pouco de luz no corpo e um fio de sombra à volta
  function contorna(a, luz) {
    const escura = copia(a, 1, '#170703'),
      c = document.createElement('canvas'),
      g = c.getContext('2d');
    c.width = a.width;
    c.height = a.height;
    g.globalAlpha = 0.5;
    for (let i = 0; i < 12; i++) g.drawImage(escura, cos((i * PI) / 6) * (i % 2 ? 2.6 : 1.5), sin((i * PI) / 6) * (i % 2 ? 2.6 : 1.5));
    g.globalAlpha = 1;
    g.drawImage(copia(a, 1, `rgba(255,176,84,${luz})`), 0, 0);
    return c;
  }

  // uma formiga: x, y é onde pisam as patas do meio; L o comprimento dela em px de CSS; g a inclinação do chão; vira: anda para a esquerda; teto: de cabeça para baixo
  F.desenha = function (ctx, x, y, L, g, vira, teto, jeito, quadro, carga, s) {
    if (!folha) return;
    const n = jeito === 'leva' ? 12 + (quadro % 12) : jeito === 'cava' ? 24 + (quadro % 8) : quadro % 12,
      q = (L * s) / PX;
    let d = 0;
    while (d < degraus.length - 1 && q < 0.72 / (1 << d)) d++;
    const im = degraus[d],
      e = 1 / (1 << d),
      k = L / PX;
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(g);
    ctx.scale(vira ? -1 : 1, teto ? -1 : 1);
    ctx.fillStyle = 'rgba(12,4,0,.34)';
    ctx.beginPath();
    ctx.ellipse(-L * 0.04, L * 0.035, L * 0.44, L * 0.055, 0, 0, 7);
    ctx.fill();
    ctx.beginPath();
    ctx.ellipse(-L * 0.06, L * 0.03, L * 0.26, L * 0.035, 0, 0, 7);
    ctx.fill(); // (a sombra que a prende ao chão)
    ctx.drawImage(im, (n % COLUNAS) * QW * e, floor(n / COLUNAS) * QH * e, QW * e, QH * e, -PE[0] * L, -QH * k + L * 0.055, QW * k, QH * k);
    if (carga != null && cargas) {
      const i = max(0, F.CARGAS.indexOf(carga)),
        t = L * (carga === 'torrao' || carga === 'semente' ? 0.3 : 0.44),
        bob = sin((quadro / QUADROS) * 4 * PI) * L * 0.008;
      ctx.translate(L * (BOCA[0] + 0.2), -L * 0.47 + bob);
      if (vira && carga === 'moeda') ctx.scale(-1, 1);
      ctx.rotate(-0.12);
      ctx.drawImage(cargas, (i % 6) * 84, floor(i / 6) * 84, 84, 84, -t / 2, -t / 2, t, t);
    }
    ctx.restore();
  };
  F.carga = (ctx, nome, x, y, t) => {
    if (cargas) {
      const i = max(0, F.CARGAS.indexOf(nome));
      ctx.drawImage(cargas, (i % 6) * 84, floor(i / 6) * 84, 84, 84, x - t / 2, y - t / 2, t, t);
    }
  };

  // ---- um caminho: pontos, e onde se está a tantos px do começo
  F.caminho = function (p) {
    const c = [0];
    for (let i = 1; i < p.length; i++) c.push(c[i - 1] + hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]));
    let dir = 0;
    for (let i = 1; i < p.length; i++) dir += p[i][0] - p[i - 1][0];
    return {
      p,
      c,
      l: c[c.length - 1],
      teto: dir < 0,
      em(d) {
        d = max(0, min(this.l - 1e-3, d));
        let i = 1;
        while (i < c.length - 1 && c[i] < d) i++;
        const f = (d - c[i - 1]) / (c[i] - c[i - 1] || 1),
          a = p[i - 1],
          b = p[i];
        return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, i];
      },
    };
  };

  // ---- um palco: um canvas com as suas formigas. Só trabalha quando se vê
  // bandos: [{ caminho, L, mao, leva, comeco (0…1), jeito: 'vaivem' | 'fila' }]
  F.palco = function (canvas, op) {
    const s = min(window.devicePixelRatio || 1, 2),
      P = { canvas, formigas: [], visivel: false, w: 0, h: 0, x: 0, y: 0, parado: !!op.parado, gasto: 0 };
    let ctx = null;
    P.arruma = (x, y, w, h, fs) => {
      P.x = x;
      P.y = y;
      P.w = w;
      P.h = h;
      canvas.width = round(w * s);
      canvas.height = round(h * s);
      canvas.style.cssText = `left:${x}px;top:${y}px;width:${w}px;height:${h}px`;
      ctx = canvas.getContext('2d');
      P.formigas = fs.map(f => {
        const q = (f.L * PASSO) / QUADROS,
          n = max(1, floor(f.caminho.l / q)),
          t = f.comeco % 1,
          ida = t < 0.5;
        return Object.assign(
          {
            q,
            n,
            i: floor((f.jeito === 'fila' ? t : ida ? t * 2 : 2 - t * 2) * n),
            v: ida || f.jeito === 'fila' ? 1 : -1,
            pausa: 0,
            resto: 0,
            cava: 0,
            vira: 1,
          },
          f,
        );
      });
      P.desenha();
    };
    // (quem volta passa por trás de quem vai: duas formigas nunca andam uma dentro da outra)
    // um passo de tempo: quantos quadros cada uma andou
    P.passa = dt => {
      for (const f of P.formigas) {
        if (f.pausa > 0) {
          f.pausa -= dt;
          f.cava += dt * 13;
          if (f.pausa <= 0) {
            f.v = -f.v;
            f.vira = 0;
          }
          continue;
        }
        if (f.vira < 1) {
          f.vira = min(1, f.vira + dt * 6);
          continue;
        } // (dá meia-volta no lugar)
        f.resto += dt * (f.passos || 26);
        const k = floor(f.resto);
        f.resto -= k;
        f.i += k * f.v;
        if (f.jeito === 'fila') {
          if (f.i >= f.n) f.i -= f.n;
        } else if (f.i >= f.n - 1) {
          f.i = f.n - 1;
          f.pausa = f.cavar || 1.6;
        } else if (f.i <= 0) {
          f.i = 0;
          f.v = 1;
          f.vira = 0;
        }
      }
    };
    P.onde = f => {
      const [x, y, i] = f.caminho.em(f.i * f.q),
        a = f.caminho.p[i - 1],
        b = f.caminho.p[i],
        u = f.caminho.em(f.i * f.q - f.L * 0.22),
        w = f.caminho.em(f.i * f.q + f.L * 0.22);
      const d = f.jeito === 'fila' ? 0 : (f.vira < 0.5 ? -f.v : f.v) > 0 ? 0.07 : -0.05;
      return [x, y + d * f.L, hypot(w[0] - u[0], w[1] - u[1]) > 0.1 ? atan2(w[1] - u[1], w[0] - u[0]) : atan2(b[1] - a[1], b[0] - a[0])];
    };
    P.pinta = (g, escala) => {
      // (a lente chama isto com o seu próprio canvas)
      for (const f of P.formigas.slice().sort((a, b) => a.v - b.v)) {
        const [x, y, a] = P.onde(f),
          t = f.caminho.teto,
          cavando = f.pausa > 0,
          m = f.vira < 1 ? Math.abs(f.vira * 2 - 1) * 0.8 + 0.2 : 1,
          v = f.vira < 0.5 ? -f.v : f.v;
        g.save();
        g.translate(x, y);
        if (m < 1) {
          g.rotate(a);
          g.scale(m, 1);
          g.rotate(-a);
        }
        F.desenha(
          g,
          0,
          0,
          f.L,
          a,
          v < 0,
          t,
          cavando ? 'cava' : 'leva',
          cavando ? floor(f.cava) : f.i + 12e4,
          cavando ? null : v > 0 ? f.leva : f.jeito === 'fila' ? f.leva : 'torrao',
          escala,
        );
        g.restore();
      }
    };
    P.desenha = () => {
      if (!ctx) return;
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.setTransform(s, 0, 0, s, -P.x * s, -P.y * s);
      ctx.imageSmoothingQuality = 'high';
      P.pinta(ctx, s);
    };
    P.perto = (x, y, r) => {
      let m = r,
        q = null;
      for (const f of P.formigas) {
        const [a, b] = P.onde(f),
          d = hypot(a - x, b - f.L * 0.22 - y);
        if (d < max(m, f.L * 0.55) && (!q || d < m)) {
          m = d;
          q = f;
        }
      }
      return q;
    };
    palcos.push(P);
    if (ver) ver.observe(canvas);
    else P.visivel = true;
    canvas._palco = P;
    return P;
  };
  F.solta = P => {
    const i = palcos.indexOf(P);
    if (i >= 0) palcos.splice(i, 1);
    if (ver) ver.unobserve(P.canvas);
  };

  // ---- um relógio só para todas: 30 vezes por segundo, e parado quando não há nada à vista
  const palcos = [];
  let tique = 0,
    antes = 0;
  const quieto = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)');
  F.medida = { ms: 0, n: 0, pior: 0 };
  const ver =
    'IntersectionObserver' in window
      ? new IntersectionObserver(
          es => {
            for (const e of es) if (e.target._palco) e.target._palco.visivel = e.isIntersecting;
            F.acorda();
          },
          { rootMargin: '40px' },
        )
      : null;
  const vivo = () => !document.hidden && !(quieto && quieto.matches) && palcos.some(p => p.visivel && !p.parado && p.formigas.length);
  function roda(t) {
    tique = 0;
    if (!vivo()) {
      antes = 0;
      return;
    }
    tique = requestAnimationFrame(roda);
    const dt = (t - antes) / 1000;
    if (antes && dt < 1 / 32) return;
    antes = t;
    const a = performance.now();
    for (const p of palcos)
      if (p.visivel && !p.parado) {
        p.passa(min(0.1, dt));
        p.desenha();
        if (p.depois) p.depois();
      }
    const g = performance.now() - a;
    F.medida.ms += g;
    F.medida.n++;
    F.medida.pior = max(F.medida.pior, g);
  }
  F.acorda = () => {
    if (!tique && vivo()) {
      antes = 0;
      tique = requestAnimationFrame(roda);
    }
  };
  F.redesenha = () => palcos.forEach(p => p.desenha());
  document.addEventListener('visibilitychange', F.acorda);
  if (quieto && quieto.addEventListener) quieto.addEventListener('change', F.acorda);
})();
