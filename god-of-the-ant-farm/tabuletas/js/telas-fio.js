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
  // m: { retoma (os lances de uma mesa guardada), aoLance, aoAcabar }: ver T.Mesa.partida
  S.joga = async (p, m) => {
    const r = J.RIVAIS[p.rival];
    try {
      if (T.Mesa.ajusta) T.Mesa.ajusta({ ligeiro: !!g().ajustes.rapido });
      const res = await T.Mesa.partida(Object.assign({}, p, { lugar: r && r.taverna, premio: J.miudos(p), destinos: Object.keys(g().destinos) }, m)); return res || null;
    } finally {
      // o que se mudou na pausa da mesa vale para o jogo todo
      const m = T.Mesa.ajusta ? T.Mesa.ajusta() || {} : {}, a = g().ajustes; if ('ligeiro' in m) a.rapido = !!m.ligeiro; if (m.volume) Object.assign(a, m.volume);
    }
  };
  // a partida que se guarda: só dados (as falas voltam pelo nome de quem fala)
  S.guardavel = p => { const q = JSON.parse(JSON.stringify(p)); if (q.outro) delete q.outro.falas; return q; };
  S.revive = p => { const q = JSON.parse(JSON.stringify(p)); if (q.outro && T.Falas && T.Falas.de) q.outro.falas = T.Falas.de(q.rival); return q; };
  S.vive = async (d, ini) => {
    d = d || {}; const eu = ++anda, joga = d.joga || S.joga, ensina = d.ensina || (d.ensina === undefined && T.Ensina && T.Ensina.comeca ? () => T.Ensina.comeca() : null); S.aplica();
    let vez = ini || { ir: 'titulo' }, vistas = 0, adiado = 0;
    const camara = (pose, s) => { if (S.temCena()) T.tenta('telas.camara', () => T.Cena.camara(pose, s == null ? 1.4 : s)); }, lugar = p => { if (S.temCena() && T.Cena.lugar) T.tenta('telas.lugar',
      () => T.Cena.lugar(p)); };
    // o caminho de sempre: a lição na primeira vez, a escolha do baralho, o mapa
    const segue = async () => { const e = g(); if (!e.jornada.licao && ensina) return { ir: 'licao' }; if (!e.jornada.povo) return { ir: 'escolha' }; if (e.arcas.length) return { ir: 'arca' };
      return { ir: 'jornada' }; };
    // a mesa é guardada a cada lance; e o prêmio é seu na hora em que a REGRA diz que acabou: a festa vem depois, e fechar a página no meio dela não perde nada
    const jogaAlvo = async v => {
      let alvo = v.alvo, p = v.partida, retoma = v.retoma || null, pm = v.porMostrar || null;
      while (true) {
        const e = g(); if (!pm) {
          if (e.onde && !retoma && T.Mesa && T.Mesa.retomavel && T.Mesa.retomavel(e.onde)) {
            const q = J.RIVAIS[e.onde.partida.rival] || {}; if (!await S.pergunta({ titulo: 'Há uma mesa à espera', texto: `A partida com ${q.nome} parou na rodada ${e.onde.r}. Começar outra desfaz aquela.`, sim: 'Começar outra', nao: 'Voltar à de lá' })) {
              alvo = e.onde.alvo; p = S.revive(e.onde.partida); retoma = e.onde.lances; } }
          S.fecha(); lugar(p.povo); let res = null; const fz = J.terrasFeitas(e), nl = J.jogosFeitos(e); const fio = { retoma, aoLance: m => { T.Guarda.poeMesa(e, Object.assign({ alvo, partida: S.guardavel(p) }, m)); T.Guarda.grava({ ja: true }); },
            aoAcabar: q => { T.Guarda.tiraMesa(e); const r = J.recebe(e, p, q); pm = e.porMostrar = { alvo, partida: S.guardavel(p), res: q, r, fz, nl }; T.Guarda.grava({ ja: true }); } };
          try { res = await joga(p, fio); } catch (x) { T.erro('telas.joga', x); } if (eu !== anda) return null; retoma = null;
          if (res && !res.guardada && !pm) fio.aoAcabar(res);
          if (!pm) { if (T.Mesa && T.Mesa.sai) T.tenta('telas.sai', () => T.Mesa.sai()); if (e.onde || (res && res.guardada)) { T.Guarda.grava(); return { ir: 'titulo' }; }
            return p.tipo === 'livre' ? { ir: 'livre' } : { ir: 'jornada', terra: p.tipo === 'jornada' ? p.povo : null }; } }
        const { res, r, fz, nl } = pm; pm = null; if (T.Mesa && T.Mesa.sai) T.tenta('telas.sai', () => T.Mesa.sai()); camara('fim', 1.2);
        const x = await S.abre('resultado', { partida: p, res, r }); if (eu !== anda) return null; e.porMostrar = null; T.Guarda.grava();
        const abriu = r.premios.find(y => y.t === 'abre'), venceuJ = p.tipo === 'jornada' && r.venceu && r.premios.some(y => ['tabuleta', 'reliquia', 'dourada'].includes(y.t));
        if (x && x.ir === 'prox') { const n = J.proximo(e); const v2 = n ? { ir: 'antes', alvo: { rival: n.k, tipo: 'jornada' }, terra: n.povo } : { ir: 'jornada' }; return J.segundo(e) ? { ir: 'segundo', depois: v2 } : v2; }
        if (x && x.ir === 'mexe') return { ir: 'edita', id: e.ativo, direto: 1, depois: p.tipo === 'livre' ? { ir: 'livre' } : { ir: 'antes', alvo } };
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
      if (v.ir === 'titulo') { lugar(e.jornada.povo || 'romano'); camara('titulo', vistas > 1 ? 1.6 : 0); vez = await S.abre('titulo'); if (vez && vez.ir === 'jogar') { vez = await segue(); const n = vez.ir === 'jornada' && !J.segundo(e) && (e.contas.partidas || 0) > 0 && J.proximo(e); if (n) vez = { ir: 'antes', alvo: { rival: n.k, tipo: 'jornada' }, terra: n.povo }; } }   // («Continuar» leva à mesa que se segue; do cartão dela volta-se ao mapa)
      else if (v.ir === 'licao') { S.fecha(); let r = null; if (ensina) { try { r = await ensina(); } catch (x) { T.erro('telas.ensina', x); } } if (r === 'espera') { vez = { ir: 'titulo' }; continue; }   // (sem a mesa não há lição: ela fica por fazer, para outro aparelho)
        J.fezLicao(e); T.Guarda.grava({ ja: true });
        vez = r === 'titulo' ? { ir: 'titulo' } : e.jornada.povo ? { ir: 'jornada' } : { ir: 'escolha' }; }
      else if (v.ir === 'escolha') { const x = await S.abre('escolha'); if (x && x.povo) { J.escolhe(e, x.povo); T.Guarda.grava({ ja: true }); await arcas(); vez = { ir: 'jornada', terra: J.porta(e) };
        } else vez = { ir: 'titulo' }; }
      else if (v.ir === 'segundo') { const l = J.segundo(e), x = l && await S.abre('escolha', { dois: l }); if (x && x.povo) { J.levaSegundo(e, x.povo); T.Guarda.grava({ ja: true }); S.aviso('A caixa ' + T.POVOS[x.povo].de + ' é sua: 20 tabuletas e um baralho pronto.'); } vez = v.depois || { ir: 'jornada' }; if (!x || !x.povo) adiado = 1; }
      else if (v.ir === 'jornada' && !adiado && J.segundo(e)) vez = { ir: 'segundo', depois: v };
      else if (v.ir === 'arca') { await arcas(); vez = e.arcas.length ? { ir: 'titulo' } : { ir: 'jornada' }; }
      else if (v.ir === 'mesa') vez = await jogaAlvo(v);
      else if (v.ir === 'premio') { const m = e.porMostrar; vez = m ? await jogaAlvo({ alvo: m.alvo, partida: S.revive(m.partida), porMostrar: m }) : { ir: 'titulo' }; }
      else if (v.ir === 'volta') {
        // a mesa que espera: se a regra mudou entre uma versão e outra, ela se arma de novo, e ninguém perdeu
        const m = e.onde; if (!m) vez = { ir: 'titulo' }; else if (T.Mesa && T.Mesa.retomavel && T.Mesa.retomavel(m)) vez = await jogaAlvo({ alvo: m.alvo, partida: S.revive(m.partida), retoma: m.lances });
        else { T.Guarda.tiraMesa(e); T.Guarda.grava({ ja: true }); const q = J.RIVAIS[m.partida.rival]; await S.pergunta({ titulo: 'A mesa foi arrumada', texto: `O jogo mudou um pouco enquanto você esteve fora: comece de novo contra ${q ? q.nome : 'quem esperava'}. Nada se perdeu.`, sim: 'Está bem', so: 1 });
          vez = m.alvo && m.alvo.tipo === 'livre' ? { ir: 'livre' } : { ir: 'jornada', terra: m.partida.povo }; } }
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
