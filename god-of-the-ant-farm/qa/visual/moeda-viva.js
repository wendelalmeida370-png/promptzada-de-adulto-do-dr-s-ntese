// moeda-viva: a moeda de cada povo em relevo, que se vira nos dedos (js/cunho-vivo.js; D-1073 a D-1076).
//   node qa/visual/moeda-viva.js                 em Node, sem navegador (≈ 1 min): ONLY=v1,v4 as partes
//   node qa/visual/moeda-viva.js folha PASTA     as duas folhas para o olho: folha.png (os seis povos, os dois lados) e reis.png (cinco governantes de cada um dos dois que cunham)
//   bash qa/navegador.sh node qa/visual/moeda-viva.js tela PASTA [pc]    no navegador (≈ 1 min): a página da bolsa que o jogo escreve, com a folha de estilo do jogo e a peça viva — o mundo
//                                                lê-se em Node, o 3D não se abre. Provas p1–p8 e as fotos bolsa-celular / bolsa-pc, os seis povos e a gaveta do deus
//   bash qa/navegador.sh node qa/visual/moeda-viva.js filme PASTA             vira.mp4: seis segundos, quadro a quadro pelo relógio da prova (respira, o dedo a inclina, o toque a vira)
//  v1  o mesmo cunho duas vezes, byte por byte — aos pedaços e de uma vez, e pelo texto da oficina sozinho, como o trabalhador (Worker) o recebe
//  v2  nenhum ponto quebrado: as alturas são números; na luz, nada branco estourado nem preto morto, em qualquer inclinação; nada desenhado fora do quadro
//  v3  cinco governantes, cinco cunhos: cada um a sua chave e o seu relevo; o mesmo governante, o mesmo cunho; e quem governa agora é quem está na moeda
//  v4  outro feito, outro verso: a cidade tomada (pela porta da guerra), a batalha ganha, o reinado novo, a grande obra, o porto, o grão, a ferramenta — cada um com as suas palavras,
//      o mais pesado primeiro, e o que passou deixa a moeda
//  v5  um save no meio: as mesmas duas faces depois de abrir; a oficina larga o que fazia para o mundo de antes
//  v6  sempre responde: sem quem governe, o povo que acabou, a moeda pedida pelo nome de uma civilização, um nome que não há
//  v7  o mundo não é tocado: o acaso, as relações e o save iguais depois de ler, desenhar e escrever a moeda de todos
//  v8  a casa da moeda aos pedaços: a figura responde já com o desenho de sempre e fica com o relevo quando ele está pronto; o que se pede duas vezes bate-se uma; fora de 25 a 64 px, o cunho miúdo
//  v9  as palavras da página: as duas faces ditas, nada que quebre a página, a mesma marca escrita duas vezes igual; a gaveta do deus e a página da bolsa
//  v10 as contas: os milésimos de uma batida, da fatia mais comprida e de um quadro (medida, não prova: com a máquina cheia os tempos não valem nada)
//  No navegador: p1 quem bate é o trabalhador, fora da página · p2 sozinha respira, poucos graus · p3 vai com o dedo, para o lado do dedo, e a página não corre por baixo dele · p4 a página
//  redesenhada no meio do gesto não a larga · p5 um toque a vira: a outra face, as outras palavras, um som · p6 fechada, tapada ou fora da tela, nada corre · p7 a quem pediu menos movimento:
//  parada, inclinada, e responde ao toque · p8 nenhum erro de página, de console ou de módulo
const fs = require('fs'), path = require('path'), vm = require('vm'), zlib = require('zlib'); const ROOT = path.resolve(__dirname, '../..'); const modo = process.argv[2] || '';
const TEMPO = { setTimeout, clearTimeout, setInterval, clearInterval }; // (the world in Node takes the timers away, and whoever drives the browser waits by them)
const M = require('../nodemundo.js'); const G = M.load({ extra: ['js/feicao.js', 'js/space.js', 'js/possess.js', 'js/bolsa-ui.js'] }), CV = G.CunhoVivo, Mo = G.Moeda, O = CV.oficina();
const fails = []; const ok = (n, c, i) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | moeda-viva ${n} | ${i}`); if (!c) fails.push(n.split(' ')[0]); };
const ONLY = process.env.ONLY ? process.env.ONLY.split(',') : null; const parte = (k, fn) => { if (modo || (ONLY && !ONLY.includes(k))) return; try { fn(); } catch (e) { ok(k, false, 'quebrou: ' + String(e.stack || e).slice(0, 600)); } };
const S = () => G.S, povo = civ => [...G.S.factions.values()].find(q => q.civ === civ && q.alive !== false), chave = (x, l) => CV.de(x).lados[l].k;
const REIS = [['m', 24], ['m', 47], ['m', 68], ['f', 30], ['f', 66]]; // (the five of the two sheets)
const gente = f => [...S().villagers.values()].filter(v => G.Fac.idOfV(v) === f.id && v.age >= 16).sort((a, b) => a.id - b.id);
const reina = (f, i, k) => { const L = gente(f), v = L[(k === undefined ? i : k) % L.length]; v.g = REIS[i][0]; v.age = REIS[i][1]; f.leader = v.id; CV.esquece(); return v; };
const REI = { grego: { fem: 0, id: 47, barba: 3, tex: 2, calvo: 0, nariz: 0.8, arcada: 0.8, ponte: 0.6, queixo: 0.4, mandibula: 0.6, testa: 0.2, longo: 0, cranio: 0, orelha: 0, gordo: 0, ponta: 0, labios: 0 }, romano: { fem: 0, id: 47, barba: 0, tex: 1, calvo: 1, nariz: 0.6, arcada: 0.6, ponte: 0.4, queixo: 0.6, mandibula: 0.6, testa: 0.2, longo: 0, cranio: 0, orelha: 0, gordo: 0.2, ponta: 0, labios: -0.2 } };
const FEITOS = [['conquista'], ['batalha'], ['reinado'], ['porto'], ['colheita', { grao: 'trigo' }], ['ferramenta', { x: 'arado' }]];
const TRABALHOS = [{ peca: 'rei', povo: 'grego', t: REI.grego }, { peca: 'rei', povo: 'romano', t: REI.romano }, { peca: 'rei', povo: 'romano', t: REI.romano, mat: 'ouro' }].concat(...['grego', 'romano'].map(p => FEITOS.map(([f, o]) => Object.assign({ peca: 'verso', povo: p, feito: f }, o))),
  ...['anel', 'grao', 'manta', 'espira'].map(p => [0, 1].map(lado => ({ peca: p, lado }))), [0, 1].map(lado => ({ peca: 'barra', lado, moeda: { peca: 'rei', povo: 'grego', t: REI.grego, semente: 'x' } }))).map((j, i) => Object.assign({ semente: 'prova' + i }, j));
const nome = j => `${j.peca}${j.povo ? ' ' + j.povo : ''}${j.feito ? ' ' + j.feito : ''}${j.mat ? ' ' + j.mat : ''}${j.lado !== undefined ? ' ' + j.lado : ''}`;
const forja = (job, N, of) => { const g = (of || O).faz(Object.assign({}, job, { N })); let r; do r = g.next(); while (!r.done); return r.value; };
const bytes = q => { const L = []; const ver = x => { if (ArrayBuffer.isView(x)) L.push(Buffer.from(x.buffer, x.byteOffset, x.byteLength)); else if (Array.isArray(x)) x.forEach(ver); }; Object.keys(q).sort().forEach(k => ver(q[k])); return Buffer.concat(L); };
const luz = (q, a, b, r) => { const W = q.N + 2 * O.margem(q, r || q), out = new Uint32Array(W * q.N); const s = Object.assign({}, O.vira(q, r || q, a, b, out, W, null)); return { out, W, N: q.N, s }; };
const alturas = j => { const g = O.PECAS[j.peca](Object.assign({ N: 128 }, j)); let r; do r = g.next(); while (!r.done); return r.value; };

parte('v1', () => {
  const mau = [], sozinha = vm.runInNewContext(`(${CV.OFICINA})()`); // (nothing of the page, nothing of the game: what the worker has)
  for (const j of TRABALHOS) { const a = bytes(forja(j, 96)), b = bytes(forja(j, 96)), c = bytes(forja(j, 96, sozinha)); if (!a.equals(b)) mau.push(nome(j) + ': duas batidas diferentes'); if (!a.equals(c)) mau.push(nome(j) + ': o trabalhador bate outra'); }
  const q = forja(TRABALHOS[0], 128), x = luz(q, 0.4, 0.2), y = luz(q, 0.4, 0.2); if (Buffer.compare(Buffer.from(x.out.buffer), Buffer.from(y.out.buffer))) mau.push('a mesma inclinação, duas luzes');
  ok('v1 o mesmo cunho duas vezes', !mau.length, `${TRABALHOS.length} peças, cada uma três vezes; ${mau.slice(0, 4).join('; ') || 'iguais byte por byte'}`);
});

parte('v2', () => {
  const mau = []; let branco = 0, preto = 0, pontos = 0;
  for (const j of TRABALHOS) {
    const m = alturas(j); for (const [k, A] of Object.entries(m)) if (A instanceof Float32Array || A instanceof Float64Array) { let n = 0; for (const x of A) if (!Number.isFinite(x)) n++; if (n) mau.push(`${nome(j)}: ${n} números quebrados em ${k}`); }
    const q = forja(j, 128); for (const x of q.aro) if (!Number.isFinite(x)) { mau.push(nome(j) + ': a borda quebrada'); break; }
    for (const [a, b] of [[0, 0], [0.5, 0.3], [-1.1, -0.4], [1.5, 0.1]]) {
      const { out, W, N, s } = luz(q, a, b); let n = 0, w = 0, k = 0, fora = 0; for (let y = 0; y < N; y++) for (let x = 0; x < W; x++) { const c = out[y * W + x]; if (!(c >>> 24)) continue; if (x < s.x0 || x > s.x1) fora++; n++; const r = c & 255, g = (c >>> 8) & 255, z = (c >>> 16) & 255; if (Math.min(r, g, z) >= 250) w++; if (Math.max(r, g, z) <= 6) k++; }
      if (fora) mau.push(`${nome(j)} a ${a}: ${fora} pontos fora das colunas que o quadro diz`); if (!n) mau.push(`${nome(j)} a ${a}: nada desenhado`); else if (a < 1.2) { if (w > n * 0.02) mau.push(`${nome(j)} a ${a}: ${(w / n * 100).toFixed(1)}% de branco estourado`); if (k > n * 0.05) mau.push(`${nome(j)} a ${a}: ${(k / n * 100).toFixed(1)}% de preto morto`); } branco += w; preto += k; pontos += n;
      if (![s.sx, s.sy, s.sh].every(Number.isFinite)) mau.push(`${nome(j)} a ${a}: o aperto não é número`);
    }
  }
  // (a piece at rest is lit by halves, the even rows and then the odd ones: the two halves are the whole)
  { const q = forja(TRABALHOS[0], 128), { out, W, N } = luz(q, 0.1, 0.03), v = new Uint32Array(W * N); O.vira(q, null, 0.9, 0.3, v, W, null); for (const campo of [0, 1]) O.vira(q, null, 0.1, 0.03, v, W, { campo }); let d = 0; for (let i = 0; i < v.length; i++) if (v[i] !== out[i]) d++; if (d) mau.push(`as duas metades não fazem o inteiro: ${d} pontos`); }
  ok('v2 nenhum ponto quebrado', !mau.length, `${TRABALHOS.length} peças em quatro inclinações, ${(pontos / 1e6).toFixed(1)} milhões de pontos: ${(branco / pontos * 100).toFixed(2)}% no branco, ${(preto / pontos * 100).toFixed(2)}% no preto; ${mau.slice(0, 4).join('; ') || 'tudo são'}`);
});

const mundo = seed => { M.novo({ seed: seed || 5, type: 'continente', size: 64, tribes: 3, civs: ['romano', 'grego', 'asteca'] }); CV.esquece(); return S(); };
parte('v3', () => {
  mundo(); const mau = [], diz = [];
  for (const civ of ['romano', 'grego']) {
    const f = povo(civ), K = new Set(), P = []; REIS.forEach((q, i) => { const v = reina(f, i), d = CV.de(f), l = d.lados[0]; if (l.rei !== v.id) mau.push(`${civ}: governa ${v.name}, na moeda está ${l.rei}`); if (!l.t.includes(v.name)) mau.push(`${civ}: a página não diz ${v.name}: «${l.t}»`); K.add(l.k); if (chave(f, 0) !== l.k) mau.push(`${civ}: o mesmo governante, duas chaves`); if ((l.job.t.fem ? 'f' : 'm') !== q[0]) mau.push(`${civ}: ${v.name} com o sexo trocado`); P.push(luz(forja(l.job, 96), 0, 0).out); });
    if (K.size !== 5) mau.push(`${civ}: cinco governantes, ${K.size} chaves`); let menor = 1; for (let i = 0; i < 5; i++) for (let j = 0; j < i; j++) { let d = 0, n = 0; for (let p = 0; p < P[i].length; p++) { const a = P[i][p], b = P[j][p]; if (!(a >>> 24)) continue; n++; if (Math.abs((a & 255) - (b & 255)) > 24) d++; } menor = Math.min(menor, d / n); }
    if (menor < 0.12) mau.push(`${civ}: dois governantes quase iguais (${(menor * 100).toFixed(0)}% dos pontos)`); diz.push(`${civ}: os dois mais parecidos diferem em ${(menor * 100).toFixed(0)}% dos pontos`);
    // (a day later, the same person: the same die, unless the years changed the face)
    const v = reina(f, 1), a = CV.de(f).lados[0]; S().day++; CV.esquece(); if (JSON.stringify(a.job.t) === JSON.stringify(CV.de(f).lados[0].job.t) && chave(f, 0) !== a.k) mau.push(`${civ}: um dia depois, a mesma cara e outra chave (${v.name})`); S().day--;
  }
  ok('v3 cinco governantes, cinco cunhos', !mau.length, `${diz.join('; ')}; ${mau.slice(0, 4).join('; ') || 'cada um o seu, e quem governa é quem está na moeda'}`);
});

const conta = f => { CV.esquece(); return CV.feito(f); };
parte('v4', () => {
  mundo(); const mau = [], viu = [], K = new Set(); const f = povo('romano'), g = povo('grego'), cap = G.Fac.capitalOf(f.id); const espera = (q, feito, re) => { const l = CV.de(f).lados[1]; viu.push(`${feito}: «${q.t}»`); if (q.feito !== feito || !re.test(q.t) || !l.job.feito && l.job.peca !== 'verso' || l.t !== q.t) mau.push(`esperava ${feito}, veio ${q.feito} «${q.t}»`); if (K.has(l.k)) mau.push(`${feito}: a chave de outro feito`); K.add(l.k); forja(l.job, 64); };
  S().day = 100; f.rulers = [{ id: f.leader, name: 'x', from: 1, how: 'fundacao' }]; espera(conta(f), 'ferramenta', /^(o|a) /);
  const poe = (type, n) => { for (let r = 4; r < 20; r++) for (let a = 0; a < 24; a++) { const x = Math.round(cap.cx + Math.cos(a / 24 * 6.283) * r), y = Math.round(cap.cy + Math.sin(a / 24 * 6.283) * r); if (x < 6 || y < 6 || x > G.N - 6 || y > G.N - 6) continue; G.Village.addBuilding(type, x, y, cap.id, true); const b = [...S().buildings.values()].pop(); if (b && b.type === type) { if (n) b.w = b.h = n; return b; } } return null; };
  const grao = Object.values(G.Estates.GRAIN)[0]; const b1 = poe('celeiro'), b2 = poe('farm'); if (b1 && b2) { const G0 = G.Estates.grainFor; G.Estates.grainFor = () => grao; espera(conta(f), 'colheita', /^a colheita d/); G.Estates.grainFor = G0; } else mau.push('não coube o celeiro ou o campo da prova');
  const b3 = poe('doca'); if (b3) espera(conta(f), 'porto', new RegExp('^o porto de ' + G.S.settlements.get(b3.set).name)); else mau.push('não coube a doca da prova');
  const b4 = poe('temple', 4); if (b4) { b4.style = 'romano'; espera(conta(f), 'obra', /, em |, de | d[eo]s? /); } else mau.push('não coube o templo da prova');
  const v = gente(f)[2]; S().day = 110; G.inSim++; try { G.Politics.crown(f, v, 'eleicao', true); } finally { G.inSim--; } espera(conta(f), 'reinado', new RegExp(`^o começo do (reinado|governo) de ${v.name}$`));
  const st = G.Wars.state(); st.battles.push({ id: 9001, name: 'a Batalha do Vau', d: 110, winner: f.id, open: false, kind: 'batalha', sides: {} }); espera(conta(f), 'batalha', /^a Batalha do Vau$/);
  st.battles.push({ id: 9002, name: 'a Batalha da Baía', d: 111, winner: f.id, open: false, kind: 'naval', naval: true, sides: {} }); S().day = 111; espera(conta(f), 'porto', /^a Batalha da Baía$/);
  // (a town taken, by the war's own door)
  const alvo = G.Fac.settlementsOf(g.id)[0]; G.inSim++; try { G.War.conquer(alvo, { fac: f.id, enemy: g.id, members: [], loot: { food: 0, wood: 0, stone: 0 }, kills: 0 }); } finally { G.inSim--; } espera(conta(f), 'conquista', new RegExp('^a tomada de ' + alvo.name + '$'));
  // (who lost puts nothing of it on its own; and the years pass: what is no news any more gives its place back)
  const dele = conta(g); if (dele.feito === 'conquista' || dele.feito === 'batalha') mau.push('quem perdeu a cidade pôs a guerra na sua moeda'); f.memoria = []; S().day = 111 + 40; const depois = conta(f); if (depois.feito !== 'obra') mau.push(`quarenta anos depois ainda é ${depois.feito}`);
  ok('v4 outro feito, outro verso', !mau.length, `${viu.join('; ')}; quarenta anos depois, de novo a obra; ${mau.slice(0, 4).join('; ') || 'cada um com as suas palavras'}`);
});

parte('v5', () => {
  M.pronto('metropole'); const antes = [...S().factions.values()].filter(f => f.alive !== false).map(f => [f.id, CV.de(f.id).chave, CV.de(f.id).lados.map(l => l.t + l.s).join('|')]); const mau = [];
  const raf = global.requestAnimationFrame; global.requestAnimationFrame = () => 0; Mo.src(povo('grego'), 40); const cheia = CV.casa(); M.salvarCarregar(); const vazia = CV.casa(); global.requestAnimationFrame = raf;
  for (const [id, k, t] of antes) { const d = CV.de(id); if (d.chave !== k) mau.push(`povo ${id}: outra moeda depois de abrir`); if (d.lados.map(l => l.t + l.s).join('|') !== t) mau.push(`povo ${id}: outras palavras`); }
  if (cheia.fila < 1) mau.push('a figura não foi pedida'); if (vazia.fila > 1 || vazia.grandes || vazia.miudas) mau.push(`a casa da moeda guardou o mundo de antes (${JSON.stringify(vazia)})`);
  ok('v5 um save no meio', !mau.length, `${antes.length} povos com as mesmas duas faces; a casa: ${JSON.stringify(cheia)} antes, ${JSON.stringify(vazia)} depois; ${mau.slice(0, 3).join('; ') || 'nada do mundo de antes'}`);
});

parte('v6', () => {
  mundo(6); const mau = [], diz = []; const ve = (n, x) => { try { const d = CV.de(x); if (!d.chave || d.lados.length !== 2 || !d.lados.every(l => l.t && l.s && l.k && l.job)) mau.push(n + ': resposta pela metade'); else { d.lados.forEach(l => forja(l.job, 48)); diz.push(`${n}: «${d.lados[0].t}» / «${d.lados[1].t}»`); } if (!/^<div class="cv-palco/.test(CV.palco(x))) mau.push(n + ': sem palco'); if (!Mo.src(x, 40)) mau.push(n + ': sem figura'); } catch (e) { mau.push(n + ' quebrou: ' + e.message); } };
  const f = povo('grego'), l0 = f.leader; f.leader = 0; CV.esquece(); ve('sem quem governe', f); f.leader = 999999; CV.esquece(); ve('quem governa já não existe', f); f.leader = l0; const r = povo('romano'); G.inSim++; try { G.Politics.extinct(r); } finally { G.inSim--; } CV.esquece(); ve('o povo que acabou', r); ve('o povo que acabou, pelo número', r.id); const m = Mo.de(povo('asteca')); ve('o que a porta do dinheiro respondeu', m);
  for (const c of ['grego', 'romano', 'egipcio', 'nordico', 'asteca', 'classico', 'marciano']) ve(c, c); const s0 = G.S; G.S = null; try { for (const c of ['grego', 'nordico']) ve(c + ', sem mundo nenhum', c); } finally { G.S = s0; }
  ok('v6 sempre responde', !mau.length, `${diz.slice(0, 3).join('; ')}; e ${diz.length - 3} outras; ${mau.slice(0, 4).join('; ') || 'todas inteiras'}`);
});

parte('v7', () => {
  M.pronto('metropole'); const mede = () => JSON.stringify([S().rng, [...S().factions.values()].map(f => [f.id, Object.keys(f.rel || {}).length, f.leader, (f.memoria || []).length]), S().nextId]); const s0 = G.Save.serialize(), a = mede();
  for (const f of S().factions.values()) { CV.esquece(); CV.de(f.id); CV.feito(f); CV.palco(f); CV.gaveta(f); for (const p of [22, 26, 40, 64, 176]) Mo.fig(f, p); const g = Mo.grande(f); if (g) CV.de(g); } for (const v of [...S().villagers.values()].slice(0, 40)) CV.de(v);
  const b = mede(), s1 = G.Save.serialize(); ok('v7 o mundo não é tocado', a === b && s0 === s1, a === b && s0 === s1 ? `o acaso, as relações e o save (${(s0.length / 1e6).toFixed(1)} MB) iguais` : `mudou: ${a === b ? 'o save' : 'o acaso, as relações ou quem governa'}`);
});

parte('v8', () => {
  mundo(); const mau = [], fila = [], g = { raf: global.requestAnimationFrame, doc: global.document, id: global.ImageData, now: performance.now }; const imgs = []; let telas = 0;
  global.requestAnimationFrame = f => (fila.push(f), fila.length); global.ImageData = function (d, w, h) { this.data = d; this.width = w; this.height = h; }; global.document = { createElement: () => ({ getContext: () => ({ putImageData() { telas++; } }), toDataURL() { return 'data:relevo' + this.width; } }), querySelectorAll: () => imgs };
  try {
    const f = povo('romano'); reina(f, 1); const M1 = Mo.de(f), antes = Mo.src(f, 40); if (!/^data:image\/svg/.test(antes)) mau.push('a primeira resposta não é o desenho de sempre'); imgs.push({ dataset: { k: M1.chave }, src: antes, getAttribute: () => '40' }, { dataset: { k: 'outra' }, src: 'y', getAttribute: () => '40' });
    for (let k = 0; k < 5; k++) { Mo.src(f, 40); Mo.src(f, 30); Mo.imagem(f, 33); } if (CV.casa().fila !== 1) mau.push(`pedida quinze vezes, ${CV.casa().fila} na fila`); if (!/^data:image\/svg/.test(Mo.src(f, 24)) || Mo.src(f, 24) === antes) mau.push('a 24 px não é o cunho miúdo');
    let q = 0; while (fila.length && q < 5000) { fila.shift()(); q++; } const c = CV.casa(); if (c.fila || c.prontas !== 1) mau.push(`depois de ${q} quadros: ${JSON.stringify(c)}`); if (Mo.src(f, 40) !== 'data:relevo80') mau.push('o relevo pronto e a porta dá ainda ' + String(Mo.src(f, 40)).slice(0, 30)); if (!/src="data:relevo52"/.test(Mo.fig(f, 26))) mau.push('a figura de 26 px sem o relevo'); if (imgs[0].src !== 'data:relevo80' || imgs[1].src !== 'y') mau.push('a figura que estava na página não foi trocada, ou foi a de outro dinheiro');
    if (/relevo/.test(Mo.src(f, 24)) || /relevo/.test(Mo.src(f, 65)) || /relevo/.test(Mo.src(f))) mau.push('fora de 25 a 64 px veio o relevo'); if (!Mo.imagem(f, 33)) mau.push('a mesa do copo sem a figura'); const n0 = telas; Mo.src(f, 40); if (telas !== n0) mau.push('a mesma figura feita duas vezes');
    // (another ruler: another key, another strike; and a die that breaks is told once, and the drawing stays)
    reina(f, 4); if (/relevo/.test(Mo.src(f, 40))) mau.push('outro governante com o relevo do anterior'); const P0 = O.PECAS.rei, L0 = console.error; let ditos = 0; console.error = () => { ditos++; }; O.PECAS.rei = function* () { throw new Error('cunho quebrado (a prova)'); }; const e0 = (G.modErr['cunho-vivo'] || 0); while (fila.length) fila.shift()(); for (let k = 0; k < 3; k++) Mo.src(f, 40); while (fila.length) fila.shift()(); const e1 = (G.modErr['cunho-vivo'] || 0) - e0; O.PECAS.rei = P0; console.error = L0; delete G.modErr['cunho-vivo'];
    if (e1 !== 1 || !/^data:image\/svg/.test(Mo.src(f, 40))) mau.push(`um cunho que quebra: ${e1} erro(s) dito(s), e a figura ${String(Mo.src(f, 40)).slice(0, 20)}`);
    ok('v8 a casa da moeda aos pedaços', !mau.length, `pronta em ${q} quadros de até ${CV.FATIA} ms; ${mau.slice(0, 4).join('; ') || 'o desenho de sempre até o relevo estar pronto, uma batida por moeda, e um cunho que quebra dito uma vez'}`);
  } finally { global.requestAnimationFrame = g.raf; global.document = g.doc; global.ImageData = g.id; }
});

parte('v9', () => {
  M.pronto('metropole'); const mau = [], viu = [];
  for (const f of S().factions.values()) {
    if (f.alive === false) continue; const h = CV.palco(f, { lugar: 'a"<b' }); if (h !== CV.palco(f, { lugar: 'a"<b' })) mau.push(f.name + ': a marca muda sozinha (a página se redesenharia sem parar)'); const d = CV.de(f); for (const l of d.lados) if (!l.t || !l.s || /undefined|NaN|null/.test(l.t + l.s)) mau.push(`${f.name}: «${l.t}» «${l.s}»`);
    if ((h.match(/<moeda-viva /g) || []).length !== 1 || /data-lugar="a"</.test(h) || (h.match(/</g) || []).length !== (h.match(/>/g) || []).length) mau.push(f.name + ': a marca quebrada'); if (!/aria-label="[^"]{20,}"/.test(h)) mau.push(f.name + ': sem as palavras para quem não vê'); const g = CV.gaveta(f); if (!/^<details class="rm-moeda"><summary>Ver [oa] [^<]+ de perto<\/summary><div class="cv-palco/.test(g)) mau.push(f.name + ': a gaveta do deus');
    const v = [...S().villagers.values()].find(o => G.Fac.idOfV(o) === f.id && o.age >= 20 && o.home); const p = v ? G.BolsaUI.pagina(v) : ''; if (v && !/<div class="bo-topo vivo"><div class="cv-palco[^>]*><moeda-viva /.test(p)) mau.push(f.name + ': a página da bolsa sem a moeda viva'); viu.push(`${f.name}: «${d.lados[0].t}» / «${d.lados[1].t}»`);
  }
  // (a ruler this person never heard of is called by what is seen of them; a name with a sign in it breaks nothing)
  const f = povo('grego'), v = S().villagers.get(f.leader), n0 = v.name; const h = CV.palco(f, { quem: () => 'Uma mulher de cabelo escuro' }); if (!/Uma mulher de cabelo escuro/.test(h)) mau.push('o nome não passa por quem olha'); v.name = 'A<i>&"b'; if (/<i>/.test(CV.palco(f))) mau.push('um nome com sinais quebra a página'); v.name = n0;
  ok('v9 as palavras da página', !mau.length, `${viu.join('; ')}; ${mau.slice(0, 4).join('; ') || 'tudo dito'}`);
});

parte('v10', () => {
  // (by the processor's own count, not by the clock on the wall: what other programs take is not counted)
  const cpu = f => { const a = process.cpuUsage(); f(); const b = process.cpuUsage(a); return (b.user + b.system) / 1000; }; const L = []; let pior = 0, quem = '';
  for (const j of [TRABALHOS[0], TRABALHOS[1], TRABALHOS[3], TRABALHOS[15], TRABALHOS[17], TRABALHOS[19], TRABALHOS[21], TRABALHOS[23]]) { const passos = []; let tot = 1e9; for (let r = 0; r < 3; r++) { const g = O.faz(Object.assign({}, j, { N: CV.N1 })); let q, i = 0, s = 0; for (;;) { const t = cpu(() => { q = g.next(); }); passos[i] = Math.min(passos[i] === undefined ? 1e9 : passos[i], t); s += t; i++; if (q.done) break; } tot = Math.min(tot, s); } const m = Math.max(...passos); if (m > pior) { pior = m; quem = nome(j); } L.push(`${nome(j)} ${tot.toFixed(0)} ms em ${passos.length} passos, o maior ${m.toFixed(1)}`); }
  const a = forja(TRABALHOS[0], CV.N1), b = forja(TRABALHOS[3], CV.N1), W = a.N + 2 * O.margem(a, b), out = new Uint32Array(W * a.N); const quadro = (n, f) => { let m = 1e9; for (let r = 0; r < 4; r++) m = Math.min(m, cpu(() => { for (let k = 0; k < n; k++) { const [x, y] = f(k / n); O.vira(a, b, x, y, out, W, null); } }) / n); return m; };
  quadro(30, u => [u, 0]); const resp = quadro(40, u => [0.135 * Math.sin(u * 6.28), 0.045 * Math.cos(u * 6.28)]), dedo = quadro(40, u => [0.9 * u - 0.45, 0.4 * u - 0.2]), gira = quadro(40, u => [1.5 * (u * 2 - 1), 0.05]); const mem = (Object.values(a).flat().reduce((s, x) => s + (ArrayBuffer.isView(x) ? x.byteLength : 0), 0)) / 1e6;
  ok('v10 as contas', true, `${L.join('; ')}; a fatia mais comprida ${pior.toFixed(1)} ms (${quem}); um quadro de ${CV.N1} pontos: a respirar ${resp.toFixed(1)} ms, no dedo ${dedo.toFixed(1)}, a virar ${gira.toFixed(1)}; uma face ${mem.toFixed(1)} MB`);
});

// ------------------------------ the sheets for the eye ------------------------------
const png = (file, w, h, px) => { const T = png.T || (png.T = new Int32Array(256).map((_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c; })), crc = b => { let c = -1; for (let i = 0; i < b.length; i++) c = T[(c ^ b[i]) & 255] ^ (c >>> 8); return (c ^ -1) >>> 0; }; const parte = (t, d) => { const o = Buffer.alloc(12 + d.length); o.writeUInt32BE(d.length, 0); o.write(t, 4, 'ascii'); d.copy(o, 8); o.writeUInt32BE(crc(o.subarray(4, 8 + d.length)), 8 + d.length); return o; };
  const cru = Buffer.alloc((w * 4 + 1) * h), B = Buffer.from(px.buffer, px.byteOffset, px.byteLength); for (let y = 0; y < h; y++) B.copy(cru, y * (w * 4 + 1) + 1, y * w * 4, (y + 1) * w * 4); const ih = Buffer.alloc(13); ih.writeUInt32BE(w, 0); ih.writeUInt32BE(h, 4); ih[8] = 8; ih[9] = 6; fs.writeFileSync(file, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), parte('IHDR', ih), parte('IDAT', zlib.deflateSync(cru, { level: 6 })), parte('IEND', Buffer.alloc(0))])); console.log('foto: ' + file); };
// (the pieces on a dark cloth, lit from above to the left, each with the shadow it throws)
const folha = (file, D, cols, jobs) => {
  const B = 28, W = cols * (D + B) + B, H = Math.ceil(jobs.length / cols) * (D + B) + B, px = new Uint8Array(W * H * 4); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = (y * W + x) * 4, v = 1 - 0.55 * Math.hypot(x / W - 0.36, y / H - 0.24), w = (x % 3 === 0 ? 0.94 : 1) * (y % 3 === 0 ? 1.05 : 1); px[i] = 74 * v * w; px[i + 1] = 40 * v * w; px[i + 2] = 35 * v * w; px[i + 3] = 255; }
  jobs.forEach((j, k) => { const q = forja(j, D), out = new Uint32Array(D * D); O.acende(q, -0.07, 0.05, out, null); const X = B + (k % cols) * (D + B), Y = B + Math.floor(k / cols) * (D + B), A = new Float32Array(D * D); for (let i = 0; i < A.length; i++) A[i] = (out[i] >>> 24) / 255; const R = 7; for (let r = 0; r < 2; r++) for (const [dx, dy] of [[1, 0], [0, 1]]) { const Z = A.slice(); for (let y = 0; y < D; y++) for (let x = 0; x < D; x++) { let s = 0; for (let t = -R; t <= R; t++) { const u = x + dx * t, w = y + dy * t; if (u >= 0 && w >= 0 && u < D && w < D) s += Z[w * D + u]; } A[y * D + x] = s / (2 * R + 1); } }
    for (let y = 0; y < D; y++) for (let x = 0; x < D; x++) { const i = ((Y + y + 9) * W + X + x + 4) * 4; if (i + 3 >= px.length) continue; const m = 1 - 0.62 * A[y * D + x]; px[i] *= m; px[i + 1] *= m; px[i + 2] *= m; } for (let y = 0; y < D; y++) for (let x = 0; x < D; x++) { const c = out[y * D + x], a = (c >>> 24) / 255, i = ((Y + y) * W + X + x) * 4; if (!a) continue; px[i] = (c & 255) * a + px[i] * (1 - a); px[i + 1] = ((c >>> 8) & 255) * a + px[i + 1] * (1 - a); px[i + 2] = ((c >>> 16) & 255) * a + px[i + 2] * (1 - a); } });
  png(file, W, H, px);
};
if (modo === 'folha') {
  const OUT = path.resolve(process.argv[3] || '.'); fs.mkdirSync(OUT, { recursive: true }); mundo(); const r = povo('romano'), g = povo('grego');
  const F = (c, v) => CV.de(c).lados[v].job, grego = reina(g, 1), romano = reina(r, 2); const cap = G.Fac.capitalOf(r.id), alvo = G.Fac.settlementsOf(g.id)[0]; S().day = 60; alvo.origFac = r.id; alvo.conq = 58; CV.esquece(); console.log(`grego: ${grego.name}, ${CV.feito(g).t}; romano: ${romano.name} (${cap.name}), o Coliseu`);
  const obra = { peca: 'verso', povo: 'romano', feito: 'obra', fachada: CV.fachada(G.Forma.of('maravilha', 'romano', 10)), semente: 'obra' };
  folha(path.join(OUT, 'folha.png'), 360, 4, [F(g, 0), F(g, 1), F(r, 0), obra, F('egipcio', 0), F('egipcio', 1), F('nordico', 0), F('nordico', 1), F('asteca', 0), F('asteca', 1), { peca: 'manta', lado: 0, semente: 'm' }, { peca: 'manta', lado: 1, semente: 'm' }, F('classico', 0), F('classico', 1), Object.assign({}, F(r, 0), { mat: 'ouro' }), { peca: 'verso', povo: 'grego', feito: 'porto', semente: 'p' }]);
  const L = []; for (const f of [g, r]) REIS.forEach((q, i) => { reina(f, i); L.push(F(f, 0)); }); folha(path.join(OUT, 'reis.png'), 360, 5, L); process.exit(0);
}
// ------------------------------ in the page ------------------------------
if (modo === 'tela' || modo === 'filme') (async () => {
  const { chromium } = require(process.env.PLAYWRIGHT || 'playwright'), OUT = path.resolve(process.argv[3] || '.'), PC = process.argv.includes('pc'), suf = PC ? 'pc' : 'celular', le = f => fs.readFileSync(path.join(ROOT, f), 'utf8'); fs.mkdirSync(OUT, { recursive: true });
  // the world is read here: the page of each people's purse as the game writes it, and what the mint needs to strike
  M.pronto('metropole'); const alguem = f => f && gente(f).find(v => v.age >= 20 && v.age < 50 && v.home); const leve = m => ({ chave: m.chave, nome: m.nome, plural: m.plural, curto: m.curto, g: m.g, forma: m.forma, fac: m.fac, civ: m.civ, desenha: 1, svg: Mo.src(m, 176), P: CV.de(m) });
  const casos = ['grego', 'romano', 'egipcio', 'nordico', 'asteca', 'classico'].map(c => { const f = povo(c), v = alguem(f), m = Mo.de(f || c), g = f && Mo.grande(f), h = v ? G.BolsaUI.pagina(v) : ''; return { c, quem: v ? v.name : '', viva: /<moeda-viva /.test(h), M: leve(m), g: g ? leve(g) : null, h, palco: CV.palco(f || c, { lugar: 'povo-' + c }), deus: f ? `<div class="rm-eco"><div class="rm-money">${Mo.fig(f, 22)} Tesouro <b>${Mo.quanto(Math.floor(f.stock.moedas), f)}</b></div>${CV.gaveta(f)}</div>` : '' }; });
  Object.assign(global, TEMPO); const css = le('css/style.css').replace(/@import[^;]+;/g, ''), b = await chromium.launch(), errs = [];
  const nova = async filme => {
    const p = await b.newPage(PC ? { viewport: { width: 1280, height: 860 } } : { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }); p.setDefaultTimeout(240000); p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') errs.push(m.text().slice(0, 200)); });
    await p.setContent(`<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"><style>${css}</style><style>html,body{margin:0;height:100%;background:radial-gradient(120% 90% at 30% 10%,#7b8b86,#46554a 45%,#1f261f)!important}</style></head><body><div id="inc-root"><div id="inc-card" class="panel diario"></div></div></body></html>`, { waitUntil: 'commit' });
    // (the film goes by its own clock: a frame of the page when the proof says so, a thirtieth of a second each, however slow the machine is)
    if (filme) await p.evaluate(() => { let Q = [], t = 0; window.requestAnimationFrame = f => Q.push(f); window.cancelAnimationFrame = () => { Q = []; }; window.__anda = ms => { t += ms; const L = Q; Q = []; for (const f of L) f(t); for (const a of document.getAnimations()) { a.pause(); a.currentTime = Math.min((a.currentTime || 0) + ms, a.effect.getComputedTiming().endTime); if (a.currentTime >= a.effect.getComputedTiming().endTime) a.finish(); } }; });
    for (const c of ['window.G=window.G||{};', le('js/util.js'), 'window.__sons=[];G.Moeda={de:x=>x,src:M=>M.svg,grande:()=>null};G.Audio={ui:(n,o)=>{__sons.push(n+" "+(o&&o.mat||""))}};', le('js/cunho-vivo.js'), 'G.CunhoVivo.de=m=>m.P;']) await p.addScriptTag({ content: c });
    await p.evaluate(C => { window.__C = C; for (const q of C) for (const m of [q.M, q.g]) if (m) G.CunhoVivo.palco(m, { lugar: 'x' }); window.__poe = h => { document.getElementById('inc-card').innerHTML = window.__h = h; }; window.__abre = i => __poe(`<button class="x">×</button><div class="ic-head"><div><h3>Diário de Vida</h3><div class="sub">${C[i].quem}</div></div></div>${C[i].h}`); }, casos); return p;
  };
  const V = (p, l) => p.evaluate(l => G.CunhoVivo.visto(l || 'bolsa'), l), foto = async (p, n, clip) => { const f = path.join(OUT, n + '.png'); await p.screenshot({ path: f, clip }); console.log('foto: ' + f); };
  const espera = async (p, l) => { const t = Date.now(); await p.waitForFunction(l => { const v = G.CunhoVivo.visto(l); return v && v.pronta; }, l || 'bolsa', { polling: 40 }); return Date.now() - t; };
  if (modo === 'filme') {
    const p = await nova(true); await p.evaluate(() => { __abre(0); const d = document.createElement('div'); d.id = 'dd'; d.style.cssText = 'position:fixed;z-index:99;width:46px;height:46px;margin:-23px;border-radius:50%;background:rgba(255,255,255,.26);box-shadow:0 0 0 2px rgba(255,255,255,.55),0 6px 16px rgba(0,0,0,.4);opacity:0;pointer-events:none'; document.body.appendChild(d); }); await espera(p);
    const box = await p.evaluate(() => { const r = document.querySelector('moeda-viva').getBoundingClientRect(), q = document.querySelector('.bo-topo').getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, base: q.bottom }; }), FPS = 30, N = 6 * FPS, H = Math.floor(Math.min(PC ? 860 : 844, box.base + 14) / 2) * 2, D = path.join(OUT, 'quadros'); fs.mkdirSync(D, { recursive: true });
    // (where the finger is, in px from the middle of the coin: it comes down, takes the edge to the right and down, then to the left and up, and lets go; then the tap)
    const sua = u => u * u * (3 - 2 * u), CAM = [[1.55, 0, 0], [1.75, 0, 0], [2.35, 62, 20], [2.6, 62, 20], [3.35, -66, -22], [3.6, -66, -22], [3.95, -8, 0]], onde = t => { let j = 0; while (j < CAM.length - 2 && t > CAM[j + 1][0]) j++; const [a, x, y] = CAM[j], [c, z, w] = CAM[j + 1], u = sua(Math.max(0, Math.min(1, (t - a) / (c - a)))); return [x + (z - x) * u, y + (w - y) * u]; }; const TOQUE = 4.35;
    for (let k = 0; k < N; k++) {
      const t = k / FPS, n = (a, z) => t >= a && t - 1 / FPS < a; const [dx, dy] = onde(t), mao = t >= 1.55 && t < 3.95;
      await p.evaluate(({ x, y, desce, mexe, sobe, toca, op, ms }) => { const el = document.querySelector('moeda-viva'), ev = (n, q) => (q || window).dispatchEvent(new PointerEvent(n, { bubbles: true, cancelable: true, pointerId: 7, pointerType: 'touch', button: 0, clientX: x, clientY: y })); if (desce || toca) ev('pointerdown', el); if (mexe) ev('pointermove'); if (sobe || toca) ev('pointerup'); const d = document.getElementById('dd'); d.style.left = x + 'px'; d.style.top = y + 'px'; d.style.opacity = op; __anda(ms); }, { x: box.x + (t > TOQUE - 0.3 ? 18 : dx), y: box.y + (t > TOQUE - 0.3 ? 6 : dy), desce: n(1.55), mexe: mao && !n(1.55), sobe: n(3.95), toca: n(TOQUE), op: mao ? 1 : t > TOQUE - 0.12 && t < TOQUE + 0.12 ? 1 : 0, ms: 1000 / FPS });
      await p.screenshot({ path: path.join(D, `q${String(k).padStart(3, '0')}.png`), clip: { x: 0, y: 0, width: PC ? 1280 : 390, height: H } });
    }
    const f = path.join(OUT, 'vira.mp4'), r = require('child_process').spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(D, 'q%03d.png'), '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f]); console.log(r.status === 0 ? 'filme: ' + f : 'os quadros estão em ' + D + ' (' + String(r.error || r.stderr) + ')'); console.log('sons: ' + (await p.evaluate(() => __sons.join(', '))) + '; erros: ' + JSON.stringify(errs)); await b.close(); process.exit(errs.length ? 1 : 0);
  }
  // (the waits go by the piece's own clock — no frame counts for more than a twentieth of a second —: on a full machine the page has the frames it needs, not the milliseconds)
  const p = await nova(), cdp = await p.context().newCDPSession(p), wait = ms => p.evaluate(ms => new Promise(o => { let a = 0, s = 0; const f = t => { if (a) s += Math.min(50, t - a); a = t; if (s >= ms) o(); else requestAnimationFrame(f); }; requestAnimationFrame(f); }), ms); await p.evaluate(() => __abre(0)); await wait(30); await foto(p, 'espera-' + suf); const ms = await espera(p), casa = await p.evaluate(() => G.CunhoVivo.casa()); ok('p1 quem bate é o trabalhador', casa.mao && casa.grandes >= 2, `as duas faces em ${ms} ms, ${JSON.stringify(casa)}`);
  await wait(3500); const A = []; for (let k = 0; k < 24; k++) { A.push((await V(p)).a); await wait(140); } const lo = Math.min(...A), hi = Math.max(...A); ok('p2 sozinha, respira', hi - lo > 0.05 && hi < 0.2 && lo > -0.2, `entre ${(lo * 57.3).toFixed(1)} e ${(hi * 57.3).toFixed(1)} graus; um quadro ${(await V(p)).ms.toFixed(1)} ms`); await foto(p, 'bolsa-' + suf);
  const onde = () => p.evaluate(() => { const r = document.querySelector('moeda-viva').getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }); let c = await onde();
  // (a tap: the two orders sent together — what a finger does in a tenth of a second is not made to wait for the page)
  const dedo = async (n, x, y) => { if (PC) { if (n === 'desce') { p.mouse.move(x, y); await p.mouse.down(); } else if (n === 'mexe') await p.mouse.move(x, y); else await p.mouse.up(); } else await cdp.send('Input.dispatchTouchEvent', { type: { desce: 'touchStart', mexe: 'touchMove', sobe: 'touchEnd' }[n], touchPoints: n === 'sobe' ? [] : [{ x, y, id: 1 }] }); };
  const leva = async (x0, y0, x1, y1) => { for (let k = 1; k <= 10; k++) { await dedo('mexe', c.x + x0 + (x1 - x0) * k / 10, c.y + y0 + (y1 - y0) * k / 10); await wait(24); } await wait(500); };
  const rola = () => p.evaluate(() => [scrollY, document.getElementById('inc-card').scrollTop].join()), r0 = await rola(); await dedo('desce', c.x, c.y); await leva(0, 0, 52, 26); const d1 = await V(p); await foto(p, 'dedo-direita-' + suf); await leva(52, 26, -56, -30); const d2 = await V(p); await foto(p, 'dedo-esquerda-' + suf);
  ok('p3 vai com o dedo', d1.dedo && d1.a > 0.35 && d1.b > 0.12 && d2.a < -0.35 && d2.b < -0.12 && r0 === await rola(), `para a direita ${(d1.a * 57.3).toFixed(0)} graus (${(d1.b * 57.3).toFixed(0)} para baixo), para a esquerda ${(d2.a * 57.3).toFixed(0)} (${(d2.b * 57.3).toFixed(0)}); a página ficou em ${r0}`);
  await p.evaluate(() => __poe(__h)); await wait(200); const d3 = await V(p); await leva(-56, -30, 40, 0); const d4 = await V(p); await dedo('sobe', c.x + 40, c.y); await wait(1200); const d5 = await V(p); ok('p4 a página redesenhada no meio do gesto', d3.dedo && Math.abs(d3.a - d2.a) < 0.25 && d4.a > 0.25 && !d5.dedo && d5.pronta && d5.f === 0, `antes ${d2.a.toFixed(2)}, depois ${d3.a.toFixed(2)}, e o dedo ainda a leva a ${d4.a.toFixed(2)}; solta, volta a ${d5.a.toFixed(2)}`);
  const diz = () => p.evaluate(() => { const L = [...document.querySelectorAll('.cv-diz > span')]; return L.filter(x => +getComputedStyle(x).opacity > 0.9).map(x => x.innerText.replace(/\n+/g, ' — ')).join(' | '); }), antes = await diz(); await p.evaluate(() => { __sons.length = 0; }); await Promise.all([dedo('desce', c.x + 14, c.y), dedo('sobe', c.x + 14, c.y)]); await wait(230); await foto(p, 'no-ar-' + suf); await wait(2600); const v1 = await V(p), dv = await diz(), sons = await p.evaluate(() => __sons.join()); await foto(p, 'verso-' + suf);
  ok('p5 um toque a vira', v1.f === 1 && antes !== dv && dv && sons === 'moeda-vira metal', `«${antes}» → «${dv}»; som: ${sons}`);
  const corre = async () => { await wait(350); const a = await p.evaluate(() => { const v = G.CunhoVivo.visto('bolsa'); return [v.corre, v.a]; }); await wait(250); const z = await p.evaluate(() => { const v = G.CunhoVivo.visto('bolsa'); return [v.corre, v.a]; }); return a[1] !== z[1] || z[0]; }, some = [];
  for (const [n, f, g] of [['tapada', () => { document.getElementById('inc-card').style.display = 'none'; }, () => { document.getElementById('inc-card').style.display = ''; }], ['fora da tela', () => { document.querySelector('.bo-pag').style.marginTop = '3000px'; }, () => { document.querySelector('.bo-pag').style.marginTop = ''; }], ['fechada', () => { document.getElementById('inc-card').innerHTML = ''; }, () => __poe(__h)]]) { await p.evaluate(f); const q = await corre(); await p.evaluate(g); await wait(300); const z = await corre(); if (q || !z) some.push(`${n}: ${q ? 'continua a correr' : 'não voltou'}`); } ok('p6 fechada, tapada ou fora da tela, nada corre', !some.length, some.join('; ') || 'para, e volta como estava');
  // the six peoples side by side, and the drawer of the god's panel
  await p.evaluate(C => { __poe(`<div class="prova" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:8px">${C.map(q => q.palco).join('')}</div>`); }, casos); for (const q of casos) await espera(p, 'povo-' + q.c); await wait(1400); await foto(p, 'povos-' + suf); for (const q of casos) await p.evaluate(l => G.CunhoVivo.vira(l, 1), 'povo-' + q.c); await wait(2200); await foto(p, 'povos-verso-' + suf);
  await p.evaluate(C => { __poe(C[1].deus); document.querySelector('details').open = true; }, casos); const lg = await p.evaluate(() => [...document.querySelectorAll('moeda-viva')].map(x => x.dataset.lugar)); for (const l of lg) await espera(p, l); await wait(1400); await foto(p, 'deus-' + suf);
  // who asked for less movement
  await p.emulateMedia({ reducedMotion: 'reduce' }); await p.evaluate(() => __abre(0)); await espera(p); await wait(1500); const q0 = await V(p); await wait(500); const q1 = await V(p); await p.evaluate(() => G.CunhoVivo.vira('bolsa', 1)); await wait(900); const q2 = await V(p); ok('p7 menos movimento', q0.a === q1.a && !q1.corre && Math.abs(q0.a) > 0.1 && q2.f !== q1.f && !q2.corre, `parada a ${(q0.a * 57.3).toFixed(0)} graus; tocada, a outra face, e parada outra vez`);
  const mod = await p.evaluate(() => JSON.stringify(G.modErr || {})); ok('p8 nenhum erro', !errs.length && mod === '{}', `${errs.slice(0, 3).join(' · ') || 'nenhum'}; ${mod}`); await b.close(); console.log(fails.length ? `FALHOU: ${fails.join(', ')}` : 'PASSOU'); process.exit(fails.length ? 1 : 0);
})().catch(e => { console.log('FALHOU: a prova parou — ' + String(e && e.stack || e).slice(0, 900)); process.exit(1); }); // (console.error is the Node world's: it would keep it to itself)
if (!modo) { const e = M.erros(); ok('erros', !Object.keys(e.mod).length && !e.console.length, JSON.stringify(e).slice(0, 300)); console.log(fails.length ? `FALHOU: ${fails.join(', ')}` : 'PASSOU'); process.exit(fails.length ? 1 : 0); }
