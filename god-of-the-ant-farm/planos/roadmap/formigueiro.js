// formigueiro.js — a primeira tela viva: monta o mapa, pinta-o aos pedaços, anda com a lente e faz a abertura.
(function () {
  'use strict';
  const M = window.MAPA,
    T = window.TERRA,
    F = window.FORMIGAS,
    G = window.PAGINA,
    { $, el } = G;
  const { min, max, floor, ceil, round, abs, hypot, pow, sqrt, PI } = Math;
  const lim = (a, b, x) => (x < a ? a : x > b ? b : x);
  const vidro = $('#vidro'),
    mundo = $('#mundo'),
    camada = $('#camada'),
    lente = $('#lente'),
    lcv = $('canvas', lente),
    placa = $('#placa');
  let Q = null,
    tela = null,
    palco = null,
    pedacos = [],
    volta = 0,
    ultimo = '';

  // ------------------------------------------------------------------ montar: o tamanho, as letras, os lugares de tocar
  function monta() {
    const w = vidro.clientWidth,
      letras = $('#letras').offsetHeight,
      janela = G.janela();
    const cid = (w * 300) / 1360,
      alta = janela >= 720,
      base = alta ? (w >= 520 ? 76 : 64) : 46,
      mastro = round(w * 0.6235),
      texto = atePassar(mastro - 10);
    let ceu = round(letras + w * 0.158 + (alta ? 8 : 2));
    if (texto) ceu = max(ceu, ceil(texto + 30 + cid * 0.745)); // (a bandeira nunca toca nas palavras)
    $('#base').classList.toggle('curta', !alta);
    Q = G.traca(w, janela, ceu, base, rato());
    vidro.style.height = Q.h + 'px';
    const c = $('#cidade');
    c.style.cssText = `top:${ceu - cid * 0.885}px;width:${w}px;height:${cid}px`;
    $('#ceu').style.height = ceu + 30 + 'px';
    const b = $('#bandeira');
    b.style.cssText = `left:${mastro}px;top:${round(ceu - cid * 0.885 + cid * 0.14 - 27)}px`;
    // as imagens, por baixo da terra
    const fotos = $('#fotos');
    fotos.replaceChildren(
      ...Q.celas.map(q => {
        const r = G.lugarDaFoto(q.cam),
          i = el('img', {
            src: G.mini(q.e.s.arte, q.e.id),
            alt: '',
            decoding: 'async',
            on: {
              error() {
                if (!this.dataset.g) {
                  this.dataset.g = 1;
                  this.src = G.foto(q.e.s.arte, q.e.id);
                }
              },
            },
          });
        i.style.cssText = `left:${r.x}px;top:${r.y}px;width:${r.w}px;height:${r.h}px;object-position:${q.e.s.arte.foco || '50% 40%'}`;
        q.img = i;
        return i;
      }),
    );
    // enquanto a terra não se pinta, cada ato já tem a cor da sua
    const riscos = Q.nomes.map((n, i) => {
      const cor = `rgb(${T.CORES[G.terraDe(i)].map(c => round(c * (i === G.aqui.ia ? 0.62 : 0.42))).join()})`;
      return `${cor} ${round(i ? n.y : ceu)}px, ${cor} ${i < Q.nomes.length - 1 ? round(Q.nomes[i + 1].y) : Q.h}px`;
    });
    fotos.style.background = `linear-gradient(#0000 ${ceu}px, ${riscos.join(', ')})`;
    // os nomes dos atos e as câmaras: letras e ligações de verdade
    const depois = min(M.atos.length - 1, G.aqui.ia + 1);
    camada.replaceChildren(
      ...Q.nomes.flatMap(n => {
        const a = n.q.a,
          es = G.etapas.filter(e => e.ia === n.q.i),
          ok = es.every(e => e.e === 'pronto'),
          st = ok ? 'pronto' : n.q.i === G.aqui.ia ? 'agora' : n.q.i === depois ? 'vem depois' : '',
          linhas = Q.largo ? 1 : a.nome.length > 21 ? 3 : 2;
        const nome = el(
          'a',
          {
            class: 'ato-nome' + (ok ? ' pronto' : n.q.i === G.aqui.ia ? ' aqui' : ''),
            href: '#ato-' + a.id,
            style: { top: n.y + 'px', height: n.h + 'px', width: Q.col - (Q.largo ? 24 : 7) + 'px', '--cor': G.COR[G.terraDe(n.q.i)] },
            'aria-label': `Ato ${a.n}, ${a.nome}. ${es.filter(e => e.e === 'pronto').length} de ${es.length} etapas prontas`,
          },
          el('b', { text: a.n, class: a.n.length > 3 ? 'longo' : null }),
          el('span', {}, a.nome, st && n.h > linhas * 16 + 20 ? el('i', { text: st }) : null),
        );
        // cada ato e logo a seguir as suas câmaras: é a ordem do teclado e de quem ouve a página
        const celas = Q.celas.filter(q => q.e.ia === n.q.i);
        return [
          nome,
          ...celas.map(q =>
            el('a', {
              class: 'cela' + (q.e === G.aqui ? ' aqui' : ''),
              href: G.rota(q.e),
              'data-i': q.e.i,
              style: { left: q.x + 'px', top: q.y + 'px', width: q.w + 'px', height: q.h + 'px' },
              'aria-label': `${q.e.s.nome}. ${G.fala(q.e)}`,
            }),
          ),
        ];
      }),
    );
    G.marca(marcada);
    const k = Q.celas[G.aqui.i].cam,
      d = round(max(k.w, k.h) * (Q.largo ? 1.24 : 1.16));
    Q.aro = d;
    $('#aro').style.cssText = `left:${k.x - d / 2}px;top:${k.y - d / 2}px;width:${d}px;height:${d}px`;
    const dito = $('#aro span'),
      meia = dito.offsetWidth / 2 + 4;
    dito.style.left = lim(meia, w - meia, k.x) - k.x + d / 2 + 'px';
    // se um nome comprido não cabe na sua terra, as letras apertam um pouco
    camada.classList.remove('aperta');
    const nomes = [...camada.querySelectorAll('.ato-nome')];
    if (nomes.some(a => a.lastChild.offsetHeight > a.offsetHeight - 2)) camada.classList.add('aperta');
    // se ainda não cabe, sai primeiro a palavra do estado; e um nome que nem assim cabe acaba em reticências (inteiro, ele está na descida)
    for (const a of nomes) if (a.lastChild.offsetHeight > a.offsetHeight && $('i', a)) $('i', a).remove();
    for (const a of nomes)
      if (a.lastChild.offsetHeight > a.offsetHeight)
        a.lastChild.style.cssText = `display:-webkit-box;-webkit-box-orient:vertical;overflow:hidden;-webkit-line-clamp:${max(1, floor(a.offsetHeight / 14.5))}`;
    $('#base').style.height = base + 'px';
    // um terrário mais alto do que a janela sobe com a página até mostrar o fundo, e aí fica
    const tanque = $('#mapa');
    tanque.style.top = tanque.classList.contains('na-moldura') ? min(0, window.innerHeight - tanque.offsetHeight) + 'px' : '';
    Q.y0 = floor(ceu - 24);
    const s = G.dpr();
    tela = $('#terra');
    tela.width = round(w * s);
    tela.height = round((Q.h - Q.y0) * s);
    tela.style.cssText = `top:${Q.y0}px;width:${w}px;height:${Q.h - Q.y0}px`;
    pedacos = [];
    // as formigas do mapa: um canvas pequeno, só onde elas andam
    const fs = Q.celas.flatMap(q => G.formigasDe(Q.cena, q.cam, Q.L)).concat(G.formigasDaEntrada(Q.cena, Q.L));
    let x0 = w,
      y0 = Q.h,
      x1 = 0,
      y1 = 0;
    for (const f of fs)
      for (const p of f.caminho.p) {
        x0 = min(x0, p[0]);
        x1 = max(x1, p[0]);
        y0 = min(y0, p[1]);
        y1 = max(y1, p[1]);
      }
    if (!fs.length) {
      x0 = y0 = 0;
      x1 = y1 = 1;
    }
    const m = Q.L * 1.4;
    x0 = max(0, floor(x0 - m));
    y0 = floor(y0 - m);
    if (!palco) palco = F.palco($('#vivas'), {});
    palco.arruma(x0, y0, ceil(min(w, x1 + m) - x0), ceil(y1 + m - y0), fs);
    palco.depois = () => {
      const r = L.D / 2 / L.Z;
      if (L.viva && !L.mexe && L.y + r > palco.y && L.y - r < palco.y + palco.h && L.x + r > palco.x && L.x - r < palco.x + palco.w)
        desenhaLente(true);
    };
  }
  // até que altura descem as linhas do alto que passam de x
  function atePassar(x) {
    const v = vidro.getBoundingClientRect(),
      r = document.createRange();
    let y = 0;
    for (const e of [$('#onde'), $('#contagem')]) {
      r.selectNodeContents(e);
      for (const l of r.getClientRects()) if (l.right - v.left > x) y = max(y, l.bottom - v.top);
    }
    return y;
  }
  // com mouse, a lente segue o ponteiro; com o dedo, segura-se
  const rato = () => matchMedia('(hover: hover) and (pointer: fine)').matches;
  // a câmara da etapa que está aberta ganha um filete no mapa
  let marcada = null;
  G.marca = e => {
    marcada = e;
    for (const a of camada.querySelectorAll('.cela')) {
      const sim = !!e && +a.dataset.i === e.i;
      a.classList.toggle('aberta', sim);
      if (sim) a.setAttribute('aria-current', 'true');
      else a.removeAttribute('aria-current');
    }
  };
  // onde fica a imagem de uma câmara: numa que ainda se cava, só na parte já aberta, para nada de importante ficar debaixo da terra
  G.lugarDaFoto = c => {
    if (c.tipo === 'afresco') return { x: c.x - c.w * 0.5, y: c.y - c.h * 0.5, w: c.w, h: c.h };
    const j = T.medidas(c).jan,
      f = max(c.w * 0.02, min(c.w, c.h) * 0.046), // (o que a borda quebrada da janela pode avançar)
      r = { x: j.x - f, y: j.y - f, w: j.w + f * 2, h: j.h + f * 2 };
    if (c.tipo === 'agora') {
      const fechado = c.w * (1 - c.aberto) * 0.86;
      r.w -= fechado;
      if (c.lado < 0) r.x += fechado;
    }
    return r;
  };
  // a altura que o mapa deve encher: a tela, ou o vidro dentro da moldura
  G.janela = () => {
    const m = $('#mapa'),
      c = getComputedStyle(m);
    return m.classList.contains('na-moldura') ? G.altura() - parseFloat(c.paddingTop) - parseFloat(c.paddingBottom) : G.altura();
  };
  G.altura = () => {
    const p = $('#regua').offsetHeight;
    return p || window.innerHeight;
  };

  // ------------------------------------------------------------------ pintar, uma terra de cada vez, para o dedo nunca esperar
  async function pinta(vez) {
    const g = tela.getContext('2d'),
      s = G.dpr(),
      ns = Q.nomes,
      ordem = ns.map((n, i) => i).sort((a, b) => abs(a - G.aqui.ia) - abs(b - G.aqui.ia));
    G.tempos = { mapa: 0 };
    for (const i of ordem) {
      if (vez !== volta) return;
      const t = G.terraDe(i);
      if (!G.folha(t, true)) await G.pede(t, false);
      Q.cena.lampara = await G.abre('arte/lamparina.webp');
      await G.folga();
      if (vez !== volta) return;
      const a = performance.now(),
        y0 = i ? round(ns[i].y) : Q.y0,
        y1 = i < ns.length - 1 ? round(ns[i + 1].y) : Q.h,
        v = { x: 0, y: y0 - 2, w: Q.w, h: y1 - y0 + 4, s },
        c = T.pinta(Q.cena, v, G.qualquer),
        sy = round(2 * s),
        sh = round((y1 - y0) * s);
      g.clearRect(0, round((y0 - Q.y0) * s), c.width, sh);
      g.drawImage(c, 0, sy, c.width, sh, 0, round((y0 - Q.y0) * s), c.width, sh);
      Q.celas.forEach(q => q.e.ia === i && q.img.classList.add('ok'));
      if (i === G.aqui.ia) vidro.classList.add('cavado'); // (já há chão onde as formigas andam)
      G.tempos.mapa += performance.now() - a;
    }
    vidro.classList.add('completo');
    T.solta();
  }

  // ------------------------------------------------------------------ a lente
  // x, y: o ponto do mapa que ela mostra; cx, cy: onde ela está (com o dedo, acima dele; com o mouse, no próprio ponto)
  const L = (G.lente = { x: 0, y: 0, cx: 0, cy: 0, D: 184, Z: 2.6, viva: false, mexe: false, e: null, andou: -1e4 });
  let aux = null,
    quieta = null, // o que a lente mostra sem as formigas: só elas se movem com a lente parada
    pedido = 0;
  function tamanho(D, Z) {
    const s = G.dpr();
    L.D = D;
    L.Z = Z;
    L.s = s;
    lente.style.width = lente.style.height = D + 'px';
    if (lcv.width !== round(D * s)) lcv.width = lcv.height = round(D * s);
  }
  // o pedaço da terra visto de perto, com as imagens grandes: pinta-se uma vez e guarda-se
  function perto(v) {
    const c = T.pinta(Q.cena, v, G.qualquer),
      p = { cv: c, x: v.x, y: v.y, w: v.w, h: v.h, s: v.s };
    pedacos.push(p);
    return p;
  }
  async function fita(i) {
    const n = Q.nomes[i],
      q = Q;
    q.feitas = q.feitas || {};
    if (!n || q.feitas[i]) return;
    q.feitas[i] = 1;
    await G.pede(G.terraDe(i), true);
    await G.folga();
    if (q !== Q) return; // (o mapa mudou de tamanho no meio)
    const y = max(Q.y0, n.y - 4),
      v = { x: 0, y, w: Q.w, h: min(Q.h - y, n.y + n.h + 4 - y), s: min(G.dpr() * 2.2, 4000 / Q.w) },
      p = perto(v);
    p.ato = i;
    if (L.viva) pedeLente();
  }
  const cobre = (g, i, x, y, w, h, foco) => {
    if (!i || !i.naturalWidth) return;
    const k = max(w / i.naturalWidth, h / i.naturalHeight),
      a = w / k,
      b = h / k,
      f = (foco || '50% 40%').split(' ').map(q => parseFloat(q) / 100);
    g.drawImage(i, (i.naturalWidth - a) * f[0], (i.naturalHeight - b) * f[1], a, b, x, y, w, h);
  };
  function desenhaLente(soFormigas) {
    const { x, y, D, Z, s } = L,
      R = D / 2,
      g = lcv.getContext('2d');
    if (!quieta) quieta = document.createElement('canvas');
    if (soFormigas && quieta.width === lcv.width) copiaPara(g, quieta);
    else {
      desenhaParado(g);
      if (quieta.width !== lcv.width) quieta.width = quieta.height = lcv.width;
      copiaPara(quieta.getContext('2d'), lcv);
    }
    g.setTransform(Z * s, 0, 0, Z * s, (R - x * Z) * s, (R - y * Z) * s);
    if (palco) palco.pinta(g, Z * s);
  }
  function copiaPara(g, cv) {
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.globalCompositeOperation = 'copy';
    g.drawImage(cv, 0, 0);
    g.globalCompositeOperation = 'source-over';
  }
  function desenhaParado(g) {
    const { x, y, D, Z, s } = L,
      R = D / 2,
      r = R / Z + 2,
      corre = performance.now() - L.andou < 110; // a andar, pinta-se à pressa; parada, com todo o esmero
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.globalCompositeOperation = 'source-over';
    g.fillStyle = '#0b0906';
    g.fillRect(0, 0, lcv.width, lcv.height);
    g.setTransform(Z * s, 0, 0, Z * s, (R - x * Z) * s, (R - y * Z) * s);
    g.imageSmoothingQuality = corre ? 'low' : 'high';
    if (y - r < Q.ceu + 12) {
      const a = $('#ceu'),
        b = $('#cidade'),
        t = parseFloat(b.style.top);
      if (a.naturalWidth) cobre(g, a, 0, 0, Q.w, Q.ceu + 30, '50% 100%');
      if (b.naturalWidth) g.drawImage(b, 0, t, Q.w, (Q.w * 300) / 1360);
    }
    if (y + r > Q.ceu - 20) {
      for (const q of Q.celas) {
        const c = q.cam;
        if (abs(c.x - x) > r + c.w / 2 || abs(c.y - y) > r + c.h / 2) continue;
        const u = G.lugarDaFoto(c),
          f = G.foto(q.e.s.arte, q.e.id),
          i = grandes[f];
        cobre(g, i && i.naturalWidth ? i : q.img, u.x, u.y, u.w, u.h, q.e.s.arte.foco);
      }
      g.save();
      g.beginPath();
      const fs = pedacos.filter(p => p.ato != null && p.y < y + r && p.y + p.h > y - r);
      for (const n of Q.nomes)
        if (!fs.some(p => p.ato === n.q.i) && n.y < y + r && n.y + n.h > y - r)
          g.rect(0, n.q.i ? n.y : Q.y0, Q.w, n.h + (n.q.i ? 0 : 30) + (n.q.i === Q.nomes.length - 1 ? Q.base : 0));
      g.clip();
      g.drawImage(tela, 0, Q.y0, Q.w, Q.h - Q.y0);
      g.restore();
      for (const p of fs) {
        const n = Q.nomes[p.ato],
          a = p.ato ? n.y : p.y,
          b = p.ato === Q.nomes.length - 1 ? p.y + p.h : n.y + n.h;
        g.drawImage(p.cv, 0, (a - p.y) * p.s, p.cv.width, (b - a) * p.s, p.x, a, p.w, b - a);
      }
      for (const p of pedacos)
        if (p.ato == null && abs(p.x + p.w / 2 - x) < r + p.w / 2 && abs(p.y + p.h / 2 - y) < r + p.h / 2 && p.inteiro)
          g.drawImage(p.cv, p.x, p.y, p.w, p.h);
    }
    // o vidro grosso puxa a imagem para a beirada: anéis cada vez mais ampliados, tantos que o degrau entre dois não se veja
    // (a andar, poucos: são eles o que mais custa, e ninguém os conta num vidro que corre)
    g.setTransform(1, 0, 0, 1, 0, 0);
    if (!aux) aux = document.createElement('canvas');
    if (aux.width !== lcv.width) aux.width = aux.height = lcv.width;
    const W = lcv.width;
    copiaPara(aux.getContext('2d'), lcv);
    g.imageSmoothingQuality = 'low';
    const n = corre ? 5 : lim(8, 40, ceil((W / 2) * 0.09));
    for (let i = 0; i < n; i++) {
      const a = 0.82 + 0.18 * sqrt(i / n),
        k = 1 + (0.115 * (i + 1)) / n;
      g.save();
      g.beginPath();
      g.arc(W / 2, W / 2, W / 2, 0, 7);
      g.arc(W / 2, W / 2, (W / 2) * a, 0, 7, true);
      g.clip();
      g.translate(W / 2, W / 2);
      g.scale(k, k);
      g.drawImage(aux, -W / 2, -W / 2);
      g.restore();
    }
  }
  const pedeLente = () => {
    if (!pedido)
      pedido = requestAnimationFrame(() => {
        pedido = 0;
        if (L.viva) desenhaLente();
      });
  };
  const grandes = {};
  const grande = e => {
    const f = G.foto(e.s.arte, e.id);
    if (!grandes[f]) {
      grandes[f] = new Image();
      grandes[f].onload = pedeLente;
      grandes[f].src = f;
    }
    return grandes[f];
  };
  const sob = (x, y) => {
    let q = Q.celas.find(c => x >= c.x && x < c.x + c.w && y >= c.y && y < c.y + c.h);
    if (!q && y > Q.ceu - 6) {
      let m = 1e9;
      for (const c of Q.celas) {
        const d = hypot(c.cam.x - x, c.cam.y - y);
        if (d < m) {
          m = d;
          q = c;
        }
      }
      if (m > 90) q = null;
    }
    return q || null;
  };
  // mostra um ponto do mapa e diz o que é
  function leva(x, y, modo) {
    const D = L.D,
      novo = !L.viva;
    L.x = x = lim(4, Q.w - 4, x);
    L.y = y = lim(Q.ceu * 0.55, Q.h - 6, y);
    if (novo) {
      L.viva = true;
      lente.hidden = placa.hidden = false;
      vidro.classList.add('com-lente');
    }
    lente.dataset.modo = modo;
    const q = sob(x, y),
      ia = Q.nomes.findIndex(n => y < n.y + n.h);
    if (ia >= 0 && y > Q.ceu - 10) {
      fita(ia);
      clearTimeout(L.t);
      L.t = setTimeout(() => {
        fita(ia + 1);
        fita(ia - 1);
      }, 260);
    }
    if (q !== L.e || !placa.firstChild) dizO(q, modo);
    poeLente(x, y, modo, D);
    L.andou = performance.now();
    clearTimeout(L.parou);
    L.parou = setTimeout(pedeLente, 130);
    pedeLente();
  }
  function dizO(q, modo) {
    const e = q && q.e;
    L.e = q;
    placa.dataset.e = e ? e.e : 'pronto';
    const linhas = [
      el('b', { text: e ? e.s.nome : 'O jogo no ar' }),
      el('span', {}, G.icone('e-' + (e ? e.e : 'pronto')), ' ', e ? G.PALAVRA[e.e] : 'Versão ' + M.no_ar.versao),
      e && e.c.pronto && e.e !== 'pronto' && el('em', { class: 'quantas', text: `${e.c.pronto} de ${e.c.total} partes prontas` }),
      el('em', { text: modo === 'dedo' ? 'toque na lente para abrir' : modo === 'tecla' ? 'Enter para abrir' : 'clique para abrir' }),
    ];
    placa.replaceChildren(...linhas.filter(Boolean));
    if (e) grande(e);
  }
  // onde ficam a lente e a placa: o dedo nunca as tapa, e nenhuma sai da tela
  function poeLente(x, y, modo, D) {
    const topo = max(4, scrollY - vidro.offsetTop + 4),
      R = D / 2 + 5,
      pw = placa.offsetWidth,
      ph = placa.offsetHeight;
    let px, py;
    L.cx = lim(R, max(R, Q.w - R), x);
    L.cy = modo === 'dedo' ? y - D / 2 - 34 : y;
    if (modo === 'dedo' && L.cy - R < topo) L.cy = max(topo + R, y - D / 2 - 34);
    if (L.cy - R - ph - 6 >= topo) {
      px = lim(6, max(6, Q.w - pw - 6), L.cx - pw / 2);
      py = L.cy - R - ph - 6;
    } else if (modo === 'dedo') {
      const d = x > Q.w / 2 ? 1 : -1;
      L.cx = d > 0 ? Q.w - R : R;
      px = d > 0 ? max(4, Q.w - R * 2 - pw - 6) : min(Q.w - pw - 4, R * 2 + 6);
      py = max(topo, L.cy - ph / 2);
    } else {
      px = lim(6, max(6, Q.w - pw - 6), L.cx - pw / 2);
      py = L.cy + R + 6;
    }
    lente.style.transform = `translate(${L.cx - D / 2}px,${L.cy - D / 2}px)`;
    placa.style.transform = `translate(${round(px)}px,${round(py)}px)`;
  }
  function larga(ja) {
    if (!L.viva) return;
    L.viva = L.mexe = false;
    vidro.classList.remove('com-lente');
    clearTimeout(L.t);
    L.e = null;
    const f = () => {
      if (!L.viva) {
        lente.hidden = placa.hidden = true;
        placa.replaceChildren();
      }
    };
    ja ? f() : setTimeout(f, 220);
  }
  const abreSob = () => {
    const e = L.e && L.e.e;
    larga();
    G.vai(e ? G.rota(e) : '#abrir');
  };
  G.largaLente = larga;

  // ------------------------------------------------------------------ os dedos e o mouse
  let D0 = null,
    semClique = 0,
    parou = false; // (o toque que acaba a abertura não abre nada)
  const ponto = ev => {
    const r = vidro.getBoundingClientRect();
    return [ev.clientX - r.left, ev.clientY - r.top];
  };
  const ferramenta = () => tamanho(Q.largo ? lim(180, 236, Q.w * 0.46) : lim(150, 186, Q.w * 0.47), Q.largo ? 3 : 2.6);
  function comeca(ev) {
    if (G.abrindo) return;
    ferramenta();
    D0.lente = L.mexe = true;
    clearTimeout(D0.t);
    const [x, y] = ponto(ev);
    leva(x + D0.dx, y + D0.dy, 'dedo');
    try {
      vidro.setPointerCapture(ev.pointerId);
    } catch (e) {
      /* o dedo já saiu */
    }
  }
  vidro.addEventListener('pointerdown', ev => {
    parou = !!G.abrindo;
    if (parou) G.abrindo();
    if (parou || ev.pointerType === 'mouse' || !Q) return;
    const [x, y] = ponto(ev),
      naLente = L.viva && hypot(x - L.cx, y - L.cy) < L.D / 2 + 8,
      k = Q.celas[G.aqui.i].cam,
      noAro = hypot(x - k.x, y - k.y) < Q.aro / 2 + 6;
    D0 = {
      x,
      y,
      id: ev.pointerId,
      lente: false,
      naLente,
      dx: naLente ? L.x - x : 0,
      dy: naLente ? L.y - y : 0,
      t: setTimeout(() => D0 && !D0.lente && comeca(ev), naLente ? 90 : noAro ? 170 : 300),
    };
  });
  vidro.addEventListener('pointermove', ev => {
    if (!Q || G.abrindo) return;
    const [x, y] = ponto(ev);
    if (ev.pointerType === 'mouse') {
      if (y < Q.ceu * 0.5 || ev.buttons) {
        larga();
        return;
      }
      if (!L.viva || L.D > 240) ferramenta();
      leva(x, y, 'mouse');
      return;
    }
    if (!D0 || D0.id !== ev.pointerId) return;
    const dx = abs(x - D0.x),
      dy = abs(y - D0.y);
    if (!D0.lente) {
      if ((dx > 9 && dx > dy * 1.1) || (D0.naLente && dx + dy > 5)) comeca(ev);
      else if (dy > 12) clearTimeout(D0.t);
      return;
    }
    leva(x + D0.dx, y + D0.dy, 'dedo');
  });
  const solta = ev => {
    if (!D0 || D0.id !== ev.pointerId) return;
    clearTimeout(D0.t);
    if (D0.lente) {
      semClique = performance.now() + 450;
      L.mexe = false;
      pedeLente();
    } else if (ev.type === 'pointerup' && D0.naLente) {
      semClique = performance.now() + 450;
      abreSob();
    }
    D0 = null;
  };
  vidro.addEventListener('pointerup', solta);
  vidro.addEventListener('pointercancel', solta);
  vidro.addEventListener('pointerleave', ev => {
    if (ev.pointerType === 'mouse') larga();
  });
  vidro.addEventListener(
    'touchmove',
    ev => {
      if (D0 && D0.lente && ev.cancelable) ev.preventDefault();
    },
    { passive: false },
  );
  vidro.addEventListener('contextmenu', ev => {
    if (D0 && D0.lente) ev.preventDefault();
  });
  vidro.addEventListener(
    'click',
    ev => {
      if (parou || performance.now() < semClique) {
        parou = false;
        ev.preventDefault();
        ev.stopPropagation();
        return;
      }
      if (!Q || G.abrindo || ev.detail === 0) return;
      const [x, y] = ponto(ev),
        f = palco.perto(x, y, Q.largo ? 12 : 10);
      if (f) {
        ev.preventDefault();
        larga(true);
        G.balao(f.mao, ev.clientX, ev.clientY);
      } else larga();
    },
    true,
  );
  camada.addEventListener('focusin', ev => {
    const a = ev.target.closest('.cela');
    let v = false;
    try {
      v = a && a.matches(':focus-visible');
    } catch (e) {
      /* navegador antigo: sem lente no teclado */
    }
    if (!v || G.abrindo) return;
    const c = Q.celas[+a.dataset.i].cam;
    ferramenta();
    leva(c.x, c.y, 'tecla');
  });
  camada.addEventListener('focusout', () => {
    if (lente.dataset.modo === 'tecla') larga();
  });
  addEventListener(
    'scroll',
    () => {
      if (L.viva && !L.mexe && lente.dataset.modo === 'dedo' && abs(scrollY - (L.r || 0)) > 60) larga();
      if (!L.viva || L.mexe) L.r = scrollY;
    },
    { passive: true },
  );

  // ------------------------------------------------------------------ a abertura: dentro da lente, e para trás até se ver tudo
  for (const q of ['wheel', 'keydown']) addEventListener(q, () => G.abrindo && G.abrindo(), { passive: true });
  async function abertura(vez) {
    const k = Q.celas[G.aqui.i].cam,
      w = Q.w,
      alto = min(Q.h, G.janela()),
      D = min(w * 0.97, alto * 0.62),
      Z = D / Q.aro,
      cx = w / 2,
      cy = max(alto * 0.56, $('#letras').offsetHeight + D * 0.5 - 6),
      s = min(G.dpr(), 1.6),
      r = Q.aro / 2 + 1;
    tamanho(D, Z);
    L.x = k.x;
    L.y = k.y;
    const f = grande(G.aqui);
    // as terras vizinhas que também cabem na lente (sem elas, a beirada seria cor lisa)
    const vizinhas = Q.nomes.filter(n => n.q.i !== G.aqui.ia && n.y < k.y + r && n.y + n.h > k.y - r).map(n => G.pede(G.terraDe(n.q.i), false));
    const pronto = Promise.all([
      G.pede(G.terraDe(G.aqui.ia), true),
      G.abre('arte/lamparina.webp').then(im => (Q.cena.lampara = im)),
      f.decode ? f.decode().catch(() => 0) : 0,
      formigas,
    ]);
    const deu = await Promise.race([pronto.then(() => true), G.pausa(2600).then(() => false)]);
    if (deu) await Promise.race([Promise.all(vizinhas), G.pausa(700)]);
    if (vez !== volta || !deu) return fim();
    const p = perto({ x: k.x - r, y: k.y - r, w: r * 2, h: r * 2, s: Z * s });
    p.inteiro = true;
    L.viva = true;
    lente.hidden = false;
    lente.dataset.modo = 'abertura';
    desenhaLente();
    vidro.classList.add('dentro');
    const poe = z => {
      const u = (1 - 1 / z) / (1 - 1 / Z),
        x = k.x + (cx - k.x) * u,
        y = k.y + (cy - k.y) * u;
      return [
        `translate(${x - k.x * z}px,${y - k.y * z}px) scale(${z})`,
        `translate(${x - ((D / 2) * z) / Z}px,${y - ((D / 2) * z) / Z}px) scale(${z / Z})`,
      ];
    };
    const a = poe(Z);
    mundo.style.transform = a[0];
    lente.style.transform = a[1];
    // qualquer toque acaba o movimento, onde quer que ele vá
    let parado = false,
      para = null;
    const anima = [],
      parada = new Promise(r => (para = r));
    G.abrindo = () => {
      parado = true;
      anima.forEach(q => q.finish());
      para();
    };
    // fica-se dentro da lente enquanto o mapa se pinta por trás dela (no mínimo o tempo de olhar)
    pintura = pinta(vez);
    await Promise.race([Promise.all([pintura, G.pausa(750)]), G.pausa(4000), parada]);
    if (vez !== volta) return fim();
    if (!parado && mundo.animate) {
      const n = 36,
        A = [],
        B = [];
      for (let i = 0; i <= n; i++) {
        const t = i / n,
          e = t < 0.5 ? 4 * t * t * t : 1 - pow(-2 * t + 2, 3) / 2,
          q = poe(pow(Z, 1 - e));
        A.push({ transform: q[0] });
        B.push({ transform: q[1] });
      }
      const o = { duration: 2100, easing: 'linear', fill: 'both' };
      anima.push(mundo.animate(A, o), lente.animate(B, o));
      vidro.classList.add('recua');
      await Promise.all(anima.map(q => q.finished.catch(() => 0)));
    }
    mundo.style.transform = '';
    lente.style.transform = '';
    anima.forEach(q => q.cancel());
    return fim();
    function fim() {
      G.abrindo = null;
      if (L.viva && lente.dataset.modo === 'abertura') {
        L.viva = false;
        lente.hidden = true;
      }
      vidro.classList.remove('dentro', 'recua', 'espera');
      vidro.classList.add('aberto');
      mundo.style.transform = '';
    }
  }

  // ------------------------------------------------------------------ tudo começa aqui
  let pintura = null;
  const formigas = F.carrega().then(() => {
    F.redesenha();
    F.acorda();
  });
  G.comecaMapa = async comAbertura => {
    const v = ++volta;
    monta();
    ultimo = Q.w + 'x' + G.altura();
    if (comAbertura && !G.quieto()) {
      vidro.classList.add('espera');
      await abertura(v);
      if (!pintura) pintura = pinta(v);
    } else {
      vidro.classList.add('aberto');
      vidro.classList.remove('espera');
      pintura = pinta(v);
    }
    await pintura;
    await G.pausa(500);
    if (v === volta) await fita(G.aqui.ia);
    // com o mouse a lente está sempre à mão: no sossego, prepara-se o resto do mapa visto de perto
    if (Q.largo && matchMedia('(hover: hover)').matches)
      for (let i = 0; i < M.atos.length && v === volta; i++) {
        await G.pausa(500);
        await fita(i);
      }
  };
  // a tela mudou de tamanho: refaz-se quando a largura muda, ou a altura muda de verdade (a barra do navegador não conta)
  let espera = 0;
  addEventListener('resize', () => {
    clearTimeout(espera);
    espera = setTimeout(() => {
      if (!Q) return;
      const w = vidro.clientWidth,
        h = G.altura();
      if (w === Q.w && abs(h - +ultimo.split('x')[1]) < 120) return;
      larga(true);
      if (G.abrindo) G.abrindo();
      G.comecaMapa(false);
    }, 180);
  });
  G.mapaPronto = () => pintura;
  G.palcoDoMapa = () => palco;
  G.tracado = () => Q;
})();
