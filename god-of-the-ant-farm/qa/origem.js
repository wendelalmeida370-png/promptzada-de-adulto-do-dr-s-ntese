// origem: a origem das coisas (a parte 20h; D-440, D-441 a D-449) — nada vem do nada, provado de propósito, em Node, num mundo
// pronto (o «cidade», de antes das jazidas novas: ele abre como um save de antes) e num mundo novo.   [ONLY=o1,o3] node qa/origem.js
//  o1 as jazidas: o cobre (nas colinas e no chão rochoso, o mais comum) e o estanho (raro: no granito do alto e no cascalho de rio)
//     estão no mundo, onde a pedra os põe; o ferro e o ouro de um save de antes ficam onde estavam; o mesmo mundo da mesma semente
//     tem as mesmas jazidas; um save de antes recebe as que faltam pela semente, uma vez (S.oresV);
//  o2 a mina é a mesma, e o veio diz o que ela tira: um turno numa mina de cobre põe cobre nas mãos (no livro, «mina»), e o povo
//     passa a ter tido cobre; o planejador abre mina de cobre para quem sabe o bronze, de ferro só para quem sabe o ferro, e só
//     enquanto o povo precisa (com cobre de sobra no armazém, nenhuma mina nova, nenhum mineiro pedido);
//  o3 a forja parada sem metal: o povo do bronze sem cobre não forja; com cobre e sem estanho também não; com os dois, uma fornada
//     de bronze — o estanho vai ao cadinho pelo livro («liga»), as armas nascem de bronze, e o povo passou a ter tido bronze;
//  o4 o povo sem metal: o povo do bronze que nunca teve cobre e estanho desenha os guerreiros de lança de pedra e escudo de madeira
//     (e sem elmo, se nunca teve couro); depois da fornada de bronze, a lança é de bronze; o armazém dá o que a divisão tem;
//  o5 o couro só de quem caça ou abate: sem couro, nem elmo nem couraça de couro; o couro da caça entra, e o elmo de couro aparece;
//  o6 a cerveja só de cereal: a cuba não começa com peixe na prateleira, começa com cevada, e gasta a cevada (o peixe fica);
//  o7 a vila de pescadores: um povo só de peixe — o taverneiro compra comida —: nenhum grão sem fonte; o que chega à taverna é o
//     que o comércio trouxe pelo cais e pelas carroças, e sem ele nenhuma cerveja (T-1628);
//  o8 o prato: um prato de peixe só onde há peixe na prateleira (e a fala diz o prato do que se come);
//  o9 a divisão soma a contagem: dois dias vividos, cada armazém com as partes iguais ao que tem, nenhuma comida nova de origem
//     desconhecida das portas já ligadas, e o verificador limpo (o sistema «origem»);
//  o10 o save no meio: a divisão, o que cada povo teve e uma fornada de bronze pela metade voltam iguais, e a fornada acaba;
//  o11 o save antigo: o qa/oldsave_7.json (só lido) abre sem erro, ganha as jazidas novas e a divisão pelo palpite honesto;
//  o12 a mão do deus na jazida: o meteoro derruba a mina, e a jazida fica livre de novo para outra mina (L-1361);
//  o13 o povo que acaba: as partes e o que ele teve não dão erro, e nada é feito do nada depois;
//  o14 o pulque: sem o maguey no mundo, o povo do pulque faz a cerveja do seu milho;
//  o15 a salga: com só grão, nem busca nem salga; a busca traz o peixe, não o trigo; do peixe o bacalhau, da carne a carne-seca;
//  o16 a fornada da forja de um save de antes;
//  as fibras (I-2, a frente V; D-1060 a D-1067):
//  o17 a fibra nasce do campo: o linho só na beira da água doce, o algodão só no chão quente, semeados por costume do povo; a colheita
//     põe a fibra nas mãos pelo livro («colheita»), as mãos cheias a deixam no pé, quem morre com ela a deixa no chão, o campo que cai
//     (a mão do deus) não dá mais nada; e o povo sem o costume nunca a semeia;
//  o18 o tear tece a fibra que há, e o pano guarda a sua: uma fornada de linho com o save no meio e a tecelã morta no meio; de
//     algodão; de lã, como sempre; sem fibra, nada;
//  o19 o pano guarda a sua parte pelo caminho — a casa, a feira, as mãos, o chão —, e quem corta uma coisa pede a que quer;
//  o20 o save de antes das fibras: todo o pano dele é de lã, a fornada do tear dele acaba, a roupa dele é a mesma;
//  o21 o pano do povo, para quem o desenha (a roupa, a vela): o do egípcio de linho, o do asteca de algodão, o de quem não tem a
//     fibra nunca; sem pano, o couro ou a esteira; igual antes de um save e depois do load;
//  o22 quem tem fibra ergue o tear: o campo de linho basta ao planejador; sem ovelha nem campo nem fibra, nenhum;
//  o23 a mão da fibra: com o teto dos ofícios cheio, o campo maduro ainda tem a sua mão, e o tear a dele enquanto não há pano; com a comida
//     em risco, ou sem campo de fibra, a conta de sempre; e o lavrador de duas plantações vai à que espera a colheita (L-2303);
//  o24 o que volta de um bando e o ouro da chuva debaixo de uma obra (T-2552): o bando da caverna rouba o ouro e o pano, os guerreiros
//     os trazem de volta, um monte de moedas fica debaixo de um muro — o verificador sabe de onde vêm; mais do que o bando tinha, não;
//  o25 o tesouro da caverna com o armazém quase cheio (L-2546): entra o que cabe, e a história só diz «levou para» quando entrou;
//  o26 a estrada (L-2547): a caravana de prata cercada em terra inimiga perde a carga como a de joias.
const fs = require('fs'), path = require('path');
const M = require('./nodemundo.js');
const G = M.load({ qa: true, extra: ['js/space.js', 'qa/origem-inv.js'] });
const ONLY = process.env.ONLY ? process.env.ONLY.split(',') : null;
const on = k => !ONLY || ONLY.includes(k);
const fails = [];
const ok = (name, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | origem ${name} | ${info}`); if (!c) fails.push(name.split(' ')[0]); };
const D = G.Depot, E = G.Eco, O = G.Origem, V = G.Village, W = G.W, T = G.T, Of = G.Oficio, A = G.Act;
const god = f => { G.inSim++; try { return f(); } finally { G.inSim--; } };
const byId = (a, b) => a.id - b.id;
let S = null;
const open = () => { S = M.pronto('cidade'); M.viver(1); return S; };
const people = f => [...S.villagers.values()].filter(f).sort(byId);
const grown = v => v.age >= 18 && v.age < 55 && !v.captive && !v.jail && !v.aboard && !v.ug && !v.held && !v.air;
const facs = () => [...S.factions.values()].filter(f => f.alive !== false && G.Fac.pop(f.id) > 0).sort(byId);
const capOf = f => G.Fac.capitalOf(f.id);
const parts = (ref, k) => O.parts(ref, k);
const lastN = () => { const L = D.ledger(); return L.length ? L[L.length - 1][0] : 0; };
const lines = (n0, f) => D.ledger().filter(e => e[0] > n0 && (!f || f(e)));
const teach = (f, t) => god(() => { if (!f.tech.known[t]) G.Civ.learn(f, t, 'divina'); });
const give = (ref, k, n, of, code) => god(() => D.make(ref, k, n, { code: code || 'teste', part: true, of }));
const clear = (ref, k) => god(() => { const n = D.get(ref, k); if (n > 1e-6) D.use(ref, k, n, { code: 'teste', mine: true }); });
const errs = () => { const e = M.erros(); return Object.keys(e.mod).length || e.console.length ? `erros: ${JSON.stringify(e.mod)} ${e.console.slice(0, 3).join(' | ')}` : ''; };
const viol = sys => QA.check().filter(q => q.sev <= 2 && (!sys || q.sys === sys)).map(q => `[S${q.sev}] ${q.sys}: ${q.msg}`);
// (a building of a type in a town, built by the proof's hand where the planner would put it — or the one already there)
function building(set, type) {
  const b0 = E.byType(set.id, type)[0]; if (b0) return b0;
  const pos = V.findSite(set, type); if (!pos) return null;
  return god(() => V.addBuilding(type, pos[0], pos[1], set.id, true));
}
// (a tavern of the world — of a people, if asked —, its work finished by the proof's hand when the world has it still in work)
function tavern(f) {
  const L = [...S.buildings.values()].filter(b => b.type === 'taverna' && (!f || V.facOfSet(b.set) === f.id)).sort(byId);
  // (a people with none — the ready world made again may have its first tavern still to come: the god's hand founds one in its
  // capital, as the people knows how to raise it, T-1627)
  if (!L.length && f && capOf(f)) { const t = god(() => V.handFound(capOf(f), 'taverna', G.Escala.n0('taverna'), { built: true, R: 40 })); if (t) L.push(t); }
  const b = L.find(x => x.built) || L[0]; if (!b) return null;
  if (!b.built) god(() => V.completeBuilding(b));
  return b.built ? b : null;
}
// (a warrior of a people, as a copy: the kit reads it, never writes)
const warrior = f => { const o = people(x => x.set === capOf(f).id && grown(x))[0]; return o ? Object.assign({}, o, { role: 'guerreiro', unit: null, arm: null, act: '', carry: null, elite: null, gear: null }) : null; };
const kindOf = k => (k ? G.Itens.parse(k)[0] : null);
const matOf = k => (k ? G.Itens.def(k).mat : null);

// ================================================================ o1 the deposits
if (on('o1')) {
  // (a save from before the deposits of the bronze — the old save of the proofs, read only: the ready worlds are made again with
  // them in, T-1499 —: the load gives it the ones it lacks, and its iron and gold stay where they were)
  const raw = JSON.parse(fs.readFileSync(path.join(__dirname, 'oldsave_7.json'), 'utf8'));
  const bad = []; if (raw.oresV || (raw.ores || []).some(o => o.kind === 'cobre' || o.kind === 'estanho')) bad.push('o save antigo já tem as jazidas do bronze');
  M.abrir(JSON.parse(JSON.stringify(raw))); S = G.S; M.viver(1);
  const by = k => S.ores.filter(o => o.kind === k);
  const cu = by('cobre'), sn = by('estanho');
  if (S.oresV !== 3 || !by('prata').length) bad.push('a versão das jazidas ' + S.oresV + ', a prata ' + by('prata').length); // (3: the silver of the peoples' money, D-1171 — where it lies, moeda-povo d1)
  if (cu.length < 4 || sn.length < 2 || sn.length >= cu.length) bad.push(`cobre ${cu.length}, estanho ${sn.length}`);
  const N = G.N; const river = (x, y) => { for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) if (W.inb(x + dx, y + dy) && S.type[(y + dy) * N + x + dx] === T.RIVER) return true; return false; };
  for (const o of cu) { const i = o.y * N + o.x; if (!(S.type[i] === T.ROCKY || W.tileH(i) > G.SEA + 2.0)) bad.push(`cobre fora das colinas em ${o.x},${o.y}`); }
  for (const o of sn) { const i = o.y * N + o.x; if (!((S.type[i] === T.ROCKY && W.tileH(i) > G.SEA + 3.0) || river(o.x, o.y))) bad.push(`estanho fora do granito e do rio em ${o.x},${o.y}`); }
  const old = (raw.ores || []).map(o => o.kind + o.x + ',' + o.y + ':' + o.id).join(';'); const now = S.ores.filter(o => o.kind === 'ferro' || o.kind === 'ouro').map(o => o.kind + o.x + ',' + o.y + ':' + o.id).join(';');
  if (old !== now) bad.push('o ferro e o ouro do save mudaram');
  // (the same seed, the same deposits; and a save of the world carries them as they are)
  const a = M.novo({ seed: 7, type: 'ilha', size: 64, tribes: 2 }); M.viver(0.2); const k1 = JSON.stringify(a.ores.map(o => [o.kind, o.x, o.y, o.max]));
  const b = M.novo({ seed: 7, type: 'ilha', size: 64, tribes: 2 }); M.viver(0.2); const k2 = JSON.stringify(b.ores.map(o => [o.kind, o.x, o.y, o.max]));
  if (k1 !== k2) bad.push('a mesma semente, outras jazidas');
  M.salvarCarregar(); const k3 = JSON.stringify(G.S.ores.map(o => [o.kind, o.x, o.y, o.max])); if (k3 !== k2 || G.S.oresV !== 3) bad.push('o save mudou as jazidas');
  const kinds = {}; for (const o of G.S.ores) kinds[o.kind] = (kinds[o.kind] || 0) + 1;
  ok('o1 as jazidas: o cobre das colinas, o estanho raro, onde a pedra os põe', !bad.length && !errs(), `o save antigo das provas (de antes das jazidas): ${cu.length} de cobre, ${sn.length} de estanho, o ferro e o ouro onde estavam; mundo novo (ilha 64): ${JSON.stringify(kinds)}, iguais na mesma semente e depois do save${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
}

// ================================================================ o2 the mine
if (on('o2')) {
  open(); const bad = [];
  const f = facs().find(q => !q.tech.known.bronze) || facs()[0]; const set = capOf(f);
  const oWant = { cobre: E.oreWanted(f.id, 'cobre'), ferro: E.oreWanted(f.id, 'ferro'), ouro: E.oreWanted(f.id, 'ouro') };
  if (oWant.cobre || oWant.ferro || !oWant.ouro) bad.push('o planejador sem o bronze: ' + JSON.stringify(oWant));
  teach(f, 'bronze'); if (!E.oreWanted(f.id, 'cobre') || !E.oreWanted(f.id, 'estanho') || E.oreWanted(f.id, 'ferro')) bad.push('o planejador com o bronze');
  // (and only while the people needs it: a store of copper that nothing uses up opens no new mine, and asks no miner of the open
  // ones; the bread first)
  const cu0 = f.stock.cobre || 0; const enough0 = E.oreEnough(f, 'cobre'); give('f:' + f.id, 'cobre', 70, null, 'mina'); const enough1 = E.oreEnough(f, 'cobre'), busy1 = !E.oreEnough(f, 'cobre', 2);
  if (enough0 || !enough1 || busy1) bad.push(`a necessidade: com ${cu0} de cobre ${enough0}, com ${f.stock.cobre} ${enough1}, os mineiros ficam ${busy1}`);
  clear('f:' + f.id, 'cobre');
  // (a mine on the nearest copper, built by the proof's hand, and a miner of the town in it)
  const dep = S.ores.filter(o => o.kind === 'cobre' && !E.oreTaken(o)).sort((p, q) => G.dist(p.x, p.y, set.cx, set.cy) - G.dist(q.x, q.y, set.cx, set.cy))[0];
  let mine = null; if (dep && !S.occ[dep.y * G.N + dep.x]) mine = god(() => { const m = V.addBuilding('mina', dep.x, dep.y, set.id, true); E.onPlaced(m); return m; });
  const v = people(x => x.set === set.id && grown(x) && !x.carry)[0];
  const had0 = O.had(f.id, 'cobre'); let got = null, n0 = 0;
  if (mine && v) {
    n0 = lastN(); const cu0 = f.stock.cobre || 0;
    god(() => { v.role = 'mineiro'; v.job = mine.id; v.x = mine.x + 0.5; v.y = mine.y + 1.5; v.inside = 0; v.sleeping = false; v.hunger = 0; v.energy = 100; G.Vg.setTask(v, { type: 'minejob', id: mine.id, pri: 3 }); });
    for (let k = 0; k < 1800 && !got; k++) { M.viver(0.1); got = lines(n0, e => e[3] === '@mundo' && e[5] === 'cobre' && e[8] === 'mina')[0] || null; if (v.role !== 'mineiro') god(() => { v.role = 'mineiro'; v.job = mine.id; }); }
    if (!got) bad.push('nenhum cobre saiu da mina'); else if (!O.had(f.id, 'cobre')) bad.push('o povo não teve cobre');
    void cu0;
  } else bad.push('sem mina ou sem mineiro');
  const minerio = lines(n0, e => e[3] === '@mundo' && e[5] === 'minerio' && e[8] === 'mina').length;
  if (minerio) bad.push('a mina de cobre deu minério de ferro');
  ok('o2 a mina é a mesma, o veio diz o que ela tira; o planejador abre a mina do que o povo precisa', !bad.length && !errs(), `${f.name}: sem o bronze o planejador quer ${JSON.stringify(oWant)}; com ele, cobre e estanho; a mina de cobre em ${dep ? dep.x + ',' + dep.y : '?'}: ${got ? `${got[6]} de cobre nas mãos de ${v.name} (no livro, «mina»)` : 'nada'}; teve cobre: ${had0 ? 'antes' : 'não'} → ${O.had(f.id, 'cobre') ? 'sim' : 'não'}${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
}

// ================================================================ o3, o4, o10: the forge, the people with no metal, the save in the middle
let forgeCtx = null;
function forgeWorld() {
  open();
  const f = facs().find(q => !O.had(q.id, 'bronze') && !O.had(q.id, 'cobre')) || facs()[0]; const set = capOf(f);
  teach(f, 'bronze'); const b = building(set, 'forja');
  // (a hand with no duty of the people — never who governs, the nobles, the priests, the warriors, the chosen: the oracle, the council
  // and the assembly call them from the forge for days, T-1628 —; a smith of the town if there is one)
  const free = x => x.set === set.id && grown(x) && !x.carry && x.id !== f.leader && !x.chosen && !x.prophet && x.grp !== 'nobreza' && x.grp !== 'sacerdotes' && x.grp !== 'militares';
  const v = people(x => free(x) && x.role === 'ferreiro')[0] || people(free)[0];
  if (b && v) god(() => { v.role = 'ferreiro'; v.job = b.id; v.hunger = 0; v.energy = 100; v.sleeping = false; });
  give('f:' + f.id, 'wood', 30, null, 'teste');
  return { f, set, b, v };
}
const keepSmith = c => god(() => { const v = c.v; if (v && G.S.villagers.has(v.id)) { v.role = 'ferreiro'; v.job = c.b.id; v.hunger = Math.min(v.hunger, 30); v.energy = Math.max(v.energy, 60); if (v.sleeping) v.sleeping = false; } });
if (on('o3') || on('o4') || on('o10')) {
  const c = forgeCtx = forgeWorld(); const { f, b } = c; const bad = []; const said = [];
  const fr = 'f:' + f.id; const pick = () => Of.trade(b).pick(b, f);
  // (o4 before: a people of the bronze that never had the metal draws its warriors in stone and wood)
  const w0 = warrior(f); const k0 = w0 ? G.Inv.kit(w0) : null;
  clear(fr, 'cobre'); clear(fr, 'estanho');
  const p0 = pick();
  give(fr, 'cobre', 12, null, 'mina'); const p1 = pick();
  give(fr, 'estanho', 2, null, 'mina'); const p2 = pick();
  if (p0 || p1 || !p2 || !/\.bronze$/.test(p2)) bad.push(`a escolha: sem metal ${p0}, só cobre ${p1}, cobre e estanho ${p2}`);
  said.push(`sem metal: ${p0 || 'nada'}; só cobre: ${p1 || 'nada'}; com estanho: ${p2}`);
  // (a batch of bronze, lived by the smith of the town)
  let n0 = lastN(); const isLiga = e => e[3] === fr && e[4] === '@uso' && e[5] === 'estanho' && e[8] === 'liga', isMade = e => e[3] === '@mundo' && (e[5] === 'armas' || e[5] === 'ferramentas') && e[8] === 'fornada'; const was = [[], []]; const a0 = (parts(fr, 'armas').bronze || 0) + (parts('b:' + b.id, 'armas').bronze || 0) + (parts(fr, 'ferramentas').bronze || 0) + (parts('b:' + b.id, 'ferramentas').bronze || 0);
  const op = god(() => Of.start(b, p2, c.v)); if (!op) bad.push('a fornada não começou');
  c.op = op; let half = false;
  for (let k = 0; k < 9000 && op && A.live(op); k++) {
    M.viver(0.1); if (k % 20 === 0) keepSmith(c);
    // (o10: the save in the middle — the batch past its alloy, before its end)
    if (on('o10') && !half && op && A.live(op) && op.data.liga > 0 && op.data.feitos > 0) {
      half = true; const c0 = JSON.stringify((QA.canonMore.find(x => x[0] === 'origem') || [0, () => 0])[1]());
      const o0 = JSON.stringify(G.S.orig.p), h0 = JSON.stringify(G.S.orig.had); const d0 = JSON.stringify(op.data);
      was[0] = lines(n0, isLiga); was[1] = lines(n0, isMade); M.salvarCarregar(); S = G.S; n0 = lastN(); // (the save keeps the ledger's last lines only: what came before it, counted before it)
      c.f = G.Fac.get(f.id); c.b = S.buildings.get(b.id); c.v = S.villagers.get(c.v.id);
      const op2 = A.get(op.id); const c1 = JSON.stringify((QA.canonMore.find(x => x[0] === 'origem') || [0, () => 0])[1]());
      const same = c0 === c1 && o0 === JSON.stringify(G.S.orig.p) && h0 === JSON.stringify(G.S.orig.had) && !!op2 && d0 === JSON.stringify(op2.data);
      c.saved = same ? 'a divisão, o que cada povo teve e a fornada voltaram iguais' : 'MUDOU no save';
      if (!same) c.saveBad = true;
      c.op = op2;
      if (op2) for (let j = 0; j < 9000 && A.live(op2); j++) { M.viver(0.1); if (j % 20 === 0) keepSmith(c); }
      break;
    }
  }
  const opEnd = c.op;
  const liga = was[0].concat(lines(n0, isLiga));
  const made = was[1].concat(lines(n0, isMade));
  const a1 = (parts(fr, 'armas').bronze || 0) + (parts('b:' + c.b.id, 'armas').bronze || 0) + (parts(fr, 'ferramentas').bronze || 0) + (parts('b:' + c.b.id, 'ferramentas').bronze || 0);
  if (!opEnd || A.live(opEnd) || opEnd.st !== 'ok') bad.push(`a fornada: ${opEnd ? opEnd.st : 'sumiu'}`);
  if (liga.length !== 1) bad.push(`o estanho no cadinho: ${liga.length} linha(s) «liga»`);
  if (!made.length || !(a1 - a0 > 0.5)) bad.push(`as coisas de bronze: ${made.length} linhas, bronze ${a0} → ${a1}`);
  if (!O.had(f.id, 'bronze')) bad.push('o povo não teve bronze');
  const inv = viol('origem'); if (inv.length) bad.push(inv.slice(0, 2).join(' | '));
  if (on('o3')) ok('o3 a forja parada sem metal; com cobre e estanho, bronze — o estanho pelo livro, as armas de bronze', !bad.length && !errs(), `${f.name}: ${said.join('; ')}; a fornada ${opEnd ? opEnd.st : '?'} (${made.length} linhas «fornada», ${liga.length} de «liga»), bronze nas partes ${a0} → ${Math.round(a1 * 100) / 100}; teve bronze: ${O.had(f.id, 'bronze') ? 'sim' : 'não'}${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
  if (on('o10')) ok('o10 o save no meio: a divisão, o que cada povo teve e a fornada de bronze voltam iguais, e a fornada acaba', !!c.saved && !c.saveBad && opEnd && opEnd.st === 'ok' && !errs(), `${c.saved || 'nenhum save no meio (a fornada acabou antes?)'}; a fornada ${opEnd ? opEnd.st : '?'} ${errs()}`);
  if (on('o4')) {
    const bad4 = []; const w1 = warrior(c.f); const k1 = w1 ? G.Inv.kit(w1) : null;
    if (!k0 || !k1) bad4.push('nenhum guerreiro');
    else {
      for (const s of G.Inv.SLOTS) { const x = k0[s]; if (x && (matOf(x) === 'bronze' || matOf(x) === 'ferro')) bad4.push(`antes: ${x} sem nunca ter tido o metal`); }
      if (!O.had(f.id, 'couro') && k0.cabeca) bad4.push(`antes: um elmo (${k0.cabeca}) sem couro nem bronze`);
      const metal = G.Inv.SLOTS.some(s => k1[s] && matOf(k1[s]) === 'bronze');
      if (!metal) bad4.push(`depois do bronze: ${JSON.stringify(k1)}`);
    }
    // (and the store gives what its division has: a spear of bronze, of the bronze that was forged)
    const st = G.Inv.offer(c.v, 'lanca'); const ax = G.Inv.offer(c.v, 'machado');
    if (st.k && st.can && matOf(st.k) !== 'bronze' && (parts(fr, 'armas').bronze || 0) >= 1) bad4.push('o armazém dá ' + st.k);
    ok('o4 o povo do bronze sem cobre e estanho: lança de pedra, escudo de madeira; com o bronze forjado, bronze', !bad4.length && !errs(), `${f.name}: antes ${k0 ? `${k0.mao} + ${k0.outra} + ${k0.cabeca}` : '?'}; depois ${k1 ? `${k1.mao} + ${k1.outra} + ${k1.cabeca}` : '?'}; o armazém daria ${st.k} (${st.can ? 'tem' : st.why}), ${ax.k} (${ax.can ? 'tem' : ax.why})${bad4.length ? ' — FALHOU: ' + bad4.join(' | ') : ''} ${errs()}`);
  }
}

// ================================================================ o5 the leather
if (on('o5')) {
  open(); const bad = [];
  const f = facs().find(q => !O.had(q.id, 'couro')) || null;
  let info = '';
  if (!f) {
    // (every people of the world has had hides: one of them, its had of leather taken away by the proof's hand, to see the rule)
    const g = facs()[0]; god(() => { delete G.S.orig.had[g.id].couro; }); clear('f:' + g.id, 'couro'); info = '(o couro de ' + g.name + ' tirado pela mão da prova) ';
  }
  const ff = f || facs()[0]; const w = warrior(ff);
  const before = w ? G.Inv.made('elmo', w) : 'x'; const cb = w ? G.Inv.made('couraca', w) : 'x';
  // (and the knucklebones of the tavern's game are the carcass's bone: none where no beast was ever slaughtered, hunted nor offered —
  // P7, D-805)
  const osB = w && !O.had(ff.id, 'osso') ? G.Inv.made('ossinhos', w) : null; if (osB) bad.push('ossinhos sem osso: ' + osB);
  if (before && matOf(before) === 'couro') bad.push('elmo de couro sem couro: ' + before);
  if (cb && matOf(cb) === 'couro') bad.push('couraça de couro sem couro: ' + cb);
  // (a hide comes from a hunt: the door of the hunt's spoils — G.Village.addStock, as Riches.unload does)
  god(() => V.addStock('couro', 2, ff.id));
  const after = w ? G.Inv.made('elmo', w) : null; const osA = w ? G.Inv.made('ossinhos', w) : null;
  if (!after || (!O.had(ff.id, 'bronze') && matOf(after) !== 'couro')) bad.push('depois do couro: ' + after);
  if (w && osA !== 'ossinhos') bad.push('depois do couro, os ossinhos: ' + osA);
  // (the meat of a slaughter gives the bone too: another people with no hide nor bone, a beast slaughtered into its store)
  const f2 = facs().find(q => q !== ff && !O.had(q.id, 'couro') && !O.had(q.id, 'osso')); let os2 = '';
  if (f2) { god(() => D.make('f:' + f2.id, 'food', 1, { code: 'abate' })); os2 = `; ${f2.name}, depois de um abate: osso ${O.had(f2.id, 'osso') ? 'tido' : 'NÃO TIDO'}`; if (!O.had(f2.id, 'osso')) bad.push('o abate sem o osso'); }
  ok('o5 o couro só de quem caça ou abate: sem couro, nem elmo nem couraça de couro — nem ossinhos sem osso', !bad.length && !errs(), `${info}${ff.name}: antes elmo ${before || 'nenhum'}, couraça ${cb || 'nenhuma'}, ossinhos ${osB || 'nenhum'}; com o couro da caça: elmo ${after}, ossinhos ${osA || 'nenhum'}${os2}${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
}

// ================================================================ o6, o7, o8: the beer, the fishing village, the dish
if (on('o6') || on('o8')) {
  open();
  // (the tavern chosen by the situation the case needs, not by a people's name — the ready worlds are made again, T-1499 —: a
  // people whose vat brews the beer now (its drink, or the beer that stands in for a first drink it does not have), and a shelf
  // that holds a round of fish and the vat's grain beside it)
  const beerOf = q => { const d = G.Tavern.DRINK[q.civ] || G.Tavern.DRINK.classico; return d.k === 'cerveja' || (d.alt === 'cerveja' && (q.stock[d.k] || 0) < 2); };
  const tv = (() => { for (const q of facs()) { if (!beerOf(q)) continue; const b = tavern(q); if (!b) continue; clear('b:' + b.id, 'food'); if (D.room('b:' + b.id, 'food') >= 8) return b; } return null; })();
  const f = tv ? G.Fac.get(V.facOfSet(tv.set)) : null; const ref = tv ? 'b:' + tv.id : null;
  if (!tv || !f) { if (on('o6')) ok('o6 a cerveja', false, 'nenhuma taverna de um povo da cerveja com lugar na prateleira'); }
  else {
    const R = Of.trade(tv); const cereal = O.CEREAL; const room = D.room(ref, 'food'), nf = Math.max(1, Math.min(6, room - 6)), n = Math.min(6, room - nf - 2); // (the fish, the vat's grain — four at least — and the room the batch asks for its input, as the shelf holds)
    // (the shelf with fish only: the vat does not begin; the town fed enough not to hold the vat back)
    give('f:' + f.id, 'food', 200, 'trigo'); clear(ref, 'food'); give(ref, 'food', nf, 'peixe');
    for (const op of Of.batches(tv)) god(() => Of.cut(op, 'prova'));
    const p0 = R.pick(tv, f); const dish0 = G.Taverna.dish(tv);
    give(ref, 'food', n, 'cevada'); const p1 = R.pick(tv, f); const dish1 = G.Taverna.dish(tv);
    if (on('o8')) {
      clear(ref, 'food'); give(ref, 'food', 4, 'cevada'); const dish2 = G.Taverna.dish(tv);
      const bad8 = []; if (dish0 !== 'um prato de peixe') bad8.push('com peixe: ' + dish0); if (/peixe/.test(dish2)) bad8.push('sem peixe: ' + dish2);
      ok('o8 o prato de peixe só onde há peixe', !bad8.length, `com peixe na prateleira: «${dish0}»; só com cevada: «${dish2}»${bad8.length ? ' — FALHOU: ' + bad8.join(' | ') : ''}`);
      clear(ref, 'food'); give(ref, 'food', nf, 'peixe'); give(ref, 'food', n, 'cevada');
    }
    if (on('o6')) {
      const bad = [];
      if (p0) bad.push('a cuba começou com peixe: ' + p0); if (p1 !== 'cerveja' && p1 !== 'pulque') bad.push('com cevada: ' + p1);
      // (the batch: the soaking takes the grain of the shelf, never the fish)
      const fish0 = O.amount(ref, 'food', 'peixe'), grain0 = O.amount(ref, 'food', cereal);
      const op = p1 ? god(() => Of.start(tv, p1, null)) : null; let used = 0, at = '', why = '';
      if (op) {
        const k = G.Taverna.keeperOf(tv) || people(x => x.set === tv.set && grown(x))[0];
        for (let i = 0; i < 400 && A.live(op) && op.data.s < 2; i++) { M.viver(0.1); const s = Of.stage(op); at = s ? s.id : at; if (s && s.kind === 'mao' && k) { const r = god(() => Of.unit(op, k)); if (r.ok) used++; else why = r.why || why; } }
      }
      const fish1 = O.amount(ref, 'food', 'peixe'), grain1 = O.amount(ref, 'food', cereal);
      if (!op || !used || !(grain0 - grain1 > 0.5) || Math.abs(fish1 - fish0) > 1e-6) bad.push(`a fornada: ${used} unidade(s) (na etapa «${at}»${why ? ', ' + why : ''}; ${op ? op.st : 'não começou'}), cereal ${grain0} → ${grain1}, peixe ${fish0} → ${fish1}`);
      ok('o6 a cerveja só de cereal: com peixe a cuba não começa; com cevada começa e gasta a cevada, o peixe fica', !bad.length && !errs(), `${f.name}: só peixe → ${p0 || 'nada'}; com cevada → ${p1}; a cuba gastou cereal ${Math.round(grain0 * 100) / 100} → ${Math.round(grain1 * 100) / 100}, o peixe ${fish0} → ${fish1}${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
    }
  }
}
if (on('o7')) {
  open(); const bad = [];
  const tv = tavern();
  const f = tv ? G.Fac.get(V.facOfSet(tv.set)) : null; const ref = tv ? 'b:' + tv.id : null; const fr = f ? 'f:' + f.id : null;
  if (!tv) ok('o7 a vila de pescadores', false, 'nenhuma taverna');
  else {
    // (a people that only fishes: its store all fish — the fields of its towns gone —, the food of its houses, shelves and hands gone,
    // its tavern's shelf empty. What still reaches it comes by its doors of trade — the quay where a ship unloads, a cart from another
    // people (T-1628) —: barley had, bought, and a tavern that buys it may brew it. So the claim: no grain from nothing — the tavern's
    // grain no more than the food that came in by trade, and no beer before any came)
    for (const b of [...S.buildings.values()]) if (b.type === 'farm' && V.facOfSet(b.set) === f.id) god(() => V.removeBuilding(b));
    for (const b of S.buildings.values()) if (V.facOfSet(b.set) === f.id) { clear('b:' + b.id, 'food'); clear('h:' + b.id, 'food'); }
    for (const p of S.villagers.values()) if (G.Fac.ofV(p) === f) clear('v:' + p.id, 'food');
    clear(fr, 'food'); give(fr, 'food', 300, 'peixe', 'pesca'); clear(ref, 'food'); for (const op of Of.batches(tv)) god(() => Of.cut(op, 'prova'));
    const mine = r => { const [t, id] = r.split(':'); if (t === 'f') return +id === f.id; if (t === 'v') { const p = S.villagers.get(+id); return !!p && G.Fac.ofV(p) === f; } if (t === 'b' || t === 'h') { const b = S.buildings.get(+id); return !!b && V.facOfSet(b.set) === f.id; } return false; };
    const n00 = lastN(); const tradedNow = () => lines(n00, e => e[5] === 'food' && /^(q|c):/.test(e[3]) && mine(e[4])).reduce((a, e) => a + e[6], 0);
    const k = G.Taverna.keeperOf(tv); let brewed = 0, bought = 0, early = 0;
    for (let i = 0; i < 3000; i++) { M.viver(0.1); if (Of.batches(tv).some(op => Of.rx(op) && Of.rx(op).k === 'cerveja')) { brewed++; if (!(tradedNow() > 0)) early++; } }
    const shelf = parts(ref, 'food'); bought = Object.values(shelf).reduce((a, b) => a + b, 0); const traded = tradedNow(), grain = O.amount(ref, 'food', O.CEREAL);
    if (early) bad.push('a cuba começou sem grão nenhum de fora');
    if (grain > traded + 0.01) bad.push(`grão na prateleira (${Math.round(grain * 100) / 100}) além do que o comércio trouxe (${Math.round(traded * 100) / 100}): ` + JSON.stringify(shelf));
    ok('o7 a vila de pescadores sem campo: nenhum grão sem fonte — o da taverna é o que o comércio trouxe', !bad.length && !errs(), `${f.name}: o armazém só de peixe; 5 minutos depois a prateleira da taverna tem ${JSON.stringify(shelf)} (${Math.round(bought)} de comida${k ? ', comprada por ' + k.name : ''}; pelo cais e pelas carroças entraram ${Math.round(traded)} de comida), cerveja na cuba: ${brewed ? 'sim, do grão comprado' : 'nenhuma'}${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
  }
}

// ================================================================ o9 the division adds up
if (on('o9')) {
  open(); const bad = [];
  const q0 = O.unknown().food || 0; const n = Math.round(2 * G.DAY_LEN / 0.1);
  for (let k = 0; k < n; k++) M.viver(0.1);
  M.viver(1.1); // (the second's look: every store's parts made to add up)
  for (const f of facs()) for (const k of ['food', 'armas', 'ferramentas']) { const p = parts('f:' + f.id, k); let s = 0; for (const t in p) s += p[t]; if (Math.abs(s - (f.stock[k] || 0)) > 0.01) bad.push(`${f.name} ${k}: ${s} ≠ ${f.stock[k]}`); }
  const why = O.unknownWhy(); const q1 = O.unknown().food || 0;
  const inv = viol('origem'); if (inv.length) bad.push(inv.slice(0, 3).join(' | '));
  ok('o9 a divisão soma a contagem em cada armazém, dois dias vividos; o verificador limpo', !bad.length && !errs(), `comida de origem desconhecida nesses dias: ${Math.round((q1 - q0) * 100) / 100} (${JSON.stringify(why)})${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
}

// ================================================================ o11 the old save
if (on('o11')) {
  const file = path.join(__dirname, 'oldsave_7.json'); let threw = null;
  try { M.abrir(JSON.parse(fs.readFileSync(file, 'utf8'))); M.viver(2); } catch (e) { threw = e.message; }
  S = G.S; const bad = [];
  if (!threw) {
    if (S.oresV !== 2 || !S.ores.some(o => o.kind === 'cobre')) bad.push('sem as jazidas novas');
    if (!(S.orig && S.orig.old > 0)) bad.push('a divisão não nasceu do palpite');
    for (const f of facs()) { const p = parts('f:' + f.id, 'food'); let s = 0; for (const t in p) s += p[t]; if (Math.abs(s - (f.stock.food || 0)) > 0.01) bad.push(`${f.name}: ${s} ≠ ${f.stock.food}`); }
    M.saltar(1); const inv = viol('origem'); if (inv.length) bad.push(inv.slice(0, 2).join(' | '));
  }
  ok('o11 o save antigo abre, ganha as jazidas novas e a divisão pelo palpite honesto', !threw && !bad.length && !errs(), threw ? 'ERRO: ' + threw : `${path.basename(file)}: dia ${S.day}, ${S.ores.filter(o => o.kind === 'cobre').length} de cobre, ${S.ores.filter(o => o.kind === 'estanho').length} de estanho; partes do primeiro povo ${JSON.stringify(parts('f:' + facs()[0].id, 'food'))}${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
}

// ================================================================ o12 the god's hand on a deposit
if (on('o12')) {
  open(); const bad = [];
  const f = facs()[0]; const set = capOf(f);
  const dep = S.ores.filter(o => !E.oreTaken(o) && !S.occ[o.y * G.N + o.x]).sort((p, q) => G.dist(p.x, p.y, set.cx, set.cy) - G.dist(q.x, q.y, set.cx, set.cy))[0];
  const mine = dep ? god(() => { const m = V.addBuilding('mina', dep.x, dep.y, set.id, true); E.onPlaced(m); return m; }) : null;
  const taken0 = dep && E.oreTaken(dep);
  if (mine) god(() => V.damageBuilding(mine, 99999, 'meteor'));
  M.viver(1);
  const taken1 = dep && E.oreTaken(dep);
  if (!taken0 || taken1) bad.push(`a jazida: com a mina ${taken0}, depois do meteoro ${taken1}`);
  ok('o12 a mão do deus derruba a mina, e a jazida fica livre para outra mina', !bad.length && !errs(), `${dep ? dep.kind + ' em ' + dep.x + ',' + dep.y : '?'}: com a mina, tomada ${taken0}; o meteoro a derrubou (${mine && S.buildings.get(mine.id) ? S.buildings.get(mine.id).type : 'sumiu'}), tomada ${taken1}; resta ${dep ? dep.amt : '?'} de ${dep ? dep.max : '?'}${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
}

// ================================================================ o13 a people that ends
if (on('o13')) {
  open(); const bad = [];
  const f = facs()[facs().length - 1]; const fr = 'f:' + f.id;
  give(fr, 'armas', 2, 'bronze');
  for (const v of people(x => G.Fac.idOfV(x) === f.id)) god(() => V.kill(v, 'sick'));
  M.viver(3);
  const q0 = Object.assign({}, O.unknown());
  for (let k = 0; k < Math.round(1.2 * G.DAY_LEN / 0.1); k++) M.viver(0.1);
  const q1 = O.unknown();
  if ((q1.armas || 0) > (q0.armas || 0) + 1e-6 || (q1.ferramentas || 0) > (q0.ferramentas || 0) + 1e-6) bad.push('armas de origem desconhecida depois do fim');
  const inv = viol('origem'); if (inv.length) bad.push(inv.slice(0, 2).join(' | '));
  ok('o13 o povo que acaba: as suas partes e o que ele teve não dão erro', !bad.length && !errs(), `${f.name}: ${G.Fac.pop(f.id)} pessoas depois; partes no armazém ${JSON.stringify(O.parts(fr, 'armas'))}; o verificador ${inv.length ? 'acusa' : 'limpo'}${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
}

// ================================================================ o14 the pulque
if (on('o14')) {
  open(); const bad = [];
  const f = facs().find(q => q.civ === 'asteca'); const tv = f ? tavern(f) : null;
  let p = null;
  if (!f || !tv) bad.push('nenhum povo do pulque com taverna');
  else { give('f:' + f.id, 'food', 200, 'milho'); clear('b:' + tv.id, 'food'); give('b:' + tv.id, 'food', 6, 'milho'); for (const op of Of.batches(tv)) god(() => Of.cut(op, 'prova')); p = Of.trade(tv).pick(tv, f); if (p !== 'cerveja') bad.push('a cuba asteca escolhe ' + p); }
  ok('o14 sem o maguey, o povo do pulque faz a cerveja do seu milho', !bad.length && !errs(), `${f ? f.name : '?'}: a cuba escolhe ${p} (o pulque pede o aguamiel do maguey, que o mundo ainda não planta)${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
}

// ================================================================ o15 the salting
// (a salting yard built by the proof's hand in the capital of the first people, and a hand of the town made its salter — held
// while the case lasts, as the repartidor would give it back: T-850 —; the day's work of the yard asked straight, as the day asks it)
if (on('o15')) {
  open(); const bad = [], say = [];
  const f = facs()[0], set = f && capOf(f);
  const sg = set ? building(set, 'salga') : null; if (sg && !sg.built) god(() => V.completeBuilding(sg));
  // (one with the hands free and no merchant — the caravan takes a merchant from any work of the day, with the goods in his arms)
  const v = sg && sg.built ? people(x => x.set === set.id && grown(x) && !x.carry && !x.merchant && x.role !== 'mercador' && !(S.avatar && S.avatar.id === x.id))[0] : null;
  if (!v) bad.push('nenhuma salga ou ninguém para salgar');
  else {
    const ref = 'b:' + sg.id, fr = 'f:' + f.id, H = G.Vg.H;
    const hold = () => { v.role = 'salgador'; v.job = sg.id; v.hunger = 0; v.energy = 100; v.sleeping = false; };
    const ask = () => { hold(); G.Vg.endTask(v); return G.Eco.jobTask(v, H); };
    // (the work given again when another errand of the world takes the hand away — a cave, a caravan —, until it is done or the time is up)
    const run = (t0, secs, done) => { const give1 = () => { hold(); G.Vg.endTask(v); god(() => H.setTask(v, Object.assign({}, t0))); }; give1();
      for (let i = 0; i < secs * 10 && !(done && done()); i++) { if (!v.task || v.task.type !== t0.type || v.task.do !== t0.do) { if (t0.type === 'fetch' && v.carry) break; give1(); } hold(); M.viver(0.1); } };
    if (G.isNight() || S.time > 0.6) S.time = 0.3;
    const out = () => (D.get(ref, 'carne_seca') || 0) + (D.get(ref, 'bacalhau') || 0);
    // (1. the grain only — the store all wheat, the shelf with salt and wheat —: no fetch of the grain, no salting; the salting
    // forced by the hand, nothing salted: the grain stays)
    clear(fr, 'food'); give(fr, 'food', 200, 'trigo'); clear(ref, 'food'); give(ref, 'sal', 2); give(ref, 'food', 8, 'trigo');
    const t1 = ask(); const o0 = out(); run({ type: 'estate', id: sg.id, do: 'salt', pri: 1 }, 20);
    if (t1 && (t1.do === 'salt' || (t1.type === 'fetch' && t1.k === 'food'))) bad.push('com só grão o dia da salga pede ' + JSON.stringify(t1).slice(0, 80));
    if (out() > o0 || O.amount(ref, 'food', 'trigo') < 8 - 1e-6) bad.push(`a salga forçada com só grão: ${out() - o0} salgado, o trigo ${O.amount(ref, 'food', 'trigo')}`);
    say.push(`só grão: ${t1 ? t1.type + (t1.k ? ' ' + t1.k : '') : 'nenhum afazer'}, nada salgado`);
    // (2. fish in the store: the fetch takes the fish, not the wheat; 3. fish on the shelf: salted fish; 4. meat: dried meat)
    give(fr, 'food', 20, 'peixe', 'pesca'); const t2 = ask();
    if (v.carry) bad.push('as mãos de ' + v.name + ' com ' + JSON.stringify(v.carry));
    if (!t2 || t2.type !== 'fetch' || t2.k !== 'food' || !t2.of) bad.push('com peixe no armazém o dia da salga pede ' + JSON.stringify(t2 || null).slice(0, 80));
    else { const w0 = O.amount(ref, 'food', 'trigo'), p0 = O.amount(ref, 'food', 'peixe'); run(t2, 60, () => O.amount(ref, 'food', 'peixe') > p0 + 0.5); const w1 = O.amount(ref, 'food', 'trigo'), p1 = O.amount(ref, 'food', 'peixe'); if (!(p1 > p0 + 0.5) || Math.abs(w1 - w0) > 1e-6) bad.push(`a busca: peixe ${p0} → ${p1}, trigo ${w0} → ${w1}`); say.push(`a busca trouxe ${Math.round((p1 - p0) * 100) / 100} de peixe e nenhum trigo`); }
    for (const [part, good] of [['peixe', 'bacalhau'], ['carne', 'carne_seca']]) {
      clear(ref, 'food'); clear(ref, 'carne_seca'); clear(ref, 'bacalhau'); give(ref, 'sal', 2); give(ref, 'food', 6, part, part === 'peixe' ? 'pesca' : 'caca'); give(ref, 'food', 6, 'trigo');
      const t = ask(); if (!t || t.do !== 'salt') { bad.push(`com ${part} na prateleira o dia da salga pede ` + JSON.stringify(t || null).slice(0, 80)); continue; }
      run(t, 40, () => (D.get(ref, good) || 0) >= 2); const got = D.get(ref, good) || 0, other = (D.get(ref, good === 'bacalhau' ? 'carne_seca' : 'bacalhau') || 0);
      if (!(got >= 2) || other > 0 || O.amount(ref, 'food', part) > 2 + 1e-6 || O.amount(ref, 'food', 'trigo') < 6 - 1e-6) bad.push(`do ${part}: ${got} de ${good}, ${other} do outro; ${part} ${O.amount(ref, 'food', part)}, trigo ${O.amount(ref, 'food', 'trigo')}`);
      say.push(`do ${part}: ${got} de ${G.Eco.name(good)} (o trigo ficou)`);
    }
  }
  ok('o15 a salga gasta carne ou peixe, nunca o grão: do peixe o bacalhau, da carne a carne-seca', !bad.length && !errs(), `${f ? f.name : '?'}: ${say.join('; ')}${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
}

// ================================================================ o16 a batch of the forge in a save from before
// (the forge of before had one recipe for each good — «armas», «ferramentas» — of the iron ore: a save of then with a batch in
// the forge opens with the batch of iron, for a people that knows the iron, and it ends making weapons of iron; for one that does
// not know the iron, the step of the world ends it — no iron forged without the art: D-441, L-1366)
if (on('o16')) {
  const bad = [], said = [];
  for (const knows of [true, false]) {
    const c = forgeWorld(); const { f, b } = c; const fr = 'f:' + f.id;
    if (!b || !c.v) { bad.push('nenhuma forja ou ferreiro'); break; }
    if (!b.built) god(() => V.completeBuilding(b));
    teach(f, 'ferro'); give(fr, 'minerio', 12, null, 'mina'); for (const op of Of.batches(b)) god(() => Of.cut(op, 'prova'));
    const op = god(() => Of.start(b, 'armas.ferro', c.v)); if (!op) { bad.push('a fornada de ferro não começou'); break; }
    for (let k = 0; k < 600 && A.live(op) && op.data.s < 1; k++) { M.viver(0.1); if (k % 20 === 0) keepSmith(c); }
    // (the save as the forge of before wrote it: the batch by the good's name alone; the people's art as the case asks)
    if (!knows) delete f.tech.known.ferro;
    const o = JSON.parse(G.Save.serialize()); const rec = (o.acts || []).find(q => q.id === op.id); if (rec) rec.data.p = 'armas';
    const ore0 = D.get('b:' + b.id, 'minerio');
    G.Save.apply(o); S = G.S; const p2 = A.get(op.id) && A.get(op.id).data.p; M.viver(knows ? 0.1 : 1.5); // (the overseer of the batches looks once a second)
    const op2 = A.get(op.id);
    if (knows) {
      const a0 = O.amount(fr, 'armas', 'ferro') + O.amount('b:' + b.id, 'armas', 'ferro');
      for (let k = 0; k < 9000 && op2 && A.live(op2); k++) { M.viver(0.1); if (k % 20 === 0) keepSmith(Object.assign({}, c, { v: S.villagers.get(c.v.id) })); }
      const a1 = O.amount(fr, 'armas', 'ferro') + O.amount('b:' + b.id, 'armas', 'ferro') + O.amount('v:' + c.v.id, 'armas', 'ferro');
      if (p2 !== 'armas.ferro' || !op2 || op2.st !== 'ok' || !(a1 > a0 + 0.5)) bad.push(`quem sabe o ferro: a fornada ${p2}, ${op2 ? op2.st : 'sumiu'}, armas de ferro ${a0} → ${a1}`);
      said.push(`quem sabe o ferro: a fornada de antes abriu como ${p2} e acabou (${op2 ? op2.st : '?'}), ${Math.round((a1 - a0) * 100) / 100} armas de ferro`);
    } else {
      const ended = op2 && !A.live(op2);
      const ore1 = D.get('b:' + b.id, 'minerio');
      if (!ended || p2 !== 'armas' || (op2.end && op2.end.why !== 'sem receita') || ore1 < ore0 - 1e-6) bad.push(`quem não sabe o ferro: a fornada ${p2}, ${op2 ? op2.st + ' ' + JSON.stringify(op2.end) : 'sumiu'}, o minério na prateleira ${ore0} → ${ore1}`);
      said.push(`quem não sabe o ferro: a fornada de antes ${ended ? 'acabou no passo do mundo (' + (op2.end && op2.end.why) + ')' : 'SEGUE'}, o minério dela na prateleira (${ore0} → ${ore1})`);
    }
  }
  ok('o16 a fornada da forja de um save de antes: de ferro para quem sabe o ferro; para quem não sabe, acaba', !bad.length && !errs(), `${said.join('; ')}${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
}

// ================================================================ the fibres (V)
const r3 = n => Math.round(n * 1000) / 1000;
const CR = G.Estates.CROPS, FIB = { flax: 'linho', cotton: 'algodao' };
const ofCiv = c => facs().find(f => f.civ === c);
// (a town's field of a fibre, ripe: founded by the proof's hand where the planner's own search puts it — its crop the town's choice, asked —
// or the one already there)
function fibreField(set, k) {
  const b0 = E.byType(set.id, 'plantacao').find(b => b.crop === k); if (b0) return b0;
  const pos = G.Estates.fibraSite(set, k, false); if (!pos) return null;
  return god(() => { const b = V.addBuilding('plantacao', pos[0], pos[1], set.id, true); b.crop = k; set._crop = null; set._fibra = null; return b; });
}
const ripe = b => { for (let i = 0; i < 40 && !b.pl; i++) M.viver(0.1); for (const p of b.pl) { p.g = 1; p.f = 2; } };
const handOf = set => people(x => x.set === set.id && grown(x) && !x.carry && !x.merchant && x.role !== 'mercador' && !x.chosen && !x.prophet && x.id !== G.Fac.get(set.fac).leader && !['nobreza', 'sacerdotes', 'militares'].includes(x.grp) && !(S.avatar && S.avatar.id === x.id));
const fresh = v => { v.hunger = 0; v.energy = 100; v.sleeping = false; };
const day = () => { if (G.isNight() || S.time > 0.6) S.time = 0.3; };

// ================================================================ o17 the fibre is born of the field
if (on('o17')) {
  open(); const bad = [], say = []; day();
  // (a people without the custom: no town of it would ever sow them, though its ground takes them)
  for (const f of facs()) { if (f.civ === 'egipcio' || f.civ === 'asteca') continue; for (const st of S.settlements.values()) if (st.fac === f.id) { st._crop = null; st._fibra = null; const c = G.Estates.cropFor(st, 'plantacao'); if (G.Estates.fibreWanted(st) || (CR[c] && CR[c].fibra)) bad.push(`${f.name} semearia ${c}`); } }
  for (const [civ, k] of [['egipcio', 'flax'], ['asteca', 'cotton']]) {
    // (the Aztecs of the ready world live on temperate ground, where no cotton grows: a new world, where a people begins in its own land)
    if (k === 'cotton') { M.novo({ seed: 11, type: 'continente', size: 96, tribes: 2, civs: ['asteca', 'nordico'], clima: 'variado' }); S = G.S; M.viver(1); day(); }
    const f = ofCiv(civ), set = f && capOf(f); if (!set) { bad.push('nenhum povo ' + civ); continue; }
    const good = FIB[k]; const b = fibreField(set, k);
    if (!b) { bad.push(`${f.name}: nenhum chão para ${CR[k].name} em volta de ${set.name}`); continue; }
    if (!G.Estates.fits(k, b.x, b.y)) bad.push(`o ${CR[k].name} em ${b.x},${b.y} fora do chão dele`);
    M.viver(0.5); ripe(b); const v = handOf(set)[0]; if (!v) { bad.push('ninguém para colher'); continue; }
    const hold = o => { o.job = b.id; fresh(o); };
    const pick = o => { hold(o); G.Vg.endTask(o); const P = b.pl; const i = P.findIndex(p => (p.f || 0) >= 1); const q = G.Estates.plantPos(b, i); god(() => G.Vg.H.setTask(o, { type: 'estate', id: b.id, do: 'harvest', k: i, x: q[0] + 0.32, y: q[1] + 0.3, pri: 1 })); return i; };
    const n0 = lastN(), st0 = f.stock[good] || 0; pick(v);
    for (let i = 0; i < 1200 && !lines(n0, e => e[5] === good && e[3] === '@mundo').length; i++) { if (!v.task || v.task.type !== 'estate') pick(v); fresh(v); M.viver(0.1); }
    const born = lines(n0, e => e[5] === good && e[3] === '@mundo'); const n = born.reduce((a, e) => a + e[6], 0);
    if (!born.length || born.some(e => e[8] !== 'colheita' || !/^v:/.test(e[4]))) bad.push(`${good}: a colheita não nasceu no livro (${JSON.stringify(born.slice(0, 2))})`);
    if (!(D.get('v:' + v.id, good) > 0)) bad.push(`${good}: nada nas mãos de quem colheu`);
    // (it goes to the store by the ledger, and there is no more of it anywhere than was born)
    for (let i = 0; i < 1500 && D.get('v:' + v.id, good) > 0; i++) { fresh(v); M.viver(0.1); }
    const st1 = f.stock[good] || 0; const all = lines(n0, e => e[5] === good && e[3] === '@mundo').reduce((a, e) => a + e[6], 0);
    if (!(st1 > st0) || st1 - st0 > all + 1e-6) bad.push(`${good}: o armazém ${r3(st0)} → ${r3(st1)}, nasceram ${r3(all)}`);
    // (the hands full of another thing: the plant keeps its fibre)
    ripe(b); const w = handOf(set).find(o => o !== v) || v; if (w.carry) clear('v:' + w.id, w.carry.k); const kg = D.strength ? D.strength(w) : 30; give('v:' + w.id, 'stone', Math.max(1, Math.floor(D.room('v:' + w.id, 'stone'))), null);
    const st = w.carry && w.carry.k === 'stone' ? w.carry.n : 0; if (!st) bad.push('a mão cheia não tem a pedra: ' + JSON.stringify(w.carry));
    const iw = pick(w); const fr0 = b.pl[iw].f; const n1 = lastN(); for (let i = 0; i < 300 && w.task && w.task.type === 'estate' && w.task.do === 'harvest'; i++) { fresh(w); M.viver(0.1); }
    if (lines(n1, e => e[5] === good && e[4] === 'v:' + w.id).length || (b.pl[iw].f < fr0 - 1e-6 && !lines(n1, e => e[5] === good && e[3] === '@mundo').length)) bad.push(`${good}: colhido com as mãos cheias de pedra (${st} de pedra, ${JSON.stringify(w.carry)}, o pé ${fr0} → ${b.pl[iw].f}, ${JSON.stringify(lines(n1, e => e[3] === 'v:' + w.id || e[4] === 'v:' + w.id).slice(0, 3))})`);
    // (who dies with the fibre in the arms leaves it in the world: nothing lost without a line, nothing born)
    ripe(b); const z = handOf(set).find(o => o !== v && o !== w); if (z) { give('v:' + z.id, good, 3, null, 'colheita'); const n2 = lastN(); god(() => V.kill(z, 'sick')); M.viver(1); if (!lines(n2, e => e[5] === good && e[3] === 'v:' + z.id).length) bad.push(`${good}: a fibra de quem morreu sumiu sem uma linha no livro`); if (lines(n2, e => e[5] === good && e[3] === '@mundo' && e[8] !== 'colheita').length) bad.push(`${good}: nasceu da morte`); }
    // (the field falls by the god's hand with a picker on the way: no more fibre of it)
    ripe(b); const y = handOf(set)[0]; if (y) { pick(y); const n3 = lastN(); god(() => V.damageBuilding(b, 99999, 'meteor')); M.viver(15); const L3 = lines(n3, e => e[5] === good && e[3] === '@mundo' && e[4] === 'v:' + y.id); if (L3.length) bad.push(`${good}: colhido de um campo que caiu`); }
    say.push(`${f.name}: ${CR[k].name} em ${b.x},${b.y}, ${r3(n)} de ${G.Eco.name(good)} nas mãos de ${v.name} («colheita»), o armazém ${r3(st0)} → ${r3(st1)}`);
  }
  const inv = viol('origem'); if (inv.length) bad.push(inv.slice(0, 2).join(' | '));
  ok('o17 a fibra nasce do campo: o linho da beira do rio, o algodão do chão quente, pelo livro e só por costume', !bad.length && !errs(), `${say.join('; ')}${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
}

// (a loom of a people, a weaver held at it, the store with only the fibre of the case)
function loomWorld(civ) {
  open(); day(); const f = ofCiv(civ), set = f && capOf(f); if (!set) return null; const b = building(set, 'tecelagem'); if (b && !b.built) god(() => V.completeBuilding(b));
  for (const k of E.FIBRAS) { clear('f:' + f.id, k); if (b) clear('b:' + b.id, k); } if (b) for (const op of Of.batches(b)) god(() => Of.cut(op, 'prova'));
  const v = handOf(set)[0]; const c = { f, set, b, v, fr: 'f:' + f.id, ref: b ? 'b:' + b.id : null };
  c.keep = () => god(() => { const o = S.villagers.get(c.v.id); if (o) { o.role = 'tecelao'; o.job = c.b.id; fresh(o); } });
  return b && v ? c : null;
}
const clothIn = (fid, t) => { let n = O.amount('f:' + fid, 'tecido', t); for (const b of S.buildings.values()) if (V.facOfSet(b.set) === fid) n += O.amount((V.bedsOf(b) > 0 ? 'h:' : 'b:') + b.id, 'tecido', t); for (const v of S.villagers.values()) if (G.Fac.idOfV(v) === fid) n += O.amount('v:' + v.id, 'tecido', t); return n; };

// ================================================================ o18 the loom takes the fibre there is
if (on('o18')) {
  const bad = [], say = [];
  for (const [civ, good, p] of [['egipcio', 'linho', 'tecido.linho'], ['asteca', 'algodao', 'tecido.algodao'], ['egipcio', 'la', 'tecido']]) {
    const c = loomWorld(civ); if (!c) { bad.push('nenhum tear ou tecelão: ' + civ); continue; }
    const { f, b, fr } = c, T = Of.trade(b); const none = T.pick(b, f); give(fr, good, 11, null); const few = T.pick(b, f); give(fr, good, 13, null); const p1 = T.pick(b, f);
    if (none || few || p1 !== p) bad.push(`${civ}: sem fibra ${none}, com onze ${few}, com vinte e quatro de ${good} ${p1}`);
    c.keep(); let op = god(() => Of.start(b, p, c.v)); if (!op) { bad.push(`${civ}: a fornada ${p} não começou`); continue; }
    const id = op.id, had0 = O.had(f.id, good), c0 = clothIn(f.id, good), n0 = lastN(); let saved = false, died = false;
    for (let k = 0; k < 9000 && op && A.live(op); k++) {
      if (k % 20 === 0) c.keep(); M.viver(0.1);
      // (the save in the middle — half spun —, and then the weaver dead in the middle: another hand ends the batch)
      if (!saved && op.data.s >= 1 && op.data.q >= 2) { saved = true; const d0 = JSON.stringify(op.data); const parts0 = JSON.stringify(parts(fr, 'tecido')); G.Save.apply(JSON.parse(G.Save.serialize())); S = G.S; op = A.get(id); if (!op || JSON.stringify(op.data) !== d0) bad.push(`${p}: a fornada mudou no load`); if (JSON.stringify(parts(fr, 'tecido')) !== parts0) bad.push(`${p}: as partes do pano mudaram no load`); c.f = G.Fac.get(f.id); c.b = S.buildings.get(b.id); c.v = S.villagers.get(c.v.id); }
      else if (saved && !died && op.data.s >= 2) { died = true; god(() => V.kill(c.v, 'sick')); const set = S.settlements.get(c.set.id); c.v = handOf(set).find(x => S.villagers.has(x.id)); if (!c.v) { bad.push('ninguém para acabar'); break; } }
    }
    const L = lines(n0, e => e[5] === 'tecido' && e[3] === '@mundo'); const made = L.reduce((a, e) => a + e[6], 0); const used = lines(n0, e => e[5] === good && e[4] === '@uso').reduce((a, e) => a + e[6], 0);
    if (!op || op.st !== 'ok' || Math.abs(made - 6) > 1e-6 || Math.abs(used - 12) > 1e-6) bad.push(`${p}: ${op ? op.st : 'sumiu'}, ${r3(made)} de pano feitos de ${r3(used)} de ${good}`);
    const c1 = clothIn(f.id, good); if (Math.abs(c1 - c0 - made) > 2.01 && c1 < c0 + 1) bad.push(`${p}: o pano de ${good} no povo ${r3(c0)} → ${r3(c1)}`);
    for (const t of O.FIBRAS) if (t !== good && L.length && O.amount('b:' + b.id, 'tecido', t) > 0.01 && !O.had(f.id, t)) bad.push(`${p}: pano de ${t} na prateleira`);
    M.viver(1.2); if (!O.had(f.id, good)) bad.push(`${p}: o povo não passou a ter tido o pano de ${good}`); if (O.teceu(f.id) !== good) bad.push(`${p}: o tear teceu por último ${O.teceu(f.id)}`);
    const u = O.unknown().tecido || 0; if (u > 0.01) bad.push(`${p}: ${r3(u)} de pano de fibra desconhecida`);
    say.push(`${f.name}: ${p}, ${r3(used)} de ${G.Eco.name(good)} → ${r3(made)} de pano ${O.FIBRA[good].nome} (save no meio, a tecelã morta no meio${had0 ? '' : '; o primeiro do povo'})`);
  }
  // (two fibres in the store: the one there is most of, whichever people)
  { const c = loomWorld('egipcio'); if (c) { give(c.fr, 'la', 14); give(c.fr, 'linho', 20); const a = Of.trade(c.b).pick(c.b, c.f); give(c.fr, 'la', 10); const q = Of.trade(c.b).pick(c.b, c.f); if (a !== 'tecido.linho' || q !== 'tecido') bad.push(`duas fibras: ${a}, ${q}`); } }
  const inv = viol('origem'); if (inv.length) bad.push(inv.slice(0, 2).join(' | '));
  ok('o18 o tear tece a fibra que há, e o pano guarda a sua, com o save e a morte no meio', !bad.length && !errs(), `${say.join('; ')}${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
}

// ================================================================ o19 the cloth keeps its part on its way
if (on('o19')) {
  open(); const bad = []; const f = facs()[0], fr = 'f:' + f.id, set = capOf(f); clear(fr, 'tecido');
  give(fr, 'tecido', 6, 'linho'); give(fr, 'tecido', 4, 'la');
  const h = [...S.buildings.values()].filter(b => b.set === set.id && b.built && V.bedsOf(b) > 0 && D.room('h:' + b.id, 'tecido') >= 3).sort(byId)[0]; const hr = 'h:' + h.id; clear(hr, 'tecido');
  const v = handOf(set)[0], vr = 'v:' + v.id; G.Vg.endTask(v);
  const r = god(() => D.move(fr, vr, 'tecido', 2, { code: 'teste', of: 'linho' })); if (!r.ok || Math.abs(O.amount(vr, 'tecido', 'linho') - 2) > 1e-6) bad.push('das mãos: ' + JSON.stringify(parts(vr, 'tecido')));
  god(() => D.move(vr, hr, 'tecido', 2, { code: 'teste' })); if (Math.abs(O.amount(hr, 'tecido', 'linho') - 2) > 1e-6) bad.push('da casa: ' + JSON.stringify(parts(hr, 'tecido')));
  if (Math.abs(O.amount(fr, 'tecido', 'linho') - 4) > 1e-6 || Math.abs(O.amount(fr, 'tecido', 'la') - 4) > 1e-6) bad.push('o armazém: ' + JSON.stringify(parts(fr, 'tecido')));
  // (whoever cuts a thing of cloth asks the one it wants: only that part goes; more than there is of it, refused and nothing taken)
  const u = god(() => D.use(fr, 'tecido', 3, { code: 'teste', of: 'linho' })); if (!u.ok || !u.parts || Math.abs((u.parts.linho || 0) - 3) > 1e-6 || Math.abs(O.amount(fr, 'tecido', 'la') - 4) > 1e-6) bad.push('o corte: ' + JSON.stringify(u.parts || u.why));
  const no = god(() => D.use(fr, 'tecido', 3, { code: 'teste', of: 'linho' })); if (no.ok || Math.abs(O.amount(fr, 'tecido', 'linho') - 1) > 1e-6) bad.push('cortou linho que não há');
  const cot = god(() => D.use(fr, 'tecido', 1, { code: 'teste', of: 'algodao' })); if (cot.ok) bad.push('cortou algodão que não há');
  // (the rag of wool is of wool: with only linen in the store, the store has none to give)
  clear(fr, 'tecido'); give(fr, 'tecido', 5, 'linho'); const of = G.Itens.feitoDe('pano.la')[0]; if (!of || of.of !== 'la' || O.free(fr, 'tecido', of.of) > 0) bad.push('o pano de lã feito de linho');
  // (the house falls: what was its cloth lies on the ground, its parts with it)
  const L0 = lastN(); god(() => V.damageBuilding(h, 99999, 'meteor')); M.viver(0.5); const went = lines(L0, e => e[5] === 'tecido' && e[3] === hr); const at = went.length ? went[0][4] : null; const p = at && D.exists(at) ? parts(at, 'tecido') : null;
  if (!went.length) bad.push('o pano da casa que caiu sumiu sem uma linha'); else if (p && at[0] === 'g' && !(p.linho > 0)) bad.push(`o pano da casa que caiu, em ${at}: ${JSON.stringify(p)}`);
  const inv = viol('origem'); if (inv.length) bad.push(inv.slice(0, 2).join(' | '));
  ok('o19 o pano guarda a sua parte pelo caminho, e quem corta pede a que quer', !bad.length && !errs(), `${f.name}: 6 de linho e 4 de lã; 2 de linho às mãos e à casa; 3 de linho cortados, o quarto recusado; a casa caiu e o pano dela foi para ${at} (${JSON.stringify(p)})${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
}

// ================================================================ o20 the save from before the fibres
if (on('o20')) {
  const c = loomWorld('egipcio'); const bad = []; let say = '';
  if (!c) bad.push('nenhum tear'); else {
    const { f, b, fr } = c; clear(fr, 'tecido'); give(fr, 'tecido', 8, 'la'); give(fr, 'la', 24); c.keep(); const op = god(() => Of.start(b, 'tecido', c.v)); if (!op) bad.push('a fornada de lã não começou');
    else {
      for (let k = 0; k < 6000 && A.live(op) && op.data.s < 1; k++) { if (k % 20 === 0) c.keep(); M.viver(0.1); }
      f.eco.last = Object.assign({}, f.eco.last, { veste: { tear: 1, bicho: 0, pano: 8, seda: 0 } }); G.Atmos.flush(); const dress0 = G.Atmos.dress(c.v).code;
      // (the save as the game of before wrote it: no parts of the cloth, no word of them; the day's record of the clothes without the fibre)
      const o = JSON.parse(G.Save.serialize()); if (o.orig) { delete o.orig.pano; for (const r in o.orig.p) delete o.orig.p[r].tecido; }
      G.Save.apply(o); S = G.S; const f2 = G.Fac.get(f.id); G.Atmos.flush(); const v2 = S.villagers.get(c.v.id);
      const p0 = parts(fr, 'tecido'), had = D.get(fr, 'tecido'); const dress1 = G.Atmos.dress(v2).code;
      if (Object.keys(p0).some(t => t !== 'la') || Math.abs((p0.la || 0) - had) > 0.01) bad.push('antes do primeiro passo: ' + JSON.stringify(p0)); if (dress0 !== dress1 || G.Atmos.dress(v2).fibra !== 'la') bad.push(`a roupa mudou no load (${dress0}, ${dress1})`);
      M.viver(1.2); if (!S.orig.pano) bad.push('a mudança não foi feita no primeiro passo'); if (!O.had(f.id, 'la')) bad.push('quem tinha pano no save de antes não o teve');
      let odd = 0; for (const r in S.orig.p) for (const t in S.orig.p[r].tecido || {}) if (t !== 'la') odd++; if (odd) bad.push(odd + ' lugares com pano que não é de lã');
      c.v = v2; c.b = S.buildings.get(b.id); const op2 = A.get(op.id); for (let k = 0; k < 9000 && op2 && A.live(op2); k++) { if (k % 20 === 0) c.keep(); M.viver(0.1); }
      if (!op2 || op2.st !== 'ok') bad.push('a fornada de antes: ' + (op2 ? op2.st : 'sumiu')); const u = O.unknown().tecido || 0; if (u > 0.01) bad.push(r3(u) + ' de pano de fibra desconhecida');
      say = `${f2.name}: ${r3(had)} de pano, todo de lã; a fornada do tear dele ${op2 ? op2.st : '?'}`;
    }
    const inv = viol('origem'); if (inv.length) bad.push(inv.slice(0, 2).join(' | '));
  }
  ok('o20 o save de antes das fibras: o pano dele é de lã, o tear dele acaba o que fazia, a roupa é a mesma', !bad.length && !errs(), `${say}${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
}

// ================================================================ o21 the cloth of a people, as it is drawn
if (on('o21')) {
  open(); const bad = [], say = []; const rec = f => { f.eco.last = Object.assign({}, f.eco.last, { veste: undefined }); f.eco.last.veste = E.veste(f); };
  const eg = ofCiv('egipcio'), as = ofCiv('asteca'), ot = facs().find(f => f !== eg && f !== as);
  const only = (f, t, n) => { for (const k of E.FIBRAS) clear('f:' + f.id, k); clear('f:' + f.id, 'tecido'); if (t) give('f:' + f.id, 'tecido', n, t); rec(f); };
  only(eg, 'linho', 8); only(as, 'algodao', 8); only(ot, 'la', 8);
  for (const [f, t] of [[eg, 'linho'], [as, 'algodao'], [ot, 'la']]) { const p = O.pano(f.id), w = O.vela(f.id); if (!p || p.fibra !== t || w !== p) bad.push(`${f.name}: o pano é ${p && p.fibra}, a vela ${w && w.fibra}, e tem ${t}`); }
  if (O.velaCor(ot.id, '#a8322a') !== '#a8322a' || O.velaCor(eg.id, '#a8322a') === '#a8322a' || !(G.hex2rgb(O.velaCor(eg.id, '#a8322a'))[1] > 120)) bad.push('a tinta da vela: ' + O.velaCor(eg.id, '#a8322a'));
  // (one bale from abroad changes nobody's clothes, though the people's own store is bare; enough of it to dress in does, on the third day)
  const turn = f => { f.eco.last.veste = E.veste(f); return O.pano(f.id) && O.pano(f.id).fibra; }; const much = Math.ceil(G.Fac.pop(eg.id) / 4) + 20;
  clear('f:' + eg.id, 'tecido'); give('f:' + eg.id, 'tecido', 2, 'la'); const bale = [turn(eg), turn(eg), turn(eg), turn(eg)].join(' '); if (bale !== 'linho linho linho linho') bad.push('um fardo de fora mudou a roupa do povo: ' + bale);
  give('f:' + eg.id, 'tecido', much, 'la'); const abroad = [turn(eg), turn(eg), turn(eg)].join(' '); if (abroad !== 'linho linho la') bad.push(`${much} de lã de fora, dia a dia: ${abroad}`);
  only(eg, 'linho', 8);
  // (what is not woven yet dresses nobody: a loom standing, the fibre in the store, the field sown — and never a cloth of it; with the first
  // cloth, it does. The mark of having had it is taken by the proof's hand and given back)
  { const hd = S.orig.had[eg.id], keep = Object.assign({}, hd), tr = S.orig.tear[eg.id]; only(eg, null); delete S.orig.tear[eg.id]; for (const t of O.FIBRAS) delete hd[t]; give('f:' + eg.id, 'linho', 40); const set = capOf(eg);
    let lm = building(set, 'tecelagem'); if (!lm) { const p = V.findSite(set, 'tecelagem'); lm = p && god(() => V.addBuilding('tecelagem', p[0], p[1], set.id, true)); } if (!lm) bad.push('nenhum tear no Nilo'); const fd = fibreField(set, 'flax'); rec(eg); const nu = O.pano(eg.id), vela = O.vela(eg.id).fibra; G.Atmos.flush(); const who = handOf(set)[0], d = G.Atmos.dress(who);
    if (nu || d.weave || d.fibra || O.FIBRA[vela]) bad.push(`um tear vazio e um linhal, e nenhum pano: o pano é ${nu && nu.fibra}, a vela ${vela}, ${who.name} veste ${d.fibra}`);
    // (and the loom asks for a weaver when there is a whole batch of one fibre to weave, never for the leftovers of three)
    const asks = (l, w) => { for (const k of E.FIBRAS) clear('f:' + eg.id, k); if (l) give('f:' + eg.id, 'linho', l); if (w) give('f:' + eg.id, 'algodao', w); return E.demand(set, eg, 10).tecelao || 0; }; const ws = [asks(0), asks(11, 11), asks(12)].join(' '); if (!/^0 0 [1-9]/.test(ws)) bad.push('tecelões pedidos sem fibra, com onze de linho e onze de algodão, com doze de linho: ' + ws); asks(40);
    give('f:' + eg.id, 'tecido', 1, 'linho'); const first = turn(eg); if (first !== 'linho') bad.push('com o primeiro pano de linho, a roupa é ' + first); if (fd) god(() => V.removeBuilding(fd)); Object.assign(hd, keep); if (tr) S.orig.tear[eg.id] = tr; }
  only(eg, 'linho', 8);
  // (no cloth and no loom: a hide where it hunts, a mat where it never had a hide; and no colour takes on them)
  for (const b of [...S.buildings.values()]) if (b.type === 'tecelagem' && V.facOfSet(b.set) === ot.id) god(() => V.removeBuilding(b)); only(ot, null); const nd = O.pano(ot.id), h0 = O.vela(ot.id); const hd = S.orig.had[ot.id]; const cour = hd.couro; delete hd.couro; const h1 = O.vela(ot.id); if (cour) hd.couro = cour; else delete hd.couro;
  if (nd || h1.fibra !== 'esteira' || (cour && h0.fibra !== 'couro') || O.velaCor(ot.id, '#a8322a') !== h0.cor) bad.push(`${ot.name} sem pano: ${nd && nd.fibra}, ${h0.fibra}, ${h1.fibra}`);
  // (the same words before a save and after the load, and asking changes nothing)
  const word = () => facs().map(f => { const p = O.pano(f.id), w = O.vela(f.id); return `${f.id}:${p && p.fibra}:${w.fibra}:${O.velaCor(f.id, '#3f6fb0')}`; }).join(' '); const a = word(), rng = JSON.stringify(S.rng), or = JSON.stringify(S.orig.p); word(); if (JSON.stringify(S.rng) !== rng || JSON.stringify(S.orig.p) !== or) bad.push('perguntar mudou o mundo');
  G.Save.apply(JSON.parse(G.Save.serialize())); S = G.S; const b1 = word(); if (a !== b1) bad.push(`antes ${a} depois ${b1}`);
  ok('o21 o pano do povo, para a roupa e a vela: o linho, o algodão, a lã; sem pano, o couro ou a esteira', !bad.length && !errs(), `${a}${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
}

// ================================================================ o22 who has a fibre raises the loom
if (on('o22')) {
  open(); const bad = [], say = []; const f = ofCiv('egipcio'), set = f && [...S.settlements.values()].filter(s => s.fac === f.id).sort((a, b) => (b.tier || 0) - (a.tier || 0) || a.id - b.id)[0];
  for (const b of [...S.buildings.values()]) if (b.set === set.id && (b.type === 'tecelagem' || b.type === 'curral' || (b.type === 'plantacao' && CR[b.crop] && CR[b.crop].fibra))) god(() => V.removeBuilding(b));
  for (const k of E.FIBRAS) clear('f:' + f.id, k);
  const plan = () => { M.viver(1.2); const w = [], c = { siteTypes: {} }; for (const q of S.buildings.values()) if (q.set === set.id) { if (q.built) c[q.type] = (c[q.type] || 0) + 1; else c.siteTypes[q.type] = 1; } E.plan(set, f, c, w, Math.max(20, V.pop(set.id))); return w.includes('tecelagem'); };
  // (the first field of the people's own fibre is asked of a village of twelve, as the sheep's pen; one stands, no second; a people without
  // the custom, none — and the crop founded there is the flax)
  const field1 = (s, q) => { const t0 = s.tier; s.tier = 1; s._fibra = null; s._crop = null; const w = [], c = { siteTypes: {} }; for (const x of S.buildings.values()) if (x.set === s.id && x.built) c[x.type] = (c[x.type] || 0) + 1; const fd = q.stock.food; q.stock.food = 500; E.plan(s, q, c, w, 12); q.stock.food = fd; s.tier = t0; return w.includes('plantacao'); };
  const early = field1(set, f), crop = G.Estates.cropFor(set, 'plantacao'); if (!early || crop !== 'flax') bad.push(`uma aldeia de doze do Nilo: campo pedido ${early}, a cultura ${crop}`);
  for (const q of facs()) if (q.civ !== 'egipcio' && q.civ !== 'asteca') { const s = capOf(q); if (s && field1(s, q)) bad.push(`${q.name} pede uma plantação numa aldeia de doze`); }
  // (and a town with no lot left for the fibre sows what it always sowed, instead of asking for a field that has nowhere to go: every lot the
  // search finds taken by the proof's hand, wells on them — L-2307)
  { const taken = []; let p; while (taken.length < 400 && (p = G.Estates.fibraSite(set, 'flax', false))) { const w = god(() => V.addBuilding('well', p[0] + 1, p[1] + 1, set.id, true)); if (!w) break; taken.push(w); } set._lin = set._crop = set._fibra = null;
    const want = G.Estates.fibreWanted(set), c = G.Estates.cropFor(set, 'plantacao'); if (p || want || (CR[c] && CR[c].fibra)) bad.push(`com ${taken.length} beiras tomadas, a cidade ainda quer ${want} e semearia ${c}`); else say.push(`sem beira livre (${taken.length} tomadas), semearia ${c || 'nada'}`);
    for (const w of taken) if (S.buildings.has(w.id)) god(() => V.removeBuilding(w)); set._lin = set._crop = set._fibra = null; }
  const none = plan(); const b = fibreField(set, 'flax'); set._fibra = null; if (b && field1(set, f)) bad.push('com o linhal de pé, uma aldeia de doze pede outro'); const field = b ? plan() : null; if (b) god(() => V.removeBuilding(b)); give('f:' + f.id, 'algodao', 8); const store = plan();
  if (none) bad.push('sem ovelha, campo nem fibra, o planejador pede um tear'); if (!b) bad.push('nenhuma beira para o linhal'); else if (!field) bad.push('com o linhal de pé, nenhum tear pedido'); if (!store) bad.push('com algodão no armazém, nenhum tear pedido');
  ok('o22 quem tem fibra ergue o tear: o linhal basta; sem fibra nenhuma, nenhum', !bad.length && !errs(), `${f.name}, ${set.name}: ${say.join('; ')}; sem nada ${none}, com o linhal ${field}, com algodão no armazém ${store}${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
}

// ================================================================ o23 the fibre's hand past the ceiling
if (on('o23')) {
  open(); const bad = []; const f = ofCiv('asteca'), set = capOf(f); for (const k of E.FIBRAS) clear('f:' + f.id, k); clear('f:' + f.id, 'tecido');
  // (the ceiling full of the trades that come first: the farmer and the weaver are left out of it)
  const full = () => ({ estivador: 9, vigia: 9, oleiro: 9, lavrador: 1, tecelao: 1 }), A = 10; const ask = () => E.share(full(), set, f, A);
  for (const b of [...S.buildings.values()]) if (b.set === set.id && b.type === 'plantacao') god(() => V.removeBuilding(b));
  f.stock.food = V.cap(f.id); const none = ask();
  const b = fibreField(set, 'cotton'); if (!b) bad.push('nenhum chão quente para o algodoal');
  else {
    ripe(b); for (const p of b.pl) { p.g = 0.5; p.f = 0; } const green = ask(); ripe(b); const with1 = ask();
    give('f:' + f.id, 'algodao', 6); const loom = ask(); give('f:' + f.id, 'tecido', 14, 'algodao'); const clad = ask(); give('f:' + f.id, 'algodao', 50); const glut = ask(); clear('f:' + f.id, 'algodao'); give('f:' + f.id, 'algodao', 6);
    const fd = f.stock.food; f.stock.food = 1; const risk = ask(); f.stock.food = fd;
    const n = o => `${o.lavrador || 0}/${o.tecelao || 0}`; const got = [none, green, with1, loom, clad, glut, risk].map(n).join(' ');
    if (got !== '0/0 0/0 1/0 1/1 1/0 0/0 0/0') bad.push(`lavrador/tecelão sem campo, verde, maduro, com fibra, com pano, com fibra de sobra, com fome: ${got}`);
    // (and the town asks for him, with an orchard ripe too and one hand to spare for all its estates)
    const pp = V.findSite(set, 'pomar'), po = god(() => V.addBuilding('pomar', pp[0], pp[1], set.id, true)); po.crop = 'apple'; ripe(po); ripe(b); f.stock.food = V.cap(f.id); if (!(E.demand(set, f, 5).lavrador >= 1)) bad.push('com o pomar maduro, a cidade não pede o lavrador do algodão'); god(() => V.removeBuilding(po));
    // (two plantations, one farmer: from the one picked bare to the one that waits, and he stays where he is while it does)
    set._crop = { plantacao: { d: S.day, k: 'cacao' } }; const pos = V.findSite(set, 'plantacao'); set._crop = null; const c = pos && god(() => { const q = V.addBuilding('plantacao', pos[0], pos[1], set.id, true); q.crop = 'cacao'; return q; }); if (!c) bad.push('nenhum chão para a segunda plantação'); else {
      ripe(c); for (const p of c.pl) p.f = 0; ripe(b); const v = handOf(set)[0]; const was = v.role; for (const o of people(x => x.set === set.id && x.role === 'lavrador')) { o.role = 'coletor'; o.job = 0; } v.role = 'lavrador'; v.job = c.id;
      E.place(set); const a1 = v.job === b.id; ripe(c); E.place(set); const a2 = v.job === b.id; for (const p of b.pl) p.f = 0; E.place(set); const a3 = v.job === c.id;
      // (the cacao always ripe — one hand never picks nine plants bare —: with no fibre in store he goes to it all the same; with a batch of it, he stays)
      ripe(b); clear('f:' + f.id, 'algodao'); give('f:' + f.id, 'algodao', 20); ripe(c); E.place(set); const a4 = v.job === c.id; clear('f:' + f.id, 'algodao'); E.place(set); const a5 = v.job === b.id; v.role = was;
      if (!a4 || !a5) bad.push(`com o cacau sempre maduro: fica com vinte de algodão ${a4}, vai ao algodão sem nenhum ${a5}`);
      if (!a1 || !a2 || !a3) bad.push(`o lavrador: ao algodão ${a1}, fica ${a2}, volta ao cacau ${a3}`);
    }
  }
  ok('o23 a mão da fibra: o campo maduro e o tear têm a sua, com o teto dos ofícios cheio; com fome ou sem campo, a conta de sempre', !bad.length && !errs(), `${set.name}${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
}

// ================================================================ o24–o26 what comes back, a full store before a cave's treasure, the silver on the road
if (on('o24') || on('o25') || on('o26')) {
  // (a small new world: a people whose town reaches the mouth of a cave with a treasure)
  let f = null, cv = null; for (const seed of [3, 7, 11, 13, 17, 19, 23]) {
    M.novo({ seed, type: 'continente', size: 96, tribes: 2, civs: ['romano', 'nordico'] }); S = G.S; f = cv = null; let bd = 40;
    for (const q of facs()) { const c = capOf(q); for (const x of G.Caves.all()) { if (!x.treasures.length || !x.mouths.length) continue; const m = x.mouths[0], d = G.dist(c.cx, c.cy, m.x, m.y); if (d < bd && W.townReaches(c, m.x, m.y)) { bd = d; f = q; cv = x; } } }
    if (cv) break;
  }
  const set = f && capOf(f), tr = cv && cv.treasures[0], cel = tr && tr.y * G.N + tr.x; const orig = () => QA.check().filter(q => q.sys === 'origem' && q.sev <= 2).map(q => q.msg); const diz = n0 => (S.history || []).slice(n0).map(h => h.txt);
  const vila = () => people(v => v.set === set.id && v.age >= 18 && !v.ug); const farta = () => { for (const v of vila()) { v.hunger = 5; v.energy = 95; } for (const a of [...S.animals.values()]) if (G.Vg.dread(a) > 0) G.Animals.remove(a); };
  const manda = (v, kind, o) => { v.sleeping = false; return G.Caves.give(v, kind, cv, cel, Object.assign({ pri: 3.1, stay: 40, force: 1 }, o)); };
  if (!cv) ok('o24 o mundo da prova', false, 'nenhuma caverna com tesouro ao alcance de uma cidade em sete mundos');
  if (cv && on('o25')) {
    const bad = []; for (const t of cv.treasures) t.found = 1; const busca = (deixa) => { clear('f:' + f.id, 'ouro'); give('f:' + f.id, 'ouro', V.cap(f.id) - deixa); tr.kind = 'idolo'; tr.found = 0; farta(); const n0 = lastN(), h0 = S.history.length, g0 = f.stock.ouro;
      const v = vila().find(o => manda(o, 'treasure', { tr })); for (let i = 0; v && i < 500 && !tr.found; i++) { v.hunger = 5; S.time = 0.3; M.viver(0.5); } return { foi: !!tr.found, entrou: Math.round((f.stock.ouro - g0) * 100) / 100, livro: lines(n0, e => e[8] === 'achado').reduce((a, e) => a + e[6], 0), conto: diz(h0).find(t => /achou .*ídolo/.test(t)) || '' }; };
    const a = busca(2), b = busca(0); const leva = t => / e levou para /.test(t);
    if (!a.foi || !b.foi) bad.push('ninguém chegou ao tesouro'); if (Math.abs(a.entrou - 2) > 0.01 || Math.abs(a.livro - 2) > 0.01 || !leva(a.conto)) bad.push(`com lugar para dois: ${JSON.stringify(a)}`); if (b.livro > 0 || leva(b.conto) || !b.conto) bad.push(`sem lugar: ${JSON.stringify(b)}`);
    ok('o25 o tesouro de uma caverna com o armazém cheio: entra o que cabe, e a história só diz que o levaram quando entrou', !bad.length && !errs(), `${f.name}: com lugar para dois entraram ${a.entrou}; sem lugar, ${b.livro}${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
  }
  if (cv && on('o24')) {
    const bad = []; for (const t of cv.treasures) t.found = 1; for (const k of ['ouro', 'tecido']) { clear('f:' + f.id, k); give('f:' + f.id, k, 12, k === 'tecido' ? 'la' : undefined); } orig();
    cv.bandits = { name: 'Os Lobos da Prova', leader: 'Prova', g: 'm', n: 1, loot: { food: 0, ouro: 0, tecido: 0, moedas: 0 }, day: S.day, raids: 0, camp: cel, night: S.day, victims: {} };
    for (let r = 0; r < 20 && cv.bandits && !cv.bandits.raids; r++) { cv.bandits.n = 3; G.Caves.actors.push({ kind: 'bandit', cave: cv.id, set: set.id, path: [[set.cx, set.cy]], pi: 0, x: set.cx, y: set.cy, st: 0, lead: true, look: { act: '', walkPh: 0 }, delay: 0, ox: 0, oy: 0 }); S.time = 0.77; farta(); M.viver(3); }
    const lt = cv.bandits ? Object.assign({}, cv.bandits.loot) : {}; let v1 = orig(); const n0 = lastN();
    for (let r = 0; r < 6 && cv.bandits; r++) { cv.bandits.n = 0.1; farta(); const g = vila().filter(o => manda(o, 'raid', {})).slice(0, 6); cv.bandits.hunt = { fac: f.id, ids: g.map(o => o.id), t: 0, day: S.day }; for (let i = 0; i < 500 && cv.bandits && cv.bandits.hunt; i++) { S.time = 0.3; for (const o of g) o.hunger = 5; M.viver(0.5); if (i % 40 === 0) v1 = v1.concat(orig()); } }
    v1 = v1.concat(orig()); const volta = {}; for (const e of lines(n0, e => e[8] === 'resgate')) volta[e[5]] = (volta[e[5]] || 0) + e[6];
    if (!(lt.ouro > 0) || !(lt.tecido > 0)) bad.push(`o bando não roubou: ${JSON.stringify(lt)}`); if (cv.bandits) bad.push('o bando ficou de pé'); if (!(volta.ouro > 0) || !(volta.tecido > 0)) bad.push(`nada voltou: ${JSON.stringify(volta)}`); if (v1.length) bad.push(`o verificador acusou: ${[...new Set(v1)].join(' | ')}`);
    // (more than the band had: that is made of nothing, and it is caught)
    give('f:' + f.id, 'ouro', 9, undefined, 'resgate'); if (!orig().length) bad.push('nove de ouro «de volta» de bando nenhum passaram');
    // (gold on the ground, and a wall over it; then with no rain in the memory of the world)
    G.Powers.spillGold(set.cx, set.cy, 12, f.id, 'prova'); const q = S.gifts.piles[S.gifts.piles.length - 1], w = [...S.buildings.values()].sort(byId).find(b => b.set === set.id && b.built && !W.walkable(b.y * G.N + b.x)); orig(); const n1 = lastN(); if (q && w) { q.x = w.x + 0.5; q.y = w.y + 0.5; } M.viver(0.3); const deb = lines(n1, e => e[8] === 'ouro-achado'); const v2 = orig();
    if (!deb.length) bad.push('o monte debaixo do muro não foi achado'); if (v2.length) bad.push(`o ouro da chuva acusado: ${v2.join(' | ')}`);
    S.gifts.rains.length = 0; S.history = S.history.filter(h => h.ic !== 'gold'); give('f:' + f.id, 'ouro', 0.5, undefined, 'ouro-achado'); if (!orig().length) bad.push('ouro «achado» onde nunca choveu passou');
    ok('o24 o que volta de um bando e o ouro da chuva debaixo de uma obra têm a sua fonte; mais do que isso, o verificador apanha', !bad.length && !errs(), `${f.name}: levaram ${lt.ouro} de ouro e ${lt.tecido} de tecido, voltaram ${volta.ouro} e ${volta.tecido}; debaixo do muro ${deb.map(e => e[6] + ' de ' + e[5]).join(', ')}${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
  }
  if (cv && on('o26')) {
    const bad = [], say = []; const o = facs().find(x => x.id !== f.id), os = capOf(o), rel = G.Fac.rel(f.id, o.id); if (G.Fac.ownerAt(os.cx | 0, os.cy | 0) !== o.id) bad.push('a capital do outro não é terra dele');
    for (const k of ['joias', 'prata']) { farta(); const m = vila().find(v => !v.carry && !v.task) || vila().find(v => !v.carry); G.Vg.endTask(m); clear('f:' + f.id, k); give('f:' + f.id, k, 8); god(() => D.move('f:' + f.id, 'v:' + m.id, k, 5, { code: 'caravana', pack: true })); let n = 0; const n0 = lastN();
      for (; n < 400 && m.carry; n++) { if (!m.task || m.task.type !== 'trade') god(() => G.Vg.setTask(m, { type: 'trade', to: 0, from: f.id, give: k, n: 5, want: 'moedas', lux: 1, pri: 3, kind: 'trade' })); m.task.st = 0; m.x = os.cx + 0.5; m.y = os.cy + 0.5; rel.st = 'guerra'; god(() => G.Trade.update(2)); }
      const r = lines(n0, e => e[8] === 'roubo' && e[5] === k).reduce((a, e) => a + e[6], 0); say.push(`${k} ${r} de 5`); if (m.carry || !(r > 0)) bad.push(`a carga de ${k} passou ${n} vezes`); G.Vg.endTask(m); }
    ok('o26 a estrada: a caravana de prata cercada em terra inimiga perde a carga como a de joias', !bad.length && !errs(), `${f.name} por ${o.name}: ${say.join(' · ')}${bad.length ? ' — FALHOU: ' + bad.join(' | ') : ''} ${errs()}`);
  }
}

console.log(fails.length ? `FALHARAM: ${fails.join(', ')}` : 'tudo passou');
process.exit(fails.length ? 1 : 0);
