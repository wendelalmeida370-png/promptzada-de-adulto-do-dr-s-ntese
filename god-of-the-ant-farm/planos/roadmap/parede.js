// parede.js — a terra atrás de cada pedaço da descida. Mede no HTML onde ficaram os vãos (.vao) e as letras (.calmo),
// passa o caminho pelos vãos, na ordem da feitura, e pinta aos pedaços, só perto de quem lê.
// Uma parede é { sec, terra, acima, fio, cena(P) … }; quem a pede é pagina.js.
(function () {
  'use strict';
  const T = window.TERRA,
    F = window.FORMIGAS,
    G = window.PAGINA,
    { el, curva, piso } = G;
  const { min, max, floor, ceil, round, abs } = Math;
  const FATIA = 300; // a altura de cada pedaço pintado, em px
  const paredes = (G.paredes = []);

  G.parede = (sec, op) => {
    const fotos = el('div', { class: 'fotos' }),
      terras = el('div', { class: 'terras' }),
      vivas = el('div', { class: 'vivas' });
    sec.prepend(el('div', { class: 'fundo', 'aria-hidden': 'true' }, fotos, terras, vivas));
    const P = Object.assign({ sec, fotos, terras, vivas, fatias: [], palcos: [], cena: null, larga: 0, alta: 0 }, op);
    vestir(P);
    paredes.push(P);
    return P;
  };

  // enquanto não está pintada, a parede é a terra lisa, já com a cor certa
  function vestir(P) {
    const l = P.luz || G.LUZ[P.terra],
      cor = `rgb(${l.map(q => round(q * 255)).join()})`;
    P.sec.style.background = `${cor} url(arte/t-${P.terra + 1}.webp) 0 0/300px`;
    P.sec.style.backgroundBlendMode = 'multiply';
  }

  // ------------------------------------------------------------------ medir (só lê)
  const lugar = (e, R) => {
    const r = e.getBoundingClientRect();
    return { x: r.left - R.left, y: r.top - R.top, w: r.width, h: r.height };
  };
  function mede(P) {
    const R = P.sec.getBoundingClientRect();
    P.larga = round(R.width);
    P.alta = ceil(R.height);
    P.vaos = [...P.sec.querySelectorAll('.vao')].map(v => {
      const r = lugar(v, R),
        o = v._v,
        x = r.x + r.w / 2,
        y = r.y + r.h / 2,
        lado = o.lado || 1;
      const c = o.e ? G.camaraDe(o.e, x, y, r.w, r.h, lado) : { x, y, w: r.w, h: r.h, lado, sem: T.semente(o.foto), tipo: 'aberta', brilho: 1 };
      c.vao = v;
      c.entrada = o.entrada;
      c.foto = o.foto;
      c.foco = o.foco;
      return c;
    });
    P.calmos = [...P.sec.querySelectorAll('.calmo')].map(e => Object.assign(lugar(e, R), { f: 0.42 }));
    P.achados = [...P.sec.querySelectorAll('.achado')].map(e => {
      const r = lugar(e, R),
        s = +e.dataset.s || 1;
      return { i: +e.dataset.o, x: r.x + r.w / 2, y: r.y + r.h / 2, t: r.w, g: +e.dataset.g || 0, sem: s * 37 };
    });
  }

  // ------------------------------------------------------------------ o caminho, de vão em vão
  // estado: onde ele vem descendo. lado: -1 pela margem esquerda, 1 pela direita
  G.fio = (P, estado) => {
    const w = P.larga,
      m = w >= 620 ? 21 : 9,
      margem = l => (l < 0 ? m : w - m),
      r = w >= 620 ? 6.5 : 4.6,
      tuneis = [],
      trilhas = [],
      cavada = c => c.tipo !== 'afresco';
    let onde = { margem: true, lado: estado.lado, y: -14 };
    const poe = (p, aberto, para) =>
      aberto ? tuneis.push({ p, r, luz: 0.9, folga: 0.26, para }) : trilhas.push({ p, r: w >= 620 ? 1.9 : 1.6, passo: 9, alfa: 0.55 });
    // uma descida comprida serpenteia, porque nada do que uma formiga faz é reto; as pontas ficam no lugar, para um pedaço encontrar o outro
    const desce = (x, y0, y1) => {
      const p = [[x, y0]],
        A = (w >= 620 ? 11 : 4) * (x < w / 2 ? 1 : -1),
        k = P.terra * 9;
      for (let y = y0 + 12; y < y1 - 6; y += 12)
        p.push([x + A * max(0, min(1, (min(y - y0, y1 - y) - 14) / 26)) * (0.16 + T.ru(y / 71, k + 2) + 0.35 * T.ru(y / 23, k + 5)), y]);
      if (y1 > y0) p.push([x, y1]);
      return p;
    };
    // de debaixo de uma pintura até a margem mais perto dela
    const praMargem = aberto => {
      const x = margem(onde.lado),
        [a, b] = onde.p;
      poe(curva([a, b], [a, b + 13], [(a + x) / 2, b + 15], 6).concat(curva([(a + x) / 2, b + 15], [x, b + 17], [x, b + 36], 6)), aberto);
      onde = { margem: true, lado: onde.lado, y: b + 35 };
    };
    P.vaos.forEach((c, i) => {
      const an = T.medidas(c).an,
        chao = piso(c),
        prox = P.vaos[i + 1];
      if (onde.dentro && c.entrada !== 'cima') praMargem(cavada(c));
      if (c.entrada === 'cima') {
        // entra pelo teto: a trilha das pinturas, em curvas
        const alvo = [c.x, c.y - c.h / 2 + 4];
        const p = onde.margem
          ? desce(margem(onde.lado), onde.y, alvo[1] - 34).concat(
              curva([margem(onde.lado), alvo[1] - 34], [margem(onde.lado), alvo[1] - 14], [(margem(onde.lado) + c.x) / 2, alvo[1] - 14], 6),
              curva([(margem(onde.lado) + c.x) / 2, alvo[1] - 14], [c.x, alvo[1] - 14], alvo, 6),
            )
          : onda(onde.p, alvo);
        poe(p, cavada(c), c);
        onde = { p: [c.x, c.y + c.h / 2 - 3], lado: c.x < w / 2 ? -1 : 1, dentro: c };
      } else {
        // entra pelo chão, de lado: dá para uma formiga andar
        const l = -c.lado,
          e = [c.x + l * (c.w / 2 - an * 1.1), chao],
          x = margem(l);
        if (onde.margem)
          poe(
            desce(margem(onde.lado), onde.y, e[1] - 20).concat(
              curva(
                [margem(onde.lado), e[1] - 20],
                [margem(onde.lado), e[1]],
                [margem(onde.lado) + (l === onde.lado ? -l : l * -1) * 6, e[1] + 1],
                6,
              ),
              [e],
            ),
            cavada(c),
            c,
          );
        else poe(curva(onde.p, [(onde.p[0] + e[0]) / 2, max(onde.p[1], e[1]) + 5], e), cavada(c), c);
        const fechada = c.tipo === 'agora',
          sai = [c.x + c.lado * (c.w / 2 - an * 1.1), chao];
        if (fechada) onde = { margem: true, lado: l, y: e[1] - 12 };
        else if (prox && prox.entrada !== 'cima' && abs(prox.y - c.y) < c.h * 0.5) onde = { p: sai, lado: c.lado };
        else {
          const X = margem(c.lado),
            aberto = cavada(c) && (prox ? cavada(prox) : estado.segue);
          poe([sai].concat(curva([X - c.lado * 8, sai[1] + 1], [X, sai[1] + 2], [X, sai[1] + 18], 6)), aberto);
          onde = { margem: true, lado: c.lado, y: sai[1] + 17 };
        }
      }
    });
    if (!onde.margem) praMargem(false);
    poe(desce(margem(onde.lado), onde.y, P.alta + 14), estado.segue);
    return { tuneis, trilhas, r };
  };
  // de um vão ao que está abaixo dele, em S
  const onda = (a, b) => {
    const y = (a[1] + b[1]) / 2,
      x = (a[0] + b[0]) / 2;
    return curva(a, [a[0], y], [x, y], 7).concat(curva([x, y], [b[0], y], b, 7).slice(1));
  };

  // ------------------------------------------------------------------ montar a cena de uma parede já medida
  function monta(P) {
    const w = P.larga,
      h = P.alta,
      faixas = [];
    if (P.acima != null) faixas.push({ y: -99, terra: P.acima, luz: G.LUZ[P.acima] }, { y: 13, terra: P.terra, luz: P.luz || G.LUZ[P.terra] });
    else faixas.push({ y: -99, terra: P.terra, luz: P.luz || G.LUZ[P.terra] });
    P.cena = {
      w,
      h,
      folha: 512,
      chao: null,
      ondas: 1.7,
      faixas,
      camaras: P.vaos,
      tuneis: [],
      trilhas: [],
      calmos: P.calmos,
      achados: P.achados,
      objetos: null,
    };
    if (P.estado) {
      const f = G.fio(P, P.estado);
      P.cena.tuneis = f.tuneis;
      P.cena.trilhas = f.trilhas;
    }
    P.cena.lampadas = P.achados.map(a => ({ x: a.x - a.t * 0.3, y: a.y - a.t * 0.5, f: 0.85, r: a.t * 1.1 })); // (uma réstia de luz, para se ver o que está enterrado)
    if (P.enfeita) P.enfeita(P);
    P.fotos.replaceChildren(
      ...P.vaos.map(c => {
        const r = G.lugarDaFoto(c),
          i = el('img', {
            alt: '',
            decoding: 'async',
            on: {
              error() {
                this.remove();
              },
            },
          });
        i.style.cssText = `left:${r.x}px;top:${r.y}px;width:${r.w}px;height:${r.h}px;object-position:${c.foco || '50% 40%'}`;
        i._de = r.y;
        i._ate = r.y + r.h;
        i._src = c.foto;
        return i;
      }),
    );
    // as formigas de cada câmara em obra, cada uma no seu canvas pequeno
    P.palcos.forEach(p => {
      F.solta(p);
      p.canvas.remove();
    });
    P.palcos = [];
    for (const c of P.vaos)
      if (c.e && c.e.maos.length && c.tipo === 'agora') P.palcos.push(palco(P, G.formigasDe(P.cena, c, G.passada(c), { volta: 60 })));
    if (P.bando) for (const fs of P.bando(P)) P.palcos.push(palco(P, fs));
    // as fatias, ainda por pintar
    P.fatias.forEach(f => {
      if (ver) ver.unobserve(f.cv);
    });
    P.fatias = [];
    for (let y = 0; y < h; y += FATIA) {
      const cv = el('canvas'),
        f = { P, cv, y, h: min(FATIA, h - y), pintada: false, perto: !ver };
      cv.width = cv.height = 1;
      cv._f = f;
      cv.style.cssText = `top:${y}px;width:${w}px;height:${f.h}px`;
      P.fatias.push(f);
    }
    P.terras.replaceChildren(...P.fatias.map(f => f.cv));
    P.fatias.forEach(f => ver && ver.observe(f.cv));
  }
  G.passada = c => max(26, min(64, c.w * 0.115)); // o tamanho da formiga numa câmara grande
  function palco(P, fs) {
    const cv = el('canvas'),
      p = F.palco(cv, {});
    let x0 = 1e9,
      y0 = 1e9,
      x1 = -1e9,
      y1 = -1e9;
    for (const f of fs)
      for (const q of f.caminho.p) {
        const m = f.L * 1.1;
        x0 = min(x0, q[0] - m);
        x1 = max(x1, q[0] + m);
        y0 = min(y0, q[1] - m);
        y1 = max(y1, q[1] + f.L * 0.5);
      }
    x0 = max(0, floor(x0));
    y0 = floor(y0);
    P.vivas.append(cv);
    p.arruma(x0, y0, ceil(min(P.larga, x1)) - x0, ceil(y1) - y0, fs);
    return p;
  }

  // ------------------------------------------------------------------ pintar: uma fatia de cada vez, a mais perto primeiro
  const ver =
    'IntersectionObserver' in window
      ? new IntersectionObserver(
          es => {
            for (const e of es) if (e.target._f) e.target._f.perto = e.isIntersecting;
            roda();
          },
          { rootMargin: '90% 0px' },
        )
      : null;
  let rodando = false,
    objetos = null,
    lampara = null;
  async function roda() {
    if (rodando) return;
    rodando = true;
    for (;;) {
      const meio = innerHeight / 2;
      let q = null,
        m = 1e9;
      for (const P of paredes)
        if (P.cena && P.sec.isConnected && P.sec.offsetParent)
          for (const f of P.fatias)
            if (f.perto && !f.pintada) {
              const r = f.cv.getBoundingClientRect(),
                d = abs((r.top + r.bottom) / 2 - meio);
              if (d < m) {
                m = d;
                q = f;
              }
            }
      if (!q) break;
      await pintaFatia(q);
      alivia(meio);
      await G.folga();
    }
    rodando = false;
    T.solta();
    adianta();
  }
  // uma imagem pede-se quando a terra em volta dela se pinta; no sossego, também as das telas seguintes.
  // enquanto o mapa não está inteiro, só as que estão à vista: a primeira tela passa à frente
  const cedo = () => !document.querySelector('#vidro.completo.aberto') && document.getElementById('aberta').hidden;
  const pedeFoto = i => {
    if (i._src) i.src = i._src;
    i._src = '';
  };
  async function adianta() {
    for (let k = 0; k < 60 && cedo(); k++) await G.pausa(400);
    await G.pausa(300);
    const h = innerHeight;
    for (const P of paredes)
      for (const i of P.fotos.children) {
        const r = i._src && i.getBoundingClientRect();
        if (r && r.width && r.top < h * 3 && r.bottom > -h) pedeFoto(i);
      }
  }
  async function pintaFatia(f) {
    const { P } = f,
      cena = P.cena,
      s = min(G.dpr(), 1.5);
    f.pintada = true;
    const ate = cedo() ? innerHeight : 1e9;
    for (const i of P.fotos.children) if (i._de < f.y + f.h && i._ate > f.y && i.getBoundingClientRect().top < ate) pedeFoto(i);
    await Promise.all(cena.faixas.map(q => G.pede(q.terra, true).then(i => i || G.pede(q.terra, false))));
    lampara = lampara || (await G.abre('arte/lamparina.webp'));
    cena.lampara = lampara;
    if (cena.achados.length) {
      objetos = objetos || (await G.abre('arte/objetos.webp'));
      cena.objetos = objetos;
    }
    if (cena !== P.cena) return; // (a página mudou de tamanho no meio)
    const M = 4,
      c = T.pinta(cena, { x: 0, y: f.y - M, w: cena.w, h: f.h + M * 2, s }, G.qualquer),
      W = c.width,
      H = round(f.h * s);
    f.cv.width = W;
    f.cv.height = H;
    f.cv.getContext('2d').drawImage(c, 0, round(M * s), W, H, 0, 0, W, H);
    f.cv.classList.add('ok');
    f.vista = true;
    descobre(P);
  }
  // uma imagem só aparece quando a terra em volta dela já está pintada
  function descobre(P) {
    for (const i of P.fotos.children) {
      const falta = P.fatias.some(f => !f.vista && f.y < i._ate && f.y + f.h > i._de);
      i.classList.toggle('ok', !falta);
    }
  }
  // numa tela muito grande, a terra que ficou longe volta a ser lisa: a memória tem teto
  const TETO = 22e6;
  function alivia(meio) {
    const feitas = paredes.flatMap(P => P.fatias.filter(f => f.vista));
    let soma = feitas.reduce((s, f) => s + f.cv.width * f.cv.height, 0);
    if (soma < TETO) return;
    const longe = f => abs(f.cv.getBoundingClientRect().top - meio);
    const ordem = feitas.filter(f => !f.perto).map(f => [longe(f), f]);
    ordem.sort((a, b) => b[0] - a[0]);
    for (const [, f] of ordem) {
      if (soma < TETO * 0.8) break;
      soma -= f.cv.width * f.cv.height;
      f.cv.width = f.cv.height = 1;
      f.cv.classList.remove('ok');
      f.pintada = f.vista = false;
      descobre(f.P);
    }
  }

  // ------------------------------------------------------------------ arrumar todas (na ordem da página)
  G.arrumaParedes = quais => {
    const ps = (quais || paredes).filter(P => P.sec.offsetParent || P.sec.offsetWidth);
    let estado = { lado: -1 };
    for (const P of ps) if (P.dispoe) estado = P.dispoe(P, estado); // põe cada etapa no seu lugar (escreve)
    ps.forEach(mede); // mede tudo de uma vez (lê)
    ps.forEach(monta); // e só então desenha (escreve)
    if (!ver) roda();
  };
  G.soltaParede = P => {
    const i = paredes.indexOf(P);
    if (i >= 0) paredes.splice(i, 1);
    P.palcos.forEach(p => F.solta(p));
    P.fatias.forEach(f => ver && ver.unobserve(f.cv));
  };
})();
