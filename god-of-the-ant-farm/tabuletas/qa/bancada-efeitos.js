'use strict';
// a bancada dos efeitos: cada um pelo nome, entre duas tabuletas numa mesa; devagar; e a folha dos quadros dele
(async () => {
  for (const n of LISTA) { const ok = await fetch('../js/' + n + '.js', { method: 'HEAD' }).then(r => r.ok, () => false);
    if (ok) await new Promise(k => { const s = document.createElement('script'); s.src = '../js/' + n + '.js'; s.onload = s.onerror = k; document.head.append(s); }); }
  const T = window.T, E = T.Efeitos, C = T.Cena, V3 = THREE.Vector3, q = new URLSearchParams(location.search); 
  C.manual = q.has('manual'); if (q.has('nu')) document.body.classList.add('nu'); await C.abre(document.getElementById('tela')); if (q.has('nivel')) C.qualidade = +q.get('nivel'); if (q.has('calmo')) E.calmo = true;
  const B = window.BANCADA = { povo: q.get('povo') || 'romano', tab: [] };
  const CARTAS = { romano: 'romano.jupiter', grego: 'grego.medusa', egipcio: 'egipcio.anubis', nordico: 'nordico.thor', asteca: 'asteca.quetzalcoatl', classico: 'classico.gilgamesh',
    formigas: 'formigas.rainha' };
  B.mesa = async (povo, o) => {
    o = o || {}; B.povo = povo || B.povo; for (const t of B.tab) t.solta(); B.tab = []; const m = C.marcas(), outro = o.outro || (B.povo === 'grego' ? 'romano.marte' : 'grego.medusa');
    if (C.lugar) await C.lugar(o.lugar || B.povo).catch(() => { }); if (T.Tabuleta.prepara) await T.Tabuleta.prepara([CARTAS[B.povo], outro]);
    [[CARTAS[B.povo], m.minha], [outro, m.dela]].forEach(([id, p], i) => { const t = T.Tabuleta.nova(id, {}); t.obj.rotation.x = -Math.PI / 2; t.obj.position.set(p.x, m.chao + .0375, p.z);
      C.cena.add(t.obj); B.tab[i] = t; });
    await Promise.race([Promise.all(B.tab.map(t => t.pronta)), T.espera(20000)]);
    if (!q.has('deitada')) return B.duelo();
    if (o.perto) { const a = m.altar; B.tab[0].obj.position.set(a.x - (m.pe ? 0 : .7), .06, a.z + (m.pe ? .95 : 0)); B.tab[1].obj.position.set(a.x + (m.pe ? 0 : .7), .06, a.z - (m.pe ? .75 : 0)); }
  };
  // o duelo como a mesa o faz: as duas de pé diante do olho, lado a lado, por cima do altar
  B.duelo = () => {
    const r = C.canvas.getBoundingClientRect(), W = r.width, H = r.height, pe = W < H * 1.05, u = pe ? Math.min(W / 390, H / 700) : Math.min(H / 810, W / 1100), fov = pe ? 36 : 32,
      larga = Math.min(W, 560 * u), S = (pe ? 118 : 205) * u * 1.18, a = 55 * Math.PI / 180, tv = Math.tan(fov * Math.PI / 360);
    const F = H / 2 / tv, D = F / S, A = C.marcas().altar.clone(), f = new V3(0, -Math.sin(a), -Math.cos(a)), up = new V3(0, Math.cos(a), -Math.sin(a)), dy = (H * .12 - 6 * u) / F * D,
      p = A.clone().addScaledVector(up, -dy); C.camara({ c: [p.x, p.y, p.z], w: .01, h: D * 2 * tv / (Math.sin(a) * .35 + .65), inc: 55, fov }, .01); for (let i = 0; i < 3; i++) C.quadro(.02);
    const cam = C.camera, P = cam.projectionMatrix.elements, w = pe ? larga * .385 : 280 * u, L = pe ? [[W / 2 + larga * .235, H * .43], [W / 2 - larga * .235, H * .375]]
      : [[W / 2 + 180 * u, H * .42], [W / 2 - 180 * u, H * .385]], d = W * P[0] / (2 * w); if (!cam.parent) C.cena.add(cam);
    B.tab.forEach((t, i) => { cam.add(t.obj); t.obj.rotation.set(0, 0, i ? .035 : -.035); t.obj.position.set((2 * L[i][0] / W - 1) * d / P[0], (1 - 2 * L[i][1] / H) * d / P[5], -d); });
      cam.updateMatrixWorld(true);
  };
  B.arma = (nome, o) => Object.assign({ povo: B.povo, de: B.tab[0], para: B.tab[1], tabuletas: B.tab, forca: 3, altar: new V3().copy(C.marcas().altar) }, B.caso && B.caso(nome) || {}, o || {});
  // a arca: sem as duas do duelo, com o olho que as telas usam para ela
  let ultimoCaso = ''; B.caso = nome => { if (ultimoCaso === 'arca' && nome !== 'arca') B.duelo(); ultimoCaso = nome;
    const so = !(/[?&]duelo/.test(location.search) && /^milagre-/.test(nome)) && /^(arca|vitoria|derrota|milagre-|oferenda-desce|conjunto|dobra)/.test(nome); for (const t of B.tab) t.obj.visible = !so;
    if (nome === 'arca') { C.camara('arca', .01); for (let i = 0; i < 3; i++) C.quadro(.02);
    const R = (q.get('rar') || 'incomum,rara,unica').split(','), meus = r => Object.values(T.CARTAS).filter(x => x.povo === B.povo && x.rar === r);
      return { para: null, de: null, tabuletas: null, tipo: q.get('tipo') || 'bronze', raridades: R, ids: R.map((r, i) => (meus(r)[i % Math.max(meus(r).length, 1)] || {}).id || null) }; } return {}; };
  // '+nome' é um dos que ficam (T.Efeitos.poe) na minha tabuleta
  B.toca = (nome, o) => { if (nome[0] !== '+') return E.toca(nome, B.arma(nome, o)); B.caso(nome);
    const tira = E.poe(nome.slice(1), B.tab[0].obj, Object.assign({ povo: B.povo, tabuleta: B.tab[0] }, o || {})); return { ato: { dura: 2.4, ve: 1 }, tira }; };
  if (q.has('manual') && !q.has('onda')) E.onda = () => { };                                                      // (parada, a onda da cena não anda)
  B.anda = (s, passo) => { passo = passo || 1 / 40; const d = C.Luz && C.Luz.desenha; if (d) C.Luz.desenha = () => { };
    for (let t = 0; t < s - 1e-6; t += passo) { if (d) C.quadro(Math.min(passo, s - t)); else E.passo(Math.min(passo, s - t)); } if (d) C.Luz.desenha = d; };
  B.pose = async (p, s) => { C.camara(p, s || .01); if (C.manual) for (let i = 0; i < 3; i++) C.quadro(.02); else await T.espera(60); };
  // a folha: os quadros de um efeito nos instantes pedidos, lado a lado num só desenho
  B.folha = async (nome, o, tempos, col, corte) => {
    const cv = C.renderer.domElement; E.limpa(); B.anda(1.2, .1); E.semente(7); const a = nome ? B.toca(nome, o) : null; const dur = a && a.ato ? a.ato.dura / a.ato.ve : 1;
      tempos = tempos || [.08, .2, .32, .44, .56, .7, .84, .97].map(k => k * dur); col = col || 4;
    const L = corte ? corte[2] : 1, H = corte ? corte[3] : 1, w = Math.round(cv.width * L), h = Math.round(cv.height * H), f = document.createElement('canvas'), z = Math.min(1, 480 / w);
      f.width = Math.round(w * z) * col; f.height = Math.round(h * z) * Math.ceil(tempos.length / col); const g = f.getContext('2d'); let t = 0; const cont = [];
    for (let i = 0; i < tempos.length; i++) { const d = tempos[i] - t; if (d > .012) B.anda(d - .01); t = tempos[i]; C.renderer.info.reset(); const n0 = E.conta(); C.quadro(.01);
      cont.push(tempos[i].toFixed(2) + ': g' + n0.graos + ' c' + n0.cartoes + ' f' + n0.fitas + ' o' + n0.objetos + ' d' + C.renderer.info.render.calls);
      g.drawImage(cv, corte ? cv.width * corte[0] : 0, corte ? cv.height * corte[1] : 0, w, h, (i % col) * w * z, Math.floor(i / col) * h * z, w * z, h * z); g.fillStyle = '#ffd98a';
      g.font = '600 15px system-ui'; g.fillText((i ? '' : (nome || '') + '  ') + tempos[i].toFixed(2), (i % col) * w * z + 6, Math.floor(i / col) * h * z + 18); if (i % 3 === 2) await 0; }
    B.ultima = cont; return f;
  };
  B.png = async (nome, o, tempos, col, corte) => {
    if (nome === 'arca') { const R = B.caso('arca'), tt = R.raridades.map((_, i) => T.Tabuleta.nova(R.ids[i], { povo: B.povo })); await Promise.race([Promise.all(tt.map(t => t.pronta)), T.espera(20000)]);
      o = Object.assign({ tabuletas: tt }, o || {}); }
    const f = await B.folha(nome, o, tempos, col, corte); const r = f.toDataURL('image/jpeg', .88); if (T.Efeitos) E.limpa();
    if (nome === 'arca') for (const t of o.tabuletas) { t.obj.removeFromParent(); t.solta(); } return r; };
  await B.mesa(B.povo); await E.prepara(); if (q.has('deitada') || q.has('pose')) await B.pose(q.get('pose') || 'duelo'); else B.duelo();
  // a mão
  const pv = document.getElementById('povo'), ps = document.getElementById('pose'), pa = document.getElementById('painel');
    for (const p in E.PALETA) pv.append(new Option(p, p, p === B.povo, p === B.povo)); for (const p of ['duelo', 'mesa', 'altar', 'escolha', 'fim', 'arca', 'titulo']) ps.append(new Option(p));
  pv.onchange = () => B.mesa(pv.value); ps.onchange = () => B.pose(ps.value, .6); document.getElementById('lento').oninput = e => E.pressa(+e.target.value);
    for (const n of E.nomes()) { const b = document.createElement('button'); b.textContent = n; b.onclick = () => B.toca(n); pa.append(b); }
  for (const n in E.FICAM) { const b = document.createElement('button'); let tira = null; b.textContent = '+ ' + n;
    b.onclick = () => { if (tira) { tira(); tira = null; } else tira = E.poe(n, B.tab[0], { povo: B.povo }); }; pa.append(b); }
  const lp = document.createElement('button'); lp.textContent = 'limpa'; lp.onclick = () => E.limpa(); pa.append(lp);
    setInterval(() => { if (!C.manual) { const c = E.conta(); document.getElementById('conta').textContent = c.graos + ' grãos, ' + c.cartoes + ' cartões, ' + (C.renderer.info.render.calls)
    + ' chamadas'; } }, 500);
  window.PRONTA = true;
})().catch(e => T.erro('bancada', e));
