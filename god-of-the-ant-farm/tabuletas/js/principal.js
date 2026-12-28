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
    andando = true; while (depois.length) { await folga(); while (document.hidden || P.ocupado) await T.espera(500); const f = depois.shift(); T.fundo = 1; try { await f(); } catch (e) {
      T.erro('principal.depois', e); } T.fundo = 0; } andando = false;
  };
  const adianta = () => {
    const g = T.Guarda.g, K = T.Colecao, Tb = T.Tabuleta; const cartas = (l, v) => { for (let i = 0; i < l.length; i += 2) P.depois(() => Tb.prepara(l.slice(i, i + 2), v)); };
    P.depois(() => Tb.aquece()); P.depois(() => T.Efeitos.prepara()); P.depois(() => T.Oferendas.prepara()); 
    if (!g.jornada.licao && T.Ensina && T.Ensina.cartas) cartas(T.Ensina.cartas().slice(0, 9).filter((_, i) => i < 2 || !(i % 2)), []); else { const b = K.ativo(g); if (b) cartas(b.cartas.slice(), b.povo ? [b.povo] : null); }   // (quem nunca jogou espera só pela primeira mão; o resto vem enquanto joga)
    // a escolha do primeiro povo mostra dezoito tabuletas: feitas enquanto se lê a capa e se aprende
    const mostra = ja => { for (const p of K.SEIS) for (const id of K.primeira(p).filter(x => ['unica', 'lendaria'].includes(T.CARTAS[x].rar)).slice(0, 3)) { const f = () => T.TelasArte.face(id, Math.round(112 * Math.min(2, devicePixelRatio || 1))); if (ja) f(); else P.depois(f); } }; if (!g.jornada.povo) { if (g.jornada.licao) mostra(); else { let n = 0; T.ouve('ensina', () => { if (++n === 12) { T.fundo = 1; mostra(1); T.fundo = 0; } }); } }
  };

  // a placa recebe as figuras da mesa uma a uma, e os sombreadores antes do primeiro quadro: a página nunca para de todo
  const respira = () => new Promise(r => { const m = new MessageChannel(); m.port1.onmessage = () => r(); requestAnimationFrame(() => m.port2.postMessage(0)); setTimeout(r, 90); });
  // e o primeiro desenho de cada material, um de cada vez numa janela de oito pontos: é aí que muitas placas acabam de fazer o sombreador, e juntos eram um bocado só
  const umPorUm = async (de, ate) => {
    const Ce = T.Cena, R = Ce.renderer, alvo = Ce.Luz.alvo(), l = [], ja = new Set(); Ce.cena.traverse(o => { if (o.isMesh || o.isPoints || o.isLine || o.isSprite) l.push([o, o.layers.mask]); });
    const w = alvo ? new THREE.WebGLRenderTarget(8, 8, { type: THREE.HalfFloatType, samples: alvo.samples }) : null, sombra = R.shadowMap.autoUpdate; if (!w) { R.setScissor(0, 0, 8, 8); R.setScissorTest(true); }
    try { R.shadowMap.autoUpdate = false; for (const [o] of l) o.layers.mask = 0; let i = 0;
      for (const [o, m] of l) { i++; const k = [].concat(o.material).map(x => x.uuid).join() + (o.isInstancedMesh ? 'i' : '') + (o.receiveShadow ? 's' : ''); if (ja.has(k)) continue; ja.add(k); o.layers.mask = m;
        const a = R.getRenderTarget(); R.setRenderTarget(w); R.render(Ce.cena, Ce.camera); R.setRenderTarget(a); o.layers.mask = 0; A.poe(de + (ate - de) * i / l.length); await respira(); }
      // todas juntas, e depois com a sombra: o que sobra para o primeiro quadro de verdade é só a tela grande
      for (const [o, m] of l) o.layers.mask = m; for (const s of [false, sombra]) { R.shadowMap.autoUpdate = s; const a = R.getRenderTarget(); R.setRenderTarget(w); R.render(Ce.cena, Ce.camera); R.setRenderTarget(a); await respira(); }
    } finally { for (const [o, m] of l) o.layers.mask = m; R.shadowMap.autoUpdate = sombra; if (w) w.dispose(); else R.setScissorTest(false); }
  };
  const aquece = async (de, ate) => {
    const Ce = T.Cena, R = Ce.renderer, l = new Set(); Ce.cena.traverse(o => { for (const m of [].concat(o.material || [])) { for (const k in m) if (m[k] && m[k].isTexture) l.add(m[k]); for (const k in m.uniforms || {}) { const v = m.uniforms[k].value; if (v && v.isTexture) l.add(v); } } });
    const n = l.size + 3; let i = 0; for (const t of l) { if (t.image && !t.isRenderTargetTexture) T.tenta('aquece', () => R.initTexture(t)); A.poe(de + (ate - de) * .55 * ++i / n); await respira(); }
    const a = R.getRenderTarget(); try { R.setRenderTarget(Ce.Luz.alvo()); const p = R.compileAsync(Ce.cena, Ce.camera); R.setRenderTarget(a); await prazo(p, 6000); } catch (e) { R.setRenderTarget(a); T.erro('aquece', e); }
    await umPorUm(de + (ate - de) * .6, ate).catch(e => T.erro('aquece.um', e)); A.poe(ate); await respira();
  };

  // ------------------------------ começar ------------------------------
  P.comeca = async antes => {
    const S = T.Telas, falta = A.falta.filter(Boolean); if (falta.length || !S || !T.Regra || !T.Guarda) { parou('Uma peça do jogo ficou pelo caminho. A rede piscou?', 1); return; }
    const t0 = agora(); P.t.scripts = Math.round(t0); T.Guarda.abre(); const g = T.Guarda.g; const v = antes && antes.v === 1 ? antes : null;
    A.poe(.53); diz('Arrumando a mesa…'); await respira();
    let cena = true; try { await T.Cena.abre(document.getElementById('c')); } catch (e) { cena = false; P.semCena = e; }
    // (a cena fica parada até ter tudo na placa: senão o primeiro quadro fazia sozinho todos os sombreadores e todas as figuras, e a página gelava)
    if (cena) T.Cena.pausa(true); P.t.cena = Math.round(agora()); A.poe(.58); await respira(); const letras = document.fonts && document.fonts.load ? prazo(Promise.all([document.fonts.load('700 20px Cinzel'), document.fonts.load('17px Alegreya')]), 2500) : null;
    if (cena) { diz('Chamando os deuses…'); await prazo(T.Cena.lugar(g.jornada.povo || 'romano'), 9000); T.Cena.camara('titulo', 0); P.t.lugar = Math.round(agora()); A.poe(.68); await respira(); await aquece(.68, .90); T.Cena.pausa(false); }
    await letras; A.poe(.92); P.t.mesa = Math.round(agora());
    T.ouve('tela', n => { P.ocupado = n === null; T.fundo = 0; }); addEventListener('pointerdown', () => { T.fundo = 0; }, { passive: true, capture: true });   // (o que se pede depois de um toque é para já)
    if (cena) { const capa = !v || v.tela === 'titulo'; if (capa) { diz('Pondo as tabuletas de pé…'); await prazo(T.Capa.poe(), 1600); } }   // (o título não espera por todas: cada uma se levanta quando a sua pintura chega)
    A.poe(1); P.t.capa = Math.round(agora());
    // a página foi trocada por uma versão nova enquanto se jogava: volta-se ao mesmo lugar
    // (e a que se apagou no meio de uma festa mostra o prêmio, que já estava guardado)
    let ini = null; const direto = (v && v.tela === null && v.onde) || volta();
    if (g.porMostrar) ini = { ir: 'premio' }; else if (direto && g.onde && cena) ini = { ir: 'volta' }; else if (v && ['jornada', 'album', 'baralho', 'livre'].includes(v.tela)) ini = { ir: v.tela };
    P.temCena = cena; const joga = cena ? null : async () => { await S.pergunta({ titulo: 'A vela não pegou', texto: 'Este aparelho não conseguiu acender a mesa. Feche outras páginas e abra de novo, ou tente noutro aparelho: o que é seu está guardado. O Álbum e o mapa funcionam aqui.', sim: 'Está bem', so: 1 }); return null; };
    S.vive({ joga, ensina: cena && T.Ensina ? () => T.Ensina.comeca() : joga ? async () => { await joga(); return 'espera'; } : null }, ini).catch(e => T.erro('principal.vive', e));
    P.pronto = T.pronta = true; if (el) { el.classList.add('foi'); setTimeout(() => { el.hidden = true; }, 800); }
    if (cena) adianta();
  };
  // recarregar de propósito (a luz da placa se apagou) volta direto à mesa
  const BILHETE = 'tabuletas.volta', volta = () => { try { const x = sessionStorage.getItem(BILHETE); sessionStorage.removeItem(BILHETE); return !!x; } catch (e) { return false; } };
  P.recarrega = () => { try { if (T.Guarda.g.onde) sessionStorage.setItem(BILHETE, '1'); } catch (e) { /* sem bilhete, a capa oferece a volta */ } T.Guarda.grava({ ja: true }); location.reload(); };
  // a placa de vídeo largou a página (o telefone fez isso para poupar memória): a mesa para, e volta sozinha ou com um toque
  let escuro = null; const relogios = [];
  const apaga = () => {
    if (escuro) return; T.tenta('luz', () => T.Mesa.segura(1)); escuro = document.createElement('div'); escuro.className = 'luz-fora'; escuro.setAttribute('role', 'alert'); escuro.innerHTML = '<div hidden><p>A luz apagou. Um instante…</p></div>';
    document.body.append(escuro); const d = escuro.firstChild; relogios.push(setTimeout(() => { d.hidden = false; }, 1000), setTimeout(() => {
      d.hidden = false; const b = document.createElement('button'); b.className = 'botao ouro'; b.textContent = 'Acender de novo'; b.onclick = () => P.recarrega(); d.append(b); b.focus(); }, 6000));
  };
  T.ouve('cena:perdeu', apaga); T.ouve('cena:voltou', () => { relogios.splice(0).forEach(clearTimeout); if (escuro) escuro.remove(); escuro = null; T.tenta('luz', () => T.Mesa.segura(0)); });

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
