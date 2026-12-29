// GOD OF THE ANT FARM — js/dentro-casa.js
// O sinal do ofício (interiores 3, onda B, B6: o primeiro passo — planos/interiores-3-onda-b.md §3.3 e §3.4; D-1550). A régua de ganchos da
// parede diz de que se vive naquela casa: a rede de quem pesca, a serra de quem constrói, os molhos de quem semeia. O sinal fica quando o
// dono sai; muda quando ele muda de ofício ou de casa. UM por casa: o do ofício mais raro na cidade entre os crescidos que ali moram.
//   G.DentroCasa.sinal(oficio, [{ k, tem, mat, de } | { fios, de }, …])   um ofício novo traz o seu sinal, sem tocar na casa
//     k: o modelo (js/decomesh-casa.js), de laços em x = 0, ±0,22 e ±0,44 numa régua de 1,10 m; tem(W, f): há o material dele?
//     mat(W): a matéria do ferro dele (sem metal, a pedra ou a madeira); fios(W, f): os fios que pendem, um por gancho; de: o que é
//   G.DentroCasa.de(b)      { oficio, v, k | fios, mat, why } da casa, ou null
//   G.DentroCasa.sig(b, p)  o que muda o desenho dela
//   G.DentroCasa.pendura(ctx, K)   põe-no na régua (js/dentro3d.js, a casa)
// A mesa que espera (D-1552): uma tigela por pessoa que come ali, posta na hora da ceia, emborcada em pilha no resto do dia; um pano por cima
// da de quem está longe e volta; um pano sem cor, e nenhuma tigela, no lugar de quem morreu ontem.
//   G.DentroCasa.mesas(b, p)   [{ it, roda, posta, cheia, gente: [{ v, nome, modo, pequena, onde }], mortos }], uma por família
// Os brinquedos e a porta (D-1554, D-1555): o que cada criança de três a sete deixou no chão, as faixas do bebê a secar perto do fogo, e o que a
// porta conta a quem passa na rua — uma coisa só: o luto, um nascimento, a festa da cidade.
//   G.DentroCasa.criancas(b)  { brinquedos: [{ v, nome, k }], bebe: { v, nome }|null };  G.DentroCasa.porta(b)  { modo, k, n, why }|null
//   G.DentroCasa.poeMesas(ctx, K, L)   põe as tigelas na mesa, na esteira ou em roda do fogo;  G.DentroCasa.canto(ctx, K, L)   a pilha
// Só lê. A aparência não decide nada: o sinal é do ofício, nunca do povo nem do rosto.
(function (G) {
  'use strict';
  const DC = G.DentroCasa = {}; const NONE = Object.freeze([]), PASSO = 0.22, REGUA = 1.1, LACOS = 5;
  const h = (b, k) => G.hash(Math.imul(b.id | 0, 7919) + k * 101);
  // (what the people eats, by the crop it came from: its store's own book)
  const come = f => (G.Origem && G.Origem.parts ? G.Origem.parts('f:' + f.id, 'food') || {} : {});
  const ha = (W, f, ...ks) => ks.some(k => (come(f)[k] || 0) >= 0.25 || W.comida.some(q => q.k === k));
  const ponta = W => W.metal || 'pedra', ferragem = W => W.metal || 'madeira', bacia = W => W.metal || (W.barro ? 'barro' : 'madeira');
  // (the strings of what the land and the shore gave: each only of what the people truly brings home; the herbs grow by every road)
  const horta = W => (W.civ === 'asteca' ? 'casa-fio-pimentas' : 'casa-fio-cebolas');
  const colhe = (W, f) => [ha(W, f, 'marisco') && 'casa-fio-conchas', ha(W, f, 'horta') && horta(W), ha(W, f, 'fruta') && 'casa-fio-frutas', 'casa-fio-ervas'].filter(Boolean);
  const mar = (W, f) => [ha(W, f, 'peixe') && 'casa-fio-peixes', ha(W, f, 'marisco') && 'casa-fio-conchas'].filter(Boolean);
  const la = W => (W.weave ? ['casa-meada'] : NONE);
  const S0 = {
    pescador: [{ k: 'sinal-rede', de: 'a rede' }, { fios: mar, de: 'o que ele pescou, a secar' }],
    mergulhador: [{ fios: mar, de: 'o que ele trouxe do fundo' }],
    marinheiro: [{ k: 'sinal-remos', mat: ferragem, de: 'os remos cruzados' }],
    estivador: [{ k: 'sinal-carga', mat: ferragem, de: 'a canga de carregar e os ganchos' }], cavalarico: [{ k: 'sinal-carga', mat: ferragem, de: 'a canga e as cordas' }], servente: [{ k: 'sinal-carga', mat: ferragem, de: 'a canga de carregar' }],
    // (nobody hangs a smuggler's trade on the wall: he passes for a porter)
    contrabandista: [{ k: 'sinal-carga', mat: ferragem, de: 'a canga de quem diz que é carregador' }],
    construtor: [{ k: 'sinal-serra', tem: W => !!W.metal, de: 'a serra e o prumo' }, { k: 'sinal-machados', mat: ponta, de: 'os machados de falquejar' }, { k: 'sinal-carga', mat: ferragem, de: 'a canga e os ganchos de içar' }],
    lenhador: [{ k: 'sinal-machados', mat: ponta, de: 'os machados cruzados' }], foguista: [{ k: 'sinal-machados', mat: ponta, de: 'os machados da lenha' }],
    mineiro: [{ k: 'sinal-picareta', mat: ponta, de: 'a picareta e o cesto' }],
    cacador: [{ k: 'sinal-pele', tem: W => W.couro, de: 'a pele esticada na moldura' }], acougueiro: [{ k: 'sinal-pele', tem: W => W.couro, de: 'o couro do último abate' }],
    pastor: [{ fios: la, de: 'as meadas da lã do rebanho' }, { k: 'sinal-pele', tem: W => W.couro, de: 'o velo na moldura' }], tecelao: [{ fios: la, de: 'as meadas fiadas' }],
    ferreiro: [{ k: 'sinal-forja', tem: W => !!W.metal, de: 'a tenaz, o malho e o avental' }], ourives: [{ k: 'sinal-cadinho', mat: ponta, de: 'o fole pequeno e os cadinhos' }],
    oleiro: [{ k: 'sinal-potes', tem: W => W.barro, de: 'os potes que ele fez' }],
    agricultor: [{ k: 'sinal-molhos', tem: (W, f) => ha(W, f, 'trigo', 'cevada', 'sorgo', 'arroz'), mat: ponta, de: 'os molhos da colheita e a foice' }, { fios: (W, f) => (ha(W, f, 'milho') ? ['milho'] : NONE), de: 'o milho da colheita' }, { fios: (W, f) => (ha(W, f, 'horta') ? [horta(W), 'casa-fio-ervas'] : NONE), de: 'o que a horta deu' }],
    fruticultor: [{ fios: (W, f) => (ha(W, f, 'fruta') ? ['casa-fio-frutas'] : NONE), de: 'a fruta a secar' }], vinhateiro: [{ fios: (W, f) => (ha(W, f, 'fruta') ? ['casa-fio-frutas'] : NONE), de: 'a uva a secar' }],
    apicultor: [{ fios: () => ['casa-colmeia'], n: 2, de: 'as colmeias novas' }],
    coletor: [{ fios: colhe, de: 'o que ele colheu, a secar' }], curandeiro: [{ fios: () => ['casa-fio-ervas'], de: 'as ervas de curar' }],
    salgador: [{ fios: mar, de: 'o peixe do sal' }], salineiro: [{ fios: mar, de: 'o peixe do sal' }],
    taverneiro: [{ k: 'sinal-canecas', de: 'a fila de canecas' }], cervejeiro: [{ k: 'sinal-canecas', de: 'a fila de canecas' }],
    cozinheiro: [{ k: 'sinal-colheres', mat: ferragem, de: 'as colheres e a frigideira' }], padeiro: [{ k: 'sinal-colheres', mat: ferragem, de: 'as pás e as colheres' }],
    escriba: [{ k: 'sinal-tabuas', de: 'as tabuinhas' }], copista: [{ k: 'sinal-tabuas', de: 'as tabuinhas' }],
    sacerdote: [{ k: 'sinal-incenso', mat: bacia, de: 'o incensário e os ramos' }],
    mercador: [{ k: 'sinal-balanca', mat: ferragem, de: 'a balança' }], feirante: [{ k: 'sinal-balanca', mat: ferragem, de: 'a balança da banca' }], cobrador: [{ k: 'sinal-balanca', mat: ferragem, de: 'a balança de conferir' }],
    ator: [{ k: 'sinal-musica', mat: ferragem, de: 'a lira e o tambor' }], musico: [{ k: 'sinal-musica', mat: ferragem, de: 'a lira e o tambor' }],
    guerreiro: [{ k: 'sinal-lancas', mat: ponta, de: 'o escudo e as lanças' }], vigia: [{ k: 'sinal-lancas', mat: ponta, de: 'o escudo e as lanças da ronda' }], carcereiro: [{ k: 'sinal-lancas', mat: ponta, de: 'o escudo e as lanças da guarda' }]
  };
  const SINAIS = DC.SINAIS = new Map(Object.entries(S0));
  DC.sinal = function (oficio, L) { if (!oficio || !Array.isArray(L)) return () => { }; const era = SINAIS.get(oficio); SINAIS.set(oficio, L); return () => { if (SINAIS.get(oficio) !== L) return; if (era) SINAIS.set(oficio, era); else SINAIS.delete(oficio); }; };
  const papel = v => v.roleBack || v.role;
  // (how many of each trade a town has, counted once a day: the rarest one tells a house from its neighbours)
  const conta = new Map(); let contaS = null, contaD = -1; G.worldHooks.push(() => { conta.clear(); contaS = null; });
  const quantos = (set, r) => { const S = G.S; if (contaS !== S || contaD !== S.day) { conta.clear(); contaS = S; contaD = S.day; }
    let c = conta.get(set); if (!c) { conta.set(set, c = new Map()); for (const v of S.villagers.values()) if (v.set === set) { const q = papel(v); c.set(q, (c.get(q) || 0) + 1); } } return c.get(r) || 0; };
  DC.quantos = quantos;
  // which of the signs of a trade this house shows: one it has the stuff of, its own by its id
  const escolhe = (b, W, f, L, r) => { const ok = []; for (const q of L) { if (q.k) { if (!q.tem || q.tem(W, f)) ok.push({ k: q.k, mat: q.mat ? q.mat(W) : W.metal, de: q.de }); continue; }
      const F = q.fios(W, f); if (F.length) ok.push({ fios: fiosDe(b, F, q.n || LACOS), de: q.de }); } return ok.length ? ok[Math.floor(h(b, r.length + 3) * ok.length) % ok.length] : null; };
  // (the strings, a peg each: of what there is, in this house's own order — one peg empty in three houses —; two hives, on the second and the fourth)
  function fiosDe(b, F, n) { const out = [null, null, null, null, null]; if (n < LACOS) { out[1] = F[0]; out[3] = F[0]; return out; }
    const a = Math.floor(h(b, 11) * F.length), vaga = Math.floor(h(b, 12) * 15); for (let i = 0; i < LACOS; i++) if (i !== vaga) out[i] = F[(a + i + (h(b, 20 + i) > 0.6 ? 1 : 0)) % F.length]; return out; }
  DC.de = function (b) {
    const S = G.S, At = G.Atmos; if (!b || !S || !At || !At.moradores) return null; const L = [];
    for (const v of At.moradores(b)) { const r = papel(v); if (SINAIS.has(r) && !v.captive && !v.jail && G.Vg.grown(v)) L.push({ v: v.id, oficio: r, n: quantos(b.set, r), name: v.name }); }
    if (!L.length) return null; L.sort((x, y) => x.n - y.n || x.v - y.v); const W = At.within(b), f = G.Fac.get(G.Village.facOfSet(b.set)); if (!f) return null;
    // (the rarest trade of the town first; the next, where there is nothing to make its sign of)
    for (const m of L) { const q = escolhe(b, W, f, SINAIS.get(m.oficio), m.oficio); if (q) return Object.assign({ v: m.v, oficio: m.oficio, why: `${q.de}: ${m.name}, ${m.oficio}, mora aqui` }, q); }
    return null;
  };
  const regua = p => (p && p.quadro && p.quadro.sinal ? p.items.find(i => i.id === p.quadro.sinal) || null : null);
  DC.regua = regua;
  // ---- a peg for each of the grown who live here, under the sign (D-1551): at home, the tool of their trade hangs from it — the very thing they carry, on the peg then and
  // not on their back —; out, what is left is its place, clean on a wall the smoke has darkened. What is longer than the wall under the rail (the oar, the spear, the rod, the
  // staff) or never leaves the belt (the knife) has no peg. How high over its peg each stands: its head, its blade, its handle; VIRADA: what is heavy at one end and long hangs by its handle, head down
  const PREGO = DC.PREGO = Object.freeze({ enxada: 0.03, picareta: 0.1, machado: 0.2, martelo: 0.08, foice: 0.22, pa: 0.03, cesto: 0.04 }), VIRADA = new Set(['enxada', 'pa']);
  const tipoDe = k => { const d = k && G.Itens && G.Itens.def ? G.Itens.def(k) : null; return d ? d.kind : ''; };
  const pecaDe = k => { const IA = G.ItemArt, d = G.Itens.def(k); const q = IA && IA.info(k) ? k : IA && d && IA.info(`${d.kind}.${d.mat}`) ? `${d.kind}.${d.mat}` : null; return q && VIRADA.has(d.kind) ? q + '^' : q; };
  DC.ferramenta = function (v) { const t = v && G.Inv && G.Inv.trade ? G.Inv.trade(v) : null; if (!t) return null; for (const q of ['costas', 'cinto', 'mao', 'outra']) if (t[q] && PREGO[tipoDe(t[q])] !== undefined) return t[q]; return null; };
  // (whose things became real ones — the god has lived them — carry them: the peg keeps the place; so does the one of who has the tool in hand now)
  DC.pregos = function (b, p) {
    if (!regua(p) || !G.Atmos.moradores) return NONE; const L = [];
    for (const v of G.Atmos.moradores(b)) { if (v.captive || !G.Vg.grown(v)) continue; const k = DC.ferramenta(v); if (!k) continue; const usa = G.Inv.ACT_TOOL && G.Inv.ACT_TOOL[v.act] === tipoDe(k); L.push({ v: v.id, k, aqui: v.inside === b.id && !usa && !G.Inv.kitReal(v) ? 1 : 0, idade: v.age, nome: v.name, oficio: papel(v) }); }
    return L.sort((x, y) => y.idade - x.idade || x.v - y.v);
  };
  // what hangs now from the pegs of the houses that are open: a person drawn at home is drawn without it (the look of the drawing asks, js/look3d.js)
  const NOS = new Map(); G.worldHooks.push(() => NOS.clear());
  DC.semPrego = function (v, inv) { const q = v && v.inside ? NOS.get(v.id) : null; if (!q || q.b !== v.inside || !inv || inv.real) return inv; for (const c of ['costas', 'cinto', 'mao', 'outra']) if (inv[c] === q.k) return Object.assign({}, inv, { [c]: null }); return inv; };
  DC.sig = function (b, p) { const M = sigMesas(b, p) + DC.rolos(b, p).map(q => '#r' + q.c.room + ':' + q.n).join('') + sigPorta(b) + DC.cobertas(b).map(c => '#c' + c.v + c.t).join(''); if (!regua(p)) return M; const q = DC.de(b), D = G.Dentro3D, P = DC.pregos(b, p); return (q ? `#o${q.v}${q.oficio}${q.k || q.fios.map(k => (k ? k.slice(-3) : '-')).join('')}${q.mat || ''}${D && D.ready && D.ready('casa') ? 1 : 0}` : '') + (P.length ? '#p' + P.map(o => o.v + o.k + o.aqui).join() : '') + M; };
  DC.pendura = function (ctx, K) {
    const it = regua(ctx.p), q = it ? DC.de(ctx.b) : null; if (!it || !K.ganchos) return; const L = K.ganchos(ctx, it), D = G.Dentro3D; if (!L.length) return;
    const alto = Math.max(...L.map(a => a.y)), z = L.reduce((s, a) => s + a.z, 0) / L.length, s = Math.min(1, it.w / REGUA), fundo = -it.d / 2;
    // (a rail against a wall faces the room; the north's hangs from the loft's beam and has two faces: the sign turns to who comes in)
    const porta = ctx.p.entrance, vira = !!porta && (porta.x - it.x) * Math.sin(it.ry || 0) + (porta.z - it.z) * Math.cos(it.ry || 0) < -0.3;
    // (is the place free of the furniture round it? A deep sign by a corner, the shelf of the other wall in it: a little smaller, then)
    const lv = ctx.p.levels.find(l => l.lv === it.lv), solto = (B, e, P0, ry, y) => { const cc = Math.abs(Math.cos(ry)), ss = Math.abs(Math.sin(ry)), w = (B[3] - B[0]) * e / 2, d = Math.max(0.02, B[5] * e), ex = cc * w + ss * d - 0.03, ez = ss * w + cc * d - 0.03;
      return !ctx.p.items.some(i => i !== it && i.lv === it.lv && i.solid && lv.y + (i.y || 0) < y + B[4] * e && lv.y + (i.y || 0) + i.h > y + B[1] * e && P0[0] - ex < i.r[2] && P0[0] + ex > i.r[0] && P0[1] - ez < i.r[3] && P0[1] + ez > i.r[1]); };
    const poe = (k, x, tag) => { const m = D.medida(k); if (!m) { if (D.want) D.want('casa'); return; } const B = m.box || [-m.w / 2, 0, -m.d / 2, m.w / 2, m.h, m.d / 2], ry = (it.ry || 0) + (vira ? Math.PI : 0);
      for (const e of [s, s * 0.92, s * 0.84, s * 0.76]) {
        // (its loops on the pegs; what is deep behind them comes forward, clear of the wall)
        const n = vira ? -(z + 0.012) : Math.max(z + 0.012, fundo + 0.006 - B[2] * e), P0 = K.frame(it)(vira ? -x : x, n), y = alto + 0.012 - B[4] * e; if (!solto(B, e, P0, ry, y)) continue;
        ctx.put(k, P0[0], y, P0[1], ry, { lv: it.lv, on: 'parede', it: it.id, key: `${it.id}/sinal/${tag}`, why: q.why, s: [e, e, e], pmat: q.mat || '', sinal: q.oficio, v: q.v }); return; } };
    if (q) { if (q.k) poe(q.k, 0, q.k); else q.fios.forEach((k, i) => { if (k) poe(k, (i - 2) * PASSO * s, i); }); }
    // (the rail below, on a wall only: the oldest first, each at the first peg with room; what is long stands on the floor by it)
    for (const [k, o] of [...NOS]) if (o.b === ctx.b.id) NOS.delete(k);
    const baixo = vira ? NONE : L.filter(a => a.y < alto - 0.3).sort((a, c) => a.x - c.x), postos = []; if (!baixo.length) return;
    for (const o of DC.pregos(ctx.b, ctx.p)) {
      const k = pecaDe(o.k), m = k && D.medida('it:' + k); if (!m) continue; const lado = m.d > m.w * 1.5, larga = lado ? m.d : m.w, sai = lado ? m.w : m.d, sobe = PREGO[tipoDe(o.k)], ry = it.ry || 0;
      for (const a of baixo) {
        const y = Math.max(lv.y + 0.016, a.y + sobe - m.h); if (y + m.h > a.y + sobe + 0.25 || postos.some(x => Math.abs(x.x - a.x) < (x.w + larga) / 2 + 0.02)) continue;
        const Pt = K.frame(it)(a.x, sai / 2 - 0.012), P0 = o.aqui ? Pt : K.frame(it)(a.x, fundo + 0.008); if (!solto([-larga / 2, 0, -sai / 2, larga / 2, m.h, sai / 2], 1, Pt, ry, y)) continue;
        const fino = 0.008 / sai; ctx.put((o.aqui ? 'it:' : 'is:') + k, P0[0], y, P0[1], ry + (lado ? Math.PI / 2 : 0), { lv: it.lv, on: 'parede', it: it.id, key: `${it.id}/prego/${o.v}`, why: `${o.aqui ? 'a ferramenta' : 'o lugar da ferramenta'} de ${o.nome}, ${o.oficio}, que ${o.aqui ? 'está em casa' : 'saiu'}`, s: o.aqui ? [1, 1, 1] : lado ? [fino, 1, 1] : [1, 1, fino], prego: o.v, v: o.v });
        postos.push({ x: a.x, w: larga }); if (o.aqui) NOS.set(o.v, { b: ctx.b.id, k: o.k }); break;
      }
    }
  };

  // ------------------------------ the table that waits (D-1552) ------------------------------
  // As many bowls as eat there. In the hours of the supper they are laid, one for each who is awaited — on the table, round the mat, round the fire of who has neither —, with the supper in
  // them once it is cooked; the rest of the day they stand washed, mouth down, one on another. Who is far and comes back (at sea, at war, in the cells, underground) has a cloth over
  // their bowl, day and night; who died today or yesterday has none: where they ate, a folded cloth of no colour
  const MESAS = DC.MESAS = ['mesa-casa', 'mesa', 'mesa-parede', 'mesa-baixa', 'esteira-comer', 'mesa-terreiro'], REDONDO = { 'lareira-redonda': 1, 'fogo-chao': 1 }, BOCA = 0.0747, ALTO = 0.0662, CRESCE = 12;
  const ONDE = { mar: 'no mar', guerra: 'na guerra', preso: 'na cadeia', caverna: 'debaixo da terra' };
  // (of those who lived there: the other half of a couple, the father or the mother of who has not grown. Only the grown: of a child there is no place at the table to show)
  function mortosDe(Q) {
    const S = G.S, out = new Map(), poe = id => { const d = id && S.dead ? S.dead.get(id) : null; if (d && d.age >= 18 && S.day - (d.died || 0) <= 1) out.set(id, { v: id, nome: d.name, modo: 'luto', onde: d.died === S.day ? 'hoje' : 'ontem' }); };
    for (const v of Q) { poe(v.widow); if (!G.Vg.grown(v)) { poe(v.father); poe(v.mother); } } return [...out.values()].sort((x, y) => x.v - y.v);
  }
  // (asked at every look of an open house: who is where is read again each half second, the hour and the supper at once)
  const RELE = 0.5, lembra = () => { const L = new Map(); G.worldHooks.push(() => L.clear()); return (b, p, k, le) => { const S = G.S, m = L.get(b.id); if (m && m.p === p && m.k === k && S.clock >= m.t && S.clock < m.t + RELE) return m.v; if (L.size > 64) L.clear(); const v = le(); L.set(b.id, { p, k, t: S.clock, v }); return v; }; }, mesaDe = lembra(), rolosDe = lembra();
  DC.mesas = function (b, p) {
    if (!b || !p || !p.items || !G.Atmos.moradores || !G.Lar || !G.Lar.SUPPER) return NONE; const S = G.S, posta = G.Lar.SUPPER(S.time), cheia = posta && G.Lar.cooked(b); return mesaDe(b, p, `${S.day}${posta}${cheia}`, () => leMesas(b, p, posta, cheia));
  };
  function leMesas(b, p, posta, cheia) {
    const S = G.S;
    const C = G.Lar.comodos ? G.Lar.comodos(b) : NONE, todas = C.length > 1 ? C.map(c => ({ gente: c.fam.map(id => S.villagers.get(id)).filter(Boolean), salas: new Set(c.salas) })) : [{ gente: G.Atmos.moradores(b), salas: null }], out = [];
    // (the supper is one a building — h.ceia, its pantry —: who has a room with neither a table nor a fire eats at the first family's that has)
    const come = c => p.items.some(i => (i.fire || MESAS.includes(i.kind)) && (!c.salas || c.salas.has(i.room))), dono = todas.find(come) || todas[0], casas = todas.filter(c => c === dono || come(c)); for (const c of todas) if (!casas.includes(c)) dono.gente = dono.gente.concat(c.gente);
    for (const c of casas) {
      const Q = c.gente.filter(v => v.age >= 2).sort((x, y) => y.age - x.age || x.id - y.id); if (!Q.length) continue; const dela = i => !c.salas || c.salas.has(i.room);
      let it = null; for (const k of MESAS) if ((it = p.items.find(i => i.kind === k && dela(i)))) break; const fogo = p.items.find(i => i.fire && dela(i)) || null;
      const gente = Q.map(v => { const longe = G.CasaAssina && G.CasaAssina.fora(v); return { v: v.id, nome: v.name, modo: longe ? 'fora' : 'tigela', pequena: v.age < CRESCE ? 1 : 0, onde: longe ? ONDE[G.Lar.why(v).code] || 'longe' : '' }; });
      const base = it || fogo || p.items.find(i => dela(i) && /^(jarros|arca|cesto|prateleira-parede)$/.test(i.kind)) || p.items.find(dela) || null;
      out.push({ it: it || fogo, roda: !it && fogo ? 1 : 0, fogo, base, dela, posta, cheia: cheia ? 1 : 0, gente, mortos: mortosDe(Q) });
    }
    return out;
  }
  const sigMesas = (b, p) => { const L = DC.mesas(b, p); return L.length ? '#m' + L.map(m => `${m.posta ? 'p' : 'l'}${m.cheia}:` + m.gente.map(q => q.v + q.modo[0] + (q.pequena ? 'c' : '')).join() + (m.mortos.length ? '+' + m.mortos.map(q => q.v).join() : '') + (m.posta && m.it ? ':' + abertas(b, m.it).length : '')).join('/') : ''; };
  const sigPorta = b => { const C = DC.criancas(b), q = DC.porta(b); return (C.brinquedos.length ? '#b' + C.brinquedos.map(o => o.v + o.k[0]).join() : '') + (C.bebe ? '#f' + C.bebe.v : '') + (q ? `#d${q.k}${q.v}${q.n}` : ''); };
  // (the night's mats somebody lies on over the place where one eats: nothing is laid under a sleeper)
  const abertas = (b, it) => (G.Interiors.esteiras ? G.Interiors.esteiras(b) : NONE).filter(e => aberta(e) && e.it.lv === it.lv && e.it.r[0] < it.r[2] + 0.2 && e.it.r[2] > it.r[0] - 0.2 && e.it.r[1] < it.r[3] + 0.2 && e.it.r[3] > it.r[1] - 0.2).map(e => e.it.r);

  // ---- the crockery, turned on the page (no file brings it): [radius, height, the light that reaches it], from under the foot to the lip, a dark line of slip under it, and down inside
  const CASCO = [[0.002, 0.005, 0.6], [0.021, 0.005, 0.6], [0.024, 0, 0.72], [0.03, 0, 0.75], [0.031, 0.008, 0.72], [0.046, 0.016, 0.92], [0.061, 0.031, 1], [0.069, 0.045, 1], [0.0706, 0.0477, 0.6], [0.0724, 0.0535, 0.6], [0.0733, 0.0562, 1], [BOCA, 0.0639, 1], [0.0724, ALTO, 1]];
  const FUNDO = [[0.0724, ALTO, 1], [0.0695, 0.063, 0.95], [0.0666, 0.0504, 0.84], [0.0576, 0.0324, 0.72], [0.0405, 0.018, 0.62], [0.018, 0.0122, 0.56], [0.002, 0.0112, 0.55]], PASSOS = 14;
  const gira = (m, parte, L, e, x, y, z) => m.pano(parte, PASSOS, L.length - 1, (u, v) => { const q = L[Math.round(v * (L.length - 1))], a = u * Math.PI * 2; return [x + q[0] * e * Math.cos(a), y + q[1] * e, z + q[0] * e * Math.sin(a), q[2]]; }, 1);
  const TOMBADO = [...CASCO].reverse().map(q => [q[0], ALTO - q[1], q[2]]), ABA = TOMBADO.slice(0, 6), PEQUENA = 0.72;
  function torneia() {
    const D = G.Dentro3D; if (!D || !D.tece || D.medida('tigela-casa')) return;
    D.tece('tigela-casa', m => { gira(m, 'louca', CASCO, 1, 0, 0, 0); gira(m, 'louca', FUNDO, 1, 0, 0, 0); });
    D.tece('tigela-cheia', m => { gira(m, 'louca', CASCO, 1, 0, 0, 0); gira(m, 'louca', FUNDO.slice(0, 3), 1, 0, 0, 0); gira(m, 'comida', [[0.067, 0.0486, 0.8], [0.05, 0.052, 1], [0.025, 0.055, 1], [0.002, 0.056, 1]], 1, 0, 0, 0); });
    // (a cloth over a bowl: sunk a little in its mouth, down its side in folds, its hem on the board; a stripe along two of its edges)
    const cai = (x, z) => { const r = Math.hypot(x, z) || 1e-6, a = Math.atan2(z, x), t = Math.max(0, Math.min(1, (r - 0.072) / 0.068)), s = t * t * (3 - 2 * t), dobra = Math.sin(a * 7 + 0.6) * s, R = r < 0.072 ? r : 0.072 + (r - 0.072) * 0.46 + 0.007 * dobra;
      return [x / r * R, r < 0.072 ? ALTO + 0.006 - 0.012 * (1 - (r / 0.072) ** 2) : (ALTO + 0.006) * (1 - s) + 0.004 + 0.004 * (1 + Math.sin(a * 5)) * s, z / r * R, 1 - 0.34 * s * (0.5 - 0.5 * Math.sin(a * 7 + 0.6)) - 0.1 * s]; };
    D.tece('tigela-coberta', m => { for (const [u0, u1, n, pt] of [[0, 0.1, 2, 'pano'], [0.1, 0.17, 1, 'pano2'], [0.17, 0.83, 10, 'pano'], [0.83, 0.9, 1, 'pano2'], [0.9, 1, 2, 'pano']]) m.pano(pt, n, 14, (u, v) => cai((u0 + (u1 - u0) * u - 0.5) * 0.28, (v - 0.5) * 0.28), 1); });
    // (a cloth of no colour, folded in three: soft at its edges, the folds a shade down its sides)
    const mole = q => Math.pow(1 - Math.pow(Math.abs(2 * q - 1), 7), 1 / 3.5);
    // (the blanket over who sleeps on the back: the breast, the hands on the belly, the long skirt that opens towards the feet, and down to the mat all round; a turned hem at the breast and two bands at the shins, in the people's other thread)
    const PERFIL = [[-0.3, 0.3], [-0.12, 0.365], [0.05, 0.405], [0.35, 0.425], [0.62, 0.455], [0.86, 0.485], [0.95, 0.43], [1.05, 0.004]], alturaDe = z => { let i = 0; while (i < PERFIL.length - 2 && z > PERFIL[i + 1][0]) i++; const [z0, h0] = PERFIL[i], [z1, h1] = PERFIL[i + 1]; return h0 + (h1 - h0) * Math.max(0, Math.min(1, (z - z0) / (z1 - z0))); };
    for (const [n, e] of TAM) D.tece('coberta-' + n, m => { const cob = (u, z) => { const q = Math.abs(2 * u - 1), c = Math.pow(1 - Math.pow(q, 5), 0.5), dobra = 0.007 * Math.sin(z * 23 + u * 5) * (1 - c) + 0.005 * Math.sin(u * 19 + z * 7) * c, h = alturaDe(z) * c; return [(u - 0.5) * 0.8 * e, (Math.max(0.004, h + dobra) + (z < -0.2 ? 0.01 : 0)) * e, z * e, 0.66 + 0.34 * Math.min(1, c * 1.1) - 0.1 * Math.abs(Math.sin(z * 11 + u * 9))]; };
      for (const [z0, z1, k, pt] of [[-0.3, -0.2, 2, 'pano2'], [-0.2, 0.5, 6, 'pano'], [0.5, 0.56, 1, 'pano2'], [0.56, 0.62, 1, 'pano'], [0.62, 0.68, 1, 'pano2'], [0.68, 1.05, 7, 'pano']]) m.pano(pt, 12, k, (u, v) => cob(u, z0 + (z1 - z0) * v), 1); });
    D.tece('pano-luto', m => m.pano('sem-cor', 12, 10, (u, v) => { const h = mole(u) * mole(v), y = 0.036 * h; return [(u - 0.5) * 0.22, y + 0.0015 * Math.sin(u * 5 + v * 3), (v - 0.5) * 0.15, h > 0.93 ? 1 - 0.1 * (Math.abs(u - 0.62) < 0.05 ? 1 : 0) : 0.58 + 0.4 * Math.abs(Math.sin(h * Math.PI * 3))]; }, 1));
    if (D.pinta) D.pinta('sem-cor', (t, W, look) => [[204, 196, 176], G.Movel3D && G.Movel3D.trama && look && look.fibra ? G.Movel3D.trama(look) : 0]);
  }
  // (a pile, mouth down: of each but the last one sees the lip; the little ones' on top, over the foot of the last big one)
  function pilhaDe(A, C) {
    const D = G.Dentro3D, k = `tigelas-${A}-${C}`; if (!D.medida(k)) D.tece(k, m => { let y = 0; const n = A + C, torto = i => (i ? 0.0028 * Math.sin(i * 2.4 + A) : 0);
      for (let i = 0; i < n; i++) { const grande = i < A, e = grande ? 1 : PEQUENA, fim = i === n - 1; gira(m, 'louca', fim || (grande && i === A - 1) ? TOMBADO : ABA, e, torto(i), y, torto(i + 3)); y += grande && i === A - 1 ? 0.045 : 0.019 * e; } });
    return k;
  }

  // ---- the mats of the night (D-1553): open on the floor only while somebody lies there (js/build3d.js, fillOf); the rest of the day each one's is rolled, tied and stood on end in
  // the corner its room keeps for them (In.CASA.rolos) — one alone lies along the wall —, and a mat that is nobody's tonight is not seen
  const aberta = e => e.deitados.length > 0 || !!e.ocupada, EM_PE = 4, ROLO = [[0.077, 0], [0.085, 0.045], [0.083, 0.36], [0.086, 0.69], [0.083, 0.715], [0.071, 0.706], [0.066, 0.716], [0.054, 0.706], [0.049, 0.715], [0.037, 0.705], [0.032, 0.714], [0.019, 0.704], [0.002, 0.7]].map((q, i) => [q[0], q[1], i > 4 && i % 2 ? 0.62 : 1]);
  const LACO = y => [[0.083, y], [0.0905, y + 0.006], [0.0905, y + 0.022], [0.083, y + 0.028]].map(q => [q[0], q[1], 1]);
  DC.rolos = function (b, p) {
    const In = G.Interiors, C = In.CASA; if (!b || !p || !p.items || !C || !C.rolos || !In.esteiras || !p.items.some(i => i.noite)) return NONE;
    return rolosDe(b, p, 0, () => { const E = In.esteiras(b).filter(e => !e.it.de && e.donos.length && !aberta(e)); if (!E.length) return NONE; const out = [];
      for (const c of C.rolos(p)) { const n = E.filter(e => e.it.room === c.room).length; if (!n) continue; const o = out.find(q => q.c.lv === c.lv && q.c.r[0] < c.r[2] + 0.02 && q.c.r[2] > c.r[0] - 0.02 && q.c.r[1] < c.r[3] + 0.02 && q.c.r[3] > c.r[1] - 0.02); if (o) { o.n += n; o.salas.push(c.room); } else out.push({ c, n, salas: [c.room] }); } // (two rooms that meet at one corner: one pile of rolls)
      return out; });
  };
  DC.poeRolos = function (ctx, K) {
    const L = ctx.near ? DC.rolos(ctx.b, ctx.p) : NONE; if (!L.length) return; const D = G.Dentro3D;
    if (!D.medida('rolo-em-pe')) { if (D.pinta) D.pinta('junco', () => [[196, 166, 104], 'esteira']); D.tece('rolo-em-pe', m => { gira(m, 'junco', ROLO, 1, 0, 0, 0); for (const y of [0.17, 0.5]) gira(m, 'corda', LACO(y), 1, 0, 0, 0); }); }
    for (const { c, n, salas } of L) {
      const l = K.lvOf(ctx.p, c.lv); if (!l) continue; const f = c.face, mx = (c.r[0] + c.r[2]) / 2, mz = (c.r[1] + c.r[3]) / 2, so = n === 1 && D.medida('rolo-esteira'), q = so ? 1 : Math.min(EM_PE, n), ry = Math.atan2(f[0], f[1]); if (ctx.wallTake) ctx.wallTake(mx - f[0] * 0.11, mz - f[1] * 0.11, 0.75, l.y, l.y + (so ? 0.2 : 0.75));
      for (let i = 0; i < q; i++) { const a = (i - (q - 1) / 2) * 0.19, x = mx + f[1] * a - f[0] * 0.012, z = mz - f[0] * a - f[1] * 0.012, e = so ? 1 : 0.94 + (h(ctx.b, 70 + i + c.room * 7) % 100) / 1000;
        ctx.put(so ? 'rolo-esteira' : 'rolo-em-pe', x, l.y + 0.012, z, ry, { lv: c.lv, on: 'chao', key: `rolo/${c.room}/${i}`, why: n === 1 ? 'a esteira de dormir, enrolada: ninguém está deitado nela' : `as esteiras de dormir de ${n} deste cômodo, enroladas: ninguém está deitado nelas`, s: [e, e, e], r: so ? c.r : [x - 0.09, z - 0.09, x + 0.09, z + 0.09], rolo: n, sala: c.room, salas }); }
    }
  };

  // ------------------------------ what the children leave, and what the door tells the street (D-1554, D-1555) ------------------------------
  // A toy for each child of three to seven: a top or a little boat of wood, an animal of clay where there is clay, a doll where there is cloth — the child's own number says which, never whether it is a boy or a girl.
  // And the bands of a baby under two, washed, drying by the fire
  const NADA = Object.freeze({ brinquedos: NONE, bebe: null }), criancasDe = lembra(), cobertasDe = lembra(), portaDe = lembra(), povo = b => G.Fac.get(G.Village.facOfSet(b.set));
  DC.criancas = b => (!b || !G.S || !G.Atmos.moradores ? NADA : criancasDe(b, null, G.S.day, () => {
    const Q = G.Atmos.moradores(b).slice().sort((x, y) => x.id - y.id), W = G.Atmos.within(b); if (!W) return NADA; const T = ['piao', 'barquinho', W.barro && 'bicho-barro', W.weave && 'boneca'].filter(Boolean), n = W.weave ? Q.find(v => v.age < 2) : null;
    return { brinquedos: Q.filter(v => v.age >= 3 && v.age < 8).slice(0, 6).map(v => ({ v: v.id, nome: v.name, k: T[Math.floor(G.hash(v.id * 31 + 7) * T.length) % T.length] })), bebe: n ? { v: n.id, nome: n.name } : null }; }));
  // ONE thing at the door, the gravest first (§3.3): the mourning — the Roman's branch of cypress, everyone else's cloth of no colour —; a birth of today or yesterday — by the Greek's door an olive branch for a boy and a
  // ribbon of wool for a girl, by the Roman's a garland —; the feast of the town, where the people weeps nobody
  DC.porta = b => (!b || !G.S || !G.Atmos.moradores ? null : portaDe(b, null, G.S.day, () => {
    const S = G.S, Q = G.Atmos.moradores(b), W = Q.length ? G.Atmos.within(b) : null, f = povo(b); if (!W || !f) return null; const T = G.TavernaContexto || G.Taverna, sabe = k => G.Origem.matOK(f.id, k, f.tech.known);
    const m = mortosDe(Q)[0]; if (m) return W.civ === 'romano' ? { modo: 'luto', k: 'cipreste', n: 1, v: m.v, why: `o ramo de cipreste: a casa chora ${m.nome}, que morreu ${m.onde}` } : W.weave ? { modo: 'luto', k: 'pano-cru', n: 1, v: m.v, why: `o pano sem cor: a casa chora ${m.nome}, que morreu ${m.onde}` } : null;
    const c = Q.filter(v => v.age < 2 && S.day - v.born <= 1).sort((x, y) => y.born - x.born || y.id - x.id)[0];
    if (c && W.civ === 'grego' && c.g === 'm') return { modo: 'nasceu', k: 'ramo-oliveira', n: 1, v: c.id, why: `o ramo de oliveira: nasceu ${c.name}` }; if (c && W.civ === 'grego' && sabe('la')) return { modo: 'nasceu', k: 'fita-la', n: 1, v: c.id, why: `a fita de lã: nasceu ${c.name}` };
    if (c && W.civ === 'romano') return { modo: 'nasceu', k: 'ramo-festa', n: 1, v: c.id, why: `a guirlanda: nasceu ${c.name}` };
    const set = S.settlements.get(b.set), q = set && set.festPlan; if (!set || !(set.feast > 0 || (q && q.day === S.day && q.key && !q.cancel)) || (T && T.luto && T.luto(f.id))) return null;
    return { modo: 'festa', k: 'ramo-festa', n: (G.Atmos.rich ? G.Atmos.rich(b) : 0) > 0 ? 2 : 1, v: 0, why: `o ramo da festa de ${set.name}` }; }));
  const dentro = (r, q, e) => r[0] < q[2] + e && r[2] > q[0] - e && r[1] < q[3] + e && r[3] > q[1] - e;
  // ---- who sleeps is covered (D-1556): a blanket of the people's own thread — of fur, where nobody weaves — over each one asleep in a bed or on a mat of the house, from the breast to past the feet. It goes with the sleeper: who gets up
  // leaves none behind, and the mat is rolled. A baby has its bands and its mother; where the people has neither thread nor hide, nobody has one
  const TAM = [['p', 0.62], ['m', 0.8], ['g', 1]];
  DC.cobertas = b => (!b || !G.S || !G.Interiors.places || !G.Atmos.within ? [] : cobertasDe(b, null, G.S.day + ':' + G.Atmos.moradores(b).map(v => (v.sleeping ? 1 : 0)).join(''), () => { // (who of the house sleeps is in the key: who gets up takes the blanket off at once, not half a second later)
    const W = G.Atmos.within(b); if (!W || !(W.weave || W.couro)) return []; const L = [];
    for (const [id, q] of G.Interiors.places(b).by) { const v = G.S.villagers.get(id); if (!v || !v.sleeping || q.use !== 'deitar' || q.pose !== 'deitado' || !(v.age >= 2)) continue; const e = G.CasaAssina.alto(Math.min(25, v.age)) / G.CasaAssina.alto(25);
      L.push({ v: id, nome: v.name, lv: q.lv, x: q.x, z: q.z, y: q.y || 0, ry: q.ry || 0, t: e < 0.71 ? 'p' : e < 0.9 ? 'm' : 'g' }); }
    return L.sort((x, y) => x.v - y.v); }));
  DC.poeCobertas = function (ctx, K) { if (!ctx.near) return; const { b, p } = ctx; for (const c of DC.cobertas(b)) { const l = K.lvOf(p, c.lv); if (l) ctx.put('coberta-' + c.t, c.x, l.y + c.y + 0.004, c.z, c.ry, { lv: c.lv, on: 'leito', key: 'coberta/' + c.v, why: `a coberta de ${c.nome}, que dorme`, v: c.v, coberta: 1 }); } };
  DC.poeCriancas = function (ctx, K, L) {
    if (!ctx.near) return; const { b, p } = ctx, D = G.Dentro3D, C = DC.criancas(b); if (!C.brinquedos.length && !C.bebe) return; const base = (L[0] && (L[0].it || L[0].base)) || p.items.find(i => i.fire) || p.items[0]; if (!base) return;
    const l = K.lvOf(p, base.lv), sala = p.rooms[base.room], fogo = p.items.find(i => i.fire && i.lv === base.lv) || base; if (!l) return;
    // (left where it fell: a free bit of the floor of the family's room, out of the way of who walks, off the mats and away from the fire; in a cabin with none, on the chest or the bench; else in another of its rooms)
    const salas = [base.room].concat(p.rooms.map((r, i) => i).filter(i => i !== base.room && !p.rooms[i].open && (!L[0] || !L[0].dela || L[0].dela({ room: i })))), livres = (i, R) => {
      const m = p.rooms[i], V = []; if (!m) return V; for (let x = m.r[0] + R + 0.03; x < m.r[2] - R; x += 0.12) for (let z = m.r[1] + R + 0.03; z < m.r[3] - R; z += 0.12) { const r = [x - R, z - R, x + R, z + R];
        if (K.floorFree(p, m.lv, r) && !p.items.some(o => o.lv === m.lv && (o.noite || o.mole || o.fire) && dentro(r, o.r, o.fire ? 0.25 : 0.01)) && !ctx.out.some(o => o.on === 'chao' && o.lv === m.lv && dentro(r, o.r || [o.x, o.z, o.x, o.z], 0.02))) V.push([x, z, r]); } return V; };
    for (const q of C.brinquedos) {
      const m = D.medida(q.k); if (!m) { if (D.want) D.want('casa'); continue; } const R = Math.max(m.w, m.d) / 2 + 0.01, why = `o brinquedo de ${q.nome}`, key = 'brinquedo/' + q.v;
      const deixa = i => { const V = livres(i, R); if (!V.length) return false; const c = V[Math.floor(G.hash(q.v * 131 + 17) * V.length) % V.length], n = K.lvOf(p, p.rooms[i].lv); ctx.put(q.k, c[0], n.y + 0.012, c[1], G.hash(q.v * 57 + 3) * K.TAU, { lv: p.rooms[i].lv, on: 'chao', key, why, r: c[2], v: q.v, crianca: 1 }); return true; };
      if (deixa(salas[0]) || ctx.S.some(o => /^(arca|banco-fundo|prateleira-parede|banco-cama)$/.test(o.it.kind) && o.lv === base.lv && (!L[0] || !L[0].dela || L[0].dela(o.it)) && o.room > m.h + 0.02 && K.scatter(ctx, o, [{ k: q.k, key, why, o: { v: q.v, crianca: 1 } }]).length)) continue;
      salas.slice(1).some(deixa);
    }
    // (over a cord on the wall nearest to the fire that has room for them)
    const m = C.bebe && D.medida('faixas'); if (!m) return; const y0 = 1.2, a = K.wallPoints(ctx, base.lv, q => !sala || (q.x > sala.r[0] - 0.2 && q.x < sala.r[2] + 0.2 && q.z > sala.r[1] - 0.2 && q.z < sala.r[3] + 0.2), [fogo]).find(q => q.s - q.s0 > m.w / 2 + 0.04 && q.s1 - q.s > m.w / 2 + 0.04 && ctx.wallFree(q.x, q.z, m.w, l.y + y0, l.y + y0 + m.h) && !p.items.some(i => i.lv === base.lv && (i.y || 0) + i.h > y0 && dentro([q.x - 0.28, q.z - 0.28, q.x + 0.28, q.z + 0.28], i.r, 0)));
    if (a) K.onWall(ctx, 'faixas', a, base.lv, l.y + y0, { key: 'faixas/' + C.bebe.v, why: `as faixas de ${C.bebe.nome}, lavadas, a secar`, v: C.bebe.v, crianca: 1 });
  };
  DC.poePorta = function (ctx, K) {
    const q = DC.porta(ctx.b), D = G.Dentro3D, m0 = q && D.medida(q.k); if (!m0) { if (q && D.want) D.want('casa'); return; }
    const e = q.k === 'pano-cru' ? 1 : 1.35, m = { w: m0.w * e, d: m0.d * e, h: m0.h * e }; // (a bough, not a sprig: it is read from the street)
    const lado = h(ctx.b, 91) < 0.5 ? -1 : 1, fim = Math.min(1.86, ((ctx.p.shell && ctx.p.shell.eave) || 9) - 0.55), em = folga => [lado, -lado].map(s => K.naFrente(ctx, m, fim - m.h, fim, (c, w) => [0.17, 0.25, 0.4, 0.65, 0.9, 1.2].map(e => c + s * (w / 2 + e + m.w / 2)), folga)[0]).filter(Boolean).slice(0, q.n), livre = em(q => (q.door >= 0 ? 0.14 : q.w / 2 + 0.14)), L = livre.length ? livre : em(0.14); // (by the door, else past the window; clear of the shutters, that open flat on the wall — a leaf is half its window wide —, unless there is no other place: L-2965)
    L.forEach((o, i) => ctx.put(q.k, o.x, o.y, o.z, o.ry, { lv: o.lv, on: 'fora', key: `porta/${q.modo}/${i}`, why: q.why, s: [e, e, e], porta: q.modo, v: q.v }));
  };

  // ---- where each bowl stands: before the places one eats at, on the board; round the mat; against the stones of the fire, that keeps them warm
  function assentos(ctx, K, m, Q) {
    const { b, p } = ctx, it = m.it, l = K.lvOf(p, it.lv), fr = K.frame(it), fora = abertas(b, it), dorme = (x, z) => fora.some(r => x > r[0] - 0.09 && x < r[2] + 0.09 && z > r[1] - 0.09 && z < r[3] + 0.09), L = []; if (!l) return NONE;
    const s = m.roda ? null : ctx.S.find(q => q.it === it && q.k === 'tampo'), chao = it.kind === 'esteira-comer', C = [];
    if (!m.roda && !s) return NONE; const por = (a, n0) => { const P0 = fr(a, n0); if (!dorme(P0[0], P0[1])) C.push([a, n0, P0[0], P0[1]]); };
    if (m.roda) {
      // (a ring of the bowl's own breadth round the stones: a circle round what is round, the sides of what is long)
      const c = G.Interiors.CELL, f = BOCA + 0.022, hw = it.w / 2, hd = it.d / 2, pisa = new Set([c.FLOOR, c.SOLID, c.LOW]), chaoLivre = (x, z) => [[-1, -1], [1, -1], [-1, 1], [1, 1]].every(q => pisa.has(K.cellAt(p, it.lv, x + q[0] * 0.07, z + q[1] * 0.07))) && !p.items.some(i => i !== it && i.lv === it.lv && !i.noite && !i.mole && (i.parts || [i.r]).some(r => x > r[0] - 0.09 && x < r[2] + 0.09 && z > r[1] - 0.09 && z < r[3] + 0.09)) && !p.stairs.some(q => (q.lv0 === it.lv || q.lv1 === it.lv) && x > q.r[0] - 0.09 && x < q.r[2] + 0.09 && z > q.r[1] - 0.09 && z < q.r[3] + 0.09);
      const pt = (a, n0) => { const P0 = fr(a, n0); if (chaoLivre(P0[0], P0[1])) por(a, n0); };
      if (REDONDO[it.kind]) for (let i = 0; i < 72; i++) { const a = i / 72 * Math.PI * 2; pt((hw + f) * Math.cos(a), (hw + f) * Math.sin(a)); }
      else for (let a = -hw + 0.02; a <= hw - 0.02 + 1e-6; a += 0.03) { pt(a, hd + f); pt(a, -hd - f); }
    } else if (chao) { const hw = it.w / 2 - 0.13, hd = Math.max(0, it.d / 2 - 0.13); for (let a = -hw; a <= hw + 1e-6; a += 0.03) { por(a, hd); if (hd) por(a, -hd); } for (let q = -hd; q <= hd + 1e-6; q += 0.03) { por(hw, q); por(-hw, q); } }
    else { const x0 = s.x - s.w / 2 + BOCA + 0.012, x1 = s.x + s.w / 2 - BOCA - 0.012, z0 = s.z - s.d / 2 + BOCA + 0.012, z1 = s.z + s.d / 2 - BOCA - 0.012; for (let a = x0; a <= x1 + 1e-6; a += 0.03) for (let q = z0; q <= Math.max(z0, z1) + 1e-6; q += 0.03) if (!(s.avoid || NONE).some(o => Math.hypot(o[0] - a, o[1] - q) < o[2] + BOCA)) por(a, Math.min(q, Math.max(z0, z1))); }
    if (!C.length) return NONE;
    // (at a table, each before a seat, then beside those; round a mat and a fire, as far from one another as they go, the first before whoever looks in from the door)
    const E = m.roda || chao ? null : (it.spots || NONE).filter(q => q.use === 'comer').map(q => [q.x, q.z]), porta = p.entrance ? [p.entrance.x, p.entrance.z] : [it.x, it.z + 9], d2 = (q, x, z) => Math.hypot(q[2] - x, q[3] - z);
    const raio = i => { const q = Q[i], M = q.modo !== 'tigela' && G.Dentro3D.medida(POR[q.modo]); return (M ? M.w / 2 : BOCA) * (q.pequena ? PEQUENA : 1); }; // (a cloth is wider than the bowl it keeps)
    for (let i = 0; i < Q.length; i++) {
      let best = null, bd = 1e9; for (const q of C) { if (L.some((o, j) => d2(q, o[2], o[3]) < raio(i) + raio(j) + 0.012)) continue; const perto = L.length ? Math.min(...L.map(o => d2(q, o[2], o[3]))) : 9; const v = E && E.length ? (i < E.length ? d2(q, E[i][0], E[i][1]) : Math.min(...E.map(o => d2(q, o[0], o[1]))) + perto * 0.2) : L.length ? -perto : d2(q, porta[0], porta[1]); if (v < bd - 1e-9) { bd = v; best = q; } }
      if (!best) break; L.push(best);
    }
    const y = m.roda ? l.y + 0.012 : s.y; return L.map(q => ({ x: q[2], y, z: q[3], ry: Math.atan2(it.x - q[2], it.z - q[3]), on: m.roda ? 'chao' : 'tampo' }));
  }
  const POR = { fora: 'tigela-coberta', luto: 'pano-luto' }, porque = (q, m) => (q.modo === 'fora' ? `a tigela de ${q.nome}, que está ${q.onde}: o pano guarda o lugar` : q.modo === 'luto' ? `o lugar de ${q.nome}, que morreu ${q.onde}: um pano sem cor, e nenhuma tigela` : `a tigela de ${q.nome}, posta para a ceia${m.cheia ? ', que está pronta' : ''}`);
  DC.poeMesas = function (ctx, K, L, comida) {
    torneia(); if (!ctx.near) return; const D = G.Dentro3D;
    for (const m of L) {
      m.resto = m.posta ? [] : m.gente.concat(m.mortos); if (!m.posta) continue; const Q = m.gente.concat(m.mortos), A = m.it ? assentos(ctx, K, m, Q) : NONE;
      Q.forEach((q, i) => { const a = A[i]; if (!a) { m.resto.push(q); return; } const k = POR[q.modo] || (m.cheia && comida ? 'tigela-cheia' : 'tigela-casa'), e = q.pequena ? PEQUENA : 1; if (!D.medida(k)) return;
        ctx.put(k, a.x, a.y, a.z, a.ry, { lv: m.it.lv, on: a.on, it: a.on === 'tampo' ? m.it.id : null, roda: m.roda ? m.it.id : null, r: [a.x - BOCA, a.z - BOCA, a.x + BOCA, a.z + BOCA], key: `${m.it.id}/louca/${q.v}`, why: porque(q, m), s: [e, e, e], louca: q.modo, v: q.v, c: comida && k === 'tigela-cheia' ? { comida } : null }); });
    }
  };
  // (what is not laid: the pile, and by it who is away and who is gone — on the table itself, a bench, a shelf, by the fire, a chest)
  DC.canto = function (ctx, K, L) {
    if (!ctx.near) return; const D = G.Dentro3D;
    for (const m of L) {
      if (!m.resto || !m.resto.length) continue; const base = m.fogo || m.base, lv = m.base ? m.base.lv : ctx.p.entryLv || 0, em = m.resto.filter(q => q.modo === 'tigela').sort((x, y) => x.pequena - y.pequena), P0 = [];
      // (eight a pile, the big ones first)
      for (let i = 0; i < em.length; i += 8) { const Q = em.slice(i, i + 8), c = Q.filter(q => q.pequena).length; P0.push({ k: pilhaDe(Q.length - c, c), key: 'louca/pilha' + i, why: `as tigelas de ${em.length} que comem ali${m.posta ? ', sem lugar na mesa' : ', lavadas'}`, o: { louca: 'pilha', n: Q.length } }); }
      for (const q of m.resto) if (q.modo !== 'tigela') P0.push({ k: POR[q.modo], key: 'louca/' + q.v, why: porque(q, m), sc: q.pequena ? PEQUENA : 1, o: { louca: q.modo, v: q.v } });
      const mesa = !m.roda && m.it && m.it.kind !== 'esteira-comer' ? ctx.S.find(s => s.it === m.it && s.k === 'tampo') : null, outros = ['banco-fundo', 'prateleira-parede', 'bancada'].map(k => ctx.S.find(s => s.it.kind === k && s.lv === lv && m.dela(s.it) && s.room > 0.2)), arca = ctx.S.find(s => s.it.kind === 'arca' && s.lv === lv && m.dela(s.it) && s.room > 0.2);
      let falta = P0.filter(q => D.medida(q.k)); const deita = s => { if (!s || !falta.length) return; falta = falta.filter(q => !K.scatter(ctx, s, [Object.assign({}, q, mesa === s ? { at: [s.w / 2 - 0.1, -s.d / 2 + 0.1] } : null)]).length); };
      deita(mesa); outros.forEach(deita); if (falta.length && base) falta = K.near(ctx, base, falta) || NONE; deita(arca);
      if (falta.length && m.it && !m.roda && !mesa && !abertas(ctx.b, m.it).length) deita(ctx.S.find(s => s.it === m.it && s.k === 'tampo')); // (nowhere else: on the mat itself, while nobody sleeps over it)
    }
  };
})(window.G || (window.G = {}));
