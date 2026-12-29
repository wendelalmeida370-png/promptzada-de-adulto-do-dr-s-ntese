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
  DC.sig = function (b, p) { if (!regua(p)) return ''; const q = DC.de(b); if (!q) return ''; const D = G.Dentro3D; return `#o${q.v}${q.oficio}${q.k || q.fios.map(k => (k ? k.slice(-3) : '-')).join('')}${q.mat || ''}${D && D.ready && D.ready('casa') ? 1 : 0}`; };
  DC.pendura = function (ctx, K) {
    const it = regua(ctx.p), q = it ? DC.de(ctx.b) : null; if (!q || !K.ganchos) return; const L = K.ganchos(ctx, it), D = G.Dentro3D; if (!L.length) return;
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
    if (q.k) poe(q.k, 0, q.k); else q.fios.forEach((k, i) => { if (k) poe(k, (i - 2) * PASSO * s, i); });
  };
})(window.G || (window.G = {}));
