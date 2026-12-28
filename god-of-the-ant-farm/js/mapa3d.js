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
  const Mp = G.Mapa3D = {}, Ma = G.Mapa; let THREE = null; const { clamp, mix, passo, H } = Ma;
  // (what the people knows, the stuff it draws on and the lines of the land are of js/mapa.js, the one map of the game: here their doors for the table)
  // D: { fid, povo, N, x0, y0, w, h (the window, in tiles), gw, gh (cells), ter, rio, alt, mata, neve, visto, mar, casas: [{ x, y, t (its tier), cap, meu, cor }],
  // vias: [[x, y]…]…, marcos: [{ k: 'exercito' | 'frota' | 'inimigo', x, y, n, cor }] } — the long works in steps (yield), so a room that opens never stops
  // a frame for them; asked at once, all of them
  Mp.suporte = Ma.suporte; Mp.leia = Ma.leia; Mp.risque = Ma.risque; Mp.marcos = Ma.marcos; Mp.dados = (fid, asp) => Ma.tudo(Ma.leia(fid, asp)); Mp.risca = D => Ma.tudo(Ma.risque(D)); const risque = Ma.risque;
  // (what is known has changed: the towns, the lands, the ground — not the pieces, which move by themselves)
  // (the houses are on it too, D-1390: every work begun, finished, burning or gone is another sheet; the ways of trade are not painted on it)
  Mp.sig = (fid, asp) => Ma.sig(Ma.reino(fid, asp || 2.05), Ma.PINTA);

  Mp.passo = passo; Mp.H = H; Mp.mix = mix; Mp.clamp = clamp;
  // the whole sheet at once (the proofs, a picture): cx a 2D context, D the realm's (Mp.dados) or what G.Mapa.le gave of any window — a town's plan —, w its width in points
  Mp.pinta = function (cx, D, w) { const R = Mp.risca(D.terra ? Ma.abre(D) : D); const P = Mp.arte(cx, R, w); while (!P.anda()) { /* (all its steps) */ } return R; };

  // ------------------------------ on the table ------------------------------
  Mp.LARGO = [0, 1536, 2048, 3072]; // (the sheet's width in points, by the quality of the noble things)
  // the sheets lying on a table now, by their building and the table they lie on — the council's answers for the building; another table's (the study's, D-1080)
  // only when it is asked for by its own number, it: the last sheet laid took the council's place, and gone, left it without any (L-2338) —; and where one is, for an eye that goes to it: its middle, the way along it (ex, to the
  // east) and down it (ez, to the south), in the world's metres, its size, and where on it the people's capital is
  const VIVAS = new Map(), viva = (b, it) => { const V = b && VIVAS.get(b.id); if (!V) return null; for (const [k, q] of V) if (it === undefined ? q.conselho : k === it) return q; return null; };
  Mp.folha = function (b, it) {
    const q = viva(b, it); if (!q || !q.est.D || !q.grp.parent) return null; q.grp.updateWorldMatrix(true, false); const m = q.grp.matrixWorld.elements, { D, w, d } = q.est; const c = D.meus.find(o => o.cap) || D.meus[0];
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
  // (the realm as G.Mapa reads it, its own towns house by house; J, L given: any other sheet, a town's plan)
  function* pinte(fid, asp, w, J, L) {
    const sig = Mp.sig(fid, asp); if (!L) { J = Ma.reino(fid, asp); if (!J) return null; L = yield* Ma.lendo(J); } yield; const D = Ma.abre(L); yield; const R = yield* risque(D); yield; let tela = null, cx = null; if (typeof document !== 'undefined' && document.createElement) { tela = document.createElement('canvas'); tela.width = w; tela.height = Math.round(w * R.alto / 4) * 4; cx = tela.getContext('2d'); } if (!cx) return { tela: null, D, sig, alto: R.alto };
    const A = Mp.arte(cx, R, w); let k = 0; while (!A.anda()) yield (++k % 8 ? undefined : { tela, D, sig, alto: R.alto, parte: A.k / A.n }); return { tela, D, sig, alto: R.alto };
  }
  // the second sheet, over the first: a town's plan, unrolled from the west in half a second as soon as its ground is painted, the rest of it painted in
  // slices under the eyes; and rolled up again (a slab of clay, or a board, is laid down and taken away). Its card's memory is given back when it goes
  Mp.ROLO = 0.5; Mp.MS = 6; // (s of paper; ms of painting a frame while an eye is over it)
  function segunda(q) {
    let cur = null, gen = null, quer = null, capa = null; const solta = c => { if (!c) return; q.grp.remove(c.m); c.g.dispose(); if (c.pt) c.pt.larga(); if (c.tela) c.tela.width = c.tela.height = 0; };
    // (rolled up to a length: what is past it goes round and round a roll that grows)
    const rola = c => { const s = c.s, P = c.g.attributes.position, O = c.P0; if (c.laje) { c.m.matrix.setPosition(0, 0.006 + 0.32 * (1 - s) * (1 - s), 0); c.m.visible = s > 0.02; return; } const k = s * (q.w + 0.12) - q.w / 2; for (let i = 0; i < P.count; i++) { const x = O[i * 3], y = O[i * 3 + 1]; const l = x - k; if (l <= 0) { P.setXYZ(i, x, y, O[i * 3 + 2]); continue; } const r = 0.017 + l * 0.0045, t = l / r; P.setXYZ(i, k + Math.sin(t) * r, y + r * (1 - Math.cos(t)), O[i * 3 + 2]); } P.needsUpdate = true; c.g.computeVertexNormals(); c.m.visible = s > 0.004; };
    const nasce = o => { const laje = o.D.base === 'barro' || o.D.base === 'madeira', g = Mp.formaFolha(q.w, q.d, o.D.base, q.seed + 7), { pn, mt } = q.mat(o.tela, o.D); const m = new THREE.Mesh(g, mt); m.name = 'mapa:segunda'; m.matrixAutoUpdate = false; m.frustumCulled = false; m.matrix.setPosition(0, 0.006, 0); if (q.malha) q.malha(m); q.grp.add(m); solta(cur); cur = { m, g, pt: pn, laje, P0: g.attributes.position.array.slice(), s: 0, vai: 1, J: o.D.L.J, D: o.D }; rola(cur); };
    const veste = (tela, D) => { const { pn, mt } = q.mat(tela, D); cur.m.material = mt; if (cur.pt) cur.pt.larga(); cur.pt = pn; };
    return { J: () => (cur && cur.vai > 0 ? cur.J : quer), cobre: () => !!(cur && cur.s > 0.5), aberta: set => !!(cur && cur.vai > 0 && cur.s >= 1 && cur.J.set === set), vem: () => !!gen, pinta: () => !!gen, malha: () => cur && cur.m,
      mostra(J, L) { capa = null; if (!J) { gen = null; quer = null; if (cur) cur.vai = -1; return; } const mesma = cur && cur.vai > 0 && cur.J.set === J.set; quer = J; gen = pinte(J.fid, J.asp, q.W, J, L); gen.mesma = mesma; gen.viu = mesma ? 2 : 0; },
      // (another picture over the sheet for a while — the town that grows —: a canvas of the asker's, never kept)
      cobreCom(c) { if (!cur || !c) { if (capa && cur && cur.pt0) { if (cur.pt) cur.pt.larga(); cur.pt = cur.pt0; cur.m.material = cur.mt0; cur.pt0 = cur.mt0 = null; } capa = null; return; } const { pn, mt } = q.mat(c, cur.D); if (!capa) { cur.pt0 = cur.pt; cur.mt0 = cur.m.material; cur.pt = null; } capa = c; if (cur.pt) cur.pt.larga(); cur.pt = pn; cur.m.material = mt; },
      quadro(rdt, olhada) {
        if (gen) { const t0 = performance.now(), ms = olhada ? Mp.MS : 2; let r, meio = null; do { r = gen.next(); if (!r.done && r.value && r.value.tela) meio = r.value; } while (!r.done && performance.now() - t0 < ms);
          if (r.done) { gen.mesma = 0; const o = r.value; gen = null; if (o) { if (!cur || cur.vai < 0 || cur.J.set !== o.D.set) nasce(o); else veste(o.tela, o.D); cur.D = o.D; cur.J = o.D.L.J; if (o.tela) o.tela.width = o.tela.height = 0; } }
          else if (meio && gen.viu < 2 && meio.parte > [0.16, 0.6][gen.viu]) { if (!gen.viu) nasce(meio); else veste(meio.tela, meio.D); gen.viu++; } }
        if (cur && (cur.vai > 0 ? cur.s < 1 : true)) { cur.s = clamp(cur.s + cur.vai * Math.min(rdt, 0.05) / Mp.ROLO, 0, 1); rola(cur); if (cur.vai < 0 && cur.s <= 0) { solta(cur); cur = null; } } },
      larga() { gen = null; if (cur && cur.pt0) cur.pt0.larga(); solta(cur); cur = null; } };
  }
  // the doors of it, by the building whose table it is: a sheet (J, L: a window and what G.Mapa read of it) unrolled over the realm's — or, nothing, rolled
  // away —; if it is being painted; a canvas over it for a while; and what the realm's sheet itself was painted from ({ J, L }), for the names over it
  const viva1 = b => { const q = viva(b); return q && q.est.outra ? q.est : null; };
  Mp.mostra = (b, J, L) => { const e = viva1(b); if (!e) return false; e.outra.mostra(J, L); return true; }; Mp.pintando = b => { const e = viva1(b); return !!(e && e.outra.pinta()); }; Mp.cobre = (b, c) => { const e = viva1(b); if (e) e.outra.cobreCom(c); }; Mp.leitura = b => { const e = viva1(b); return e && e.D && e.D.L ? { J: e.D.L.J, L: e.D.L, sig: e.sig } : null; }; Mp.segunda = b => { const e = viva1(b); return e ? e.outra : null; };
  Mp.CLARO = 2.6; // (how much more light the sheet looked at answers with, at the most: read at a table in the shade, with the eye shut by the sun at the doors)
  Mp.olhada = 0; // (the building over whose table an eye is now: its sheets are painted quicker, and looked at for what changed)
  // (how big the sheet is on a table: the top's width less a margin, twice as long as it is wide; the lamps of the council stand at its ends)
  Mp.mede = (it, mg) => { const d = Math.min(it.d - 2 * (mg === undefined ? 0.13 : mg), 1.05); return { w: Math.min(it.w - 0.5, d * 2.05), d }; };
  // the kit's door: the sheet of the realm on the table it — y: the table's top (its model's, or its own height); ry; margem: how much of the
  // top is left bare round it. Nothing where nobody governs from there, nor before the people can paint: the sheet needs its own stuff (D-440)
  function porta(K, S, ob, tools) {
    K.mapa = function (it, q) {
      q = q || {}; THREE = THREE || window.THREE; const N = G.Nobre3D, b = q.b || S.b; if (!it || !THREE || !b || !Mp.pode(b)) return false; const fid = G.Fac.ofSet(b.set) ? G.Fac.ofSet(b.set).id : 0; if (!fid) return false; ob.temMapa = true; const M = N.modelo(ob.povo, q.modelo || 'mesa-conselho'); const topo = it.y + (q.y !== undefined ? q.y : M ? M.box[4] + 0.012 : it.h + 0.012); const mg = q.margem === undefined ? 0.13 : q.margem;
      const { w, d } = Mp.mede(it, mg); if (w < d) return false; const asp = w / d; const nv = N.nivel ? N.nivel() : 1, W = Mp.LARGO[clamp(nv || 1, 1, 3)]; const seed = b.id; const grp = new THREE.Group(); grp.name = 'mapa'; grp.matrixAutoUpdate = false; grp.matrix.makeRotationY((it.ry || 0) + (q.ry === undefined ? Mp.vira(S, it) : q.ry)); grp.matrix.setPosition(it.x, topo, it.z);
      const gen = pinte(fid, asp, W); const est = { fid, D: null, sig: '', pt: null, folha: null, pecas: null, gen: null, t: 0, r: 0, w, d };
      const pintado = (tela, D) => { const pn = tela && N.pintado ? N.pintado({ a: tela, ouro: Mp.OURO, relevo: D.povo === 'classico' ? 2.6 : 0.5, liso: D.base === 'barro' ? 0.82 : 0.72 }) : null; return { pn, mt: pn ? pn.mat({ corte: 'trama', dupla: true, vcor: true, precioso: S.precioso }) : new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }) }; };
      const veste = o => { est.D = o.D; est.sig = o.sig; const { pn, mt } = pintado(o.tela, o.D); if (o.tela) o.tela.width = o.tela.height = 0; // (its points are on the card now)
        if (est.folha) est.folha.material = mt; if (est.pt) est.pt.larga(); est.pt = pn; return mt; };
      const passo1 = () => { const r = gen.next(); if (!r.done) { ob.fila.unshift(passo1); return; } if (!r.value) return; const mt = veste(r.value); const d2 = w * r.value.alto; const g = Mp.formaFolha(w, Math.min(d, d2), r.value.D.base, seed); ob.geos.push(g); const m = est.folha = new THREE.Mesh(g, mt); m.name = 'mapa:folha'; m.matrixAutoUpdate = false; if (N.malha) N.malha(m); grp.add(m); ob.custo.chamadas++; ob.custo.tri += g.index.count / 3;
        const nt = Mp.neutro(S.precioso); const gp = pesos(w, d, ob.povo, r.value.D.base, seed); if (gp) { ob.geos.push(gp); const p = new THREE.Mesh(gp, nt || new THREE.MeshBasicMaterial({ vertexColors: true })); p.name = 'mapa:pesos'; p.matrixAutoUpdate = false; if (N.malha) N.malha(p); grp.add(p); ob.custo.chamadas++; ob.custo.tri += gp.index.count / 3; }
        est.pecas = pecas(ob, nt); grp.add(est.pecas.grp); move(); ob.mapa = est; est.outra = segunda({ grp, w, d: Math.min(d, d2), seed, W, est, mat: pintado, malha: N.malha }); ob.grupo().add(grp); posta = { grp, est, d: Math.min(d, d2), conselho }; if (!VIVAS.has(b.id)) VIVAS.set(b.id, new Map()); VIVAS.get(b.id).set(it.id, posta); }; let posta = null; const conselho = it.kind === 'mesa-conselho'; tools.faz(passo1);
      const move = () => { const D = est.D; if (!D || !est.pecas) return; est.pecas.poe(Mp.marcos(D).map(q => Object.assign({}, q, { x: ((q.x - D.x0) / D.w - 0.5) * w, z: ((q.y - D.y0) / D.h - 0.5) * d }))); };
      // (the page looked at is read: where the room's own light left the eye half shut — a hall with the sun at its doors and the table in the shade —,
      // the sheet alone answers with more light, eased, as far as the eye did not open, G.Ceu3D.EYE; nobody over it, or an eye wide open: as it is)
      const clareia = (rdt, olhada) => { const E = G.Ceu3D && G.Ceu3D.EYE, cp = olhada && E && G.Realm.camera && G.Realm.camera(), l = cp && G.Luz3D && G.Luz3D.at ? G.Luz3D.at(cp.position.x, cp.position.y, cp.position.z) : null, quer = l && l.dentro > 0.5 ? 1 + (Mp.CLARO - 1) * clamp((E.max - E.cur) / (E.max - 1), 0, 1) : 1;
        const de = est.cl || 1; if (quer === 1 && de === 1) return; let k = de + (quer - de) * (1 - Math.exp(-rdt * 3)); if (Math.abs(k - quer) < 0.004) k = quer; est.cl = k; for (const m of [est.folha, est.outra && est.outra.malha()]) if (m && m.material && m.material.color) m.material.color.setScalar(k); };
      // (painted again, each table's sheet by its own name, under the eyes of who sits at it, in the queue's slices; the plan of a town being painted over it goes first)
      const vez = 'mapa:' + b.id + ':' + it.id, onde = () => { const e = grp.matrixWorld.elements; return [e[12], e[13], e[14]]; };
      const repinta = ms => { if (!est.gen) return true; if (est.outra && est.outra.vem()) return false; const t0 = performance.now(); let r; do r = est.gen.next(); while (!r.done && performance.now() - t0 < ms); if (!r.done) return false; est.gen = null; if (r.value) veste(r.value); return true; };
      ob.vivos.push({ quadro(rdt, perto) { if (!est.folha || !perto) return; est.t += rdt; est.r += rdt; if (est.t > Mp.OLHA) { est.t = 0; move(); } const olhada = conselho && Mp.olhada === b.id; clareia(rdt, olhada); if (est.outra) est.outra.quadro(rdt, olhada); if (est.pecas) est.pecas.grp.visible = !(est.outra && est.outra.cobre()); if (olhada && est.outra && est.outra.vem()) return;
          if (!est.gen && est.r > Mp.RELE) { est.r = 0; if (Mp.sig(fid, asp) !== est.sig) { est.gen = pinte(fid, asp, W); if (!G.Fila.pede(vez, { prio: 'natureza', perto: onde, passo: repinta })) est.gen = null; } } },
        larga() { const V = VIVAS.get(b.id); if (posta && V && V.get(it.id) === posta) { V.delete(it.id); if (!V.size) VIVAS.delete(b.id); } if (est.pt) est.pt.larga(); if (est.pecas) est.pecas.larga(); if (est.outra) est.outra.larga(); if (est.gen) { est.gen = null; G.Fila.tira(vez); } } });
      return true; };
  }
  // (who has a map: the table of who governs, with what the people knows — it is a drawing: no art of the letters is asked —, on the stuff it has)
  Mp.pode = b => { const f = G.S && G.Fac && G.Fac.ofSet(b.set); return !!(f && G.Know && G.S.know); };
  Mp.OURO = '#e6b23c'; // (the colour that is gold leaf on the sheets, where the people has gold — N.pintado)
  let NEUTRO = null; Mp.neutro = function (precioso) { const N = G.Nobre3D; if (!N || !N.pintado || typeof document === 'undefined') return null; if (!NEUTRO) { const c = document.createElement('canvas'); c.width = c.height = 4; const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, 4, 4); NEUTRO = N.pintado({ a: c, relevo: 0, liso: 0.42 }); } return NEUTRO ? NEUTRO.mat({ corte: 'trama', vcor: true, precioso }) : null; };
  // (every council's table has it: the map is the world's, not the recipe's; a recipe that laid it its own way is left)
  if (G.Sala3D && G.Sala3D.MAIS) { G.Sala3D.MAIS.push(porta); G.Sala3D.DEPOIS.push((S, K, ob) => { for (const it of S.itens || []) if (it.kind === 'mesa-conselho' && ob.toma.has(it.id) && !ob.temMapa) K.mapa(it); }); }
})(window.G);
