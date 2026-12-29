// memoria.js — o que mudou desde a última vez que o dono olhou. Este navegador lembra o que já mostrou; daí saem a lista debaixo do mapa,
// o brilho nas câmaras e por onde a abertura começa. É só um conforto: sem memória (ou na primeira visita) a página diz qual foi a última atualização.
(function () {
  'use strict';
  const M = window.MAPA,
    G = window.PAGINA;
  const CHAVE = 'mapa-visto',
    VISITA = 30 * 6e4; // voltar antes de meia hora ainda é a mesma visita: a lista não se desfaz por se ter recarregado a página
  const agora = Date.now(),
    lista = M.mudou || [],
    todas = lista.map(m => m.quando);

  // { ate: a hora dos fatos já vistos, hora: quando ele cá esteve, vistas: as atualizações já mostradas, antes: o mesmo, antes desta visita,
  //   contadas: as que a abertura já contou, brilha: as etapas que mudaram e ainda não se abriram }
  let velha = null;
  try {
    const t = localStorage.getItem(CHAVE);
    // (a primeira página guardava só a hora dos fatos: essa memória também vale)
    if (t) velha = t[0] === '{' ? JSON.parse(t) : { ate: t };
    if (velha && !(typeof velha.ate === 'string' && Date.parse(velha.ate))) velha = null;
  } catch (e) {
    velha = null; // (sem memória, ou uma memória estragada: é como a primeira visita)
  }
  const viu = (m, quando) => (Array.isArray(m.vistas) ? m.vistas.includes(quando) : quando <= m.ate);
  const mesma = !!velha && Math.abs(agora - Date.parse(velha.hora)) < VISITA,
    base = mesma ? velha.antes || null : velha && { ate: velha.ate, hora: velha.hora, vistas: velha.vistas },
    novas = lista.filter(m => (velha && !viu(velha, m.quando)) || (base && !viu(base, m.quando))),
    contadas = new Set((velha && velha.contadas) || []),
    brilha = new Set((velha && velha.brilha) || []);
  if (velha) for (const m of lista) if (!viu(velha, m.quando)) m.itens.forEach(i => brilha.add(i.etapa));

  const guarda = () => {
    try {
      localStorage.setItem(
        CHAVE,
        JSON.stringify({
          ate: M.atualizado,
          hora: new Date().toISOString(),
          vistas: todas,
          antes: base,
          contadas: [...contadas].filter(q => todas.includes(q)),
          brilha: [...brilha].filter(G.porId),
        }),
      );
    } catch (e) {
      /* sem memória: na próxima vez conta-se a última atualização */
    }
  };
  const itens = ms => ms.flatMap(m => m.itens.map(i => Object.assign({ quando: m.quando }, i)));

  const R = (G.memoria = {
    volta: !!base || novas.length > 0, // já cá esteve
    hora: base && base.hora, // quando (a memória antiga não o dizia)
    novas: itens(novas),
    ultima: itens(lista.slice(0, 1)),
    // um fato da história que ele ainda não viu
    nova: q => !!base && (q.length === 10 ? q > base.ate.slice(0, 10) : q > base.ate),
    brilha: id => brilha.has(id),
    apaga(id) {
      if (brilha.delete(id)) guarda();
    },
  });

  // por onde a abertura passa: uma parada por etapa que mudou, a mais acabada primeiro, três no máximo; cada novidade conta-se uma vez só
  const PESO = { pronto: 2, novo: 1, comecou: 0 };
  R.paradas = () => {
    const por = new Map();
    for (const i of itens(novas.filter(m => !contadas.has(m.quando)))) {
      const e = G.porId(i.etapa),
        fechou = i.e === 'pronto' && !!e && e.e === 'pronto',
        peso = (fechou ? 3 : PESO[i.e] || 0) + (i.antes ? 0.5 : 0),
        tem = por.get(i.etapa);
      if (!e && i.etapa !== 'entrada') continue;
      if (!tem || peso > tem.peso) por.set(i.etapa, { e, item: i, fechou, peso });
    }
    return [...por.values()].sort((a, b) => b.peso - a.peso || (a.item.quando < b.item.quando ? 1 : -1)).slice(0, 3);
  };
  R.contei = () => {
    novas.forEach(m => contadas.add(m.quando));
    guarda();
  };

  // guarda-se quando alguém está mesmo olhando, e outra vez ao sair (a hora da última visita é a da saída)
  if (!document.hidden) guarda();
  document.addEventListener('visibilitychange', guarda);
})();
