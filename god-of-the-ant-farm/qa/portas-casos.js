// portas-casos: o cenário das portas dos interiores ligadas — a porta das pessoas pela casca da planta (G.Vg.planDoor) e
// os guardados pelos móveis (G.Depot.stores), ligadas pelo jogo ou, enquanto o jogo as tem desligadas, pelo próprio
// cenário —, cada caso provocado de propósito, com um save no meio: toda porta que a
// gente usa é a da planta, no chão aberto e na mesma região do mapa de alcance que a porta de antes; quem sai de dentro sai
// por ela; a porta tapada por um muro cai para o canto aberto e, na virada do dia, muda de lado (a reforma), e a nova é a
// da planta outra vez; o deus que alaga a porta; a porta diante de um bolsão — quem sai sai no primeiro canto de antes que dá
// para a rua, nunca num que o bolsão tomou (L-216) — (num mundo sem um prédio que sirva a estes dois, o caso faz o seu: a
// porta alagada que é também o canto, o bolsão que toma também o primeiro canto — nunca passa vazio); a casa cheia que não
// aceita mais (o que não cabe fica onde estava, nada se perde); a casa deixada guarda o lugar dos seus guardados; salvar e
// carregar: as mesmas portas e os mesmos móveis. O verificador limpo, nenhum erro de módulo — o dos interiores no dia do
// cenário, o do resto do mundo no dia em que ele abriu (T-119).
//   node qa/portas-casos.js [mundo] [sem-viradas]
// (sem-viradas: sem os casos que viram o dia — a virada do cenário anda o relógio sem o mundo, e num mundo com gente longe
// de casa ao abrir, como a metrópole, o verificador a veria "longe há dias"; a metrópole roda assim, pelo bolsão)
const M = require('./nodemundo.js');
const G = M.load({ qa: true, extra: ['qa/interiores-inv.js'] }); const In = G.Interiors, D = G.Depot, W = G.W, T = G.T;
const KEY = process.argv[2] || 'cidade'; const TURNS = process.argv[3] !== 'sem-viradas';
const fails = []; const ok = (name, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | portas-casos ${name} | ${info}`); if (!c) fails.push(name); };
const near = (a, b) => !!a && !!b && Math.abs(a[0] - b[0]) < 1e-6 && Math.abs(a[1] - b[1]) < 1e-6;
const f2 = p => (p ? p.map(n => n.toFixed(2)).join(',') : '-');
// (the door of before the plans: the first open corner of the front, in the world's order)
const cornersOf = b => [[b.x + b.w - 0.5, b.y + b.h + 0.4], [b.x + b.w + 0.4, b.y + b.h - 0.5], [b.x - 0.4, b.y + 0.5], [b.x + 0.5, b.y - 0.4]];
const oldDoor = b => cornersOf(b).find(c => W.walkableXY(c[0], c[1])) || null;
const regOf = p => (p && W.inb(p[0], p[1]) ? W.reachIds(true)[W.idx(p[0], p[1])] : -9);
const doors = () => [...G.S.buildings.values()].filter(b => b.built && b.blocks && b.ip && In.TYPES[b.ip.t]);
const homes = () => doors().filter(b => In.TYPES[b.type].use === 'casa');
const dwellers = b => [...G.S.villagers.values()].filter(v => v.home === b.id);
const turn = () => { G.S.day++; G.inSim++; try { In.onNewDay(); } finally { G.inSim--; } };
const sim = f => { G.inSim++; try { return f(); } finally { G.inSim--; } };
// (the scenario's turns move the clock for the interiors alone — the rest of the world did not live those days: a story or a
// traveller counted by the day would be judged by days it never had —: the interiors judged at the scenario's day, the rest of
// the world at the day it opened on — T-119)
let D0 = 0;
const qa = name => {
  const day = G.S.day; const int = QA.check().filter(q => q.sys === 'int'); let rest = [];
  G.S.day = D0; try { rest = QA.check().filter(q => q.sys !== 'int' && q.sev <= 2); } finally { G.S.day = day; }
  const bad = int.concat(rest); ok(`${name} verificador`, !bad.length, bad.length ? bad.slice(0, 4).map(q => `S${q.sev} ${q.sys}: ${q.msg}`).join(' · ') : 'limpo'); };
const outside = (b, s, k) => s === 'S' ? [b.x + k + 0.5, b.y + b.h + 0.4] : s === 'N' ? [b.x + b.w - 1 - k + 0.5, b.y - 0.4] : s === 'E' ? [b.x + b.w + 0.4, b.y + b.h - 1 - k + 0.5] : [b.x - 0.4, b.y + k + 0.5];
M.pronto(KEY); In.uncache(); D0 = G.S.day;
// (the game turns them on in interiors.js; until it does, the scenario turns them on itself, as qa/portas.js measures them)
const byGame = { stores: D.stores === In.depotStores, door: G.Vg.planDoor === In.planDoor };
D.stores = In.depotStores; G.Vg.planDoor = In.planDoor;
const who = on => (on ? 'pelo jogo' : 'pelo cenário: o jogo ainda a tem desligada');
ok('ligadas', D.stores === In.depotStores && G.Vg.planDoor === In.planDoor, `G.Depot.stores pelos móveis (${who(byGame.stores)}), a porta pela planta (${who(byGame.door)})`);
// ---- every door the world's people use: the plan's, on open ground, where the old door's region is ----
// (asked as the world's step asks it: a door onto ground smaller than the old corner's is none)
const sizes = () => { const L = W.reachIds(true); const m = new Map(); for (let i = 0; i < L.length; i++) if (L[i] >= 0) m.set(L[i], (m.get(L[i]) || 0) + 1); return r => m.get(r) || 0; };
const doorsAll = () => { let n = 0, plan = 0, bad = 0, reg = 0; const ex = []; const size = sizes();
  for (const b of doors()) { n++; const [pd, d] = sim(() => [In.planDoor(b), G.Vg.door(b)]); if (!pd) continue; plan++;
    if (!near(d, pd) || !W.walkableXY(d[0], d[1])) { bad++; if (ex.length < 3) ex.push(`#${b.id} ${b.type}: ${f2(d)} ≠ ${f2(pd)}`); }
    const od = oldDoor(b); if (od && size(regOf(pd)) < size(regOf(od))) { reg++; if (ex.length < 3) ex.push(`#${b.id} ${b.type}: a porta ${f2(pd)} numa região de ${size(regOf(pd))} casas, o canto de antes ${f2(od)} numa de ${size(regOf(od))}`); } }
  return { n, plan, bad, reg, ex }; };
{ const r = doorsAll(); ok('a porta é a da planta', r.plan > 0 && !r.bad && !r.reg, `${r.n} prédios, ${r.plan} com a porta da planta no chão aberto: ${r.bad} diferentes, ${r.reg} num chão menor que o do canto de antes${r.ex.length ? ' — ' + r.ex.join(' · ') : ''}`); }
// ---- who comes out of a house comes out at its door ----
{
  const apto = v => v.age >= 16 && !v.aboard && !v.captive && !v.jail && !v.held && !v.ug;
  const b = homes().find(h => In.planDoor(h) && dwellers(h).some(apto)); const v = dwellers(b).find(apto);
  // (inside the house, at a place of it, with an errand of nothing, the errand ends: on foot to the door, and out there — nobody is in the
  // street in the step an errand ends, D-1040; T-2186)
  let w = null; sim(() => { G.Vg.endTask(v); if (v.inside) G.Vg.putOut(v, 'deus'); const t = G.Vg.setTask(v, { type: 'idle', wait: 5, pri: 0.3 }); G.Vg.putIn(v, b, 'força'); t.stay = b.id; G.Vg.endTask(v); w = G.Vg.wayIn(v); });
  const dentro = v.inside === b.id && G.Vg.leaving(v); const s = w ? w.s : 0, t0 = G.S.clock; let n = 0; while (v.inside === b.id && n++ < (G.Vg.WALK_MAX + 1) * 10) M.viver(0.1);
  const d = In.planDoor(b), longe = G.dist(v.x, v.y, d[0], d[1]);
  ok('quem sai sai pela porta', dentro && s > 0 && !v.inside && Math.abs(G.S.clock - t0 - s) < 0.25 && longe < 0.6, `${v.name}, da casa #${b.id}: ${dentro ? `ainda dentro, a pé até a porta por ${s.toFixed(1)} s` : 'NÃO SAIU A PÉ'}; na rua aos ${(G.S.clock - t0).toFixed(1)} s, em ${f2([v.x, v.y])}, a ${longe.toFixed(2)} casa da porta da planta ${f2(d)}`);
}
// ---- the door shut by a wall: the first open corner meanwhile; the turn of the day moves it to a side still open ----
let shut = null;
if (TURNS) {
  // (a house whose old corner on another side is open: the one who comes out meanwhile has somewhere to stand)
  const corner = h => ({ S: [h.x + h.w - 0.5, h.y + h.h + 0.4], E: [h.x + h.w + 0.4, h.y + h.h - 0.5], W: [h.x - 0.4, h.y + 0.5], N: [h.x + 0.5, h.y - 0.4] });
  const b = homes().find(h => { const s = h.ip.s; if (!In.planDoor(h)) return false; const c = corner(h); return ['S', 'E', 'W', 'N'].some(o => o !== s && W.walkableXY(c[o][0], c[o][1])); });
  const s0 = b.ip.s, r0 = b.ip.r, d0 = In.planDoor(b); const n = s0 === 'S' || s0 === 'N' ? b.w : b.h; const walled = [];
  sim(() => { for (let k = 0; k < n; k++) { const p = outside(b, s0, k); const i = W.idx(p[0], p[1]); if (W.walkable(i)) { G.S.wall[i] = 1; walled.push(i); } } W.touchWalk(); });
  const dm = G.Vg.door(b);
  ok('a porta tapada', !In.planDoor(b) && dm && W.walkableXY(dm[0], dm[1]), `#${b.id}: o lado ${s0} murado (${walled.length} casas de chão); a porta da planta ${f2(d0)} fora do chão aberto, quem sai sai em ${f2(dm)}`);
  turn();
  const d1 = In.planDoor(b); const ref = b.ip.h.find(f => f[0] === G.S.day && f[1] === 'reforma');
  ok('a porta muda de lado', b.ip.s !== s0 && b.ip.r > r0 && !!ref && d1 && near(G.Vg.door(b), d1) && regOf(d1) >= 0, `na virada: o lado ${s0} → ${b.ip.s}, o fato ${JSON.stringify(ref)}; a porta nova ${f2(d1)} (região ${regOf(d1)})`);
  shut = { id: b.id, s: b.ip.s, door: d1 };
}
// ---- the god floods a door: the first open corner meanwhile, never the water ----
// (a building whose plan door is not its old corner: the door in use is then the plan's, told apart from the corner's. A
// world with none still has the case: the god floods a door that is its old corner too, and the next corner still open
// takes its place — never an empty pass)
{
  const tile = p => W.idx(p[0], p[1]);
  const cand = doors().filter(h => (!shut || h.id !== shut.id) && In.planDoor(h) && oldDoor(h));
  let b = cand.find(h => tile(oldDoor(h)) !== tile(In.planDoor(h))), made = '';
  if (!b) { b = cand.find(h => { const i = tile(In.planDoor(h)); return cornersOf(h).some(c => W.walkableXY(c[0], c[1]) && tile(c) !== i); }); if (b) made = ' (neste mundo nenhuma porta da planta fica longe do canto de antes: a porta alagada era também o canto)'; }
  if (!b) ok('o deus alaga a porta', false, 'nenhum prédio com a porta da planta e outro canto aberto neste mundo');
  else {
    const pd = In.planDoor(b); const i = W.idx(pd[0], pd[1]); const t0 = G.S.type[i];
    sim(() => { G.S.type[i] = T.SEA; G.S.typeVer = (G.S.typeVer || 0) + 1; W.invalidateLand(); W.touchWalk(); });
    const d = G.Vg.door(b), od = oldDoor(b);
    ok('o deus alaga a porta', !In.planDoor(b) && d && W.walkableXY(d[0], d[1]) && near(d, od), `#${b.id} ${b.type}: a porta ${f2(pd)} virou mar; quem sai sai em ${f2(d)}, o primeiro canto aberto${made}`);
    sim(() => { G.S.type[i] = t0; G.S.typeVer++; W.invalidateLand(); W.touchWalk(); });
    ok('a terra volta', near(G.Vg.door(b), In.planDoor(b)), `a porta da planta de novo: ${f2(G.Vg.door(b))}`);
  }
}
// ---- a door onto a pocket: the tile before the plan's door shut in all round (walls on its open sides) — whoever came out
// there would be shut in: the step gives the first old corner on the street — the biggest ground round the building —, never
// one the pocket took, and what is drawn says the same (L-216: the door's own tile can be the first corner open, as a hut's
// with its door to the south; and the walls can take a corner whose only way out ran past the door's tile, as an olaria's) ----
// (a building whose plan door is apart from its old corner, on the same ground. A world with none still has the case: the
// god's pocket takes in the first corner too, the door's own or the one beside it, and the step gives the next one on the
// street — never an empty pass)
{
  const N = G.N; const nb = i => [i - 1, i + 1, i - N, i + N].filter(j => j >= 0 && j < N * N); const tile = p => W.idx(p[0], p[1]);
  const ringOf = h => { const out = []; for (const s of ['S', 'E', 'W', 'N']) { const n = s === 'S' || s === 'N' ? h.w : h.h; for (let k = 0; k < n; k++) out.push(outside(h, s, k)); } return out; };
  // (the first old corner on the biggest ground round the building, as it is now)
  const streetCorner = h => { const size = sizes(); const g = p => (W.walkableXY(p[0], p[1]) ? size(regOf(p)) : -1); const big = Math.max(0, ...ringOf(h).map(g)); return cornersOf(h).find(c => g(c) >= 0 && g(c) >= big) || null; };
  const planOut = h => { const sh = In.shellOf(h); const e = sh && sh.entrance; return e && e.out ? [h.x + e.out[0] / G.Space.TILE, h.y + e.out[1] / G.Space.TILE] : null; };
  let b = null, made = '', walled = [], tried = 0; const seen = new Set();
  for (const apart of [true, false]) { for (const h of doors()) {
    if (tried >= 40) break; if (seen.has(h.id) || (shut && h.id === shut.id)) continue; const pd = sim(() => In.planDoor(h)); const po = planOut(h); if (!pd || !po || !near(pd, po)) continue;
    const i = tile(pd); const o0 = oldDoor(h); if (apart && (!o0 || tile(o0) === i || nb(i).includes(tile(o0)))) continue; seen.add(h.id); tried++;
    const w = []; sim(() => { for (const j of nb(i)) if (W.walkable(j)) { G.S.wall[j] = 1; w.push(j); } W.touchWalk(); });
    const od = streetCorner(h); const size = sizes();
    if (od && tile(od) !== i && size(regOf(od)) > size(regOf(pd))) { b = h; walled = w; if (!near(od, oldDoor(h))) made = ` (neste mundo nenhuma porta da planta fica longe do canto de antes: o bolsão do deus tomou também o primeiro canto aberto, ${f2(oldDoor(h))}, e quem sai sai no primeiro que dá para a rua)`; break; }
    sim(() => { for (const j of w) G.S.wall[j] = 0; W.touchWalk(); }); }
    if (b) break; }
  if (!b) ok('a porta para um bolsão', false, `nenhum prédio com a porta da planta e um canto que dê para a rua fora do bolsão neste mundo (${tried} tentados)`);
  else {
    const pd = planOut(b); const i = W.idx(pd[0], pd[1]); const od = streetCorner(b);
    const inStep = sim(() => [In.planDoor(b), G.Vg.door(b)]); const drawn = [In.planDoor(b), G.Vg.door(b)];
    ok('a porta para um bolsão', W.walkable(i) && !!od && near(inStep[0], od) && near(inStep[1], od) && near(drawn[0], od) && near(drawn[1], od), `#${b.id} ${b.type}: a casa ${f2(pd)} fechada em volta (${walled.length} muros); no passo, quem sai sai em ${f2(inStep[1])} — o primeiro canto que dá para a rua ${f2(od)}; no desenho, ${f2(drawn[1])}${made}`);
    sim(() => { for (const j of walled) G.S.wall[j] = 0; W.touchWalk(); });
    const back = sim(() => In.planDoor(b));
    ok('o bolsão aberto de novo', near(back, pd) && near(G.Vg.door(b), pd), `a porta da planta de novo: ${f2(back)}`);
  }
}
// ---- the door of a building with no plan (a dock, a well, a field) onto a pocket: the tile of its first old corner shut in all
// round (walls on its open sides) — whoever walked to it would find no way: the step gives the first old corner on the biggest
// ground round the building, and what is drawn says the same; opened again, the first corner again (the dock of Delfos under
// its cliff, the metrópole of the 12th generation: L-478) ----
{
  const N = G.N; const nb = i => [i - 1, i + 1, i - N, i + N].filter(j => j >= 0 && j < N * N); const tile = p => W.idx(p[0], p[1]);
  const ringOf = h => { const out = []; for (const s of ['S', 'E', 'W', 'N']) { const n = s === 'S' || s === 'N' ? h.w : h.h; for (let k = 0; k < n; k++) out.push(outside(h, s, k)); } return out; };
  const streetCorner = h => { const size = sizes(); const g = p => (W.walkableXY(p[0], p[1]) ? size(regOf(p)) : -1); const big = Math.max(0, ...ringOf(h).map(g)); return cornersOf(h).find(c => g(c) >= 0 && g(c) >= big) || null; };
  const plain = [...G.S.buildings.values()].filter(h => h.built && h.blocks && !h.ip && !In.TYPES[h.type]);
  let b = null, walled = [], tried = 0;
  for (const h of plain) {
    if (tried >= 40) break; const o0 = oldDoor(h); if (!o0) continue; const i = tile(o0); tried++;
    const w = []; sim(() => { for (const j of nb(i)) if (W.walkable(j)) { G.S.wall[j] = 1; w.push(j); } W.touchWalk(); });
    const od = streetCorner(h); const size = sizes();
    if (od && tile(od) !== i && size(regOf(od)) > size(regOf(o0))) { b = h; walled = w; break; }
    sim(() => { for (const j of w) G.S.wall[j] = 0; W.touchWalk(); });
  }
  if (!b) ok('a porta de um prédio sem planta para um bolsão', false, `nenhum prédio sem planta com um canto que dê para a rua fora do bolsão neste mundo (${tried} tentados, de ${plain.length})`);
  else {
    const o0 = oldDoor(b); const od = streetCorner(b);
    const inStep = sim(() => G.Vg.door(b)); const drawn = G.Vg.door(b);
    ok('a porta de um prédio sem planta para um bolsão', !!od && near(inStep, od) && near(drawn, od) && regOf(inStep) === regOf(od), `${b.type}#${b.id}: o primeiro canto ${f2(o0)} fechado em volta (${walled.length} muros); no passo, quem vai à porta vai a ${f2(inStep)} — o primeiro canto que dá para a rua ${f2(od)}; no desenho, ${f2(drawn)}`);
    sim(() => { for (const j of walled) G.S.wall[j] = 0; W.touchWalk(); });
    const back = sim(() => G.Vg.door(b));
    ok('o bolsão do prédio sem planta aberto de novo', near(back, o0) && near(G.Vg.door(b), o0), `o primeiro canto de novo: ${f2(back)}`);
  }
}
// ---- the house full: what does not fit stays where it was, nothing lost ----
let full = null;
{
  const b = homes().find(h => { const L = In.depotStores(h); return L && L.some(m => m.dep === 'casa') && dwellers(h).length; });
  const H = 'h:' + b.id; const fac = G.Village.facOfSet(b.set); const F = 'f:' + fac;
  const room = D.room(H, 'food'); const cap = In.depotStores(b).filter(m => m.dep === 'casa').reduce((a, m) => a + m.cap, 0);
  sim(() => { if (room > 0 && room < Infinity) D.make(H, 'food', room, { code: 'teste' }); if (D.free(F, 'food') < 5) D.make(F, 'food', 5, { code: 'teste', part: true }); });
  const t0 = D.total('food'), h0 = D.get(H, 'food'), f0 = D.get(F, 'food');
  const r1 = sim(() => D.move(F, H, 'food', 3, { code: 'teste' })), r2 = sim(() => D.move(F, H, 'food', 3, { code: 'teste', part: true }));
  const t1 = D.total('food');
  ok('a casa cheia', room < Infinity && D.room(H, 'food') < 1e-6 && !r1.ok && r1.why === 'não cabe' && !r2.ok && Math.abs(t1 - t0) < 1e-6 && Math.abs(D.get(H, 'food') - h0) < 1e-6 && Math.abs(D.get(F, 'food') - f0) < 1e-6,
    `#${b.id}: os móveis guardam ${cap} (cabia ${room === Infinity ? 'sem fim' : room.toFixed(2)} de comida); cheia, 3 de comida ${r1.ok ? 'COUBERAM' : 'não couberam (' + r1.why + ')'}, em parte ${r2.ok ? r2.n : 0}; a comida do mundo ${t0.toFixed(2)} → ${t1.toFixed(2)}`);
  const sl = D.slots(H); ok('o que se vê nos móveis', sl.reduce((a, x) => a + x.n, 0) > 0 && sl.every(x => x.m === 0 || In.depotStores(b).some(m => m.id === x.m)), `${sl.length} montes: ${sl.slice(0, 4).map(x => `${x.k} ${x.n} em ${x.m || 'chão'}`).join(', ')}`);
  full = { id: b.id, food: D.get(H, 'food') };
}
qa('portas');
// ---- save and load in the middle: the same doors, the same furniture, the same full house ----
{
  const snap = () => { const m = new Map(); for (const b of doors()) m.set(b.id, JSON.stringify([G.Vg.door(b), In.depotStores(b)])); return m; };
  const a = snap(); M.salvarCarregar(); In.uncache(); const c = snap(); let diff = 0; const ex = [];
  for (const [id, s] of a) if (c.get(id) !== s) { diff++; if (ex.length < 2) ex.push(`#${id}: ${s.slice(0, 80)} ≠ ${String(c.get(id)).slice(0, 80)}`); }
  const b = shut && G.S.buildings.get(shut.id);
  ok('salvar e carregar', !diff && a.size === c.size && (!shut || (b.ip.s === shut.s && near(G.Vg.door(b), shut.door))) && Math.abs(D.get('h:' + full.id, 'food') - full.food) < 1e-6, `${a.size} prédios: ${diff} com a porta ou os móveis diferentes${ex.length ? ' — ' + ex.join(' · ') : ''}; a porta mudada e a casa cheia como estavam`);
}
// ---- the house left behind keeps its chests and baskets, and what is in them ----
if (TURNS) {
  const b = homes().find(h => h.id !== full.id && dwellers(h).length && In.depotStores(h) && In.depotStores(h).some(m => m.dep === 'casa'));
  const L0 = JSON.stringify(In.depotStores(b)); const H = 'h:' + b.id; const room0 = D.room(H, 'food');
  turn(); sim(() => { for (const v of dwellers(b)) G.Village.kill(v, 'old'); }); for (let k = 0; k <= In.LEFT; k++) turn();
  const p = In.plan(b);
  ok('a casa deixada', !!b.ip.ab && p.left && JSON.stringify(In.depotStores(b)) === L0 && Math.abs(D.room(H, 'food') - room0) < 1e-6, `#${b.id}: deixada no dia ${b.ip.ab}; os mesmos ${In.depotStores(b).length} móveis de guardar (cabem ${room0 === Infinity ? 'sem fim' : room0.toFixed(2)} de comida, antes e depois)`);
}
// ---- the gate the alarm shuts moves no door (L-777): a building whose door reaches the street only through the gate of a wall
// before it, and whose other side opens onto a pocket the building itself shuts in — Hedeby's temple across the neck of a spit of
// sand, its wall's gate before it, in the chaos of seed 13 of the generation 21: at the turn of a day of alarm the door went
// onto the spit —: the turn judges the door the same with the gate shut as with it open, never onto the pocket. By the
// scenario's hand: walls round it, the walk told (W.touchWalk); the gate shut and opened as the alarm does it, the walk not told
// (siege.js gatesTick: the map of reach counts a gate open) ----
if (TURNS) {
  const N = G.N; const tile = p => W.idx(Math.floor(p[0]), Math.floor(p[1])); const OPP = { S: 'N', N: 'S', E: 'W', W: 'E' };
  const free = j => j >= 0 && j < N * N && !G.S.occ[j] && !G.S.wall[j] && G.S.type[j] >= T.SAND && W.walkable(j);
  const step = { S: N, N: -N, E: 1, W: -1 };
  const planOut = h => { const sh = In.shellOf(h); const e = sh && sh.entrance; return e && e.out ? [h.x + e.out[0] / G.Space.TILE, h.y + e.out[1] / G.Space.TILE] : null; };
  let made = null, tried = 0;
  for (const h of doors()) {
    if (made || tried >= 80) break; if (h.w > 3 || h.h > 3) continue; const po = planOut(h); if (!po) continue; tried++;
    const A = h.ip.s, B = OPP[A]; const n = { S: h.w, N: h.w, E: h.h, W: h.h }; const ring = q => [...Array(n[q]).keys()].map(k => tile(outside(h, q, k)));
    const gate = tile(po); if (!ring(A).includes(gate)) continue; const pocket = ring(B); const beyond = gate + step[A];
    const walls = new Set([W.idx(h.x - 1, h.y - 1), W.idx(h.x + h.w, h.y - 1), W.idx(h.x - 1, h.y + h.h), W.idx(h.x + h.w, h.y + h.h)]);
    for (const q of ['S', 'N', 'E', 'W']) if (q !== B) for (const j of ring(q)) if (j !== gate) walls.add(j);
    for (const j of pocket) for (const q of [j - 1, j + 1, j - N, j + N]) if (!pocket.includes(q) && G.S.occ[q] !== h.id) walls.add(q);
    if (walls.has(beyond) || !free(gate) || !pocket.every(free) || !W.walkable(beyond) || G.S.wall[beyond] || [...walls].some(j => W.walkable(j) && !free(j))) continue;
    const put = []; sim(() => { for (const j of walls) if (free(j)) { G.S.wall[j] = 1; put.push(j); } G.S.wall[gate] = 2; W.touchWalk(); });
    const L = sim(() => W.reachIds()); const sz = sizes(); const pr = L[pocket[0]], gr = L[gate];
    if (pr >= 0 && gr >= 0 && pr !== gr && pocket.every(j => L[j] === pr) && sz(gr) > sz(pr)) { made = { h, A, B, gate, put, pocket, big: sz(gr) }; break; }
    sim(() => { for (const j of put) G.S.wall[j] = 0; G.S.wall[gate] = 0; W.touchWalk(); });
  }
  if (!made) ok('o portão fechado pelo alarme não muda a porta (L-777)', false, `nenhum prédio pequeno com o anel livre para o cenário neste mundo (${tried} tentados)`);
  else {
    const { h, A, B, gate, put, pocket, big } = made; const s0 = h.ip.s;
    const judge = shut => { G.S.wall[gate] = shut ? 4 : 2; turn(); return { s: h.ip.s, said: In.entrySaid(h) }; };
    const open1 = judge(false), closed = judge(true), open2 = judge(false);
    ok('o portão fechado pelo alarme não muda a porta (L-777)', closed.s === open1.s && open2.s === open1.s && open1.s !== B,
      `#${h.id} ${h.type} (${h.w}×${h.h}), a porta no ${s0}: muros em volta (${put.length}), um portão diante da porta — o único caminho à rua, um chão de ${big} casas — e no ${B} um bolsão de ${pocket.length} casas que o prédio fecha. A virada com o portão aberto: a porta no ${open1.s} (dito ${open1.said}); com o portão fechado pelo alarme: no ${closed.s}${closed.s === B ? ' — NO BOLSÃO' : ''} (dito ${closed.said}); aberto de novo: no ${open2.s}`);
    sim(() => { for (const j of put) G.S.wall[j] = 0; G.S.wall[gate] = 0; W.touchWalk(); }); turn();
  }
}
qa('no fim');
const e = M.erros(); ok('sem erros', M.limpo(), `módulos ${JSON.stringify(e.mod)}; console ${e.console.slice(0, 2).join(' | ') || 'limpo'}`);
console.log(fails.length ? `FALHOU: ${fails.join(', ')}` : 'PASSOU');
process.exit(fails.length ? 1 : 0);
