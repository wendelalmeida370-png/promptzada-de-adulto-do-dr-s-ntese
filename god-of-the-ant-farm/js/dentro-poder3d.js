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
  D.pinta('metal', t => [t.c && t.c.metal ? cor(t.c.metal) : [178, 98, 58], t.pm || 'bronze']);
  D.pinta('moeda', t => [t.c && t.c.moeda ? cor(t.c.moeda) : [214, 210, 200], t.pm || 'bronze']);
  D.pinta('tinto', t => [t.c && t.c.tinto ? cor(t.c.tinto) : [186, 170, 138], t.pt || 'linen']);
  D.pinta('couro', () => [[122, 82, 50], 'leather']);
  D.pinta('papel', t => [t.c && t.c.papel ? cor(t.c.papel) : [222, 206, 164], 0]);

  // ------------------------------ the builder ------------------------------
  // (a small thing of the people's noble pack where the room is dressed and the pack is in; else the workshop's own)
  const fino = (ctx, nome, k, teto) => { const N = G.Nobre3D, S = G.Sala3D, civ = S && S.povoDe ? S.povoDe(ctx.b) : ''; if (!N || !N.modelo || !S || !S.vestida || !S.vestida(ctx.b.id) || !N.modelo(civ, nome) || !N.ready(civ, 'corte')) return k; const q = `nb:${civ}/${nome}`, m = D.medida(q); return !m || (teto && Math.max(m.w, m.d) > teto) ? k : q; };
  function casa(ctx, K) { // (the rooms by what is done in them; the pieces of each, the surfaces of each)
    const { p, S } = ctx; const por = new Map(); for (const m of p.rooms) { const L = por.get(m.fn) || []; L.push(m); por.set(m.fn, L); }
    const R = { salas: fn => por.get(fn) || NONE, pecas: (m, ks) => p.items.filter(it => it.room === m.id && (!ks || ks.includes(it.kind))), tops: (m, ks) => S.filter(s => s.it.room === m.id && (!ks || ks.includes(s.it.kind))) };
    return R;
  }
  // (things onto shelves, each kind at the height it is kept: the nearest shelf with room first, the pieces of the plan in their order)
  const NOBRES = ['estante-tesouro'];
  function guarda(ctx, K, sups, lista) {
    for (const [y, L] of lista) { let left = L; const l0 = s => K.lvOf(ctx.p, s.lv).y; for (const s of sups.slice().sort((a, z) => Math.abs(a.y - l0(a) - y) - Math.abs(z.y - l0(z) - y) || a.it.k - z.it.k || a.i - z.i)) { if (!left.length) break; left = K.pack(ctx, s.it, s, left, { room: s.room - 0.015, track: 1 }); } }
  }
  const marca = (ctx, n0, o) => { for (let i = n0; i < ctx.out.length; i++) Object.assign(ctx.out[i], o); };

  function salaTesouro(ctx, K, R, m) {
    const { b, W } = ctx, Q = W.poder; const sups = R.tops(m, ['estante-tesouro']); const lista = [];
    const M = Q.moeda; let sacos = M ? M.sacos : 0;
    if (M) { const nome = M.fio && FIO.classico ? FIO.classico : MONTE[M.forma] || MONTE.disco; const why = `as moedas do tesouro do povo (${M.nome}${Q.parte > 1 ? `, a parte de uma de ${Q.parte} sedes` : ''})`; const L = []; const pm = M.forma === 'grao' ? 0 : 'iron';
      for (const z of ['g', 'm', 'p']) for (let i = 0; i < M[z]; i++) L.push({ k: `${nome}-${z}`, key: 'moedas-' + z + i, why, c: { moeda: M.cor }, gap: 0.03, ry: (K.hv(b, 810 + L.length) - 0.5) * 2.4, o: { bem: 'moedas', pm } });
      const cofre = R.tops(m, ['cofre', 'arca-ferro'])[0]; if (cofre && sacos) { K.scatter(ctx, cofre, [{ k: 'saco-selado', key: 'saco', why: `${why}: cem num saco selado`, o: { bem: 'moedas' } }]); if (sups.length) sacos--; else sacos = 0; }
      for (let i = 0; i < sacos; i++) L.push({ k: 'saco-selado', key: 'saco' + i, why: `${why}: cem num saco selado`, gap: 0.02, ry: (K.hv(b, 830 + i) - 0.5) * 1.6, o: { bem: 'moedas' } });
      lista.push([1.05, L]); }
    for (const q of Q.tes) { const T = TESOURO[q.k], L = []; if (T.barro && !W.barro) continue; let n = q.n; const why = `${T.nome}: ${q.nome} do armazém do povo${Q.parte > 1 ? ` (a parte de uma de ${Q.parte} sedes)` : ''}`; const o = { bem: q.k, pm: T.pm, pt: T.pt };
      const c = q.k === 'tecido' ? { tinto: (W.pano && W.pano.cor) || [186, 150, 110] } : T.c || null;
      if (T.pilha) for (let i = 0; n >= T.pilha[1]; i++, n -= T.pilha[1]) L.push({ k: T.pilha[0], key: q.k + 'P' + i, why, c, o, gap: 0.05 }); for (let i = 0; i < n; i++) L.push({ k: T.m, key: q.k + i, why, c, o, ry: (K.hv(b, 850 + i) - 0.5) * 0.24 });
      lista.push([T.y, L]); }
    guarda(ctx, K, sups, lista);
  }
  function salaGabinete(ctx, K, R, m) {
    const { b, W } = ctx, Q = W.poder, A = Q.arq; const est = R.tops(m, ['estante-arquivo']); let n = A.n; const why = `${A.nome}: o que os anos e os atos do povo deixaram escrito`;
    const doc = i => { const k = A.tipos[A.tipos.length > 1 && K.hv(b, 900 + i) < 0.35 ? 1 : 0], e = ESC(W.civ, k); return { k, key: 'doc' + i, why, c: e.c ? { papel: e.c } : null, o: { arq: 1 }, ry: 0 }; };
    // (each niche a pile of its own, the ones at the hand first; what is not written yet is an empty niche)
    const ord = est.slice().sort((a, z) => Math.abs(a.y - 1.2) - Math.abs(z.y - 1.2) || K.hv(b, 920 + a.i + a.it.k * 31) - K.hv(b, 920 + z.i + z.it.k * 31)); let i = 0;
    for (const s of ord) { if (!n) break; const cabe = Math.max(1, Math.floor(s.w / 0.42)); const L = []; for (let k = 0; k < cabe && n > 0; k++, n--) L.push(doc(i++)); const m0 = D.medida(L[0].k); if (!m0) continue; if (s.w < m0.w + 0.06 || s.room < m0.h + 0.02 || s.d + 0.06 < m0.d) L.forEach((q, j) => { L[j] = Object.assign({}, q, { k: q.k + '-1' }); }); // (a small hole takes one alone)
      n += K.pack(ctx, s.it, s, L, { room: s.room - 0.01, from: Math.max(0, (s.w - L.length * ((D.medida(L[0].k) || m0).w + 0.025)) / 2 - 0.03) }).length; }
    if (!est.length) { const top = R.tops(m, ['arca'])[0]; if (top && n) K.pack(ctx, top.it, top, [doc(0)], { room: top.room, from: 0.1 }); }
    // (the desk: the one being written, its tool, the seal of who rules, a light at its corner)
    const mesa = R.tops(m, ['mesa-gabinete']).sort((a, z) => z.w * z.d - a.w * a.d)[0]; if (mesa) { const e = ESC(W.civ, A.tipos[0]); const L = [{ k: A.aberto, key: 'aberto', why: `${A.nome}: o que se escreve agora`, at: [0, 0.05], ry: 0, c: e.c ? { papel: e.c } : null, o: { arq: 1 } }];
      if (A.pena) L.push({ k: A.pena, key: 'pena', why: 'a pena e a tinta de quem escreve', at: [mesa.w * 0.36, -0.02], o: { arq: 1 } });
      if (Q.selo) L.push({ k: fino(ctx, 'selo', 'selo', 0.22), key: 'selo', why: 'o selo de quem governa', at: [mesa.w * 0.3, 0.16], ry: 0.3, o: { arq: 1 } });
      if (e.nos) L.push({ k: 'nos-conta', key: 'nos', why: 'os nós de conta: o povo não escreve', at: [mesa.w * 0.34, 0], o: { arq: 1 } }); K.scatter(ctx, mesa, L); luz(ctx, K, mesa, 'gabinete'); }
    const escriba = R.tops(m, ['mesa-escriba']).filter(s => s.w > 0.4); if (escriba.length && A.esc && A.pena) K.scatter(ctx, escriba[0], [{ k: A.pena, key: 'pena-escriba', why: 'a pena e a tinta do escriba', at: [escriba[0].w * 0.3, 0], o: { arq: 1 } }]);
  }
  // (a light at the corner of a table — the people's lamp or its candle, as W.luz says —, away from where the hands work)
  function luz(ctx, K, s, tag) {
    const Lz = K.luzDe(ctx); if (!Lz.kind || !D.has(Lz.kind)) return 0; const q = ctx.W.luz; return K.scatter(ctx, s, [{ k: Lz.kind, key: 'luz-' + tag, why: Lz.why, at: [-s.w * 0.4, -s.d * 0.12], c: Lz.oilC, o: Object.assign({ lit: q.acesa ? 1 : 0, lmat: q.mat, luz: Lz.luzK }, Lz.burn) }]).length;
  }
  // (things on the pegs of the walls of one room, by a piece of it)
  function cabides(ctx, K, m, perto, itens) {
    const { p } = ctx; const l = K.lvOf(p, m.lv); if (!l || !itens.length) return itens; const r = m.r; const left = []; let k = 0; const pts = K.wallPoints(ctx, m.lv, q => K.inR(r, q.x, q.z), perto);
    for (const q of itens) { k = 0; const M = D.medida(q.k); if (!M) continue; const w = Math.max(M.w, 0.14); let at = null; while (k < pts.length && !at) { const s = pts[k++]; const y1 = l.y + (q.y1 || 1.9); if (s.s1 - s.s0 < w || s.s - w / 2 < s.s0 || s.s + w / 2 > s.s1 || !ctx.wallFree(s.x, s.z, w, y1 - M.h, y1)) continue; at = s; at.y = y1; }
      if (!at) { left.push(q); continue; } ctx.wallTake(at.x, at.z, w, at.y - M.h, at.y); const ry = Math.atan2(at.r.nx, at.r.nz), out = M.d / 2 + 0.012; const kk = `${K.r3(at.x)},${K.r3(at.z)}`;
      if (q.peg !== 0) ctx.put('cavilha', at.x + at.r.nx * 0.04, at.y - 0.02, at.z + at.r.nz * 0.04, ry, { lv: m.lv, on: 'parede', key: `poder/cavilha/${kk}`, why: 'a cavilha de onde pende' });
      ctx.put(q.k, at.x + at.r.nx * out, at.y - M.h, at.z + at.r.nz * out, ry, Object.assign({ lv: m.lv, on: 'parede', key: `poder/pende/${kk}`, why: q.why, c: q.c || null }, q.o || {})); }
    return left;
  }
  // (the arms of the house onto its racks; the shields and the helmets given back, for the walls and the bench)
  function armeiros(ctx, K, racks) {
    const { b, p, W } = ctx; const haste = [], escudos = [], elmos = [];
    for (const q of W.arsenal) for (let i = 0; i < q.n; i++) (/^escudo/.test(q.k) ? escudos : /^(elmo|couraca)/.test(q.k) ? elmos : haste).push(q.k);
    const nome = k => { const d = G.Itens.def(k); return d ? d.nome : k; }; const why = k => `${nome(k)}: das armas que o povo forjou e tem no armazém (a parte desta casa)`;
    // (the rack: the long ones leaning on its rails, foot on the floor, one a place; what is short stands between)
    const vagas = []; for (const it of racks) { const n = Math.max(3, Math.floor(it.w / 0.22)); for (let j = 0; j < n; j++) vagas.push([it, j, n]); } vagas.sort((a, z) => K.hv(b, 960 + a[1] + (a[0].k | 0) * 17) - K.hv(b, 960 + z[1] + (z[0].k | 0) * 17));
    { const n = {}, q = {}; for (const k of haste) n[k] = (n[k] || 0) + 1; const r = haste.map(k => [k, ((q[k] = (q[k] || 0) + 1) - 0.5) / n[k]]); r.sort((a, z) => a[1] - z[1] || (a[0] < z[0] ? -1 : 1)); haste.length = 0; for (const x of r) haste.push(x[0]); } // (a few of each kind before the last of one)
    haste.slice(0, vagas.length).forEach((k, i) => { const [it, j, n] = vagas[i], l = K.lvOf(p, it.lv); const M = D.medida('it:' + k); if (!M || !l) return; const a = -it.w / 2 + 0.16 + (it.w - 0.32) * j / (n - 1), z0 = -it.d / 2 + 0.24, H = it.h - 0.12, z1 = -it.d / 2 + 0.115; const curta = M.h < H; const alto = curta ? Math.min(M.h, it.h * 0.55) : H;
      const ang = Math.atan2(z0 - z1, alto); const P0 = K.frame(it)(a, z0); const c = Math.cos(-ang), s = Math.sin(-ang); const esp = /^espada/.test(k); // (a sword stands on its point, its grip at the rail)
      const vira = esp ? [1, 0, 0, 0, 0, -1, 0, 0, 0, 0, -1, 0, 0, M.h, 0, 1] : null; const lean = [1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, 0, 0, 1]; const pre = vira ? mul(lean, vira) : lean;
      ctx.put('it:' + k, P0[0], l.y + (it.y || 0) + K.FLOOR_UP, P0[1], it.ry || 0, { lv: it.lv, on: 'armeiro', it: it.id, key: `${it.id}/armeiro/${j}`, why: why(k), pre }); });
    return { escudos, elmos, why };
  }
  function salaGuarda(ctx, K, R, m) {
    const { b, W } = ctx, Q = W.poder; const racks = R.pecas(m, ['armeiro']); const { escudos, elmos, why } = armeiros(ctx, K, racks);
    const perto = racks.length ? racks : R.pecas(m);
    cabides(ctx, K, m, perto, escudos.slice(0, 4).map(k => ({ k: 'it:' + k, why: why(k), y1: 1.72, o: {} })));
    if (Q.mantos) { const Mw = W.weave ? { tinto: Q.cor } : { tinto: [122, 92, 62] }; cabides(ctx, K, m, perto, Array.from({ length: Q.mantos }, () => ({ k: 'manto', why: 'o manto de um guarda que está de serviço', c: Mw, o: { pt: W.weave ? 'wool' : 'fur' }, y1: 1.85 }))); }
    const ban = R.tops(m, ['banco', 'mesa', 'arca'])[0]; if (ban) elmos.slice(0, 2).forEach((k, i) => K.scatter(ctx, ban, [{ k: 'it:' + k, key: 'elmo' + i, why: why(k), ry: (K.hv(b, 990 + i) - 0.5) * 0.9 }])); else cabides(ctx, K, m, perto, elmos.slice(0, 2).map(k => ({ k: 'it:' + k, why: why(k), y1: 1.78 })));
    catres(ctx, K, R, m, Q.mantos, 'um guarda de serviço');
  }
  const mul = (a, b) => { const o = new Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + j] * b[i * 4 + k]; o[i * 4 + j] = s; } return o; };
  // (the cots: a bundle at the foot of each that somebody of the house sleeps in; on the others the blanket folded)
  function catres(ctx, K, R, m, n, quem) {
    const { b, W } = ctx; const L = R.pecas(m, ['catre']).sort((a, z) => a.k - z.k); if (!W.weave && !W.couro) return;
    L.forEach((it, i) => { const meu = i < n; const k = meu ? 'trouxa' : 'manta-dobrada', M = D.medida(k); if (!M) return; const lado = it.w > it.d; const o = K.frame(it)(lado ? (it.w / 2 - 0.24) : 0, lado ? 0 : it.d / 2 - 0.24); const l = K.lvOf(ctx.p, it.lv); const s = ctx.S.find(q => q.it === it);
      ctx.put(k, o[0], s ? s.y : l.y + (it.y || 0) + K.FLOOR_UP + it.h, o[1], (it.ry || 0) + (K.hv(b, 1000 + i) - 0.5) * 0.5, { lv: it.lv, on: 'cama', it: it.id, key: `${it.id}/cama`, why: meu ? `a trouxa de ${quem}` : 'a manta dobrada: ninguém dorme neste catre', c: { tinto: W.weave ? [[150, 116, 82], [126, 104, 86], [162, 138, 104]][i % 3] : [122, 92, 62] }, pt: W.weave ? 'wool' : 'fur' }); });
  }
  function salaCozinha(ctx, K, R, m) {
    const { b, p, W } = ctx; const food = new Map(W.comida.map(q => [q.k, q])); const fogos = R.pecas(m).filter(it => it.fire); const milho = food.get('milho'), pao = W.comida.filter(q => q.pao);
    K.hearth(ctx, food, false, it => it.room === m.id);
    // (the board: what is being made ready, from the food of the house — its parts, G.Origem)
    const mesa = R.tops(m, ['mesa'])[0]; const L = [];
    if (mesa) { if (food.has('horta')) L.push({ k: 'tabua-corte', key: 'tabua', why: `${food.get('horta').why}: cortada para a panela`, at: [-mesa.w * 0.18, 0.02], ry: 0.12 }); if (pao.length) L.push({ k: 'pao', key: 'pao', why: `pão: ${pao.map(q => q.k).join(' e ')} na despensa da casa` }); if (milho) L.push({ k: 'tortilhas', key: 'tortilhas', why: milho.why });
      const dk = ['carne', 'peixe', 'arroz', 'ovos', 'cevada', 'sorgo', 'leite', 'fruta', 'marisco'].find(k => food.has(k)); if (dk) { const d = K.DISH[dk]; L.push({ k: d[0], key: 'prato', why: `${food.get(dk).why}: a refeição da casa`, c: d[1] ? { comida: d[1] } : null }); }
      if (L.length) K.scatter(ctx, mesa, L); luz(ctx, K, mesa, 'cozinha'); }
    // (the larder: the cheese, the loaves, the baskets, the jars of what it has)
    const desp = R.tops(m, ['despensa']); const G1 = [], G2 = []; const bem = k => W.bens.find(q => q.k === k);
    for (let i = 0; i < Math.min(3, pao.reduce((n, q) => n + q.n, 0) / 2); i++) G1.push({ k: 'pao', key: 'pao' + i, why: 'o pão da casa' }); const qj = bem('queijo'); if (qj) for (let i = 0; i < Math.min(3, qj.n); i++) G1.push({ k: 'queijo', key: 'queijo' + i, why: qj.why });
    for (const [k, c] of [['fruta', K.FRUIT[W.civ] || K.FRUIT.classico], ['ovos', [236, 226, 200]], ['marisco', [196, 132, 104]]]) if (food.has(k)) G1.push({ k: 'cesto', key: 'c' + k, why: food.get(k).why, c: { conteudo: c } });
    for (const q of W.bens) if (q.como === 'anforeta' || q.como === 'pote') for (let i = 0; i < Math.min(2, q.n); i++) G2.push({ k: W.barro ? q.como : 'jarro-madeira', key: q.k + i, why: q.why, c: { liquido: K.DRINK[q.k] || [40, 30, 24] } });
    guarda(ctx, K, desp, [[1.15, G1], [0.1, G2]]);
    const grao = W.comida.filter(q => ['trigo', 'cevada', 'sorgo', 'arroz', 'milho'].includes(q.k)).reduce((n, q) => n + q.n, 0); const junto = desp[0] ? desp[0].it : fogos[0]; if (grao >= 1 && junto) K.near(ctx, junto, Array.from({ length: Math.min(3, Math.ceil(grao / 6)) }, (_, i) => ({ k: 'saco', key: 'saco' + i, why: `o grão da despensa da casa (${grao.toFixed(0)})`, sk: W.weave ? 'pano' : 'couro' })));
    // (from the pegs by the fire: the hams, the fish, the strings of onions and garlic, the herbs, the maize)
    const H = []; const pend = (k, key, why) => H.push({ k, why, key }); if (food.has('carne') || bem('carne_seca')) for (let i = 0; i < 2; i++) pend('presunto', 'pr' + i, (bem('carne_seca') || food.get('carne')).why); const pe = bem('bacalhau') || bem('atum') || food.get('peixe'); if (pe) for (let i = 0; i < 2; i++) pend('peixe-seco', 'px' + i, pe.why);
    if (food.has('horta')) for (const k of ['cebolas', 'alho', 'ervas']) pend(k, k, food.get('horta').why); if (milho) for (let i = 0; i < 2; i++) pend('milho', 'mi' + i, milho.why); cabides(ctx, K, m, fogos.length ? fogos : R.pecas(m), H.slice(0, 7));
  }
  // (the standards: planted on the floor by the columns — or by the walls — of the hall, on the clear floor of the plan)
  function mastros(ctx, K, R, m, lista) {
    const { b, p } = ctx; const l = K.lvOf(p, m.lv), M = D.medida('mastro'); if (!l || !M || !lista.length) return; const col = R.pecas(m, ['coluna']), trono = R.pecas(m, ['trono-estado', 'estrado-trono', 'mesa-conselho'])[0]; const r = m.r; const pts = []; const cx = trono ? trono.x : (r[0] + r[2]) / 2, cz = trono ? trono.z : (r[1] + r[3]) / 2;
    const mx = (r[0] + r[2]) / 2, mz = (r[1] + r[3]) / 2; const h = M.w / 2 + 0.03;
    for (let z = r[1] + 0.3; z <= r[3] - 0.3; z += 0.25) for (let x = r[0] + 0.3; x <= r[2] - 0.3; x += 0.25) { const parede = Math.min(x - r[0], r[2] - x, z - r[1], r[3] - z); const pc = col.length ? Math.min(...col.map(q => Math.hypot(q.x - x, q.z - z))) : 9; if (parede > 0.75 && pc > 1.1) continue; pts.push([x, z, Math.hypot(x - cx, z - cz) + (parede > 0.75 ? 0.6 : 0)]); }
    pts.sort((a, z) => a[2] - z[2]); const eixoX = r[2] - r[0] > r[3] - r[1]; const got = [];
    for (const q of lista) { const at = pts.find(([x, z, d]) => d > 2.2 && !got.some(g => Math.hypot(g[0] - x, g[1] - z) < 1.6) && K.floorFree(p, m.lv, [x - h, z - h, x + h, z + h]) && !ctx.out.some(t => t.on === 'chao' && t.lv === m.lv && Math.hypot(t.x - x, t.z - z) < 0.7)); if (!at) return; got.push(at); // (facing the middle of the hall, across its length)
      const ry = eixoX ? (at[1] < mz ? 0 : Math.PI) : at[0] < mx ? Math.PI / 2 : -Math.PI / 2; const t = ctx.put('mastro', at[0], l.y + K.FLOOR_UP, at[1], ry, { lv: m.lv, on: 'chao', key: `mastro/${q.key}`, why: q.why, c: { tinto: q.cor }, pt: 'linen', de: q.de }); if (t) t.r = [at[0] - h, at[1] - h, at[0] + h, at[1] + h].map(K.r3); }
  }
  function salaTrono(ctx, K, R, m) {
    const Q = ctx.W.poder; const L = Q.vencidos.map((q, i) => ({ key: 'v' + q.fid, cor: q.cor, why: q.why, de: q.fid })); if (Q.luto && ctx.W.weave) for (let i = 0; i < 2; i++) L.unshift({ key: 'luto' + i, cor: [34, 30, 34], why: `o pano escuro do luto por ${Q.luto.quem}`, de: 'luto' }); mastros(ctx, K, R, m, L.slice(0, 6));
  }
  function salaBanquete(ctx, K, R, m) {
    const { b, W } = ctx, B = W.poder.banquete; const mesas = R.tops(m, ['mesa-banquete', 'mesinha-banquete', 'esteira-banquete']); const taca = fino(ctx, 'taca', K.cupOf(W), 0.2);
    if (B) { let n = B.n; const why = B.why; mesas.forEach((s, i) => { if (!n) return; const lug = lim(Math.floor(s.w / 0.7), 1, 6); const L = []; for (let j = 0; j < lug && n > 0; j++, n--) { const x = (j + 0.5) / lug * s.w - s.w / 2; const de = B.comida[(i + j) % Math.max(1, B.comida.length)]; if (de) L.push({ k: K.dishOf(de), key: 'prato' + j, why, at: [x - 0.08, 0.04], o: { st: 0, banq: 1 } }); if (B.bebida) L.push({ k: taca, key: 'taca' + j, why, at: [x + 0.14, -0.05], c: { liquido: K.DRINK[B.bebida] || K.DRINK.vinho }, o: { banq: 1 } }); } K.scatter(ctx, s, L); }); return; }
    const ap = R.tops(m, ['aparador-tacas', 'parede-tacas']); if (!ap.length || !W.barro) return; const why = 'a louça do salão, guardada entre um banquete e outro (o povo tem a olaria)';
    const L = Array.from({ length: Math.min(6, 2 + R.pecas(m, ['leito-banquete', 'assento-junco', 'banco-corte', 'cadeira-alta']).length) }, (_, i) => ({ k: taca, key: 'g' + i, why, c: { liquido: [42, 30, 24] }, two: 1, gap: 0.05, o: { aparador: 1 } })); guarda(ctx, K, ap, [[0.95, L]]);
  }
  function salaQuarto(ctx, K, R, m, filhos) {
    const { b, W } = ctx, Q = W.poder; const arca = R.tops(m, ['arca'])[0]; if (arca && (W.weave || W.couro)) K.pack(ctx, arca.it, arca, [{ k: 'roupa-dobrada', key: 'roupa', why: W.weave ? 'a roupa de quem dorme aqui, dobrada sobre a arca (o povo tece)' : 'as peles de vestir sobre a arca', c: { tinto: (W.pano && W.pano.cor) || [168, 140, 104] }, o: { pt: W.weave ? 'linen' : 'fur' } }], { room: arca.room, from: 0.08 });
    if (filhos && Q.filhos) { const c = R.pecas(m, ['cama', 'berco'])[0]; if (c) K.near(ctx, c, ['brinquedo', 'it:' + Q.bola].slice(0, Q.filhos > 1 ? 2 : 1).map((k, i) => ({ k, key: 'brinq' + i, why: `o brinquedo de quem é criança nesta casa (${Q.filhos})`, ry: K.hv(b, 1040 + i) * 3, o: { filho: 1 } }))); }
  }
  // (the flowers: a pot of them where the family sits or by the bed of who rules — from the garden of the town or the court of the house, never in the cold)
  function flores(ctx, K, R) {
    const { W } = ctx, Q = W.poder; if (!Q.flor || !W.barro || Q.luto) return; const why = Q.flor === 'horta' ? 'flores da horta da cidade, num jarro' : 'flores do pátio da casa, num jarro'; let n = 0;
    for (const fn of ['familia', 'aposento', 'audiencia']) for (const m of R.salas(fn)) { if (n >= 2) return; const s = R.tops(m, ['mesa-casa', 'mesa', 'arca', 'oratorio', 'esteira-comer', 'mesa-escriba']).sort((a, z) => z.w * z.d - a.w * a.d)[0]; if (s && K.scatter(ctx, s, [{ k: 'vaso-flores', key: 'flores', why, at: [s.w * 0.28, 0] }]).length) { n++; break; } }
  }
  // (no room of the house black at night: where the plan put no lamp stand and nothing burns, the people's lamp on its little shelf on the wall — the ocote
  // of the lake in its holder —, lit as every lamp: with something to burn and somebody awake)
  const LUME = { lampadario: 1, 'braseiro-estado': 1, 'fogo-comprido': 1, 'lar-redondo': 1 }, SEM = { patio: 1, galeria: 1, corredor: 1, escada: 1, varanda: 1 };
  function luzes(ctx, K, R) {
    const { p, W } = ctx, L = W.luz; if (!L) return; const Lz = K.luzDe(ctx); const ocote = L.tocha && D.has(L.tocha.k) ? L.tocha : null;
    for (const m of p.rooms) { if (m.open || m.circ || SEM[m.fn] || p.items.some(it => it.room === m.id && LUME[it.kind]) || ctx.out.some(t => t.lit !== undefined && t.lv === m.lv && K.inR(m.r, t.x, t.z, 0))) continue; const l = K.lvOf(p, m.lv); if (!l) continue; const dentro = q => K.inR(m.r, q.x, q.z, 0.12), key = `sala-luz/${m.id}`; const porta = R.pecas(m).slice(0, 2);
      if (Lz.kind && D.has(Lz.kind) && D.has('suporte')) { const sm = D.medida('suporte'), lm = D.medida(Lz.kind); const q = K.wallSpots(ctx, m.lv, 1, dentro, porta, 1.45, sm.h + lm.h)[0]; if (!q) continue; const ry = Math.atan2(q.r.nx, q.r.nz), y = l.y + 1.45, o = sm.d / 2 + 0.002; ctx.wallTake(q.x, q.z, 0.22, y - 0.03, y + sm.h + lm.h);
        ctx.put('suporte', q.x + q.r.nx * o, y, q.z + q.r.nz * o, ry, { lv: m.lv, on: 'parede', key: `parede-luz/9${m.id}`, why: `o suporte da luz de uma sala sem lampadário: ${L.why}` });
        ctx.put(Lz.kind, q.x + q.r.nx * (o + 0.012), y + sm.h, q.z + q.r.nz * (o + 0.012), ry, Object.assign({ lv: m.lv, on: 'parede', key: `parede-luz/9${m.id}/${Lz.kind}`, why: Lz.why, lit: L.acesa ? 1 : 0, lmat: L.mat, luz: Lz.luzK, c: Lz.oilC }, Lz.burn)); }
      else if (ocote) { const om = D.medida(ocote.k); const q = K.wallSpots(ctx, m.lv, 1, dentro, porta, 1.3, om.h)[0]; if (q) K.onWall(ctx, ocote.k, q, m.lv, l.y + 1.3, { key, why: `${ocote.why} — ${L.why}`, lit: L.acesa ? 1 : 0, lmat: L.mat, luz: 'tocha' }); } }
  }
  function sede(ctx, K) {
    const Q = ctx.W.poder; const R = casa(ctx, K); if (!Q) { K.casa(ctx); return; }
    if (ctx.near) {
      for (const m of R.salas('tesouro')) salaTesouro(ctx, K, R, m); for (const m of R.salas('gabinete')) salaGabinete(ctx, K, R, m); for (const m of R.salas('guarda')) salaGuarda(ctx, K, R, m); for (const m of R.salas('cozinha')) salaCozinha(ctx, K, R, m);
      for (const m of R.salas('trono')) salaTrono(ctx, K, R, m); for (const m of R.salas('banquete')) salaBanquete(ctx, K, R, m); for (const m of R.salas('servico')) catres(ctx, K, R, m, Q.ajuda, 'quem trabalha na casa');
      for (const m of R.salas('aposento')) salaQuarto(ctx, K, R, m, false); for (const m of R.salas('filhos')) salaQuarto(ctx, K, R, m, true); flores(ctx, K, R);
    }
    luzes(ctx, K, R);
  }
  P.constroi = sede; for (const u of P.USOS) D.builder(u, sede); D.builder('quartel', (ctx, K) => { if (ctx.near) armeiros(ctx, K, ctx.p.items.filter(it => it.kind === 'armeiro')); });
})(window.G = window.G || {});
