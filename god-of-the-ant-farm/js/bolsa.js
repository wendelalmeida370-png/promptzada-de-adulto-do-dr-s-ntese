'use strict';
// ============================================================
//  Bolsa: the money of the lived body — how much there is, and
//  what came in and went out. The one door every screen of the
//  body asks about coins: the coins in sight, the bag, the diary,
//  the stake and the end of a game. It reads the depot (the
//  number is always the ledger's own, never one kept apart) and
//  keeps the memory of the movements.
//
//  WHAT A SCREEN ASKS (v the body; what it may know is asked of
//  G.Possess.knows: one's own house's pot, one's own purse):
//    G.Bolsa.de(v)       → { n, ref, casa, bolso, mao, troca, M } or null
//                          n: the coins that pay (the family's pot, or the purse of who has no house); bolso: what is in the
//                          purse of who has a house (the day puts it in the pot); mao: { n, meu } a bag of coins in the hands;
//                          troca: the people knows no coin; M: the money, by G.Moeda
//    G.Bolsa.n(v)        → the same n alone, unrounded: what a screen that watches it asks at every frame (null: not to be known);
//    G.Bolsa.bolso(v)      and the purse beside it
//    G.Bolsa.corrido()   → what came in less what went out, ever growing: what a screen watches to tell a gain from a passage
//    G.Bolsa.cabe(v, x)  → '' or why x coins cannot be paid («Falta: você tem 0,1 dracma.»)
//    G.Bolsa.linhas(v,m) → the last movements, newest first: [{ dn, s, txt, quem, day, h, k, bolso, solto }] (bolso: 1, of the purse,
//                          of who has a house; solto: 1, a note — a passage of one's own coins, another house —, no gain and no loss)
//    G.Bolsa.dia(v) / noite(v) → { d, g, p, n } what came in, what went out and the balance, today and in the last night
//    G.Bolsa.partida(v, o) → { n, aposta, premio, volta, aluguel } what the game o (a match of the Tabuletas, a cup) took and gave, all of
//                          it: the rent of the set too; null when it moved nothing
//    G.Bolsa.virada(v)   → { c, n, perdeu, em } the last time the coins became others (another house, the street): why, what came along,
//                          what was lost with the old pot; null
//
//  THE MEMORY (S.bolsa) is the world's, and goes in the save: the ledger of a city runs through its four thousand lines in
//  minutes and a save keeps the last four hundred, and who was across the table, or what was in the cup, is only there to be
//  seen at the instant of the payment. It is written here and nowhere else, inside the step where the coins moved, only while
//  a body is lived and only for its own coins: a world with no body has no S.bolsa, and nothing of the world reads it (guard
//  652) — the world is the same with it and without it.
//  What counts as gain and as loss is what the body's coins, all of them, grew and shrank: from the purse to the pot, or from
//  the old house to the new, nothing was won. The world moves a family's coins before it moves the family (act-casa.js, social.js),
//  or the family before the loss (village.js: the house that falls), so a change of house is read once the step is over, with the
//  whole step in sight (refaz): the coins that went along are said as such, and only the price of the house is a loss.
//
//  HOW A NEW TRADE TELLS ITS MONEY (a wage, a fee, a gift, a sale of a profession to come): move the coins by the ledger with
//  a code of their own — G.Depot.move(from, to, 'moedas', n, { code: 'consulta', by: v.id }) — and say it in words here, or
//  from the trade's own file:
//    G.Bolsa.causa('consulta', q => q.ganho ? `a consulta de ${q.quem}` : `a consulta com ${q.quem}`)
//  q: { ganho, quem, de, a, por, com, contra (the other one, as the body calls them, with the preposition; '' when nobody),
//  onde («na taverna (Bairro do Porto)»), coisa (what was bought or sold), casa («da casa de Snorri»), eu (by the body's own
//  hand or for it), varios (how many customers in one line, 0: one or none), e (the line) }. The number in sight, the sound, the diary and the balance follow by themselves. A code with
//  no words is a failure of the guard (653).
// ============================================================
(function (G) {
  const Bo = G.Bolsa = {};
  const D = () => G.Depot, E = () => G.Eco, Po = () => G.Possess;
  const EPS = 1e-6, r2 = x => Math.round(x * 100) / 100, r4 = x => Math.round(x * 1e4) / 1e4;
  Bo.MAX = 60; Bo.CORPOS = 4; Bo.NOITE = [0.73, 0.02]; // (lines kept of a body; the bodies remembered; the night, as G.isNight has it)

  // ============================== the memory ==============================
  // S.bolsa = [ { id, t0, ref, n, b, L, D, N, m } ] — the last one is the body lived now. ref, n: whose coins and how many, as the last
  // movement left them; b: what the purse of who has a house holds beside; t0: the life it is of (S.avatar.t0); D, N: what came in (g)
  // and went out (p) today and in the last night (the day d it began), and of the day what there was at its first movement (a) and what
  // became other with another house (j): a + g − p + j is what there is, always (the checker asks); m: by code, what is under a cent and
  // not told yet; c: the day a line of which was let go. A line: { d, h, n (+ or −), s (left after), c (the ledger's code), k (how many
  // in one), w and nm (the other person, and the name they had for the body), W (the many, of a trade), b (the building), g and q (the
  // good), f (who of the house, when it was not the body), o (the game or the operation), p (a people), z (a prize of a tournament), l
  // (of the purse, of who has a house), j (it does not follow the line before: one between them was joined to a later one, or let go) }
  let ult = null, passo = null, soma = 0; G.worldHooks.push(() => { ult = passo = null; }); // (the ledger's line just before: the good's half of a purchase; the step's own coins, see refaz)
  const pess = id => (id ? G.S.villagers.get(id) || null : null);
  const pred = id => (id ? G.S.buildings.get(id) || null : null);
  const tem = ref => r4(D().get(ref, 'moedas')), tudo = r => r4(r.n + r.b);
  const doCorpo = v => (v && G.S.bolsa && G.S.bolsa.find(r => r.id === v.id)) || null;
  const noiteDe = (d, h) => (h > Bo.NOITE[0] ? d : h < Bo.NOITE[1] ? d - 1 : null); // (the day a night began; null by day)
  const parte = h => (h < Bo.NOITE[1] ? 0 : h < 0.25 ? 1 : h < 0.5 ? 2 : h <= Bo.NOITE[0] ? 3 : 4); // (the part of the day whose small movements are one line)
  // the page of the body opened: a new one, or the one of before — what the world did to its coins while nobody lived it is said apart
  function abre(v, a, ref, n, b) {
    const S = G.S, L = S.bolsa || (S.bolsa = []); let r = L.find(x => x.id === v.id);
    if (!r) {
      r = { id: v.id, t0: a.t0, ref, n, b, L: [], D: null, N: null }; L.push(r);
      while (L.length > Bo.CORPOS) { const i = L.findIndex(x => x !== r && !x.L.length); L.splice(Math.max(0, i), 1); } // (a page with nothing written goes first)
      return r;
    }
    if (L[L.length - 1] !== r) { L.splice(L.indexOf(r), 1); L.push(r); }
    const d = r4(n + b - tudo(r)); if (r.ref !== ref) nova(r, nota(ref[0] === 'h' ? '@casa' : '@rua', 0, n)); else if (Math.abs(d) > 0.005) nova(r, nota('@fora', d, n));
    salto(r, d); r.t0 = a.t0; r.ref = ref; r.n = n; r.b = b; return r;
  }
  const nota = (c, n, s) => ({ d: G.S.day, h: r4(G.S.time), n: r4(n), s, c, k: 1 });
  const conta1 = (r, K, d) => (r[K] && r[K].d === d ? r[K] : (r[K] = K === 'D' ? { d, g: 0, p: 0, a: tudo(r), j: 0 } : { d, g: 0, p: 0 })); // (asked before the count of r changes)
  function salto(r, d) { if (Math.abs(d) > EPS) { const t = conta1(r, 'D', G.S.day); t.j = r4(t.j + d); } }
  // (who is across: from the other side of the movement, asked now — the game's table is cleared a moment later)
  const adulto = b => { let m = null; for (const o of G.S.villagers.values()) if (o.home === b.id && o.age >= 16 && (!m || o.age > m.age || (o.age === m.age && o.id < m.id))) m = o; return m; };
  // (a tip goes from hand to hand, and the ledger knows only the pot it fell in: whoever of that house is in the room with the body, not the one
  // whose house it is — «a gorjeta a Ulf», who was at home, for the one his wife got at the tavern: L-2416e)
  const comigo = (b, v) => { let m = null; if (v.inside && v.inside !== b.id) for (const o of G.S.villagers.values()) if (o.home === b.id && o.id !== v.id && o.inside === v.inside && o.age >= 16 && (!m || (m.id !== b.dono && (o.id === b.dono || o.age > m.age)))) m = o; return m; };
  function outro(v, other, e, x) {
    const by = pess(e[9]); const [kind, id] = D().parse(other);
    if (kind === 'p' || kind === 'v') { if (id !== v.id) x.w = id; }
    else if (kind === 'f') x.p = id;
    else if (kind === 'h') { const b = pred(id); if (b) { const m = by && by.home === id ? by : (e[8] === 'gorjeta' && comigo(b, v)) || (b.dono && pess(b.dono) && pess(b.dono).home === id ? pess(b.dono) : adulto(b)); if (m && m.id !== v.id) x.w = m.id; } }
    else if (kind === 'u' && G.Cartas) { const j = G.Cartas.jogo(id); x.o = id; if (j) { x.b = j.b; const o = j.quem.find(q => q !== v.id && (pess(q) || {}).home !== v.home) || j.quem.find(q => q !== v.id); if (o) x.w = o; } else x.z = 1; }
    else if (kind === 'j' && G.Act) { const op = G.Act.get(id); x.o = id; if (op) { x.b = op.at; if (op.def !== 'jogo-dados') x.z = 1; else { const L = op.data.quem.filter(q => q !== v.id); if (L.length === 1) x.w = L[0]; } } }
    // (the rent of a set of the house is of the game it was lent to: the set is on the table before it is paid — jogos-casa.js, D-934)
    if (e[8] === 'aluguel-jogo' && e[9] === v.id && !x.o && G.S.jogosMesa) for (const q of Object.values(G.S.jogosMesa.n || {})) { if (!q.jogo || q.jogo < (x.o || 0)) continue; const op = q.tipo === 'dados' && G.Act ? G.Act.get(q.jogo) : null, j = !op && G.Cartas ? G.Cartas.jogo(q.jogo) : null, L = op ? op.data.quem : j ? j.quem : []; if (L.includes(v.id)) x.o = q.jogo; }
  }
  // (what a movement was about, seen at its instant from the body's side of it)
  function sobre(v, e, antes, entra) {
    const x = { c: e[8] || 'gasto' }; outro(v, entra ? e[3] : e[4], e, x);
    if (antes && antes[0] === e[0] - 1 && antes[8] === e[8] && antes[5] !== 'moedas') { x.g = antes[5]; x.q = r2(antes[6]); }
    const op = e[7] && G.Act ? G.Act.get(e[7]) : null; if (op && !x.b && op.at) x.b = op.at;
    if (!x.b) { const by = pess(e[9]); if (by && by.inside && pred(by.inside) && by.inside !== v.home) x.b = by.inside; }
    // (whose doing, in a house of many: who drank — the cup went into their hands —, else who the ledger names)
    { const cup = e[8] === 'taverna' && x.g && antes[4][0] === 'v' ? +antes[4].slice(2) : e[9]; const m = pess(cup); if (m && m.id !== v.id && m.home && m.home === v.home) x.f = m.id; if (x.w && x.f === x.w) delete x.w; }
    const o = pess(x.w); if (o) x.nm = Po().knows.call(v, o); return x;
  }
  // a movement of the ledger, of the coins of who lives with the pot A
  function conta(v, r, q, A) {
    const e = q.e, bl = 'p:' + v.id, meu = p => p === A || p === bl, sai = meu(e[3]), entra = meu(e[4]); if (!sai && !entra) return;
    const D1 = conta1(r, 'D', q.d), n0 = r.n, b0 = r.b, ef = p => (e[4] === p ? e[6] : 0) - (e[3] === p ? e[6] : 0);
    if (ef(A)) r.n = e[4] === A ? q.sb : q.sa; if (A !== bl && ef(bl)) r.b = e[4] === bl ? q.sb : q.sa;
    const furo = r4(r.n - n0 - ef(A) + (A === bl ? 0 : r.b - b0 - ef(bl))); if (Math.abs(furo) > 0.01) Bo.furos = (Bo.furos || 0) + 1; D1.j = r4(D1.j + furo); // (coins changed by no movement of the ledger: the checker counts it)
    if (sai && entra) { nova(r, { d: q.d, h: q.h, n: r4(e[6]), s: r.n, c: e[4] === bl ? '@pote' : '@bolso', k: 1 }); return; } // (from the purse to the pot: a passage)
    const dn = r4(entra ? e[6] : -e[6]); soma = r4(soma + dn); const ni = noiteDe(q.d, q.h); for (const t of [D1, ni === null ? null : conta1(r, 'N', ni)]) if (t) { if (dn > 0) t.g = r4(t.g + dn); else t.p = r4(t.p - dn); }
    // (under a cent it is not told yet: the crumbs of a code are kept until they make one)
    const l = A !== bl && (entra ? e[4] : e[3]) === bl, k = q.x.c + (l ? '*' : ''), n = r4(dn + ((r.m && r.m[k]) || 0)); if (Math.abs(n) < 0.005) { if (n) (r.m || (r.m = {}))[k] = n; else if (r.m) delete r.m[k]; return; } if (r.m) delete r.m[k];
    const x = Object.assign({ d: q.d, h: q.h, n, s: l ? r.b : r.n, k: 1 }, q.x); if (l) x.l = 1; junta(r, x);
  }
  // (a trade's many customers are one line of each part of the day; what is the same, too; anything else has its own)
  const VARIOS = new Set(['taverna', 'venda', 'compra', 'gorjeta', 'musica', 'aluguel', 'aluguel-jogo', 'venda-jogo', 'fiado', 'atacado', 'frete', 'paga']);
  function junta(r, x) {
    const L = r.L, v = x.n > 0 && VARIOS.has(x.c), igual = q => q.c === x.c && q.d === x.d && parte(q.h) === parte(x.h) && q.n > 0 === x.n > 0 && (v || (q.w === x.w && q.b === x.b)) && ['f', 'o', 'g', 'p', 'l', 'z'].every(k => q[k] === x[k]);
    let i = L.length - 1; while (i >= 0 && L[i].c[0] !== '@' && L[i].d === x.d && !igual(L[i])) i--;
    if (i < 0 || !igual(L[i])) { nova(r, x); return; }
    const q = L[i]; if (i < L.length - 1) { L[i + 1].j = 1; q.j = 1; L.splice(i, 1); L.push(q); }
    if (v && x.w !== q.w) { const W = q.W || (q.W = q.w ? [q.w] : []); if (x.w && !W.includes(x.w) && W.length < 40) W.push(x.w); if (W.length > 1) { delete q.w; delete q.nm; } }
    if (q.b !== x.b) delete q.b;
    q.n = r4(q.n + x.n); q.s = x.s; q.h = x.h; q.k++; if (x.q) q.q = r2((q.q || 0) + x.q);
  }
  // (full: the smallest of the old ones goes, never the great day of a life for the coppers of a trade)
  const peso = x => (x.c === '@bolso' || x.c === '@pote' ? 0 : x.c[0] === '@' ? 5 : Math.abs(x.n));
  function nova(r, x) {
    const L = r.L; L.push(x); while (L.length > Bo.MAX) { let i = 0; for (let k = 1; k < L.length - 24; k++) if (peso(L[k]) < peso(L[i])) i = k; r.c = Math.max(r.c || 0, L[i].d); L.splice(i, 1); if (L[i]) L[i].j = 1; }
  }
  // the body's coins are others now (another house, the street, a house again): the step told again from its beginning, up to the change
  // with the old pot and from it on with the new. The change is where the coins went along — «mudança», the purse to the pot —, or after
  // the last thing that was the old pot's: also its end, told when the family is already in the street
  const VEM = new Set(['mudança', 'obra-da-cidade', 'bolso']); // (the coins that go along with the family; any other from the old pot to the new is a price: the works of the house)
  const FIM = new Set(['ruina', 'obra-da-cidade', 'mudança', 'abandono']);
  function refaz(v, r, B) {
    const ev = passo ? passo.ev : []; if (passo) { const o = JSON.parse(passo.foto); for (const k of Object.keys(r)) delete r[k]; Object.assign(r, o); soma = passo.soma; } passo = null;
    const A = r.ref, junto = q => q.e[3] === A && q.e[4] === B && VEM.has(q.e[8]); let i = -1, veio = 0; ev.forEach((q, k) => { if (junto(q)) { i = k; veio = r4(veio + q.e[6]); } });
    if (i < 0) ev.forEach((q, k) => { if (q.ref === A || (q.e[3] === A && FIM.has(q.e[8]))) i = k; });
    const troca = q => q.e[3] === B && q.e[4] === A && q.e[8] === 'mudança'; // (two families trade roofs: what the other one took along was never the body's — social.js moveUp)
    const de = ev.slice(0, i + 1).filter(q => !troca(q) && !junto(q)), para = ev.slice(i + 1).filter(q => !troca(q)), bl = 'p:' + v.id;
    const olha = q => { if (!q.x) q.x = sobre(v, q.e, q.antes, q.e[4] === B || q.e[4] === bl); return q; };
    for (const q of de) if ([A, bl].some(p => p === q.e[3] || p === q.e[4])) conta(v, r, olha(q), A);
    const antes = p => r4(tem(p) - para.reduce((s, q) => s + (q.e[4] === p ? q.e[6] : 0) - (q.e[3] === p ? q.e[6] : 0), 0));
    const n = antes(B), b = B === bl ? 0 : antes(bl), d = r4(n + b - tudo(r));
    const y = nota(B === bl ? '@rua' : A === bl ? '@teto' : veio ? '@mudou' : '@casa', veio, n); if (y.c === '@mudou' && !ev.some(troca) && tem(A) > 0.005) y.q = r2(tem(A)); nova(r, y); salto(r, d); r.ref = B; r.n = n; r.b = b; // (q: the share of who stayed in the old house)
    for (const q of para) if ([B, bl].some(p => p === q.e[3] || p === q.e[4])) conta(v, r, olha(q), B);
  }
  function ouve(e) {
    const S = G.S, a = S.avatar; const antes = ult; ult = e; if (!a || e[5] !== 'moedas' || e[3] === e[4]) return;
    const v = pess(a.id); if (!v) return; const ref = E().coinRef(v), bl = 'p:' + v.id; let r = doCorpo(v);
    if (!r || r.t0 !== a.t0) { const ef = p => (e[4] === p ? e[6] : 0) - (e[3] === p ? e[6] : 0); r = abre(v, a, ref, r4(tem(ref) - ef(ref)), ref === bl ? 0 : r4(tem(bl) - ef(bl))); passo = null; }
    if (!passo || passo.id !== v.id) passo = { id: v.id, foto: JSON.stringify(r), soma, ev: [] };
    const toca = [r.ref, ref, bl].find(p => p === e[3] || p === e[4]); const q = { e, ref, d: S.day, h: r4(S.time), sa: tem(e[3]), sb: tem(e[4]), antes, x: null }; passo.ev.push(q); if (!toca) return;
    q.x = sobre(v, e, antes, [r.ref, ref, bl].includes(e[4])); if (ref === r.ref) conta(v, r, q, ref); else refaz(v, r, ref);
  }
  D().onMove.push(ouve);
  // (at the end of every step — main.js, the last but the babies —, only with a body: the page opened with what there is; another house seen
  // as it happens, also when no coin moved)
  Bo.update = function () {
    const S = G.S, a = S.avatar, v = a && pess(a.id); if (!v) { passo = null; return; }
    const ref = E().coinRef(v), n = tem(ref), b = ref[0] === 'h' ? tem('p:' + v.id) : 0; const r = doCorpo(v);
    if (!r || r.t0 !== a.t0) { if (r || n > EPS || b > EPS || E().coinage(G.Fac.idOfV(v))) abre(v, a, ref, n, b); } // (a people that knows no coin has no page of coins)
    else if (r.ref !== ref) refaz(v, r, ref);
    else { const d = r4(n + b - tudo(r)); if (Math.abs(d) > 0.01) { Bo.furos = (Bo.furos || 0) + 1; salto(r, d); r.n = n; r.b = b; } }
    passo = null;
  };

  // ------------------------------ the save ------------------------------
  const fin = Number.isFinite; const cd = (t, dia) => (t && [t.d, t.g, t.p].every(fin) && (!dia || (fin(t.a) && fin(t.j))) ? (dia ? { d: t.d, g: t.g, p: t.p, a: t.a, j: t.j } : { d: t.d, g: t.g, p: t.p }) : null);
  function linha(x) {
    if (!x || typeof x.c !== 'string' || ![x.d, x.h, x.n, x.s].every(fin)) return null; const o = { d: x.d, h: x.h, n: x.n, s: x.s, c: x.c, k: fin(x.k) ? x.k : 1 };
    for (const k of ['w', 'b', 'q', 'f', 'o', 'p', 'z', 'l', 'j']) if (fin(x[k])) o[k] = x[k]; for (const k of ['nm', 'g']) if (typeof x[k] === 'string') o[k] = x[k]; if (Array.isArray(x.W)) o.W = x.W.filter(fin).slice(0, 40); return o;
  }
  G.saveHooks.push({
    save(out) { if (Array.isArray(G.S.bolsa) && G.S.bolsa.length) out.bolsa = G.S.bolsa; },
    load(o) {
      const S = G.S; delete S.bolsa; ult = passo = null; if (!Array.isArray(o.bolsa)) return;
      const L = o.bolsa.filter(r => r && fin(r.id) && typeof r.ref === 'string' && fin(r.n) && Array.isArray(r.L)).slice(-Bo.CORPOS).map(r => {
        const q = { id: r.id, t0: fin(r.t0) ? r.t0 : -1, ref: r.ref, n: r.n, b: fin(r.b) ? r.b : 0, L: r.L.map(linha).filter(Boolean).slice(-Bo.MAX), D: cd(r.D, 1), N: cd(r.N) };
        if (r.m && typeof r.m === 'object') { const m = {}; for (const [k, n] of Object.entries(r.m)) if (fin(n)) m[k] = n; q.m = m; } if (fin(r.c)) q.c = r.c; return q; });
      if (L.length) S.bolsa = L;
    },
  });

  // ============================== the reading ==============================
  Bo.de = function (v) {
    if (!v || !G.S || !v.id) return null; const ref = E().coinRef(v), casa = ref[0] === 'h'; const b = casa ? pred(+ref.slice(2)) : null;
    if (casa && !Po().knows.house(v, b)) return null;
    const M = G.Moeda.de(v), c = v.carry && v.carry.k === 'moedas' && v.carry.n > EPS ? v.carry : null;
    return { ref, casa, n: r2(D().get(ref, 'moedas')), bolso: casa ? r2(D().get('p:' + v.id, 'moedas')) : 0, mao: c ? { n: r2(c.n), meu: !c.to || c.to === ref } : null, troca: M.troca, M };
  };
  Bo.onde = v => E().coinRef(v); // (whose coins they are: 'h:' the house, 'p:' the purse)
  Bo.n = function (v) { if (!v || !G.S || !v.id) return null; const ref = E().coinRef(v); return ref[0] === 'h' && !Po().knows.house(v, pred(+ref.slice(2))) ? null : D().get(ref, 'moedas'); };
  Bo.bolso = v => (v && G.S && v.id && E().coinRef(v)[0] === 'h' ? D().get('p:' + v.id, 'moedas') : 0);
  Bo.corrido = () => soma; // (all that came in less all that went out, since the page was opened: a screen that watches it tells each change once, and no passage)
  Bo.cabe = function (v, x) { const q = Bo.de(v); if (!q) return ''; if (D().get(q.ref, 'moedas') + EPS >= x) return ''; return `Falta: você tem ${G.Moeda.quanto(q.n, v)}.`; };
  const saldo = t => ({ d: t.d, g: r2(t.g), p: r2(t.p), n: r2(t.g - t.p) });
  Bo.dia = function (v) { const r = doCorpo(v), d = G.S.day; return saldo(r && r.D && r.D.d === d ? r.D : { d, g: 0, p: 0 }); };
  // (the last night: the one that runs, or the one of before)
  Bo.noite = function (v) { const r = doCorpo(v); const at = noiteDe(G.S.day, G.S.time), d = at === null ? G.S.day - 1 : at; const t = saldo(r && r.N && r.N.d === d ? r.N : { d, g: 0, p: 0 }); t.agora = at !== null; return t; };

  // (a game's own account: its lines carry it — the stake, the doubling, the pot, the stake given back, the rent of the set)
  Bo.partida = function (v, o) {
    const r = o && doCorpo(v); const t = { n: 0, aposta: 0, premio: 0, volta: 0, aluguel: 0 }; let q = 0;
    if (r) for (const x of r.L) if (x.o === o && !x.f && x.c[0] !== '@') { q++; t.n += x.n; if (x.c === 'aluguel-jogo') t.aluguel -= x.n; else if (/volta$/.test(x.c)) t.volta += x.n; else if (x.n > 0) t.premio += x.n; else t.aposta -= x.n; }
    for (const k of Object.keys(t)) t[k] = r2(t[k]); return q ? t : null;
  };
  Bo.virada = function (v) {
    const r = doCorpo(v); if (!r) return null; let i = r.L.length - 1; while (i >= 0 && !['@casa', '@rua', '@mudou', '@teto'].includes(r.L[i].c)) i--; if (i < 0) return null;
    const x = r.L[i], p = r.L[i - 1]; return { c: x.c, n: r2(x.n), perdeu: p && p.c === 'ruina' && p.d === x.d && p.h === x.h ? r2(-p.n) : 0, em: x.d + ':' + x.h };
  };

  // ------------------------------ in words ------------------------------
  const CAUSA = {}; Bo.causa = function (code, f) { CAUSA[code] = f; return Bo; }; Bo.temCausa = code => !!CAUSA[code]; Bo.causas = () => Object.keys(CAUSA);
  // («de o ferreiro» is «do ferreiro»; a name takes the bare one)
  const com = (p, w) => { if (!w) return ''; const m = /^([oa])s? /.exec(w); if (!m) return p + ' ' + w; const J = { de: 'd', a: '', por: 'pel' }; return p === 'a' && m[1] === 'a' ? 'à' + w.slice(1) : p === 'a' ? 'a' + w : J[p] !== undefined ? J[p] + w : p + ' ' + w; };
  function lugar(v, b) {
    if (!b) return ''; const nm = G.Village.buildName(b).toLowerCase(); const fem = /^(taverna|banca|feira|praça|casa|forja|doca|biblioteca|hospedaria|taberna|oficina|olaria|salga|arena|termas|torre|muralha|mina|fazenda|horta|padaria|tecelagem|fornalha|cervejaria)/.test(nm), pl = /^(termas|banhos)/.test(nm);
    const q = G.Urban && G.Urban.at ? G.Urban.at(b.x + b.w / 2, b.y + b.h / 2) : null; const bairro = q && !q.whole && Po().knows.district(v, q) ? q.name : ''; const set = G.S.settlements.get(b.set); const fora = set && set.id !== v.set && Po().knows.town(v, set) ? set.name : '';
    return `${pl ? (fem ? 'nas' : 'nos') : fem ? 'na' : 'no'} ${nm}${bairro || fora ? ` (${[bairro, fora].filter(Boolean).join(', ')})` : ''}`;
  }
  const bebida = (k, n) => { const T = G.Taverna, nm = T && T.nome && k !== 'food' ? T.nome(k) : ''; return !k ? 'a bebida' : k === 'food' ? 'a comida' : nm && n < 2 ? nm : E().name(k); };
  const mais = (a, b) => (b ? a + ' ' + b : a);
  Object.assign(CAUSA, {
    // (the table)
    taverna: q => (q.ganho ? mais(mais(`a venda de ${bebida(q.e.g, q.e.k).replace(/^a (comida|bebida)$/, '$1')}`, q.onde), q.varios && `a ${q.varios} fregueses`) : mais(bebida(q.e.g, q.e.k), q.onde)),
    rodada: q => (q.ganho ? `a rodada que ${q.quem || 'alguém'} lhe pagou` : `a rodada que você pagou ${q.a}`), gorjeta: q => (q.ganho ? q.varios ? `as gorjetas de ${q.varios} fregueses` : 'a gorjeta de quem gostou' : `a gorjeta ${q.a || 'ao músico'}`), musica: q => (q.ganho ? mais('a música pedida', q.varios && `por ${q.varios} fregueses`) : 'a música que você pediu'), fiado: q => (q.ganho ? (q.varios ? `o fiado de ${q.varios} fregueses, pago` : `o fiado ${q.de} pago`) : 'o fiado na taverna, pago'),
    aposta: q => (q.e.o ? mais('a aposta nas Tabuletas,', q.contra) : q.ganho ? `os ossinhos ganhos ${q.de}` : mais('os ossinhos perdidos', q.contra)), pote: q => (q.e.z ? 'o prêmio do torneio de Tabuletas' : mais('o pote das Tabuletas,', q.contra)), 'pote-volta': q => (q.e.z ? 'a inscrição do torneio, de volta' : 'a sua aposta nas Tabuletas, de volta'), torneio: q => (q.ganho ? 'o torneio de Tabuletas da festa' : 'a inscrição no torneio de Tabuletas'),
    'dados-aposta': q => mais('a aposta no copo de dados,', q.contra), 'dados-premio': q => mais('o pote do copo de dados,', q.contra), 'dados-volta': () => 'a sua aposta do copo de dados de volta', 'torneio-premio': () => 'o prêmio do torneio de dados que a casa deu', 'torneio-campeao': () => 'o torneio de dados da festa', 'aposta-braco': q => (q.ganho ? mais('a queda de braço ganha', q.de) : mais('a queda de braço perdida', q.quem && `para ${q.quem}`)),
    'aluguel-jogo': q => (q.ganho ? 'o aluguel dos jogos da taverna' : mais('o aluguel do jogo', q.onde)), 'venda-jogo': q => (q.ganho ? 'um jogo vendido' : `${q.coisa || 'um jogo'} comprado ao taverneiro`), 'soldo-taverna': q => (q.ganho ? 'o dia de trabalho na taverna' : 'o soldo de quem trabalha na taverna'), 'compra-taverna': q => (q.ganho ? `${q.coisa} para a taverna, vendida` : `${q.coisa || 'as compras'} para a taverna`), frete: q => (q.ganho ? 'o frete da carga da taverna' : 'o frete de quem trouxe a carga'), 'porta-madeira': () => 'a madeira para consertar a porta',
    // (the work, the market)
    salario: () => 'o salário', soldo: () => 'o soldo da viagem', 'soldo-atrasado': () => 'o soldo atrasado, pago de uma vez', paga: () => 'a paga do trabalho no cais', venda: q => (q.ganho ? mais(`${q.coisa || 'a mercadoria'} na sua banca`, q.varios && `a ${q.varios} fregueses`) : mais(q.coisa || 'uma compra', q.quem ? `da banca ${q.de}` : 'na banca')), compra: q => (q.ganho ? mais(mais('a venda de', q.coisa || 'mercadoria'), q.varios && `a ${q.varios} fregueses`) : mais(q.coisa || 'uma compra', q.casa || 'do armazém do povo')), atacado: q => (q.ganho ? mais(q.coisa || 'a mercadoria', 'vendida ao armazém') : mais(q.coisa || 'a mercadoria', 'do armazém do povo, para vender')), comissao: () => 'a parte da caravana', cunhagem: () => 'a cunhagem', gasto: () => 'uma despesa', termas: () => 'a entrada dos banhos', 'termas-volta': () => 'a entrada dos banhos de volta', teatro: () => 'a entrada do teatro', 'teatro-volta': () => 'a entrada do teatro de volta',
    // (the state, the house, the land)
    imposto: q => (q.ganho ? 'o imposto recolhido' : 'o imposto'), pesagem: () => 'o dinheiro pesado na coletoria', contagem: () => 'o cacau contado na coletoria', 'tributo-cerco': () => 'o tributo de um cerco', 'tributo-paz': () => 'o tributo da paz', 'ouro-achado': () => 'o ouro achado debaixo de uma obra', multa: () => 'a multa da guarda', comum: q => (q.ganho ? 'a parte de cada casa, da bolsa comum' : 'o que passava da parte de cada casa, à bolsa comum'), estatizou: () => 'o que o governo tomou das casas ricas', 'renda-da-terra': () => 'a renda da terra', aluguel: q => (q.ganho ? (q.varios ? `o aluguel de ${q.varios} casas` : mais('o aluguel', q.casa)) : mais('o aluguel da casa,', q.a)), 'venda-casa': () => 'a casa vendida ao povo', 'compra-casa': q => (q.ganho ? 'a venda da casa' : 'a compra da casa'), 'obra-casa': q => (q.ganho ? 'a obra da casa' : 'a obra da casa nova'), 'obra-devolvida': () => 'a obra da casa que não se ergueu, de volta', 'obra-da-cidade': q => (q.ganho ? 'o que veio da casa que a cidade derrubou' : 'a casa que a cidade derrubou: o dinheiro foi com a família'), 'mudança': q => (q.ganho ? 'o que veio na mudança' : 'o que foi com quem se mudou'), bolso: q => (q.ganho ? `o que ${q.eu ? 'você' : q.membro || 'alguém da casa'} trazia no bolso, ao pote` : 'o bolso, ao pote da casa'),
    // (the people)
    emprestimo: q => (q.ganho ? mais('um empréstimo', q.de) : mais('um empréstimo', q.a)), divida: q => (q.ganho ? mais('uma dívida paga', q.por) : mais('uma dívida paga', q.a)), ajuda: q => (q.ganho ? mais('a ajuda', q.de) : mais('uma ajuda', q.a)), herdado: q => (q.ganho ? mais('o que ficou', q.de || 'de quem morreu') : 'o que ficou de quem morreu'), roubo: q => (!q.ganho ? 'um ladrão levou' : q.eu ? 'o que você roubou' : 'dinheiro trazido para casa, sem dizer de onde'), devolvido: q => (q.ganho ? 'o que o ladrão devolveu' : 'o roubo devolvido'),
    'chuva-de-moedas': () => 'a chuva de ouro do deus', 'saque-motim': () => 'o saque do motim', segredo: q => (q.e.n / q.e.k >= 5 ? 'um saco de dinheiro deixado à porta, sem nome' : q.eu ? 'a parte da sua irmandade' : 'dinheiro que chegou sem se dizer de onde'), historia: q => (q.ganho ? 'uma venda de que ainda se fala' : 'uma história'), dragao: () => 'o dragão, que levou o ouro', ruina: q => (q.eu && !q.ganho ? 'a casa caiu, e o que havia no pote se perdeu com ela' : 'a casa em ruínas'), desfeito: () => 'um negócio desfeito', perdido: () => 'dinheiro perdido',
    // (the memory's own)
    '@casa': () => 'a sua casa agora é outra: este é o pote dela', '@teto': q => (q.e.n > 0.004 ? 'você tem casa: o que trazia no bolso foi para o pote dela' : 'você tem casa: este é o pote dela'),
    '@mudou': q => (q.e.q ? `vocês se mudaram com a sua parte do dinheiro (${G.Moeda.num(q.e.n)}; ${G.Moeda.num(q.e.q)} ficaram com quem ficou na outra casa): este é o pote da casa nova` : `vocês se mudaram, e o dinheiro veio junto (${G.Moeda.num(q.e.n)}): este é o pote da casa nova`), '@rua': q => (q.e.n > 0.004 ? `você está sem casa: o que era seu no pote (${G.Moeda.num(q.e.n)}) veio no seu bolso` : 'você está sem casa: isto é o que há no seu bolso'),
    '@bolso': q => `o que você trazia no bolso (${G.Moeda.num(q.e.n)}) foi para o pote da casa`, '@pote': q => `você levou ${G.Moeda.num(q.e.n)} do pote no seu bolso`, '@fora': () => 'o que mudou enquanto você não vivia esta pessoa',
  });
  function diz(v, e) {
    const o = pess(e.w), quem = o ? Po().knows.call(v, o) : e.nm || '', m = e.f ? pess(e.f) : null, membro = m ? Po().knows.call(v, m) : '';
    const g = e.g ? (G.Itens && G.Itens.isThing && G.Itens.isThing(e.g) ? G.Itens.nome(e.g) : E().name(e.g)) : '', coisa = g ? (e.q > 1.5 && !(G.Itens && G.Itens.isThing && G.Itens.isThing(e.g)) ? `${G.Moeda.num(Math.round(e.q))} de ${g}` : g) : '';
    const q = { ganho: e.n > 0, quem, de: com('de', quem), a: com('a', quem), por: com('por', quem), com: com('com', quem), contra: com('contra', quem), casa: quem ? `da casa ${com('de', quem)}` : '', onde: lugar(v, pred(e.b)), coisa, membro, eu: !e.f, varios: e.W && e.W.length > 1 ? e.W.length : 0, e };
    const f = CAUSA[e.c]; let t = f ? f(q) : e.c.replace(/-/g, ' '); t = String(t).replace(/[\s,]+$/, '').replace(/\s+/g, ' ');
    if (e.k > 1 && !q.varios && e.c !== 'imposto' && !e.o) t += ` (${e.k} vezes)`; if (e.l) t += q.ganho ? ', no seu bolso' : ', do seu bolso';
    return { txt: t, membro: membro && !q.ganho ? membro : membro && !['bolso', 'herdado'].includes(e.c) ? membro : '' };
  }
  Bo.linhas = function (v, max) {
    const r = doCorpo(v); if (!r) return []; const out = [];
    for (let i = r.L.length - 1; i >= 0 && out.length < (max || Bo.MAX); i--) { const e = r.L[i], t = diz(v, e); out.push({ dn: r2(e.n), s: r2(e.s), txt: t.txt, quem: t.membro, day: e.d, h: e.h, k: e.k, code: e.c, bolso: e.l || 0, solto: e.c[0] === '@' ? 1 : 0 }); }
    return out;
  };
})(window.G);
