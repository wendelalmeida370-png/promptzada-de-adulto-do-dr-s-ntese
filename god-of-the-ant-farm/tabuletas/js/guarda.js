'use strict';
// ============================================================
//  O guardado (T.Guarda): um objeto só (T.Guarda.g), posto no navegador
//  na hora e, quando a página tem banco, também nele, para o telefone e o
//  PC terem o mesmo. Juntar dois nunca perde nada. O banco pode faltar,
//  demorar ou recusar: o jogo nunca espera por ele.
//   T.Guarda.abre() → g, na hora (o banco chega depois: T.ouve('guarda', …))
//   T.Guarda.grava() depois de mudar g · T.Guarda.junta(a, b) · confere(o) → g ou null · recomeca()
// ============================================================
(function (T) {
  const G = T.Guarda = { g: null, nuvem: 'nao', erro: '' };   // nuvem: 'nao' (só aqui), 'procura', 'tem'
  const CH = 'tabuletas.guardado', ANTES = 'tabuletas.antes', V = 1;
  const agora = () => Date.now();
  const inteiro = (x, max) => { x = Math.floor(+x); return x > 0 && x < (max || 1e9) ? x : 0; };
  const obj = x => (x && typeof x === 'object' && !Array.isArray(x) ? x : {}), lista = x => (Array.isArray(x) ? x : []);
  const sorte = () => { try { const a = new Uint32Array(1); crypto.getRandomValues(a); return a[0]; } catch (e) { return Math.floor(Math.random() * 4294967296); } };   // só para dar nome a um guardado novo

  Object.defineProperty(G, 'ajustes', { get: () => G.g && G.g.ajustes });      // a mesa e o som leem os ajustes daqui
  G.AJUSTES = { musica: .7, efeitos: .9, rapido: false, calmo: false, qualidade: 'auto' };
  G.novo = o => Object.assign({ v: V, vida: 0, criado: agora(), hora: 0, semente: 't' + sorte().toString(36), aparelho: sorte().toString(36).slice(0, 4), col: {}, po: 0, colar: 0, arcas: [],
    abertas: [], novas: {}, caixas: [], baralhos: [], apagados: {}, ativo: null,
    jornada: T.Jornada.nova(), destinos: {}, conjuntos: {}, jogadas: {}, venceram: {}, contas: { partidas: 0, vitorias: 0, derrotas: 0, seguidas: 0, melhor: 0, arcas: 0, baralhos: 0, colares: 0,
      poG: 0, poS: 0, povo: {} },
    ajustes: Object.assign({}, G.AJUSTES), visto: {}, onde: null }, o || {});

  // ------------------------------ conferir: um guardado estranho é consertado; um estragado, recusado ------------------------------
  const partes = n => { const [k, q] = String(n).split('.'); return [k, +q || 0]; }, aberta = (g, n) => { const [k, q] = partes(n); return q > 0 && q <= (g.abriu[k] || 0); };
  const DE = {};                                              // DE[n]: leva um guardado da versão n para a n + 1
  DE[0] = o => { o.v = 1; return o; };
  // a mesa parada no meio (g.onde): { alvo, partida, lances, r, gloria, sinal, n }. n: quantas partidas já tinham acabado; se outra conta andou além dele, esta já acabou noutro lugar
  const mesa = o => (o && obj(o).partida && o.partida.voce && o.partida.outro && Array.isArray(o.lances) && o.lances.length < 400 && typeof o.n === 'number' ? o : null);
  G.poeMesa = (g, m) => { g.onde = Object.assign(JSON.parse(JSON.stringify(m)), { n: g.contas.partidas, quando: agora() }); return g.onde; };
  G.tiraMesa = g => { g.onde = null; };
  const melhorMesa = (x, y, n) => { const v = [x, y].filter(q => q && q.n === n); if (v.length < 2) return v[0] || null;
    return v[0].partida.semente === v[1].partida.semente && v[1].lances.length > v[0].lances.length ? v[1] : v[0]; };
  G.confere = o => {
    if (typeof o === 'string') { try { o = JSON.parse(o); } catch (e) { return null; } }
    if (!o || typeof o !== 'object' || Array.isArray(o) || typeof o.col !== 'object' || !o.col || Array.isArray(o.col) || typeof o.jornada !== 'object' || !o.jornada) return null;
    o = JSON.parse(JSON.stringify(o)); let v = inteiro(o.v); while (v < V) { o = DE[v](o); v = inteiro(o.v) || v + 1; }
    const n = G.novo(), g = Object.assign({}, n, o), C = T.CARTAS, P = T.Colecao.SEIS;
    g.v = Math.max(V, v); g.vida = inteiro(o.vida); g.hora = inteiro(o.hora, 1e14); g.criado = inteiro(o.criado, 1e14) || n.criado; g.semente = String(o.semente || n.semente).slice(0, 24);
      g.aparelho = String(o.aparelho || n.aparelho).slice(0, 8);
    g.col = {}; for (const id in o.col) if (C[id]) { const c = lista(o.col[id]), q = inteiro(c[0], 1e6); if (q) g.col[id] = [q, c[1] ? 1 : 0]; }
    g.contas = Object.assign({}, n.contas); for (const k in obj(o.contas)) if (k !== 'povo') g.contas[k] = inteiro(o.contas[k]); g.contas.povo = {};
    for (const p of P) { const c = lista(obj(obj(o.contas).povo)[p]); if (c.length) g.contas.povo[p] = [inteiro(c[0]), inteiro(c[1])]; }
    if (g.contas.poG < g.contas.poS + inteiro(o.po)) g.contas.poG = g.contas.poS + inteiro(o.po); g.po = g.contas.poG - g.contas.poS; g.colar = inteiro(o.colar, 1000);
    const so = (x, f) => { const r = {}; for (const k in obj(x)) if (f(k)) r[k] = inteiro(x[k]) || 1; return r; }, carta = k => !!C[k], chave = k => /^[a-z]{2,24}$/.test(k);
    g.novas = so(o.novas, carta); g.jogadas = so(o.jogadas, carta); g.venceram = so(o.venceram, carta); g.destinos = so(o.destinos, chave); g.conjuntos = so(o.conjuntos, chave);
      g.apagados = so(o.apagados, () => true); g.visto = so(o.visto, () => true);
    g.abertas = lista(o.abertas).map(String).slice(-80);
      // (e, de cada aparelho, até que número todas já se abriram: a lista é curta, a memória não)
      g.abriu = {}; for (const k in obj(o.abriu)) if (/^\w{1,8}$/.test(k)) g.abriu[k] = inteiro(o.abriu[k]); g.onde = mesa(o.onde); g.porMostrar = o.porMostrar && o.porMostrar.partida && o.porMostrar.r && o.porMostrar.res ? o.porMostrar : null; g.caixas = P.filter(p => lista(o.caixas).includes(p));
    g.arcas = lista(o.arcas).filter(a => a && a.n && T.Colecao.ARCAS[a.tipo] && !g.abertas.includes(String(a.n)) && !(aberta(g, a.n))).map(a => ({ n: String(a.n), tipo: a.tipo, povo: T.POVOS[a.povo] ? a.povo : null,
      s: (a.s | 0) || 1, de: String(a.de || '').slice(0, 20) }));
    g.baralhos = lista(o.baralhos).filter(b => b && b.id && Array.isArray(b.cartas)).slice(0, T.Colecao.MAX_BARALHOS).map(b => { const l = [...new Set(b.cartas)].filter(id => g.col[id]);
      return { id: String(b.id).slice(0, 24), nome: String(b.nome || 'Meu baralho').slice(0, 24), povo: T.Colecao.povoDe(l) || 'romano', cartas: l.slice(0, 20), hora: inteiro(b.hora, 1e14) }; });
    g.ativo = g.baralhos.some(b => b.id === o.ativo) ? o.ativo : g.baralhos[0] ? g.baralhos[0].id : null;
    const j = o.jornada, J = T.Jornada, k = g.jornada = Object.assign(J.nova(), j); k.licao = j.licao ? 1 : 0; k.povo = P.includes(j.povo) ? j.povo : null; k.volta = inteiro(j.volta, 1000) || 1;
      k.vidro = j.vidro ? 1 : 0; k.segundo = P.includes(j.segundo) ? j.segundo : null; k.terras = {}; k.jogos = {};
    for (const p of P) { const t = Math.min(4, inteiro(obj(j.terras)[p])); if (t) k.terras[p] = t; if (obj(j.jogos)[p]) k.jogos[p] = 1; }
    k.ordem = [...new Set(lista(j.ordem))].filter(p => P.includes(p)); for (const p of P) if (k.terras[p] && !k.ordem.includes(p)) k.ordem.push(p);
    const s = j.serie; k.serie = s && P.includes(s.povo) && !k.jogos[s.povo] ? { povo: s.povo, v: Math.min(1, inteiro(s.v)), d: Math.min(1, inteiro(s.d)) } : null;
    k.venceu = so(j.venceu, x => !!J.RIVAIS[x]); k.perdeu = so(j.perdeu, x => !!J.RIVAIS[x]);
    const a = obj(o.ajustes), q = x => T.prende(typeof x === 'number' && x === x ? x : .7, 0, 1); g.ajustes = Object.assign({}, G.AJUSTES, a, { musica: q(a.musica), efeitos: q(a.efeitos) });
    return g;
  };

  // ------------------------------ juntar: o melhor dos dois, sem perder nada ------------------------------
  const maior = (a, b) => { const r = Object.assign({}, a); for (const k in b) if (!(r[k] >= b[k])) r[k] = b[k]; return r; };
  G.junta = (a, b) => {
    a = G.confere(a); b = G.confere(b); if (!a || !b) return a || b; if (a.vida !== b.vida) return a.vida > b.vida ? a : b;   // quem começou de novo por querer manda no outro
    const n = b.hora > a.hora ? b : a, o = n === a ? b : a, g = Object.assign({}, o, n), J = T.Jornada, P = T.Colecao.SEIS;     // n: o mais novo · a: o deste aparelho
    g.criado = Math.min(a.criado, b.criado); g.semente = a.criado <= b.criado ? a.semente : b.semente; g.aparelho = a.aparelho; g.hora = n.hora;
    g.col = Object.assign({}, a.col); for (const id in b.col) { const x = g.col[id] || [0, 0], y = b.col[id]; g.col[id] = [Math.max(x[0], y[0]), Math.max(x[1], y[1])]; }
    const pv = {}; for (const p of P) { const x = a.contas.povo[p], y = b.contas.povo[p]; if (x || y) pv[p] = [Math.max(x ? x[0] : 0, y ? y[0] : 0), Math.max(x ? x[1] : 0, y ? y[1] : 0)]; }
    const sq = n.contas.seguidas; g.contas = maior(Object.assign({}, a.contas, { povo: 0 }), Object.assign({}, b.contas, { povo: 0 })); g.contas.povo = pv; g.contas.seguidas = sq;
      g.po = Math.max(0, g.contas.poG - g.contas.poS);
    for (const k of ['destinos', 'conjuntos', 'jogadas', 'venceram', 'visto', 'apagados']) g[k] = maior(a[k], b[k]);
    g.novas = {}; for (const id in g.col) if (n.novas[id] || (o.novas[id] && !n.col[id])) g.novas[id] = 1;
    g.abertas = [...new Set(o.abertas.concat(n.abertas))].slice(-80); const ar = {}; for (const x of o.arcas.concat(n.arcas)) if (!g.abertas.includes(x.n) && !aberta({ abriu: maior(a.abriu, b.abriu) }, x.n)) ar[x.n] = x; g.arcas = Object.values(ar); g.abriu = maior(a.abriu, b.abriu);
      T.Colecao.anotaAbertas(g);
    g.caixas = P.filter(p => a.caixas.includes(p) || b.caixas.includes(p));
    const bar = {}; for (const x of o.baralhos.concat(n.baralhos)) if (!bar[x.id] || x.hora >= bar[x.id].hora) bar[x.id] = x;
      g.baralhos = Object.values(bar).filter(x => !(g.apagados[x.id] >= x.hora && g.apagados[x.id])).slice(0, T.Colecao.MAX_BARALHOS);
    if (!g.baralhos.length) g.baralhos = n.baralhos.slice(); g.ativo = g.baralhos.some(x => x.id === n.ativo) ? n.ativo : g.baralhos[0] ? g.baralhos[0].id : null;
    const x = a.jornada, y = b.jornada, j = g.jornada = J.nova(), m = n.jornada; j.licao = x.licao || y.licao; j.povo = (a.criado <= b.criado ? x.povo || y.povo : y.povo || x.povo);
      j.venceu = maior(x.venceu, y.venceu); j.perdeu = maior(x.perdeu, y.perdeu); j.volta = Math.max(x.volta, y.volta); j.segundo = m.segundo || x.segundo || y.segundo || null;
    const vale = [x, y].filter(q => q.volta === j.volta);   // só quem está na roda mais adiante conta para as terras dela
    for (const q of [m].concat(vale)) if (q.volta === j.volta) { for (const p of q.ordem) if (!j.ordem.includes(p)) j.ordem.push(p); for (const p of P) { j.terras[p] = Math.max(j.terras[p] || 0,
      q.terras[p] || 0); if (!j.terras[p]) delete j.terras[p]; if (q.jogos[p]) j.jogos[p] = 1; } j.vidro = j.vidro || q.vidro; }
    j.serie = m.volta === j.volta && m.serie && !j.jogos[m.serie.povo] ? Object.assign({}, m.serie) : null;
    g.ajustes = Object.assign({}, n.ajustes, { qualidade: a.ajustes.qualidade }); g.onde = melhorMesa(a.onde, b.onde, g.contas.partidas); g.porMostrar = a.porMostrar; return G.confere(g);
  };

  // ------------------------------ o navegador ------------------------------
  const le = k => { try { return localStorage.getItem(k); } catch (e) { return null; } }, poe = (k, s) => { try { localStorage.setItem(k, s); return true; } catch (e) { return false; } };
  let marca = 0, ultimo = null;                             // ultimo: o que ESTA janela leu ou escreveu por último; se lá está outra coisa, outra janela escreveu
  G.abre = () => {
    const cru = le(CH); let g = cru ? G.confere(cru) : null; if (cru && !g) { poe(CH + '.estragado', cru.slice(0, 80000)); g = G.confere(le(ANTES)); G.erro = 'estragado'; G.recado = g ? 'O guardado de hoje se quebrou. Voltamos ao da última vez que ele abriu bem.' : 'O guardado deste aparelho se quebrou, e não havia cópia.'; }
    if (g && cru) poe(ANTES, JSON.stringify(g));             // a cópia da última vez que abriu bem
    ultimo = cru; G.g = g || G.novo(); nuvem(); return G.g;
  };
  // grava: já no navegador (junta as mudanças de um mesmo instante) e, com calma, no banco
  let pend = false;
  // (antes de escrever, olha se outra janela escreveu: junta as duas, não passa por cima)
  const daOutra = () => { const s = le(CH); if (!s || s === ultimo) return false; ultimo = s; const o = G.confere(s); if (!o) return false; const antes = retrato(); entra(G.junta(G.g, o)); return antes !== retrato(); };
  G.olhaOutra = () => { if (G.g && daOutra()) { jaAqui(); T.diz('guarda', { juntou: true }); } };
  const jaAqui = () => { pend = false; if (!G.g) return; daOutra(); G.g.hora = Math.max(agora(), (G.g.hora || 0) + 1); const s = JSON.stringify(G.g); G.semLugar = !poe(CH, s); if (!G.semLugar) ultimo = s; };
  G.grava = o => { marca++; if (o && o.ja) jaAqui(); else if (!pend) { pend = true; setTimeout(() => { if (pend) jaAqui(); }, 60); } agenda(4000); };
  G.recomeca = () => { const a = G.g; G.g = G.novo({ vida: a.vida + 1, aparelho: a.aparelho, ajustes: Object.assign({}, a.ajustes) }); G.grava({ ja: true }); T.diz('guarda', { recomecou: true }); return G.g; };
  const retrato = () => JSON.stringify([G.g.col, G.g.jornada, G.g.arcas.length, G.g.vida, G.g.onde && [G.g.onde.partida.semente, G.g.onde.lances.length]]);
  // o que o banco trouxe entra no mesmo objeto: quem segura T.Guarda.g continua com ele na mão
  const entra = n => { for (const k of Object.keys(G.g)) if (!(k in n)) delete G.g[k]; Object.assign(G.g, n); };

  // ------------------------------ o banco da página ------------------------------
  let doc = null, voo = false, relogio = 0, gravada = 0, lida = 0, falhas = 0;
  const prazo = p => Promise.race([Promise.resolve(p), new Promise((_, nao) => setTimeout(() => nao(new Error('a conta não respondeu em 8 s')), 8000))]);
  const agenda = ms => { if (!doc || relogio) return; relogio = setTimeout(() => { relogio = 0; sobe(); }, ms); };
  const pega = async () => { const s = await prazo(doc.get()); lida = agora(); const d = s && s.exists ? s.data() : null; return { d: d && d.dados ? G.confere(d.dados) : null, certo: !(s && s.metadata &&
    s.metadata.fromCache) }; };
  const casa = d => { if (!d) return false; const antes = retrato(); entra(G.junta(G.g, d)); jaAqui(); const mudou = antes !== retrato(); if (mudou) T.diz('guarda', { juntou: true }); return mudou; };
  async function sobe() {
    if (!doc || voo) return; voo = true; const m = marca;
    try {
      // uma escrita de cada vez; se faz tempo que não se lê, lê-se antes: o outro aparelho pode ter jogado
      if (agora() - lida > 45000) { const r = await pega(); if (r.d) casa(r.d); }
      await prazo(doc.set({ v: V, hora: G.g.hora, dados: JSON.stringify(G.g) })); gravada = m; falhas = 0;
    } catch (e) { falhas++; G.erro = 'banco: ' + (e && e.message || e); }
    voo = false; if (marca !== gravada && falhas < 6) agenda(4000 * (1 + falhas * 3));
  }
  async function nuvem() {
    const c = typeof window !== 'undefined' && window.claude; if (!c || typeof c.use !== 'function') return; G.nuvem = 'procura';
    try {
      const [db, user] = await prazo(Promise.all([c.use('db'), c.use('user')])); if (!db || !user) { G.nuvem = 'nao'; return; }
      const id = await prazo(user.id()); if (!id) { G.nuvem = 'nao'; return; }
      doc = db.doc('data/users/' + id + '/progresso'); let r = null;
      for (let i = 0; i < 4 && !(r && (r.d || r.certo)); i++) { if (i) await T.espera(3000 * i); try { r = await pega(); } catch (e) { r = null; } }
      if (!r || !(r.d || r.certo)) { doc = null; G.nuvem = 'falhou'; T.diz('guarda', { nuvem: false }); return; }     // sem saber o que há lá, não se escreve por cima
      G.nuvem = 'tem'; casa(r.d); if (G.g.contas.partidas || G.g.jornada.licao) { marca++; agenda(1500); } T.diz('guarda', { nuvem: true });
    } catch (e) { doc = null; G.nuvem = 'falhou'; G.erro = 'banco: ' + (e && e.message || e); T.diz('guarda', { nuvem: false }); }
  }
  G.tentaNuvem = () => (G.nuvem === 'falhou' || G.nuvem === 'nao' ? nuvem() : Promise.resolve());
  G.sobeJa = () => { if (relogio) { clearTimeout(relogio); relogio = 0; } return sobe(); };
  if (typeof addEventListener === 'function' && typeof document !== 'undefined') addEventListener('storage', e => { if (e.key === CH) G.olhaOutra(); });
  if (typeof document !== 'undefined') document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') G.olhaOutra(); if (document.visibilityState === 'hidden' && G.g && marca) { jaAqui(); if (doc && marca !== gravada) G.sobeJa(); } });
})(typeof window !== 'undefined' ? (window.T = window.T || {}) : (globalThis.T = globalThis.T || {}));
