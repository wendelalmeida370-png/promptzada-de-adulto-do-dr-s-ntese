// postos: os postos de ofício de cada prédio (js/int-postos.js, D-971) contra o que cada um tem de ter (qa/postos-lista.js) — a
// lista de trabalho das ondas dos interiores 3, sem afrouxar.
//   p1 as amostras: toda planta de cada tipo × povo × degrau — cada posto com as palavras (In.PAPEIS), alcançado a pé da porta, o
//      assento sobre a peça, nenhuma peça nem marca de um posto no corredor; os mesmos duas vezes; a planta não muda; o tempo
//   p2 os três mundos prontos (cidade, metropole, mega): os mesmos casos em todo prédio de pé; o acaso e o mundo intactos
//   p1c dois lugares num: os postos do mesmo afazer em duas peças a menos de meio metro — o repartidor só dá um (contam por um só em
//      toda conta desta prova: In.postosCabem); os tipos com eles são os do L-2246, e um tipo novo é um achado novo
//   p3 a taverna, estrita: todo posto da que está feita em todo povo, degrau e mundo; e o que os planos ainda lhe pedem é um achado
//      com o seu número (L-2245), dito aqui — nunca uma linha pulada
//   p4 os casos ruins: o posto tomado pela pessoa (In.hold), salvo e carregado no meio; quem o tinha morre; a mão do deus funda e
//      derruba (a ruína não tem posto); o lugar do morto a quem pede depois; o posto de volta depois do load pelo gancho do afazer (In.holdAt); a planta trocada; a tela antes da planta (In.postosJa); a obra
//   p5 as portas dos ofícios que vêm: uma regra, um uso, uma peça, um papel novos sem mexer no int-postos.js; o papel que a receita diz
//      ganha da regra e da tábua; dois ofícios à mesma porta e dois guardas de uma regra só; a regra dita num gancho do mundo; a regra que
//      lê o mundo (o verificador a acusa); a pergunta torta; ninguém no corredor (a taverna, com um guarda pedido à porta dela)
//   p6 a lista: os 85 ofícios e as 13 condições têm lugar, os materiais têm fonte ou o porquê; e a matriz escrita
//   node qa/postos.js                 tudo (≈ 2 a 4 min; escreve o qa/postos-matriz.md)
//   ONLY=p1,p3,p5 node qa/postos.js   em segundos (sem os mundos: não escreve a matriz)      ·      TIPOS=cadeia,quartel só esses
const M = require('./nodemundo.js'); const fs = require('fs'), path = require('path');
const LI = require('./postos-lista.js');
const ONLY = (process.env.ONLY || 'p1,p2,p3,p4,p5,p6').split(','), on = k => ONLY.includes(k);
const G = M.load({ qa: true }); const In = G.Interiors, A = require('./postos-amostra.js')(G);
M.pronto(process.env.MUNDO || 'cidade'); // (a world open: what a file registers in a G.worldHooks is in the tables, as in the game)
const TIPOS = process.env.TIPOS ? process.env.TIPOS.split(',') : null;
const fails = []; const ok = (name, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | postos ${name} | ${info}`); if (!c) fails.push(name); };
const some = (a, k) => a.slice(0, k || 4).join(' / ') + (a.length > (k || 4) ? ` (e mais ${a.length - (k || 4)})` : '');
const cpu = () => { const u = process.cpuUsage(); return (u.user + u.system) / 1000; };
// (what is wrong with the posts of a plan is the checker's own question: qa/postos-inv.js)
const judge = (p, P) => globalThis.QA.postosJulga(p, P);
// ---------------------------------------------------------------- the list against what there is
const fits = LI.serve;
const tally = new Map(); // (row → { am: [k, n, missing peoples], mundo: { cidade: [k, n] } })
const T0 = r => { let t = tally.get(r); if (!t) tally.set(r, t = { am: [0, 0], falta: new Set(), mu: {} }); return t; };
const rowsOf = (t, n, c) => LI.LISTA.filter(r => !r.novo && LI.vale(r, t, n, c));
function against(t, c, g, P, mundo) { const miss = []; for (const r of rowsOf(t, g.n, c)) { const have = In.postosCabem(P.filter(q => fits(r, q))).length, need = LI.quantos(r, t, g.k), T = T0(r), good = have >= need; const A0 = mundo ? T.mu[mundo] || (T.mu[mundo] = [0, 0]) : T.am; A0[1]++; if (good) A0[0]++; else { if (!mundo) T.falta.add(`${c}${A.degraus(t).length > 1 || r.tipos.length > 1 ? ` ${t} ${g.n * 4} m` : ''}`); miss.push({ r, have, need }); } } return miss; }
const nome = r => `${r.papel.join('|')}/${r.faz.join('|')}${r.fn ? '@' + r.fn.join('|') : ''}`;
const DOIS = new Set(['feira', 'mercado', 'biblioteca', 'temple', 'praca', 'taverna', 'grande_palacio']); // (L-2246: whose plans have two places in one — the owner of each plan puts them half a metre apart)
const dois = (t, P) => P.filter((q, i) => P.slice(0, i).some(e => e.lv === q.lv && e.papel === q.papel && e.faz === q.faz && e.item !== q.item && Math.hypot(e.x - q.x, e.z - q.z) < 0.5)).length;
const strict = []; // (what the tavern misses)

// ================================================================ p1: the sample plans
let nAm = 0;
if (on('p1') || on('p3') || on('p6')) {
  const bad = [], broken = [], twice = [], changed = [], num = {}; let nP = 0, tP = 0, worst = ['', 0], chao = {};
  A.cada((t, c, g) => {
    const m = A.faz(t, c, g.n); nAm++; if (!m.p || !m.p.ok) { broken.push(`${t} ${c} ${g.n * 4} m: ${((m.p || {}).errs || ['sem planta'])[0]}`); return; }
    const s0 = JSON.stringify([m.p.items, m.p.marks, m.p.rooms, m.p.zones, m.p.groups]); const t0 = cpu(); const P = In.postosDaPlanta(m.p); const dt = cpu() - t0; tP += dt; nP += P.length; if (dt > worst[1]) worst = [`${t} ${c} ${g.n * 4} m`, dt];
    if (JSON.stringify([m.p.items, m.p.marks, m.p.rooms, m.p.zones, m.p.groups]) !== s0) changed.push(t); if (JSON.stringify(In.postosDaPlanta(m.p)) !== JSON.stringify(P)) twice.push(t);
    for (const w of new Set(judge(m.p, P))) bad.push(`${t} ${c} ${g.n * 4} m: ${w}`);
    for (const q of P) if (q.chao && q.papel !== 'morador') { const k = `${t}: ${q.papel}/${q.faz}`; chao[k] = (chao[k] || 0) + 1; }
    const d2 = dois(t, P); if (d2) num[t] = (num[t] || 0) + d2;
    const miss = against(t, c, g, P); if (t === 'taverna') for (const x of miss) if (x.r.estrita) strict.push(`amostra ${c} ${g.n * 4} m: ${nome(x.r)} (${x.have} de ${x.need})`);
  }, { tipos: TIPOS });
  if (on('p1')) {
    ok('p1a as amostras: cada posto com as palavras, alcançado a pé, sentado na peça, fora do corredor', !bad.length && !broken.length, bad.length || broken.length ? some(broken.concat(bad), 6) : `${nP} postos em ${nAm} plantas de ${(TIPOS || A.TIPOS).length} tipos`);
    ok('p1b os mesmos postos duas vezes, e a planta não muda', !twice.length && !changed.length, `${twice.length} diferentes, ${changed.length} plantas mexidas; ${(tP / nAm).toFixed(1)} ms por planta, a mais cara ${worst[1].toFixed(0)} ms (${worst[0]})`);
    { const novo = Object.keys(num).filter(t => !DOIS.has(t)); ok('p1c dois lugares num só nos tipos do L-2246', !novo.length, (novo.length ? 'NOVO: ' + novo.join(', ') + ' — ' : '') + (Object.entries(num).map(([t, n]) => `${t} ${n}`).join(', ') || 'nenhum')); }
    console.log('  no chão, sem assento (para as receitas das ondas): ' + (Object.keys(chao).join(', ') || 'ninguém'));
  }
}
// ================================================================ p2: the three ready worlds
const MUNDOS = (process.env.MUNDOS || 'cidade,metropole,mega').split(','); const seen = {}; const tem = {}; const conta = {};
if (on('p2')) for (const w of MUNDOS) {
  M.pronto(w); const s = G.S, rng = JSON.stringify([s.rng, s.nextId, s.day]); const bad = [], broken = []; let n = 0, nP = 0; const t0 = cpu();
  for (const f of s.factions.values ? s.factions.values() : s.factions) for (const [k, q] of Object.entries(f.stock || {})) if (q > 0) tem[k] = (tem[k] || 0) + q;
  for (const b of s.buildings.values()) { if (!b.ip || !In.TYPES[b.ip.t] || b.type === 'ruin' || !b.built || (TIPOS && !TIPOS.includes(b.type))) continue; n++; const p = In.plan(b); if (!p || !p.ok) { broken.push(`${b.type}#${b.id}`); continue; }
    const P = In.postos(b); nP += P.length; for (const x of new Set(judge(p, P))) bad.push(`${b.type}#${b.id} (${b.ip.c}): ${x}`);
    const g = A.degraus(b.type).find(q => q.n === b.w) || { n: b.w, k: 0 }; const miss = against(b.type, b.ip.c, g, P, w); if (b.type === 'taverna') for (const x of miss) if (x.r.estrita) strict.push(`${w} #${b.id} (${b.ip.c} ${b.w * 4} m): ${nome(x.r)} (${x.have} de ${x.need})`); }
  conta[w] = [n, nP]; const same = JSON.stringify([s.rng, s.nextId, s.day]) === rng;
  ok(`p2 ${w}: em todo prédio de pé, cada posto alcançado, sentado na peça, fora do corredor; o acaso e o mundo intactos`, !bad.length && !broken.length && same && M.limpo(), bad.length || broken.length ? some(broken.concat(bad), 6) : `${nP} postos em ${n} prédios, ${((cpu() - t0) / 1000).toFixed(0)} s de CPU com as plantas${same ? '' : '; O MUNDO MUDOU'}${M.limpo() ? '' : '; ERROS ' + JSON.stringify(M.erros()).slice(0, 200)}`);
}
// ================================================================ p3: the tavern, strict
if (on('p3')) {
  const TV = LI.LISTA.filter(r => r.tipos.includes('taverna') && !r.novo), n = TV.filter(r => r.estrita).length;
  const solta = TV.filter(r => !r.estrita && !r.achado).map(r => `${nome(r)}: nem estrita nem um achado`), feito = TV.filter(r => r.achado && (tally.get(r) || { am: [0, 0] }).am[1] && tally.get(r).am[0] === tally.get(r).am[1]).map(r => `${nome(r)}: já existe em todo povo — passa às estritas da qa/postos-lista.js`);
  const falta = TV.filter(r => r.achado && !feito.some(w => w.startsWith(nome(r) + ':'))); const L = strict.concat(solta, feito);
  ok('p3 a taverna tem todos os postos da que está feita (estrita)', !L.length, L.length ? some(L, 6) : `os ${n} postos em todo povo e degrau${on('p2') ? ' e em toda taverna dos mundos' : ''}`);
  console.log(`  o que os planos ainda lhe pedem, e falta (${[...new Set(falta.map(r => r.achado))].join(', ')}): ` + (falta.map(r => { const T = tally.get(r) || { am: [0, 0] }; return nome(r) + (T.am[0] ? ` (${T.am[0]} de ${T.am[1]})` : ''); }).join(', ') || 'nada')); }
// ================================================================ p4: the bad cases, in the world
if (on('p4')) {
  M.pronto('cidade'); const out = [], said = []; const sigs = b => JSON.stringify(In.postos(b)); const step = f => { G.inSim++; try { return f(); } finally { G.inSim--; } };
  const bld = t => [...G.S.buildings.values()].filter(b => b.type === t && b.built && b.ip).sort((a, b) => a.id - b.id)[0];
  // (a post taken: the smith at the anvil, by the share-out's door — the place he gets is the post's)
  const fj = bld('forja') || bld('workshop') || bld('taverna'); const po = In.postosDe(fj, { faz: ['martelar', 'trabalhar', 'servir'] })[0]; const set = G.S.settlements.get(fj.set);
  const v = [...G.S.villagers.values()].filter(q => q.set === set.id && q.age >= 20 && q.age < 50 && !q.captive && !q.jail && q.aboard === undefined).sort((a, b) => a.id - b.id)[0] || [...G.S.villagers.values()].find(q => q.age >= 20);
  const got = step(() => { G.Vg.setTask(v, { type: 'prova', id: fj.id, pri: 3, st: 1, use: po.use, kind: 'work' }); return In.hold(v, fj, po.use, In.postoEscolhe(po)); });
  if (!got || got.item !== po.item || Math.hypot(got.x - po.x, got.z - po.z) > 0.8) out.push(`o posto ${po.papel}/${po.faz} de ${fj.type} não se toma: ${JSON.stringify(got && { item: got.item, x: got.x, z: got.z })} ≠ ${JSON.stringify({ item: po.item, x: po.x, z: po.z })}`); else said.push(`${po.papel}/${po.faz} tomado pelo In.hold`);
  // (saved and loaded in the middle: every building's posts the same)
  const before = new Map([...G.S.buildings.values()].filter(b => b.ip).map(b => [b.id, sigs(b)])); M.salvarCarregar(); let dif = 0; for (const b of G.S.buildings.values()) if (b.ip && before.has(b.id) && before.get(b.id) !== sigs(b)) dif++; if (dif) out.push(`${dif} prédios com outros postos depois do load`); else said.push(`salvo e carregado: os mesmos em ${before.size} prédios`);
  // (after the load the errand's own hook sets the errand again and takes the post back by the piece and its place — as kept, v.task.lugar)
  { const lug = got && [got.item, got.q]; const f1 = G.S.buildings.get(fj.id), v1 = G.S.villagers.get(v.id); const back = step(() => { G.Vg.setTask(v1, { type: 'prova', id: fj.id, pri: 3, st: 1, use: po.use, kind: 'work' }); G.Vg.enter(v1, f1, v1.task); return lug && In.holdAt(v1, f1, lug[0], lug[1]); }); if (!back || !v1.task.lugar || v1.task.lugar[0] !== po.item) out.push('o posto não voltou depois do load pelo In.holdAt'); else said.push('depois do load o posto volta pelo In.holdAt');
    // (while he has it another is refused; he dies, and the next to ask has it)
    const w = [...G.S.villagers.values()].filter(q => q.id !== v.id && q.set === f1.set && q.age >= 20 && q.age < 50 && !q.captive && !q.jail && q.aboard === undefined).sort((a, b) => a.id - b.id)[0]; const only = q => In.postoEscolhe(po)(q);
    const ask = () => step(() => { G.Vg.setTask(w, { type: 'prova', id: fj.id, pri: 3, st: 1, use: po.use, kind: 'work' }); return In.hold(w, f1, po.use, only); });
    if (!w) out.push('ninguém mais para pedir o posto'); else { const a1 = ask(); if (a1 && a1.item === po.item && Math.hypot(a1.x - po.x, a1.z - po.z) < 0.5) out.push('o posto tomado foi dado a outro'); step(() => G.Village.kill(v1, 'old')); const a2 = ask(); if (!a2 || a2.item !== po.item) out.push('o lugar do morto não passou a quem pediu: ' + JSON.stringify(a2 && a2.item)); else said.push('tomado, outro não o tem; morto o dono, o próximo o toma'); step(() => G.Vg.endTask(w)); } }
  // (who had it dies: the place is still the building's)
  const f2 = G.S.buildings.get(fj.id); const s0 = sigs(f2); if (s0 !== before.get(fj.id)) out.push('o morto levou o posto'); else said.push('quem o tinha morreu: o posto fica');
  // (the drawing's door: with no plan made it does not make one, and says null; the plan done, the same list)
  In.uncache(); M.salvarCarregar(); const f3 = G.S.buildings.get(fj.id); const ja = In.ready(f3) ? 'pronta' : In.postosJa(f3); if (ja !== null && ja !== 'pronta') out.push('o postosJa fez a planta na hora'); for (let k = 0; k < 4000 && !In.ready(f3); k++) In.pump(4); const j2 = In.postosJa(f3); if (!j2 || JSON.stringify(j2) !== s0) out.push('o postosJa depois da planta não dá os postos'); else said.push('a tela espera a planta');
  // (the hand of the god: a gaol founded, its posts; a site has none; pulled down, the ruin has none)
  const city = [...G.S.settlements.values()].sort((a, b) => G.Village.pop(b.id) - G.Village.pop(a.id))[0]; const cd = step(() => G.Village.handFound(city, 'cadeia', null, { built: true, R: 60 }) || G.Village.handFound(city, 'taverna', 'taberna', { built: true, R: 60 }));
  if (!cd) out.push('o deus não achou lote'); else { const n1 = In.postos(cd).length; cd.built = false; const n0 = In.postos(cd).length; cd.built = true; step(() => G.Village.destroyBuilding(cd, 'deus')); const r = G.S.buildings.get(cd.id); const n2 = r ? In.postos(r).length : 0; if (!n1 || n0 || n2) out.push(`fundada ${n1}, em obra ${n0}, em ruína ${n2}`); else said.push(`${cd.type === 'ruin' ? 'o prédio' : cd.type} do deus: ${n1} postos; em obra e em ruína, nenhum`); }
  // (another plan for the same building: another list — never the one kept)
  const tv = bld('taverna'); if (tv) { const a = sigs(tv), q = tv.ip.q; tv.ip.q = (q | 0) === 2 ? 0 : 2; const c = sigs(tv); tv.ip.q = q; if (a === c) out.push('a planta trocada deu os postos de antes'); else if (sigs(tv) !== a) out.push('a planta de volta, outros postos'); else said.push('a planta que muda muda os postos'); }
  if (globalThis.QA && QA.check) { const L = QA.check().filter(q => q.sys === 'postos'); if (L.length) out.push('o verificador: ' + some(L.map(q => q.msg), 2)); }
  ok('p4 os casos ruins: tomado, salvo no meio, o morto, a tela, o deus que funda e derruba, a planta trocada', !out.length && M.limpo(), out.length ? some(out, 6) : said.join('; ') + (M.limpo() ? '' : '; ERROS ' + JSON.stringify(M.erros()).slice(0, 200)));
}
// ================================================================ p5: the doors for the trades that come
if (on('p5')) {
  const out = [], dito = []; const m = A.faz('cadeia', 'romano', A.degraus('cadeia')[0].n); const L0 = In.postosDaPlanta(m.p);
  In.postoPapel('prova-chefe', 'o chefe da prova'); In.postoRule('cadeia', K => [K.nas('mesa-escriba', 'escrever', { papel: 'prova-chefe', oficio: 'guarda', faz: 'mandar' }), K.chao(K.sala(['corredor', 'guarda', 'salao']), K.porta(), 0.9, { papel: 'guarda', oficio: 'guarda', faz: 'vigiar' }), null]);
  const L1 = In.postosDaPlanta(m.p); const ch = L1.filter(q => q.papel === 'prova-chefe'), gd = L1.find(q => q.papel === 'guarda' && q.item === null); if (ch.length !== 1 || ch[0].de !== 'regra' || L1.some(q => q.papel === 'carcereiro' && q.faz === 'escrever')) out.push('a regra nova não tomou a mesa'); if (!gd || !gd.ok || !In.standsAt(m.p, gd.lv, gd.x, gd.z, In.BODY.r)) out.push('o posto no chão nu não se armou'); if (L1.length !== L0.length + 1) out.push(`${L0.length} → ${L1.length} postos`);
  const why = judge(m.p, L1); if (why.length) out.push(some(why, 2));
  In.postoPeca('chaves', 'pegar', { papel: 'prova-chefe', oficio: '', faz: 'contar' }); if (!In.postosDaPlanta(m.p).some(q => q.faz === 'contar')) out.push('a tábua da peça não entrou'); In.postoPeca('chaves', 'pegar', { papel: 'carcereiro', oficio: 'carcereiro', faz: 'chaves' });
  // (two trades at one door, and two guards from one rule: four posts, each on its own floor; the count said)
  { const q0 = A.faz('quartel', 'romano', A.degraus('quartel')[0].n).p; const n0 = In.postosDaPlanta(q0).length, g = (papel, faz) => K => [0, 1].map(() => K.chao(K.sala(['patio', 'corredor', 'salao', 'dormitorio']), K.porta(), 0.9, { papel, oficio: '', faz }));
    const r1 = g('guarda', 'vigiar'), r3 = g('conferente', 'conferir'); In.postoRule('quartel', r1); In.postoRule('quartel', r3); const Q = In.postosDaPlanta(q0), F = Q.filter(q => q.item === null && q.de === 'regra'); if (F.length !== 4 || Q.length !== n0 + 4) out.push(`quatro postos à mesma porta: ${F.length} (${Q.semLugar.join(', ')})`); else if (In.postosCabem(F).length !== 4) out.push('dois postos no mesmo chão'); const y = judge(q0, Q); if (y.length) out.push('à mesma porta: ' + some(y, 2));
    In.postoRule('quartel', null, r3); if (In.postosDaPlanta(q0).filter(q => q.papel === 'conferente').length || In.postosDaPlanta(q0).length !== n0 + 2) out.push('tirar a minha regra tirou outra'); In.postoRule('quartel', null, r1); }
  // (a guard asked for at the tavern's door, whose way is a metre wide and more: never in it — and where the room has no other floor, said)
  { const rt = K => K.chao(K.sala('salao'), K.porta(), 0.9, { papel: 'guarda', oficio: 'guarda', faz: 'vigiar' }); In.postoRule('taverna', rt); let sim = 0, nao = 0; const ruim = [];
    A.cada((t, c, g) => { const p = A.faz(t, c, g.n).p, P = In.postosDaPlanta(p), e = P.find(q => q.item === null && q.faz === 'vigiar'), w = judge(p, P); if (e) sim++; else nao++; if (e ? w.length : !w.some(x => /posto perdido/.test(x))) ruim.push(`${c} ${g.n * 4} m: ${w[0] || 'o posto perdido não é dito'}`); }, { tipos: ['taverna'] }); In.postoRule('taverna', null, rt); if (ruim.length) out.push('à porta da taverna: ' + some(ruim, 2)); if (!sim) out.push('nenhum guarda à porta da taverna'); dito.push(`um guarda à porta da taverna: ${sim} com chão fora do corredor, ${nao} sem (ditos)`); }
  // (a rule that reads the world: the list kept is not the plan's any more, and the checker says so)
  { const b = [...G.S.buildings.values()].find(q => q.type === 'forja' && q.built && q.ip) || [...G.S.buildings.values()].find(q => q.type === 'house' && q.built && q.ip); let dia = 0; const rw = K => (dia ? K.nas('*', '*', { papel: 'guarda', oficio: '', faz: 'dia' }) : null); In.postoRule(b.type, rw); In.postos(b); dia = 1; let viu = 0; const add = (s, sev, m) => { if (/lê o mundo/.test(m)) viu = Math.max(viu, 5 - sev); }; for (let k = 0; k < 400 && !viu; k++) globalThis.QA.postos(add, G.S); if (viu !== 4) out.push('a regra que muda com o mundo não é acusada'); In.postoRule(b.type, null, rw); }
  // (said in a world hook, as a file loaded before must: one rule after two worlds)
  { let n = 0; const rh = K => { n++; return K.nas('mesa-escriba', 'escrever', { papel: 'guarda', oficio: 'guarda', faz: 'registrar' }); }; const antes = In.postosDaPlanta(m.p).filter(q => q.faz === 'registrar').length; G.worldHooks.push(() => In.postoRule('cadeia', rh)); M.salvarCarregar(); M.salvarCarregar(); n = 0; const k = In.postosDaPlanta(m.p).filter(q => q.faz === 'registrar').length; if (antes || k !== 1 || n !== 1) out.push(`a regra num gancho do mundo: ${k} postos, dita ${n} vez(es)`); G.worldHooks.pop(); In.postoRule('cadeia', null, rh); }
  // (asked crookedly: nobody, and counted — never everybody)
  { const b = [...G.S.buildings.values()].find(q => q.built && q.ip && In.postos(q).length); const n0 = In.postoErr.n; if (In.postosDe(b, { papeis: 'guarda' }).length || In.postoErr.n !== n0 + 1) out.push('um campo que não existe devolveu postos'); if (In.postosDe(b, { item: null }).some(q => q.item !== null)) out.push('item: null não é o chão'); In.postoErr.n = 0; }
  // (what the recipe says goes before a rule and the table: the piece's, the mark's, the zone's, the group's)
  const n = m.p; const it = n.items.find(q => q.kind === 'mesa-escriba'), z = Object.assign({}, n, { items: n.items.map(q => (q === it ? Object.assign({}, q, { papel: 'escriba', oficio: 'escriba', faz: 'escrever' }) : q)), zones: [{ id: 0, lv: it.lv, room: it.room, r: it.r, papel: 'guarda', faz: 'vigiar' }] }); const L2 = In.postosDaPlanta(z); if (!L2.some(q => q.item === it.id && q.papel === 'escriba' && q.de === 'planta') || L2.some(q => q.item === it.id && q.papel === 'prova-chefe')) out.push('a receita não ganhou da regra'); if (!L2.some(q => q.id.endsWith(':p:z0') && q.papel === 'guarda')) out.push('a zona da receita não virou posto');
  ok('p5 as portas: uma regra, uma peça e um papel novos de fora, um posto no chão nu; a receita antes da regra, a regra antes da tábua', !out.length, out.length ? some(out, 6) : `a cadeia de ${L0.length} a ${L1.length} postos sem tocar no int-postos.js; ${dito.join('; ')}`);
}
// ================================================================ p6: the list and the matrix
if (on('p6')) {
  const out = []; const quem = new Set(LI.LISTA.flatMap(r => r.quem)); for (const k of Object.keys(LI.OFICIOS)) if (!quem.has(k) && !LI.SEM_PREDIO[k]) out.push(`o ofício ${k} sem lugar`); for (const k of Object.keys(LI.CONDICOES)) if (!quem.has('c:' + k) && !LI.SEM_PREDIO[k]) out.push(`a condição ${k} sem lugar`);
  for (const r of LI.LISTA) { for (const k of r.precisa) if (!LI.MATERIAIS[k]) out.push(`o material ${k} sem linha`); for (const q of r.quem) if (!q.startsWith('f:') && !(q.startsWith('c:') ? LI.CONDICOES[q.slice(2)] : LI.OFICIOS[q])) out.push(`quem é «${q}»?`); if (!r.novo) for (const t of r.tipos) if (!G.BDEF[t]) out.push(`o tipo ${t} não existe`); }
  for (const t of A.TIPOS) if (t !== 'ruin' && !LI.LISTA.some(r => r.tipos.includes(t))) out.push(`o tipo ${t} fora da lista`); if (Object.keys(LI.OFICIOS).length !== 85 || Object.keys(LI.CONDICOES).length !== 13) out.push('não são 85 ofícios e 13 condições');
  const full = on('p2') && !TIPOS && !process.env.MUNDOS; let wrote = 'sem os mundos: a matriz não se escreve';
  const semFonte = k => LI.semFonte(G, k);
  if (full) { const txt = matriz(semFonte), f = path.join(__dirname, 'postos-matriz.md'); const old = fs.existsSync(f) ? fs.readFileSync(f, 'utf8') : ''; fs.writeFileSync(f, txt); wrote = old === txt ? 'a matriz é a mesma' : 'a matriz escrita: qa/postos-matriz.md'; }
  ok('p6 a lista: os 85 ofícios, as 13 condições, os tipos e os materiais', !out.length, out.length ? some(out, 8) : `${LI.LISTA.length} linhas de ${new Set(LI.LISTA.flatMap(r => r.tipos)).size} tipos (${LI.NOVOS.length} que não existem); ${wrote}`);
}
function matriz(semFonte) {
  const st = r => { if (r.novo) return '◻'; const T = tally.get(r); const plan = r.tipos.some(t => In.TYPES[t]); if (!plan) return '◻'; if (!T || !T.am[1]) return '◻'; return T.am[0] === T.am[1] ? '✔' : T.am[0] ? '◐' : '◻'; };
  const parte = r => !r.precisa.some(semFonte) && A.POVOS.filter(c => !(r.povos && r.povos.includes(c) === r.fora) && LI.espera(G, r, c).length); // (the row waits only among some peoples: the ink of the papyrus and of the amate)
  const mats = r => r.precisa.map(k => (semFonte(k) ? `**${LI.MATERIAIS[k].nome || k}**` : LI.MATERIAIS[k].nome || k)).join(', ') + (parte(r).length ? ` (**tinta**: ${parte(r).join(', ')})` : '') || '—';
  const quem = r => r.quem.map(q => (q.startsWith('f:') ? q.slice(2) : q.startsWith('c:') ? LI.CONDICOES[q.slice(2)] : LI.OFICIOS[q])).join(', ');
  const O = []; O.push('# Os postos de cada prédio — a lista de trabalho das ondas', '', 'Gerado por `node qa/postos.js` (não edite: a lista é o `qa/postos-lista.js`, os postos são os do `In.postos`, `js/int-postos.js`).', '',
    `**✔** há em toda amostra (tipo × povo × degrau) · **◐** há em parte · **◻** não há. Os mundos: em quantos dos prédios de pé o posto está inteiro. **Em negrito**, o material sem fonte no mundo de hoje (D-440): o posto espera a fonte, nunca a inventa. Dois lugares a menos de meio metro contam por um (L-2246): o repartidor só dá um deles.`, '');
  O.push('## O resumo', '', '| Onda | Postos | ✔ | ◐ | ◻ | à espera de um material sem fonte | só no papiro e no amate, à espera da tinta | dos ◻, em prédio que não existe ou sem planta |', '|---|---|---|---|---|---|---|---|'); const tot = [0, 0, 0, 0, 0, 0, 0];
  for (const [o, nm] of Object.entries(LI.ONDAS)) { const R = LI.LISTA.filter(r => r.onda === o); const c = [R.length, ...['✔', '◐', '◻'].map(s => R.filter(r => st(r) === s).length), R.filter(r => r.precisa.some(semFonte)).length, R.filter(r => parte(r).length).length, R.filter(r => st(r) === '◻' && !r.tipos.some(t => In.TYPES[t])).length]; c.forEach((x, i) => { tot[i] += x; }); O.push(`| **${o}** ${nm} | ${c.join(' | ')} |`); } O.push(`| **tudo** | ${tot.join(' | ')} |`, '');
  O.push(`Nos mundos prontos: ${Object.entries(conta).map(([w, [n, q]]) => `${w}, ${q} postos em ${n} prédios`).join('; ')}.`, '');
  O.push('## Os materiais', '', '| Material | A fonte de hoje | Visto nos três mundos | Quem o pede |', '|---|---|---|---|');
  for (const [k, m] of Object.entries(LI.MATERIAIS)) { const R = LI.LISTA.filter(r => r.precisa.includes(k) || (!r.precisa.some(semFonte) && semFonte(k) && parte(r) && parte(r).length && A.POVOS.some(c => LI.espera(G, r, c).includes(k)))); if (!R.length) continue; const v = (m.bens || []).filter(b => tem[b] > 0); const falta = semFonte(k); O.push(`| ${falta ? `**${m.nome || k}**` : m.nome || k} | ${falta ? `**nenhuma**: ${m.sem}` : m.sempre ? 'o catálogo das coisas' + (m.nota ? ` (${m.nota})` : '') : `o armazém: ${m.bens.filter(b => !m.sem || G.Eco.GOODS[b]).map(b => G.Eco.name(b)).join(', ')}${m.nota ? ` (${m.nota})` : ''}`} | ${falta ? '—' : m.sempre ? '—' : v.length ? 'sim' : '**não**'} | ${R.length} postos${falta ? ': ' + [...new Set(R.map(r => r.papel[0]))].join(', ') : ''} |`); } O.push('');
  for (const [o, nm] of Object.entries(LI.ONDAS)) { O.push(`## ${o === '—' ? 'A taverna' : `Onda ${o} — ${nm}`}`, ''); const byT = new Map(); for (const r of LI.LISTA.filter(r => r.onda === o)) { const k = r.tipos.join(', '); if (!byT.has(k)) byT.set(k, []); byT.get(k).push(r); }
    for (const [t, R] of byT) { const nv = LI.NOVOS.find(q => q.id === t); O.push(`### ${nv ? `${nv.nome} (não existe; a saída provável: ${nv.saida})` : `\`${t}\`${R[0].tipos.some(x => In.TYPES[x]) ? '' : ' (sem planta)'}`}`, '', `| | O posto | Quem | A peça | Os materiais | O patch | ${MUNDOS.join(' · ')} | Falta em |`, '|---|---|---|---|---|---|---|---|');
      for (const r of R) { const T = tally.get(r) || { falta: new Set(), mu: {} }; const s = st(r); const F = [...T.falta]; O.push(`| ${s} | ${r.papel.join('/')} · ${r.faz.join('/').replace(/^\*$/, 'está ali')}${r.n.some(x => x > 1) ? ` ×${r.n.join('/')}` : ''}${r.min ? ` (${r.min * 4} m ou mais)` : ''}${r.povos ? ` (${r.fora ? 'menos ' : ''}${r.povos.join(', ')})` : ''} | ${quem(r)} | ${r.peca} | ${mats(r)} | ${r.patch === null ? 'nenhum' : r.patch} | ${r.novo ? '—' : MUNDOS.map(w => (T.mu[w] ? T.mu[w].join('/') : '–')).join(' · ')} | ${s === '◐' ? F.slice(0, 6).join(', ') + (F.length > 6 ? ` e mais ${F.length - 6}` : '') : ''} |`); } O.push(''); } }
  O.push('## Sem prédio', '', Object.entries(LI.SEM_PREDIO).map(([k, w]) => `- **${LI.OFICIOS[k] || LI.CONDICOES[k]}**: ${w}`).join('\n'), ''); return O.join('\n');
}
const err = M.erros(); if (Object.keys(err.mod).length || err.console.length) ok('sem erros de módulo', false, JSON.stringify(err).slice(0, 300));
console.log(fails.length ? `FALHAS: ${fails.join(', ')}` : 'TUDO PASSOU'); process.exit(fails.length ? 1 : 0);
