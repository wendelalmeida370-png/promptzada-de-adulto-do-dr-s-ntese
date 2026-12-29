'use strict';
// ============================================================
//  «A gente nova»: the door through which one goes to see the
//  father and the daughter, the first two of the game's new
//  people, inside the game — in the exhibition world, in the
//  Greek hall of the throne at night, by the brazier, or in the
//  street before the palace by day (D-1438).
//  What they are made of, how they are lit and how they live is
//  the stage's (arte/gente/prova/*.js, read as they are), which
//  arte/gente/prova/publica.py joins in gente/: a new table of
//  packs is that one command, and no line of this file. Here are
//  the place, the eye, the hands on it, the curtain, and today's
//  people in the same two places.
//  Only seen: it writes nothing in the world — the hour is asked
//  of the tour, which gives it only in the exhibition, and given
//  back —, it draws from no chance, and nothing of it is read
//  before its door is touched.
// ============================================================
(function (G) {
  const C = G.GenteCena = {};
  const RAD = Math.PI / 180, R3 = () => G.Realm, gid = s => document.getElementById(s);
  const prende = (x, a, b) => Math.max(a, Math.min(b, x)), mix = (a, b, t) => a + (b - a) * t, suave = (a, b, x) => { const t = prende((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  // THE TWO PLACES, as the stage has them (arte/gente/prova/LEIA.md, HALL and STREET): the hour; where the two stand, metres in the hall's own frame or in the
  // front's; how far turned (degrees); from which side they are seen first; and the opening's photograph that waits in their place
  const LUGARES = {
    salao: { hora: 21.5, em: [-1.7, 1.6], gira: 189, de: -20, figura: 'noite', vai: 'Voltando ao salão' },
    rua: { hora: 14, em: [-6.2, 22.8], gira: 5, de: 35, figura: 'dia', vai: 'Indo para a rua' },
  };
  const POVO = 'grego', MUNDO = 'vitrine', FOLGA = 24, ESPERA = 90; // (whose palace; the exhibition; how much longer the works of a frame may take behind the curtain — Realm.folga —; seconds after which what is there is shown as it is)
  let c = null; // (the scene that is open: everything of it dies with it)
  C.on = () => !!c;
  // (for the proofs: how the scene stands, and what the two cost, counted as the stage counts it — palco.js, mede)
  C.estado = () => (c ? { fase: c.fase, tarde: !!c.tarde, lugar: c.onde, antes: c.antes, set: c.set, falta: c.falta, erros: ((c.GP && c.GP.erros) || []).concat(c.erros), d: c.olho.d, dl: c.olho.dl, g: c.olho.g, nitido: c.nitido, quanto: c.quanto, olho: c.ve && c.ve.e, chao: c.chao, pe: c.pe } : null);
  C.mede = () => { const eu = c, v = eu && eu.ve; return eu && eu.fase === 'viva' && eu.GP.mede ? eu.GP.mede({ X: eu.pe[0], Y: eu.pe[1], Z: eu.pe[2] }, () => { }, () => olha(eu, v.e, v.a, v.fov)) : null; };
  G.worldHooks.push(() => { if (c && !c.trocando && (c.casa || c.dentro)) C.sai(true); }); // (another world came in under it: nothing of it is of that one)

  // ------------------------------ in and out ------------------------------
  // de: 'menu' (the line in the ready-made worlds), 'passeio' (the tour's chip) or 'link' (#gente-nova). In the exhibition it is entered from where one is, and one comes back there; from anywhere else the exhibition is
  // visited (Main.visita: never saved over the world left yesterday), and one goes back to the menu
  C.entra = function (de, vezes) {
    if (c) return false; const M = G.Main, md = G.Modes; // (touched twice: one scene)
    if (!window.THREE || !md || !md.webgl()) { avisa('Este navegador não consegue desenhar em 3D (WebGL), e a gente nova só se vê em 3D.'); return false; }
    if (M.mode === 'intro' || (G.Skip && G.Skip.on) || (M.mode === 'game' && !md.god() && !md.inc())) { if ((vezes || 0) < 20) setTimeout(() => C.entra(de, (vezes || 0) + 1), 500); return false; } // (a world being born, years being skipped, a descent half way: in a moment)
    const casa = M.mode === 'game' && G.Passeio.vitrine();
    if (!casa && M.mode === 'game') { if (G.Save.save(true) === false) { G.UI.toast('A gente nova', 'O seu mundo não pôde ser guardado agora. Volte ao menu e entre por lá.', 'skull'); return false; } M.toMenu(); } // (one's own world: kept as the menu keeps it, and left)
    c = { de, fase: 'abre', casa, corpo: casa && md.inc(), hora: casa ? G.S.time : null, onde: 'salao', antes: false, set: '', t: 0, quanto: 0, passos: {}, firmes: 0, mal: 0, erros: [], falta: '', dedos: new Map(), parado: 0, olho: { g: 0, d: 3.4, f: 0, e: 0, dl: 3.4, vg: 0, ag: 0, ad: 3.4, af: 0, ae: 0 } };
    G.UI.closeModal(); tela(); document.body.classList.add('gc-on'); abre(c); return true;
  };
  C.sai = function (calado) {
    const eu = c; if (!eu) return; c = null; larga(eu); document.body.classList.remove('gc-on'); fecha(eu);
    if (location.hash === '#gente-nova') location.hash = ''; // (the same address touched again opens it again)
    if (calado) return;
    if (eu.casa) G.Passeio.relogio(eu.hora); if (eu.motor && !eu.corpo) R3().stop(); if (eu.dentro) G.Main.toMenu();
  };
  // everything of the scene taken out of the game: the two, their pictures and their light, the doors held
  function larga(eu) {
    desmonta(eu); if (eu.motor) { const r = R3(), cam = r.camera(); r.palco = null; r.escala(); r.cala(false); G.People3D.cena = null; G.Atmos.cena = 0; if (G.Audio) G.Audio.ouvido = null; if (cam) cam.layers.disable(9); if (eu.casa || !eu.dentro) { G.People3D.clear(); refaz3x3(eu); } }
    for (const [o, n, f] of eu.ouve || []) o.removeEventListener(n, f, true); eu.ouve = []; if (eu.quer) { eu.quer.no(new Error('saiu')); eu.quer = null; }
  }
  // (what a graphics card holds of them, given back: the pictures and the matters the stage listed, those the shades and the neck made besides, the shapes and their lighter twins)
  function desmonta(eu) {
    const GP = eu.GP; if (!GP) return; eu.GP = null; const M = new Set(GP.usa || []); if (GP.barro) M.add(GP.barro);
    if (GP.raiz) { GP.raiz.removeFromParent(); GP.raiz.traverse(o => { for (const m of [].concat(o.material || [], (o.userData && o.userData.sombra) || [], o.customDepthMaterial || [], o.customDistanceMaterial || [])) M.add(m); if (o.geometry) o.geometry.dispose(); if (o.userData && o.userData.dobro) o.userData.dobro.dispose(); }); }
    // (and the pictures only their programmes know, asked of the drawer: a part may make one of a single point for what a cloth has not; the sky's own, gx…, stay)
    const P = R3().renderer().properties; for (const m of M) { const u = m && P.has(m) && P.get(m).uniforms; for (const k in u || {}) { const t = u[k] && u[k].value; if (t && t.isTexture && !t.isRenderTargetTexture && !/^gx/.test(k)) t.dispose(); } }
    if (GP.apagaLuz && GP.luz) GP.apagaLuz(); for (const m of M) if (m && m.dispose) m.dispose(); if (window.__GP === GP) window.__GP = { ...VAZIO }; eu.dantes = null;
  }

  // ------------------------------ the opening ------------------------------
  const falta = o => Object.assign(new Error(o), { falta: o });
  const quadro = () => new Promise(r => requestAnimationFrame(() => setTimeout(r, 0))); // (one painted frame between two works: the thread is seen to go on)
  // THE THREAD tells the truth: each work weighs about the seconds it takes, and counts when it is done — a file when it came, a step of the hall when it is there
  const PESO = { arquivos: 6, mundo: 1, motor: 2, salao: 6, pai: 1.5, filha: 1.5, luz: 2 };
  function andou(eu, n, k) { eu.passos[n] = Math.max(eu.passos[n] || 0, k); let a = 0, b = 0; for (const q in PESO) { b += PESO[q]; a += PESO[q] * (eu.passos[q] || 0); } eu.quanto = a / b; const e = gid('gente-cena'); if (e) e.style.setProperty('--fio', eu.quanto.toFixed(3)); }
  const traz = f => new Promise((ok, no) => G.Movel3D.script('gente/' + f, veio => (veio ? ok() : no(falta(`O arquivo «${f}» não veio.`)))));
  async function abre(eu) {
    const vivo = () => { if (c !== eu || eu.vez !== vez) throw new Error('saiu'); }, vez = eu.vez = (eu.vez || 0) + 1; const outra = eu.fase === 'viva'; eu.fase = 'abre'; eu.falta = ''; eu.vestidos = ''; eu.passos = {}; cortina(eu, true); diz(eu, outra ? 'Trocando a imagem' : 'Abrindo o palácio');
    try {
      const r = R3(); await quadro(); vivo();
      // the world, the first time: the exhibition, visited
      if (!eu.casa && !eu.dentro) {
        await new Promise((ok, no) => G.Ready.busca(MUNDO, ok, () => no(falta('O mundo da exposição não veio.')))); vivo(); andou(eu, 'mundo', 0.5); await quadro(); vivo();
        eu.trocando = 1; let foi = false; try { foi = G.Ready.entra(MUNDO); } finally { eu.trocando = 0; } if (!foi) throw falta('O mundo da exposição veio danificado.'); eu.dentro = 1; G.Abertura.solta(); await quadro(); vivo();
      }
      andou(eu, 'mundo', 1);
      // the 3D, if it is not there yet
      if (!r.ready()) throw falta('Este navegador não consegue desenhar em 3D (WebGL).'); eu.qual = r.Q(); eu.set = /^(alta|ultra)$/.test(r.q) ? 'pc' : 'fone'; eu.nitido = cheio(); eu.lento = 0;
      andou(eu, 'motor', 0.5); await quadro(); vivo(); if (!eu.motor) { if (!r.on) r.start(); r.setOpacity(1); r.setDepth(1); G.Cam3D.solta(); G.People3D.clear(); G.People3D.cena = dt => deHoje(eu, dt); r.camera().layers.enable(9); eu.motor = 1; ouveTela(eu); }
      andou(eu, 'motor', 1); await poeLugar(eu, vivo);
      // the files: the stage's parts and light first — their own list says which packs —, then the packs, all asked at once
      const arqs = trazGente(eu, vivo); await Promise.all([arqs, lugarFirme(eu, vivo)]); vivo(); const GP = eu.GP;
      // the two, one at a time
      diz(eu, 'Vestindo os dois'); await quadro(); vivo(); const T = r.three(), raiz = GP.raiz = new T.Group(); raiz.name = 'gp:palco'; raiz.visible = false; C.poe(raiz); assenta(eu); GP.preparaLuz();
      for (const q of ['pai', 'filha']) { const m = GP.monta(q), [x, y] = GP.LUGAR[q]; m.position.x = x; m.rotation.y = y; raiz.add(m); andou(eu, q, 0.7); await quadro(); vivo(); } await Promise.all(GP.espera); GP.espera = []; vivo(); andou(eu, 'pai', 1); andou(eu, 'filha', 1);
      await acostuma(eu, vivo); if (GP.erros.length) console.warn('[a gente nova]', GP.erros.join(' | ')); eu.fase = 'viva'; cortina(eu, false); botoes(eu);
    } catch (e) { if (c === eu && eu.vez === vez) falhou(eu, e); }
  }
  // (what did not come is said in one line, with the way back and another try; what broke is counted, as the frames' errors are)
  function falhou(eu, e) { eu.fase = 'falta'; eu.falta = e.falta || 'Alguma coisa quebrou aqui dentro.'; if (!e.falta) G.tryRun('A gente nova', () => { throw e; }); cortina(eu, true); diz(eu, eu.falta, true); }
  // (what a file still on its way finds when the scene was left, or its picture changed, before it came: nothing takes it)
  const VAZIO = { partes: {}, pacs: {}, grupos: {}, U: null, n: 0, pacote() { }, parte() { } };
  // the stage's door made ready before its files run (palco.js finds it), and what the game needs different in it afterwards: the packs come tightened (publica.py)
  async function trazGente(eu, vivo) {
    desmonta(eu); const GP = eu.GP = window.__GP = { ...VAZIO, partes: {}, pacs: {}, grupos: {}, usa: [], espera: [], leve: eu.set === 'fone' ? 1 : 0, pedido: Object.freeze({ nivel: eu.set === 'fone' ? 1 : 0, sem: [], selo: '' }) };
    await traz('cena.js'); vivo(); if (!GP.lista || !GP.monta) throw falta('O arquivo «cena.js» veio estragado.'); Object.assign(GP, { pedido: Object.freeze({ ...GP.pedido, selo: GP.selo + eu.set }) });
    const abria = GP.abre; GP.abre = (s, Tipo) => (s[0] === '~' ? destrama(GP, s, Tipo) : abria(s, Tipo)); GP.pacote = (n, d, de) => { if (de === eu.set) GP.pacs[n] = Object.assign(GP.pacs[n] || {}, remete(d)); }; // (one too heavy for a file comes in pieces)
    const imagina = GP.imagem; GP.imagem = (u, o) => { if (typeof u !== 'string' || !u) { GP.erros.push('uma imagem que o pacote não traz'); return new (R3().three().Texture)(); } return imagina(u, o); };
    const L = GP.lista[eu.set], total = L.reduce((a, f) => a + f[1], 0); let veio = 0; await Promise.all(L.map(([f, b]) => traz(f).then(() => { veio += b; if (c === eu) andou(eu, 'arquivos', veio / total); }))); vivo();
  }
  // a list of numbers as publica.py tightened it (aperta): '~' w c d n , letters — numbers of w bytes, c to a point, each less the one before (d), each byte of each of the c in a row of its own, deflated
  function destrama(GP, s, Tipo) {
    const w = +s[1], k = +s[2], d = +s[3], v = s.indexOf(','), n = parseInt(s.slice(4, v), 16), r = G.Mala.abre(s.slice(v + 1), n), u = new Uint8Array(n), m = n / (w * k); if (!r) { GP.erros.push('um pacote chegou estragado'); return new (Tipo || Uint8Array)(0); }
    let o = 0; for (let j = 0; j < k; j++) for (let b = 0; b < w; b++) for (let i = 0, q = j * w + b; i < m; i++, q += w * k) u[q] = r[o++];
    if (d) { const a = w === 1 ? u : w === 2 ? new Uint16Array(u.buffer) : new Uint32Array(u.buffer); for (let i = k; i < a.length; i++) a[i] += a[i - k]; }
    return Tipo && Tipo !== Uint8Array ? new Tipo(u.buffer, 0, Math.floor(n / Tipo.BYTES_PER_ELEMENT)) : u;
  }
  // (a level that did not travel — { $: k } — is the k-th of the same list)
  function remete(d) { if (Array.isArray(d)) { for (let i = 0; i < d.length; i++) if (d[i] && d[i].$ !== undefined) d[i] = d[d[i].$]; else remete(d[i]); } else if (d && typeof d === 'object') for (const k in d) if (typeof d[k] === 'object') remete(d[k]); return d; }

  // ------------------------------ the place ------------------------------
  const FR = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] };
  // (the hour first: the flames of an inside are lit as it opens; what was open before it was asked for is opened again)
  async function poeLugar(eu, vivo) {
    const L = LUGARES[eu.onde], S = G.S, TL = G.Space.TILE; let b = null; for (const x of S.buildings.values()) if (x.type === 'palacio' && x.style === POVO) { b = x; break; } const p = b && G.Space.planNow(b); if (!p) throw falta('Neste mundo não há o palácio grego.');
    let o, y; if (eu.onde === 'salao') { const m = p.rooms.find(q => q.fn === 'trono'), s = m && G.Sala3D.sala(b, p, m); if (!s) throw falta('Este palácio não tem o salão do trono.'); o = s.o; y = s.yaw; } else { const D = FR[p.side]; y = Math.atan2(D[0], D[1]); o = [b.x * TL + b.w * TL / 2, 0, b.y * TL + b.h * TL / 2]; }
    const [x, z] = L.em, X = o[0] + Math.cos(y) * x + Math.sin(y) * z, Z = o[2] - Math.sin(y) * x + Math.cos(y) * z; eu.b = b; eu.p = p; eu.pe = [X, eu.onde === 'salao' ? o[1] : G.Space.footAt(X / TL, Z / TL), Z]; eu.vira = y + L.gira * RAD; eu.livre = null;
    const casa = eu.onde === 'salao' ? b.id : 0, acende = G.Atmos.cena !== casa; G.Atmos.cena = casa; // (two people awake in the hall: its fires burn for them, D-164)
    if (acende || Math.abs(S.time * 24 - L.hora) > 0.01) { G.Passeio.hora(L.hora); if (casa) G.Build3D.insideClear(); refaz3x3(eu); } R3().palco = { b: casa, nitido: eu.nitido }; R3().escala(); await quadro(); vivo();
  }
  function refaz3x3(eu) { if (!eu.pe) return; const t = G.Space.TILE, x = eu.pe[0] / t, y = eu.pe[2] / t; for (let i = -3; i <= 3; i++) for (let j = -3; j <= 3; j++) R3().refreshAt(x + i * 16, y + j * 16); } // (the windows are the hour's, and the clock stands still)
  // what is still missing of the place, in the order it comes: { n: how many of the steps are done, de } (of the noble rooms, the one they stand in: the chambers of the court, behind its shut doors, come while one looks — waiting for them all was half of the wait. The light of its flames is baked a little at each frame: back from the street the hall was shown before it was done, grey and blue, the two in the light of nobody's fire)
  function andamento(eu) {
    const B3 = G.Build3D, N = G.Nobre3D, Sa = G.Sala3D, Fa = G.Fachada3D, P = G.Movel3D.packs(), perto = R3().chunkCount().near, firme = perto === eu.perto; eu.perto = perto; const L = [];
    if (eu.onde === 'salao') { const nobre = !!N && N.on() && N.FEITOS.includes(POVO), fogo = G.Luz3D && G.Luz3D.state ? G.Luz3D.state(eu.b.id) : null; L.push(!!B3.isOpen(eu.b.id), !nobre || N.ready(POVO), !!B3.isOpen(eu.b.id) && !B3.emObra() && !(P.busy || P.queue.length), !nobre || Sa.pronta(eu.b, eu.p, 'trono'), !fogo || (fogo.sig !== null && !fogo.jsig), !nobre || N.nivel() < 2 || N.sondaPronta(eu.b.id)); }
    else L.push(!Fa || Fa.pronta(eu.b), !(P.busy || P.queue.length), firme); let n = 0; while (n < L.length && L[n]) n++; return { n, de: L.length };
  }
  // (the frames go on behind the curtain, nothing painted, until the place holds still for four of them)
  const lugarFirme = (eu, vivo) => new Promise((ok, no) => { eu.fase = 'lugar'; eu.firmes = 0; eu.t0 = performance.now(); eu.quer = { ok, no }; }).then(() => { vivo(); eu.quer = null; andou(eu, 'salao', 1); });
  function esperaLugar(eu, rdt) {
    if (!eu.quer) return; R3().folga = FOLGA; primeiroOlhar(eu); mundo(eu, rdt, true); const a = andamento(eu); andou(eu, 'salao', a.n / a.de * 0.96); eu.firmes = a.n === a.de ? eu.firmes + 1 : 0;
    if (eu.firmes > 3 || performance.now() - eu.t0 > ESPERA * 1000) { eu.tarde = eu.firmes < 4 ? performance.now() : 0; eu.quer.ok(); }
  }
  // (what was still missing of the place when the wait was over goes on coming under their eyes; when it is all there the light round them is looked at again: a red wall gives its red)
  function chegouTarde(eu) {
    const t = performance.now(); if (!eu.tarde || t - eu.tarde < 1500) return; eu.tarde = t; const a = andamento(eu); eu.firmes = a.n === a.de ? eu.firmes + 1 : 0; if (eu.firmes < 4) return;
    eu.tarde = 0; for (let k = 0; k < 4; k++) { primeiroOlhar(eu); mundo(eu, 0.033, true); } eu.GP.luz.visto = null; luz(eu); tateia(eu);
  }
  // a frame of the game's own 3D, the world standing still: calado — nothing painted
  function mundo(eu, rdt, calado) { const r = R3(); G.Space.pump(2 * (r.folga || 1)); if (calado) r.cala(true); try { r.frame(Math.min(rdt, 0.05), { X: eu.pe[0], Y: eu.pe[1], Z: eu.pe[2] }, 4); } finally { if (calado) r.cala(false); } }

  // ------------------------------ the two in it ------------------------------
  C.poe = raiz => { R3().scene().add(raiz); }; // (js/medidor.js counts what they cost by this door: rule 858)
  // the pair on the ground one sees under them: the mean of the two, who touch (palco.js, chaoQueSeVe)
  function assenta(eu) {
    const GP = eu.GP, raiz = GP.raiz, T = R3().three(); raiz.position.set(...eu.pe); raiz.rotation.y = eu.vira; raiz.updateMatrixWorld(true); GP.dentro = eu.onde === 'salao'; R3().scene().updateMatrixWorld(true);
    const v = raiz.visible, H = []; raiz.visible = false; for (const q in GP.LUGAR) { const p = new T.Vector3(GP.LUGAR[q][0], 0, 0).applyMatrix4(raiz.matrixWorld), h = GP.chaoQueSeVe(p.x, eu.pe[1], p.z); if (h !== null) H.push(h); } raiz.visible = v; eu.chao = H.length ? H.reduce((a, h) => a + h, 0) / H.length : eu.pe[1]; raiz.position.y = eu.chao; raiz.updateMatrixWorld(true);
  }
  // the first look is always the same, near and wide: the light of the shade is what is seen round the two, and the game draws only what its own eye has before it (palco.js, fotografa)
  function primeiroOlhar(eu) { const y = eu.vira, a = eu.chao === undefined ? eu.pe[1] : eu.chao; olha(eu, [eu.pe[0] + Math.sin(y) * 2.4, a + 1.8, eu.pe[2] + Math.cos(y) * 2.4], [eu.pe[0], a + 1.4, eu.pe[2]], 75); }
  function olha(eu, e, a, fov) { const cam = R3().camera(); cam.position.set(...e); cam.fov = fov; cam.near = 0.06; cam.far = 1600; cam.updateProjectionMatrix(); cam.lookAt(...a); cam.updateMatrixWorld(true); eu.ve = { e, a, fov }; }
  function luz(eu) { const GP = eu.GP, T = R3().three(), v = eu.ve; GP.raiz.updateMatrixWorld(true); GP.acende({ raiz: GP.raiz, corpos: Object.values(GP.grupos).map(q => q.grupo), olho: new T.Vector3(...v.e), alvo: new T.Vector3(...v.a), fov: v.fov, cinza: false, dentro: GP.dentro, nivel: GP.pedido.nivel }); treme(eu); }
  // (the lamps come up in a few frames, the eye gets used to the place: then the light round them is looked at, once for the place; and the first pictures, that make every programme, are painted behind the curtain)
  async function acostuma(eu, vivo) {
    diz(eu, eu.onde === 'salao' ? 'Acendendo o fogo' : 'Olhando o céu'); const r = R3(), GP = eu.GP; eu.fase = 'luz'; for (let k = 0; k < 8; k++) { r.folga = FOLGA; primeiroOlhar(eu); mundo(eu, 0.033, true); if (k === 3) { await quadro(); vivo(); } }
    vive(eu, 0); GP.raiz.visible = true; luz(eu); andou(eu, 'luz', 0.4); await quadro(); vivo(); tateia(eu); eu.olho.g = eu.olho.ag = LUGARES[eu.onde].de * RAD; eu.olho.d = eu.olho.dl = eu.olho.ad = cabe(); eu.olho.f = eu.olho.af = eu.olho.e = eu.olho.ae = eu.olho.vg = 0; eu.parado = 0; eu.s = 0; eu.visitas = null;
    for (let k = 0; k < 2; k++) { const a = eu.antes; eu.antes = a && k > 0; try { desenha(eu, 0.02); } finally { eu.antes = a; } andou(eu, 'luz', 0.7 + 0.3 * k); await quadro(); vivo(); } if (eu.antes) eu.vestidos = eu.onde; // (whoever is before the eye, the new ones are made ready too: «Agora» answers at once)
  }
  // THE LIFE is the parts' own: each is asked with the second (c.t), with the eye that looks at them, and with how much each has seen it
  function vive(eu, dt) {
    const GP = eu.GP, T = R3().three(), P = eu.posa; eu.t += dt; const t = P && P.t !== undefined ? P.t : relogio(eu, dt), olho = eu.ve ? new T.Vector3(...eu.ve.e) : null; GP.pose = (P && P.vida) || ''; GP.descansa = true;
    for (const n in GP.grupos) { const q = GP.grupos[n]; q.t = t; q.olho = olho; q.visita = visita(eu, n, q, dt); } GP.U.gpT.value = P && P.t !== undefined ? P.t : eu.t; for (const d of Object.values(GP.partes)) if (d.cada) for (const q of Object.values(GP.grupos)) d.cada(q);
  }
  // THE SCENE'S CLOCK: its sixteen seconds run from the moment one arrives. Then the two rest by the fire for as long (cena.js, descanso), round and round, and whoever has let go of them for a while sees it again, from the first second.
  // (Both begin and end in the same place, with the same breath.) Without a score it is the twenty seconds of vida.js
  function relogio(eu, dt) { const C = eu.GP.cena, dura = (C && C.dura) || 20; eu.s = (eu.s || 0) + dt; if (!C || !C.descanso) eu.s %= dura; else if (eu.s >= 2 * dura && eu.parado > 5 && Math.floor(eu.s / dura) > Math.floor((eu.s - dt) / dura)) eu.s %= dura; return eu.s; }
  // THE EYES THAT FIND WHO COMES NEAR: the one whose face the hand came to finds the visitor after a moment — the eyes at once, the head after them —, holds the look some seconds, goes back to what it was, and finds one again. From behind, or too far to the
  // side, nobody turns. (For a photograph: posa, visita: 'pai' or 'filha')
  const VE = { perto: 1.6, largo: 54, demora: 0.35, olha: 6.4, larga: 3.4 }; // (metres; degrees from the way the breast faces; seconds)
  function visita(eu, n, q, dt) {
    const V = eu.visitas || (eu.visitas = {}), w = V[n] || (V[n] = { olhos: 0, cabeca: 0, cara: 0, v: 0, ha: 0, t: 0 }), P = eu.posa, o = eu.olho; if (P) return P.visita === n ? { olhos: 1, cabeca: 1, cara: 1, t: P.t || 0 } : null; if (!eu.ve) return null;
    const folga = w.ha ? 1.18 : 1, a = Math.atan2(eu.ve.e[0] - eu.pe[0], eu.ve.e[2] - eu.pe[2]) - eu.vira - q.grupo.rotation.y, g = Math.abs(Math.atan2(Math.sin(a), Math.cos(a))) / RAD; w.ha = o.dl < VE.perto * folga && g < VE.largo * folga && (n === 'filha' ? o.af > 0 : o.af < 0) ? w.ha + dt : 0;
    const k = w.ha - VE.demora, quer = k > 0 && k % (VE.olha + VE.larga) < VE.olha ? 1 : 0; w.t += dt; w.olhos += (quer - w.olhos) * (1 - Math.exp(-(quer ? 30 : 12) * dt)); w.cara += (quer - w.cara) * (1 - Math.exp(-3.2 * dt));
    const m = quer ? 4.8 : 3.9; for (let r = dt; r > 0; r -= 0.02) { const d = Math.min(r, 0.02); w.v += ((quer - w.cabeca) * m * m - 2 * m * w.v) * d; w.cabeca += w.v * d; } return w.olhos + w.cabeca + w.cara > 1e-3 ? w : null; // (a head is heavy: it starts slowly and stops slowly)
  }
  // THE FIRE MOVES ON THEM: the light part lays the flames still; each trembles here as the game's own burn, by a slow noise of three waves (js/fx3d.js shakes its lamps by a chance a frame, that on a face is a grain)
  function treme(eu) {
    const GP = eu.GP, U = GP.U, q = eu.posa; if (GP.chave !== 'fogo' || (q && !q.treme)) return; const t = q && q.t !== undefined ? q.t : eu.t, P = U.gpPc.value;
    for (let i = 0; i < P.length / 4; i++) { const f = 1 + 0.085 * (Math.sin(t * 5.3 + i * 2.1) * 0.5 + Math.sin(t * 9.7 + i * 4.4) * 0.3 + Math.sin(t * 17.9 + i) * 0.2); for (let j = 0; j < 3; j++) P[i * 4 + j] *= f; }
  }

  // ------------------------------ today's people in the same places ------------------------------
  // «Antes»: the two as the game has drawn its people until now — its own body and its own clothes, dyed the colours of these —, standing where these stand
  const HOJE = { pai: { g: 'm', age: 62, cor: [0.580, 0.470, 0.360] }, filha: { g: 'f', age: 30, cor: [0.215, 0.054, 0.043] } };
  function vesteHoje(eu, q) {
    const D = HOJE[q], P3 = G.People3D, An = G.Anim3D; let de = null, m = 1e9; for (const v of G.S.villagers.values()) { if (v.g !== D.g || !(v.age >= 18)) continue; const f = G.Fac.ofV(v), k = Math.abs(v.age - D.age) + (f && f.civ === 'romano' ? 0 : 100) + (/guerr|sold|capit|rei|lider/.test(v.role || '') ? 50 : 0); if (k < m) { m = k; de = v; } } if (!de) return null;
    const v = Object.assign({}, de, { age: D.age, inside: eu.b.id, sleeping: false, task: null, act: null, carry: null, emo: null, mourn: 0, path: null, moving: false }), L = P3.look(v), tom = k => D.cor.map(x => x * k); L.lod = 0; L.plant = [{ on: 0 }, { on: 0 }]; L.inv = { mao: null, outra: null, costas: null, cinto: null, cabeca: null, corpo: null }; /* (the spear and the hoe of the two whose bodies are lent stay with them) */ if (L.out) L.out = Object.assign({}, L.out, { lin: Object.assign({}, L.out.lin, { cloth: tom(1), over: tom(1), cloak: tom(0.85), trim: tom(0.7), hat: tom(0.85) }) });
    const porte = {}; for (const k of (G.Vida3D && G.Vida3D.PORTE) || []) porte[k] = 0; porte.velho = D.age > 55 ? 0.4 : 0; return { v, L, an: An.memory(), pose: An.POSE0(), porte, t: D.age };
  }
  function deHoje(eu, dt) {
    const P3 = G.People3D, An = G.Anim3D; if (!P3.skin()) return;
    if (eu.antes && eu.GP) { if (!eu.dantes) eu.dantes = { pai: vesteHoje(eu, 'pai'), filha: vesteHoje(eu, 'filha') }; let i = 0;
      for (const q in eu.dantes) { const h = eu.dantes[q]; if (!h) continue; const [x, r] = eu.GP.LUGAR[q], X = eu.pe[0] + Math.cos(eu.vira) * x, Z = eu.pe[2] - Math.sin(eu.vira) * x, Y = eu.chao, yaw = Math.PI / 2 - (eu.vira + r); h.t += dt; h.L.ground = Y; h.L.gnd = null;
        const I = { st: 'idle', t: h.t, sp: 0, yaw, yawV: 0, acc: 0, X, Z, ground: Y, s: h.L.s, run: 0, walk: 0, over: null, drunk: 0, tired: 0, id: h.v.id, porte: h.porte, clock: h.t, lefty: false, ctx: null, lod: 0, tempo: 1, push: 0, humor: 0 }; An.drive(h.an, I, h.pose, h.L, dt); h.pose.lookY = 0; h.pose.gazeX = 0; h.pose.blink = An.blinkAt(h.t, h.v.id); if (An.faceMix) An.faceMix(h, I, h.pose, h.L.mood, h.an, dt); h.L.face = An.faceOf ? An.faceOf(h.pose, h.L) : null;
        P3.body(i++, X, Y, Z, yaw, h.pose, h.L, null); P3.walkers.push([X, Y, Z, 0, 'idle', null, yaw, h.v.id]); } }
  }

  // ------------------------------ the eye ------------------------------
  const FOV = 34.5, PERTO = 0.6, LONGE = 6, CABECA = 1.655, ALTO = 1.85; // (metres: how near, how far; where a face is, and the top of the taller one's hair)
  // from how far the two are whole in this screen
  const cabe = () => { const t = Math.tan(FOV * RAD / 2), a = window.innerWidth / Math.max(1, window.innerHeight); return prende(Math.max(2.1 / (2 * t), 1.24 / (2 * t * a)), 3.38, LONGE); };
  // HOW FAR THE EYE MAY GO each way before a wall, a column or what stands on the floor comes between: the place's own depth, seen once from the middle of the two into four small pictures. [side][height] → metres, and it is never lost at once: the eye comes in before a column, not at it
  const LADOS = 96, ALTOS = 14, BAIXO = -20 * RAD, PASSO = 6 * RAD;
  function tateia(eu) {
    const r = R3(), T = r.three(), rr = r.renderer(), sc = r.scene(), raiz = eu.GP.raiz, W = 48, H = 72, V = 110, ty = Math.tan(V * RAD / 2), P = [eu.pe[0], eu.chao + 1.3, eu.pe[2]], L = new Float32Array(LADOS * ALTOS).fill(9), px = new Uint8Array(W * H * 4), ax = new T.Vector3(), M = new T.Matrix3();
    const rt = new T.WebGLRenderTarget(W, H, { minFilter: T.NearestFilter, magFilter: T.NearestFilter }), cam = new T.PerspectiveCamera(V, 1 / ty, 0.2, 40), vis = raiz.visible, cor = rr.getClearColor(new T.Color()), alfa = rr.getClearAlpha(); raiz.visible = false;
    const m = new T.ShaderMaterial({ side: T.DoubleSide, vertexShader: '#include <common>\nvarying vec3 vP;\nvoid main() {\n#include <begin_vertex>\n#include <project_vertex>\nvP = mvPosition.xyz;\n}\n', fragmentShader: 'varying vec3 vP;\nvoid main() {\nfloat d = min( length( vP ) / 9.0, 0.9999 ) * 255.0;\ngl_FragColor = vec4( floor( d ) / 255.0, fract( d ), 0.0, 1.0 );\n}\n' });
    for (let k = 0; k < 4; k++) {
      // (the game draws only what its own eye has before it: it looks that way first, and paints nothing)
      const v = eu.vira + k * Math.PI / 2; olha(eu, P, [P[0] + Math.sin(v), P[1], P[2] + Math.cos(v)], V); mundo(eu, 0.001, true); cam.position.set(...P); cam.rotation.set(0, v + Math.PI, 0); cam.updateMatrixWorld(true); M.setFromMatrix4(cam.matrixWorld);
      const some = []; sc.traverse(o => { const q = [].concat(o.material || [])[0]; if (o.visible && q && (o.isPoints || o.isSprite || o.isLine || q.transparent || q.depthWrite === false)) { o.visible = false; some.push(o); } }); // (what the eye goes through: air, flames, stains)
      const de = rr.getRenderTarget(), ac = rr.shadowMap.autoUpdate, tm = rr.toneMapping, om = sc.overrideMaterial, bg = sc.background;
      try { rr.shadowMap.autoUpdate = false; rr.toneMapping = T.NoToneMapping; sc.overrideMaterial = m; sc.background = null; rr.setClearColor(0xffffff, 1); rr.setRenderTarget(rt); rr.clear(true, true, true); rr.render(sc, cam); rr.readRenderTargetPixels(rt, 0, 0, W, H, px); }
      finally { sc.overrideMaterial = om; sc.background = bg; rr.setClearColor(cor, alfa); rr.setRenderTarget(de); rr.shadowMap.autoUpdate = ac; rr.toneMapping = tm; for (const o of some) o.visible = true; }
      for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
        const o = (j * W + i) * 4, d = (px[o] + px[o + 1] / 255) / 255 * 9; ax.set((i + 0.5) / W * 2 - 1, ((j + 0.5) / H * 2 - 1) * ty, -1).normalize().applyMatrix3(M); const a = lado(Math.atan2(ax.x, ax.z) - eu.vira) | 0, b = Math.floor((Math.asin(ax.y) - BAIXO) / PASSO);
        for (let u = -1; u < 2; u++) for (let e = b - 1; e < b + 2; e++) { const q = ((a + u + LADOS) % LADOS) * ALTOS + e; if (e >= 0 && e < ALTOS && d < L[q]) L[q] = d; }
      }
    }
    raiz.visible = vis; rt.dispose(); m.dispose();
    for (const s of [1, -1]) for (let i = 0; i < LADOS * 2; i++) { const a = (s * i % LADOS + LADOS) % LADOS, z = (a - s + LADOS) % LADOS; for (let e = 0; e < ALTOS; e++) L[a * ALTOS + e] = Math.min(L[a * ALTOS + e], L[z * ALTOS + e] + 0.22); } eu.livre = L;
  }
  const lado = g => ((g / (2 * Math.PI)) % 1 + 1) % 1 * LADOS; // (an angle round them → which of the sides)
  function livre(eu, g, e) { const L = eu.livre; if (!L) return LONGE; const a = lado(g) - 0.5, b = prende((e - BAIXO) / PASSO - 0.5, 0, ALTOS - 1.001), i = Math.floor(a), j = Math.floor(b), u = a - i, v = b - j, q = (x, y) => L[((x + LADOS) % LADOS) * ALTOS + y]; return Math.max(PERTO, mix(mix(q(i, j), q(i + 1, j), u), mix(q(i, j + 1), q(i + 1, j + 1), u), v) - 0.32); }
  // the eye goes to where the hands sent it; far off it takes the two whole, a little from above; as it comes near it rises to the faces, and to the face of the one it was sent to. Left alone, after some seconds, it goes slowly by itself, from one side of their front to the other
  function anda(eu, dt) {
    const o = eu.olho, P = eu.posa; if (P && P.dist) { const so = eu.GP.grupos[P.quem], T = R3().three(), alvo = new T.Vector3(0, 1.66 + (P.alto || 0), 0.02).applyMatrix4(so ? so.grupo.matrixWorld : eu.GP.raiz.matrixWorld), a = (P.grau || 0) * RAD + eu.GP.raiz.rotation.y + (so ? so.grupo.rotation.y : 0), t = P.tomba === undefined ? 0.03 : P.tomba, d = P.dist; olha(eu, [alvo.x + Math.sin(a) * Math.cos(t) * d, alvo.y + Math.sin(t) * d, alvo.z + Math.cos(a) * Math.cos(t) * d], alvo.toArray(), P.fov || 30); return; }
    if (!eu.dedos.size) { eu.parado += dt; o.ag += o.vg * dt; o.vg *= Math.exp(-3.2 * dt); if (eu.parado > 5) { const k = suave(5, 9, eu.parado), g = o.ag - Math.round(o.ag / (2 * Math.PI)) * 2 * Math.PI; if (Math.abs(g) > 0.95) eu.rumo = -Math.sign(g); o.ag += (eu.rumo || 1) * 0.055 * k * dt; } }
    const s = 1 - Math.exp(-11 * dt); o.g += (o.ag - o.g) * (1 - Math.exp(-18 * dt)); o.d += (o.ad - o.d) * s; o.f += (o.af - o.f) * (1 - Math.exp(-5 * dt)); o.e += (o.ae - o.e) * s;
    const e = prende(alto(o.d) + o.e, -0.12, 1.0), L = Math.min(o.d, livre(eu, o.g, e)); o.dl += (L - o.dl) * (1 - Math.exp(-(L < o.dl ? 26 : 5) * dt)); olha(eu, ...mira(eu, o.g, o.dl, e, o.f), FOV);
  }
  const alto = d => mix(0, 0.19, suave(1.0, 3.2, d)); // (how far from above, by how far off)
  // where the eye is and where it looks: g round them, standing at d, e over them, f to whose face. By where it stands, never by where it was sent: with a wall at its back, or near by the hand, what is cut is below — the heads
  // stay in the picture (L-2898). On a screen that stands their feet are over the words and the buttons
  function mira(eu, g, d, e, f) {
    const x = f * 0.26 * (1 - suave(0.9, 2.3, d)), y = prende(ALTO - 0.9 * (d - (0.26 - Math.abs(x)) * Math.abs(Math.sin(g))) * Math.tan(FOV * RAD / 2), window.innerWidth < window.innerHeight * 0.62 ? 0.80 : 0.91, CABECA), r = eu.vira, // (seen from the side one of them is nearer)
      a = r + g, A = [eu.pe[0] + Math.cos(r) * x + Math.sin(r) * 0.02, eu.chao + y, eu.pe[2] - Math.sin(r) * x + Math.cos(r) * 0.02];
    return [[A[0] + Math.sin(a) * Math.cos(e) * d, Math.max(eu.chao + 0.22, A[1] + Math.sin(e) * d), A[2] + Math.cos(a) * Math.cos(e) * d], A];
  }
  // WHAT IS HEARD is the game's own (js/audio-src.js, F141): the ear is this eye, where it stands and turned as it is, in the hall or under the sky; the sources are the place's — the brazier that burns for the two, the room that answers it, a dog outside
  C.soa = () => !!c && c.fase === 'viva' && !c.perdeu;
  function ouve(eu, rdt) { const A = G.Audio, t = G.Space.TILE, e = eu.ve.e, m = R3().camera().matrixWorld.elements; if (!A || !A.earOf) return; A.ouvido = A.earOf({ x: e[0] / t, y: e[2] / t, rx: m[0], ry: m[2], inside: eu.onde === 'salao' ? eu.b.id : 0 }); const v = G.speed; G.speed = v || 1; try { A.update(rdt); } finally { G.speed = v; } } // (a game that was paused when one came in: its places are silent, and here the fire burns)
  // HOW SHARP: a phone draws the town at three quarters of its screen's points (Média), or less, and a face near would be soft; here there are few things, and they are drawn at the screen's own. Where the frames come under
  // twenty-five a second for some three seconds, it goes down to the quality's own and stays there (not for whoever photographs: posa, prova.nitida)
  const cheio = () => (R3().q === 'baixa' ? 0.8 : 1);
  function nitidez(eu, k) { eu.nitido = k; eu.lento = 0; const P = R3().palco; if (P && P.nitido !== k) { P.nitido = k; R3().escala(); } }
  function folego(eu) { const t = performance.now(), d = t - (eu.tq || t); eu.tq = t; if (eu.posa || eu.presa || eu.nitido <= eu.qual.scale) return; eu.lento = Math.max(0, eu.lento + (d > 40 ? Math.min(d, 250) : -2 * d)); if (eu.lento > 3000) nitidez(eu, 0); }
  // a picture of the scene as it lives (what of the hall is still to come has more of each frame until it is there — with the frame's own share it took minutes on a slow machine, by the wrong light —, and those frames are not counted against the screen)
  function desenha(eu, rdt) { anda(eu, rdt); eu.GP.raiz.visible = !eu.antes; if (!eu.antes) { vive(eu, rdt); luz(eu); } else eu.t += rdt; mundo(eu, rdt, false); }
  C.frame = function (rdt) {
    const eu = c; if (!eu || eu.perdeu) return; if (eu.fase === 'viva') { if (R3().Q() !== eu.qual) { abre(eu); return; } if (++eu.mal > 4) { falhou(eu, new Error('a cena quebra a cada quadro')); return; } if (eu.tarde) { R3().folga = 8; eu.tq = performance.now(); eu.lento = 0; } else folego(eu); desenha(eu, rdt); chegouTarde(eu); ouve(eu, rdt); eu.mal = 0; } else if (eu.fase === 'lugar') esperaLugar(eu, rdt); // (another picture chosen, or given by the brake: the hall is made again for it, and so are they)
  };
  // (for whoever photographs or proves: the eye held as the stage's photographer holds it — { quem, grau, dist, fov, alto, tomba } —, the second t, the pose vida and who looks at the eye, visita; the flames are held still, as hers are, but for treme: 1, a film's; null lets it go)
  C.posa = p => { if (c) { c.posa = p; if (p) nitidez(c, cheio()); } };
  C.vaiPara = async function (lugar) {
    const eu = c; if (!eu || eu.fase !== 'viva' || !LUGARES[lugar] || lugar === eu.onde) return; eu.onde = lugar; const vez = eu.vez = (eu.vez || 0) + 1, vivo = () => { if (c !== eu || eu.vez !== vez) throw new Error('saiu'); }; eu.fase = 'abre'; eu.passos = { arquivos: 1, mundo: 1, motor: 1, pai: 1, filha: 1 }; cortina(eu, true); diz(eu, LUGARES[lugar].vai); andou(eu, 'motor', 1);
    try { await quadro(); vivo(); eu.GP.raiz.visible = false; await poeLugar(eu, vivo); await lugarFirme(eu, vivo); assenta(eu); await acostuma(eu, vivo); eu.fase = 'viva'; cortina(eu, false); botoes(eu); } catch (e) { if (c === eu && eu.vez === vez) falhou(eu, e); }
  };
  // (today's people have programmes of their own, and a phone takes its time to make them: the first time they are asked for in a place, the curtain says so. The opening does not wait for them)
  C.antes = async function (on) {
    const eu = c; if (!eu || eu.fase !== 'viva') return; if (!on || eu.vestidos === eu.onde) { eu.antes = !!on; botoes(eu); dica(eu); return; }
    const vez = eu.vez = (eu.vez || 0) + 1, vivo = () => { if (c !== eu || eu.vez !== vez) throw new Error('saiu'); }; eu.fase = 'abre'; eu.passos = { arquivos: 1, mundo: 1, motor: 1, salao: 1, pai: 1, filha: 1 }; cortina(eu, true); diz(eu, 'Vestindo os dois como o jogo desenha a gente hoje'); andou(eu, 'luz', 0.4);
    try { await quadro(); vivo(); eu.antes = true; for (let k = 0; k < 2; k++) { desenha(eu, 0.02); andou(eu, 'luz', 0.7 + 0.3 * k); await quadro(); vivo(); } eu.vestidos = eu.onde; eu.fase = 'viva'; cortina(eu, false); botoes(eu); } catch (e) { if (c === eu && eu.vez === vez) falhou(eu, e); }
  };

  // ------------------------------ the screen ------------------------------
  const avisa = t => { if (G.Abertura && G.Abertura.on() && G.Main.mode === 'menu') { G.UI.closeModal(); G.Abertura.diz(t, 9); } else G.UI.toast('A gente nova', t, 'skull'); };
  let tDica = 0, tFim = 0;
  function tela() {
    clearTimeout(tFim); const velha = gid('gente-cena'); if (velha) velha.remove(); const e = document.createElement('div'); e.id = 'gente-cena'; e.className = 'gc-fechada'; e.setAttribute('role', 'dialog'); e.setAttribute('aria-label', 'A gente nova');
    e.innerHTML = '<div class="gc-cortina"><div class="gc-foto"></div><div class="gc-diz"><b>A gente nova</b><span></span><i class="gc-fio"><u></u></i><div class="gc-erro"><button data-g="outra">Tentar outra vez</button></div></div></div><p class="gc-dica"></p><div class="gc-botoes"><button data-g="lugar"></button><button data-g="antes"></button><button data-g="volta">Voltar</button></div>';
    document.body.appendChild(e); e.addEventListener('click', q => { const b = q.target.closest('[data-g]'); if (!b || !c) return; if (G.Audio) { G.Audio.init(); G.Audio.play('click'); } const g = b.dataset.g; if (g === 'volta') C.sai(); else if (g === 'lugar') C.vaiPara(c.onde === 'salao' ? 'rua' : 'salao'); else if (g === 'antes') C.antes(!c.antes); else if (g === 'outra') abre(c); });
    maos(e);
  }
  function fecha() { const e = gid('gente-cena'); clearTimeout(tDica); if (!e) return; e.classList.add('gc-sai'); tFim = setTimeout(() => e.remove(), 500); }
  function cortina(eu, on) { const e = gid('gente-cena'); if (!e) return; if (on && G.Abertura.figura) e.querySelector('.gc-foto').style.backgroundImage = `url("${G.Abertura.figura(POVO, LUGARES[eu.onde].figura)}")`; e.classList.toggle('gc-fechada', on); e.classList.remove('gc-falta'); if (on) { clearTimeout(tDica); e.classList.remove('gc-dica-on'); andou(eu, 'mundo', 0); } else dica(eu); }
  function diz(eu, t, mal) { const e = gid('gente-cena'); if (!e) return; e.querySelector('.gc-diz span').textContent = t; e.classList.toggle('gc-falta', !!mal); }
  function botoes(eu) { const e = gid('gente-cena'); if (!e) return; e.querySelector('[data-g="lugar"]').textContent = eu.onde === 'salao' ? 'Na rua, ao meio-dia' : 'No salão, à noite'; const a = e.querySelector('[data-g="antes"]'); a.textContent = eu.antes ? 'Agora' : 'Antes'; a.setAttribute('aria-pressed', String(eu.antes)); }
  // (one line says what this is and what the hand does, once, and goes; today's two have theirs)
  function dica(eu) {
    const e = gid('gente-cena'); if (!e) return; clearTimeout(tDica); if (!eu.antes && eu.dito) { e.classList.remove('gc-dica-on'); return; } const toque = matchMedia('(pointer: coarse)').matches; if (!eu.antes) eu.dito = 1;
    e.querySelector('.gc-dica').textContent = eu.antes ? 'Os mesmos dois, como o jogo desenha a gente hoje.' : `Um pai e a filha, a primeira gente nova do jogo. ${toque ? 'Um dedo gira, dois aproximam.' : 'Arraste para girar; a roda do mouse aproxima.'}`; e.classList.add('gc-dica-on'); tDica = setTimeout(() => e.classList.remove('gc-dica-on'), eu.antes ? 5000 : 9000);
  }

  // ------------------------------ the hands ------------------------------
  // one finger, or the mouse held, turns round them and lifts the eye; two fingers, or the wheel, come nearer — to the one under them
  function maos(e) {
    const meio = eu => { const P = [...eu.dedos.values()]; return P.length < 2 ? null : { x: (P[0].x + P[1].x) / 2, y: (P[0].y + P[1].y) / 2, l: Math.max(20, Math.hypot(P[0].x - P[1].x, P[0].y - P[1].y)) }; };
    // (whose side of the picture the hand is on: the two change sides when seen from behind. In the middle, the one already looked at; at first, the one who stands nearer the eye — never the gap between the two)
    const manda = (eu, x) => { const k = (x / window.innerWidth - 0.5) * 2, o = eu.olho; if (Math.abs(k) >= 0.06) o.af = Math.sign(k) * (Math.cos(o.g) < 0 ? -1 : 1); else if (!o.af) o.af = Math.sin(o.g) > 0 ? 1 : -1; }, chega = (eu, k) => { eu.olho.ad = prende(eu.olho.ad * k, PERTO, LONGE); eu.parado = 0; };
    e.addEventListener('pointerdown', q => { const eu = c; if (!eu || eu.fase !== 'viva' || q.target.closest('button')) return; q.preventDefault(); if (G.Audio) G.Audio.init(); /* (a browser gives a voice only to a page that was touched: by the address, this is the first touch) */ if (e.setPointerCapture) e.setPointerCapture(q.pointerId); eu.dedos.set(q.pointerId, { x: q.clientX, y: q.clientY }); eu.par = meio(eu); if (eu.par) manda(eu, eu.par.x); eu.olho.vg = 0; eu.parado = 0; });
    e.addEventListener('pointermove', q => { const eu = c, p = eu && eu.dedos.get(q.pointerId); if (!p) return; const dx = q.clientX - p.x, dy = q.clientY - p.y, t = performance.now(); p.x = q.clientX; p.y = q.clientY; eu.parado = 0; const k = Math.PI * 1.15 / Math.max(420, Math.min(1100, window.innerWidth)); if (eu.dedos.size === 1) { eu.olho.ag -= dx * k; eu.olho.ae = prende(eu.olho.ae + dy * k * 0.6, -0.3, 0.75); const s = Math.max(1, t - (p.t || t - 16)) / 1000; eu.olho.vg = prende(mix(eu.olho.vg, -dx * k / s, 0.4), -3, 3); p.t = t; } else { const m = meio(eu); if (m && eu.par) { chega(eu, eu.par.l / m.l); eu.olho.ag -= (m.x - eu.par.x) * k * 0.6; } eu.par = m; } });
    const solta = q => { const eu = c; if (!eu || !eu.dedos.delete(q.pointerId)) return; eu.par = meio(eu); eu.parado = 0; for (const p of eu.dedos.values()) p.t = 0; }; for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) e.addEventListener(n, solta);
    e.addEventListener('wheel', q => { q.preventDefault(); const eu = c; if (!eu || eu.fase !== 'viva') return; if (q.deltaY < 0) manda(eu, q.clientX); chega(eu, Math.exp(prende(q.deltaY * (q.deltaMode ? 30 : 1), -240, 240) * (q.ctrlKey ? 0.01 : 0.0014))); }, { passive: false }); e.addEventListener('contextmenu', q => q.preventDefault());
  }
  // the keys are the scene's while it is on (none reaches the game behind it), the screen that turns keeps them as large in it, and the card taken away is waited for
  function ouveTela(eu) {
    const poe = (o, n, f) => { o.addEventListener(n, f, true); (eu.ouve = eu.ouve || []).push([o, n, f]); }, cv = R3().canvas(); let cabia = cabe();
    poe(window, 'keydown', q => { if (c !== eu || q.ctrlKey || q.metaKey || q.altKey || /^F\d/.test(q.key) || q.key === 'Tab') return; q.stopImmediatePropagation(); const o = eu.olho, k = q.key; if (k === 'Escape') C.sai(); else if (eu.fase === 'viva') { if (k === 'ArrowLeft') o.ag -= 0.16; else if (k === 'ArrowRight') o.ag += 0.16; else if (k === 'ArrowUp' || k === '+' || k === '=') { if (!o.af) o.af = Math.sin(o.g) > 0 ? 1 : -1; o.ad = prende(o.ad * 0.86, PERTO, LONGE); } else if (k === 'ArrowDown' || k === '-') o.ad = prende(o.ad / 0.86, PERTO, LONGE); else return; q.preventDefault(); eu.parado = 0; } });
    poe(window, 'keyup', q => { if (c === eu) q.stopImmediatePropagation(); });
    poe(window, 'resize', () => { const n = cabe(); eu.olho.ad = prende(eu.olho.ad * n / cabia, PERTO, LONGE); cabia = n; });
    poe(cv, 'webglcontextlost', () => { eu.perdeu = true; eu.vez++; cortina(eu, true); diz(eu, 'A placa de vídeo parou por um instante'); });
    poe(cv, 'webglcontextrestored', () => { setTimeout(() => { if (c !== eu) return; eu.perdeu = false; G.Build3D.insideClear(); abre(eu); }, 0); });
    // (a page put away is saved as the world is, not at the hour of the scene: before main.js's own ears)
    if (eu.casa) { const some = () => G.Passeio.relogio(eu.hora), volta = () => { if (c === eu) G.Passeio.hora(LUGARES[eu.onde].hora); }; poe(window, 'pagehide', some); poe(window, 'visibilitychange', () => (document.hidden ? some() : volta())); }
  }

  C.prova = { destrama, remete, deHoje, relogio, visita, VE, outra: () => abre(c), ate: g => mira(c, g, Math.min(LONGE, livre(c, g, alto(LONGE))), alto(LONGE), 0)[0], mira, alto, cabe, FOV, nitida: on => { if (c) { c.presa = !!on; if (on) nitidez(c, cheio()); } } }; // (qa/visual/gente-cena.js asks them in Node)
  // the address with #gente-nova goes straight there: as the game starts (after the opening's own birth, main.js), or with the game already open; and the way back of the browser, or of the phone, leaves it
  const chama = () => { if (location.hash === '#gente-nova') C.entra('link'); else if (c && c.de === 'link') C.sai(); };
  window.addEventListener('jogo', chama); window.addEventListener('hashchange', chama);
})(window.G);
