'use strict';
// A mesa sozinha: carrega o que houver dos outros (na ordem), monta dois baralhos e começa uma partida.
//   ?eu=romano&ele=nordico&s=7&forca=2&casa=agon&ligeiro=1&para=1 (para: não começa sozinha; chame comeca({ … }))
(function () {
  const q = new URLSearchParams(location.search);
  const L = ['regra-tabelas', 'regra', 'ia', 'falas', 'cena', 'cena-luz', 'cena-lugar', 'tabuleta-sinais', 'tabuleta-forma', 'tabuleta-arte', 'tabuleta-pele', 'tabuleta', 'tabuleta-quebra',
    'efeitos', 'efeitos-forma', 'efeitos-pecas', 'efeitos-poderes', 'efeitos-poderes2', 'efeitos-grandes', 'oferendas', 'oferendas-coisas', 'som-indice', 'som', 'mesa-figuras', 'mesa-lugar',
      'mesa-letras', 'mesa-mao', 'mesa-fita', 'mesa-espera', 'mesa-vitoria', 'mesa'];
  // um baralho do molde (se a regra o monta) ou vinte quaisquer do povo
  const baralho = (povo, ac) => {
    const l = Object.keys(T.CARTAS).filter(id => T.CARTAS[id].povo === povo && T.CARTAS[id].rar !== 'unica');
    const m = T.IA && T.IA.monta ? T.tenta('monta', () => T.IA.monta(ac.embaralha(l).slice(0, 25), povo)) : null; return m && m.length === 20 ? m : ac.embaralha(l).slice(0, 20);
  };
  const JEITO = { romano: ['Severo', 'severo'], grego: ['Melita', 'melita'], egipcio: ['Nefret', 'nefret'], nordico: ['Ragna', 'ragna'], asteca: ['Citlali', 'citlali'],
    classico: ['Kubau', 'kubau'] };
  window.comeca = async o => {
    o = o || {}; const eu = o.eu || q.get('eu') || 'romano', ele = o.ele || q.get('ele') || 'nordico', s = o.s || +(q.get('s') || 7), ac = new T.Acaso(s);
    const n = JEITO[ele] || ['Alguém', ''];
    const a = o.baralho || baralho(eu, ac), b = o.baralhoDele || baralho(ele, ac);
    window.fim = null; const p = T.Mesa.partida(Object.assign({
          semente: s, casa: q.get('casa'), forca: +(q.get('forca') || 2), voce: { povo: eu, baralho: a, ouro: { [a[0]]: 1, [a[4]]: 1 }, nome: 'Você' },
      outro: { povo: ele, baralho: b, ouro: {}, nome: n[0], rosto: n[1], jeito: { ousado: .5, avaro: .4, blefe: .4, paciente: .5 },
        falas: T.Falas ? T.Falas.de(n[1]) : null } }, o.mais || {}));
    p.then(r => { window.fim = r; }); return true;
  };
  (async () => {
    for (const n of L) await new Promise(ok => { const e = document.createElement('script'); e.src = '../js/' + n + '.js'; e.onload = ok;
        e.onerror = () => { (window.faltam = window.faltam || []).push(n); ok(); }; document.body.appendChild(e); });
    if (T.Falas && T.Falas.pronto) await T.Falas.pronto; await T.Cena.abre(document.getElementById('c')); if (!q.get('parada')) T.Cena.liga();
    if (q.get('ligeiro')) T.Mesa.ajusta({ ligeiro: true }); window.pronta = 1; if (!q.get('para')) comeca();
  })().catch(e => T.erro('bancada', e));
})();
// as provas andam o relógio à mão: passa(seg) vive tantos segundos sem desenhar (a máquina cheia não muda nada) e desenha uma vez no fim
window.passa = async (seg, ate) => {
  const C = T.Cena, R = C.renderer, d = R.render, L = C.Luz, pinta = L.desenha; let mudo = 0; C.manual = true;
  // a luz vive, só não pinta (as ondas e os clarões envelhecem); o que se desenha fora dela, as figuras das oferendas, sim
  R.render = function (a, b) { if (!mudo) return d.call(R, a, b); }; L.desenha = function (x) { mudo = 1; try { return pinta.call(L, x); } finally { mudo = 0; } };
  let t = 0;
  try { for (; t < seg; t += 1 / 30) { C.quadro(1 / 30); await new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = () => r(); c.port2.postMessage(0); });
      if (ate && ate(T.Mesa.prova.estado())) break; } } finally { R.render = d; L.desenha = pinta; }
  return t;
};
window.desenha = () => T.Cena.quadro(1 / 1000);
