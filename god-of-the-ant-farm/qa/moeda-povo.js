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
//  d12 o veio do dinheiro primeiro (L-2415): com ouro e cobre mais perto, a mina da prata é a primeira; e cada povo de metal, com o veio ao
//      alcance e sem a mão da prova (só o salto), chega ao seu dinheiro (CIV=egipcio: um só); um veio debaixo de um prédio não deixa a cidade sem mina
//  d13 a primeira vez: quem já tem um tesouro de moedas de outros faz ainda assim o seu primeiro lote; e quem é chamado quando o cobrador não pode
//  d14 um preço só: em todo povo e todo bem, a banca, o atacado, o piso, o empréstimo e o que se dá em troca pelo mesmo G.Dinheiro.preco
//  d15 o que se conta é o que se pagou: o tributo da paz com o armazém cheio, a fala do suborno sem moeda
//  d16 a prata do saque: de um bando que saqueia, o primeiro a chegar ao armazém leva o material do dinheiro do seu povo (a prata; o cacau do
//      asteca), se o inimigo o tem e o seu povo sabe a moeda; os outros, a comida; pelo livro até o armazém de casa, e a crônica o diz
//  d17 a guerra pela prata: cobiça-se uma coisa onde ela nasce, nunca de quem a revende — o metal, onde está a mina que ainda dá; os outros bens,
//      de quem os fez nestes anos —, e a guerra, a causa e a história dizem o bem com o seu artigo
//  d18 o que se faz conta-se: cada fornada e cada tina entram na conta do povo (f.eco.made: o «Ontem: produziu…» do painel, quem o
//      mercador deixa em paz porque já faz o bem, e de quem ele é cobiçado), à unidade com o livro
//  d19 o nome em toda a parte: a carta da casa, a da cidade e a do bairro, a mesa do cobrador, a pérola vendida, o ladrão preso e a casa rica
//      tomada, em cada povo com dinheiro — sempre pelo nome dele, nunca «N moedas»
//  d20 a mina do dinheiro que se espera é a primeira obra (L-2415c): com um palácio na fila a pedir toda a pedra do povo, as quatro que ela
//      ainda pede são dela no armazém e nas mãos do construtor, e os construtores levam-nas a ela primeiro; a mina de outro metal, e a de quem
//      já tem dinheiro, não guardam nada; a cidade com as obras no teto e outra mina a meio começa a de prata assim que a espera — não com
//      alguém sem casa, com fome, ou com o dinheiro já feito —; e, sem pedra no armazém, um construtor quebra as quatro e leva-as da rocha à mina
//  d21 um veio que dá não é lote (L-2415d): nem de um prédio, nem de um degrau maior, nem do campo de uma obra grande; a mina não se abre no chão
//      onde vivem feras havendo outro veio (L-2415e); e a primeira mão da mina do dinheiro desce mesmo onde não sobra ninguém (L-2415f)
//  d22 o teto do dinheiro (L-2415g): com o material no armazém e casa nenhuma onde o fazer, a cidade começa a oficina (quem pesa ou conta, o
//      armazém) antes de qualquer obra, com a vez e a pedra que eram da mina; vivido, até três anos: a oficina em pé e o primeiro lote batido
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
    ok(`d4 ${civ}`, !so && !g0 && grande > 0 && !passou && resta >= Q.sobra - 1e-6 && !!g && g.vale === Q.lote * Q.por && svg.includes('<svg') && !/NaN|undefined/.test(svg) && !q.length, `só com ${Q.k}: ${so ? 'fez' : 'nenhum dinheiro'}; depois ${comum} moedas comuns e ${grande} em ${g ? g.plural : '—'}; ${Q.k} guardado ${r2(resta)}${q.length ? ' — ' + q[0].msg : ''}`);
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

const veio = (c, kind, d0, d1, amt, ve) => { const S = c.S; for (let r = d0; r < d1; r++) for (let a = 0; a < 40; a++) { const x = Math.round(c.set.cx + Math.cos(a) * r), y = Math.round(c.set.cy + Math.sin(a) * r), i = y * G.N + x; if (!G.W.inb(x, y) || !G.W.walkable(i) || S.occ[i] || S.road[i] || S.objAt[i] || S.ores.some(o => G.dist(o.x, o.y, x, y) < 2) || !G.W.townReaches(c.set, x, y) || (ve && !ve(x + 0.5, y + 0.5))) continue; const o = { id: S.nextId++, x, y, kind, amt: amt || 80, max: amt || 80, mine: 0 }; S.ores.push(o); return o; } return null; };
parte('d12', () => {
  const c = povo('romano', 11), S = c.S; S.ores.length = 0; G.Civ.learn(c.f, 'bronze', 'prova'); poe(c, 'moedas', 0); poe(c, 'prata', 0); poe(c, 'ouro', 60); delete c.f.din; const o = [veio(c, 'ouro', 5, 7), veio(c, 'cobre', 7, 9), veio(c, 'estanho', 9, 11), veio(c, 'prata', 11, 15)]; const ord = (f, n) => { const L = []; G.inSim++; const feitas = []; for (let i = 0; i < n; i++) { const w = []; E.plan(c.set, f, { siteTypes: {} }, w, 30); if (!w.includes('mina')) break; const at = E.findSite(c.set, 'mina'); if (!at) break; const q = S.ores.find(q => q.x === at[0] && q.y === at[1]); L.push(q.kind); const b = { id: S.nextId++, type: 'mina', set: c.set.id, built: true, ore: q.id, x: q.x, y: q.y, w: 1, h: 1, hp: 1 }; S.buildings.set(b.id, b); q.mine = b.id; feitas.push(b); } for (const b of feitas) { S.buildings.delete(b.id); const q = S.ores.find(q => q.mine === b.id); if (q) q.mine = 0; } G.inSim--; return L; };
  const sem = ord(c.f, 4); G.inSim++; D.make(c.F, 'prata', 2, { code: 'prova' }); Di.faz(c.f, c.b, c.v.id); G.inSim--; const com = ord(c.f, 4); const i0 = o[0].y * G.N + o[0].x; S.occ[i0] = 1; const tampa = ord(c.f, 1); S.occ[i0] = 0;
  ok('d12 a ordem das minas', o.every(Boolean) && sem[0] === 'prata' && sem.length === 4 && com[0] === 'ouro' && tampa[0] === 'cobre', `sem o seu dinheiro: ${sem.join(', ')}; depois do primeiro lote: ${com.join(', ')}; com um prédio sobre o veio mais perto: ${tampa.join(', ') || 'nenhuma'}`);
  for (const civ of process.env.CIV ? process.env.CIV.split(',') : ['romano', 'grego', 'egipcio', 'nordico', 'classico']) {
    const c = povo(civ, 17); const k = Di.do(c.f).k; c.S.ores.length = 0; poe(c, 'moedas', 0); for (const q of ['prata', 'cobre']) poe(c, q, 0); delete c.f.din; const tem = [veio(c, 'ouro', 5, 8), veio(c, k, 8, 13)].every(Boolean); const y0 = c.S.day; linhas.length = 0; let anos = 0; const LIM = +process.env.ANOS || 16; for (; anos < LIM && !(c.f.din && c.f.din.n[k] > 0); anos += 2) M.saltar(2);
    const L = linhas.filter(e => e[5] === k && e[3][0] === '@' && e[8] !== 'prova'), q = bad(); ok(`d12 ${civ} sozinho`, tem && !!c.f.din && c.f.din.n[k] > 0 && L.length > 0 && !q.length && M.limpo(), `${c.f.din ? `${G.Moeda.quanto(D.get(c.F, 'moedas'), c.f)} no tesouro, o primeiro lote no ano ${r2(c.f.din.d - y0)}` : `em ${anos} anos, nada: ${Di.frase(c.f)}`}; ${k} tirado do chão: ${r2(L.reduce((s, e) => s + e[6], 0))}; gente ${G.Fac.pop(c.f.id)}${q.length ? ' — ' + q[0].msg : ''}`);
  }
});

parte('d20', () => {
  // (a great work with its turn, a house and the mine of a vein the builders walk to, each still asking for stone, the timber in; the planner's
  // own works out of the way)
  let chao = null;
  const cena = (kind, tem) => {
    for (const semente of chao ? [chao] : [17, 29, 37, 61, 83]) { const c = arma(semente, kind, tem); if (c) { chao = semente; return c; } } return null;
  };
  const arma = (semente, kind, tem) => {
    const c = povo('grego', semente), S = c.S, f = c.f, set = c.set; S.ores.length = 0; for (const k of ['prata', 'cobre', 'moedas']) poe(c, k, 0); delete f.din; if (tem) Di.prova(f).n.prata = 6; G.inSim++;
    for (const b of [...S.buildings.values()]) if (b.set === set.id && !b.built) V.removeBuilding(b);
    const gw = V.handFound(set, 'palacio', 'palacio', { R: 40 }), casa = V.handFound(set, 'house', G.Escala.n0('house'), { R: 20 }), gente = [...S.villagers.values()].filter(v => v.set === set.id && v.age >= 18 && v.age < 50).slice(0, 2), o = veio(c, kind, 5, 20, 80, (x, y) => gente.every(v => G.W.canWalk(v.x, v.y, x, y, true))); if (!gw || !casa || !o) { G.inSim--; return null; } const mina = V.addBuilding('mina', o.x, o.y, set.id, false); E.onPlaced(mina);
    set.vez = 1; set.gw = gw.id; for (const b of [gw, casa, mina]) for (const k in b.need) if (k !== 'stone' && b.need[k] > 0) { D.make(c.F, k, b.need[k], { code: 'prova' }); D.move(c.F, 'o:' + b.id, k, b.need[k], { code: 'prova' }); } G.inSim--;
    return Object.assign(c, { o, gw, casa, mina, gente, livre: n => { poe(c, 'stone', n); return [gw, casa, mina].map(b => V.stoneFor(b)).join('/'); } });
  };
  const c = cena('prata'), pede = c ? [c.gw, c.casa, c.mina].map(b => b.need.stone) : [0, 0, 0]; const tres = c && c.livre(3), dez = c && c.livre(10); if (c) poe(c, 'stone', 0); const maos = c && [c.gw, c.mina].map(b => V.handStone(b, 5)).join('/'), sobra = c && (poe(c, 'stone', 9), V.stoneSpare(c.f.id));
  const cobre = cena('cobre'), semMina = cobre && cobre.livre(10), rico = cena('prata', true), jaTem = rico && rico.livre(10);
  ok('d20 a pedra guardada', !!c && pede[0] > 20 && pede[1] > 0 && pede[2] === 4 && tres === '0/0/3' && dez === '6/6/10' && maos === '1/5' && sobra === 0 && semMina === '10/10/10' && jaTem === '10/10/10', `à espera de pedra: ${pede.join(', ')} (a obra grande, a casa, a mina de prata); com 3 no armazém cada uma pode levar ${tres}; com 10, ${dez}; cinco nas mãos do construtor, o armazém vazio: ${maos} (a obra, a mina); para as ruas, de 9: ${sobra}; mina de cobre: ${semMina}; quem já tem dinheiro: ${jaTem}`);
  // (lived: five of stone in the store and two builders — what each work gets, by the ledger, until the mine has its own)
  const d = cena('prata'); if (!d) return ok('d20 vivida', false, 'sem chão para a cena'); const S = d.S; poe(d, 'stone', 5); linhas.length = 0; S.time = 0.32; let t = 0;
  for (; t < 160 && d.mina.need.stone > 0; t++) { for (const v of d.gente) { v.role = 'construtor'; v.job = 0; v.hunger = 10; v.energy = 90; v.sleeping = false; } d.set.vez = 1; d.set.gw = d.gw.id; if (S.time > 0.6) S.time = 0.32; M.viver(0.5); }
  const foi = b => r2(linhas.filter(e => e[5] === 'stone' && e[4] === 'o:' + b.id).reduce((s, e) => s + e[6], 0)), q = bad();
  ok('d20 vivida', !(d.mina.need.stone > 0) && foi(d.mina) === 4 && !q.length && M.limpo(), `com 5 de pedra no armazém e dois construtores: a mina de prata recebeu ${foi(d.mina)} em ${r2(t / 2)} s; o palácio, ${foi(d.gw)}; a mina está ${d.mina.built ? 'pronta' : 'a ' + Math.round(d.mina.progress * 100) + '%'}${q.length ? ' ' + JSON.stringify(q[0]) : ''}`);
  // (the planner's look at a town at its ceiling of works, a tin mine half dug among them: the silver mine is begun all the same — with
  // everyone housed and fed, and only while the people waits for its money)
  const e = povo('grego', 17), { f, set } = e, seca = () => { for (const k of ['prata', 'moedas']) poe(e, k, 0); delete f.din; }; e.S.ores.length = 0; seca(); M.saltar(5); seca(); f.stock.food = 400; f.stock.wood = 200; G.inSim++;
  const teto = V.addBuilding('hut', ...V.findSite(set, 'hut'), set.id, true), povoado = [...e.S.villagers.values()].filter(v => v.set === set.id && v.age >= 16); for (const v of povoado) v.home = teto.id;
  const estanho = veio(e, 'estanho', 6, 20), meia = estanho && V.addBuilding('mina', estanho.x, estanho.y, set.id, false); if (meia) E.onPlaced(meia); for (let i = 0; i < 9; i++) V.handFound(set, 'house', G.Escala.n0('house'), { R: 30 });
  const prata = veio(e, 'prata', 6, 20), obras = () => [...e.S.buildings.values()].filter(b => b.set === set.id && !b.built && b.type !== 'ruin').length, antes = obras();
  const olha = (faz, desfaz) => { faz(); V.planNow(set); desfaz(); return !!(prata && prata.mine); };
  const semCasa = olha(() => { povoado[0].home = 0; }, () => { povoado[0].home = teto.id; }), fome = olha(() => { f.stock.food = 1; }, () => { f.stock.food = 400; }), comDinheiro = olha(() => { Di.prova(f).n.prata = 6; }, () => { delete f.din; }), ja = olha(() => { }, () => { }), depois = obras(); V.planNow(set); const vez = set.vez || 0; G.inSim--;
  const diz = b => (b ? 'começou' : 'espera'); ok('d20 a mina começa já', V.pop(set.id) >= 14 && !!meia && antes >= 9 && ja && depois === antes + 1 && vez === 1 && !semCasa && !fome && !comDinheiro, `${V.pop(set.id)} de gente, ${antes} obras abertas${meia ? ' e uma mina de estanho entre elas' : ''}: com alguém sem casa a de prata ${diz(semCasa)}; com fome, ${diz(fome)}; com o dinheiro já feito, ${diz(comDinheiro)}; com todos com casa e pão, ${ja ? 'começou, com a vez' : 'NÃO começou'}`);
  // (lived, the store empty of stone, every work of that town waiting for nothing else, rock about it and its streets still to lay — the idle
  // builders' work, never finished —, and nobody else sent to the rock: one of its builders breaks the four, and they go straight to the mine)
  const m = ja && e.S.buildings.get(prata.mine); if (!m) return; const dois = povoado.filter(v => v.age < 50 && v !== e.v).slice(0, 2), SS = e.S; let pedras = 0; G.inSim++;
  for (const b of SS.buildings.values()) if (b.set === set.id && !b.built && b.type !== 'ruin') for (const k in b.need) if (k !== 'stone' && b.need[k] > 0) { D.make(e.F, k, b.need[k], { code: 'prova' }); D.move(e.F, 'o:' + b.id, k, b.need[k], { code: 'prova' }); } poe(e, 'stone', 0);
  for (let r = 6; r <= 18 && pedras < 8; r++) for (let k = 0; k < r * 8 && pedras < 8; k++) { const a = k / (r * 8) * 6.283, x = Math.round(set.cx + Math.cos(a) * r), y = Math.round(set.cy + Math.sin(a) * r), i = y * G.N + x; if (!G.W.inb(x, y) || !G.W.walkable(i) || SS.occ[i] || SS.road[i] || SS.objAt[i] || SS.treeAt[i] || SS.ores.some(o => o.x === x && o.y === y) || !G.W.townReaches(set, x, y)) continue; if (G.Nature.addRock(x + 0.5, y + 0.5, 40)) pedras++; } G.inSim--;
  const rochas = [...SS.rocks.values()].filter(r => r.stone >= 1 && G.dist(r.x, r.y, set.cx, set.cy) < 22).length; linhas.length = 0; SS.time = 0.32; paz(SS); G.inSim++; for (const i of G.City.streetPlan(set)) SS.road[i] = 0; G.inSim--; for (const v of dois) { v.sleeping = false; if (v.task) G.Vg.endTask(v); } let s = 0; const faz = {};
  for (; s < 240 && m.need.stone > 0; s++) { for (const v of dois) { v.role = 'construtor'; v.job = 0; v.hunger = 10; v.energy = 90; v.sleeping = false; const q = v.task ? v.task.type : 'nada'; faz[q] = (faz[q] || 0) + 1; } f.stock.food = 400; set.vez = 1; if (f.targets) f.targets.stone = 0; if (SS.time > 0.6) SS.time = 0.32; M.viver(0.5); }
  const armazem = r2(linhas.filter(x => x[5] === 'stone' && x[3] === e.F).reduce((n, x) => n + x[6], 0)), dela = r2(linhas.filter(x => x[5] === 'stone' && x[4] === 'o:' + m.id).reduce((n, x) => n + x[6], 0)), quem = [...new Set(linhas.filter(x => x[5] === 'stone' && x[4] === 'o:' + m.id).map(x => SS.villagers.get(+x[3].slice(2))))].map(v => (v ? `${v.name}, ${v.role}` : '?')), mal = bad();
  ok('d20 a pedra que falta quebra-se', rochas >= 4 && dela === 4 && !(m.need.stone > 0) && armazem === 0 && !mal.length && M.limpo(), `armazém sem pedra, ${rochas} rochas à volta, ${obras()} obras à espera só de pedra: a mina de prata recebeu ${dela} em ${r2(s / 2)} s (${quem.join('; ') || 'ninguém'}), ${armazem} do armazém; dois construtores, por olhares: ${Object.entries(faz).sort((a, b) => b[1] - a[1]).slice(0, 5).map(([k, n]) => k + ' ' + n).join(', ')}${mal.length ? ' ' + JSON.stringify(mal[0]) : ''}`);
});

parte('d21', () => {
  // (the lots a town would take now for each thing it builds: a vein put under one of them, and the search asked again and again)
  const c = povo('romano', 23), { S, f, set } = c; S.ores.length = 0; G.inSim++; const diz = []; let mal = 0, pede = 0;
  const lote = (t, n) => { set._noSite = {}; return V.findSite(set, t, undefined, n); }, sobre = (o, p, w) => o.x >= p[0] && o.x < p[0] + w && o.y >= p[1] && o.y < p[1] + w;
  for (const [t, n] of [['house'], ['farm'], ['storehouse'], ['temple'], ['temple', G.Escala.steps('temple').map(q => q.n).find(q => q > G.BDEF.temple.w)]]) {
    const w = n || G.BDEF[t].w; S.ores.length = 0; const p = lote(t, n); if (!p) { mal++; diz.push(`${t} ${w}: sem lote`); continue; }
    const o = { id: S.nextId++, x: p[0] + ((w - 1) >> 1), y: p[1] + ((w - 1) >> 1), kind: 'prata', amt: 80, max: 80, mine: 0 }; S.ores.push(o); let em = 0, nada = 0; for (let k = 0; k < 8; k++) { const q = lote(t, n); pede++; if (!q) nada++; else if (sobre(o, q, w)) em++; } if (em || nada) mal++; diz.push(`${t} de ${w} ${em} de 8${nada ? ` (${nada} sem lote)` : ''}`);
  }
  // (and the field a capital keeps for its great work; a vein with nothing more to give bars no lot)
  let campo = null; S.ores.length = 0; for (let y = 4; y < G.N - 12 && !campo; y++) for (let x = 4; x < G.N - 12; x++) if (V.resFits(set, 'maravilha', x, y, 6)) { campo = [x, y]; break; }
  const oc = campo && { id: S.nextId++, x: campo[0] + 2, y: campo[1] + 3, kind: 'prata', amt: 80, max: 80, mine: 0 }; if (oc) S.ores.push(oc); const guarda = campo && V.resFits(set, 'maravilha', campo[0], campo[1], 6); if (oc) oc.amt = 0; const gasto = campo && V.resFits(set, 'maravilha', campo[0], campo[1], 6); G.inSim--;
  ok('d21 um veio não é lote', !mal && !!campo && guarda === false && gasto === true, `em ${pede} buscas, lotes em cima do veio de prata: ${diz.join('; ')}; o campo de uma obra grande com o veio dentro ${guarda ? 'escolhe-se' : 'não se escolhe'}, e com ele esgotado ${gasto ? 'escolhe-se' : 'não'}`);
  // (two veins, the nearer on ground where crocodiles live: the mine is begun on the other. A lion gone by, whose own ground is elsewhere, moves
  // nothing; a deer nobody dreads, neither; and with beasts on both, the money is worth the fear: the one with fewer)
  const d = povo('grego', 17), Sd = d.S; Sd.ores.length = 0; for (const k of ['prata', 'moedas']) poe(d, k, 0); delete d.f.din; const a = veio(d, 'prata', 6, 14), z = a && veio(d, 'prata', 8, 22, 80, (x, y) => G.dist(x, y, a.x + 0.5, a.y + 0.5) > 11 && G.dist(x, y, d.set.cx, d.set.cy) < G.dist(a.x, a.y, d.set.cx, d.set.cy) + 5);
  const bicho = (kind, o, r, hx, hy) => { const q = G.Animals.spawn(kind, o.x + 0.5 + r, o.y + 0.5, { age: G.Animals.DEF[kind].life * 0.5, grown: 1, hunger: 0 }); q.hx = hx === undefined ? q.x : hx; q.hy = hy === undefined ? q.y : hy; return q; }, fora = L => { for (const q of L) G.Animals.remove(q); }, rio = (o, n) => Array.from({ length: n }, (_, i) => bicho('croc', o, i - 1));
  G.inSim++; const qual = L => { const o = z && E.cashVein(d.set, d.f); fora(L || []); return o === a ? 'o mais perto' : o === z ? 'o outro' : 'nenhum'; };
  const R = z ? [qual(), qual(rio(a, 3)), qual([bicho('lion', a, 1, a.x + 40, a.y + 40)]), qual([bicho('deer', a, 1), bicho('deer', a, 2)]), qual([...rio(a, 3), bicho('lion', z, 1)]), qual([bicho('croc', a, 1), ...rio(z, 3)])] : []; G.inSim--;
  ok('d21 o chão das feras', R.join() === 'o mais perto,o outro,o mais perto,o mais perto,o outro,o mais perto', z ? `dois veios de prata, um ${r2(G.dist(z.x, z.y, d.set.cx, d.set.cy) - G.dist(a.x, a.y, d.set.cx, d.set.cy))} casas mais longe; sem feras abre-se ${R[0]}; com três crocodilos a viver no mais perto, ${R[1]}; com um leão que só ali passa, ${R[2]}; com dois veados, ${R[3]}; três crocodilos no mais perto e um leão no outro, ${R[4]}; um no mais perto e três no outro, ${R[5]}` : 'sem chão para os dois veios');
  // (a town whose nets ask for every hand it has, no woodcutter nor forager to spare: the mine of the awaited money calls one of them, and one
  // only; a hungry town, or one whose people has its money, sends him back to his own trade)
  const h = povo('romano', 29), fh = h.f, sh = h.set; h.S.ores.length = 0; for (const k of ['prata', 'moedas']) poe(h, k, 0); delete fh.din; const vh = veio(h, 'prata', 5, 16); G.inSim++; const mh = vh && V.addBuilding('mina', vh.x, vh.y, sh.id, true); if (mh) E.onPlaced(mh); h.S.clock += 2;
  const dem = E.demand; let maos = 0; E.demand = (s, f, A) => ({ mineiro: maos, pescador: A }); const gente = [...h.S.villagers.values()].filter(v => v.set === sh.id && v.age >= 16 && v.age < 62); for (const v of gente) { v.role = null; v.job = 0; }
  const n = r => gente.filter(v => v.role === r).length, reparte = (quer, comida, tem) => { maos = quer; fh.stock.food = comida; if (tem) Di.prova(fh).n.prata = 6; else delete fh.din; const l = V.tradeLog.length; for (let i = 0; i < 6; i++) V.forceUpdate(); return { m: n('mineiro'), p: n('pescador'), L: V.tradeLog.slice(l).map(e => `${e.from || 'sem ofício'} → ${e.to} (${e.why})`).join(', ') }; };
  const antes = reparte(0, 400), espera = reparte(2, 400), quem = gente.find(v => v.role === 'mineiro'), faminta = reparte(2, 3), outra = reparte(2, 400), rica = reparte(2, 400, true); E.demand = dem; G.inSim--;
  const chama = 'pescador → mineiro (mina)', volta = 'mineiro → pescador (volta)';
  ok('d21 a primeira mão', !!mh && antes.p >= 6 && antes.m === 0 && espera.m === 1 && espera.L === chama && faminta.m === 0 && faminta.L === volta && outra.L === chama && rica.m === 0 && rica.L === volta && !!quem && !quem.roleBack, `${gente.length} adultos, ${antes.p} nas redes e nenhum a sobrar; com a mina de prata do povo que espera o seu dinheiro: ${espera.L || 'ninguém'}; com fome: ${faminta.L || 'ninguém'}; outra vez com pão: ${outra.L || 'ninguém'}; com o dinheiro já feito: ${rica.L || 'ninguém'}`);
});

parte('d22', () => {
  // (a town of a score: eight houses, a temple and a half-dug silver mine under way, its works at their ceiling; everyone housed and fed)
  const casas = ['coletoria', 'forja', 'workshop', 'mercado', 'storehouse'];
  const c = povo('romano', 17), { S, f, set } = c; S.ores.length = 0; const seca = () => { for (const q of ['prata', 'cobre', 'cacau', 'moedas']) poe(c, q, 0); delete f.din; }; seca(); M.saltar(5); seca(); G.inSim++;
  const semTeto = () => { for (const b of [...S.buildings.values()]) if (b.set === set.id && (casas.includes(b.type) || !b.built)) V.removeBuilding(b); }; semTeto(); const pao = () => { f.stock.food = 400; f.stock.wood = 60; f.stock.stone = 30; }; pao();
  const lar = V.addBuilding('hut', ...V.findSite(set, 'hut'), set.id, true), abriga = () => { for (const v of S.villagers.values()) if (v.set === set.id) v.home = lar.id; }; abriga();
  let mina, templo; const obras = () => { semTeto(); S.ores.length = 0; const o = veio(c, 'prata', 6, 20); mina = o && V.addBuilding('mina', o.x, o.y, set.id, false); if (mina) E.onPlaced(mina); for (let i = 0; i < 8; i++) V.handFound(set, 'house', G.Escala.n0('house'), { R: 30 }); templo = V.handFound(set, 'temple', G.Escala.n0('temple'), { R: 30 }); }; obras();
  const abertas = () => [...S.buildings.values()].filter(b => b.set === set.id && !b.built && b.type !== 'ruin'), n0 = abertas().length;
  // (what the planner's look begins: read, and taken away again unless it stays)
  const olha = fica => { pao(); const L0 = new Set(S.buildings.keys()); V.planNow(set); const L = [...S.buildings.values()].filter(b => !L0.has(b.id)); if (!fica) for (const b of L) V.removeBuilding(b); return L; }, diz = L => L.map(b => b.type).join(', ') || 'nada';
  const pop = V.pop(set.id), sem = diz(olha()); poe(c, 'prata', 8); poe(c, 'moedas', 5); const outros = Di.frase(f); poe(c, 'moedas', 0); const frase = Di.frase(f), alguem = [...S.villagers.values()].find(v => v.set === set.id && v.age >= 18); alguem.home = 0; const semCasa = diz(olha()); abriga();
  f.civ = 'egipcio'; poe(c, 'prata', 0); poe(c, 'cobre', 8); const eg = diz(olha()), fe = Di.frase(f); f.civ = 'romano'; poe(c, 'cobre', 0); poe(c, 'prata', 8);
  const R = olha(true), of = R[0]; V.planNow(set); pao(); const v1 = set.vez || 0, quem = !!of && V.cashWork(set.id) === of, falta = of ? of.need.stone || 0 : 0, guarda = of && [of, templo, mina].map(b => V.stoneFor(b)).join('/'), pri = of ? [of, templo, mina].map(b => V.workPri(b)) : [];
  // (its silver gone, the mine has the turn back; the workshop up, or the money made, nobody has it)
  poe(c, 'prata', 0); const volta = V.cashWork(set.id) === mina; poe(c, 'prata', 8); let pronta = 1, casa = null, rica = '', dela = 1; if (of) { V.completeBuilding(of); pronta = V.cashWork(set.id); casa = Di.casa(f); V.removeBuilding(of); Di.prova(f).n.prata = 6; rica = diz(olha()); dela = V.cashWork(set.id); delete f.din; }
  ok('d22 o teto do dinheiro', pop >= 14 && n0 >= 10 && sem === 'nada' && semCasa === 'nada' && diz(R) === 'workshop' && eg === 'storehouse' && v1 === 1 && quem && falta >= 8 && guarda === `30/${30 - falta}/${30 - falta}` && pri[0] < -V.GREAT_PRI && !pri[1] && !pri[2] && volta && !pronta && !!casa && casa.type === 'workshop' && rica === 'nada' && !dela && /já tem prata, mas não há oficina nem forja/.test(frase) && /de outros povos, mas ainda não a sua, porque não há oficina/.test(outros) && /já tem cobre, mas não há armazém nem mercado/.test(fe),
    `${pop} de gente, ${n0} obras abertas e uma mina de prata entre elas; sem prata começa ${sem}; com oito de prata e casa nenhuma onde a bater, ${diz(R)}${v1 ? ', com a vez' : ''}; com alguém sem casa, ${semCasa}; o Egito com oito de cobre, ${eg}; a oficina pede ${falta} de pedra, e de 30 ela, o templo e a mina podem levar ${guarda}; sem a prata a vez ${volta ? 'volta à mina' : 'NÃO volta'}; com a oficina em pé, ${pronta ? 'alguém a tem' : 'ninguém a tem'}; com o dinheiro já feito começa ${rica}; «${frase}»`);
  // (lived by the leap, the store empty of stone and rock about the town; no pottery: a wait for bricks is another matter, D-075. Three years at the
  // most, a year being one day of work: fifty-two loads by hand, and the batch is made in a morning. The one builder of a town of seventeen, on
  // the tree joined to the trunk, had the roof up on the second evening)
  casas.push('olaria'); obras(); seca(); poe(c, 'prata', 8); pao(); f.stock.stone = 0; let pedras = 0;
  for (let r = 6; r <= 18 && pedras < 8; r++) for (let k = 0; k < r * 8 && pedras < 8; k++) { const a = k / (r * 8) * 6.283, x = Math.round(set.cx + Math.cos(a) * r), y = Math.round(set.cy + Math.sin(a) * r), i = y * G.N + x; if (!G.W.inb(x, y) || !G.W.walkable(i) || S.occ[i] || S.road[i] || S.objAt[i] || S.treeAt[i] || S.ores.some(o => o.x === x && o.y === y) || !G.W.townReaches(set, x, y)) continue; if (G.Nature.addRock(x + 0.5, y + 0.5, 40)) pedras++; } G.inSim--;
  linhas.length = 0; let ano = 0, passos = 0; for (; ano < 3 && !f.din; ano++) M.saltar(1, () => { if (!f.din) passos++; paz(S); f.stock.food = Math.max(f.stock.food, 200); });
  const L = linhas.filter(x => x[5] === 'moedas' && x[8] === 'cunhagem').reduce((n, x) => n + x[6], 0), oc = [...S.buildings.values()].find(b => b.type === 'workshop'), q = bad();
  ok('d22 vivido', !!f.din && f.din.n.prata === L && L >= 6 && !!oc && oc.built && !q.length && M.limpo(), `armazém sem pedra e ${pedras} rochas à volta: ${oc ? 'a oficina ' + (oc.built ? 'em pé' : 'a ' + Math.round(oc.progress * 100) + ' %') : 'nenhuma oficina'}, ${f.din ? `o primeiro lote ao fim de ${r2(passos / 200)} anos, ${L} denários` : `nenhum denário em ${ano} anos`}${q.length ? ' ' + JSON.stringify(q[0]) : ''}`);
});

parte('d13', () => {
  const c = povo('romano', 29), f = c.f; const pop = G.Fac.pop(f.id); poe(c, 'moedas', pop * 40); poe(c, 'prata', 2); f.din = { d: 1, de: 'antes', n: {} }; const diz0 = Di.espera(f), pode = Di.pode(f); G.inSim++; const r = Di.faz(f, c.b, c.v.id); const cr = c.S.history.map(h => h.txt).filter(t => /primeir/.test(t) && t.includes(f.name) && !/aprendeu/.test(t)); D.make(c.F, 'prata', 10, { code: 'prova' }); const segundo = Di.pode(f); G.inSim--;
  const e = povo('egipcio', 29); G.Civ.learn(e.f, 'bronze', 'prova'); poe(e, 'moedas', 0); poe(e, 'cobre', Di.do(e.f).lote); const eg = Di.pode(e.f); poe(e, 'cobre', 0); const fr = Di.frase(e.f);
  ok('d13 a primeira vez', diz0 === 'prata' && !!pode && r.ok && f.din.n.prata > 0 && cr.length === 1 && !segundo && !Di.espera(f) && !!eg && /cobre/.test(fr), `Roma com ${pop * 40} moedas de antes e 2 de prata: ${r.ok ? 'cunhou ' + r.n : 'nada — ' + r.why}; «${cr[0] || 'sem crônica'}»; depois, com o tesouro farto: ${segundo ? 'segue cunhando' : 'espera'}; o Egito do bronze com um lote de cobre: ${eg ? 'pesa' : 'nada'}`);
  // (the collector who cannot)
  const g = povo('grego', 83); poe(g, 'prata', 10); poe(g, 'moedas', 0); g.S.time = 0.4; for (const v of g.S.villagers.values()) { if (v.role === 'cobrador') v.role = 'coletor'; v.job = 0; v.sleeping = false; v.hunger = 10; } g.v.role = 'cobrador'; g.v.job = g.b.id; const cham = (faz, desfaz) => { delete g.f.dinDia; faz(); G.inSim++; const w = Di.chama(g.f); if (w) G.Vg.endTask(w); G.inSim--; desfaz(); return !!w && w.id !== g.v.id; };
  const dele = cham(() => { }, () => { }), preso = cham(() => { g.v.jail = { x: 1 }; }, () => { g.v.jail = null; }), corpo = cham(() => { g.S.avatar = { id: g.v.id }; }, () => { g.S.avatar = null; }), nav = G.Naval && G.Naval.away, mar = cham(() => { G.Naval = G.Naval || {}; G.Naval.away = v => v.id === g.v.id; }, () => { G.Naval.away = nav; });
  ok('d13 o cobrador que não pode', !dele && preso && corpo && mar, `livre: ${dele ? 'chamou outro' : 'é dele'}; preso: ${preso ? 'outro faz' : 'ninguém'}; no corpo do deus: ${corpo ? 'outro faz' : 'ninguém'}; no mar: ${mar ? 'outro faz' : 'ninguém'}`);
});

parte('d14', () => {
  const mau = []; const c = povo('romano', 61), B = G.Biz; const bens = Object.keys(E.PRICE).filter(k => E.PRICE[k] > 0 && k !== 'moedas'); let n = 0;
  for (const civ of CIVS) { c.f.civ = civ; for (const k of bens) { n++; const z = { fac: c.f.id, margin: {}, inv: {}, cost: {}, owe: {} }; const p = Di.preco(c.f, k), a = Di.atacado(c.f, k); c.f.stock[k] = 0; if (Math.abs(a / p - 0.6) > 1e-9) mau.push(`${civ} ${k}: atacado ${r2(a / p)}`); const banca = B.price(z, k), piso = B.floor(z, k); if (piso > Math.max(0.05, a * 1.05) + 0.011 || piso < a * 1.05 - 0.011) mau.push(`${civ} ${k}: piso ${piso} de ${r2(a)}`); if (p > 1 && banca < piso) mau.push(`${civ} ${k}: a banca vende a ${banca}, abaixo do piso ${piso}`); if (G.Porto && G.Porto.payOf && Math.abs(G.Porto.payOf(k, 10, c.f) - Math.max(0.1, r2(p * 1.2))) > 0.011) mau.push(`${civ} ${k}: a estiva`); } } c.f.civ = 'romano';
  ok('d14 um preço só', !mau.length && n > 60, `${n} preços em seis povos: o atacado é 0,6 do que o povo dá pelo bem, e a banca nunca vende abaixo do seu piso${mau.length ? ' — ' + mau.length + ': ' + mau.slice(0, 4).join('; ') : ''}`);
});

parte('d15', () => {
  const S0 = () => { M.novo({ seed: 7, type: 'continente', size: 64, tribes: 2, civs: ['romano', 'grego'] }); M.viver(2); const S = G.S; const [W, L] = [...S.factions.values()]; const r = G.Fac.rel(W.id, L.id); r.met = true; r.st = 'guerra'; W.st.lost = 0; L.st.lost = 8; W.st.kills = 8; W.weariness = 90; L.stock.food = 200; L.stock.stone = 120; L.stock.moedas = 0; W.stock.moedas = 0; return { S, W, L, r }; };
  const paz1 = (cheio) => { const { S, W, L, r } = S0(); const cap = V.cap(W.id); for (const k of ['food', 'stone']) W.stock[k] = cheio ? cap : 0; if (!cheio) L.stock.food = 100; const a = { ...W.stock }, h0 = S.history.length, f0 = G.Politics.strength; G.Politics.strength = id => (id === W.id ? 60 : 30); S.divinePeace = 1; G.inSim++; const ok1 = G.Politics.answerPeace(L, W, r); G.inSim--; G.Politics.strength = f0; S.divinePeace = 0; const t = S.history.slice(h0).map(h => h.txt).find(t => /tributo|derrota/.test(t)) || ''; return { ok1, t, food: Math.round(W.stock.food - a.food), stone: Math.round(W.stock.stone - a.stone) }; };
  const c = paz1(true), v = paz1(false); const num = (t, w) => +(((t.match(new RegExp(`(\\d+) de ${w}`)) || [])[1]) || 0);
  ok('d15 o tributo da paz', c.ok1 && c.food === 0 && !/pagou tributo/.test(c.t) && /cheios/.test(c.t) && v.ok1 && num(v.t, 'comida') === v.food && v.food > 0 && num(v.t, 'pedra') === v.stone, `armazém cheio: «${c.t}»; vazio: «${v.t}» (entraram ${v.food} de comida e ${v.stone} de pedra)`);
  // (the bribe: a brotherhood with twelve coins in a house, and one without)
  const suborno = rico => {
    const c = povo('romano', 37); const S = c.S; c.f.din = { d: 1, de: 'cunhagem', n: { prata: 60 } }; G.inSim++; const [ha, hb] = [0, 1].map(() => { const p = V.findSite(c.set, 'house'); return V.addBuilding('house', p[0], p[1], c.set.id, true); }); G.inSim--; const [w, m] = [...S.villagers.values()].filter(v => v.age >= 16); w.home = ha.id; m.home = hb.id; ha.coin = 0; hb.coin = 0; if (rico) D.make('h:' + hb.id, 'moedas', 30, { code: 'prova' });
    const q = { id: 9001, name: 'A Ordem', creed: 'ouro', members: [{ id: m.id, rank: 'mestre' }], master: m.id, lodges: [{ id: 1, x: hb.x, y: hb.y, name: 'um porão', kind: 'fachada', next: 1e9 }], wit: [{ id: w.id, soc: 9001, day: S.day, lodge: 1, fate: 'comprar', at: 0 }], facs: [c.f.id], fac: c.f.id }; (S.secrets || (S.secrets = { socs: [], rumors: [], meets: [], inq: [], fakes: [], nr: 1 })).socs.push(q); const R0 = G.R; G.R = () => 0.5; G.inSim++; let e = ''; try { G.Secrets.update(3.1); } catch (x) { e = x.message; } G.inSim--; G.R = R0; const W = q.wit[0];
    const K = G.Stories && G.Stories.DEF && G.Stories.DEF.testemunha; return { e, pago: W.pago, feito: W.done, casa: r2(ha.coin || 0), K: !!K };
  };
  const s = require('fs').readFileSync(require('path').join(__dirname, '..', 'js', 'story-secrets.js'), 'utf8'), sp = require('fs').readFileSync(require('path').join(__dirname, '..', 'js', 'story-politics.js'), 'utf8'); const rico = suborno(true), seco = suborno(false); const fala = /sem \? 'tt-visita' : 'tt-comprad'/.test(s) && /sem \? 'tt-recado' : 'tt-moedas'/.test(s) && /w\.pago === 0 \? 'tt-visita' : 'tt-comprad'/.test(sp) && /K\('tt-visita'/.test(sp);
  ok('d15 o suborno', rico.pago === 1 && rico.casa === 12 && seco.pago === 0 && seco.casa === 0 && seco.feito === 1 && fala, `irmandade com dinheiro: ${JSON.stringify(rico)}; sem: ${JSON.stringify(seco)}; a história sem moeda conta a visita: ${fala}`);
});

parte('d16', () => {
  const saque = (sabe, civ, k) => {
    M.novo({ seed: 7, type: 'continente', size: 64, tribes: 2, civs: [civ, 'romano'] }); M.viver(2); const S = G.S; paz(S); const [N, R] = [civ, 'romano'].map(c => [...S.factions.values()].find(q => q.civ === c)); const alvo = G.Fac.capitalOf(R.id), casa = G.Fac.capitalOf(N.id); if (sabe) G.Civ.learn(N, 'moeda', 'prova'); N.stock.prata = N.stock.cacau = 0; R.stock.prata = R.stock.cacau = 5; R.stock.food = 80; N.stock.food = 40;
    const r = G.Fac.rel(N.id, R.id); r.met = true; r.st = 'guerra'; const homens = [...S.villagers.values()].filter(v => v.set === casa.id && v.age >= 18 && v.age < 50 && D.strength(v) > 5).slice(0, 3); const b = G.War.makeBand(N, R, alvo, homens, 'saque', { from: casa.id }); b.st = 'ataque'; b.reached = true;
    // (the raiders at the door of the store, their arms empty; the town's own people a long walk away: the case is the load, not the fight)
    const leva = p => { for (const v of S.villagers.values()) if (v.set === alvo.id) { G.Vg.endTask(v); v.x = p.cx + 0.5; v.y = p.cy + 0.5; v.path = null; } }; leva(casa); const loja = V.nearestDropoff(alvo.cx, alvo.cy, alvo.id), [fx, fy] = V.frontTile(loja);
    homens.forEach((v, i) => { if (v.carry) D.use('v:' + v.id, v.carry.k, v.carry.n, { code: 'prova', mine: true, part: true }); v.x = fx + 0.3 + i * 0.2; v.y = fy + 0.5; v.path = null; }); linhas.length = 0; for (let i = 0; i < 40 && !homens.every(v => v.carry); i++) M.viver(0.5);
    const maos = homens.map(v => (v.carry ? `${v.carry.n} de ${v.carry.k}` : 'nada')), prata = homens.filter(v => v.carry && v.carry.k === k), tomou = linhas.filter(e => e[8] === 'saque' && e[5] !== 'food' && e[3] === 'f:' + R.id).map(e => e[6]), diz = prata.length ? G.War.taskText(prata[0], prata[0].task) : '';
    leva(alvo); b.st = 'retorno'; b.t = 0; for (const v of homens) { v.x = casa.cx + 0.5; v.y = casa.cy + 0.5; v.path = null; v.task.dest = null; } for (let i = 0; i < 60 && homens.some(v => v.task && v.task.type === 'band'); i++) M.viver(0.5); if (G.War.bands.has(b.id)) G.War.disband(b); const cr = S.history.slice(-6).map(h => h.txt).find(t => /terminou/.test(t)) || '';
    const chegou = linhas.filter(e => e[8] === 'saque' && e[5] === k && e[4] === 'f:' + N.id).reduce((s, e) => s + e[6], 0); return { maos, prata: prata.length, tomou, resta: R.stock[k], casa: N.stock[k], chegou, diz, cr, q: bad() };
  };
  const certo = x => x.prata === 1 && x.maos.filter(y => /food/.test(y)).length === 2 && x.tomou.length === 1 && x.tomou[0] >= 1 && x.resta === 5 - x.tomou[0] && x.casa === x.tomou[0] && x.chegou === x.tomou[0] && !x.q.length;
  const a = saque(true, 'nordico', 'prata'), c = saque(true, 'asteca', 'cacau'), z = saque(false, 'nordico', 'prata');
  ok('d16 a prata do saque', certo(a) && certo(c) && /Saqueando prata/.test(a.diz) && a.cr.includes(`${a.tomou[0]} de prata`) && z.prata === 0 && !z.tomou.length && z.resta === 5 && !z.q.length && M.limpo(), `quem paga em prata: ${a.maos.join(', ')} — «${a.diz}» —, e ${a.chegou} de prata no armazém de casa; «${a.cr}»; quem conta em cacau, com prata e cacau à vista: ${c.maos.join(', ')}; quem não sabe a moeda: ${z.maos.join(', ')}${a.q.concat(c.q, z.q).slice(0, 2).map(x => ' — ' + x.msg).join('')}`);
});

parte('d17', () => {
  M.novo({ seed: 7, type: 'continente', size: 64, tribes: 2, civs: ['egipcio', 'romano'] }); M.viver(2); const S = G.S; const [A, B] = [...S.factions.values()], r = G.Fac.rel(A.id, B.id); r.met = true; S.divinePeace = 0; const mau = [], diz = [];
  const cobica = k => { A.dep = { [k]: { from: B.id, n: 60, day: S.day } }; if (A.eco && A.eco.last && A.eco.last.made) A.eco.last.made[k] = 0; return G.Trade.covet(A, B); };
  // (the mine of a metal, in the seller's capital, by the hand)
  const mina = k => { const s = G.Fac.capitalOf(B.id), p = V.findSite(s, 'house'); G.inSim++; const b = V.addBuilding('mina', p[0], p[1], s.id, true), o = { id: S.nextId++, kind: k, x: b.x, y: b.y, amt: 60, mine: b.id }; S.ores.push(o); b.ore = o.id; G.inSim--; return o; };
  for (const [k, o, lugar] of [['prata', 'a prata', 1], ['ouro', 'o ouro', 1], ['cobre', 'o cobre', 1], ['estanho', 'o estanho', 1], ['joias', 'as joias'], ['tecido', 'o tecido'], ['ceramica', 'a cerâmica'], ['peles', 'as peles']]) {
    const de = o.replace(/^o/, 'do').replace(/^as/, 'das').replace(/^a(?= )/, 'da'), T = de.replace(/ (.)/, (m, c) => ' ' + c.toUpperCase()), quer = lugar ? `as minas de ${E.name(k)}` : o; const w0 = G.Wars.warOf(A.id, B.id); if (w0) w0.end = S.day; r.st = 'paz'; S.saga.seeds = []; S.saga.stories = [];
    const fez = d => { G.inSim++; E.made(B, k, 1); G.inSim--; B.eco.fez[k] = S.day - d; };
    if (lugar) { for (const q of S.ores) if (q.kind === k && q.mine) q.amt = 0; fez(0); if (cobica(k)) mau.push(`${k}: cobiçado sem mina nenhuma`); const v = mina(k); v.amt = 0; if (cobica(k)) mau.push(`${k}: cobiçado com a mina esgotada`); v.amt = 60; }
    else { if (B.eco.fez) delete B.eco.fez[k]; if (cobica(k)) mau.push(`${k}: cobiçado de quem nunca o fez`); fez(9); if (cobica(k)) mau.push(`${k}: cobiçado de quem o fez há nove anos`); fez(2); }
    const c = cobica(k); G.inSim++; G.Trade._why = c && c.why; G.Politics.declareWar(A, B, 'riqueza'); G.Stories.update(0.5); const sd = S.saga.seeds.find(q => q.type === 'guerra-rica'), h = S.saga.stories.find(q => q.type === 'guerra-rica') || sd && G.Stories._promote(sd); G.inSim--;
    const w = G.Wars.warOf(A.id, B.id); if (!c || c.why !== `para tomar ${quer} de ${B.name}`) mau.push(`${k}: «${c && c.why}»`); if (!w || !w.name.endsWith(`Guerra ${de}`)) mau.push(`${k}: «${w && w.name}»`); if (!h || !(h.title === `A Guerra ${T}` || /^A Cobiça de /.test(h.title))) mau.push(`${k}: «${h && h.title}»`); if (h && !h.log.includes(`tomar ${quer} de`)) mau.push(`${k}: «${h.log}»`); if (c && w && h) diz.push(`${w.name} («${h.title}», ${c.why.replace(` de ${B.name}`, '')})`);
  }
  ok('d17 a guerra pela prata', !mau.length && diz.length === 8 && M.limpo(), mau.length ? 'FALTA: ' + mau.slice(0, 4).join('; ') : diz.join(', '));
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
  // (the silver of a save of before, where its streets already run)
  const S7 = G.S, tira = () => { S7.ores = S7.ores.filter(q => q.kind !== 'prata'); S7.oresV = 2; E.genSilver(S7); return S7.ores.filter(q => q.kind === 'prata'); }; const r0 = tira(); const pos = r0.map(q => q.y * G.N + q.x); for (const i of pos) S7.road[i] = 2; const r1 = tira(); const rua = r1.filter(q => S7.road[q.y * G.N + q.x]).length, coracao = r1.filter(q => [...S7.settlements.values()].some(s => G.dist(s.cx, s.cy, q.x, q.y) < 5)).length; for (const i of pos) S7.road[i] = 0; ok('d7 a prata fora das ruas', r0.length > 0 && r1.length > 0 && !rua && !coracao, `calçadas as ${r0.length} casas em que ela nascia, nascem ${r1.length}, nenhuma na rua (${rua}) nem no meio de uma cidade (${coracao})`);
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
  // (the die of the small: another drawing up to 32 px, another for each ruler, flat, with no signs; and the signs, nobody's letters and two sets)
  { const f = [...S.factions.values()].find(q => q.civ === 'grego'), m = G.Moeda.svg(f, 24), g = G.Moeda.svg(f, 96); if (m === g || m !== G.Moeda.svg(f, 32) || g !== G.Moeda.svg(f) || G.Moeda.src(f, 24) === G.Moeda.src(f, 96) || !G.Moeda.fig(f, 24).includes(G.Moeda.src(f, 24)) || !G.Moeda.fig(f, 52).includes(G.Moeda.src(f))) mau.push('o cunho pequeno não serve o tamanho pequeno'); if (/NaN|undefined|<filter|<text/.test(m)) mau.push('o cunho pequeno com relevo ou quebrado'); if (m.length > 6000) mau.push(`o cunho pequeno com ${m.length} letras`); const l0 = f.leader, sv = new Set(), L = [...S.villagers.values()].filter(v => G.Fac.idOfV(v) === f.id && v.age >= 16).slice(0, 12); for (const v of L) { f.leader = v.id; sv.add(G.Moeda.svg(f, 24)); } f.leader = l0; if (sv.size < L.length * 0.8) mau.push(`${sv.size} cunhos pequenos para ${L.length} governantes`);
    const Q = G.Cunho.SINAIS, t = Q.romano.concat(Q.grego); if (new Set(t).size !== t.length || t.length < 12) mau.push('os sinais repetidos'); }
  const N = [...S.factions.values()].find(q => q.civ === 'nordico'); if (G.Moeda.de(N).rei || G.Moeda.de(N).chave !== 'nordico') mau.push('o nórdico com um rei'); for (const c of CIVS) if (/NaN|undefined/.test(G.Moeda.svg(c))) mau.push(c + ' quebrado'); const igual = G.Save.serialize().replace(/"savedAt":\d+/, '') === s0.replace(/"savedAt":\d+/, ''); if (!igual) mau.push('o mundo mudou');
  ok('d9 o rosto de quem governa', !mau.length, `${n} governantes, ${K.romano} cunhos romanos e ${K.grego} gregos, cada um o seu; o mundo igual: ${igual}${mau.length ? ' — ' + [...new Set(mau)].slice(0, 4).join('; ') : ''}`);
});

parte('d18', () => {
  M.pronto('metropole'); const S = G.S, conta = {}, livro = {}, made0 = E.made; linhas.length = 0; let anos = 0, forno = [], dito = '';
  E.made = function (f, k, n) { conta[k] = (conta[k] || 0) + n; return made0.apply(this, arguments); };
  // (until a vat and three workshops have finished something: the first year of that world is of pots and bricks only)
  while (anos < 4 && !(forno.length > 3 && (livro.cerveja || livro.mel))) { M.saltar(1); anos++; for (const k in livro) delete livro[k]; for (const e of linhas) if (e[3][0] === '@' && e[8] === 'fornada') livro[e[5]] = (livro[e[5]] || 0) + e[6]; forno = Object.keys(livro); }
  E.made = made0; const fora = forno.filter(k => Math.abs((conta[k] || 0) - livro[k]) > 0.02);
  // (and the panel says it, with the money by its own verb and name: «18 de moedas» stood among the goods)
  let cunhou = ''; for (const f of G.Fac.all()) { const m = (f.eco.last || {}).made || {}, k = forno.find(q => m[q] >= 1), t = (E.realmHTML(f, x => x).match(/Ontem: [^<]*/) || [''])[0]; if (k && !dito && t.includes(E.name(k))) dito = `${f.name}, ${t}`; if (m.moedas >= 1) cunhou = / de moedas/.test(t) || !t.includes(G.Moeda.quanto(Math.round(m.moedas), f)) ? 'O PAINEL DIZ MAL O DINHEIRO: ' + t : cunhou || 'dito'; }
  ok('d18 o que se faz conta-se', forno.length > 3 && !!(livro.cerveja || livro.mel) && !fora.length && !!dito && cunhou === 'dito' && M.limpo(), `${anos} ano(s) da metrópole, das fornadas e das tinas: ${forno.map(k => `${E.name(k)} ${r2(livro[k])}`).join(', ') || 'nada'}${fora.length ? ' — FORA DA CONTA: ' + fora.map(k => `${E.name(k)} ${r2(conta[k] || 0)} de ${r2(livro[k])}`).join(', ') : ', tudo na conta do povo'}; ${dito || 'O PAINEL DO POVO NÃO O DIZ'}${cunhou === 'dito' ? '' : ' — ' + (cunhou || 'NINGUÉM FEZ DINHEIRO')}`);
});

parte('d19', () => {
  M.pronto('metropole'); const S = G.S, St = G.Stories, Vg = G.Vg, esc = x => x, mal = [], dito = {}; let L = [], conto = '';
  const log0 = V.log, fim0 = St.finish; V.log = function (t) { L.push(String(t)); return log0.apply(this, arguments); };
  // (a sum of this people's money, by its name, and the loose word nowhere)
  const ve = (f, onde, t) => { const m = G.Moeda.de(f); t = t || ''; if (!new RegExp(`(^|\\D)\\d[\\d\u00a0]*(,\\d+)? (${m.nome}|${m.plural})\\b`).test(t) || /moeda/i.test(t)) mal.push(`${f.civ}, ${onde}: «${t.slice(0, 150) || 'nada'}»`); else (dito[onde] || (dito[onde] = [])).push(f.civ); };
  const gente = set => [...S.villagers.values()].filter(v => v.set === set.id && v.age >= 18 && v.age < 60 && !v.captive && !v.jail && !v.aboard && !v.ug);
  for (const f of [...G.Fac.all()].filter(q => E.coinage(q.id)).sort((a, b) => a.id - b.id)) {
    const set = G.Fac.capitalOf(f.id), P = gente(set), casas = [...S.buildings.values()].filter(b => b.set === set.id && b.built && G.BDEF[b.type].housing && b.res && (b.coin || 0) >= 2).sort((a, b) => b.coin - a.coin || a.id - b.id); if (!casas.length || P.length < 3) { mal.push(`${f.civ}: sem uma casa com dinheiro`); continue; }
    ve(f, 'a casa', (E.buildingHTML(casas[0], esc, esc).match(/Bem-estar[^]*?<br>/) || [''])[0]);
    ve(f, 'a cidade', (G.Urban.inspectorHTML({ urbS: set.id }, esc).match(/<span>Riqueza<\/span>([^<]*)/) || [])[1]);
    const d = G.Urban.districtsOf(set).find(q => q._st && q._st.homes); if (d) ve(f, 'o bairro', (G.Urban.inspectorHTML({ urbD: d.id }, esc).match(/<span>Riqueza<\/span>([^<]*)/) || [])[1]);
    const mesa = E.taskText(Object.assign(Object.create(P[0]), { role: 'cobrador' }), { type: 'desk' }); if (mesa !== `Contando ${G.Moeda.nome(2, f)} na coletoria`) mal.push(`${f.civ}, o cobrador: ${mesa}`);
    // (a black pearl sold for real, out of the treasury by the ledger: every way the story has of telling it)
    if ((f.stock.moedas || 0) < 40) D.make('f:' + f.id, 'moedas', 40, { code: 'prova' }); conto = ''; St.finish = (q, k, tom, t) => { conto = t; };
    for (let i = 0; i < 6 && !/ por | pagou /.test(conto); i++) G.inSim++, St.DEF.perola.arrive({ id: 9e5 + i, type: 'perola', protag: P[i % P.length].id, cast: {}, data: { plan: 'vender', toName: set.name }, chapters: [], st: 'ativa' }, P[i % P.length], { scened: 1 }), G.inSim--; St.finish = fim0; ve(f, 'a pérola', conto);
    // (a thief with a house's money in his purse, taken by a guard beside him)
    const g = P.find(v => v.role === 'vigia' || v.role === 'guerreiro'), th = P.find(v => v !== g && v.role !== 'vigia' && v.role !== 'guerreiro' && v.home && v.home !== casas[0].id); if (!g || !th) continue;
    const c = { id: S.nextId++, kind: 'furto', day: S.day, set: set.id, thief: th.id, house: casas[0].id, n: 1.4, x: th.x, y: th.y, seen: [], told: S.day, found: 0, st: 'aberto' }; (S.crimes || (S.crimes = [])).push(c); D.move('h:' + casas[0].id, 'p:' + th.id, 'moedas', 1.4, { code: 'roubo', by: th.id }); L = [];
    for (const v of [g, th]) { Vg.endTask(v); v.sleeping = false; v.inside = 0; v.path = null; v.hunger = 5; v.energy = 95; } const p = G.Village.frontTile(casas[0]); th.x = p[0] + 0.5; th.y = p[1] + 0.5; g.x = th.x + 0.4; g.y = th.y; g.hunt = c.id;
    Vg.H.setTask(th, { type: 'idle', pri: 1.6, wait: 60, kind: 'idle' }); Vg.H.setTask(g, { type: 'prender', crime: c.id, id: th.id, pri: 1.6, st: 0, look: 0 }); for (let k = 0; k < 120 && c.st === 'aberto'; k++) M.viver(0.25);
    const n = L.find(t => t.includes(th.name) && / de uma casa/.test(t)); if (n) ve(f, 'o ladrão', n); else if (c.st === 'aberto') mal.push(`${f.civ}, o ladrão: ninguém o prendeu`);
  }
  // (and who governs takes the rich houses' money: the last of each people, for it changes the regime)
  for (const f of [...G.Fac.all()].filter(q => E.coinage(q.id) && q.leader)) { L = []; G.inSim++; try { G.Polity.apply(f, 'estatizar', S.villagers.get(f.leader), 'prova'); } finally { G.inSim--; } const n = L.find(t => / e levaram /.test(t)); if (n) ve(f, 'a casa rica', n.replace(/^[^]* e levaram /, '')); }
  V.log = log0; const T = ['a casa', 'a cidade', 'o bairro', 'a pérola', 'o ladrão', 'a casa rica'], falta = T.filter(k => !(dito[k] || []).length);
  ok('d19 o nome em toda a parte', !mal.length && !falta.length && M.limpo(), mal.length || falta.length ? `${mal.slice(0, 5).join('; ')}${falta.length ? ' — NUNCA DITO: ' + falta.join(', ') : ''}` : `${T.map(k => `${k} ${dito[k].length} povos`).join(', ')}; «${conto}»`);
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
