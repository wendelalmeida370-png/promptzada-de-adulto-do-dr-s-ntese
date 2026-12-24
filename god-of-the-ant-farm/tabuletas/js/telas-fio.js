'use strict';
// ============================================================
//  O passeio entre as telas (T.Telas.vive): o título, a lição, o
//  baralho, o mapa, a mesa, o prêmio, a arca, e outra vez.
//    vive({ joga(partida) → Promise de { vence, gloria, por, conta } (null: saiu da mesa sem jogar), ensina() → Promise de 'escolha' ou outra coisa })
//  Quem junta passa o T.Mesa.partida e o T.Ensina; sem eles, há os que o jogo já tem.
// ============================================================
(function (T) {
  const S = T.Telas, J = T.Jornada, K = T.Colecao, g = () => T.Guarda.g;
  let anda = 0;
  // a partida na mesa de verdade: o que a mesa precisa saber, e o que se guarda do que ela conta (quem jogou, quem venceu, a melhor)
  S.joga = async p => {
    const conta = { jogadas: [], venceram: [], melhor: null }, pts = {}, fs = {}; let minha = null;
    const passo = f => {
      if (!f) return; if (f.e === 'vira') { minha = f.ids && f.ids[0]; if (minha && !conta.jogadas.includes(minha)) conta.jogadas.push(minha); if (minha) fs[minha] = f.f && f.f[0]; }
      if (!minha) return; if (f.e === 'duelo') { if (f.f) fs[minha] = f.f[0]; if (f.vence === 0 && !conta.venceram.includes(minha)) conta.venceram.push(minha); }
      if (f.e === 'leva' && f.lado === 0) pts[minha] = (pts[minha] || 0) + (f.pontos || 0); if (f.e === 'gloria' && f.lado === 0 && f.para > f.de) pts[minha] = (pts[minha] || 0) + f.para - f.de;
    };
    const larga = T.ouve ? T.ouve('mesa.passo', passo) : null, r = J.RIVAIS[p.rival];
    try {
      if (T.Mesa.ajusta) T.Mesa.ajusta({ ligeiro: !!g().ajustes.rapido });
      const res = await T.Mesa.partida(Object.assign({}, p, { lugar: r && r.taverna, aposta: 1, destinos: Object.keys(g().destinos) })); if (!res) return null;
      for (const id of conta.jogadas) if (pts[id] && (!conta.melhor || pts[id] > conta.melhor.pontos)) conta.melhor = { id, pontos: pts[id], f: fs[id] };
      if (res.conta && res.conta.melhor && T.CARTAS[res.conta.melhor.id]) conta.melhor = res.conta.melhor;   // (a mesa sabe também o que a tabuleta do destino levou)
      return Object.assign({}, res, { conta: Object.assign({}, res.conta, conta) });
    } finally {
      if (typeof larga === 'function') larga();              // o que se mudou na pausa da mesa vale para o jogo todo
      const m = T.Mesa.ajusta ? T.Mesa.ajusta() || {} : {}, a = g().ajustes; if ('ligeiro' in m) a.rapido = !!m.ligeiro; if (m.volume) Object.assign(a, m.volume);
    }
  };
  S.vive = async (d, ini) => {
    d = d || {}; const eu = ++anda, joga = d.joga || S.joga, ensina = d.ensina || (T.Ensina && T.Ensina.comeca ? () => T.Ensina.comeca() : null); S.aplica();
    let vez = ini || { ir: 'titulo' }, vistas = 0;
    const camara = (pose, s) => { if (S.temCena()) T.tenta('telas.camara', () => T.Cena.camara(pose, s == null ? 1.4 : s)); }, lugar = p => { if (S.temCena() && T.Cena.lugar) T.tenta('telas.lugar',
      () => T.Cena.lugar(p)); };
    // o caminho de sempre: a lição na primeira vez, a escolha do baralho, o mapa
    const segue = async () => { const e = g(); if (!e.jornada.licao && ensina) return { ir: 'licao' }; if (!e.jornada.povo) return { ir: 'escolha' }; if (e.arcas.length) return { ir: 'arca' };
      return { ir: 'jornada' }; };
    const jogaAlvo = async v => {
      let alvo = v.alvo, p = v.partida;
      while (true) {
        const e = g(); S.fecha(); lugar(p.povo); let res = null; e.onde = { alvo }; T.Guarda.grava();
        try { res = await joga(p); } catch (x) { T.erro('telas.joga', x); } if (eu !== anda) return null;
        e.onde = null; if (!res) { T.Guarda.grava(); return p.tipo === 'livre' ? { ir: 'livre' } : { ir: 'jornada', terra: p.tipo === 'jornada' ? p.povo : null }; }
        const fz = J.terrasFeitas(e), nl = J.jogosFeitos(e), r = J.recebe(e, p, res); T.Guarda.grava({ ja: true }); if (T.Mesa && T.Mesa.sai) T.tenta('telas.sai', () => T.Mesa.sai()); camara('fim', 1.2);
        const x = await S.abre('resultado', { partida: p, res, r }); if (eu !== anda) return null;
        const abriu = r.premios.find(y => y.t === 'abre'), venceuJ = p.tipo === 'jornada' && r.venceu && r.premios.some(y => ['tabuleta', 'reliquia', 'dourada'].includes(y.t));
        if (x && x.ir === 'outra') {                          // a mesma mesa; vencida, vira livre; nos Jogos, a série continua
          const est = J.estado(e, p.rival), tipo = p.tipo === 'jogos' && !e.jornada.jogos[p.povo] ? 'jogos' : p.tipo === 'jornada' && est === 'vez' ? 'jornada' : p.rival === 'deus' ? 'vidro' :
            'livre'; alvo = Object.assign({}, alvo, { tipo, baralho: e.ativo }); if (tipo === 'livre' && !alvo.forca) alvo.forca = p.forca; p = J.partida(e, alvo); continue;
        }
        if (e.arcas.length) await arcas(); if (eu !== anda) return null;
        if (p.tipo === 'livre') return { ir: 'livre' }; return { ir: 'jornada', andou: venceuJ ? p.povo : null, terra: p.tipo === 'jornada' && !(abriu || J.terrasFeitas(e) > fz) ? p.povo : null,
          abriu: abriu ? abriu.txt : J.jogosFeitos(e) > nl ? 'Mais um louro: ' + J.jogosFeitos(e) + ' de 6' : null };
      }
    };
    const arcas = async () => { while (g().arcas.length && eu === anda) { camara('arca', 1.2); const x = await S.abre('arca'); if (!x || x.ir !== 'arca') break; } };
    while (eu === anda) {
      const v = vez || { ir: 'titulo' }, e = g(); vistas++;
      if (v.ir === 'titulo') { lugar(e.jornada.povo || 'romano'); camara('titulo', vistas > 1 ? 1.6 : 0); vez = await S.abre('titulo'); if (vez && vez.ir === 'jogar') vez = await segue(); }
      else if (v.ir === 'licao') { S.fecha(); let r = null; if (ensina) { try { r = await ensina(); } catch (x) { T.erro('telas.ensina', x); } } J.fezLicao(e); T.Guarda.grava({ ja: true });
        vez = r === 'titulo' ? { ir: 'titulo' } : e.jornada.povo ? { ir: 'jornada' } : { ir: 'escolha' }; }
      else if (v.ir === 'escolha') { const x = await S.abre('escolha'); if (x && x.povo) { J.escolhe(e, x.povo); T.Guarda.grava({ ja: true }); await arcas(); vez = { ir: 'jornada', terra: 'romano' };
        } else vez = { ir: 'titulo' }; }
      else if (v.ir === 'arca') { await arcas(); vez = e.arcas.length ? { ir: 'titulo' } : { ir: 'jornada' }; }
      else if (v.ir === 'mesa') vez = await jogaAlvo(v);
      else if (S.nomes().includes(v.ir)) { vez = await S.abre(v.ir, v); if (vez && vez.ir === 'segue') vez = { ir: 'jornada' }; }
      else { T.erro('telas.vive', new Error('não sei ir para ' + v.ir)); vez = { ir: 'titulo' }; }
      if (eu === anda && !vez) { if (vistas > 400) break; vez = { ir: 'titulo' }; }
    }
  };
  S.para = () => { anda++; S.fecha(); };
  // o guardado juntou o que o outro aparelho fez: a tela aberta se refaz com o que é novo
  if (T.ouve) T.ouve('guarda', o => { if (o.juntou && ['titulo', 'jornada', 'album', 'baralho'].includes(S.nome) && !S.pilha.length) { const n = S.nome;
    T.tenta('telas.junta', () => { const a = S.atual; if (a) a.fim({ ir: n }); }); S.aplica(); } });
})(typeof window !== 'undefined' ? (window.T = window.T || {}) : (globalThis.T = globalThis.T || {}));
