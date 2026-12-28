// gente-custo: os tetos da gente e dos bichos (o contrato §5.3, D-1411; os números são do G.Niveis.TETO), contados sem placa. Em Node.
//   c1  a escada cheia cabe no teto: em cada qualidade, os lugares de cada nível vezes os triângulos dele
//   c2  a praça da metrópole ao meio-dia e uma manada no campo, desenhadas como o jogo desenha: triângulos, sombra e chamadas da gente e dos bichos (o G.Medidor.conta
//       da cena), nas quatro qualidades, contra o teto. Com a chave em 'nova' e um corpo novo aberto (um pacote «gente:corpo-…» pronto no G.Gente3D) passar do teto é
//       falha; enquanto a gente é a de hoje a prova diz quanto ela gasta e onde passa — é a linha de base
//   c4  a própria cobrança: com um «gente:corpo-1» aberto e a chave em 'nova', a praça que hoje passa do teto reprova (não reprovava: a prova procurava «corpo:…», nome que nenhum pacote tem)
//   c3  o processador por quadro (só vale com a máquina livre: dito, nunca cobrado)
//   node qa/visual/gente-custo.js                                                 (≈ 1 min com a máquina livre; ONLY=c1 num segundo)
//   bash qa/navegador.sh node qa/visual/gente-custo.js tela PASTA [jogo=PASTA]    as imagens que cada material de gente e de bicho lê, contadas no programa que a placa
//       compilou (nunca mais de 14: regra 856) — a parte «imagens» do qa/visual/medidor-tela.js. Os milissegundos da placa são do F2 → Inspeção, na máquina do dono
'use strict';
const path = require('path');
if (process.argv[2] === 'tela') { process.env.ONLY = 'imagens'; return void require('./medidor-tela.js'); }
const ONLY = (process.env.ONLY || '').split(',').filter(Boolean), quer = k => !ONLY.length || ONLY.includes(k);
let ruins = 0; const ok = (k, c, t) => { console.log(`${c ? 'ok    ' : 'FALHOU'} ${k} ${t}`); if (!c) ruins++; }; const mil = n => (n / 1e3).toFixed(0);
const QS = ['baixa', 'media', 'alta', 'ultra'];
if (quer('c1')) { global.window = global; const g = global.G; global.G = { worldHooks: [] }; require('vm').runInThisContext(require('fs').readFileSync(path.join(__dirname, '..', '..', 'js', 'niveis3d.js'), 'utf8')); const Nv = G.Niveis; global.G = g;
  for (const q of QS) { const L = Nv.ESCADA.quantos[q].map((n, i) => n * Nv.ESCADA.tris[q][i]), s = L.reduce((a, b) => a + b, 0); ok('c1', s <= Nv.TETO[q].gente, `${q}: ${L.map(mil).join(' + ')} = ${mil(s)} mil triângulos, teto ${mil(Nv.TETO[q].gente)}`); } }
// is the new body the one drawn? (by the key, and by the name the packs have: js/gente3d.js; to fill the ceiling with today's body is not a fault)
const corpoNovo = () => { const P = G.Gente3D.pacotes(); return G.Gente3D.nova === 'nova' && Object.keys(P).some(k => /^gente:corpo-/.test(k) && P[k].st === 'pronto'); }, passa = (tem, P) => tem && (!corpoNovo() || !P.length);
if (quer('c2') || quer('c4')) {
  let cam = null; const { G, M, scene, THREE } = require('./tres-node.js').load({ qa: false, medidor: 1, camera: () => cam }); const P3 = G.People3D, TL = G.Space.TILE, HM = G.Space.HM; cam = new THREE.PerspectiveCamera(60, 16 / 9, 0.1, 1600);
  const S = M.pronto(process.env.WORLD || 'metropole'); let g = 0; while (Math.abs(S.time - 0.46) > 0.02 && g++ < 400) M.viver(1);
  const V = [...S.villagers.values()].filter(v => !v.inside && !v.aboard); let best = null; for (const v of V) { let n = 0; for (const o of V) if (Math.hypot(o.x - v.x, o.y - v.y) < 6) n++; if (!best || n > best[0]) best = [n, v.x, v.y]; }
  // (the herd: open ground far from the towns, forty of the savanna's round the eye)
  const NN = S.w || G.W.N || Math.sqrt(S.type.length); let campo = null; for (let y = 10; y < NN - 10; y += 4) for (let x = 10; x < NN - 10; x += 4) { let b = 0; for (let j = -5; j <= 5; j++) for (let i = -5; i <= 5; i++) { const t = S.type[G.W.idx(x + i, y + j)]; if ((t === G.T.GRASS || t === G.T.MEADOW) && !S.treeAt[G.W.idx(x + i, y + j)]) b++; } let dc = 40; for (const s of S.settlements.values()) dc = Math.min(dc, Math.hypot(s.cx - x, s.cy - y)); const n = b + dc; if (!campo || n > campo[0]) campo = [n, x + 0.5, y + 0.5]; }
  for (let k = 0; k < 60; k++) { const a = k * 2.4, d = 2 + Math.sqrt(k) * 1.2, x = campo[1] + Math.cos(a) * d, y = campo[2] + Math.sin(a) * d; if (G.W.inb(x, y) && S.type[G.W.idx(x, y)] > G.T.RIVER) G.Animals.spawn(['zebra', 'bison', 'deer', 'cavalo'][k & 3], x, y, { grown: 1 }); }
  let ultimos = []; if (quer('c2')) {
  for (const [nome, x, y] of [['praça', best[1], best[2]], ['manada', campo[1], campo[2]]]) for (const q of QS) { G.Realm.setQuality(q); P3.clear(); const Y = G.W.groundH(x, y) * HM; cam.position.set((x - 3) * TL, Y + 1.8, y * TL); cam.lookAt((x + 6) * TL, Y + 1.2, y * TL); cam.updateMatrixWorld(); let c0;
    for (let f = 0; f < 60; f++) { if (f === 30) c0 = process.cpuUsage(); G.Niveis.quadro(); P3.update(1 / 30, { X: (x - 2) * TL, Y, Z: y * TL }); } const cpu = process.cpuUsage(c0);
    const c = G.Medidor.conta(scene), T = G.Niveis.TETO[q], z = { tris: 0, chamadas: 0, sombra: 0 }, p = c.gente || z, b = c.bichos || z; const P = []; const ve = (n, v, t) => { if (v > t) P.push(`${n} ${v > 999 ? mil(v) + ' mil' : v} de ${t > 999 ? mil(t) + ' mil' : t}`); };
    ve('triângulos da gente', p.tris, T.gente); if (T.sombra) ve('sombra da gente', p.sombra, T.sombra); ve('chamadas da gente', p.chamadas, T.chamadas[0]); ve('triângulos dos bichos', b.tris, T.bichos); ve('chamadas dos bichos', b.chamadas, T.chamadas[1]);
    ultimos = P.length ? P : ultimos; const nv = G.Niveis.conta().reduce((x, y) => x + y, 0), ha = G.Body3D.rows + P3.crowd; ok('c2', passa(p.tris + b.tris > 0, P) && nv === ha && ha > 0, `${nome}, ${q}: gente ${P3.count}+${P3.crowd}, ${mil(p.tris)} mil triângulos (${mil(p.sombra)} fazem sombra) em ${p.chamadas} chamadas; bichos ${P3.beasts}, ${mil(b.tris)} mil em ${b.chamadas}${P.length ? `; passa do teto dos corpos novos em: ${P.join(', ')}` : '; dentro do teto'}; processador ${((cpu.user + cpu.system) / 30e3).toFixed(1)} ms`); }
  if (!corpoNovo()) console.log('       (a gente e os bichos de hoje: a linha de base; o teto é cobrado quando a chave for «nova» e um pacote «gente:corpo-…» abrir)'); } else ultimos = ['x'];
  if (quer('c4') && !corpoNovo()) { const { pacote } = require('../gente-pacote.js'), antes = passa(true, ultimos); G.Gente3D.recebe('gente:corpo-1', pacote({ esq: G.Esqueleto ? G.Esqueleto.VERSAO : undefined, malhas: { corpo: { niveis: [{ p: [0, 0, 0, 0, 1, 0, 1, 0, 0], o: [0, 0, 1, 0, 0, 1, 0, 0, 1], idx: [0, 1, 2] }] } } })); for (let i = 0; i < 400 && !G.Gente3D.pronto('gente:corpo-1'); i++) G.Fila.quadro(1, 0.016); const so = corpoNovo(); G.Gente3D.muda('nova'); const cobra = !passa(true, ultimos), cabe = passa(true, []); G.Gente3D.muda('velha'); G.Gente3D.larga('gente:corpo-1'); ok('c4', antes && !so && cobra && cabe && ultimos.length > 0, `hoje passar do teto diz-se (${antes}); com «gente:corpo-1» aberto e a chave em 'nova', reprova (${cobra})${ultimos.length > 1 || ultimos[0] !== 'x' ? ': ' + ultimos.join(', ') : ''}`); }
  const e = M.erros(); ok('c2', !Object.keys(e.mod).length && !e.console.length, 'nenhum erro de módulo nem aviso ' + JSON.stringify(e).slice(0, 160)); }
console.log(ruins ? `FALHOU | gente-custo | ${ruins}` : 'PASSOU | gente-custo'); process.exit(ruins ? 1 : 0);
