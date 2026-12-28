'use strict';
// ============================================================
//  A regra (T.Regra): a partida inteira, pura e determinada pela semente. O estado (s) é JSON puro: guarda-se e continua igual.
//  Cada porta devolve a fita: a lista do que aconteceu, na ordem, para a mesa contar (CONTRATO.md §7).
//  Uma conta só (resolve) vira a rodada de verdade, faz a previsão da tela e a tabela do cérebro: o que se promete é o que acontece.
//  Precisa do base.js, do cartas-dados.js e do regra-tabelas.js.
// ============================================================
(function (T) {
  const R = T.Regra, C = T.CARTAS, P = R.PODERES;
  const RAR = { comum: 0, incomum: 1, rara: 2, lendaria: 3, unica: 4 };
  const ULT = R.RODADAS;
  const APAGA = { noite: 1, egide: 1, vento: 1, escudo: 1 };                         // os que agem antes de todos
  const CALADO = { firme: 1, juiz: 1, pesagem: 1, muralha: 1, renasce: 1, eco: 1, usurpa: 1, primeira: 1, egide: 1, vento: 1, noite: 1, escudo: 1, furto: 1, devora: 1, oferenda: 1, mordida: 1 };

  // ------------------------------ as tabuletas: o que cada uma faz, já em lista ------------------------------
  // (o poder dela é uma lista de um; aceso, a lista do que a chama soma: ac = { c, p, n, nome, mais: [[p, n]…] })
  const BASE = {}, ACESA = {}, NADA = [];
  R.prepara = () => {
    for (const id in C) {
      const c = C[id]; BASE[id] = c.p ? [[c.p, c.n | 0]] : NADA;
      ACESA[id] = c.ac ? [[c.ac.p, c.ac.n | 0], ...(c.ac.mais || [])] : NADA;
    }
  };
  R.prepara();

  // ------------------------------ os destinos: um mapa de pares ------------------------------
  const PARES = {};
  const lista = x => (Array.isArray(x) ? x : x ? [x] : []);
  for (const d of R.DESTINOS) {
    d.pares = [];
    if (d.b) for (const a of lista(d.a)) for (const b of lista(d.b)) d.pares.push([a, b]);
    else { const l = lista(d.a); for (let i = 0; i < l.length; i++) for (let j = i + 1; j < l.length; j++) d.pares.push([l[i], l[j]]); }
    for (const [a, b] of d.pares) { PARES[a + '|' + b] = { d, a: 0 }; PARES[b + '|' + a] = { d, a: 1 }; }
  }
  R.destinoDe = (x, y) => { const p = PARES[x + '|' + y]; return p ? p.d : null; };
  // o que um encontro faz, em cinco palavras (ids: as duas na mesa; vence: quem o destino disse que vence)
  R.efeitoDoDestino = (k, ids, vence) => {
    const d = R.DESTINOS.find(x => x.k === k); if (!d) return ''; const n = i => (C[ids[i]] ? C[ids[i]].nome : ''), l = [];
    if (vence >= 0 && vence != null) l.push(n(vence) + ' vence'); else if (d.empata) l.push('Ninguém leva'); if (d.fraca) l.push('Vence a mais fraca'); if (d.semPoder) l.push('Poder nenhum vale');
    if (d.proxima) l.push('a oferenda dobra'); if (d.dobro) l.push('a rodada vale o dobro'); if (d.maos) l.push('As mãos vão se abrir'); if (d.atras && !(vence >= 0)) l.push('Vence quem está atrás');
    if (l.length < 2 && d.compra) l.push(d.compra.b ? 'cada um compra uma' : 'e compra uma'); if (l.length < 2 && d.chama) l.push(d.chama.a > 0 && d.chama.b > 0 ? 'uma chama para cada' : 'e uma chama a menos');
    if (l.length < 2 && d.gloria) l.push(d.gloria.b ? '+1 de glória para cada' : '+1 de glória'); return l.slice(0, 2).join('; ');
  };
  R.destinosDe = id => R.DESTINOS.filter(d => d.pares.some(p => p.includes(id)));
  const SETS = {}; for (const c of R.CONJUNTOS) for (const id of c.ids) (SETS[id] = SETS[id] || []).push(c);
  R.conjuntosDe = id => SETS[id] || [];

  // ------------------------------ as frases ------------------------------
  const maiu = t => t.charAt(0).toUpperCase() + t.slice(1);
  const frase = (l, propria) => l.map(([p, n]) => (propria === p ? P[p].aceso(n) : P[p].texto(n)).replace(/\.$/, '')).join('; ');
  // o que a tabuleta faz (com { acesa: 1 }, o que a chama soma)
  R.texto = (id, o) => {
    const c = C[id]; if (!c) return '';
    if (o && o.acesa) return ACESA[id].length ? maiu(frase(ACESA[id], c.p)) + '.' : 'Não acende.';
    return c.p ? maiu(P[c.p].texto(c.n | 0)) : 'Só a força.';
  };
  R.acesa = id => { const a = C[id] && C[id].ac; return a ? { chamas: a.c, nome: a.nome || P[a.p].palavra, texto: R.texto(id, { acesa: 1 }), p: a.p, n: a.n | 0 } : null; };
  R.oferenda = id => { const o = R.OFERENDAS[id]; return o ? { k: id, nome: o.nome, v: o.v, texto: maiu(o.texto) } : null; };

  // ------------------------------ o molde ------------------------------
  R.povoDe = bar => { const q = {}; let m = null; for (const id of bar) { const p = C[id] && C[id].povo; if (!p) continue; q[p] = (q[p] || 0) + 1; if (!m || q[p] > q[m]) m = p; } return m; };
  R.molde = bar => {
    const M = R.MOLDE; if (!Array.isArray(bar)) return 'Isto não é um baralho.';
    if (bar.some(id => !C[id])) return 'Há uma tabuleta aqui que ninguém conhece.';
    if (new Set(bar).size !== bar.length) return 'Cada tabuleta entra uma vez só.';
    if (bar.length !== M.total) return bar.length < M.total ? `Faltam ${M.total - bar.length} para as vinte.` : `Sobram ${bar.length - M.total}: são vinte.`;
    const q = {}; for (const id of bar) q[C[id].rar] = (q[C[id].rar] || 0) + 1;
    if ((q.unica || 0) > M.unica) return 'Só cabe uma única (a relíquia conta como única).';
    if ((q.lendaria || 0) > M.lendaria) return `No máximo ${M.lendaria} lendárias.`;
    if ((q.rara || 0) > M.rara) return `No máximo ${M.rara} raras.`;
    if ((q.incomum || 0) > M.incomum) return `No máximo ${M.incomum} incomuns.`;
    const p = R.povoDe(bar); if (p === 'formigas' || bar.filter(id => C[id].povo !== p).length > M.viajantes) return `No máximo ${M.viajantes} viajantes de outros povos.`;
    return true;
  };

  // ------------------------------ a partida nova ------------------------------
  // opcoes: caminho [7 chaves] · montes [[ids], [ids]] (a ordem exata, a de cima primeiro) · dono (o lado da casa; 1) ·
  // semMilagre, semDobra, semChama (para quem ensina)
  const POVO_CASA = {}; for (const k in R.CASAS) POVO_CASA[R.CASAS[k].povo] = k;
  R.nova = o => {
    const op = o.opcoes || {}; const ac = new T.Acaso(T.mistura(T.semente(o.semente == null ? 1 : o.semente), 7741));
    for (let i = 0; i < 4; i++) ac.um();
    const casa = o.casa && (R.CASAS[o.casa] ? o.casa : POVO_CASA[o.casa]) || null;
    let cam = op.caminho && op.caminho.length === ULT && op.caminho.every(k => R.OFERENDAS[k]) ? op.caminho.slice() : null;
    if (!cam) {
      const por = {}; for (const k in R.OFERENDAS) (por[R.OFERENDAS[k].v] = por[R.OFERENDAS[k].v] || []).push(k);
      for (const v in por) por[v] = ac.embaralha(por[v]);
      cam = R.VALORES.map(v => por[v].pop());
    }
    const lados = o.lados.map((l, i) => {
      const bar = l.baralho.filter(id => C[id]); const m = op.montes && op.montes[i];
      return { povo: l.povo || R.povoDe(bar), nome: l.nome || '', baralho: bar, ouro: l.ouro || {}, monte: m ? m.filter(id => C[id]) : ac.embaralha(bar), mao: [], sub: [], jog: [], sabida: [], conj: [],
        gloria: 0, chamas: R.CHAMA_INICIAL, ven: 0, perdeu: false, prox: [], mal: 0, graca: false, seco: false, ve: false, veMao: false, aberta: false, mais: {}, usou: false, dobrou: false,
          trocou: false, escolha: null };
    });
    // (quem olha pelo vidro não tem milagre próprio: usa o do outro)
    for (let i = 0; i < 2; i++) lados[i].mil = R.MILAGRES[lados[i].povo] ? lados[i].povo : R.MILAGRES[lados[1 - i].povo] ? lados[1 - i].povo : 'romano';
    return { v: 1, semente: o.semente == null ? 1 : o.semente, a: ac.s, r: 0, fase: 'antes', casa, caminho: cam.map(k => ({ k, v: R.OFERENDAS[k].v })), altar: [], aposta: 1, dono: op.dono === 0 ? 0 : 1,
      pede: null, sem: { milagre: op.semMilagre ? 1 : 0, dobra: op.semDobra ? 1 : 0, chama: op.semChama ? 1 : 0 }, lados, fim: null };
  };

  // ------------------------------ as mãos do estado ------------------------------
  const tira = (l, x) => { const i = l.indexOf(x); if (i >= 0) l.splice(i, 1); return i >= 0; };
  const daMao = (L, id) => { tira(L.sabida, id); return tira(L.mao, id); };
  const praMao = (L, id, vista) => { L.mao.push(id); if (vista) L.sabida.push(id); };
  const chama = (s, i, d, por, F) => {
    const L = s.lados[i], de = L.chamas, para = Math.max(0, Math.min(R.CHAMAS, de + d)); if (s.sem.chama || para === de) return;
    L.chamas = para; if (F) F.push({ e: 'chama', lado: i, de, para, por });
  };
  const gloria = (s, i, d, por, F) => {
    const L = s.lados[i], de = L.gloria, para = Math.max(0, de + d); if (para === de) return;
    L.gloria = para; if (F) F.push({ e: 'gloria', lado: i, de, para, por });
  };
  const compra = (s, i, n, por, F) => {
    const L = s.lados[i];
    for (; n > 0; n--) {
      if (!L.monte.length || L.mao.length >= R.MAO_CHEIA) { if (F) F.push({ e: 'naocompra', lado: i, por: L.monte.length ? 'cheia' : 'vazio' }); return; }
      const id = L.monte.shift(); L.mao.push(id); if (F) F.push({ e: 'compra', lado: i, id, por });
    }
  };
  const forca = (L, id) => C[id].f + (L.ouro[id] ? 1 : 0) + (L.mais[id] || 0);
  R.forcaDe = (s, lado, id) => forca(s.lados[lado], id);
  // (a mais forte e a mais fraca pela força que se vê: com a folha de ouro e o que ela trouxe do submundo)
  const melhor = (l, teto, L) => { let m = null, v = -1; for (const id of l) { const f = forca(L, id), x = f * 10 + RAR[C[id].rar]; if (f <= teto && x >= v) { v = x; m = id; } } return m; };
  const pior = (l, L) => { let m = null, v = 1e9; for (const id of l) { const x = forca(L, id) * 10 + RAR[C[id].rar]; if (x < v) { v = x; m = id; } } return m; };
  const daVez = s => (s.altar.length ? s.altar[s.altar.length - 1].k : null);
  const noAltar = s => { let v = 0; for (const o of s.altar) v += o.v; return v; };

  // quantas chamas custa acender esta agora
  R.custo = (s, lado, id) => {
    const a = C[id] && C[id].ac; if (!a) return 0; if (s.lados[lado].graca) return 0;
    return Math.max(0, a.c - (daVez(s) === 'fogo' ? 1 : 0));
  };

  // ------------------------------ o virar ------------------------------
  // o virar em curso mora nestas variáveis (uma conta de cada vez: o cérebro faz centenas por escolha, e assim não se cria nada à toa).
  // S: o estado · L: os lados · F: a fita, ou null quando só a conta interessa · A: as duas tabuletas na mesa · VENCE: 0, 1, -1 (empate) ou null
  let S = null, L = null, F = null, BASEV = 0, DOB = 0, VALE = 0, VENCE = null;
  const mesa = i => ({ i, id: '', c: null, f: 0, ac: false, base: NADA, lit: NADA, semP: false, semL: false, firme: false, juiz: false, prox: 0, mal: 0, custo: 0, volta: 0, rouba: -1, sopra: false,
    calaP: null, calaL: null });
  const A = [mesa(0), mesa(1)];
  const dobraVale = (por, nome) => { DOB++; const de = VALE; VALE = BASEV * (1 + Math.min(2, DOB)); if (F && VALE !== de) F.push({ e: 'valor', de, para: VALE, por, nome }); };
  const diP = (a, p, n, acesa, mais) => { if (F) F.push(Object.assign({ e: 'poder', lado: a.i, p, n, acesa: !!acesa, nome: a.c.nome }, mais)); };
  // a força muda por uma porta só: quem é firme não desce
  const muda = (i, para, por, nome) => {
    const a = A[i]; if (para < 0) para = 0; if (para === a.f) return;
    if (para < a.f && a.firme) { diP(a, a.c.p === 'escudo' ? 'escudo' : 'firme', 0, false, { segura: por }); return; }
    if (F) F.push({ e: 'forca', lado: i, de: a.f, para, por, nome }); a.f = para;
  };
  const temIsto = (l, p) => { for (let k = 0; k < l.length; k++) if (l[k][0] === p) return true; return false; };
  const ativo = (a, p) => (!a.semP && temIsto(a.base, p)) || (!a.semL && temIsto(a.lit, p));
  // a soma de um poder que se repete (dela e da chama)
  const soma = (a, p) => { let n = 0; if (!a.semP) for (const x of a.base) if (x[0] === p) n += x[1]; if (!a.semL) for (const x of a.lit) if (x[0] === p) n += x[1]; return n; };
  const formigas = l => { let n = 0; for (const x of l.jog) if (C[x].povo === 'formigas') n++; return n; };

  // o que apaga: quem cala o quê fica anotado, e só depois se cala (as duas ao mesmo tempo)
  const apaga = (a, l, acesa) => {
    const o = A[1 - a.i];
    for (let k = 0; k < l.length; k++) {
      const p = l[k][0]; if (!APAGA[p]) continue; diP(a, p, l[k][1], acesa);
      if (p === 'egide' || p === 'escudo') o.calaP = a;
      else if (p === 'noite') { o.calaP = a; o.calaL = a; }
      else if (o.ac) o.calaL = a; else a.sopra = true;
    }
  };

  // um poder acontece
  const VALEM = {                                                       // (quando a condição não está lá, a fita diz «hoje não»)
    furia: a => L[a.i].perdeu, virada: a => L[a.i].gloria < L[1 - a.i].gloria, legiao: a => L[a.i].ven > 0, bando: a => { for (const x of L[a.i].mao) if (C[x].tipo === 'heroi') return true; return false; },
    alto: () => VALE >= 3, cacada: a => L[a.i].sub.length > 0, matador: a => A[1 - a.i].c.tipo === 'criatura', desafia: a => A[1 - a.i].c.tipo === 'deus', avesso: a => RAR[a.c.rar] !== RAR[A[1 - a.i].c.rar],
    sacrificio: a => L[a.i].mao.length > 0, roda: a => L[a.i].monte.length > 0, enxame: a => formigas(L[a.i]) > 0,
  };
  const faz = (a, p, n, acesa, e) => {
    if (CALADO[p]) return;                                               // (os que esperam a hora deles)
    const i = a.i, j = 1 - i, o = A[j], l = L[i], m = L[j], nome = a.c.nome;
    if (VALEM[p] && !VALEM[p](a)) { diP(a, p, n, acesa, { nada: 1 }); return; }
    const alvo = p === 'mao' ? (e[i].alvo === 'volta' ? 'volta' : 'dobro') : null; diP(a, p, n, acesa, alvo ? { alvo } : null);
    switch (p) {
      case 'forca': case 'furia': case 'virada': case 'bando': case 'alto': case 'matador': case 'desafia': muda(i, a.f + n, p, nome); break;
      case 'legiao': muda(i, a.f + n * Math.min(3, l.ven), p, nome); break;
      case 'cacada': muda(i, a.f + n * Math.min(4, l.sub.length), p, nome); break;
      case 'enxame': muda(i, a.f + n * formigas(l), p, nome); break;
      case 'golpe': case 'martelo': muda(j, o.f - n, p, nome); break;
      case 'provoca': muda(j, o.f - n, p, nome); compra(S, i, 1, p, F); break;
      case 'raio': muda(j, Math.ceil(o.f / 2), p, nome); break;
      case 'queda': if (o.f > n) muda(j, n, p, nome); break;
      case 'troca': {
        const x = a.f, y = o.f; if (x === y) break; const cai = x < y ? j : i;
        if (A[cai].firme) muda(cai, Math.min(x, y), p, nome); else { muda(i, y, p, nome); muda(j, x, p, nome); } break;
      }
      case 'balanca': a.juiz = true; muda(i, n, p, nome); muda(j, n, p, nome); break;
      case 'avesso': { const k = RAR[a.c.rar] < RAR[o.c.rar] ? i : j; muda(k, A[k].f + n, p, nome); break; }
      case 'sacrificio': { const x = pior(l.mao, l), f = forca(l, x); daMao(l, x); l.sub.push(x); if (F) F.push({ e: 'perde', lado: i, id: x, por: p }); muda(i, a.f + f, p, nome); break; }
      case 'roda': { const x = l.monte[0]; if (F) F.push({ e: 'mostra', lado: i, id: x, por: p, para: 2 }); muda(i, a.f + forca(l, x), p, nome); break; }
      case 'mare': dobraVale(p, nome); break;
      case 'mao': if (alvo === 'volta') { VENCE = -1; o.volta = 'mao'; } else dobraVale(p, nome); break;
      case 'compra': compra(S, i, n, p, F); break;
      case 'fio': {
        const t = l.monte.splice(0, n); if (!t.length) break; const x = melhor(t, 99, l); tira(t, x); for (const y of t) l.monte.push(y);
        if (l.mao.length >= R.MAO_CHEIA) { l.monte.unshift(x); if (F) F.push({ e: 'naocompra', lado: i, por: 'cheia' }); } else { l.mao.push(x); if (F) F.push({ e: 'compra', lado: i, id: x, por: p }); } break;
      }
      case 'guia': { const x = melhor(l.sub, n, l); if (!x || l.mao.length >= R.MAO_CHEIA) break; tira(l.sub, x); praMao(l, x, 1); if (F) F.push({ e: 'volta', lado: i, id: x, de: 'submundo', por: p, mais: 0 }); break; }
      case 'presagio': l.prox[0] = (l.prox[0] || 0) + n; break;
      case 'estandarte': l.prox[0] = (l.prox[0] || 0) + n; l.prox[1] = (l.prox[1] || 0) + n; break;
      case 'maldicao': m.mal += n; break;
      case 'visao': l.ve = true; break;
      case 'vinho': m.seco = true; break;
      case 'chama': chama(S, i, n, p, F); break;
      case 'graca': l.graca = true; break;
      case 'aberta': m.aberta = true; break;
    }
  };

  // s: o estado (muda); e: [a escolha de cada lado]; fita: onde contar (e então devolve { f: [a, b], vence: 0 | 1 | -1, pontos, ganhou: [a, b] }), ou null
  const resolve = (s, e, fita) => {
    S = s; L = s.lados; F = fita; DOB = 0; VALE = BASEV = noAltar(s); VENCE = null; const of = daVez(s), ini0 = L[0].gloria, ini1 = L[1].gloria;
    // ---- as duas saem da mão; o que já pesava sobre elas
    for (let i = 0; i < 2; i++) {
      const l = L[i], a = A[i], id = e[i].id, c = C[id]; a.id = id; a.c = c; a.ac = !!(e[i].acesa && c.ac && !l.seco && of !== 'mascara'); a.custo = a.ac ? R.custo(s, i, id) : 0; a.f = forca(l, id);
      a.base = BASE[id]; a.lit = a.ac ? ACESA[id] : NADA; a.semP = a.semL = a.juiz = a.sopra = false; a.calaP = a.calaL = null; a.volta = 0; a.rouba = -1; a.firme = c.p === 'firme' || c.p === 'escudo' || a.ac && (temIsto(a.lit, 'firme') || temIsto(a.lit, 'escudo'));
      a.prox = l.prox.shift() || 0; a.mal = l.mal; l.mal = 0; l.graca = l.seco = l.ve = l.veMao = false; daMao(l, id);
      if (l.mais[id]) { l.mais = Object.assign({}, l.mais); delete l.mais[id]; }
    }
    if (F) F.push({ e: 'vira', ids: [A[0].id, A[1].id], acesas: [A[0].ac, A[1].ac], f: [A[0].f, A[1].f] });
    for (let i = 0; i < 2; i++) {
      const a = A[i]; if (a.custo) chama(s, i, -a.custo, 'acende', F);
      if (s.casa === 'saturnalia' && a.c.rar === 'comum') muda(i, a.f + 1, 'saturnalia', a.c.nome);
      if (a.prox) muda(i, a.f + a.prox, 'presagio', a.c.nome); if (a.mal) muda(i, a.f - a.mal, 'maldicao', a.c.nome);
    }
    // ---- os milagres em segredo
    let triunfo = -1;
    for (let i = 0; i < 2; i++) {
      const l = L[i], m = e[i].milagre && !l.usou ? l.mil : null; if (!m || R.MILAGRES[m].quando !== 'junto') continue;
      const M = R.MILAGRES[m]; let alvo = null; if (m === 'asteca') { const quer = e[i].alvo, dela = P[A[i].c.p] && P[A[i].c.p].alvo;
        alvo = !dela && l.mao.includes(quer) ? quer : pior(l.mao.filter(x => !dela || x !== quer), l); if (!alvo) continue; }
      l.usou = true; if (F) F.push({ e: 'milagre', lado: i, povo: m, alvo, nome: M.nome });
      if (m === 'romano') triunfo = triunfo === -1 ? i : 2;
      if (m === 'nordico') dobraVale('milagre', M.nome);
      if (m === 'asteca') { const f = forca(l, alvo); daMao(l, alvo); l.sub.push(alvo); if (F) F.push({ e: 'perde', lado: i, id: alvo, por: 'milagre' }); muda(i, A[i].f + f, 'milagre', M.nome); }
    }
    // ---- 1. os destinos
    let proxima = null, fraca = of === 'espelho'; const par = PARES[A[0].id + '|' + A[1].id];
    if (par) {
      const d = par.d, la = par.a, lb = 1 - la;
      VENCE = d.vence ? (d.vence === 'a' ? la : lb) : d.empata ? -1 : null;
      if (d.atras && L[0].gloria !== L[1].gloria) VENCE = L[0].gloria < L[1].gloria ? 0 : 1;
      if (F) F.push({ e: 'destino', chave: d.k, nome: d.nome, linha: d.linha, vence: VENCE });
      if (d.dobro) dobraVale('destino', d.nome); if (d.proxima) proxima = d.nome; if (d.fraca) fraca = !fraca;
      if (d.semPoder) for (const a of A) { a.semP = a.semL = true; a.firme = false; }
      for (let k = 0; k < 2; k++) {
        const q = k ? 'b' : 'a', i = k ? lb : la;
        if (d.chama && d.chama[q]) chama(s, i, d.chama[q], 'destino', F); if (d.gloria && d.gloria[q]) gloria(s, i, d.gloria[q], 'destino', F);
        if (d.compra && d.compra[q]) compra(s, i, d.compra[q], 'destino', F); if (d.volta && d.volta.includes(q)) A[i].volta = 'destino';
      }
      if (d.rouba) A[lb].rouba = la; if (d.maos) L[0].veMao = L[1].veMao = true;
    }
    let por = VENCE !== null ? 'destino' : fraca ? of === 'espelho' ? 'espelho' : 'destino' : '';   // (por que venceu quem venceu, quando não foi só o número maior)
    const decidido = VENCE !== null;                                     // (o destino já disse: poder nenhum acontece)
    if (!decidido) {
      // ---- 2. o que apaga
      if (of === 'mascara') for (const a of A) { if (F && a.base.length && !a.semP) F.push({ e: 'apaga', lado: a.i, o: 'poder', por: 'mascara', nome: R.OFERENDAS.mascara.nome });
        a.semP = a.semL = true; a.firme = false; }
      // (quem vira outra coisa vira primeiro: a Primeira Tabuleta, o Espelho, a Senhora das Serpentes)
      for (const a of A) if (!a.semP && a.base.length && a.base[0][0] === 'primeira') {
        const l = L[a.i], serve = x => BASE[x].length > 0 && BASE[x][0][0] !== 'primeira'; let id = e[a.i].alvo; if (!l.mao.includes(id) || !serve(id)) id = melhor(l.mao.filter(serve), 99, l);
        if (id) { diP(a, 'primeira', 0, false, { alvo: id }); a.base = BASE[id]; }
      }
      const b0 = A[0].base, b1 = A[1].base, f0 = A[0].f, f1 = A[1].f;       // (dois espelhos: cada um vê o outro como ele chegou)
      for (const a of A) if (!a.semP && a.base.length) {
        const o = A[1 - a.i], p = a.base[0][0], n = a.base[0][1]; if (p !== 'eco' && p !== 'usurpa') continue;
        const q = a.i ? b0 : b1, serve = q.length > 0 && q[0][0] !== 'eco' && q[0][0] !== 'usurpa'; a.base = serve ? q : NADA;
        if (p === 'eco') { diP(a, 'eco', n, false); muda(a.i, (a.i ? f0 : f1) + n + a.f - a.c.f, 'eco', a.c.nome); }   // (troca a força pintada; o que ela já trazia fica)
        else { diP(a, 'usurpa', 0, false, { alvo: serve ? q[0][0] : null }); if (serve) { o.semP = true; if (F) F.push({ e: 'apaga', lado: o.i, o: 'poder', por: 'usurpa', nome: a.c.nome }); } }
      }
      for (const a of A) { if (!a.semP) apaga(a, a.base, false); if (!a.semL) apaga(a, a.lit, true); }
      for (const a of A) {
        const p = a.calaP, l = a.calaL;
        if (p && !a.semP) { if (F && a.base.length) F.push({ e: 'apaga', lado: a.i, o: 'poder', por: ativo(p, 'noite') ? 'noite' : 'egide', nome: p.c.nome }); a.semP = true; }
        if (l && !a.semL) { if (F && a.ac) F.push({ e: 'apaga', lado: a.i, o: 'chama', por: 'vento', nome: l.c.nome }); a.semL = true; }
      }
      for (const a of A) { a.firme = ativo(a, 'firme') || ativo(a, 'escudo'); if (a.sopra) chama(s, 1 - a.i, -1, 'vento', F); }
      // ---- 3 e 4. os poderes, e depois as acesas: a mais fraca primeiro (empate: quem está atrás; depois, o dono da casa)
      const p0 = A[0].f !== A[1].f ? (A[0].f < A[1].f ? 0 : 1) : L[0].gloria !== L[1].gloria ? (L[0].gloria < L[1].gloria ? 0 : 1) : s.dono;
      // (o que muda o valor da rodada vem antes: a Grandeza olha quanto ela vale)
      for (let v = 1; v >= 0; v--) for (let k = 0; k < 2; k++) { const a = A[k ? 1 - p0 : p0]; if (!a.semP) for (let q = 0; q < a.base.length; q++) if (+(a.base[q][0] === 'mare') === v) faz(a, a.base[q][0], a.base[q][1], false, e); }
      for (let v = 1; v >= 0; v--) for (let k = 0; k < 2; k++) { const a = A[k ? 1 - p0 : p0]; if (!a.semL) for (let q = 0; q < a.lit.length; q++) if (+(a.lit[q][0] === 'mare') === v) faz(a, a.lit[q][0], a.lit[q][1], true, e); }
      // ---- 5. o jeito da oferenda
      const O = R.OFERENDAS[of]; if (O && O.tipo) for (const a of A) if (a.c.tipo === O.tipo) muda(a.i, a.f + O.mais, 'oferenda', O.nome);
      // ---- 6. a comparação
      if (VENCE === null) {
        VENCE = A[0].f === A[1].f ? -1 : (A[0].f > A[1].f) !== fraca ? 0 : 1;
        if (VENCE === -1) { const j0 = A[0].juiz || ativo(A[0], 'juiz'), j1 = A[1].juiz || ativo(A[1], 'juiz'); if (j0 !== j1) { VENCE = j0 ? 0 : 1; diP(A[VENCE], 'juiz', 0, false); por = 'juiz'; } }
        if (VENCE >= 0 && A[0].f !== A[1].f) { const q = A[1 - VENCE], n = soma(q, 'pesagem'); if (n && Math.abs(A[0].f - A[1].f) <= n && !soma(A[VENCE], 'pesagem')) { diP(q, 'pesagem', n, false); VENCE = q.i; por = 'pesagem'; } }
      }
    } else for (const a of A) { a.semP = a.semL = true; }
    const vence = VENCE; if (F) F.push({ e: 'duelo', f: [A[0].f, A[1].f], vence, fraca, por: vence < 0 ? '' : por });
    // ---- 7. o que acontece por vencer ou perder
    let pontos = 0;
    if (vence >= 0) {
      const w = A[vence], q = A[1 - vence], l = L[vence], m = L[1 - vence]; pontos = VALE;
      const mur = soma(q, 'muralha'); if (mur) { const de = pontos; pontos = Math.max(0, pontos - mur); diP(q, 'muralha', mur, false); if (F) F.push({ e: 'valor', de, para: pontos, por: 'muralha', nome: q.c.nome }); }
      const de = l.gloria; l.gloria += pontos; l.ven++; l.perdeu = false; m.perdeu = true;
      if (F) F.push({ e: 'leva', lado: vence, oferendas: s.altar.map(x => x.k), pontos, de, gloria: l.gloria }); s.altar = [];
      if (triunfo === vence || triunfo === 2) gloria(s, vence, R.MILAGRES.romano.n, 'milagre', F);
      const tes = soma(w, 'oferenda'); if (tes) gloria(s, vence, tes, 'oferenda', F);
      const mor = soma(w, 'mordida'); if (mor) gloria(s, 1 - vence, -mor, 'mordida', F);
      if (of === 'anfora') compra(s, vence, 1, 'anfora', F);
      if (of === 'pao') chama(s, 1 - vence, 1, 'pao', F);
      if (of === 'manto' && m.chamas) { chama(s, 1 - vence, -1, 'manto', F); chama(s, vence, 1, 'manto', F); }
      if (of === 'arca') l.veMao = true;
      if (ativo(w, 'furto') && m.mao.length) { const x = melhor(m.mao, 99, m); daMao(m, x); diP(w, 'furto', 0, false); if (F) F.push({ e: 'rouba', lado: vence, id: x, por: 'furto' });
        if (l.mao.length < R.MAO_CHEIA) praMao(l, x, 1); else l.sub.push(x); }
      if (ativo(w, 'devora') && m.mao.length) { const x = melhor(m.mao, 99, m); daMao(m, x); m.sub.push(x); diP(w, 'devora', 0, false); if (F) F.push({ e: 'perde', lado: 1 - vence, id: x, por: 'devora' }); }
      if (of === 'lira' && !q.volta) q.volta = 'lira';
      if (s.casa === 'agon') compra(s, 1 - vence, 1, 'agon', F);
      if (s.casa === 'quintosol' && w.ac) gloria(s, vence, 1, 'quintosol', F);
    } else {
      L[0].perdeu = L[1].perdeu = false; const k = s.altar.length - 1;
      if (of === 'barco' || proxima) {
        s.altar = s.altar.map((x, n) => (proxima || n === k ? { k: x.k, v: x.v * 2 } : x));
        if (F) F.push({ e: 'valor', de: BASEV, para: noAltar(s), por: proxima ? 'destino' : 'barco', nome: proxima || R.OFERENDAS.barco.nome, depois: 1 });
      }
      if (F) F.push({ e: 'empata', altar: s.altar.map(x => x.k), vale: noAltar(s), ultima: s.r >= ULT ? 1 : 0 });
    }
    // para onde vai cada uma: a mão, a do outro, ou o submundo
    for (const a of A) {
      const l = L[a.i]; l.jog.push(a.id); let por = a.volta; if (!por && a.i !== vence && ativo(a, 'renasce')) por = 'renasce'; if (!por && ativo(a, 'martelo')) por = 'martelo';
      if (a.rouba >= 0 && L[a.rouba].mao.length < R.MAO_CHEIA) { praMao(L[a.rouba], a.id, 1); if (F) F.push({ e: 'rouba', lado: a.rouba, id: a.id, por: 'destino' }); continue; }
      if (por && l.mao.length < R.MAO_CHEIA) {
        praMao(l, a.id, 1); const mais = por === 'renasce' ? soma(a, 'renasce') : 0; if (mais) l.mais = Object.assign({}, l.mais, { [a.id]: mais });
        if (F) F.push({ e: 'volta', lado: a.i, id: a.id, de: 'mesa', por, mais }); continue;
      }
      if (por && F) F.push({ e: 'naovolta', lado: a.i, id: a.id, por });
      l.sub.push(a.id); if (F) F.push({ e: 'cai', lado: a.i, id: a.id, perdeu: a.i !== vence });
    }
    // os conjuntos: a terceira da história
    for (const a of A) if (SETS[a.id]) {
      const l = L[a.i]; for (const c of SETS[a.id]) {
        if (l.conj.includes(c.k) || !c.ids.every(x => l.jog.includes(x))) continue;
        l.conj.push(c.k); if (F) F.push({ e: 'conjunto', lado: a.i, chave: c.k, nome: c.nome, linha: c.linha, pontos: R.CONJUNTO_PONTOS }); gloria(s, a.i, R.CONJUNTO_PONTOS, 'conjunto', F);
      }
    }
    return F ? { f: [A[0].f, A[1].f], vence, pontos, ganhou: [L[0].gloria - ini0, L[1].gloria - ini1] } : null;
  };

  // ------------------------------ a rodada abre ------------------------------
  const abre = (s, F) => {
    s.r++; const o = s.caminho[s.r - 1]; s.altar = s.altar.concat({ k: o.k, v: o.v }); s.fase = 'escolha';
    if (F) F.push({ e: 'rodada', r: s.r, oferenda: o.k, altar: s.altar.map(x => x.k), vale: noAltar(s) });
    for (let i = 0; i < 2; i++) { s.lados[i].escolha = null; if (s.r > 1 && !(s.casa === 'inverno' && s.r % 2 === 0)) chama(s, i, 1, 'rodada', F); if (o.k === 'lamparina') chama(s, i, 1, 'lamparina', F); }
    if (s.r > 1) for (let i = 0; i < 2; i++) compra(s, i, 1, 'rodada', F);
    const [a, b] = s.lados; if (a.ve && b.ve) { a.ve = b.ve = false; if (F) F.push({ e: 'seveem' }); }
    if (F) for (let i = 0; i < 2; i++) { if (s.lados[i].ve) F.push({ e: 've', lado: i, o: 'tabuleta' }); if (veMao(s, i)) F.push({ e: 've', lado: i, o: 'mao', ids: s.lados[1 - i].mao.slice() }); }
  };
  const veMao = (s, i) => s.lados[i].veMao || s.lados[1 - i].aberta || daVez(s) === 'trono';

  // ------------------------------ o fim ------------------------------
  const acaba = (s, F, vence, por) => { s.fase = 'fim'; s.pede = null; s.fim = { vence, gloria: s.lados.map(l => l.gloria), por, vale: s.aposta }; if (F) F.push(Object.assign({ e: 'fim' }, s.fim)); };
  // a tabuleta do destino: a de cima do monte de cada um, só a força, até uma vencer; acabado o monte, embaralha-se o submundo.
  // por: 'altar' (a última rodada empatou: decide quem leva as oferendas) ou 'gloria' (a mesma glória no fim: decide a partida)
  const destinoFinal = (s, F, por) => {
    const L = s.lados, ac = new T.Acaso(s.a); let vence = -1;
    for (let k = 0; k < 60 && vence < 0; k++) {
      for (const l of L) if (!l.monte.length) { const volta = l.sub.length ? l.sub : l.baralho; l.monte = ac.embaralha(volta); l.sub = []; }
      const ids = [L[0].monte.shift(), L[1].monte.shift()], f = [0, 1].map(i => (C[ids[i]] ? forca(L[i], ids[i]) : 0)); for (let i = 0; i < 2; i++) if (ids[i]) L[i].sub.push(ids[i]);
      if (f[0] !== f[1]) vence = f[0] > f[1] ? 0 : 1; F.push({ e: 'destinofinal', ids, f, vence, por });
    }
    if (vence < 0) vence = ac.inteiro(2);
    s.a = ac.s; return vence;
  };
  const fecha = (s, F) => {
    const L = s.lados;
    if (s.altar.length) {                                              // (empatou na última: não há próxima, e nada fica no altar)
      const v = destinoFinal(s, F, 'altar'), l = L[v], de = l.gloria, pontos = noAltar(s); l.gloria += pontos;
      F.push({ e: 'leva', lado: v, oferendas: s.altar.map(x => x.k), pontos, de, gloria: l.gloria }); s.altar = [];
    }
    if (s.casa === 'pesagem' && L[0].chamas !== L[1].chamas) gloria(s, L[0].chamas > L[1].chamas ? 0 : 1, 1, 'pesagem', F);
    if (L[0].gloria !== L[1].gloria) return acaba(s, F, L[0].gloria > L[1].gloria ? 0 : 1, 'gloria');
    acaba(s, F, destinoFinal(s, F, 'gloria'), 'destino');
  };

  // ------------------------------ as portas ------------------------------
  R.comeca = s => {
    const F = []; if (s.r) return F;
    F.push({ e: 'partida', lados: s.lados.map(l => ({ povo: l.povo, nome: l.nome })), caminho: s.caminho.map(o => ({ k: o.k, v: o.v })), casa: s.casa });
    for (let i = 0; i < 2; i++) { const l = s.lados[i]; l.mao = l.monte.splice(0, R.MAO); F.push({ e: 'mao', lado: i, ids: l.mao.slice() }); }
    abre(s, F); return F;
  };
  R.troca = (s, lado, ids) => {
    const F = [], l = s.lados[lado]; ids = (ids || []).slice(0, 2); if (s.r !== 1 || s.fase !== 'escolha' || l.trocou || l.escolha) return F;
    const sai = []; for (const id of ids) if (tira(l.mao, id)) sai.push(id); if (!sai.length) return F;
    l.trocou = true; const entra = l.monte.splice(0, sai.length); l.mao.push(...entra);
    const ac = new T.Acaso(T.mistura(s.a, 31 + lado)); l.monte = ac.embaralha(l.monte.concat(sai));
    F.push({ e: 'troca', lado, sai, entra }); return F;
  };
  // quem pode escolher agora (quem vê espera o outro mostrar)
  R.vez = s => { if (s.fase !== 'escolha' || s.pede) return []; return [0, 1].filter(i => !s.lados[i].escolha && !(s.lados[i].ve && !s.lados[1 - i].escolha)); };

  R.podeMilagre = (s, lado, alvo) => {
    const l = s.lados[lado], o = s.lados[1 - lado], M = R.MILAGRES[l.mil];
    if (s.sem.milagre) return 'Hoje a mesa é só das tabuletas: sem milagres.';
    if (s.fase !== 'escolha') return 'Agora não é hora de milagre.';
    if (s.pede) return 'Primeiro, a resposta do dobro.';
    if (l.usou) return 'Um milagre por partida, e o seu já aconteceu.';
    if (l.escolha) return 'A sua tabuleta já está na mesa.';
    if (l.mil === 'grego') { if (l.ve) return 'Você já vai ver a tabuleta dele nesta rodada.'; if (o.ve) return 'O outro já espera para ver a sua: duas visões se anulam.'; }
    if (l.mil === 'egipcio') { if (!l.sub.length) return 'O seu submundo ainda está vazio.'; if (l.mao.length >= R.MAO_CHEIA) return 'A sua mão está cheia.';
      if (alvo !== undefined && !l.sub.includes(alvo)) return 'Escolha uma que esteja no seu submundo.'; }
    if (l.mil === 'classico' && s.r >= ULT) return 'Não há próxima: esta é a última oferenda.';
    if (l.mil === 'asteca' && l.mao.length < 2) return 'É preciso outra tabuleta na mão para entregar ao fogo.';
    return M ? true : 'Este baralho não tem milagre.';
  };
  R.pode = (s, lado, e) => {
    const l = s.lados[lado], id = e && e.id, c = C[id];
    if (s.fase === 'fim') return 'A partida já acabou.';
    if (s.fase !== 'escolha') return 'A partida ainda não começou.';
    if (s.pede) return 'Primeiro, a resposta do dobro.';
    if (l.escolha) return 'A sua tabuleta já está na mesa.';
    if (l.ve && !s.lados[1 - lado].escolha) return 'Espere: o outro mostra primeiro.';
    if (!c || !l.mao.includes(id)) return 'Esta tabuleta não está na sua mão.';
    if (e.acesa) {
      if (s.sem.chama) return 'Hoje o braseiro está apagado.';
      if (!c.ac) return 'Esta tabuleta não acende.';
      if (daVez(s) === 'mascara') return 'Com a Máscara no altar, poder nenhum vale: guarde a sua chama.';
      if (l.seco) return 'O vinho do outro molhou a lenha: nesta rodada você não acende.';
      const k = R.custo(s, lado, id); if (k > l.chamas) return l.chamas ? `Ela pede ${k} chamas, e você tem ${l.chamas}.` : `Ela pede ${k === 1 ? 'uma chama' : k + ' chamas'}, e o seu braseiro está vazio.`;
    }
    if (e.milagre) {
      const M = R.MILAGRES[l.mil]; if (M.quando !== 'junto') return 'Este milagre se pede antes de escolher a tabuleta.';
      const q = R.podeMilagre(s, lado); if (q !== true) return q;
      if (l.mil === 'asteca' && !(P[c.p] && P[c.p].alvo) && e.alvo !== undefined && e.alvo !== null && (e.alvo === id || !l.mao.includes(e.alvo)))
        return 'Entregue ao fogo outra tabuleta da sua mão.';
    }
    return true;
  };
  const barra = q => { if (q !== true) throw new Error(q); };
  R.milagre = (s, lado, alvo) => {
    const F = [], l = s.lados[lado], M = R.MILAGRES[l.mil]; if (M.quando !== 'antes') throw new Error('Este milagre vai junto com a escolha.');
    barra(R.podeMilagre(s, lado, l.mil === 'egipcio' ? (alvo === undefined ? melhor(l.sub, 99, l) || undefined : alvo) : undefined)); l.usou = true;
    if (l.mil === 'grego') { l.ve = true; F.push({ e: 'milagre', lado, povo: 'grego', alvo: null, nome: M.nome }); const x = s.lados[1 - lado].escolha;
      if (x) F.push({ e: 'mostra', lado: 1 - lado, id: x.id, por: 'oraculo', para: lado }); }
    if (l.mil === 'egipcio') {
      const id = alvo === undefined ? melhor(l.sub, 99, l) : alvo; tira(l.sub, id); praMao(l, id, 1); if (M.n) l.mais = Object.assign({}, l.mais, { [id]: (l.mais[id] || 0) + M.n });
      F.push({ e: 'milagre', lado, povo: 'egipcio', alvo: id, nome: M.nome }, { e: 'volta', lado, id, de: 'submundo', por: 'milagre', mais: M.n });
    }
    if (l.mil === 'classico') {
      const i = s.r - 1, a = s.caminho[i], b = s.caminho[i + 1]; s.caminho[i] = b; s.caminho[i + 1] = a; s.altar = s.altar.slice(0, -1).concat({ k: b.k, v: b.v });
      F.push({ e: 'milagre', lado, povo: 'classico', alvo: b.k, nome: M.nome }, { e: 'valor', de: noAltar(s) - b.v + a.v, para: noAltar(s), por: 'milagre', nome: M.nome });
      if (b.k === 'lamparina') for (let k = 0; k < 2; k++) chama(s, k, 1, 'lamparina', F);
    }
    return F;
  };
  R.escolhe = (s, lado, e) => {
    barra(R.pode(s, lado, e)); const l = s.lados[lado], o = s.lados[1 - lado], F = [];
    l.escolha = { id: e.id, acesa: !!e.acesa, milagre: !!e.milagre, alvo: e.alvo === undefined ? null : e.alvo }; F.push({ e: 'escolheu', lado });
    if (o.ve) F.push({ e: 'mostra', lado, id: e.id, por: 'visao', para: 1 - lado });
    return F;
  };
  R.pronta = s => s.fase === 'escolha' && !s.pede && !!s.lados[0].escolha && !!s.lados[1].escolha;
  R.revela = s => {
    const F = []; if (!R.pronta(s)) throw new Error('Falta uma tabuleta na mesa.');
    const e = s.lados.map(l => l.escolha); resolve(s, e, F); for (const l of s.lados) l.escolha = null;
    if (s.r >= ULT) fecha(s, F); else abre(s, F);
    return F;
  };
  R.podeDobrar = (s, lado) => {
    const l = s.lados[lado]; if (s.sem.dobra) return 'Hoje ninguém dobra.'; if (s.fase !== 'escolha') return 'Agora não dá para dobrar.';
    if (s.r < 3) return 'Só se dobra a partir da terceira rodada.'; if (s.pede) return 'Já há um dobro na mesa.'; if (l.dobrou) return 'Você já dobrou nesta partida.';
      if (l.escolha) return 'A sua tabuleta já está na mesa.';
    return true;
  };
  R.dobra = (s, lado) => { barra(R.podeDobrar(s, lado)); s.lados[lado].dobrou = true; s.pede = { lado }; return [{ e: 'dobra', lado, vale: s.aposta * 2 }]; };
  R.responde = (s, lado, aceita) => {
    if (!s.pede || s.pede.lado === lado) throw new Error('Ninguém lhe pediu resposta.'); const F = [{ e: 'responde', lado, aceita: !!aceita }]; const q = s.pede.lado; s.pede = null;
    if (aceita) { s.aposta *= 2; F.push({ e: 'aposta', vale: s.aposta }); } else acaba(s, F, q, 'recusa');
    return F;
  };
  R.desiste = (s, lado) => { const F = []; if (s.fase === 'fim') return F; F.push({ e: 'desiste', lado }); acaba(s, F, 1 - lado, 'desiste'); return F; };

  // ------------------------------ a mesa que espera ------------------------------
  // toda a sorte vem da semente: uma partida guardada é como ela começou (o que se dá ao R.nova) e a lista dos lances, [porta, lado, o que se pediu].
  // Refazer é dar os mesmos lances outra vez; se um não cabe mais (a regra mudou entre uma versão e outra), não há mesa para onde voltar: null
  R.lance = (s, l) => {
    const x = l[2] == null ? undefined : l[2]; switch (l[0]) {
      case 'troca': return R.troca(s, l[1], x); case 'milagre': return R.milagre(s, l[1], x); case 'escolhe': return R.escolhe(s, l[1], x); case 'revela': return R.revela(s);
      case 'dobra': return R.dobra(s, l[1]); case 'responde': return R.responde(s, l[1], !!x); case 'desiste': return R.desiste(s, l[1]); } throw new Error('lance desconhecido: ' + l[0]);
  };
  R.refaz = (o, lances) => {
    try { const s = R.nova(o), fitas = [R.comeca(s)]; for (const l of lances) { if (s.fim) return null; fitas.push(R.lance(s, l)); } return { s, fitas }; } catch (e) { return null; }
  };
  // a impressão digital de uma mesa: se a refeita não a tem, a regra mudou no caminho
  R.sinal = s => T.semente(JSON.stringify([s.r, s.fase, s.aposta, s.altar, s.lados.map(l => [l.gloria, l.chamas, l.mao, l.monte, l.sub, l.usou])]));
  // o livro de uma partida: tudo o que as fitas contaram, já somado (o prêmio, a mesa retomada e o fim leem daqui)
  R.livro = (fitas, s) => {
    const b = { caminho: [], r: 0, ganhas: [[], []], destinos: [], conjuntos: [], jogadas: [], venceram: [], acesas: [0, 0], melhor: null, maior: [], decidiu: null, desempate: null, milagre: [0, 0], semFogo: 0 };
    let ids = [], f = [0, 0]; const uma = (l, x) => { if (!l.includes(x)) l.push(x); };
    for (const F of fitas) for (const p of F) switch (p.e) {
      case 'partida': b.caminho = p.caminho.map(o => ({ k: o.k, v: o.v, dono: null })); break;
      case 'rodada': b.r = p.r; break;
      case 'vira': ids = p.ids; f = p.f.slice(); uma(b.jogadas, ids[0]); for (const i of [0, 1]) if (p.acesas[i]) b.acesas[i]++; break;
      case 'forca': f[p.lado] = p.para; break;
      case 'destino': uma(b.destinos, p.chave); break;
      case 'conjunto': if (p.lado === 0) uma(b.conjuntos, p.chave); break;
      case 'milagre': b.milagre[p.lado] = 1; if (p.povo === 'classico') { const c = b.caminho, i = b.r - 1; [c[i], c[i + 1]] = [c[i + 1], c[i]]; } break;
      case 'destinofinal': ids = p.ids; f = p.f.slice(); if (p.por === 'gloria') b.desempate = { ids: p.ids, f: p.f }; break;
      case 'leva': {
        const d = { lado: p.lado, id: ids[p.lado], of: p.oferendas[p.oferendas.length - 1], pontos: p.pontos, f: f[p.lado] }; b.decidiu = d;
        if (!(b.maior[p.lado] && b.maior[p.lado].pontos > d.pontos)) b.maior[p.lado] = d;
        for (const k of p.oferendas) { const o = b.caminho.find((x, i) => i < b.r && x.dono == null && x.k === k); if (o) o.dono = p.lado; b.ganhas[p.lado].push({ k, v: o ? o.v : 0 }); }
        if (p.lado === 0) { uma(b.venceram, d.id); if (!b.melhor || d.pontos > b.melhor.pontos) b.melhor = { id: d.id, pontos: d.pontos, f: d.f }; } break; }
    }
    if (s) { b.chamas = s.lados.map(l => l.chamas); b.usou = s.lados.map(l => !!l.usou); b.ven = s.lados.map(l => l.ven); } return b;
  };

  // ------------------------------ a previsão ------------------------------
  // uma cópia leve: o que a rodada pode mudar; o resto é o mesmo objeto. (O cérebro a faz centenas de vezes por escolha: por cima da mesma)
  const ps = (a, b) => { const n = b.length; for (let k = 0; k < n; k++) a[k] = b[k]; if (a.length > n) a.length = n; };
  const vazio = () => ({ povo: '', mil: '', baralho: NADA, ouro: null, monte: [], mao: [], sub: [], jog: [], sabida: [], conj: [], gloria: 0, chamas: 0, ven: 0, perdeu: false, prox: [], mal: 0,
    graca: false, seco: false, ve: false, veMao: false, aberta: false, mais: null, usou: false });
  const level = (d, l) => {
    d.povo = l.povo; d.mil = l.mil; d.baralho = l.baralho; d.ouro = l.ouro; ps(d.monte, l.monte); ps(d.mao, l.mao); ps(d.sub, l.sub); ps(d.jog, l.jog); ps(d.sabida, l.sabida); ps(d.conj, l.conj); ps(d.prox, l.prox);
    d.gloria = l.gloria; d.chamas = l.chamas; d.ven = l.ven; d.perdeu = l.perdeu; d.mal = l.mal; d.graca = l.graca; d.seco = l.seco; d.ve = l.ve; d.veMao = l.veMao; d.aberta = l.aberta; d.mais = l.mais; d.usou = l.usou;
  };
  const leve = (s, d) => {
    if (!d) d = { r: 0, casa: null, caminho: null, altar: null, dono: 1, sem: null, lados: [vazio(), vazio()] };
    d.r = s.r; d.casa = s.casa; d.caminho = s.caminho; d.altar = s.altar; d.dono = s.dono; d.sem = s.sem; level(d.lados[0], s.lados[0]); level(d.lados[1], s.lados[1]); return d;
  };
  R._leve = leve; R._resolve = resolve; R._base = BASE; R._acesa = ACESA;                  // (só do cérebro e das provas)
  // f e vence pelo número do lado (0 é você, 1 o outro), como na fita; vence -1 é empate
  R.previsao = (s, lado, minha, dela) => {
    const q = x => (typeof x === 'string' ? { id: x } : x); const e = lado === 0 ? [q(minha), q(dela)] : [q(dela), q(minha)]; const c = leve(s), F = [];
    for (let i = 0; i < 2; i++) if (!c.lados[i].mao.includes(e[i].id)) c.lados[i].mao.push(e[i].id);
    const x = resolve(c, e, F); return { f: x.f, vence: x.vence, vale: x.pontos, ganha: x.ganhou, passos: R.fitaDe(F, lado) };
  };

  // ------------------------------ o que cada lado pode saber ------------------------------
  R.fitaDe = (fita, lado) => fita.map(p => {
    if (p.lado === 1 - lado && (p.e === 'compra' || p.e === 'mao' || p.e === 'troca')) return Object.assign({}, p, p.e === 'compra' ? { id: null } : p.e === 'mao' ? { ids: p.ids.map(() => null) } : {
      sai: p.sai.map(() => null), entra: p.entra.map(() => null) });
    if (p.e === 'mostra' && p.para === 1 - lado) return Object.assign({}, p, { id: null });
    if (p.e === 've' && p.o === 'mao' && p.lado !== lado) return Object.assign({}, p, { ids: null });
    return p;
  });
  R.vista = (s, lado) => {
    const l = s.lados[lado], o = s.lados[1 - lado], tudo = s.casa === 'primeira' || s.fase === 'fim', maoVista = veMao(s, lado);
    const pub = x => ({ povo: x.povo, nome: x.nome, gloria: x.gloria, chamas: x.chamas, maoN: x.mao.length, monteN: x.monte.length, sub: x.sub.slice(), jog: x.jog.slice(), conj: x.conj.slice(),
      ven: x.ven, perdeu: x.perdeu, prox: x.prox.slice(), mal: x.mal,
      graca: x.graca, seco: x.seco, ve: x.ve, aberta: x.aberta, mil: x.mil, usou: x.usou, dobrou: x.dobrou, trocou: x.trocou, escolheu: !!x.escolha, sabida: x.sabida.slice(), mais: Object.assign({}, x.mais) });
    const eu = Object.assign(pub(l), { mao: l.mao.slice(), monte: l.monte.slice().sort(), ouro: Object.assign({}, l.ouro), escolha: l.escolha ? Object.assign({}, l.escolha) : null,
      topo: l.monte.length && l.mao.some(id => C[id].p === 'roda') ? l.monte[0] : null });
    const ele = Object.assign(pub(o), { mao: maoVista ? o.mao.slice() : null, escolha: o.escolha && l.ve ? { id: o.escolha.id } : null });

    return { lado, r: s.r, fase: s.fase, casa: s.casa, aposta: s.aposta, pede: s.pede ? { lado: s.pede.lado } : null, dono: s.dono, sem: Object.assign({}, s.sem),
      caminho: s.caminho.map((x, i) => ({ v: x.v, k: tudo || i < s.r + 2 ? x.k : null })),
      altar: s.altar.map(x => ({ k: x.k, v: x.v })), vale: noAltar(s), eu, outro: ele, vez: R.vez(s).includes(lado), fim: s.fim ? Object.assign({}, s.fim, { gloria: s.fim.gloria.slice() }) : null };
  };

  // ------------------------------ um passo da fita, dito em português ------------------------------
  const POR = { rodada: 'a rodada', acende: 'acender', vento: 'Vento', manto: 'Manto de púrpura', pao: 'Pão da festa', lamparina: 'Lamparina', anfora: 'Ânfora de vinho', destino: 'o destino',
    milagre: 'o milagre', agon: 'Agón', quintosol: 'O Sol Tem Sede', pesagem: 'A Vigília', conjunto: 'o conjunto', presagio: 'Sinal' };
  R.porque = por => POR[por] || (P[por] && P[por].palavra) || por || '';
  R.conta = (p, nomes) => {
    const q = i => (nomes && nomes[i]) || (i === 0 ? 'Você' : 'O outro'), n = id => (C[id] ? C[id].nome : 'uma tabuleta'), lig = p.nome ? ` · ${p.nome}` : '';
    switch (p.e) {
      case 'forca': return `${R.porque(p.por)}${lig}: ${p.de} → ${p.para}`;
      case 'valor': return `${p.nome || R.porque(p.por)}: a oferenda vale ${p.para}`;
      case 'poder': return p.segura ? `${p.nome} não se abala` : p.nada ? `${P[p.p].palavra} de ${p.nome}: hoje não` : `${P[p.p].palavra}${P[p.p].num && p.n ? ' ' + p.n : ''} · ${p.nome}`;
      case 'apaga': return p.o === 'chama' ? `${p.nome} apaga a chama` : `${p.nome} cala o poder`;
      case 'gloria': return `${q(p.lado)}: ${p.para > p.de ? '+' : ''}${p.para - p.de} de glória (${R.porque(p.por)})`;
      case 'chama': return `${q(p.lado)}: ${p.para > p.de ? '+' : ''}${p.para - p.de} de chama (${R.porque(p.por)})`;
      case 'destino': return `${p.nome}. ${p.linha}`;
      case 'leva': return `${q(p.lado)} leva ${p.pontos} de glória`;
      case 'empata': return p.ultima ? `Empate na última: a de cima de cada monte decide quem leva ${p.vale}` : `Empate: a oferenda fica no altar e já vale ${p.vale}`;
      case 'destinofinal': return `A tabuleta do destino: ${n(p.ids[0])} ${p.f[0]} a ${p.f[1]} ${n(p.ids[1])}${p.vence < 0 ? ', outra vez' : ''}`;
      case 'naovolta': return `${q(p.lado)}: a mão está cheia, e ${n(p.id)} vai ao submundo`;
      case 'volta': return `${n(p.id)} volta para a mão`;
      case 'rouba': return `${q(p.lado)} toma ${n(p.id)}`;
      case 'perde': return `${n(p.id)} vai ao submundo`;
      case 'conjunto': return `${p.nome}: +${p.pontos} de glória`;
      default: return '';
    }
  };
})(typeof window !== 'undefined' ? (window.T = window.T || {}) : (globalThis.T = globalThis.T || {}));
