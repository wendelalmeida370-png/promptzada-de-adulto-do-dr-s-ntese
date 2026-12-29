// fontes: as fontes do que arde e a luz que se compra (I-2, a frente Y; D-1180 a D-1185; js/fontes.js), em Node, com o 3D só em
// geometria, no «cidade» (o egípcio, o asteca, o nórdico e o romano):
//  f1 o abate: do boi, o sebo e o chifre nos ganchos do açougue, ao lado do couro, pelo livro («abate»); da ovelha, só o sebo; do porco,
//     nada disto; e o açougueiro leva cada coisa ao armazém, uma de cada vez, a de que há mais primeiro
//  f2 o barril do cais: o barco que descarrega bacalhau deixa os fígados no barril do cais; o do peixe magro, nada; com o barril a dar, o
//     pescador que ia remendar as redes escuma o óleo («escuma»), leva-o ao armazém, e o barril fica com o que sobrou; com óleo de
//     sobra, ninguém escuma nem o barril se enche
//  f3 a salga do peixe gordo dá o seu óleo («salga»), tanto quanto é gordo o que os barcos do povo trazem; a da carne, nenhum
//  f4 o copal: o coletor asteca sangra uma árvore da mata, volta com a resina («resina»), e a árvore descansa; o povo que não a queima
//     nunca sangra; com o povo com fome, ninguém vai
//  f5 quanto se quer: cada povo, só o que arde na sua luz (G.Atmos.LUZ), e o combustível pior só na falta do melhor
//  f6 a taverna de cada povo compra e queima o que o seu povo acende (L-2255), uma noite inteira, no livro: a asteca o ocote e o copal
//     e nunca a cera nem o azeite; a nórdica o óleo do peixe e o sebo; e sem nada para queimar, a sala fica às escuras
//  f7 a luz que se vê segue o que há: a pedra-sabão do norte com o óleo do peixe, e o azeite só na falta dele e do sebo; a lanterna do
//     romano só com o chifre do boi (o do rinoceronte não serve); a vela de sebo e a de cera pela bolsa; as palavras certas
//  f8 a prateleira da parede (L-2257): vazia, nada em cima; cheia, os potes do barro do povo; sem oleiro, de madeira torneada
//  f9 o móvel não muda num load (L-2259): a riqueza de todo prédio igual antes de salvar e depois de carregar
//  f10 a expedição procura o metal que falta (T-2312, o furo J do ORIGEM.md): o povo do bronze, o cobre e o estanho; o da prata, a prata;
//     o ferro só de quem sabe o ferro; com o metal no armazém ou uma jazida conhecida em casa, nada; e as palavras de cada um
//  f11 os casos ruins: o save no meio da escuma e da sangria; quem escuma morre no meio; o cais cai; a árvore queima no meio; a mão do
//     deus tira o óleo da taverna acesa; o save de antes destas fontes abre, com a noite dele a acabar no que a acendeu; o resto de óleo da
//     véspera, menos do que uma lamparina cheia, acende-a na mesma (L-2424)
//  f12 a ordem das compras (L-2423): com a despensa só abaixo do que se quer e a lamparina vazia, a primeira ida ao armazém é pela luz; sem
//     nada que servir, é pela comida; com a luz da noite na prateleira, a despensa outra vez; de portas abertas, nunca pela luz
//  e nenhum erro de módulo nem aviso no console, e o verificador limpo no que é destas fontes.
//   [ONLY=f1,f2] node qa/fontes.js          [JOGO=PASTA: o mesmo num outro jogo, o de antes]
'use strict';
const path = require('path'); const ROOT = process.env.JOGO ? path.resolve(process.env.JOGO) : undefined;
const T3 = require('./visual/tres-node.js'); const { G, M } = T3.load({ root: ROOT, pacotes: false });
const ONLY = (process.env.ONLY || '').split(',').filter(Boolean), on = k => !ONLY.length || ONLY.includes(k);
const D = G.Depot, E = G.Eco, V = G.Village, At = G.Atmos, O = G.Origem, Fo = G.Fontes || {}, H = G.Vg.H, T = G.Taverna; const S = () => G.S;
const fails = []; const ok = (name, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | fontes ${name} | ${info}`); if (!c) fails.push(name.split(' ')[0]); return c; };
const god = f => { G.inSim++; try { return f(); } finally { G.inSim--; } }; const r2 = x => Math.round(x * 100) / 100; const byId = (a, b) => a.id - b.id;
const led = []; D.onMove.push(e => { led.push({ from: e[3], to: e[4], k: e[5], n: e[6], c: e[8], by: e[9] }); });
const nasce = (n0, k, c) => r2(led.slice(n0).filter(e => e.from[0] === '@' && e.k === k && (!c || e.c === c)).reduce((t, e) => t + e.n, 0));
const acaba = (n0, k, c, ref) => r2(led.slice(n0).filter(e => e.to[0] === '@' && e.k === k && (!c || e.c === c) && (!ref || e.from === ref)).reduce((t, e) => t + e.n, 0));
const open = () => { M.pronto('cidade'); M.viver(0.5); S().time = 0.2; return S(); };
const fac = civ => [...S().factions.values()].find(f => f.civ === civ); const cap = f => G.Fac.capitalOf(f.id);
const has = (ref, k) => r2(D.get(ref, k)); const FF = f => 'f:' + f.id;
const give = (ref, k, n, of) => god(() => D.make(ref, k, n, { code: 'teste', part: true, of })); const clear = (ref, k) => god(() => { const n = D.get(ref, k); if (n > 1e-6) D.use(ref, k, n, { code: 'teste', mine: true }); });
const LUZ = ['azeite', 'oleo', 'cera', 'sebo', 'copal', 'incenso']; const goods = LUZ.filter(k => E.GOODS[k]);
const calm = () => { const w = S().weather; w.rain = 0; if (w.storm) w.storm = 0; if (!(S().divinePeace > G.DAY_LEN * 0.5)) god(() => G.Politics.divinePeace()); for (const s of S().settlements.values()) { if (s.alarmT > 0) s.alarmT = 0; s.festPlan = { day: S().day, key: null, done: true }; } };
const grown = (v, set) => v.set === set.id && v.age >= 18 && v.age < 55 && !v.captive && !v.jail && !v.aboard && !v.ug && !v.held && !v.air && !(S().avatar && S().avatar.id === v.id);
const one = (set, not) => { const v = [...S().villagers.values()].filter(q => grown(q, set) && !q.merchant && !(not || []).includes(q)).sort(byId)[0]; if (v && v.carry) { const c = v.carry; god(() => D.use('v:' + v.id, c.k, c.n, { code: 'teste', mine: true })); } return v; };
const bolsa = (b, q) => { b.coin = q > 1 ? 400 : 0; if (b.ip) b.ip.q = q; }; // (a house poor or rich, by its coins or by the step of its record: whichever the world reads)
const well = v => { v.hunger = 0; v.energy = 100; v.sleeping = false; }; const works = (v, role, b) => { v.role = role; v.job = b.id; well(v); G.Vg.endTask(v); };
function casa(set, type, stepId) { let b = [...S().buildings.values()].filter(q => q.type === type && q.set === set.id).sort(byId)[0]; if (!b) { const st = G.Escala.steps(type)[0]; b = god(() => V.handFound(set, type, stepId || (st && st.n), { built: true, R: 40 })) || null; if (!b) { const p = V.findSite(set, type); if (p) b = god(() => V.addBuilding(type, p[0], p[1], set.id, true)); } } if (b && !b.built) god(() => V.completeBuilding(b)); return b && b.built ? b : null; }
const by = (v, b) => { v.x = b.x + b.w / 2; v.y = b.y + b.h + 0.5; v.path = null; v.inside = 0; };
// (an errand given and lived until it is done; given again when the world takes the hand away)
const live = (sec, each, until) => { for (let k = 0; k < sec * 10; k++) { if (k % 20 === 0) calm(); M.viver(0.1); if (each) each(k); if (until && until()) return true; } return false; };
const errs = () => { const e = M.erros(); return Object.keys(e.mod).length || e.console.length ? ` ERROS: ${JSON.stringify(e.mod)} ${e.console.slice(0, 3).join(' | ')}` : ''; };
const meus = () => QA.check().filter(q => q.sev <= 3 && ['origem', 'dentro', 'fontes'].includes(q.sys)).map(q => `[S${q.sev}] ${q.sys}: ${q.msg}`);
const FIM = (name, bad, info) => { const q = meus(); if (q.length) bad.push(q.slice(0, 2).join(' / ')); return ok(name, !bad.length && !errs(), info + (bad.length ? ' — FALHOU: ' + bad.join(' | ') : '') + errs()); };

// the beast led to the shop, the knife in the hand: the game's own errand at its last step
function abate(v, b, kind) { const a = god(() => G.Animals.spawn(kind, b.x + b.w / 2, b.y + b.h + 0.6, { state: 'led', ledBy: v.id, grown: 1 })); by(v, b); well(v); god(() => H.setTask(v, { type: 'slaughter', id: b.id, pen: b.id, a: a.id, pri: 1, st: 2 })); v.actT = 0; return live(30, null, () => a.dead || !S().animals.has(a.id)); }
if (on('f1')) {
  open(); const bad = [], say = []; const f = fac('romano'), set = cap(f), b = casa(set, 'acougue'), v = b && one(set);
  if (!v) bad.push('nenhum açougue'); else {
    const got = kind => { const n0 = led.length; for (const k of ['sebo', 'chifre_boi']) { clear('b:' + b.id, k); clear(FF(f), k); } works(v, 'acougueiro', b); if (!abate(v, b, kind)) bad.push(`o ${kind} não foi abatido`); live(20, null, () => !v.carry); return ['couro', 'sebo', 'chifre_boi'].map(k => nasce(n0, k, 'abate')); };
    const porco = got('porco'), ov = got('ovelha'), boi = got('vaca'); say.push(`do boi ${boi[0]} couro, ${boi[1]} sebo, ${boi[2]} chifre; da ovelha ${ov.join(', ')}; do porco ${porco.join(', ')}`);
    if (!(boi[1] > 0 && boi[2] > 0 && ov[1] > 0 && ov[2] === 0 && porco[1] === 0 && porco[2] === 0)) bad.push('o que cada bicho deixa');
    // (and to the store: the hooks emptied, a good a trip)
    const a0 = ['couro', 'sebo', 'chifre_boi'].map(k => (E.GOODS[k] ? has(FF(f), k) : 0)); const trips = [];
    works(v, 'acougueiro', b); let last = null; live(240, () => { well(v); if (v.role !== 'acougueiro' || v.job !== b.id) works(v, 'acougueiro', b); if (!v.task || !['haul', 'deliver', 'carga'].includes(v.task.type)) { G.Vg.endTask(v); god(() => (v.carry ? H.setTask(v, { type: 'deliver', pri: 1 }) : E.jobTask(v, H))); } if (v.task && v.task.type === 'haul' && v.task !== last) { last = v.task; trips.push(v.task.keys && v.task.keys[0]); } }, () => !['couro', 'sebo', 'chifre_boi'].some(k => D.get('b:' + b.id, k) > 0.01) && !v.carry);
    const a1 = ['couro', 'sebo', 'chifre_boi'].map(k => (E.GOODS[k] ? r2(has(FF(f), k)) : 0)); say.push(`no armazém: couro ${a0[0]} → ${a1[0]}, sebo ${a0[1]} → ${a1[1]}, chifre ${a0[2]} → ${a1[2]} em ${trips.length} idas (${trips.join(', ')})`);
    if (!(a1[1] > a0[1] && a1[2] > a0[2])) bad.push('o açougueiro não os levou ao armazém');
    // (the store full of tallow: the butcher is not sent to haul for ever what does not fit, and the hooks do not grow without end)
    // (twenty beasts in a row, asked and hauled by the game's own door: no hide is lost, with the store full of tallow or of horn or of neither; the fat nobody wants is
    // not kept; and the trips for the hide are as many as ever, a few more for the rest: L-2429)
    if (G.Fontes) { const ref = 'b:' + b.id, idas = kind => cheio => { for (const k of ['couro', 'sebo', 'chifre_boi']) { clear(ref, k); clear(FF(f), k); if (cheio.includes(k)) give(FF(f), k, 1e6); } let couro = 0, n = 0;
        for (let i = 0; i < 20; i++) { god(() => { const r = D.make(ref, 'couro', 2, { code: 'teste', by: v.id, part: true }); if (r.ok) couro += r.n; Fo.abate(b, kind, v, f); }); for (let j = 0; j < 4; j++) { G.Vg.endTask(v); well(v); if (v.carry) clear('v:' + v.id, v.carry.k); god(() => E.jobTask(v, H)); const t = v.task; if (!t || t.type !== 'haul') break; const k = t.keys.find(q => D.free(ref, q) > 1e-6); n++; god(() => D.move(ref, FF(f), k, Math.min(D.free(ref, k), G.Vg.cap(v) + 2), { code: 'recolher', by: v.id, part: true })); } }
        return { couro, n, resto: D.list(ref) }; };
      works(v, 'acougueiro', b); S().time = 0.3; const cur = [...S().buildings.values()].find(q => q.type === 'curral' && q.built && V.facOfSet(q.set) === f.id); if (!cur) bad.push('nenhum curral'); else god(() => { for (let i = 0; i < 9; i++) G.Animals.spawn('vaca', cur.x + 1, cur.y + 1, { state: 'pen', pen: cur.id, grown: 1 }); E.penDirty(); }); // (a next beast always waiting: he goes to the store only with his hooks full)
      for (const [kind, cheio] of [['vaca', []], ['vaca', ['sebo']], ['vaca', ['chifre_boi']], ['ovelha', ['sebo']]]) { const r = idas(kind)(cheio); say.push(`vinte (${kind}), o armazém ${cheio.length ? 'cheio de ' + cheio : 'vazio'}: ${r.couro} couros em ${r.n} idas, nos ganchos ${JSON.stringify(r.resto)}`); if (r.couro < 40 - 1e-6) bad.push('o couro perdido atrás do sebo'); if (r.n > 12) bad.push('idas a mais'); if (cheio.some(k => r.resto[k] > 0)) bad.push('guarda-se o que ninguém quer'); } }
  }
  FIM('f1 o abate: o sebo e o chifre do boi, o sebo da ovelha, pelo livro, até ao armazém', bad, say.join('; '));
}

const cais = f => { const b = [...S().buildings.values()].filter(q => q.type === 'doca' && q.built && V.facOfSet(q.set) === f.id).sort(byId)[0]; const s = b && S().ships.find(q => q.dock === b.id && q.kind === 'pesca'); return b && s ? [b, s] : null; };
const descarrega = (b, s, k, n) => { s.cargo = n; s.catchKind = k; s.landed = 0; s.st = 'unload'; s.t = 0; s.uq = 0; for (const v of S().villagers.values()) if (v.aboard === s.id) v.aboard = 0; live(3, null, () => !s.cargo); };
if (on('f2')) {
  open(); const bad = [], say = []; const f = fac('nordico'), C = cais(f);
  if (!C) bad.push('nenhum cais com barco'); else {
    const [b, s] = C, set = S().settlements.get(b.set); for (const k of goods) clear(FF(f), k); clear(FF(f), 'food'); give(FF(f), 'food', 60, 'peixe'); b.figado = 0; const n0 = led.length;
    descarrega(b, s, 'garoupa', 10); const magro = b.figado || 0; descarrega(b, s, 'bacalhau', 10); const d1 = b.figado || 0; descarrega(b, s, 'arenque', 10); const d2 = b.figado || 0;
    say.push(`o barril do cais: dez garoupas → ${magro}; dez bacalhaus → ${d1}; dez arenques → ${d2}`); if (magro !== 0 || !(d1 > 0) || !(d2 > d1)) bad.push('o barril não se encheu pelo peixe gordo');
    const v = [...S().villagers.values()].filter(q => q.role === 'pescador' && q.job === b.id && grown(q, set)).sort(byId)[0] || one(set); let doing = null, antes = [0, d2], queda = null;
    if (v && G.Fontes) { works(v, 'pescador', b); v.boat = 0; by(v, b); S().time = 0.3;
      live(150, () => { well(v); if (!v.task) { b.crates = []; god(() => E.jobTask(v, H)); } const n1 = nasce(n0, 'oleo', 'escuma'); if (n1 > antes[0]) queda = r2(antes[1] - b.figado) - r2(n1 - antes[0]); antes = [n1, b.figado]; if (v.task && v.task.do === 'oleo' && v.task.st) doing = v.act + ' «' + E.taskText(v, v.task) + '»'; }, () => D.get(FF(f), 'oleo') > 0.5);
      say.push(`${v.name} ${doing || 'não escumou'}: ${nasce(n0, 'oleo', 'escuma')} de óleo («escuma»), o armazém ${has(FF(f), 'oleo')}, o barril ${b.figado}`);
      if (!(nasce(n0, 'oleo', 'escuma') >= 1) || !(D.get(FF(f), 'oleo') >= 1) || queda === null || Math.abs(queda) > 0.01) bad.push(`o óleo escumado e o que saiu do barril não batem (${queda})`);
      give(FF(f), 'oleo', 30); b.figado = 0; descarrega(b, s, 'bacalhau', 10); if (b.figado) bad.push('o barril enche-se com óleo de sobra'); b.figado = 2; if (Fo.podeEscumar(v, b)) bad.push('escuma-se com óleo de sobra'); b.figado = 0;
    } else bad.push(`em cem peixes gordos, ${nasce(n0, 'oleo')} de óleo`);
  }
  FIM('f2 o barril do cais: o óleo do peixe gordo, escumado por um pescador', bad, say.join('; '));
}

if (on('f3')) {
  open(); const bad = [], say = []; const f = fac('nordico'), set = cap(f); const b = casa(set, 'salga'), v = b && one(set);
  if (!v) bad.push('nenhuma salga'); else {
    const ref = 'b:' + b.id; const salt = of => { clear(ref, 'food'); give(ref, 'sal', 2); give(ref, 'food', 8, of); const n0 = led.length; let k = 0; live(60, () => { well(v); if (v.role !== 'salgador' || v.job !== b.id) works(v, 'salgador', b); if (!v.task || v.task.do !== 'salt') { G.Vg.endTask(v); if (v.carry) clear('v:' + v.id, v.carry.k); god(() => H.setTask(v, { type: 'estate', id: b.id, do: 'salt', pri: 1 })); } k++; }, () => nasce(n0, 'bacalhau', 'salga') + nasce(n0, 'carne_seca', 'salga') > 0); return [nasce(n0, 'bacalhau', 'salga') + nasce(n0, 'carne_seca', 'salga'), nasce(n0, 'oleo', 'salga')]; };
    for (const k of goods) clear(FF(f), k); const g = Fo.gordura ? r2(Fo.gordura(f)) : 0; const p = salt('peixe'), c = salt('carne'); const keep = f.catch; f.catch = { garoupa: 40 }; const mg = salt('peixe'); f.catch = keep; give(FF(f), 'oleo', 30); const farto = salt('peixe');
    say.push(`os barcos trouxeram ${JSON.stringify(f.catch)} (${g * 100}% gordo): do peixe ${p[0]} salgado e ${p[1]} de óleo; da carne ${c[0]} e ${c[1]}; de um povo só de garoupas ${mg[0]} e ${mg[1]}; com óleo de sobra ${farto[1]}`);
    if (!(p[0] > 0 && p[1] > 0 && c[0] > 0 && c[1] === 0 && mg[0] > 0 && mg[1] === 0 && farto[1] === 0)) bad.push('o óleo da salga');
  }
  FIM('f3 a salga do peixe gordo dá o seu óleo', bad, say.join('; '));
}

const sangrar = (f, set, v) => { v.role = 'coletor'; well(v); G.Vg.endTask(v); if (v.carry) clear('v:' + v.id, v.carry.k); return god(() => G.Flora.pickTask(v, H)); };
if (on('f4')) {
  open(); const bad = [], say = []; const f = fac('asteca'), set = cap(f), v = one(set); const n0 = led.length;
  if (!G.Fontes) bad.push(`o copal: ${E.GOODS.copal ? 'há o bem' : 'não há o bem'}`); else {
    for (const k of goods) clear(FF(f), k); give(FF(f), 'food', 200, 'milho'); S().time = 0.2; by(v, [...S().buildings.values()].find(b => b.set === set.id && b.built));
    // (a tree of the copal by the town, planted by the proof's hand where the land has none near: the ready world is not asked to be a jungle)
    const near = () => [...S().trees.values()].filter(t => Fo.RESINA.asteca.de.includes(t.kind) && t.stage === 'grow' && t.size >= 0.8 && Math.abs(t.x - set.cx) < Fo.PERTO && Math.abs(t.y - set.cy) < Fo.PERTO).length; const havia = near(); let planted = 0;
    if (!havia) for (const t of [...S().trees.values()].sort((p, q) => G.dist2(p.x, p.y, v.x, v.y) - G.dist2(q.x, q.y, v.x, v.y)).slice(0, 6)) { t.kind = 'pine'; t.size = 1; t.stage = 'grow'; planted++; }
    sangrar(f, set, v); const t0 = v.task && v.task.res ? v.task.id : 0; if (!t0) bad.push(`o coletor não foi sangrar: ${JSON.stringify(v.task || null)} (quer ${Fo.quer(f, 'copal')}, comida ${r2(f.stock.food)} para ${G.Fac.pop(f.id)}, sem árvore ${JSON.stringify(S().semResina || {})}, outro ${[...S().villagers.values()].filter(o => o.task && o.task.res).map(o => o.name).join(', ') || 'ninguém'}, ${v.age | 0} anos, carga ${JSON.stringify(v.carry || null)})`); let words = null;
    const other = one(set, [v]); if (Fo.tarefa(other, H)) bad.push('dois a sangrar ao mesmo tempo');
    live(90, () => { well(v); if (v.task && v.task.res && v.task.st === 2) words = v.act + ' «' + G.Flora.taskText(v, v.task) + '»'; if (!v.task || !(v.task.res || v.task.type === 'deliver' || v.task.type === 'carga')) { if (v.carry) { G.Vg.endTask(v); god(() => H.setTask(v, { type: 'deliver', pri: 1 })); } } }, () => D.get(FF(f), 'copal') > 0.5);
    say.push(`${havia} árvore(s) de resina perto${planted ? ` (${planted} postas pela prova)` : ''}; ${v.name} ${words || 'não sangrou'} → ${nasce(n0, 'copal', 'resina')} de copal, o armazém ${has(FF(f), 'copal')}; a árvore ${t0 && S().trees.get(t0) && Fo.descansa(S().trees.get(t0)) ? 'descansa' : 'NÃO descansa'}`);
    if (!(nasce(n0, 'copal', 'resina') >= 1) || !(D.get(FF(f), 'copal') >= 1) || !(t0 && Fo.descansa(S().trees.get(t0)))) bad.push('a resina');
    clear(FF(f), 'food'); if (Fo.tarefa(other, H)) bad.push('sangra-se com o povo com fome'); give(FF(f), 'food', 200, 'milho'); clear(FF(f), 'copal'); give(FF(f), 'copal', 30); if (Fo.tarefa(other, H)) bad.push('sangra-se com copal de sobra');
    const g = fac('nordico'), w = one(cap(g)); give(FF(g), 'food', 200, 'trigo'); if (Fo.tarefa(w, H)) bad.push('um nórdico sangra o copal');
  }
  FIM('f4 o copal: uma árvore sangrada por um coletor asteca, e a árvore descansa', bad, say.join('; '));
}

if (on('f5')) {
  open(); const bad = [], say = []; const Q = f => ['azeite', 'oleo', 'sebo', 'cera', 'copal'].filter(k => Fo.quer && Fo.quer(f, k) > 0).join('+') || 'nada';
  if (!G.Fontes) bad.push('não há a conta'); else {
    for (const f of S().factions.values()) for (const k of goods) clear(FF(f), k); const q = c => Q(fac(c)); say.push(`sem nada: ${['egipcio', 'asteca', 'nordico', 'romano'].map(c => `${c} ${q(c)}`).join(', ')}`);
    if (q('asteca') !== 'copal' || q('nordico') !== 'azeite+oleo+sebo+cera' || /cera|copal/.test(q('egipcio')) || /copal/.test(q('romano'))) bad.push('o que cada povo quer sem nada');
    give(FF(fac('romano')), 'azeite', 3); give(FF(fac('nordico')), 'oleo', 3); say.push(`o romano com azeite: ${q('romano')}; o nórdico com óleo: ${q('nordico')}`); if (/oleo/.test(q('romano')) || /azeite/.test(q('nordico')) || !/sebo/.test(q('nordico'))) bad.push('o pior só na falta do melhor');
    const f = fac('nordico'), m = Fo.meta(f); give(FF(f), 'oleo', 40); if (Fo.quer(f, 'oleo') !== 0) bad.push('com óleo de sobra ainda se quer'); say.push(`a meta do nórdico: ${m}`);
    // (a town taken: its tavern burns by the custom of who built it, and that is wanted too — and bled for —: L-2420b; and who needs a good for another thing says it at the door)
    { const A = fac('asteca'), N = fac('nordico'), ta = casa(cap(A), 'taverna', G.Escala.n0('taverna')), tn = casa(cap(N), 'taverna', G.Escala.n0('taverna')); for (const k of goods) { clear(FF(A), k); clear(FF(N), k); } const s0 = ta.style, s1 = tn.style; ta.style = 'nordico'; tn.style = 'asteca'; const a = q('asteca'), n = q('nordico'), r = !!Fo.resinaDe(N); ta.style = s0; tn.style = s1;
      say.push(`o asteca com uma taverna do norte: ${a}; o nórdico com uma do lago: ${n}${r ? ', e sangra o copal' : ''}`); if (!/oleo/.test(a) || !/sebo/.test(a) || !/copal/.test(n) || !r || Fo.resinaDe(N)) bad.push('a taverna da cidade tomada'); if (Fo.quer(fac('egipcio'), 'chifre_boi') || !(Fo.quer(fac('romano'), 'chifre_boi') > 0)) bad.push('o chifre de quem não tem a lanterna');
      const E0 = fac('egipcio'); give(FF(E0), 'azeite', 3); const antes = Fo.quer(E0, 'sebo'); let pede = 5; Fo.pede('teste', (g, k) => (g === E0 && k === 'sebo' ? pede : 0)); const com = Fo.quer(E0, 'sebo'); pede = 0; say.push(`o egípcio com azeite quer ${antes} de sebo; com quem lho peça para outra coisa, ${com}`); if (antes !== 0 || com !== 5) bad.push('a porta de quem pede'); }
    if (Object.values(At.LUZ).some(P => [P.oleos, P.velas, P.velasRico, P.resinas].some(L => (L || []).some(k => !E.GOODS[k])))) bad.push('uma luz que queima o que não é um bem do mundo');
  }
  FIM('f5 cada povo quer só o que arde na sua luz', bad, say.join('; '));
}

// a tavern of a people, its keeper with coins, its store full of everything that burns (and the shelf with the day's food, drink and firewood: what is
// left to buy is the light): the evening, by the ledger
const casaDeBanda = set => [...S().buildings.values()].filter(q => q.set === set.id && q.built && G.BDEF[q.type].housing).sort(byId)[0];
function noite(civ, stock, rica) {
  const f = fac(civ), set = cap(f), b = casa(set, 'taverna', G.Escala.n0('taverna')); if (!b) return null; let k = T.keeperOf(b); if (!k) { k = one(set); works(k, 'taverneiro', b); }
  const lar = rica ? S().buildings.get(k.home) || casaDeBanda(set) : null; if (lar) { k.home = lar.id; lar.elite = 1; G.Space.planNow(lar); if (lar.ip) lar.ip.q = 2; } // (a rich keeper: the wax before the tallow, the resin on the embers)
  for (const g of goods) { clear(FF(f), g); clear('b:' + b.id, g); } clear('b:' + b.id, 'wood'); clear(FF(f), 'wood'); if (stock) { for (const g of goods) give(FF(f), g, 4); give(FF(f), 'wood', 60); give('b:' + b.id, 'food', 9, 'trigo'); give('b:' + b.id, 'wood', 3); for (const g of ['cerveja', 'vinho', 'mel', 'pulque']) if (E.GOODS[g]) give('b:' + b.id, g, 1); /* (a small shelf holds twenty) */ } give(FF(f), 'food', 60, 'trigo'); if (E.coinage(f.id)) give(E.coinRef(k), 'moedas', 200);
  S().time = 0.3; const n0 = led.length; const ref = 'b:' + b.id; let luz = null, dark = null, x = null;
  const seen = {}; live(G.DAY_LEN * 0.58, j => { well(k); if (k.role !== 'taverneiro' || k.job !== b.id) { k.role = 'taverneiro'; k.job = b.id; }
    // (the morning's shopping insisted on, by the game's own errand: the water of the house, a fright do not take the whole day)
    if (!T.aberta(b) && S().time < 0.55 && j % 5 === 0 && !(k.task && ['abastecer', 'carga'].includes(k.task.type))) { if (k.carry) clear('v:' + k.id, k.carry.k); G.Vg.endTask(k); god(() => T.task(k, b, f, H)); }
    if (!stock) for (const g of goods.concat('wood')) { if (D.get(ref, g) > 0.01) clear(ref, g); if (D.get(FF(f), g) > 0.01) clear(FF(f), g); }
    if (j % 100 === 0 && T.aberta(b) && G.isNight()) { const L = T.luz(b); if (L) luz = L; const w = At.within(b).luz; dark = w ? w.why : 'nada'; x = w; } });
  for (const e of led.slice(n0)) if (e.from === ref && e.to[0] === '@' && /^(vela|lamparina|lenha|ocote|resina-queimada)$/.test(e.c)) seen[`${e.k} «${e.c}»`] = r2((seen[`${e.k} «${e.c}»`] || 0) + e.n);
  return { b, f, seen, luz, why: dark, x, compra: r2(led.slice(n0).filter(e => e.to === 'v:' + k.id && e.from === FF(f)).reduce((t, e) => t + e.n, 0)) };
}
if (on('f6')) {
  const bad = [], say = []; const own = { asteca: /^(wood «(lenha|ocote)»|(copal|incenso) «resina-queimada»)$/, nordico: /^(wood «lenha»|(oleo|sebo) «lamparina»|(sebo|cera) «vela»)$/, romano: /^(wood «lenha»|azeite «lamparina»|(sebo|cera) «vela»)$/, egipcio: /^(wood «lenha»|(azeite|sebo) «lamparina»)$/ };
  for (const civ of ['asteca', 'nordico', 'romano', 'egipcio']) { open(); const r = noite(civ, true); if (!r) { bad.push(`${civ}: nenhuma taverna`); continue; } const ks = Object.keys(r.seen).sort();
    say.push(`${civ}: queimou ${ks.map(k => `${r.seen[k]} ${k}`).join(', ') || 'nada'}`); const errado = ks.filter(k => !own[civ].test(k)); if (errado.length) bad.push(`${civ} queima ${errado.join(', ')}, que o seu povo não acende`); if (!ks.some(k => /lamparina|vela|ocote/.test(k))) bad.push(`${civ}: nenhuma luz na noite`);
    if (civ === 'asteca' && !(r.x && r.x.tocha)) bad.push('asteca: nenhum ocote aceso na sala'); if (civ === 'nordico' && !(r.x && r.x.oleo === 'oleo')) bad.push('nórdico: a pedra-sabão sem o óleo do peixe'); }
  open(); { const r = noite('asteca', true, true), ks = r ? Object.keys(r.seen).sort() : []; say.push(`a asteca do taverneiro rico: queimou ${ks.map(k => `${r.seen[k]} ${k}`).join(', ') || 'nada'}, o braseiro ${r && r.x && r.x.braseira ? 'com ' + r.x.braseira.resina : 'apagado'}`); if (!ks.includes('copal «resina-queimada»') || !ks.includes('wood «ocote»') || ks.some(k => !own.asteca.test(k)) || !(r.x && r.x.braseira && r.x.braseira.resina === 'copal')) bad.push('asteca rica: o copal do braseiro'); }
  open(); const z = noite('nordico', false); if (z) { const ks = Object.keys(z.seen); say.push(`o nórdico sem nada no armazém: queimou ${ks.join(', ') || 'nada'}, a sala: ${z.why || 'nada que queimar'}`); if (ks.length || (z.x && (z.x.oleo || z.x.cera || z.x.acesa))) bad.push('uma luz sem nada que queimar'); }
  FIM('f6 a taverna de cada povo queima o que o seu povo acende (L-2255)', bad, say.join('; '));
}

if (on('f7')) {
  open(); const bad = [], say = []; const casaDe = civ => [...S().buildings.values()].filter(b => b.built && G.BDEF[b.type].housing && V.facOfSet(b.set) === fac(civ).id && G.Space.planNow(b)).sort(byId)[0]; const vazio = (f, b) => { for (const k of goods.concat('wood', 'chifre', E.GOODS.chifre_boi ? 'chifre_boi' : 'chifre')) { clear(FF(f), k); clear('h:' + b.id, k); } };
  const le = b => { At.flush(); const W = At.within(b); return (W && W.luz) || {}; };
  { const f = fac('nordico'), b = casaDe('nordico'); vazio(f, b); bolsa(b, 0); const L = []; give(FF(f), 'azeite', 2); L.push(le(b).oleo); if (E.GOODS.sebo) give(FF(f), 'sebo', 2); L.push(le(b).oleo); const vela = le(b).velaDe; give(FF(f), 'oleo', 2); L.push(le(b).oleo); const w = le(b); say.push(`a pedra-sabão do norte: só azeite → ${L[0]}; com sebo → ${L[1]} (e a vela, de ${vela}); com o óleo do peixe → ${L[2]}: «${w.why}»`);
    if (L.join() !== 'azeite,sebo,oleo' || w.luz !== 'lamparina-foca' || vela !== 'sebo') bad.push('a lamparina do norte'); }
  { const f = fac('romano'), b = casaDe('romano'); vazio(f, b); if (E.GOODS.sebo) give(FF(f), 'sebo', 2); give(FF(f), 'cera', 2); bolsa(b, 0); const pobre = le(b).velaDe; bolsa(b, 2); const rica = le(b).velaDe; give(FF(f), 'chifre', 2); const rino = !!le(b).lanterna; clear(FF(f), 'chifre'); if (E.GOODS.chifre_boi) give(FF(f), 'chifre_boi', 2); const boi = le(b).lanterna; bolsa(b, 0); const sem = !!le(b).lanterna;
    say.push(`o romano: a vela da casa pobre de ${pobre}, a da rica de ${rica}; a lanterna com o chifre do rinoceronte ${rino ? 'acende' : 'não'}, com o do boi «${boi ? boi.why : 'não'}», na casa pobre ${sem ? 'acende' : 'não'}`); if (pobre !== 'sebo' || rica !== 'cera' || rino || !boi || sem) bad.push('a vela e a lanterna do romano'); }
  { const f = fac('asteca'), b = casaDe('asteca'); vazio(f, b); give(FF(f), 'wood', 20); bolsa(b, 2); const a = le(b).braseira; if (E.GOODS.copal) give(FF(f), 'copal', 2); const c = le(b).braseira; say.push(`o braseiro asteca: «${a ? a.why : 'nenhum'}» → «${c ? c.why : 'nenhum'}»`); if (!a || a.incenso || !c || !c.incenso || !/copal/.test(c.why)) bad.push('o copal no braseiro'); }
  FIM('f7 a luz que se vê segue o que há', bad, say.join('; '));
}

if (on('f8')) {
  open(); const bad = [], say = []; const FU = G.Build3D.FURN; const it = { id: 'px', kind: 'prateleira-parede', w: 1.1, d: 0.24, h: 0.42, x: 1, z: 1, rot: 0 };
  // (the pieces of the shelf on a pencil that only writes down what it is asked to draw: over the board, what stands on it)
  const desenha = (fill, look) => { const L = []; const F = { hv: k => ((k * 7919) % 97) / 97, box: (x, y, z, w, h, d, c, m) => L.push({ y, c, m }), cyl: (x, y, z, r, h, c, m) => L.push({ y, c, m }) }; FU['prateleira-parede'](F, it, { ceil: 2.6, fill, look }); return L.filter(q => q.y >= 0.139); };
  const look = civ => ({ civ, barro: true }); const vazia = desenha(0, look('nordico')).length, nada = desenha(undefined, null).length, meia = desenha(0.4, look('romano')), cheia = desenha(1, look('romano')), as = desenha(1, look('asteca')), mad = desenha(1, { civ: 'nordico', barro: false });
  const cor = L => (L[0] ? L[0].c.map(Math.round).join(',') : '-'); say.push(`vazia ${vazia} peças em cima, sem se saber ${nada}, a meio ${meia.length}, cheia ${cheia.length}; o barro romano ${cor(cheia)}, o asteca ${cor(as)}; sem oleiro ${mad.length ? mad[0].m + ' ' + cor(mad) : 'nada'}`);
  if (vazia || nada || !(meia.length > 0 && cheia.length > meia.length) || cor(cheia) === cor(as) || !mad.length || mad.some(q => q.m === 'mud') || cheia.some(q => q.m !== 'mud')) bad.push('os potes da prateleira');
  FIM('f8 a prateleira da parede mostra o que a casa guarda, no barro do povo (L-2257)', bad, say.join('; '));
}

if (on('f9')) {
  open(); live(G.DAY_LEN * 1.1); const bad = []; const L = [...S().buildings.values()].filter(b => b.built && b.type !== 'ruin').sort(byId); const a = L.map(b => [b.id, b.type, G.Movel3D.rico(b)]); const txt = G.Save.serialize(); G.Save.apply(JSON.parse(txt)); G.Main.mode = 'game';
  const muda = a.filter(([id, , r]) => S().buildings.get(id) && G.Movel3D.rico(S().buildings.get(id)) !== r); const by2 = {}; for (const [, t] of muda) by2[t] = (by2[t] || 0) + 1; const um = a.filter(([id, , r]) => { const b = S().buildings.get(id); return b && At.rich(b) !== r; }).length;
  if (muda.length) bad.push(`${muda.length} prédios com outro móvel depois do load: ${JSON.stringify(by2)}`); if (um) bad.push(`${um} prédios com uma riqueza no móvel e outra na decoração`);
  FIM('f9 o móvel de um prédio sem dono não muda num load (L-2259)', bad, `${a.length} prédios, ${muda.length} mudaram de móvel, ${um} fora da conta da decoração`);
}

if (on('f10')) {
  open(); const bad = [], say = []; const X = G.Expe, METAIS = ['ferro', 'cobre', 'estanho', 'prata']; const f = fac('nordico'); const conhece = f.tech.known; const tech = L => { f.tech.known = Object.assign({}, conhece, { bronze: undefined, ferro: undefined, moeda: undefined }); for (const k of ['bronze', 'ferro', 'moeda']) delete f.tech.known[k]; for (const k of L) f.tech.known[k] = S().day; };
  const ores = S().ores, sem = () => { S().ores = ores.filter(() => false); }; const stk = o => { for (const k of ['minerio', 'cobre', 'estanho', 'prata']) { clear(FF(f), k); if (o[k]) give(FF(f), k, o[k]); } }; const pr = () => X.pressure(f); const diz = p => METAIS.map(k => `${k} ${r2(p[k] || 0)}`).join(', ');
  sem(); stk({}); tech([]); const nada = pr(); tech(['bronze']); const br = pr(); tech(['bronze', 'ferro']); const fe = pr(); stk({ cobre: 20, estanho: 12, minerio: 20 }); const farto = pr(); stk({}); tech(['moeda']); const mo = pr(); f.tech.known = conhece; S().ores = ores;
  say.push(`sem as artes: ${diz(nada)}; com o bronze: ${diz(br)}; com o ferro: ${diz(fe)}; com os metais no armazém: ${diz(farto)}; com a moeda de prata: ${diz(mo)}`);
  if (METAIS.some(k => nada[k]) || br.ferro || !(br.cobre > 0 && br.estanho > 0) || !(fe.ferro > fe.cobre && fe.cobre > 0) || METAIS.slice(0, 3).some(k => farto[k]) || !(mo.prata > 0) || mo.ferro) bad.push('o que cada povo procura');
  if (X.metal) { const m = X.metal(br); if (m.k !== 'cobre' && m.k !== 'estanho') bad.push('o metal que mais falta ao bronze: ' + m.k); }
  // (and where they go: a known vein of tin over the water pulls the people of the bronze there, and says why)
  FIM('f10 a expedição procura o metal que falta (T-2312)', bad, say.join('; '));
}

if (on('f11')) {
  // (an errand insisted on: the world calls the hand away — the water of the house, the boat —, and it is given again, till the moment asked)
  const insiste = (v, dar, faz, ate) => { dar(); return live(90, () => { well(v); if (!faz(v.task)) { if (v.carry) clear('v:' + v.id, v.carry.k); G.Vg.endTask(v); dar(); } }, () => ate(v.task)); }; const eOleo = t => !!t && t.do === 'oleo', eRes = t => !!t && !!t.res;
  const bad = [], say = []; const load = () => { const txt = G.Save.serialize(); G.Save.apply(JSON.parse(txt)); G.Main.mode = 'game'; };
  if (!G.Fontes) bad.push('não há as fontes'); else {
    // (a save in the middle of a skimming: an errand is not in a save — the world gives it again —; the barrel as it was, no oil born, and born once after)
    open(); { const f = fac('nordico'), C = cais(f); const [b] = C, set = S().settlements.get(b.set); for (const k of goods) clear(FF(f), k); b.figado = 2; let v = one(set); works(v, 'pescador', b); by(v, b); S().time = 0.3; const n0 = led.length; const escuma = (q, d) => () => { d.escuma = q.id; god(() => H.setTask(q, { type: 'redes', do: 'oleo', dock: d.id, pri: 0.8, st: 0, dur: 9 })); }; const aMeio = (q, d) => insiste(q, escuma(q, d), eOleo, t => eOleo(t) && t.st === 1 && q.actT > 3);
      aMeio(v, b); b.figado = 2; const id = v.id, bid = b.id, meio = !!(v.task && v.task.st === 1); load(); v = S().villagers.get(id); const b2 = S().buildings.get(bid); const volta = b2.figado === 2 && !nasce(n0, 'oleo') && Fo.podeEscumar(v, b2); insiste(v, () => { if (!eOleo(v.task)) escuma(v, b2)(); }, eOleo, () => nasce(n0, 'oleo', 'escuma') > 0);
      say.push(`o save no meio da escuma: ${meio && volta ? 'o barril fica como estava, e escuma-se outra vez' : 'PERDEU-SE'}, ${nasce(n0, 'oleo', 'escuma')} de óleo, o barril ${b2.figado}`); if (!meio || !volta || nasce(n0, 'oleo', 'escuma') !== 1 || b2.figado !== 1) bad.push('o save no meio da escuma');
      // (who skims dies in the middle: the barrel keeps its oil, another may)
      b2.figado = 2; clear('v:' + v.id, 'oleo'); works(v, 'pescador', b2); by(v, b2); const n1 = led.length; aMeio(v, b2); b2.figado = 2; const w = one(S().settlements.get(b2.set), [v]); const preso = !Fo.podeEscumar(w, b2); god(() => V.kill(v, 'teste')); live(2); const livre = Fo.podeEscumar(w, b2);
      say.push(`quem escuma morre no meio: ${preso ? 'o outro esperava' : 'O OUTRO NÃO ESPERAVA'}, ${livre ? 'agora pode' : 'NÃO PODE'}, o barril ${b2.figado}, ${nasce(n1, 'oleo')} nascido`); if (!preso || !livre || b2.figado !== 2 || nasce(n1, 'oleo')) bad.push('a morte no meio da escuma');
      // (the quay falls with somebody on the way to it)
      works(w, 'pescador', b2); by(w, b2); aMeio(w, b2); const n2 = led.length; god(() => V.removeBuilding(b2)); live(12, () => well(w)); if ((w.task && w.task.do === 'oleo') || nasce(n2, 'oleo')) bad.push('o cais caiu, e a escuma ficou'); say.push('o cais cai: a tarefa acaba, nenhum óleo nasce'); }
    // (the tree: a save in the middle; and burnt in the middle by the god)
    open(); { const f = fac('asteca'), set = cap(f); let v = one(set); for (const k of goods) clear(FF(f), k); give(FF(f), 'food', 200, 'milho'); S().time = 0.2; by(v, [...S().buildings.values()].find(b => b.set === set.id && b.built)); for (const t of [...S().trees.values()].sort((p, q) => G.dist2(p.x, p.y, v.x, v.y) - G.dist2(q.x, q.y, v.x, v.y)).slice(0, 6)) { t.kind = 'pine'; t.size = 1; t.stage = 'grow'; }
      const meio = (g, s) => insiste(v, () => sangrar(g, s, v), eRes, t => eRes(t) && t.st === 2 && v.actT > 2); const n0 = led.length; const m1 = meio(f, set); const id = v.id, tid = v.task && v.task.id; load(); v = S().villagers.get(id); const volta = !!tid && !nasce(n0, 'copal') && !Fo.descansa(S().trees.get(tid)); insiste(v, () => { if (!eRes(v.task)) sangrar(fac('asteca'), S().settlements.get(v.set), v); }, eRes, () => nasce(n0, 'copal') > 0); load(); const M = S().sangria || {}, dorme = Object.keys(M).length === 1;
      say.push(`o save no meio da sangria: ${m1 && volta ? 'a árvore fica por sangrar, e sangra-se outra vez' : 'PERDEU-SE'}, ${nasce(n0, 'copal')} de copal, a árvore ${dorme ? 'descansa também depois do load' : 'ESQUECEU-SE'}`); if (!m1 || !volta || nasce(n0, 'copal') !== 1 || !dorme) bad.push('o save no meio da sangria');
      v = S().villagers.get(id); clear('v:' + id, 'copal'); clear(FF(fac('asteca')), 'copal'); const n1 = led.length; const m2 = meio(fac('asteca'), S().settlements.get(v.set)); const t = v.task && S().trees.get(v.task.id); if (t) god(() => G.Nature.removeTree(t)); live(3, () => well(v)); if (!m2 || nasce(n1, 'copal') || (v.task && v.task.res)) bad.push('a árvore some no meio'); say.push(`a árvore some no meio: ${nasce(n1, 'copal')} de copal, a tarefa acaba`); }
    // (the god takes the oil of a tavern alight; and an old save's night, with no good said)
    open(); { const r = noite('nordico', true); const b = r && r.b; const op = b && T.dia(b); if (op) { const d = op.data; d.vela = At.VELA; d.velaT = S().clock; delete d.velaK; d.oleo = T.OLEO; d.oleoT = S().clock; delete d.oleoK; const L = T.luz(b); if (L.velaK !== 'cera' || L.oleoK !== 'azeite') bad.push('a noite de um save de antes'); say.push(`a noite de um save de antes: a vela de ${L.velaK}, a lamparina de ${L.oleoK}`);
        // (the hand of the god empties the shelf with the lamp alight: it goes out, nothing is burnt that is not there)
        const ref = 'b:' + b.id; d.oleo = T.OLEO; d.oleoK = 'oleo'; for (const k of goods) clear(ref, k); const n3 = led.length; S().time = 0.8; live(T.QUEIMA * 3, () => { for (const k of goods) if (D.get(ref, k) > 0) clear(ref, k); }, () => !(T.luz(b) && T.luz(b).azeite > 0)); const g = T.luz(b), q = led.slice(n3).filter(e => e.from === ref && e.c === 'lamparina').length; say.push(`o deus esvazia a prateleira com a lamparina acesa: ${g && !(g.azeite > 0) ? 'apaga-se' : 'CONTINUA'}, queimado ${q}`); if (!g || g.azeite > 0 || q) bad.push('a lamparina acesa sem óleo');
        // (and the store of the people full, the shelf empty, in the dark: nobody went for it, and the lamp is not drawn burning)
        give(FF(r.f), 'oleo', 4); d.oleoT = undefined; d.oleoK = undefined; S().time = 0.76; live(T.QUEIMA * 1.3, () => clear(ref, 'oleo')); if (At.flush) At.flush(); const w = At.within(b).luz, dito = w ? w.why : 'nada'; say.push(`o armazém cheio de óleo e a prateleira vazia, no escuro: a lamparina ${w && w.oleo ? 'ACESA' : 'apagada'}, a conta da noite ${JSON.stringify(T.luz(b))}`); if (!T.luz(b) || (w && w.oleo)) bad.push('a lamparina desenhada acesa sem ter sido cheia: ' + dito);
        // (what last night left, less than a whole lamp of it, and nobody went to the store: it is put in the lamp, and burns down; a drop of it is not, L-2424)
        const resto = n => { for (const k of goods) clear(ref, k); give(ref, 'oleo', n); d.oleoT = undefined; d.oleoK = undefined; d.oleo = 0; S().time = 0.76; const n5 = led.length; live(T.QUEIMA * 1.6); return [T.luz(b) ? T.luz(b).azeite : null, r2(led.slice(n5).filter(e => e.from === ref && e.c === 'lamparina').reduce((t, e) => t + e.n, 0) * 100) / 100]; };
        const R1 = resto(0.19), R2 = resto(0.02); say.push(`o resto da véspera, 0,19 de óleo: a lamparina a ${R1[0]}, queimado ${R1[1]}; uma gota, 0,02: ${R2[0]}, queimado ${R2[1]}`); if (!(R1[0] > 0.3 && R1[0] < 0.77 && R1[1] > 0) || R2[0] !== 0 || R2[1]) bad.push('o resto da véspera'); } else say.push('a taverna já fechou'); }
    // (a whole evening looked at twice a second, the store of the people full and the shelf emptied at every instant: no lamp, no candle and no hearth is drawn burning,
    // from before the doors open to after they shut; and with the wood by it, the hearth burns: L-2427, L-2428)
    open(); { const f = fac('nordico'), set = cap(f), b = casa(set, 'taverna', G.Escala.n0('taverna')), ref = 'b:' + b.id; let k = T.keeperOf(b); if (!k) { k = one(set); works(k, 'taverneiro', b); } for (const g of goods) { clear(FF(f), g); give(FF(f), g, 6); } give(FF(f), 'food', 60, 'trigo'); give(FF(f), 'wood', 60); if (E.coinage(f.id)) give(E.coinRef(k), 'moedas', 200);
      let abriu = 0, luz = 0, fogo = 0, porta = 0, olhos = 0; S().time = 0.52; live(G.DAY_LEN * 0.42, j => { well(k); if (k.role !== 'taverneiro' || k.job !== b.id) { k.role = 'taverneiro'; k.job = b.id; } for (const g of goods) if (D.get(ref, g) > 0) clear(ref, g); if (D.get(ref, 'wood') > 0) clear(ref, 'wood'); if (D.get(ref, 'food') < 3) give(ref, 'food', 4, 'trigo'); if (j % 5) return;
          if (At.flush) At.flush(); olhos++; const w = At.within(b).luz; if (T.aberta(b)) abriu++; if (w && w.acesa && (w.oleo || w.cera)) luz++; if (At.fire(b)) fogo++; if (At.naPorta(b)) porta++; });
      say.push(`a noite inteira com o armazém cheio e a prateleira vazia: ${olhos} olhadas, ${abriu} com a casa aberta, ${luz} com luz, ${fogo} com fogo, ${porta} com a lâmpada da porta`); if (!abriu || luz || fogo || porta) bad.push('uma luz do armazém, ou um fogo sem lenha'); }
    open(); { const r = noite('nordico', true); if (r && r.b) { const b = r.b; S().time = 0.7; give('b:' + b.id, 'wood', 2); if (At.flush) At.flush(); const f1 = T.aberta(b) && !!At.fire(b); clear('b:' + b.id, 'wood'); if (At.flush) At.flush(); const f2 = !!At.fire(b); say.push(`a lareira com a lenha comprada: ${f1 ? 'acesa' : 'APAGADA'}; sem ela: ${f2 ? 'ACESA' : 'apagada'}`); if (!f1 || f2) bad.push('a lareira e a lenha'); } }
  }
  FIM('f11 os casos ruins', bad, say.join('; '));
}
if (on('f12')) {
  open(); const bad = [], say = []; const f = fac('nordico'), set = cap(f), b = casa(set, 'taverna', G.Escala.n0('taverna')); let k = b && T.keeperOf(b); if (b && !k) { k = one(set); works(k, 'taverneiro', b); }
  if (!b || !k) bad.push('nenhuma taverna'); else {
    const ref = 'b:' + b.id, LZ = ['oleo', 'azeite', 'sebo', 'cera']; S().time = 0.3; clear(FF(f), 'mel'); give(FF(f), 'mel', 40); if (E.coinage(f.id)) give(E.coinRef(k), 'moedas', 200);
    // (the whole order of a morning: each trip arrived by the god's hand, the next one asked of the game)
    const manha = shelf => { for (const g of Object.keys(D.list(ref))) clear(ref, g); for (const g of goods) { clear(FF(f), g); give(FF(f), g, 4); } give(FF(f), 'food', 60, 'trigo'); give(FF(f), 'wood', 60); for (const g in shelf) give(ref, g, shelf[g], g === 'food' ? 'trigo' : undefined);
      const L = []; for (let i = 0; i < 8; i++) { if (k.carry) clear('v:' + k.id, k.carry.k); G.Vg.endTask(k); well(k); god(() => T.task(k, b, f, H)); const t = k.task; if (!t || t.type !== 'abastecer') break; L.push(t.k); god(() => D.move(FF(f), ref, t.k, t.n, { code: 'teste', part: true })); } G.Vg.endTask(k); return L; };
    // (food and nothing to drink: the drink first of all — the people's own that there is —, L-2426)
    const seca = manha({ food: 4 }); say.push(`com comida e nada que beber: ${seca.join(', ') || 'nada'}`); if (seca[0] !== 'mel') bad.push('sem nada que beber, o hidromel não foi a primeira compra');
    const curta = manha({ food: 4, wood: 2, mel: 0.2 }), nua = manha({ food: 0.5, wood: 2 }), acesa = manha({ food: 4, wood: 2, mel: 0.2, oleo: 0.3, sebo: 0.3, cera: 0.3 });
    say.push(`a despensa curta e a lamparina vazia: ${curta.join(', ') || 'nada'}; sem nada que servir: ${nua.join(', ') || 'nada'}; com a luz na prateleira: ${acesa.join(', ') || 'nada'}`);
    if (!LZ.includes(curta[0])) bad.push('a luz depois da despensa'); if (nua[0] !== 'food') bad.push('sem nada que servir, a comida não foi a primeira'); if (acesa[0] !== 'food') bad.push('com a luz na prateleira, a despensa não foi a primeira');
    // (the light that is wanting altogether before the wood that is only low; and with the doors open, nobody waiting: he goes for what the house has none of —
    // the light, a log —, and for nothing that is only low, and not when somebody waits, nor so late that he would come back to a shut door: T-2324)
    const baixa = manha({ food: 4, wood: 0.9, mel: 0.2 }); say.push(`às escuras e com pouca lenha: ${baixa.join(', ') || 'nada'}`); if (!LZ.includes(baixa[0])) bad.push('a lenha que sobra antes da luz que falta');
    if (T.aberta(b)) bad.push('a taverna já aberta de manhã');
    const pede = (hora, shelf, fila) => { for (const g of Object.keys(D.list(ref))) clear(ref, g); for (const g in shelf) give(ref, g, shelf[g], g === 'food' ? 'trigo' : undefined); S().time = hora; if (k.carry) clear('v:' + k.id, k.carry.k); G.Vg.endTask(k); well(k); const op = T.dia(b), f0 = op && op.data.fila; if (!op) return 'fechada'; for (const n of ['vela', 'oleo', 'ocote']) { delete op.data[n]; delete op.data[n + 'T']; delete op.data[n + 'K']; } op.data.fila = fila ? [one(set, [k]).id] : []; god(() => T.task(k, b, f, H)); op.data.fila = f0; const t = k.task; const r = !t ? 'nada' : t.type === 'abastecer' ? t.k : t.type; G.Vg.endTask(k); return r; };
    for (const g in { food: 1, wood: 1, mel: 1 }) if (D.get(ref, g) < 2) give(ref, g, 2, g === 'food' ? 'trigo' : undefined); S().time = 0.56; live(60, () => { well(k); if (k.role !== 'taverneiro' || k.job !== b.id) { k.role = 'taverneiro'; k.job = b.id; } }, () => T.aberta(b)); const cheia = { food: 9, wood: 2.6, mel: 2 }; const R = { escura: pede(0.62, cheia), noite: pede(0.72, cheia), fila: pede(0.72, cheia, 1), tarde: pede(0.79, cheia), acesa: pede(0.72, Object.assign({ oleo: 0.2 }, cheia)), fria: pede(0.72, { food: 9, mel: 2, oleo: 0.2 }) };
    // (and at the counter itself, lived: a lull of two seconds, not of half an evening, and he goes; the oil comes back, and the lamp is lit with it)
    { for (const g of Object.keys(D.list(ref))) clear(ref, g); for (const g in cheia) give(ref, g, cheia[g], g === 'food' ? 'trigo' : undefined); S().time = 0.6; if (k.carry) clear('v:' + k.id, k.carry.k); k.x = b.x + b.w / 2; k.y = b.y + b.h + 0.5; const op = T.dia(b); let foi = 0, luz = 0; if (op) { G.Vg.endTask(k); god(() => H.setTask(k, { type: 'atender', id: b.id, op: op.id, pri: 1, st: 0, idle: 1 })); live(60, () => { well(k); for (const id of op.data.fila.slice()) op.data.mesa[id] && (op.data.mesa[id].out = 1); op.data.fila = []; }, () => { if (k.task && k.task.type === 'abastecer') foi = 1; if (foi && T.semLuz(b) === false) luz = 1; return luz; }); }
      say.push(`ao balcão, no escuro, sem ninguém a servir: ${foi ? 'foi buscá-la' : 'FICOU'}, ${luz ? 'e trouxe-a' : 'E NÃO A TROUXE'}`); if (!foi || !luz) bad.push('o balcão às escuras'); }
    say.push(`com as portas abertas: ${Object.keys(R).map(q => `${q} → ${R[q]}`).join(', ')}`); if (!LZ.includes(R.escura) || !LZ.includes(R.noite) || R.fila !== 'atender' || R.tarde !== 'atender' || R.acesa !== 'atender' || R.fria !== 'wood') bad.push('o taverneiro da casa às escuras');
  }
  FIM('f12 a luz da noite antes da despensa (L-2423)', bad, say.join('; '));
}
console.log(fails.length ? `FALHOU: ${fails.join(', ')}` : 'TUDO PASSOU'); process.exit(fails.length ? 1 : 0);
