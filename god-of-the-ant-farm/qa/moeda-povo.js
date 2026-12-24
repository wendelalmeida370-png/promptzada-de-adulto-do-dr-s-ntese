// moeda-povo: a moeda de cada povo, do material certo (I-2, frente W; D-1170 a D-1179) — em Node.  ONLY=d1,d2 as partes; TMP=PASTA nada grava.
//  d1  a prata no mundo: em dez sementes, jazidas no seco, longe das outras e dos começos; o mundo é o mesmo de antes tirando elas
//  d2  cada um dos seis povos, pelo coletor do mundo na coletoria: sem o material não há dinheiro (a arte só não basta: troca); com ele, o
//      primeiro lote sai do armazém e entra no tesouro pelo livro, pela causa da maneira dele, na conta da tabela, com a crônica dele
//  d3  os casos ruins no meio do lote: quem o fazia morre, a mão do deus leva o material, a coletoria cai, um save e um load — nada se perde
//      nem nasce, e o lote seguinte sai certo
//  d4  o valor grande: o áureo e a manta só depois do dinheiro comum, só da sobra, nunca mais de uma moeda em quatro
//  d5  a mina: a prata (e o cobre do egípcio) só é pedida por quem conhece a moeda e a usa, e só enquanto falta; o planejador a abre
//  d6  quem ganha o dinheiro de fora: o tributo de um povo do mesmo material conta; o de outro, não; o povo que se separa leva o uso
//  d7  um save de antes (sem prata, sem a marca): abre, ganha as jazidas e guarda o dinheiro de quem já o tinha, uma vez só
//  d8  o que cada povo preza: a tabela é pura, o ouro e a prata primeiro, as penas acima do ouro no asteca, a prata acima do ouro no egípcio,
//      e o preço da feira e o do mercador a leem
//  d11 sem coletoria: pesa-se e conta-se no mercado ou no armazém, uma vez por dia; cunhar pede a forja
//  d9  o rosto: outro governante, outro cunho; o mesmo, o mesmo; o desenho são (sem número quebrado, sem letra) e o mundo igual
//  d10 nada do nada: num mundo de dez anos, toda moeda que nasceu nasceu do material, e a soma das moedas do mundo fecha com o livro
const M = require('./nodemundo.js'); const G = M.load({ qa: true, extra: ['js/feicao.js'] });
const D = G.Depot, E = G.Eco, V = G.Village, Di = G.Dinheiro;
const ONLY = process.env.ONLY ? process.env.ONLY.split(',') : null; const fails = [];
const ok = (n, c, i) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | moeda-povo ${n} | ${i}`); if (!c) fails.push(n); };
const parte = (k, fn) => { if (ONLY && !ONLY.includes(k)) return; try { fn(); } catch (e) { ok(k, false, 'quebrou: ' + (e.stack || e).toString().slice(0, 500)); } };
const CIVS = ['romano', 'grego', 'egipcio', 'nordico', 'asteca', 'classico']; const r2 = x => Math.round(x * 100) / 100;
const bad = () => QA.check().filter(q => q.sys === 'dinheiro' || (q.sev <= 2 && ['act', 'nan', 'origem', 'economia'].includes(q.sys)));
const linhas = []; D.onMove.push(e => { linhas.push(e.slice()); });
// a small world of one people of that civilization, its people knowing the coin, a tax office by the god's hand, a collector
const paz = S => { for (const q of [...S.animals.values()]) if (G.Vg.dread(q) > 0) G.Animals.remove(q); };
function povo(civ, seed) {
  M.novo({ seed: seed || 11, type: 'continente', size: 64, tribes: 1, civs: [civ] }); const S = G.S; const f = [...S.factions.values()].find(q => q.civ === civ) || [...S.factions.values()][0]; f.civ = civ; const set = G.Fac.capitalOf(f.id);
  M.viver(3); for (const k of ['roda', 'escrita', 'moeda']) G.Civ.learn(f, k, 'prova'); f.stock.food = 400; f.stock.wood = 200; f.stock.stone = 200;
  const p = V.findSite(set, 'coletoria'); V.addBuilding('coletoria', p[0], p[1], set.id, true); const b = [...S.buildings.values()].find(q => q.type === 'coletoria'); const v = [...S.villagers.values()].find(q => q.set === set.id && q.age >= 18 && q.age < 50);
  // (the god's peace: a beast at the body of the dead sent its buriers running from the coin, time after time)
  paz(S);
  S.time = 0.35; M.viver(1); return { S, f, set, b, v, F: 'f:' + f.id };
}
// (whoever is burying the dead ends it first)
// the collector of the world, held in his trade while the case lasts (the dealer of trades would give him another: T-850)
const segura = c => { c.v.role = 'cobrador'; c.v.job = c.b.id; c.v.hunger = 10; c.v.energy = 90; c.v.sleeping = false; if (c.S.time > 0.6) c.S.time = 0.35; };
const ate = (c, seg, fim) => { for (let i = 0; i < seg * 2; i++) { segura(c); if (!c.v.task || !['mint'].includes(c.v.task.type)) { const t = G.Eco.mintTask(c.v, c.b, c.f, { setTask: (v, t) => t }); if (t && !(c.v.task && (c.v.task.pri >= 2 || c.v.task.type === 'corpse'))) G.Vg.setTask(c.v, t); } M.viver(0.5); if (fim()) return true; } return false; };
const poe = (c, k, n, of) => { const a = D.get(c.F, k); if (a > 0) D.use(c.F, k, a, { code: 'prova', mine: true }); if (n > 0) D.make(c.F, k, n, Object.assign({ code: 'prova' }, of ? { of } : {})); };
const moedas = () => { let n = 0; for (const f of G.S.factions.values()) n += f.stock.moedas || 0; for (const b of G.S.buildings.values()) n += b.coin || 0; for (const v of G.S.villagers.values()) { n += v.purse || 0; if (v.carry && v.carry.k === 'moedas') n += v.carry.n; } return n; };

parte('d1', () => {
  let mau = [], n = [], muda = 0; const gen0 = E.genSilver;
  for (let s = 1; s <= 10; s++) {
    M.novo({ seed: s, type: s % 2 ? 'continente' : 'ilha', size: 96, tribes: 3 }); const S = G.S; const P = S.ores.filter(o => o.kind === 'prata'); n.push(P.length); const outras = S.ores.filter(o => o.kind !== 'prata').map(o => `${o.kind}${o.x},${o.y},${o.max}`).join(';');
    for (const o of P) { if (S.type[o.y * G.N + o.x] < G.T.SAND) mau.push(`semente ${s}: prata na água`); if (S.starts && S.starts.some(p => G.dist(p[0], p[1], o.x, o.y) < 5)) mau.push(`semente ${s}: prata no começo de um povo`); if (S.ores.some(q => q !== o && G.dist(q.x, q.y, o.x, o.y) < 6)) mau.push(`semente ${s}: prata em cima de outra jazida`); if (!(o.amt > 0) || E.oreGood(o.kind) !== 'prata') mau.push('sem o seu bem'); }
    E.genSilver = S => { S.oresV = 3; }; M.novo({ seed: s, type: s % 2 ? 'continente' : 'ilha', size: 96, tribes: 3 }); E.genSilver = gen0; if (G.S.ores.map(o => `${o.kind}${o.x},${o.y},${o.max}`).join(';') !== outras) muda++;
  }
  ok('d1 a prata no mundo', !mau.length && n.every(x => x >= 1) && !muda, `jazidas por mundo: ${n.join(', ')}; ${muda} mundo(s) com as outras jazidas mudadas; ${mau.slice(0, 3).join('; ') || 'todas no seco, longe das outras'}`);
});

parte('d2', () => {
  for (const civ of CIVS) {
    const c = povo(civ); const { f, F } = c; const P = Di.do(f); for (const k of ['prata', 'cobre', 'cacau', 'ouro', 'moedas']) poe(c, k, 0); if (P.grande && P.grande.of) poe(c, 'tecido', 0);
    // without the stuff: the art alone gives no money — and gold is not it
    poe(c, 'ouro', 20); const antes = E.coinage(f.id), nada = Di.pode(f), diz = Di.frase(f); ate(c, 12, () => f.din); const semNada = !f.din && !E.coinage(f.id) && D.get(F, 'moedas') === 0 && D.get(F, 'ouro') === 20;
    poe(c, 'ouro', 0); const n0 = P.guarda + P.lote * 2; poe(c, P.k, n0); const L0 = linhas.length, H0 = c.S.history.length; const veio = ate(c, 90, () => f.din); const m = D.get(F, 'moedas');
    const L = linhas.slice(L0).filter(e => e[8] === Di.CODIGO[P.modo]); const gastou = L.filter(e => e[5] === P.k && e[4] === '@uso').reduce((s, e) => s + e[6], 0), fez = L.filter(e => e[5] === 'moedas').reduce((s, e) => s + e[6], 0); const cron = c.S.history.slice(H0).map(h => h.txt).find(t => /primeir/.test(t) && t.includes(f.name) && !/aprendeu/.test(t));
    const q = bad(); ok(`d2 ${civ}`, !antes && !nada && semNada && veio && E.coinage(f.id) && gastou >= P.lote && gastou % P.lote === 0 && fez === gastou * P.por && r2(D.get(F, P.k)) === r2(n0 - gastou) && f.din.n[P.k] === fez && !!cron && !q.length && M.limpo(),
      `sem o material: ${diz} | ${gastou} de ${P.k} → ${G.Moeda.quanto(fez, f)} por «${Di.CODIGO[P.modo]}» (${m} no tesouro); «${cron || 'sem crônica'}»; ${Di.frase(f)}${q.length ? ' — ' + q.slice(0, 2).map(x => x.msg).join('; ') : ''}`);
  }
});

// (a people with no tax office yet: one of its own weighs at the market or the storehouse, once a day; a mint wants its forge)
parte('d11', () => {
  for (const civ of ['nordico', 'asteca', 'romano']) {
    const c = povo(civ, 71), P = Di.do(c.f); G.inSim++; V.removeBuilding(c.b); const pa = V.findSite(c.set, 'storehouse'); V.addBuilding('storehouse', pa[0], pa[1], c.set.id, true); G.inSim--; const onde = Di.casa(c.f); poe(c, 'moedas', 0); poe(c, P.k, 30); const L0 = linhas.length; const d0 = c.S.day; let dias = 0; for (let i = 0; i < 400 && dias < 2; i++) { for (const v of c.S.villagers.values()) { v.hunger = Math.min(v.hunger, 20); } paz(c.S); M.viver(1); dias = c.S.day - d0; }
    const L = linhas.slice(L0).filter(e => e[8] === Di.CODIGO[P.modo] && e[5] === 'moedas'); const n = L.reduce((s, e) => s + e[6], 0); const q = bad(); const forja = [...c.S.buildings.values()].some(b => ['forja', 'workshop'].includes(b.type) && b.built);
    ok(`d11 ${civ} sem coletoria`, (civ === 'romano' && !forja ? !onde && !n && !c.f.din : !!onde && n > 0 && n <= P.lote * P.por * 5 * (dias + 1) && !!c.f.din) && !q.length && M.limpo(), `em ${onde ? 'seu ' + onde.type : 'lugar nenhum (sem forja nem oficina, não se cunha)'}: ${n} moedas em ${dias} dias${q.length ? ' — ' + q[0].msg : ''}`);
  }
  // (the tax office with nobody in it — a town short of hands —: whoever has the head for sums does it; with its collector, it is his. And
  // a people that strikes, with the silver and neither office nor forge, asks its planner for a forge)
  const c = povo('grego', 83); poe(c, 'prata', 10); poe(c, 'moedas', 0); c.S.time = 0.4; for (const v of c.S.villagers.values()) { if (v.role === 'cobrador') v.role = 'coletor'; v.job = 0; v.sleeping = false; } delete c.f.dinDia;
  G.inSim++; const v1 = Di.chama(c.f); delete c.f.dinDia; if (v1) G.Vg.endTask(v1); c.v.role = 'cobrador'; c.v.job = c.b.id; const v2 = Di.chama(c.f); const pede = () => { const w = []; E.plan(c.set, c.f, { siteTypes: {} }, w, 30); return w.includes('forja'); }; const com = pede(); for (const b of [...c.S.buildings.values()]) if (['coletoria', 'forja', 'workshop'].includes(b.type)) V.removeBuilding(b); const sem = pede(), onde = Di.casa(c.f); poe(c, 'prata', 0); const nada = pede(); G.inSim--;
  ok('d11 a coletoria vazia e a forja que falta', !!v1 && !v2 && sem && !onde && !com && !nada, `sem cobrador: ${v1 ? v1.name + ' faz o lote' : 'ninguém'}; com ele: ${v2 ? 'chamou outro' : 'é dele'}; o planejador pede a forja com a prata e sem coletoria: ${sem}; com coletoria: ${com}; sem prata: ${nada}`);
});

parte('d3', () => {
  const caso = (nome, mal, quer) => {
    let c = povo('romano', 23); poe(c, 'ouro', 0); poe(c, 'moedas', 0); poe(c, 'prata', 6); const no = ate(c, 90, () => { const w = [...c.S.villagers.values()].find(q => q.task && q.task.type === 'mint' && q.task.st === 1 && q.actT > 0.5 && q.actT < 5.5); if (w) c.v = w; return !!w; });
    const p0 = D.get(c.F, 'prata'), m0 = moedas(); const r = mal(c) || c; const f = G.Fac.get(c.f.id); r.f = f; r.S = G.S; r.F = 'f:' + f.id; for (let i = 0; i < 20; i++) M.viver(0.5); const p1 = D.get(r.F, 'prata'), m1 = moedas(); const fez = m1 - m0, esp = (p0 - p1) * 3;
    const certo = quer(r, p0, p1, fez, esp); const v2 = [...G.S.villagers.values()].find(q => q.set === c.set.id && q.age >= 18 && q.age < 50 && (!c.v || q.id !== c.v.id) && !q.task?.pri) || [...G.S.villagers.values()].find(q => q.age >= 18); let segue = true;
    const b2 = [...G.S.buildings.values()].find(q => q.type === 'coletoria' && q.built); if (b2) { r.v = v2; r.b = b2; poe(r, 'prata', 6); poe(r, 'moedas', 0); segue = ate(r, 120, () => D.get(r.F, 'moedas') > 0); }
    const q = bad(); ok(`d3 ${nome}`, no && certo && segue && !q.length && M.limpo(), `no meio do lote: ${no}; prata ${p0} → ${p1}, moedas +${r2(fez)}; o seguinte sai: ${b2 ? segue : 'sem coletoria, sem dinheiro'}${q.length ? ' — ' + q.slice(0, 2).map(x => x.msg).join('; ') : ''}`);
  };
  caso('quem o fazia morre', c => { V.kill(c.v, 'prova'); }, (r, p0, p1, fez) => p1 === p0 && Math.abs(fez) < 0.01);
  caso('a mão do deus leva a prata', c => { D.use(c.F, 'prata', D.get(c.F, 'prata'), { code: 'deus', mine: true }); c.lev = 1; }, (r, p0, p1, fez) => p1 === 0 && Math.abs(fez) < 0.01);
  caso('a coletoria cai', c => { V.damageBuilding(c.b, 1e6, 'prova'); }, (r, p0, p1, fez) => p1 === p0 && Math.abs(fez) < 0.01);
  caso('um save e um load', c => { const id = c.v.id; M.salvarCarregar(); const f = G.Fac.get(c.f.id); return { S: G.S, f, set: G.S.settlements.get(c.set.id), b: [...G.S.buildings.values()].find(q => q.type === 'coletoria'), v: G.S.villagers.get(id), F: c.F }; }, (r, p0, p1, fez, esp) => Math.abs(fez - esp) < 0.01);
  // (the mark of money through a save, and a second one: the same people, the same story)
  const c = povo('asteca', 23); poe(c, 'moedas', 0); poe(c, 'cacau', 9); ate(c, 90, () => c.f.din); const a = JSON.stringify(c.f.din); M.salvarCarregar(); const b = JSON.stringify(G.Fac.get(c.f.id).din); M.salvarCarregar(); const d = JSON.stringify(G.Fac.get(c.f.id).din); ok('d3 a marca no save', !!a && a === b && b === d && E.coinage(c.f.id), `${a}`);
});

parte('d4', () => {
  for (const civ of ['romano', 'asteca']) {
    const c = povo(civ, 31), f = c.f, P = Di.do(f), Q = P.grande; poe(c, 'moedas', 0); for (const k of [P.k, Q.k]) poe(c, k, 0); poe(c, Q.k, Q.sobra + Q.lote * 6, Q.of); const so = Di.pode(f), g0 = G.Moeda.grande(f);
    G.inSim++; let grande = 0, comum = 0, passou = false; for (let i = 0; i < 30; i++) { poe(c, 'moedas', 0); poe(c, P.k, P.guarda + P.lote); const r = Di.faz(f, c.b, c.v.id); if (!r.ok) break; if (r.grande) grande += r.n; else comum += r.n; if (grande > comum / 3 + Q.lote * Q.por) passou = true; } G.inSim--;
    const g = G.Moeda.grande(f), resta = D.get(c.F, Q.k), svg = g ? G.Moeda.svg(g) : ''; const q = bad();
    ok(`d4 ${civ}`, !so && !g0 && grande > 0 && !passou && resta >= Q.sobra - 1e-6 && !!g && svg.includes('<svg') && !/NaN|undefined/.test(svg) && !q.length, `só com ${Q.k}: ${so ? 'fez' : 'nenhum dinheiro'}; depois ${comum} moedas comuns e ${grande} em ${g ? g.plural : '—'}; ${Q.k} guardado ${r2(resta)}${q.length ? ' — ' + q[0].msg : ''}`);
  }
});

parte('d5', () => {
  const q = {}; for (const civ of CIVS) { const c = povo(civ, 41); const f = c.f; const sabe = ['prata', 'cobre'].map(k => E.oreWanted(f.id, k)); f.tech.known.moeda = 0; const antes = ['prata', 'cobre'].map(k => E.oreWanted(f.id, k)); f.tech.known.moeda = 1; f.stock.prata = 60; q[civ] = { sabe, antes, farto: E.oreEnough(f, 'prata') }; }
  const certo = CIVS.every(c => !q[c].antes[0] && !q[c].antes[1] && q[c].farto && q[c].sabe[0] === ['romano', 'grego', 'nordico', 'classico'].includes(c) && q[c].sabe[1] === (c === 'egipcio'));
  // (the planner, on a vein by the town)
  const c = povo('grego', 41); const S = c.S; for (let i = S.ores.length - 1; i >= 0; i--) if (G.dist(S.ores[i].x, S.ores[i].y, c.set.cx, c.set.cy) < 24) S.ores.splice(i, 1); let at = null; for (let r = 5; r < 12 && !at; r++) for (let a = 0; a < 24 && !at; a++) { const x = Math.round(c.set.cx + Math.cos(a) * r), y = Math.round(c.set.cy + Math.sin(a) * r); if (G.W.canWalk ? G.W.walkable(y * G.N + x) : 1) at = [x, y]; }
  S.ores.push({ id: S.nextId++, x: at[0], y: at[1], kind: 'prata', amt: 80, max: 80, mine: 0 }); const pede = () => { const w = []; E.plan(c.set, c.f, { siteTypes: {} }, w, 30); return w.includes('mina'); };
  poe(c, 'prata', 0); const com = pede(); poe(c, 'prata', 60); const sem = pede();
  ok('d5 a mina só enquanto precisa', certo && com === true && sem === false, `quer prata: ${CIVS.filter(c => q[c].sabe[0]).join(', ')}; quer cobre sem o bronze: ${CIVS.filter(c => q[c].sabe[1]).join(', ')}; o planejador grego com o armazém vazio ${com ? 'pede' : 'não pede'} a mina de prata, com 60 de prata ${sem ? 'pede' : 'não pede'}`);
  // (L-2415: the miners shared — a mine of gold and one of copper dug first, the silver last, and four miners at the first two)
  G.Civ.learn(c.f, 'bronze', 'prova'); const mina = kind => { const o = { id: S.nextId++, x: at[0], y: at[1], kind, amt: 80, max: 80, mine: 0 }; S.ores.push(o); const b = { id: S.nextId++, type: 'mina', set: c.set.id, built: true, ore: o.id, x: at[0], y: at[1], w: 1, h: 1, hp: 1 }; S.buildings.set(b.id, b); return b.id; };
  const L = [mina('ouro'), mina('cobre'), mina('prata')]; const vs = [...S.villagers.values()].filter(v => v.set === c.set.id && v.age >= 16).slice(0, 4); for (const v of S.villagers.values()) if (v.role === 'mineiro') v.role = 'coletor';
  const conta = () => L.map(id => vs.filter(v => v.job === id).length).join('/'); const reparte = (cobre, donde) => { vs.forEach((v, i) => { v.role = 'mineiro'; v.job = donde(i); }); poe(c, 'prata', 0); poe(c, 'cobre', cobre); G.inSim++; E.place(c.set); const a = conta(); E.place(c.set); const b = conta(); G.inSim--; return a === b ? a : a + ' depois ' + b; };
  const farto = reparte(66, i => L[1]), falta = reparte(0, i => L[i < 2 ? 0 : 1]), ouro = reparte(66, i => L[0]);
  ok('d5 os mineiros repartidos', vs.length === 4 && farto === '2/0/2' && /^(2\/1\/1|1\/2\/1|1\/1\/2)$/.test(falta) && ouro === '2/0/2', `quatro mineiros, as minas de ouro/cobre/prata: com 66 de cobre no armazém ${farto}; com nada no armazém ${falta}; todos no ouro ${ouro}`);
});

parte('d6', () => {
  M.novo({ seed: 5, type: 'continente', size: 128, tribes: 4, civs: ['romano', 'nordico', 'egipcio', 'asteca'] }); const S = G.S, f = c => [...S.factions.values()].find(q => q.civ === c); const R = f('romano'), N = f('nordico'), Eg = f('egipcio'); for (const q of [R, N, Eg]) G.Civ.learn(q, 'moeda', 'prova'); G.inSim++;
  D.make('f:' + R.id, 'prata', 6, { code: 'prova' }); Di.faz(R, null, 0); const n0 = !!N.din; D.move('f:' + R.id, 'f:' + N.id, 'moedas', 2, { code: 'tributo-paz' }); D.move('f:' + R.id, 'f:' + Eg.id, 'moedas', 2, { code: 'tributo-paz' });
  const filho = G.Fac.create({ parent: R.id, civ: 'romano', stock: {} }); G.inSim--; ok('d6 o dinheiro de fora', !n0 && N.din && N.din.de === 'tributo-paz' && E.coinage(N.id) && !Eg.din && !E.coinage(Eg.id) && filho.din && filho.din.de === 'heranca', `o nórdico que ganhou a prata de Roma tem dinheiro (${JSON.stringify(N.din)}); o egípcio, que pesa o cobre, não; quem se separou de Roma leva o uso (${JSON.stringify(filho.din)})`);
});

parte('d7', () => {
  const c = povo('grego', 53); G.inSim++; D.make(c.F, 'prata', 4, { code: 'prova' }); Di.faz(c.f, c.b, 0); G.inSim--; const o = JSON.parse(G.Save.serialize()); delete o.dinV; o.oresV = 2; o.ores = o.ores.filter(q => q.kind !== 'prata'); for (const f of o.factions) { delete f.din; delete f.stock.prata; }
  const pobre = JSON.parse(JSON.stringify(o)); for (const f of pobre.factions) f.stock.moedas = 0; for (const b of pobre.buildings) b.coin = 0; for (const v of pobre.villagers) v.purse = 0;
  G.Save.apply(o); const f1 = G.Fac.get(c.f.id), n1 = G.S.ores.filter(q => q.kind === 'prata').length, d1 = JSON.stringify(f1.din), cn = E.coinage(f1.id), st = f1.stock.prata; const s1 = JSON.stringify(G.S.ores); M.salvarCarregar(); const mesmo = JSON.stringify(G.S.ores) === s1 && JSON.stringify(G.Fac.get(c.f.id).din) === d1; M.viver(5); const q = bad();
  G.Save.apply(pobre); const semD = !G.Fac.get(c.f.id).din && !E.coinage(c.f.id);
  ok('d7 um save de antes', n1 >= 1 && cn && /antes/.test(d1) && st === 0 && mesmo && semD && !q.length && M.limpo(), `${n1} jazidas de prata; ${d1}; de novo salvo e aberto, o mesmo: ${mesmo}; sem moeda nenhuma guardada, volta à troca: ${semD}${q.length ? ' — ' + q[0].msg : ''}`);
});

parte('d8', () => {
  const p = Di.preco; const mau = []; const T = (c, m) => { if (!c) mau.push(m); }; T(p('asteca', 'plumas') > p('asteca', 'ouro'), 'penas'); T(p('egipcio', 'prata') > p('egipcio', 'ouro'), 'prata do Egito'); T(p('romano', 'ouro') > E.PRICE.ouro && p('grego', 'prata') > E.PRICE.prata, 'Roma e Grécia'); T(p('nordico', 'prata') > p('romano', 'prata'), 'o nórdico'); T(Di.apreco('asteca', 'jade') > Di.apreco('asteca', 'ouro') && Di.apreco('nordico', 'ambar') > 1, 'o que virá'); T(CIVS.every(c => Di.preco(c, 'food') === E.PRICE.food && Di.apreco(c, 'wood') === 1), 'o pão');
  const c = povo('egipcio', 61); const z = { fac: c.f.id, margin: {}, inv: {}, cost: {} }; c.f.stock.prata = 50; c.f.stock.ouro = 50; const eg = [G.Biz.price(z, 'prata'), G.Biz.price(z, 'ouro')]; c.f.civ = 'romano'; const ro = [G.Biz.price(z, 'prata'), G.Biz.price(z, 'ouro')]; c.f.civ = 'egipcio';
  T(eg[0] > eg[1] && ro[0] < ro[1], 'a banca'); let frozen = true; try { Di.APRECO.romano.ouro = 9; } catch (e) { } if (Di.APRECO.romano.ouro === 9) frozen = false; T(frozen, 'a tabela muda'); ok('d8 o que cada povo preza', !mau.length, `na banca do Egito a prata sai a ${eg[0]} e o ouro a ${eg[1]}; na de Roma, ${ro[0]} e ${ro[1]}; no asteca as penas ${r2(p('asteca', 'plumas'))}, o ouro ${r2(p('asteca', 'ouro'))}${mau.length ? ' — FALTA: ' + mau.join(', ') : ''}`);
});

parte('d9', () => {
  M.novo({ seed: 5, type: 'continente', size: 128, tribes: 3, civs: ['romano', 'grego', 'nordico'] }); const S = G.S; const s0 = G.Save.serialize(); const mau = []; const K = {}; let n = 0;
  for (const civ of ['romano', 'grego']) { const f = [...S.factions.values()].find(q => q.civ === civ); const l0 = f.leader; const L = [...S.villagers.values()].filter(v => G.Fac.idOfV(v) === f.id && v.age >= 16); const ch = new Set(), sv = new Set(); for (const v of L) { f.leader = v.id; const m = G.Moeda.de(f), a = G.Moeda.svg(f); n++; ch.add(m.chave); sv.add(a); if (G.Moeda.de(f).chave !== m.chave || G.Moeda.svg(f) !== a) mau.push('o mesmo, outro'); if (/NaN|undefined|Infinity|<text/.test(a)) mau.push(`${civ} #${v.id}: desenho quebrado`); if (a.length > 90000) mau.push(`desenho de ${a.length} letras`); if (m.rei !== v.id) mau.push('sem o rosto'); } if (ch.size !== L.length || sv.size < L.length) mau.push(`${civ}: ${ch.size} cunhos para ${L.length} governantes`); K[civ] = ch.size; f.leader = l0; }
  const N = [...S.factions.values()].find(q => q.civ === 'nordico'); if (G.Moeda.de(N).rei || G.Moeda.de(N).chave !== 'nordico') mau.push('o nórdico com um rei'); for (const c of CIVS) if (/NaN|undefined/.test(G.Moeda.svg(c))) mau.push(c + ' quebrado'); const igual = G.Save.serialize().replace(/"savedAt":\d+/, '') === s0.replace(/"savedAt":\d+/, ''); if (!igual) mau.push('o mundo mudou');
  ok('d9 o rosto de quem governa', !mau.length, `${n} governantes, ${K.romano} cunhos romanos e ${K.grego} gregos, cada um o seu; o mundo igual: ${igual}${mau.length ? ' — ' + [...new Set(mau)].slice(0, 4).join('; ') : ''}`);
});

parte('d10', () => {
  const BONS = new Set(['cunhagem', 'pesagem', 'contagem', 'chuva-de-moedas', 'ouro-achado']); M.novo({ seed: 9, type: 'continente', size: 96, tribes: 3, civs: ['grego', 'asteca', 'nordico'] }); const S = G.S; for (const f of S.factions.values()) for (const k of ['roda', 'escrita', 'moeda']) G.Civ.learn(f, k, 'prova'); 
  // (a small people opens its mine late: the hand gives each its stuff, as a mine or a grove would)
  G.inSim++; for (const f of S.factions.values()) D.make('f:' + f.id, Di.do(f).k, 40, { code: 'prova' }); G.inSim--; linhas.length = 0; const m0 = moedas(); M.saltar(+process.env.ANOS || 10);
  let nasc = 0, fim = 0; const de = {}, para = {}; for (const e of linhas) if (e[5] === 'moedas') { if (e[3][0] === '@') { nasc += e[6]; de[e[8]] = r2((de[e[8]] || 0) + e[6]); } if (e[4][0] === '@') { fim += e[6]; para[e[8]] = r2((para[e[8]] || 0) + e[6]); } } let loc = 0; for (const s of S.acts || []) { } for (const l of (S.loose || [])) if (l.k === 'moedas') loc += l.n;
  // (whatever else keeps coins — a table's pot, a bag on the ground — is read from the ledger: what went in and has not come out)
  const fora = {}; for (const e of linhas) if (e[5] === 'moedas') for (const [r, s] of [[e[3], -1], [e[4], 1]]) if (!/^[fhpv@]/.test(r)) fora[r] = (fora[r] || 0) + s * e[6]; const out = Object.values(fora).reduce((a, b) => a + b, 0); const m1 = moedas(); const ruins = Object.keys(de).filter(k => !BONS.has(k)); const q = bad(); const dif = r2(m1 - m0 - nasc + fim + out);
  ok('d10 nada do nada', nasc > 0 && !ruins.length && Math.abs(dif) < 0.5 && !q.length && M.limpo(), `nasceram ${JSON.stringify(de)}; acabaram ${JSON.stringify(para)}; há ${r2(m1)}, a diferença com o livro ${dif}; ${[...S.factions.values()].map(f => `${f.civ}: ${f.din ? 'desde o ano ' + Math.round(f.din.d) : 'na troca'}`).join(', ')}${ruins.length ? ' — DO NADA: ' + ruins : ''}${q.length ? ' — ' + q.slice(0, 2).map(x => x.msg).join('; ') : ''}`);
});
console.log(fails.length ? `FALHOU: ${fails.length} — ${fails.join(' · ')}` : 'PASSOU'); process.exit(fails.length ? 1 : 0);
