'use strict';
// ============================================================
//  DentroPoder, its hands: what the rule says a seat of power has
//  (js/dentro-poder.js: W.poder and W.arsenal), laid where the plan's
//  own pieces take it — a shelf, a niche, a desk, a rack, a peg — by
//  the piece and its anchors, never by a people's name (rule 593).
//  It reads the record and the plan, nothing else of the world
//  (rules 500, 590); few things, the right ones, where a hand left them.
//  An empty treasury is empty; a room with nothing to show is bare.
// ============================================================
(function (G) {
  const D = G.Dentro3D, P = G.DentroPoder; const NONE = Object.freeze([]); const lim = (x, a, b) => Math.max(a, Math.min(b, x));
  const { TESOURO, MONTE, FIO } = P, ESC = P.escreve;

  // ------------------------------ the paint of the things' own parts ------------------------------
  const cor = h => (typeof h === 'string' ? G.hex2rgb(h) : h);
  const TINA = [176, 158, 130], tinge = c => cor(c).map((v, j) => Math.round(v * 0.84 + TINA[j] * 0.16)); // (a dyed cloth keeps something of its own wool: no colour comes out of a vat as bright as a flower)
  D.pinta('metal', t => [t.c && t.c.metal ? cor(t.c.metal) : [178, 98, 58], t.pm || 'bronze']);
  D.pinta('moeda', t => [t.c && t.c.moeda ? cor(t.c.moeda) : [214, 210, 200], t.pm || 'bronze']);
  D.pinta('tinto', t => [t.c && t.c.tinto ? cor(t.c.tinto) : [186, 170, 138], t.pt || 'linen']);
  D.pinta('couro', () => [[122, 82, 50], 'leather']);
  D.pinta('couro-escuro', () => [[70, 44, 27], 'leather']);
  D.pinta('papel', t => [t.c && t.c.papel ? cor(t.c.papel) : [222, 206, 164], 0]);

  // ------------------------------ their doubles, in the noble stuff (D-1107; arte/nobre/povos/bens.py and bens_casa.py) ------------------------------
  // (a metal is what it throws back — silver, gold, copper, bronze, tin —, laid over the picture's own bright and beaten grey; a cloth or a clay takes
  // the world's colour over the picture's neutral one. All throw back more than is theirs, silver and tin the most: in a strongroom with one small
  // window true silver is as dark as the boards it lies on, and the eye, that knows silver, takes it for iron)
  const BRILHO = { prata: [1.42, 1.39, 1.30], ouro: [1.32, 0.90, 0.35], cobre: [0.98, 0.59, 0.43], bronze: [0.96, 0.69, 0.40], estanho: [1.12, 1.13, 1.14], ferro: [0.46, 0.45, 0.44], aco: [0.66, 0.65, 0.64], brunido: [0.60, 0.42, 0.25], vidro: [0.075, 0.08, 0.085] }; // (aco: iron that is scoured — a guard's arm, never a bar in the store; brunido: the bronze of the arms, brown under its oil, the light only where an edge is ground: as bright as the ingots' the swords shone like lamps on the rack, L-2349c; vidro: the black glass of the volcano)
  P.BRILHO = BRILHO; P.daArma = m => (m === 'ferro' ? 'aco' : m === 'bronze' ? 'brunido' : m); // (what a metal is on an arm)
  const deQue = h => { const [r, g, b] = cor(h), M = Math.max(r, g, b), d = M - Math.min(r, g, b); if (d < 0.17 * M) return 'prata'; const m = (r === M ? (g - b) / d : 2) * 60; return m < 24 ? 'cobre' : m < 37 ? 'bronze' : 'ouro'; }; // (which metal a colour of the world's says)
  const luzes_ = nome => BRILHO[nome].map(v => v / 0.83), metal = t => luzes_(t.mt || deQue((t.c && t.c.metal) || [178, 98, 58])), moeda = t => luzes_(deQue((t.c && t.c.moeda) || [214, 210, 200]));
  // (the arms, each people's own — D-1105b; arte/nobre/povos/bens_armas.py. esc: how broad and how high its shield is; copa: how far up into its helmet a post or a peg goes; beira: how high its lowest edge is, 0 where not said; fio: where its spear
  // wears the dyed thread; arco: its bow, and where between the string and the limb a peg goes; laco: how far under its peg a sword's pommel hangs. haste: a shaft of its own; folha: how broad its
  // spear's head is, where a rack's notches may be closer than that; vidro: a spear without metal set with black glass; atado: its sword's own thong, not a dyed cord; semcor: a helmet with nothing dyed; semcru: a shield with nothing in the metal's place)
  const TEIXO = ['arco', 1.42, -0.0791], DOBRADO = ['arco-dobrado', 1.2854, -0.0849], ARMA = P.ARMA = {
    grego: { esc: [0.88, 0.88], copa: 0.268, fio: 2.03, arco: DOBRADO, laco: 0.048, haste: 1 }, egipcio: { esc: [0.54, 0.98], copa: 0.24, beira: 0.008, fio: 1.885, arco: DOBRADO, laco: 0.048 },
    romano: { esc: [0.645, 1.042], copa: 0.252, fio: 1.47, arco: TEIXO, laco: 0.048, haste: 1 }, asteca: { esc: [0.67, 0.826], copa: 0.262, fio: 1.74, arco: TEIXO, laco: 0.1, haste: 1, folha: 0.14, vidro: 1, atado: 1, semcru: 1 },
    nordico: { esc: [0.865, 0.862], copa: 0.256, beira: 0.02, fio: 1.84, arco: TEIXO, laco: 0.048, semcor: 1 }, classico: { esc: [0.75, 1.164], copa: 0.262, fio: 1.86, arco: DOBRADO, laco: 0.048 } };
  const COPA = 0.255, LACO = -0.01, CLAVA = 0.088, COURO = 0.238; // (the same of the workshop's own arms, that have no cord — a pommel right at its peg —; the club's thong; the hide cap's crown)
  const povoDe = W => (ARMA[W.civ] ? W.civ : 'classico'), armaDe = W => ARMA[povoDe(W)];
  if (D.gemeo) {
    const eu = (k, c) => [k, [[k, c === undefined ? null : c]]];
    for (const [k, L] of [['saco-selado', [['saco', null]]], eu('lingote', metal), eu('lingotes', metal), eu('lingote-boi', metal), ['cofrinho', [['cofrinho', null], ['cofrinho-metal', metal]]], ['tigela-contas', [['tigela', null], ['contas', 'tinto']]], eu('presas'),
      ['pote-selado', [['pote', 'barro'], ['pote-pano', 'tinto']]], ['tecidos', [['tecidos', 'tinto'], ['tecidos-cru', null]]], eu('rolo-pano', 'tinto'), eu('pele-rolo', 'tinto'), eu('plumas-feixe'), eu('trouxa', 'tinto'), eu('manta-dobrada', 'tinto'), ['roupa-dobrada', [['roupa-dobrada', 'tinto'], ['roupa-crua', null]]],
      ['mastro', [['mastro-pano', 'tinto'], ['mastro-haste', null], ['mastro-sinal', t => (t.de === 'luto' ? false : null)]]], eu('manto', 'tinto'),
      ['rolos', [['rolos', 'papel'], ['rolos-fita', null]]], ['rolos-1', [['rolos-1', 'papel'], ['rolos-fita-1', null]]], eu('rolo-aberto', 'papel'), eu('tabuletas'), eu('tabuletas-1'), eu('tabuleta-aberta'), eu('livros'), eu('livros-1'), eu('livro-aberto'), eu('tabuas-barro'), eu('tabuas-barro-1', t => (t.on === 'ladeira' ? [1.79, 1.26, 1.11] : null)), /* (of the fired clay of those beside them) */ eu('tabua-barro'), eu('varas-conta'), eu('nos-conta'), eu('tinteiro'), eu('estilete'), eu('selo'),
      ['balanca', [['balanca', metal], ['balanca-fio', null]]], ['novelos', [['novelos-cesto', null], ['novelos', 'tinto']]], ['guirlanda-gomo', [['gomo-verde', null], ['gomo-flores', null]]], ['guirlanda-ramo', [['gomo-verde', () => [0.60, 0.78, 0.72]], ['gomo-pinhas', null]]], ['guirlanda-laco', [['laco', 'tinto']]]]) D.gemeo(k, L);
    D.gemeo('moedas-colunas', [['moedas-disco-c', moeda, [-0.01, 0, -0.008, 1.15]]], 'disco');
    for (const g of ['disco', 'anel', 'barra', 'fio', 'grao']) for (const z of ['g', 'm', 'p']) D.gemeo(`moedas-${g}-${z}`, [[`moedas-${g}-${z}`, g === 'grao' ? null : moeda]], g);
    // (the plain things of a table and a larder, that every house has: the basket by what is in it — t.que: eggs, shells, the beans of cacao; else fruit —, the sack, the flowers, the toy)
    const cheio = (...ques) => t => (ques.includes(t.que || 'fruta') ? G.Realm.lin(cor((t.c && t.c.conteudo) || [176, 54, 44])).map(v => v / D.NEUTRO) : false); D.gemeo('cesto', [['cesto-vime', null], ['cesto-fruta', cheio('fruta')], ['cesto-folhas', t => (t.que ? false : [1, 1, 1])], ['cesto-ovos', cheio('ovos', 'cacau')], ['cesto-conchas', cheio('marisco')]], 'mesa', 1);
    D.gemeo('saco', [['saca', 'saco'], ['saca-corda', null]], 'mesa', 1); D.gemeo('vaso-flores', [['vaso', 'barro'], ['flores', null]], 'mesa'); D.gemeo('brinquedo', [['brinquedo', null]], 'mesa');
    // (and what a kitchen has on its board, in its larder and from its beam: only in a seat of power, as the basket and the sack)
    for (const k of ['pao', 'queijo', 'presunto', 'peixe-seco', 'cebolas', 'alho', 'ervas', 'milho', 'pimentas', 'tabua-corte', 'tortilhas']) D.gemeo(k, [[k, null]], 'cozinha', 1); D.gemeo('carne-tiras', [['carne-tiras', null, [0, -0.028, 0, 1.08]]], 'cozinha', 1); // (as long as the workshop's, from the same peg)
    D.gemeo('anforeta', [['anforeta', 'barro'], ['anforeta-tampa', null]], 'cozinha', 1); D.gemeo('prato', [['prato', 'louca'], ['prato-papa', 'comida']], 'cozinha', 1); D.gemeo('prato-peixe', [['prato-peixe', 'louca'], ['peixe-frito', null]], 'cozinha', 1); D.gemeo('pote', [['pote', 'barro', [0, 0, 0, 1.48]], ['pote-pano', 'pano', [0, 0, 0, 1.48]]], '', 1);
    // (and the small things everybody's hand knows: the lamp each people burns, its oil in it while there is some; the candle on its stick, as tall as the night has left it; the cup, what is in it
    // of the world's colour — [42, 30, 24] is an empty one's dark, dentro3d.js —; the peg, the bracket, the child's ball)
    const deMat = (...ms) => t => (ms.includes(t.lmat || 'barro') ? null : false), oleo = t => (Number.isFinite(t.oil) && t.oil < 0.02 ? false : null), bebida = t => { const c = t.c && t.c.liquido; return c && c[0] + c[1] + c[2] > 100 ? G.Realm.lin(cor(c)).map(v => v / D.NEUTRO) : false; };
    D.gemeo('lamparina', [['lucerna', t => (t.lmat === 'bronze' ? false : null)], ['lucerna-bronze', deMat('bronze')]], 'miudo', 1); for (const k of ['lamparina-pires', 'lamparina-pedra', 'lamparina-pe']) D.gemeo(k, [[k, null], [k + '-oleo', oleo]], 'miudo', 1);
    D.gemeo('vela', [['castical-bronze', deMat('bronze', 'ferro')], ['castical-madeira', deMat('madeira', 'pedra', 'pedra-sabao')], ['castical-barro', deMat('barro')], ...[0, 1, 2, 3].map(n => ['cera-' + n, t => ((t.vs | 0) === n ? null : false)])], 'miudo', 1);
    for (const k of ['taca', 'copo', 'caneca']) D.gemeo(k, [[k, 'louca'], [k + '-vinho', bebida]], 'miudo', 1); for (const k of ['cavilha', 'suporte']) D.gemeo(k, [[k, null]], 'miudo', 1); for (const m of ['couro', 'vime']) D.gemeo('it:bola.' + m, [['bola-' + m, null]], 'miudo', 1);
    // (the arms: of the shapes of the six the house's own people's; its wood and hide as they are, what is painted or dyed in the people's colour, what is of metal of the arm's own)
    { const so = (p, f) => (t, W) => (povoDe(W) === p ? (f ? f(t, W) : null) : false), tingida = (t, W) => G.Realm.lin(tinge(W.poder.cor)).map(v => v / D.NEUTRO), de = m => () => luzes_(P.daArma(m)), T = Object.entries(ARMA), arma = (k, L) => D.gemeo('it:' + k, L, 'armas', 1), med = t => D.medida(t.k) || { h: 0, d: 0 };
      for (const m of ['bronze', 'ferro', 'pedra']) { const pau = m === 'pedra'; arma('lanca.' + m, [['lanca', (t, W) => { const a = armaDe(W); return a.vidro || (a.haste && !pau) ? false : null; }], ...T.filter(([, a]) => a.haste && (!pau || a.vidro)).map(([p]) => ['lanca-' + p, so(p)]),
        ...T.filter(([, a]) => !pau || a.vidro).map(([p]) => [`lanca-${p}-m`, so(p, de(pau ? 'vidro' : m))]), ...(pau ? [['lanca-pedra', (t, W) => (armaDe(W).vidro ? false : null)]] : []), ['lanca-cor', tingida, (t, W) => { const a = armaDe(W); return [0, pau && !a.vidro ? 1.85 : a.fio, 0, 1]; }]]); }
      for (const m of ['bronze', 'ferro']) arma('espada.' + m, [...T.flatMap(([p]) => { const em = (t, W) => (t.pino ? [0, armaDe(W).laco - LACO, 0, 1] : null); return [['espada-' + p, so(p), em], [`espada-${p}-m`, so(p, de(m)), em]]; }), ['espada-cor', (t, W) => (armaDe(W).atado ? false : tingida(t, W)), (t, W) => (t.pino ? [0, armaDe(W).laco - LACO, 0, 1] : null)]]);
      // (a shield's top where the workshop's was — on a wall —, its middle on a rack; its back to what it leans on)
      // (its boss and its rim of the metal the arm says — mt: a shield of boards forged with iron —, of raw hide where it says none)
      for (const m of ['madeira', 'bronze']) arma('escudo.' + m, T.flatMap(([p, a]) => { const ferro = t => (m === 'madeira' ? t.mt : m), em = t => { const M = med(t); return [0, (M.h - a.esc[1]) * (t.on === 'parede' ? 1 : t.on === 'armeiro' ? 0.5 : 0), -M.d / 2, 1]; }; return [['escudo-' + p, so(p), em], [`escudo-${p}-cor`, so(p, tingida), em], ...(m === 'madeira' && !a.semcru ? [[`escudo-${p}-r`, (t, W) => (ferro(t) ? false : so(p)(t, W)), em]] : []), [`escudo-${p}-m`, (t, W) => (ferro(t) ? so(p, de(ferro(t)))(t, W) : false), em]]; }));
      // (a helmet on a peg or on a post: its crown on it)
      const suba = (c, y0) => t => [0, t.pino ? COPA - c : -(y0 || 0), 0, 1]; /* (by its crown on a peg, by its edge on a table) */ for (const m of ['bronze', 'ferro']) arma('elmo.' + m, T.flatMap(([p, a]) => [['elmo-' + p, so(p), suba(a.copa, a.beira)], ...(a.semcor ? [] : [[`elmo-${p}-cor`, so(p, tingida), suba(a.copa, a.beira)]]), [`elmo-${p}-m`, so(p, de(m)), suba(a.copa, a.beira)]])); arma('elmo.couro', [['elmo-couro', null, suba(COURO, 0.022)], ['elmo-couro-cor', tingida, suba(COURO, 0.022)]]);
      const bom = (q, f) => (t, W) => (armaDe(W).arco === q ? (f ? f(t, W) : null) : false), noPino = q => t => (t.pino ? [0, TEIXO[1] - q[1], TEIXO[2] - q[2], 1] : null); for (const k of ['arco', 'arco.madeira']) arma(k, [TEIXO, DOBRADO].flatMap(q => [[q[0], bom(q), noPino(q)], [q[0] + '-cor', bom(q, tingida), noPino(q)]]));
      // (the club — and, where the people sets its arms with black glass, the one forged of stone is its sword of blades)
      const laminas = (t, W) => t.mt === 'pedra' && !!armaDe(W).vidro, cabo = t => (t.pino ? [0, CLAVA - LACO, 0, 1] : null), punho = (t, W) => (t.pino ? [0, armaDe(W).laco - LACO, 0, 1] : null);
      for (const k of ['clava', 'clava.madeira']) arma(k, [['clava', (t, W) => (laminas(t, W) ? false : null), cabo], ['clava-cor', (t, W) => (laminas(t, W) ? false : tingida(t, W)), cabo], ...T.filter(([, a]) => a.vidro).flatMap(([p]) => [['espada-' + p, (t, W) => laminas(t, W) && so(p)(t, W), punho], [`espada-${p}-m`, (t, W) => laminas(t, W) && so(p, de('vidro'))(t, W), punho]])]); }
    // (the fire carried to where people sit: the brazier's coals alive while it burns, else gone out in their ash; the pine splinters' ends alight or charred)
    for (const k of ['braseira', 'ocote']) D.gemeo(k, [[k, null], [k + '-viva', t => (t.lit ? [2.2, 1.9, 1.7] : false)], [k + '-morta', t => (t.lit ? false : null)]], 'fogo', 1);
    for (const u of P.USOS) D.porComodo(u).arruma(u, 'despensa', 'mesa-escriba').parte(u, b => { const p = G.Space.planNow(b), W = p && p.ok && p.items.some(it => it.kind === 'anforeira') ? G.Atmos.within(b) : null; return W ? grade(b, p, W).partes : null; }); // (a palace has many rooms of few things: one mesh a room; its larder and its scribes' desks bare, but for what it has)
    const N = G.Nobre3D, PRONTOS = ['bens', 'bens/disco', 'bens/anel', 'bens/barra', 'bens/fio', 'bens/grao', 'bens/mesa', 'bens/cozinha', 'bens/miudo', 'bens/fogo', 'bens/armas']; if (N && N.FEITOS) for (const c of PRONTOS) if (!N.FEITOS.includes(c)) N.FEITOS.push(c); // (the packs written: js/nobre-bens*.js)
  }

  if (D.folha) D.folha('folha-couro', 0.54, 0.38, 36, 'couro-escuro'); // (the hide for a desk)

  // ------------------------------ the builder ------------------------------
  // (a small thing of the people's noble pack where the room is dressed and the pack is in; else the workshop's own)
  // (so: only in the place of that thing of the workshop's)
  const fino = (ctx, nome, k, teto, so) => { if (so && k !== so) return k; const N = G.Nobre3D, S = G.Sala3D, civ = S && S.povoDe ? S.povoDe(ctx.b) : ''; if (!N || !N.modelo || !S || !S.vestida || !S.vestida(ctx.b.id) || !N.modelo(civ, nome) || !N.ready(civ, 'corte')) return k; const q = `nb:${civ}/${nome}`, m = D.medida(q); return !m || (teto && Math.max(m.w, m.d) > teto) ? k : q; };
  const METAL = { bronze: [178, 128, 72], cobre: [178, 98, 58], ferro: [92, 90, 88] };
  function casa(ctx, K) { // (the rooms by what is done in them; the pieces of each, the surfaces of each)
    const { p, S } = ctx; const por = new Map(); for (const m of p.rooms) { const L = por.get(m.fn) || []; L.push(m); por.set(m.fn, L); }
    const R = { salas: fn => por.get(fn) || NONE, pecas: (m, ks) => p.items.filter(it => it.room === m.id && (!ks || ks.includes(it.kind))), tops: (m, ks) => S.filter(s => s.it.room === m.id && (!ks || ks.includes(s.it.kind))), ladeiras: (m, ks) => (S.ladeiras || NONE).filter(s => s.it.room === m.id && (!ks || ks.includes(s.it.kind))) };
    return R;
  }
  // (things onto the shelves of a room: each to the shelf nearest the height its kind is kept at that has room for it still; then each shelf set as a hand sets
  // it — the like by the like, the gaps uneven, one a little forward and one a little back, all of it nearer one end —, never a shop's row. → what found none)
  // (things set on a top by hand, each at the place it was given or at the nearest to it that is free — by the shape of each as it lies: the round ones by their
  // circle, the others by their sides —, and whole on the board. K.scatter, that the houses and the taverns lay with, knows circles alone: a long board for the
  // knife reached under the lamp, and two dishes of a small table one into the other. fogo: how far it keeps from a flame, over that)
  const corpo = (M, sc, giro, x, z) => { const a = M.w * sc / 2, n = M.d * sc / 2, c = Math.cos(giro), s = Math.sin(giro), r = Math.abs(a - n) < 0.12 * a ? (a + n) / 2 : 0; return { a, n, r, c, s, x, z, X: r || a * Math.abs(c) + n * Math.abs(s), Z: r || a * Math.abs(s) + n * Math.abs(c) }; };
  const entra = (p, q) => { const dx = q.x - p.x, dz = q.z - p.z; if (Math.abs(dx) >= p.X + q.X || Math.abs(dz) >= p.Z + q.Z) return -1; if (p.r && q.r) return p.r + q.r - Math.hypot(dx, dz); if (p.r) return entra(q, p); if (q.r) { const a = Math.abs(dx * p.c - dz * p.s) - p.a, e = Math.abs(dx * p.s + dz * p.c) - p.n; return q.r - (a > 0 && e > 0 ? Math.hypot(a, e) : Math.max(a, e)); }
    let f = 9; for (const [x, z] of [[p.c, -p.s], [p.s, p.c], [q.c, -q.s], [q.s, q.c]]) { const r = o => o.a * Math.abs(o.c * x - o.s * z) + o.n * Math.abs(o.s * x + o.c * z); f = Math.min(f, r(p) + r(q) - Math.abs(dx * x + dz * z)); } return f; };
  function espalha(ctx, K, s, L) {
    const y0 = s.it.ry || 0, c = Math.cos(y0), n = Math.sin(y0), fr = K.frame(s.it), feito = []; const la = ctx.out.filter(t => t.it === s.it.id && Math.abs(t.y - s.y) < 0.03 && D.medida(t.k)).map(t => { const M = D.medida(t.k), dx = t.x - s.it.x, dz = t.z - s.it.z, cx = corpo(t.deita ? K.deitada(M) : M, t.s[0], t.ry - y0, dx * c - dz * n, dx * n + dz * c); cx.luz = !!t.luz; return cx; });
    for (const v of s.avoid || []) la.push(corpo({ w: v[2] * 2, d: v[2] * 2 }, 1, 0, v[0], v[1]));
    L.forEach((q, i) => { const M0 = D.medida(q.k); if (!M0) return; const M = q.deita ? K.deitada(M0) : M0, sc = q.sc || 1; if (M.h * sc > s.room) return;
      const giro = q.ry !== undefined ? q.ry : (K.hv(ctx.b, 200 + i + (s.it.k | 0) * 7) - 0.5) * 2, cx = corpo(M, sc, giro, 0, 0), A = s.w / 2 - cx.X * 0.88, Z = s.d / 2 - cx.Z * 0.88; if (A < 0 || Z < 0) return;
      const ta = lim(q.at ? s.x + q.at[0] : s.x - s.w / 2 + (i + 0.5) * s.w / L.length, s.x - A, s.x + A), tn = lim(q.at ? s.z + q.at[1] : s.z + (i % 2 ? -1 : 1) * s.d * 0.12, s.z - Z, s.z + Z);
      const livre = (a, e) => { cx.x = a; cx.z = e; for (const o of la) if (entra(cx, o) > (o.luz && q.fogo ? -q.fogo : 0.004)) return false; return true; }; let onde = livre(ta, tn) ? [ta, tn] : null, bd = 1e9;
      if (!onde) for (let a = s.x - A; a <= s.x + A + 1e-6; a += 0.025) for (let e = s.z - Z; e <= s.z + Z + 1e-6; e += 0.025) { const d = Math.abs(a - ta) + Math.abs(e - tn) * 0.6; if (d < bd && livre(a, e)) { bd = d; onde = [a, e]; } }
      if (!onde) return; const P = fr(onde[0], onde[1]), t = ctx.put(q.k, P[0], s.y, P[1], y0 + giro, Object.assign({ lv: s.lv, on: s.k, it: s.it.id, key: `${s.it.id}/${s.k}${s.i}/${q.key || q.k}`, why: q.why, c: q.c || null, s: [sc, sc, sc] }, q.deita ? { deita: 1, pre: K.DEITA(M0) } : null, q.o || {})); if (!t) return; cx.x = onde[0]; cx.z = onde[1]; cx.luz = !!t.luz; la.push(cx); feito.push(t); });
    return feito;
  }
  // (what is of one kind and small — the cups — stands in a loose double row where the board is deep enough: the next of them half a step along, in the other row)
  const duas = (q, s) => !!q && !!q.two && D.medida(q.k).d * (q.sc || 1) * 2 + 0.03 <= s.d;
  function guarda(ctx, K, sups, lista) {
    const E = sups.map(s => ({ s, y: s.y - K.lvOf(ctx.p, s.lv).y, livre: s.w - 0.05, L: [] })), fora = [];
    for (const [y, L] of lista) for (const q of L) { const M = D.medida(q.k); if (!M) continue; const sc = q.sc || 1; let bom = null, bd = 1e9;
      for (const e of E) { if (M.w * sc + 0.02 > e.livre || M.h * sc > e.s.room - 0.015 || M.d * sc > e.s.d + 0.05) continue; const d = Math.abs(e.y - y) + e.s.it.k * 1e-3 + e.s.i * 1e-4; if (d < bd) { bd = d; bom = e; } }
      if (!bom) { fora.push(q); continue; } bom.L.push(q); bom.livre -= (M.w * sc + 0.02) * (duas(q, bom.s) ? 0.5 : 1); }
    for (const e of E) arruma(ctx, K, e.s, e.L); return fora;
  }
  function arruma(ctx, K, s, L) {
    if (!L.length) return; const h = i => K.hv(ctx.b, 1100 + (s.it.k | 0) * 37 + s.i * 13 + i), W = q => D.medida(q.k).w * (q.sc || 1), F = q => Math.max(0, s.d - D.medida(q.k).d * (q.sc || 1)); const par = L.map((q, i) => duas(q, s) && duas(L[i + 1], s)), cheio = L.reduce((n, q, i) => n + (par[i] ? (W(q) + 0.02) / 2 : W(q) + 0.02), -0.02), sobra = Math.max(0, s.w - 0.05 - cheio); let fila_ = 0;
    const g = L.map((q, i) => (i + 1 < L.length ? (L[i + 1].g === q.g ? (L[i + 1].k === q.k ? 0.12 : 0.35) : 1) * (0.4 + 1.2 * h(20 + i)) : 0)), G0 = g.reduce((a, z) => a + z, 0), passo = G0 ? Math.min(sobra * 0.8 / G0, 0.11) : 0; const lado = h(3); const ini = (sobra - G0 * passo) * (lado < 0.42 ? 0.12 + lado * 0.4 : lado > 0.62 ? 0.72 + (lado - 0.62) * 0.4 : 0.5);
    K.pack(ctx, s.it, s, L.map((q, i) => Object.assign({}, q, { two: 0, gap: par[i] ? (0.02 + g[i] * passo - W(q)) / 2 : 0.02 + g[i] * passo, n: q.n !== undefined ? q.n : duas(q, s) ? (fila_++ % 2 ? 1 : -1) * F(q) * (0.42 + 0.08 * h(40 + i)) : F(q) * (h(40 + i) - 0.42) * 0.7, ry: q.ry === undefined ? (h(60 + i) - 0.5) * (q.gira || 0.26) : q.ry })), { room: s.room - 0.015, from: ini }); // (gira: how much a thing may be turned)
  }

  // ------------------------------ how each good is set down ------------------------------
  // (a hoard is heaped against itself with its bags beside it, bars are laid end out in courses, hides and bundles one on another, a small chest on a bigger
  // one: ARR[k](n, W, B, h) → [[what, along, across, over, turned, how big, the place in the list of what it lies on], …] on W metres of a board B —
  // { d, room } —, from the group's own left end; it gives as many as there is room for. h(i): the building's own numbers)
  const TAM = k => D.medida(k) || { w: 0.3, d: 0.3, h: 0.2 }, meio = (B, d, n) => lim(n, -Math.max(0, B.d - d) / 2, Math.max(0, B.d - d) / 2);
  // (where a second one rests on the like of it: feathers give under the hand, tusks lie one in the hollow of another, a lid is rounded)
  const PISA = { 'plumas-feixe': 0.72, presas: 0.87, cofrinho: 0.93, queijo: 0.955, 'lingote-boi': 0.935 }, pisa = k => TAM(k).h * (PISA[k] || 0.97);
  const fila = (k, folga, giro) => (n, W, B, h) => { const M = TAM(k), out = []; for (let i = 0; i < n && (i + 1) * M.w + i * folga <= W; i++) out.push([k, M.w / 2 + i * (M.w + folga), meio(B, M.d, (h(i) - 0.45) * 0.12), 0, (h(i + 9) - 0.5) * giro, i % 2 ? 0.94 : 1, -1]); return out; };
  const monte_ = (k, alto, giro) => (n, W, B, h) => { const M = TAM(k), out = [], porPilha = Math.max(1, Math.min(alto, Math.floor((B.room - 0.03) / M.h))); for (let i = 0; i < n; i++) { const c = Math.floor(i / porPilha), j = i % porPilha; if ((c + 1) * M.w + c * 0.05 > W) break; out.push([k, M.w / 2 + c * (M.w + 0.05) + (j ? (h(i) - 0.5) * 0.03 : 0), meio(B, M.d, (h(i + 5) - 0.5) * 0.03), j * pisa(k), (h(i + 9) - 0.5) * giro, 1, j ? out.length - 1 : -1]); } return out; };
  const barras = (n, W, B, h) => { const P = TAM('lingotes'), U = TAM('lingote'), out = []; let x = 0; while (n >= 6 && x + P.w <= W && P.h <= B.room && P.d <= B.d + 0.06) { out.push(['lingotes', x + P.w / 2, meio(B, P.d, -0.02), 0, (h(out.length) - 0.5) * 0.14, 1, -1]); x += P.w + 0.015; n -= 6; }
    if (U.w > B.d + 0.03) return out.concat(fila('lingote', 0.03, 0.5)(n, W - x, B, h).map(q => (q[1] += x, q))); // (a board too narrow for them end out)
    if (n === 1 && x + U.w * 0.8 <= W) { out.push(['lingote', x + U.w * 0.42, meio(B, U.w, 0.01), 0, 0.5 + h(3) * 0.4, 1, -1]); return out; } const e = U.d + 0.006; const chao = Math.min(Math.ceil((n + 1) / 2), Math.floor((W - x) / e)); const b0 = out.length;
    for (let i = 0; i < chao; i++) out.push(['lingote', x + e * (i + 0.5), meio(B, U.w, (h(i + 2) - 0.5) * 0.04), 0, Math.PI / 2 + (h(i + 4) - 0.5) * 0.10, 1, -1]); for (let i = 0; i < Math.min(n - chao, chao - 1) && B.room > U.h * 2; i++) out.push(['lingote', x + e * (i + 1), meio(B, U.w, (h(i + 6) - 0.5) * 0.05), U.h * 0.98, Math.PI / 2 + (h(i + 8) - 0.5) * 0.22, 1, b0 + i]); return out; };
  const ARR = {
    lingote: barras, 'lingote-boi': monte_('lingote-boi', 5, 0.16), 'plumas-feixe': monte_('plumas-feixe', 3, 0.34), presas: monte_('presas', 2, 0.3), tecidos: fila('tecidos', 0.02, 0.16), 'pele-rolo': fila('pele-rolo', 0.03, 0.2), cesto: fila('cesto', 0.02, 2), 'tigela-contas': fila('tigela-contas', 0.03, 3),
    'rolo-pano': (n, W, B, h) => { const M = TAM('rolo-pano'); if (B.d < M.d * 2 - 0.02 || n < 2) return fila('rolo-pano', 0.03, 0.12)(n, W, B, h); const y = M.h * 0.84, L = [['rolo-pano', M.w / 2, -M.d / 2, 0, 0.03, 1, -1], ['rolo-pano', M.w / 2 + 0.02, M.d / 2, 0, -0.04, 0.96, -1], ['rolo-pano', M.w / 2 + 0.01, 0.01, y, 0.06, 0.94, 0]]; return M.w + 0.02 > W ? [] : L.slice(0, B.room > y + M.h ? 3 : 2).slice(0, n); },
    cofrinho: (n, W, B, h) => { const M = TAM('cofrinho'), L = [['cofrinho', M.w / 2, meio(B, M.d, -0.03), 0, 0.10, 1, -1]]; if (n > 1 && M.w * 1.95 <= W) L.push(['cofrinho', M.w * 1.5, meio(B, M.d, 0.04), 0, -0.42, 0.86, -1]); if (n > L.length && B.room > M.h * 1.8) L.push(['cofrinho', M.w / 2 + 0.012, meio(B, M.d, -0.03), pisa('cofrinho'), -0.22, 0.74, 0]); return M.w <= W ? L : []; },
    'pote-selado': (n, W, B, h) => { const M = TAM('pote-selado'), e = M.w * 0.96, L = [[0.5, -0.04], [1.5, 0.02], [1, 0.12]]; if (B.d < M.d * 1.8) return fila('pote-selado', 0.012, 3)(n, W, B, h); return L.slice(0, n).filter(q => (q[0] + 0.5) * e <= W).map((q, i) => ['pote-selado', q[0] * e, meio(B, M.d, q[1]), 0, h(i) * 6, [1, 0.92, 0.84][i], -1]); },
  };
  // (the hoard: the great heaps in the middle, run into one another, a small one spilled before them; the bags at one end, their feet in the coin)
  const tesouroDeMoedas = nome => (M, W, B, h) => { const out = [], tam = z => TAM(`${nome}-${z}`); const L = []; for (let i = 0; i < M.g; i++) L.push('g'); for (let i = 0; i < M.m; i++) L.splice(i % 2 ? 0 : L.length, 0, 'm'); if (!L.length && M.p) L.push('p'); let x = 0, ant = null; const S = TAM('saco-selado'), sacos = Math.min(M.sacos, B.room > S.h ? 3 : 0), larg = sacos ? S.w * 0.92 * Math.min(sacos, B.d > S.d * 1.9 ? 2 : sacos) : 0;
    for (const z of L) { const q = tam(z), passo = ant ? (ant.w + q.w) * 0.31 : q.w / 2; if (x + passo + q.w / 2 > W || q.h > B.room) continue; x += passo; out.push([`${nome}-${z}`, x, meio(B, q.d, (h(out.length) - 0.5) * 0.09), 0, (h(out.length + 20) - 0.5) * 2.6, 1, -1]); ant = q; }
    if (!out.length) return out; const p = tam('p'); if (M.p && L[0] !== 'p') { const a = out.length > 1 ? (out[0][1] + out[1][1]) / 2 : out[0][1] + tam('g').w * 0.34; if (a + p.w / 2 < W) out.push([`${nome}-p`, a, meio(B, p.d, 0.2), 0, h(30) * 6, 1, -1]); }
    let fim = out.reduce((m, q) => Math.max(m, q[1] + TAM(q[0]).w / 2), 0) - 0.03; for (let i = 0; i < sacos; i++) { const fundo = B.d > S.d * 1.9, frente = fundo && i === 2, a = frente ? fim - S.w * 0.95 : fim + S.w / 2; if (a + S.w / 2 > W) break; out.push(['saco-selado', a, meio(B, S.d, frente ? 0.12 : fundo ? -0.05 : 0), 0, (h(i + 40) - 0.5) * 1.5, [1, 0.94, 0.9][i], -1]); if (!frente) fim += S.w * 0.92; } return out; };
  // (what is low — a bar of gold, a tusk — goes to an end of its board: between two tall piles of cloth nobody would ever see it)
  const altoDe = q => q.L.reduce((m, t) => Math.max(m, t[3] + TAM(t[0]).h * t[5]), 0), asPontas = (G_, par) => { if (G_.length < 3) return G_; const H = Math.max(...G_.map(altoDe)), baixo = q => altoDe(q) < H * 0.6, B_ = G_.filter(baixo); return [...B_.filter((_, i) => i % 2 === par), ...G_.filter(q => !baixo(q)), ...B_.filter((_, i) => i % 2 !== par)]; };
  // (the goods of a room onto its boards, what is left of each going on to the next board. L: [{ y (how high its kind is kept: what weighs, by the floor), arr, n, k, faz(what, i) → its thing }, …])
  // (cloth is folded, and a basket, a pot, a small chest are made, in many sizes: where a board is a finger too low, the one laid there is that much smaller — down to
  // six sevenths —; what one board has no room for goes on to the next)
  const VARIA = { tecidos: 1, cesto: 1, 'pote-selado': 1, 'rolo-pano': 1, 'pele-rolo': 1, 'saco-selado': 1, cofrinho: 1, 'tigela-contas': 1 }, acerta = (x, alto) => { const H = TAM(x[0]).h, r = alto - 0.006; if (VARIA[x[0]] && !x[3] && H * x[5] > r && r >= H * 0.86) x[5] = r / H; return H * x[5] <= alto; };
  // (one shelf dressed whole before another is opened: the one whose face who comes in by the door sees best, its board at the height of the eyes first, and then the
  // nearest to it — one thing on each of eight boards was a shop on the day it opens, a treasury is a board where nothing more goes in: L-2349d —; what weighs begins from the board
  // by the floor, where there is enough of it to fill half of one. What stands on a board touches; the one that is not full yet is filled from the end nearest the door)
  const OLHOS = 1.35, PESA = 0.5;
  function estantes(ctx, K, m, sups, lista) {
    const vista = daPorta(ctx, m), notas = new Map(), nota = it => { if (!notas.has(it)) notas.set(it, vista(it.x, it.z, Math.sin(it.ry || 0), Math.cos(it.ry || 0), it)); return notas.get(it); };
    const E = sups.map(s => ({ s, y: s.y - K.lvOf(ctx.p, s.lv).y, livre: s.w - 0.03, G: [], v: nota(s.it) })); const quantos = q => q.filter(x => x[0] === 'lingotes').length * 5 + q.length;
    const faixa = L => L.reduce((m, x) => { const X = corpo(TAM(x[0]), x[5], x[4], 0, 0).X; return [Math.min(m[0], x[1] - X), Math.max(m[1], x[1] + X)]; }, [9, -9]), larg = L => (L.length ? faixa(L)[1] - faixa(L)[0] : 0), ordem = peso => E.slice().sort((a, z) => z.v - a.v || a.s.it.k - z.s.it.k || (peso ? a.y - z.y : Math.abs(a.y - OLHOS) - Math.abs(z.y - OLHOS)) || a.s.i - z.s.i), olhos = ordem(false), chao = ordem(true);
    const cheia = chao.length && lista.filter(q => q.y < PESA).reduce((w, q) => w + larg(q.arr(q.n, 9, chao[0].s, () => 0.5)), 0) > chao[0].s.w / 2;
    lista.forEach((q, qi) => { let n = q.n, nm = 0; const h = i => K.hv(ctx.b, 1300 + qi * 53 + i);
      for (const e of cheia && q.y < PESA ? chao : olhos) { if (nm >= 4 || (typeof n === 'number' && n < 1)) break; const W = e.livre; if (W < 0.12) continue; const L = q.arr(n, W, e.s, i => h(i + nm * 100)).filter(x => acerta(x, e.s.room) && TAM(x[0]).d * x[5] * (Math.abs(Math.sin(x[4])) > 0.8 ? 0 : 1) <= e.s.d + 0.06); if (!L.length) continue;
        let w = larg(L); while (w > W && L.length > 1) { L.pop(); w = larg(L); } if (w > W) continue; e.G.push({ q, L, w, nm, x0: faixa(L)[0] }); e.livre -= w + 0.006; nm++; /* (as broad as they lie, turned as they are: what touches is not in the other) */ if (typeof n === 'number') n -= quantos(L); else n = Object.assign({}, n, { sacos: Math.max(0, n.sacos - L.filter(x => x[0] === 'saco-selado').length), g: Math.max(0, n.g - L.filter(x => /-g$/.test(x[0])).length), m: Math.max(0, n.m - L.filter(x => /-m$/.test(x[0])).length), p: 0 }); if (typeof n !== 'number' && !(n.g + n.m)) n = 0; } });
    for (const e of E) { if (!e.G.length) continue; const { s } = e, h = i => K.hv(ctx.b, 1500 + (s.it.k | 0) * 37 + s.i * 13 + i), fr = K.frame(s.it); e.G.sort((a, z) => h(a.q.k.length * 3 + a.nm + a.q.k.charCodeAt(0)) - h(z.q.k.length * 3 + z.nm + z.q.k.charCodeAt(0))); e.G = asPontas(e.G, h(5) < 0.5 ? 0 : 1); const cheio = e.G.reduce((m, q) => m + q.w, 0), sobra = Math.max(0, s.w - 0.03 - cheio), g = e.G.map((_, i) => (i + 1 < e.G.length ? 0.4 + 1.2 * h(20 + i) : 0)), G0 = g.reduce((a, z) => a + z, 0);
      const farta = sobra < s.w * 0.22, passo = G0 ? Math.min(sobra * 0.85 / G0, farta ? 0.05 : 0.012) : 0, ponta = [-1, 1].map(l => fr(s.x + l * s.w / 2, s.z)).map(q => Math.hypot(q[0] - vista.olho.x, q[1] - vista.olho.z)), lado = farta ? 0.3 + 0.4 * h(3) : ponta[0] <= ponta[1] ? 0 : 1; let x = s.x - s.w / 2 + 0.015 + (sobra - G0 * passo) * lado;
      e.G.forEach((q, i) => { const pos = []; q.L.forEach((t, j) => { const T = q.q.faz(t[0], j + q.nm * 20), P = fr(x + t[1] - q.x0, s.z + t[2]); const key = `${s.it.id}/${s.k}${s.i}/${T.key}`; pos.push(key); if (t[6] >= 0 && !pos[t[6]]) return; ctx.put(t[0], P[0], s.y + t[3], P[1], (s.it.ry || 0) + t[4], Object.assign({ lv: s.lv, on: t[6] >= 0 ? 'pilha' : s.k, it: s.it.id, key, why: T.why, c: T.c || null, s: [0, 1, 2].map(() => t[5] * (T.sc || 1)) }, t[6] >= 0 ? { sobre: pos[t[6]] } : null, T.o || {})); }); x += q.w + g[i] * passo; }); }
  }
  // (the eye of who comes in by a room's own door — the widest of its ways —, a step inside it: → how well a face is seen from there — at (x, z), turned to (nx, nz) —: 1 straight before it and turned to it;
  // −1 its back or its edge; −0.5 behind a flight of stairs or a tall piece — de: the piece the face is of)
  const corta = (r, x0, z0, x1, z1) => { let a = 0, b = 1; for (const [p, q, lo, hi] of [[x0, x1 - x0, r[0] + 0.05, r[2] - 0.05], [z0, z1 - z0, r[1] + 0.05, r[3] - 0.05]]) { if (Math.abs(q) < 1e-9) { if (p <= lo || p >= hi) return false; continue; } const u = (lo - p) / q, v = (hi - p) / q; a = Math.max(a, Math.min(u, v)); b = Math.min(b, Math.max(u, v)); } return a < b; };
  function daPorta(ctx, m) {
    const { p } = ctx, r = m.r, cx = (r[0] + r[2]) / 2, cz = (r[1] + r[3]) / 2; let e = null, be = -1;
    for (const d of p.doors) { const w = (d.rooms || NONE).includes(m.id) && p.walls.find(q => q.id === d.wall); if (!w) continue; const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, tx = (w.b[0] - w.a[0]) / L, tz = (w.b[1] - w.a[1]) / L, x = w.a[0] + tx * d.at, z = w.a[1] + tz * d.at, l = (cx - x) * -tz + (cz - z) * tx < 0 ? -1 : 1, v = d.w + (d.outer ? 0.5 : 0) - d.id * 1e-4; if (v > be) { be = v; e = { x: x - tz * l * 0.35, z: z + tx * l * 0.35, nx: -tz * l, nz: tx * l }; } }
    if (!e) e = { x: cx, z: cz, nx: 0, nz: 0 }; const altos = [...p.items.filter(it => it.room === m.id && it.r && (it.y || 0) + it.h > 1.5 && it.w * it.d > 0.3).map(it => [it, it.r]), ...p.stairs.filter(s => s.lv0 === m.lv).map(s => [s, s.r])];
    const vista = (x, z, nx, nz, de) => { const dx = x - e.x, dz = z - e.z, L = Math.hypot(dx, dz) || 1, face = -(dx * nx + dz * nz) / L; if (face < 0.05) return -1; for (const [q, t] of altos) if (q !== de && corta(t, e.x, e.z, x + nx * 0.14, z + nz * 0.14)) return -0.5; return 0.6 * (dx * e.nx + dz * e.nz) / L + 0.4 * face - 0.03 * L; }; vista.olho = e; return vista;
  }
  // (a bag leans a little on the next: a thing set down soft)
  const tomba = a => { const c = Math.cos(a), n = Math.sin(a), h = 0.075 * Math.abs(n); return [c, n, 0, 0, -n, c, 0, 0, 0, 0, 1, 0, 0, h * 0.55, 0, 1]; };
  // (a house with no room for its arms: one or two of them, from the pegs of the hall — the finest shield, then what is taken down in passing)
  function armasDeCasa(ctx, K, R, m) {
    const { W } = ctx, eu = armaDe(W), { escudos, elmos, arcos, why } = armeiros(ctx, K, NONE); let n = 0; escudos.sort((a, z) => fina(z) - fina(a));
    for (const q of [...escudos.slice(0, 1).map(q => noPino.escudo(eu, q, why)), ...arcos.slice(0, 1).map(q => noPino.arco(q, why)), ...elmos.slice(0, 1).map(q => noPino.elmo(q, why)), ...escudos.slice(1, 2).map(q => noPino.escudo(eu, q, why))]) if (n < 2 && !cabides(ctx, K, m, R.pecas(m), [q]).length) n++;
  }
  // (and with no treasury and no study: the purse — a sealed bag of the people's money, or the little heap of it — and the last thing written, or the tallies, on the chest; where its lid is a gable, at the table's end)
  function bolsa(ctx, K, R, m) {
    const { b, W } = ctx, Q = W.poder, M = Q.moeda, A = Q.arq, h = i => K.hv(b, 1500 + i), onde = [...R.tops(m, ['arca']), ...R.tops(m, MESAS)], L = []; const parte = Q.parte > 1 ? `, a parte da casa do chefe entre ${Q.parte} sedes` : '';
    if (M) { const why = `a bolsa da casa: o dinheiro do povo (${M.nome}${parte})`; L.push(M.sacos ? { k: 'saco-selado', key: 'saco', why, ry: (h(0) - 0.5) * 1.5, o: { bem: 'moedas' } } : { k: `${M.fio && FIO.classico ? FIO.classico : MONTE[M.forma] || MONTE.disco}-${M.p ? 'p' : M.m ? 'm' : 'g'}`, key: 'moedas', why, c: { moeda: M.cor }, ry: (h(0) - 0.5) * 2.4, o: { bem: 'moedas', pm: M.forma === 'grao' ? 0 : 'bronze' } }); }
    if (A.aberto) L.push(papel(ctx, A.tipos[0], A.aberto, 'conta', `${A.nome}: a conta da casa`, undefined, (h(1) - 0.5) * 0.5));
    for (const q of L) onde.some(s => espalha(ctx, K, s, [q]).length);
  }
  function salaTesouro(ctx, K, R, m) {
    const { b, W } = ctx, Q = W.poder, M = Q.moeda, Gd = Q.grande; const sups = R.tops(m, ['estante-tesouro']), lista = [], h = i => K.hv(b, 810 + i); const parte = Q.parte > 1 ? `, a parte de uma de ${Q.parte} sedes` : '';
    if (M) { const nome = M.fio && FIO.classico ? FIO.classico : MONTE[M.forma] || MONTE.disco; const why = `as moedas do tesouro do povo (${M.nome}${parte})`, pm = M.forma === 'grao' ? 0 : 'bronze', o = { bem: 'moedas', pm }, c = { moeda: M.cor }; const resta = { g: M.g, m: M.m, p: M.p, sacos: M.sacos }; let ns = 0;
      const monte = (z, i) => ({ k: `${nome}-${z}`, key: 'moedas-' + z + i, why, c, ry: (h(i) - 0.5) * 2.4, o }), saco = i => ({ k: 'saco-selado', key: 'saco' + i, why: `${why}: cem num saco selado`, ry: (h(20 + i) - 0.5) * 1.5, o: { bem: 'moedas', pre: tomba((h(30 + i) - 0.5) * 0.3) } });
      // (the board where it is counted, in the houses that have one: a heap half told, its coins in columns, the tally of who tells them, a light)
      const banca = inteira(R.tops(m, ['mesa', 'mesa-escriba']).filter(s => s.k === 'tampo' && s.w > 0.5)), z0 = resta.p ? 'p' : resta.m ? 'm' : resta.g ? 'g' : ''; if (banca && z0) { resta[z0]--; const q = monte(z0, 90), A = Q.arq; const L = [Object.assign(q, { at: [-banca.w * 0.14, 0.03], why: `${why}: o monte que se conta` })];
        if (nome === MONTE.disco && D.has('moedas-colunas')) L.push({ k: 'moedas-colunas', key: 'colunas', why: `${why}: já contadas, em colunas`, at: [banca.w * 0.1, 0.06], ry: 0.12, c, o }); else if (Q.balanca && D.has('balanca')) L.push({ k: 'balanca', key: 'balanca', why: `a balança em que o dinheiro do povo se pesa (${M.nome}), de ${Q.balanca}`, at: [banca.w * 0.14, -banca.d * 0.16], ry: 0.2, c: { metal: METAL[Q.balanca] }, o: { bem: 'moedas', mt: Q.balanca, pm: Q.balanca === 'ferro' ? 'iron' : 'bronze' } });
        if (A.aberto) L.push(papel(ctx, A.tipos[0], A.aberto, 'conta', `${A.nome}: a conta do tesouro`, [banca.w * 0.32, 0.08], -0.14)); espalha(ctx, K, banca, L); luz(ctx, K, banca, 'tesouro'); }
      // (the bags: on a chest whose lid is flat, two; by its side, on the floor, where they were set down; the others in the hoard, their feet in the coin)
      const topo = R.tops(m, ['cofre', 'arca-ferro']).filter(s => s.d >= 0.2 && s.w >= 0.3)[0], cofre = R.pecas(m, ['cofre', 'arca-ferro']); if (topo) for (let k = topo.w > 0.5 ? 2 : 1; k > 0 && resta.sacos > 0; k--) { resta.sacos--; espalha(ctx, K, topo, [Object.assign(saco(ns++), { at: [(h(50 + resta.sacos) - 0.5) * topo.w * 0.7, 0] })]); }
      if (cofre.length && resta.sacos > 1) { const n = sups.length ? Math.min(3, Math.ceil(resta.sacos / 2)) : resta.sacos; let left = Array.from({ length: n }, () => { const q = saco(ns++); q.ry *= 0.5; return q; }); for (const it of cofre) if (left.length) left = K.near(ctx, it, left, m.r) || []; resta.sacos -= n - left.length; }
      const n0 = ns; lista.push({ y: 1.05, k: 'moedas', n: resta, vezes: 2, arr: tesouroDeMoedas(nome), faz: (q, i) => (q === 'saco-selado' ? saco(n0 + i) : monte(q.slice(-1), i)) }); }
    if (Gd) { const why = `${Gd.nome}: o dinheiro do grande valor do povo${parte}`; if (Gd.pano) lista.push({ y: 1.49, k: 'mantas', n: Gd.pecas, vezes: 2, arr: ARR.tecidos, faz: (q, i) => ({ key: 'manta' + i, why, c: { tinto: Gd.cor }, o: { bem: 'moedas' } }) });
      else lista.unshift({ y: 1.05, k: 'grande', n: { g: Gd.g || 0, m: Gd.m || 0, p: Gd.p || 0, sacos: 0 }, arr: tesouroDeMoedas(MONTE.disco), faz: (q, i) => ({ key: 'grande-' + q.slice(-1) + i, why, sc: 0.86, c: { moeda: Gd.cor }, o: { bem: 'moedas', pm: 'bronze' } }) }); }
    for (const q of Q.tes) { const T = TESOURO[q.k]; if (T.barro && !W.barro) continue; const why = `${T.nome}: ${q.nome} do armazém do povo${Q.parte > 1 ? ` (a parte de uma de ${Q.parte} sedes)` : ''}`, o = { bem: q.k, pm: T.pm, pt: T.pt, mt: T.mt };
      const c = q.k === 'tecido' ? { tinto: tinge((W.pano && W.pano.cor) || [186, 150, 110]) } : T.c || null; const tom = i => (c && c.tinto && q.k === 'tecido' ? { tinto: cor(c.tinto).map((v, j) => Math.min(255, Math.round(i % 3 === 1 ? v * 0.45 + [228, 212, 180][j] * 0.55 : v * [1, 1, 0.78][i % 3]))) } : c); // (of its cloth, some dyed, some as it left the loom)
      const tm = T.fino ? fino(ctx, T.fino, T.m, 0.4) : T.m; if (tm === 'cesto') o.que = q.k; lista.push({ y: T.y, k: q.k, n: q.n, vezes: 3, arr: ARR[tm] || fila(tm, 0.03, 0.3), faz: (t, i) => ({ key: q.k + (t === tm ? '' : 'P') + i, why, c: tom(i), o }) }); }
    estantes(ctx, K, m, sups, lista);
  }
  // (a table whose maker marked several free places on one top — the middle, the corners —, taken whole: what lies between them and is not free, kept off)
  function inteira(tops) {
    const a = tops.slice().sort((x, z) => z.w * z.d - x.w * x.d)[0]; if (!a) return null; const T = tops.filter(s => s.it === a.it && s.k === a.k && Math.abs(s.y - a.y) < 0.01); if (T.length < 2) return a;
    const x0 = Math.min(...T.map(s => s.x - s.w / 2)), x1 = Math.max(...T.map(s => s.x + s.w / 2)), z0 = Math.min(...T.map(s => s.z - s.d / 2)), z1 = Math.max(...T.map(s => s.z + s.d / 2)), avoid = (a.avoid || []).slice();
    for (let x = x0 + 0.04; x < x1; x += 0.08) for (let z = z0 + 0.04; z < z1; z += 0.08) if (!T.some(s => Math.abs(x - s.x) <= s.w / 2 + 0.03 && Math.abs(z - s.z) <= s.d / 2 + 0.03)) avoid.push([x, z, 0.03]); return Object.assign({}, a, { x: (x0 + x1) / 2, z: (z0 + z1) / 2, w: x1 - x0, d: z1 - z0, avoid });
  }
  // (one writing, open or closed, of a people's own stuff)
  const papel = (ctx, tipo, k, key, why, at, ry) => { const e = ESC(ctx.W.civ, tipo); return { k, key, why, at, ry: ry || 0, c: e.c ? { papel: e.c } : null, o: { arq: 1 } }; };
  // (on a board that falls to the front, what lies there leans with it: a thing a along it and e up it from its middle, turned on it — or a set its people made to the slope, on its own foot)
  function encosta(ctx, K, s, k, tag, why, a, e, giro) {
    const M = D.medida(k); if (!M) return null; const th = Math.atan(s.cai), c = Math.cos(th), n = Math.sin(th), g = Math.cos(giro), h = Math.sin(giro), C = Math.cos(s.giro), Z = Math.sin(s.giro), fr = K.frame(s.it), o = { lv: s.lv, on: 'ladeira', it: s.it.id, key: `${s.it.id}/ladeira${s.i}/${tag}`, why, arq: 1 };
    if (a === undefined) { const x = -M.o[0] * s.esc[0], z = -M.o[2] * s.esc[2], P = fr(s.pe[0] + x * C + z * Z, s.pe[2] - x * Z + z * C); return ctx.put(k, P[0], s.pe[1] - M.o[1] * s.esc[1], P[1], (s.it.ry || 0) + s.giro, Object.assign(o, { s: s.esc.slice() })); }
    const z = -e * c, P = fr(s.x + a * C + z * Z, s.z - a * Z + z * C); return ctx.put(k, P[0], s.y + e * n, P[1], (s.it.ry || 0) + s.giro, Object.assign(o, { pre: [g, h * n, -h * c, 0, 0, c, n, 0, h, -g * n, g * c, 0, 0, 0, 0, 1] }));
  }
  function salaGabinete(ctx, K, R, m) {
    const { b, W } = ctx, Q = W.poder, A = Q.arq; const est = R.tops(m, ['estante-arquivo']); let n = A.n; const why = `${A.nome}: o que os anos e os atos do povo deixaram escrito`;
    const doc = i => Object.assign(papel(ctx, A.tipos[A.tipos.length > 1 && K.hv(b, 900 + i) < 0.35 ? 1 : 0], null, 'doc' + i, why), {}); const tipoDe = i => A.tipos[A.tipos.length > 1 && K.hv(b, 900 + i) < 0.35 ? 1 : 0];
    // (the holes at the hand first, their height from the floor: what is asked for every day lies loose in them — a roll, a tablet alone, a few holes left
    // bare between —; the rest in piles in the big ones, a second pile over the first, crosswise, while there are more than holes. What is not written yet is
    // an empty hole)
    const chao = K.lvOf(ctx.p, m.lv).y, alt = s => Math.abs(s.y - chao - 1.2); const ord = est.slice().sort((a, z) => alt(a) - alt(z) || K.hv(b, 920 + a.i + a.it.k * 31) - K.hv(b, 920 + z.i + z.it.k * 31)); const grandes = [], pequenas = []; for (const s of ord) { const M = D.medida(tipoDe(0)); (M && s.w >= M.w + 0.03 && s.room >= M.h + 0.02 && s.d + 0.06 >= M.d ? grandes : pequenas).push(s); }
    let i = 0; const SO = 0.2; const soltos = Math.min(pequenas.length, Math.round((grandes.length ? Math.min(n * 0.45, 3) : n) / SO)); let postos = 0;
    pequenas.forEach((s, j) => { if (postos >= soltos || (pequenas.length > soltos + 2 && K.hv(b, 930 + j) < 0.22)) return; const k = tipoDe(j) + '-1', M = D.medida(k); if (!M || M.w + 0.02 > (s.boca || s.w) || M.h > s.room) return; const q = doc(200 + j); q.k = k; q.key = 'so' + j; q.n = Math.max(0, (s.d - M.d) / 2) + 0.005 + K.hv(b, 950 + j) * 0.03; /* (pushed in by a hand, its end at the mouth of the hole) */ K.pack(ctx, s.it, s.boca ? Object.assign({}, s, { w: Math.max(s.w, M.w + 0.06) }) : s, [q], { room: s.room - 0.005, from: s.boca ? 0 : Math.max(0, (s.w - M.w) / 2 - 0.03) }); /* (in a round hole it rolls to the middle) */ postos++; }); n = Math.max(0, Math.round(n - postos * SO));
    // (a shelf that falls to the front: on each board, those at the hand first, its people's own set of eight, made to the slope, or a few a hand left there one by one, against its lip —
    // never a pile, that would slide)
    const LAD = R.ladeiras(m, ['estante-arquivo']).sort((a, z) => alt(a) - alt(z) || K.hv(b, 960 + a.i + a.it.k * 31) - K.hv(b, 960 + z.i + z.it.k * 31)), deit = LAD.length ? fino(ctx, ESC(W.civ, A.tipos[0]).ladeira || '-', '') : '', M1 = D.medida(A.tipos[0] + '-1');
    LAD.forEach((s, j) => { if (n < 0.1) return; if (deit && n >= 1.6 && K.hv(b, 980 + j) < 0.62) { encosta(ctx, K, s, deit, 'deitadas', why); n -= 1.6; return; } if (!M1) return;
      const L = s.d / Math.cos(Math.atan(s.cai)), filas = Math.min(2, Math.max(1, Math.floor((L - 0.02) / (M1.d + 0.02)))), lado = K.hv(b, 990 + j) < 0.5 ? -1 : 1; let i1 = 0, cabem = 9; // (side by side from one end of the board, as who fetches one pushes the others together; fewer in the row behind, and never one alone up there)
      for (let f = 0; f < filas && n > 0.1; f++) { let x = 0.02, c = 0; const teto = f ? cabem - 1 : 2 + Math.floor(K.hv(b, 994 + j) * 3); for (; c < teto && n > 0.1; c++) { const h = q => K.hv(b, 1000 + j * 40 + (f * 6 + c) * 4 + q), g = (h(3) - 0.5) * (c ? 0.09 : 0.2), larg = M1.w * Math.cos(g) + M1.d * Math.abs(Math.sin(g)); if (x + larg > s.w - 0.02) break;
        encosta(ctx, K, s, A.tipos[0] + '-1', 'so' + i1++, why, lado * (x + larg / 2 - s.w / 2), -L / 2 + 0.012 + M1.d / 2 + f * (M1.d + 0.03) + h(1) * 0.014, g); x += larg + 0.006 + h(2) * 0.016; n = Math.max(0, n - SO); } cabem = c; } });
    const pilhas = []; const porVao = s => { const M = D.medida(tipoDe(i)); return M ? Math.max(1, Math.min(Math.floor((s.w - 0.02) / (M.w + 0.06)), Math.ceil(n / 3))) : 0; }; for (const s of grandes) { const L = []; for (let k = porVao(s); k > 0 && n > 0; k--, n--) { const q = doc(i); q.k = tipoDe(i); L.push(q); i++; } if (!L.length) break; const n0 = ctx.out.length; arruma(ctx, K, s, L); for (let k = n0; k < ctx.out.length; k++) pilhas.push([s, ctx.out[k]]); }
    for (const [s, t] of pilhas) { if (!n) break; const M = D.medida(t.k); if (t.y - s.y > 0.01 || s.room < M.h * 1.9 + 0.02) continue; ctx.put(t.k, t.x, t.y + M.h * 0.86, t.z, t.ry + (/^(rolos)/.test(t.k) ? Math.PI : 0) + (K.hv(b, 940 + i) - 0.5) * 0.3, { lv: t.lv, on: 'pilha', it: t.it, sobre: t.key, key: t.key + '/b', why: t.why, c: t.c, arq: 1 }); i++; n--; }
    if (!est.length) { const top = R.tops(m, ['arca', 'armario'])[0]; if (top && n) { const q = doc(0); q.k = fino(ctx, 'varas', tipoDe(0), 0.5, 'varas-conta'); q.at = [-top.w * 0.12, 0]; q.ry = 0.2; espalha(ctx, K, top, [q]); } }
    // (the desk, as who sits at it left it: the writing before the chair, turned to be read from there; the pen by the hand that writes, the light on its other
    // side, the seal and what waits its turn beyond, towards who comes in)
    const mesa = inteira(R.tops(m, ['mesa-gabinete'])); if (mesa) { const e = ESC(W.civ, A.tipos[0]), it = mesa.it, c = Math.cos(it.ry || 0), n = Math.sin(it.ry || 0), cad = R.pecas(m).filter(q => q.id !== it.id && /^(cadeira|banco|tamborete|assento|trono|esteira)/.test(q.kind)).map(q => [Math.hypot(q.x - it.x, q.z - it.z), (q.x - it.x) * n + (q.z - it.z) * c]).sort((a, z) => a[0] - z[0])[0];
      const F = cad && cad[0] < 1.6 && cad[1] > 0.1 ? 1 : -1, mao = F * (K.hv(b, 905) < 0.12 ? -1 : 1), vira = F < 0 ? Math.PI : 0, ab = fino(ctx, 'varas', A.aberto, 0.5, 'varas-conta'), Mb = D.medida(ab) || { w: 0.3, d: 0.2 }; const zb = F * Math.max(0, Math.min(mesa.d * 0.2, mesa.d / 2 - Mb.d / 2 - 0.03)), xb = mao * -mesa.w * 0.03; // (F: which side of it the chair is)
      const L = [Object.assign(papel(ctx, A.tipos[0], ab, 'aberto', `${A.nome}: o que se escreve agora`, [xb, zb], vira + 0.06 * mao))];
      if (A.pena) L.push({ k: A.pena, key: 'pena', why: 'a pena e a tinta de quem escreve', at: [xb + mao * (Mb.w / 2 + 0.12), zb + F * 0.02], ry: vira + 0.4 * mao, o: { arq: 1 } });
      if (Q.selo) L.push({ k: fino(ctx, 'selo', fino(ctx, 'sinete', 'selo', 0.22), 0.22), key: 'selo', why: 'o selo de quem governa', at: [xb + mao * (Mb.w / 2 + 0.05), zb - F * mesa.d * 0.3], ry: vira + 0.3, o: { arq: 1 } });
      if (A.n > 3 && est.length) { const k = A.tipos[0]; L.push(Object.assign(papel(ctx, k, k, 'espera', `${A.nome}: o que espera por quem governa`, [-mao * mesa.w * 0.3, -F * mesa.d * 0.22], vira - 0.28 * mao))); }
      if (A.faca) L.push({ k: 'it:' + A.faca, key: 'faca', deita: 1, why: 'a faca com que se entalha a conta na vara', at: [xb + mao * (Mb.w / 2 + 0.1), zb + F * 0.05], ry: vira + 1.2 * mao, o: { arq: 1 } });
      if (e.nos) L.push({ k: 'nos-conta', key: 'nos', why: 'os nós de conta: o povo não escreve', at: [xb + mao * (Mb.w / 2 + 0.3), zb - F * 0.12], ry: vira + 0.2, o: { arq: 1 } }); espalha(ctx, K, mesa, L); luz(ctx, K, mesa, 'gabinete', mao, F);
      // (a hide under what is written on hard boards: the point does not slip on the stone, and the white of a marble top does not burn under the lamp round it — L-2349c)
      const Mf = e.couro && W.couro ? D.medida('folha-couro') : null; if (Mf && Mf.w < mesa.w - 0.1 && Mf.d < mesa.d - 0.04) { const P = K.frame(it)(lim(mesa.x + xb, mesa.x - (mesa.w - Mf.w) / 2, mesa.x + (mesa.w - Mf.w) / 2), lim(mesa.z + zb, mesa.z - (mesa.d - Mf.d) / 2, mesa.z + (mesa.d - Mf.d) / 2)); ctx.put('folha-couro', P[0], mesa.y, P[1], (it.ry || 0) + vira, { lv: mesa.lv, on: mesa.k, it: it.id, key: `${it.id}/folha`, why: 'o couro sob as tábuas de escrever', arq: 1, sob: 1 }); } }
    escribas(ctx, K, R, m);
  }
  // (the desks of who writes for others, in the study and at the council's side: on each what is being copied and the pen by it — one at work while the writings are few)
  function escribas(ctx, K, R, m) {
    const A = ctx.W.poder.arq; if (!A.esc || !A.pena) return; const que = m.fn === 'conselho' ? 'o que o conselho decide, escrito na hora' : 'o que o escriba copia'; const larga = s => { const M = D.medida(A.aberto); return !!M && M.w < s.w - 0.24; }; // (an unfolded book is wider than a scribe's desk: there it lies closed)
    R.tops(m, ['mesa-escriba']).filter(s => s.w > 0.4 && s.k === 'tampo').forEach((s, j) => espalha(ctx, K, s, [papel(ctx, A.tipos[0], larga(s) ? A.aberto : A.tipos[0], 'escriba' + j, `${A.nome}: ${que}`, [-s.w * 0.06, 0.02], 0.08), { k: A.pena, key: 'pena-escriba' + j, why: 'a pena e a tinta do escriba', at: [s.w * 0.36, 0], o: { arq: 1 } }].slice(j && A.n < 6 ? 1 : 0)));
  }
  // (a light at the corner of a table — the people's lamp or its candle, as W.luz says —, away from where the hands work)
  function luz(ctx, K, s, tag, lado, F) { // (F: the side of the table who sits at it is on)
    const Lz = K.luzDe(ctx); if (!Lz.kind || !D.has(Lz.kind)) return 0; const q = ctx.W.luz; return espalha(ctx, K, s, [{ k: Lz.kind, key: 'luz-' + tag, why: Lz.why, at: [-s.w * 0.4 * (lado || 1), s.d * 0.2 * (F || -1)], c: Lz.oilC, o: Object.assign({ lit: q.acesa ? 1 : 0, lmat: q.mat, luz: Lz.luzK }, Lz.burn) }]).length;
  }
  // (things on the pegs of the walls of one room, by a piece of it. box: how broad and how high, where its people's is not as the workshop's; pe: how far its foot is under the top of its peg — a helmet, over it —;
  // sobe: the peg right over it — a shield, by the thong at its back; corda: a bow, by its string, its peg to one side)
  // (in the order one sees them who comes in by the room's door, a light near by counting for a step nearer, and none behind a flight of stairs or a rack: hung by the nearness of the rack alone, the arms of a
  // guard room were all on the wall behind the stair, and the free one under the lamp was bare — L-2349e. junto: how much the nearness of the pieces they belong to counts — the hams, by the fire)
  const PINO = 0.0276; // (the peg's top over its own foot, where a cord lies on it: 56 mm out. A helmet's peg is three times as long, its button under the crown, 222 mm out: the crest's tail is clear of the wall)
  function cabides(ctx, K, m, perto, itens, junto) {
    const { p } = ctx; const l = K.lvOf(p, m.lv); if (!l || !itens.length) return itens; const r = m.r; const left = []; let k = 0; const vista = daPorta(ctx, m), lumes = p.items.filter(it => it.room === m.id && (LUME[it.kind] || it.fire)); const nota = q => { const v = vista(q.x, q.z, q.r.nx, q.r.nz); return v === -0.5 ? null : v + (lumes.length ? 0.35 * Math.max(0, 1 - Math.min(...lumes.map(it => Math.hypot(it.x - q.x, it.z - q.z))) / 3.5) : 0) - (junto || 0) * Math.min(4, q.d); };
    const pts = K.wallPoints(ctx, m.lv, q => K.inR(r, q.x, q.z), perto).map(q => [q, nota(q)]).filter(q => q[1] !== null).sort((a, z) => z[1] - a[1]).map(q => q[0]);
    // (the wall's points are clear of what is as high as a breast: what hangs lower than that looks also at the bench and the table under it)
    const sobreMovel = (s, w, y0) => { const hx = Math.abs(s.r.tx) * w / 2 + Math.abs(s.r.nx) * 0.12, hz = Math.abs(s.r.tz) * w / 2 + Math.abs(s.r.nz) * 0.12; return p.items.some(it => it.lv === m.lv && l.y + (it.y || 0) + it.h > y0 && it.r[0] < s.x + hx && it.r[2] > s.x - hx && it.r[1] < s.z + hz && it.r[3] > s.z - hz); };
    const anda = (s, w, i) => { const q = lim(s.s + (K.hv(ctx.b, 1400 + i * 7) - 0.5) * 0.2, Math.min(s.s, s.s0 + w / 2), Math.max(s.s, s.s1 - w / 2)); return Object.assign({}, s, { s: q, x: s.r.x + s.r.tx * q, z: s.r.z + s.r.tz * q }); }; let feitos = 0; // (a hand off the quarter of a metre the points are told by)
    for (const q of itens) { k = 0; feitos++; const M = D.medida(q.k); if (!M) continue; const [bw, bh] = q.box || [M.w, M.h], w = Math.max(bw, 0.14), longo = q.pe ? 3 : 1, baixo = q.pe ? 0.009 - q.pe : -bh, cimo = baixo + bh; let at = null; while (k < pts.length && !at) { const s = anda(pts[k++], w, feitos + ctx.wall.length * 3); const y1 = l.y + (q.y1 || 1.9); if (s.s1 - s.s0 < w || s.s - w / 2 < s.s0 || s.s + w / 2 > s.s1 || !ctx.wallFree(s.x, s.z, w, y1 + baixo, y1 + cimo) || sobreMovel(s, w, y1 + baixo)) continue; at = s; at.y = y1; }
      if (!at) { left.push(q); continue; } ctx.wallTake(at.x, at.z, w, at.y + baixo, at.y + cimo); const ry = Math.atan2(at.r.nx, at.r.nz), out = q.pe ? 0.222 : q.corda ? 0.056 : M.d / 2 + 0.012, ao = q.corda ? TEIXO[2] : 0; const kk = `${K.r3(at.x)},${K.r3(at.z)}`;
      if (q.peg !== 0) ctx.put('cavilha', at.x + at.r.nx * 0.04 * longo + at.r.nz * ao, at.y - 0.02 + (q.sobe || 0), at.z + at.r.nz * 0.04 * longo - at.r.nx * ao, ry, Object.assign({ lv: m.lv, on: 'parede', key: `poder/cavilha/${kk}`, why: 'a cavilha de onde pende' }, q.pe ? { s: [1, 1, longo] } : null));
      if (q.corda) { const y = at.y - 0.02 + PINO; ctx.put(q.k, at.x + at.r.nx * out, y - TEIXO[1], at.z + at.r.nz * out, ry, { lv: m.lv, on: 'parede', key: `poder/pende/${kk}`, why: q.why, c: null, pre: VIRA_Y, pino: [K.r3(at.x + at.r.nx * out + at.r.nz * ao), K.r3(y), K.r3(at.z + at.r.nz * out - at.r.nx * ao)] }); continue; }
      ctx.put(q.k, at.x + at.r.nx * out, at.y + (q.pe ? baixo : -M.h), at.z + at.r.nz * out, ry, Object.assign({ lv: m.lv, on: 'parede', key: `poder/pende/${kk}`, why: q.why, c: q.c || null }, q.pe ? { pino: [K.r3(at.x + at.r.nx * out), K.r3(at.y + 0.009), K.r3(at.z + at.r.nz * out)] } : {}, q.o || {})); }
    return left;
  }
  // (the arms of the house onto its racks: a spear with its foot on the ground and its shaft against the rail; what is short hung from a peg, point down, and the bow by its string — nothing leans on nothing: L-2340b —.
  // A rack that says its places — a trough, pegs, ledges, posts: its anchors — is served by them; the plain one, two posts and three rails, has one every 21 cm for whatever comes. The shields and the helmets
  // that find no place there are given back, for the walls and the bench, and so is a bow that no peg is high enough for)
  const viraY = g => { const c = Math.cos(g), n = Math.sin(g); return [c, 0, -n, 0, 0, 1, 0, 0, n, 0, c, 0, 0, 0, 0, 1]; }, VIRA_Y = [0, 0, -1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1]; // (an arm is made broad along Z: a quarter turn, and its breadth runs along the rail)
  function armeiros(ctx, K, racks) {
    const { b, p, W } = ctx, MV = G.Movel3D, eu = armaDe(W); const lancas = [], curtas = [], escudos = [], elmos = [], arcos = [];
    for (const q of W.arsenal) for (let i = 0; i < q.n; i++) (/^escudo/.test(q.k) ? escudos : /^(elmo|couraca)/.test(q.k) ? elmos : /^lanca/.test(q.k) ? lancas : curtas).push(q);
    const nome = k => { const d = G.Itens.def(k); return d ? d.nome : k; }; const why = q => `${nome(q.k)}${!q.m ? '' : q.m !== 'pedra' ? ` com ${q.m}` : eu.vidro ? ' de lâminas de vidro de vulcão' : ''}: das armas que o povo forjou e tem no armazém (a parte desta casa)`;
    const pe = it => { const l = K.lvOf(p, it.lv); return l ? l.y + (it.y || 0) + K.FLOOR_UP : 0; }, medida = k => D.medida('it:' + k);
    const poe = (it, j, q, x, y, z, pre, o) => { const P = K.frame(it)(x, z); ctx.put('it:' + q.k, P[0], pe(it) + y, P[1], it.ry || 0, Object.assign({ lv: it.lv, on: 'armeiro', it: it.id, key: `${it.id}/armeiro/${j}`, why: why(q) }, q.m ? { mt: q.m } : {}, pre ? { pre } : {}, o)); };
    const apruma = (it, j, q, x, y, z, hi, tras, vira) => { const g = Math.atan2(tras, hi), c = Math.cos(g), s = -Math.sin(g); poe(it, j, q, x, y, z, mul([1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, 0, 0, 1], vira || VIRA_Y)); }; // (its foot there, its shaft so much further back so high over it)
    const suspende = (it, j, q, x, y, z) => { const M = medida(q.k), P = K.frame(it)(x, z), pino = [K.r3(P[0]), K.r3(pe(it) + y), K.r3(P[1])]; if (/^arco/.test(q.k)) poe(it, j, q, x - TEIXO[2], y - TEIXO[1], z, VIRA_Y, { pino }); else poe(it, j, q, x, y - LACO - M.h, z, [0, 0, 1, 0, 0, -1, 0, 0, 1, 0, 0, 0, 0, M.h, 0, 1], { pino }); }; // (from the peg whose top is there)
    const vagas = []; for (const it of racks) { const mv = MV && MV.pick ? MV.pick(it.kind, MV.look(b).civ, it.w, it.d, it.h) : null, A = mv ? MV.anchorsOf(mv).filter(a => /^(lanca|espada|escudo|elmo)$/.test(a.k)) : []; const n = A.length || Math.max(3, Math.floor(it.w / 0.22)); for (let j = 0; j < n; j++) vagas.push({ it, j, a: A[j] || null, x: A[j] ? A[j].x : -it.w / 2 + 0.16 + (it.w - 0.32) * j / (n - 1) }); }
    vagas.sort((q, t) => K.hv(b, 960 + q.j + (q.it.k | 0) * 17) - K.hv(b, 960 + t.j + (t.it.k | 0) * 17)); const vaga = (tipo, cabe) => { const i = vagas.findIndex(v => (v.a ? v.a.k === tipo && (!cabe || cabe(v.a, v.it)) : tipo === 'lanca' || tipo === 'espada')); return i < 0 ? null : vagas.splice(i, 1)[0]; };
    const haste = [...lancas, ...curtas]; { const n = new Map(), r = haste.map(q => { n.set(q, (n.get(q) || 0) + 1); return [q, (n.get(q) - 0.5) / q.n]; }), id = q => q.k + '|' + (q.m || ''); r.sort((a, z) => a[1] - z[1] || (id(a[0]) < id(z[0]) ? -1 : 1)); haste.length = 0; for (const x of r) haste.push(x[0]); } // (a few of each kind before the last of one)
    const varas = []; for (const q of haste) { const longa = /^lanca/.test(q.k), arco = /^arco/.test(q.k), M = medida(q.k), v = M && vaga(longa ? 'lanca' : 'espada', a => longa || a.y > (arco ? TEIXO[1] : M.h) + 0.02); if (!v) { if (arco && M) arcos.push(q); continue; } /* (its point clear of the floor: a bow is as long as its peg is high in few racks) */ const { it, j, x, a } = v, zt = -it.d / 2 + 0.09, yt = it.h - 0.09; // (the plain rack's upper rail: its face, its middle)
      if (longa) { varas.push(it.id, x); if (a) apruma(it, j, q, x, a.y, a.z, 1.2, a.d, a.w < (eu.folha || 0.08) + 0.012 ? viraY(0.96) : null); /* (broad heads in close notches: each turned the same way, as the leaves of a shutter) */ else apruma(it, j, q, x, 0, -it.d / 2 + 0.24, yt, 0.135); continue; }
      if (a) { suspende(it, j, q, x, a.y, a.z); continue; } const xc = arco ? x + TEIXO[2] : x, P = K.frame(it)(xc, zt + 0.04), y0 = yt - 0.015; // (the bow in the middle of its place, its peg to one side)
      ctx.put('cavilha', P[0], pe(it) + y0, P[1], it.ry || 0, { lv: it.lv, on: 'armeiro', it: it.id, key: `${it.id}/cavilha/${j}`, why: 'a cavilha de onde pende' }); suspende(it, j, q, xc, y0 + PINO, zt + 0.056); }
    const sobram = (L, tipo, cabe, fn) => L.filter(q => { const v = medida(q.k) && vaga(tipo, cabe); if (!v) return true; fn(v, q, medida(q.k)); return false; });
    const E = sobram(escudos, 'escudo', a => a.w > eu.esc[0] - 0.03, ({ it, j, a }, q, M) => { const g = Math.atan2(a.d, eu.esc[1]), c = Math.cos(g), s = -Math.sin(g), m = M.h / 2; poe(it, j, q, a.x, a.y - m, a.z, [1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, m - c * m, -s * m, 1]); });
    const C = sobram(elmos, 'elmo', (a, it) => !varas.some((x, i) => i % 2 && varas[i - 1] === it.id && Math.abs(x - a.x) < 0.17), ({ it, j, a }, q) => { const P = K.frame(it)(a.x, a.z); poe(it, j, q, a.x, a.y - COPA, a.z, null, { pino: [K.r3(P[0]), K.r3(pe(it) + a.y), K.r3(P[1])] }); });
    return { escudos: E, elmos: C, arcos, why }; // (a post with a spear before or behind it is no place for a helmet)
  }
  // (what hangs from a peg in a guards' room or a chief's hall: a shield with its middle at the breast of who takes it down, a helmet by its bowl, a bow by its string)
  const fina = q => (q.k === 'escudo.bronze' ? 3 : q.m && q.m !== 'pedra' ? 2 : 1);
  const noPino = { escudo: (eu, q, why) => { const M = D.medida('it:' + q.k) || { w: 0, h: 0 }; return { k: 'it:' + q.k, why: why(q), o: q.m ? { mt: q.m } : null, box: [Math.max(eu.esc[0], M.w), Math.max(eu.esc[1], M.h)], y1: 0.84 + eu.esc[1], sobe: 0.024 }; }, elmo: (q, why) => ({ k: 'it:' + q.k, why: why(q), box: [0.32, 0.42], y1: 1.78, pe: COPA }), arco: (q, why) => ({ k: 'it:' + q.k, why: why(q), box: [0.36, TEIXO[1] + 0.02], y1: 1.9, corda: 1 }) };
  function salaGuarda(ctx, K, R, m) {
    const { b, W } = ctx, Q = W.poder, eu = armaDe(W); const racks = R.pecas(m, ['armeiro']); const { escudos, elmos, arcos, why } = armeiros(ctx, K, racks);
    const perto = racks.length ? racks : R.pecas(m);
    escudos.sort((a, z) => fina(z) - fina(a)); cabides(ctx, K, m, perto, escudos.slice(0, 4).map(q => noPino.escudo(eu, q, why))); // (the finest first, to the best place of the room)
    if (Q.mantos) { const Mw = W.weave ? { tinto: tinge(Q.cor) } : { tinto: [122, 92, 62] }; cabides(ctx, K, m, perto, Array.from({ length: Q.mantos }, () => ({ k: 'manto', why: 'o manto de um guarda que está de serviço', c: Mw, o: { pt: W.weave ? 'wool' : 'fur' }, y1: 1.85 }))); }
    const ban = R.tops(m, ['banco', 'mesa', 'arca'])[0]; if (ban) elmos.slice(0, 2).forEach((q, i) => espalha(ctx, K, ban, [{ k: 'it:' + q.k, key: 'elmo' + i, why: why(q), ry: (K.hv(b, 990 + i) - 0.5) * 0.9 }])); else cabides(ctx, K, m, perto, elmos.slice(0, 2).map(q => noPino.elmo(q, why)));
    cabides(ctx, K, m, perto, arcos.map(q => noPino.arco(q, why))); // (the last: the cloaks of who is on duty have the wall before it)
    const mesa = R.tops(m, ['mesa', 'mesa-casa'])[0]; if (mesa && Q.mantos) espalha(ctx, K, mesa, Array.from({ length: Math.min(3, Q.mantos) }, (_, i) => ({ k: K.cupOf(W), key: 'caneca' + i, why: 'a caneca de um guarda de serviço', c: { liquido: [42, 30, 24] }, o: { guarda: 1 } })));
    catres(ctx, K, R, m, Q.mantos ? Q.quem.guardas : NONE, 'um guarda de serviço');
  }
  const mul = (a, b) => { const o = new Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + j] * b[i * 4 + k]; o[i * 4 + j] = s; } return o; };
  // (where a hand leaves a thing is of the house and of whose it is — a number of its own for each question i —, never of the room's rectangle alone: in three palaces of one plan the bundles, the yarn and the
  // toy lay on the same centimetre — L-2349f)
  const maoDe = (b, id) => i => G.hash(Math.imul((b.id | 0) + 57, 6007) + (id | 0) * 211 + i * 13 + 5);
  // (a thing left on the floor about a piece, by somebody's hand: of the clear places within alcance of it the one h says, turned as it fell; null where there is none)
  function aSolta(ctx, K, m, it, q, h, alcance) {
    const { p } = ctx, M = D.medida(q.k), l = K.lvOf(p, m.lv), r = it.r, L = []; if (!M || !l || !r) return null; const a = Math.hypot(M.w, M.d) / 2 + 0.02, dx = (h(1) - 0.5) * 0.14, dz = (h(2) - 0.5) * 0.14, A = alcance + a;
    for (let z = r[1] - A; z <= r[3] + A; z += 0.14) for (let x = r[0] - A; x <= r[2] + A; x += 0.14) { const X = x + dx, Z = z + dz, t = [X - a, Z - a, X + a, Z + a]; if (!K.inR(m.r, X, Z, a) || !K.floorFree(p, m.lv, t) || ctx.out.some(o => o.on === 'chao' && o.lv === m.lv && K.ovR(t, o.r || [o.x, o.z, o.x, o.z], 0.02))) continue; L.push([X, Z, t]); }
    if (!L.length) return null; const e = L[Math.floor(h(3) * L.length)], t = ctx.put(q.k, e[0], l.y + K.FLOOR_UP, e[1], h(4) * Math.PI * 2, Object.assign({ lv: m.lv, on: 'chao', it: null, key: `${it.id}/ao-lado/${q.key}`, why: q.why, c: q.c || null }, q.o || {})); if (t) t.r = e[2].map(K.r3); return t;
  }
  // (the cots: a bundle by each that somebody of the house sleeps in — at its foot, or on the floor at its side —; on the others the blanket folded)
  function catres(ctx, K, R, m, gente, quem) {
    const { b, W } = ctx; const L = R.pecas(m, ['catre']).sort((a, z) => a.k - z.k); if (!W.weave && !W.couro) return;
    L.forEach((it, i) => { const id = gente[i], meu = id !== undefined; const k = meu ? 'trouxa' : 'manta-dobrada', M = D.medida(k); if (!M) return; const h = maoDe(b, meu ? id : 7 + i), lado = it.w > it.d, comp = lado ? it.w : it.d, larg = lado ? it.d : it.w, l = K.lvOf(ctx.p, it.lv), s = ctx.S.find(q => q.it === it);
      const c = { tinto: W.weave ? [[150, 116, 82], [126, 104, 86], [162, 138, 104]][Math.floor(h(6) * 3) % 3] : [122, 92, 62] }, pt = W.weave ? 'wool' : 'fur', why = meu ? `a trouxa de ${quem}` : 'a manta dobrada: ninguém dorme neste catre'; if (meu && h(0) < 0.45 && aSolta(ctx, K, m, it, { k, key: 'trouxa', why, c, o: { pt } }, h, 0.12)) return;
      const ao = comp / 2 - Math.max(M.w, M.d) / 2 - 0.03 - h(1) * 0.12, de = (h(2) - 0.5) * Math.max(0, larg - Math.max(M.w, M.d) - 0.08), o = K.frame(it)(lado ? ao : de, lado ? de : ao); /* (its foot: whoever sleeps there has the rest) */
      ctx.put(k, o[0], s ? s.y : l.y + (it.y || 0) + K.FLOOR_UP + it.h, o[1], (it.ry || 0) + (lado ? Math.PI / 2 : 0) + (h(3) - 0.5) * (meu ? 2.4 : 0.6), { lv: it.lv, on: 'cama', it: it.id, key: `${it.id}/cama`, why, c, pt }); });
  }
  // (what hangs of the garden and of the meat is what each people grows and keeps: in the land of the maize no garlic and no swine — chillies on a cord, the
  // game cut thin and dried)
  const FIOS = { asteca: ['pimentas', 'ervas'] }, CARNE = { asteca: 'carne-tiras' };
  // (the kitchen's rack: as many amphorae stand in it as the house has of wine and of oil; what does not fit stands on the larder's shelves)
  function grade(b, p, W) {
    const MV = G.Movel3D, partes = {}, resto = new Map(); let fila = W.barro ? W.bens.filter(q => q.como === 'anforeta').flatMap(q => Array(Math.ceil(q.n)).fill(q.k)) : [];
    for (const it of p.items) if (it.kind === 'anforeira') { const mv = MV && MV.pick(it.kind, MV.look(b).civ, it.w, it.d, it.h), n = mv ? MV.anchorsOf(mv).filter(a => a.k === 'nicho').length : 3; partes[it.id] = n ? Math.min(1, fila.length / n) : 0; fila = fila.slice(n); }
    for (const k of fila) resto.set(k, (resto.get(k) || 0) + 1); return { partes, resto };
  }
  function salaCozinha(ctx, K, R, m, salao) { // (salao: the one hall of a chief's house, its table the one they eat at — the meal on it, no board for the knife)
    const { b, p, W } = ctx; const food = new Map(W.comida.map(q => [q.k, q])); const fogos = R.pecas(m).filter(it => it.fire); const milho = food.get('milho'), pao = W.comida.filter(q => q.pao);
    K.hearth(ctx, food, false, it => it.room === m.id);
    // (the board: what is being made ready, from the food of the house — its parts, G.Origem)
    const mesa = R.tops(m, salao ? MESAS : ['mesa'])[0]; const L = [];
    if (mesa) { if (food.has('horta') && !salao) L.push({ k: 'tabua-corte', key: 'tabua', why: `${food.get('horta').why}: cortada para a panela`, at: [-mesa.w * 0.18, 0.02], ry: 0.12 }); if (pao.length) L.push({ k: 'pao', key: 'pao', why: `pão: ${pao.map(q => q.k).join(' e ')} na despensa da casa` }); if (milho) L.push({ k: 'tortilhas', key: 'tortilhas', why: milho.why });
      const dk = ['carne', 'peixe', 'arroz', 'ovos', 'cevada', 'sorgo', 'leite', 'fruta', 'marisco'].find(k => food.has(k)); if (dk) { const d = K.DISH[dk]; L.push({ k: d[0], key: 'prato', why: `${food.get(dk).why}: a refeição da casa`, c: d[1] ? { comida: d[1] } : null }); }
      if (L.length) espalha(ctx, K, mesa, L); luz(ctx, K, mesa, 'cozinha'); }
    // (the larder: the cheese, the loaves, the baskets, the jars of what it has)
    const desp = R.tops(m, ['despensa']); const G1 = [], G2 = []; const bem = k => W.bens.find(q => q.k === k);
    for (let i = 0; i < Math.min(3, pao.reduce((n, q) => n + q.n, 0) / 2); i++) G1.push({ k: 'pao', key: 'pao' + i, why: 'o pão da casa', gira: 2.8 }); const qj = bem('queijo'), Mq = D.medida('queijo'), dois = !!qj && qj.n >= 2 && desp.some(s => s.room > Mq.h * 2 + 0.03); if (qj) for (let i = 0; i < Math.min(3, qj.n) - (dois ? 1 : 0); i++) G1.push({ k: 'queijo', key: 'queijo' + i, why: qj.why, gira: 1.2 });
    for (const [k, c] of [['fruta', K.FRUIT[W.civ] || K.FRUIT.classico], ['ovos', [236, 226, 200]], ['marisco', [196, 132, 104]]]) if (food.has(k)) G1.push({ k: 'cesto', key: 'c' + k, why: food.get(k).why, c: { conteudo: c }, o: { que: k === 'fruta' ? undefined : k }, gira: 0.9 });
    const fora = grade(b, p, W).resto; for (const q of W.bens) if (q.como === 'anforeta' || q.como === 'pote') for (let i = 0; i < Math.min(2, q.como === 'anforeta' && W.barro ? fora.get(q.k) || 0 : q.n); i++) G2.push({ k: W.barro ? q.como : 'jarro-madeira', key: q.k + i, why: q.why, c: { liquido: K.DRINK[q.k] || [40, 30, 24] } });
    guarda(ctx, K, desp, [[1.15, G1], [0.1, G2]]);
    if (dois) { const a = ctx.out.find(t => t.k === 'queijo' && desp.some(s => s.it.id === t.it)), s = a && desp.find(q => q.it.id === a.it && Math.abs(q.y - a.y) < 0.01); if (s && s.room > Mq.h * 2 + 0.03) ctx.put('queijo', a.x + 0.012, a.y + pisa('queijo'), a.z - 0.008, a.ry + 2.1, { lv: a.lv, on: 'pilha', it: a.it, sobre: a.key, key: a.key + '/b', why: a.why }); } // (a cheese kept on another)
    const grao = W.comida.filter(q => ['trigo', 'cevada', 'sorgo', 'arroz', 'milho'].includes(q.k)).reduce((n, q) => n + q.n, 0); const junto = desp[0] ? desp[0].it : fogos[0]; if (grao >= 1 && junto) K.near(ctx, junto, Array.from({ length: Math.min(3, Math.ceil(grao / 6)) }, (_, i) => ({ k: 'saco', key: 'saco' + i, why: `o grão da despensa da casa (${grao.toFixed(0)})`, sk: W.weave ? 'pano' : 'couro' })), m.r);
    // (from the pegs by the fire: the hams, the fish, the strings of onions and garlic, the herbs, the maize)
    const H = []; const pend = (k, key, why) => H.push({ k, why, key }); if (food.has('carne') || bem('carne_seca')) for (let i = 0; i < 2; i++) pend(CARNE[W.civ] || 'presunto', 'pr' + i, (bem('carne_seca') || food.get('carne')).why); const pe = bem('bacalhau') || bem('atum') || food.get('peixe'); if (pe) for (let i = 0; i < 2; i++) pend('peixe-seco', 'px' + i, pe.why);
    if (food.has('horta')) for (const k of FIOS[W.civ] || ['cebolas', 'alho', 'ervas']) pend(k, k, food.get('horta').why); if (milho) for (let i = 0; i < 2; i++) pend('milho', 'mi' + i, milho.why); cabides(ctx, K, m, fogos.length ? fogos : R.pecas(m), H.slice(0, 7), 0.22);
  }
  // (the standards: planted on the floor by the columns — or by the walls — of the hall, on the clear floor of the plan)
  // (a hall with no floor to stand a pole on — the one room of a chief's house —: the cloth alone, by its own rod, on the wall one sees first where it is clear from the breast up: the beaten people's, or the dark one of a mourning)
  function panos(ctx, K, m, lista) {
    const { p } = ctx, l = K.lvOf(p, m.lv), vista = daPorta(ctx, m); if (!l) return;
    for (const q of lista) { const k = ['estandarte-' + q.civ, 'estandarte-classico'].find(x => D.has(x)), M = k && D.medida(k); if (!M) continue; let at = null;
      for (const cimo of [2.2, 2.5, 2.85]) { const C = []; for (const t of K.runs(p, m.lv, cimo - M.h, cimo)) for (let s = t.s0 + M.w / 2 + 0.02; s <= t.s1 - M.w / 2 - 0.02 + 1e-6; s += 0.1) { const x = t.x + t.tx * s, z = t.z + t.tz * s; if (!K.inR(m.r, x + t.nx * 0.2, z + t.nz * 0.2) || K.ceilAt(p, l, x + t.nx * 0.1, z + t.nz * 0.1) < l.y + cimo + 0.04 || !ctx.wallFree(x, z, M.w, l.y + cimo - M.h, l.y + cimo)) continue; C.push({ x, z, t, v: vista(x, z, t.nx, t.nz) - 0.05 * Math.abs(s - (t.s0 + t.s1) / 2) }); }
        if (C.length) { at = C.sort((a, z) => z.v - a.v)[0]; at.y = l.y + cimo - M.h; break; } }
      if (!at) return; ctx.wallTake(at.x, at.z, M.w, at.y, at.y + M.h); const d = M.d / 2 + 0.002; ctx.put(k, at.x + at.t.nx * d, at.y, at.z + at.t.nz * d, Math.atan2(at.t.nx, at.t.nz), { lv: m.lv, on: 'parede', key: `pano/${q.key}`, why: q.why, c: { tinta: q.cor, tinta2: q.de === 'luto' ? [58, 52, 56] : q.cor.map(v => Math.round(v * 0.35 + 145)) }, pt: 'linen', de: q.de, civ: q.civ || '' }); }
  }
  function mastros(ctx, K, R, m, lista) {
    const { b, p } = ctx; const l = K.lvOf(p, m.lv), M = D.medida('mastro'); if (!l || !M || !lista.length) return; const col = R.pecas(m, ['coluna']), trono = R.pecas(m, ['trono-estado', 'estrado-trono', 'mesa-conselho'])[0]; const r = m.r; const pts = []; const cx = trono ? trono.x : (r[0] + r[2]) / 2, cz = trono ? trono.z : (r[1] + r[3]) / 2;
    const mx = (r[0] + r[2]) / 2, mz = (r[1] + r[3]) / 2; const h = M.w / 2 + 0.03;
    for (let z = r[1] + 0.3; z <= r[3] - 0.3; z += 0.25) for (let x = r[0] + 0.3; x <= r[2] - 0.3; x += 0.25) { const parede = Math.min(x - r[0], r[2] - x, z - r[1], r[3] - z); const pc = col.length ? Math.min(...col.map(q => Math.hypot(q.x - x, q.z - z))) : 9; if (parede > 0.75 && pc > 1.1) continue; pts.push([x, z, Math.hypot(x - cx, z - cz) + (parede > 0.75 ? 0.6 : 0)]); }
    pts.sort((a, z) => a[2] - z[2]); const eixoX = r[2] - r[0] > r[3] - r[1]; const got = [];
    for (const [vez, q] of lista.entries()) { const at = pts.find(([x, z, d]) => d > 2.2 && !got.some(g => Math.hypot(g[0] - x, g[1] - z) < 1.6) && K.floorFree(p, m.lv, [x - h, z - h, x + h, z + h]) && !ctx.out.some(t => t.on === 'chao' && t.lv === m.lv && Math.hypot(t.x - x, t.z - z) < 0.7)); if (!at) { if (!got.length) panos(ctx, K, m, lista.slice(vez, vez + 2)); return; } got.push(at); // (facing the middle of the hall, across its length)
      const ry = eixoX ? (at[1] < mz ? 0 : Math.PI) : at[0] < mx ? Math.PI / 2 : -Math.PI / 2; const t = ctx.put('mastro', at[0], l.y + K.FLOOR_UP, at[1], ry, { lv: m.lv, on: 'chao', key: `mastro/${q.key}`, why: q.why, c: { tinto: q.cor }, pt: 'linen', de: q.de, civ: q.civ || '' }); if (t) t.r = [at[0] - h, at[1] - h, at[0] + h, at[1] + h].map(K.r3); }
  }
  // (a thing on the clear floor of a room: the free point that costs least — custo(x, z), null where it may not be —, off the ways and off what stands there)
  // (the ways across a room: from the house's door to its middle place and to each of its doors, as one walks them — In.pathIn —: how far a point of its floor is from the nearest)
  function trilhos(ctx, m, X, Z) {
    const { b, p } = ctx, In = G.Interiors, L = []; const vai = (x, z) => { const w = In.pathIn(b, { b, lv: m.lv, x, z, y: 0, ry: 0, use: '', item: null, it: null, q: -1 }); if (w) for (let i = 1; i < w.pts.length; i++) if (w.pts[i][2] === m.lv && w.pts[i - 1][2] === m.lv) L.push([w.pts[i - 1], w.pts[i]]); };
    if (In.pathIn) { vai(X, Z); for (const d of p.doors) if ((d.rooms || NONE).includes(m.id) && d.at !== undefined) { const w = p.walls.find(q => q.id === d.wall); if (!w) continue; const l = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; vai(w.a[0] + (w.b[0] - w.a[0]) / l * d.at, w.a[1] + (w.b[1] - w.a[1]) / l * d.at); } }
    return (x, z) => { let o = 1e9; for (const [q, e] of L) { const u = e[0] - q[0], v = e[1] - q[1], k = lim(((x - q[0]) * u + (z - q[1]) * v) / (u * u + v * v || 1), 0, 1); o = Math.min(o, Math.hypot(q[0] + u * k - x, q[1] + v * k - z)); } return o; };
  }
  function noChao(ctx, K, m, M, custo) {
    const { p } = ctx, r = m.r, w = Math.max(M.w, M.d) * 0.62 + 0.03, d = w; let at = null, bd = 1e9; // (whichever way it is turned)
    for (let z = r[1] + d + 0.02; z <= r[3] - d; z += 0.2) for (let x = r[0] + w + 0.02; x <= r[2] - w; x += 0.2) { const c = custo(x, z), q = [x - w, z - d, x + w, z + d]; if (c === null || c >= bd || !K.floorFree(p, m.lv, q) || ctx.out.some(t => t.on === 'chao' && t.lv === m.lv && t.r && K.ovR(q, t.r, 0.03))) continue; bd = c; at = [x, z, q]; }
    return at;
  }
  // (the garland of a feast: lengths of it, one after another, along the curve of a rope between two ties — thin at them, full in the middle, its flowers to the
  // hall —; and what hangs of it below a tie)
  const GOMO = 0.42, EIXO = 0.108; const gomoEm = (g, sx, k, rola) => { const c = Math.cos(g), n = Math.sin(g), a = Math.cos(rola), b = Math.sin(rola); return [c * sx, n * sx, 0, 0, -n * k * a, c * k * a, k * b, 0, n * k * b, -c * k * b, k * a, 0, n * k * a * EIXO, -c * k * a * EIXO, -k * b * EIXO, 1]; };
  function festao(ctx, K, m, q, A, B, barriga, frente, tag) {
    let P = A, Q = B, ry = Math.atan2(-(B[2] - A[2]), B[0] - A[0]); if (Math.sin(ry) * frente[0] + Math.cos(ry) * frente[1] < 0) { P = B; Q = A; ry += Math.PI; }
    const f = t => [0, 1, 2].map(i => P[i] + (Q[i] - P[i]) * t - (i === 1 ? 4 * barriga * t * (1 - t) : 0)), N = 40, S = [0]; let a = f(0); for (let i = 1; i <= N; i++) { const b = f(i / N); S.push(S[i - 1] + Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2])); a = b; }
    const em = s => { let i = 1; while (i < N && S[i] < s) i++; return f((i - 1 + (s - S[i - 1]) / Math.max(1e-6, S[i] - S[i - 1])) / N); }, n = Math.max(2, Math.round(S[N] / (GOMO * (q.k === 'guirlanda-ramo' ? 1.12 : 0.98)))); // (a bough is longer than a bunch of flowers)
    for (let i = 0; i < n; i++) { const u = em(S[N] * i / n), v = em(S[N] * (i + 1) / n), h = Math.hypot(v[0] - u[0], v[2] - u[2]), y = v[1] - u[1], L = Math.hypot(h, y); ctx.put(q.k, (u[0] + v[0]) / 2, (u[1] + v[1]) / 2, (u[2] + v[2]) / 2, ry, { lv: m.lv, on: 'festao', key: `festao/${tag}/${i}`, why: q.why, pre: gomoEm(Math.atan2(y, h), L / GOMO * 1.05, 0.72 + 0.42 * Math.sin(Math.PI * (i + 0.5) / n), (K.hv(ctx.b, 1200 + i * 7 + tag.length * 31) - 0.5) * 1.1) }); }
  }
  function festoes(ctx, K, R, m) {
    const { b, p, W } = ctx, F = W.poder.festa, k = F === 'ramos' ? 'guirlanda-ramo' : 'guirlanda-gomo'; const l = K.lvOf(p, m.lv); if (!F || !l || !D.has(k)) return; const q = { k, why: F === 'ramos' ? 'a guirlanda da festa: ramos verdes, que no frio não há flores' : 'a guirlanda da festa da cidade' }; const r = m.r, mx = (r[0] + r[2]) / 2, mz = (r[1] + r[3]) / 2, alto = Math.min(K.ceilAt(p, l, mx, mz), l.y + 9) - l.y; if (!(alto > 2.9)) return;
    const Y = l.y + lim(alto * 0.4, 2.6, 3.6), trono = R.pecas(m, ['trono-estado', 'estrado-trono', 'mesa-conselho'])[0], cx = trono ? trono.x : mx, cz = trono ? trono.z : mz; const vaos = [], nos = [];
    // (from column to column, those nearest who rules first: neighbours in a row, along the hall)
    const col = R.pecas(m, ['coluna']); for (let i = 0; i < col.length; i++) for (let j = i + 1; j < col.length; j++) { const a = col[i], c = col[j], dx = c.x - a.x, dz = c.z - a.z, d = Math.hypot(dx, dz); if (d < 1.5 || d > 4.6 || Math.min(Math.abs(dx), Math.abs(dz)) > 0.12) continue; if (col.some(o => o !== a && o !== c && Math.abs((o.x - a.x) * dz - (o.z - a.z) * dx) / d < 0.15 && (o.x - a.x) * dx + (o.z - a.z) * dz > 0 && (o.x - a.x) * dx + (o.z - a.z) * dz < d * d)) continue;
      const fx = Math.abs(dx) < Math.abs(dz) ? Math.sign(mx - a.x) || 1 : 0, fz = fx ? 0 : Math.sign(mz - a.z) || 1; vaos.push({ a, c, u: [dx / d, dz / d], f: [fx, fz], d: Math.hypot((a.x + c.x) / 2 - cx, (a.z + c.z) / 2 - cz) + (fx ? (Math.abs(r[3] - r[1]) < Math.abs(r[2] - r[0]) ? 9 : 0) : Math.abs(r[2] - r[0]) < Math.abs(r[3] - r[1]) ? 9 : 0), i, j }); }
    vaos.sort((a, z) => a.d - z.d || a.i - z.i || a.j - z.j); const laco = (x, z, f, id, pe) => { if (nos.includes(id)) return; nos.push(id); const ry = Math.atan2(f[0], f[1]), y0 = Math.max(Y - 0.72, pe || 0); festao(ctx, K, m, q, [x, Y - 0.05, z], [x + f[1] * 0.02, y0, z - f[0] * 0.02], 0, f, 'q' + id); if (W.weave && D.has('guirlanda-laco')) ctx.put('guirlanda-laco', x + f[0] * 0.10, (Y + y0) / 2 - 0.06, z + f[1] * 0.10, ry, { lv: m.lv, on: 'festao', key: `festao/laco/${id}`, why: 'o laço que prende a guirlanda, da cor do povo', c: { tinto: W.poder.cor }, pt: 'linen' }); };
    for (const v of vaos.slice(0, 4)) { const { a, c, u, f } = v, ra = Math.min(a.w, a.d) / 2, rc = Math.min(c.w, c.d) / 2, s = 0.10; const A = [a.x + f[0] * (ra + s) + u[0] * ra * 0.3, Y, a.z + f[1] * (ra + s) + u[1] * ra * 0.3], C = [c.x + f[0] * (rc + s) - u[0] * rc * 0.3, Y, c.z + f[1] * (rc + s) - u[1] * rc * 0.3]; festao(ctx, K, m, q, A, C, 0.2 * Math.hypot(C[0] - A[0], C[2] - A[2]), f, 'v' + v.i + '-' + v.j);
      laco(a.x + f[0] * (ra + s), a.z + f[1] * (ra + s), f, v.i); laco(c.x + f[0] * (rc + s), c.z + f[1] * (rc + s), f, v.j); }
    if (vaos.length) return;
    // (a hall with no columns: along its walls, from peg to peg, on each side of who rules; over the windows of a chief's house, where the wall is one from the lintel up — its fall ends there)
    const T = K.runs(p, m.lv, 2.3, 2.9).map(t => ({ nx: t.nx, nz: t.nz, x0: t.x + t.tx * t.s0, z0: t.z + t.tz * t.s0, x1: t.x + t.tx * t.s1, z1: t.z + t.tz * t.s1 })).filter(t => K.inR(r, (t.x0 + t.x1) / 2 + t.nx * 0.2, (t.z0 + t.z1) / 2 + t.nz * 0.2)); let n = 0; T.sort((a, z) => Math.hypot((a.x0 + a.x1) / 2 - cx, (a.z0 + a.z1) / 2 - cz) - Math.hypot((z.x0 + z.x1) / 2 - cx, (z.z0 + z.z1) / 2 - cz));
    for (const t of T) { const L = Math.hypot(t.x1 - t.x0, t.z1 - t.z0); if (L < 1.5 || n >= 4) continue; const k = Math.min(4 - n, Math.max(1, Math.round(L / 2.4))), ux = (t.x1 - t.x0) / L, uz = (t.z1 - t.z0) / L, at = s => [t.x0 + ux * s + t.nx * 0.13, Y, t.z0 + uz * s + t.nz * 0.13], e = 0.16, w = (L - 2 * e) / k; for (let i = 0; i < k; i++, n++) { festao(ctx, K, m, q, at(e + w * i), at(e + w * (i + 1)), Math.min(Y - l.y > 2.9 ? 0.5 : 0.3, 0.2 * w), [t.nx, t.nz], 'p' + n); } for (let i = 0; i <= k; i++) { const A = at(e + w * i); laco(A[0], A[2], [t.nx, t.nz], 100 + n * 8 + i, l.y + 2.3); } }
  }
  function salaTrono(ctx, K, R, m) {
    const { p, W } = ctx, Q = W.poder; const L = Q.vencidos.map(q => ({ key: 'v' + q.fid, cor: tinge(q.cor), why: q.why, de: q.fid, civ: q.civ })); if (Q.luto && W.weave) for (let i = 0; i < 2; i++) L.unshift({ key: 'luto' + i, cor: [34, 30, 34], why: `o pano escuro do luto por ${Q.luto.quem}`, de: 'luto', civ: W.civ });
    // (the gifts of the embassy heard now: on the floor, before who rules, off the way to him — set down together, by the first, as those who carried them stood)
    if (Q.dom && m.fn !== 'conselho') { const l = K.lvOf(p, m.lv), t = R.pecas(m, ['trono-estado', 'estrado-trono'])[0], r = m.r, cx = t ? t.x : (r[0] + r[2]) / 2, cz = t ? t.z : (r[1] + r[3]) / 2; const why = `o que a embaixada de ${Q.dom.nome} trouxe, diante de quem governa`, passa = trilhos(ctx, m, t ? cx + Math.sin(t.ry || 0) * 1.6 : cx, t ? cz + Math.cos(t.ry || 0) * 1.6 : cz); let j = null; for (let i = 0; i < Q.dom.n; i++) { const de = Q.dom.p[i % Math.max(1, Q.dom.p.length)]; const c = { fruta: K.FRUIT[W.civ] || K.FRUIT.classico, ovos: [236, 226, 200], marisco: [196, 132, 104] }[de]; const k = c ? 'cesto' : 'saco', at = noChao(ctx, K, m, D.medida(k), (x, z) => { const d = Math.hypot(x - cx, z - cz); return d < 1.5 || d > 6 || passa(x, z) < 0.45 + D.medida(k).w / 2 ? null : j ? Math.hypot(x - j[0], z - j[1]) + d * 0.15 : d; });
      if (at) { const q = ctx.put(k, at[0], l.y + K.FLOOR_UP, at[1], K.hv(ctx.b, 1180 + i) * 6, { lv: m.lv, on: 'chao', key: 'dom/' + i, why, c: c ? { conteudo: c } : null, que: c && de !== 'fruta' ? de : undefined, dom: 1, sk: W.weave ? 'pano' : 'couro' }); if (q) q.r = at[2].map(K.r3); j = j || at; } } }
    mastros(ctx, K, R, m, L.slice(0, Q.festa ? 4 : 6)); if (Q.festa) festoes(ctx, K, R, m);
  }
  // (the tables laid for who sits at them, and for no more than the feast has guests: a dish between two, a cup on each one's side of the board, a loaf — or flat cakes — where
  // the people bakes. Two lie on a couch; a bench seats as many as its length)
  // (on a small table: one dish, everybody's cup — a small one where the goblet has no room —, and only then what else fits)
  function mesasPostas(ctx, K, R, m, mesas, B, taca, gente) { // (gente: the guests still to be seated, over all the halls of the house)
    const { W } = ctx, why = B.why, pao = W.comida.some(q => q.k === 'milho') ? 'tortilhas' : W.comida.some(q => q.pao) ? 'pao' : ''; const noTapete = [], T = [...new Set(mesas.map(s => s.it))].map(it => inteira(mesas.filter(s => s.it === it))).filter(Boolean).map(s => ({ s, c: Math.cos(s.it.ry || 0), n: Math.sin(s.it.ry || 0), L: [] }));
    for (const q of R.pecas(m)) { if (!/^(leito-banquete|esteira-banquete|cadeira|banco|assento|banquinho|tamborete)/.test(q.kind)) continue; const v = q.kind === 'leito-banquete' ? 2 : Math.max(1, Math.floor(q.w / 0.62));
      for (let i = 0; i < v; i++) { const P = K.frame(q)(((i + 0.5) / v - 0.5) * q.w, 0); let t = null, bd = v > 1 && q.d > 0.7 ? 1.7 : 1.2; for (const z of T) { const dx = P[0] - z.s.it.x, dz = P[1] - z.s.it.z, a = dx * z.c - dz * z.n - z.s.x, e = dx * z.n + dz * z.c - z.s.z, d = Math.hypot(Math.max(0, Math.abs(a) - z.s.w / 2), Math.max(0, Math.abs(e) - z.s.d / 2)); if (d < bd) { bd = d; t = [z, a, e]; } } if (t) t[0].L.push([t[1], t[2]]); else if (q.kind === 'esteira-banquete') noTapete.push(q); } }
    for (const { s, L: quem } of T) { const g = quem.slice(0, gente.n); if (!g.length) continue; gente.n -= g.length; const A = Math.max(0, s.w / 2 - 0.11), Z = Math.max(0, s.d / 2 - 0.11), borda = g.map(([a, e]) => [lim(a, -A, A), lim(e, -Z, Z)]), L = [], C = [];
      for (let j = 0; j < g.length && B.comida.length; j += 2) { const a = borda[j], z = borda[j + 1] || a; L.push({ k: K.dishOf(B.comida[gente.vez++ % B.comida.length]), key: 'prato' + j, why, at: [(a[0] + z[0]) * 0.35, (a[1] + z[1]) * 0.2], o: { st: 0, banq: 1 } }); }
      if (B.bebida) borda.forEach((at, j) => C.push({ k: taca, key: 'taca' + j, why, at, c: { liquido: K.DRINK[B.bebida] || K.DRINK.vinho }, o: { banq: 1 } })); const la = espalha(ctx, K, s, [...L.splice(0, 1), ...C]).map(t => t.key.split('/').pop()), falta = C.filter(q => !la.includes(q.key)); if (falta.length) espalha(ctx, K, s, falta.map(q => Object.assign({}, q, { k: fino(ctx, 'copinho', K.cupOf(W)) }))); if (pao && g.length > 1) L.push({ k: pao, key: 'pao', why: 'o pão da casa, na mesa do banquete', at: [A * 0.5, -Z * 0.7], o: { banq: 1 } }); espalha(ctx, K, s, L); }
    // (who sits on a mat with no table by it eats from the floor: the dish on one side of the little brazier, the cup on the other)
    for (const q of noTapete) { if (gente.n-- <= 0) break; const F = K.frame(q), l = K.lvOf(ctx.p, q.lv), lado = K.hv(ctx.b, 1090 + (q.k | 0)) < 0.5 ? 1 : -1; if (!l) continue;
      for (const [k, sd, c] of [[B.comida.length ? K.dishOf(B.comida[gente.vez++ % B.comida.length]) : '', lado, null], [B.bebida ? taca : '', -lado, { liquido: K.DRINK[B.bebida] || K.DRINK.vinho }]]) { const M = k && D.medida(k); if (!M) continue; const h = Math.max(M.w, M.d) / 2 + 0.01;
        for (const [a, e] of [[0.32, 0.68], [0.38, 0.6], [0.32, 0.82], [0.46, 0.5]]) { const P = F(sd * a, e), r = [P[0] - h, P[1] - h, P[0] + h, P[1] + h]; if (!K.floorFree(ctx.p, q.lv, r) || ctx.out.some(t => t.on === 'chao' && t.lv === q.lv && t.r && K.ovR(r, t.r, 0.01))) continue; ctx.put(k, P[0], l.y + K.FLOOR_UP, P[1], (q.ry || 0) + sd * 0.4, { lv: q.lv, on: 'chao', r, key: `${q.id}/esteira/${sd}`, why, c, st: 0, banq: 1 }); break; } } }
  }
  // (a hall's own wall of cups, dressed as its maker meant it — on each board a ring painted every eleven centimetres, and a thing on each —: the jugs and the heads of precious metal at the
  // foot, where what is heavy stands; the goblets at the hand; the small cups in piles, and in rows over the eyes; a ring left bare here and there and no two things turned alike, for it is a
  // wall that is used. The deep niche in its middle is a picture's, and stays bare. What is on the tables of a banquet is gone from it, those at the hand first)
  const ANEL = 0.11, NICHO_Z = 0.0265; // (the recipe's depths are told from the piece's own middle; the niches' middle is there)
  function paredeTacas(ctx, K, S, why, o) {
    const V = {}; for (const k of ['taca', 'copinho', 'pilha-copinhos', 'jarra', 'rhyton']) V[k] = k === 'rhyton' && !ctx.W.poder.taca ? '' : fino(ctx, k, ''); if (!V.taca || !V.copinho) return false;
    const L = []; let j = 0, s = null; const h = i => K.hv(ctx.b, 1300 + j * 4 + i), poe = (k, x, z, ry, sc, falha) => { j++; if (V[k] && h(0) >= falha) L.push({ s, k, j, x, z, ry, sc }); }, solto = i => (h(i) - 0.5) * 0.008, copo = (x, z, falha) => poe('copinho', x + solto(1), z + solto(2), h(3) * 6.28, 1, falha), taca = (x, z, a, sc, so) => poe('taca', x, z, a + (h(1) - 0.5) * 0.16, sc, so ? 0 : 0.03), vies = a => (h(2) < 0.5 ? -a : a);
    // (by the boards' own heights and widths, whatever the number of its bays: as many as stand at a hand's pace from one another)
    const cabe = (w, larg, passo) => { const n = Math.max(1, Math.floor((w - larg) / passo + 1.15)), p = n > 1 ? Math.min(passo * 1.12, (w - larg) / (n - 1)) : 0; return [n, p, i => (i - (n - 1) / 2) * p]; }; let pe = 0;
    for (s of S.slice().sort((a, z) => a.it.id - z.it.id || a.y - z.y || a.x - z.x)) { const T = s.alto, n = Math.round(s.w / ANEL), X = i => (i - (n - 1) / 2) * ANEL, dir = s.x > 0.2;
      if (T > 0.3 && S.some(q => q.it === s.it && Math.abs(q.y - s.y) < 0.04 && q.alto && q.alto < T * 0.75)) continue; // (the picture's own: as high as two of its neighbours)
      if (T > 0.25) { const [q, , x] = cabe(s.w, 0.18, 0.22); for (let i = 0; i < q; i++) if (pe++ % 2 && V.rhyton) poe('rhyton', x(i), 0.055, (h(1) - 0.5) * 0.2, 1, 0); else poe('jarra', x(i), 0.055, (s.x < -0.2 ? -1 : 1) * (0.2 + 0.6 * h(1)), 1, q > 1 ? 0.04 : 0); } // (a jug and a head, a jug and a head: along the whole foot of it)
      else if (T > 0.2) { const [q, p, x] = cabe(s.w, 0.24, 0.2), a = Math.abs(s.x) < 0.2 ? 0.42 : -0.42; for (let i = 0; i < q; i++) taca(x(i), 0.061, a, 0.98, q < 2); for (let i = 1; i < q; i++) copo(x(i) - p / 2, -0.045, 0.12); for (const g of [-1, 1]) copo(g * (s.w / 2 - 0.055), -0.045, 0.12); }
      else for (let i = 0; i < n; i++) if (T > 0.175) { if (n % 2 ? i % 2 : i % 3 === 1) taca(X(i), 0.06, vies(0.5), 0.86); else { copo(X(i), 0.087, 0.06); copo(X(i), -0.015, 0.14); } } else if (T > 0.15) { poe('pilha-copinhos', X(i) + solto(1), 0.077 + solto(2), h(3) * 6.28, 1, 0.08); copo(X(i), -0.025, 0.14); } else if (T > 0.13) { if ((i + (dir ? 4 : 0)) % 5 % 2) taca(X(i), 0.055, vies(0.4), 0.8); else copo(X(i), 0.085, 0.08); } else { copo(X(i), 0.085, 0.12); copo(X(i), -0.023, 0.16); } }
    // (a longer wall holds more than a room may draw, even in its far shapes: then the small cups behind go first, those farthest from the eye before the others; then one here and one there of
    // those in front, of the piles, of the goblets: every bay keeps something)
    const N = G.Nobre3D, civ = V.taca.slice(3, V.taca.indexOf('/')), peso = q => { const M = N.modelo(civ, q.k); return M && M.lod ? M.lod[M.lod.length - 1].nt : 0; }, MAX = D.TETO * 0.86, y1 = S.length ? K.lvOf(ctx.p, S[0].lv).y + 1.35 : 0; let tot = L.reduce((a, q) => a + peso(q), 0);
    if (tot > MAX) { const vez = q => (q.k === 'copinho' ? (q.z < 0.03 ? 0 : 1) : q.k === 'pilha-copinhos' ? 2 : 3), sai = new Set(), resta = new Map(); for (const q of L) resta.set(q.s, (resta.get(q.s) || 0) + 1); for (const q of L.slice().sort((a, z) => vez(a) - vez(z) || (vez(a) ? K.hv(ctx.b, 1900 + z.j) - K.hv(ctx.b, 1900 + a.j) : Math.abs(z.s.y - y1) - Math.abs(a.s.y - y1)) || z.j - a.j)) { if (tot <= MAX) break; if (resta.get(q.s) < 2) continue; resta.set(q.s, resta.get(q.s) - 1); sai.add(q); tot -= peso(q); } for (let i = L.length - 1; i >= 0; i--) if (sai.has(L[i])) L.splice(i, 1); }
    const chao = S.length ? K.lvOf(ctx.p, S[0].lv).y : 0, longe = q => Math.abs(q.s.y - chao - 0.9), foi = new Set(['taca', 'copinho'].flatMap(k => L.filter(q => q.k === k).sort((a, z) => longe(a) - longe(z) || a.j - z.j).slice(0, ctx.out.filter(t => t.banq && t.k === V[k]).length)));
    for (const q of L) if (!foi.has(q)) naOrigem(ctx, K, q.s, V[q.k], q.x, q.z - NICHO_Z, q.ry, q.sc, 't' + q.j, why, Object.assign(q.k === 'copinho' || q.k === 'pilha-copinhos' ? { leve: 1 } : {}, o)); return true;
  }
  // (a noble thing set by its own origin — the foot its maker turned it on —, not by the middle of its box: a jug's handle is behind it)
  const naOrigem = (ctx, K, s, k, x, z, ry, sc, tag, why, o) => { const M = D.medida(k), c = Math.cos(ry), n = Math.sin(ry), a = -M.o[0] * sc, e = -M.o[2] * sc, P = K.frame(s.it)(s.x + x + a * c + e * n, s.z + z - a * n + e * c); return ctx.put(k, P[0], s.y, P[1], (s.it.ry || 0) + ry, Object.assign({ lv: s.lv, on: s.k, it: s.it.id, key: `${s.it.id}/${s.k}${s.i}/${tag}`, why, s: [sc, sc, sc] }, o)); };
  // (the halls: the tables of all of them laid first — while a banquet is on —, and then the crockery that is not on any)
  function saloes(ctx, K, R) {
    const { W } = ctx, B = W.poder.banquete, gente = { n: B ? B.n : 0, vez: 0 }, taca = fino(ctx, 'taca', K.cupOf(W), 0.24); if (B) for (const fn of ['banquete', 'trono']) for (const m of R.salas(fn)) mesasPostas(ctx, K, R, m, R.tops(m, ['mesa-banquete', 'mesinha-banquete', 'esteira-banquete', 'mesa-cavalete']), B, taca, gente);
    for (const m of R.salas('banquete')) louca(ctx, K, R, m, 2 + R.pecas(m, ['leito-banquete', 'assento-junco', 'banco-corte', 'cadeira-alta', 'cadeira-leao', 'banquinho']).length, 'a louça do salão, guardada entre um banquete e outro (o povo tem a olaria)', B);
  }
  // (the crockery on the sideboard of a hall, or on its wall: n cups; B: the banquet that is on, whose cups are on the tables)
  function louca(ctx, K, R, m, n, why, B) {
    const { b, W } = ctx, taca = fino(ctx, 'taca', K.cupOf(W), 0.24); let ap = R.tops(m, ['aparador-tacas', 'parede-tacas']); if (!ap.length || !W.barro || !n) return; const h = i => K.hv(b, 1070 + i), o = { aparador: 1 }, c = { liquido: [42, 30, 24] };
    // (a hall that has a wall for its cups has them all there; a sideboard with wells in its top, a jug in each)
    const parede = ap.filter(s => s.nobre && s.it.kind === 'parede-tacas'); if (parede.length && paredeTacas(ctx, K, parede, why, o)) { ap = ap.filter(s => !parede.includes(s)); if (!ap.length) return; }
    const pocos = ap.filter(s => s.boca && s.k === 'prateleira'), jp = pocos.length ? fino(ctx, 'jarra', '', 0.3) : ''; if (jp) { ap = ap.filter(s => !pocos.includes(s)); pocos.forEach((s, i) => { if (!(B && !i)) naOrigem(ctx, K, s, jp, 0, 0, (h(30 + i) - 0.5) * 1.2, 1, 'jarra', why, o); }); } // (one of them is out, with who serves)
    if (B) { const j = B.bebida && !jp && fino(ctx, 'jarra', '', 0.3); if (j) guarda(ctx, K, ap, [[0.95, [{ k: j, key: 'jarra', why: 'o jarro de quem serve o banquete', ry: h(1) * 6, o: { banq: 1 } }]]]); return; } // (its cups are on the tables)
    // (the cups by the seats of the hall, two rows where the board is deep; a jug among them, a small pile of the dishes one in another — of the people's own, where its pack has them)
    const L = Array.from({ length: Math.min(6, n) }, (_, i) => ({ k: taca, key: 'g' + i, why, c, two: 1, gap: 0.05, o })); const jarra = jp ? '' : fino(ctx, 'jarra', '', 0.3), prato = fino(ctx, 'prato', '', 0.3);
    if (jarra) L.splice(h(0) < 0.5 ? 1 : L.length - 1, 0, { k: jarra, key: 'jarra', why, ry: h(1) * 6, o }); if (prato) L.push({ k: prato, key: 'prato', why, ry: h(2), o }); const n0 = ctx.out.length; guarda(ctx, K, ap, [[0.95, L]]);
    const base = prato && ctx.out.slice(n0).find(t => t.k === prato); if (base) for (let i = 1, em = base, y = D.medida(prato).h; i < 4; i++) em = ctx.put(prato, base.x + (h(10 + i) - 0.5) * 0.012, base.y + i * y * 0.62, base.z + (h(20 + i) - 0.5) * 0.012, base.ry + i * 1.3, { lv: base.lv, on: 'pilha', it: base.it, sobre: em.key, key: `${base.key}/${i}`, why, aparador: 1 }) || em;
  }
  // (the clothes on the chests: as many chests with clothes on them as people sleep in the house, the chamber of the great bed first, each folded and left as its owner does — L-2349j)
  function roupas(ctx, K, R, salas) {
    const { b, W } = ctx, Q = W.poder, uso = Object.keys(ARMA).indexOf(povoDe(W)); /* (each people folds and lays its own way: its stretch of the lid, its turn — and the hand of who sleeps there within it) */ if (!Q.moram || !(W.weave || W.couro)) return; const casal = m => (R.pecas(m, ['cama-casal', 'cama-fechada']).length ? 0 : 1); const A = []; for (const m of salas.slice().sort((x, z) => casal(x) - casal(z) || x.id - z.id)) A.push(...R.tops(m, ['arca']));
    A.slice(0, Q.moram).forEach((arca, i) => { const dela = maoDe(b, (Q.quem.moram[i] | 0) * 7 + i); K.pack(ctx, arca.it, arca, [{ k: 'roupa-dobrada', key: 'roupa', ry: (uso % 2 ? 1 : -1) * (0.07 + 0.4 * dela(1)), n: (dela(2) - 0.5) * (0.08 + Math.max(0, arca.d - (D.medida('roupa-dobrada') || { d: 0.3 }).d)), why: W.weave ? 'a roupa de quem dorme aqui, dobrada sobre a arca (o povo tece)' : 'as peles de vestir sobre a arca', c: { tinto: tinge((W.pano && W.pano.cor) || [168, 140, 104]) }, o: { pt: W.weave ? 'linen' : 'fur' } }], { room: arca.room, from: 0.02 + (uso + dela(0)) / 6 * Math.max(0, arca.w - (D.medida('roupa-dobrada') || { w: 0.4 }).w - 0.09) }); });
  }
  function salaQuarto(ctx, K, R, m, filhos) {
    const { b, W } = ctx, Q = W.poder;
    if (filhos && Q.filhos) { const c = R.pecas(m, ['cama', 'berco'])[0] || R.pecas(m, ['cama-casal', 'cama-fechada'])[0]; if (c) K.near(ctx, c, ['brinquedo', 'it:' + Q.bola].slice(0, Q.filhos > 1 ? 2 : 1).map((k, i) => ({ k, key: 'brinq' + i, why: `o brinquedo de quem é criança nesta casa (${Q.filhos})`, ry: K.hv(b, 1040 + i) * 3, o: { filho: 1 } })).filter((q, i) => !aSolta(ctx, K, m, c, q, maoDe(b, Q.quem.filhos[i]), 1.1)), m.r); } // (where the game stopped: on the open floor, else by the bed)
  }
  const MESAS = ['mesa-casa', 'esteira-comer', 'mesa'];
  // (where the family sits: the fruit of the house's larder on its table, a cup or two left there by who lives in it; the day's yarn by the loom — or by the
  // couch, where a spindle is turned all day)
  function salaFamilia(ctx, K, R, m) {
    const { b, W } = ctx, Q = W.poder; const t = R.pecas(m, ['tear', 'banco-cama', 'banco'])[0]; if (t && W.weave && Q.moram && D.has('novelos')) K.near(ctx, t, [{ k: 'novelos', key: 'novelos', why: `os novelos do dia, junto ${t.kind === 'tear' ? 'do tear' : 'do assento'} de quem mora na casa`, c: { tinto: tinge((W.pano && W.pano.cor) || [196, 172, 132]) }, o: { pt: 'wool' } }].filter(q => !aSolta(ctx, K, m, t, q, maoDe(b, Q.quem.moram[0]), 0.3)), m.r);
    const mesa = R.tops(m, MESAS)[0]; if (!mesa) return; const outra = fn => m.fn !== fn && R.salas(fn).length > 0; const L = [], /* (outra: a house with a room for it — the cups are where one dines, the fruit where one sits; and on a table with the meal on it, none) */ fr = W.comida.find(q => q.k === 'fruta'), lado = K.hv(b, 1060) < 0.5 ? -1 : 1;
    if (fr && !outra('familia') && !ctx.out.some(t => t.it === mesa.it.id && /^(prato|tigela|cesto)/.test(t.k))) L.push({ k: 'cesto', key: 'fruta', why: `${fr.why}: a fruta da casa, à mão de quem passa`, at: [-lado * mesa.w * 0.08, mesa.d * 0.03], c: { conteudo: K.FRUIT[W.civ] || K.FRUIT.classico } });
    if (W.louca && !outra('jantar')) for (let i = 0; i < Math.min(2, W.louca.n); i++) L.push({ k: fino(ctx, 'taca', K.cupOf(W), 0.24), key: 'copo' + i, why: `a louça de quem mora na casa (${W.louca.n}): ${W.why.louca}`, at: [lado * (i ? -1 : 1) * mesa.w * 0.3, (i ? -1 : 1) * mesa.d * 0.31], c: { liquido: [42, 30, 24] } }); // (at two places of it: who sat across whom)
    if (L.length) espalha(ctx, K, mesa, L);
  }
  // (the flowers: a pot of them where the family sits or by the bed of who rules — from the garden of the town or the court of the house, never in the cold)
  function flores(ctx, K, R) {
    const { W } = ctx, Q = W.poder; if (!Q.flor || !W.barro || Q.luto) return; const why = Q.flor === 'horta' ? 'flores da horta da cidade, num jarro' : 'flores do pátio da casa, num jarro'; let n = 0;
    for (const fn of ['familia', 'aposento', 'audiencia']) for (const m of R.salas(fn)) { if (n >= 2) return; const s = R.tops(m, ['mesa-casa', 'mesa', 'arca', 'oratorio', 'esteira-comer', 'mesa-escriba']).sort((a, z) => z.w * z.d - a.w * a.d)[0]; if (!s || ctx.out.some(t => t.it === s.it.id && t.k === 'cesto')) continue; const P = [-1, 1].map(l => K.frame(s.it)(s.x + l * s.w * 0.28, s.z)), perto = P.map(q => Math.min(9, ...ctx.out.filter(t => t.it === s.it.id).map(t => Math.hypot(t.x - q[0], t.z - q[1])))), l = perto[0] > perto[1] ? -1 : 1;
      if (espalha(ctx, K, s, [{ k: 'vaso-flores', key: 'flores', why, at: [l * s.w * 0.28, 0], fogo: 0.08 }]).length) { n++; break; } } // (not beside the fruit: one thing at a time; at the end of the table that is free)
    // (and where no board is free — a shrine with a narrow ledge, a chest with the clothes on it —, on the floor beside it: a house that has them shows them)
    if (!n) for (const m of R.salas('aposento')) { const q = ['oratorio', 'arca', 'cama-casal', 'cama'].map(k => R.pecas(m, [k])[0]).find(Boolean); if (q && !K.near(ctx, q, [{ k: 'vaso-flores', key: 'flores', why }], m.r).length) break; }
  }
  // (no room of the house black at night: where the plan put no lamp stand and nothing burns, the people's lamp on its little shelf on the wall — the ocote
  // of the lake in its holder —, lit as every lamp: with something to burn and somebody awake. And no end of a room black: a long one, whose far corner is out of the
  // reach of its lamp stands, has a lamp there too — a hall's braziers and its long fire reach theirs —, and that one takes its place on the wall before anything is
  // hung (cedo): last, it found the wall full of shields and cloaks, and went to the end that was lit. A room the noble art
  // dresses keeps to its own stands, whose light it was drawn for: nobody nails a lamp over a painting: T-2249c)
  const LUME = { lampadario: 1, 'braseiro-estado': 1, 'fogo-comprido': 1, 'lar-redondo': 1 }, SEM = { patio: 1, galeria: 1, corredor: 1, escada: 1, varanda: 1 }, ALCANCE = 5;
  function luzes(ctx, K, R, cedo) {
    const { p, W } = ctx, L = W.luz; if (!L) return; const Lz = K.luzDe(ctx); const ocote = L.tocha && D.has(L.tocha.k) ? L.tocha : null, S3 = G.Sala3D, veste = cedo && S3 && S3.rooms ? S3.rooms(ctx.b, p) : NONE;
    const acende = (m, l, perto, n, porque) => { const dentro = q => K.inR(m.r, q.x, q.z, 0.12), key = `parede-luz/9${m.id}${n}`;
      if (Lz.kind && D.has(Lz.kind) && D.has('suporte')) { const sm = D.medida('suporte'), lm = D.medida(Lz.kind); const q = K.wallSpots(ctx, m.lv, 1, dentro, perto, 1.45, sm.h + lm.h)[0]; if (!q) return; const ry = Math.atan2(q.r.nx, q.r.nz), y = l.y + 1.45, o = sm.d / 2 + 0.002; ctx.wallTake(q.x, q.z, cedo ? 0.36 : 0.22, y - 0.03, y + sm.h + lm.h + (cedo ? 0.4 : 0)); // (the cloaks come after: none beside the flame)
        ctx.put('suporte', q.x + q.r.nx * o, y, q.z + q.r.nz * o, ry, { lv: m.lv, on: 'parede', key, why: `o suporte da luz ${porque}: ${L.why}` });
        ctx.put(Lz.kind, q.x + q.r.nx * (o + 0.012), y + sm.h, q.z + q.r.nz * (o + 0.012), ry, Object.assign({ lv: m.lv, on: 'parede', key: `${key}/${Lz.kind}`, why: Lz.why, lit: L.acesa ? 1 : 0, lmat: L.mat, luz: Lz.luzK, c: Lz.oilC }, Lz.burn)); }
      else if (ocote) { const om = D.medida(ocote.k); const q = K.wallSpots(ctx, m.lv, 1, dentro, perto, 1.3, om.h)[0]; if (q) K.onWall(ctx, ocote.k, q, m.lv, l.y + 1.3, { key: `sala-luz/${m.id}${n}`, why: `${ocote.why} — ${L.why}`, lit: L.acesa ? 1 : 0, lmat: L.mat, luz: 'tocha' }); } };
    for (const m of p.rooms) { const l = m.open || m.circ || SEM[m.fn] ? null : K.lvOf(p, m.lv); if (!l) continue; const fogos = p.items.filter(it => it.room === m.id && LUME[it.kind]);
      // (a room with no stand: by its table, where the hands work — a people of torches has no lamp to set on it, and the one on the wall takes its place first)
      if (!fogos.length) { if (cedo ? ocote && !(Lz.kind && D.has(Lz.kind)) : !ctx.out.some(t => t.lit !== undefined && t.lv === m.lv && K.inR(m.r, t.x, t.z, 0))) { const M = R.pecas(m, ['mesa', 'mesa-escriba', 'mesa-casa', 'esteira-comer']); acende(m, l, M.length ? M.slice(0, 1) : R.pecas(m).slice(0, 2), '', 'de uma sala sem lampadário'); } continue; }
      if (!cedo || fogos.some(it => it.kind !== 'lampadario') || veste.some(q => q.id === m.id)) continue; let far = null; for (let x = m.r[0] + 0.3; x < m.r[2] - 0.2; x += 0.5) for (let z = m.r[1] + 0.3; z < m.r[3] - 0.2; z += 0.5) { const d = Math.min(...fogos.map(it => Math.hypot(it.x - x, it.z - z))); if (!far || d > far.d) far = { x, z, d }; }
      if (far && far.d > ALCANCE) acende(m, l, [far], '/2', 'do fundo de uma sala comprida'); }
  }
  function sede(ctx, K) { const g = sede.aos(ctx, K); while (!g.next().done); }
  sede.aos = function* (ctx, K) { // (a room a step: L-2349l)
    const { W } = ctx, Q = W.poder; const R = casa(ctx, K); if (!Q) { K.casa(ctx); return; }
    luzes(ctx, K, R, true); yield;
    if (ctx.near) {
      for (const [fn, faz] of [['tesouro', salaTesouro], ['gabinete', salaGabinete], ['guarda', salaGuarda], ['cozinha', salaCozinha]]) for (const m of R.salas(fn)) { faz(ctx, K, R, m); yield; }
      const sala = ['trono', 'conselho', 'audiencia'].map(f => R.salas(f)).find(L => L.length); for (const m of sala || NONE) { salaTrono(ctx, K, R, m); yield; } saloes(ctx, K, R); yield; for (const fn of ['familia', 'jantar']) for (const m of R.salas(fn)) { salaFamilia(ctx, K, R, m); if (fn === 'jantar' && W.louca) louca(ctx, K, R, m, W.louca.n, `a louça de quem mora na casa (${W.louca.n}), no aparador`, null); } for (const m of R.salas('conselho')) escribas(ctx, K, R, m); yield; for (const m of R.salas('servico')) catres(ctx, K, R, m, Q.quem.ajuda, 'quem trabalha na casa'); yield;
      const com = R.salas('filhos').length ? null : R.salas('aposento').find(m => R.pecas(m, ['berco', 'cama']).length); for (const m of R.salas('aposento')) salaQuarto(ctx, K, R, m, m === com); for (const m of R.salas('filhos')) salaQuarto(ctx, K, R, m, true); roupas(ctx, K, R, [...R.salas('aposento'), ...R.salas('filhos')]); // (a house with no children's room: they sleep by the cradle)
      // (a chief's house is one hall, where he rules, cooks, eats and sleeps: what other seats have in their rooms is all in it, about its few pieces)
      if (sala && !R.salas('aposento').length && !R.salas('familia').length) { const m = sala[0]; if (!R.pecas(m, ['armeiro']).length) armasDeCasa(ctx, K, R, m); if (Q.banquete) mesasPostas(ctx, K, R, m, R.tops(m, MESAS), Q.banquete, fino(ctx, 'taca', K.cupOf(W), 0.24), { n: Q.banquete.n, vez: 0 }); salaCozinha(ctx, K, R, m, true); salaFamilia(ctx, K, R, m); salaQuarto(ctx, K, R, m, true); roupas(ctx, K, R, [m]); bolsa(ctx, K, R, m); }
      yield; flores(ctx, K, R);
    }
    luzes(ctx, K, R);
  }
  P.constroi = sede; for (const u of P.USOS) D.builder(u, sede); D.builder('quartel', (ctx, K) => { if (ctx.near) armeiros(ctx, K, ctx.p.items.filter(it => it.kind === 'armeiro')); });
})(window.G = window.G || {});
