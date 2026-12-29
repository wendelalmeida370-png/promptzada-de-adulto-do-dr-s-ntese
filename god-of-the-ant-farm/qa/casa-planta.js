// casa-planta: o quadro visto da porta, as esteiras da noite e quem dorme em qual (os interiores 3, a onda B; a frente B0: D-1491 a
// D-1493), em Node, nas casas das provas (qa/casa-prova.js: quatro paredes do tamanho pedido, a porta onde se pede):
//   node qa/casa-planta.js                ONLY=c1,c3,c5 node qa/casa-planta.js      TUDO=1 node qa/casa-planta.js (minutos)
//   POVO=nordico,romano: a porta varrida e as portas de verdade (c0, c1, c2) só destes povos
//   VAO=0.85: a porta varrida com essa largura (sem isto 0,9 m; as da c2 têm cada uma a sua)
//   c0 (só pedida, ou com TUDO=1: minutos) a menor sala do dia que a receita das moradias faz, por povo e jeito de subir, pedida a ela casa a casa: nenhuma
//      menor do que a tabela que a c1 varre (MENOR). CASAS=14: quantas de cada família de planta
//   c1 a porta varrida de quina a quina: os seis povos, em cada jeito de subir que as casas deles têm, da menor sala que a receita das moradias faz
//      para eles (2,92 m no Nilo, 3,08 na Grécia, 3,14 em Roma…: as do livro têm de 3,0 a 3,5) até 4,2 m, em quatro tamanhos — com TUDO=1 em
//      todos, de dois em dois centímetros: dez casas em 9.810 só falhavam nos tamanhos do meio, L-2904w —: o quadro arma-se, com o
//      validador do motor limpo por inteiro — pedido como o barraco de três, que não falha pelas camas: com camas a menos o validador para
//      antes de andar pela casa, e a prova jogava fora essa queixa (T-2721b) —, o da casa (QA.casaPlanta), o olho do livro e as janelas (olhar)
//   c2 as portas de verdade das duas cidades prontas (qa/casa-portas.json: 449, [povo, largura, fundo, porta, vão, subida, casas]): uma em
//      cada sete, ou todas com TUDO=1; quantas se armam, quantos dormem nelas, e o que cada quadro tem: toda peça da receita do seu povo, menos
//      as duas que a sala pode não comportar — a mó do Nilo, o segundo banco do Norte —, que a planta então diz (plan.quadro.falta) —, os
//      postos lidos dela (js/int-postos.js): onde se cozinha, se come e se dorme, sem nada que o verificador deles acuse; o olhar; e quantas o
//      motor recusa quando pedidas como a casa de seis, e porquê (nunca mais do que as de hoje)
//   c3 o olhar e o espelho: a porta à direita dá a mesma casa, virada — as peças, as janelas, a folha da porta (D-1496) —, e o olho vê o mesmo
//      (o olhar: por raios, do olho do livro — 0,95 m atrás de quem para na soleira, 0,60 m para o lado largo —, com o corpo de quem parou no vão, a folha
//      aberta e as janelas onde a receita as abre, qa/casa-olho.js: da peça do povo chega ao olho mais de metade (60 em cada 100), do sinal do ofício
//      metade, a parede do povo está lá, e nada sobe nem se ergue diante de uma janela)
//   c4 a chave: a planta e a chave dela iguais de dia e de noite, com gente e sem ninguém (regra 931)
//   c5 quem dorme em qual, num mundo: seis na casa de seis; doze na casa de seis; ninguém; o casal em duas esteiras juntas; quem chega tarde e
//      quem fica de pé nunca dentro da esteira de quem dorme; o corpo parado numa esteira: não é dada; um save no meio da noite, cada um na sua;
//      um que morre na esteira; a casa que cai com todos dentro
//   c7 o caminho desenhado de quem anda na noite dá a volta às esteiras de quem dorme, onde a planta a tem (ESTRAGA=1: o caminho sempre a direito — a prova da prova: cai)
//   c6 o verificador vê: a esteira sobre um banco, sobre a escada, junto do fogo; o fogo sob o jirau; o sinal à altura da cara; alguém parado na esteira de quem dorme; a
//      esteira de quem dorme dita enrolada; o dono no chão com outro na sua; a louça posta debaixo de quem dorme
//   c9 a casa cheia: seis, oito e doze da mesma casa (quatro, seis e oito na de uma sala só), os mais novos primeiro e os mais velhos primeiro, em portas dos seis povos: todos com lugar, cada um
//      na sua esteira antes de alguém se deitar na de outro, e a porta das esteiras a dizer as que têm gente
//   c8 o tempo de uma planta (o orçamento do livro, §5.5: a mediana 5 ms, a pior 60): do processador, o menor de três vezes, numa porta em cada
//      sete das duas cidades, descontada a lentidão de agora, que uma régua mede ao lado de cada planta (T-2729b); cai ao dobro do orçamento
'use strict';
const path = require('path'), fs = require('fs'); const M = require(path.join(__dirname, 'nodemundo.js')); const G = M.load({ qa: true, pacotes: false, extra: ['js/space.js', 'js/people3d.js', 'qa/casa-inv.js'] });
const fails = [], ok = (n, c, i) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | casa-planta ${n} | ${i}`); if (!c) fails.push(n); };
const ONLY = (process.env.ONLY || '').split(',').filter(Boolean), want = k => !ONLY.length || ONLY.includes(k), TUDO = !!process.env.TUDO; const some = l => l.slice(0, +process.env.LINHAS || 5).join(' / ') + (l.length > 5 ? ` … (${l.length})` : '');
const In = G.Interiors, C = require('./casa-prova.js')(G), O = require('./casa-olho.js')(G), r2 = x => Math.round(x * 100) / 100;
const POVOS = C.POVOS.filter(p => !process.env.POVO || process.env.POVO.split(',').includes(p));
const vazio = () => { G.S = { villagers: new Map(), buildings: new Map(), dead: new Map(), settlements: new Map(), clock: 100, day: 3, time: 0.4, avatar: null, nextId: 1000, history: [], fire: new Float32Array(G.N * G.N), occ: new Int32Array(G.N * G.N) }; };
// (how each people's small houses go up, in the two ready towns; the first cities', that have none there, as their recipe has it)
const SOBEM = { romano: ['lanco', 'jirau', 'terreo'], grego: ['lanco', 'jirau', 'terreo'], egipcio: ['telhado', 'lanco', 'terreo'], asteca: ['telhado', 'lanco', 'jirau', 'terreo'], nordico: ['jirau', 'lanco', 'terreo'], classico: ['jirau', 'lanco', 'terreo'] };
const dorme = p => p.items.filter(i => i.noite).reduce((a, i) => a + (i.kind === 'esteira-casal' ? 2 : 1), 0), bancos = p => p.items.filter(i => i.kind === 'banco-cama').length; // (the northern bench is a bed)
// (what is wrong with a plan: the engine's own validator, to the letter — the house asked as the shack of three, t: 'barraco', so that it walks the house and stands the body in every
// place: short of its beds the validator stops before that, and 374 of the 513 houses of the sweep were never walked, T-2721b —, and the house's)
const mal = p => (p.errs || []).concat(p.items ? QA.casaPlanta(p) : []);
// (what the eye of the book does not see of it: qa/casa-olho.js)
const COM = { romano: 1, grego: 1, egipcio: 1, classico: 1 }; // (the peoples with a wall of their own over their piece)
const olhar = (p, m) => { const out = [], v = O.ve(p); if (v.heroi < 60) out.push(`da peça do povo o olho vê ${v.heroi} em 100`); if (v.sinal === null) out.push('sem o lugar do sinal'); else if (v.sinal < 50) out.push(`do sinal o olho vê ${v.sinal} em 100`); if (COM[p.quadro.povo] && v.parede === null) out.push('sem a parede do povo'); if (v.fogo > 10) out.push(`a subida risca a peça do povo: ${v.fogo} em 100 dela`); for (const d of O.diante(p)) out.push(`${d.oque} diante de uma janela`); if (m) { m.risca = Math.max(m.risca || 0, v.fogo); m.heroi = Math.min(m.heroi || 100, v.heroi); m.sinal = Math.min(m.sinal || 100, v.sinal || 0); } return out; };
// (the smallest room of the day each people's recipe makes, by the way up: asked of it house by house — ONLY=c0, which says so when one of them is smaller than this table
// has it —, and of the doors of the two ready towns, c2; the north's rooms are a hand and a half less deep than wide: «long»)
const MENOR = { romano: { terreo: 3.38, jirau: 3.14, lanco: 3.18 }, grego: { terreo: 3.32, jirau: 3.08, lanco: 3.14 }, egipcio: { terreo: 3.18, telhado: 2.92, lanco: 2.98 }, asteca: { terreo: 3.38, jirau: 3.38, telhado: 3.0, lanco: 2.96 },
  nordico: { terreo: 3.32, jirau: 3.32, lanco: 3.4 }, classico: { terreo: 3.36, jirau: 3.28, lanco: 3.28 } };
const menor = (povo, sub) => MENOR[povo][sub], fundo = (povo, sub, W) => (In.TRAD[povo].long && W === menor(povo, sub) ? r2(W - 0.28) : W);
const lote = (W, D) => (Math.max(W, D) > 3.45 ? 2 : 1); // (a room of more than three and a half, with its walls, is a house of a lot of two)
// (what a people's picture holds, by the names of js/int-quadro.js, and what a room may not have the walls for)
const TEM = { romano: ['heroi', 'mesa', 'jarros', 'arca'], grego: ['heroi', 'banco', 'jarros', 'arca'], egipcio: ['heroi', 'fogo', 'jarros', 'mo', 'tronco', 'mesa'], asteca: ['heroi', 'altar', 'jarros', 'mo', 'mesa'], nordico: ['heroi', 'banco', 'riscos', 'ganchos', 'arca'], classico: ['heroi', 'fogo', 'jarros', 'mesa'] }, PODE = { egipcio: ['mo'], nordico: ['banco2'] };
const casa = (povo, W, D, u, sub, o) => C.planta(Object.assign({ povo, W, D, n: lote(W, D), u: r2(u), dw: +process.env.VAO || 0.9, sub, casais: 1, lugares: 4, t: 'barraco' }, o));
// ---------------------------------------------------------------- c0
// (the game's own recipe of the small homes asked with many ids, every family of plan it may give each people: the smallest room of the day it makes. Minutes: only when asked, or with TUDO)
if (ONLY.includes('c0') || (TUDO && !ONLY.length)) {
  vazio(); const N = +process.env.CASAS || 8, SUB = v => (/^(terreo|funda)$/.test(v) ? 'terreo' : /jirau$/.test(v) && !/^andar/.test(v) ? 'jirau' : /^(terraco|quarto|porao-quarto)$/.test(v) ? 'telhado' : 'lanco'), T = {}, out = []; let n = 0, ok1 = 0;
  const F = Object.keys(In.FAMS).filter(f => /^(integrado|setores|anexo|produtiva|salao)\./.test(f));
  for (const povo of POVOS) for (const t of ['hut', 'house']) for (const d of [0, 2]) for (const f of F) {
    const b0 = { id: 1, type: t, style: povo, x: 8, y: 8, w: 1, h: 1, built: true }, rec0 = Object.assign(C.reg({ povo, t }, b0), { t, f, d, pv: undefined, u: 'casa' }), FM = In.FAMS[f];
    if (FM.can && FM.can(rec0, In.TYPES[t], In.TRAD[povo])) continue; if (In.HOME.roofFits && !In.HOME.roofFits(rec0)) continue;
    for (let k = 0; k < N; k++) {
      const p = In.makeFam(Object.assign({}, b0, { id: 1000 + k * 37, ip: rec0 }), rec0, f); n++; if (!p || !p.ok || p.shell.kind !== 'rect') continue; ok1++;
      const r = p.rooms.filter(m => m.lv === (p.entryLv || 0)).reduce((a, m) => [Math.min(a[0], m.r[0]), Math.min(a[1], m.r[1]), Math.max(a[2], m.r[2]), Math.max(a[3], m.r[3])], [99, 99, -99, -99]), W = r2(r[2] - r[0]), key = povo + ' ' + SUB(f.split('.')[1]); if (!(W >= T[key])) T[key] = W;
    }
  }
  for (const k in T) { const [povo, sub] = k.split(' '), m = MENOR[povo][sub]; if (m === undefined || T[k] < m - 0.005) out.push(`${k}: a receita faz uma sala de ${T[k]} m, a tabela diz ${m}`); }
  ok('c0 a menor sala', ok1 > 500 && !out.length, `${n} casas pedidas à receita das moradias, ${ok1} feitas; as menores: ${Object.entries(T).map(([k, v]) => `${k} ${v}`).join(', ')}${out.length ? ' · ' + some(out) : ''}`);
}
// ---------------------------------------------------------------- c1
if (want('c1')) {
  vazio(); const out = [], conta = {}, sem = [], m = {}; let n = 0;
  // (the sizes, and in how many steps the door goes from the corner to the middle in each: the engine's cells of a quarter of a metre fall otherwise in every one)
  const salas = w0 => { if (!TUDO) return [[w0, 3], [r2(w0 + 0.02), 2], [3.42, 2], [4.2, 3]]; const L = [[w0, 8], [3.6, 8], [4.2, 8]]; for (let W = r2(w0 + 0.02); W < 4.2 - 1e-6; W = r2(W + 0.02)) if (W !== 3.6) L.push([W, 4]); return L; };
  for (const povo of POVOS) for (const sub of SOBEM[povo]) { const w0 = menor(povo, sub); for (const [W, N] of salas(w0)) { const D = fundo(povo, sub, W), a = 0.45 + 0.02, b = W / 2; // (the other half is the mirror: c3)
    for (let k = 0; k <= N; k++) { const u = a + (b - a) * k / N, p = casa(povo, W, D, u, sub), tag = `${povo} ${sub} ${W} porta ${r2(u)}`; n++; const q = conta[povo] = conta[povo] || [0, 0]; q[1]++; if (!p.quadro) { sem.push(tag + ' (' + p.errs[0] + ')'); continue; } q[0]++; for (const e of mal(p).slice(0, 1).concat(olhar(p, m))) out.push(`${tag}: ${e}`); } } } // (and three sleep in it at the least: the shack's own beds, which the validator asks)
  ok('c1 a porta varrida', !out.length && !sem.length, `${n} casas; ${Object.entries(conta).map(([k, q]) => `${k} ${q[0]}/${q[1]}`).join(', ')} · o olho vê ao menos ${m.heroi} em 100 da peça do povo, ${m.sinal} do sinal; a subida tapa da peça no máximo ${m.risca}${sem.length ? ' · sem quadro: ' + some(sem) : ''}${out.length ? ' · ' + some(out) : ''}`);
}
// ---------------------------------------------------------------- c2
if (want('c2')) {
  vazio(); const L = JSON.parse(fs.readFileSync(path.join(__dirname, 'casa-portas.json'), 'utf8')), out = [], sem = [], soma = {}, m = {}, recusa = {}; let n = 0, recusadas = 0;
  L.forEach(([povo, W, D, u, dw, sub], k) => { if ((!TUDO && k % 7) || !POVOS.includes(povo)) return; n++; const q0 = { povo, W, D, u, dw, sub, n: lote(W, D), casais: 1, lugares: 6 }, p = C.planta(Object.assign({ t: 'barraco' }, q0)), tag = `${povo} ${sub} ${W}×${D} porta ${u}`; if (!p.quadro) { sem.push(tag + ' (' + p.errs[0] + ')'); return; } const e = mal(p); if (e.length) out.push(`${tag}: ${e[0]}`); for (const x of olhar(p, m)) out.push(`${tag}: ${x}`); const s = soma[povo] = soma[povo] || [0, 0, 0, 0]; s[0] += dorme(p); s[1]++; const Q = p.quadro; if (Q.falta.length) s[2]++;
    for (const f of Q.falta) if (!PODE[povo] || !PODE[povo].includes(f)) out.push(`${tag}: sem ${f}`); for (const f of TEM[povo] || []) if (!Q.falta.includes(f) && !Q.postos[f]) out.push(`${tag}: ${f} não está no quadro nem se diz em falta`); for (const [f, id] of Object.entries(Q.postos)) if (!p.items.some(i => i.id === id)) out.push(`${tag}: ${f} sem a sua peça na planta`);
    // (where they cook, eat and sleep, by the posts read off the plan: js/int-postos.js, its own checker)
    const P = In.postosDaPlanta(p); for (const w of new Set(QA.postosJulga(p, P))) out.push(`${tag}: ${w}`); for (const f of ['cozinhar', 'comer', 'dormir']) if (!P.some(q => q.papel === 'morador' && q.faz === f)) out.push(`${tag}: sem lugar de ${f}`);
    if (Q.folha === 'longe') { s[3]++; const i = p.items.find(q => q.id === Q.sinal), x = i && (i.r[0] + i.r[2]) / 2, e = p.entrance.x; if (!i || !(Q.espelho ? x > e : x < e)) out.push(`${tag}: a folha da porta no batente de longe, diante da sala, e o sinal não está do lado de perto`); }
    // (as the house of six, by the engine's whole law — its beds, a metre and a half of floor a head —: how many it refuses, and for what)
    const c = C.planta(q0); if (!c.ok) { recusadas++; const w = c.errs[0].replace(/[\d.,]+/g, '#'); recusa[w] = (recusa[w] || 0) + 1; } });
  const teto = TUDO ? 34 : 7; if (recusadas > teto) out.push(`o motor recusa ${recusadas} como casa de seis (eram ${teto})`);
  if (!n) console.log('casa-planta c2: nenhuma porta destes povos nas duas cidades'); else ok('c2 as portas de verdade', !out.length && !sem.length, `${n - sem.length} de ${n} com o seu quadro${sem.length ? ' · sem: ' + some(sem) : ''}${out.length ? ' · ' + some(out) : ''} · o olho vê ao menos ${m.heroi} em 100 da peça do povo, ${m.sinal} do sinal; a subida tapa da peça no máximo ${m.risca} · dormem nas esteiras ${Object.entries(soma).map(([k, s]) => `${k} ${r2(s[0] / s[1])}`).join(', ')} · sem uma peça das que podem faltar: ${Object.entries(soma).filter(([, s]) => s[2]).map(([k, s]) => `${k} ${s[2]} de ${s[1]}`).join(', ') || 'nenhuma'} · a folha da porta no batente de longe em ${Object.values(soma).reduce((a, s) => a + s[3], 0)} · como casa de seis o motor recusa ${recusadas}: ${JSON.stringify(recusa)}`);
}
// ---------------------------------------------------------------- c3
if (want('c3')) {
  vazio(); const out = [], m = {}; let n = 0;
  // (the openings of the walls, as the lot has them: where, how high, how big)
  const vaos = p => p.holes.filter(h => h.kind === 'janela').map(h => { const w = p.walls[h.wall], l = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; return { lv: w.lv, x: w.a[0] + (w.b[0] - w.a[0]) * h.at / l, z: w.a[1] + (w.b[1] - w.a[1]) * h.at / l, s: h.sill, w: h.w, h: h.h }; });
  for (const povo of C.POVOS) for (const sub of SOBEM[povo]) for (const [W, u] of [[menor(povo, sub), 1.1], [4.2, 0.9], [4.2, 1.9]]) {
    const D = fundo(povo, sub, W), p = casa(povo, W, D, u, sub), e = casa(povo, W, D, W - u, sub), tag = `${povo} ${sub} ${W} porta ${u}`; if (!p.quadro || !e.quadro) { out.push(tag + (p.quadro || e.quadro ? ': só de um lado' : ': sem quadro')); continue; } n++;
    const L = 4 * lote(W, W); for (const x of olhar(p, m)) out.push(`${tag}: ${x}`); { const a = O.ve(p), b = O.ve(e); for (const k of ['heroi', 'sinal', 'parede']) if (Math.abs((a[k] || 0) - (b[k] || 0)) > 3) out.push(`${tag}: no espelho o olho vê outra coisa (${k}: ${a[k]} e ${b[k]})`); }
    // (the mirror: the same pieces, each across; the same windows)
    const A = p.items.filter(i => !i.noite), B = e.items.filter(i => !i.noite), par = (a, b) => a.kind === b.kind && a.lv === b.lv && Math.abs(L - b.r[2] - a.r[0]) < 0.03 && Math.abs(a.r[1] - b.r[1]) < 0.03;
    if (A.length !== B.length || A.some(a => !B.some(b => par(a, b)))) out.push(tag + ': o espelho não é o mesmo'); if (p.quadro.espelho || !e.quadro.espelho) out.push(tag + ': o espelho não se diz');
    const J = vaos(p), K = vaos(e); if (J.length !== K.length || J.some(a => !K.some(b => a.lv === b.lv && Math.abs(L - b.x - a.x) < 0.03 && ['z', 's', 'w', 'h'].every(k => Math.abs(a[k] - b[k]) < 0.03)))) out.push(tag + ': as janelas não se espelham');
    const f = q => q.doors[q.entrance.door].hinge; if (p.quadro.folha !== e.quadro.folha || f(p) === f(e)) out.push(`${tag}: a folha da porta não se espelha (${p.quadro.folha} ${f(p)}, ${e.quadro.folha} ${f(e)})`); }
  ok('c3 o olhar e o espelho', !out.length && n > 50, `${n} casas e os seus espelhos; o olho vê ao menos ${m.heroi} em 100 da peça do povo, ${m.sinal} do sinal; a subida tapa da peça no máximo ${m.risca}${out.length ? ' · ' + some(out) : ''}`);
}
// ---------------------------------------------------------------- c9
if (want('c9')) {
  vazio(); const S = G.S, out = [], de = {}; let noites = 0, nid = 1; const P0 = JSON.parse(fs.readFileSync(path.join(__dirname, 'casa-portas.json'), 'utf8')).filter((_, k) => k % (TUDO ? 5 : 15) === 0); for (const sub of SOBEM.classico) for (const u of [0.7, 1.4]) P0.push(['classico', menor('classico', sub), menor('classico', sub), u, 0.9, sub, 1]);
  for (const [povo, W, D, u, dw, sub] of P0) { const q = { povo, W, D, u, dw, sub, n: lote(W, D), casais: 1, lugares: 6, t: 'barraco' }, b = C.lote(q); C.planta(q, b); b.set = 0; S.buildings.clear(); S.buildings.set(b.id, b); const p = In.plan(b), tag = `${povo} ${sub} ${W} porta ${u}`; if (!p || !p.ok) { out.push(`${tag}: ${p && p.errs[0]}`); continue; } de[povo] = (de[povo] || 0) + 1;
    for (const n of sub === 'terreo' ? [4, 6, 8] : [6, 8, 12]) for (const velho of [0, 1]) { // (a room of the ground and no more is a hut's, of four)
      S.villagers.clear(); for (let i = 0; i < n; i++) { const v = { id: nid++, home: b.id, inside: b.id, sleeping: true, age: velho ? 60 - i : 20 + i, sick: 0, partner: 0, task: null, carrier: 0, saiT: 0, x: b.x + 0.5, y: b.y + 0.5, name: 'p' + i, g: 'm' }; S.villagers.set(v.id, v); } S.clock += 0.01; noites++;
      const by = In.places(b).by, dono = In.beds(b).by, T = `${tag}, ${n} a dormir`; if (by.size !== n) out.push(`${T}: ${n - by.size} sem lugar`); const fora = [...dono].filter(([id, pl]) => pl.it.noite && by.get(id) && by.get(id).item !== pl.it.id).length; if (fora) out.push(`${T}: ${fora} com esteira sua dormem noutro lugar`);
      const L = []; for (let k = 0; k < 3; k++) QA.casa((sys, sev, msg) => L.push(msg), S); for (const w of new Set(L)) out.push(`${T}: ${w}`); } }
  vazio(); ok('c9 a casa cheia', !out.length, `${noites} noites em ${Object.values(de).reduce((a, x) => a + x, 0)} casas (${Object.entries(de).map(([k, x]) => k + ' ' + x).join(', ')})${out.length ? ' · ' + some(out) : ': cada um na sua esteira'}`);
}
// ---------------------------------------------------------------- c8
if (want('c8')) {
  vazio(); const L = JSON.parse(fs.readFileSync(path.join(__dirname, 'casa-portas.json'), 'utf8')).filter((_, k) => k % 7 === 0), T = L.map(() => Infinity), Q = L.map(() => Infinity), cpu = () => { const e = process.cpuUsage(); return (e.user + e.system) / 1000; };
  // (the machine of the proofs is of many hands, and with ten jobs to a core the same plan costs double. The ruler: a fixed piece of work of the same kind — objects, a sort, sines —, timed
  // right before each plan, says how slow the machine is now; REGUA is what it takes here undisturbed, the least of a thousand turns)
  const REGUA = 2.2, meio = l => l.slice().sort((a, b) => a - b)[l.length >> 1]; let z = 0;
  const regua = () => { const R = []; for (let i = 0; i < 4000; i++) R.push({ a: (i * 7919) % 4001, r: [i % 97, i % 89, i % 83, i % 79], s: Math.sin(i) }); R.sort((p, q) => p.a - q.a); for (let j = 0; j < 20; j++) for (const o of R) if (o.r[1] > j && o.s > 0) z += Math.hypot(o.r[0] - o.r[2], o.s * j); };
  for (let v = -2; v < 3; v++) L.forEach(([povo, W, D, u, dw, sub], k) => { const a = cpu(); regua(); const b = cpu(); C.planta({ povo, W, D, u, dw, sub, n: lote(W, D), casais: 1, lugares: 6 }); const c = cpu(); if (v >= 0) { Q[k] = Math.min(Q[k], b - a); T[k] = Math.min(T[k], c - b); } }); // (two rounds first, for the code to be warm)
  const lenta = Math.max(1, meio(Q) / REGUA), med = meio(T) / lenta, pior = Math.max(...T) / lenta, todas = T.reduce((a, t) => a + t, 0) / lenta / T.length * 376 / 1000;
  ok('c8 o tempo de uma planta', med <= 10 && pior <= 120 && z > 0, `${T.length} casas: a mediana ${r2(med)} ms, a pior ${r2(pior)} ms (${L[T.indexOf(Math.max(...T))].slice(0, 6).join(' ')}); as 376 moradias da megalópole, a esse passo, ${r2(todas)} s (o orçamento: 5, 60 e 3); a máquina agora ${r2(lenta)} vezes mais lenta do que sozinha: ${r2(meio(T))} e ${r2(Math.max(...T))} ms no relógio dela`);
}
// ---------------------------------------------------------------- the world
const vivo = ['c4', 'c5', 'c6', 'c7'].some(want); let set, gente, b0;
const erra = () => { const L = [], add = (sys, sev, msg) => L.push(msg); for (let k = 0; k < 12; k++) QA.casa(add, G.S); return [...new Set(L)]; };
if (vivo) { M.novo({ seed: 7, type: 'ilha', size: 64, tribes: 2 }); M.viver(3); set = [...G.S.settlements.values()][0]; gente = [...G.S.villagers.values()].filter(v => v.age >= 18 && !v.aboard).sort((a, c) => a.id - c.id); }
// (by the hand, from out of doors: the end of a task of someone inside is a walk to the door, and who is on the way out has no place in the house)
const poe = (v, b, dorme) => { v.inside = 0; v.saiT = 0; G.Vg.endTask(v); v.path = null; v.home = b.id; v.inside = b.id; v.x = b.x + 0.5; v.y = b.y + 0.5; v.sleeping = !!dorme; v.partner = null; v.sick = 0; };
const nova = o => { const b = C.ergue(Object.assign({ povo: 'grego', t: 'house', W: 3.2, D: 3.2, u: 1.2, dw: 0.9, sub: 'lanco', casais: 0, lugares: 6 }, o), set); if (b) G.Space ? G.Space.planNow(b) : In.plan(b); return b; };
const lugar = b => { G.S.clock += 0.001; return In.places(b).by; }; // (a look later: the share-out's memory of the moment let go)
const naEsteira = by => { const D = [...by].filter(([, q]) => q.it && q.it.noite); return [...by].filter(([id, q]) => !D.some(([i]) => i === id) && D.some(([, d]) => d.lv === q.lv && q.x > d.it.r[0] && q.x < d.it.r[2] && q.z > d.it.r[1] && q.z < d.it.r[3])); };
if (want('c4')) {
  const out = []; const b = nova({}); if (!b || !In.plan(b) || !In.plan(b).ok) out.push('a casa da prova não se armou: ' + JSON.stringify(b && In.plan(b) && In.plan(b).errs)); else { b0 = b; const foto = () => In.keyOf(b) + JSON.stringify(In.makeFam(b, b.ip, b.ip.f).items); const a = foto(); const t = G.S.time;
    for (const h of [0.02, 0.3, 0.5, 0.75, 0.95]) { G.S.time = h; if (foto() !== a) out.push(`outra às ${h}`); } G.S.time = t; gente.slice(0, 5).forEach((v, k) => poe(v, b, k % 2)); if (foto() !== a) out.push('outra com gente'); G.S.day += 40; if (foto() !== a) out.push('outra quarenta dias depois'); G.S.day -= 40; }
  ok('c4 a planta não lê a hora nem a família', !out.length, some(out) || 'a mesma chave e a mesma planta em cinco horas, vazia e com cinco, quarenta dias depois');
}
if (want('c5')) {
  const out = [], b = nova({ u: 1.3 }), p = b && In.plan(b); if (!p || !p.ok) out.push('a casa da prova não se armou: ' + JSON.stringify(p && p.errs)); else {
    const L = gente.slice(0, 12); const longe = () => L.forEach(v => { v.inside = 0; v.home = 0; v.sleeping = false; v.partner = null; });
    longe(); if (lugar(b).size || In.beds(b).by.size || In.esteiras(b).some(e => e.donos.length)) out.push('sem ninguém, e há esteiras com dono');
    L.slice(0, 6).forEach(v => poe(v, b, 1)); let by = lugar(b); if (by.size !== 6 || [...by.values()].some(q => !q.it || q.it.id === null)) out.push(`seis na casa de seis: ${[...by.values()].filter(q => q.it).length} em esteiras`); const E = In.esteiras(b); if (E.reduce((a, e) => a + e.deitados.length, 0) !== [...by.values()].filter(q => q.it && q.it.noite).length) out.push('as esteiras abertas não são as de quem dorme');
    const seis = by; for (const v of L.slice(6)) poe(v, b, 1); by = lugar(b); if (by.size !== 12) out.push(`doze na casa de seis: ${by.size} com lugar`); { const R = [...by.values()].map(q => (q.it ? q.it.noite && [q.lv, q.it.r, q.it.id] : null)).filter(Boolean); if (new Set(R.map(q => q[2])).size !== R.length) out.push('dois na mesma esteira de um'); }
    if (naEsteira(by).length) out.push(`doze: ${naEsteira(by).length} dentro da esteira de outro`); out.push(...erra());
    // (six asleep, six up, late: none of them stands in a mat)
    L.slice(6).forEach(v => { v.sleeping = false; }); by = lugar(b); if (naEsteira(by).length) out.push(`seis de pé: ${naEsteira(by).length} dentro da esteira de quem dorme`); out.push(...erra());
    // (a couple: two mats of one that touch)
    longe(); poe(L[0], b, 1); poe(L[1], b, 1); L[0].partner = L[1].id; L[1].partner = L[0].id; by = lugar(b); const [A, Z] = [by.get(L[0].id), by.get(L[1].id)]; if (!A || !Z || !A.it || !Z.it || !(A.it.id === Z.it.id || In.touching(A.it, Z.it))) out.push('o casal não ficou em duas esteiras juntas');
    // (the body standing on a mat: not given to who comes to bed)
    { const alvo = A && A.it; poe(L[2], b, 0); const av = G.S.avatar; G.S.avatar = { id: L[2].id, lv: alvo.lv }; L[2].x = b.x + (alvo.r[0] + alvo.r[2]) / 2 / 4; const TL = In.TILE || 4; L[2].x = b.x + (alvo.r[0] + alvo.r[2]) / 2 / TL; L[2].y = b.y + (alvo.r[1] + alvo.r[3]) / 2 / TL; L[0].partner = L[1].partner = null; by = lugar(b); if ([...by].some(([id, q]) => id !== L[2].id && q.it && q.it.id === alvo.id)) out.push('deitaram alguém na esteira em que o corpo está de pé'); G.S.avatar = av; }
    // (a save in the middle of the night: each in their own; then one dies there, and the house falls with all in it)
    longe(); L.slice(0, 6).forEach(v => poe(v, b, 1)); G.S.time = 0.05; const was = [...lugar(b)].map(([id, q]) => id + ':' + (q.it && q.it.id)).sort().join(); void seis; const bid = b.id; M.salvarCarregar(); const nb = G.S.buildings.get(bid); if (!nb) out.push('a casa sumiu no load'); else {
      if (!nb.ip || !nb.ip.pv) out.push('o load largou o registro da casa das provas'); In.plan(nb); L.slice(0, 6).forEach(q => { const v = G.S.villagers.get(q.id); if (v) poe(v, nb, 1); }); /* (a save keeps nobody inside — the world's step sends each back to bed: here the hand does, and each finds their own mat) */ const now = [...lugar(nb)].map(([id, q]) => id + ':' + (q.it && q.it.id)).sort().join(); if (now !== was) out.push(`depois do load: ${now} (era ${was})`);
      const v = G.S.villagers.get(L[0].id); C.sim(() => G.Village.kill(v, 'fome')); const e = In.esteiras(nb); if (e.some(q => q.donos.includes(v.id))) out.push('a esteira ainda é de quem morreu'); if (lugar(nb).size !== 5) out.push(`depois da morte: ${lugar(nb).size} com lugar`); out.push(...erra());
      C.sim(() => G.Village.destroyBuilding(nb, 'fire')); M.viver(1); const presos = [...G.S.villagers.values()].filter(o => o.inside === bid); if (presos.length && G.S.buildings.get(bid) && G.S.buildings.get(bid).type === 'ruin') out.push(`a casa caiu e ${presos.length} continuam dentro`); if (In.esteiras(G.S.buildings.get(bid) || {}).length) out.push('a ruína tem esteiras'); out.push(...erra()); }
    const m = M.erros(); if (Object.keys(m.mod).length || m.console.length) out.push('erros: ' + JSON.stringify(m).slice(0, 200)); gente = [...G.S.villagers.values()].filter(v => v.age >= 18 && !v.aboard).sort((a, c) => a.id - c.id); set = [...G.S.settlements.values()][0]; }
  ok('c5 quem dorme em qual', !out.length, some([...new Set(out)]) || 'seis, doze, ninguém, o casal, quem chega tarde, o corpo parado, o save na noite, a morte e a casa que cai');
}
if (want('c7')) {
  // (who gets up in the night, or comes late: by the drawing's way — people3d.js mend — round the mats of who sleeps wherever the plan has a way round — a flood of its own here, over the cells
  // a hand off the mats, says whether it has: the seam between two of them is no way —, over them where it has none. Since the six of a house with a storey over it all sleep upstairs there was nobody to go round: the family is of
  // eight there, and of four in the houses of one room, whose doors are real ones. A place right at the edge of a mat is a place: a millimetre let go, T-2737)
  const out = []; let n = 0, volta = 0, sobre = 0, mal = 0; const W = process.env.ESTRAGA ? (b, p, fy, pts) => pts : G.People3D && G.People3D.wayPoints, CS = In.CS; if (!W) out.push('sem a porta P3.wayPoints'); else for (const [povo, sub, w, u, quantos] of [['grego', 'lanco', 3.2, 0.8, 8], ['grego', 'lanco', 3.2, 1.9, 8], ['egipcio', 'terreo', 3.28, 0.96, 4], ['egipcio', 'terreo', 3.32, 1.36, 4], ['asteca', 'terreo', 3.44, 2.76, 4]]) {
    const b = nova(Object.assign({ povo, sub, W: w, D: w, u, lugares: quantos }, sub === 'terreo' ? { t: 'hut', casais: 1 } : {})), p = b && In.plan(b), tag = `${povo} ${sub} porta ${u}`; if (!p || !p.ok) { out.push(`${tag}: a casa da prova não se armou (${p ? p.errs[0] : 'sem lote'})`); continue; }
    const L = gente.slice(0, quantos); L.forEach(v => poe(v, b, 1)); G.S.clock += 0.01; const M = In.esteiras(b).filter(e => e.deitados.length).map(e => e.it), TL = G.Space.TILE, E = p.entrance; const na = (lv, x, z, f) => M.some(i => i.lv === lv && x > i.r[0] + f && x < i.r[2] - f && z > i.r[1] + f && z < i.r[3] - f);
    const livre = (x, z) => In.passable(p, 0, x, z) && !na(0, (x + 0.5) * CS, (z + 0.5) * CS, -0.1), perto = q => { const X = Math.floor(q[0] / CS), Z = Math.floor(q[1] / CS), l = []; for (let dz = -1; dz <= 1; dz++) for (let dx = -1; dx <= 1; dx++) if (livre(X + dx, Z + dz)) l.push((Z + dz) * p.grid.n + X + dx); return l; };
    const rodeia = (A, C) => { const N = p.grid.n, fim = new Set(perto(C)), Q = perto(A), visto = new Set(Q); for (let k = 0; k < Q.length; k++) { if (fim.has(Q[k])) return true; const x = Q[k] % N, z = (Q[k] - x) / N; for (const [X, Z] of [[x + 1, z], [x - 1, z], [x, z + 1], [x, z - 1]]) { const i = Z * N + X; if (!visto.has(i) && livre(X, Z)) { visto.add(i); Q.push(i); } } } return false; };
    const t = p.stairs[0], at = [[E.x, E.z]].concat(t ? [[t.a[0], t.a[1]]] : []); for (const it of p.items) if (it.lv === 0 && it.spots) for (const s of it.spots) if (s.x !== undefined && !na(0, s.x, s.z, 0.1) && In.passable(p, 0, Math.floor(s.x / CS), Math.floor(s.z / CS))) at.push([s.x, s.z]);
    for (const a of at) for (const c of at) { if (a === c) continue; n++; const P = W(b, p, 0, [[b.x * TL + a[0], b.y * TL + a[1], 0, 0, ''], [b.x * TL + c[0], b.y * TL + c[1], 0, 0, '']]); let reta = false, pisa = false; const anda = (A, C, f) => { const m = Math.ceil(Math.hypot(C[0] - A[0], C[1] - A[1]) / 0.05); for (let k = 0; k <= m; k++) if (na(0, A[0] + (C[0] - A[0]) * k / m - b.x * TL, A[1] + (C[1] - A[1]) * k / m - b.y * TL, 0.101)) f(); };
      anda(P[0], P[P.length - 1], () => { reta = true; }); for (let k = 1; k < P.length; k++) anda(P[k - 1], P[k], () => { pisa = true; }); if (reta && !pisa) volta++; if (pisa) { sobre++; if (rodeia(a, c) && mal++ < 3) out.push(`${tag}: de ${a.map(r2)} a ${c.map(r2)} por cima de quem dorme, e havia volta`); } } }
  if (!volta && !out.length) out.push('nenhum caminho deu a volta numa esteira: a prova não provou');
  ok('c7 o caminho da noite', !out.length, some(out) || `${n} caminhos entre a porta, a escada e os lugares do térreo, em cinco casas; ${volta} deram a volta a quem dorme, ${sobre} por cima, onde a planta não tem volta`);
}
if (want('c6')) {
  const ve = [], b = nova({ u: 1.4, casais: 1 }), p = b && In.plan(b); if (!p || !p.ok) ve.push('a casa da prova não se armou: ' + JSON.stringify(p && p.errs)); else {
    const cl = () => { const q = Object.assign({}, p); q.items = p.items.map(i => Object.assign({}, i, { r: i.r.slice() })); q.levels = p.levels.map(l => Object.assign({}, l)); q.rooms = p.rooms.map(m => Object.assign({}, m, { r: m.r.slice() })); return q; }; if (QA.casaPlanta(p).length) ve.push('acusou uma casa boa: ' + QA.casaPlanta(p)[0]);
    const caso = (w, f, re) => { const q = cl(); f(q); if (!QA.casaPlanta(q).some(x => re.test(x))) ve.push(w); }; const N = q => q.items.find(i => i.noite), de = (q, k) => q.items.find(i => new RegExp(k).test(i.kind) && !i.niche), de0 = (q, k) => q.items.find(i => i.kind === k);
    caso('sobre um banco', q => { const c = de(q, 'banco'), n = N(q); n.lv = c.lv; n.r = [c.r[0], c.r[1], c.r[0] + 0.7, c.r[1] + 1.8]; }, /sobre banco/); caso('sobre a escada', q => { const s = q.stairs[0], n = N(q); n.lv = s.lv0; n.r = s.r.slice(); }, /sobre a escada/);
    caso('junto do fogo', q => { const f = de(q, 'lareira'), n = N(q); n.lv = f.lv; n.r = [f.r[2] + 0.05, f.r[1], f.r[2] + 0.75, f.r[1] + 1.8]; }, /do fogo/); caso('o fogo sob o jirau', q => { q.levels.find(l => l.lv === 1).kind = 'jirau'; }, /debaixo do jirau/);
    caso('o sinal à altura da cara, um passo para dentro da porta', q => { const s = de0(q, 'parede-oficio'), e = q.entrance, z = q.rooms.find(m => m.lv === 0).r[3] - 0.9; s.r = [e.x - 0.45, z - 0.08, e.x + 0.45, z]; s.y = 1.4; }, /quem passa atravessa-o/);
    const L = gente.slice(0, 3); L.forEach(v => poe(v, b, 1)); L[2].sleeping = false; G.S.clock += 0.01; const real = In.places; const by = real(b).by, D = [...by].find(([, q]) => q.it && q.it.noite); if (!D) ve.push('ninguém se deitou'); else { const m = new Map(by); m.set(L[2].id, { b, lv: D[1].lv, x: (D[1].it.r[0] + D[1].it.r[2]) / 2, z: (D[1].it.r[1] + D[1].it.r[3]) / 2, it: null }); In.places = q => (q === b ? { by: m, with: new Map() } : real(q)); const e = []; for (let k = 0; k < 40 && !e.length; k++) QA.casa((s, v, t) => { if (/parado dentro/.test(t)) e.push(t); }, G.S); In.places = real; if (!e.length) ve.push('alguém parado na esteira de quem dorme');
      // (what a door that lies would say: the mat of who sleeps said rolled up; its owner on the floor with another on it; the dishes laid under who sleeps)
      const acusa = re => { const e = []; for (let k = 0; k < 40 && !e.length; k++) QA.casa((s, v, t) => { if (re.test(t)) e.push(t); }, G.S); return e.length; }; if (acusa(/L-2904[fgk]/)) ve.push('acusou uma noite boa');
      { const era = In.esteiras; In.esteiras = b => era(b).map(e => Object.assign({}, e, { deitados: [] })); if (!acusa(/diz enrolada/)) ve.push('a esteira de quem dorme dita enrolada'); In.esteiras = era; }
      { const O2 = [...by].filter(([, q]) => q.it && q.it.noite); if (O2.length > 1) { const [[a, qa], [c]] = O2, m = new Map(by); m.set(c, Object.assign({}, qa)); m.set(a, Object.assign({}, qa, { it: null, item: null, x: -9, z: -9 })); In.places = q => (q === b ? { by: m, with: new Map() } : real(q)); if (!acusa(/deitado na sua esteira/)) ve.push('o dono no chão, com outro na sua esteira'); In.places = real; } else ve.push('menos de dois nas esteiras'); }
      { const it = D[1].it, m = p.items.find(i => !i.noite && !i.niche), era = p.quadro.cobre, W = G.Atmos.within, { r, lv } = m; p.quadro.cobre = [m.id]; m.r = it.r.slice(); m.lv = it.lv; G.Atmos.within = b => Object.assign({}, W(b), { casa: Object.assign({}, G.Atmos.CASA, { mesa: [{ k: 'tigela' }] }) }); if (!acusa(/sobre a louça/)) ve.push('a louça debaixo de quem dorme'); p.quadro.cobre = era; m.r = r; m.lv = lv; G.Atmos.within = W; } } }
  ok('c6 o verificador vê', !ve.length, ve.length ? 'não viu: ' + some(ve) : 'a esteira sobre um banco, sobre a escada e junto do fogo, o fogo sob o jirau, o sinal pendurado à altura da cara, alguém parado na esteira de quem dorme, a dita enrolada com alguém nela, o dono no chão com outro na sua, a louça debaixo de quem dorme');
}
console.log(fails.length ? `FALHOU (${fails.join(', ')})` : 'PASSOU'); process.exit(fails.length ? 1 : 0);
