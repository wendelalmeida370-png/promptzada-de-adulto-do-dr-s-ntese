// civicos: o cenário dos prédios da vida comum (C2, Etapa 5) — o templo, o quartel, a cadeia, os banhos, o paço, os
// palácios e a feira; a biblioteca e a praça (Patch 2, fase E) — nos mundos prontos, provocados nos casos ruins: todos com
// registro e planta válida; o que cada um é para, em peças que o mundo conta (a imagem e o altar, as celas com palha atrás
// da grade e o carcereiro, a piscina e a fornalha, o assento do chefe, o trono, as bancas dos feirantes, as estantes e as
// mesas de leitura, a fonte e a pedra de falar); a casca de longe a da planta (a feira e a praça, casca aberta: sem paredes
// nem telhado); os presos na palha das celas (num mundo sem preso, o caso prende um pela porta do crime.js —
// nunca passa vazio); salvar e carregar duas vezes, as mesmas plantas; um ano de salto; a ruína de cada tipo; o save
// antigo, sem registros. Nenhum erro de módulo.
//   node qa/civicos.js [mundo,mundo...]
const M = require('./nodemundo.js');
const G = M.load({ qa: true, extra: ['qa/interiores-inv.js'] }); const In = G.Interiors;
const list = process.argv[2] ? process.argv[2].split(',') : ['metropole', 'mundial', 'mega', 'anos1000'];
const NEW = ['temple', 'quartel', 'cadeia', 'banhos', 'paco', 'palacio', 'grande_palacio', 'palacio_colossal', 'feira', 'biblioteca', 'praca'];
const fails = []; const ok = (name, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | civicos ${name} | ${info}`); if (!c) fails.push(name); };
const strip = o => { const x = Object.assign({}, o); delete x.key; return JSON.stringify(x); };
const print = p => JSON.stringify([p.fam, p.sig, p.shell, p.levels, p.items.map(i => [i.kind, i.x, i.z, i.ry, i.lv])]);
const civ = () => [...G.S.buildings.values()].filter(b => NEW.includes(b.type) || (b.type === 'ruin' && NEW.includes(b.origType) && b.ip));
// what each is for, in pieces the world counts
// (the temple's faithful where the world counts them — G.Lar.prayIn: the places of the plan's table, the benches', the mats' and
// the marks' where they stand before the cella, the usable ones; two at least, as the plan's own rule. By the pieces alone the
// Greek temple of four, its faithful all standing, had none: L-590)
const FAITH = ['rezar', 'sentar'];
const faithful = b => { const t = b && In.table(b); return t ? FAITH.reduce((n, u) => n + (t.byUse.get(u) || []).length, 0) : 0; };
const FOR = {
  temple: (p, b) => (p.items.some(i => i.kind === 'idolo') && p.items.some(i => i.kind === 'altar' && i.spots.some(s => s.use === 'oficiar')) && faithful(b) >= 2 ? null : 'sem a imagem, o altar ou o lugar dos fiéis'),
  quartel: p => (p.items.filter(i => i.kind === 'catre').length >= 4 && p.items.some(i => i.kind === 'armeiro') && p.items.some(i => i.kind === 'manequim') ? null : 'sem catres, armas ou o poste de treino'),
  cadeia: p => { const cs = p.rooms.filter(m => m.fn === 'cela'); if (cs.length < G.BDEF.cadeia.cells) return `${cs.length} celas`; if (!cs.every(c => p.items.some(i => i.room === c.id && i.kind === 'palha') && p.doors.some(d => d.rooms.includes(c.id) && d.kind === 'grade'))) return 'uma cela sem palha ou sem grade'; return p.items.some(i => i.kind === 'mesa-escriba') ? null : 'sem a mesa do carcereiro'; },
  banhos: p => (p.items.some(i => i.kind === 'piscina' || i.kind === 'tina-banho') && p.items.some(i => i.kind === 'fornalha-banho') ? null : 'sem a água ou sem a fornalha'),
  paco: p => (p.items.some(i => /^trono(-estado)?$/.test(i.kind)) ? null : 'sem o assento do chefe'),
  palacio: p => (p.items.some(i => /^trono(-estado)?$/.test(i.kind)) && p.rooms.some(m => m.fn === 'aposento') ? null : 'sem o trono ou os aposentos'),
  feira: p => (p.shell.kind === 'aberta' && !p.walls.length && p.items.filter(i => i.kind === 'banca').length >= (G.BDEF.feira.jobs || 0) ? null : 'casca fechada ou bancas de menos'),
  // (the library and the square of the phase E, P4: qa/biblioteca-praca.js proves them without a world)
  biblioteca: p => (p.items.filter(i => i.kind === 'estante').length >= 2 && p.items.filter(i => i.kind === 'mesa-leitura').length >= 2 && p.items.some(i => i.kind === 'mesa-escriba') ? null : 'sem as estantes, as mesas de leitura ou a mesa do escriba'),
  // (the square of a people with a form — D-093 —: the fountain where its form has one; who speaks on the stone, or on the top
  // of the rostra, a place of its own)
  praca: (p, b) => { const F = G.Forma && b && G.Forma.of('praca', b.ip.c); const fonte = !F || G.Forma.uses(F).some(u => u.uso === 'fonte'); const falar = p.items.some(i => i.kind === 'tribuna') || (p.marks || []).some(m => m.use === 'falar');
    return p.shell.kind === 'aberta' && !p.walls.length && (!fonte || p.items.some(i => i.kind === 'fonte')) && falar && (p.marks || []).some(m => m.use === 'ouvir') && (p.marks || []).some(m => m.use === 'conversar') ? null : 'casca fechada, ou sem a fonte da forma, quem fala ou os lugares de ouvir e de conversar'; },
};
FOR.grande_palacio = FOR.palacio_colossal = FOR.palacio;
const check = (name) => {
  In.uncache(); const by = {}; let bad = 0, inval = 0, noRec = 0, shells = 0; const ex = [];
  for (const b of civ()) {
    by[b.type] = (by[b.type] || 0) + 1;
    if (!b.ip) { noRec++; continue; } if (b.type === 'ruin') continue;
    const s1 = In.shellOf(b); const p = In.plan(b);
    if (!p.ok) { inval++; if (ex.length < 4) ex.push(`#${b.id} ${b.type}/${b.ip.f}: ${(p.errs || []).slice(0, 2).join('; ')}`); continue; }
    if (!s1 || strip(s1) !== strip(In.shellOfPlan(p))) { shells++; if (ex.length < 4) ex.push(`#${b.id} ${b.type}: a casca de longe difere`); }
    const why = FOR[b.type] && FOR[b.type](p, b); if (why) { bad++; if (ex.length < 4) ex.push(`#${b.id} ${b.type}/${b.ip.f}: ${why}`); }
  }
  const n = Object.values(by).reduce((x, y) => x + y, 0);
  ok(name, n > 0 && !noRec && !inval && !bad && !shells && M.limpo(), `${n} prédios (${Object.entries(by).map(([t, k]) => t + ' ' + k).join(', ')}): ${noRec} sem registro, ${inval} plantas inválidas, ${bad} sem o que são, ${shells} cascas diferentes${ex.length ? ' — ' + ex.join(' · ') : ''}`);
  return by;
};
// the prisoners the world has (crime.js puts them in: v.jail): each one in his jail on the straw of one of its cells
const presos = (name, note) => {
  let n = 0, bad = 0; const ex = [];
  for (const v of G.S.villagers.values()) {
    if (!v.jail || v.inside !== v.jail) continue; const b = G.S.buildings.get(v.jail); if (!b || !b.ip || b.type !== 'cadeia') continue; n++;
    const pl = In.placeOf(v); const p = In.plan(b); const it = pl && p.items.find(i => i.id === pl.item); const room = it && p.rooms[it.room];
    if (!it || it.kind !== 'palha' || !room || room.fn !== 'cela') { bad++; if (ex.length < 3) ex.push(`${v.name}: ${it ? it.kind : 'nada'}`); }
  }
  if (n) ok(`${name} presos nas celas`, !bad, `${n} presos: ${bad} fora de uma cela${ex.length ? ' (' + ex.join(', ') + ')' : ''}${note ? ' — ' + note : ''}`);
  else if (note) console.log(`   (${name}: ${note})`);
  return n;
};
// a world with nobody in its cells still has the case, by crime.js's own doors (T-084): a theft told to the town's watch,
// as the god's ghosts tell one (Crime.reveal) — the guard goes after the thief, takes him to the jail, and the cell holds
// him. The test's hand only brings the thief before the guard: the hunt across town is not the case. A world with no jail
// with a free cell, no law that jails or no guard free to go says so — and the case is seen in some world, or fails
const WATCH = { vigia: 1, guerreiro: 1 }; // (crime.js's own: who goes after a thief)
const freeV = v => !v.captive && !v.jail && !v.aboard && !v.ug && !v.hunt;
function prende() {
  const S = G.S, D = G.Depot; const why = [];
  for (const v of S.villagers.values()) if (v.jail && v.inside === v.jail) return '';
  for (const set of [...S.settlements.values()].sort((a, b) => a.id - b.id)) {
    const jails = [...S.buildings.values()].filter(b => b.type === 'cadeia' && b.set === set.id).sort((a, b) => a.id - b.id); if (!jails.length) continue;
    const jail = jails.find(b => b.built && b.ip && G.Crime.inmates(b) < G.BDEF.cadeia.cells);
    if (!jail) { why.push(`${set.name}: a cadeia ${jails.some(b => b.built) ? 'sem cela livre' : 'ainda em obra'}`); continue; }
    const law = G.Crime.sentence(G.Fac.ofSet(set.id)); if (!law.days) { why.push(`${set.name}: a lei não prende`); continue; }
    const people = [...S.villagers.values()].filter(v => v.set === set.id).sort((a, b) => a.id - b.id);
    const g = people.find(o => WATCH[o.role] && freeV(o) && !o.inside && !(o.task && o.task.pri >= 1.65));
    const th = people.find(o => o.age >= 18 && o.home && freeV(o) && !G.Crime.law(o));
    if (!g || !th) { why.push(`${set.name}: ${g ? 'ninguém para roubar' : 'nenhum vigia livre'}`); continue; }
    const house = [...S.buildings.values()].filter(b => b.set === set.id && b.built && G.BDEF[b.type] && G.BDEF[b.type].housing && b.id !== th.home).sort((a, b) => G.dist2(a.x, a.y, g.x, g.y) - G.dist2(b.x, b.y, g.x, g.y) || a.id - b.id)[0];
    if (!house) { why.push(`${set.name}: nenhuma casa para roubar`); continue; }
    // (the theft as crime.js writes one: the house's coins into the thief's purse, in the ledger, and the open case)
    const H = 'h:' + house.id; if (D.get(H, 'moedas') < 3) D.make(H, 'moedas', 3, { code: 'teste' });
    if (!D.move(H, 'p:' + th.id, 'moedas', 3, { code: 'roubo', by: th.id }).ok) { why.push(`${set.name}: as moedas não saíram da casa`); continue; }
    const c = { id: S.nextId++, kind: 'furto', day: S.day, set: set.id, thief: th.id, house: house.id, n: 3, x: Math.round(house.x * 10) / 10, y: Math.round(house.y * 10) / 10, seen: [], told: 0, found: 0, st: 'aberto' };
    (S.crimes || (S.crimes = [])).push(c); house.robbed = S.day;
    const hunter = G.Crime.reveal(c);
    if (!hunter || !(hunter.task && hunter.task.type === 'prender')) { why.push(`${set.name}: nenhum vigia saiu atrás do ladrão`); continue; }
    G.Vg.endTask(th); th.inside = 0; th.sleeping = false; th.path = null; th.x = hunter.x + 0.3; th.y = hunter.y + 0.2;
    const c0 = S.clock; let jailed = false;
    for (let k = 0; k < 300 && !jailed; k++) { M.viver(1); jailed = !!th.jail && th.inside === th.jail; }
    if (jailed) return `sem preso no mundo, ${th.name} roubou 3 moedas de uma casa de ${set.name}; ${hunter.name} o prendeu, e em ${Math.round(S.clock - c0)} s ele estava na cela (${law.how})`;
    why.push(`${set.name}: ${th.name} não chegou à cela (o caso ${c.st}, ${th.task ? th.task.type : 'sem tarefa'})`);
  }
  return 'ninguém preso: ' + (why.length ? why.join('; ') : 'nenhuma cadeia neste mundo');
}
// (the checker's own rules for the interiors — the records, a few plans each round, the prisoners on the straw of a cell)
const qa = name => { const bad = QA.check().filter(q => q.sys === 'int'); ok(`${name} verificador`, !bad.length, bad.length ? bad.slice(0, 4).map(q => `S${q.sev}: ${q.msg}`).join(' · ') : 'sem nada dos interiores'); };
const snap = () => { In.uncache(); const m = new Map(); for (const b of civ()) if (b.ip && b.type !== 'ruin') m.set(b.id, print(In.plan(b))); return m; };
const same = (a, b) => { let d = 0; for (const [id, s] of a) if (b.get(id) !== s) d++; return d + Math.abs(a.size - b.size); };
const seen = {};
for (const key of list) {
  M.pronto(key); const by = check(`${key} aberto`); for (const t in by) seen[t] = (seen[t] || 0) + by[t];
  const pr = prende(); seen.presos = (seen.presos || 0) + presos(`${key} aberto`, pr); qa(`${key} aberto`);
  const s0 = snap(); M.salvarCarregar(); const s1 = snap(); M.salvarCarregar(); const s2 = snap();
  ok(`${key} salvar e carregar`, !same(s0, s1) && !same(s1, s2), `${s0.size} plantas: ${same(s0, s1)} diferentes depois de carregar, ${same(s1, s2)} depois de carregar de novo`);
  presos(`${key} carregado`);
  // ---- the ruin of one of each kind: the plan of the ruin (its ground storey broken low, its things rubble)
  {
    const done = []; G.inSim++;
    try { for (const t of NEW) { const b = civ().find(x => x.type === t && x.built && x.ip); if (!b) continue; G.Village.destroyBuilding(b, 'fire'); done.push(b); } } finally { G.inSim--; }
    In.uncache(); let bad = 0; const ex = [];
    for (const b of done) { const p = In.plan(b); const s = In.shellOf(b); if (!p || !p.ok || !p.ruin || p.shell.roof || !s || strip(s) !== strip(In.shellOfPlan(p)) || p.items.some(i => i.kind !== 'entulho')) { bad++; if (ex.length < 3) ex.push(`#${b.id} ${b.origType}: ${b.type}, planta ${p ? (p.ruin ? 'da ruína' : 'inteira') : 'nenhuma'}`); } }
    ok(`${key} ruínas`, done.length > 0 && !bad, `${done.length} prédios arruinados (um de cada tipo): ${bad} com a planta da ruína errada${ex.length ? ' (' + ex.join(', ') + ')' : ''}`);
  }
  M.saltar(1); check(`${key} um ano de salto`); presos(`${key} um ano de salto`); qa(`${key} um ano de salto`);
}
ok('presos nas celas, em algum mundo', seen.presos > 0, `${seen.presos || 0} presos nas celas ao abrir os mundos (num mundo sem preso, o caso prende um pela porta do crime.js)`);
// ---- a palace of each size founded by hand where the land is free — the colossal one no ready world has —: its record from
// the day it is placed, its plan valid and what it is for, its shell the plan's, the same after a save, and its ruin
{
  M.pronto(list[0]); const S = G.S; const N = G.N; const made = []; const raised = [];
  const free = (x0, y0, w) => { for (let y = y0 - 1; y <= y0 + w; y++) for (let x = x0 - 1; x <= x0 + w; x++) { if (!G.W.inb(x, y)) return false; const i = G.W.idx(x, y); if (!G.W.walkable(i) || S.occ[i] || S.road[i]) return false; } return true; };
  const freeAt = w => { for (let y = 2; y < N - w - 2; y++) for (let x = 2; x < N - w - 2; x++) if (free(x, y, w)) return [x, y]; return null; };
  // (a world with no free land that serves — the metrópole of the generation 11 has no free square of 5 × 5 left, and the
  // colossal one was not founded, T-351 —: the god raises land from the sea by the game's own power, G.Powers.reshape, in the
  // open water nearest the main town, and lays its middle flat, 7 × 7 tiles — a palace of 5 and the free ring round it —, as
  // the lances.js does for a lot, T-117)
  const raise = () => {
    const T = G.T, V1 = N + 1; const set0 = G.Village.mainSettlement(); const cx = set0 ? set0.cx : N / 2, cy = set0 ? set0.cy : N / 2; let best = null, bd = 1e9;
    for (let y = 10; y < N - 10; y++) for (let x = 10; x < N - 10; x++) { const d = Math.hypot(x - cx, y - cy); if (d >= bd) continue; let all = true;
      for (let ty = y - 7; ty <= y + 7 && all; ty++) for (let tx = x - 7; tx <= x + 7; tx++) { const i = ty * N + tx; if (S.type[i] > T.SEA || S.occ[i]) { all = false; break; } }
      if (all) { best = [x, y]; bd = d; } }
    if (!best) return false;
    G.Powers.reshape(best[0] + 0.5, best[1] + 0.5, 5.5, +1, { peak: 0.6, hill: 0 });
    let hi = -1e9; for (let vy = best[1] - 3; vy <= best[1] + 4; vy++) for (let vx = best[0] - 3; vx <= best[0] + 4; vx++) hi = Math.max(hi, S.H[vy * V1 + vx]);
    for (let vy = best[1] - 3; vy <= best[1] + 4; vy++) for (let vx = best[0] - 3; vx <= best[0] + 4; vx++) S.H[vy * V1 + vx] = hi;
    G.Relief.fixArea(best[0] - 6, best[1] - 6, best[0] + 6, best[1] + 6); S.typeVer = (S.typeVer || 0) + 1; G.W.invalidateLand(); G.W.touchWalk(); raised.push(best.join(','));
    return true;
  };
  const set = [...S.settlements.values()].find(t => t.fac && G.Fac.get(t.fac)) || [...S.settlements.values()][0];
  G.inSim++;
  try {
    for (const t of ['palacio', 'grande_palacio', 'palacio_colossal']) {
      const w = G.BDEF[t].w; let at = freeAt(w);
      if (!at && raised.length < 3 && raise()) at = freeAt(w);
      if (at) made.push(G.Village.addBuilding(t, at[0], at[1], set.id, true));
    }
  } finally { G.inSim--; }
  In.uncache(); let bad = 0; const ex = [];
  for (const b of made) { const p = In.plan(b); const s = In.shellOf(b); const why = !b.ip ? 'sem registro' : !p.ok ? (p.errs || []).slice(0, 2).join('; ') : FOR[b.type](p, b) || (strip(s) !== strip(In.shellOfPlan(p)) ? 'a casca de longe difere' : null); if (why) { bad++; ex.push(`#${b.id} ${b.type}: ${why}`); } else ex.push(`#${b.id} ${b.type}/${b.ip.f}: ${p.rooms.length} cômodos, ${p.items.length} peças`); }
  const s0 = snap(); M.salvarCarregar(); const s1 = snap();
  ok('palácios fundados à mão', made.length === 3 && !bad && !same(s0, s1), `${made.length} de 3 fundados${raised.length ? ` (no chão que o deus ergueu do mar em ${raised.join(' e ')}: ${list[0]} não tinha terra livre que servisse)` : ''}: ${ex.join(' · ')}; depois de salvar e carregar, ${same(s0, s1)} plantas diferentes`);
  for (const b of made) seen[b.type] = (seen[b.type] || 0) + 1;
}
// ---- the old save: the records taken out; loading gives each building one again, the same each time
{
  M.pronto(list[0]); const raw = JSON.parse(G.Save.serialize()); let n = 0;
  for (const b of raw.buildings || []) if (b && b.ip && NEW.includes(b.type)) { delete b.ip; n++; }
  const txt = JSON.stringify(raw); G.Save.apply(JSON.parse(txt)); const s1 = snap(); G.Save.apply(JSON.parse(txt)); const s2 = snap();
  ok('save antigo', n > 0 && civ().every(b => b.type === 'ruin' || b.ip) && !same(s1, s2), `${n} registros tirados; ao carregar, ${civ().filter(b => b.ip).length} com registro; carregado duas vezes: ${same(s1, s2)} plantas diferentes`);
}
ok('todos os tipos vistos', NEW.every(t => seen[t]), `nos mundos: ${NEW.map(t => t + ' ' + (seen[t] || 0)).join(', ')}; presos postos nas celas: ${seen.presos || 0}`);
console.log(`erros de módulo: ${JSON.stringify(G.modErr || {})}`);
console.log(fails.length ? `FALHOU: ${fails.length}` : 'PASSOU');
process.exit(fails.length ? 1 : 0);
