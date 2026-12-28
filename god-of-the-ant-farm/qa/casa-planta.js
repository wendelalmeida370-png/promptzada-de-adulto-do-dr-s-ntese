// casa-planta: o quadro visto da porta, as esteiras da noite e quem dorme em qual (os interiores 3, a onda B; a frente B0: D-1491 a
// D-1493), em Node, nas casas das provas (qa/casa-prova.js: quatro paredes do tamanho pedido, a porta onde se pede):
//   node qa/casa-planta.js                ONLY=c1,c3,c5 node qa/casa-planta.js      TUDO=1 node qa/casa-planta.js (minutos)
//   c1 a porta varrida de quina a quina: os seis povos, em cada jeito de subir que as casas deles têm, em salas de 3,2, 3,6 e 4,2 m: o quadro
//      arma-se, com o validador do motor limpo (nada sobreposto, tudo dentro, a soleira livre, o corpo em todo lugar) e o da casa (QA.casaPlanta)
//   c2 as portas de verdade das duas cidades prontas (qa/casa-portas.json: 449, [povo, largura, fundo, porta, vão, subida, casas]): uma em
//      cada sete, ou todas com TUDO=1; quantas se armam, quantos dormem nelas, e o que cada quadro tem: toda peça da receita do seu povo, menos
//      as duas que a sala pode não comportar — a mó do Nilo, o segundo banco do Norte —, que a planta então diz (plan.quadro.falta) —, e os
//      postos lidos dela (js/int-postos.js): onde se cozinha, se come e se dorme, sem nada que o verificador deles acuse
//   c3 o olhar: do olho na soleira e do olho do livro (0,95 m atrás de quem para nela, 0,60 m para o lado largo), a peça do povo no terço do
//      meio do quadro e o sinal do ofício dentro dele; e o espelho: a porta à direita dá a mesma casa, virada, com a folha da porta no outro
//      batente (D-1496)
//   c4 a chave: a planta e a chave dela iguais de dia e de noite, com gente e sem ninguém (regra 931)
//   c5 quem dorme em qual, num mundo: seis na casa de seis; doze na casa de seis; ninguém; o casal em duas esteiras juntas; quem chega tarde e
//      quem fica de pé nunca dentro da esteira de quem dorme; o corpo parado numa esteira: não é dada; um save no meio da noite, cada um na sua;
//      um que morre na esteira; a casa que cai com todos dentro
//   c7 o caminho desenhado de quem anda na noite dá a volta às esteiras de quem dorme
//   c6 o verificador vê: a esteira sobre um banco, sobre a escada, junto do fogo; o fogo sob o jirau; alguém parado na esteira de quem dorme
//   c8 o tempo de uma planta (o orçamento do livro, §5.5: a mediana 5 ms, a pior 60): do processador, o menor de três vezes, numa porta em cada
//      sete das duas cidades; cai ao dobro do orçamento, que a máquina das provas é de muitos
'use strict';
const path = require('path'), fs = require('fs'); const M = require(path.join(__dirname, 'nodemundo.js')); const G = M.load({ qa: true, pacotes: false, extra: ['js/space.js', 'js/people3d.js', 'qa/casa-inv.js'] });
const fails = [], ok = (n, c, i) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | casa-planta ${n} | ${i}`); if (!c) fails.push(n); };
const ONLY = (process.env.ONLY || '').split(',').filter(Boolean), want = k => !ONLY.length || ONLY.includes(k), TUDO = !!process.env.TUDO; const some = l => l.slice(0, +process.env.LINHAS || 5).join(' / ') + (l.length > 5 ? ` … (${l.length})` : '');
const In = G.Interiors, C = require('./casa-prova.js')(G), r2 = x => Math.round(x * 100) / 100;
const vazio = () => { G.S = { villagers: new Map(), buildings: new Map(), dead: new Map(), settlements: new Map(), clock: 100, day: 3, time: 0.4, avatar: null, nextId: 1000, history: [], fire: new Float32Array(G.N * G.N), occ: new Int32Array(G.N * G.N) }; };
// (how each people's small houses go up, in the two ready towns; the first cities', that have none there, as their recipe has it)
const SOBEM = { romano: ['lanco', 'jirau', 'terreo'], grego: ['lanco', 'jirau', 'terreo'], egipcio: ['telhado', 'lanco', 'terreo'], asteca: ['telhado', 'lanco', 'jirau', 'terreo'], nordico: ['jirau', 'lanco', 'terreo'], classico: ['jirau', 'lanco', 'terreo'] };
const dorme = p => p.items.filter(i => i.noite).reduce((a, i) => a + (i.kind === 'esteira-casal' ? 2 : 1), 0), bancos = p => p.items.filter(i => i.kind === 'banco-cama').length; // (the northern bench is a bed)
// (what is wrong with a plan: the engine's own validator — all but the beds and the floor a head of the type, which these houses do not promise — and the house's)
const mal = p => (p.errs || []).filter(e => !/lugares para dormir|m² por pessoa/.test(e)).concat(p.items ? QA.casaPlanta(p) : []);
const lote = (W, D) => (Math.max(W, D) > 3.45 ? 2 : 1); // (a room of more than three and a half, with its walls, is a house of a lot of two)
// (what a people's picture holds, by the names of js/int-quadro.js, and what a room may not have the walls for)
const TEM = { romano: ['heroi', 'mesa', 'jarros', 'arca'], grego: ['heroi', 'banco', 'jarros', 'arca'], egipcio: ['heroi', 'fogo', 'jarros', 'mo', 'tronco', 'mesa'], asteca: ['heroi', 'altar', 'jarros', 'mo', 'mesa'], nordico: ['heroi', 'banco', 'riscos', 'ganchos', 'arca'], classico: ['heroi', 'fogo', 'jarros', 'mesa'] }, PODE = { egipcio: ['mo'], nordico: ['banco2'] };
const casa = (povo, W, D, u, sub, o) => C.planta(Object.assign({ povo, W, D, n: lote(W, D), u: r2(u), dw: 0.9, sub, casais: 1, lugares: 4 }, o));
// ---------------------------------------------------------------- c1
if (want('c1')) {
  vazio(); const out = [], conta = {}, sem = []; let n = 0;
  for (const povo of C.POVOS) for (const sub of SOBEM[povo]) for (const W of TUDO ? [3.2, 3.6, 4.2] : [3.2, 4.2]) { const a = 0.45 + 0.02, b = W / 2, N = TUDO ? 8 : 3; // (the other half is the mirror: c3)
    for (let k = 0; k <= N; k++) { const u = a + (b - a) * k / N, p = casa(povo, W, W, u, sub), tag = `${povo} ${sub} ${W} porta ${r2(u)}`; n++; const q = conta[povo] = conta[povo] || [0, 0]; q[1]++; if (!p.quadro) { sem.push(tag + ' (' + p.errs[0] + ')'); continue; } q[0]++; const e = mal(p); if (e.length) out.push(`${tag}: ${e[0]}`); if (dorme(p) + bancos(p) < 1) out.push(tag + ': ninguém dorme'); } }
  ok('c1 a porta varrida', !out.length && !sem.length, `${n} casas; ${Object.entries(conta).map(([k, q]) => `${k} ${q[0]}/${q[1]}`).join(', ')}${sem.length ? ' · sem quadro: ' + some(sem) : ''}${out.length ? ' · ' + some(out) : ''}`);
}
// ---------------------------------------------------------------- c2
if (want('c2')) {
  vazio(); const L = JSON.parse(fs.readFileSync(path.join(__dirname, 'casa-portas.json'), 'utf8')), out = [], sem = [], soma = {}; let n = 0;
  L.forEach(([povo, W, D, u, dw, sub], k) => { if (!TUDO && k % 7) return; n++; const p = C.planta({ povo, W, D, u, dw, sub, n: lote(W, D), casais: 1, lugares: 6 }), tag = `${povo} ${sub} ${W}×${D} porta ${u}`; if (!p.quadro) { sem.push(tag + ' (' + p.errs[0] + ')'); return; } const e = mal(p); if (e.length) out.push(`${tag}: ${e[0]}`); const s = soma[povo] = soma[povo] || [0, 0, 0, 0]; s[0] += dorme(p); s[1]++; const Q = p.quadro; if (Q.falta.length) s[2]++;
    for (const f of Q.falta) if (!PODE[povo] || !PODE[povo].includes(f)) out.push(`${tag}: sem ${f}`); for (const f of TEM[povo] || []) if (!Q.falta.includes(f) && !Q.postos[f]) out.push(`${tag}: ${f} não está no quadro nem se diz em falta`); for (const [f, id] of Object.entries(Q.postos)) if (!p.items.some(i => i.id === id)) out.push(`${tag}: ${f} sem a sua peça na planta`);
    // (where they cook, eat and sleep, by the posts read off the plan: js/int-postos.js, its own checker — a room that sleeps fewer than
    // the six of a house, read as the shack of three it would be: a plan short of its type's beds has no posts)
    const q = p.ok ? p : C.planta({ povo, W, D, u, dw, sub, n: lote(W, D), casais: 1, lugares: 6, t: 'barraco' }), P = In.postosDaPlanta(q); if (!q.ok) out.push(`${tag}: sem postos (${q.errs[0]})`); for (const w of new Set(QA.postosJulga(q, P))) out.push(`${tag}: ${w}`); for (const f of ['cozinhar', 'comer', 'dormir']) if (!P.some(q => q.papel === 'morador' && q.faz === f)) out.push(`${tag}: sem lugar de ${f}`);
    if (!Q.sinal) out.push(`${tag}: sem o lugar do sinal`); if (Q.folha === 'longe') { s[3]++; const i = p.items.find(q => q.id === Q.sinal), x = i && (i.r[0] + i.r[2]) / 2, e = p.entrance.x; if (!i || !(Q.espelho ? x > e : x < e)) out.push(`${tag}: a folha da porta no batente de longe, diante da sala, e o sinal não está do lado de perto`); } });
  ok('c2 as portas de verdade', !out.length && !sem.length, `${n - sem.length} de ${n} com o seu quadro${sem.length ? ' · sem: ' + some(sem) : ''}${out.length ? ' · ' + some(out) : ''} · dormem nas esteiras ${Object.entries(soma).map(([k, s]) => `${k} ${r2(s[0] / s[1])}`).join(', ')} · sem uma peça das que podem faltar: ${Object.entries(soma).filter(([, s]) => s[2]).map(([k, s]) => `${k} ${s[2]} de ${s[1]}`).join(', ') || 'nenhuma'} · a folha da porta no batente de longe em ${Object.values(soma).reduce((a, s) => a + s[3], 0)}`);
}
// ---------------------------------------------------------------- c3
if (want('c3')) {
  vazio(); const out = []; let n = 0, meio = 0; const TERCO = Math.tan(29 * Math.PI / 180) * 16 / 9; // (half the picture's width, at a metre: the eye's lens, 58°)
  for (const povo of C.POVOS) for (const sub of SOBEM[povo]) for (const [W, u] of [[3.2, 1.1], [4.2, 0.9], [4.2, 1.9]]) {
    const p = casa(povo, W, W, u, sub), e = casa(povo, W, W, W - u, sub), tag = `${povo} ${sub} ${W} porta ${u}`; if (!p.quadro || !e.quadro) { if (!!p.quadro !== !!e.quadro) out.push(tag + ': só de um lado'); continue; } n++;
    const c = (p, i) => { const it = p.items.find(q => q.id === i); return it && [(it.r[0] + it.r[2]) / 2, (it.r[1] + it.r[3]) / 2]; }; 
    const L = 4 * lote(W, W), u0 = (L - W) / 2 + u, v0 = L - 0.1;
    // (the two eyes: on the sill, and the book's, 0.95 m behind who stops on it and 0.60 m to the wide side, §2.1 — the worse of them)
    const olhos = [[u0, v0], [u0 + 0.6, v0 + 0.95]], visto = (p, i) => { const q = c(p, i); return q && Math.max(...olhos.map(([x, z]) => Math.abs((q[0] - x) / (z - q[1])))) / TERCO; };
    const h = visto(p, p.quadro.heroi); if (h <= 0.34) meio++; else if (!(povo === 'romano' && sub === 'jirau')) out.push(`${tag}: a peça do povo a ${r2(h)} de meia tela do meio`); // (the Roman's under a loft cooks at the wall by it)
    if (!p.quadro.sinal) out.push(tag + ': sem o lugar do sinal'); else if (visto(p, p.quadro.sinal) > 1.05) out.push(`${tag}: o sinal fora do quadro (${r2(visto(p, p.quadro.sinal))})`);
    // (the mirror: the same pieces, each across)
    const A = p.items.filter(i => !i.noite), B = e.items.filter(i => !i.noite), par = (a, b) => a.kind === b.kind && a.lv === b.lv && Math.abs(L - b.r[2] - a.r[0]) < 0.03 && Math.abs(a.r[1] - b.r[1]) < 0.03;
    if (A.length !== B.length || A.some(a => !B.some(b => par(a, b)))) out.push(tag + ': o espelho não é o mesmo'); if (p.quadro.espelho || !e.quadro.espelho) out.push(tag + ': o espelho não se diz');
    const f = q => q.doors[q.entrance.door].hinge; if (p.quadro.folha !== e.quadro.folha || f(p) === f(e)) out.push(`${tag}: a folha da porta não se espelha (${p.quadro.folha} ${f(p)}, ${e.quadro.folha} ${f(e)})`); }
  ok('c3 o olhar e o espelho', !out.length && n > 30, `${n} casas e os seus espelhos; a peça do povo no terço do meio em ${meio}${out.length ? ' · ' + some(out) : ''}`);
}
// ---------------------------------------------------------------- c8
if (want('c8')) {
  vazio(); const L = JSON.parse(fs.readFileSync(path.join(__dirname, 'casa-portas.json'), 'utf8')).filter((_, k) => k % 7 === 0), T = L.map(() => Infinity), cpu = () => { const e = process.cpuUsage(); return (e.user + e.system) / 1000; };
  for (let v = 0; v < 3; v++) L.forEach(([povo, W, D, u, dw, sub], k) => { const t = cpu(); C.planta({ povo, W, D, u, dw, sub, n: lote(W, D), casais: 1, lugares: 6 }); T[k] = Math.min(T[k], cpu() - t); });
  const O = T.map((t, k) => [t, k]).sort((a, b) => a[0] - b[0]), med = O[O.length >> 1][0], [pior, qual] = O[O.length - 1];
  ok('c8 o tempo de uma planta', med <= 10 && pior <= 120, `${T.length} casas: a mediana ${r2(med)} ms, a pior ${r2(pior)} ms (${L[qual].slice(0, 6).join(' ')}); as 376 moradias da megalópole, a esse passo, ${r2(T.reduce((a, t) => a + t, 0) / T.length * 376 / 1000)} s (o orçamento: 5, 60 e 3)`);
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
  // (who gets up in the night, or comes late: by the drawing's way — people3d.js mend — round the mats of who sleeps, wherever the plan has a way round)
  const out = []; let n = 0, volta = 0, sobre = 0; const W = G.People3D && G.People3D.wayPoints; if (!W) out.push('sem a porta P3.wayPoints'); else for (const u of [0.8, 1.3, 1.9]) { const b = nova({ u }), p = b && In.plan(b); if (!p || !p.ok) { out.push('a casa da prova não se armou'); continue; }
    const L = gente.slice(0, 6); L.forEach(v => poe(v, b, 1)); G.S.clock += 0.01; const M = In.esteiras(b).filter(e => e.deitados.length).map(e => e.it), TL = G.Space.TILE, E = p.entrance; const na = (lv, x, z) => M.some(i => i.lv === lv && x > i.r[0] + 0.1 && x < i.r[2] - 0.1 && z > i.r[1] + 0.1 && z < i.r[3] - 0.1);
    const t = p.stairs[0], at = [[E.x, E.z], [t.a[0], t.a[1]]]; for (const it of p.items) if (it.lv === 0 && it.spots) for (const s of it.spots) if (s.x !== undefined && !na(0, s.x, s.z) && In.passable(p, 0, Math.floor(s.x / In.CS), Math.floor(s.z / In.CS))) at.push([s.x, s.z]);
    for (const a of at) for (const c of at) { if (a === c) continue; n++; const P = W(b, p, 0, [[b.x * TL + a[0], b.y * TL + a[1], 0, 0, ''], [b.x * TL + c[0], b.y * TL + c[1], 0, 0, '']]); let reta = false, pisa = false; const anda = (A, C, f) => { const m = Math.ceil(Math.hypot(C[0] - A[0], C[1] - A[1]) / 0.05); for (let k = 0; k <= m; k++) if (na(0, A[0] + (C[0] - A[0]) * k / m - b.x * TL, A[1] + (C[1] - A[1]) * k / m - b.y * TL)) f(); };
      anda(P[0], P[P.length - 1], () => { reta = true; }); for (let k = 1; k < P.length; k++) anda(P[k - 1], P[k], () => { pisa = true; }); if (reta && !pisa) volta++; if (pisa) sobre++; } }
  if (!volta && !out.length) out.push('nenhum caminho deu a volta numa esteira: a prova não provou'); if (sobre > n * 0.1) out.push(`${sobre} de ${n} por cima de quem dorme`);
  ok('c7 o caminho da noite', !out.length, some(out) || `${n} caminhos entre a porta, a escada e os lugares do térreo; ${volta} deram a volta a quem dorme, ${sobre} por cima (sem volta)`);
}
if (want('c6')) {
  const ve = [], b = nova({ u: 1.4, casais: 1 }), p = b && In.plan(b); if (!p || !p.ok) ve.push('a casa da prova não se armou: ' + JSON.stringify(p && p.errs)); else {
    const cl = () => { const q = Object.assign({}, p); q.items = p.items.map(i => Object.assign({}, i, { r: i.r.slice() })); q.levels = p.levels.map(l => Object.assign({}, l)); q.rooms = p.rooms.map(m => Object.assign({}, m, { r: m.r.slice() })); return q; }; if (QA.casaPlanta(p).length) ve.push('acusou uma casa boa: ' + QA.casaPlanta(p)[0]);
    const caso = (w, f, re) => { const q = cl(); f(q); if (!QA.casaPlanta(q).some(x => re.test(x))) ve.push(w); }; const N = q => q.items.find(i => i.noite), de = (q, k) => q.items.find(i => new RegExp(k).test(i.kind) && !i.niche);
    caso('sobre um banco', q => { const c = de(q, 'banco'), n = N(q); n.lv = c.lv; n.r = [c.r[0], c.r[1], c.r[0] + 0.7, c.r[1] + 1.8]; }, /sobre banco/); caso('sobre a escada', q => { const s = q.stairs[0], n = N(q); n.lv = s.lv0; n.r = s.r.slice(); }, /sobre a escada/);
    caso('junto do fogo', q => { const f = de(q, 'lareira'), n = N(q); n.lv = f.lv; n.r = [f.r[2] + 0.05, f.r[1], f.r[2] + 0.75, f.r[1] + 1.8]; }, /do fogo/); caso('o fogo sob o jirau', q => { q.levels.find(l => l.lv === 1).kind = 'jirau'; }, /debaixo do jirau/);
    const L = gente.slice(0, 3); L.forEach(v => poe(v, b, 1)); L[2].sleeping = false; G.S.clock += 0.01; const real = In.places; const by = real(b).by, D = [...by].find(([, q]) => q.it && q.it.noite); if (!D) ve.push('ninguém se deitou'); else { const m = new Map(by); m.set(L[2].id, { b, lv: D[1].lv, x: (D[1].it.r[0] + D[1].it.r[2]) / 2, z: (D[1].it.r[1] + D[1].it.r[3]) / 2, it: null }); In.places = q => (q === b ? { by: m, with: new Map() } : real(q)); const e = []; for (let k = 0; k < 40 && !e.length; k++) QA.casa((s, v, t) => { if (/parado dentro/.test(t)) e.push(t); }, G.S); In.places = real; if (!e.length) ve.push('alguém parado na esteira de quem dorme'); } }
  ok('c6 o verificador vê', !ve.length, ve.length ? 'não viu: ' + some(ve) : 'a esteira sobre um banco, sobre a escada e junto do fogo, o fogo sob o jirau, alguém parado na esteira de quem dorme');
}
console.log(fails.length ? `FALHOU (${fails.join(', ')})` : 'PASSOU'); process.exit(fails.length ? 1 : 0);
