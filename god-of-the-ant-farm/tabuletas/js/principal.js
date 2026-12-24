'use strict';
// ============================================================
//  O fio de tudo (T.Principal): abre a página, põe a mesa de pé atrás do
//  nome que se acende, e entrega o passeio ao T.Telas.vive (título → lição →
//  jornada → mesa → prêmio → arca…). O que não é preciso já vem depois, em
//  segundo plano, uma coisa de cada vez.
// ============================================================
(function (T) {
  const P = T.Principal = { pronto: false, t: {} }; const A = window.ABRE || { poe() { }, falta: [] }; const agora = () => performance.now();
  const el = document.getElementById('abertura'), diz = txt => { const p = el && el.querySelector('.fala'); if (p) p.textContent = txt; };
  const prazo = (p, ms) => Promise.race([Promise.resolve(p).catch(e => { T.erro('principal', e); }), T.espera(ms)]);

  // uma peça não chegou (a rede caiu no meio): diz isso e oferece tentar outra vez
  const parou = (txt, botao) => {
    if (!el) return; el.classList.remove('foi'); el.hidden = false; diz(txt); const c = el.querySelector('.carrega'); if (!botao || c.querySelector('button')) return;
    const b = document.createElement('button'); b.textContent = 'Tentar outra vez'; b.onclick = () => location.reload(); c.append(b);
  };

  // ------------------------------ o que vem depois, sem pressa ------------------------------
  // uma coisa de cada vez, e nada enquanto uma partida se arma; a página escondida não pede nada
  const depois = []; let andando = false; const folga = () => new Promise(r => (window.requestIdleCallback ? requestIdleCallback(() => r(), { timeout: 1500 }) : setTimeout(r, 120)));
  P.depois = f => { depois.push(f); if (!andando) anda(); };
  const anda = async () => {
    andando = true; while (depois.length) { await folga(); while (document.hidden || P.ocupado) await T.espera(500); const f = depois.shift(); try { await f(); } catch (e) {
      T.erro('principal.depois', e); } } andando = false;
  };
  const adianta = () => {
    const g = T.Guarda.g, K = T.Colecao, Tb = T.Tabuleta; const cartas = l => { for (let i = 0; i < l.length; i += 2) P.depois(() => Tb.prepara(l.slice(i, i + 2))); };
    P.depois(() => Tb.aquece()); P.depois(() => T.Efeitos.prepara()); P.depois(() => T.Oferendas.prepara()); 
    if (!g.jornada.licao && T.Ensina && T.Ensina.cartas) cartas(T.Ensina.cartas()); else { const b = K.ativo(g); if (b) cartas(b.cartas.slice()); }
    // a escolha do primeiro povo mostra dezoito tabuletas: feitas enquanto se lê a capa e se aprende
    if (!g.jornada.povo) for (const p of K.SEIS) for (const id of K.primeira(p).filter(x => ['unica', 'lendaria'].includes(T.CARTAS[x].rar)).slice(0, 3)) P.depois(() => T.TelasArte.face(id,
      Math.round(112 * Math.min(2, devicePixelRatio || 1))));
  };

  // ------------------------------ começar ------------------------------
  P.comeca = async antes => {
    const S = T.Telas, falta = A.falta.filter(Boolean); if (falta.length || !S || !T.Regra || !T.Guarda) { parou('Uma peça do jogo ficou pelo caminho. A rede piscou?', 1); return; }
    const t0 = agora(); P.t.scripts = Math.round(t0); T.Guarda.abre(); const g = T.Guarda.g; const v = antes && antes.v === 1 ? antes : null;
    A.poe(.60); diz('Arrumando a mesa…');
    let cena = true; try { await T.Cena.abre(document.getElementById('c')); } catch (e) { cena = false; P.semCena = e; }
    A.poe(.70); const letras = document.fonts && document.fonts.load ? prazo(Promise.all([document.fonts.load('700 20px Cinzel'), document.fonts.load('17px Alegreya')]), 2500) : null;
    if (cena) { diz('Chamando os deuses…'); await prazo(T.Cena.lugar(g.jornada.povo || 'romano'), 9000); T.Cena.camara('titulo', 0); T.Cena.liga(); }
    await letras; A.poe(.90); P.t.mesa = Math.round(agora());
    T.ouve('tela', n => { P.ocupado = n === null; });
    if (cena) { const capa = !v || v.tela === 'titulo'; if (capa) { diz('Pondo as tabuletas de pé…'); await prazo(T.Capa.poe(), 4000); } }
    A.poe(1); P.t.capa = Math.round(agora());
    // a página foi trocada por uma versão nova enquanto se jogava: volta-se ao mesmo lugar
    let ini = null; const J = T.Jornada; if (v && v.onde && v.onde.alvo && cena) ini = T.tenta('principal.volta', () => ({ ir: 'mesa', alvo: v.onde.alvo, partida: J.partida(g, v.onde.alvo) })) || null;
    else if (v && ['jornada', 'album', 'baralho', 'livre'].includes(v.tela)) ini = { ir: v.tela };
    if (g.onde) { g.onde = null; T.Guarda.grava(); }
    const joga = cena ? null : async () => { await S.pergunta({ titulo: 'A mesa não abre aqui', texto: 'Este aparelho não consegue desenhar a mesa (falta o WebGL 2). O Álbum e o mapa funcionam.', sim: 'Está bem',
      nao: 'Voltar' }); return null; };
    S.vive({ joga, ensina: cena && T.Ensina ? () => T.Ensina.comeca() : null }, ini).catch(e => T.erro('principal.vive', e));
    P.pronto = T.pronta = true; if (el) { el.classList.add('foi'); setTimeout(() => { el.hidden = true; }, 800); }
    if (cena) adianta();
  };
  // o que se guarda quando a página é trocada
  P.estado = () => ({ v: 1, tela: T.Telas && T.Telas.nome || null, onde: T.Guarda && T.Guarda.g && T.Guarda.g.onde || null });
  // o toque na capa que não cai num botão acorda uma tabuleta
  addEventListener('pointerdown', e => { if (T.Telas && T.Telas.nome === 'titulo' && T.Capa && !(T.Telas.pilha || []).length && !(e.target.closest && e.target.closest('button'))) T.tenta('capa',
    () => T.Capa.toca(e.clientX, e.clientY)); }, { passive: true });

  // os sons da mesa abrem-se depois do primeiro toque (antes dele o navegador não deixa)
  addEventListener('pointerup', () => { setTimeout(() => T.tenta('principal.som', () => T.Som.prepara(['mesa'])), 600); }, { once: true, passive: true });

  const vai = d => { P.comeca(d || {}).catch(e => { T.erro('principal', e); parou('A vela apagou antes da hora. Vamos de novo?', 1); }); };
  const hot = window.claude && window.claude.hot; try { if (hot && hot.snapshot) hot.snapshot(() => P.estado()); } catch (e) { /* a página não tem isso */ }
  if (hot && hot.ready) hot.ready(vai); else vai(hot && hot.data || {});
})(window.T = window.T || {});
