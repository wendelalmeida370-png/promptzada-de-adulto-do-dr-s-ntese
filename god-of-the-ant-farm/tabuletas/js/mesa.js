'use strict';
// ============================================================
//  T.Mesa: a partida como se joga e se vê. Carregue nesta ordem: mesa-figuras, mesa-lugar,
//  mesa-letras, mesa-mao, mesa-fita, mesa.js (depois de base, dados, regra, ia, cena, tabuleta, efeitos, oferendas, som).
//
//  AS PORTAS
//   partida({ voce, outro, semente, casa, aposta, roteiro, forca, … }) → Promise de { vence, gloria, por, vale, conta }
//      voce / outro: { povo, baralho, ouro, nome, rosto, jeito, falas } · forca: 1 a 3 · lugar: o nome da taverna (uma linha)
//      opcoes: o que vai direto à regra (caminho, montes, semMilagre, semDobra, semChama) · destinos: as chaves dos já vistos
//      falas: { comeco, pensa, venceu, perdeu, empate, poder, milagre, dobra, aceita, recusa, ultima, demora, cutuca, venceuPartida, perdeuPartida… } → listas
//      conta: { destinos, conjuntos, rodadas, acesas, venceu (rodadas), milagre, jogadas, venceram (ids), melhor: { id, pontos, f } }
//      A mesa fica de pé, com o fim à vista, até sai() ou a partida seguinte.
//   toca(fita) → Promise: conta uma fita (a do outro já vem sem o que você não pode saber)
//   sai() · pausa() · ajusta({ ligeiro }) · prova (onde está cada coisa, em que pé estamos) · onde(nome) → { x, y, w, h } na tela
//   conselho(texto, { alvo, botao }) → Promise: o Velho Taverneiro diz uma coisa e aponta outra (quem ensina usa)
//
//  O ROTEIRO (quem ensina): { antes(passo), depois(passo), vez(ctx), outro(vista) → escolha, pode(jogada) → true | porquê,
//      semTroca, semDobrar, semMilagre } — tudo opcional; o que devolve uma Promise é esperado.
//
//  OS RECADOS (T.ouve): mesa.passo (cada passo da fita) · mesa.vez · mesa.sel · mesa.pega · mesa.acende · mesa.destino · mesa.conjunto · mesa.fim
// ============================================================
(function (T) {
  const M = T._M = T._M || {}; const Me = T.Mesa = T.Mesa || {}; const R = () => T.Regra; const esc = T.esc;
  // os nomes que as falas também podem ter
  Me.APELIDOS = {
    comeco: ['ola'], venceu: ['boa'], perdeu: ['ma'], aceita: ['dobrado'], recusa: ['entrega'],
    venceuPartida: ['vence'], perdeuPartida: ['perde'],
  };
  const CHAVE = 'tabuletas.mesa'; const lembra = () => { try { return JSON.parse(localStorage.getItem(CHAVE)) || {}; } catch (e) { return {}; } };
  const guarda = o => { try { localStorage.setItem(CHAVE, JSON.stringify(Object.assign(lembra(), o))); } catch (e) { } };

  M.lembra = lembra; M.guardaJeito = guarda;

  // ------------------------------ montar e desmontar ------------------------------
  const zera = () => { Object.assign(M, { mao: [], dela: [], duelo: [null, null], of: [], ganhas: [[], []], glorias: [0, 0], chamas: [1, 1], sub: [[], []],
        nMonte: [20, 20], f: [0, 0], lutam: [null, null], caminho: [], rodada: 0, vale: 0, aposta: 1, sel: null, acesa: false, dedo: null, sobre: -1, fase: 'fora',
          armado: null, usouMilagre: 0, jogando: 0, jogada0: null, revelada: null, maoDela: null, reserva: 0, destinos: [], conjuntos: [], ditas: [], avisou: 0, avisou2: 0,
            acabou: null, tudoVisto: false, topoSub: null, olhando: null, perguntando: null, fechaPergunta: null, convite: '', tensao: 0, baixa: 0, acesasMinhas: 0,
              jogadasMinhas: [], venceramMinhas: [], melhor: null, decidiu: null, maior: [],
              venci: 0, ditos: {}, girou: 0, apressou: 0, semFogo: 0, lembrou: 0, ocupado: 0, parada: 0, marca: null, prontoTroca: null, trocaDela: null, aoFim: null, escolhi: null, rolo: null, passoN: 0, aoAlvo: null, cancelaAlvo: null, aoJogar: null, braseiro: null, pressa: 1, pressaFica: 0, preso: null }); };
  const monta = o => {
    let r = document.getElementById('mesa'); if (!r) { r = document.createElement('div'); r.id = 'mesa';
      const c = T.Cena.canvas || (T.Cena.renderer && T.Cena.renderer.domElement); ((c && c.parentNode) || document.body).appendChild(r); }
    r.className = ''; r.hidden = false; M.raiz = r; M.raizArte = T.RAIZ || ''; M.desfaz = []; M.vivo = true; M.voce = o.voce; M.outro = o.outro;
    M.nomeOutro = o.outro.nome || 'O outro'; M.povoOutro = o.outro.povo; M.falas = o.outro.falas || null; M.revanche = !!o.outro.revanche;
    { const v = T.Jornada && T.Jornada.RIVAIS && T.Jornada.RIVAIS[o.outro.rosto] || {};
      M.lugarNome = [o.outro.titulo || v.titulo, o.lugar || v.taverna].filter(Boolean).join(' · '); }
    M.roteiro = o.roteiro || null;
    M.vistos = new Set(o.destinos || Object.keys(T.Guarda && T.Guarda.g && T.Guarda.g.destinos || {}));
    M.acaso = new T.Acaso(T.mistura(T.semente(o.semente || 1), 977)); const a = lembra(); M.ritmo = a.ligeiro ? 1.75 : 1; M.poeTempo();
    if (T.Cena.Luz && T.Cena.Luz.vinheta != null) { M.vinheta = T.Cena.Luz.vinheta; T.Cena.Luz.vinheta = .34; }   // (a mão fica na beira da tela, e tem de se ler)
    M.mede(); M.montaLetras(o); M.montaBraseiro(); M.ouveDedo();
    M.desfaz.push(T.Cena.cadaQuadro((dt, t) => { const v = M.velPosta || 1; M.quadro(Math.min(dt, .1 * v), t, v); })); M.sempre(M.sempreMao); M.sempre(M.fiosSeguem); M.sempre(M.placasSeguem); M.sempre(vigia);
    const muda = () => { clearTimeout(M.mudaT); M.mudaT = setTimeout(() => { if (M.vivo) T.tenta('mesa.muda', remede); }, 60); }; addEventListener('resize', muda);
    addEventListener('orientationchange', muda); M.desfaz.push(() => { removeEventListener('resize', muda); removeEventListener('orientationchange', muda); }, T.ouve('cena:medida', muda));
    const some = () => { r.classList.toggle('parada', document.hidden); if (document.hidden && M.dedo) M.soltou({ pointerId: M.dedo.id, clientX: 0, clientY: 0 }, true); };
    document.addEventListener('visibilitychange', some); M.desfaz.push(() => document.removeEventListener('visibilitychange', some));
  };
  // o telefone virou: tudo se mede de novo e vai para o seu lugar
  const remede = () => {
    if (M.dedo) M.soltou({ pointerId: M.dedo.id, clientX: 0, clientY: 0 }, true); const antes = M.L; M.mede();
    // (a qualidade mudou e a tela não: as medidas de antes ficam, com o que as letras puseram nelas)
    if (antes && antes.W === M.L.W && antes.H === M.L.H) { M.L = antes; return; } M.dizLugar(); M.dizCaminho(); M.olho(M.olhoAgora || 'mesa', .01); M.arruma({ ja: 1 }); M.arrumaDela(); M.poeSub(0);
    [0, 1].forEach(l => { const q = M.duelo[l]; if (q && q.alvo && q.alvo.tela) { const d = M.L.duelo[l], t = q.alvo.tela; t.x = d.x; t.y = d.y; t.w = d.w;
          } else if (q && q.alvo && q.alvo.mundo) q.vai(M.noAltar(l), { ja: 1 }); });
    if (M.olhando) { const o = M.L.olha, t = M.olhando.p.alvo.tela; t.x = o.x; t.y = o.y; t.w = o.w; } if (M.topoSub) { const id = M.topoSub.id; M.topoSub.tira(0);
      M.topoSub = null; if (id) M.poeSub(0); } if (M.monte3) poeMonte(); M.dizPainel();
  };
  // o seu monte: uma tabuleta de costas, que se toca
  const poeMonte = () => { if (!M.monte3) M.monte3 = M.deCostas(M.voce.povo); const m = M.L.monte[0];
    M.monte3.vai({ tela: { x: m.x, y: m.y + (M.L.modo === 'pe' ? 0 : 6 * M.L.u), w: (M.L.modo === 'pc' ? 66 : 40) * M.L.u, ry: Math.PI + .12, rx: -.5, prof: M.PROF + .24 } }, { ja: 1 }); };

  Me.sai = () => {
    if (!M.vivo) return; M.vivo = false; M.vez++; if (M.fechaPergunta) M.fechaPergunta(null); for (const f of M.desfaz.splice(0)) T.tenta('mesa.desfaz', f); M.limpaTempo();
    T.tenta('mesa.limpa', () => T.Efeitos.limpa()); for (const o of M.of) if (o.g.parent) o.g.parent.remove(o.g); M.monte3 = null; M.topoSub = null; M.limpaPecas();
    if (M.braseiro) { T.Cena.camera.remove(M.braseiro.g, M.braseiro.g.userData.luz);
      M.braseiro.g.traverse(m => { if (m.isMesh) { m.geometry.dispose(); m.material.dispose(); } }); M.braseiro = null; } if (M.sombraOlha) {
        T.Cena.camera.remove(M.sombraOlha); M.sombraOlha = null; }
    if (M.vinheta != null && T.Cena.Luz) { T.Cena.Luz.vinheta = M.vinheta; M.vinheta = null; } T.Cena.tempo(1); T.Cena.escurece(0, .2);
    T.tenta('mesa.tensao', () => T.Som.tensao(0)); M.raiz.innerHTML = ''; M.raiz.hidden = true; M.raiz.className = '';
  };

  // ------------------------------ a partida ------------------------------
  //      retoma: os lances de uma mesa guardada (T.Mesa.retomavel diz se ainda dá) · aoLance(mesa): guarda-se a cada lance · aoAcabar(resultado): na hora em que a regra diz o fim, antes da festa
  Me.partida = async o => {
    Me.sai(); zera(); M.vez++; const vez = M.vez; monta(o); M.aoLance = o.aoLance || null; M.aoAcabar = o.aoAcabar || null; M.premio = o.premio || null;
    M.forcaIA = o.forca || 2; M.jeito = o.outro.jeito || { ousado: .5, avaro: .5, blefe: .3, paciente: .5 };
    M.comecaRegra(o, o.retoma); const s = M.s; M.fios = {}; if (!o.roteiro && T.Jornada && T.Jornada.pares) for (const x of T.Jornada.pares(M.voce.baralho || [], M.outro.baralho || [])) (M.fios[x.meu] = M.fios[x.meu] || []).push(x.dele); M.aposta = s.aposta || 1; M.nMonte = s.lados.map(l => l.monte.length); M.mil = s.lados[0].mil || M.voce.povo;
    M.el.milagre.innerHTML = (M.fig.milagre[M.mil] || '') + '<i></i>'; M.limite = o.roteiro && o.roteiro.pode ? j => o.roteiro.pode(j) : null;
    M.dizGloria(0, 0); M.dizGloria(1, 0); M.dizFogos(0, 1); M.dizFogos(1, 1); M.dizMontes(); M.dizMilagre(); M.dizNo(); M.olho('mesa', 0);
    const pronto = Promise.resolve(T.tenta('mesa.lugar', () => T.Cena.lugar(o.outro.povo))).catch(e => T.erro('mesa.lugar', e));
    T.tenta('mesa.efeitos', () => T.Efeitos.prepara && T.Efeitos.prepara()); await Promise.race([pronto, T.espera(6000)]); if (vez !== M.vez) return new Promise(() => { });
    poeMonte(); adianta(6); T.tenta('mesa.musica', () => T.Som.musica('partida-' + o.outro.povo, 1.5));
    const fim = new Promise(ok => { M.aoFim = ok; }); corre(vez).catch(e => T.erro('mesa.partida', e)); return fim;
  };
  // as pinturas das próximas de cada monte vêm antes de serem precisas: ninguém compra uma tábua nua
  const adianta = n => T.tenta('mesa.adianta', () => T.Tabuleta.prepara([].concat(...M.s.lados.map(l => l.monte.slice(0, n))), []).catch(() => { }));
  const conta = f => M.conta(R().fitaDe ? R().fitaDe(f, 0) : f);
  Me.toca = f => M.conta(f);

  const corre = async vez => {
    const s = M.s, ja = l => M.lances.some(x => x[0] === 'troca' && x[1] === l);
    if (M.voltou) await M.repoe(); else { const f = R().comeca(s); M.historia.push(f); M.guardaMesa(); await conta(f); if (M.roteiro && M.roteiro.comeco) await M.roteiro.comeco(ctx()); }
    if (!(M.roteiro && M.roteiro.semTroca) && s.r === 1 && !ja(0) && !s.lados[0].escolha) await trocas(ja(1));
    while (!s.fim) { await rodada(vez); if (vez !== M.vez) return; }
    acaba();
  };
  const acaba = () => { const r = M.acabouRegra || M.resultado(); if (!M.roteiro) guarda({ dia: new Date().toDateString() }); T.diz('mesa.fim', r); const g = M.aoFim; M.aoFim = null; if (g) g(r); };
  const ctx = () => ({ r: M.rodada, s: M.s, vista: R().vista(M.s, 0), mao: M.mao.map(m => m.id) });

  // até duas de volta ao monte, antes da primeira
  const trocas = async jaDela => {
    const s = M.s; if (!jaDela) T.tenta('mesa.trocaIA', () => {
        const v = R().vista(s, 1); const ids = T.IA && T.IA.troca ? T.IA.troca(v, ia()) : s.lados[1].mao.filter(id => { const c = T.CARTAS[id]; return c.f <= 1 && !c.p;
            }).slice(0, 2); M.trocaDela = M.lance('troca', 1, ids || []); });
    M.olho('escolha', .6); M.fase = 'troca'; M.raiz.classList.add('trocando'); M.dizMao(); const marcadas = () => M.mao.filter(m => m.marcada); const e = M.el.acao;
    const diz = () => { const n = marcadas().length; e.innerHTML = `<p><b>A sua mão.</b> Toque em até duas para trocar.</p><div class="mz-botoes"><button class="botao ouro ` +
      `mz-pronto">${n ? `Trocar ${n === 1 ? 'uma' : 'as duas'}` : 'Ficar com estas'}</button></div>`; }; diz(); e.classList.add('viva');
    M.marca = m => { if (!m) return; if (!m.marcada && marcadas().length >= 2) { M.nega('Só duas podem voltar ao monte', m); return; } m.marcada = !m.marcada;
      M.som(m.marcada ? 'pega' : 'larga'); if (m.p.t.escurece) m.p.t.escurece(m.marcada ? .45 : 0); diz(); }; T.diz('mesa.vez', { fase: 'troca' });
    await new Promise(ok => { M.prontoTroca = () => { M.prontoTroca = null; ok(); }; }); e.classList.remove('viva'); M.raiz.classList.remove('trocando'); M.fase = 'mostra';
    const ids = marcadas().map(m => m.id); M.mao.forEach(m => { m.marcada = false; if (m.p.t.escurece) m.p.t.escurece(0); }); M.arruma(); M.som('botao');
    const f = M.lance('troca', 0, ids); if (ids.length) await conta(f); if (M.trocaDela) { await conta(M.trocaDela); M.trocaDela = null; }
  };

  const ia = () => ({ forca: M.forcaIA, jeito: M.jeito, acaso: new T.Acaso(T.mistura(T.semente(M.s.semente || 1), 4409 + M.lances.length * 131)) });   // (a sorte dele é a do lance: a mesa retomada pensa igual)
  const escolhaDela = () => {
    const s = M.s, v = R().vista(s, 1); let e = M.roteiro && M.roteiro.outro ? T.tenta('mesa.roteiro', () => M.roteiro.outro(v)) : null;
    if (typeof e === 'string') e = { id: e }; if (!e && T.IA && T.IA.escolhe) e = T.tenta('mesa.ia', () => T.IA.escolhe(v, ia()));
    if (!e || R().pode(s, 1, e) !== true) { const m = s.lados[1].mao.slice().sort((a, b) => T.CARTAS[b].f - T.CARTAS[a].f);
      e = [{ id: e && e.id }, { id: m[Math.min(m.length - 1, M.acaso.inteiro(3))] }, { id: m[0] }].find(x => x.id && R().pode(s, 1, x) === true); } return e;
  };

  // uma rodada: o que ele faz antes, as duas escolhas (cada um no seu tempo), o virar
  const rodada = async vez => {
    const s = M.s; M.jogando = 0; M.revelada = null; adianta(3); if (s.r === 7) M.reage('ultima', .8);
    // (a mesa retomada pode ter uma pergunta no ar, ou uma tabuleta já no altar)
    const eu = s.lados[0], ele = s.lados[1], livre = !eu.escolha && !ele.escolha; if (s.pede && !await responde(s.pede.lado, vez)) return; if (eu.ve && ele.escolha) M.revelada = ele.escolha.id;
    // o dobro dele
    if (livre && R().podeDobrar(s, 1) === true && T.IA && T.IA.dobra && !(M.roteiro && M.roteiro.semDobrar) && T.tenta('mesa.ia', () => T.IA.dobra(R().vista(s, 1), ia()))) {
      await pensa(1.1); await conta(M.lance('dobra', 1)); if (!await responde(1, vez)) return; }
    // o milagre dele que vem antes da escolha
    const mb = R().MILAGRES[s.lados[1].mil];
    if (livre && mb && mb.quando === 'antes' && T.IA && T.IA.antes && R().podeMilagre(s, 1) === true && !(M.roteiro && M.roteiro.semMilagre)) {
      const q = T.tenta('mesa.ia', () => T.IA.antes(R().vista(s, 1), ia()));
      if (q) { await pensa(1); if (vez !== M.vez) return; await conta(M.lance('milagre', 1, q.alvo)); }
    }
    M.dizMilagre(); M.dizNo(); M.frase(''); const minha = new Promise(ok => { M.escolhi = ok; }); let dela;
    const eleJa = !ele.ve || !!eu.escolha; if (eleJa && !ele.escolha) dela = eleEscolhe(vez, 1.1 + 2.1 * M.acaso.um()); if (eu.ve) { M.fase = 'mostra'; await dela; } if (vez !== M.vez) return;
    if (!eu.escolha) { await minhaVez(); await minha; } if (vez !== M.vez) return; if (!ele.escolha && !eleJa) dela = eleEscolhe(vez, .9);
    if (!ele.escolha) { M.el.prazo.classList.add('viva'); } await dela; M.el.prazo.classList.remove('viva'); while (s.pede) await M.dorme(.1); if (vez !== M.vez) return;
    await M.dorme(.25); if (M.maoDela) M.escondeDela(); const f = M.lance('revela', 0); M.venci = s.lados[0].ven; await conta(f); T.tenta('mesa.confere', confere);
  };
  const pensa = async seg => { const r = M.el.rosto; r.classList.add('pensa'); M.el.prazo.classList.add('viva'); await M.dorme(seg); r.classList.remove('pensa');
    M.el.prazo.classList.remove('viva'); };
  const eleEscolhe = async (vez, seg) => { const s = M.s; if (M.acaso.um() < .22) M.reage('pensa', 1); await pensa(seg * .8);
    // (espera a pergunta aberta e o milagre que se conta; uma coisa que ficou ocupada por engano não prende a mesa para sempre)
    for (let t = 0; vez === M.vez && (s.pede || M.ocupado); t += .1) { if (s.pede) t = 0; if (t > 14) { T.erro('mesa.espera', 'a mesa ficou ocupada'); M.ocupado = 0; } await M.dorme(.1); }
    if (vez !== M.vez || s.fim) return; const e = escolhaDela();
    if (!e) { T.erro('mesa.ia', 'sem escolha'); return; } for (const p of R().fitaDe(M.lance('escolhe', 1, e), 0)) if (M.passos[p.e]) await M.passos[p.e](p); };

  // quem está a aprender junta chamas e esquece-se delas: o Velho lembra, uma vez por partida, até à terceira vitória
  const lembraFogo = () => { const g = T.Guarda && T.Guarda.g; if (M.roteiro || M.lembrou || !g || (g.contas.vitorias || 0) >= 3 || M.semFogo < 2 || M.chamas[0] < 3 || !M.mao.some(m => R().pode(M.s, 0, { id: m.id, acesa: true }) === true)) return;
    M.lembrou = 1; Me.conselho('O braseiro está cheio. Acenda uma: ela vale mais.', { alvo: 'braseiro', botao: null, toque: 1 }); M.dorme(4.2).then(() => Me.calaConselho()); };

  // ------------------------------ já se sabe quem ganha ------------------------------
  // (nem dobrando tudo o que falta a conta muda: quem quiser vai direto ao fim, e a regra joga o resto)
  M.decidida = () => { const [a, b] = M.glorias, resto = M.caminho.slice(M.rodada).reduce((s, o) => s + o.vale, 0); return !M.roteiro && M.rodada >= 4 && Math.abs(a - b) > M.FOLGA(M.vale) + resto * 2; };
  M.verFim = async () => {
    if (M.fase !== 'escolha' || !M.decidida() || M.perguntando) return; const s = M.s, vez = ++M.vez; M.fase = 'mostra'; M.ocupado = 0; M.el.prazo.classList.remove('viva'); M.convida(''); M.som('botao'); let f = [], v;
    for (let n = 0; !s.fim && n < 60; n++) { if (s.pede) { f = M.lance('responde', 1 - s.pede.lado, true); continue; } if ((v = R().vez(s)).length) { const l = v[0], o = { forca: l ? M.forcaIA : 3, jeito: M.jeito, acaso: new T.Acaso(T.mistura(T.semente(s.semente || 1), 7717 + M.lances.length)) };
        f = M.lance('escolhe', l, T.IA.escolhe(R().vista(s, l), o)); } else f = M.lance('revela', 0); }
    const b = R().livro(M.historia, s); Object.assign(M, { glorias: s.lados.map(l => l.gloria), ganhas: b.ganhas.map(l => l.map(o => o.k)), maior: b.maior.slice(), decidiu: b.decidiu, melhor: b.melhor });
    for (const i of [0, 1]) { M.dizGloria(i, M.glorias[i]); M.dizGanhos(i); } for (const i of [0, 1]) { const q = M.duelo[i]; M.duelo[i] = null; if (q) q.tira(.3); } if (M.sel) M.escolheSel(null);
    await conta(f.filter(p => p.e === 'fim')); if (vez === M.vez) acaba();
  };

  const minhaVez = async () => {
    M.fase = 'escolha'; M.jogando = 0; M.olho('escolha', .6); M.convida(M.rodada === 1 ? 'Escolha uma tabuleta' : 'A sua vez'); M.arruma(); M.dizMao(); M.dizMilagre();
    M.dizNo(); M.dizPainel(); M.som('sua-vez', { vol: .6 }); M.tVez = M.t; M.cobrou = 0;
    M.aoJogar = async ({ j, m }) => { const s = M.s; m.acesa = !!j.acesa; M.jogada0 = m; M.jogadasMinhas.push(m.id); if (j.acesa) M.acesasMinhas++; M.semFogo = j.acesa ? 0 : M.semFogo + 1; M.reserva = j.acesa ? M.custo(m) : 0;
      const vez = M.vez; const f = R().fitaDe(M.lance('escolhe', 0, j), 0); M.convida(''); M.dizNo(); M.dizMilagre();
      for (const p of f) if (M.passos[p.e]) await M.passos[p.e](p); if (vez === M.vez) M.escolhi(); };
    T.tenta('mesa.lembraFogo', lembraFogo); T.diz('mesa.vez', { fase: 'escolha', r: M.rodada }); if (M.roteiro && M.roteiro.vez) T.tenta('mesa.roteiro', () => M.roteiro.vez(ctx()));
  };
  // o que está na tela é o que a regra diz: se não for, conserta e conta como erro
  const confere = () => { const s = M.s, l = s.lados; if (s.fim) return; const a = M.mao.map(m => m.id).sort().join(), b = l[0].mao.slice().sort().join();
    if (a !== b) { T.erro('mesa.confere', 'mão ' + a + ' ≠ ' + b); for (const m of M.mao.slice()) { m.p.tira(0); } M.mao.length = 0;
      for (const id of l[0].mao) M.compraUma(id, 0); } for (const i of [0, 1]) { if (M.glorias[i] !== l[i].gloria) { T.erro('mesa.confere', 'glória ' + i + ' ' +
        '' + M.glorias[i] + ' ≠ ' + l[i].gloria); M.glorias[i] = l[i].gloria; M.dizGloria(i, l[i].gloria); } if (M.chamas[i] !== l[i].chamas) {
          T.erro('mesa.confere', 'chamas ' + i); M.chamas[i] = l[i].chamas; M.dizFogos(i, l[i].chamas); } M.nMonte[i] = l[i].monte.length; M.sub[i] = l[i].sub.slice();
          } if (M.dela.length !== l[1].mao.length) { T.erro('mesa.confere', 'mão dele ' + M.dela.length + ' ≠ ' + l[1].mao.length);
          while (M.dela.length > l[1].mao.length) M.dela.pop().tira(0); while (M.dela.length < l[1].mao.length) M.dela.push(M.deCostas(M.povoOutro)); M.arrumaDela();
          } M.poeSub(0); M.dizMontes(); };
  // quem demora ouve o vinho esfriar (uma vez por rodada, sem pressa nenhuma)
  const vigia = () => { if (M.fase === 'escolha' && !M.cobrou && !M.perguntando && !M.olhando && !M.roteiro && M.t - M.tVez > 28) { M.cobrou = 1; M.reage('demora', .7); } };

  // ------------------------------ o que a tabuleta faz aqui e agora ------------------------------
  // (uma comum sem surpresa, e uma lendária: quem muda de força conforme a outra diz de que depende, nunca um número inventado)
  const NEUTRA = 'romano.pretoriano', NOBRE = T.CARTAS_IDS.find(i => T.CARTAS[i].rar === 'lendaria' && !T.CARTAS[i].p) || 'romano.jupiter';
  // na última rodada, o que só serviria depois não serve
  const DEPOIS = { presagio: 1, estandarte: 1, maldicao: 1, visao: 1, vinho: 1, graca: 1, compra: 1, fio: 1, guia: 1, renasce: 1, chama: 1, furto: 1, devora: 1, aberta: 1 };
  const DEPENDE = { eco: (f, n) => `Aqui, <b>a força da outra mais ${n}</b>.`, matador: (f, n) => `<b>Aqui, força&nbsp;${f}</b>; contra criatura, ${f + n}.`, desafia: (f, n) => `<b>Aqui, força&nbsp;${f}</b>; contra deus, ${f + n}.`,
    usurpa: f => `<b>Aqui, força&nbsp;${f}</b>, mais o que o poder dela der.`, mao: f => `<b>Aqui, força&nbsp;${f}</b>.` };
  M.daVez = (m, acesa) => { const j = { id: m.id, acesa: !!acesa }; if (M.armado) { j.milagre = true; if (M.armado.alvo) j.alvo = M.armado.alvo; } return j; };
  M.preve = (j, contra) => T.tenta('mesa.previsao', () => R().previsao(M.s, 0, j, contra || NEUTRA));
  // o que acender muda, dito no botão: { f: a força com a chama, sem: sem ela, vira: acesa ela leva e apagada não }
  M.comAChama = m => { const c = T.CARTAS[m.id]; if (!c || !c.ac || c.p === 'eco' || c.p === 'troca' || (M.armado && M.armado.alvo === m.id)) return null; const contra = M.revelada, a = M.preve(M.daVez(m, false), contra), b = M.preve(M.daVez(m, true), contra);
    return a && b ? { f: b.f[0], sem: a.f[0], vira: !!contra && a.vence !== 0 && b.vence === 0 } : null; };
  M.textoAqui = (id, acesa, ouro) => {
    const s = M.s, c = T.CARTAS[id], P = R().PODERES, seco = r => r.replace(/\.$/, ''); const of = M.of.length ? M.of[M.of.length - 1].chave : null;
    const x = c.p ? P[c.p] : null; let t = '';
    if (M.armado && M.armado.alvo === id) return 'Esta vai ao fogo, e a outra ganha a força. Toque nela para tirá-la de lá.';
    const fim = s.r === R().RODADAS;
    if (of === 'mascara') return `Com a <b>Máscara</b> no altar, só a força vale: <b>${R().forcaDe(s, 0, id)}</b>.`;
    t = x && fim && DEPOIS[c.p] ? `É a última: aqui <b class="mz-poder">${esc(M.nomePoder(c.p, c.n))}</b> não serve.` : x ? `<b class="mz-poder">${esc(M.nomePoder(c.p, c.n))}:</b> ${esc(seco(R().texto(id)).replace(/^./, q => q.toLowerCase()))}.` : 'Sem poder: só a força.';
    if (acesa) { const a = R().acesa ? R().acesa(id) : null;
      if (a && fim && DEPOIS[a.p] && R()._acesa[id].every(q => DEPOIS[q[0]])) t += ' <b class="mz-acesa">Acesa:</b> também não serve mais.'; else t += ` <b class="mz-acesa">Acesa:</b> ${esc(((a && a.texto) || R().texto(id, { acesa: 1 })).replace(/^./, q => q.toLowerCase()))}`; }
    // a conta de verdade: contra a que já se viu, ou contra uma qualquer sem poder
    const j = { id, acesa: !!acesa }; if (M.armado) { j.milagre = true; if (M.armado.alvo) j.alvo = M.armado.alvo; } const contra = M.revelada;
    const pv = M.preve(j, contra);
    if (pv && contra) {
      // vê-se quem é, não se ela veio acesa: se ele tem chama para isso, diz-se a conta dos dois jeitos
      const dele = R().vista(s, 0).outro, ac = T.CARTAS[contra].ac, pode = ac && !dele.seco && T.tenta('mesa.custo', () => R().custo(s, 1, contra)) <= dele.chamas, pa = pode ? M.preve(j, { id: contra, acesa: true }) : null;
      const diz = v => (v === 0 ? 'você leva' : v === 1 ? 'você perde' : 'empate'), n = esc(T.CARTAS[contra].nome); t += ` <b>Contra ${n}: ${pv.f[0]} a ${pv.f[1]}, ${diz(pv.vence)}${pa && pa.vence === pv.vence ? ', mesmo se ela veio acesa' : ''}.</b>`;
      if (pa && pa.vence !== pv.vence) t += ` Se ela veio acesa, ${pa.f[0]} a ${pa.f[1]}: ${diz(pa.vence)}.`; }
    else if (pv && c.p === 'troca' && of !== 'mascara') t += ` <b>Aqui, a outra fica com ${pv.f[1]}</b>, e você com a força dela.`;
    else if (pv && c.p === 'avesso') { const q = M.preve(j, NOBRE); t += q && q.f[0] !== pv.f[0] ? ` <b>Aqui, força&nbsp;${Math.max(q.f[0], pv.f[0])}</b> se for a menos rara; senão, ${Math.min(q.f[0], pv.f[0])}.` : ` <b>Aqui, força&nbsp;${pv.f[0]}</b>.`; }
    else if (pv && DEPENDE[c.p]) t += ' ' + DEPENDE[c.p](pv.f[0], c.n | 0);
    else if (pv) { const f = pv.f[0], n = c.f + (ouro ? 1 : 0); const o = R().OFERENDAS[of] || {};
      t += f === n ? ` <b>Força&nbsp;${f}</b>${of === 'espelho' ? ' (hoje vence a mais fraca)' : ''}.` :
        ` <b>Aqui, força&nbsp;${f}</b>${o.tipo && o.tipo === c.tipo ? ' (com ' + esc(o.nome.replace(/^(O|A) /, q => q.toLowerCase()).replace(/^(?!o |a )/, '')) + ')' : ''}.`; } return t;
  };

  // ------------------------------ a tabuleta à cara ------------------------------
  M.olhaPerto = (id, m) => {
    if (!id || M.olhando) return; const c = T.CARTAS[id]; if (!c) return; if (M.el.acao && M.fase === 'escolha') M.el.acao.classList.remove('viva'); const L = M.L.olha;
    let p = m && m.p, minha = !!p; if (!p) { p = M.nova(id, { ouro: m && m.ouro }); p.vai({ tela: { x: L.x, y: M.L.H * .9, w: M.L.carta, ry: 1.2, prof: M.PROF - .9 } }, { ja: 1 }); }
    M.olhando = { p, m, minha, ry: 0, rx: 0, antes: M.sel, t: M.t }; M.sel = M.fase === 'escolha' && minha ? m : M.sel; p.mola = 10;
    p.vai({ tela: { x: L.x, y: L.y, w: L.w, prof: M.PROF - .95 } }); const o = M.olhando;
    p.extra = a => { if (!(M.dedo && M.dedo.olha)) { const k = Math.round(o.ry / Math.PI) * Math.PI; o.ry += (k - o.ry) * .1; o.rx += (0 - o.rx) * .1; } return {
        ry: a.ry + o.ry + Math.sin(M.t * .9) * .13, rx: a.rx + o.rx + Math.cos(M.t * .7) * .05 }; }; if (p.t.perto) p.t.perto(1);
    if (!M.sombraOlha) { M.sombraOlha = new THREE.Mesh(new THREE.PlaneGeometry(1, 1),
        new THREE.MeshBasicMaterial({ color: 0x050201, transparent: true, opacity: 0, depthWrite: false, fog: false })); M.sombraOlha.renderOrder = 8;
        const d = M.PROF - .58; M.sombraOlha.position.z = -d; T.Cena.camera.add(M.sombraOlha); } { const e = T.Cena.camera.projectionMatrix.elements, d = M.PROF - .58;
        M.sombraOlha.scale.set(2.4 * d / e[0], 2.4 * d / e[5], 1); M.sombraOlha.visible = true; const de = M.sombraOlha.material.opacity;
        M.anda(.25, k => { if (M.sombraOlha) M.sombraOlha.material.opacity = de + (.8 - de) * k; }, null, true); }
    M.raiz.classList.add('olhando'); M.som('olha'); const e = M.el.olha, a = R().acesa ? R().acesa(id) : null, tipo = (R().TIPO_NOME || {})[c.tipo] || c.tipo,
      rar = (R().RAR_NOME || {})[c.rar] || c.rar;
      const ds = R().destinosDe ? R().destinosDe(id) : [], vistos = ds.filter(d => M.vistos.has(d.k) || M.destinos.includes(d.k)), falta = ds.length - vistos.length;
      const cs = R().conjuntosDe ? R().conjuntosDe(id) : [];
    e.innerHTML = `<button class="mz-fechaolha" aria-label="Fechar">${M.fig.fecha}</button><h3>${esc(c.nome)}</h3><p ` +
      `class="tipo">${esc(tipo.charAt(0).toUpperCase() + tipo.slice(1))} · ${esc(rar)} · ${esc(T.POVOS[c.povo].de)} · força ${c.f + (m && m.ouro ? 1 : 0)}</p><p ` +
        `class="faz"><b>${c.p ? esc(M.nomePoder(c.p, c.n)) + ':' : 'Sem poder:'}</b> ${esc(c.p ? R().texto(id).replace(/^./, q => q.toLowerCase()) : 'só a força.')}</p>` +
      (a ? `<p class="faz acesa"><b>Acesa ${M.fig.chama}${a.chamas}${a.nome ? ', ' + esc(a.nome) : ''}:</b> ${esc(a.texto.replace(/^./, q => q.toLowerCase()))}</p>` : '') +
        `<p class="mito">${esc(c.mito)}</p>` + (vistos.length ? vistos.map(d => `<p class="destinos"><b>${esc(d.nome)}.</b> ${esc(d.linha)}</p>`).join('') : '') +
          (falta ? `<p class="destinos">${falta === 1 ? 'Há um encontro na história dela que você ainda não viu.' : `Há ${falta} encontros na história dela que você ainda ` +
            `não viu.`}</p>` : '') + cs.map(k => `<p class="destinos"><b>${esc(k.nome)}:</b> ${k.ids.map(q => esc(T.CARTAS[q].nome)).join(', ')} na mesma partida dão ` +
              `+${R().CONJUNTO_PONTOS} de glória.</p>`).join('');
    e.scrollTop = 0; e.classList.add('viva'); M.dizPainel(); T.diz('mesa.olha', id);
  };
  M.fechaOlha = () => { const o = M.olhando; if (!o) return; M.olhando = null; M.dedo = null; M.raiz.classList.remove('olhando'); M.el.olha.classList.remove('viva');
    M.som('larga'); const s = M.sombraOlha, de = s.material.opacity;
    M.anda(.2, k => { if (M.olhando || !M.sombraOlha) return; s.material.opacity = de * (1 - k); if (k >= 1) s.visible = false; }, null, true); o.p.extra = null;
    if (o.p.t.perto) o.p.t.perto(0); if (o.minha && M.mao.includes(o.m)) { M.arruma(); M.dizPainel(); } else if (o.minha) { } else {
      o.p.vai({ tela: Object.assign({}, o.p.alvo.tela, { y: M.L.H * 1.4 }) }, {}); M.anda(.35, null, null, true).then(() => o.p.tira(0)); } };

  // ------------------------------ o milagre ------------------------------
  M.dizMilagre = () => { const e = M.el.milagre; if (!e || !M.s) return; const m = R().MILAGRES[M.mil] || {};
    const fora = M.s.sem && M.s.sem.milagre || M.roteiro && M.roteiro.semMilagre; e.style.display = fora ? 'none' : ''; e.classList.toggle('gasto', !!M.usouMilagre);
    e.classList.toggle('armado', !!M.armado); e.classList.toggle('pode', M.fase === 'escolha' && !M.armado && R().podeMilagre(M.s, 0) === true);
    e.setAttribute('aria-label', `O seu milagre: ${m.nome}. ${m.texto || ''}${M.armado ? ' Está armado.' : ''}`); };
  // a fita «Ao fogo» em cima da que se deu. Só se vê: o toque é o da tabuleta por baixo, que a tira de lá — larga como era, a fita da ponta comia o toque da vizinha
  M.dizFogoAlvo = () => { let e = M.el.fogoAlvo; const m = M.armado && M.armado.alvo ? M.naMao(M.armado.alvo) : null; if (!m) { if (e) e.remove(); M.el.fogoAlvo = null; return; }
    if (!e) { e = M.el.fogoAlvo = document.createElement('button'); e.className = 'mz mz-aofogo'; e.innerHTML = `<span class="fita">${M.fig.chama}Ao fogo</span><small>tirar</small>`; M.raiz.appendChild(e); }
    const p = m.p.px(); e.style.left = Math.min(M.L.W - 44, Math.max(44, p.x)) + 'px'; e.style.top = p.y + 'px'; };
  const faces = async (e, ids, w) => { for (const id of ids) {
      const b = e.querySelector(`[data-id="${CSS.escape(id)}"]`) || e.querySelector(`[data-ver="${CSS.escape(id)}"]`); if (!b || b.querySelector('canvas')) continue;
      const c = await T.tenta('mesa.face', () => (T.TelasArte && T.TelasArte.face ? T.TelasArte : T.Tabuleta).face(id, w || 220, {})); if (c) { const d = document.createElement('canvas'); d.width = c.width; d.height = c.height;
        d.getContext('2d').drawImage(c, 0, 0); b.innerHTML = ''; b.appendChild(d); } } };
  const listaHtml = (ids, attr) => `<div class="mz-lista">${ids.map(id => `<button ${attr}="${esc(id)}" aria-label="${esc(T.CARTAS[id].nome)}"><span>${esc(T.CARTAS[id].nome)}</span></button>`).join('')}</div>`;
  M.apertaMilagre = async () => {
    const m = R().MILAGRES[M.mil]; if (!m || !M.s) return;
    if (M.armado) { const a = M.naMao(M.armado.alvo); M.armado = null; M.dizFogoAlvo(); if (a) { a.marcada = false; if (a.p.t.escurece) a.p.t.escurece(0); if (a.p.t.brilho) a.p.t.brilho(0); } M.som('larga'); M.convite = 'A sua vez'; M.convida(); M.dizMilagre();
      M.dizPainel(); M.arruma(); return; } if (M.cancelaAlvo) return M.cancelaAlvo();
    const pode = M.fase === 'escolha' ? R().podeMilagre(M.s, 0) : 'Espere a sua vez.';
    const q = { titulo: m.nome, texto: m.texto.charAt(0).toUpperCase() + m.texto.slice(1), fecha: 'nao' }; M.som('pega');
    if (pode !== true) { await M.pergunta(Object.assign(q, { html: `<p>${esc(pode)}</p>`, opcoes: [{ id: 'nao', nome: 'Está bem', cls: 'menor' }] })); return; }
    if (m.alvo === 'sub') { const ids = M.s.lados[0].sub.slice();
      const id = await M.pergunta(Object.assign(q, { cls: 'largo', html: listaHtml(ids, 'data-id'), opcoes: [{ id: 'nao', nome: 'Guardar para ' +
        'depois', cls: 'menor' }], monta: e => faces(e, ids) })); if (id && id !== 'nao') await faz(id); return; }
    const r = await M.pergunta(Object.assign(q, { opcoes: [{ id: 'sim', nome: m.quando === 'antes' ? 'Usar agora' : 'Usar nesta ' +
      'rodada', cls: 'ouro' }, { id: 'nao', nome: 'Guardar para depois', cls: 'menor' }] })); if (r !== 'sim' || M.fase !== 'escolha') return; if (m.quando === 'antes') return faz();
    if (m.alvo === 'mao') { const antes = M.sel; M.sel = null; M.fase = 'alvo'; M.arruma(); M.dizPainel(); M.convite = 'Qual das suas vai ao fogo?'; M.convida();
      const sai = () => { M.aoAlvo = M.cancelaAlvo = null; M.fase = 'escolha'; M.convite = M.armado ? `Agora, a que vai ao altar: ela ganha +${M.forcaReal(0, M.armado.alvo)}` : 'A sua vez'; M.arruma(); M.dizMilagre(); M.dizPainel();
        M.convida(); }; M.cancelaAlvo = () => { sai(); if (antes && M.mao.includes(antes)) M.escolheSel(antes); };
        M.aoAlvo = x => { M.armado = { alvo: x.id }; x.marcada = true; if (x.p.t.escurece) x.p.t.escurece(.45); if (x.p.t.brilho) x.p.t.brilho(.35); M.som('acende'); sai(); M.dizFogoAlvo(); }; return; }
    M.armado = {}; M.som('milagre-arma'); M.efeito('milagre-arma', { para: M.pontoTela(...M.lugarDe('milagre'), 3), povo: M.mil }); M.dizMilagre(); M.dizPainel();
    async function faz(alvo) { M.ocupado = 1; M.fase = 'mostra'; const f = M.lance('milagre', 0, alvo);
      try { await conta(f); } finally { M.ocupado = 0; } if (M.jogando) return; if (M.s.lados[0].ve && !M.s.lados[1].escolha) { M.convida('Espere: ele mostra ' +
        'primeiro'); while (!M.s.lados[1].escolha) await M.dorme(.1); await M.dorme(1.6); } await minhaVez(); }
  };

  // ------------------------------ o dobro ------------------------------
  M.dizNo = () => { const e = M.el.no; if (!e || !M.s) return;
    const pode = R().podeDobrar(M.s, 0), ha = !(M.s.sem && M.s.sem.dobra) && !(M.roteiro && M.roteiro.semDobrar) && M.s.r >= 3;
    e.classList.toggle('viva', ha || M.aposta > 1); e.classList.toggle('gasto', pode !== true); e.querySelector('b').textContent = '×' + M.aposta;
    e.setAttribute('aria-label', 'O nó do prêmio. Está em ×' + M.aposta); };
  // o que o nó muda, com os números desta mesa (o.premio: { po, contas }, o de uma vitória sem nó)
  M.premioDoNo = n => { const p = M.premio; return p ? `Se você vencer: ${p.po * n} de pó e ${p.contas * n} contas, em vez de ${p.po * n / 2} e ${p.contas * n / 2}. Se perder, não perde nada do que é seu.` : `O prêmio desta mesa passa a ×${n}.`; };
  M.apertaNo = async () => {
    const pode = M.fase === 'escolha' ? R().podeDobrar(M.s, 0) : 'Espere a sua vez.'; const q = { titulo: 'Puxar o nó?', texto: `${M.premioDoNo(M.aposta * 2)} ${M.nomeOutro} aceita, ou entrega a partida.`, fecha: 'nao' };
    if (pode !== true) { await M.pergunta(Object.assign(q, {
            titulo: `O nó está em ×${M.aposta}`, texto: `${M.aposta > 1 ? `Quem vencer leva o prêmio ${M.aposta} vezes. ` : ''}${pode}`, opcoes: [{ id: 'nao', nome: 'Está bem', cls: 'menor' }] })); return; } M.som('pega');
    if (await M.pergunta(Object.assign(q, { opcoes: [{ id: 'sim', nome: 'Puxar o nó', cls: 'cera' }, { id: 'nao', nome: 'Deixar como está', cls: 'menor' }] })) !== 'sim' ||
      R().podeDobrar(M.s, 0) !== true || M.fase !== 'escolha') return; const vez = M.vez, s = M.s; M.fase = 'mostra'; await conta(M.lance('dobra', 0)); if (!await responde(0, vez)) return; await minhaVez();
  };
  // a resposta de quem ouviu o dobro (lado: quem pediu) → a partida segue?
  const responde = async (lado, vez) => { const s = M.s; let ok;
    if (lado === 1) { M.fase = 'mostra'; ok = await respondo(vez); } else { M.ocupado = 1; ok = T.IA && T.IA.aceita ? !!T.tenta('mesa.ia', () => T.IA.aceita(R().vista(s, 1), ia())) : true; await pensa(1.6); }
    if (vez !== M.vez) return false; const f = M.lance('responde', 1 - lado, ok); await conta(f); M.ocupado = 0; if (vez !== M.vez) return false; if (s.fim) { if (lado === 0) encerra(); return false; } return true; };
  // (fechar a folha não é aceitar: só «Aceito» aceita, e entregar pergunta de novo, como na pausa)
  const respondo = async vez => { if (M.olhando) M.fechaOlha(); while (vez === M.vez) { const r = await M.pergunta({ titulo: `${M.nomeOutro} puxou o nó`, texto: `${M.premioDoNo(M.s.aposta * 2)} Se não aceitar, a partida acaba aqui e ${M.nomeOutro} vence.`, opcoes: [{ id: 'sim', nome: 'Aceito', cls: 'ouro' }, { id: 'nao', nome: 'Entrego a partida', cls: 'cera' }] });
      if (r === 'sim') return true; if (r === 'nao' && await entrega()) return false; } return false; };
  const entrega = async () => await M.pergunta({ titulo: 'Entregar a partida?', texto: `${M.nomeOutro} vence, e esta partida acaba aqui.`,
    opcoes: [{ id: 'nao', nome: 'Continuar jogando', cls: 'ouro' }, { id: 'sim', nome: 'Entregar', cls: 'cera' }], fecha: 'nao' }) === 'sim';
  // a partida acabou fora da hora: o que estava à espera não volta
  const encerra = () => { if (M.aoFim) acaba(); };

  // ------------------------------ as outras perguntas ------------------------------
  M.contaOferenda = i => { const o = M.caminho[i]; if (!o) return;
    const visto = o.chave && (i + 1 <= M.rodada + 2 || M.tudoVisto), n = visto ? R().oferenda(o.chave) : null, falta = i + 1 - M.rodada;
    const quando = falta === 0 ? 'Está no altar agora.' : falta < 0 ? (o.dono === 0 ? 'Você a levou.' : o.dono === 1 ? `${M.nomeOutro} a levou.` : '') : falta === 1 ?
      'É a próxima.' : `Desce daqui a ${falta} rodadas.`; M.som('passa'); const u = M.iconeOf(o.chave);
      return M.pergunta({ titulo: n ? n.nome : 'Debaixo do pano', texto: (n ? n.texto + ' ' : 'Só se vê o valor. ') + `Vale ${o.vale} de glória. ${quando}`,
          html: n && u ? `<img src="${u}" alt="" style="width:110px;height:110px;margin:10px auto 0;filter:drop-shadow(0 6px 8px rgba(60,30,8,.5))">` : '',
            opcoes: [{ id: 'ok', nome: 'Está bem', cls: 'menor' }], fecha: 'ok' }); };
  const abreLista = async (titulo, texto, ids) => {
    M.som('passa'); await M.pergunta({ titulo, texto, cls: 'largo', html: listaHtml(ids, 'data-ver'), opcoes: [{ id: 'ok', nome: 'Fechar', cls: 'menor' }], fecha: 'ok',
        monta: (e, sai) => { faces(e, ids); e.querySelectorAll('[data-ver]').forEach(b => b.addEventListener('click', ev => { ev.stopPropagation(); sai('ok');
                M.olhaPerto(b.dataset.ver); })); } }); };
  M.abreMonte = () => { const v = R().vista(M.s, 0).eu.monte || [];
    return abreLista('O seu monte', v.length ? `Faltam estas ${v.length}. A ordem, ninguém sabe.` : 'Acabou: não há mais o que comprar.', v); };
  M.abreSub = () => { const v = M.sub[0].slice().reverse(); if (v.length) return abreLista('O seu submundo', 'As que já foram à mesa. A última, primeiro.', v); };
  M.abreDela = () => { if (M.maoDela) return abreLista('A mão de ' + M.nomeOutro, 'Uma destas vem ao altar.', M.maoDela); };
  M.cutuca = () => M.reage('cutuca', 1);
  // a pausa: o ritmo, o som, entregar (que pergunta uma vez)
  M.pausa = async () => {
    if (M.perguntando || !M.s || M.acabou) return; const a = lembra();
    const v = Object.assign({ musica: .7, efeitos: 1 }, T.Guarda && T.Guarda.ajustes || {}, a.volume || {}); M.som('botao'); const vez = M.vez; M.parada = 1;   // (a pausa segura a mesa: o espetáculo e a vez dele param onde estão)
    const r = await M.pergunta({ titulo: 'Pausa', fecha: 'volta', html: `<div class="mz-ajuste"><span>Contar mais depressa</span><button class="mz-chave" role="switch" ` +
      `data-chave="ligeiro" aria-checked="${!!a.ligeiro}" aria-label="Contar mais depressa"></button></div><label class="mz-ajuste"><span>Música</span><input type="range" ` +
        `min="0" max="1" step=".05" value="${v.musica}" data-vol="musica"></label><label class="mz-ajuste"><span>Sons</span><input type="range" min="0" max="1" step=".05" ` +
          `value="${v.efeitos}" data-vol="efeitos"></label>`, opcoes: [{ id: 'volta', nome: 'Voltar à mesa', cls: 'ouro' }].concat(M.aoLance && M.aoFim && !M.s.fim ? [{ id: 'guarda', nome: 'Sair e guardar a mesa', cls: 'menor' }] : [],
        M.s.fim ? [] : [{ id: 'entrega', nome: 'Entregar a partida', cls: 'menor cera' }]),
      monta: e => { e.querySelectorAll('[data-chave]').forEach(b => {
            b.onclick = ev => { ev.stopPropagation(); const n = b.getAttribute('aria-checked') !== 'true'; b.setAttribute('aria-checked', n); Me.ajusta({ ligeiro: n }); };
            }); e.querySelectorAll('[data-vol]').forEach(i => {
              i.oninput = () => { v[i.dataset.vol] = +i.value; T.tenta('mesa.volume', () => T.Som.volume({ [i.dataset.vol]: +i.value }));
                guarda({ volume: { musica: v.musica, efeitos: v.efeitos } }); T.diz('mesa.volume', { musica: v.musica, efeitos: v.efeitos }); }; }); } });
    if (vez !== M.vez) return; if (r === 'guarda') { M.guardaMesa(); const f = M.aoFim; M.aoFim = null; M.vez++; if (f) f({ guardada: 1 }); return; }
    const sai = r === 'entrega' && await entrega(); if (vez !== M.vez) return; M.parada = 0; if (sai) Me.desiste();
  };
  Me.segura = x => { M.parada = x ? 1 : 0; if (M.raiz) M.raiz.inert = !!x; };
  Me.desiste = async () => { if (!M.vivo || !M.s || M.s.fim || !M.aoFim) return; M.vez++; if (M.olhando) M.fechaOlha(); M.fase = 'fora'; M.sel = null; M.dizPainel(); M.arruma();
    for (const l of [0, 1]) M.placa(l, null); M.fitas0(); M.el.acao.classList.remove('viva'); M.el.prazo.classList.remove('viva'); M.pressa = 1; M.poeTempo();
    for (const p of M.pecas) { p.viagem = null; p.extra = null; } M.parada = 0; M.ocupado = 0; const f = M.lance('desiste', 0); await conta(f); encerra(); };
  Me.pausa = () => M.pausa();
  Me.ajusta = o => { if (o && 'ligeiro' in o) { M.ritmo = o.ligeiro ? 1.75 : 1; guarda({ ligeiro: !!o.ligeiro }); if (M.vivo) M.poeTempo(); } if (o && o.ritmo) {
      M.ritmo = o.ritmo; if (M.vivo) M.poeTempo(); } return lembra(); };

  // ------------------------------ quem ensina: uma frase e o que ela aponta ------------------------------
  // furo: o resto escurece · gesto [de, para]: uma luz mostra o caminho do dedo · botao null: quem fecha é o que se faz (toque: ou um toque em qualquer lugar)
  Me.conselho = (texto, o) => new Promise(ok => {
    o = o || {}; const e = M.el.mestre; if (!e) return ok(); if (e.classList.contains('viva')) Me.calaConselho(); const vez = M.vez;
    const um = n => n === 'sel' ? (M.sel ? daCarta(M.sel) : null) : Me.onde(n), lugar = n => { if (!Array.isArray(n)) return um(n); const l = n.map(um).filter(Boolean); if (!l.length) return null;
      const x = Math.min(...l.map(q => q.x)), y = Math.min(...l.map(q => q.y));
      return { x, y, w: Math.max(...l.map(q => q.x + q.w)) - x, h: Math.max(...l.map(q => q.y + q.h)) - y }; }, a = o.alvo ? lugar(o.alvo) : null; const cima = a ? a.y + a.h / 2 > M.L.y0 + M.L.H * .44 : !o.baixo;
    e.innerHTML = (a ? `<div class="mz-aro ${o.furo ? 'furo' : ''}"></div>` : o.furo && !o.toque ? '<div class="mz-meialuz"></div>' : '') + (o.gesto ? '<div class="mz-dedo"></div>' : '') +
      `<div class="mz-conselho ${cima ? 'cima' : 'baixo'}"><span class="medalhao">${M.rosto('romano', 'velho')}</span><div ` +
        `class="painel"><p>${esc(texto)}</p>${o.botao === null ? '' : `<button class="botao menor ouro">${esc(o.botao || 'Certo')}</button>`}</div></div>`;
    // o aro anda com aquilo que aponta (a tabuleta sobe quando se escolhe)
    const aro = e.querySelector('.mz-aro'), dedo = e.querySelector('.mz-dedo'); let t0 = null;
    const segue = () => { if (Me.calaConselho !== fecha || M.vez !== vez || !M.vivo) return; requestAnimationFrame(segue); if (document.hidden) return; const q = aro && lugar(o.alvo);
      if (q) Object.assign(aro.style, { left: q.x - M.L.x0 - 6 + 'px', top: q.y - M.L.y0 - 6 + 'px', width: q.w + 12 + 'px', height: q.h + 12 + 'px' });
      if (dedo) { const d = lugar(o.gesto[0]), p = lugar(o.gesto[1]); if (!d || !p) return; if (t0 == null) t0 = M.t;
        const k = ((M.t - t0) % 2.1) / 2.1, c = Math.min(1, Math.max(0, (k - .12) / .6)), s = c * c * (3 - 2 * c);
        dedo.style.transform = `translate(${d.x + d.w / 2 + (p.x + p.w / 2 - d.x - d.w / 2) * s - M.L.x0}px, ${d.y + d.h / 2 + (p.y + p.h / 2 - d.y - d.h / 2) * s - M.L.y0}px)`;
          dedo.style.opacity = k < .1 ? k * 10 : k > .8 ? Math.max(0, (1 - k) * 5) : 1; } };
    e.classList.add('viva'); e.classList.toggle('espera', o.botao !== null || !!o.toque); M.som('murmurio');
    const fecha = () => { if (Me.calaConselho !== fecha) return; Me.calaConselho = () => { }; e.classList.remove('viva', 'espera'); e.onclick = null; ok(); }; Me.calaConselho = fecha;
    const b = e.querySelector('button'); if (b) b.onclick = ev => { ev.stopPropagation(); M.som('botao'); fecha(); }; if (o.toque) e.onclick = fecha; segue();
  });
  Me.calaConselho = () => { };

  // ------------------------------ onde está cada coisa (as provas e quem ensina) ------------------------------
  const daCarta = m => { const c = m.p.cur || { x: 0, y: 0, w: 0 }; return { x: c.x - c.w / 2 + M.L.x0, y: c.y - c.w * .7 + M.L.y0, w: c.w, h: c.w * 1.4 }; };
  // numa mão cheia, só o que a vizinha da direita deixa ver: a luz de quem ensina não pega duas
  const aVista = m => { const c = daCarta(m), i = M.mao.indexOf(m), v = m !== M.sel && i >= 0 && M.mao[i + 1]; if (v && v !== M.sel) c.w = Math.max(44, Math.min(c.w, daCarta(v).x - c.x + 4)); return c; };
  Me.onde = nome => {
    if (!M.vivo) return null; if (/^mao(\d+)$/.test(nome)) { const m = M.mao[+RegExp.$1]; return m ? daCarta(m) : null; } if (T.CARTAS[nome]) {
      const m = M.naMao(nome); return m ? aVista(m) : null; } if (nome === 'mao') {
        const L = M.L.mao; return { x: L.x - L.larg / 2 + M.L.x0, y: L.y - L.w * .8 + M.L.y0, w: L.larg, h: L.w * 1.5 }; } if (nome === 'braseiro') {
          const b = M.L.braseiro; return { x: b.x - b.w / 2 + M.L.x0, y: b.y - b.w * .6 + M.L.y0, w: b.w, h: b.w * 1.1 }; } if (nome === 'oferenda') {
            const a = M.L.altar; return { x: a.x - 60 * M.L.u + M.L.x0, y: a.y - 80 * M.L.u + M.L.y0, w: 120 * M.L.u, h: 120 * M.L.u }; }
    const dom = { jogar: '.mz-joga', acender: '.mz-acende', trocar: '.mz-pronto', caminho: '.mz-caminho', altar: '.mz-altar', gloria: '.mz-gloria.eu',
      gloriaDele: '.mz-gloria.outro', chamas: '.mz-fogos.eu', chamasDele: '.mz-outro .mz-fogos', milagre: '.mz-milagre', no: '.mz-no', menu: '.mz-menu', monte: '.mz-monte',
        submundo: '.mz-sub', rosto: '.mz-rosto', painel: '.mz-painel', olha: '.mz-olha', fechar: '.mz-fechaolha' }[nome]; const e = M.raiz.querySelector(dom || nome);
        if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height };
  };
  const centro = r => r && { x: Math.round(r.x + r.w / 2), y: Math.round(r.y + r.h / 2), w: Math.round(r.w), h: Math.round(r.h) };
  Me.prova = {
    onde: n => centro(Me.onde(n)),
    // em que pé estamos: a fase (fora, mostra, troca, escolha, alvo), a mão com o lugar de cada uma, os botões que há agora
    estado: () => ({ vivo: !!M.vivo, fase: M.fase, r: M.rodada, sel: M.sel && M.sel.id, acesa: !!(M.sel && M.sel.acesa), olhando: M.olhando && M.olhando.p.id,
        pergunta: M.perguntando ? [...M.el.pergunta.querySelectorAll('.botao')].map(b => Object.assign({ id: b.dataset.id, nome: b.textContent },
            centro(b.getBoundingClientRect().toJSON ? (r => ({ x: r.left, y: r.top, w: r.width, h: r.height }))(b.getBoundingClientRect()) : null))) : null,
              mao: M.mao.map((m, i) => { const n = M.mao.length, passo = n > 1 && M.mao[i + 1] ? (M.mao[i + 1].p.cur || {}).x - m.p.cur.x : m.p.cur.w,
                  meia = m === M.sel || passo < 1 ? 1e4 : passo; const c = daCarta(m);
                  return { id: m.id, x: Math.round(c.x + Math.min(meia, c.w) / 2), y: Math.round(c.y + c.h * .45), w: Math.round(c.w) }; }),
                    jogar: centro(M.el.painel.classList.contains('viva') ? Me.onde('jogar') : null),
                      acender: centro(M.el.painel.classList.contains('viva') ? Me.onde('acender') : null), trocar: M.fase === 'troca' ? centro(Me.onde('trocar')) : null,
                        altar: { x: Math.round(M.L.altar.x + M.L.x0), y: Math.round(M.L.altar.y + M.L.y0) }, braseiro: {
                          x: Math.round(M.L.braseiro.x + M.L.x0), y: Math.round(M.L.braseiro.y + M.L.y0) }, glorias: M.glorias.slice(), chamas: M.chamas.slice(),
                            fim: M.s && M.s.fim, passo: M.rolo && M.rolo[M.passoN] && M.rolo[M.passoN].e,
                              frase: M.el.frase.classList.contains('viva') ? M.el.frase.textContent : '', semDesenho: M.semDesenho }),
    _: M,
  };
})(window.T = window.T || {});
