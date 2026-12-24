'use strict';
// ============================================================
//  O som (T.Som): um contexto só, acordado pelo primeiro toque.
//  Os sons vêm em bancos (som/mesa.mp3, poderes, telas, gente: cada um
//  uma fila de mp3 inteiros, cortados pelo índice T.SONS do som-indice.js)
//  e a música em duas camadas que andam juntas: calma e tensão.
//  Nada aqui quebra a página: sem som, tudo segue mudo.
//
//  acorda()                      no primeiro toque (também sozinho, pelo dedo, o mouse ou a tecla)
//  toca(nome, { de, vol, tom, em, nota, ate, povo, povos })  → { contato, dura, para() } | null
//    de: -1 esquerda … 1 direita (ou um vetor da mesa) · vol: 1 · tom: 1 (o dobro é uma oitava acima)
//    em: daqui a quantos segundos · nota: 0, 1, 2… a escada que sobe (a glória) · ate: o contato cai daqui a tantos segundos
//    povo: o material da tabuleta, ou o povo do som ('vitoria' + povo) · povos: os dois do destino e da batida · forca: o peso da batida
//    raridade: 0…4 (ou o nome): o que a arca trouxe
//  conta(n, { em, cada, de })    a glória contada: n notas que sobem e a que resolve → segundos até resolver
//  musica(nome | null, segundos) · tensao(k) · volume({ musica, efeitos, mudo }) · contato(nome) → segundos
//  prepara([bancos])             pede os bancos antes da hora
// ============================================================
(function (T) {
  const S = T.Som = {}; const D = () => T.SONS || { bancos: {}, s: {}, m: {} };
  const TEM = typeof window !== 'undefined'; const AC = TEM && (window.AudioContext || window.webkitAudioContext);
  let ac = null, morto = !AC, bus = null, vis = true;
  const vol = { musica: 0.7, efeitos: 1, mudo: false };
  S.faltam = {};                                             // o que foi pedido e não existe (as provas olham)
  S.tocados = null;                                          // uma lista aqui = as provas gravam o que tocou
  const VOZES = 28;                                          // quantos sons de uma vez

  // ------------------------------ os nomes ------------------------------
  // o material de cada povo: a tabuleta romana é de mármore, a grega de barro…
  const MAT = S.MATERIAL = { romano: 'pedra', asteca: 'pedra', grego: 'barro', classico: 'barro', egipcio: 'madeira', nordico: 'madeira', formigas: 'vidro' };
  // os outros nomes por que se pode pedir a mesma coisa
  const APELIDO = S.APELIDOS = {
    acende: 'chama-acende', chamas: 'chama-ganha', aceita: 'dobra-aceita', recusa: 'entrega', fita: 'rodada', bate: 'pousa', quebra: 'cacos', larga: 'volta-mao', cai: 'submundo', puxa: 'desliza',
    sobe: 'forca-sobe', desce: 'forca-desce', menos: 'gloria-menos', destinofinal: 'destino-final', olha: 'perto', murmurio: 'fala-homem', fala: 'fala-homem', tabuleta: 'pega', estrada: 'caminho',
    dourar: 'doura', clique: 'botao', milagre: 'milagre-romano', premio: 'pega',
    vitoria: 'vitoria-romano', triunfo: 'vitoria', vence: 'vitoria', perde: 'derrota', incomum: 'raridade-incomum', comum: 'raridade-comum', rara: 'raridade-rara', lendaria: 'raridade-lendaria', unica: 'raridade-unica',
    'arca.cai': 'arca-cai', 'arca.toque': 'arca-treme', 'arca.abre': 'arca-abre', 'arca.sobem': 'arca-sobem', 'arca.pega': 'pega', 'arca.vira': 'arca-carta', 'arca.fim': 'arca-fim',
    'tabuleta.perto': 'perto', 'tabuleta.gira': 'vira',
    'musica mapa': 'titulo', 'musica jornada': 'titulo', 'musica arca': 'album', 'musica formigas': 'ultimo', 'musica vidro': 'ultimo', 'musica deus': 'ultimo', 'musica vitoria': 'titulo', 'musica derrota': 'album',
  };
  // (o mesmo nome, em dois momentos: a chama com a sua nota é a do braseiro, sem ela é o poder; a tabuleta comprada sem povo é só a que sai do monte)
  const EM_OUTRO = { chama: o => o.nota !== undefined && 'chama-ganha', apaga: o => o.nota !== undefined && 'chama-gasta', compra: o => !o.povo && 'desliza' };
  const RARO = S.RARIDADES = ['comum', 'incomum', 'rara', 'lendaria', 'unica'];
  S.apelida = o => { for (const k in o) APELIDO[k] = o[k]; };

  function acha(nome, o) {
    const s = D().s; const p = o && o.povo; const x = o && EM_OUTRO.hasOwnProperty(nome) && EM_OUTRO[nome](o); if (x && (s[x] || s[x + '-madeira'])) nome = x;
    for (let n = String(nome), i = 0; i < 4 && n; i++) {
      if (p && s[n + '-' + p]) return n + '-' + p;
      if (p && s[n + '-' + MAT[p]]) return n + '-' + MAT[p];
      if (s[n]) return n; if (s[n + '-madeira']) return n + '-madeira';
      n = APELIDO[n];
    }
    return null;
  }
  S.existe = (nome, o) => !!acha(nome, o);
  S.contato = (nome, o) => { const n = acha(nome, o); return n ? D().s[n].c || 0 : 0; };

  // ------------------------------ a mesa de som ------------------------------
  function sala(dura) {                                      // uma sala pequena de pedra e madeira: ecos de perto e um rabo curto
    const sr = ac.sampleRate, n = Math.floor(sr * dura), b = ac.createBuffer(2, n, sr); let x = 88172645;
    const um = () => { x ^= x << 13; x ^= x >>> 17; x ^= x << 5; return (x >>> 0) / 2147483648 - 1; };
    for (let c = 0; c < 2; c++) {
      const d = b.getChannelData(c); let g = 0;
      for (let i = 0; i < n; i++) { const t = i / sr; const k = 0.16 + 0.5 * Math.min(1, t / dura); g += (um() - g) * (1 - k); d[i] = g * Math.exp(-6.2 * t / dura) * Math.min(1, t / 0.012); }
      for (const [t, a] of [[0.0071, 0.8], [0.0127, -0.6], [0.0193, 0.5], [0.0289, -0.36], [0.0397, 0.25]]) d[Math.floor((t + c * 0.0013) * sr)] += a;
    }
    return b;
  }
  function monta() {
    bus = {}; const G = v => { const g = ac.createGain(); g.gain.value = v; return g; };
    bus.fim = G(1); const lim = ac.createDynamicsCompressor();
    lim.threshold.value = -7; lim.knee.value = 8; lim.ratio.value = 14; lim.attack.value = 0.002; lim.release.value = 0.16;
    // (a última porta: uma curva macia, que nunca deixa estalar)
    const mole = ac.createWaveShaper(); const cv = new Float32Array(1025); for (let i = 0; i < 1025; i++) { const v = i / 512 - 1;
      cv[i] = Math.abs(v) < 0.7 ? v : Math.sign(v) * (0.7 + 0.27 * Math.tanh((Math.abs(v) - 0.7) / 0.27)); }
    mole.curve = cv; bus.fim.connect(lim); lim.connect(mole); mole.connect(ac.destination); bus.ultimo = mole;
    bus.efeitos = G(vol.efeitos); bus.efeitos.connect(bus.fim);
    bus.cede = G(1); bus.musica = G(vol.musica); bus.musica.connect(bus.cede); bus.cede.connect(bus.fim);   // cede: a música abre lugar para o grande golpe
    bus.sala = ac.createConvolver(); bus.sala.normalize = true; bus.sala.buffer = sala(1.1); const r = G(0.9); bus.sala.connect(r); r.connect(bus.efeitos);
    volumes(0);
  }
  const vai = (p, v, s) => { if (!ac) return; const t = ac.currentTime; p.cancelScheduledValues(t); p.setValueAtTime(p.value, t); p.linearRampToValueAtTime(v, t + Math.max(0.01, s || 0.01)); };
  function volumes(s) { if (!bus) return; vai(bus.efeitos.gain, vol.efeitos, s); vai(bus.musica.gain, vol.musica, s); vai(bus.fim.gain, vol.mudo ? 0 : 1, s); }
  S.volume = o => {
    if (o) { for (const k of ['musica', 'efeitos']) if (typeof o[k] === 'number' && isFinite(o[k])) vol[k] = T.prende(o[k], 0, 1); if (o.mudo !== undefined) vol.mudo = !!o.mudo;
      T.tenta('som', () => volumes(0.12)); }
    return { musica: vol.musica, efeitos: vol.efeitos, mudo: vol.mudo };
  };

  S.acordado = () => !!ac && ac.state === 'running';
  S.acorda = () => {
    if (morto) return Promise.resolve(false);
    try {
      if (!ac) { ac = new AC({ latencyHint: 'interactive' }); monta(); S.prepara(['mesa', 'telas']).then(() => S.prepara(['poderes', 'gente'])); }
      if (vis && ac.state !== 'running' && ac.state !== 'closed') { const p = ac.resume(); if (p && p.catch) return p.then(() => { retoma(); return true; }, () => false); }
      retoma(); return Promise.resolve(true);
    } catch (e) { morto = true; ac = null; return Promise.resolve(false); }   // (o aparelho recusou: joga-se em silêncio)
  };
  if (TEM && AC) {
    // (o telefone só solta o som num toque de verdade, e pode tomá-lo de volta: uma ligação, a tela apagada. Cada toque confere)
    for (const e of ['pointerup', 'touchend', 'mousedown', 'keydown']) window.addEventListener(e, () => { if (!ac || (vis && ac.state !== 'running')) S.acorda(); }, { passive: true, capture: true });
    const olha = () => { vis = !document.hidden; if (!ac) return; try { const p = vis ? ac.resume() : ac.suspend(); if (p && p.catch) p.catch(() => { }); } catch (_) { } };
    document.addEventListener('visibilitychange', olha); window.addEventListener('pagehide', () => { vis = false; if (ac) try { ac.suspend().catch(() => { }); } catch (_) { } });
    window.addEventListener('pageshow', olha);
  }

  // ------------------------------ os bancos ------------------------------
  const base = () => TEM && window.TAB_BASE || '';
  const banco = {};                                          // nome → Promise de ArrayBuffer | null
  const busca = arq => fetch(base() + arq).then(r => { if (!r.ok) throw new Error(arq + ' ' + r.status); return r.arrayBuffer(); });
  const abre = ab => new Promise((ok, mal) => { const p = ac.decodeAudioData(ab, ok, mal); if (p && p.catch) p.catch(mal); });   // (as duas formas: o Safari de antes só tem a primeira)
  function pede(nome) {
    const b = D().bancos[nome]; if (!b) return Promise.resolve(null);
    return banco[nome] || (banco[nome] = busca(b.arq).catch(e => { S.faltam['banco ' + nome] = (S.faltam['banco ' + nome] || 0) + 1; setTimeout(() => { delete banco[nome]; }, 4000); return null; }));
  }
  const pronto = {};                                         // 'nome/variação' → { b: AudioBuffer, d: atraso } | Promise
  function amostra(nome, i) {
    const k = nome + '/' + i; if (pronto[k]) return pronto[k]; const v = D().s[nome].v[i];
    return pronto[k] = pede(v.b).then(ab => ab ? abre(ab.slice(v.o, v.o + v.n)) : null).then(b => {
      if (!b) { delete pronto[k]; return null; }
      // (cada navegador deixa ou corta o silêncio que o mp3 põe na frente: mede-se onde o som começa e acerta-se)
      const d = b.getChannelData(0), n = Math.min(d.length, Math.floor(b.sampleRate * (v.a + 0.08))); let p = 0; for (let j = 0; j < d.length; j++) { const x = Math.abs(d[j]); if (x > p) p = x; }
      let j = 0; while (j < n && Math.abs(d[j]) < p * 0.08) j++;
      return pronto[k] = { b, d: T.prende(j / b.sampleRate - v.a, 0, 0.07) };
    }).catch(() => { delete pronto[k]; return null; });
  }
  S.prepara = bancos => {                                     // (sem lista: o banco da mesa, o que se ouve a toda hora)
    bancos = bancos || ['mesa'];
    if (morto || !ac) return Promise.resolve();
    const fila = []; const s = D().s; for (const n in s) s[n].v.forEach((v, i) => { if (bancos.includes(v.b)) fila.push([n, i]); });
    const anda = () => { const x = fila.shift(); return x ? Promise.resolve(amostra(x[0], x[1])).then(anda) : null; };
    return Promise.all([anda(), anda(), anda()]).then(() => { });
  };

  // ------------------------------ tocar ------------------------------
  const vivas = []; const ultimo = {}, sorte = {};
  const ESCADA = [0, 2, 5, 7, 9, 12, 14, 17, 19, 21, 24, 26, 29, 31];   // a glória sobe por aqui (cinco notas, nunca uma errada)
  // (a escada inteira é só da glória; o resto sobe meia escada, até uma oitava: mais do que isso vira brinquedo)
  const degrau = (n, k) => k === undefined ? 0 : ESCADA[/^gloria/.test(n) ? T.prende(k | 0, 0, 5) : T.prende(Math.round(k * 0.5), 0, 5)];
  const lado = de => { if (typeof de === 'number') return T.prende(de, -1, 1); if (de && typeof de === 'object') { const p = de.isObject3D ? de.position : de;
    if (typeof p.x === 'number') return T.prende(p.x / 4, -1, 1); } return 0; };
  function cede(peso, em, dura) {                            // a música abaixa para o golpe e volta devagar
    const g = bus.cede.gain, t = ac.currentTime + em; g.cancelScheduledValues(t); g.setTargetAtTime(1 - peso, t, 0.03); g.setTargetAtTime(1, t + dura, 0.45);
  }
  // (os que são cena: o destino chama os dois povos; as duas tábuas da batida soam, cada uma do seu material; a arca diz o que trouxe)
  function acompanha(nome, o, x) {
    const c = o.ate !== undefined ? o.ate : (o.em || 0) + (x.c || 0), ps = Array.isArray(o.povos) ? o.povos.slice(0, 2) : null;
    if (nome === 'destino' && ps) ps.forEach((p, i) => { if (D().s['destino-' + p]) S.toca('destino-' + p, { em: c + i * 0.14, de: i ? 0.35 : -0.35, vol: o.vol }); });
    if (nome === 'batida' && ps && ps[1] && MAT[ps[1]] !== MAT[ps[0]]) S.toca('racha', { povo: ps[1], ate: c + 0.012, de: 0.3, vol: 0.55 * (o.vol === undefined ? 1 : o.vol) });
    const r = o.raridade === undefined ? null : typeof o.raridade === 'number' ? RARO[T.prende(o.raridade | 0, 0, 4)] : o.raridade; if (!r) return;
    if (nome === 'arca.vira' || nome === 'arca-carta') S.toca('raridade-' + r, { ate: c, de: o.de });
    if (nome === 'arca.abre' || nome === 'arca-abre') S.toca('arca-luz', { ate: c + 0.9, vol: 0.55 + 0.15 * Math.max(0, RARO.indexOf(r)) });
  }
  S.toca = (nome, o) => {
    o = o || {}; if (nome === 'batida' && Array.isArray(o.povos)) o = Object.assign({ povo: o.povos[0], tom: 1.1 - 0.016 * T.prende(o.forca || 6, 1, 14) }, o);
    if (nome === 'gloria' && o.nota > 4 && D().s['gloria-alta']) { nome = 'gloria-alta'; o = Object.assign({}, o, { nota: o.nota - 5 }); }   // (a escada vai longe: a parte de cima tem o seu próprio sino)
    let n = acha(nome, o);
    if (!n) { S.faltam[nome] = (S.faltam[nome] || 0) + 1; n = D().s.padrao ? 'padrao' : null; }
    if (S.tocados) S.tocados.push(nome + (n && n !== nome ? ' → ' + n : ''));
    if (!n) return null; const x = D().s[n]; const h = { contato: x.c || 0, dura: x.v[0].d, para() { h.morta = 1; if (h.fonte) try { vai(h.g.gain, 0, 0.06); h.fonte.stop(ac.currentTime + 0.08); } catch (_) { } } };
    acompanha(nome, o, x);
    if (morto || !ac || !vis || ac.state !== 'running') return h;
    try {
      const t0 = ac.currentTime; if (!o.em && !o.ate && ultimo[n] && t0 - ultimo[n] < 0.028) return h; ultimo[n] = t0;   // (dois iguais no mesmo instante são um só)
      let i = 0; const q = x.v.length; if (q > 1) { i = Math.floor(Math.random() * (q - 1)); if (i >= (sorte[n] === undefined ? q : sorte[n])) i++; sorte[n] = i; }
      const a = amostra(n, i); if (a && a.b) solta(n, a, x, o, h, t0); else a.then(b => { if (b && !h.morta && ac.currentTime - t0 < (x.p ? 0.7 : 0.18)) solta(n, b, x, o, h, t0); });
    } catch (e) { T.erro('som', e); }
    return h;
  };
  function solta(n, a, x, o, h, t0) {
    const f = ac.createBufferSource(), g = ac.createGain(); f.buffer = a.b; h.fonte = f; h.g = g;
    const livre = o.tom === undefined && o.nota === undefined && !x.fixo ? 1 + (Math.random() - 0.5) * 0.05 : 1;   // (nunca duas vezes a mesma)
    const r = T.prende((o.tom || 1) * Math.pow(2, degrau(n, o.nota) / 12) * livre, 0.25, 4); f.playbackRate.value = r;
    let em = Math.max(0, t0 + (o.em || 0) - ac.currentTime), de = a.d;
    if (o.ate !== undefined) { const falta = o.ate - (ac.currentTime - t0) - (x.c || 0) / r; if (falta >= 0) em = falta; else de += -falta * r; }   // (o rufar que tem de acabar na hora começa do meio)
    const v = (x.g || 1) * (o.vol === undefined ? 1 : o.vol) * (x.fixo ? 1 : 0.94 + Math.random() * 0.12); const t = ac.currentTime + em; g.gain.setValueAtTime(o.ate !== undefined && de > a.d + 0.02 ? 0 : v, t);
    if (o.ate !== undefined && de > a.d + 0.02) g.gain.linearRampToValueAtTime(v, t + 0.12);
    let s = g; const p = lado(o.de); if (p && ac.createStereoPanner) { const w = ac.createStereoPanner(); w.pan.value = p * 0.7; g.connect(w); s = w; }
    f.connect(g); s.connect(bus.efeitos); let e = null; if (x.r !== 0) { e = ac.createGain(); e.gain.value = x.r === undefined ? 0.16 : x.r; s.connect(e); e.connect(bus.sala); }
    if (x.p) cede(x.p, em + Math.max(0, (x.c || 0) - 0.12), Math.max(0.25, Math.min(x.pd || 0.6, x.v[0].d)));
    while (vivas.length >= VOZES) { const w = vivas.shift(); w.para(); }
    vivas.push(h); f.onended = () => { const k = vivas.indexOf(h); if (k >= 0) vivas.splice(k, 1); try { g.disconnect(); s.disconnect(); if (e) e.disconnect(); } catch (_) { } };
    f.start(t, de);
  }
  S.conta = (n, o) => {
    o = o || {}; n = Math.max(1, Math.min(14, n | 0)); const cada = o.cada || Math.max(0.075, 0.15 - n * 0.006), em = o.em || 0;
    for (let i = 0; i < n; i++) S.toca('gloria', { em: em + i * cada, nota: i, de: o.de, vol: 0.8 + 0.2 * i / n });
    S.toca('gloria-fim', { em: em + n * cada, de: o.de }); return em + n * cada;
  };
  S.cala = () => { while (vivas.length) vivas.pop().para(); };

  // ------------------------------ a música ------------------------------
  let quer = null, demora = 1.5, agora = null, aperto = 0, volta = 0; const guardada = {};
  function camadas(nome) {
    const m = D().m[nome]; if (guardada[nome]) return guardada[nome];
    const pega = c => c ? busca(c.arq).then(abre).catch(() => null) : Promise.resolve(null);
    const p = guardada[nome] = Promise.all([pega(m.calma), pega(m.tensao)]);
    p.then(l => { if (!l[0]) delete guardada[nome]; const ks = Object.keys(guardada);
      for (const k of ks) if (ks.length > 2 && k !== nome && k !== (agora && agora.nome) && k !== quer) { delete guardada[k]; break; } });   // (duas na memória, não mais: são grandes)
    return p;
  }
  function calaMusica(s) {
    if (!agora) return; const v = agora; agora = null; vai(v.g.gain, 0, s);
    setTimeout(() => { for (const f of v.fontes) try { f.stop(); f.disconnect(); } catch (_) { } try { v.g.disconnect(); } catch (_) { } }, s * 1000 + 200);
  }
  function retoma() {
    if (morto || !ac || quer === (agora ? agora.nome : null)) return; const nome = quer, s = demora; if (!nome) return calaMusica(s);
    camadas(nome).then(l => {
      if (quer !== nome || (agora && agora.nome === nome)) return; const m = D().m[nome]; calaMusica(s); if (!l[0]) return;
      const g = ac.createGain(); g.gain.value = 0; g.connect(bus.musica); const v = agora = { nome, g, fontes: [] }; const t = ac.currentTime + 0.06;
      const liga = (b, c, ganho, saida) => { const f = ac.createBufferSource(); f.buffer = b; f.loop = true; f.loopStart = c.de; f.loopEnd = c.de + c.dura; const w = ac.createGain(); w.gain.value = ganho;
        f.connect(w); w.connect(saida); f.start(t, c.de); v.fontes.push(f); return w; };
      // (o arquivo dá a volta em si mesmo antes e depois do laço: o atraso do mp3 move os dois cortes juntos, e a emenda não se ouve)
      v.calma = liga(l[0], m.calma, m.g || 1, g);
      if (l[1]) { v.filtro = ac.createBiquadFilter(); v.filtro.type = 'lowpass'; v.filtro.Q.value = 0.4; v.filtro.connect(g); v.tensa = liga(l[1], m.tensao, 0, v.filtro); }
      v.m = m; aperta(0.05); vai(g.gain, 1, Math.max(0.05, s));
    }).catch(e => T.erro('som', e));
  }
  function aperta(s) {
    const v = agora; if (!v || !v.tensa) return; const k = aperto, g = v.m.g || 1;
    vai(v.tensa.gain, g * Math.pow(k, 0.8) * (v.m.gt || 1), s); vai(v.calma.gain, g * (1 - 0.22 * k), s); vai(v.filtro.frequency, 700 + 15000 * k * k, s);
  }
  S.musica = (nome, s) => {
    let espera = 0; if (nome) { nome = String(nome).replace(/^partida-/, ''); if (nome === 'vitoria' || nome === 'derrota') espera = 3600; }   // (o hino do fim primeiro; a música volta depois, devagar)
    clearTimeout(volta); if (nome && !D().m[nome]) { const n = APELIDO['musica ' + nome]; if (!n || !D().m[n]) { S.faltam['musica ' + nome] = (S.faltam['musica ' + nome] || 0) + 1; return; } nome = n; }
    demora = s === undefined ? 1.6 : Math.max(0, +s || 0); if (!espera) { quer = nome || null; T.tenta('som', retoma); return; }
    if (quer === nome) return; quer = null; T.tenta('som', retoma); volta = setTimeout(() => { quer = nome; demora = 2.5; T.tenta('som', retoma); }, espera);
  };
  S.tensao = k => { aperto = T.prende(+k || 0, 0, 1); T.tenta('som', () => aperta(1.4)); };
  S.tocando = () => agora ? agora.nome : null;

  // ------------------------------ para as provas ------------------------------
  S.contexto = () => { if (ac && bus) ac.__fim = bus.ultimo; return ac; };
})(typeof window !== 'undefined' ? window.T : globalThis.T);
