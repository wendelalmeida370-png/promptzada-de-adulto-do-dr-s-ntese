// pagina.js — o que se lê: as seções, a descida ato por ato, a etapa aberta, as rotas e o botão que traz o mapa de volta.
// Tudo sai de window.MAPA (dados.js). Aqui não há nenhum fato do jogo, só a maneira de o mostrar.
(function () {
  'use strict';
  const M = window.MAPA,
    T = window.TERRA,
    F = window.FORMIGAS,
    G = window.PAGINA,
    { $, el, icone, etapas } = G;
  const { min, max, ceil, floor, round } = Math;
  const descida = $('#descida'),
    aberta = $('#aberta'),
    prumo = $('#prumo'),
    balao = $('#balao'),
    tanque = $('#mapa');
  const largo = () => innerWidth >= 1000; // o mapa ao lado, sempre à vista
  const dedo = () => matchMedia('(pointer: coarse)').matches;

  // ------------------------------------------------------------------ as palavras
  const quantos = (n, um, muitos) => `${n} ${n === 1 ? um : muitos}`;
  const dia = q => (q.length === 10 ? new Date(+q.slice(0, 4), +q.slice(5, 7) - 1, +q.slice(8)) : new Date(q)); // só a data: o dia de quem lê
  const DATA = new Intl.DateTimeFormat('pt-BR', { day: 'numeric', month: 'long' }),
    HORA = new Intl.DateTimeFormat('pt-BR', { hour: '2-digit', minute: '2-digit' });
  const escreveDia = q => {
    const d = dia(q),
      a = d.getFullYear() !== new Date().getFullYear() ? ` de ${d.getFullYear()}` : '';
    return DATA.format(d) + a + (q.length > 10 ? ', ' + HORA.format(d) : '');
  };
  // «há 3 dias», contado no fuso de quem lê
  const faz = q => {
    const d = dia(q),
      agora = new Date(),
      min0 = (agora - d) / 6e4,
      zero = x => new Date(x.getFullYear(), x.getMonth(), x.getDate()),
      dias = round((zero(agora) - zero(d)) / 864e5);
    if (q.length > 10 && min0 < 60) return min0 < 2 ? 'agora há pouco' : `há ${quantos(Math.floor(min0), 'minuto', 'minutos')}`;
    if (q.length > 10 && min0 < 60 * 20) return `há ${quantos(Math.floor(min0 / 60), 'hora', 'horas')}`;
    if (dias <= 0) return 'hoje';
    if (dias === 1) return 'ontem';
    if (dias < 60) return `há ${dias} dias`;
    return `há ${floor(dias / 30)} meses`; // (meses inteiros: 77 dias são 2 meses, não 3)
  };
  // o que envelhece enquanto a página fica aberta («há 20 minutos», «neste momento») escreve-se outra vez quando ela volta à vista
  const vivos = [];
  const vivo = f => {
    vivos.push(f);
    f();
  };
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) vivos.forEach(f => f());
  });
  const relogio = (q, antes) => {
    const t = el('time', { datetime: q });
    vivo(() => {
      t.textContent = (antes || '') + faz(q);
    });
    return t;
  };
  // passado um dia, as mãos de que a página fala já não são as de agora
  const velha = () => Date.now() - dia(M.atualizado) > 864e5;
  const naqueleDia = () => 'em ' + DATA.format(dia(M.atualizado));
  const CONTA = {
    pronto: ['pronta', 'prontas'],
    sai: ['feita, sai na próxima versão', 'feitas, saem na próxima versão'],
    agora: ['sendo feita agora', 'sendo feitas agora'],
    seguir: ['na fila', 'na fila'],
    desenhado: ['desenhada', 'desenhadas'],
    plano: ['no plano', 'no plano'],
  };
  const ORDEM = Object.keys(CONTA);
  const TIPO = {
    foto: 'Fotografia: já existe no jogo',
    ensaio: 'Ensaio nosso, ainda fora do jogo',
    desenho: 'Desenho do livro ou do projeto',
    pintura: 'Pintura: ainda vem',
  };
  const estado = (e, texto) => el('span', { class: 'estado', 'data-e': e }, icone('e-' + e), el('span', { text: texto || G.PALAVRA[e] }));
  const carga = m => {
    const i = max(0, F.CARGAS.indexOf(m.leva || F.CARGAS[T.semente(m.n) % 12]));
    return el('i', { class: 'carga', style: { backgroundPosition: `${(i % 6) * 20}% ${floor(i / 6) * 100}%` } });
  };
  const contaPartes = c =>
    c.pronto + c.sai + c.agora + c.seguir
      ? `${c.pronto} de ${quantos(c.total, 'parte pronta', 'partes prontas')}`
      : `${quantos(c.total, 'parte', 'partes')} por vir`;
  const nomeDe = id => {
    const e = G.porId(id);
    return e ? e.s.nome : 'A entrada do jogo';
  };
  // uma conta de sementes: uma por parte, acesa conforme o estado (o número vai sempre escrito ao lado)
  const sementes = partes =>
    el(
      'span',
      { class: 'sementes', 'aria-hidden': 'true' },
      ORDEM.flatMap(q => partes.filter(p => p.e === q)).map(p => el('i', { 'data-e': p.e })),
    );

  // ------------------------------------------------------------------ as peças
  const titulo = (id, texto, sub) =>
    el('header', { class: 'titulo calmo' }, el('h2', { id: 't-' + id, text: texto }), sub ? el('p', { text: sub }) : null);
  const secao = (id, texto, sub, ...dentro) =>
    el(
      'section',
      { id, class: 'sec', 'aria-labelledby': 't-' + id, 'data-nome': texto },
      el('div', { class: 'corpo' }, titulo(id, texto, sub), dentro),
    );
  const vao = (o, classe) => {
    const v = el('span', { class: 'vao ' + (classe || ''), role: 'img', 'aria-label': o.alt || '' });
    v._v = o;
    return v;
  };
  const vaoDe = (e, classe) => vao({ e, foto: G.foto(e.s.arte, e.id), foco: e.s.arte.foco, alt: e.s.arte.a }, classe);

  // uma etapa na descida: a câmara, o nome, o estado
  function cartao(e) {
    const t = G.modo(e),
      c = e.c,
      diz = el(
        'span',
        { class: 'diz calmo' },
        el('b', { class: 'nome' }, el('i', { class: 'ordem', 'aria-hidden': 'true', text: e.i + 1 }), e.s.nome),
        estado(e.e),
      );
    if (t !== 'pronta') diz.append(el('span', { class: 'frase', text: e.s.frase }));
    if (t === 'grande' && c.total) diz.append(el('span', { class: 'partes' }, el('b', { text: contaPartes(c) }), sementes(G.itens(e.s))));
    if (t === 'grande' && e.maos.length) {
      const n = e.maos.length,
        q = el('span', { class: 'mao-aqui' });
      vivo(() => {
        q.textContent = velha()
          ? `${quantos(n, 'formiga trabalhava', 'formigas trabalhavam')} aqui ${naqueleDia()}`
          : quantos(n, 'formiga trabalhando aqui agora', 'formigas trabalhando aqui agora');
      });
      diz.append(q);
    }
    return el('a', { class: 'est ' + t, href: G.rota(e), 'data-e': e.e }, vaoDe(e), diz);
  }
  G.modo = e => (e.e === 'pronto' || e.e === 'sai' ? 'pronta' : e.e === 'agora' || e.e === 'seguir' ? 'grande' : 'vem');

  // ------------------------------------------------------------------ um ato: a sua terra, o seu nome, as suas câmaras na ordem
  function ato(a, i) {
    const es = etapas.filter(e => e.ia === i),
      ok = es.filter(e => e.e === 'pronto').length,
      terra = G.terraDe(i),
      todas = es.flatMap(e => G.itens(e.s)),
      feitas = todas.filter(p => p.e === 'pronto').length,
      comecou = es.some(e => !['plano', 'desenhado'].includes(e.e)),
      filas = [];
    for (const e of es) {
      const t = G.modo(e);
      let f = filas[filas.length - 1];
      if (!f || f.t !== t) filas.push((f = { t, es: [] }));
      f.es.push(e);
    }
    const blocos = filas.map(f => el('div', { class: 'fila f-' + f.t }, f.es.map(cartao)));
    const s = el(
      'section',
      { id: 'ato-' + a.id, class: 'ato', 'aria-labelledby': 't-ato-' + a.id, 'data-nome': a.nome, 'data-ato': i, style: { '--cor': G.COR[terra] } },
      el(
        'div',
        { class: 'corpo' },
        el(
          'header',
          { class: 'cabeca' },
          el(
            'div',
            { class: 'calmo' },
            el('p', { class: 'numero', text: 'Ato ' + a.n }),
            el('h2', { id: 't-ato-' + a.id, text: a.nome }),
            el('p', { class: 'lema', text: a.lema }),
            a.porque ? el('p', { class: 'porque' }, el('b', { text: 'Por que nesta ordem. ' }), a.porque) : null,
            el('p', {
              class: 'conta',
              text: [
                a.quando,
                comecou ? `${ok} de ${quantos(es.length, 'etapa pronta', 'etapas prontas')}` : quantos(es.length, 'etapa por vir', 'etapas por vir'),
                ok < es.length && feitas ? `${feitas} de ${todas.length} partes prontas` : null,
              ]
                .filter(Boolean)
                .join(' · '),
            }),
          ),
          el('i', { class: 'achado', 'data-o': ACHADOS[terra][0], 'data-g': ACHADOS[terra][1], 'data-s': i + 1 }),
        ),
        blocos,
      ),
    );
    const P = G.parede(s, {
      terra,
      acima: i ? G.terraDe(i - 1) : null,
      filas,
      blocos,
      dispoe,
      prox: () => {
        const q = etapas.find(e => e.ia === i + 1);
        return !!q && G.modo(q) !== 'vem';
      },
    });
    s._P = P;
    return s;
  }
  // o que está meio enterrado em cada terra (a casa da folha arte/objetos.webp, e a inclinação)
  const ACHADOS = [
    [15, 0.5],
    [17, -0.4],
    [12, 0.2],
    [0, 0.3],
    [5, 0.5],
    [9, 2.2],
    [13, -0.4],
    [14, 0.3],
  ];

  // põe as câmaras de um ato no lugar: o caminho entra por um lado, corre a fila, sai pelo outro e volta na fila de baixo
  function dispoe(P, vem) {
    const w = descida.clientWidth,
      grande = w >= 620;
    let lado = vem.lado;
    P.estado = { lado, segue: P.prox() };
    P.filas.forEach((f, k) => {
      const n = f.es.length,
        b = P.blocos[k],
        cards = [...b.children],
        uma = f.t === 'vem' && (!grande || n === 1);
      b.classList.toggle('uma', uma);
      if (f.t === 'grande' || uma) {
        // uma por fila, com as palavras ao lado (a pintura sozinha nunca fica maior do que o lugar onde estamos)
        b.style.gridTemplateColumns = '';
        cards.forEach((c, i) => {
          const v = c.querySelector('.vao')._v;
          c.style.gridArea = '';
          if (f.t === 'grande') {
            v.lado = -lado;
            v.entrada = 'lado';
            c.classList.toggle('vira', lado > 0);
          } else {
            const l = i || k ? -lado : lado;
            v.lado = -l;
            v.entrada = 'cima';
            c.classList.toggle('vira', l > 0);
            lado = l;
          }
        });
        return;
      }
      const cabe = f.t === 'pronta' ? (grande ? max(3, floor(w / 205)) : 2) : max(2, floor(w / 200)),
        linhas = ceil(n / cabe),
        cols = f.t === 'pronta' ? max(2, ceil(n / linhas)) : ceil(n / linhas);
      b.style.gridTemplateColumns = `repeat(${cols}, minmax(0, 1fr))`;
      for (let r = 0; r < linhas; r++) {
        const d = -lado,
          desta = cards.slice(r * cols, (r + 1) * cols);
        desta.forEach((c, i) => {
          const v = c.querySelector('.vao')._v;
          v.lado = d;
          v.entrada = 'lado';
          c.style.gridArea = `${r + 1} / ${d > 0 ? i + 1 : cols - i}`;
        });
        lado = d;
      }
    });
    return { lado };
  }

  // ------------------------------------------------------------------ o que está sendo feito agora
  function maosAgora() {
    const n = M.maos.length,
      grupos = [...new Set(M.maos.map(m => m.etapa))].sort((a, b) => (a === G.aqui.id ? -1 : 0) - (b === G.aqui.id ? -1 : 0));
    const galeria = el('div', { class: 'galeria', 'aria-hidden': 'true' });
    const s = secao(
      'agora',
      'Sendo feito agora',
      n ? ' ' : 'Nenhuma formiga trabalhando neste momento.',
      n ? galeria : null,
      n ? el('p', { class: 'dica', text: `${dedo() ? 'Toque' : 'Clique'} numa formiga: ela diz o que está fazendo.` }) : null,
      grupos.map(id => {
        const e = G.porId(id);
        return el(
          'div',
          { class: 'turma calmo' },
          el('h3', {}, e ? el('a', { href: G.rota(e) }, e.s.nome) : nomeDe(id)),
          el(
            'ul',
            {},
            M.maos.filter(m => m.etapa === id).map(m => el('li', {}, carga(m), el('p', {}, el('b', { text: m.n }), el('span', { text: m.d })))),
          ),
        );
      }),
      el('div', { class: 'jeito calmo' }, el('h3', { text: 'Como cada parte é feita' }), el('p', { text: M.jeito })),
    );
    if (n)
      vivo(() => {
        $('.titulo p', s).textContent = velha()
          ? `${quantos(n, 'formiga trabalhava', 'formigas trabalhavam')} ${naqueleDia()}, cada uma num pedaço do jogo.`
          : `${quantos(n, 'formiga trabalhando', 'formigas trabalhando')} neste momento, cada uma num pedaço do jogo.`;
      });
    const P = G.parede(s, { terra: 1, luz: [0.34, 0.33, 0.39] });
    // a galeria: túneis de lado a lado, com as formigas em fila; tantos quantos bastem para elas não se tocarem
    let vaos = 1;
    const poeVaos = w => {
      vaos = max(1, ceil((n * 88) / (w + 90) - 0.01));
      galeria.style.setProperty('--vaos', vaos);
    };
    P.dispoe = (_, estado) => {
      poeVaos(descida.clientWidth);
      return estado;
    };
    P.enfeita = () => {
      P.bandos = [];
      if (!n) return;
      const R = s.getBoundingClientRect(),
        g = galeria.getBoundingClientRect(),
        w = P.larga,
        h = g.height / vaos,
        r = min(34, h * 0.4),
        L = min(64, r * 1.75, ((w + 100) * vaos) / n / 1.42);
      for (let k = 0; k < vaos; k++) {
        const y = g.top - R.top + h * (k + 0.5),
          d = k % 2 ? -1 : 1,
          chao = y + r * 0.72,
          x0 = d > 0 ? -50 : w + 50,
          x1 = d > 0 ? w + 50 : -50,
          p = [];
        P.cena.tuneis.push({
          p: [
            [-30, y + 2],
            [w * 0.3, y - 2],
            [w * 0.7, y + 2],
            [w + 30, y],
          ],
          r,
          luz: 1,
        });
        for (let i = 0; i <= 24; i++) p.push([x0 + ((x1 - x0) * i) / 24, chao + T.ru(i * 0.31 + k * 5, 3) * 2]);
        const c = F.caminho(p),
          minhas = M.maos.filter((m, i) => i % vaos === k);
        P.bandos.push(
          minhas.map((m, i) => ({
            caminho: c,
            L,
            mao: m,
            leva: m.leva || F.CARGAS[T.semente(m.n) % 12],
            comeco: (i + 0.5) / minhas.length,
            jeito: 'fila',
            passos: 22,
          })),
        );
      }
    };
    P.bando = () => P.bandos;
    s.addEventListener('click', ev => {
      const f = formigaEm(P, ev);
      if (f) {
        ev.preventDefault();
        G.balao(f.mao, ev.clientX, ev.clientY);
      }
    });
    return s;
  }
  const formigaEm = (P, ev) => {
    const r = P.sec.getBoundingClientRect(),
      x = ev.clientX - r.left,
      y = ev.clientY - r.top;
    for (const p of P.palcos) {
      const f = p.perto(x, y, 26);
      if (f) return f;
    }
    return null;
  };

  // ------------------------------------------------------------------ a próxima versão, o que depende dele, o que já se pode abrir
  function proxima() {
    const q = M.proxima,
      com = q.traz.filter(t => t.arte),
      sem = q.traz.filter(t => !t.arte),
      prontas = q.traz.filter(t => t.e !== 'agora').length;
    const s = secao(
      'proxima',
      'A próxima versão',
      null,
      el('p', { class: 'versao calmo' }, el('b', { text: q.versao }), el('span', { text: `${prontas} de ${q.traz.length} coisas já estão feitas.` })),
      el(
        'div',
        { class: 'duas' },
        com.map(t =>
          el(
            'div',
            { class: 'coisa' },
            vao({ foto: G.foto(t.arte), foco: t.arte.foco, alt: t.arte.a }, 'larga'),
            el('div', { class: 'diz calmo' }, el('h3', { text: t.n }), estado(t.e), el('p', { text: t.d })),
          ),
        ),
      ),
      el(
        'ul',
        { class: 'lista calmo' },
        sem.map(t => el('li', { 'data-e': t.e }, icone('e-' + t.e), el('p', {}, el('b', { text: t.n }), el('span', { text: t.d })))),
      ),
    );
    G.parede(s, { terra: 1, luz: [0.32, 0.31, 0.37] });
    return s;
  }
  function voce() {
    const s = secao(
      'voce',
      'Depende de você',
      `${quantos(M.so_voce.length, 'coisa que ninguém', 'coisas que ninguém')} pode fazer no seu lugar. Quando quiser, sem pressa.`,
      el(
        'ol',
        { class: 'pedidos' },
        M.so_voce.map((v, i) =>
          el(
            'li',
            { class: 'calmo' },
            el('i', { 'aria-hidden': 'true', text: i + 1 }),
            el(
              'div',
              {},
              el('h3', { text: v.n }),
              el('p', { text: v.d }),
              v.link ? el('a', { class: 'faz-isso', href: v.link }, v.toque, icone('i-depois')) : null,
            ),
          ),
        ),
      ),
    );
    G.parede(s, { terra: 1, luz: [0.3, 0.29, 0.35] });
    return s;
  }
  function abrir() {
    const s = secao(
      'abrir',
      'O que você já pode abrir',
      `No ar: versão ${M.no_ar.versao}, «${M.no_ar.nome}», desde ${escreveDia(M.no_ar.quando)}.`,
      el(
        'div',
        { class: 'portas' },
        M.abrir.map(a => {
          const arte = a.arte || {};
          return el(
            'a',
            { class: 'porta', href: a.link },
            arte.f ? vao({ foto: G.foto(arte), foco: arte.foco, alt: arte.a }, 'larga') : null,
            el(
              'span',
              { class: 'diz calmo' },
              el('b', { class: 'nome', text: a.n }),
              el('span', { text: a.d }),
              el('em', {}, 'Abrir', icone('i-depois')),
            ),
          );
        }),
      ),
    );
    G.parede(s, { terra: 1, luz: [0.3, 0.29, 0.35] });
    return s;
  }

  // ------------------------------------------------------------------ o que mudou desde a última visita: a primeira coisa debaixo do mapa
  const CABEM = 6; // (quem ficou semanas fora vê as mais novas, e as outras num toque)
  function mudou() {
    const R = G.memoria,
      lista = R.novas.length ? R.novas : R.ultima;
    if (!lista.length) return null;
    const linha = i => {
      const e = G.porId(i.etapa),
        porta = M.proxima.traz.find(t => t.arte),
        arte = e ? G.mini(e.s.arte, e.id) : porta && G.foto(porta.arte);
      return el(
        'li',
        { 'data-e': i.e },
        el(
          'a',
          { href: e ? G.rota(e) : '#proxima' },
          el(
            'span',
            { class: 'janelinha' },
            arte ? el('img', { src: arte, alt: '', decoding: 'async' }) : null,
            el('span', { class: 'sinal', 'data-e': i.e }, icone(G.SINAL[i.e])),
          ),
          el('span', {}, el('b', { text: i.t }), el('small', {}, e ? e.s.nome : 'A entrada do jogo', ' · ', relogio(i.quando))),
          icone('i-depois'),
        ),
      );
    };
    const ol = el('ol', { class: 'novidades' + (lista.length > 1 ? ' duas-colunas' : '') }, lista.slice(0, CABEM).map(linha)),
      resto = lista.slice(CABEM);
    const sub = el('p');
    if (R.volta && R.hora && R.novas.length) sub.append('Você esteve aqui ', relogio(R.hora), el('br'));
    sub.append(
      relogio(M.atualizado, R.volta && !R.novas.length ? 'Esta foi a última atualização, ' : 'Atualizado '),
      el('span', { text: ` · ${escreveDia(M.atualizado)}` }),
    );
    return el(
      'section',
      { id: 'mudou', 'aria-labelledby': 't-mudou' },
      el(
        'header',
        {},
        el('h2', {
          id: 't-mudou',
          text: R.novas.length ? 'O que mudou desde a sua última visita' : R.volta ? 'Nada mudou desde a sua última visita' : 'A última atualização',
        }),
        sub,
      ),
      ol,
      resto.length
        ? el('button', {
            type: 'button',
            class: 'mais-novas',
            text: `E mais ${quantos(resto.length, 'novidade', 'novidades')}`,
            on: {
              click() {
                const primeira = linha(resto[0]);
                ol.append(primeira, ...resto.slice(1).map(linha));
                this.remove();
                $('a', primeira).focus({ preventScroll: true });
              },
            },
          })
        : null,
    );
  }

  // ------------------------------------------------------------------ a madeira: os letreiros que levam a cada lugar
  const batente = () =>
    el(
      'div',
      { class: 'madeira batente' },
      mudou(),
      el(
        'nav',
        { 'aria-label': 'Nesta página' },
        el(
          'ul',
          {},
          [
            ['agora', 'Sendo feito agora'],
            ['proxima', 'A próxima versão'],
            ['voce', 'Depende de você'],
            ['abrir', 'Já dá para abrir'],
            ['atos', 'Ato por ato'],
            ['oficios', 'Os ofícios'],
            ['historia', 'O que já foi feito'],
            ['leis', 'As leis do jogo'],
          ].map(([h, n]) => el('li', {}, el('a', { href: '#' + h, text: n }))),
        ),
      ),
    );

  // o que cada tipo de imagem quer dizer, com um exemplo tirado do próprio mapa
  const QUE = {
    foto: ['Fotografia', 'já existe no jogo'],
    ensaio: ['Ensaio', 'feito por nós, ainda fora do jogo'],
    desenho: ['Desenho', 'tirado do livro ou do projeto'],
    pintura: ['Pintura', 'ainda vem'],
  };
  const exemplo = t => {
    const e = etapas.find(q => q.s.arte.t === t && q !== G.aqui) || etapas.find(q => q.s.arte.t === t);
    if (e) return G.mini(e.s.arte, e.id);
    for (const q of etapas) for (const p of q.s.partes || []) if (p.arte && p.arte.t === t) return G.foto(p.arte);
    return null;
  };
  function aDescida() {
    const n = etapas.length,
      estados = ORDEM.filter(q => etapas.some(e => e.e === q || e.c[q]));
    return el(
      'section',
      { id: 'atos', class: 'madeira', 'aria-labelledby': 't-atos', 'data-nome': 'Ato por ato' },
      el(
        'div',
        { class: 'corpo' },
        el(
          'header',
          { class: 'titulo' },
          el('h2', { id: 't-atos', text: 'O jogo inteiro, ato por ato' }),
          el('p', {
            text: `São ${M.atos.length} atos e ${n} etapas, na ordem em que vão ser feitas. Siga os números: o túnel vai e volta. ${quantos(G.prontas, 'etapa está pronta', 'etapas estão prontas')}${G.prontas < n ? ` e agora estamos no Ato ${G.aqui.a.n}` : ''}. As etapas não têm todas o mesmo tamanho: a conta diz quantas, não quanto falta de trabalho.`,
          }),
        ),
        el(
          'div',
          { class: 'legenda' },
          el(
            'ul',
            {},
            estados.map(q => el('li', {}, estado(q))),
          ),
          el(
            'ul',
            { class: 'tipos' },
            Object.keys(QUE).map(t => {
              const q = exemplo(t);
              return (
                q &&
                el(
                  'li',
                  {},
                  el('img', { src: q, alt: '', loading: 'lazy', decoding: 'async', class: 'mini-' + t }),
                  el('p', {}, el('b', { text: QUE[t][0] }), QUE[t][1]),
                )
              );
            }),
          ),
        ),
      ),
    );
  }

  // ------------------------------------------------------------------ depois do fundo: as eras, os ofícios, os números, a história, as leis
  function eras() {
    const h = M.horizonte,
      s = el(
        'section',
        { id: 'eras', class: 'eras', 'aria-labelledby': 't-eras', 'data-nome': h.nome },
        el(
          'div',
          { class: 'corpo' },
          el(
            'div',
            { class: 'diz' },
            el('h2', { id: 't-eras', text: h.nome }),
            el('p', { text: h.frase }),
            h.livro === 'entregue' ? el('p', { class: 'livro', text: 'O livro já está com você.' }) : null,
          ),
          el('img', {
            src: G.foto(h.arte, 'eras'),
            alt: h.arte.a,
            loading: 'lazy',
            decoding: 'async',
            on: {
              error() {
                this.remove();
              },
            },
          }),
        ),
      );
    return s;
  }
  // a ferramenta de cada família de ofícios (a casa da folha arte/objetos.webp), pelo nome da família; sem par, fica a tocha
  const FERRAMENTA = {
    'O mar': 0,
    'A terra': 1,
    'A cozinha': 2,
    'A mata': 3,
    'As alturas': 4,
    'O subterrâneo': 5,
    'A descoberta e a estrada': 6,
    'O passado': 7,
    'A oficina': 8,
    'A luta': 9,
    'A sombra': 10,
    'O comércio': 11,
    'A fé e o saber': 12,
    'A arte': 13,
    'O poder': 14,
  };
  const objeto = i => el('i', { class: 'objeto', 'aria-hidden': 'true', style: { backgroundPosition: `${(i % 6) * 20}% ${floor(i / 6) * 50}%` } });
  function oficios() {
    const O = M.oficios,
      todos = O.familias.flatMap(f => f.lista),
      livros = todos.filter(o => o[1]).length,
      porta = (ia, texto, href) => el('a', { class: 'ato-dele', href, style: { '--cor': G.COR[G.terraDe(ia)] }, text: texto });
    // o ato da família é o da maior parte dos seus ofícios; quem entra noutro diz o seu
    const atoDe = f => {
      const n = M.atos.map((a, i) => f.lista.filter(o => o[2] && G.porId(o[2]).ia === i).length);
      return max(...n) ? n.indexOf(max(...n)) : -1;
    };
    return el(
      'section',
      { id: 'oficios', class: 'madeira', 'aria-labelledby': 't-oficios', 'data-nome': 'Os ofícios' },
      el(
        'div',
        { class: 'corpo' },
        el(
          'header',
          { class: 'titulo' },
          el('h2', { id: 't-oficios', text: `Os ${todos.length} ofícios` }),
          el(
            'p',
            {},
            'Do que uma pessoa vai poder viver dentro do jogo. ',
            el('span', { class: 'tem-livro', text: `${livros} já têm o livro escrito` }),
            '.',
          ),
        ),
        el(
          'div',
          { class: 'familias' },
          O.familias.map(f => {
            const i = atoDe(f);
            return el(
              'div',
              { class: 'familia' },
              objeto(FERRAMENTA[f.n] == null ? 6 : FERRAMENTA[f.n]),
              el('h3', {}, f.n, ' ', el('small', { text: f.lista.length })),
              i >= 0 ? porta(i, 'Ato ' + M.atos[i].n, '#ato-' + M.atos[i].id) : null,
              el(
                'ul',
                {},
                f.lista.map(o => {
                  const e = o[2] && G.porId(o[2]);
                  return el(
                    'li',
                    { class: o[1] ? 'tem-livro' : null },
                    o[0],
                    o[1] ? el('span', { class: 'so-voz', text: ' (livro escrito)' }) : null,
                    e && e.ia !== i ? [' ', porta(e.ia, `(Ato ${e.a.n})`, G.rota(e))] : null,
                    e ? null : el('span', { class: 'sem-lugar', text: ' (ainda sem lugar marcado)' }),
                  );
                }),
              ),
            );
          }),
        ),
        el('div', { class: 'familia extra' }, O.extra ? el('p', {}, el('b', { text: O.extra.n + '. ' }), O.extra.d) : null),
        el(
          'div',
          { class: 'condicoes' },
          el('h3', { text: `E ${O.condicoes.length} condições` }),
          el('p', { text: 'Não são ofícios: são situações em que a vida põe uma pessoa, e de onde ela pode sair.' }),
          el(
            'ul',
            {},
            O.condicoes.map(c => el('li', { text: c })),
          ),
        ),
      ),
    );
  }
  const tamanho = () =>
    el(
      'section',
      { id: 'tamanho', class: 'madeira', 'aria-labelledby': 't-tamanho', 'data-nome': 'O tamanho do que já existe' },
      el(
        'div',
        { class: 'corpo' },
        el('header', { class: 'titulo' }, el('h2', { id: 't-tamanho', text: 'O tamanho do que já existe' })),
        el(
          'dl',
          { class: 'numeros' },
          M.numeros.map(n => el('div', { class: n.vem ? 'vem' : null }, el('dt', { text: n.n }), el('dd', { text: n.v.toLocaleString('pt-BR') }))),
        ),
      ),
    );
  function historia() {
    return el(
      'section',
      { id: 'historia', class: 'madeira', 'aria-labelledby': 't-historia', 'data-nome': 'O que já foi feito' },
      el(
        'div',
        { class: 'corpo' },
        el('header', { class: 'titulo' }, el('h2', { id: 't-historia', text: 'O que já foi feito' }), M.ritmo ? el('p', { text: M.ritmo }) : null),
        el(
          'ol',
          { class: 'linha' },
          M.historia.map(h =>
            el(
              'li',
              { class: G.memoria.nova(h.q) ? 'novo' : null },
              el('time', { datetime: h.q }, el('b', {}, relogio(h.q)), ' ', escreveDia(h.q)),
              el('h3', { text: h.n }),
              el('p', { text: h.d }),
            ),
          ),
        ),
      ),
    );
  }
  const leis = () =>
    el(
      'section',
      { id: 'leis', class: 'madeira', 'aria-labelledby': 't-leis', 'data-nome': 'As leis do jogo' },
      el(
        'div',
        { class: 'corpo' },
        el(
          'header',
          { class: 'titulo' },
          el('h2', { id: 't-leis', text: 'As leis do jogo' }),
          el('p', { text: 'O que vale em tudo o que se faz, sempre.' }),
        ),
        el(
          'ul',
          { class: 'leis' },
          M.leis.map(l => el('li', {}, el('h3', { text: l.n }), el('p', { text: l.d }))),
        ),
      ),
    );
  const fim = () =>
    el(
      'footer',
      { class: 'madeira fim' },
      el('p', { text: 'Este mapa muda a cada avanço do jogo.' }),
      el('a', { href: '#mapa', class: 'letreiro' }, icone('i-mapa'), 'Ver o formigueiro inteiro'),
    );

  // ------------------------------------------------------------------ a etapa aberta
  let paredeAberta = null,
    antes = null,
    volta = 0;
  function partes(e) {
    const s = e.s;
    if (!s.partes) return null;
    const lista = ps =>
      el(
        'ul',
        { class: 'itens' },
        ps.map(p =>
          el(
            'li',
            { 'data-e': p.e },
            icone('e-' + p.e),
            el('p', {}, el('b', { text: p.n }), p.d ? el('span', { text: p.d }) : null, el('em', { text: G.PALAVRA[p.e] })),
          ),
        ),
      );
    const conta = ps => `${ps.filter(p => p.e === 'pronto').length} de ${quantos(ps.length, 'pronta', 'prontas')}`;
    const soltas = s.partes.filter(p => !p.itens),
      grupos = s.partes.filter(p => p.itens);
    return el(
      'div',
      { class: 'grupos' },
      soltas.length ? el('section', { class: 'grupo' }, lista(soltas)) : null,
      grupos.map(g =>
        el(
          'section',
          { class: 'grupo' + (g.itens.some(p => p.e === 'agora') ? ' em-obra' : '') },
          g.arte
            ? el(
                'figure',
                {},
                el('img', {
                  src: G.foto(g.arte),
                  alt: g.arte.a,
                  loading: 'lazy',
                  decoding: 'async',
                  on: {
                    error() {
                      this.parentNode.remove();
                    },
                  },
                }),
                QUE[g.arte.t] ? el('figcaption', { text: QUE[g.arte.t][0] }) : null,
              )
            : null,
          el(
            'header',
            {},
            el('h4', { text: g.n }),
            el('span', { text: conta(g.itens) }),
            g.livro === 'entregue' ? el('span', { class: 'livro', text: 'O livro já está com você' }) : null,
            // (só espera por ele quando já há tudo para ver)
            g.seu_sim
              ? el('span', { class: 'sim', text: g.itens.every(p => p.e === 'pronto' || p.e === 'sai') ? 'Espera o seu sim' : 'No fim, o seu sim' })
              : null,
          ),
          lista(g.itens),
        ),
      ),
    );
  }
  function abre(e) {
    const s = e.s,
      a = e.a,
      c = e.c,
      terra = G.terraDe(e.ia),
      antesDela = etapas[e.i - 1],
      depois = etapas[e.i + 1],
      contas = ORDEM.filter(q => c[q]),
      fazendo = G.itens(s).filter(p => p.e === 'agora');
    if (paredeAberta) G.soltaParede(paredeAberta);
    const foto = vaoDe(e, 'grande-foto'),
      topo = el('div', { class: 'topo' }, foto);
    aberta.replaceChildren(
      el(
        'div',
        { class: 'barra' },
        el('a', { class: 'do-ato', href: '#ato-' + a.id }, el('b', { text: a.n }), a.nome),
        el('button', { type: 'button', class: 'fecha', 'aria-label': 'Fechar a etapa', on: { click: fecha } }, icone('i-fecha')),
      ),
      topo,
      el(
        'div',
        { class: 'dentro-dela' },
        el('p', {
          class: 'qual',
          text: `Etapa ${e.i + 1} de ${etapas.length}${/^\d+$/.test(s.patch || '') ? ` · Patch ${s.patch}` : ''}${s.quando ? ' · ' + s.quando : ''}`,
        }),
        el('h2', { id: 't-aberta', tabindex: '-1', text: s.nome }),
        estado(e.e),
        el('p', { class: 'frase', text: s.frase }),
        el('p', { class: 'tipo', 'data-t': s.arte.t, text: TIPO[s.arte.t] }),
        s.livro === 'entregue' ? el('p', { class: 'livro', text: 'O livro desta etapa já está com você.' }) : null,
        (s.traz || []).length
          ? el(
              'ul',
              { class: 'traz' },
              s.traz.map(t => el('li', { text: t })),
            )
          : null,
        e.maos.length || fazendo.length
          ? el(
              'section',
              { class: 'obra' },
              el('h3', { text: 'Sendo feito agora' }),
              e.maos.length
                ? el(
                    'ul',
                    { class: 'maos' },
                    e.maos.map(m => el('li', {}, carga(m), el('p', {}, el('b', { text: m.n }), el('span', { text: m.d })))),
                  )
                : el(
                    'ul',
                    { class: 'itens' },
                    fazendo.map(p => el('li', { 'data-e': p.e }, icone('e-agora'), el('p', {}, el('b', { text: p.n })))),
                  ),
            )
          : null,
        c.total
          ? el(
              'section',
              { class: 'contas' },
              el('h3', { text: contaPartes(c) }),
              sementes(G.itens(s)),
              contas.length > 1
                ? el(
                    'ul',
                    {},
                    contas.map(q => el('li', {}, estado(q, `${c[q]} ${CONTA[q][c[q] === 1 ? 0 : 1]}`))),
                  )
                : null,
            )
          : null,
        partes(e),
      ),
      el(
        'nav',
        { class: 'vizinhas', 'aria-label': 'A etapa antes e a depois' },
        antesDela
          ? el('a', { href: G.rota(antesDela), class: 'v-antes' }, icone('i-antes'), el('span', {}, el('small', { text: 'Antes' }), antesDela.s.nome))
          : el('span'),
        depois
          ? el('a', { href: G.rota(depois), class: 'v-depois' }, el('span', {}, el('small', { text: 'Depois' }), depois.s.nome), icone('i-depois'))
          : el('span'),
      ),
    );
    aberta.style.setProperty('--cor', G.COR[terra]);
    aberta.style.setProperty('--luz', `rgb(${G.LUZ[terra].map(q => round(q * 118)).join()})`);
    aberta.style.setProperty('--terra', `url(arte/t-${terra + 1}.webp)`);
    aberta.setAttribute('aria-labelledby', 't-aberta');
    aberta.dataset.e = e.e;
    G.memoria.apaga(e.id); // (aberta uma vez, a câmara que mudou deixa de brilhar)
    document.querySelectorAll('.cela.mudou').forEach(q => +q.dataset.i === e.i && q.classList.remove('mudou'));
    const abrindo = aberta.hidden;
    if (abrindo) {
      const v = $('#vidro').getBoundingClientRect();
      // mapa: a etapa abriu-se do mapa, e não de um cartão da descida
      antes = {
        y: scrollY,
        foco: document.activeElement,
        w: innerWidth,
        id: e.id,
        mapa: v.bottom > innerHeight / 2 && !descida.contains(document.activeElement),
      };
    } else if (antes) antes.id = e.id;
    aberta.hidden = false;
    document.documentElement.classList.add('com-etapa');
    modoDaEtapa();
    paredeAberta = G.parede(topo, { terra });
    foto._v.lado = 1;
    G.arrumaParedes([paredeAberta]);
    const eu = ++volta;
    if (largo()) scrollTo(0, tanque.classList.contains('na-moldura') ? 0 : scrollY);
    else aberta.scrollTop = 0;
    $('#t-aberta').focus({ preventScroll: true });
    G.marca(e);
    document.title = `${s.nome} · O mapa do jogo`;
    return eu;
  }
  // no telefone a etapa cobre tudo (e o resto não se alcança por trás); no PC ela toma a coluna da direita
  function modoDaEtapa() {
    const tela = !largo() && !aberta.hidden;
    for (const x of [tanque, descida, prumo, $('.pula')]) x.inert = tela;
    descida.hidden = largo() && !aberta.hidden;
    if (tela) {
      aberta.setAttribute('role', 'dialog');
      aberta.setAttribute('aria-modal', 'true');
    } else {
      aberta.removeAttribute('role');
      aberta.removeAttribute('aria-modal');
    }
  }
  let entrou = false; // a etapa abriu-se por um toque nesta página: então Fechar é voltar ao lugar de antes
  let fechando = false; // dois toques seguidos em Fechar não voltam duas páginas
  function fecha() {
    if (fechando) return;
    if (!entrou) return G.vai('#mapa');
    fechando = true;
    const eu = volta;
    history.back();
    setTimeout(() => {
      fechando = false;
      if (!aberta.hidden && volta === eu) fechaMesmo(); // (se a moldura em que a página vive não deixar voltar)
    }, 400);
  }
  function fechaMesmo(paraOnde) {
    fechando = false;
    if (aberta.hidden) return;
    aberta.hidden = true;
    document.documentElement.classList.remove('com-etapa');
    if (paredeAberta) {
      G.soltaParede(paredeAberta);
      paredeAberta = null;
    }
    aberta.replaceChildren();
    modoDaEtapa();
    G.marca(null);
    document.title = 'O mapa do jogo';
    if (antes && !paraOnde) {
      const { y, foco, w, id, mapa } = antes,
        virou = w !== innerWidth; // (o telefone girou com a etapa aberta: os mesmos px já são outro lugar)
      if (virou && !mapa) lugarDepois(() => (descida.contains(foco) && foco.isConnected ? foco : $(`.ato .est[href="#etapa-${id}"]`)));
      else scrollTo(0, virou ? 0 : y);
      if (foco && foco.isConnected && foco.focus) foco.focus({ preventScroll: true });
    }
    antes = null;
    pedeLugar();
  }

  // leva à vista a peça de onde se veio, agora e depois de as paredes tomarem a medida nova
  function lugarDepois(qual) {
    const vai = () => {
      const e = qual();
      if (e && aberta.hidden) e.scrollIntoView({ block: 'center' });
    };
    vai();
    requestAnimationFrame(vai);
  }

  // ------------------------------------------------------------------ as rotas: #etapa-x abre uma etapa, #ato-x e os nomes levam a um lugar
  let antesHash = '',
    empurrou = false;
  function rota(onde) {
    let h = onde.slice(1);
    try {
      h = decodeURIComponent(h);
    } catch (e) {
      /* um endereço estragado: fica como veio, e não leva a lugar nenhum */
    }
    const e = /^etapa-/.test(h) ? G.porId(h.slice(6)) : null,
      eraEtapa = !aberta.hidden;
    G.fechaBalao();
    G.largaLente(true);
    if (e) {
      entrou = empurrou || (eraEtapa && entrou);
      empurrou = false;
      abre(e);
      return;
    }
    empurrou = false;
    const voltou = eraEtapa && h === antesHash;
    fechaMesmo(!voltou && h && h !== 'mapa');
    antesHash = h;
    const alvo = !voltou && h && document.getElementById(h);
    if (!alvo) return;
    if (h === 'mapa') scrollTo({ top: 0, behavior: G.quieto() || scrollY > innerHeight * 3 ? 'auto' : 'smooth' });
    else alvo.scrollIntoView({ block: 'start', behavior: 'auto' });
    alvo.tabIndex = -1;
    alvo.focus({ preventScroll: true });
  }
  // de uma etapa para outra o endereço troca-se em vez de se empilhar: assim Voltar e Fechar saem da etapa de uma vez
  G.vai = h => {
    if (!aberta.hidden && /^#etapa-/.test(h)) {
      try {
        history.replaceState(null, '', h);
      } catch (e) {
        /* sem endereço próprio: a etapa abre na mesma */
      }
      return rota(h);
    }
    const era = location.hash;
    empurrou = true;
    if (era !== h) location.hash = h;
    if (era === h || location.hash !== h) rota(h);
  };
  addEventListener('hashchange', () => rota(location.hash));
  addEventListener('click', ev => {
    const a = ev.target.closest && ev.target.closest('a[href^="#"]');
    if (!a || ev.defaultPrevented || ev.button || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
    ev.preventDefault();
    G.vai(a.getAttribute('href'));
  });
  addEventListener('keydown', ev => {
    if (ev.key === 'Escape') {
      if (!balao.hidden) G.fechaBalao();
      else if (!aberta.hidden) fecha();
      else if (G.largaLente) G.largaLente(true);
    }
  });

  // ------------------------------------------------------------------ o balão de uma formiga
  G.balao = (m, x, y) => {
    const e = G.porId(m.etapa);
    balao.replaceChildren(
      carga(m),
      el(
        'div',
        {},
        el('b', { text: m.n }),
        el('p', { text: m.d }),
        el('a', { href: e ? G.rota(e) : '#proxima', text: e ? e.s.nome : 'A próxima versão' }),
      ),
      el('button', { type: 'button', 'aria-label': 'Fechar', on: { click: () => G.fechaBalao() } }, icone('i-fecha')),
    );
    balao.hidden = false;
    const w = balao.offsetWidth,
      h = balao.offsetHeight;
    balao.style.left = max(8, min(innerWidth - w - 8, x - w / 2)) + 'px';
    balao.style.top = (y - h - 22 > 8 ? y - h - 22 : min(innerHeight - h - 8, y + 26)) + 'px';
  };
  G.fechaBalao = () => {
    balao.hidden = true;
  };
  addEventListener(
    'pointerdown',
    ev => {
      if (!balao.hidden && !balao.contains(ev.target)) G.fechaBalao();
    },
    true,
  );
  addEventListener(
    'scroll',
    () => {
      if (!balao.hidden) G.fechaBalao();
      pedeLugar();
    },
    { passive: true },
  );

  // ------------------------------------------------------------------ nunca mais perdido: onde se está, e o mapa num toque
  let lugares = [],
    pedido = 0,
    atual = null;
  const pedeLugar = () => {
    if (!pedido)
      pedido = requestAnimationFrame(() => {
        pedido = 0;
        ondeEstou();
      });
  };
  function ondeEstou() {
    if (!aberta.hidden) {
      prumo.hidden = true;
      return;
    }
    // (no fim da página a linha de leitura desce, para que a última parte também seja dita)
    const resta = document.documentElement.scrollHeight - innerHeight - scrollY,
      linha = innerHeight * (0.45 + 0.4 * max(0, 1 - resta / (innerHeight * 0.4)));
    let q = null;
    for (const s of lugares) if (s.getBoundingClientRect().top <= linha) q = s;
    const noMapa = !largo() && tanque.getBoundingClientRect().bottom > innerHeight * 0.5;
    prumo.hidden = largo() || noMapa || !q;
    if (q === atual) return;
    atual = q;
    const i = q && q.dataset.ato != null ? +q.dataset.ato : -1;
    document.querySelectorAll('.ato-nome').forEach((a, k) => a.classList.toggle('lendo', k === i));
    if (!q) return;
    const terra = i >= 0 ? G.terraDe(i) : 1;
    prumo.style.setProperty('--cor', i >= 0 ? G.COR[terra] : '#f4c25c');
    prumo.style.setProperty('--terra', `url(arte/t-${terra + 1}.webp)`);
    prumo.replaceChildren(
      el('span', { class: 'aqui-eu' }, i >= 0 ? el('b', { text: M.atos[i].n }) : null, el('span', { text: q.dataset.nome })),
      el('a', { href: '#mapa' }, icone('i-mapa'), 'ver tudo'),
    );
  }

  // ------------------------------------------------------------------ montar tudo
  function moldura() {
    const sim = largo();
    tanque.classList.toggle('na-moldura', sim);
    document.documentElement.classList.toggle('ao-lado', sim);
    descida.dataset.l = descida.clientWidth >= 620 ? 'g' : 'e';
  }
  function comeca() {
    $('#onde').textContent = M.onde;
    $('#contagem').append(
      el('span', { text: `Estamos no ${G.aqui.ia + 1}º de ${M.atos.length} atos.` }),
      ' ',
      el('span', { text: `${G.prontas} de ${quantos(etapas.length, 'etapa pronta', 'etapas prontas')},` }),
      ' ',
      el('small', { text: 'nem todas do mesmo tamanho.' }),
    );
    const novas = G.memoria.novas.length,
      q = $('#quando');
    q.dateTime = M.atualizado;
    vivo(() => {
      q.textContent = 'atualizado ' + faz(M.atualizado);
    });
    if (novas) q.replaceWith(el('a', { href: '#mudou' }, quantos(novas, 'novidade', 'novidades'), icone('i-depois')));
    // a bandeira é a porta do jogo
    const porta = $('#bandeira');
    porta.href = M.no_ar.link;
    porta.append(el('span', {}, el('b', {}, icone('i-jogar'), 'Jogar'), ' a versão ' + M.no_ar.versao));
    $('#base').append(
      el('b', { text: M.horizonte.nome }),
      el('span', {}, el('i', { text: 'fotografia' }), ' já existe · ', el('i', { text: 'pintura' }), ' ainda vem'),
      el('span', {
        class: 'como',
        text: dedo() ? 'Arraste o dedo de lado: a lente vai junto' : 'Passe o mouse: a lente vai junto',
      }),
    );
    descida.append(
      batente(),
      maosAgora(),
      proxima(),
      voce(),
      abrir(),
      aDescida(),
      ...M.atos.map(ato),
      eras(),
      oficios(),
      tamanho(),
      historia(),
      leis(),
      fim(),
    );
    lugares = [...descida.children].filter(s => s.dataset.nome);
    moldura();
  }
  const fontes =
    document.fonts && document.fonts.load
      ? Promise.race([Promise.all(['700 20px Cinzel', '400 16px Nunito', '800 16px Nunito'].map(f => document.fonts.load(f))), G.pausa(1500)]).catch(
          () => 0,
        )
      : Promise.resolve();
  comeca();
  fontes.then(async () => {
    const h = location.hash;
    moldura();
    G.comecaMapa(!h);
    G.arrumaParedes();
    if (h) rota(h);
    ondeEstou();
  });
  let larguraAntes = innerWidth,
    esperaR = 0;
  addEventListener('resize', () => {
    clearTimeout(esperaR);
    esperaR = setTimeout(() => {
      if (innerWidth === larguraAntes) return;
      larguraAntes = innerWidth;
      moldura();
      modoDaEtapa();
      G.arrumaParedes();
      pedeLugar();
    }, 200);
  });
})();
