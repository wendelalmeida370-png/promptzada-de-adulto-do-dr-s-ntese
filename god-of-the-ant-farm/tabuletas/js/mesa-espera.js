'use strict';
// ============================================================
//  mesa-espera: a mesa que espera por você. Todo lance que muda a partida passa por M.lance: vai à
//  regra, entra na lista e é guardado na hora (a semente, os baralhos e os lances dizem a partida
//  inteira: T.Regra.refaz). Fechou a página no meio, a mesa volta de pé na rodada certa.
//  O prêmio também: quando a REGRA diz que acabou, quem guarda sabe antes da festa.
//   M.lance(porta, lado, o que) → a fita · M.comecaRegra(o) · M.repoe() → a mesa de pé onde parou · M.resultado()
// ============================================================
(function (T) {
  const M = T._M = T._M || {}; const Me = T.Mesa = T.Mesa || {}; const R = () => T.Regra;

  // o que a regra precisa para começar (o mesmo objeto refaz a partida guardada)
  Me.daRegra = o => {
    const l = q => ({ povo: q.povo, baralho: q.baralho, ouro: q.ouro || {}, nome: q.nome || '' }), op = Object.assign({}, o.opcoes || (o.roteiro && o.roteiro.opcoes) || {});
    if (o.roteiro && o.roteiro.semMilagre) op.semMilagre = 1; if (o.semDobra || (o.roteiro && o.roteiro.semDobrar)) op.semDobra = 1;
    return { semente: o.semente, lados: [l(o.voce), l(o.outro)], casa: o.casa || null, opcoes: op };
  };
  // a guardada ainda dá para jogar? { s, fitas }, ou null (a regra mudou no caminho, ou o guardado se estragou)
  Me.retomavel = g => { if (!g || !g.partida || !Array.isArray(g.lances)) return null;
    const q = T.tenta('mesa.retoma', () => R().refaz(Me.daRegra(g.partida), g.lances)); return q && !q.s.fim && (!g.sinal || R().sinal(q.s) === g.sinal) ? q : null; };

  M.comecaRegra = (o, retoma) => { M.lances = []; M.historia = []; M.acabouRegra = null; M.voltou = 0; if (Array.isArray(retoma)) {
      const q = R().refaz(Me.daRegra(o), retoma); if (q && !q.s.fim) { M.s = q.s; M.historia = q.fitas; M.lances = retoma.slice(); M.voltou = 1; return; } T.erro('mesa.retoma', 'a mesa guardada não se refez'); }
    M.s = R().nova(Me.daRegra(o)); };
  M.lance = (porta, lado, x) => {
    const l = x === undefined ? [porta, lado] : [porta, lado, x], f = R().lance(M.s, l); M.lances.push(l); M.historia.push(f); if (M.s.fim) M.fechaConta(); else M.guardaMesa(); return f; };
  M.guardaMesa = () => { if (M.aoLance) T.tenta('mesa.guarda', () => M.aoLance({ lances: M.lances, r: M.s.r, gloria: M.s.lados.map(l => l.gloria), sinal: R().sinal(M.s) })); };
  // a partida acabou na regra: o resultado inteiro já se sabe, antes de qualquer festa
  M.fechaConta = () => { if (M.acabouRegra) return; const r = M.acabouRegra = M.resultado(); if (M.aoAcabar) T.tenta('mesa.premio', () => M.aoAcabar(r)); };
  M.resultado = () => { const f = M.s.fim, b = R().livro(M.historia, M.s); return {
      vence: f.vence, gloria: f.gloria, por: f.por, porque: M.razao ? M.razao(b, f) : '', vale: f.vale, conta: { destinos: b.destinos, conjuntos: b.conjuntos, rodadas: M.s.r, acesas: b.acesas[0],
        acesasDele: b.acesas[1], venceu: b.ven[0], milagre: b.usou[0], jogadas: b.jogadas, venceram: b.venceram, melhor: b.melhor, chamas: b.chamas, levou: b.ganhas[0], levouEle: b.ganhas[1], decidiu: b.decidiu } }; };

  // ------------------------------ a mesa outra vez de pé ------------------------------
  M.repoe = async () => {
    const s = M.s, L = s.lados, b = R().livro(M.historia, s), v = R().vista(s, 0), eu = L[0].escolha, ele = L[1].escolha;
    Object.assign(M, { rodada: s.r, glorias: L.map(l => l.gloria), chamas: L.map(l => l.chamas), sub: L.map(l => l.sub.slice()), nMonte: L.map(l => l.monte.length), usouMilagre: L[0].usou ? 1 : 0, aposta: s.aposta,
      vale: s.altar.reduce((q, o) => q + o.v, 0), ganhas: b.ganhas.map(l => l.map(o => o.k)), destinos: b.destinos.slice(), conjuntos: b.conjuntos.slice(), jogadasMinhas: b.jogadas.slice(),
      venceramMinhas: b.venceram.slice(), acesasMinhas: b.acesas[0], melhor: b.melhor, maior: b.maior.slice(), decidiu: b.decidiu, tudoVisto: s.casa === 'primeira', venci: L[0].ven,
      caminho: s.caminho.map((o, i) => ({ chave: o.k, vale: o.v, i, dono: b.caminho[i] ? b.caminho[i].dono : null })) });
    const vistas = L[0].mao.concat(eu ? [eu.id] : [], ele && L[0].ve ? [ele.id] : [], v.outro.mao || []);
    await Promise.race([T.tenta('mesa.prepara', () => T.Tabuleta.prepara(vistas)), T.espera(7000)]);
    M.raiz.classList.add('aberta'); M.olho('mesa', 0); for (const i of [0, 1]) { M.dizGloria(i, M.glorias[i]); M.dizFogos(i, M.chamas[i]); M.dizGanhos(i); }
    M.dizCaminho(); M.dizMontes(); M.dizMilagre(); M.dizNo(); M.tensiona(); const of = s.altar, u = of[of.length - 1], n = R().oferenda(u.k);
    of.slice().reverse().forEach((o, i) => M.of.unshift(M.poeOferenda(o.k, i))); T.tenta('mesa.brasas', () => T.Cena.brasas(M.brasas = .35 + .12 * n.v));
    M.dizAltar({ nome: n.nome, jeito: M.vale > n.v ? n.texto.replace(/\.$/, '') + '. E há mais no altar.' : n.texto, vale: M.vale });
    // (a escolhida continua na mão pela regra até se revelar; na mesa ela já está no altar: nunca nos dois sítios)
    for (const id of L[0].mao) { if (eu && eu.id === id) continue; const o = !!(M.voce.ouro || {})[id], p = M.nova(id, { ouro: o, povo: T.CARTAS[id].povo }); M.poeNaMao(id, p, o); if (L[0].mais[id]) T.tenta('mesa.forca', () => p.t.forca(M.forcaReal(0, id))); }
    for (let i = ele ? 1 : 0; i < L[1].mao.length; i++) M.dela.push(M.deCostas(M.povoOutro)); M.arruma({ ja: 1 }); M.arrumaDela({ ja: 1 }); M.poeSub(0); if (v.outro.mao) M.mostraDela(v.outro.mao);
    const noAltar = (l, p) => { M.duelo[l] = p; p.vai(M.noAltar(l), { ja: 1 }); };
    if (ele) { const p = M.deCostas(M.povoOutro); noAltar(1, p); } if (eu) { const p = M.nova(eu.id, { ouro: !!(M.voce.ouro || {})[eu.id] }); noAltar(0, p); M.jogada0 = { id: eu.id, p, acesa: eu.acesa }; }
    M.som('comeca'); const [a, z] = M.glorias; await M.grande('De volta à mesa', `Rodada ${s.r} de 7. ${a} a ${z}${a === z ? '.' : a > z ? ' para você.' : ' para ' + M.nomeOutro + '.'}`, 'alto', 1.7);
    if (ele && L[0].ve) await M.passos.mostra({ e: 'mostra', lado: 1, id: ele.id, por: 'visao' });
  };
})(window.T = window.T || {});
