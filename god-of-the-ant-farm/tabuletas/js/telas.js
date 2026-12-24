'use strict';
// ============================================================
//  As telas (T.Telas): o palco delas. Cada tela é uma função registrada
//  noutro arquivo (telas-titulo, telas-mapa, telas-mesa, telas-arca,
//  telas-album, telas-baralho); aqui ficam o abrir, o fechar, a passagem
//  de uma para a outra, os botões, o recado, a pergunta e o fundo.
//
//   T.Telas.abre(nome, o) → Promise do que se escolheu ({ ir: '…', … }; null se outra tela tomou o lugar)
//     nomes: carregando · titulo · escolha · jornada · antes · resultado · arca · livre · album · baralho · ajustes · ajuda
//   T.Telas.sobre(nome, o) → o mesmo, por cima da que está aberta (uma tabuleta na mão, uma pergunta)
//   T.Telas.fecha() · progresso(k, texto) (o carregando) · carta(id, { ids }) · aviso(texto) · pergunta({ … }) → bool
//   T.Telas.vive({ joga, ensina }) → o passeio inteiro entre as telas (telas-fio.js)
// ============================================================
(function (T) {
  const S = T.Telas = { atual: null, nome: null }, A = T.TelasArte, reg = {};
  S.registra = (nome, o, fn) => { reg[nome] = { o: o || {}, fn }; };
  S.nomes = () => Object.keys(reg);
  const pouco = () => { try { return matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; } };
  S.calmo = () => pouco() || !!(T.Guarda && T.Guarda.g && T.Guarda.g.ajustes.calmo);
  S.som = (nome, o) => { if (T.Som && T.Som.toca) T.tenta('telas.som', () => T.Som.toca(nome, o)); };
  S.musica = nome => { if (T.Som && T.Som.musica) T.tenta('telas.musica', () => T.Som.musica(nome, 1.6)); };
  S.vibra = p => { try { if (navigator.vibrate) navigator.vibrate(p); } catch (e) { /* o aparelho não quer */ } };

  // ------------------------------ o lugar ------------------------------
  let raiz = null;
  S.raiz = () => {
    if (raiz && raiz.isConnected) return raiz;
    raiz = document.getElementById('telas') || document.body.appendChild(Object.assign(document.createElement('div'), { id: 'telas' }));
    raiz.addEventListener('pointerdown', e => {
      if (T.Som && T.Som.acorda) T.tenta('som.acorda', () => T.Som.acorda());
      const b = e.target.closest('[data-ac]'); if (b && !b.disabled) S.som(b.dataset.som || 'botao');
    }, { passive: true });
    raiz.classList.toggle('calmo', S.calmo()); return raiz;
  };
  // a cena em 3D está de pé? senão, a noite desenhada aqui
  S.temCena = () => !!(T.Cena && T.Cena.renderer);
  const NOITE = '<div class="noite" aria-hidden="true"><i class="viga"></i><i class="luz"></i><i class="tampo"></i><i class="vela v1"><b></b></i><i class="vela v2"><b></b></i><i class="po"></i></div>';

  // ------------------------------ abrir e fechar ------------------------------
  const monta = (nome, o, porCima) => {
    const r = reg[nome]; if (!r) { T.erro('telas', new Error('não há a tela ' + nome)); return null; }
    const no = document.createElement('section'); no.className = 'tela tela-' + nome + (porCima ? ' por-cima' : '') + ' fundo-' + (r.o.fundo || 'madeira');
      no.setAttribute('role', porCima ? 'dialog' : 'region'); no.setAttribute('aria-label', r.o.titulo || nome);
    if (r.o.fundo === 'cena' && !S.temCena()) no.insertAdjacentHTML('beforeend', NOITE);
    const t = { nome, no, limpa: [], acoes: {}, viva: true };
    t.promessa = new Promise(res => { t.res = res; }); let feito = false;
    t.fim = v => { if (feito) return; feito = true; t.viva = false; for (const f of t.limpa.splice(0)) T.tenta('telas.' + nome, f); S.sai(t); t.res(v === undefined ? null : v); };
    no.addEventListener('click', e => {
      const b = e.target.closest('[data-ac]'); if (!b || b.disabled || !t.viva || b.closest('.tela') !== no) return;
      const f = t.acoes[b.dataset.ac]; if (f) T.tenta('telas.' + nome + '.' + b.dataset.ac, () => f(b, e));
    });
    S.raiz().appendChild(no);
    const p = { no, o: o || {}, t, fim: t.fim, ac: a => Object.assign(t.acoes, a), limpa: f => t.limpa.push(f), q: s => no.querySelector(s), qq: s => [...no.querySelectorAll(s)] };
    try { r.fn(p); } catch (e) { T.erro('telas.' + nome, e); t.fim(null); return t; }
    A.liga(no); requestAnimationFrame(() => no.classList.add('dentro')); return t;
  };
  // a que sai espera um instante: se outra entra por cima, some por baixo dela; senão, apaga-se
  S.sai = t => {
    if (S.atual === t) { S.atual = null; S.nome = null; } S.pilha = S.pilha.filter(x => x !== t);
    t.no.style.pointerEvents = 'none'; const porCima = t.no.classList.contains('por-cima');
    setTimeout(() => { t.no.classList.add(S.atual && !porCima && S.atual.no.className.indexOf('fundo-cena') < 0 ? 'coberta' : 'saindo'); setTimeout(() => t.no.remove(), 420); }, porCima ? 0 : 50);
  };
  S.pilha = [];
  // só as telas que deixam ver a mesa precisam da cena acordada
  const cenaDorme = nome => { if (T.Cena && T.Cena.pausa && S.temCena()) T.tenta('telas.cena', () => T.Cena.pausa(!!nome && reg[nome] && reg[nome].o.fundo !== 'cena')); };
  S.abre = (nome, o) => {
    const antes = S.atual; for (const x of S.pilha.slice()) x.fim(null); if (antes) { antes.viva = false; antes.fim(null); }
    const t = monta(nome, o); if (!t) return Promise.resolve(null); if (t.viva) { S.atual = t; S.nome = nome; T.diz('tela', nome); const m = reg[nome].o.musica; if (m) S.musica(typeof m === 'function' ? m(o || {}) : m);
      } setTimeout(() => { if (S.atual === t) cenaDorme(nome); }, 450); if (reg[nome].o.fundo === 'cena') cenaDorme(null);
    return t.promessa;
  };
  S.sobre = (nome, o) => { const t = monta(nome, o, true); if (!t) return Promise.resolve(null); if (t.viva) S.pilha.push(t); return t.promessa; };
  S.fecha = () => { for (const x of S.pilha.slice()) x.fim(null); if (S.atual) S.atual.fim(null); cenaDorme(null); T.diz('tela', null); };
  if (typeof document !== 'undefined') document.addEventListener('keydown', e => {
    const t = S.pilha[S.pilha.length - 1] || S.atual; if (!t || !t.viva) return; const digita = /INPUT|TEXTAREA/.test((document.activeElement || {}).tagName || '');
    if (e.key === 'Escape') { const f = t.acoes.voltar; if (f) { e.preventDefault(); S.som('botao'); T.tenta('telas.esc', () => f()); } }
    else if (!digita && t.tecla) T.tenta('telas.tecla', () => t.tecla(e));
  });

  // ------------------------------ pedaços que muitas usam ------------------------------
  S.num = n => String(n).replace(/\B(?=(\d{3})+$)/g, '.');
  S.pl = (n, um, muitos) => n + ' ' + (n === 1 ? um : muitos);
  S.topo = (titulo, o) => { o = o || {}; return `<header class="topo"><button class="rodela" data-ac="voltar" aria-label="Voltar">${A.icone('voltar')}</button><h1 class="nome ouro-batido">${
    T.esc(titulo)}</h1>${o.dir || '<span class="rodela-vazia"></span>'}</header>`; };
  S.po = n => `<span class="moeda-po" aria-label="${n} de pó de ouro">${A.icone('po')}<b>${S.num(n)}</b></span>`;
  S.colar = (n, de) => `<span class="colar" aria-label="${n} de ${de} contas">${Array.from({ length: de }, (_, i) => `<i class="${i < n ? 'cheia' : ''}"></i>`).join('')}</span>`;
  S.forca = n => `<span class="fogos" aria-label="força ${n} de 3">${[1, 2, 3].map(i => `<i class="chaminha ${i > n ? 'fria' : ''}"></i>`).join('')}</span>`;
  S.pinos = (cheios, de, rar) => `<span class="pinos r-${rar}">${Array.from({ length: Math.max(de, cheios) }, (_, i) => `<i class="pino ${i < cheios ? 'cheio' : ''} ${i >= de ? 'demais' : ''}"></i>`).join('')}</span>`;

  // o recado: uma fita que desce, diz e vai embora
  let fita = null;
  T.ouve('tela', () => { if (fita && !fita.fica) { fita.remove(); fita = null; } });
  S.aviso = (txt, o) => {
    o = o || {}; if (fita) fita.remove(); const f = fita = document.createElement('div'); f.className = 'recado' + (o.classe ? ' ' + o.classe : ''); f.setAttribute('role', 'status');
      f.innerHTML = `<span class="fita">${T.esc(txt)}</span>`; S.raiz().appendChild(f);
    if (o.som) S.som(o.som); setTimeout(() => f.classList.add('vai'), Math.max(1800, 900 + txt.length * 48)); setTimeout(() => { f.remove(); if (fita === f) fita = null; }, Math.max(1800, 900 + txt.length * 48) + 500);
  };
  // a pergunta: nunca o confirm do navegador
  S.registra('pergunta', { fundo: 'veu', titulo: 'Pergunta' }, ({ no, o, ac, fim }) => {
    no.innerHTML += `<div class="painel pergunta">${o.icone ? `<div class="lacre">${A.icone(o.icone)}</div>` : ''}<h2 class="nome">${T.esc(o.titulo)}</h2>${o.texto ? `<p>${T.esc(o.texto)}</p>` : ''}
      <div class="lado-a-lado">${o.so ? '' : `<button class="botao menor" data-ac="nao">${T.esc(o.nao || 'Não')}</button>`}<button class="botao menor ${o.cera ? 'cera' : 'ouro'}" data-ac="sim">${T.esc(o.sim ||
        'Sim')}</button></div></div>`;
    ac({ sim: () => fim(true), nao: () => fim(false), voltar: () => fim(false) });
  });
  S.pergunta = o => S.sobre('pergunta', o).then(v => v === true);

  // ------------------------------ o carregando: o nome é a barra ------------------------------
  const LENDO = ['Acendendo as velas…', 'Espanando as tabuletas…', 'Acordando o taverneiro…', 'Convencendo o Cérbero a sair da cadeira…', 'Pondo os deuses em ordem alfabética…', 'Servindo a primeira rodada…'];
  let prog = null;
  S.registra('carregando', { fundo: 'noite', titulo: 'Carregando' }, ({ no, limpa }) => {
    no.innerHTML = NOITE + `<div class="carrega"><div class="chama-viva" aria-hidden="true"><i></i><i></i><i></i></div><div class="letreiro" role="progressbar" aria-valuemin="0"
      aria-valuemax="100"><span class="nome apagado">TABULETAS</span><span class="nome aceso" aria-hidden="true">TABULETAS</span></div><p class="fala">${
      LENDO[0]}</p></div>`;
    let i = 0; const p = no.querySelector('.fala'), t = setInterval(() => { if (document.hidden) return; i = (i + 1) % LENDO.length; p.style.opacity = 0;
      setTimeout(() => { p.textContent = prog && prog.txt || LENDO[i]; p.style.opacity = 1; }, 280); }, 2300);
    prog = { k: 0, txt: '', poe(k) { this.k = Math.max(this.k, T.prende(k, 0, 1)); no.style.setProperty('--k', this.k); no.querySelector('.letreiro').setAttribute('aria-valuenow',
      Math.round(this.k * 100)); } }; prog.poe(0); limpa(() => { clearInterval(t); prog = null; });
  });
  S.progresso = (k, txt) => { if (prog) { if (txt) prog.txt = txt; prog.poe(k); } };
})(typeof window !== 'undefined' ? (window.T = window.T || {}) : (globalThis.T = globalThis.T || {}));
