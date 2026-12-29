// ============================================================
//  fontes.js — where the light comes from: the sources of what the peoples burn (the interiors 3, the front Y)
//
//  A lamp, a candle, a lantern and a brazier burn a thing of the world, and each has its beast, its fish or its tree (D-440, nada vem
//  do nada). The olive's oil has its grove, the wax its hives, the wood its axe; these had none, and are here:
//    · the TALLOW (sebo) and the OX'S HORN (chifre_boi): of the beast of the pen, by the butcher's knife, beside the meat and the hide
//      (economy.js runSlaughter → F.abate; ledger 'abate'); they hang on the butcher's hooks, never in the hide's place (F.GANCHO), as
//      long as somebody wants them, and go to the store between two beasts; the rest goes with the guts;
//    · the FISH OIL (oleo — the good the whale and the seal already gave): the livers and the guts of the fat fish go into the barrel
//      on the quay as the boat unloads (fishers.js crates → F.barril), and give their oil by themselves, in the sun and the cold, as the
//      north made it: no fire. A fisherman with nothing better to do than mend nets skims it ('escuma'); and the salting yard presses it
//      out of the fat fish it packs in salt (estates.js → F.salga; 'salga');
//    · the COPAL (copal — a good of its own, D-1182: the incense of the world is the olibanum of the desert, another tree, another land):
//      the tears of the bled bark of a tree of the hot woods, or of the resinous pine, taken by a gatherer of a people that burns it
//      ('resina'), the tree left to heal F.DESCANSO days.
//  Each people makes only what it burns (G.Atmos.LUZ, the one table of the light of each people — and what the taverns of a town it has
//  taken burn, by their own builders' custom), and only as much as it burns (F.quer): a store full, or a better light in it, and nobody
//  skims, bleeds nor keeps the fat of a beast. So the fields, the boats, the hunt and the butcher's day go on as they were.
//
//  FOR WHO COMES NEXT — the trades plug in here without touching this file:
//    · whoever needs one of these goods for another thing than the light (the soap, the comb, the ointment): F.pede(name, (f, k) => how much
//      of k his people should have in store) — pure —, and it is made for him too, the light's share and his;
//    · a beast that gives more, or another beast: a line of F.ABATE (kind → what it leaves). The butcher of the trades to come (the
//      tallow rendered in his cauldron, the horn soaked and pressed) calls F.abate(b, kind, v, f) at the contact of his own gesture;
//    · a fish: its line of F.GORDO (the oil in one fish landed). The fisher's own play calls F.escuma(v, b) at the contact, and reads
//      F.noBarril(b) (how much oil there is to skim);
//    · a resin, or the gum of another people: a line of F.RESINA (the good, the trees); the act of a body calls F.sangra(v, tree);
//    · a candle maker (the chandler): he reads F.quer(f, 'sebo') (how much more the people wants), buys in the ledger, and what he makes
//      is a good of the light when G.Atmos.LUZ names it — the taverns, the houses and the palaces light it by themselves;
//    · a hook, a shelf with several goods to be carried: F.prateleira(b, keys) says which goes first.
//  Nothing here is drawn: what is seen of it is drawn by who draws the quay, the shop and the lamp (T-2320).
// ============================================================
(function (G) {
  const D = G.Depot, E = G.Eco, W = G.W; if (!D || !E) return; let N = G.N; G.mapHooks.push(n => { N = n; });
  const F = G.Fontes = {}; const EPS = 1e-6;
  const fz = o => { for (const k in o) if (o[k] && typeof o[k] === 'object') fz(o[k]); return Object.freeze(o); };

  // ============================== the tables ==============================
  // what a beast of the pen leaves on the hooks besides its hide: the fat of the ox, the sheep and the goat is hard, a tallow that keeps
  // and burns; the pig's is the lard that goes with its meat, the turkey has none; the horn, of the ox alone (a pair, a unit)
  F.ABATE = fz({ vaca: { sebo: 2, chifre_boi: 1 }, ovelha: { sebo: 1 }, cabra: { sebo: 1 } });
  F.GANCHOS = fz(['couro', 'sebo', 'chifre_boi']);
  // the hooks hold ten in all, and four of them are the hide's — two oxen's, what the butcher carries at a time —: of the fat and of the horns, what
  // is over that (what two oxen give). With no place of its own, the hide of the next beast was lost behind the tallow nobody fetched (L-2429)
  F.GANCHO = fz({ sebo: 4, chifre_boi: 2 });
  // the oil in one fish landed: of the liver (the cod, lean of flesh), or of the whole guts (the herring and its kin). A fish that is not
  // here is lean: its oil is not worth a barrel
  F.GORDO = fz({ bacalhau: 0.07, arenque: 0.06, sardinha: 0.05, atum: 0.05, salmao: 0.05, enguia: 0.08, esturjao: 0.06 });
  F.BARRIL = 3; F.ESCUMA = 1; F.ESCUMA_T = 9; // (what the barrel of a quay holds, in units of oil; what a skimming takes; its seconds)
  F.SALGA = 0.5; // (the oil that four fat fish give under the salt and the stone)
  // the resin each people bleeds: the good, and the trees that weep it (the copal of the hot woods; where there are none, of the pine)
  F.RESINA = fz({ asteca: { k: 'copal', de: ['jungle', 'pine'] } });
  F.DESCANSO = 6; F.PERTO = 20; F.CORTE = 2.6; F.COLHE = 4.8; // (the days a bled tree rests; how far from the town's heart; the cut, and the tears gathered)

  // the goods of the light in the arms, on a cart: the tallow in its tub, the horns in a bundle, the resin in a small sack
  const PESO = { sebo: 0.9, chifre_boi: 1.1, copal: 0.6 }, FEITIO = { sebo: 'pote', chifre_boi: 'fardo', copal: 'saco' };
  const weight0 = D.weight; D.weight = (k, n) => (PESO[k] === undefined ? weight0(k, n) : PESO[k] * (n || 0));
  const form0 = D.form; D.form = (k, civ, r) => (FEITIO[k] && !(r && r.crate) ? FEITIO[k] : form0(k, civ, r));
  F.CARGA = fz({ sebo: ['potes', 'peito', 2, 0.6], chifre_boi: ['marfim', 'ombro', 2, 0], copal: ['saco', 'ombro', 2, 0.5] });
  G.worldHooks.push(() => { const T = G.People3D && G.People3D.GOOD; if (T) for (const k in F.CARGA) if (!T[k]) T[k] = F.CARGA[k].slice(); });

  // ============================== how much a people wants ==============================
  // (what it burns, by the one table of its light: the oils of its lamp, the candles of its poor and of its rich, the resins of its brazier.
  // A fuel its custom puts after another is wanted only while that other lacks: the oil of the fish at Rome is the light of who has no
  // olive. Two, and two more for each tavern: a night burns a quarter of an oil, a tenth of a candle. Pure)
  F.PORTA = 2;
  // (and by the custom of the taverns it has standing: a tavern burns the light of who built it, and the one of a town taken stood dark, its
  // barrel on the quay idle, because the new banner lights no lamp of oil: L-2420b; the horn, of who hangs the lantern)
  const custo = P => [P.k ? P.oleos : [], P.velas || [], P.velasRico || [], P.resinas || [], P.lanterna ? ['chifre_boi'] : []];
  const tavernas = f => { const o = []; for (const s of G.Fac.settlementsOf(f.id)) for (const b of E.byType(s.id, 'taverna')) o.push(b); return o; };
  const listas = function (f, tv) { const L = G.Atmos && G.Atmos.LUZ; if (!L) return []; const o = custo(L[f.civ] || L.classico), v = new Set([f.civ]); for (const b of tv) if (b.style && L[b.style] && !v.has(b.style)) { v.add(b.style); o.push(...custo(L[b.style])); } return o; };
  F.meta = (f, tv) => Math.min(12, F.PORTA * (1 + (tv || tavernas(f)).length));
  // who asks for a good besides the light: name → (f, k) => how much his people should have (the doors of the trades to come). Pure
  const PEDIDOS = new Map(); F.pede = (nome, fn) => { PEDIDOS.set(nome, fn); };
  F.quer = function (f, k) {
    if (!f || f.alive === false || !f.stock) return 0; const tv = tavernas(f); let n = 0;
    for (const L of listas(f, tv)) { const i = L.indexOf(k); if (i >= 0 && !L.slice(0, i).some(q => (f.stock[q] || 0) >= F.PORTA)) { n = F.meta(f, tv); break; } }
    for (const fn of PEDIDOS.values()) n += Math.max(0, +fn(f, k) || 0);
    return n > 0 ? Math.max(0, n - (f.stock[k] || 0)) : 0;
  };

  // the goods of a shelf, the most first (the keys of a haul: one good a trip); a rest too small for the arms waits for more, and what the
  // store has no room for stays where it is — a haul of it would end at once, and be asked again for ever
  F.prateleira = (b, keys, min) => { const r = 'b:' + b.id, to = 'f:' + G.Village.facOfSet(b.set); return keys.map(k => [k, D.free(r, k)]).filter(q => q[1] > (min || EPS) && D.room(to, q[0]) > EPS).sort((p, q) => q[1] - p[1] || keys.indexOf(p[0]) - keys.indexOf(q[0])).map(q => q[0]); };

  // the first of each source, in the chronicle (the mark goes with the people)
  const primeira = (f, k, txt, x, y) => { const m = f.fontes || (f.fontes = {}); if (m[k]) return; m[k] = G.S.day; G.Village.log(txt, 'food', x, y); };
  const onde = f => { const c = G.Fac.capitalOf(f.id); return c ? c.name : f.name; };

  // ============================== the beast of the pen ==============================
  // what the hooks would still take of the fat or of the horn: none where nobody wants more of it, nor in the hide's place
  F.cabe = (b, f, k) => { const n = D.get('b:' + b.id, k); return f && F.quer(f, k) - n > EPS ? Math.max(0, F.GANCHO[k] - n) : 0; };
  F.abate = function (b, kind, v, f) {
    const L = F.ABATE[kind]; if (!L || !b) return 0; let t = 0;
    for (const k in L) { const n = Math.min(L[k], F.cabe(b, f, k)); if (!(n > EPS)) continue; /* (the rest goes with the guts) */ const r = D.make('b:' + b.id, k, n, { code: 'abate', by: v ? v.id : 0, part: true }); if (r.ok) { t += r.n; if (f) E.made(f, k, r.n); } }
    return t;
  };
  F.ganchos = b => F.prateleira(b, F.GANCHOS);
  // what the butcher carries before the next beast: the hides, two oxen's, as ever; the fat and the horns when their hooks are full
  F.cheio = b => { const L = F.ganchos(b).filter(k => D.free('b:' + b.id, k) >= (F.GANCHO[k] || 3) - EPS); return L.length ? L : null; };

  // ============================== the fat fish ==============================
  // a boat unloads: the livers and the guts to the barrel of its quay, where the people burns the oil (b.figado, in units of the oil in it:
  // it is no good of the store till somebody takes it out). One landing, once — the caller's s.landed
  const deDoca = b => (b && b.built && b.type === 'doca' ? G.Fac.ofSet(b.set) : null);
  F.barril = function (b, fish, n) {
    const f = deDoca(b), g = F.GORDO[fish]; if (!f || !g || !(n > 0) || !(F.quer(f, 'oleo') > 0)) return 0;
    const a = b.figado || 0, q = Math.min(F.BARRIL, a + n * g); b.figado = Math.round(q * 1e4) / 1e4; return q - a;
  };
  F.noBarril = b => (b && b.figado) || 0;
  const escumando = (b, me) => { const o = b.escuma && b.escuma !== me ? G.S.villagers.get(b.escuma) : null; return !!(o && o.task && o.task.type === 'redes' && o.task.do === 'oleo' && o.task.dock === b.id); };
  // may this one skim the barrel of this quay now? (oil enough in it, wanted, nobody at it, the hands free)
  F.podeEscumar = (v, b) => { const f = deDoca(b); return !!f && F.noBarril(b) + EPS >= F.ESCUMA && !escumando(b, v.id) && G.Vg.handsFor(v, 'oleo') && F.quer(f, 'oleo') > 0; };
  // the oil off the top, into the hands: out of the barrel and born in the ledger in the same instant. → the oil taken
  F.escuma = function (v, b) {
    const f = deDoca(b); if (!f || F.noBarril(b) + EPS < F.ESCUMA || !G.Vg.handsFor(v, 'oleo')) return 0;
    const r = D.make('v:' + v.id, 'oleo', F.ESCUMA, { code: 'escuma', by: v.id }); if (!r.ok) return 0;
    b.figado = Math.round(Math.max(0, b.figado - r.n) * 1e4) / 1e4; E.made(f, 'oleo', r.n); E.pay(v, 'oleo', r.n);
    primeira(f, 'oleo', `No cais de ${(G.S.settlements.get(b.set) || {}).name || onde(f)}, os fígados e as tripas do peixe gordo largaram o óleo no barril: ${v.name} o escumou, e já há com que encher as lamparinas.`, b.x, b.y);
    return r.n;
  };
  // the salting yard: four of the fish of the store under the salt and the stone — as fat as what the boats of this people bring (f.catch:
  // the fish of the store keeps no name) —, the brine drawn off and the oil on it
  F.gordura = f => { const c = (f && f.catch) || {}; let all = 0, fat = 0; for (const k in c) { const n = c[k] || 0; all += n; if (F.GORDO[k]) fat += n; } return all > 0 ? fat / all : 0; };
  F.salga = function (b, v, f, out) {
    if (out !== 'bacalhau' || !f || !(F.quer(f, 'oleo') > 0)) return 0; const n = Math.round(F.SALGA * F.gordura(f) * 100) / 100; if (n < 0.05) return 0;
    const r = D.make('b:' + b.id, 'oleo', n, { code: 'salga', by: v.id, part: true }); if (!r.ok) return 0; E.made(f, 'oleo', r.n); return r.n;
  };

  // the fisherman who would mend the nets, with oil to skim: the barrel first (the same errand of the quay, 'redes', with its own work)
  const jobTask0 = E.jobTask;
  E.jobTask = function (v, H) {
    const r = jobTask0(v, H); const t = v.task;
    if (r && t && t.type === 'redes' && !t.rig && !t.do && v.role === 'pescador' && !G.isNight()) {
      const b = G.S.buildings.get(t.dock);
      if (F.podeEscumar(v, b)) { b.escuma = v.id; return H.setTask(v, { type: 'redes', do: 'oleo', dock: b.id, pri: 0.8, st: 0, dur: F.ESCUMA_T }); }
    }
    return r;
  };
  function runEscuma(v, t, dt, H) {
    const b = G.S.buildings.get(t.dock); if (!b || !deDoca(b) || F.noBarril(b) + EPS < F.ESCUMA) { v.act = ''; return H.end(v); }
    const p = G.Fishers.quaySpot(b, 5 + (b.id % 3));
    if (t.st === 0) { if (!t.wk) { t.wk = 'oleo'; if (!H.goto(v, p[0], p[1], true)) return H.end(v); } if (H.move(v, dt)) { t.st = 1; v.actT = 0; } return; }
    v.act = 'fill'; v.moving = false; G.faceTo(v, b.x + b.w / 2 - v.x, b.y + b.h / 2 - v.y);
    if (v.actT < t.dur / G.Vg.workMul(v)) return;
    v.act = ''; const n = F.escuma(v, b); H.end(v);
    if (n > 0) { G.Vg.emote(v, 'happy', 1); G.Vg.setTask(v, { type: 'deliver', pri: 1, kind: 'work' }); }
  }
  const run0 = E.run; E.run = function (v, t, dt, H) { if (t.type === 'redes' && t.do === 'oleo') { runEscuma(v, t, dt, H); return true; } return run0(v, t, dt, H); };
  const text0 = E.taskText; E.taskText = (v, t) => (t.type === 'redes' && t.do === 'oleo' ? (t.st ? 'Escumando o óleo do barril de fígados, no cais' : 'Indo ver o barril do óleo, no cais') : text0(v, t));

  // ============================== the tree that weeps ==============================
  // (S.sangria: { tree's id: the day it was bled } — with what it needs to heal, forgotten after; S.semResina: { town's id: the day nobody
  // found a tree }: the same search is not made again before the next day. Both go with the save)
  const sang = () => G.S.sangria || (G.S.sangria = {}), sem = () => G.S.semResina || (G.S.semResina = {});
  F.resinaDe = f => { if (!f) return null; if (F.RESINA[f.civ]) return F.RESINA[f.civ]; for (const b of tavernas(f)) if (F.RESINA[b.style]) return F.RESINA[b.style]; return null; }; // (its own, or the one the town it has taken bled)
  F.descansa = t => { const d = G.S.sangria && G.S.sangria[t.id]; return d !== undefined && G.S.day - d < F.DESCANSO; };
  const boa = (t, R) => !!t && R.de.includes(t.kind) && t.stage === 'grow' && t.size >= 0.8 && !F.descansa(t);
  // (round the heart of the town, not round one's feet: a gatherer found far off would say there is none for the whole town)
  function arvore(v, R) {
    const S = G.S; let best = null, bd = 1e9; const s = S.settlements.get(v.set) || { cx: v.x, cy: v.y }, x0 = Math.floor(s.cx), y0 = Math.floor(s.cy), r = F.PERTO;
    for (let y = Math.max(0, y0 - r); y <= Math.min(N - 1, y0 + r); y++) for (let x = Math.max(0, x0 - r); x <= Math.min(N - 1, x0 + r); x++) {
      const id = S.treeAt[y * N + x]; if (!id) continue; const t = S.trees.get(id); if (!boa(t, R) || S.fire[y * N + x] > 0 || (t.claim && t.claim !== v.id && S.villagers.has(t.claim))) continue;
      const d = G.dist2(v.x, v.y, t.x, t.y); if (d < bd && W.reaches(v, t.x + 0.35, t.y + 0.35)) { bd = d; best = t; } }
    return best;
  }
  // the resin a tree gives, into the hands: born in the ledger, the tree marked
  F.sangra = function (v, t) {
    const f = G.Fac.ofV(v), R = F.resinaDe(f); if (!R || !boa(t, R) || !G.Vg.handsFor(v, R.k)) return 0;
    const r = D.make('v:' + v.id, R.k, 1, { code: 'resina', by: v.id }); if (!r.ok) return 0;
    const M = sang(); for (const id in M) if (G.S.day - M[id] >= F.DESCANSO) delete M[id]; M[t.id] = G.S.day; E.made(f, R.k, r.n);
    primeira(f, R.k, `${v.name} sangrou a casca de uma árvore e voltou com as lágrimas de copal: ${onde(f)} já tem o que deitar nas brasas.`, t.x, t.y);
    return r.n;
  };
  // the gatherer: the resin before the fruit, when the people burns it and has little of it, and nobody goes hungry
  const Fl = G.Flora;
  if (Fl) {
    const pick0 = Fl.pickTask, runF0 = Fl.run, textF0 = Fl.taskText;
    F.tarefa = function (v, H) {
      const S = G.S, f = G.Fac.ofV(v), R = F.resinaDe(f); if (!R || v.age < 14 || v.captive || sem()[v.set] === S.day) return null;
      if (!(F.quer(f, R.k) >= 1) || (f.stock.food || 0) < G.Fac.pop(f.id) * 2 || !G.Vg.handsFor(v, R.k)) return null;
      for (const o of S.villagers.values()) if (o !== v && o.set === v.set && o.task && o.task.type === 'pick' && o.task.res) return null; // (one at a time from a town)
      const t = arvore(v, R); if (!t) { const M = sem(); for (const k in M) if (M[k] !== S.day) delete M[k]; M[v.set] = S.day; return null; }
      return H.setTask(v, { type: 'pick', id: t.id, res: 1, pri: 1, st: 0 });
    };
    Fl.pickTask = (v, H) => F.tarefa(v, H) || pick0(v, H);
    Fl.run = function (v, t, dt, H) {
      if (t.type !== 'pick' || !t.res) return runF0(v, t, dt, H);
      const tr = G.S.trees.get(t.id), R = F.resinaDe(G.Fac.ofV(v)); if (!R || !boa(tr, R)) { v.act = ''; H.end(v); return true; }
      if (t.st === 0) { if (!H.goto(v, tr.x + 0.35, tr.y + 0.35, true)) { H.end(v); return true; } t.st = 1; return true; }
      if (t.st === 1) { if (H.move(v, dt)) { t.st = 2; v.actT = 0; } return true; }
      const m = G.Vg.workMul(v); v.act = v.actT < F.CORTE / m ? 'cut' : 'pick'; G.faceTo(v, tr.x - v.x, tr.y - v.y);
      if (v.actT < F.COLHE / m) return true;
      v.act = ''; const n = F.sangra(v, tr); H.end(v); if (n > 0) G.Vg.setTask(v, { type: 'deliver', pri: 1 });
      return true;
    };
    Fl.taskText = (v, t) => (t.type === 'pick' && t.res ? (t.st < 2 ? 'Indo sangrar uma árvore de copal' : 'Sangrando a casca, à espera das lágrimas de copal') : textF0(v, t));
  }

  // ============================== the save ==============================
  (G.saveHooks = G.saveHooks || []).push({
    save(out) { const S = G.S; const on = (M, k) => { const o = {}; for (const id in M || {}) if (k(M[id])) o[id] = M[id]; return Object.keys(o).length ? o : undefined; }; out.sangria = on(S.sangria, d => S.day - d < F.DESCANSO); out.semResina = on(S.semResina, d => d === S.day); },
    load(o) { const S = G.S; if (o.sangria) S.sangria = Object.assign({}, o.sangria); if (o.semResina) S.semResina = Object.assign({}, o.semResina); },
  });
})(window.G);
