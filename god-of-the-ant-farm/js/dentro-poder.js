'use strict';
// ============================================================
//  DentroPoder: what the seats of power show inside — the palaces,
//  the paço —, that people live and rule here NOW (the interiors 3,
//  wave A, the front A3 — D-1100 to D-1109; rules 590 to 599).
//  Two halves, as every use's decoration (planos/interiores-3-decoracao.md):
//   · the rule, here (G.Atmos.withinRule): reads the world by its own doors
//     and says, in a small record — W.poder —, what each room has to
//     show and why: the people's coin and goods (its store, shared by
//     its seats: no good shown twice), the writings of its years and
//     acts, the seal of who rules, the arms it forged by their metal,
//     who is on duty, the wars it won, its mourning, its feast, its
//     flowers, who works and which children live in the house. Every
//     amount is in PIECES, not in units: the record — and so the
//     drawing — changes when a piece comes or goes, not at every coin;
//   · the builder (js/dentro-poder3d.js, G.Dentro3D.builder): lays each thing where the
//     plan's own pieces take it — a shelf, a niche, a desk, a rack, a
//     peg —, by the piece and its anchors, never by a people's name.
//  An empty treasury is empty; a room with nothing to show is bare.
//  Nothing here writes in the world, nor draws on any chance: which of
//  the true ways is the building's id.
//
//  THE DOORS LEFT:
//   G.DentroPoder.banquete(fn)   the feast of the palace (the front of the
//     events): fn(b) → null | { comida: [parts of the food served], bebida,
//     n: guests, why } — while it says one, the tables are laid; between
//     feasts the cups stand on the sideboard (→ the door that takes it away)
//   G.DentroPoder.TESOURO, .ESCRITA   the tables: a good that shows in a
//     treasury, the writing stuff of a people — one line each
//   G.DentroPoder.monte(n)       a sum in heaps and bags: { sacos, g, m, p }
// ============================================================
(function (G) {
  const At = G.Atmos; if (!At || !At.withinRule) return;
  const P = G.DentroPoder = {}; const NONE = Object.freeze([]); const fz = Object.freeze;
  const lim = (x, a, b) => Math.max(a, Math.min(b, x));
  // the uses that are a seat of power (the plan's: G.Atmos.usoOf), and the types that keep a share of the people's store in sight
  const USOS = P.USOS = ['palacio', 'paco']; const SEDES = { paco: 0.1, palacio: 1, grande_palacio: 1, palacio_colossal: 1 }; // (what each keeps of the people's money, arms and writings, against the others: a chief's house, of one hall, a purse and an arm or two — all of it, where it is the only seat)

  // ------------------------------ the tables ------------------------------
  // a good of the people's store that shows in its treasury: m the thing (the pile of several: pilha, of n), vale how many units a piece is,
  // max the pieces at most, y the height of the shelf it is kept at (the eyes: what is counted every day; the floor: what weighs), c its
  // colours, pm the pattern of its metal (the polished one: 'iron' is the smith's black), mt which metal it is, fino the people's own noble thing of it, where its pack has one
  const TESOURO = P.TESOURO = {
    ouro: { m: 'lingote', pilha: ['lingotes', 6], vale: 5, max: 14, y: 1.05, c: { metal: [226, 176, 74] }, pm: 'bronze', mt: 'ouro', nome: 'barras de ouro' },
    joias: { m: 'cofrinho', vale: 5, max: 3, y: 1.05, c: { metal: [226, 176, 74] }, pm: 'bronze', mt: 'ouro', nome: 'o cofrinho das joias' },
    perolas: { m: 'tigela-contas', vale: 4, max: 2, y: 1.05, c: { tinto: [238, 232, 222] }, nome: 'a tigela das pérolas' },
    coral: { m: 'tigela-contas', vale: 5, max: 2, y: 1.05, c: { tinto: [206, 78, 62] }, nome: 'a tigela do coral' },
    marfim: { m: 'presas', vale: 4, max: 3, y: 0.17, nome: 'as presas de marfim' },
    cobre: { m: 'lingote-boi', vale: 12, max: 10, y: 0.17, c: { metal: [178, 98, 58] }, pm: 'bronze', mt: 'cobre', nome: 'os lingotes de cobre' },
    estanho: { m: 'lingote', pilha: ['lingotes', 6], vale: 8, max: 12, y: 0.17, c: { metal: [178, 182, 186] }, pm: 'bronze', mt: 'estanho', nome: 'as barras de estanho' },
    seda: { m: 'rolo-pano', vale: 3, max: 4, y: 1.49, c: { tinto: [232, 214, 176] }, nome: 'os rolos de seda' },
    tecido: { m: 'tecidos', vale: 8, max: 5, y: 1.49, nome: 'as pilhas de pano' },
    pele_rara: { m: 'pele-rolo', vale: 1, max: 2, y: 1.49, c: { tinto: [128, 92, 58] }, pt: 'fur', nome: 'as peles raras' },
    plumas: { m: 'plumas-feixe', vale: 2, max: 3, y: 1.49, nome: 'os feixes de plumas' },
    incenso: { m: 'pote-selado', vale: 4, max: 3, y: 0.61, c: { tinto: [226, 208, 150] }, nome: 'os potes de incenso', barro: 1 },
    especiarias: { m: 'pote-selado', vale: 4, max: 3, y: 0.61, c: { tinto: [188, 84, 44] }, nome: 'os potes de especiarias', barro: 1 },
    cacau: { m: 'cesto', fino: 'cacau', vale: 8, max: 3, y: 0.61, c: { conteudo: [122, 68, 38] }, nome: 'os cestos de cacau' },
  };
  // (silver in bars, where the world has that good: it comes with the money of each people)
  if (G.Eco && G.Eco.GOODS && G.Eco.GOODS.prata) TESOURO.prata = { m: 'lingote', pilha: ['lingotes', 6], vale: 6, max: 12, y: 1.05, c: { metal: [206, 206, 204] }, pm: 'bronze', mt: 'prata', nome: 'barras de prata' };
  // (the heap of each form of money — G.Moeda: disco, anel, barra, grao —, at three sizes and the coins in each; the wire in coils a form of its own)
  const MONTE = P.MONTE = { disco: 'moedas-disco', anel: 'moedas-anel', barra: 'moedas-barra', grao: 'moedas-grao' }, FIO = P.FIO = { classico: 'moedas-fio' }; const VALE = { g: 150, m: 60, p: 20, saco: 100 };
  P.monte = function (n) {
    n = Math.floor(n || 0); if (!(n > 0)) return null; const o = { sacos: 0, g: 0, m: 0, p: 0 }; o.sacos = Math.min(6, Math.floor(Math.max(0, n - 100) / 200)); let r = n - o.sacos * VALE.saco;
    while (r >= VALE.g && o.g < 5) { o.g++; r -= VALE.g; } while (r >= VALE.m && o.m < 3) { o.m++; r -= VALE.m; } if (r >= 8 || !(o.sacos + o.g + o.m)) o.p = 1; return fz(o);
  };
  // what a people writes on — the first of each it has had the stuff of (G.Origem.matOK), who knows how to write (the art «escrita»); who does
  // not keeps the count on notched sticks and knotted cords. doc: what stands on the shelves; aberto: the one being written, with its tool; couro: it is written on hard boards, over a hide; ladeira: the
  // set of them a people's own pack has for a shelf that falls to the front
  const ESCRITA = P.ESCRITA = {
    egipcio: [{ mat: ['papiro'], doc: 'rolos', aberto: 'rolo-aberto', pena: 'tinteiro', c: [222, 202, 150], nome: 'rolos de papiro' }, { mat: ['couro'], doc: 'rolos', aberto: 'rolo-aberto', pena: 'tinteiro', c: [206, 178, 132], nome: 'rolos de couro' }],
    grego: [{ mat: ['couro'], doc: 'rolos', aberto: 'rolo-aberto', pena: 'tinteiro', c: [214, 190, 146], nome: 'rolos de couro' }, { mat: ['cera'], doc: 'tabuletas', aberto: 'tabuleta-aberta', pena: 'estilete', couro: 1, nome: 'tabuletas de cera' }],
    romano: [{ mat: ['cera'], doc: 'tabuletas', aberto: 'tabuleta-aberta', pena: 'estilete', couro: 1, nome: 'tabuletas de cera' }, { mat: ['couro'], doc: 'rolos', aberto: 'rolo-aberto', pena: 'tinteiro', c: [214, 190, 146], nome: 'rolos de couro' }],
    asteca: [{ mat: ['amate'], doc: 'livros', aberto: 'livro-aberto', pena: 'tinteiro', nome: 'livros de amate dobrados' }],
    classico: [{ mat: ['barro'], doc: 'tabuas-barro', aberto: 'tabua-barro', pena: 'estilete', ladeira: 'tabletes-prateleira', couro: 1, nome: 'tábuas de barro' }],
  };
  const TABUA = fz({ mat: ['madeira'], doc: 'tabuletas', aberto: 'tabuleta-aberta', pena: 'estilete', couro: 1, nome: 'tabuletas de madeira', c: [196, 160, 110] }), VARA = fz({ mat: ['madeira'], doc: 'varas-conta', aberto: 'varas-conta', pena: null, nome: 'varas de conta', nos: 1 });
  ESCRITA.nordico = [VARA]; // (runes are cut on a stone or a blade; an account, a debt and a year are notches and knots)

  // ------------------------------ what the world says, once a moment ------------------------------
  // (one pass over the buildings and one over the people for all the seats: which share of a store each shows, who is on duty in each, who
  // works and which children live there)
  let cS = null, cK = -1, C0 = null; const GENTE = () => ({ guardas: [], ajuda: [], filhos: [], moram: [] }); // (who: by their ids)
  function conta() {
    const S = G.S; if (C0 && cS === S && cK === S.clock) return C0; cS = S; cK = S.clock; const sedes = new Map(), quarteis = new Map(), g = new Map(), hortas = new Set(), dono = new Map(), peso = new Map();
    for (const b of S.buildings.values()) { if (!b.built) continue; const s = SEDES[b.type], q = b.type === 'quartel'; if (b.type === 'horta') hortas.add(b.set); if (!s && !q) continue; const f = G.Fac.ofSet(b.set); if (!f) continue; if (s) { sedes.set(f.id, (sedes.get(f.id) || 0) + 1); peso.set(f.id, (peso.get(f.id) || 0) + s); g.set(b.id, GENTE()); dono.set(b.id, f.id); } else quarteis.set(f.id, (quarteis.get(f.id) || 0) + 1); }
    if (g.size) for (const v of S.villagers.values()) {
      if (v.captive || v.aboard) continue; const d = v.inside ? g.get(v.inside) : null; if (d && v.role === 'guerreiro' && !v.sleeping && v.task && At.POST.has(v.task.type) && G.Fac.idOfV(v) === dono.get(v.inside)) d.guardas.push(v.id); // (a guard of this house, at his post: neither the foreign warrior who came to be heard, nor who sleeps — L-2349j)
      const j = v.job ? g.get(v.job) : null; if (j && v.role !== 'guerreiro') j.ajuda.push(v.id); const lar = v.home ? g.get(v.home) : null; if (lar) { if (v.age >= 12) lar.moram.push(v.id); else if (v.age >= 1) lar.filhos.push(v.id); } }
    for (const e of g.values()) for (const k in e) e[k].sort((a, z) => a - z);
    return (C0 = { sedes, quarteis, g, hortas, peso });
  }
  P.conta = conta; At.drops.push(() => { C0 = null; cS = null; });
  // (the peoples a people truly beat, the last ones first: who signed the treaty it won, or the peace apart it won while the war went on — G.S.wz —, and who it conquered whole, which signs nothing: G.Politics.extinct.
  // A war of an old save says only who won: all the other side, as before. Each with its civilization, whose emblem its banner bears — L-2349i)
  P.batidos = function (fid) {
    const out = [], poe = (x, d, w) => { if (x && x !== fid) out.push({ x, d, w }); };
    for (const w of (G.S.wz && G.S.wz.wars) || NONE) { const t = w.end && w.treaty; if (t && t.winner === fid) for (const x of t.loser ? [t.loser] : w.a.includes(fid) ? w.b : w.a) poe(x, w.end, w); for (const q of w.peaces || NONE) if (q.winner === fid) poe(q.a === fid ? q.b : q.a, q.d, w); }
    for (const f of G.S.factions.values()) if (!f.alive && f.conq === fid) poe(f.id, f.died || 0, null);
    return out.sort((a, z) => z.d - a.d || a.x - z.x);
  };
  function vencidos(fid) {
    const out = [], ja = new Set(); for (const q of P.batidos(fid)) { const f = G.Fac.get(q.x); if (!f || ja.has(q.x) || out.length >= 4) continue; ja.add(q.x);
      out.push(fz({ fid: q.x, civ: f.civ || 'classico', cor: G.Fac.hex(q.x), why: `o estandarte de ${f.name}, ${q.w ? `tomado n${q.w.name.replace(/^a /i, 'a ')} (vencida no dia ${q.d})` : `que este povo conquistou inteiro no dia ${q.d}`}` })); }
    return fz(out);
  }
  const banquetes = []; P.banquete = fn => { banquetes.push(fn); return () => { const i = banquetes.indexOf(fn); if (i >= 0) banquetes.splice(i, 1); }; };
  function banqueteDe(b) { for (let i = banquetes.length - 1; i >= 0; i--) { const q = banquetes[i](b); if (q) return fz({ comida: fz((q.comida || NONE).slice(0, 3)), bebida: q.bebida || null, n: lim(q.n | 0, 0, 24), why: q.why || 'o banquete do palácio' }); } return null; }
  P.banqueteDe = banqueteDe;

  // the treasury: the share of each good of the people's store (the seats of the people divide it: none shown twice), in pieces
  function tesouro(b, f, parte) {
    const out = []; const s = f.stock || {};
    for (const k in TESOURO) { const T = TESOURO[k], n = Math.floor((s[k] || 0) * parte); if (n < 1) continue; out.push(fz({ k, nome: G.Eco.name(k), n: Math.min(T.max, Math.ceil(n / T.vale)) })); }
    return fz(out);
  }
  // the people's money as its treasury keeps it: the coins of its store, of the form its people struck (G.Moeda) — a people that knows no coin barters, and
  // has none to show (troca) —; the money of the great value, where it was truly struck (G.Moeda.grande: the gold, the folded mantle), told apart by the
  // part of the people's coins that was born of it (f.din.n, the money's own count: js/dinheiro.js — no such count, one money)
  function dinheiro(f, parte) {
    const Mo = G.Moeda; let n = Math.floor((f.stock && f.stock.moedas || 0) * parte), grande = null; if (!Mo || n < 1) return NADA; const T = G.Moeda.de(f); if (T.troca) return NADA;
    const g = Mo.grande ? Mo.grande(f) : null, F = g && f.din && f.din.n ? f.din.n : null;
    if (F) { let tot = 0; for (const k in F) tot += Math.max(0, F[k]); const q = tot > 0 ? Math.floor(n * Math.min(1, g.feito / tot) / g.vale) : 0; if (q > 0) { n -= q * g.vale; const pano = g.forma !== 'disco', H = pano ? null : P.monte(Math.min(q, 290));
      grande = fz({ nome: g.plural, chave: g.chave, cor: g.cores[1], pano: pano ? 1 : 0, pecas: pano ? lim(Math.ceil(q / 5), 1, 4) : 0, g: H ? H.g : 0, m: H ? H.m : 0, p: H ? H.p : 0 }); } }
    const M = P.monte(n); return { moeda: M ? fz({ sacos: M.sacos, g: M.g, m: M.m, p: M.p, forma: T.forma, fio: T.forma === 'barra' && FIO[T.civ] ? 1 : 0, cor: T.cores[1], nome: T.plural, chave: T.chave }) : null, grande };
  }
  const NADA = fz({ moeda: null, grande: null });
  // (the gifts of an embassy, while it is heard in this house: what it brought stands on the floor before who rules — G.Court.audiencia, f.aud.dom)
  function presentes(b, f) { const a = f.aud, d = a && a.b === b.id ? a.dom : null; if (!d || !(d.n > 0)) return null; const q = G.Fac.get(d.de); return fz({ de: d.de, n: lim(Math.ceil(d.n / 4), 1, 3), p: fz((d.p || NONE).slice(0, 2)), nome: q ? q.name : '' }); }
  // the writings: as many as the people's years and what who rules decided — a reign, a law, a war, a town —, in piles of five
  function arquivo(b, c, parte) {
    const f = c.f, S = G.S, esc = !!(c.known && c.known.escrita); let E = [];
    if (esc) { for (const e of ESCRITA[c.civ] || NONE) if (!E.some(q => q.doc === e.doc) && e.mat.every(m => c.ok(m))) E.push(e); if (!E.length) E = [TABUA]; } else E = [VARA];
    const anos = Math.max(0, Math.floor(S.day - (f.founded || 0))); let vilas = 0; for (const s of S.settlements.values()) if (s.fac === f.id) vilas++; let guerras = 0; for (const w of (S.wz && S.wz.wars) || NONE) if (w.a.includes(f.id) || w.b.includes(f.id)) guerras++;
    const atos = (f.rulers || NONE).length + Object.keys(f.pol || {}).length + vilas + guerras; const n = lim(Math.ceil((anos + 2 * atos) / 5 * parte), 1, 30);
    return fz({ n, tipos: fz(E.map(e => e.doc)), nome: E.map(e => e.nome).join(' e '), esc: esc ? 1 : 0, aberto: E[0].aberto, pena: E[0].pena, faca: E[0].nos ? c.ler.coisa('faca', f.id) || '' : '' }); // (who keeps the count by notches has a knife by it, of the stuff the people has)
  }
  P.escreve = (civ, doc) => (doc === VARA.doc ? VARA : (ESCRITA[civ] || NONE).find(e => e.doc === doc) || TABUA);
  // the arms: of the people's store, the share of this house among its seats and its barracks — each by the metal it was forged of (the parts of
  // the store, G.Origem) and the kinds its warriors carry; the shields and the helmets among them. What the hands make of another stuff — a shield of
  // boards, the club set with blades of stone where there is no sword — says the metal of its fittings (m), or has none: never a metal the store's
  // arms are not of (L-2340c). Of arms nobody knows the metal of, the best the people makes
  const LOTE = ['lanca', 'escudo', 'espada', 'lanca', 'lanca', 'elmo', 'arco', 'escudo', 'lanca', 'espada', 'lanca', 'elmo', 'clava', 'escudo', 'lanca', 'espada', 'lanca', 'lanca'];
  function arma(kind, mat, c, f) {
    const It = G.Itens, tem = k => (It && It.def && It.def(k) ? { k } : null), feita = k => { const x = c.ler.coisa(k, f.id); return x ? { k: x } : null; };
    if (!mat || mat === '?') return feita(kind) || feita('lanca') || feita('clava');
    const igual = tem(`${kind}.${mat}`); if (igual) return igual;
    if (kind === 'escudo') return mat === 'pedra' ? tem('escudo.madeira') : Object.assign(tem('escudo.madeira'), { m: mat }); if (kind === 'espada') return Object.assign(tem('clava'), { m: mat });
    if (kind === 'elmo') return (c.O.matOK(f.id, 'couro', f.tech ? f.tech.known : null) && tem('elmo.couro')) || tem('lanca.' + mat); return feita(kind) || tem('lanca.' + mat); // (the bow and the club, of wood; the bow only with its art)
  }
  function armas(b, c, parte) {
    const f = c.f; const n = Math.min(LOTE.length, Math.floor((f.stock.armas || 0) * parte + 1e-6)); if (n < 1) return NONE; const pt = c.O && c.O.parts ? c.O.parts('f:' + f.id, 'armas') : null; const mats = pt ? Object.keys(pt).filter(m => pt[m] > 0).sort((a, z) => pt[z] - pt[a] || (a < z ? -1 : 1)) : [];
    const tot = mats.reduce((s, m) => s + pt[m], 0); const N = new Map();
    for (let i = 0; i < n; i++) { const kind = LOTE[i]; let mat = null; if (tot > 0) { let x = (i + 0.5) / n * tot; for (const m of mats) { x -= pt[m]; if (x <= 0) { mat = m; break; } } } // (the metals in the measure the store has them)
      const q = arma(kind, mat, c, f); if (!q) continue; const id = q.k + '|' + (q.m || ''); if (N.has(id)) N.get(id).n++; else N.set(id, Object.assign(q, { n: 1 })); }
    return fz([...N.values()].map(q => fz(q)));
  }
  function poder(b, c) {
    const f = c.f; if (!f || !f.stock) return null; const K = conta(), eu = K.g.get(b.id); if (!eu) return null; const ns = Math.max(1, K.sedes.get(f.id) || 1), nq = K.quarteis.get(f.id) || 0, meu = SEDES[b.type] || 1, soma = Math.max(meu, K.peso.get(f.id) || 0), parte = meu / soma; const T = G.TavernaContexto;
    const luto = T && T.luto ? T.luto(f.id) : null; const set = G.S.settlements.get(b.set); const p0 = set && set.festPlan; const festa = !!set && (set.feast > 0 || !!(p0 && p0.day === G.S.day && p0.key && !p0.cancel)) && !luto; // (the feast of the city: the festivals' own plan of the day, D-668)
    const cold = At.cold ? At.cold(b.x + b.w / 2, b.y + b.h / 2) : 0; const flor = cold < 2, din = dinheiro(f, parte); // (in the cold the feast is hung with green boughs, as the wood came with them)
    const r = G.Politics && G.Politics.ruler ? G.Politics.ruler(f) : null, onde = G.Court && G.Court.seatOf ? G.Court.seatOf(f) : null; const arq = arquivo(b, c, parte); /* (the seal is one, by who rules; the writings, shared among the people's seats as its money is) */
    return { poder: fz({ parte: ns, tes: tesouro(b, f, parte), moeda: din.moeda, grande: din.grande, taca: c.barro ? ['ouro', 'prata', 'bronze'].find(q => c.ok(q)) || '' : '', balanca: din.moeda ? ['bronze', 'cobre', 'ferro'].find(q => c.ok(q)) || '' : '', arq, cor: G.Fac.hex(f.id), bola: eu.filhos.length ? c.ler.coisa('bola', f.id) || 'bola.vime' : '', selo: r && arq.pena && !r.captive && (!onde || onde.id === b.id) ? r.id : 0, mantos: c.weave || c.couro ? Math.min(4, eu.guardas.length) : 0,
      vencidos: vencidos(f.id), luto: luto ? fz({ id: luto.id, quem: luto.quem }) : null, festa: !festa ? '' : flor ? 'flores' : (f.stock.wood || 0) >= 1 ? 'ramos' : '', dom: presentes(b, f), flor: flor ? (K.hortas.has(b.set) ? 'horta' : 'patio') : '', ajuda: Math.min(12, eu.ajuda.length), filhos: Math.min(4, eu.filhos.length), moram: Math.min(6, eu.moram.length),
      quem: fz({ guardas: fz(eu.guardas.slice(0, 4)), ajuda: fz(eu.ajuda.slice(0, 12)), filhos: fz(eu.filhos.slice(0, 4)), moram: fz(eu.moram.slice(0, 6)) }), banquete: banqueteDe(b) }), arsenal: armas(b, c, meu / (soma + nq)) };
  }
  for (const u of USOS) At.withinRule(u, poder, { campos: { poder: null, arsenal: NONE } });
  // (the barracks' racks hold the people's arms as the guards' room does — its share of the store —, never the boxes' own spears: L-2340)
  At.withinRule('quartel', (b, c) => { if (!c.f || !c.f.stock) return null; const K = conta(); return { arsenal: armas(b, c, 1 / Math.max(1, (K.peso.get(c.f.id) || 0) + (K.quarteis.get(c.f.id) || 0))) }; }, { campos: { arsenal: NONE } });
})(window.G = window.G || {});
