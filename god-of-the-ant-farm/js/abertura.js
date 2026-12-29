'use strict';
// ============================================================
//  The opening (D-1079): six thrones wait, the day passes over them,
//  and any of them is a door. The six throne halls of the exhibition,
//  each photographed by the game's own engine from its door, by day and
//  by its own fires (capa/, made by arte/capa/), stand side by side on a
//  wide screen, one at a time on a tall one; a touch opens a hall to the
//  whole screen, and while the photograph is there the world it was taken
//  in opens behind it: the picture becomes the place (js/passeio.js, Pa.entra).
//  This file runs before all the others, so that the first second is not
//  theirs: it needs nothing of the game, and the game asks it little —
//   · Ab.nasce(): the game is up (a door pressed before it opens now);
//   · Ab.mostra(): the menu is there again;
//   · Ab.diz(text, s): a line said in the place of the three sentences;
//   · Ab.prende(door): one of the four is opening a world, and nothing else
//     opens meanwhile; Ab.solta(): the game goes into a world of its own;
//   · Ab.lente(): the lens of the photograph on the screen, as much of it
//     as this screen shows — the live eye takes the same.
//  It only shows: the world never knows of it. What moves, moves in the
//  browser's compositor (opacity, transform), smooth while a world loads.
// ============================================================
(function (G) {
  const Ab = G.Abertura = { viva: false, vai: null }; const CAPA = G.CAPA;
  const $ = s => document.querySelector(s); const raiz = $('#abertura'), menu = $('#menu'), salas = raiz.querySelector('.ab-salas'); let botao = null; // (botao: the way back)
  const SALAS = [...raiz.querySelectorAll('.ab-sala')], POVOS = Ab.POVOS = SALAS.map(e => e.dataset.povo), N = POVOS.length;
  const cria = (t, c, pai) => { const e = document.createElement(t); e.className = c; if (pai) pai.appendChild(e); return e; };
  const quer = q => (typeof window.matchMedia === 'function' ? window.matchMedia(q) : { matches: false }), ouve = (m, f) => { if (m.addEventListener) m.addEventListener('change', f); };
  const agoraMs = () => performance.now();
  // which set of pictures (the same words as in index.html, which asks for the first one), and whether the screen shows the slats or one hall at a time
  const PEQUENA = quer('(max-width: 599.98px), (max-height: 599.98px)'), EMPE = quer('(max-aspect-ratio: 1/1)'), QUIETO = quer('(prefers-reduced-motion: reduce)');
  const conjunto = Ab.conjunto = PEQUENA.matches ? 'alta' : 'larga'; let uma = EMPE.matches, quieto = QUIETO.matches;
  // (on: it is before the eye; cobre: over a world that is still on its way)
  Ab.uma = () => uma; Ab.on = () => !menu.classList.contains('hidden') || !!Ab.vai; Ab.cobre = () => !!Ab.vai && (!Ab.vai.foi || !!Ab.vai.volta);
  const painel = () => { const m = $('#modal-bg'); return !!m && !m.classList.contains('hidden'); };

  // (the field, from top to bottom, that a screen W × H shows of a photograph of CAMPO degrees and of aspect A that covers it, middle on middle, s times nearer)
  const CAMPO = 74; Ab.campo = (W, H, A, s) => 2 * Math.atan(Math.tan(CAMPO * Math.PI / 360) * H / (Math.max(H, W / A) * s)) * 180 / Math.PI;

  // ------------------------------ the pictures ------------------------------
  // each asked for when its turn comes, a few at a time and never by an element that holds the page's own load (`lazy`): the game starts on it, and a
  // picture that hangs on a dying net must not keep the game from starting. A hall without its picture stays in its own colours, with its name
  const figs = Ab.figs = [], fila = []; let emvoo = 0;
  Ab.figura = (povo, hora, c) => 'capa/' + (c || conjunto) + '/' + povo + '-' + hora + '.webp';
  const figura = (pai, c) => { const im = document.createElement('img'); im.alt = ''; im.className = c || ''; im.decoding = 'async'; im.loading = 'lazy'; im.setAttribute('fetchpriority', 'high'); im.draggable = false; pai.appendChild(im); return im; };
  // the fires' glow, laid over the flames: a warm round of light on each, and a wide faint one over what it lights; two beds of them, that breathe apart
  function lume(fogo, par) {
    const k = conjunto === 'alta' ? (16 / 9) / (9 / 16) : 1, g = []; // (the flames are told in fractions of the whole photograph; the tall cut is its middle)
    fogo.forEach(([x, y, r], i) => { if (i % 2 !== par) return; const em = `at ${(((x - 0.5) * k + 0.5) * 100).toFixed(2)}% ${(y * 100).toFixed(2)}%`;
      for (const [f, a, b] of [[1.5, '255,196,120,.5', '255,150,62,.2'], [6, '255,150,60,.15', '255,130,40,.06']]) g.push(`radial-gradient(circle calc(var(--ab-q) * ${(r * f).toFixed(4)}) ${em}, rgba(${a}), rgba(${b}) 45%, transparent)`); });
    return g.join(',') || 'none';
  }
  // (the thrones' feet on one line, the lowest of the six: a hall whose throne stands higher — the north's — is seen from nearer, down from its top edge)
  const LINHA = CAPA ? Math.max(...POVOS.map(p => CAPA.povos[p].trono[1])) : 1;
  function arma(e, i) {
    const p = POVOS[i], c = CAPA && CAPA.povos[p]; const janela = cria('span', 'ab-janela'), fixo = cria('span', 'ab-fixo', janela), q = cria('span', 'ab-quadro', fixo), olho = cria('span', 'ab-olho', q);
    if (c) { fixo.style.backgroundImage = 'linear-gradient(180deg,' + c.cor.join(',') + ',#0a0704)'; q.style.setProperty('--ab-k', (LINHA / c.trono[1]).toFixed(4)); } e.insertBefore(janela, e.firstChild);
    const f = { e, i, p, janela, fixo, q, olho, noite: figura(olho), nome: e.querySelector('b'), lumes: [], anda: [], larga: null }; cria('i', 'ab-noite', olho);
    for (const par of [0, 1]) { const l = cria('i', 'ab-lume', olho); l.style.background = c ? lume(c.fogo, par) : 'none'; f.lumes.push(l); }
    f.luz = cria('span', 'ab-dia', olho); f.dia = figura(f.luz); const tom = cria('i', 'ab-tom', f.luz); if (c && c.veu) tom.style.backgroundImage = `url(${c.veu})`; cria('i', 'ab-frio', f.luz); figs[i] = f;
  }
  // (two may be on their way since before this file: the first hall's, which stands in the page itself, and in its head, a preload, the one of the people whose turn it is. An <img>
  // that took one up while it comes would make the page's load wait for it — it is taken up when it is here, or once the page has loaded without it)
  const PAGINA = $('#ab-primeira img'), PRE = [...document.querySelectorAll('link[rel="preload"][as="image"]')].map(l => [l, l.getAttribute('href')]); if (PAGINA) PRE.push([PAGINA, Ab.figura(POVOS[0], 'noite')]);
  function poeSrc(im, src, posta) {
    const [l] = PRE.find(x => x[1] === src) || []; let foi = false; const vai = () => { if (!foi) { foi = true; im.src = src; posta(); } };
    if (!l || document.readyState === 'complete' || l.dataset.v || l.complete || (l.href && performance.getEntriesByName(l.href).length)) { vai(); return; } l.addEventListener('load', vai); l.addEventListener('error', vai); window.addEventListener('load', vai);
  }
  // (the one in the page does hold the load: PACIENCIA, and it is let go, to be asked for again by its hall. And with it here, the hall whose turn it is may still be on its way —
  // a browser that knows no haste, a picture that hangs —: a moment more, and the first hall is the one that is seen, and the round goes on from it)
  const PACIENCIA = 6000, MOMENTO = 900;
  function primeira() {
    const l = PAGINA; if (!l || !l.closest) return; const acode = () => setTimeout(() => { if (!uma || !agora || vem || Ab.vai || figs[agora].noite.classList.contains('veio')) return; agora = 0; poeUma(); const j = fila.findIndex(x => x[0] === figs[0].noite); if (j >= 0) vem1(fila.splice(j, 1)[0]); }, MOMENTO);
    if (l.complete) acode(); else l.addEventListener('load', acode);
    setTimeout(() => { const veio = l.complete, e = l.closest('picture'); e.querySelectorAll('source, img').forEach(x => { x.removeAttribute('srcset'); x.removeAttribute('src'); }); e.remove(); if (!veio) setTimeout(() => l.dispatchEvent(new Event('error')), 200); }, PACIENCIA); // (200: asked for again in the same breath, it is the same request that goes on, and goes on holding)
  }
  // (the first of them all is lit at once, the others slower; and the clock of the day waits for the first day there is to show — or for the news that there is none)
  let algum = false, temDia = false;
  function vem1([im, src]) {
    emvoo++; let solta = false; const larga = () => { if (!solta) { solta = true; emvoo--; if (!temDia && im.parentNode.className === 'ab-dia') { temDia = true; pausa(); } anda(); } }, veio = () => { if (!algum) { algum = true; im.style.transitionDuration = '.35s'; } im.classList.add('veio'); if (im.nextSibling && im.nextSibling.className === 'ab-noite') setTimeout(() => im.parentNode.classList.add('aceso'), 300); larga(); }; // (aceso: the fires' glow, after the hall they light)
    // (the very first, already here when this file runs, is seen with the letters: the news of it would wait its turn among the game's three hundred files)
    const ja = () => { if (!algum && im.complete && im.naturalWidth) veio(); };
    im.onload = () => { if (im.classList.contains('veio')) return; if (im.decode) im.decode().then(veio, veio); else veio(); }; im.onerror = () => { im.dataset.f = 1; larga(); }; poeSrc(im, src, ja); setTimeout(larga, 6000); // (one that hangs gives its place in the queue)
  }
  const anda = () => { while (emvoo < 3 && fila.length) vem1(fila.shift()); };
  function pede(im, src, ja) { if (im.dataset.p) return; im.dataset.p = 1; if (ja) vem1([im, src]); else { fila.push([im, src]); anda(); } }
  const sala = i => { const f = figs[i]; pede(f.noite, Ab.figura(f.p, 'noite')); if (!quieto) pede(f.dia, Ab.figura(f.p, 'dia')); };
  // (it begins at night: on a wide screen the six nights and then the six days; one hall at a time, the hall of now, and the others in the order they come)
  function pedeTodas() { if (uma) { for (let k = 0; k < N; k++) sala((agora + k) % N); return; } for (const f of figs) pede(f.noite, Ab.figura(f.p, 'noite')); if (!quieto) for (const f of figs) pede(f.dia, Ab.figura(f.p, 'dia')); }

  // ------------------------------ the day ------------------------------
  // (seconds) the end of a hall's night, its morning, its day, its evening, and the night again: one whole day in forty; the wave takes PASSO from a hall to the next —
  // it sets out two seconds after the hall is seen: who has not seen the light move by then takes the opening for a picture (L-2319p). On a tall screen, where one hall is
  // seen at a time, the light is one for the six, and the hall changes in the middle of a noon or of a night
  const LUZ = Ab.LUZ = { noite: 2, manha: 4, dia: 14, tarde: 4, fim: 16 }, LUZ1 = Ab.LUZ1 = { noite: 2, manha: 4, dia: 10, tarde: 4, fim: 8 }, PASSO = Ab.PASSO = 2; const soma = L => L.noite + L.manha + L.dia + L.tarde + L.fim;
  function quadros(L) { const T = soma(L); let t = 0; const o = s => (t += s) / T, sobe = 'cubic-bezier(.42,0,.45,1)';
    return [{ opacity: 0, offset: 0 }, { opacity: 0, offset: o(L.noite), easing: sobe }, { opacity: 1, offset: o(L.manha) }, { opacity: 1, offset: o(L.dia), easing: sobe }, { opacity: 0, offset: o(L.tarde) }, { opacity: 0, offset: 1 }]; }
  const FOLEGO = [.1, .62, .3, .85, .45, 1, .2, .7, .35, .95, .15, .55, .1], ENTRA = Ab.ENTRA = 1.035; // (the breath of a fire; how much nearer the eye goes, by the lens, and back)
  // the wave says whose throne it is as it goes over it: the people's name lit for NOME seconds, in the middle of its morning and of its evening — one goes out as the next is lit
  const NOME = 2.5, meias = L => [L.noite + L.manha / 2, L.noite + L.manha + L.dia + L.tarde / 2];
  function nomes(L) { const T = soma(L), k = [{ opacity: 0, offset: 0 }]; for (const c of meias(L)) for (const [d, o] of [[-NOME / 2, 0], [-NOME / 2 + .5, 1], [NOME / 2 - .5, 1], [NOME / 2, 0]]) k.push({ opacity: o, offset: (c + d) / T }); return k.concat({ opacity: 0, offset: 1 }); }
  // and the front of it: a soft band of light that goes over the six in step — ALVA: how wide, in screens —, at dawn and at dusk; past the edges between the two
  const ALVA = .5, faixas = []; const relogio = new Set(); // (relogio: what moves by the clock of the day, which waits for the first day to be there)
  function frente(L, k) {
    const T = soma(L), v = 1 / (N * PASSO), x = s => ((s - meias(L)[k]) * v + 0.5 / N) / ALVA - 0.5, ini = Math.max(0, meias(L)[k] - (0.5 / N + ALVA / 2) / v), fim = meias(L)[k] + (1 - 0.5 / N + ALVA / 2) / v, em = s => `translateX(${(x(s) * 100).toFixed(2)}%)`;
    return [{ transform: em(ini), offset: 0 }, { transform: em(ini), offset: ini / T }, { transform: em(fim), offset: fim / T }, { transform: em(fim), offset: 1 }];
  }
  function acende() {
    if (quieto) return; const L = uma ? LUZ1 : LUZ, K = quadros(L), o = { duration: soma(L) * 1000, iterations: Infinity, fill: 'backwards' }, dia = a => { relogio.add(a); return a; };
    for (const f of figs) { if (f.anda.length || !f.olho.animate) continue; const i = f.i, delay = uma ? 0 : i * PASSO * 1000;
      f.dia_ = dia(f.luz.animate(K, { ...o, delay }));
      f.vai_ = f.olho.animate([{ transform: 'scale(1)' }, { transform: `scale(${ENTRA})` }], { duration: 38000, iterations: Infinity, direction: 'alternate', easing: 'cubic-bezier(.45,0,.55,1)' });
      f.anda = [f.dia_, f.vai_].concat(f.lumes.map((l, k) => l.animate(FOLEGO.map((o, n) => ({ opacity: o, offset: n / (FOLEGO.length - 1), easing: 'ease-in-out' })), { duration: 5300 + ((i * 1487 + k * 911) % 2700), iterations: Infinity, delay: -(i * 977 + k * 2310) })));
      if (!uma) { f.anda.push(dia(f.nome.animate(nomes(L), { ...o, delay }))); if (!i) faixas.forEach((e, k) => f.anda.push(dia(e.animate(frente(L, k), o)))); } }
    pausa();
  }
  function apaga() { for (const f of figs) { for (const a of f.anda) a.cancel(); f.anda = []; f.dia_ = f.vai_ = null; } relogio.clear(); }
  // (nothing moves behind a panel, nor on a page nobody looks at, nor once the world is there)
  function pausa() { const p = document.hidden || !Ab.on() || (painel() && !Ab.vai); for (const f of figs) for (const a of f.anda) { if (p || (!temDia && relogio.has(a))) { if (a.playState === 'running') a.pause(); } else if (a.playState === 'paused') a.play(); } troca(); }

  // ------------------------------ one hall at a time ------------------------------
  // (a tall screen) the next hall comes in as the wave does, its dark joint going over the screen and the new hall under it already standing in its place,
  // throne where the throne was: by itself at every noon and every midnight, or with the finger
  let agora = 0, marcas = [], vem = null, tTroca = 0, tocou = -1e9;
  function poeMarcas() { const m = cria('div', 'ab-marcas', raiz); m.setAttribute('aria-hidden', 'true'); marcas = POVOS.map((p, i) => { const b = cria('button', '', m); cria('i', '', b); b.type = 'button'; b.tabIndex = -1; b.addEventListener('click', () => { tocou = agoraMs(); vaiA(i); }); return b; }); }
  function poeUma() { SALAS.forEach((e, i) => { e.classList.toggle('agora', i === agora); e.classList.remove('vem'); marcas[i].classList.toggle('on', i === agora); }); raiz.classList.remove('muda'); }
  // (where the window of the one that comes is, and what it shows, the other way: p, how much of the way is left; d, 1 from the right. ALEM: px past the edge — the joint's shadow comes with it)
  const ALEM = 60, em = (d, p) => { const a = (d * p * 100).toFixed(3), b = (d * p * ALEM).toFixed(1); return [`translateX(${a}%) translateX(${b}px)`, `translateX(${-a}%) translateX(${-b}px)`]; };
  const janelaEm = (f, d, p) => { const [a, b] = p ? em(d, p) : ['', '']; f.janela.style.transform = a; f.fixo.style.transform = b; };
  function comecaVem(i, d) { acabaVem(); vem = { i, d, p: 1, a: null, dedo: false, antes: 0, fica: i }; const f = figs[i]; sala(i); janelaEm(f, d, 1); f.e.classList.add('vem'); raiz.classList.add('muda'); return vem; }
  // (at once: to the hall its window was going to — or, still under the finger or waiting past the edge, the hall that is seen)
  function acabaVem(i) { const v = vem; vem = null; if (!v) return; if (i === undefined) i = v.a && !(v.a[0].currentTime < v.antes) ? v.fica : agora; if (v.a) for (const a of v.a) { a.onfinish = null; a.cancel(); } janelaEm(figs[v.i], v.d, 0); agora = i; poeUma(); sala((agora + 1) % N); }
  function leva(alvo, ms, antes = 0) {
    const v = vem, f = figs[v.i], fica = v.fica = alvo ? agora : v.i; v.antes = antes; if (alvo) raiz.classList.remove('muda'); if (!f.janela.animate || quieto) { acabaVem(fica); return; }
    const [a0, b0] = em(v.d, v.p), [a1, b1] = em(v.d, alvo), o = { duration: ms, delay: antes, easing: v.dedo ? 'cubic-bezier(.2,.7,.3,1)' : 'cubic-bezier(.5,.05,.25,1)', fill: 'both' };
    v.a = [f.janela.animate([{ transform: a0 }, { transform: a1 }], o), f.fixo.animate([{ transform: b0 }, { transform: b1 }], o)]; v.a[0].onfinish = () => { if (vem === v) acabaVem(fica); };
  }
  function vaiA(i, d, antes) { if (!uma || Ab.vai || (vem && vem.dedo && !vem.a)) return; i = (i + N) % N; acabaVem(); if (i === agora) return; comecaVem(i, d || ((i - agora + N) % N <= N / 2 ? 1 : -1)); leva(0, 1150, antes); troca(); }
  Ab.agora = () => agora; Ab.vaiA = vaiA;
  // (the next change: the next noon, or the next midnight; the hand has just chosen a hall: nine seconds of it at least. A hall that comes by itself waits a
  // moment past the edge: a slow phone paints it whole before it is seen — its photograph never comes in without the shade under the words)
  const ANTES = Ab.ANTES = 500;
  function troca() {
    clearTimeout(tTroca); const f = figs[0]; if (!uma || quieto || Ab.vai || !f || !f.dia_ || f.dia_.playState !== 'running') return;
    const L = LUZ1, T = soma(L) * 1000, meio = (L.noite + L.manha + L.dia / 2) * 1000, meia = T + (L.noite - L.fim) * 500, t = (f.dia_.currentTime || 0) % T, min = Math.max(60, 9000 - (agoraMs() - tocou)); tTroca = setTimeout(() => vaiA(agora + 1, 1, ANTES), [meio, meia, T + meio, T + meia].map(x => x - t).find(x => x > min));
  }

  // ------------------------------ the hand and the keys ------------------------------
  let aberta = -1, dedo = null, mudo = -1e9, dedos = false; // (mudo: when a slide of the finger ended — it is no touch on the hall it ends on; dedos: the hand of now is a finger)
  function abre(k) { if (Ab.vai || uma) k = -1; aberta = k; raiz.classList.toggle('mao', k >= 0); SALAS.forEach((e, j) => { voz(figs[j], k < 0 ? null : +(j === k)); e.classList.toggle('aberta', j === k); }); }
  // (one name at a time: with a hand over a slat, its own is lit and the wave says no other — two were, and the longest did not fit in a slat made narrow. From what is seen to
  // 1, to 0, or back to the wave's own, null, softly: a name the wave is animating takes no transition from the page)
  function voz(f, alvo) {
    if (!f || quieto || !f.nome.animate || alvo === (f.alvo === undefined ? null : f.alvo)) return; const ve = () => +getComputedStyle(f.nome).opacity || 0, o = ve(); if (f.voz) f.voz.cancel();
    f.alvo = alvo; f.voz = f.nome.animate([{ opacity: o }, { opacity: alvo === null ? ve() : alvo }], { duration: 400, easing: 'ease-out', fill: alvo === null ? 'none' : 'forwards' });
  }
  Ab.abre = abre;
  const visto = e => { try { return e.matches(':focus-visible'); } catch (x) { return true; } };
  function mao() {
    SALAS.forEach((e, i) => {
      // (a hand that moves opens it: of a mouse that was resting there when the page came the browser says it entered, and a slat opened by itself, the five others in the shade — L-2319ai)
      e.addEventListener('pointermove', ev => { if (ev.pointerType !== 'touch' && aberta !== i && !uma && !Ab.vai) abre(i); }); e.addEventListener('pointerleave', ev => { if (ev.pointerType !== 'touch' && aberta === i) abre(-1); });
      e.addEventListener('focus', () => { if (!visto(e)) return; if (uma) { tocou = agoraMs(); vaiA(i); } else abre(i); }); e.addEventListener('blur', () => { if (aberta === i) abre(-1); });
      // (a hall on its way in is the one under the finger, where its window already is)
      e.addEventListener('click', ev => { if (agoraMs() - mudo < 350) return; let k = i; if (vem && ev.clientX) { const r = figs[vem.i].janela.getBoundingClientRect(); if (ev.clientX >= r.left && ev.clientX < r.right) k = vem.i; } Ab.entra(k); });
      // (the finger: on the slats it opens the one it is on and goes from one to another; one hall at a time, it draws the next one in)
      e.addEventListener('pointerdown', ev => { if (ev.pointerType !== 'touch' || Ab.vai || dedo) return; dedo = { id: ev.pointerId, x: ev.clientX, y: ev.clientY, foi: false, x1: ev.clientX, t1: agoraMs(), v: 0 }; if (!uma) abre(i); });
    });
    const move = ev => {
      if (!dedo || ev.pointerId !== dedo.id || Ab.vai) return; const dx = ev.clientX - dedo.x, t = agoraMs(); if (t > dedo.t1) { dedo.v = dedo.v * 0.4 + 0.6 * (ev.clientX - dedo.x1) / (t - dedo.t1); dedo.x1 = ev.clientX; dedo.t1 = t; }
      if (!dedo.foi && Math.hypot(dx, ev.clientY - dedo.y) < 10) return; dedo.foi = true;
      if (!uma) { const x = ev.clientX, k = SALAS.findIndex(e => { const r = e.getBoundingClientRect(); return x >= r.left && x < r.right + 3; }); if (k !== aberta) abre(k); return; }
      const d = dx < 0 ? 1 : -1; if (!vem || !vem.dedo || vem.a || vem.d !== d) { acabaVem(); comecaVem((agora + d + N) % N, d).dedo = true; clearTimeout(tTroca); }
      vem.p = Math.max(0, 1 - Math.abs(dx) / raiz.clientWidth); janelaEm(figs[vem.i], vem.d, vem.p);
    };
    const larga = ev => {
      if (!dedo || ev.pointerId !== dedo.id) return; const d = dedo; dedo = null; if (ev.type === 'pointercancel') abre(-1); if (!d.foi) return; mudo = agoraMs();
      if (!uma || !vem || !vem.dedo || vem.a) return; tocou = agoraMs(); const v = -d.v * vem.d, vai = (1 - vem.p > 0.24 && v > -0.15) || v > 0.45; leva(vai ? 0 : 1, Math.max(180, (vai ? vem.p : 1 - vem.p) * 620)); troca(); // (v: px a ms, the way the hall comes)
    };
    window.addEventListener('pointerdown', ev => { dedos = ev.pointerType === 'touch'; }, true); window.addEventListener('pointermove', move); window.addEventListener('pointerup', larga); window.addEventListener('pointercancel', larga);
  }
  // the arrows: along the thrones, along the four doors, and from the one row to the other; Enter is the button's own; Escape goes back
  const portas = () => [...menu.querySelectorAll('.ab-menu button')].filter(b => !b.disabled);
  function teclas(e) {
    if (e.altKey || e.ctrlKey || e.metaKey) return; const k = e.key; if (Ab.on()) dedos = false;
    // (what the hall under the photograph would answer to a key is not asked for; nor the doors that are behind it — `inert`, and for the browsers that do not know it, here)
    if (Ab.vai) { if (!Ab.vai.foi) { e.stopPropagation(); if (k === 'Escape') { e.preventDefault(); Ab.volta(); } else if (k === 'Tab' || ((k === 'Enter' || k === ' ') && document.activeElement !== botao)) e.preventDefault(); } return; }
    if (!Ab.on() || menu.classList.contains('fade') || painel() || !/^(Arrow(Left|Right|Up|Down)|Home|End)$/.test(k)) return;
    const a = document.activeElement, s = SALAS.indexOf(a), P = portas(), m = P.indexOf(a), dois = uma && innerWidth < 640; e.preventDefault(); e.stopPropagation(); const poe = el => { if (el) el.focus({ preventScroll: true, focusVisible: true }); };
    if (k === 'ArrowDown') poe(m < 0 ? menu.querySelector('.ab-luz') || P[0] : dois && P[m + 2] ? P[m + 2] : a);
    else if (k === 'ArrowUp') poe(dois && m > 1 ? P[m - 2] : SALAS[s >= 0 ? s : uma ? agora : aberta >= 0 ? aberta : Math.round(Math.max(0, m) * (N - 1) / Math.max(1, P.length - 1))]);
    else { const L = m >= 0 ? P : SALAS, d = k === 'ArrowRight' ? 1 : -1, i = m >= 0 ? m : s; poe(k === 'Home' ? L[0] : k === 'End' ? L[L.length - 1] : i < 0 ? SALAS[uma ? (agora + d + N) % N : d > 0 ? 0 : N - 1] : L[(i + d + L.length) % L.length]); }
  }

  // ------------------------------ what it says, and the lit door ------------------------------
  let linha = null, tDiz = 0;
  Ab.diz = function (t, s) { if (!linha) return; clearTimeout(tDiz); if (t) linha.textContent = t; linha.classList.toggle('on', !!t); menu.classList.toggle('diz', !!t && !Ab.vai); raiz.classList.toggle('fala', !!t && !!Ab.vai); if (t && s) tDiz = setTimeout(() => Ab.diz(''), s * 1000); };
  // (the lamp is before the door one is most likely to want: the world left yesterday, else a new one)
  Ab.porta = function () { const c = $('#btn-continue'); if (!c || !N) return; const b = c.disabled ? $('#btn-new') : c; for (const e of menu.querySelectorAll('.ab-menu button')) e.classList.toggle('ab-luz', e === b); };
  // a door pressed before the game is up is heard — its lamp breathes, a line says why it waits — and opened the moment it can be
  let ouvido = null, presa = null;
  function ouveAntes(e) {
    const b = e.target.closest ? e.target.closest('.ab-menu button') : null; if (!b || b.disabled) return; if (presa) { e.stopPropagation(); return; } if (Ab.viva) return;
    e.stopPropagation(); if (ouvido) ouvido.classList.remove('ouvido'); ouvido = b; b.classList.add('ouvido'); Ab.diz('Só um instante: o mundo ainda está chegando.');
  }
  // (one door at a time: a world left yesterday is read without stopping the page, and a throne touched meanwhile opened too, one world over the other — L-2319y. While a
  // door opens its lamp breathes, and nothing else answers; prende(null): it has opened, or could not)
  Ab.prende = function (b) { if (presa) presa.classList.remove('ouvido'); presa = b || null; if (presa) presa.classList.add('ouvido'); };

  // ------------------------------ a throne is a door ------------------------------
  // the slat opens — its neighbours slide away from over the hall, which is already whole behind them —, the words leave, the light settles in the hour it
  // was nearest to; only then the heavy work begins (a world, a people's art), and the hall goes on breathing over it: nothing of this needs the page's own time
  const ABRE = 1150, DESCE = 850, SAI = 1200, ESPERA = 12000; // (ms: the slat's opening; the hall's coming down to the foot of a tall screen; the photograph's going; the wait after which a way back is offered)
  const DIZ = { grego: 'Acendendo os braseiros do palácio grego…', egipcio: 'Acendendo as lamparinas do palácio egípcio…', romano: 'Acendendo os candelabros do palácio romano…', asteca: 'Acendendo os braseiros do palácio asteca…', nordico: 'Atiçando o fogo comprido do salão nórdico…', classico: 'Acendendo o grande fogo do palácio das primeiras cidades…' };
  const SEM_3D = 'Este navegador não consegue desenhar em 3D: os palácios ficam na fotografia.', tem3D = () => !!(window.WebGL2RenderingContext || window.WebGLRenderingContext) && !(G.Realm && G.Realm.failed);
  // (the photograph as it ends: over the whole screen, its middle in the middle; h: its height then — the 74° of the eye at the door)
  const cobre = f => { const W = raiz.clientWidth, H = raiz.clientHeight, A = f.larga || conjunto === 'larga' ? 16 / 9 : 9 / 16; return { W, H, A, h: Math.max(H, W / A) }; };
  // (x: from the middle of the screen; y: its top; k: how much nearer — from its top edge, as in the style)
  const poeEm = (x, y, k) => `translate(-50%, 0px) translate(${x.toFixed(2)}px, ${y.toFixed(2)}px) scale(${k.toFixed(5)})`, noFim = f => { const { H, h } = cobre(f); return poeEm(0, (H - h) / 2, h / (f.q.offsetHeight || h)); };
  // (the tall cuts on a screen wider than they are — a phone lying down, or laid down while its hall waits —: the whole hall is one picture more, asked for now, laid over
  // its own middle)
  function toda(v, f) { if (conjunto !== 'alta' || f.larga || raiz.clientWidth / raiz.clientHeight <= 9 / 16 + 0.01) return; f.larga = figura(f.olho, 'ab-toda'); (v.dia ? f.dia : f.noite).after(f.larga); f.e.classList.add('toda'); pede(f.larga, Ab.figura(f.p, v.dia ? 'dia' : 'noite', 'larga'), true); }
  // (while a hall opens, the six and the four doors are behind it: not there for the keys nor for who listens to the page)
  const atras = on => { menu.inert = salas.inert = on; };
  Ab.entra = function (i) {
    if (Ab.vai || presa || !N || painel() || menu.classList.contains('fade')) return false; if (!tem3D()) { Ab.diz(SEM_3D, 9); return false; }
    acabaVem(); if (uma && i !== agora) { agora = i; poeUma(); } const f = figs[i], c = CAPA && CAPA.povos[f.p]; if (ouvido) { ouvido.classList.remove('ouvido'); ouvido = null; }
    const o0 = +getComputedStyle(f.luz).opacity || 0, dia = o0 > 0.5, v = Ab.vai = { i, povo: f.p, dia, hora: c ? (dia ? c.dia : c.noite) : dia ? 9.5 : 21.6, dedos, tecla: document.activeElement === f.e && visto(f.e), t0: agoraMs(), t: [], anda: [], luz: null, foi: false, dentro: false, pede: false };
    if (document.activeElement && document.activeElement.blur) document.activeElement.blur(); atras(true); clearTimeout(tTroca); Ab.diz('');
    if (G.Audio && Ab.viva) { G.Audio.init(); G.Audio.play('click'); }
    // (the light: to the nearer hour, and it stays — laid over the day that goes on under it)
    f.luz.style.opacity = dia ? 1 : 0; if (f.luz.animate) v.luz = f.luz.animate([{ opacity: o0 }, { opacity: dia ? 1 : 0 }], { duration: quieto ? 1 : 900, easing: 'ease-in-out', fill: 'both' });
    if (f.larga) { f.larga.remove(); f.larga = null; } toda(v, f);
    f.e.classList.add('abriu'); desliza(v, f); raiz.classList.add('passa'); menu.classList.add('passa');
    v.t.push(setTimeout(() => { if (Ab.vai === v && !v.foi) Ab.diz(DIZ[f.p] || 'Acendendo os fogos do palácio…'); }, ABRE + 250), setTimeout(() => { if (Ab.vai === v && !v.foi) { raiz.classList.add('volta'); botao.focus({ preventScroll: true }); } }, ESPERA));
    if (Ab.viva) mundo(v); return true;
  };
  function desliza(v, f) {
    const W = raiz.clientWidth, R = SALAS.map(e => e.getBoundingClientRect()), q = f.q.getBoundingClientRect(), h0 = f.q.offsetHeight, o = { duration: ABRE, easing: 'cubic-bezier(.62,.02,.18,1)', fill: 'both' };
    if (!uma) { SALAS.forEach((e, j) => { e.style.flex = 'none'; e.style.width = R[j].width + 'px'; }); f.janela.style.left = -R[v.i].left + 'px'; f.janela.style.right = 'auto'; f.janela.style.width = W + 'px'; }
    f.q.style.transform = noFim(f); if (!f.q.animate) { solo(v); return; }
    if (quieto) { f.e.style.zIndex = 2; const a = f.janela.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 450, easing: 'ease-in-out', fill: 'both' }); v.anda.push(a); a.onfinish = () => { if (Ab.vai === v && !v.volta) solo(v); }; return; } // (less motion: nothing slides, the hall comes up over the six)
    v.anda.push(f.q.animate([{ transform: poeEm(q.left + q.width / 2 - W / 2, q.top, q.height / h0) }, { transform: noFim(f) }], uma ? { ...o, duration: DESCE } : o)); // (alone on a tall screen it only comes down, and is at the foot before its floor is lit)
    if (!uma) SALAS.forEach((e, j) => { if (j !== v.i) v.anda.push(e.animate([{ transform: 'translateX(0px)' }, { transform: `translateX(${(j < v.i ? -R[v.i].left - 5 : W - R[v.i].right + 5).toFixed(2)}px)` }], o)); });
    v.anda[0].onfinish = () => { if (Ab.vai === v && !v.volta) solo(v); };
  }
  const solo = v => { if (!uma) SALAS.forEach((e, j) => { e.style.visibility = j === v.i ? '' : 'hidden'; }); }; // (the five that slid away are not drawn any more)
  // the world behind the photograph (js/ready.js, js/passeio.js): asked for at once, opened when the hall has the whole screen — and the art of its people, by far the
  // heaviest of what comes by the net, asked for then too, not after the world
  const SEM_REDE = 'A internet está funcionando?';
  function mundo(v) {
    if (v.pede) return; v.pede = true; const vale = () => Ab.vai === v && !v.foi, falha = t => { if (vale()) Ab.volta(t || 'O palácio não abriu desta vez.'); };
    const aberto = f => v.t.push(setTimeout(() => { if (vale()) f(); }, Math.max(0, v.t0 + ABRE + 80 - agoraMs()))); aberto(() => G.Passeio.chama(v.povo));
    G.Ready.busca('vitrine', () => aberto(() => {
      // (a card that has the name of the 3D and cannot make it: said before a world is opened for nothing. A world broken inside puts the game back in its menu by itself, and
      // the hall is closed by then: it is said there all the same)
      if (!G.Realm.ready()) { falha(SEM_3D); return; }
      if (!G.Ready.entra('vitrine')) { const m = 'O mundo dos palácios veio danificado.'; if (vale()) falha(m); else Ab.diz(m, 9); return; } v.dentro = true;
      const vai = G.Passeio.entra({ povo: v.povo, hora: v.hora, quieto, dedos: v.dedos, lente: Ab.lente, luz: Ab.luz, fogo: Ab.fogo(v), pronto: () => revela(v), falhou: () => falha('A arte deste palácio não chegou. ' + SEM_REDE) }); if (!vai) falha(G.Realm.failed ? SEM_3D : '');
    }), () => falha('O mundo dos palácios não chegou. ' + SEM_REDE));
  }
  // the live lens: what this screen shows of the 74° of the photograph, the push-in of the moment held where it is
  Ab.lente = function () {
    const v = Ab.vai, f = v && figs[v.i]; if (!f) return CAMPO; if (f.vai_ && f.vai_.playState === 'running') f.vai_.pause(); const { W, H, A } = cobre(f), m = /matrix\(([\d.]+)/.exec(getComputedStyle(f.olho).transform);
    return Ab.campo(W, H, A, (m && +m[1]) || 1);
  };
  // how light the photograph is, of 255 — as much of it as this screen shows: the eye of the hall alive opens to it (js/passeio.js, naFoto)
  Ab.luz = function () {
    const v = Ab.vai, l = v && CAPA && CAPA.povos[v.povo].luz, m = l && l[v.dia ? 'dia' : 'noite']; if (!m) return 0;
    const a = innerWidth / innerHeight * 9 / 16, q = m[a < 1 ? 0 : 1], x = Math.min(a, 1 / a) * q.length, i = G.clamp(Math.floor(x), 1, q.length - 1); return q[i - 1] + (q[i] - q[i - 1]) * (x - i);
  };
  // the second its fires were caught at, for the hall alive to begin with the very same flames; none told: −1
  Ab.fogo = v => { const c = CAPA && CAPA.povos[v.povo].chama, t = c && c[v.dia ? 'dia' : 'noite']; return t >= 0 ? t : -1; };
  // the photograph gives way: → the seconds it takes to go
  function revela(v) {
    if (Ab.vai !== v || v.foi) return 0; v.foi = true; for (const t of v.t) clearTimeout(t); Ab.diz(''); raiz.classList.remove('volta'); raiz.classList.add('foi'); menu.classList.add('fade', 'hidden');
    setTimeout(() => { if (Ab.vai === v) { limpa(v); apaga(); } }, SAI + 60); return SAI / 1000;
  }
  function limpa(v) {
    atras(false); for (const t of v.t) clearTimeout(t); for (const a of v.anda) a.cancel(); if (v.luz) v.luz.cancel(); Ab.vai = null; const f = figs[v.i]; raiz.classList.remove('passa', 'foi', 'volta', 'fala', 'fecha'); menu.classList.remove('passa', 'diz'); if (linha) linha.classList.remove('on');
    f.e.classList.remove('abriu', 'toda'); f.e.style.zIndex = ''; f.luz.style.opacity = ''; f.q.style.transform = ''; f.janela.style.left = f.janela.style.right = f.janela.style.width = ''; SALAS.forEach(e => { e.style.flex = e.style.width = e.style.visibility = ''; }); abre(-1); forma();
  }
  // (the game goes into a world of its own while a hall was opening — a new one, one from the list —: the hall lets go)
  Ab.solta = function () { Ab.prende(null); if (Ab.vai && !Ab.vai.foi) { Ab.vai.foi = true; limpa(Ab.vai); } };
  // the way back, from the hall that waits to the six: by Escape, by the button that comes after a long wait, or because something failed (and then it says what)
  Ab.volta = function (porque) {
    const v = Ab.vai, f = v && figs[v.i]; if (!v || v.foi) return false; v.foi = v.volta = true; for (const t of v.t) clearTimeout(t); Ab.diz(''); raiz.classList.remove('volta'); raiz.classList.add('fecha'); menu.classList.remove('passa', 'fade', 'hidden'); SALAS.forEach(e => { e.style.visibility = ''; });
    for (const a of v.anda) { a.playbackRate = -1.5; a.play(); } if (f.vai_ && f.vai_.playState === 'paused') f.vai_.play();
    // (the light: back to where the day has gone meanwhile)
    if (v.luz) { const o1 = v.dia ? 1 : 0; v.luz.cancel(); f.luz.style.opacity = ''; const o0 = +getComputedStyle(f.luz).opacity || 0; f.luz.animate([{ opacity: o1 }, { opacity: o0 }], { duration: 700, easing: 'ease-in-out' }); }
    setTimeout(() => { if (Ab.vai !== v) return; limpa(v); if (v.dentro && G.Main) G.Main.toMenu(); else pausa(); SALAS[v.i].focus({ preventScroll: true, focusVisible: v.tecla }); if (porque) Ab.diz(porque, 9); }, quieto ? 480 : ABRE / 1.5 + 60); return true;
  };

  // ------------------------------ the beginning, and the game's own calls ------------------------------
  // (one hall at a time: each opening begins with the people that comes after the last one's — who comes back every day sees the six; the head of index.html reads the same
  // note, and has its picture on the way)
  const VEZ = 'gotaf-abertura';
  function vez() { if (!uma) return; try { agora = (POVOS.indexOf(localStorage.getItem(VEZ)) + 1) % N; localStorage.setItem(VEZ, POVOS[agora]); } catch (e) { agora = 0; } }
  // (what is read beside «Continuar» is said here alone: at first from the note js/save.js keeps beside the world, then from what the game has read of it (main.js). The same
  // words: with the age of the world after them, the four doors moved aside under the hand that was going to one — L-2319ag)
  const NOTA = 'gotaf-save-v1:info';
  Ab.guardado = function (i) {
    const b = $('#btn-continue'), t = $('#continue-info'); if (!b || !t) return; b.disabled = !i;
    t.textContent = !i ? 'Nenhum mundo salvo' : i.day >= 0 && i.pop >= 0 ? `Dia ${i.day} · ${i.pop} ${i.pop === 1 ? 'habitante' : 'habitantes'}` : 'Um mundo guardado'; Ab.porta();
  };
  function nota() { let s = null, i = null; try { s = localStorage.getItem(NOTA); i = JSON.parse(s); } catch (e) { i = null; } Ab.guardado(s ? i || {} : null); }
  Ab.nasce = function () {
    if (Ab.viva || !N) return; Ab.viva = true; if (typeof MutationObserver === 'function') { const m = new MutationObserver(pausa); for (const e of [menu, $('#modal-bg')]) if (e) m.observe(e, { attributes: true, attributeFilter: ['class'] }); }
    const b = ouvido; ouvido = null; if (b) { b.classList.remove('ouvido'); Ab.diz(''); if (Ab.on() && !b.disabled) b.click(); } if (Ab.vai && !Ab.vai.foi) mundo(Ab.vai);
  };
  Ab.mostra = function () { if (!N) return; if (Ab.vai) { if (!Ab.viva) return; limpa(Ab.vai); } if (!ouvido) Ab.diz(''); Ab.porta(); pedeTodas(); acende(); };
  // (the screen turned, or made taller than wide: the other way of showing the six)
  function forma() { if (Ab.vai || uma === EMPE.matches) return; acabaVem(); uma = EMPE.matches; raiz.classList.toggle('uma', uma); abre(-1); apaga(); pedeTodas(); acende(); }
  function comeca() {
    raiz.classList.toggle('alta', conjunto === 'alta'); raiz.classList.toggle('uma', uma); SALAS.forEach(arma); poeMarcas(); faixas.push(cria('i', 'ab-alva', raiz), cria('i', 'ab-alva tarde', raiz)); linha = cria('p', 'ab-diz', raiz); linha.setAttribute('role', 'status'); botao = cria('button', 'ab-volta', raiz); botao.type = 'button'; botao.textContent = 'Voltar'; botao.addEventListener('click', () => Ab.volta());
    vez(); poeUma(); nota(); mao(); pedeTodas(); primeira(); acende(); document.addEventListener('click', ouveAntes, true); window.addEventListener('keydown', teclas, true); document.addEventListener('visibilitychange', pausa);
    ouve(EMPE, forma); ouve(QUIETO, () => { quieto = QUIETO.matches; if (Ab.vai) return; apaga(); pedeTodas(); acende(); });
    // (a phone turned while a hall waits: the hall covers the screen as it is now)
    window.addEventListener('resize', () => { const v = Ab.vai, f = v && figs[v.i]; if (!f || v.volta) return; for (const a of v.anda) a.cancel(); v.anda = []; solo(v); toda(v, f); f.janela.style.left = -f.e.getBoundingClientRect().left + 'px'; f.janela.style.right = 'auto'; f.janela.style.width = raiz.clientWidth + 'px'; f.q.style.transform = noFim(f); });
  }
  if (N) comeca();
})(window.G = window.G || {});
