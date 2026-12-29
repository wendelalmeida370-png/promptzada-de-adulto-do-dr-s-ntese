// dezoito: a regra dos dezoito, provocada de propósito (D-2140 a D-2142; L-3550 a L-3552). Em Node, no mundo pronto «guerra mundial»
// (d3 e d7 no «cidade»). Fala de números e de estados. Quem não tem 18 anos (G.Vg.grown, a única conta):
//   d1  uma cidade cai: os seus jovens e crianças vivos, livres e na cidade; na noite seguinte dormem debaixo de um teto, com um adulto
//   d2  um bando à caça de cativos entra numa cidade: leva gente crescida; de quem não cresceu, ninguém levado, ninguém ferido por gente
//   d3  um povo acaba e não fica ninguém crescido na cidade dele: as crianças partem a pé e vivem na cidade mais próxima, com quem as recebe
//   d4  aos 16, um furto e um soco: o guarda leva para casa, a casa devolve no livro, cela nenhuma; aos 17, furto nenhum por conta própria
//   d5  um motim, com a praça cheia de gente de 15 a 17: só gente crescida se amotina
//   d6  a pena e a ordem secreta: a justiça não os condena, a ordem não os recebe nem os chama de noite
//   d7  a festa do sacrifício: com um cativo de 17 e nenhum outro, um peru; com um crescido, o crescido
//   d8  a noite da taverna: nenhum menor de 18 às mesas, servido ou num jogo; servir às mesas, só de dia (de 14 em diante)
//   d9  o corpo do deus aos 15: senta-se e come; a bebida e o jogo, recusados com o motivo; não ergue arma contra gente, nem ninguém contra ele
//   d10 um save de antes da regra — um cativo de 12, um preso de 16, um condenado de 17, um de 16 na tropa —: o mundo solta-os uma vez, com
//       uma linha na vida; salvo no meio, aberto outra vez, sem linha repetida
//   d11 quem cria morre: a criança passa a outro da cidade
//   d12 a mãe levada volta: a criança volta para ela, e as duas vidas o dizem
//   d13 tios e sobrinhos, avós e netos: não casam, nem com o do meio já morto; primos podem
//   d14 o ouvido da taverna: do assento de um ao do outro, no mesmo andar, sem parede no meio — nunca do ponto da porta
//   node qa/dezoito.js      (≈ 10 min com a máquina livre; ONLY=d1,d2 para algumas; JOGO=PASTA para o jogo de antes, onde tem de falhar)
const fs = require('fs'), path = require('path'), vm = require('vm');
const M = require('./nodemundo.js');
const G = M.load({ qa: true, pacotes: false, root: process.env.JOGO ? path.resolve(process.env.JOGO) : undefined, extra: ['js/space.js', 'js/people3d.js', 'js/anim-gait.js', 'js/anim-clips.js', 'js/anim-body.js', 'js/possess.js', 'js/interact.js', 'js/avatar.js', 'js/interacao-clips.js', 'js/cardapio-ui.js'] });
if (!QA.dezoito) vm.runInThisContext(fs.readFileSync(path.join(__dirname, 'dezoito-inv.js'), 'utf8'), { filename: 'dezoito-inv.js' });
const ONLY = process.env.ONLY ? process.env.ONLY.split(',') : null; const on = k => !ONLY || ONLY.includes(k);
const fails = []; const ok = (name, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | dezoito ${name} | ${info}`); if (!c) fails.push(name); return !!c; };
const S = () => G.S, V = () => [...S().villagers.values()], J = v => v.age < 18, inteiro = v => Math.floor(v.age);
const god = f => { G.inSim++; try { return f(); } finally { G.inSim--; } };
const abre = w => { M.pronto(w); M.viver(12); }; // (o que um save de antes trouxe, solto: d10 o prova)
const regra = () => { const out = []; QA.dezoito((sys, sev, msg) => out.push(`S${sev} ${msg}`), S()); return out; };
const ver = () => { const r = regra(); return r.length ? ` — VERIFICADOR: ${r.slice(0, 3).join('; ')}` : ''; };
const livre = v => !v.captive && !v.jail && !v.aboard && !v.wrecked && !v.held && !v.ug;
const nav = v => (v.bio || []).map(q => (q[1] === 'note' ? q[2] : q[1])); // (as linhas da vida)
const crueis = f => { const r = G.Politics.ruler(f); if (!r) return; const p = Object.assign({}, G.Politics.persona(r)); p.cru = 0.95; p.agg = 0.9; r.pe = p; };
const cidades = f => G.Fac.settlementsOf(f.id);
const da = set => V().filter(v => v.set === set.id);
// (onde vive uma criança: debaixo de que teto, com quem)
const comAdulto = v => V().some(o => o !== v && !J(o) && !o.captive && o.set === v.set && ((v.home && o.home === v.home) || o.id === v.tutor || o.id === v.mother || o.id === v.father));
const ate = (f, seg) => { const t0 = S().clock; while (!f() && S().clock - t0 < seg) M.viver(0.5); return f(); };
const noite = () => { let d = S().day; if (S().time > 0.85) d++; G.Skip.on = true; G.FX.off = true; try { let k = 0; while (!(S().day > d || (S().day === d && S().time >= 0.95)) && k++ < 900) G.Main.skipStep(1); } finally { G.Skip.on = false; G.FX.off = false; } };
const fogo = (A, E) => { const r = G.Fac.rel(A.id, E.id); if (r) { r.met = r.met || 1; if (r.st !== 'guerra') god(() => G.Politics.declareWar(A, E, 'prova')); } };
// (um bando do atacante já dentro da cidade)
const bando = (A, E, T, n, goal) => { const L = V().filter(v => G.Fac.idOfV(v) === A.id && livre(v) && !J(v) && v.age < 55 && v.id !== A.leader && !(v.task && v.task.pri >= 3)).sort((a, b) => (b.role === 'guerreiro') - (a.role === 'guerreiro') || a.id - b.id).slice(0, n);
  for (const v of L) { G.Vg.endTask(v); v.inside = 0; const p = G.W.randomNear(T.cx, T.cy, 4) || [T.cx, T.cy]; v.x = p[0]; v.y = p[1]; v.hp = 100; v.hunger = 10; }
  const b = god(() => G.War.makeBand(A, E, T, L, goal, { landed: true, from: cidades(A)[0].id })); return { b, L }; };
const seguro = (k, f) => { if (!on(k)) return; try { f(); } catch (e) { ok(k, false, `a prova parou: ${e && e.message} ${(e && e.stack || '').split('\n')[1] || ''}`); } };

// ---------------- d1 a conquista ----------------
seguro('d1', () => {
  abre('mundial'); const fs0 = G.Fac.all().filter(f => f.alive); let P = null;
  for (const E of fs0) for (const A of fs0) { if (A === E) continue; const T = cidades(E).find(s => cidades(E).length >= 2 && da(s).filter(J).length >= 8 && da(s).filter(v => !J(v) && !v.captive).length >= 6 && da(s).filter(v => !v.captive).length); if (T && !P && V().filter(v => G.Fac.idOfV(v) === A.id && !J(v)).length > 30) P = { A, E, T }; }
  if (!P) return ok('d1', false, 'o mundo não tem a cidade');
  const { A, E, T } = P; fogo(A, E); crueis(A); const j0 = da(T).filter(v => J(v) && !v.captive).map(v => v.id), a0 = da(T).filter(v => !J(v) && !v.captive).length; const { b } = bando(A, E, T, 10, 'conquista');
  god(() => G.War.conquer(T, b)); const jv = () => j0.map(id => S().villagers.get(id)).filter(Boolean);
  const vivos = jv().length, cat = jv().filter(v => v.captive).length, na = jv().filter(v => v.set === T.id).length;
  const levados = V().filter(v => v.captive && v.captive.home === T.id && v.captive.day === S().day).length;
  ok('d1 a-conquista', vivos === j0.length && !cat && na === vivos, `${T.name} (${j0.length} com menos de 18, ${a0} crescidos) cai: ${vivos} vivos, ${cat} cativos, ${na} na cidade; dos crescidos, ${levados} levados${ver()}`);
  // (a noite do mesmo dia, cada um na sua casa; a cidade sem ninguém crescido parte à meia-noite: a noite seguinte já é com quem os recebe)
  const conta = () => { const d = jv(); return { d, rua: d.filter(v => v.sleeping && !v.inside).length, teto: d.filter(v => v.home).length, com: d.filter(comAdulto).length, so: d.filter(v => v.age < 16 && !comAdulto(v) && !(v.task && v.task.type === 'migrate')).length, cam: d.filter(v => v.task && v.task.type === 'migrate').length, cid: new Set(d.map(v => v.set)).size, fora: d.filter(v => v.set !== T.id).length }; };
  noite(); const n1 = conta(), r1 = regra().length; noite(); const n2 = conta();
  ok('d1 a-noite-seguinte', n1.d.length === j0.length && !n1.rua && n1.teto === n1.d.length && !r1 && n2.d.length >= j0.length - 1 && !n2.d.some(v => v.captive) && !n2.rua && n2.teto + n2.cam >= n2.d.length && !n2.so && !regra().length,
    `na noite da queda: ${n1.d.length} vivos, ${n1.teto} com casa, ${n1.rua} dormindo na rua, ${n1.com} com alguém crescido; na noite seguinte: ${n2.d.length} vivos, ${n2.fora} noutra cidade, ${n2.teto} com casa, ${n2.rua} na rua, ${n2.com} com alguém crescido (${n2.cam} a caminho); com menos de 16 e sem ninguém: ${n2.so}${ver()}`);
});

// ---------------- d2 a caça de cativos ----------------
seguro('d2', () => {
  abre('mundial'); const fs0 = G.Fac.all().filter(f => f.alive); let P = null;
  for (const E of fs0) for (const A of fs0) { if (A === E) continue; const T = cidades(E).find(s => da(s).filter(J).length >= 10 && da(s).filter(v => !J(v)).length >= 6 && da(s).filter(v => v.role === 'guerreiro').length <= 6); if (T && !P && V().filter(v => G.Fac.idOfV(v) === A.id && v.role === 'guerreiro' && !J(v)).length >= 8) P = { A, E, T }; }
  if (!P) return ok('d2', false, 'o mundo não tem a cidade');
  const { A, E, T } = P; fogo(A, E); crueis(A); for (const v of da(T)) { G.Vg.endTask(v); v.sleeping = false; const p = G.W.randomNear(T.cx, T.cy, 6); if (p && v.age >= 3) { v.inside = 0; v.x = p[0]; v.y = p[1]; } } // (toda a cidade na rua, à vista)
  const j0 = new Set(da(T).filter(J).map(v => v.id)); let feridos = 0, porGente = 0, cap = 0, capJ = 0, morJ = 0; const D0 = G.Vg.damage, C0 = G.War.capture, K0 = G.Village.kill;
  G.Vg.damage = function (v, amt, cause, byGod, by) { const h = v.hp; const r = D0.apply(this, arguments); if (j0.has(v.id) && !byGod && (by || cause === 'war' || cause === 'arrow' || cause === 'massacre') && v.hp < h) { porGente++; if (v.hp <= 0) morJ++; } return r; };
  G.War.capture = function (o) { const r = C0.apply(this, arguments); if (o.captive) { cap++; if (J(o)) capJ++; } return r; };
  try { for (let k = 0; k < 4 && !(cap >= 3 && k >= 2); k++) { bando(A, E, T, 9, k % 2 ? 'massacre' : 'captura'); for (let i = 0; i < 12; i++) { M.viver(2); feridos += regra().length; } } } finally { G.Vg.damage = D0; G.War.capture = C0; G.Village.kill = K0; }
  const jc = [...j0].map(id => S().villagers.get(id)).filter(v => v && v.captive).length;
  ok('d2 a-caça-de-cativos', !capJ && !jc && !porGente && !morJ && !feridos, `quatro bandos em ${T.name}, ${j0.size} com menos de 18 à vista: levados ${cap} crescidos e ${capJ + jc} menores; golpes de gente em menores: ${porGente}, mortes ${morJ}; ${feridos} queixas do verificador${ver()}`);
});

// ---------------- d3 o povo que acaba, e a cidade sem ninguém crescido ----------------
seguro('d3', () => {
  abre('cidade'); const fs0 = G.Fac.all().filter(f => f.alive); let P = null;
  for (const E of fs0) for (const A of fs0) if (A !== E && !P && cidades(E).length === 1 && cidades(A).length && G.W.townsLinked(cidades(E)[0], cidades(A)[0])) P = { A, E, T: cidades(E)[0] };
  if (!P) return ok('d3', false, 'nenhum povo de uma cidade só com vizinho a pé');
  const { A, E, T } = P, TA = cidades(A)[0]; fogo(A, E); crueis(A); const j0 = da(T).filter(J).map(v => v.id), bebes = da(T).filter(v => v.age < 2).length; const { b, L } = bando(A, E, T, 6, 'conquista'); const deles = new Set(L.map(v => v.id));
  god(() => { G.War.conquer(T, b); for (const v of da(T)) if (!J(v) && !v.captive && !deles.has(v.id)) G.War.enslave(v, E.id, T.id); for (const v of V()) if (v.captive && v.set === T.id) { v.set = TA.id; v.home = 0; } for (const id of deles) { const v = S().villagers.get(id); if (v) { v.set = TA.id; v.home = 0; } } });
  const acabou = !E.alive; const jv = () => j0.map(id => S().villagers.get(id)).filter(Boolean); const cat0 = jv().filter(v => v.captive).length;
  // (primeiro acaba a corrida de quem fugiu dos soldados; e o dia da cidade que os recebe pergunta uma vez por dia: até quatro noites)
  for (let k = 0; k < 30 && jv().some(v => v.set === T.id && v.task && v.task.pri >= 3); k++) M.viver(1);
  god(() => G.Tutela.dayOf(T)); const foram = jv().filter(v => v.set !== T.id).length, ape = jv().filter(v => v.task && v.task.type === 'migrate').length;
  noite(); let noites = 1; do { noite(); noites++; } while (noites < 4 && jv().some(v => v.age < 16 && !comAdulto(v)));
  const d = jv(); const cheg = d.filter(v => v.set !== T.id && !(v.task && v.task.type === 'migrate') && G.dist(v.x, v.y, S().settlements.get(v.set).cx, S().settlements.get(v.set).cy) < 30).length;
  const com = d.filter(comAdulto).length, so = d.filter(v => v.age < 16 && !comAdulto(v)).length, notas = d.filter(v => nav(v).some(t => /não ficou ninguém crescido/.test(t))).length;
  ok('d3 o-povo-que-acaba', acabou && !cat0 && foram === j0.length && notas === foram && !d.some(v => v.captive) && d.length >= j0.length - 1 - bebes && cheg >= Math.ceil(d.length * 0.8) && !so && com >= Math.ceil(d.length * 0.6) && !regra().length,
    `${E.name} acaba em ${T.name} (${j0.length} com menos de 18): ${cat0} cativos; no dia da cidade ${foram} partem, ${ape} a pé (${bebes} de colo); ${noites} noites depois ${d.length} vivos, ${cheg} já em outra cidade, ${com} com alguém crescido (com menos de 16 e sem ninguém: ${so}); ${notas} vidas o contam${ver()}`);
});

// ---------------- d4 o furto e o soco aos dezesseis ----------------
seguro('d4', () => {
  abre('mundial'); const s = S(); const cad = [...s.buildings.values()].find(b => b.type === 'cadeia' && b.built); const set = cad && s.settlements.get(cad.set); if (!set) return ok('d4', false, 'nenhuma cadeia');
  const casas = [...s.buildings.values()].filter(b => b.set === set.id && b.built && G.BDEF[b.type].housing); const gente = da(set).filter(v => livre(v) && !(s.avatar && s.avatar.id === v.id));
  const g = gente.filter(v => !J(v) && v.age < 55 && !(v.task && v.task.pri >= 3)).sort((a, b) => (b.role === 'vigia') - (a.role === 'vigia') || (b.role === 'guerreiro') - (a.role === 'guerreiro') || a.id - b.id)[0];
  const jovens = gente.filter(v => v.age >= 12 && v.age < 18 && v.home && casas.some(c => c.id === v.home) && !(v.task && v.task.pri >= 3)).sort((a, b) => b.age - a.age || a.id - b.id); const th = jovens[0], th2 = jovens[1];
  const alvo = casas.filter(c => th && c.id !== th.home).sort((a, b) => (b.coin || 0) - (a.coin || 0))[0]; if (!g || !th || !th2 || !alvo) return ok('d4', false, 'faltam o guarda, os jovens ou a casa');
  g.role = 'vigia'; for (const v of [th, th2]) { v.age = 16.3; v.hunger = 20; v.energy = 90; }
  const corre = (v, c) => { G.Vg.endTask(g); G.Vg.endTask(v); v.sleeping = g.sleeping = false; v.inside = g.inside = 0; const p = G.W.randomNear(set.cx, set.cy, 5); v.x = p[0]; v.y = p[1]; g.x = p[0] + 0.4; g.y = p[1]; g.hunger = 10; g.energy = 90; g.hunt = c.id; G.Vg.H.setTask(v, { type: 'idle', pri: 1.6, wait: 60, kind: 'idle' }); G.Vg.H.setTask(g, { type: 'prender', crime: c.id, id: v.id, pri: 1.6, st: 0, look: 0 });
    let cela = 0, comp = 0; const f = ate(() => { if (v.jail || (v.task && (v.task.type === 'levado' || v.task.type === 'cela'))) cela = 1; if (g.task && g.task.type === 'acompanha') comp = 1; return cela || (c.st !== 'aberto' && v.inside && v.inside === v.home); }, 90); return { cela, comp, f }; };
  // (o furto: três moedas da casa mais cheia, gastas quase todas — a casa dele tem com que devolver)
  const casa = s.buildings.get(th.home); god(() => { if ((alvo.coin || 0) < 4) G.Depot.make('h:' + alvo.id, 'moedas', 6, { code: 'prova' }); if ((casa.coin || 0) < 4) G.Depot.make('h:' + casa.id, 'moedas', 6, { code: 'prova' }); const q = Math.min(th.purse || 0, 1e9); if (q > 0) G.Depot.move('p:' + th.id, 'f:' + G.Fac.ofSet(set.id).id, 'moedas', q, { code: 'prova' }); G.Depot.move('h:' + alvo.id, 'f:' + G.Fac.ofSet(set.id).id, 'moedas', 3, { code: 'prova' }); G.Depot.make('p:' + th.id, 'moedas', 1, { code: 'prova' }); });
  const h0 = alvo.coin, m0 = casa.coin; const c1 = { id: s.nextId++, day: s.day, set: set.id, house: alvo.id, thief: th.id, n: 3, x: alvo.x, y: alvo.y, seen: [], told: s.day, found: s.day, st: 'aberto' }; (s.crimes || (s.crimes = [])).push(c1); const r1 = corre(th, c1);
  ok('d4 o-furto-aos-16', !r1.cela && !th.jail && c1.st === 'devolvido' && r1.f && Math.abs(alvo.coin - h0 - 3) < 0.05 && Math.abs(m0 - casa.coin - 2) < 0.05, `${r1.cela ? 'à cela' : 'para casa'}, ${r1.comp ? 'o guarda ao lado' : 'sem o guarda'}; à casa roubada voltaram ${(alvo.coin - h0).toFixed(1)} de 3 moedas (${(m0 - casa.coin).toFixed(1)} da casa da família); o crime: ${c1.st}${ver()}`);
  const vit = gente.find(v => v !== g && v !== th && v !== th2 && !J(v)); const c2 = god(() => G.Crime.assault(th2, vit, false)); const r2 = corre(th2, c2);
  ok('d4 o-soco-aos-16', !r2.cela && !th2.jail && r2.f && c2.st === 'devolvido', `${r2.cela ? 'à cela' : 'para casa'}, ${r2.comp ? 'o guarda ao lado' : 'sem o guarda'}; em casa: ${th2.inside === th2.home ? 'sim' : 'não'}; o crime: ${c2.st}${ver()}`);
  // (por conta própria: a fome, a bolsa e o armazém vazios, casas com dinheiro, a noite: oito olhadas em cada cidade, com os jovens de 17 e os crescidos na rua)
  let furtos = 0, olhou = 0; const G0 = G.Vg.give; G.Vg.give = function (v, t) { if (t && t.type === 'furto') { olhou++; if (J(v)) furtos++; } return G0.apply(this, arguments); };
  try {
    const cs = [...s.settlements.values()].filter(q => (q.tier || 0) >= 1); for (const q of cs) { const h = [...s.buildings.values()].filter(b => b.set === q.id && b.built && G.BDEF[b.type].housing); for (const b of h.slice(0, 4)) god(() => G.Depot.make('h:' + b.id, 'moedas', 12, { code: 'prova' })); }
    for (const v of V()) if (v.age >= 12 && v.age < 18) v.age = 17.2;
    for (let k = 0; k < 8; k++) { s.time = 0.88; G.mod('crime.night', -1); for (const q of cs) { const fc = G.Fac.ofSet(q.id); if (fc) fc.stock.food = 0; for (const v of da(q)) if (livre(v) && (J(v) ? v.age >= 14 : v.id % 9 === 0)) { v.hunger = 75; v.purse = 0; v.robbed = 0; if (!(v.task && v.task.pri >= 1.6 && v.task.type !== 'sleep')) { G.Vg.endTask(v); v.sleeping = false; v.inside = 0; } } } M.viver(3); }
  } finally { G.Vg.give = G0; }
  ok('d4 a-fome-aos-17', olhou > 0 && !furtos, `${olhou} furtos nessas noites de fome, ${furtos} de quem não tem 18`);
});

// ---------------- d5 o motim ----------------
seguro('d5', () => {
  abre('mundial'); const s = S(); let tot = 0, jov = 0, guarda = 0, n = 0;
  for (const set of [...s.settlements.values()].sort((a, b) => da(b).length - da(a).length).slice(0, 5)) {
    const f = G.Fac.ofSet(set.id); if (!f || !f.alive) continue; let k = 0; for (const v of da(set)) if (v.age >= 8 && v.age < 18 && livre(v)) { v.age = 15 + (k++ % 3) + 0.4; G.Vg.endTask(v); }
    if (f.grp) for (const q in f.grp) f.grp[q].sat = 5; f.rev = null; f.coup = null; set.alarmT = 0; const T0 = G.War.threat; G.War.threat = () => null; let R = null; try { R = god(() => G.Riots.start(f, set, 'tirania', { boost: 2 })); } finally { G.War.threat = T0; }
    if (!R) continue; n++; tot += R.ids.length; jov += R.ids.filter(id => J(s.villagers.get(id))).length; M.viver(3); guarda += V().filter(v => J(v) && v.task && (v.task.type === 'riot' || v.task.type === 'riotguard')).length;
  }
  ok('d5 o-motim', n > 0 && tot > 0 && !jov && !guarda && !regra().length, `${n} motins, ${tot} amotinados: ${jov} com menos de 18; ${guarda} deles na praça ou na guarda${ver()}`);
});

// ---------------- d6 a pena e a ordem secreta ----------------
seguro('d6', () => {
  abre('mundial'); const s = S(); const f = G.Fac.all().filter(q => q.alive).sort((a, b) => G.Fac.pop(b.id) - G.Fac.pop(a.id))[0]; const set = G.Fac.capitalOf(f.id); const jv = da(set).filter(v => v.age >= 8 && v.age < 18 && livre(v)).slice(0, 4); jv.forEach((v, i) => { v.age = 14.5 + i; });
  f.exec = null; const a = god(() => G.Justice.sentence(f, jv.slice(0, 2), 'por prova', { quiet: true })); const b = god(() => G.Politics.execute(f, jv[2], 'por prova')); const cond = jv.filter(v => v.task && (v.task.type === 'condemned' || v.task.type === 'jail')).length;
  ok('d6 a-pena', !a && !b && !cond, `a justiça pedida para três de 14 a 16: ${cond} condenados`);
  // (as noites de reunião de uma ordem que pede gente: vinte, com a vizinhança da loja só de jovens sem par)
  const q = s.secrets && s.secrets.socs.find(o => !o.gone && G.Secrets.membersOf(o).length >= 2 && o.lodges.length); if (!q) return ok('d6 a-ordem', false, 'nenhuma ordem');
  const l = q.lodges[0]; q.creed = 'deus'; const mem = G.Secrets.membersOf(q); let chamados = 0, menores = 0, reun = 0;
  for (const v of V()) if (!v.secret && !v.captive && G.dist(v.x, v.y, l.x, l.y) < 28 && v.age >= 6) { v.age = 16.5; v.partner = 0; }
  for (let k = 0; k < 24; k++) { s.secrets.meets.length = 0; s.weather.storm = 0; s.time = 0.82; for (const o of s.secrets.socs) for (const m of o.lodges) m.next = s.day + 9; l.next = s.day; for (const v of mem) if (!v.captive && !v.aboard) { G.Vg.endTask(v); v.hunger = 10; v.energy = 80; v.x = l.x + 1; v.y = l.y; v.inside = 0; } M.viver(3.2); const m = s.secrets.meets.find(o => o.lodge === l.id); if (m) { reun++; if (m.victim) { chamados++; const v = s.villagers.get(m.victim); if (v && J(v)) menores++; } } }
  const dentro = V().filter(v => J(v) && v.secret).length;
  ok('d6 a-ordem', reun >= 8 && !menores && !dentro, `${reun} reuniões, ${chamados} chamados de noite, ${menores} com menos de 18; ${dentro} jovens na ordem${ver()}`);
});

// ---------------- d7 a festa ----------------
seguro('d7', () => {
  abre('cidade'); const s = S(); const A = G.Fac.all().find(f => f.alive && f.civ === 'asteca'); const set = A && cidades(A)[0]; const E = G.Fac.all().find(f => f.alive && f !== A); const H = cidades(E)[0]; if (!set) return ok('d7', false, 'nenhuma cidade asteca');
  const L = da(H).filter(v => livre(v) && v.age >= 6); const jovem = L.filter(J)[0], velho = L.filter(v => !J(v) && v.age < 40 && v.id !== E.leader)[0]; const res = [];
  const poe = v => { G.Vg.endTask(v); v.captive = { from: E.id, home: H.id, day: s.day - 1 }; v.role = 'cativo'; v.set = set.id; v.home = 0; v.inside = 0; v.sleeping = false; const p = G.W.randomNear(set.cx, set.cy, 3); v.x = p[0]; v.y = p[1]; }; // (como um save de antes)
  s.time = 0.45; for (const v of da(set)) if (v.sleeping) { G.Vg.endTask(v); v.sleeping = false; } jovem.age = 17.4; poe(jovem);
  for (const k of ['toxcatl', 'tlacaxipe']) { const fe = god(() => G.Fest.start(set, k, {})); res.push(`${k}: ${fe ? (fe.victimV ? (fe.victimV === jovem.id ? 'O JOVEM' : 'outro') : 'um animal') : 'não se faz'}`); if (fe) god(() => { for (const id of fe.parts || []) { const v = s.villagers.get(id); if (v) G.Vg.endTask(v); } fe.done = 1; }); }
  const so = !/JOVEM/.test(res.join()); poe(velho); jovem.captive = jovem.captive || { from: E.id, home: H.id, day: s.day - 1 }; const fe = god(() => G.Fest.start(set, 'toxcatl', {}));
  ok('d7 a-festa', so && !!fe && fe.victimV === velho.id, `só com um cativo de 17 — ${res.join('; ')}; com um crescido: ${fe && fe.victimV === velho.id ? 'o crescido' : fe && fe.victimV ? 'O JOVEM' : 'nenhum'}`);
});

// ---------------- d8 a noite da taverna ----------------
seguro('d8', () => {
  abre('mundial'); const s = S(), T = G.Taverna; s.weather.rain = 0; s.weather.storm = 0; god(() => G.Politics.divinePeace && G.Politics.divinePeace());
  const cid = new Set([...s.buildings.values()].filter(b => b.type === 'taverna' && b.built).map(b => b.set)); for (const set of s.settlements.values()) { set.alarmT = 0; set.festPlan = { day: s.day, key: null, done: true }; }
  const jv = V().filter(v => cid.has(v.set) && v.age >= 12 && v.age < 18 && livre(v)); for (const v of jv) { v.age = 16.4 + (v.id % 14) / 10; v.hunger = 20; } let quer = 0, vai = 0;
  G.Skip.on = true; try { let k = 0; while (s.time < 0.66 && k++ < 300) G.Main.skipStep(1); } finally { G.Skip.on = false; }
  for (const v of jv) { v.energy = 90; v.sleeping = false; if (T.pick(v)) quer++; }
  const mesa = new Set(), jogo = new Set(), serve = new Set(); let noites = 0, crescidos = 0, doses = 0; const D0 = G.Ebrio.dose; G.Ebrio.dose = function (v) { if (J(v)) doses++; return D0.apply(this, arguments); };
  try { for (let k = 0; k < 40; k++) { M.viver(1); for (const b of s.buildings.values()) { if (b.type !== 'taverna') continue; const op = T.dia(b); if (!op) continue; if (!k) noites++; for (const id in op.data.mesa || {}) { const v = s.villagers.get(+id); if (!v) continue; if (J(v)) mesa.add(v.id); else crescidos++; } }
    for (const v of jv) { if (v.task && v.task.type === 'tavern') vai++; if (v.task && v.task.type === 'atender' && G.isNight()) serve.add(v.id); if ((G.JogoDados.joga && G.JogoDados.joga(v)) || (G.Cartas.vivoDe && G.Cartas.vivoDe(v))) jogo.add(v.id); } } } finally { G.Ebrio.dose = D0; }
  ok('d8 a-noite-da-taverna', noites > 0 && crescidos > 0 && !quer && !vai && !mesa.size && !doses && !jogo.size && !serve.size && !regra().length, `${noites} tavernas abertas, ${jv.length} jovens de 16 e 17 nas cidades delas: ${quer} escolheriam ir, ${mesa.size} à mesa, ${doses} doses, ${jogo.size} num jogo, ${serve.size} a servir de noite; crescidos às mesas: ${(crescidos / 40).toFixed(1)} de cada vez${ver()}`);
});

// ---------------- d9 o corpo do deus aos quinze ----------------
seguro('d9', () => {
  abre('mundial'); const s = S(), T = G.Taverna, Po = G.Possess, In = G.Interiors, Cb = G.Combate; s.weather.rain = 0; s.weather.storm = 0; god(() => G.Politics.divinePeace && G.Politics.divinePeace());
  G.Skip.on = true; try { let k = 0; while (s.time < 0.62 && k++ < 300) G.Main.skipStep(1); } finally { G.Skip.on = false; }
  let b = null, me = null; ate(() => { for (const q of s.buildings.values()) if (q.type === 'taverna' && q.built && T.dia(q) && T.aberta(q) && T.keeperOf(q)) { const o = da(s.settlements.get(q.set)).filter(v => v.age >= 10 && v.age < 18 && livre(v) && !(v.carry && v.carry.n > 0) && Po.can(v).ok).sort((a, c) => c.age - a.age || a.id - c.id)[0]; if (o) { b = q; me = o; return true; } } return false; }, 40);
  if (!b) return ok('d9', false, 'nenhuma taverna aberta com um jovem na cidade'); me.age = 15.4; G.Vg.endTask(me); me.sleeping = false; god(() => G.Depot.make('p:' + me.id, 'moedas', 12, { code: 'prova' })); const r = Po.take(me); if (!r.ok) return ok('d9', false, 'não encarnou: ' + r.why);
  // (à mesa pela mão do jogador, como no taverna-corpo.js: de pé onde se sobe ao assento, virado para ele, o E «sentar»)
  const TL = G.Space.TILE, I = G.Interact, RDT = 1 / 30, quadro = () => { G.debug.step(RDT * G.Space.TIME); G.Avatar.frame(RDT); }; const pn = G.Space.planNow(b);
  const pl = In.freeNear(b, pn.entryLv || 0, pn.entrance.x, pn.entrance.z, 40, ['comer', 'sentar']).filter(q => ({ banquinho: 1, banco: 1, cadeira: 1 })[q.it.kind] && In.walkIn(b, q) < Infinity).sort((x, y) => (x.use === 'comer' ? 0 : 1) - (y.use === 'comer' ? 0 : 1))[0]; if (!pl) return ok('d9', false, 'nenhum assento livre');
  pl.at = In.standFor(b, pl, pl.x, pl.z); me.inside = b.id; me.x = b.x + pl.at[0] / TL; me.y = b.y + pl.at[1] / TL; Po.setLevel(pl.lv || 0); G.Avatar.attach(me, 0); for (let k = 0; k < 4; k++) quadro();
  let best = null; for (let k = 0; k < 60 && !(best && best.id === 'lugar'); k++) { const st = G.Avatar.state(), ya = Math.atan2(b.y * TL + pl.z - st.Z, b.x * TL + pl.x - st.X); G.Avatar.input.camYaw = ya; st.yaw = ya; best = I.best(); quadro(); }
  if (best && best.id === 'lugar') { I.run(best); for (let k = 0; k < 150 && !(G.Avatar.seatNow() && G.Avatar.seatNow().k >= 1); k++) quadro(); }
  const bebK = G.Taverna.menu(b).map(i => i.k).find(k => k !== 'food') || 'cerveja'; god(() => { if (G.Depot.free('b:' + b.id, bebK) < 2) G.Depot.make('b:' + b.id, bebK, 4, { code: 'prova' }); if (G.Depot.free('b:' + b.id, 'food') < 2) G.Depot.make('b:' + b.id, 'food', 4, { code: 'prova' }); });
  const anda = (f, seg) => { const t0 = s.clock; while (!f() && s.clock - t0 < seg) { G.debug.step(0.1); G.Avatar.frame(RDT); } return f(); }; let c = null; anda(() => { c = T.corpo(me); return c && c.cv === 'carta'; }, 90);
  const carta = T.carta(me); const beb = carta ? carta.items.filter(i => i.k !== 'food') : [], com = carta ? carta.items.filter(i => i.k === 'food') : []; const pede = i => { const a = Po.apply(w => T.order(w, carta.op, i.k, i.of)); anda(() => !!a.res, 2); return a.res; };
  const rb = beb.length ? pede(beb[0]) : null, rc = com.find(i => i.ok) ? pede(com.find(i => i.ok)) : null; const jd = G.JogoDados.verbo(me), jc = G.Cartas.podeCorpo(me);
  ok('d9 a-mesa-aos-15', !!c && beb.length > 0 && beb.every(i => !i.ok) && rb && !rb.ok && /15 anos/.test(rb.msg || rb.why || '') && (!rc || rc.ok) && !jd.ok && /15 anos/.test(jd.why || '') && !jc.ok && /15 anos/.test(jc.why || ''), `à mesa: ${c ? 'sim' : 'não'}; a bebida: «${rb ? rb.msg || rb.why || 'servida' : 'não pedida'}»; o prato: ${rc ? (rc.ok ? 'aceito' : rc.msg || rc.why) : 'não há'}; os dados: «${jd.why || 'pode'}»; as cartas: «${jc.why || 'pode'}»${ver()}`);
  // (o golpe: na rua, a dois passos de um crescido, com uma arma; e um crescido com ele)
  G.Avatar.detach(); const st = s.settlements.get(b.set); const ad = da(st).filter(v => !J(v) && livre(v) && v.age < 50).slice(0, 1)[0]; const p = G.W.randomNear(st.cx, st.cy, 5); god(() => { me.inside = 0; me.x = p[0]; me.y = p[1]; G.Vg.endTask(ad); ad.inside = 0; ad.sleeping = false; ad.x = p[0] + 0.35; ad.y = p[1]; ad.hp = 100; me.hp = 100; if (G.Inv) { G.Depot.make('m:' + me.id, 'espada.bronze', 1, { code: 'prova' }); G.Inv.equip(me, 'espada.bronze', 'mao'); } });
  const n0 = (s.crimes || []).length; const g1 = god(() => Cb.strike(me, { i: 0, yaw: 0 })); const h1 = ad.hp; god(() => { G.Vg.damage(me, 20, 'war', false, ad.id); G.Vg.damage(me, 20, 'brawl', false, ad.id); }); const h2 = me.hp; const alvoDele = god(() => (G.War.pickFoe ? 0 : 0));
  ok('d9 a-arma-aos-15', h1 === 100 && h2 === 100 && (s.crimes || []).length === n0, `o golpe com a espada num crescido: ${100 - h1} de dano${g1 && g1.why ? ' («' + g1.why + '»)' : ''}; dois golpes de gente nele: ${100 - h2} de dano; crimes: ${(s.crimes || []).length - n0}`); void alvoDele; if (Po.body()) Po.release('deus');
});

// ---------------- d10 o save de antes ----------------
seguro('d10', () => {
  M.pronto('mundial'); let s = S(); const f = G.Fac.all().filter(q => q.alive && cidades(q).length >= 2).sort((a, b) => a.id - b.id)[0], E = G.Fac.all().find(q => q.alive && q !== f); const cad = [...s.buildings.values()].find(b => b.type === 'cadeia' && b.built); const cjr = s.settlements.get(cad.set);
  const antigos = V().filter(v => J(v) && v.captive).length; const pega = (set, n) => da(set).filter(v => v.age >= 8 && v.age < 18 && livre(v) && !(v.task && v.task.pri >= 3) && v.home).slice(0, n);
  const [cat] = pega(cidades(E)[0], 1), [pre, con, tro] = pega(cjr, 3); if (!cat || !pre || !con || !tro) return ok('d10', false, 'faltam jovens livres');
  const casaDe = { cat: cat.set }; cat.age = 12.3; G.Vg.endTask(cat); cat.captive = { from: E.id, home: cat.set, day: s.day - 1 }; cat.role = 'cativo'; cat.set = cidades(f)[0].id; cat.home = 0; cat.x = cidades(f)[0].cx + 1; cat.y = cidades(f)[0].cy;
  pre.age = 16.2; G.Vg.endTask(pre); god(() => G.Vg.putIn(pre, cad, 'força')); pre.jail = cad.id; pre.jailUntil = s.day + 3; pre.task = { type: 'cela', id: cad.id, pri: 5.3, kind: 'cela', age: 0, st: 1 };
  const fj = G.Fac.ofSet(cjr.id); fj.exec = null; con.age = 25; god(() => G.Justice.sentence(fj, [con], 'por prova', { quiet: true })); con.age = 17.1; const conT = con.task && con.task.type; tro.age = 16.5; tro.unit = 'lanceiro';
  const ids = { cat: cat.id, pre: pre.id, con: con.id, tro: tro.id }; const SAVE = G.Save.serialize(); const P = k => S().villagers.get(ids[k]);
  const linhas = () => ['cat', 'pre', 'con'].map(k => nav(P(k)).filter(t => t === 'freed' || /quem não cresceu/.test(t)).length); const solto = () => !P('cat').captive && !P('pre').jail && !(P('con').task && P('con').task.type === 'condemned') && !P('tro').unit;
  G.Save.apply(JSON.parse(SAVE)); G.Main.mode = 'game'; const aoAbrir = [!!P('cat').captive, !!P('pre').jail, P('con').task && P('con').task.type === 'condemned']; M.viver(1); const meio = G.Save.serialize(); M.viver(11); const s1 = solto(), l1 = linhas(); const outros = V().filter(v => J(v) && v.captive).length; const r1 = regra();
  G.Save.apply(JSON.parse(meio)); G.Main.mode = 'game'; M.viver(12); const s2 = solto(), l2 = linhas(); M.salvarCarregar(); M.viver(6); const s3 = solto(), l3 = linhas(); const campos = Object.keys(P('cat')).filter(k => /dezoito|solto/.test(k)).length;
  const casa = ate(() => ['pre', 'con'].every(k => { const v = P(k); return v && v.inside && v.inside === v.home; }), 120); const vai = P('cat') && P('cat').set === casaDe.cat;
  ok('d10 o-save-de-antes', conT === 'condemned' && s1 && s2 && s3 && !outros && l1.every(n => n === 1) && l2.every(n => n === 1) && l3.every(n => n === 1) && !campos && !r1.length, `ao abrir, cativo/preso/condenado: ${aoAbrir.map(q => (q ? 'sim' : 'não')).join('/')} (o load não decide); 12 s depois: ${s1 ? 'livres' : 'AINDA NÃO'}; salvo no meio e aberto: ${s2 && s3 ? 'livres' : 'NÃO'}; linhas na vida ${l1.join('/')}, ${l2.join('/')}, ${l3.join('/')}; dos ${antigos} jovens cativos que o mundo trazia, ficam ${outros}${r1.length ? '; ' + r1[0] : ''}`);
  ok('d10 a-pe-para-casa', casa && vai, `o preso e o condenado ${casa ? 'em casa, a pé' : 'NÃO chegaram em casa'}; o cativo de 12 é outra vez da cidade dele: ${vai ? 'sim' : 'não'}`);
});

// ---------------- d11 quem cria morre ----------------
const orfa = set => da(set).filter(v => v.age >= 3 && v.age < 12 && livre(v) && !v.tutor).sort((a, b) => a.id - b.id);
const cidadeBoa = () => [...S().settlements.values()].sort((a, b) => da(b).filter(v => !v.captive).length - da(a).filter(v => !v.captive).length || a.id - b.id)[0];
seguro('d11', () => {
  abre('mundial'); const set = cidadeBoa(); let c = null; for (const q of orfa(set)) { const ps = [q.mother, q.father].map(id => S().villagers.get(id)).filter(Boolean); if (ps.some(p => p.id === G.Fac.ofSet(set.id).leader)) continue; c = q; for (const p of ps) god(() => G.Village.kill(p, 'fome')); break; }
  if (!c) return ok('d11', false, 'nenhuma criança'); god(() => G.Tutela.dayOf(set)); const t1 = S().villagers.get(c.tutor); if (!t1) return ok('d11', false, 'ninguém a recebeu'); god(() => { G.Village.kill(t1, 'fome'); G.Tutela.dayOf(set); }); const t2 = S().villagers.get(c.tutor);
  ok('d11 quem-cria-morre', !!t2 && t2 !== t1 && !J(t2) && !t2.captive && t2.set === c.set, `${inteiro(c)} anos, órfã${c.g === 'f' ? '' : 'o'}: criad${c.g === 'f' ? 'a' : 'o'} por uma pessoa de ${inteiro(t1)}; morta ela, por outra de ${t2 ? inteiro(t2) : '—'}, da mesma cidade`);
});

// ---------------- d12 a mãe que volta ----------------
seguro('d12', () => {
  abre('mundial'); const set = cidadeBoa(), f = G.Fac.ofSet(set.id); const X = [...S().settlements.values()].find(q => q.fac !== f.id && G.W.townsLinked(q, set)); const c = orfa(set).find(q => { const m = S().villagers.get(q.mother); return m && m.set === set.id && livre(m) && m.id !== f.leader; }); if (!c || !X) return ok('d12', false, 'faltam a criança ou a cidade');
  const m = S().villagers.get(c.mother), p = S().villagers.get(c.father); const leva = [m, p].filter(v => v && v.id !== f.leader); god(() => { for (const v of leva) { G.Vg.endTask(v); G.War.enslave(v, f.id, set.id); v.set = X.id; } if (p && p.id === f.leader) p.set = X.id; });
  god(() => G.Tutela.dayOf(set)); const t = S().villagers.get(c.tutor); const meio = !!t && !J(t) && !c.captive && c.set === set.id; const n0 = nav(c).length;
  god(() => { m.x = set.cx; m.y = set.cy; G.War.freeCaptive(m, set); G.Tutela.dayOf(set); }); const volta = !c.tutor && c.set === m.set && !m.captive; const b1 = nav(c).some(x => /voltou do cativeiro/.test(x)), b2 = nav(m).some(x => /reencontrou/.test(x));
  ok('d12 a-mãe-que-volta', meio && volta && b1 && b2, `levados ${leva.length} dos pais; a criança (${inteiro(c)} anos) livre e com ${t ? 'quem a crie' : 'NINGUÉM'}; a mãe livre: ${volta ? 'voltou para ela' : 'NÃO voltou'}; nas duas vidas: ${b1 && b2 ? 'sim' : 'não'} (${nav(c).length - n0} linha nova)`);
});

// ---------------- d13 os parentes, d14 o ouvido ----------------
seguro('d13', () => {
  abre('cidade'); const L = V().filter(v => !v.captive); const [avo, tia, mae, primo, neto, outro] = L.filter(v => !J(v)).slice(0, 6); for (const v of [avo, tia, mae, primo, neto, outro]) { v.mother = 0; v.father = 0; v.tutor = 0; v.partner = 0; } tia.mother = avo.id; mae.mother = avo.id; neto.mother = mae.id; primo.mother = tia.id; const R = G.Vg.relatedClose;
  const q = () => ({ tia: R(neto, tia) && R(tia, neto), avo: R(neto, avo) && R(avo, neto), primos: R(neto, primo) || R(primo, neto), outro: R(neto, outro) }); const v1 = q(); god(() => G.Village.kill(mae, 'fome')); const v2 = q(); let n = 0, t = 0; for (const v of V()) { const o = v.partner && S().villagers.get(v.partner); if (o) { t++; if (R(v, o)) n++; } }
  ok('d13 os-parentes', v1.tia && v1.avo && !v1.primos && !v1.outro && v2.tia && v2.avo && !v2.primos && !v2.outro, `tia e sobrinho ${v1.tia ? 'não casam' : 'CASAM'}, avó e neto ${v1.avo ? 'não casam' : 'CASAM'}, primos ${v1.primos ? 'não' : 'podem'}; com a do meio morta, o mesmo: ${v2.tia && v2.avo ? 'sim' : 'NÃO'}`);
});
seguro('d14', () => {
  abre('mundial'); const s = S(), T = G.Taverna, In = G.Interiors; G.Skip.on = true; try { let k = 0; while (s.time < 0.66 && k++ < 300) G.Main.skipStep(1); } finally { G.Skip.on = false; } M.viver(12); let pares = 0, erro = 0, surdos = 0;
  const ouve = T.escuta || ((me, v) => G.dist(me.x, me.y, v.x, v.y) <= T.OUVE); // (o jogo de antes: do corpo, onde ele está, ao ponto da porta)
  for (const b of s.buildings.values()) { if (b.type !== 'taverna' || !T.dia(b)) continue; const L = V().filter(v => v.inside === b.id && v.task && v.task.type === 'tavern' && v.task.st >= 2); for (const a of L) for (const c of L) { if (a === c) continue; const p = In.posOf(a), q = In.posOf(c); pares++; const certo = p[2] === q[2] && G.dist(p[0], p[1], q[0], q[1]) <= T.OUVE && !G.SocVerbos.parede(b, p[2], (p[0] - b.x) * 4, (p[1] - b.y) * 4, (q[0] - b.x) * 4, (q[1] - b.y) * 4);
    const x = a.x, y = a.y, av = s.avatar; s.avatar = { id: a.id }; a.x = p[0]; a.y = p[1]; const L0 = G.Possess && G.Possess.level; if (G.Possess) G.Possess.level = () => p[2]; let o; try { o = ouve(a, c); } finally { a.x = x; a.y = y; s.avatar = av; if (G.Possess) G.Possess.level = L0; } if (o !== certo) { erro++; if (certo) surdos++; } } }
  ok('d14 o-ouvido', pares > 0 && !erro, `${pares} pares às mesas das tavernas: ${erro} ouvem errado (${surdos} surdos a quem está ao lado, ${erro - surdos} ouvem o que está longe)`);
});

if (!M.limpo()) ok('os módulos', false, JSON.stringify(M.erros()).slice(0, 700));
console.log(fails.length ? `FALHOU: ${fails.join(', ')}` : 'PASSOU');
process.exit(fails.length ? 1 : 0);
