// mapa.js — o formigueiro inteiro: onde cai cada câmara, a pintura, as formigas, a lente e a abertura.
// Lê window.MAPA e conta; nenhum fato do jogo está escrito aqui.
(function () {
  'use strict';
  const M = window.MAPA,
    T = window.TERRA,
    F = window.FORMIGAS,
    G = (window.PAGINA = {});
  const { min, max, floor, ceil, round, abs, hypot, pow, cos, PI } = Math;
  const lim = (a, b, x) => (x < a ? a : x > b ? b : x);

  // ------------------------------------------------------------------ pequenas ferramentas
  const $ = (G.$ = (s, e) => (e || document).querySelector(s));
  // faz um elemento; o texto entra sempre como texto, nunca como HTML
  const el = (G.el = (nome, op, ...dentro) => {
    const e = document.createElement(nome);
    for (const k in op || {}) {
      const v = op[k];
      if (v == null || v === false) continue;
      if (k === 'class') e.className = v;
      else if (k === 'text') e.textContent = v;
      else if (k === 'on') for (const q in v) e.addEventListener(q, v[q]);
      else if (k === 'style') for (const q in v) q.startsWith('--') ? e.style.setProperty(q, v[q]) : (e.style[q] = v[q]);
      else e.setAttribute(k, v === true ? '' : v);
    }
    for (const d of dentro.flat(9)) if (d != null && d !== false) e.append(d);
    return e;
  });
  G.icone = (id, classe) => {
    const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'),
      u = document.createElementNS('http://www.w3.org/2000/svg', 'use');
    s.setAttribute('class', 'icone ' + (classe || ''));
    s.setAttribute('aria-hidden', 'true');
    u.setAttribute('href', '#' + id);
    s.append(u);
    return s;
  };
  G.quieto = () => !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  G.dpr = () => lim(1, 2, window.devicePixelRatio || 1);
  const pausa = (G.pausa = ms => new Promise(r => setTimeout(r, ms)));
  const folga = (G.folga = () => new Promise(r => (window.requestIdleCallback ? requestIdleCallback(r, { timeout: 200 }) : setTimeout(r, 16))));

  // ------------------------------------------------------------------ o que os fatos dizem, contado
  const itens = (G.itens = s => (s.partes || []).flatMap(p => p.itens || [p]));
  const maosDe = (G.maosDe = id => (M.maos || []).filter(m => m.etapa === id));
  G.conta = s => {
    const c = { total: 0, pronto: 0, sai: 0, agora: 0, seguir: 0, desenhado: 0, plano: 0 };
    for (const p of itens(s)) {
      c.total++;
      c[p.e]++;
    }
    return c;
  };
  // o estado de uma etapa sai das suas partes; só se escreve (e:) quando ela não tem partes
  G.estado = s => {
    const c = G.conta(s);
    if (!c.total) return maosDe(s.id).length && s.e !== 'pronto' ? 'agora' : s.e || 'plano';
    if (c.pronto === c.total) return 'pronto';
    if (c.agora || maosDe(s.id).length) return 'agora';
    if (c.pronto + c.sai === c.total) return 'sai';
    if (c.pronto + c.sai + c.seguir) return 'seguir';
    return c.desenhado ? 'desenhado' : 'plano';
  };
  G.PALAVRA = {
    pronto: 'Pronto',
    sai: 'Feito, sai na próxima versão',
    agora: 'Sendo feito agora',
    seguir: 'Próximo da fila',
    desenhado: 'Desenhado, espera a vez',
    plano: 'No plano',
  };
  const etapas = (G.etapas = []);
  M.atos.forEach((a, i) =>
    a.etapas.forEach(s => etapas.push({ s, a, ia: i, i: etapas.length, id: s.id, e: G.estado(s), c: G.conta(s), maos: maosDe(s.id) })),
  );
  G.porId = id => etapas.find(e => e.id === id);
  G.prontas = etapas.filter(e => e.e === 'pronto').length;
  // «estamos aqui»: a primeira etapa em obra com mãos; senão a primeira em obra; senão a primeira que não está pronta
  G.aqui =
    etapas.find(e => e.e === 'agora' && e.maos.length) ||
    etapas.find(e => e.e === 'agora') ||
    etapas.find(e => e.e !== 'pronto') ||
    etapas[etapas.length - 1];
  G.rota = e => '#etapa-' + e.id;
  G.fala = e => (e.c.pronto && e.e !== 'pronto' ? `${G.PALAVRA[e.e]} · ${e.c.pronto} de ${e.c.total} partes prontas` : G.PALAVRA[e.e]);
  G.foto = (arte, id) => 'fotos/' + ((arte && arte.f) || id) + '.webp';
  G.mini = (arte, id) => 'fotos/p/' + ((arte && arte.f) || id) + '.webp';

  // ------------------------------------------------------------------ as terras: a luz de cada uma quando não há lamparina
  G.LUZ = [
    [0.56, 0.53, 0.55],
    [0.4, 0.37, 0.42],
    [0.47, 0.44, 0.43],
    [0.36, 0.37, 0.41],
    [0.52, 0.54, 0.58],
    [0.66, 0.6, 0.64],
    [0.33, 0.31, 0.39],
    [0.6, 0.64, 0.74],
  ];
  G.COR = ['#d6ae82', '#f79f79', '#f0c67c', '#ded3b1', '#9cd5b9', '#f28d6c', '#d6b0de', '#a6dbfa']; // a cor de cada ato nas letras
  G.terraDe = ia => ia % 8;

  // ------------------------------------------------------------------ as imagens da terra, abertas uma vez
  const abertas = {};
  const abre = (G.abre = u =>
    abertas[u] ||
    (abertas[u] = new Promise(r => {
      const i = new Image();
      i.decoding = 'async';
      i.onload = () => {
        abertas[u].pronta = i;
        r(i);
      };
      i.onerror = () => r(null);
      i.src = u;
    })));
  // a imagem que falta não deixa na página o sinal partido do navegador: fica só a terra
  document.addEventListener(
    'error',
    e => {
      const i = e.target;
      if (i && i.tagName === 'IMG' && (i.dataset.g || !/fotos\/p\//.test(i.src))) i.style.visibility = 'hidden';
    },
    true,
  );
  G.folha = (i, grande) => {
    const q = abertas['arte/' + (grande ? 'terra-' : 't-') + (i + 1) + '.webp'];
    return (q && q.pronta) || null;
  };
  G.pede = (i, grande) => abre('arte/' + (grande ? 'terra-' : 't-') + (i + 1) + '.webp');
  G.qualquer = i => G.folha(i, true) || G.folha(i, false);

  // ------------------------------------------------------------------ o traçado: do céu ao clarão
  const curva = (G.curva = (a, c, b, n) => {
    const p = [];
    for (let i = 0; i <= (n || 8); i++) {
      const t = i / (n || 8),
        u = 1 - t;
      p.push([u * u * a[0] + 2 * u * t * c[0] + t * t * b[0], u * u * a[1] + 2 * u * t * c[1] + t * t * b[1]]);
    }
    return p;
  });
  const piso = (G.piso = c => c.y + c.h / 2 - T.medidas(c).an * 1.05);
  // o caminho entre duas câmaras: pela mesma altura, ou contornando para a fila de baixo
  G.entre = (a, b, w) => {
    const ya = piso(a),
      yb = piso(b),
      ia = T.medidas(a).an,
      ib = T.medidas(b).an;
    if (abs(a.y - b.y) < (a.h + b.h) * 0.4) {
      const d = b.x > a.x ? 1 : -1,
        p = [a.x + d * (a.w / 2 - ia), ya],
        q = [b.x - d * (b.w / 2 - ib), yb];
      return curva(p, [(p[0] + q[0]) / 2, max(ya, yb) + min(7, abs(q[0] - p[0]) * 0.1)], q);
    }
    const d = a.lado,
      fora = lim(6, w - 6, (d > 0 ? max(a.x + a.w / 2, b.x + b.w / 2) : min(a.x - a.w / 2, b.x - b.w / 2)) + d * min(22, 8 + (b.y - a.y) * 0.1)),
      p = [a.x + d * (a.w / 2 - ia * 1.2), ya],
      q = [b.x - b.lado * (b.w / 2 - ib * 1.2), yb],
      m = [fora, (ya + yb) / 2];
    return curva(p, [fora, ya + (m[1] - ya) * 0.15], m, 6).concat(curva(m, [fora, yb - (yb - m[1]) * 0.15], q, 6).slice(1));
  };
  // que câmara é cada etapa: aberta e acesa, meio cavada, ou pintura ainda presa na terra (mais apagada quanto mais funda)
  G.camaraDe = (e, x, y, w, h, lado) => {
    const c = { x, y, w, h, lado, sem: T.semente(e.id), e, tipo: 'afresco', brilho: 1 },
      fundo = e.ia / max(1, M.atos.length - 1);
    if (e.e === 'pronto' || e.e === 'sai') c.tipo = 'aberta';
    else if (e.e === 'agora' || e.e === 'seguir') {
      c.tipo = 'agora';
      c.aberto = 0.74 + 0.2 * (e.c.total ? (e.c.pronto + e.c.sai) / e.c.total : 0.3);
      c.brilho = e.e === 'agora' ? 1 : 0.72;
    } else c.brilho = (e.e === 'desenhado' ? 0.92 : 0.8) - fundo * 0.16;
    return c;
  };

  // quantas câmaras por fila em cada ato: prova-se tudo, de 2 a 12, e fica o que dá as câmaras maiores
  const pesoDe = (linhas, obra) => linhas * (obra ? 1.42 : 1) + 0.18;
  function filas(atos, util, alto, cela, minima) {
    let melhor = null;
    for (let por = 2; por <= 12; por++) {
      if (util / por < cela && por > 2) break;
      const linhas = atos.map(q => ceil(q.n / por)),
        soma = atos.reduce((s, q, k) => s + pesoDe(linhas[k], q.obra), 0),
        u = max(minima, alto / soma);
      let nota = 0,
        menor = 1e9;
      atos.forEach((q, k) => {
        const l = min(u * 0.8, (util / ceil(q.n / linhas[k]) - 8) / 1.12);
        nota += l * q.n;
        menor = min(menor, l);
      });
      nota += menor * 24 - max(0, soma * minima - alto) * 4;
      if (!melhor || nota > melhor.nota) melhor = { nota, linhas, soma };
    }
    return melhor;
  }
  // com o mouse as câmaras podem ser menores do que um dedo
  // pede: o que os nomes dos atos precisam quando as letras do aparelho são grandes: { col: a largura, altos: a altura de cada faixa }
  G.traca = (w, h, ceu, base, rato, pede) => {
    const largo = w >= (rato ? 360 : 520),
      borda = largo ? 14 : 6,
      minima = rato ? 31 : 39.5;
    let col = largo ? min(210, w * 0.345) : lim(112, 126, w * 0.35);
    const as = M.atos.map((a, i) => ({ a, i, n: a.etapas.length, obra: etapas.some(e => e.ia === i && e.e === 'agora') })),
      f = filas(as, w - borda - col, h - ceu - base, rato ? 34 : 44, minima);
    as.forEach((q, k) => {
      q.linhas = f.linhas[k];
    });
    h = max(h, ceu + base + f.soma * minima);
    const pesos = as.map(q => pesoDe(q.linhas, q.obra)),
      precisa = k => (pede && pede.altos[k]) || 0;
    let u = (h - ceu - base) / f.soma;
    // a faixa em que o nome não cabe cresce até ele caber; as outras repartem o que sobra, e se não chega é o mapa que cresce
    for (let v = 0; pede && v < 4; v++) {
      const altas = as.map((q, k) => precisa(k) > pesos[k] * u),
        soma = pesos.reduce((s, p, k) => s + (altas[k] ? 0 : p), 0),
        gasto = as.reduce((s, q, k) => s + (altas[k] ? precisa(k) : 0), 0);
      u = max(minima, soma ? (h - ceu - base - gasto) / soma : minima);
    }
    const altos = pesos.map((p, k) => max(p * u, precisa(k)));
    h = max(h, ceu + base + altos.reduce((s, a) => s + a, 0));
    const celas = [],
      faixas = [],
      nomes = [];
    // a largura que as câmaras não usam fica para os nomes
    const gasta = max(...as.map(q => ceil(q.n / q.linhas) * (u * (q.obra ? 1.7 : 1) + (largo ? 18 : 8))));
    col = max(col, min(largo ? 270 : 140, w * 0.46, w - borda - gasta), pede ? min(pede.col, w * 0.5) : 0);
    const util = w - borda - col;
    let y = ceu,
      fila = 0;
    as.forEach((q, i) => {
      const alto = altos[i],
        por = ceil(q.n / q.linhas),
        lh = (alto - u * 0.1) / q.linhas;
      faixas.push({ y, terra: G.terraDe(q.i), luz: G.LUZ[G.terraDe(q.i)] });
      nomes.push({ q, y, h: alto });
      etapas
        .filter(e => e.ia === q.i)
        .forEach((e, k) => {
          const r = floor(k / por),
            m = r === q.linhas - 1 ? q.n - por * r : por,
            d = (fila + r) % 2 ? -1 : 1,
            c = d > 0 ? k - r * por : m - 1 - (k - r * por),
            cw = util / m,
            s = T.sorte(T.semente(e.id + 'x')),
            aberta = e.e === 'pronto' || e.e === 'sai',
            obra = e.e === 'agora';
          const ch = lh * (obra ? 0.84 : aberta ? 0.74 : 0.8),
            cwid = min(cw - (largo ? 16 : 7), ch * (obra ? 1.34 : aberta ? 1.26 : 0.98)),
            x = col + cw * (c + 0.5) + (s() - 0.5) * max(0, cw - cwid) * 0.22,
            cy = y + u * 0.06 + lh * (r + 0.5) + (s() - 0.5) * lh * 0.08;
          celas.push({ e, x: col + cw * c, y: y + u * 0.06 + lh * r, w: cw, h: lh, cam: G.camaraDe(e, x, cy, cwid, min(ch, cwid * 1.02), d) });
        });
      fila += q.linhas;
      y += alto;
    });
    const cams = celas.map(c => c.cam),
      r = largo ? 4.2 : 3.1,
      mx = col - (largo ? 14 : 7),
      cena = {
        w,
        h,
        folha: largo ? 300 : 250,
        chao: ceu,
        monte: { x: mx, w: largo ? 30 : 21, h: largo ? 13 : 9 },
        faixas,
        camaras: cams,
        tuneis: [],
        trilhas: [],
        ondas: largo ? 1.3 : 1,
      };
    const cavada = c => c.tipo !== 'afresco';
    const c0 = cams[0];
    const topo = T.superficie(cena, mx),
      y0 = piso(c0);
    if (cavada(c0))
      cena.tuneis.push({
        p: curva([mx, topo - 2], [mx - 3, (topo + y0) / 2], [mx + 1, y0 - 5], 7).concat([
          [mx + 5, y0],
          [c0.x - c0.lado * (c0.w / 2 - 3), y0 + 1],
        ]),
        r,
        luz: 1,
        para: c0,
      });
    for (let i = 1; i < cams.length; i++) {
      const p = G.entre(cams[i - 1], cams[i], w);
      if (cavada(cams[i])) cena.tuneis.push({ p, r, luz: 1, para: cams[i] });
      else cena.trilhas.push({ p, r: largo ? 1.15 : 0.85, passo: largo ? 6 : 4.6, alfa: 0.42, para: cams[i] });
    }
    cena.trilhas.push({
      p: curva([cams[cams.length - 1].x, piso(cams[cams.length - 1]) + 4], [cams[cams.length - 1].x + 6, h - base], [w / 2, h - base * 0.35]),
      r: largo ? 1.15 : 0.85,
      passo: largo ? 6 : 4.6,
      alfa: 0.34,
    });
    return { w, h, ceu, base, col, celas, nomes, cena, largo, L: largo ? 25 : lim(16, 23, u * 0.4) };
  };

  // espalha as formigas pelo caminho: uma a ir, outra a voltar, a distâncias iguais; se são muitas, encolhem
  const espalha = (maos, caminho, L, cavar) => {
    const n = maos.length;
    L = min(L, max(9, caminho.l / (n * 1.25)));
    return maos.map((m, i) => {
      const p = (i + 0.5) / n,
        s = T.semente(m.n);
      return {
        caminho,
        L,
        mao: m,
        leva: m.leva || F.CARGAS[s % 12],
        comeco: i % 2 ? 1 - p / 2 : p / 2,
        cavar: cavar + (s % 100) / 60,
        passos: 22 + (s % 7),
      };
    });
  };
  // os últimos px do caminho que leva a uma câmara: o túnel, ou a trilha do que ainda se vai cavar
  G.vemDe = (cena, cam, resto) => {
    const t = [...(cena.tuneis || []), ...(cena.trilhas || [])].find(q => q.para === cam),
      volta = [];
    if (t)
      for (let i = t.p.length - 1; i > 0 && resto > 0; i--) {
        const [ax, ay] = t.p[i],
          [bx, by] = t.p[i - 1],
          l = hypot(bx - ax, by - ay),
          f = min(1, resto / l);
        volta.unshift([ax + (bx - ax) * f, ay + (by - ay) * f + t.r * 0.62]);
        resto -= l;
      }
    return volta;
  };
  // o caminho de cada formiga: do túnel por onde veio, pelo chão da câmara, até onde se cava
  G.formigasDe = (cena, cam, L, op) => {
    const e = cam.e,
      n = e.maos.length;
    if (!n) return [];
    const m = T.medidas(cam),
      y = cam.y + cam.h / 2 - m.an * 0.42,
      volta = G.vemDe(cena, cam, (op && op.volta) || L * 6);
    const x0 = cam.x - cam.lado * (cam.w / 2 - m.an * 1.6),
      x1 = cam.x + cam.lado * (cam.w * ((cam.aberto || 1) - 0.5) - m.an * 1.2 - L * 0.42),
      p = volta.concat([
        [x0, y],
        [x0 + (x1 - x0) * 0.5, y + m.an * 0.1],
        [x1, y],
      ]),
      c = F.caminho(p);
    return espalha(e.maos, c, L, 1.2);
  };
  G.formigasDaEntrada = (cena, L) => {
    const q = maosDe('entrada'),
      mx = cena.monte.x;
    if (!q.length) return [];
    const p = [[mx, T.superficie(cena, mx) + L * 0.7]],
      d = 1,
      ate = min(cena.w * 0.34, L * 9);
    for (let x = 0; x <= ate; x += 3) p.push([mx + d * x, T.superficie(cena, mx + d * x) + 0.4]);
    const c = F.caminho(p);
    return espalha(q, c, L, 1.5);
  };
})();
