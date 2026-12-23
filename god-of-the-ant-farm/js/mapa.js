'use strict';
// ============================================================
//  mapa: o que um povo sabe do mundo, posto num mapa (D-1390; planos/mapa.md §4.1).
//
//  Puro: só lê o mundo — não escreve nada nele, não tira de acaso nenhum,
//  não sabe o que é uma tela nem quem olha. Quem desenha (js/mapa-arte.js,
//  js/mapa-planta.js, a mão de cada povo), quem mostra (js/mapa3d.js, js/mapa-ui.js)
//  e, um dia, o comandante e o mercador do mundo perguntam aqui.
//
//    Ma.reino(fid, asp)        a janela do reino; Ma.cidade(set, asp, fid) a de uma cidade
//                              cuja planta o povo tem (Ma.temPlanta) — ou null
//        J { fid, set, escala, x0, y0, w, h, asp }   em casas do mundo (4 m)
//    Ma.camada(id, { ord, nome, escalas, liga, viva, le(J, o), sig(J, o) })   uma parte do mapa.
//        ord: a ordem da lista; liga: a tela liga e desliga; viva: anda sozinha (fora da pintura
//        e da assinatura); le → as feições dela. o: a olhada — o que várias camadas perguntam,
//        feito uma vez: o.casas(), o.sabida(x, y), o.predios()… (veja Olhada)
//    Ma.le(J, { camadas, ate }) → L { J, dia, terra, camadas: { id: [feição…] } }: JSON puro; guardado
//        e lido de novo, a folha se pinta igual. camadas: só essas; ate: um dia — o que já tinha nascido
//    Ma.lendo(J, o)            o mesmo, em fatias (um gerador: return → L); o le de uma camada pode ser um gerador
//    Ma.dias(L)                os dias em que alguma coisa de L nasceu, do primeiro ao último; Ma.ate(L, dia) o mesmo L só com o que
//                              já havia naquele dia, sem ler o mundo outra vez (o ate do Ma.le, sobre dados)
//    Ma.sig(J)                 um texto que muda quando a pintura mudaria
//    Ma.em(L, x, y, r)         as feições sob um ponto do mundo, a mais de cima primeiro
//    Ma.diz(f)                 { nome, linhas } o que se diz dela, só com o que a feição leva
//    Ma.abre(L)                a terra de um L outra vez em números (D, o que o desenho risca)
//    Ma.risque(D)              as linhas dela (R: a costa, as águas, os rios, os montes, as matas)
//
//  Uma feição: { c a camada, k o que é, id, x, y, w, h (o lote, em casas) ou pts (uma linha),
//  t o grau, est '' | 'obra' | 'ruina' | 'fogo', dir o lado da porta (N S E W), cultura, sinal,
//  nasceu o dia, nome, meu, povo, cor, v 0–1 do id, sabe { de: 'seu' | 'visto' | 'boato', dia } }.
//  Os k: planos/mapa.md e o quadro K abaixo (todo tipo de G.BDEF tem o seu: regra 842).
// ============================================================
(function (G) {
  const Ma = G.Mapa = {}; const T = G.T, SEA = G.SEA;
  const clamp = (v, a, b) => (v < a ? a : v > b ? b : v), mix = (a, b, t) => a + (b - a) * t; const passo = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const H = (a, b, c) => G.hash(Math.imul(a | 0, 7919) + Math.imul(b | 0, 104729) + (c | 0)); // (0–1, of the place alone)
  Ma.passo = passo; Ma.H = H; Ma.mix = mix; Ma.clamp = clamp;
  const tudo = g => { let r; do r = g.next(); while (!r.done); return r.value; }; Ma.tudo = tudo;

  // what each people draws its world on, the first of these it has (D-440): the hide scraped thin, the pith of the river's reed, the bark beaten
  // flat, the clay it fires — or a board of the wood that every people fells
  const SUPORTE = { grego: ['couro'], egipcio: ['papiro', 'couro'], romano: ['couro'], asteca: ['amate'], nordico: ['couro'], classico: ['barro'] };
  Ma.suporte = function (fid) { const f = G.Fac.get(fid), O = G.Origem; for (const m of SUPORTE[(f && f.civ) || 'classico'] || SUPORTE.classico) if (O && O.matOK && O.matOK(fid, m)) return m; return 'madeira'; };
  const COR = q => { const c = G.Fac.COLORS && G.Fac.COLORS[q.color]; return typeof c === 'string' ? c : (c && (c.hex || c.c || c.main)) || '#a33d2a'; };
  const vive = s => s && !s.ruin && !s.dead && s.cx !== undefined; Ma.vive = vive;
  const saber = fid => { const S = G.S; return (S.know && S.know[fid]) || null; };

  // ------------------------------ the windows ------------------------------
  // the towns a people knows: its own, and those of a people it has met (nothing is made by asking: the relations are read where they are,
  // G.Fac.rel would make the one that is missing); a ruin is nobody's
  Ma.casas = function (fid) {
    const S = G.S, f = G.Fac.get(fid), KN = saber(fid), out = []; if (!f) return out; const conhece = o => { const r = f.rel && f.rel[o.id]; return !!(r && r.met) || !!(KN && KN.f && KN.f[o.id]); };
    for (const s of S.settlements.values()) { if (!vive(s)) continue; const o = G.Fac.ofSet(s.id || s); if (!o) continue; const meu = o.id === fid; if (!meu && !conhece(o)) continue; const cap = o.capital === s.id;
      out.push({ id: s.id, x: s.cx, y: s.cy, t: s.tier || 0, cap, meu, cor: COR(o), povo: o.civ, r: s.radius || 6, desde: s.founded }); } return out;
  };
  // the realm: the people's towns with room around, the towns it knows within reach, the whole world at most
  Ma.reino = function (fid, asp, casas) {
    if (!G.S || !G.Fac.get(fid)) return null; const N = G.N; asp = asp || 1.4; casas = casas || Ma.casas(fid); const meus = casas.filter(c => c.meu); if (!meus.length) return null;
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; const cabe = (x, y, r) => { x0 = Math.min(x0, x - r); y0 = Math.min(y0, y - r); x1 = Math.max(x1, x + r); y1 = Math.max(y1, y + r); }; for (const c of meus) cabe(c.x, c.y, Math.max(16, c.r + 8));
    // (the towns of others, the nearest first, while the sheet is not wider than the world for their sake: the larger the tile, the better its own houses are read)
    const longe = c => Math.min(...meus.map(m => Math.hypot(c.x - m.x, c.y - m.y))); for (const [d, c] of casas.filter(c => !c.meu).map(c => [longe(c), c]).sort((a, b) => a[0] - b[0] || a[1].id - b[1].id)) { if (d > N * 0.34) break; const v = [x0, y0, x1, y1]; cabe(c.x, c.y, 9); if (Math.max(x1 - x0, (y1 - y0) * asp) > N * 1.12) [x0, y0, x1, y1] = v; }
    let w = Math.max(x1 - x0, 64), h = Math.max(y1 - y0, 64 / asp); if (w / h < asp) w = h * asp; else h = w / asp; const mxw = N * 1.12; if (w > mxw * Math.max(1, asp)) { w = mxw * Math.max(1, asp); h = w / asp; } if (h > mxw) { h = mxw; w = h * asp; }
    const meio = (a, b, l) => { const m = (a + b) / 2; return l >= N ? (N - l) / 2 : clamp(m - l / 2, -4, N + 4 - l); }; return { fid, set: 0, escala: 'reino', x0: meio(x0, x1, w), y0: meio(y0, y1, h), w, h, asp };
  };
  // whose plan of a town a people has: of its own; one day, of the one a spy brings (planos/mapa.md §3)
  Ma.temPlanta = (fid, set) => { const o = G.Fac.ofSet(set && set.id ? set.id : set); return !!o && o.id === fid; };
  // a town: all that is its own — the buildings, the walls — with some country round, inside the sheet's border (MOLDURA of the width, each side)
  Ma.MOLDURA = 0.046; Ma.MINIMO = 40; Ma.CAMPO = 2.5;
  Ma.cidade = function (set, asp, fid) {
    const S = G.S, N = G.N, id = set && set.id ? set.id : set, s = S && S.settlements.get(id); if (!vive(s)) return null; const o = G.Fac.ofSet(id); if (!o) return null; fid = fid || o.id; if (!Ma.temPlanta(fid, id)) return null; asp = asp || 1.4;
    let x0 = s.cx - 4, y0 = s.cy - 4, x1 = s.cx + 4, y1 = s.cy + 4; const cabe = (x, y, w, h) => { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x + w); y1 = Math.max(y1, y + h); }; for (const b of S.buildings.values()) if (b.set === id) cabe(b.x, b.y, b.w, b.h); for (const m of S.walls || []) if (m.set === id) for (const i of m.tiles) cabe(i % N, (i / N) | 0, 1, 1);
    const m = Ma.MOLDURA * 2, L = x1 - x0 + 2 * Ma.CAMPO, A = y1 - y0 + 2 * Ma.CAMPO; let w = Math.max(L / (1 - m), A / (1 / asp - m), Ma.MINIMO, Ma.MINIMO / 1.5 * asp); w = Math.ceil(w); const h = w / asp;
    return { fid, set: id, escala: 'cidade', x0: (x0 + x1 - w) / 2, y0: (y0 + y1 - h) / 2, w, h, asp };
  };

  // ------------------------------ one look at the world ------------------------------
  // what several layers ask, worked out once and thrown away with the look (nothing is kept from one to the next: the world may have changed)
  function Olhada(J, q) { this.J = J; this.q = q || {}; this.m = {}; }
  const uma = (k, f) => function () { return k in this.m ? this.m[k] : (this.m[k] = f.call(this)); };
  Olhada.prototype = {
    dentro(x, y) { const J = this.J; return x > J.x0 && y > J.y0 && x < J.x0 + J.w && y < J.y0 + J.h; },
    toca(x, y, w, h) { const J = this.J; return x + w > J.x0 && y + h > J.y0 && x < J.x0 + J.w && y < J.y0 + J.h; },
    casas: uma('casas', function () { return Ma.casas(this.J.fid); }),
    // (the state of each land by its number, as G.Know keeps it; the one where one of its towns stands is home)
    regs: uma('regs', function () { const K = G.Know, KN = saber(this.J.fid), regs = K ? K.regions() : [], est = new Uint8Array(regs.length + 1); if (K) for (const r of regs) { const e = KN && KN.r[r.key]; est[r.idx] = e ? e.s : 0; } for (const c of this.casas()) { if (!c.meu) continue; const r = K && K.at(Math.floor(c.x), Math.floor(c.y)); if (r) est[r.idx] = 5; } return est; }),
    reg(x, y) { if (!G.Know) return 5; const i = G.Know.compAt(y * G.N + x); return i >= 0 ? this.regs()[i] : 0; },
    // (a tile whose ground the people has seen: the lands it knows, never the inside of another's town — where two towns touch, each has the tiles nearer to it)
    sabida(x, y) { const X = Math.floor(x), Y = Math.floor(y); if (X < 0 || Y < 0 || X >= G.N || Y >= G.N || this.reg(X, Y) < 2) return false; let seu = 1e9, dele = 1e9; for (const c of this.casas()) { const d = Math.hypot(c.x - x, c.y - y); if (c.meu) seu = Math.min(seu, d); else if (d < c.r * 0.8) dele = Math.min(dele, d); } return dele > 1e8 || seu <= dele; },
    // (the people's own buildings that touch the window, whatever town of its they are of)
    predios: uma('predios', function () { const out = [], S = G.S, meu = new Map(); for (const b of S.buildings.values()) { let m = meu.get(b.set); if (m === undefined) { const o = G.Fac.ofSet(b.set); meu.set(b.set, m = !!o && o.id === this.J.fid); } if (m && this.toca(b.x, b.y, b.w, b.h)) out.push(b); } return out.sort((a, b) => a.id - b.id); }),
    // (the day of a thing that keeps only its number: they are given in the order of the days, so it is the day of the building before it)
    dia(id) { const L = this.m.dias || (this.m.dias = [...G.S.buildings.values()].filter(b => b.born !== undefined).map(b => [b.id, b.born]).sort((a, b) => a[0] - b[0])); let a = 0, z = L.length; while (a < z) { const k = (a + z) >> 1; if (L[k][0] <= id) a = k + 1; else z = k; } return a ? L[a - 1][1] : undefined; },
    // (a tile of a deck is a bridge where there is water under it or by it; over dry ground it is street, however it was laid)
    ponte(i) { const S = G.S, N = G.N, t = S.type; return S.road[i] === 3 && (t[i] <= T.RIVER || t[i + 1] <= T.RIVER || t[i - 1] <= T.RIVER || t[i + N] <= T.RIVER || t[i - N] <= T.RIVER); },
    seu() { return this.m.seu || (this.m.seu = { de: 'seu', dia: G.S.day }); },
    // (the sea its own have seen: by the squares of eight tiles their ships remember, and the water before their towns)
    mar(x, y) { const N = G.N, X = Math.floor(x), Y = Math.floor(y); if (X < 0 || Y < 0 || X >= N || Y >= N) return false; const M = this.m.mar || (this.m.mar = new Map()), C = 8, NC = Math.ceil(N / C), k = Math.floor(Y / C) * NC + Math.floor(X / C); let v = M.get(k); if (v === undefined) { const KN = saber(this.J.fid), cx = (X - X % C) + C / 2, cy = (Y - Y % C) + C / 2; M.set(k, v = !!(KN && KN.c && KN.c[k]) || this.casas().some(c => c.meu && Math.hypot(c.x - cx, c.y - cy) < 26)); } return v; },
    visto(oid) { const KN = saber(this.J.fid), e = KN && KN.f && KN.f[oid]; const r = (G.Fac.get(this.J.fid).rel || {})[oid]; const d = typeof e === 'number' ? e : e ? e.d : r && typeof r.met === 'number' ? r.met : undefined; return d === undefined || d === null ? { de: 'visto' } : { de: 'visto', dia: d }; },
  };

  // ------------------------------ the ground ------------------------------
  // D: { fid, povo, base, cor, N, x0, y0, w, h, gw, gh, hmx, fio (where the river's edge is), and by cell ter (land, −1…1 about the shore), rio, alt (metres
  // over the sea), mata, neve, visto (0–1, how well this place is known), mar (0–1, the sea seen) }
  // The realm's: each tile blurred by its neighbours, so a shore is a line, not a stair. A town's: as sharp as the tiles, on a finer grid (a
  // river one tile wide is one tile wide on the plan), the stair taken out of the line by the hand (risque)
  Ma.GRADE = { reino: 176, cidade: 240 };
  function* terra(J, o) {
    const S = G.S, N = G.N, f = G.Fac.get(J.fid), { x0, y0, w, h, fid } = J, casas = o.casas(), meus = casas.filter(c => c.meu), KN = saber(fid), perto1 = J.escala === 'cidade';
    const gw = Ma.GRADE[J.escala] || 176, gh = Math.max(24, Math.round(gw / J.asp)), n = gw * gh; const D = { fid, escala: J.escala, povo: f.civ || 'classico', base: Ma.suporte(fid), N, x0, y0, w, h, gw, gh, fio: perto1 ? 0.46 : 0.3, ter: new Float32Array(n), rio: new Float32Array(n), alt: new Float32Array(n), mata: new Float32Array(n), neve: new Float32Array(n), visto: new Float32Array(n), mar: new Float32Array(n), casas, vias: [], marcos: [], cor: COR(f) };
    const inb = (x, y) => x >= 0 && y >= 0 && x < N && y < N; const V = N + 1; const L1 = new Float32Array(N * N), R1 = new Float32Array(N * N); for (let i = 0; i < N * N; i++) { L1[i] = S.type[i] > T.SEA ? 1 : 0; R1[i] = S.type[i] === T.RIVER ? 1 : 0; } yield;
    const turva = A => { if (perto1) return A; const M = new Float32Array(N * N), B = new Float32Array(N * N); for (let y = 0, k = 0; y < N; y++) for (let x = 0; x < N; x++, k++) M[k] = ((x ? A[k - 1] : 0) + 2 * A[k] + (x < N - 1 ? A[k + 1] : 0)) / 4; for (let y = 0, k = 0; y < N; y++) for (let x = 0; x < N; x++, k++) B[k] = ((y ? M[k - N] : 0) + 2 * M[k] + (y < N - 1 ? M[k + N] : 0)) / 4; return B; }; // (along, then down)
    const LB = turva(L1); yield; const RB = turva(R1); yield; const le = (A, x, y) => { x -= 0.5; y -= 0.5; const i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j; if (i < 0 || j < 0 || i >= N - 1 || j >= N - 1) { const q = (p, r) => (inb(p, r) ? A[r * N + p] : 0); return (q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b; } const k = j * N + i; return (A[k] * (1 - a) + A[k + 1] * a) * (1 - b) + (A[k + N] * (1 - a) + A[k + N + 1] * a) * b; };
    const C = 8, cells = KN && KN.c ? KN.c : {}, NC = Math.ceil(N / C); const dist = (c, x, y) => { const a = c.x - x, b = c.y - y; return Math.sqrt(a * a + b * b); }; const viu = (x, y) => { let m = 0; for (const c of meus) { const d = dist(c, x, y); if (d < 30) m = Math.max(m, 1 - passo(12, 30, d)); } if (m >= 1) return m; const cx = Math.floor(x / C), cy = Math.floor(y / C); for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { if (cx + i < 0 || cy + j < 0 || cx + i >= NC) continue; if (cells[(cy + j) * NC + cx + i]) { const d = Math.hypot((cx + i + 0.5) * C - x, (cy + j + 0.5) * C - y); m = Math.max(m, 1 - passo(C * 0.5, C * 1.5, d)); } } return m; };
    // (what depends on the tile alone — the lands known about it, the woods, the snow — is worked out once a tile, not once a cell)
    const TE = new Map(); const casa = (X, Y) => { const k = Y * N + X; let q = TE.get(k); if (q) return q; let e = 0, m = 0, c = 0; for (let b = -1; b < 2; b++) for (let a = -1; a < 2; a++) if (inb(X + a, Y + b)) { e = Math.max(e, o.reg(X + a, Y + b)); c++; if (S.treeAt[(Y + b) * N + X + a]) m++; } TE.set(k, q = { e, mata: m / c, neve: S.temp ? 1 - S.temp[k] / 255 : 0, alt: S.H[Y * V + X] - SEA }); return q; };
    let hmx = 1; for (let j = 0; j < gh; j++) { if (j % 8 === 7) yield; for (let i = 0; i < gw; i++) {
      const k = j * gw + i, x = x0 + (i + 0.5) / gw * w, y = y0 + (j + 0.5) / gh * h, X = Math.floor(x), Y = Math.floor(y), q = inb(X, Y) ? casa(X, Y) : null; let t = le(LB, x, y) * 2 - 1, sb = 0;
      if (q && t > -0.6) { const e = q.e; let d = 1e9; for (const c of casas) d = Math.min(d, dist(c, x, y) * (c.meu ? 1 : 1.6)); const perto = 1 - passo(14, 70, d); sb = e >= 5 ? 0.35 + 0.65 * perto : e === 4 ? 0.8 : e === 3 ? 0.55 : e === 2 ? 0.25 : 0; if (e < 2) t = -1; }
      D.ter[k] = t; D.visto[k] = sb; D.rio[k] = le(RB, x, y); const a = q ? q.alt : 0; D.alt[k] = Math.max(0, a); if (t > 0) hmx = Math.max(hmx, a); D.mar[k] = perto1 && t >= 1 ? 1 : viu(x, y); // (how well the sea is seen: on a town's plan, asked only by the water)
      if (q && t > 0) { D.mata[k] = q.mata; D.neve[k] = q.neve; } } }
    yield; D.hmx = hmx; return D;
  }
  // (the ground as text, small: a letter a cell, 64 steps from a to b, a run of the same as ~ its letter, its length and a dot)
  const AB = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/', DE = {}; for (let i = 0; i < 64; i++) DE[AB[i]] = i;
  Ma.dobra = function (A, a, b) { let s = ''; const m = 63 / (b - a), N = A.length, Q = new Uint8Array(N); for (let i = 0; i < N; i++) { const v = Math.round((A[i] - a) * m); Q[i] = v < 0 ? 0 : v > 63 ? 63 : v; } for (let i = 0; i < N;) { const v = Q[i], c = AB[v]; let n = 1; while (i + n < N && Q[i + n] === v) n++; if (n > 4) s += '~' + c + n.toString(36) + '.'; else s += c.repeat(n); i += n; } return s; };
  Ma.desdobra = function (s, n, a, b) { const A = new Float32Array(n); let i = 0; const v = c => a + DE[c] / 63 * (b - a); for (let p = 0; p < s.length && i < n; p++) { if (s[p] === '~') { const f = s.indexOf('.', p); const q = parseInt(s.slice(p + 2, f), 36), z = v(s[p + 1]); A.fill(z, i, i + q); i += q; p = f; } else A[i++] = v(s[p]); } return A; };
  const PLANOS = { ter: [-1, 1], rio: [0, 1], alt: [0, 0], mata: [0, 1], neve: [0, 1], visto: [0, 1], mar: [0, 1] }; // (alt: to the highest there is)
  function* guarda(D) { const o = { gw: D.gw, gh: D.gh, fio: D.fio, hmx: +D.hmx.toFixed(2), N: D.N, povo: D.povo, base: D.base, cor: D.cor }; for (const k in PLANOS) { o[k] = Ma.dobra(D[k], PLANOS[k][0], PLANOS[k][1] || o.hmx); yield; } return o; }
  Ma.abre = function (L) {
    const J = L.J, t = L.terra, n = t.gw * t.gh; const D = { fid: J.fid, set: J.set, escala: J.escala, x0: J.x0, y0: J.y0, w: J.w, h: J.h, gw: t.gw, gh: t.gh, fio: t.fio, hmx: t.hmx, N: t.N, povo: t.povo, base: t.base, cor: t.cor, vias: [], marcos: [], L }; for (const k in PLANOS) D[k] = Ma.desdobra(t[k], n, PLANOS[k][0], PLANOS[k][1] || t.hmx);
    return veste(D, L);
  };
  // (the ground with what stands on it: the towns and the roads as the drawing asks for them, and L itself)
  function veste(D, L) { const C = L.camadas || {}; D.L = L; D.casas = (C.cidades || []).map(f => ({ id: f.id, x: f.x, y: f.y, t: f.t, cap: !!f.cap, meu: !!f.meu, cor: f.cor, povo: f.povo, r: f.r })); D.meus = D.casas.filter(c => c.meu); if (D.escala === 'reino') D.vias = (C.ruas || []).filter(f => f.via).map(f => f.pts); return D; }
  // the roads of the realm: outside the streets of a town, from tile to tile, each drawn a little to the middle of its neighbours
  const VZ = [[1, 0], [0, 1], [-1, 0], [0, -1], [1, 1], [-1, 1], [-1, -1], [1, -1]];
  function vias(o) {
    const S = G.S, N = G.N, casas = o.casas(), out = []; const E = new Uint8Array(N * N); const naRua = (x, y) => casas.some(c => Math.hypot(c.x - x, c.y - y) < c.r * 0.8); const DE = out.casas = new Set(); // (the tiles they go over) for (let y = 1; y < N - 1; y++) for (let x = 1; x < N - 1; x++) if (S.road[y * N + x] && o.dentro(x, y) && !naRua(x + 0.5, y + 0.5) && o.sabida(x, y)) E[y * N + x] = 1;
    const lisa = i => { const x = i % N, y = (i / N) | 0; let a = x + 0.5, b = y + 0.5, c = 1; for (const [p, q] of VZ) if (E[(y + q) * N + x + p]) { a += x + p + 0.5; b += y + q + 0.5; c++; } return [a / c, b / c]; };
    for (let i = 0; i < N * N; i++) if (E[i] === 1) { const cam = [i]; E[i] = 2; let a = i; for (let g = 0; g < 400; g++) { const x = a % N, y = (a / N) | 0; let p = -1; for (const [u, v] of VZ) { const j = (y + v) * N + x + u; if (E[j] === 1) { p = j; break; } } if (p < 0) break; E[p] = 2; cam.push(p); a = p; } const a0 = lisa(cam[0]), b0 = lisa(cam[cam.length - 1]), vai = Math.hypot(b0[0] - a0[0], b0[1] - a0[1]); if (vai > 7 && cam.length < vai * 1.9) { out.push(cam.map(lisa)); for (const q of cam) DE.add(q); } } // (a way that goes somewhere: not the streets of a town, wound upon themselves)
    return out;
  }
  // the realm's sheet of the council's table (js/mapa3d.js), in steps: the same as Ma.lendo gives, its ground left in numbers, and the pieces on it
  Ma.leia = function* (fid, asp) {
    const S = G.S, f = S && G.Fac.get(fid); if (!f) return null; const J = Ma.reino(fid, asp); if (!J) return null; const o = new Olhada(J); const D = yield* terra(J, o); const L = yield* Ma.lendo(J, { camadas: Ma.camadas('reino').filter(c => c.id !== 'terra' && !c.liga && !c.viva).map(c => c.id) });
    veste(D, L); D.meus = o.casas().filter(c => c.meu); D.marcos = Ma.marcos(D); return D;
  };
  // the pieces on it: its armies and its fleets where they are now, the enemy's near its towns (D: { fid, meus, x0, y0, w, h })
  Ma.marcos = function (D) {
    const S = G.S, fid = D.fid, f = G.Fac.get(fid), meus = D.meus, out = []; if (!f) return out; const dentro = (x, y) => x > D.x0 && y > D.y0 && x < D.x0 + D.w && y < D.y0 + D.h; const guerra = o => { const r = f.rel && f.rel[o]; return !!r && r.st === 'guerra'; }; const corDe = COR;
    if (S.wz && S.wz.armies) for (const a of S.wz.armies) { if (a.done) continue; const meu = a.fac === fid; if (!meu && !guerra(a.fac)) continue; let sx = 0, sy = 0, c = 0; for (const id of a.members || []) { const v = S.villagers.get(id); if (v && !v.aboard) { sx += v.x; sy += v.y; c++; } } if (c < 3) continue; const x = sx / c, y = sy / c; if (!dentro(x, y) || (!meu && !meus.some(q => Math.hypot(q.x - x, q.y - y) < 34))) continue; const o = G.Fac.get(a.fac); out.push({ id: 'e' + a.id, k: meu ? 'exercito' : 'inimigo', x, y, n: c, cor: o ? corDe(o) : '#222' }); }
    if (S.fleets) for (const l of S.fleets) { if (l.fac !== fid || l.end || l.done) continue; const ns = (l.ships || []).map(id => (S.ships || []).find(o => o.id === id)).filter(Boolean); if (!ns.length) continue; const x = ns.reduce((p, o) => p + o.x, 0) / ns.length, y = ns.reduce((p, o) => p + o.y, 0) / ns.length; if (dentro(x, y)) out.push({ id: 'f' + l.id, k: 'frota', x, y, n: ns.length, cor: corDe(f) }); }
    return out;
  };

  // ------------------------------ the layers ------------------------------
  const CAM = new Map(); Ma.CAMADAS = CAM;
  Ma.camada = function (id, q) { CAM.set(id, Object.assign({ id, ord: 50, nome: id, escalas: ['reino', 'cidade'], sig: () => '' }, q)); };
  Ma.camadas = escala => [...CAM.values()].filter(c => !escala || c.escalas.includes(escala)).sort((a, b) => a.ord - b.ord);
  const acha = (o, ids) => Ma.camadas(o.J.escala).filter(c => !ids || ids.includes(c.id));
  const nasceuAte = (f, d) => f.nasceu === undefined || f.nasceu <= d;
  Ma.lendo = function* (J, q) {
    q = q || {}; const o = new Olhada(J, q), L = { J, dia: G.S.day, terra: null, camadas: {} }; for (const c of acha(o, q.camadas)) { if (c.id === 'terra') { L.terra = yield* guarda(yield* terra(J, o)); continue; } let F = c.le(J, o); if (typeof F.next === 'function') F = yield* F; if (q.ate !== undefined) F = F.filter(f => nasceuAte(f, q.ate)); L.camadas[c.id] = F.map(f => Object.assign({}, f, { c: c.id, sabe: f.sabe || o.seu() })); yield; } return L;
  };
  Ma.ate = (L, d) => { const C = {}; for (const k in L.camadas) C[k] = L.camadas[k].filter(f => nasceuAte(f, d)); return Object.assign({}, L, { ate: d, camadas: C }); };
  Ma.dias = L => { const D = new Set(); for (const k in L.camadas) if (k !== 'rotas' && k !== 'tropas') for (const f of L.camadas[k]) if (f.nasceu !== undefined) D.add(f.nasceu); return [...D].sort((a, b) => a - b); };
  Ma.le = (J, q) => (J ? tudo(Ma.lendo(J, q)) : null);
  Ma.sig = function (J) { if (!J) return ''; const o = new Olhada(J); let s = [J.escala, J.set, J.x0, J.y0, J.w].map(v => (typeof v === 'number' ? +v.toFixed(2) : v)).join() + Ma.suporte(J.fid); for (const c of Ma.camadas(J.escala)) if (!c.viva) s += '|' + c.sig(J, o); return s; };

  // what each kind of building is on the map: [k, its degree or how to tell it, the sign of its craft]
  const deLado = (...n) => b => { let t = 0; for (const l of n) if (b.w >= l) t++; return t; };
  const K = Ma.K = { hut: ['casa', 0], barraco: ['casa', 0], house: ['casa', 1], sobrado: ['casa', 2], insula: ['casa', 3], quarteirao: ['casa', 4], mercado_negro: ['casa', 1],
    workshop: ['oficina', 0, 'geral'], tecelagem: ['oficina', 0, 'tear'], forja: ['oficina', 0, 'bigorna'], ourives: ['oficina', 0, 'joia'], acougue: ['oficina', 0, 'carne'], olaria: ['oficina', 0, 'roda'], salga: ['oficina', 0, 'peixe'], perolaria: ['oficina', 0, 'perola'],
    storehouse: ['armazem', 0], armazem: ['armazem', 1], celeiro: ['celeiro', 0], mercado: ['mercado', deLado(4)], feira: ['feira', 0], praca: ['praca', 0], campfire: ['fogueira', 0], well: ['poco', 0], aqueduto: ['poco', 1], taverna: ['taverna', deLado(3, 4)],
    temple: ['templo', deLado(4, 6, 8)], monument: ['monumento', deLado(4)], estatua: ['estatua', 0], maravilha: ['maravilha', deLado(10)], paco: ['palacio', 0], palacio: ['palacio', 1], grande_palacio: ['palacio', 2], palacio_colossal: ['palacio', 3],
    quartel: ['quartel', 0], torre: ['torre', 0], cadeia: ['cadeia', 0], administracao: ['administracao', deLado(2, 4)], coletoria: ['administracao', 0], biblioteca: ['biblioteca', deLado(4)], teatro: ['teatro', deLado(8)], banhos: ['banhos', deLado(5, 7)], doca: ['doca', 0], mina: ['mina', 0], cemetery: ['cemiterio', 0],
    farm: ['campo', 0], horta: ['horta', 0], pomar: ['pomar', 0], plantacao: ['plantacao', 0], vinhedo: ['vinhedo', 0], curral: ['curral', 0], estabulo: ['estabulo', 0], apiario: ['apiario', 0], salina: ['salina', 0], sericultura: ['sericultura', 0], cercado: ['cercado', 0], ruin: ['ruina', 0] };
  Ma.CAMPOS = { campo: 1, horta: 1, pomar: 1, plantacao: 1, vinhedo: 1, curral: 1, estabulo: 1, apiario: 1, salina: 1, sericultura: 1, cercado: 1 }; // (the layer «campos»; all else a building is «predios»)
  // the building as the map has it: its k, and what is seen of it
  Ma.funcao = b => { let q = K[b.type] || K.house; const dom = b.type === 'house' && b.w > 1; const t = typeof q[1] === 'function' ? q[1](b) : q[1]; return dom ? { k: 'rica', t: 1 } : q[2] ? { k: q[0], t, sinal: q[2] } : { k: q[0], t }; };
  const arde = b => { const F = G.S.fire, N = G.N; if (!F) return false; for (let y = b.y; y < b.y + b.h; y++) for (let x = b.x; x < b.x + b.w; x++) if (F[y * N + x] > 0) return true; return false; };
  const estado = b => (b.type === 'ruin' ? 'ruina' : arde(b) ? 'fogo' : b.built ? '' : 'obra');
  const cultura = b => { if (b.type === 'farm' && G.Estates && G.Estates.grainFor) { const g = G.Estates.grainFor(b); for (const k in G.Estates.GRAIN) if (G.Estates.GRAIN[k] === g) return k; } return b.crop || undefined; };
  const nome = b => { const V = G.Village; if (b.type === 'ruin') return 'Ruínas: ' + V.nameOf(b.origType && b.origType !== 'ruin' ? b.origType : 'house', { style: b.style }); return b.type === 'mercado_negro' ? V.nameOf('house', { style: b.style }) : V.nameOf(b.type, b); }; // (the clandestine market is a house: the council does not know it)
  const feicaoDe = (b, o) => { const q = Ma.funcao(b), f = { k: q.k, id: b.id, x: b.x, y: b.y, w: b.w, h: b.h, t: q.t, est: estado(b), dir: (b.ip && b.ip.s) || 'S', nasceu: b.born, nome: nome(b), meu: true, set: b.set, povo: b.style || 'classico', v: +G.hash(b.id * 13 + 5).toFixed(3) }; if (q.sinal) f.sinal = q.sinal; const c = Ma.CAMPOS[q.k] ? cultura(b) : undefined; if (c) f.cultura = c; if (f.est === 'obra') f.feito = +(b.progress || 0).toFixed(2); if (b.type === 'ruin') f.era = b.origType === 'mercado_negro' ? 'casa' : (K[b.origType] || K.house)[0]; return f; };
  const some = (h, v) => (Math.imul(h, 31) + (v | 0)) | 0;
  const texto = s => { let h = 7; for (let i = 0; i < s.length; i++) h = some(h, s.charCodeAt(i)); return h; };
  const sigDe = campos => (J, o) => { let h = 7, n = 0; for (const b of o.predios()) { const q = Ma.funcao(b); if (!!Ma.CAMPOS[q.k] !== campos) continue; n++; h = some(some(some(some(h, b.id), texto(b.type + (b.origType || '') + (b.crop || '') + (b.grain || ''))), b.w), texto(estado(b))); } return n + ':' + h; };

  Ma.camada('terra', { ord: 0, nome: 'A terra', le: () => [], sig(J) { const S = G.S, KN = saber(J.fid); let s = 't' + (S.typeVer || 0) + ':'; if (KN) { for (const k in KN.r) s += k + '=' + KN.r[k].s + ';'; s += Object.keys(KN.c || {}).length >> 3; } return s; } });
  // the trees that stand, one by one (the realm has its woods in the ground). Dropping a tree a day would paint the sheet again: the signature counts them by fours
  Ma.camada('arvores', { ord: 10, nome: 'As árvores', escalas: ['cidade'], le(J, o) { const S = G.S, out = []; for (const t of S.trees.values()) { if (t.stage === 'log' || t.stage === 'stump' || !o.dentro(t.x, t.y) || !o.sabida(t.x, t.y)) continue; out.push({ k: 'arvore', id: t.id, x: +t.x.toFixed(2), y: +t.y.toFixed(2), t: (t.size || 1) > 0.8 ? 1 : 0, sinal: t.kind, v: +G.hash(t.id * 13 + 5).toFixed(3) }); } return out; }, sig(J, o) { let n = 0; for (const t of G.S.trees.values()) if (t.stage !== 'log' && t.stage !== 'stump' && o.dentro(t.x, t.y)) n++; return 'a' + (n >> 2); } });
  Ma.camada('campos', { ord: 20, nome: 'Os campos', le: (J, o) => o.predios().filter(b => Ma.CAMPOS[Ma.funcao(b).k]).map(b => feicaoDe(b, o)), sig: sigDe(true) });
  // the streets: the tiles joined into lines as long and as straight as they go; larga: where four of them make a square, its middle is street too
  Ma.camada('ruas', { ord: 30, nome: 'As ruas', *le(J, o) {
    // (in the realm's: the roads from town to town, and, of the rest, the streets of its own towns)
    const S = G.S, N = G.N, out = [], reino = J.escala === 'reino', V = reino ? vias(o) : null; if (reino) { V.forEach((p, i) => out.push({ k: 'rua', id: 'v' + i, t: 1, via: 1, pts: p.map(q => [+q[0].toFixed(2), +q[1].toFixed(2)]) })); yield; } const R = new Uint8Array(N * N), a0 = Math.max(0, Math.floor(J.x0)), a1 = Math.min(N - 1, Math.ceil(J.x0 + J.w)), b0 = Math.max(0, Math.floor(J.y0)), b1 = Math.min(N - 1, Math.ceil(J.y0 + J.h)); for (let y = b0; y <= b1; y++) for (let x = a0; x <= a1; x++) if (S.road[y * N + x] && o.sabida(x, y) && !(reino && V.casas.has(y * N + x))) R[y * N + x] = S.road[y * N + x] === 3 && !o.ponte(y * N + x) ? 2 : S.road[y * N + x];
    yield; const ok = (x, y) => x >= 0 && y >= 0 && x < N && y < N && R[y * N + x]; const usa = new Set(), ar = (i, j) => (i < j ? i * 65536 + j : j * 65536 + i); // (a side already drawn)
    const viz = i => { const x = i % N, y = (i / N) | 0, v = []; for (const [p, q] of VZ) { if (!ok(x + p, y + q)) continue; if (p && q && (ok(x + p, y) || ok(x, y + q))) continue; v.push(i + q * N + p); } return v; }; const grau = (i, j) => { const a = R[i], b = R[j]; return a === 3 ? (b === 3 ? 2 : b) : b === 3 ? a : Math.min(a, b); };
    // (the day a street came is not kept: that of the first building at its side, which it was trodden to)
    const casa = new Map(); for (const b of o.predios()) if (b.born !== undefined) for (let y = b.y - 1; y <= b.y + b.h; y++) for (let x = b.x - 1; x <= b.x + b.w; x++) { const i = y * N + x, d = casa.get(i); if (d === undefined || b.born < d) casa.set(i, b.born); } const dia = L => { let d; for (const i of L) { const q = casa.get(i); if (q !== undefined && (d === undefined || q < d)) d = q; } if (d === undefined) for (const r of S.routes || []) if (r.tiles && r.day !== undefined && r.tiles.includes(L[0])) d = d === undefined ? r.day : Math.min(d, r.day); return d; };
    const poe = (L, t, larga) => { const f = { k: 'rua', id: 'r' + L[0] + (larga ? 'q' : '-' + L[L.length - 1]), t, pts: L.map(i => [(i % N) + 0.5, ((i / N) | 0) + 0.5]) }; const d = dia(L); if (d !== undefined) f.nasceu = d; if (larga) f.larga = 1; out.push(f); };
    const anda = (i, j) => { const t = grau(i, j), L = [i, j]; usa.add(ar(i, j)); let a = i, b = j; for (;;) { const v = viz(b).filter(q => !usa.has(ar(b, q)) && grau(b, q) === t); if (!v.length) break; const reto = v.find(q => q - b === b - a), q = reto !== undefined ? reto : viz(b).length > 2 ? undefined : v[0]; if (q === undefined) break; usa.add(ar(b, q)); L.push(q); a = b; b = q; } return L; };
    yield; const nos = []; for (let y = b0; y <= b1; y++) for (let x = a0; x <= a1; x++) if (R[y * N + x]) nos.push(y * N + x); const ponta = i => { const n = viz(i).length; return n === 1 ? 0 : n > 2 ? 1 : 2; }; let vez = 0; for (const v of [0, 1, 2]) for (const i of nos) { if (ponta(i) !== v) continue; if (++vez % 60 === 0) yield; const w = viz(i); if (!w.length) poe([i, i], Math.min(2, R[i])); for (const j of w) if (!usa.has(ar(i, j))) poe(anda(i, j), grau(i, j)); }
    for (const i of nos) { const x = i % N, y = (i / N) | 0; if (ok(x + 1, y) && ok(x, y + 1) && ok(x + 1, y + 1)) poe([i, i + 1, i + N + 1, i + N], Math.min(2, R[i], R[i + 1], R[i + N], R[i + N + 1]), 1); }
    return out; }, sig(J, o) { const S = G.S, N = G.N; let h = 7; for (let y = Math.max(0, Math.floor(J.y0)); y < Math.min(N, J.y0 + J.h); y++) for (let x = Math.max(0, Math.floor(J.x0)); x < Math.min(N, J.x0 + J.w); x++) { const r = S.road[y * N + x]; if (r) h = some(h, (y * N + x) * 4 + r); } return 'r' + h; } });
  // straight runs of tiles, along and down, of a set of them: [[x, y, n, 'h' | 'v']…]; a tile alone is a run of one, along
  const corridas = (T0, N) => { const out = [], em = i => T0.has(i), so = new Set(T0); for (const i of [...T0].sort((a, b) => a - b)) { if (!em(i - 1) && em(i + 1)) { let n = 1; while (em(i + n)) n++; for (let k = 0; k < n; k++) so.delete(i + k); out.push([i % N, (i / N) | 0, n, 'h']); } if (!em(i - N) && em(i + N)) { let n = 1; while (em(i + n * N)) n++; for (let k = 0; k < n; k++) so.delete(i + k * N); out.push([i % N, (i / N) | 0, n, 'v']); } } for (const i of so) out.push([i % N, (i / N) | 0, 1, 'h']); return out; };
  const reta = (k, id, [x, y, n, lado], q) => Object.assign({ k, id, x, y, w: lado === 'h' ? n : 1, h: lado === 'h' ? 1 : n, lado, n, t: 0 }, q);
  Ma.camada('pontes', { ord: 35, nome: 'As pontes', le(J, o) { const S = G.S, N = G.N, P = new Set(); for (let i = 0; i < N * N; i++) if (o.ponte(i) && o.dentro(i % N + 0.5, ((i / N) | 0) + 0.5) && o.sabida(i % N, (i / N) | 0)) P.add(i);
    // (one bridge a group of tiles that touch: its long side is the way over it; of a single tile, the side its street comes from)
    const out = [], vez = new Set(); for (const i of P) { if (vez.has(i)) continue; const g = [i]; vez.add(i); for (let k = 0; k < g.length; k++) for (const d of [1, -1, N, -N]) if (P.has(g[k] + d) && !vez.has(g[k] + d)) { vez.add(g[k] + d); g.push(g[k] + d); } const X = g.map(q => q % N), Y = g.map(q => (q / N) | 0), x = Math.min(...X), y = Math.min(...Y), w = Math.max(...X) - x + 1, h = Math.max(...Y) - y + 1; const lado = w > h ? 'h' : h > w ? 'v' : S.road[i - 1] || S.road[i + 1] ? 'h' : 'v'; const f = { k: 'ponte', id: 'p' + i, x, y, w, h, lado, n: lado === 'h' ? w : h, t: 0, nome: 'Ponte' }; out.push(f); } return out; }, sig: () => '' }); // (its tiles are the streets')
  Ma.camada('aquedutos', { ord: 40, nome: 'Os aquedutos', escalas: ['cidade'], le(J, o) { const N = G.N, out = []; for (const a of G.S.aqueducts || []) { const f = G.Fac.ofSet(a.set); if (!f || f.id !== J.fid || a.dead) continue; const P = new Set(); a.tiles.forEach((q, k) => { if (k < a.built) P.add(q[1] * N + q[0]); }); let k = 0; for (const c of corridas(P, N)) if (o.toca(c[0], c[1], c[3] === 'h' ? c[2] : 1, c[3] === 'v' ? c[2] : 1)) out.push(reta('aqueduto', 'q' + a.id + '-' + k++, c, { est: a.done ? '' : 'obra', nome: 'Aqueduto', nasceu: o.dia(a.id) })); } return out; }, sig: () => (G.S.aqueducts || []).map(a => a.id + '.' + a.built + (a.done ? 'p' : '')).join() });
  // the walls that stand now: their straight runs, a tower where they turn, their gates
  const muros = (J, o) => (G.S.walls || []).filter(m => { const f = G.Fac.ofSet(m.set); return f && f.id === J.fid && o.toca(m.box[0], m.box[1], m.box[2] - m.box[0] + 1, m.box[3] - m.box[1] + 1); });
  Ma.camada('muros', { ord: 45, nome: 'Os muros', le(J, o) { const S = G.S, N = G.N, out = []; for (const m of muros(J, o)) { const P = new Set(m.tiles.filter(i => S.wall[i] === 1 || S.wall[i] === 2)), t = m.mat === 'pedra' ? 2 : 1, q = { t, est: m.done ? '' : 'obra', nome: t === 2 ? 'Muralha' : 'Paliçada', nasceu: o.dia(m.id) }; let k = 0; const C = corridas(P, N), torres = new Map(); for (const c of C) { out.push(reta('muro', 'm' + m.id + '-' + k++, c, q)); } const h = new Set(), v = new Set(); for (const [x, y, n, l] of C) for (let e = 0; e < n; e++) (l === 'h' ? h : v).add(l === 'h' ? y * N + x + e : (y + e) * N + x); for (const i of h) if (v.has(i) && S.wall[i] !== 2) torres.set(i, 1);
      for (const i of [...torres.keys()].sort((a, b) => a - b)) out.push({ k: 'torre-muro', id: 'c' + i, x: i % N, y: (i / N) | 0, w: 1, h: 1, t, est: q.est, nome: 'Torre da ' + q.nome.toLowerCase(), nasceu: q.nasceu, v: +G.hash(i).toFixed(3) });
      for (const i of m.gates || []) if (S.wall[i] === 2) { const lado = P.has(i - 1) || P.has(i + 1) ? 'h' : P.has(i - N) || P.has(i + N) ? 'v' : 'h'; out.push({ k: 'portao', id: 'g' + i, x: i % N, y: (i / N) | 0, w: 1, h: 1, lado, n: 1, t, est: '', nome: 'Portão', nasceu: q.nasceu }); } } return out; },
    sig(J, o) { const S = G.S; let s = 'm'; for (const m of muros(J, o)) { let h = 7; for (const i of m.tiles) h = some(h, S.wall[i]); s += m.id + m.mat[0] + (m.done ? 1 : 0) + '.' + h; } return s; } });
  Ma.camada('predios', { ord: 50, nome: 'Os prédios', le: (J, o) => o.predios().filter(b => !Ma.CAMPOS[Ma.funcao(b).k]).map(b => feicaoDe(b, o)), sig: sigDe(false) });
  Ma.camada('cidades', { ord: 60, nome: 'As cidades', le(J, o) { return o.casas().filter(c => o.dentro(c.x, c.y)).map(c => { const s = G.S.settlements.get(c.id), oq = G.Fac.ofSet(c.id); const f = { k: 'cidade', id: c.id, x: c.x, y: c.y, r: +c.r.toFixed(2), t: c.t, cap: c.cap ? 1 : 0, meu: c.meu, povo: c.povo || 'classico', cor: c.cor, nome: s.name, reino: oq ? oq.name : '', nasceu: c.desde, v: +G.hash(c.id).toFixed(3), sabe: c.meu ? undefined : o.visto(oq.id) }; if (f.sabe && f.sabe.dia < c.desde) f.sabe.dia = c.desde; return f; }); }, sig: (J, o) => o.casas().map(c => c.id + 't' + c.t + (c.cap ? 'c' : '') + (c.meu ? 'm' : '') + c.cor).join() });
  // (only their names, for the screen: the middle of the quarter, the tiles it takes)
  Ma.camada('bairros', { ord: 65, nome: 'Os bairros', liga: 1, escalas: ['cidade'], le(J, o) { const s = G.S.settlements.get(J.set), U = G.Urban; return !s || !U || !U.districtsOf ? [] : U.districtsOf(s).map(d => ({ k: 'bairro', id: 'b' + d.id, x: +d.x.toFixed(2), y: +d.y.toFixed(2), t: d.cells.length, sinal: d.g, nome: d.name, set: J.set })); }, sig(J) { const s = G.S.settlements.get(J.set), U = G.Urban; return s && U && U.districtsOf ? 'b' + texto(U.districtsOf(s).map(d => d.id + d.name).join()) : ''; } });
  // the ways of trade of its own towns. By land the way really walked (S.routes), by sea the water between the two quays, over what its own have seen (where
  // they never were, the line stops: falta). casas: its length in tiles, km; dias: how long a cart or a merchant ship takes one way, at the world's own
  // pace; viagens; leva: what its own have on the road now; com: the other people's name
  Ma.PASSO = { carroca: 1.25, ponte: 1.6, rua: 1.35, vau: 0.5 }; // (tiles a second, and what the ground makes of it: the cart of js/city.js — rule 843)
  const longo = p => { let l = 0; for (let i = 1; i < p.length; i++) l += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); return l; };
  const porTerra = p => { const S = G.S, N = G.N, V = Ma.PASSO; let t = 0; for (let i = 1; i < p.length; i++) { const [a, b] = p[i - 1], u = p[i][0] - a, v = p[i][1] - b, l = Math.hypot(u, v), n = Math.max(1, Math.ceil(l * 4)); for (let k = 0; k < n; k++) { const q = Math.floor(b + v * (k + 0.5) / n) * N + Math.floor(a + u * (k + 0.5) / n), r = S.road[q]; t += l / n / (V.carroca * (r >= 3 ? V.ponte : r ? V.rua : S.type[q] === T.RIVER ? V.vau : 1)); } } return t / G.DAY_LEN; };
  const porMar = (l, fid) => { const d = G.Naval && G.Naval.SHIP && G.Naval.SHIP.mercante; return l / ((d ? d.sp : 1.3) * (G.Civ && G.Civ.t ? G.Civ.t(fid, 'naval') : 1)) / G.DAY_LEN; };
  // the mooring before a dock, found as the world finds it (js/naval.js dockInfo, which writes what it finds: here nothing is written)
  const cais = b => { const S = G.S, N = G.N, em = (x, y) => x >= 0 && y >= 0 && x < N && y < N && S.type[Math.floor(y) * N + Math.floor(x)] <= T.SEA; let g = [1, 0], m = -1; for (const [p, q] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { let n = 0; for (let k = 0; k < b.w; k++) if (em(p > 0 ? b.x + b.w : p < 0 ? b.x - 1 : b.x + k, q > 0 ? b.y + b.h : q < 0 ? b.y - 1 : b.y + k)) n++; if (n > m) { m = n; g = [p, q]; } }
    const cx = b.x + b.w / 2, cy = b.y + b.h / 2; for (let r = 2.2; r < 5; r += 0.4) { const x = cx + g[0] * r, y = cy + g[1] * r; if (em(x, y)) return [Math.floor(x) + 0.5, Math.floor(y) + 0.5]; } let o = null, d0 = 1e9; for (let y = -5; y < 6; y++) for (let x = -5; x < 6; x++) { const d = Math.hypot(x, y); if (d < d0 && em(Math.floor(cx) + x, Math.floor(cy) + y)) { d0 = d; o = [Math.floor(cx) + x + 0.5, Math.floor(cy) + y + 0.5]; } } return o; };
  // the way over the water from a to b: the tiles by their cost (by the coast a little dearer, as a ship has it; water nobody of its has seen three times
  // as dear), the straightest line through them. Its own search: nothing of the ships' is touched
  function* singra(o, a, b) {
    const S = G.S, N = G.N, n = N * N, em = i => S.type[i] <= T.SEA, id = p => Math.floor(p[1]) * N + Math.floor(p[0]), s = id(a), t = id(b); if (!em(s) || !em(t)) return null; const g = new Float32Array(n).fill(1e9), de = new Int32Array(n).fill(-1), feito = new Uint8Array(n), tx = t % N, ty = (t / N) | 0; const Q = [], F = []; // (a heap: the tile, its cost with what is left)
    const poe = (i, f) => { let k = Q.length; Q.push(i); F.push(f); while (k) { const p = (k - 1) >> 1; if (F[p] <= f) break; Q[k] = Q[p]; F[k] = F[p]; k = p; } Q[k] = i; F[k] = f; }, tira = () => { const r = Q[0], i = Q.pop(), f = F.pop(), m = Q.length; if (m) { let k = 0; for (;;) { let c = 2 * k + 1; if (c >= m) break; if (c + 1 < m && F[c + 1] < F[c]) c++; if (F[c] >= f) break; Q[k] = Q[c]; F[k] = F[c]; k = c; } Q[k] = i; F[k] = f; } return r; };
    g[s] = 0; poe(s, 0); let c = 0; while (Q.length) { const i = tira(); if (feito[i]) continue; feito[i] = 1; if (i === t) break; if (++c % 900 === 0) yield; const x = i % N, y = (i / N) | 0; for (const [p, q] of VZ) { const X = x + p, Y = y + q; if (X < 0 || Y < 0 || X >= N || Y >= N) continue; const j = Y * N + X; if (feito[j] || !em(j) || (p && q && (!em(y * N + X) || !em(Y * N + x)))) continue; const v = g[i] + (p && q ? 1.4142 : 1) * (S.type[j] === T.SEA ? 1.12 : 1) * (o.mar(X, Y) ? 1 : 3); if (v < g[j]) { g[j] = v; de[j] = i; const h = Math.abs(X - tx), w = Math.abs(Y - ty); poe(j, v + Math.max(h, w) + 0.4142 * Math.min(h, w)); } } }
    if (de[t] < 0 && s !== t) return null; const L = []; for (let i = t; i >= 0; i = de[i]) L.push([(i % N) + 0.5, ((i / N) | 0) + 0.5]); L.reverse(); let k = L.findIndex(p => !o.mar(p[0], p[1])); const falta = k >= 0; const P = falta ? L.slice(0, Math.max(k, 1)) : L; const reto = (p, q) => !!(G.Naval && G.Naval.losWater && G.Naval.losWater(p[0], p[1], q[0], q[1])); const R = [P[0]]; for (let i = 0; i < P.length - 1;) { let j = Math.min(P.length - 1, i + 30); while (j > i + 1 && !reto(P[i], P[j])) j--; R.push(P[j]); i = j; } return { pts: R, falta };
  }
  const carga = (q, L) => { for (const g of q) if (g && g.n > 1e-6) { const e = L.find(x => x.k === g.k); if (e) e.n += g.n; else L.push({ k: g.k, n: g.n }); } return L; };
  Ma.camada('rotas', { ord: 70, nome: 'As rotas', liga: 1, *le(J, o) {
      const S = G.S, out = [], sabe = new Set(o.casas().map(c => c.id)), meu = new Set(o.casas().filter(c => c.meu).map(c => c.id)), nm = id => { const s = S.settlements.get(id); return s ? s.name : '?'; }; const nb = k => (G.Eco && G.Eco.name ? G.Eco.name(k) : k);
      // (its own town first: the way is told from there)
      const poe = (id, sinal, a, b, pts, q, L) => { if (!pts || pts.length < 2 || !pts.some(p => o.dentro(p[0], p[1]))) return; const c = longo(pts), fb = G.Fac.ofSet(b), f = Object.assign({ k: 'rota', id, sinal, a, b, pts: pts.map(p => [+p[0].toFixed(2), +p[1].toFixed(2)]), nome: `${nm(a)} — ${nm(b)}`, casas: Math.round(c), km: +(c * 0.004).toFixed(2), dias: +(sinal === 'mar' ? porMar(c, J.fid) : porTerra(pts)).toFixed(3) }, q); if (fb && fb.id !== J.fid) f.com = fb.name; if (L.length) f.leva = L.map(g => ({ k: g.k, n: +g.n.toFixed(1), nome: nb(g.k) })); out.push(f); };
      for (const r of S.routes || []) { if (!r.ok || (!meu.has(r.a) && !meu.has(r.b)) || !sabe.has(r.a) || !sabe.has(r.b)) continue; const vira = !meu.has(r.a); let L = [], n = 0; for (const c of S.carts || []) if (c.route === r.id && c.fac === J.fid) { n++; carga([c.back ? c.ret : c.goods], L); } poe('t' + r.id, 'terra', vira ? r.b : r.a, vira ? r.a : r.b, vira ? r.pts.slice().reverse() : r.pts, { t: r.kind === 'interno' ? 0 : 1, andam: n, viagens: r.trips || 0, nasceu: r.day }, L); }
      for (const r of S.seaRoutes || []) { if (!r.ok || r.dead) continue; let a = S.buildings.get(r.a), b = S.buildings.get(r.b); if (!a || !b || (!meu.has(a.set) && !meu.has(b.set)) || !sabe.has(a.set) || !sabe.has(b.set)) continue; if (!meu.has(a.set)) { const x = a; a = b; b = x; } const p = cais(a), q = cais(b), v = p && q ? yield* singra(o, p, q) : null; yield; if (!v) continue;
        const N = (S.ships || []).filter(s => s.route === r.id && s.fac === J.fid), L = []; for (const s of N) carga([s.goods, s.ret, s.lux], L); poe('m' + r.id, 'mar', a.set, b.set, v.pts, Object.assign({ t: G.Fac.ofSet(b.set).id === J.fid ? 0 : 1, andam: N.length, viagens: r.trips || 0, nasceu: o.dia(r.id) }, v.falta ? { falta: 1 } : null), L); } return out; },
    sig: () => [(G.S.routes || []).filter(r => r.ok).map(r => r.id).join('.'), (G.S.seaRoutes || []).filter(r => r.ok).map(r => r.id).join('.')].join('/') });
  // its boats at their quays (one at sea is not where the sheet would keep it)
  const noCais = (J, o) => (G.S.ships || []).filter(s => s.fac === J.fid && !s.ghost && (s.st === 'idle' || s.st === 'embark' || s.st === 'load') && s.dock && o.dentro(s.x, s.y));
  Ma.camada('barcos', { ord: 75, nome: 'Os barcos', escalas: ['cidade'], le(J, o) { const onde = new Map(); return noCais(J, o).map(s => { const k = Math.floor(s.x) + ',' + Math.floor(s.y), n = onde.get(k) || 0; onde.set(k, n + 1); return { k: 'barco', id: s.id, x: +(s.x + [0, 0.55, -0.55, 0.3, -0.3][n % 5]).toFixed(2), y: +(s.y + [0, 0.4, 0.45, -0.4, 0.85][n % 5]).toFixed(2), t: s.kind === 'pesca' ? 0 : 1, sinal: s.kind, nome: s.name || 'Barco', cor: COR(G.Fac.get(J.fid)), nasceu: s.born, v: +G.hash(s.id).toFixed(3) }; }); }, sig: (J, o) => 'n' + noCais(J, o).length });
  // the armies and the fleets, where they are at this moment (alive: read at each look, never painted)
  Ma.camada('tropas', { ord: 90, nome: 'As tropas', liga: 1, viva: 1, le: (J, o) => Ma.marcos({ fid: J.fid, meus: o.casas().filter(c => c.meu), x0: J.x0, y0: J.y0, w: J.w, h: J.h }).map(q => ({ k: q.k, id: q.id, x: +q.x.toFixed(2), y: +q.y.toFixed(2), n: q.n, cor: q.cor, meu: q.k !== 'inimigo', nome: q.k === 'frota' ? 'Frota' : q.k === 'inimigo' ? 'Exército inimigo' : 'Exército', sabe: q.k === 'inimigo' ? { de: 'visto', dia: G.S.day } : undefined })) });

  // ------------------------------ to touch, to tell ------------------------------
  const CIMA = { tropas: 0, barcos: 1, muros: 3, predios: 2, pontes: 4, aquedutos: 3, campos: 5, arvores: 6, cidades: 7, ruas: 8, rotas: 9, bairros: 10 };
  const daLinha = (p, x, y) => { let d = 1e9; for (let i = 1; i < p.length; i++) { const [a, b] = p[i - 1], u = p[i][0] - a, v = p[i][1] - b, q = u * u + v * v, t = q ? clamp(((x - a) * u + (y - b) * v) / q, 0, 1) : 0; d = Math.min(d, Math.hypot(a + u * t - x, b + v * t - y)); } return d; };
  Ma.em = function (L, x, y, r) {
    r = r || 0; const out = []; for (const id in L.camadas) for (const f of L.camadas[id]) { let d; if (f.pts) d = Math.max(0, daLinha(f.pts, x, y) - (f.k === 'rua' ? 0.4 : 0.2)); else if (f.w) { const a = Math.max(f.x - x, 0, x - f.x - f.w), b = Math.max(f.y - y, 0, y - f.y - f.h); d = Math.hypot(a, b); } else d = Math.max(0, Math.hypot(f.x - x, f.y - y) - (f.k === 'cidade' ? Math.min(6, f.r || 3) : f.k === 'bairro' ? 0 : 0.6)); if (d <= r) out.push([CIMA[id] === undefined ? 5 : CIMA[id], d, f]); }
    return out.sort((a, b) => (a[1] > 0) - (b[1] > 0) || a[0] - b[0] || a[1] - b[1]).map(q => q[2]);
  };
  const DIZ_T = { cidade: ['Acampamento', 'Aldeia', 'Vila', 'Cidade', 'Metrópole', 'Megalópole'], muro: ['', 'De troncos', 'De pedra'] };
  // (how long, as people say it: by hours under a day)
  const duracao = Ma.duracao = d => { const h = Math.round(d * 24); return h < 1 ? 'menos de uma hora' : h < 24 ? (h === 1 ? 'uma hora' : `${h} horas`) : h < 36 ? 'um dia' : `${(Math.round(d * 2) / 2).toString().replace('.', ',')} dias`; };
  Ma.diz = function (f) {
    const L = []; if (f.est === 'obra') L.push(f.feito !== undefined ? `Em obra: ${Math.round(f.feito * 100)}%` : 'Em obra'); if (f.est === 'ruina') L.push('Em ruínas'); if (f.est === 'fogo') L.push('Em chamas'); if (f.k === 'cidade') { L.push((f.cap ? 'Capital' : DIZ_T.cidade[f.t] || 'Cidade') + (f.reino ? ` — ${f.reino}` : '')); } if (DIZ_T[f.k] && f.k === 'muro' && DIZ_T.muro[f.t]) L.push(DIZ_T.muro[f.t]); if (f.k === 'rota') { const mar = f.sinal === 'mar'; L.push((mar ? 'Rota de mar' : f.com ? 'Rota de comércio' : 'Estrada do reino') + (f.com ? ` com ${f.com}` : '')); L.push(`${mar ? 'Um navio' : 'Uma carroça'} leva ${duracao(f.dias)}${f.falta ? ' ou mais' : ''}: ${f.falta ? 'mais de ' : ''}${f.km < 1 ? `${Math.round(f.km * 1000)} m` : `${f.km.toFixed(1).replace('.', ',')} km`} de caminho`); if (f.falta) L.push('O resto do caminho é por águas que ninguém daqui viu'); if (f.viagens) L.push(f.viagens === 1 ? '1 viagem feita' : `${f.viagens} viagens feitas`); if (f.leva) L.push('Agora no caminho: ' + f.leva.map(g => `${Math.round(g.n)} de ${g.nome}`).join(', ')); else if (f.andam) L.push(mar ? (f.andam === 1 ? '1 navio no caminho' : `${f.andam} navios no caminho`) : f.andam === 1 ? '1 carroça no caminho' : `${f.andam} carroças no caminho`); } if (f.n && f.c === 'tropas') L.push(f.k === 'frota' ? (f.n === 1 ? '1 navio' : `${f.n} navios`) : `${f.n} pessoas`);
    if (f.nasceu !== undefined && f.est !== 'ruina' && f.k !== 'rota' && f.c !== 'tropas') L.push(`Desde o dia ${f.nasceu}`); if (f.sabe && f.sabe.de !== 'seu') L.push((f.sabe.de === 'boato' ? 'Ouviu-se dizer' : 'Visto') + (f.sabe.dia !== undefined ? ` no dia ${f.sabe.dia}` : '')); return { nome: f.nome || ({ rua: 'Rua', arvore: 'Árvore' })[f.k] || 'Desconhecido', linhas: L };
  };

  // ------------------------------ the lines ------------------------------
  // the lines where a field crosses a level (marching squares over the grid, joined end to end): [[[x, y]…]…] in cells; closed ones say so
  function* curva(D, A, n) {
    const { gw, gh } = D; const M = new Map(), out = []; const at = (i, j) => (i < 0 || j < 0 || i >= gw || j >= gh ? -1 : A[j * gw + i]); const cruza = (a, b) => clamp((n - a) / ((b - a) || 1e-9), 0.02, 0.98);
    const seg = (p, q) => { const a = p[2], b = q[2]; if (!M.has(a)) M.set(a, []); if (!M.has(b)) M.set(b, []); const s = { p, q, u: 0 }; M.get(a).push(s); M.get(b).push(s); };
    for (let j = -1; j < gh; j++) { if (j % 24 === 23) yield; for (let i = -1; i < gw; i++) { const a = at(i, j), b = at(i + 1, j), c = at(i + 1, j + 1), d = at(i, j + 1); const k = (a > n ? 1 : 0) | (b > n ? 2 : 0) | (c > n ? 4 : 0) | (d > n ? 8 : 0); if (!k || k === 15) continue; const id = (x, y, v) => ((y + 1) * (gw + 2) + x + 1) * 2 + v; const N0 = () => [i + cruza(a, b), j, id(i, j, 0)], E0 = () => [i + 1, j + cruza(b, c), id(i + 1, j, 1)], S0 = () => [i + cruza(d, c), j + 1, id(i, j + 1, 0)], O0 = () => [i, j + cruza(a, d), id(i, j, 1)];
      if (k === 1 || k === 14) seg(O0(), N0()); else if (k === 2 || k === 13) seg(N0(), E0()); else if (k === 4 || k === 11) seg(E0(), S0()); else if (k === 8 || k === 7) seg(S0(), O0()); else if (k === 3 || k === 12) seg(O0(), E0()); else if (k === 6 || k === 9) seg(N0(), S0()); else if (k === 5) { seg(O0(), N0()); seg(E0(), S0()); } else { seg(N0(), E0()); seg(S0(), O0()); } } } yield;
    for (const [k0, L] of M) for (const s0 of L) { if (s0.u) continue; const vai = (s, k) => { const o = []; for (let g = 0; g < 20000; g++) { s.u = 1; const q = s.p[2] === k ? s.q : s.p; o.push(q); k = q[2]; const nx = M.get(k).find(z => !z.u); if (!nx) break; s = nx; } return o; }; const ini = s0.p[2] === k0 ? s0.p : s0.q; const fr = vai(s0, k0); const rest = M.get(k0).find(z => !z.u); const tr = rest ? vai(rest, k0) : []; const linha = tr.reverse().concat([ini], fr); const fechada = linha.length > 3 && linha[0][2] === linha[linha.length - 1][2]; if (fechada) linha.pop(); const p = linha.map(q => [q[0], q[1]]); p.fechada = fechada; if (p.length > 3) out.push(p); }
    return out;
  }
  // (made smooth, and a little of the hand in it)
  // the stair taken out of a line without shrinking what it goes round (each smoothing followed by a little of its opposite): a pond a tile wide stays one, an
  // island keeps the ground its houses stand on
  function lisa(p, voltas) { let q = p; const n = p.length, f = p.fechada; for (let v = 0; v < voltas * 2; v++) { const k = v & 1 ? -0.53 : 0.5, o = []; for (let i = 0; i < n; i++) { const a = q[f ? (i + n - 1) % n : Math.max(0, i - 1)], b = q[i], c = q[f ? (i + 1) % n : Math.min(n - 1, i + 1)]; o.push([b[0] + k * ((a[0] + c[0]) / 2 - b[0]), b[1] + k * ((a[1] + c[1]) / 2 - b[1])]); } q = o; } q.fechada = f; return q; }
  function mao(p, voltas, treme, seed) { let q = p; for (let v = 0; v < voltas; v++) { const o = [], n = q.length, f = p.fechada; for (let i = 0; i < n; i++) { const a = q[f ? (i + n - 1) % n : Math.max(0, i - 1)], b = q[i], c = q[f ? (i + 1) % n : Math.min(n - 1, i + 1)]; o.push([(a[0] + 2 * b[0] + c[0]) / 4, (a[1] + 2 * b[1] + c[1]) / 4]); } q = o; } if (treme) q = q.map((b, i) => [b[0] + (H(i, seed, 3) - 0.5) * treme, b[1] + (H(i, seed, 4) - 0.5) * treme]); q.fechada = p.fechada; return q; }
  // how far each cell is from the shore, in cells: over the sea (+) and into the land (−)
  function* longe(D) { const { gw, gh, ter } = D; const n = gw * gh, A = new Float32Array(n).fill(1e6), B = new Float32Array(n).fill(1e6); for (let i = 0; i < n; i++) { if (ter[i] > 0) A[i] = 0; else B[i] = 0; } const passa = X => { for (let j = 0; j < gh; j++) for (let i = 0; i < gw; i++) { const k = j * gw + i; let v = X[k]; if (i) v = Math.min(v, X[k - 1] + 1); if (j) { v = Math.min(v, X[k - gw] + 1); if (i) v = Math.min(v, X[k - gw - 1] + 1.414); if (i < gw - 1) v = Math.min(v, X[k - gw + 1] + 1.414); } X[k] = v; } for (let j = gh - 1; j >= 0; j--) for (let i = gw - 1; i >= 0; i--) { const k = j * gw + i; let v = X[k]; if (i < gw - 1) v = Math.min(v, X[k + 1] + 1); if (j < gh - 1) { v = Math.min(v, X[k + gw] + 1); if (i) v = Math.min(v, X[k + gw - 1] + 1.414); if (i < gw - 1) v = Math.min(v, X[k + gw + 1] + 1.414); } X[k] = v; } }; passa(A); yield; passa(B); yield; const O = new Float32Array(n); for (let i = 0; i < n; i++) O[i] = ter[i] > 0 ? -B[i] : A[i]; return O; }
  // R: { costa: lines, aguas: [lines at 1.6, 3, 4.8… cells out], rios: lines (closed bands), montes: [{ x, y, s, k (0–1 how high), neve }], arvores: [{ x, y, s, k }],
  // vias, casas, marcos — all in the sheet's units: x from 0 to 1, y from 0 to 1 / asp }
  function* risque(D) {
    const { gw, gh } = D, e = 1 / gw; const pt = p => [(p[0] + 0.5) * e, (p[1] + 0.5) * e]; const lin = L => { const q = L.map(pt); q.fechada = L.fechada; return q; }; const R = { D, asp: gw / gh, alto: gh / gw, e }; const at = (A, x, y) => { const i = clamp(Math.floor(x * gw), 0, gw - 1), j = clamp(Math.floor(y * gw), 0, gh - 1); return A[j * gw + i]; }; R.at = (k, x, y) => at(D[k], x, y);
    const perto = D.escala === 'cidade'; // (a town's: the stair of the tiles taken out of the line, no hand shaking a bank that is one tile wide)
    R.costa = (yield* curva(D, D.ter, 0)).map((l, i) => lin(perto ? lisa(l, 14) : mao(l, 2, 0.18, i))); yield; D.fora = yield* longe(D); R.aguas = []; for (const [z, n] of [1.7, 3.3, 5.4, 8].entries()) { yield; const A = new Float32Array(gw * gh); for (let i = 0; i < A.length; i++) A[i] = n - D.fora[i]; R.aguas.push((yield* curva(D, A, 0)).map((l, i) => lin(mao(l, 3, 0.25, i + 77 * z)))); } yield;
    const RI = new Float32Array(gw * gh); for (let i = 0; i < RI.length; i++) RI[i] = D.ter[i] > -0.5 && D.visto[i] > 0.1 ? D.rio[i] - D.fio : -D.fio; R.rios = (yield* curva(D, RI, 0)).map((l, i) => lin(perto ? lisa(l, 14) : mao(l, 2, 0.1, i + 900))); if (perto) { yield; const LE = new Float32Array(gw * gh); for (let i = 0; i < LE.length; i++) LE[i] = D.ter[i] > -0.5 ? D.rio[i] - 0.86 : -1; R.leito = (yield* curva(D, LE, 0)).map((l, i) => lin(lisa(l, 12))); }
    const px = (x, y) => [(x - D.x0) / D.w, (y - D.y0) / D.w]; R.casas = D.casas.map(c => { const p = px(c.x, c.y); return Object.assign({}, c, { x: p[0], y: p[1] }); }).sort((a, b) => a.y - b.y); R.marcos = D.marcos.map(c => { const p = px(c.x, c.y); return Object.assign({}, c, { x: p[0], y: p[1] }); }); R.vias = D.vias.map((v, i) => mao(v.map(p => px(p[0], p[1])), 2, 0, i)).filter(v => v.length > 3); yield;
    // (on a town's plan, and on a realm's sheet drawn house by house, the hills stand only in the open country, off all that is drawn; its trees are its own, one by one: the layer «arvores»)
    let cheio = null; if (perto || (D.L && D.L.camadas.predios)) { const W = Math.ceil(D.w) + 2, A = Math.ceil(D.h) + 2; cheio = { W, A, m: new Uint8Array(W * A) }; const enche = (x, y, w, h) => { for (let b = Math.floor(y - D.y0); b < y - D.y0 + h; b++) for (let a = Math.floor(x - D.x0); a < x - D.x0 + w; a++) if (a >= 0 && b >= 0 && a < W && b < A) cheio.m[b * W + a] = 1; }; const C = (D.L && D.L.camadas) || {}; for (const k of ['predios', 'campos', 'muros', 'pontes', 'aquedutos']) for (const f of C[k] || []) enche(f.x - 1, f.y - 1, f.w + 2, f.h + 2); for (const f of C.ruas || []) for (const q of f.pts) enche(q[0] - 1, q[1] - 1, 2, 2); } const ocupa = (x, y, r) => { const X = x * D.w, Y = y * D.w, q = r * D.w; for (let b = Math.floor(Y - q); b <= Y + 0.5; b++) for (let a = Math.floor(X - q * 0.7); a <= X + q * 0.7; a++) if (a >= 0 && b >= 0 && a < cheio.W && b < cheio.A && cheio.m[b * cheio.W + a]) return true; return false; };
    let piso = 4.2; if (perto) { const v = []; for (let k = 0; k < D.alt.length; k += 37) if (D.ter[k] > 0) v.push(D.alt[k]); v.sort((a, b) => a - b); if (v.length) piso = Math.max(piso, v[(v.length * 0.6) | 0] + 2.2); } // (a town on high ground is not on a mountain: what stands over it is)
    const livre = (x, y, r) => perto ? !ocupa(x, y, r) : !(cheio && ocupa(x, y, r)) && R.casas.every(c => Math.hypot(c.x - x, (c.y - y) * 1.15) > r + (c.meu ? 0.022 : 0.015) + c.t * 0.004);
    // the mountains: the highest first, each keeping the others away by its size
    const q = 0.5 / gw * 2.4, cand = []; for (let y = q, j = 0; y < R.alto; y += q, j++) { if (j % 24 === 23) yield; for (let x = q, i = 0; x < 1; x += q, i++) { const X = x + (H(i, j, 11) - 0.5) * q, Y = y + (H(i, j, 12) - 0.5) * q; if (at(D.ter, X, Y) < 0.3 || at(D.visto, X, Y) < 0.3) continue; const h = at(D.alt, X, Y); if (h < piso || at(D.rio, X, Y) > 0.1) continue; cand.push({ x: X, y: Y, h, k: clamp((h - piso) / Math.max(8, Math.min(22, D.hmx - piso)), 0, 1), neve: at(D.neve, X, Y), i: cand.length }); } } yield; cand.sort((a, b) => b.h - a.h || a.i - b.i);
    R.montes = []; let vez = 0; for (const c of cand) { if (++vez % 150 === 0) yield; const s = 0.016 + 0.026 * c.k; if (!livre(c.x, c.y, s * 0.9)) continue; if (R.montes.every(m => Math.hypot(m.x - c.x, (m.y - c.y) * 1.7) > (m.s + s) * 0.62)) { c.s = s; R.montes.push(c); if (R.montes.length > 260) break; } } R.montes.sort((a, b) => a.y - b.y);
    // the woods: a tree where the trees are, off the mountains, the waters, the towns and the roads
    R.arvores = []; if (perto) return R; const q2 = 0.0125; const via = new Set(); for (const v of R.vias) for (const p of v) via.add(Math.floor(p[0] / q2) + ',' + Math.floor(p[1] / q2)); for (let y = q2, j = 0; y < R.alto; y += q2 * 0.92, j++) { if (j % 6 === 5) yield; for (let x = q2, i = 0; x < 1; x += q2, i++) { const X = x + (j & 1 ? q2 / 2 : 0) + (H(i, j, 21) - 0.5) * q2 * 0.7, Y = y + (H(i, j, 22) - 0.5) * q2 * 0.7; const m = at(D.mata, X, Y); if (m < 0.34 || at(D.ter, X, Y) < 0.5 || at(D.visto, X, Y) < 0.42 || at(D.rio, X, Y) > 0.12 || at(D.fora, X, Y) > -1.6) continue; if (H(i, j, 23) > 0.35 + m) continue; if (!livre(X, Y, 0.012) || via.has(Math.floor(X / q2) + ',' + Math.floor(Y / q2)) || R.montes.some(o => Math.abs(o.x - X) < o.s * 0.75 && Y - o.y < o.s * 0.25 && o.y - Y < o.s * 1.0)) continue; R.arvores.push({ x: X, y: Y, s: 0.0078 + 0.003 * H(i, j, 24), k: H(i, j, 25), neve: at(D.neve, X, Y) }); } }
    return R;
  }
  Ma.risque = risque;
})(window.G);
