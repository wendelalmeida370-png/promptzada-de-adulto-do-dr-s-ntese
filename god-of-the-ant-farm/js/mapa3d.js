'use strict';
// ============================================================
//  mapa3d: o mapa do reino sobre a mesa do conselho (D-1301).
//
//  O mapa é o do mundo de verdade — o deste jogo, desta partida —, e só o
//  que aquele povo conhece dele (G.Know): as terras onde mora e as que os
//  seus viram e voltaram para contar, o mar por onde os seus navios
//  passaram; o resto é a folha em branco. À maneira dele (mapa-arte.js) e
//  no que ele tem (Mp.suporte, D-440): o pergaminho do grego e do romano, o
//  papiro do egípcio, o amate do asteca, o couro do nórdico, o barro das
//  primeiras cidades — ou, sem isso, uma tábua. Sobre ele, as peças do conselho: onde estão os seus exércitos
//  e as suas frotas, agora.
//
//    Mp.dados(fid, asp)   o que o povo sabe, para a folha de proporção asp
//                         (largura / altura) — puro: só lê
//    Mp.risca(D)          os contornos, os montes, as matas, os rios, as
//                         estradas — puro, das contas dos dados
//    Mp.pinta(cx, D, w)   pinta a folha inteira num quadro de w pontos
//    K.mapa(it, q)        a folha sobre a mesa it, no kit de uma receita (js/sala3d.js): pintada em
//                         fatias com a sala, pintada de novo quando o que o povo sabe muda; os
//                         pesos nas pontas e as peças onde os exércitos e as frotas estão
//    Mp.folha(b)          a folha de pé agora na mesa do conselho de um prédio — onde está no mundo,
//                         o seu tamanho, a capital nela — para quem quer olhá-la (js/passeio.js); ou null
//
//  Só se vê: não escreve no mundo nem tira de acaso nenhum (regra 738).
// ============================================================
(function (G) {
  const Mp = G.Mapa3D = {}; const T = G.T, SEA = G.SEA; let THREE = null;
  const clamp = (v, a, b) => (v < a ? a : v > b ? b : v), mix = (a, b, t) => a + (b - a) * t; const passo = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const H = (a, b, c) => G.hash(Math.imul(a | 0, 7919) + Math.imul(b | 0, 104729) + (c | 0)); // (0–1, of the place alone)

  // what each people draws its world on, the first of these it has (D-440): the hide scraped thin, the pith of the river's reed, the bark beaten
  // flat, the clay it fires — or a board of the wood that every people fells
  const SUPORTE = { grego: ['couro'], egipcio: ['papiro', 'couro'], romano: ['couro'], asteca: ['amate'], nordico: ['couro'], classico: ['barro'] };
  Mp.suporte = function (fid) { const f = G.Fac.get(fid), O = G.Origem; for (const m of SUPORTE[(f && f.civ) || 'classico'] || SUPORTE.classico) if (O && O.matOK && O.matOK(fid, m)) return m; return 'madeira'; };
  // ------------------------------ what the people knows ------------------------------
  // (a town of its own or of a people it has met; a ruin is nobody's)
  const COR = q => { const c = G.Fac.COLORS && G.Fac.COLORS[q.color]; return typeof c === 'string' ? c : (c && (c.hex || c.c || c.main)) || '#a33d2a'; };
  const vive = s => s && !s.ruin && !s.dead && s.cx !== undefined;
  // D: { fid, povo, N, x0, y0, w, h (the window, in tiles), G (cells across), gw, gh, ter (land, −1…1 about the shore), rio, alt (metres over
  // the sea), mata, neve, sabe (0–1, how well this place is known), mar (0–1, the sea seen), casas: [{ x, y, t (its tier), cap, meu, cor, nome }],
  // vias: [[x, y]…]…, marcos: [{ k: 'exercito' | 'frota' | 'inimigo', x, y, n, cor }], sig }
  // (the long works are done in steps — yield —, so a room that opens never stops a frame for them; asked at once, all of them)
  const tudo = g => { let r; do r = g.next(); while (!r.done); return r.value; }; Mp.dados = (fid, asp) => tudo(leia(fid, asp)); Mp.risca = D => tudo(risque(D)); Mp.leia = leia; Mp.risque = risque;
  function* leia(fid, asp) {
    const S = G.S, f = S && G.Fac.get(fid); if (!f) return null; const N = G.N, K = G.Know; asp = asp || 1.4; const KN = (S.know && S.know[fid]) || null;
    const corDe = COR; const casas = [];
    // (nothing is made by asking: the relations are read where they are, G.Fac.rel would make the one that is missing)
    const conhece = o => { const r = f.rel && f.rel[o.id]; return !!(r && r.met) || !!(KN && KN.f && KN.f[o.id]); }, guerra = o => { const r = f.rel && f.rel[o]; return !!r && r.st === 'guerra'; };
    for (const s of S.settlements.values()) { if (!vive(s)) continue; const o = G.Fac.ofSet(s.id || s); if (!o) continue; const meu = o.id === fid; if (!meu && !conhece(o)) continue; const cap = o.capital === s.id;
      casas.push({ id: s.id, x: s.cx, y: s.cy, t: s.tier || 0, cap, meu, cor: corDe(o), povo: o.civ, r: s.radius || 6 }); }
    const meus = casas.filter(c => c.meu); if (!meus.length) return null;
    // the window: the people's towns with room around, the towns it knows within reach, the whole world at most
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; const cabe = (x, y, r) => { x0 = Math.min(x0, x - r); y0 = Math.min(y0, y - r); x1 = Math.max(x1, x + r); y1 = Math.max(y1, y + r); }; for (const c of meus) cabe(c.x, c.y, 26); const mx = (x0 + x1) / 2, my = (y0 + y1) / 2; for (const c of casas) if (!c.meu && Math.hypot(c.x - mx, c.y - my) < N * 0.45) cabe(c.x, c.y, 12);
    let w = Math.max(x1 - x0, 64), h = Math.max(y1 - y0, 64 / asp); if (w / h < asp) w = h * asp; else h = w / asp; const mxw = N * 1.12; if (w > mxw * Math.max(1, asp)) { w = mxw * Math.max(1, asp); h = w / asp; } if (h > mxw) { h = mxw; w = h * asp; }
    const meio = (a, b, l) => { const m = (a + b) / 2; return l >= N ? (N - l) / 2 : clamp(m - l / 2, -4, N + 4 - l); }; x0 = meio(x0, x1, w); y0 = meio(y0, y1, h);
    // the lands: what is known of each (G.Know's states; the one where one of its towns stands is home)
    const regs = K ? K.regions() : []; const est = new Uint8Array(regs.length + 1); if (K) for (const r of regs) { const e = KN && KN.r[r.key]; est[r.idx] = e ? e.s : 0; } for (const c of meus) { const r = K && K.at(Math.floor(c.x), Math.floor(c.y)); if (r) est[r.idx] = 5; }
    const reg = (x, y) => { if (!K) return 5; const i = K.compAt(y * N + x); return i >= 0 ? est[i] : 0; };
    // (a tile's land, its river, its woods, its height, blurred by its neighbours: so a shore is a line, not a stair)
    const gw = 176, gh = Math.max(24, Math.round(gw / asp)), n = gw * gh; const D = { fid, povo: f.civ || 'classico', base: Mp.suporte(fid), N, x0, y0, w, h, gw, gh, ter: new Float32Array(n), rio: new Float32Array(n), alt: new Float32Array(n), mata: new Float32Array(n), neve: new Float32Array(n), visto: new Float32Array(n), mar: new Float32Array(n), casas, vias: [], marcos: [], cor: corDe(f) };
    const inb = (x, y) => x >= 0 && y >= 0 && x < N && y < N; const V = N + 1; const L1 = new Float32Array(N * N), R1 = new Float32Array(N * N); for (let i = 0; i < N * N; i++) { L1[i] = S.type[i] > T.SEA ? 1 : 0; R1[i] = S.type[i] === T.RIVER ? 1 : 0; } yield;
    const PES = [1, 2, 1]; const turva = A => { const B = new Float32Array(N * N); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let s = 0, p = 0; for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { const q = PES[i + 1] * PES[j + 1]; p += q; if (inb(x + i, y + j)) s += q * A[(y + j) * N + x + i]; } B[y * N + x] = s / p; } return B; };
    const LB = turva(L1); yield; const RB = turva(R1); yield; const le = (A, x, y) => { x -= 0.5; y -= 0.5; const i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j; const q = (p, r) => (inb(p, r) ? A[r * N + p] : 0); return (q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b; };
    const C = 8, cells = KN && KN.c ? KN.c : {}, NC = Math.ceil(N / C); const viu = (x, y) => { let m = 0; for (const c of meus) { const d = Math.hypot(c.x - x, c.y - y); m = Math.max(m, 1 - passo(12, 30, d)); } const cx = Math.floor(x / C), cy = Math.floor(y / C); for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { if (cx + i < 0 || cy + j < 0 || cx + i >= NC) continue; if (cells[(cy + j) * NC + cx + i]) { const d = Math.hypot((cx + i + 0.5) * C - x, (cy + j + 0.5) * C - y); m = Math.max(m, 1 - passo(C * 0.5, C * 1.5, d)); } } return m; };
    let hmx = 1; for (let j = 0; j < gh; j++) { if (j % 8 === 7) yield; for (let i = 0; i < gw; i++) {
      const k = j * gw + i, x = x0 + (i + 0.5) / gw * w, y = y0 + (j + 0.5) / gh * h, X = Math.floor(x), Y = Math.floor(y); let t = le(LB, x, y) * 2 - 1, sb = 0;
      if (inb(X, Y) && t > -0.6) { let e = 0; for (let b = -1; b < 2; b++) for (let a = -1; a < 2; a++) if (inb(X + a, Y + b)) e = Math.max(e, reg(X + a, Y + b)); let d = 1e9; for (const c of casas) d = Math.min(d, Math.hypot(c.x - x, c.y - y) * (c.meu ? 1 : 1.6)); const perto = 1 - passo(14, 70, d); sb = e >= 5 ? 0.35 + 0.65 * perto : e === 4 ? 0.8 : e === 3 ? 0.55 : e === 2 ? 0.25 : 0; if (!e) t = -1; else if (e < 2) t = -1; }
      D.ter[k] = t; D.visto[k] = sb; D.rio[k] = le(RB, x, y); const q = inb(X, Y) ? S.H[Y * V + X] - SEA : 0; D.alt[k] = Math.max(0, q); if (t > 0) hmx = Math.max(hmx, q); D.mar[k] = viu(x, y);
      if (inb(X, Y) && t > 0) { let m = 0, c = 0; for (let b = -1; b < 2; b++) for (let a = -1; a < 2; a++) if (inb(X + a, Y + b)) { c++; if (S.treeAt[(Y + b) * N + X + a]) m++; } D.mata[k] = m / c; D.neve[k] = S.temp ? 1 - S.temp[Y * N + X] / 255 : 0; } } }
    yield; D.hmx = hmx; const dentro = (x, y) => x > x0 && y > y0 && x < x0 + w && y < y0 + h; D.casas = casas.filter(c => dentro(c.x, c.y));
    // the roads: outside the streets of a town, from tile to tile, each drawn a little to the middle of its neighbours
    const E = new Uint8Array(N * N); const naRua = (x, y) => casas.some(c => Math.hypot(c.x - x, c.y - y) < c.r * 0.8); for (let y = 1; y < N - 1; y++) for (let x = 1; x < N - 1; x++) if (S.road[y * N + x] && dentro(x, y) && !naRua(x + 0.5, y + 0.5)) E[y * N + x] = 1; const VZ = [[1, 0], [0, 1], [-1, 0], [0, -1], [1, 1], [-1, 1], [-1, -1], [1, -1]];
    const lisa = i => { const x = i % N, y = (i / N) | 0; let a = x + 0.5, b = y + 0.5, c = 1; for (const [p, q] of VZ) if (E[(y + q) * N + x + p]) { a += x + p + 0.5; b += y + q + 0.5; c++; } return [a / c, b / c]; };
    for (let i = 0; i < N * N; i++) if (E[i] === 1) { const cam = [i]; E[i] = 2; let a = i; for (let g = 0; g < 400; g++) { const x = a % N, y = (a / N) | 0; let p = -1; for (const [u, v] of VZ) { const j = (y + v) * N + x + u; if (E[j] === 1) { p = j; break; } } if (p < 0) break; E[p] = 2; cam.push(p); a = p; } const a0 = lisa(cam[0]), b0 = lisa(cam[cam.length - 1]), vai = Math.hypot(b0[0] - a0[0], b0[1] - a0[1]); if (vai > 7 && cam.length < vai * 1.9) D.vias.push(cam.map(lisa)); } // (a way that goes somewhere: not the streets of a town, wound upon themselves)
    yield; D.meus = meus; D.marcos = Mp.marcos(D); return D;
  }
  // the pieces on it: its armies and its fleets where they are now, the enemy's near its towns (pure: only reads)
  Mp.marcos = function (D) {
    const S = G.S, fid = D.fid, f = G.Fac.get(fid), meus = D.meus, out = []; if (!f) return out; const dentro = (x, y) => x > D.x0 && y > D.y0 && x < D.x0 + D.w && y < D.y0 + D.h; const guerra = o => { const r = f.rel && f.rel[o]; return !!r && r.st === 'guerra'; }; const corDe = COR;
    if (S.wz && S.wz.armies) for (const a of S.wz.armies) { if (a.done) continue; const meu = a.fac === fid; if (!meu && !guerra(a.fac)) continue; let sx = 0, sy = 0, c = 0; for (const id of a.members || []) { const v = S.villagers.get(id); if (v && !v.aboard) { sx += v.x; sy += v.y; c++; } } if (c < 3) continue; const x = sx / c, y = sy / c; if (!dentro(x, y) || (!meu && !meus.some(q => Math.hypot(q.x - x, q.y - y) < 34))) continue; const o = G.Fac.get(a.fac); out.push({ id: 'e' + a.id, k: meu ? 'exercito' : 'inimigo', x, y, n: c, cor: o ? corDe(o) : '#222' }); }
    if (S.fleets) for (const l of S.fleets) { if (l.fac !== fid || l.end || l.done) continue; const ns = (l.ships || []).map(id => (S.ships || []).find(o => o.id === id)).filter(Boolean); if (!ns.length) continue; const x = ns.reduce((p, o) => p + o.x, 0) / ns.length, y = ns.reduce((p, o) => p + o.y, 0) / ns.length; if (dentro(x, y)) out.push({ id: 'f' + l.id, k: 'frota', x, y, n: ns.length, cor: corDe(f) }); }
    return out;
  };
  // (what is known has changed: the towns, the lands, the ground — not the pieces, which move by themselves)
  Mp.sig = function (fid) { const S = G.S, KN = S.know && S.know[fid]; let s = Mp.suporte(fid) + (S.typeVer || 0) + ':'; for (const q of S.settlements.values()) if (vive(q)) { const o = G.Fac.ofSet(q.id || q); s += q.id + (o ? 'f' + o.id : '') + 't' + (q.tier || 0) + ','; } if (KN) { for (const k in KN.r) s += k + '=' + KN.r[k].s + ';'; s += Object.keys(KN.c || {}).length >> 3; } return s; };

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
  function mao(p, voltas, treme, seed) { let q = p; for (let v = 0; v < voltas; v++) { const o = [], n = q.length, f = p.fechada; for (let i = 0; i < n; i++) { const a = q[f ? (i + n - 1) % n : Math.max(0, i - 1)], b = q[i], c = q[f ? (i + 1) % n : Math.min(n - 1, i + 1)]; o.push([(a[0] + 2 * b[0] + c[0]) / 4, (a[1] + 2 * b[1] + c[1]) / 4]); } q = o; } if (treme) q = q.map((b, i) => [b[0] + (H(i, seed, 3) - 0.5) * treme, b[1] + (H(i, seed, 4) - 0.5) * treme]); q.fechada = p.fechada; return q; }
  // how far each cell is from the shore, in cells: over the sea (+) and into the land (−)
  function* longe(D) { const { gw, gh, ter } = D; const n = gw * gh, A = new Float32Array(n).fill(1e6), B = new Float32Array(n).fill(1e6); for (let i = 0; i < n; i++) { if (ter[i] > 0) A[i] = 0; else B[i] = 0; } const passa = X => { for (let j = 0; j < gh; j++) for (let i = 0; i < gw; i++) { const k = j * gw + i; let v = X[k]; if (i) v = Math.min(v, X[k - 1] + 1); if (j) { v = Math.min(v, X[k - gw] + 1); if (i) v = Math.min(v, X[k - gw - 1] + 1.414); if (i < gw - 1) v = Math.min(v, X[k - gw + 1] + 1.414); } X[k] = v; } for (let j = gh - 1; j >= 0; j--) for (let i = gw - 1; i >= 0; i--) { const k = j * gw + i; let v = X[k]; if (i < gw - 1) v = Math.min(v, X[k + 1] + 1); if (j < gh - 1) { v = Math.min(v, X[k + gw] + 1); if (i) v = Math.min(v, X[k + gw - 1] + 1.414); if (i < gw - 1) v = Math.min(v, X[k + gw + 1] + 1.414); } X[k] = v; } }; passa(A); yield; passa(B); yield; const O = new Float32Array(n); for (let i = 0; i < n; i++) O[i] = ter[i] > 0 ? -B[i] : A[i]; return O; }
  // R: { costa: lines, aguas: [lines at 1.6, 3, 4.8… cells out], rios: lines (closed bands), montes: [{ x, y, s, k (0–1 how high), neve }], arvores: [{ x, y, s, k }],
  // vias, casas, marcos — all in the sheet's units: x from 0 to 1, y from 0 to 1 / asp }
  function* risque(D) {
    const { gw, gh } = D, e = 1 / gw; const pt = p => [(p[0] + 0.5) * e, (p[1] + 0.5) * e]; const lin = L => { const q = L.map(pt); q.fechada = L.fechada; return q; }; const R = { D, asp: gw / gh, alto: gh / gw, e }; const at = (A, x, y) => { const i = clamp(Math.floor(x * gw), 0, gw - 1), j = clamp(Math.floor(y * gw), 0, gh - 1); return A[j * gw + i]; }; R.at = (k, x, y) => at(D[k], x, y);
    R.costa = (yield* curva(D, D.ter, 0)).map((l, i) => lin(mao(l, 2, 0.18, i))); yield; D.fora = yield* longe(D); R.aguas = []; for (const [z, n] of [1.7, 3.3, 5.4, 8].entries()) { yield; const A = new Float32Array(gw * gh); for (let i = 0; i < A.length; i++) A[i] = n - D.fora[i]; R.aguas.push((yield* curva(D, A, 0)).map((l, i) => lin(mao(l, 3, 0.25, i + 77 * z)))); } yield;
    const RI = new Float32Array(gw * gh); for (let i = 0; i < RI.length; i++) RI[i] = D.ter[i] > -0.5 && D.visto[i] > 0.1 ? D.rio[i] - 0.3 : -0.3; R.rios = (yield* curva(D, RI, 0)).map((l, i) => lin(mao(l, 2, 0.1, i + 900)));
    const px = (x, y) => [(x - D.x0) / D.w, (y - D.y0) / D.w]; R.casas = D.casas.map(c => { const p = px(c.x, c.y); return Object.assign({}, c, { x: p[0], y: p[1] }); }).sort((a, b) => a.y - b.y); R.marcos = D.marcos.map(c => { const p = px(c.x, c.y); return Object.assign({}, c, { x: p[0], y: p[1] }); }); R.vias = D.vias.map((v, i) => mao(v.map(p => px(p[0], p[1])), 2, 0, i)).filter(v => v.length > 3); yield;
    const livre = (x, y, r) => R.casas.every(c => Math.hypot(c.x - x, (c.y - y) * 1.15) > r + (c.meu ? 0.022 : 0.015) + c.t * 0.004);
    // the mountains: the highest first, each keeping the others away by its size
    const q = 0.5 / gw * 2.4, cand = []; for (let y = q, j = 0; y < R.alto; y += q, j++) { if (j % 24 === 23) yield; for (let x = q, i = 0; x < 1; x += q, i++) { const X = x + (H(i, j, 11) - 0.5) * q, Y = y + (H(i, j, 12) - 0.5) * q; if (at(D.ter, X, Y) < 0.3 || at(D.visto, X, Y) < 0.3) continue; const h = at(D.alt, X, Y); if (h < 4.2 || at(D.rio, X, Y) > 0.1) continue; cand.push({ x: X, y: Y, h, k: clamp((h - 4.2) / Math.max(8, Math.min(22, D.hmx - 4.2)), 0, 1), neve: at(D.neve, X, Y), i: cand.length }); } } yield; cand.sort((a, b) => b.h - a.h || a.i - b.i);
    R.montes = []; let vez = 0; for (const c of cand) { if (++vez % 150 === 0) yield; const s = 0.016 + 0.026 * c.k; if (!livre(c.x, c.y, s * 0.9)) continue; if (R.montes.every(m => Math.hypot(m.x - c.x, (m.y - c.y) * 1.7) > (m.s + s) * 0.62)) { c.s = s; R.montes.push(c); if (R.montes.length > 260) break; } } R.montes.sort((a, b) => a.y - b.y);
    // the woods: a tree where the trees are, off the mountains, the waters, the towns and the roads
    R.arvores = []; const q2 = 0.0125; const via = new Set(); for (const v of R.vias) for (const p of v) via.add(Math.floor(p[0] / q2) + ',' + Math.floor(p[1] / q2)); for (let y = q2, j = 0; y < R.alto; y += q2 * 0.92, j++) { if (j % 6 === 5) yield; for (let x = q2, i = 0; x < 1; x += q2, i++) { const X = x + (j & 1 ? q2 / 2 : 0) + (H(i, j, 21) - 0.5) * q2 * 0.7, Y = y + (H(i, j, 22) - 0.5) * q2 * 0.7; const m = at(D.mata, X, Y); if (m < 0.34 || at(D.ter, X, Y) < 0.5 || at(D.visto, X, Y) < 0.42 || at(D.rio, X, Y) > 0.12 || at(D.fora, X, Y) > -1.6) continue; if (H(i, j, 23) > 0.35 + m) continue; if (!livre(X, Y, 0.012) || via.has(Math.floor(X / q2) + ',' + Math.floor(Y / q2)) || R.montes.some(o => Math.abs(o.x - X) < o.s * 0.75 && Y - o.y < o.s * 0.25 && o.y - Y < o.s * 1.0)) continue; R.arvores.push({ x: X, y: Y, s: 0.0078 + 0.003 * H(i, j, 24), k: H(i, j, 25), neve: at(D.neve, X, Y) }); } }
    return R;
  }
  Mp.passo = passo; Mp.H = H; Mp.mix = mix; Mp.clamp = clamp;
  // the whole sheet at once (the proofs, a picture): cx a 2D context, w its width in points
  Mp.pinta = function (cx, D, w) { const R = Mp.risca(D); const P = Mp.arte(cx, R, w); while (!P.anda()) { /* (all its steps) */ } return R; };

  // ------------------------------ on the table ------------------------------
  Mp.LARGO = [0, 1024, 1536, 2048]; // (the sheet's width in points, by the quality of the noble things)
  // the sheets lying on a table now, by their building; and where one is, for an eye that goes to it: its middle, the way along it (ex, to the
  // east) and down it (ez, to the south), in the world's metres, its size, and where on it the people's capital is
  const VIVAS = new Map();
  Mp.folha = function (b) {
    const q = b && VIVAS.get(b.id); if (!q || !q.est.D || !q.grp.parent) return null; q.grp.updateWorldMatrix(true, false); const m = q.grp.matrixWorld.elements, { D, w, d } = q.est; const c = D.meus.find(o => o.cap) || D.meus[0];
    return { c: [m[12], m[13], m[14]], ex: [m[0], m[1], m[2]], ez: [m[8], m[9], m[10]], w, d: q.d, cap: [((c.x - D.x0) / D.w - 0.5) * w, ((c.y - D.y0) / D.h - 0.5) * d] };
  };
  // which way the sheet lies: it is read from its south, and that is the side of the table with the room before it, where the council sits — never the
  // wall at its back —; with both sides as free, the side the widest way in is on (laid as the table stood, a table along the wall had the realm
  // upside down before everybody at it: L-2631). What to turn it by
  Mp.vira = function (S, it) {
    const r = it.ry || 0, sx = Math.sin(r), sz = Math.cos(r), ate = k => { let t = 0; while (t < 6 && Math.abs(it.x + sx * k * t) < S.W / 2 && Math.abs(it.z + sz * k * t) < S.D / 2) t += 0.05; return t; }; const a = ate(1), b = ate(-1); if (Math.abs(a - b) > 0.3) return a > b ? 0 : Math.PI;
    let larga = 0, lado = 0; for (const k in S.lados) { const F = S.lados[k]; for (const v of F.vaos || []) { if (v.tipo === 'janela' || v.grade) continue; const u = (v.u0 + v.u1) / 2, z = (F.o[0] + F.u[0] * u - it.x) * sx + (F.o[1] + F.u[1] * u - it.z) * sz; if (Math.abs(z) > 0.3 && v.u1 - v.u0 > larga + 1e-6) { larga = v.u1 - v.u0; lado = z; } } }
    return lado < 0 ? Math.PI : 0;
  };
  Mp.OLHA = 1.5; Mp.RELE = 6; // (seconds between two looks at the pieces, at what is known)
  // a little shape of many: turned pieces and flat ones, each its colour, one mesh
  function Lote() { this.P = []; this.N = []; this.C = []; this.I = []; }
  Lote.prototype = {
    v(p, n, c) { this.P.push(p[0], p[1], p[2]); this.N.push(n[0], n[1], n[2]); this.C.push(c[0], c[1], c[2]); return this.P.length / 3 - 1; },
    // (turned: [[radius, height]…] from its foot up, at p, squeezed — kx, kz —, turned by ry)
    torno(perf, p, q) { q = q || {}; const n = q.n || 12, kx = q.kx || 1, kz = q.kz || 1, a0 = q.ry || 0, c = q.cor || [1, 1, 1], b0 = this.P.length / 3; for (let j = 0; j < perf.length; j++) { const a = perf[Math.max(0, j - 1)], b = perf[Math.min(perf.length - 1, j + 1)]; let nr = b[1] - a[1], ny = a[0] - b[0]; const l = Math.hypot(nr, ny) || 1; nr /= l; ny /= l; for (let i = 0; i <= n; i++) { const t = i / n * Math.PI * 2; const x = Math.cos(t) * kx, z = Math.sin(t) * kz, C = Math.cos(a0), Q = Math.sin(a0); this.v([p[0] + (x * C + z * Q) * perf[j][0], p[1] + perf[j][1], p[2] + (z * C - x * Q) * perf[j][0]], [(Math.cos(t) * C + Math.sin(t) * Q) * nr, ny, (Math.sin(t) * C - Math.cos(t) * Q) * nr], c); } }
      for (let j = 0; j + 1 < perf.length; j++) for (let i = 0; i < n; i++) { const k = b0 + j * (n + 1) + i; this.I.push(k, k + n + 1, k + 1, k + 1, k + n + 1, k + n + 2); } return this; },
    tri(a, b, c, cor) { const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], w = [c[0] - a[0], c[1] - a[1], c[2] - a[2]]; const n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(n[0], n[1], n[2]) || 1; const m = n.map(q => q / l); const k = [this.v(a, m, cor), this.v(b, m, cor), this.v(c, m, cor)]; this.I.push(k[0], k[1], k[2]); const o = m.map(q => -q); const e = [this.v(a, o, cor), this.v(c, o, cor), this.v(b, o, cor)]; this.I.push(e[0], e[1], e[2]); return this; },
    geo() { const g = new THREE.BufferGeometry(), n = this.P.length / 3; g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(this.P), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(this.N), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(n * 2).fill(0.5), 2)); const c = new Uint8Array(n * 3); for (let i = 0; i < c.length; i++) c[i] = Math.round(clamp(this.C[i], 0, 1) * 255); g.setAttribute('color', new THREE.BufferAttribute(c, 3, true)); g.setIndex(this.I); g.computeBoundingSphere(); return g; } };
  const RGB = h => { const c = new THREE.Color(h); return [c.r, c.g, c.b]; };
  // the sheet: w × d metres, its middle at the origin, its top looking up; how each people's lies — flat and nailed by its weights, two of its
  // corners rolled up again from the years in the tube; the hide with the edge of a hide; the first cities' a slab of clay, round at its rim
  Mp.formaFolha = function (w, d, base, seed) {
    THREE = THREE || window.THREE;
    const laje = base === 'barro' || base === 'madeira', BR = base === 'barro' ? 0.03 : 0.005, nx = laje ? 40 : 56, nz = laje ? 24 : 34; const P = [], U = [], C = [], I = []; const ruido = (x, z, s) => Math.sin(x * 7.1 + s) * Math.sin(z * 9.3 + s * 1.7) * 0.6 + Math.sin(x * 15.7 - z * 11.9 + s * 2.3) * 0.4; const roi = base === 'couro' ? 0.0065 : base === 'amate' ? 0.006 : 0.0035;
    const eixo = (n, l) => { const o = []; for (let i = 0; i <= n; i++) { let t = i / n; if (laje) t = i < 6 ? [0, 0.004, 0.011, 0.02, 0.032, 0.05][i] : i > n - 6 ? 1 - [0, 0.004, 0.011, 0.02, 0.032, 0.05][n - i] : 0.05 + (i - 5) / (n - 10) * 0.9; o.push(t * l - l / 2); } return o; }; const X = eixo(nx, w), Z = eixo(nz, d);
    const CANTOS = [[-1, -1, 0.15, 0.030], [1, 1, 0.19, 0.036], [1, -1, 0.05, 0.05], [-1, 1, 0.06, 0.05]].map(([a, b, s, r], i) => [a, b, s * (0.85 + 0.3 * H(seed, i, 5)), r]); const ALT = base === 'barro' ? 0.034 : 0.017;
    for (let j = 0; j <= nz; j++) for (let i = 0; i <= nx; i++) { let x = X[i], z = Z[j], y = 0, sh = 1; const u = x / w + 0.5, v = 0.5 - z / d;
      if (laje) { const e = Math.min(w / 2 - Math.abs(x), d / 2 - Math.abs(z)); const t = clamp(e / BR, 0, 1); y = ALT * Math.sqrt(1 - (1 - t) * (1 - t)) + BR * 0.05 * ruido(x * 2, z * 2, seed); sh = 0.55 + 0.45 * passo(0, 0.55, t); const cq = Math.hypot(Math.max(0, Math.abs(x) - w / 2 + 0.05), Math.max(0, Math.abs(z) - d / 2 + 0.05)) - 0.05; if (cq > 0 && base === 'barro') { const k = 1 - cq / Math.hypot(x, z); x *= k; z *= k; } }
      else { const bx = Math.abs(x) > w / 2 - 1e-6 ? 1 : 0, bz = Math.abs(z) > d / 2 - 1e-6 ? 1 : 0; if (bx) x += Math.sign(x) * roi * ruido(z * 3.1, 0.4, seed); if (bz) z += Math.sign(z) * roi * ruido(x * 3.1, 1.9, seed + 3); y = 0.0022 + 0.0011 * ruido(x * 1.4, z * 1.6, seed); const dob = (a, l) => 0.0030 * Math.exp(-Math.abs(a) / 0.02) * l; y += dob(x - w * (1 / 3 - 0.5), 1) + dob(x - w * (2 / 3 - 0.5), 0.8) + dob(z, 0.7);
        for (const [a, b, s0, r] of CANTOS) { const q = Math.SQRT1_2, s = ((w / 2 - x * a) + (d / 2 - z * b)) * q; if (s < s0) { const t = Math.min((s0 - s) / r, 4.4); const l = s0 - r * Math.sin(t); const dl = l - s; x -= a * dl * q; z -= b * dl * q; y += r * (1 - Math.cos(t)); sh *= 1 - 0.25 * passo(0.3, 2.6, t); } else sh *= 1 - 0.3 * Math.exp(-(s - s0) / 0.018); } }
      P.push(x, y, z); U.push(u, v); C.push(sh, sh, sh); }
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const k = j * (nx + 1) + i; I.push(k, k + nx + 1, k + 1, k + 1, k + nx + 1, k + nx + 2); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(U), 2)); g.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(C.map(c => Math.round(clamp(c, 0, 1) * 255))), 3, true)); g.setIndex(I); g.computeVertexNormals(); g.computeBoundingSphere(); return g;
  };
  // the weights that hold it: the river's pebbles; the Greek's and the Roman's, turned discs of the marble of the hall
  function pesos(w, d, povo, base, seed) {
    const L = new Lote(); const nob = povo === 'grego' || povo === 'romano'; const cor = nob ? [0.86, 0.83, 0.77] : povo === 'egipcio' ? [0.23, 0.22, 0.22] : povo === 'asteca' ? [0.16, 0.17, 0.18] : [0.42, 0.41, 0.4]; if (base === 'barro' || base === 'madeira') return null;
    [[-0.44, 0.36], [0.43, -0.37], [-0.16, -0.44], [0.17, 0.44]].forEach(([a, b], i) => { const p = [a * w, 0.002, b * d], k = 0.9 + 0.25 * H(seed, i, 6); const c = cor.map(v => v * (0.88 + 0.24 * H(seed, i, 7)));
      if (nob) { L.torno([[0, 0], [0.026 * k, 0], [0.028 * k, 0.003], [0.028 * k, 0.010], [0.0245 * k, 0.0135], [0.012, 0.0145], [0.0075, 0.018], [0.0095, 0.024], [0.0075, 0.029], [0, 0.0305]], p, { n: 18, cor: c }); }
      else L.torno([[0, 0], [0.55, 0.02], [0.86, 0.17], [1, 0.42], [0.9, 0.7], [0.6, 0.92], [0.25, 0.995], [0, 1]].map(([r, h]) => [r * 0.03 * k, h * 0.022 * k]), p, { n: 14, kx: 1.25, kz: 0.86, ry: H(seed, i, 8) * 3, cor: c }); }); return L.geo();
  }
  // the council's pieces: a turned man-at-arms, the standard of an army with its pennant, a ship (white, to be dyed: its people's colour)
  const PECAS = { homem: L => L.torno([[0, 0], [0.0062, 0], [0.0066, 0.0016], [0.0036, 0.0045], [0.0027, 0.0125], [0.0046, 0.0150], [0.0022, 0.0165], [0.0040, 0.0195], [0.0034, 0.0228], [0, 0.0242]], [0, 0, 0], { n: 10 }),
    estandarte: L => { L.torno([[0, 0], [0.0108, 0], [0.0114, 0.0024], [0.0062, 0.0070], [0.0042, 0.0230], [0.0070, 0.0262], [0.0030, 0.0290], [0.0014, 0.0300], [0.0012, 0.0660], [0.0021, 0.0680], [0, 0.0705]], [0, 0, 0], { n: 12 }); L.tri([0.001, 0.0655, 0], [0.029, 0.0572, 0.002], [0.001, 0.0480, 0], [1, 1, 1]); },
    navio: L => { L.torno([[0, 0], [0.0040, 0], [0.0100, 0.0040], [0.0118, 0.0098], [0.0100, 0.0104], [0, 0.0082]], [0, 0, 0], { n: 14, kx: 2.1, kz: 0.72 }); L.torno([[0.0011, 0.006], [0.0009, 0.0420], [0, 0.0425]], [0, 0, 0], { n: 6 }); L.tri([-0.014, 0.0385, 0.0012], [0.014, 0.0385, 0.0012], [0.0125, 0.0165, 0.0040], [1, 1, 1]); L.tri([-0.014, 0.0385, 0.0012], [0.0125, 0.0165, 0.0040], [-0.0125, 0.0165, 0.0040], [1, 1, 1]); } };
  Mp.MAX = 40;
  function pecas(ob, chao) {
    const N = G.Nobre3D, M = {}; const mt = chao || new THREE.MeshBasicMaterial({ color: 0xdddddd }); const grp = new THREE.Group(); grp.matrixAutoUpdate = false; for (const k in PECAS) { const L = new Lote(); PECAS[k](L); const g = L.geo(); ob.geos.push(g); const m = new THREE.InstancedMesh(g, mt, Mp.MAX); m.count = 0; m.frustumCulled = false; m.matrixAutoUpdate = false; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.setColorAt(0, new THREE.Color(1, 1, 1)); m.name = 'mapa:' + k; if (N.malha) N.malha(m); grp.add(m); M[k] = m; }
    const mm = new THREE.Matrix4(), c = new THREE.Color(), osso = new THREE.Color('#e9dcc0'), onde = new Map(); const poe = (k, x, y, z, ry, cor) => { const m = M[k]; if (m.count >= Mp.MAX) return; mm.makeRotationY(ry); mm.setPosition(x, y, z); m.setMatrixAt(m.count, mm); m.setColorAt(m.count, cor); m.count++; };
    return { grp, larga() { for (const k in M) M[k].dispose(); },
      // (L: the pieces of D.marcos in the sheet's own metres; they go to where the army has gone by little hops of a hand, a third of the way each look)
      poe(L) { for (const k in M) M[k].count = 0; const vistos = new Set(); for (const q of L) { let p = onde.get(q.id); if (!p) onde.set(q.id, p = { x: q.x, z: q.z }); p.x += (q.x - p.x) * 0.4; p.z += (q.z - p.z) * 0.4; vistos.add(q.id); const h = H(q.id.length, +q.id.slice(1) | 0, 9); c.set(q.cor); const y = 0.0035; if (q.k === 'frota') { const n = Math.min(5, q.n); for (let i = 0; i < n; i++) poe('navio', p.x + (i % 2) * 0.03 - 0.015 * (n > 1), y, p.z + ((i >> 1) - (n - 1) / 4) * 0.024, h * 0.8 - 0.4, c); continue; }
          poe('estandarte', p.x, y, p.z, h * 0.5 - 0.25, c); const n = clamp(Math.round(q.n / 6), 1, 8), cor = q.k === 'inimigo' ? new THREE.Color('#3a2a22') : osso; for (let i = 0; i < n; i++) { const a = -1.1 + 2.2 * (n > 1 ? i / (n - 1) : 0.5); poe('homem', p.x + Math.sin(a) * 0.026, y, p.z + 0.012 + Math.cos(a) * 0.016, h * 6, cor); } }
        for (const id of [...onde.keys()]) if (!vistos.has(id)) onde.delete(id); for (const k in M) { M[k].instanceMatrix.needsUpdate = true; if (M[k].instanceColor) M[k].instanceColor.needsUpdate = true; } } };
  }
  // the painting of a sheet, step by step: yields until its canvas is whole; returns { tela, D, sig }, or null where that people has no map
  function* pinte(fid, asp, w) {
    const sig = Mp.sig(fid); const D = yield* leia(fid, asp); if (!D) return null; const R = yield* risque(D); yield; let tela = null, cx = null; if (typeof document !== 'undefined' && document.createElement) { tela = document.createElement('canvas'); tela.width = w; tela.height = Math.round(w * R.alto / 4) * 4; cx = tela.getContext('2d'); } if (!cx) return { tela: null, D, sig, alto: R.alto };
    const A = Mp.arte(cx, R, w); while (!A.anda()) yield; return { tela, D, sig, alto: R.alto };
  }
  // (how big the sheet is on a table: the top's width less a margin, twice as long as it is wide; the lamps of the council stand at its ends)
  Mp.mede = (it, mg) => { const d = Math.min(it.d - 2 * (mg === undefined ? 0.13 : mg), 1.05); return { w: Math.min(it.w - 0.5, d * 2.05), d }; };
  // the kit's door: the sheet of the realm on the table it — y: the table's top (its model's, or its own height); ry; margem: how much of the
  // top is left bare round it. Nothing where nobody governs from there, nor before the people can paint: the sheet needs its own stuff (D-440)
  function porta(K, S, ob, tools) {
    K.mapa = function (it, q) {
      q = q || {}; THREE = THREE || window.THREE; const N = G.Nobre3D, b = q.b || S.b; if (!it || !THREE || !b || !Mp.pode(b)) return false; const fid = G.Fac.ofSet(b.set) ? G.Fac.ofSet(b.set).id : 0; if (!fid) return false; ob.temMapa = true; const M = N.modelo(ob.povo, q.modelo || 'mesa-conselho'); const topo = it.y + (q.y !== undefined ? q.y : M ? M.box[4] + 0.012 : it.h + 0.012); const mg = q.margem === undefined ? 0.13 : q.margem;
      const { w, d } = Mp.mede(it, mg); if (w < d) return false; const asp = w / d; const nv = N.nivel ? N.nivel() : 1, W = Mp.LARGO[clamp(nv || 1, 1, 3)]; const seed = b.id; const grp = new THREE.Group(); grp.name = 'mapa'; grp.matrixAutoUpdate = false; grp.matrix.makeRotationY((it.ry || 0) + (q.ry === undefined ? Mp.vira(S, it) : q.ry)); grp.matrix.setPosition(it.x, topo, it.z);
      const gen = pinte(fid, asp, W); const est = { fid, D: null, sig: '', pt: null, folha: null, pecas: null, gen: null, t: 0, r: 0, w, d };
      const veste = o => { est.D = o.D; est.sig = o.sig; const pn = o.tela && N.pintado ? N.pintado({ a: o.tela, ouro: Mp.OURO, relevo: o.D.povo === 'classico' ? 2.6 : 0.5, liso: o.D.base === 'barro' ? 0.82 : 0.72 }) : null; const mt = pn ? pn.mat({ corte: 'trama', dupla: true, vcor: true, precioso: S.precioso }) : new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }); if (est.folha) est.folha.material = mt; if (est.pt) est.pt.larga(); est.pt = pn; return mt; };
      const passo1 = () => { const r = gen.next(); if (!r.done) { ob.fila.unshift(passo1); return; } if (!r.value) return; const mt = veste(r.value); const d2 = w * r.value.alto; const g = Mp.formaFolha(w, Math.min(d, d2), r.value.D.base, seed); ob.geos.push(g); const m = est.folha = new THREE.Mesh(g, mt); m.name = 'mapa:folha'; m.matrixAutoUpdate = false; if (N.malha) N.malha(m); grp.add(m); ob.custo.chamadas++; ob.custo.tri += g.index.count / 3;
        const nt = Mp.neutro(S.precioso); const gp = pesos(w, d, ob.povo, r.value.D.base, seed); if (gp) { ob.geos.push(gp); const p = new THREE.Mesh(gp, nt || new THREE.MeshBasicMaterial({ vertexColors: true })); p.name = 'mapa:pesos'; p.matrixAutoUpdate = false; if (N.malha) N.malha(p); grp.add(p); ob.custo.chamadas++; ob.custo.tri += gp.index.count / 3; }
        est.pecas = pecas(ob, nt); grp.add(est.pecas.grp); move(); ob.mapa = est; ob.grupo().add(grp); VIVAS.set(b.id, viva = { grp, est, d: Math.min(d, d2) }); }; let viva = null; tools.faz(passo1);
      const move = () => { const D = est.D; if (!D || !est.pecas) return; est.pecas.poe(Mp.marcos(D).map(q => Object.assign({}, q, { x: ((q.x - D.x0) / D.w - 0.5) * w, z: ((q.y - D.y0) / D.h - 0.5) * d }))); };
      ob.vivos.push({ quadro(rdt, perto) { if (!est.folha || !perto) return; est.t += rdt; est.r += rdt; if (est.t > Mp.OLHA) { est.t = 0; move(); } if (est.gen) { const t0 = performance.now(); let r; do r = est.gen.next(); while (!r.done && performance.now() - t0 < 2); if (r.done) { est.gen = null; if (r.value) veste(r.value); } } else if (est.r > Mp.RELE) { est.r = 0; if (Mp.sig(fid) !== est.sig) est.gen = pinte(fid, asp, W); } },
        larga() { if (viva && VIVAS.get(b.id) === viva) VIVAS.delete(b.id); if (est.pt) est.pt.larga(); if (est.pecas) est.pecas.larga(); est.gen = null; } });
      return true; };
  }
  // (who has a map: the table of who governs, with what the people knows — it is a drawing: no art of the letters is asked —, on the stuff it has)
  Mp.pode = b => { const f = G.S && G.Fac && G.Fac.ofSet(b.set); return !!(f && G.Know && G.S.know); };
  Mp.OURO = '#e6b23c'; // (the colour that is gold leaf on the sheets, where the people has gold — N.pintado)
  let NEUTRO = null; Mp.neutro = function (precioso) { const N = G.Nobre3D; if (!N || !N.pintado || typeof document === 'undefined') return null; if (!NEUTRO) { const c = document.createElement('canvas'); c.width = c.height = 4; const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, 4, 4); NEUTRO = N.pintado({ a: c, relevo: 0, liso: 0.42 }); } return NEUTRO ? NEUTRO.mat({ corte: 'trama', vcor: true, precioso }) : null; };
  // (every council's table has it: the map is the world's, not the recipe's; a recipe that laid it its own way is left)
  if (G.Sala3D && G.Sala3D.MAIS) { G.Sala3D.MAIS.push(porta); G.Sala3D.DEPOIS.push((S, K, ob) => { for (const it of S.itens || []) if (it.kind === 'mesa-conselho' && ob.toma.has(it.id) && !ob.temMapa) K.mapa(it); }); }
})(window.G);
