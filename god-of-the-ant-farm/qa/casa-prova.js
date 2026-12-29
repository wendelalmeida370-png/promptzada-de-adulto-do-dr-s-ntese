// casa-prova: the small house of the proofs (the interiors 3, wave B: B0) — a recipe that raises the four walls of a people's house (its stuff, its
// thickness, its height and its roof: In.TRAD), as big inside as asked, with the door where it is asked and the way up asked, opens its windows where the
// picture wants them (P.janelas, D-1499), composes the picture seen from the door (P.quadro, D-1493) and opens its mats of the night (P.noite, D-1491). No building of the game is of this family: it is what the proofs, the stage and the drawings make houses
// with. Loaded by them after the game: const C = require('./casa-prova.js')(G); C.planta({ povo, W, D, u, dw, sub, casais, lugares }) → the plan
'use strict';
module.exports = function (G) {
  const In = G.Interiors; const FAM = 'prova-casa', r2 = x => Math.round(x * 100) / 100;
  // (a stacked house round a turning stair — the ínsula's storeys, §11 I0 and I1 —: q.andares of them, the stair in the same box from the street
  // to the last one, a couple's mat and two of one on each. q.x, q.y: the box's corner from the left and from the street)
  function pilha(P) {
    const q = P.rec.pv, L = P.L, t = 0.2, h0 = 2.7, h1 = 2.6; const w = q.W + 2 * t, d = q.D + 2 * t; const u0 = (L - w) / 2, v1 = L - 0.1, sh = [u0, v1 - d, u0 + w, v1], I = [sh[0] + t, sh[1] + t, sh[2] - t, sh[3] - t], c = t / 2, n = q.andares || 3;
    const eave = h0 + (n - 1) * (h1 + 0.2); P.shell = { kind: 'rect', r: sh, t, mat: 'tijolo', base: 'pedra', floors: n, eave }; P.roof = { kind: 'telha', along: 'u', h: 1.4, over: 0.42 }; P.roofGeo = { kind: 'telha', along: 'u', eave, rise: 1.4, R: sh };
    const anel = (lv, h) => P.walls4(lv, [sh[0] + c, sh[1] + c, sh[2] - c, sh[3] - c], t, h, 1, 'parede'); P.level(0, 0, h0, 'piso', I); P.entryLv = 0; P.outer = anel(0, h0);
    for (let k = 1; k < n; k++) { P.level(k, h0 + 0.2 + (k - 1) * (h1 + 0.2), h1, 'andar', I); const O = anel(k, h1); P.hole(O.frente, P.wlen(O.frente) * 0.3, 0.9, 1.2, 0.9, 'janela'); }
    const f = P.outer.frente, door = P.door(f, P.atOf(f, [I[0] + q.u, sh[3] - c]), q.dw, 2.0, -1, 'rua', 1, 'porta', 0); P.entrance = { door, u: I[0] + q.u, v: sh[3], w: q.dw, lv: 0 }; if (P.inside()) return;
    const S = []; for (let k = 0; k < n; k++) S.push(P.room(k, k ? 'quarto' : 'lar', I)); const x = q.x || 0, y = q.y === undefined ? 1 : q.y, e = q.mao < 0;
    for (let k = 0; k + 1 < n; k++) { const x0 = e ? q.W - x - 1.34 : x; const r = [I[0] + x0, I[3] - y - 1.7, I[0] + x0 + 1.34, I[3] - y]; if (!P.volta(k, k + 1, [{ r, du: 0, dv: -1, mao: e ? -1 : 1 }])) P.errs.push('não cabe a escada de volta (piso ' + k + ')'); }
    let falta = q.lugares === undefined ? 14 : q.lugares; for (let k = 0; k < n && falta > 0; k++) for (const it of P.noite(k, S[k], { casais: 1, lugares: Math.min(4, falta) })) falta -= it.kind === 'esteira-casal' ? 2 : 1;
  }
  function receita(P) {
    if (P.rec.pv.sub === 'volta') { pilha(P); return; }
    // (the walls, the heights and the roof are the people's own — In.TRAD, a hut's thinner walls —, as the houses' recipe raises them; the wall thinner still only where
    // the lot would not hold the room asked. In one same room of mud 2.70 m high with no window, as these houses were, the trunk stopped short of the beam and nothing hung was
    // ever in a window's way: they proved a house the game does not have — L-2904e)
    const q = P.rec.pv, L = P.L, tr = In.TRAD[P.rec.c] || {}, hut = P.rec.t === 'hut', t = r2(Math.min((hut ? tr.hutT : tr.t) || 0.2, (L - 0.2 - Math.max(q.W, q.D)) / 2)), h0 = q.h0 || tr.h0 || 2.7, h1 = tr.h1 || 2.3; const w = q.W + 2 * t, d = q.D + 2 * t; const u0 = (L - w) / 2, v1 = L - 0.1; const sh = [u0, v1 - d, u0 + w, v1], I = [sh[0] + t, sh[1] + t, sh[2] - t, sh[3] - t];
    const jir = q.sub === 'jirau', dois = q.sub === 'lanco', tel = q.sub === 'telhado'; const eave = h0 + (dois ? 0.2 + h1 : 0), mat = hut && tr.hutT < tr.t ? (tr.mat === 'tabua' ? 'tabua' : 'pau-a-pique') : tr.mat || 'taipa';
    P.shell = { kind: 'rect', r: sh, t, mat, base: 'pedra', floors: dois ? 2 : 1, eave }; const kind = tel ? 'plano' : (hut || (jir && tr.roof === 'plano')) && tr.hutRoof ? tr.hutRoof : tr.roof || 'duas-aguas';
    const rise = kind === 'plano' ? 0 : Math.min(4.6, d * (tr.roofK && !hut ? tr.roofK : (kind === 'turfa' ? 0.76 : kind === 'palha' ? 1.05 : 0.8) * 0.82)); P.roof = { kind, along: 'u', h: r2(rise), over: kind === 'plano' ? 0 : 0.42 }; P.roofGeo = { kind, along: 'u', eave, rise, R: sh };
    P.level(0, 0, h0, 'piso', I); P.entryLv = 0; const c = t / 2, ring = lv => P.walls4(lv, [sh[0] + c, sh[1] + c, sh[2] - c, sh[3] - c], t, lv ? h1 : h0, 1, 'parede'); P.outer = ring(0);
    if (dois) { P.level(1, h0 + 0.2, h1, 'andar', I); const O = ring(1); for (const k of ['frente', 'fundo']) P.window(O[k], P.wlen(O[k]) / 2, 0.6, 0.9, 0.95); }
    const T = [sh[0] + 0.14, sh[1] + 0.14, sh[2] - 0.14, sh[3] - 0.14]; if (tel) { P.level(1, eave + 0.25, 2.2, 'terraco', T); P.walls4(1, [sh[0] + 0.07, sh[1] + 0.07, sh[2] - 0.07, sh[3] - 0.07], 0.14, 0.9, 1, 'parapeito'); }
    const jd = In.jirauDe(q.D), area = [I[0], I[1], I[2], I[3] - jd]; if (jir) P.level(1, eave - 0.25, 1.2, 'jirau', area);
    const f = P.outer.frente; const door = P.door(f, P.atOf(f, [I[0] + q.u, sh[3] - c]), q.dw, 2.0, -1, 'rua', 1, 'porta', 0); P.entrance = { door, u: I[0] + q.u, v: sh[3], w: q.dw, lv: 0 };
    if (q.jan !== 0) P.janelas(P.rec.c, q.sub, { jir: jd }); // (as any recipe of a house with a picture asks its windows; q.jan 0: none)
    if (P.inside()) return;
    const lar = P.room(0, 'lar', I); let cima = null;
    if (dois) cima = P.room(1, 'quarto', I); if (tel) cima = P.room(1, 'terraco', T, 1);
    let rail = null; if (jir) {
      cima = P.room(1, 'leitos', area); const y = eave - 0.25; P.headAt = (lv, u, v) => (lv === 1 ? In.roofY(P.roofGeo, u, v) - 0.25 - y : 9); P.under = lv => (lv === 0 ? [area] : []);
      P.headOK = (lv, r, k) => { if (lv !== 1) return true; const h = [[r[0], r[1]], [r[2], r[1]], [r[0], r[3]], [r[2], r[3]]].map(p => P.headAt(1, p[0], p[1])); return In.ITEMS[k].low ? Math.max(...h) >= 0.9 && Math.min(...h) >= 0.3 : Math.min(...h) >= In.ITEMS[k].h + 0.15; };
      rail = P.wall(1, [I[2], area[3]], [I[0], area[3]], 0.06, 0.9, 0, 'guarda-corpo');
    }
    const Q = P.quadro(P.rec.c, q.sub, { lv: 0, room: lar, lv1: 1, jir: jd, casais: q.casais || 0, lugares: q.sub === 'terreo' ? q.lugares : 0 }); if (!Q) { P.errs.push('sem composição: não cabe ' + P.naoCabe); return; }
    if (jir) { const s = P.stairs[P.stairs.length - 1]; P.hole(rail, P.atOf(rail, [(s.r[0] + s.r[2]) / 2, area[3]]), 0.72, 0.9, 0, 'vao'); }
    P.noites((cima !== null ? [[1, cima]] : []).concat([[0, lar]]), { casais: q.casais || 0, lugares: q.lugares });
  }
  if (!In.FAMS[FAM]) In.addFamilies([{ id: FAM, H: 'prova', V: 'casa', S: FAM, name: 'A casa das provas', can: () => 'só das provas', build: receita }]);
  let id = 700000; const POVOS = ['romano', 'grego', 'egipcio', 'asteca', 'nordico', 'classico'];
  const lote = q => ({ id: q.id || ++id, type: q.t || 'house', style: q.povo, x: q.x || 8, y: q.y || 8, w: q.n || 1, h: q.n || 1, built: true });
  const reg = (q, b) => ({ v: In.REC_V, f: FAM, r: 0, t: b.type, u: In.TYPES[b.type].use, s: q.lado || 'S', o: (1 << b.w) - 1, c: q.povo, e: 3, k: 'ae', cl: 't', fl: 0, d: 2, w: q.riq || 0, pw: 0, h: [], m: 0, fx: [], dr: {}, hh: 0, nm: 0, vz: 0, ab: 0, pv: q });
  const planta = (q, b) => { b = b || lote(q); b.ip = reg(q, b); const k = In.TRIES; In.TRIES = 1; try { return In.makeFam(b, b.ip, FAM); } finally { In.TRIES = k; } }; // (the same in every attempt: one is enough)
  // ---- in a world: a proof house put up by the hand on a lot of a town, dry and flat, its front to a tile of the street one walks on ----
  const sim = f => { G.inSim++; try { return f(); } finally { G.inSim--; } }; const N0 = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] };
  function ergue(q, set) {
    const S = G.S, N = G.N, W = G.W, cx = Math.floor(set.cx), cy = Math.floor(set.cy), n = q.n || 1, lado = q.lado || 'S', d = N0[lado]; let best = null;
    const livre = (x, y) => { const i = y * N + x; return W.inb(x, y) && !S.occ[i] && !S.wall[i] && S.type[i] >= G.T.SAND && !(S.fire[i] > 0); };
    for (let r = 1; r <= 24 && !best; r++) for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) {
      if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue; const x = cx + dx, y = cy + dy; if (x < 6 || y < 6 || x + n >= N - 6 || y + n >= N - 6) continue; let ok = true;
      for (let j = -1; j <= n && ok; j++) for (let i = -1; i <= n; i++) if (!livre(x + i, y + j)) { ok = false; break; } if (!ok || !livre(x + d[0] * (d[0] > 0 ? n + 1 : 2), y + d[1] * (d[1] > 0 ? n + 1 : 2))) continue;
      const sl = W.slope(x - 1, y - 1, n + 2, n + 2); if (sl <= (q.slope || 0.6) && (!best || sl < best.sl)) best = { sl, x, y }; }
    if (!best) return null; const { x, y } = best;
    for (let j = -1; j <= n; j++) for (let i = -1; i <= n; i++) { const k = (y + j) * N + x + i; const t = S.trees.get(S.treeAt[k]); if (t) sim(() => G.Nature.removeTree(t)); const b = S.bushes.get(S.objAt[k]); if (b) sim(() => G.Nature.removeBush(b)); const r = S.rocks.get(S.objAt[k]); if (r) sim(() => G.Nature.removeRock(r)); }
    const b = sim(() => G.Village.addBuilding(q.t || 'house', x, y, set.id, true)); return b && veste(b, q);
  }
  // (a small building that already stands made a house of the proofs: its lot, its people and its side of the street stay)
  const veste = (b, q) => { if (q.povo) b.style = q.povo; b.ip = reg(q, b); G.W.touchWalk(); return b; };
  // ---- the streets of a town: ten neighbours of its small houses with people in them, the ten nearest of each home, and what they have (the coins of the
  // book and what the cloth and the pots at home are worth a head): the richest ten and the poorest of each people — [{ povo, casas: [ids], tem, rica }]
  function ruas(o) {
    o = o || {}; const S = G.S, n = o.n || 10, D = G.Depot, T = o.tipos || ['hut', 'house', 'sobrado', 'barraco']; const civ = b => b.style || ((G.Fac.ofSet(b.set) || {}).civ) || 'classico';
    const H = [...S.buildings.values()].filter(b => b.built && T.includes(b.type) && In.has(b)).sort((a, c) => a.id - c.id), mora = new Map(); for (const v of S.villagers.values()) if (v.home) mora.set(v.home, (mora.get(v.home) || 0) + 1);
    const tem = b => { const w = 'h:' + b.id; return (D.get(w, 'moedas') + 4 * D.get(w, 'tecido') + 2 * D.get(w, 'ceramica')) / Math.max(1, mora.get(b.id) || 1); }; const out = [], P = o.povos || [...new Set(H.map(civ))].sort();
    for (const povo of P) { const L = H.filter(b => civ(b) === povo && mora.get(b.id)); if (L.length < n) { if (L.length >= 4) out.push({ povo, casas: L.map(b => b.id), tem: 0, rica: 0, poucas: 1 }); continue; } const G1 = [];
      for (const b of L) { const V = L.filter(c => c.set === b.set).map(c => [Math.hypot(c.x - b.x, c.y - b.y), c.id, c]).sort((x, y) => x[0] - y[0] || x[1] - y[1]).slice(0, n); if (V.length < n || V[n - 1][0] > (o.raio || 16)) continue; G1.push({ povo, casas: V.map(q => q[1]).sort((x, y) => x - y), tem: V.reduce((a, q) => a + tem(q[2]), 0) / n }); }
      G1.sort((a, c) => c.tem - a.tem || a.casas[0] - c.casas[0]); if (!G1.length) continue; out.push(Object.assign({ rica: 1 }, G1[0])); const pobre = G1.slice().reverse().find(q => !q.casas.some(i => G1[0].casas.includes(i))); if (pobre) out.push(Object.assign({ rica: 0 }, pobre)); }
    return out;
  }
  return { FAM, POVOS, lote, reg, planta, ergue, veste, ruas, sim };
};
