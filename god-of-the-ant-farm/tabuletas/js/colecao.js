'use strict';
// ============================================================
//  A coleção (T.Colecao): o que se tem, o pó de ouro, as arcas, os
//  baralhos e o molde. Pura: só mexe no guardado `g` que recebe, e o
//  acaso vem sempre da semente da arca. Roda no Node (qa/jornada.js).
//   g.col[id] = [quantas já ganhou, 1 se tem a dourada]
//   g.baralhos = [{ id, nome, povo, cartas: [20 ids], hora }]
// ============================================================
(function (T) {
  const K = T.Colecao = {};
  const RAR = K.RARIDADES = ['comum', 'incomum', 'rara', 'lendaria', 'unica'];
  K.NOME_RAR = { comum: 'comum', incomum: 'incomum', rara: 'rara', lendaria: 'lendária', unica: 'única' };
  K.PLURAL = { comum: 'comuns', incomum: 'incomuns', rara: 'raras', lendaria: 'lendárias', unica: 'únicas' };
  K.NOME_TIPO = { deus: 'deus', criatura: 'criatura', heroi: 'herói', pressagio: 'presságio', reliquia: 'relíquia' };
  K.SEIS = ['romano', 'grego', 'egipcio', 'nordico', 'asteca', 'classico'];
  // o pó: quanto vale uma repetida e quanto custa a folha de ouro
  K.VALE = { comum: 10, incomum: 20, rara: 45, lendaria: 110, unica: 220 };
  K.PRECO = { comum: 40, incomum: 80, rara: 160, lendaria: 300, unica: 500 };
  K.MOLDE = { total: 20, unica: 1, lendaria: 3, rara: 4, incomum: 6, viajantes: 4 };
  // as arcas: os pesos de cada raridade, o que é garantido, a chance da dourada (dita às claras na tela da arca)
  K.ARCAS = {
    madeira: { nome: 'Arca de madeira', pesos: [52, 34, 12, 2, 0], ao_menos: 'incomum', ouro: .04 },
    bronze: { nome: 'Arca de bronze', pesos: [32, 38, 24, 6, 0], ao_menos: 'rara', ouro: .08 },
    ouro: { nome: 'Arca de ouro', pesos: [14, 34, 34, 16, 2], ao_menos: 'lendaria', ouro: .15, uma_dourada: 1 },
  };
  K.COLAR = 6;                                                // quantas contas abrem a arca do colar
  K.MAX_BARALHOS = 12;

  const carta = id => T.CARTAS[id];
  const temArte = id => { const a = T.ARTE && T.ARTE.cartas; return !a || !Object.keys(a).length || !!a[id]; };
  K.todas = () => T.CARTAS_IDS;
  K.dePovo = povo => T.CARTAS_IDS.filter(id => carta(id).povo === povo);
  K.primeira = povo => K.dePovo(povo).filter(id => carta(id).exp === 0);
  K.reliquia = povo => K.dePovo(povo).find(id => carta(id).exp === 2);

  // ------------------------------ ter ------------------------------
  K.tem = (g, id) => !!(g.col[id] && g.col[id][0]);
  K.dourada = (g, id) => !!(g.col[id] && g.col[id][1]);
  K.quantas = (g, id) => (g.col[id] ? g.col[id][0] : 0);
  K.minhas = g => T.CARTAS_IDS.filter(id => K.tem(g, id));
  K.conta = (g, povo) => {
    const l = povo ? K.dePovo(povo) : T.CARTAS_IDS.filter(id => !T.POVOS[carta(id).povo].segredo || K.tem(g, id));
    return { tem: l.filter(id => K.tem(g, id)).length, de: l.length, ouro: l.filter(id => K.dourada(g, id)).length };
  };
  // o pó entra e sai por aqui: as duas contas só crescem, e é por elas que dois aparelhos se juntam sem devolver o que já foi gasto
  K.po = (g, n) => { const c = g.contas; if (n > 0) c.poG = (c.poG || 0) + n; else c.poS = (c.poS || 0) - n; g.po = Math.max(0, (c.poG || 0) - (c.poS || 0)); return g.po; };
  // uma tabuleta chega: nova, dourada nova, ou repetida que vira pó
  K.ganha = (g, id, o) => {
    if (!carta(id)) return null;
    const ouro = !!(o && o.ouro), c = g.col[id] || [0, 0], r = { id, ouro, nova: !c[0], po: 0 };
    if (c[0] && (!ouro || c[1])) { r.po = K.VALE[carta(id).rar] * (ouro ? 3 : 1); K.po(g, r.po); }
    if (r.nova || (ouro && !c[1])) g.novas[id] = 1;
    r.dourou = ouro && !c[1]; g.col[id] = [c[0] + 1, c[1] || (ouro ? 1 : 0)];
    return r;
  };
  K.viu = (g, id) => { if (g.novas[id]) { delete g.novas[id]; return true; } return false; };

  // ------------------------------ dourar ------------------------------
  K.podeDourar = (g, id) => {
    if (!K.tem(g, id)) return 'Esta ainda não é sua.';
    if (K.dourada(g, id)) return 'Já está dourada.';
    const f = K.PRECO[carta(id).rar] - g.po;
    return f > 0 ? 'Faltam ' + f + ' de pó de ouro.' : true;
  };
  K.doura = (g, id) => { const p = K.podeDourar(g, id); if (p !== true) return p; K.po(g, -K.PRECO[carta(id).rar]); g.col[id][1] = 1; return true; };

  // ------------------------------ as arcas ------------------------------
  // cada arca tem um número só dela (n) e a sua semente: abrir de novo num outro aparelho dá as mesmas tabuletas
  K.poeArca = (g, tipo, povo, origem) => {
    const n = (g.aparelho || 'a') + '.' + (++g.contas.arcas);
    const a = { n, tipo: K.ARCAS[tipo] ? tipo : 'madeira', povo: povo || null, s: T.mistura(T.semente(g.semente), T.semente(n)), de: origem || '' };
    g.arcas.push(a); return a;
  };
  const cai = id => { const c = carta(id); return (c.exp === 0 || c.exp === 1) && temArte(id); };
  // as abertas de cada aparelho são numeradas em ordem: guarda-se até que número já se abriram todas
  K.anotaAbertas = g => { const v = g.abriu = g.abriu || {}, l = new Set(g.abertas); for (const x of l) { const k = x.split('.')[0]; let i = (v[k] || 0) + 1; while (l.has(k + '.' + i)) i++; if (i > 1) v[k] = Math.max(v[k] || 0, i - 1); } };
  K.abreArca = (g, n) => {
    const i = g.arcas.findIndex(a => a.n === n); if (i < 0) return null;
    const a = g.arcas[i], d = K.ARCAS[a.tipo], ac = new T.Acaso(a.s), poco = T.CARTAS_IDS.filter(cai), saiu = [], R = r => RAR.indexOf(r);
    const pesa = () => { let x = ac.um() * d.pesos.reduce((s, p) => s + p, 0); for (let k = 0; k < 5; k++) { x -= d.pesos[k]; if (x < 0) return k; } return 0; };
    const tira = (rar, exato, falta) => {
      // do povo da arca duas vezes em três; antes as que faltam; a raridade desce se não há nenhuma daquela
      const doPovo = a.povo && ac.um() < .67;
      const filtros = [[1, 1, 1], [0, 1, 1], [1, 1, 0], [0, 1, 0], [1, 0, 1], [0, 0, 1], [0, 0, 0]];
      for (const [p, r, q] of filtros) {
        const l = poco.filter(id => !saiu.includes(id) && (!p || !doPovo || carta(id).povo === a.povo) && (!r || (exato ? R(carta(id).rar) >= rar : R(carta(id).rar) === rar)) && (!q || !falta || !K.tem(g, id)));
        if (l.length) return ac.de(l);
      }
      return null;
    };
    const faltam = poco.filter(id => !K.tem(g, id)).length, min = R(d.ao_menos);
    // a primeira é uma que você não tem, a última cumpre a promessa da arca; se a mesma puder ser as duas coisas, é
    for (let k = 0; k < 3; k++) {
      const promessa = k === 2 && !saiu.some(id => R(carta(id).rar) >= min);
      const id = tira(promessa ? min : pesa(), promessa, (k === 0 && faltam > 0) || ac.um() < .3); if (id) saiu.push(id);
    }
    saiu.sort((x, y) => R(carta(x).rar) - R(carta(y).rar));     // a melhor por último: a arca sabe esperar
    let dour = saiu.map(() => ac.um() < d.ouro); if (d.uma_dourada && !dour.some(Boolean) && saiu.length) dour[ac.inteiro(saiu.length)] = true;
    g.arcas.splice(i, 1); g.abertas = (g.abertas || []).concat(a.n).slice(-80); K.anotaAbertas(g);
    return { arca: a, cartas: saiu.map((id, k) => K.ganha(g, id, { ouro: dour[k] })) };
  };
  // o que a tela da arca diz antes de abrir, com todas as letras
  K.promessa = tipo => {
    const d = K.ARCAS[tipo] || K.ARCAS.madeira;
    return 'Três tabuletas: uma que você não tem' + (d.uma_dourada ? ', uma dourada' : '') + ' e ao menos uma ' + K.NOME_RAR[d.ao_menos] + '.';
  };

  // ------------------------------ o molde ------------------------------
  // de quem é o baralho: o povo com mais tabuletas nele (o Formigueiro nunca manda no de quem joga)
  K.povoDe = l => { const n = {}; for (const id of l) { const p = carta(id) && carta(id).povo; if (p && p !== 'formigas') n[p] = (n[p] || 0) + 1; } return K.SEIS.slice().sort((a, b) => (n[b] || 0) - (n[a] || 0))[0]; };
  K.contas = (l, povo) => {
    povo = povo || K.povoDe(l); const c = { total: l.length, unica: 0, lendaria: 0, rara: 0, incomum: 0, comum: 0, viajantes: 0, povo };
    for (const id of l) { const k = carta(id); if (!k) continue; c[k.rar]++; if (k.povo !== povo) c.viajantes++; } return c;
  };
  // esta cabe neste baralho? true, ou o porquê
  K.cabe = (l, id, povo) => {
    const k = carta(id), M = K.MOLDE; if (!k) return 'Esta tabuleta não existe.';
    if (l.includes(id)) return 'Já está no baralho: há só uma de cada.';
    if (l.length >= M.total) return 'O baralho já tem as suas vinte.';
    povo = povo || (l.length ? K.povoDe(l) : k.povo); const c = K.contas(l, povo);
    if (k.rar !== 'comum' && c[k.rar] >= M[k.rar]) return k.rar === 'unica' ? 'Só cabe uma única por baralho — e a relíquia conta.' : 'Já são ' + M[k.rar] + ' ' + K.PLURAL[k.rar] + ', o que o molde aguenta.';
    if (k.povo !== povo && c.viajantes >= M.viajantes) return 'Já viajam quatro de outros povos neste baralho.';
    return true;
  };
  // o baralho inteiro: true, ou o porquê (a regra tem a última palavra, quando ela está aqui)
  K.confere = (l, povo) => {
    const M = K.MOLDE; if (!Array.isArray(l)) return 'Não é um baralho.';
    if (l.some(id => !carta(id))) return 'Há uma tabuleta que não existe.'; if (new Set(l).size !== l.length) return 'Há uma repetida.';
    if (l.length < M.total) return M.total - l.length === 1 ? 'Falta uma tabuleta.' : 'Faltam ' + (M.total - l.length) + ' tabuletas.'; if (l.length > M.total) return 'Há tabuletas demais.';
    const c = K.contas(l, povo); for (const r of ['unica', 'lendaria', 'rara', 'incomum']) if (c[r] > M[r]) return 'O molde aguenta ' + M[r] + ' ' + (M[r] === 1 ? K.NOME_RAR[r] : K.PLURAL[r]) + '; há ' + c[r] + '.';
    if (c.viajantes > M.viajantes) return 'Só quatro podem vir de outros povos; há ' + c.viajantes + '.';
    if (T.Regra && T.Regra.molde) { const r = T.Regra.molde(l); if (r !== true) return r; }
    return true;
  };

  // ------------------------------ montar para mim ------------------------------
  // a nota de uma tabuleta no baralho: a raridade manda, a força e o poder desempatam
  const PESO = { unica: 11, lendaria: 8, rara: 5.6, incomum: 3.4, comum: 2 };
  K.nota = (id, g) => { const c = carta(id); return PESO[c.rar] + c.f * .22 + (c.p ? .9 : 0) + (c.ac ? .5 : 0) + (c.exp === 2 ? 1.2 : 0) + (g && K.dourada(g, id) ? 1.1 : 0); };
  // de um poço de ids, o melhor baralho do povo: enche cada raridade até o molde, com viajantes só onde ajudam
  K.monta = (poco, povo, o) => {
    o = o || {}; const M = Object.assign({}, K.MOLDE, o.molde || {}), ac = o.semente != null ? new T.Acaso(o.semente) : null, l = [], nota = {};
    for (const id of poco) nota[id] = K.nota(id, o.g) + (ac ? ac.um() * (o.solto || 1.6) : 0) + (carta(id).povo === povo ? 2.4 : 0);
    const c = { unica: 0, lendaria: 0, rara: 0, incomum: 0, comum: 0, v: 0 };
    const poe = id => { const k = carta(id); if (l.length >= M.total || l.includes(id) || (k.rar !== 'comum' && c[k.rar] >= M[k.rar]) || (k.povo !== povo && c.v >= M.viajantes)) return; l.push(id);
      c[k.rar]++; if (k.povo !== povo) c.v++; };
    for (const id of o.com || []) poe(id);
    const ord = poco.slice().sort((a, b) => nota[b] - nota[a] || (a < b ? -1 : 1));
    // primeiro os da casa, da mais rara para a mais comum; depois, se faltar, os viajantes
    for (const r of RAR.slice().reverse()) for (const id of ord) if (carta(id).rar === r && carta(id).povo === povo) poe(id);
    for (const id of ord) if (carta(id).rar === 'comum') poe(id);
    for (const id of ord) poe(id);
    return l;
  };
  // o melhor com o que se tem; sem povo dito, o povo que dá o baralho mais forte
  K.montaMeu = (g, povo, com) => {
    const poco = K.minhas(g); let melhor = null;
    for (const p of povo ? [povo] : K.SEIS) { const l = K.monta(poco, p, { g, com }), n = l.length * 100 + l.reduce((s, id) => s + K.nota(id, g), 0); if (!melhor || n > melhor.n) melhor = { l, n, p }; }
    return { povo: melhor.p, cartas: melhor.l };
  };

  // ------------------------------ os baralhos com nome ------------------------------
  K.NOMES = { romano: 'As Legiões', grego: 'O Olimpo', egipcio: 'O Vale', nordico: 'O Salão do Norte', asteca: 'O Quinto Sol', classico: 'As Duas Águas' };
  K.baralho = (g, id) => g.baralhos.find(b => b.id === id) || g.baralhos[0] || null;
  K.ativo = g => K.baralho(g, g.ativo);
  K.novoBaralho = (g, o) => {
    if (g.baralhos.length >= K.MAX_BARALHOS) return null;
    const b = { id: 'b' + (++g.contas.baralhos) + '-' + (g.aparelho || 'a'), nome: o.nome || K.NOMES[o.povo] || 'Meu baralho', povo: o.povo || 'romano', cartas: (o.cartas || []).slice(), hora: o.hora || 0 };
    g.baralhos.push(b); if (!g.ativo || o.ativo) g.ativo = b.id; return b;
  };
  K.guardaBaralho = (g, id, muda, hora) => { const b = g.baralhos.find(x => x.id === id); if (!b) return null; if (muda.nome != null) b.nome = String(muda.nome).trim().slice(0, 24) || b.nome;
    if (muda.cartas) { b.cartas = muda.cartas.slice(); b.povo = K.povoDe(b.cartas) || b.povo; } b.hora = hora || b.hora; return b; };
  K.apagaBaralho = (g, id, hora) => { if (g.baralhos.length < 2) return false; g.baralhos = g.baralhos.filter(b => b.id !== id); g.apagados[id] = hora || 1; if (g.ativo === id) g.ativo = g.baralhos[0].id; return true; };
  K.ouroDe = (g, l) => { const o = {}; for (const id of l) if (K.dourada(g, id)) o[id] = 1; return o; };
  // a caixa inteira de um povo: as vinte, e um baralho pronto com elas
  K.ganhaCaixa = (g, povo) => { const novas = K.primeira(povo).filter(id => K.ganha(g, id).nova); const b = K.novoBaralho(g, { povo, cartas: K.primeira(povo) }); return { povo, novas, baralho: b && b.id }; };
})(typeof window !== 'undefined' ? (window.T = window.T || {}) : (globalThis.T = globalThis.T || {}));
