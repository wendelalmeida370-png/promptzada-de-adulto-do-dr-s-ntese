'use strict';
// ============================================================
//  Trade in fine things, and what it does to the world.
//  A realm with ivory, silk, coffee or pearls to spare sends a
//  merchant with a pack horse (an Aztec trader carries it on his
//  back) to a people who has none; coin or goods come back. The
//  same road walked again and again gets a name — the Ivory Road,
//  the Silk Road — and the merchants who walk it grow rich: their
//  houses fly a banner, and a merchant elite can one day unseat a
//  tyrant and rule as a council. A people that is the only one
//  selling something holds a monopoly; one that buys it and
//  cannot make it may covet the coffee fields of its neighbour
//  and go to war for them. Caravans crossing hostile land are
//  robbed, and a robbed road can start a war of its own.
// ============================================================
(function (G) {
  const Tr = G.Trade = {};
  const E = G.Eco, P = G.Politics, R = G.Riches;
  const TAU = Math.PI * 2;
  const DAY = () => G.DAY_LEN;
  const log = (t, ic, x, y) => G.Village.log(t, ic, x, y);

  // what can be sold abroad: the riches, the crafts, and the ores of the bronze — the tin above all, rare, bought from afar (20h)
  // — and the gold and the silver (I-2 W): the silver a people without a vein of it needs for its money comes by the road, or by the sea
  const TRADE = R.KEYS.concat(['joias', 'tecido', 'ceramica', 'cobre', 'estanho', 'prata', 'ouro']);
  const ROUTE_NAME = { marfim: 'Rota do Marfim', seda: 'Rota da Seda', especiarias: 'Rota das Especiarias', incenso: 'Rota do Incenso', cafe: 'Rota do Café', cacau: 'Rota do Cacau', sal: 'Rota do Sal', perolas: 'Rota das Pérolas', peles: 'Rota das Peles', pele_rara: 'Rota das Peles', vinho: 'Rota do Vinho', azeite: 'Rota do Azeite', bacalhau: 'Rota do Bacalhau', mel: 'Rota do Mel', joias: 'Rota das Joias', ouro: 'Rota do Ouro', prata: 'Rota da Prata', tecido: 'Rota dos Tecidos', coral: 'Rota do Coral', plumas: 'Rota das Plumas', tamaras: 'Rota das Tâmaras', ceramica: 'Rota das Ânforas', couro_exotico: 'Rota dos Couros', chifre: 'Rota do Chifre' };
  const routeName = k => ROUTE_NAME[k] || ('Rota ' + (R.GOODS[k] && R.GOODS[k].g === 'f' ? 'da' : 'do') + (R.GOODS[k] && R.GOODS[k].pl ? 's' : '') + ' ' + G.cap(E.name(k)));
  const rkey = (a, b, k) => a + '>' + b + ':' + k;
  const routes = () => G.S.luxRoutes || (G.S.luxRoutes = {});
  Tr.routes = routes;

  // ------------------------------ choosing a caravan ------------------------------
  // (what a people keeps back: a little of each good; of the stuff of its money, some batches of it — G.Dinheiro.reserva —; of the gold,
  // the goldsmith's and the treasury's)
  const surplus = (f, k) => Math.floor((f.stock[k] || 0) - Math.max(R.GOODS[k] && R.GOODS[k].tier === 'raro' ? 0 : 2, k === 'ouro' ? 6 : 0, G.Dinheiro.reserva(f, k)));
  // (the worth of a unit to a people: by what it prizes — G.Dinheiro.preco, D-1174 —, and half as much again for the stuff of its own
  // money when it has none)
  const worth = (f, k) => G.Dinheiro.preco(f, k) * (G.Dinheiro.quer(f.id, k) && (f.stock[k] || 0) < 4 ? 1.5 : 1);
  function partnerOK(a, b) {
    const r = G.Fac.rel(a.id, b.id); if (!r || !r.met || !b.alive) return null;
    if (!(r.st === 'paz' || r.st === 'alianca' || r.st === 'vassalo' || r.st === 'tregua') || r.op < -15) return null;
    return r;
  }
  function bestDeal(a) {
    let best = null;
    for (const b of G.Fac.all()) {
      if (b.id === a.id) continue; const r = partnerOK(a, b); if (!r || (r.luxDay || 0) > G.S.day) continue;
      const ca = G.Fac.capitalOf(a.id), cb = G.Fac.capitalOf(b.id); if (!ca || !cb) continue;
      const land = G.W.sameLand(ca.cx, ca.cy, cb.cx, cb.cy);
      if (!land) continue; // (overseas, the merchant ships carry it)
      for (const k of TRADE) {
        const n = surplus(a, k); if (n < 2) continue;
        if ((b.stock[k] || 0) >= 4) continue; // they have their own
        const made = b.eco && b.eco.last && b.eco.last.made && b.eco.last.made[k] || 0; if (made > 2) continue;
        const v = worth(b, k) * Math.min(n, 8) * (1 + (r.trade || 0) * 0.02) * (R.LUX.includes(k) ? 1.3 : 1) - G.dist(ca.cx, ca.cy, cb.cx, cb.cy) * 0.05;
        if (!best || v > best.v) best = { b, k, n: Math.min(n, 8), v, r };
      }
    }
    return best && best.v > 3 ? best : null;
  }
  Tr.launch = a => launch(a);
  // (whose day is at home by the house's own rules — the ill or badly wounded in bed, the old one minding the little ones, the
  // widowed in the first hours of grief: G.Lar —: no errand of the road takes them, as the plaza does not (act-lazer.js). The
  // caravan took Brynhild of Mênfis the morning after Arne died, from her rest by the fire, to sell pottery to another people:
  // she was never home to grieve, L-773)
  Tr.homeBound = v => !!(G.Lar && (G.Lar.bedrest(v) || G.Lar.minder(v) || G.Lar.grief(v)));
  function launch(a) {
    const S = G.S; const d = bestDeal(a); if (!d) return;
    const cap = G.Fac.capitalOf(a.id); if (!cap) return;
    // the merchant: someone of the market if there is one, otherwise a willing adult — with the hands free: never one in the
    // leg of an operation under way (Vg.handsBusy, D-094), as the choices of the war are made (L-461), and as the trader of the
    // trade between peoples (politics.js): a caravan took Sven, the actor of Hedeby, from the stage of the day's show, and
    // the show was called off «sem atores», L-508 —; and awake: the caravans go by day, and at dawn the town is still in bed — the
    // merchant was taken from it before her hour, as no errand from outside takes a sleeper (Vg.give) —; and not one whose day is
    // at home (Tr.homeBound, L-773)
    let m = null;
    for (const v of S.villagers.values()) {
      if (v.set !== cap.id || v.captive || v.sleeping || v.age < 18 || v.age > 58 || v.id === a.leader || v.role === 'guerreiro' || v.carry || (v.task && v.task.pri >= 2) || G.Vg.handsBusy(v) || Tr.homeBound(v)) continue;
      if (v.role === 'mercador' || v.merchant) { m = v; break; }
      if (!m && (v.role === 'coletor' || v.role === 'lenhador' || v.role === 'feirante')) m = v;
    }
    if (!m) return;
    d.r.luxDay = S.day + 0.6 + G.R() * 0.6;
    G.Vg.endTask(m); m.merchant = (m.merchant || 0) + 1;
    // (the goods out of the people's store onto the pack horse, in the ledger; a fur keeps the beast it came from)
    const beast = d.k === 'peles' ? G.pick(['wolf', 'bear', 'fox']) : undefined;
    if (!G.Depot.move('f:' + a.id, 'v:' + m.id, d.k, d.n, { code: 'caravana', by: m.id, pack: true, tag: beast ? { from: beast } : undefined }).ok) return;
    const t = G.Vg.setTask(m, { type: 'trade', to: d.b.id, from: a.id, give: d.k, n: d.n, want: 'moedas', lux: 1, pri: 1.8, kind: 'trade' });
    // a pack horse with saddlebags (the Aztec trader carries the load himself), born beside him on ground a horse stands on — by
    // the door of a mine, the step to his side was inside the mine; and him indoors, the nearest such ground (L-629, L-638)
    if (a.civ !== 'asteca' && G.Animals.DEF.cavalo) {
      const drop = G.Village.nearestDropoff(m.x, m.y, m.set);
      const jx = m.x - 0.4, jy = m.y + 0.2, at = G.Animals.walkOK({ kind: 'cavalo' }, jx, jy) ? [jx, jy] : [m.x, m.y];
      const h = G.Animals.spawn('cavalo', at[0], at[1], { dom: a.id, grown: 1, age: 4, hunger: 0.1, state: 'led', pen: drop ? drop.id : 0 });
      if (h) { G.Animals.aside(h, 3); h.ledBy = m.id; h.pack = d.k; if (t) t.pack = h.id; }
    }
    if (!a._caravan) { a._caravan = S.day; log(`${m.name} partiu de ${cap.name} com ${d.n} de ${E.name(d.k)} para vender em ${d.b.name}. É a primeira caravana de ${a.name}.`, 'trade', m.x, m.y); }
  }

  // ------------------------------ the merchant arrives ------------------------------
  const oldArrive = P.tradeArrive;
  P.tradeArrive = function (v, t) {
    if (!t.lux) return oldArrive(v, t);
    const S = G.S; const a = G.Fac.get(t.from), b = G.Fac.get(t.to); if (!a || !b || !b.alive) return false;
    const r = G.Fac.rel(a.id, b.id); if (!r || r.st === 'guerra') return false;
    // (who brings it: a merchant's hands, or a ship's hold — shipArrive below; what it fetches goes back the same way)
    const D = G.Depot; const src = v.ship ? 'l:' + v.shipId : 'v:' + v.id, dst = v.ship ? 'y:' + v.shipId : src;
    const k = t.give, n = v.carry && v.carry.k === k ? v.carry.n : t.n;
    // the goods into the buyers' store, in the ledger (up to its room, as always)
    if (v.ship) { if (D.get(src, k) > 0) D.store(src, b.id, k, D.get(src, k), { code: 'caravana', by: 0 }); }
    else if (v.carry) G.Vg.toStore(v, b.id, 'caravana');
    // the price: dearer for a monopoly, better for a people of traders
    const mono = Tr.monopolyOf(k) === a.id ? 1.5 : 1;
    const value = worth(b, k) * n * 1.15 * G.Civ.t(a.id, 'trade') * mono;
    // what they pay: coin, or something of theirs worth as much — out of their store into the merchant's pack, in the ledger
    // (coin only where both peoples know it: the merchant of a people without coin is paid in kind — L-305)
    let back = null; const pay = (q, m) => { if (m > 0 && D.move('f:' + b.id, dst, q, m, { code: 'caravana-paga', by: v.id || 0, pack: true }).ok) back = { k: q, n: m }; };
    if (E.coinage(b.id) && E.coinage(a.id) && b.stock.moedas >= value * 0.6) pay('moedas', Math.round(Math.min(value, b.stock.moedas * 0.5)));
    else {
      // barter: something of theirs worth as much (their own fine things first)
      const opts = TRADE.filter(q => q !== k && surplus(b, q) >= 1 && (a.stock[q] || 0) < 4).sort((x, y) => worth(a, y) - worth(a, x));
      const q = opts[0];
      if (q) pay(q, Math.max(1, Math.min(surplus(b, q), Math.round(value / worth(a, q)))));
      else { const g = ['food', 'wood', 'stone'].sort((x, y) => b.stock[y] - b.stock[x])[0]; pay(g, Math.min(Math.floor(b.stock[g] * 0.3), Math.round(value / G.Dinheiro.preco(b, g)))); }
    }
    r.op = Math.min(100, r.op + 4); r.friend = Math.min(100, (r.friend || 0) + 3); r.trade = (r.trade || 0) + 1;
    a.exports = (a.exports || 0) + value; b.imports = (b.imports || 0) + value;
    const im = b.dep || (b.dep = {}); im[k] = { from: a.id, n: ((im[k] && im[k].from === a.id ? im[k].n : 0) + n), day: S.day };
    // the merchant's house takes its share — in coin out of the treasury whose goods he sold, what there is of it (it was born of the
    // deal, out of nothing: D-1173; where the state trades for itself, the treasury has it all already) —,
    // where the merchant's people has coin: a people that does not know it gets no coins born of the deal, the house keeps
    // the renown of the road (L-305)
    const h = v.ship ? null : E.homeOf(v); const cut = Math.round(value * 0.18 * 10) / 10;
    const seized = G.Polity && (G.Polity.econOf(a) === 'estatal' || G.Polity.econOf(a) === 'comunal');
    const gain = ref => (E.coinage(a.id) ? D.move('f:' + a.id, ref, 'moedas', cut, { code: 'comissao', by: v.id || 0, part: true }) : null);
    if (seized) { if (h) h.trade = (h.trade || 0) + value * 0.3; }
    else if (h) { gain('h:' + h.id); h.trade = (h.trade || 0) + value; h.tradeGood = k; checkElite(h, v, a, k); } else if (!v.ship) gain('p:' + v.id);
    // the road gets a name when it is walked again and again
    const rt = routes(); const key = rkey(a.id, b.id, k); const ro = rt[key] || (rt[key] = { a: a.id, b: b.id, k, n: 0, since: S.day, val: 0 });
    ro.n++; ro.val += value; ro.last = S.day;
    const cb = G.Fac.capitalOf(b.id);
    if (ro.n === 3 && !ro.name) {
      ro.name = routeName(k);
      log(`Os mercadores de ${a.name} já fizeram três vezes o caminho até ${b.name} com ${E.name(k)}: nasceu a ${ro.name}.`, 'trade', cb ? cb.cx : v.x, cb ? cb.cy : v.y);
      G.Stories && G.Stories.signal('route', { a: a.id, b: b.id, k, name: ro.name, who: v.id });
    } else if (ro.n === 1 && (r.luxN = (r.luxN || 0) + 1) <= 2) {
      const who = v.ship ? `Um navio de ${a.name}` : `${v.name}, mercador${v.g === 'f' ? 'a' : ''} de ${a.name},`;
      log(`${who} vendeu ${n} de ${E.name(k)} em ${b.name}${back ? ' e volta com ' + back.n + ' de ' + E.name(back.k) : ''}.`, 'trade', v.x, v.y);
    }
    if (v.id && !v.ship) G.Stories && G.Stories.signal('luxSale', { who: v.id, a: a.id, b: b.id, k, n, value: Math.round(value), back: back ? back.k : '' });
    checkMonopoly(a, k);
    return true;
  };
  // the pack horse goes home with its merchant; when the trip ends it goes back to the stable
  function packTick() {
    const S = G.S;
    for (const a of [...S.animals.values()]) {
      if (!a.pack) continue;
      const v = S.villagers.get(a.ledBy);
      if (!v || !v.task || v.task.type !== 'trade') { G.Animals.remove(a); continue; }
      if (v.carry && v.carry.k) a.pack = v.carry.k;
    }
  }

  // ------------------------------ merchant houses: an elite ------------------------------
  function checkElite(h, v, f, k) {
    const S = G.S;
    if (h.elite || h.trade < 45) return;
    // (the banner is the family's — the household of the merchant who earned it, e.dono —, not the walls': Tr.keepHouses)
    h.elite = { k, since: S.day, fam: v.name, dono: v.id, ok: S.day };
    const set = S.settlements.get(h.set);
    log(`A família de ${v.name} enriqueceu vendendo ${E.name(k)} a outros povos: é a primeira casa de mercadores de ${set ? set.name : f.name}. Bandeira na porta, criados, seda na janela.`, 'trade', h.x, h.y);
    G.Stories && G.Stories.signal('elite', { who: v.id, fac: f.id, k, house: h.id });
  }
  Tr.eliteOf = function (fid) { const out = []; for (const h of G.S.buildings.values()) if (h.elite && G.Village.facOfSet(h.set) === fid) out.push(h); return out; };
  // ------------------------------ the merchant house is the family's, not the walls' (D-158) ------------------------------
  // The banner at the door, the tally of the house's trade and its good belong to a household — that of e.dono, the merchant
  // who earned them, and after him or her of the one of the house who inherits. Once a day in each town (social.js): the
  // household moved — the banner goes with it to the house where it lives now, if that one flies none; the house let to
  // others, left empty, or with nobody of the family: the banner comes down. The mark stayed on the walls for ever: in the
  // worlds grown for the Bairros Vivos half of a city's «merchant houses» were let to strangers with two coins in the pot,
  // who counted as its merchant class (polity.js), its rich homes and its noble quarter (urban.js) — L-711
  // (a house — or the seat where the family lives while one of it rules: the banner goes there with it, and comes back, D-206)
  const homeOK = b => !!(b && b.built && G.Village.bedsOf(b) > 0);
  // who of the house takes the banner when its holder dies: the partner, then the eldest grown child, a child, the eldest
  // brother or sister, a parent, a grandchild — living in the house, of any age: the banner is the family's while one of it
  // lives there. (Only a grown brother took it: the heir of a merchant house of Tenochtitlan starved, his eldest son, who had
  // it after him, fell in the war, and the four little brothers left in the house had a banner of nobody, to come down the
  // next morning with «ninguém da família mora mais ali» — L-713)
  // (and, with none of the holder's own under it, the family of the partner who died before — the widower holds the banner his
  // late wife earned, and her brothers and sisters, her children, her parents living with him are the family of the house still:
  // the banner went from the merchant to the partner, the partner died too before the day's round — an arrow, in the war —, and
  // it came down with «ninguém da família mora mais ali», three of the merchant's brothers and sisters in the house, L-736)
  function heirIn(h, v) {
    const S = G.S; const l = []; for (const o of S.villagers.values()) if (o.home === h.id && o.id !== v.id && !o.captive) l.push(o);
    l.sort((a, b) => b.age - a.age || a.id - b.id);
    const of = r => {
      const kid = o => o.mother === r.id || o.father === r.id, sib = o => (!!r.mother && o.mother === r.mother) || (!!r.father && o.father === r.father);
      const kids = r.kids || []; const grand = o => kids.includes(o.mother) || kids.includes(o.father);
      return l.find(o => o.id === r.partner) || l.find(o => o.age >= 16 && kid(o)) || l.find(kid) || l.find(o => o.age >= 16 && sib(o)) || l.find(sib)
        || l.find(o => o.id === r.mother || o.id === r.father) || l.find(grand);
    };
    const late = v.widow ? G.person(v.widow) : null;
    const q = of(v) || (late ? of(late) : null);
    return q ? q.id : 0;
  }
  const kill0 = G.Village.kill;
  G.Village.kill = function (v) {
    // (the heir among those of the banner's house — or, where none of the family lives under it any more, among those of the
    // house the holder lived in: a family that moved takes its banner at the day's next round, and one whose holder died
    // before that round had a banner of nobody, to come down with «ninguém da família mora mais ali» — L-721)
    if (v && G.S.villagers.has(v.id)) for (const h of G.S.buildings.values()) if (h.elite && h.elite.dono === v.id) {
      const nh = v.home && v.home !== h.id ? G.S.buildings.get(v.home) : null;
      h.elite.dono = heirIn(h, v) || (nh ? heirIn(nh, v) : 0);
    }
    return kill0.apply(this, arguments);
  };
  Tr.keepHouses = function (set) {
    const S = G.S; const P = id => (id ? S.villagers.get(id) : null);
    for (const h of [...S.buildings.values()]) {
      if (h.set !== set.id || !h.elite) continue;
      const e = h.elite;
      // (a banner of before this rule has no household written: it is the owner's, wherever the owner lives now)
      if (e.dono === undefined) { const o = P(h.dono); e.dono = o ? o.id : 0; }
      const o = P(e.dono);
      // (under it — or away with no roof of their own: a voyage, a war, a captivity)
      if (homeOK(h) && o && (o.home === h.id || !o.home)) { e.ok = S.day; continue; }
      const nh = o && o.home ? S.buildings.get(o.home) : null;
      if (homeOK(nh) && !nh.elite) { nh.elite = e; e.ok = S.day; nh.trade = Math.max(nh.trade || 0, h.trade || 0); nh.tradeGood = h.tradeGood || nh.tradeGood || null; }
      // (one line of the chronicle in two days in each town, by the world's own clock: G.mod, L-694)
      else if ((set.tier || 0) >= 2 && !(S.day - G.mod('trade.down.' + set.id) < 2)) { G.mod('trade.down.' + set.id, S.day); log(`A bandeira da casa de mercadores de ${e.fam} desceu da porta, em ${set.name}: ${o ? 'a família foi morar noutra casa de mercadores' : 'ninguém da família mora mais ali'}.`, 'trade', h.x, h.y); }
      h.elite = null; h.trade = 0; h.tradeGood = null;
    }
  };
  // a strong merchant elite under a cruel or greedy ruler: the council of merchants takes over
  function eliteTick(f) {
    const S = G.S; if (G.Politics.free(f) || f.gov === 'tribo') return;
    const el = Tr.eliteOf(f.id); if (el.length < 2) return;
    const ruler = P.ruler(f); if (!ruler) return;
    const pe = P.persona(ruler); const vain = G.Court ? G.Court.vanity(ruler) : 0.4;
    const tax = E.taxRate(f); const wealth = el.reduce((s, h) => s + (h.coin || 0), 0);
    const anger = (pe.cru > 0.6 ? 0.3 : 0) + (vain > 0.75 ? 0.25 : 0) + (tax > 0.2 ? 0.3 : 0) + (f.legit < 40 ? 0.2 : 0) + Math.min(0.4, wealth / 200);
    if (anger < 0.8 || G.R() > 0.15) return;
    // the head of the richest house
    const rich = el.sort((a, b) => (b.coin || 0) - (a.coin || 0))[0];
    const head = [...S.villagers.values()].filter(v => v.home === rich.id && v.age >= 25 && !v.captive && v.id !== ruler.id && v.partner !== ruler.id && v.mother !== ruler.id && v.father !== ruler.id && ruler.mother !== v.id && ruler.father !== v.id).sort((a, b) => b.age - a.age)[0];
    if (!head) return;
    const cap = G.Fac.capitalOf(f.id);
    log(`As casas de mercadores de ${f.name}, cansadas dos impostos e dos caprichos de ${P.styled ? P.styled(f, ruler) : ruler.name}, compraram a guarda. ${ruler.name} foi deposto sem uma gota de sangue: agora um conselho de mercadores governa, com ${head.name} à frente.`, 'crown', cap ? cap.cx : undefined, cap ? cap.cy : undefined);
    P.endReign(f, 'revolucao'); P.crown(f, head, 'revolucao', true);
    G.Stories && G.Stories.signal('merchantRevolt', { fac: f.id, who: head.id, from: ruler.id });
  }

  // ------------------------------ monopolies ------------------------------
  Tr.monopolyOf = function (k) {
    const S = G.S; let who = 0, n = 0;
    for (const ro of Object.values(routes())) if (ro.k === k && S.day - (ro.last || 0) < 8) { if (!who) who = ro.a; if (ro.a !== who) return 0; n += ro.n; }
    return n >= 4 ? who : 0;
  };
  function checkMonopoly(a, k) {
    const m = a.mono || (a.mono = {}); if (m[k] || Tr.monopolyOf(k) !== a.id) return;
    m[k] = G.S.day; const cap = G.Fac.capitalOf(a.id);
    log(`Só ${a.name} vende ${E.name(k)} no mundo conhecido: é dela o monopólio, e o preço sobe.`, 'trade', cap ? cap.cx : undefined, cap ? cap.cy : undefined);
    G.Stories && G.Stories.signal('monopoly', { fac: a.id, k });
  }

  // ------------------------------ coveting the source ------------------------------
  // what a people that buys something and cannot make it thinks of the people that sells it
  const PLACE = { cafe: 'os cafezais', cacau: 'os cacauais', especiarias: 'os pimentais', vinho: 'os vinhedos', azeite: 'os olivais', incenso: 'os bosques de olíbano', tamaras: 'os palmeirais', seda: 'a seda', marfim: 'o marfim', perolas: 'os recifes de pérolas', sal: 'as salinas', bacalhau: 'os pesqueiros', mel: 'os apiários', peles: 'as peles', coral: 'os recifes de coral', prata: 'as minas de prata', ouro: 'as minas de ouro', cobre: 'as minas de cobre', estanho: 'as minas de estanho' };
  // (a thing is coveted where it comes from, not where it is sold: a metal at a mine that still gives; any other, of a people that has made it
  // in these years — f.eco.fez, economy.js. A Rome that did not even know the coin went to war for the few pieces of silver a people without a
  // mine had found, and for «the pepper groves» of a city that had none, and had bought its spices from Rome itself — L-2417b)
  const sourceOf = (f, k) => (E.ORE_GOOD[k] === k ? G.Fac.settlementsOf(f.id).some(s => E.hasMine(s.id, k)) : G.S.day - (((f.eco || {}).fez || {})[k] || -99) <= 6);
  Tr.covet = function (a, b) {
    const dep = a.dep || {}; let best = null;
    const pa = P.leaderPe(a); const vain = G.Court ? G.Court.vanity(P.ruler(a)) : 0.4;
    for (const k in dep) {
      const d = dep[k]; if (d.from !== b.id || G.S.day - d.day > 6) continue;
      const made = a.eco && a.eco.last && a.eco.last.made && a.eco.last.made[k] || 0; if (made > 1 || !sourceOf(b, k)) continue;
      const w = Math.min(0.35, G.Dinheiro.preco(a, k) * d.n / 120) * (0.4 + pa.amb * 0.6 + vain * 0.4) * (Tr.monopolyOf(k) === b.id ? 1.6 : 1);
      if (!best || w > best.w) best = { w, k };
    }
    if (!best) return null;
    best.why = `para tomar ${PLACE[best.k] || R.the(best.k)} de ${b.name}`; Tr._whyK = best.k;
    return best;
  };

  // ------------------------------ robbed on the road ------------------------------
  function roadTick() {
    const S = G.S;
    for (const v of S.villagers.values()) {
      const t = v.task; if (!t || t.type !== 'trade' || !t.lux || t.st !== 0 || !v.carry || !TRADE.includes(v.carry.k)) continue; // (any load of the road, by the list it is loaded from: the silver and the gold always passed, L-2547)
      const own = G.Fac.ownerAt(v.x | 0, v.y | 0); if (!own || own === t.from || own === t.to) continue;
      const o = G.Fac.get(own); const r = G.Fac.rel(own, t.from); if (!o || !r) continue;
      const pe = P.leaderPe(o); const hostile = r.st === 'guerra' || (r.op < -10 && pe.agg > 0.5) || (pe.cru > 0.7 && pe.agg > 0.6);
      if (!hostile || G.R() > 0.06) continue;
      const a = G.Fac.get(t.from); const k = v.carry.k, n = v.carry.n;
      G.Vg.toStore(v, own, 'roubo'); G.Vg.emote(v, 'fear', 3);
      r.grudge = Math.min(100, (r.grudge || 0) + 25); r.op = Math.max(-100, r.op - 15);
      const ro = routes()[rkey(t.from, t.to, k)]; if (ro) ro.robbed = (ro.robbed || 0) + 1;
      log(`Guerreiros de ${o.name} cercaram a caravana de ${a ? a.name : 'mercadores'} e levaram ${n} de ${E.name(k)}. ${v.name} escapou de mãos vazias.`, 'war', v.x, v.y);
      G.Stories && G.Stories.signal('robbery', { who: v.id, by: own, fac: t.from, k });
      // a road robbed twice is a cause for war
      if (a && ro && ro.robbed >= 2 && r.st !== 'guerra' && P.leaderPe(a).agg > 0.35) { Tr._why = `para proteger a ${ro.name || routeName(k)}`; Tr._whyK = k; P.declareWar(a, o, 'rota'); }
      G.Vg.endTask(v);
    }
  }

  // ------------------------------ by sea ------------------------------
  Tr.loadShip = function (f, s, route) {
    const S = G.S; const ob = S.buildings.get(route.a === s.dock ? route.b : route.a); if (!ob) return;
    const fb = G.Fac.get(G.Village.facOfSet(ob.set)); if (!fb || fb.id === f.id || !partnerOK(f, fb)) return;
    const k = TRADE.filter(q => surplus(f, q) >= 2 && (fb.stock[q] || 0) < 4).sort((x, y) => worth(fb, y) - worth(fb, x))[0]; if (!k) return;
    // (the fine things out of the store into the ship's hold of them, in the ledger)
    const n = Math.min(surplus(f, k), 10); const r = G.Depot.move('f:' + f.id, 'l:' + s.id, k, n, { code: 'navio-luxo' });
    if (r.ok && G.Urban) G.Urban.noteB(S.buildings.get(s.dock), 'cais', r.n);
  };
  // the ship sells as a merchant does (P.tradeArrive below): from its hold of fine things, what they fetch into another hold
  Tr.shipArrive = function (s, fa, fb) {
    if (!s.lux || fa === fb) return;
    const fake = { name: 'Um navio', g: 'm', x: s.x, y: s.y, carry: { k: s.lux.k, n: s.lux.n }, id: 0, ship: 1, shipId: s.id };
    P.tradeArrive(fake, { lux: 1, from: fa.id, to: fb.id, give: s.lux.k, n: s.lux.n });
    if (s.lux) G.Depot.move('l:' + s.id, 'y:' + s.id, s.lux.k, s.lux.n, { code: 'navio-recusado' }); // (no deal: what was aboard sails home)
  };
  Tr.shipHome = function (s) { if (s.ret2) G.Depot.store('y:' + s.id, s.fac, s.ret2.k, s.ret2.n, { code: 'navio-volta' }); };

  // ------------------------------ update ------------------------------
  let tL = 0, tR = 0, tE = 0;
  G.worldHooks.push(() => { tL = 0; tR = 0; tE = 0; }); // (a new world, or a save loaded: it starts over)
  Tr.update = function (dt) {
    const S = G.S; if (!S) return;
    tL += dt; tR += dt; tE += dt;
    if (tR >= 2) { tR = 0; roadTick(); packTick(); }
    if (tL >= 8) { tL = 0; for (const f of G.Fac.all()) { if (G.Fac.pop(f.id) < 12 || G.isNight()) continue; if (G.R() < 0.35) launch(f); } }
    if (tE >= 30) { tE = 0; for (const f of G.Fac.all()) { eliteTick(f); f.exports = (f.exports || 0) * 0.85; f.imports = (f.imports || 0) * 0.85; } }
  };
  // the realm panel: what goes out, what comes in, the roads with names
  const oldRealm = E.realmHTML;
  E.realmHTML = function (f, esc) {
    let h = oldRealm(f, esc);
    const S = G.S; const out = [], inn = [];
    for (const ro of Object.values(routes())) { if (S.day - (ro.last || 0) > 10) continue; const o = G.Fac.get(ro.a === f.id ? ro.b : ro.a); if (!o) continue; const txt = `${esc(E.name(ro.k))} ${ro.a === f.id ? '→' : '←'} ${esc(o.name)}${ro.name ? ` <em>(${esc(ro.name)})</em>` : ''}`; if (ro.a === f.id) out.push(txt); else if (ro.b === f.id) inn.push(txt); }
    const el = Tr.eliteOf(f.id); const mono = Object.keys(f.mono || {}).filter(k => Tr.monopolyOf(k) === f.id);
    const lives = Object.keys(f.livesBy || {});
    if (out.length || inn.length || el.length || mono.length || lives.length) {
      h += `<div class="rm-day">${out.length ? 'Exporta: ' + out.join(' · ') : ''}${inn.length ? `${out.length ? '<br>' : ''}Importa: ${inn.join(' · ')}` : ''}${mono.length ? `<br>Monopólio: <b>${mono.map(k => esc(E.name(k))).join(', ')}</b>` : ''}${el.length ? `<br>Casas de mercadores: ${el.length} (${el.map(x => esc(E.name(x.elite.k))).join(', ')})` : ''}${lives.length ? `<br>Vive ${lives.map(k => 'do ' + esc(E.name(k))).join(' e ')}` : ''}</div>`;
    }
    return h;
  };
  // the trade task's words for fine goods
  Tr.taskText = function (v, t) { if (t.type !== 'trade' || !t.lux) return null; const f = G.Fac.get(t.st ? t.from : t.to); return t.st ? `Voltando da caravana${v.carry ? ' com ' + v.carry.n + ' de ' + E.name(v.carry.k) : ''}` : `Levando ${t.n} de ${E.name(t.give)} para vender em ${f ? f.name : 'outro povo'}`; };

  (G.saveHooks = G.saveHooks || []).push({ save(out) { out.luxRoutes = G.S.luxRoutes || {}; }, load(o) { G.S.luxRoutes = o.luxRoutes || {}; } });

  // ------------------------------ drawing: saddlebags and the merchant's banner ------------------------------
  Tr.drawPack = function (c, a) {
    const col = (E.GOODS[a.pack] && E.GOODS[a.pack].col) || '#8a6a44';
    c.fillStyle = '#7a5a34'; c.fillRect(-1.6, -6.6, 3.2, 0.8);
    for (const s of [-1, 1]) { c.fillStyle = '#8a6a44'; c.fillRect(-1.2 + s * 0.2, -6.2, 2.4, 2.4); c.fillStyle = col; c.fillRect(-0.9 + s * 0.2, -6.6, 1.8, 0.9); }
  };
  G.renderHooks = G.renderHooks || { ground: [], ents: [] };
  const banEnt = new WeakMap();
  G.renderHooks.ents.push(function (add, view, zoom) {
    const S = G.S; if (!S || zoom < 0.9) return;
    for (const h of S.buildings.values()) { if (!h.elite || !h.built) continue; let e = banEnt.get(h); if (!e) banEnt.set(h, e = { h, fn: drawBanner }); add(h.x + h.y + h.w + 0.05, e, h.x + h.w - 0.1, h.y + h.h - 0.1); }
  });
  function drawBanner(c, e, sx, sy, t) {
    const col = (E.GOODS[e.h.elite.k] && E.GOODS[e.h.elite.k].col) || '#c83a2a';
    c.strokeStyle = '#5a3c22'; c.lineWidth = 0.7; c.beginPath(); c.moveTo(sx, sy); c.lineTo(sx, sy - 20); c.stroke();
    const w = Math.sin(t * 3 + e.h.id) * 0.8;
    c.fillStyle = col; c.beginPath(); c.moveTo(sx, sy - 20); c.lineTo(sx + 6, sy - 19 + w); c.lineTo(sx + 6, sy - 14 + w); c.lineTo(sx, sy - 15); c.closePath(); c.fill();
    c.fillStyle = '#f2c14e'; c.beginPath(); c.arc(sx + 3, sy - 17 + w * 0.5, 0.9, 0, TAU); c.fill();
  }
})(window.G);
