'use strict';
// ============================================================
//  GENTE3D: where the new bodies come in (planos/gente-e-bichos-
//  contrato.md §4.8) — the packs of the people, of their clothes and
//  of the beasts, and the one key between today's and the new.
//    G.Gente3D.nova            'velha' | 'nova'. Today's, until the whole world is switched in one day (D-1413)
//    G.Gente3D.want(nome)      asks for a pack: 'gente:corpo-1' is js/gente-corpo-1.js, 'roupa:romano' js/roupa-romano.js, 'bicho:cavalo'
//                              js/bicho-cavalo.js — one at a time, in the background, never by index.html (guard 850)
//    G.Gente3D.pronto(nome)    in, whole and opened
//    G.Gente3D.malha(nome, m, k)   a mesh's level k: { n, p, o, uv, bi, bw, idx }, numbers ready for the card
//    G.Gente3D.eixo(nome, m, eixo, k)   an axis of shape: metres in x, y, z for each point
//    G.Gente3D.recebe(nome, P)     the pack's own file calls it
//  THE PACK (P): { v: 1, esq: the skeleton's VERSAO, malhas: { nome: { n, niveis: [N, …], eixos: { nome: [E, …] } } }, tex: { nome: { tipo, src } } }
//    N, a level: { n: its points, c: [x0, y0, z0, x1, y1, z1] the box, p: Uint16 × 3 over it, o: Int8 × 2 the normal folded on an octahedron,
//        uv: Uint16 × 2 over q (0…1 without one), bi: Uint8 × 4 the bones, bw: Uint8 × 4 their weights (255 in all), idx: the triangles as the
//        difference from the last number, folded (0, −1, 1, −2…) in bytes of seven bits }
//    E, an axis at a level: { r: [rx, ry, rz] the farthest it moves, d: Int8 × 3 over it — of every point, or of those that i lists: the gaps
//        between them in bytes of seven bits }        — all in base64; the writer is qa/gente-pacote.js
//  A pack made for another skeleton is refused by its name; one that breaks is dropped and counted (G.modErr): the game goes on with the old.
//  Only seen: nothing of the world read or written. The world's own code never reads the key (guard 853; qa/gente-igual.js).
// ============================================================
(function (G) {
  const Gt = G.Gente3D = { nova: 'velha' }; Gt.V = 1; Gt.RETRY = 30000; Gt.LIMITE = 8 * 1048576;
  const agora = () => (typeof performance !== 'undefined' ? performance.now() : 0);
  const IN = new Map(), PEDIDO = new Map(), FILA = []; let vez = null, GEN = 0; Gt.gen = () => GEN; // (how many packs are in: what is drawn from them is made again when one comes)
  // (whose bones each family of packs hangs on: the people's by default; the beasts' module puts its own here, ESQ.bicho = () => its version)
  const ESQ = Gt.ESQ = { bicho: () => undefined }; const esqDe = nome => { const f = ESQ[nome.split(':')[0]]; return f ? f() : G.Esqueleto ? G.Esqueleto.VERSAO : undefined; };
  Gt.arquivo = nome => (/^[a-z]+:[a-z0-9-]+$/.test(nome) ? 'js/' + nome.replace(':', '-') + '.js' : null);
  Gt.pronto = nome => { const P = IN.get(nome); return !!P && P.st === 'pronto'; };
  Gt.want = function (nome) {
    if (IN.has(nome)) return Gt.pronto(nome); if (!Gt.arquivo(nome)) return false; const t = PEDIDO.get(nome); if (t !== undefined && (t === 0 || agora() - t < Gt.RETRY)) return false; PEDIDO.set(nome, 0); FILA.push(nome); proximo(); return Gt.pronto(nome);
  };
  Gt.script = (f, done) => { const V = G.Movel3D; if (V && V.script) V.script(f, done); else done(false); }; // (a tag in the page's head: the game opens from the disk, and a fetch would be refused)
  function proximo() { while (!vez && FILA.length) { const nome = FILA.shift(); if (IN.has(nome)) { PEDIDO.delete(nome); continue; } vez = nome; Gt.script(Gt.arquivo(nome), correu => { vez = null; if (!IN.has(nome) && PEDIDO.get(nome) === 0) falha(nome, correu ? 'o arquivo não trouxe o pacote' : 'o arquivo não abriu'); proximo(); }); } }
  function falha(nome, porque) { PEDIDO.set(nome, agora() || 1); IN.delete(nome); const M = G.modErr = G.modErr || {}; M.Gente3D = (M.Gente3D || 0) + 1; console.error('[Gente3D]', nome + ':', porque); return false; }

  Gt.recebe = function (nome, P) {
    if (!Gt.arquivo(nome)) return falha(String(nome), 'não é nome de pacote'); if (IN.has(nome)) return true; if (!P || P.v !== Gt.V) return falha(nome, `feito na forma ${P && P.v}, esta é a ${Gt.V}`); const e = esqDe(nome); if (P.esq !== e) return falha(nome, `feito para o esqueleto ${P.esq}, este é o ${e}`);
    const T = []; for (const m in P.malhas || {}) { const M = P.malhas[m]; if (!M.niveis || !M.niveis.length) return falha(nome, `${m} sem níveis`); M.niveis.forEach((N, k) => T.push([m, k, null])); for (const x in M.eixos || {}) M.eixos[x].forEach((E, k) => E && T.push([m, k, x])); }
    const R = { st: 'abrindo', esq: P.esq, malhas: new Map(), tex: P.tex || {}, tris: 0 }; IN.set(nome, R); PEDIDO.delete(nome); let i = 0, g = null;
    // (opened by the queue, a piece of a mesh at a time: ten megabytes of letters in one frame are ten frames)
    G.Fila.pede('gente:' + nome, { prio: 'pacote', pagina: true, passo(ms) { const t0 = agora(); try { while (i < T.length) { const [m, k, x] = T[i], M = P.malhas[m]; if (!g) g = x === null ? abre(M.niveis[k], m + ' ' + k) : abreEixo(M.eixos[x][k], M.niveis[k].n, m + ' ' + x); const r = g.next(); if (r.done) { let q = R.malhas.get(m); if (!q) R.malhas.set(m, q = { niveis: [], eixos: {} }); if (x === null) { q.niveis[k] = r.value; if (!k) R.tris += r.value.idx.length / 3; } else (q.eixos[x] = q.eixos[x] || [])[k] = r.value; g = null; i++; } if (agora() - t0 >= ms) break; } } catch (err) { falha(nome, err.message); return true; } if (i < T.length) return false; P = null; R.st = 'pronto'; GEN++; return true; } });
    return true;
  };
  const cru = b => { if (Uint8Array.fromBase64) return Uint8Array.fromBase64(b); const s = atob(b), u = new Uint8Array(s.length); for (let k = 0; k < s.length; k++) u[k] = s.charCodeAt(k); return u; };
  const inteiros = (u, Tipo) => new Tipo(u.buffer, u.byteOffset, u.byteLength / Tipo.BYTES_PER_ELEMENT);
  // (numbers in bytes of seven bits, the eighth saying there is more; the smallest first)
  function* setes(u) { let v = 0, s = 0; for (let i = 0; i < u.length; i++) { const b = u[i]; v += (b & 127) * 2 ** s; if (b & 128) s += 7; else { yield v; v = s = 0; } } if (s) throw new Error('lista cortada no meio'); }
  // (it stops every two thousand points, for the frame's sake)
  function* abre(N, de) {
    const n = N.n, c = N.c, P = inteiros(cru(N.p), Uint16Array), p = new Float32Array(n * 3); if (P.length !== n * 3) throw new Error(`${de}: ${P.length / 3} pontos, diz ${n}`); for (let i = 0; i < P.length; i++) { if (i % 6144 === 6143) yield; const a = i % 3; p[i] = c[a] + P[i] * (c[a + 3] - c[a]) / 65535; }
    const O = inteiros(cru(N.o), Int8Array), o = new Float32Array(n * 3); if (O.length !== n * 2) throw new Error(`${de}: as normais não são ${n}`); for (let i = 0; i < n; i++) { if (i % 2048 === 2047) yield; let x = O[i * 2] / 127, y = O[i * 2 + 1] / 127; const z = 1 - Math.abs(x) - Math.abs(y); if (z < 0) { const t = x; x = (1 - Math.abs(y)) * (x < 0 ? -1 : 1); y = (1 - Math.abs(t)) * (y < 0 ? -1 : 1); } const l = Math.hypot(x, y, z) || 1; o[i * 3] = x / l; o[i * 3 + 1] = y / l; o[i * 3 + 2] = z / l; }
    let uv = null; if (N.uv) { const V = inteiros(cru(N.uv), Uint16Array), q = N.q || [0, 0, 1, 1]; uv = new Float32Array(n * 2); if (V.length !== n * 2) throw new Error(`${de}: as uv não são ${n}`); for (let i = 0; i < V.length; i++) { const a = i & 1; uv[i] = q[a] + V[i] * (q[a + 2] - q[a]) / 65535; } }
    yield; let bi = null, bw = null; if (N.bi) { bi = cru(N.bi); bw = cru(N.bw); if (bi.length !== n * 4 || bw.length !== n * 4) throw new Error(`${de}: os pesos não são ${n}`); for (let i = 0; i < n; i++) if (bw[i * 4] + bw[i * 4 + 1] + bw[i * 4 + 2] + bw[i * 4 + 3] !== 255) throw new Error(`${de}: o ponto ${i} não pesa 255`); }
    yield; const I = []; let v = 0; for (const z of setes(cru(N.idx))) { if (I.length % 8192 === 8191) yield; v += z & 1 ? -(z + 1) / 2 : z / 2; if (v < 0 || v >= n) throw new Error(`${de}: um triângulo num ponto que não há (${v} de ${n})`); I.push(v); } if (I.length % 3) throw new Error(`${de}: triângulo pela metade`); return { n, p, o, uv, bi, bw, idx: n > 65535 ? Uint32Array.from(I) : Uint16Array.from(I) };
  }
  function* abreEixo(E, n, de) { const D = inteiros(cru(E.d), Int8Array), d = new Float32Array(n * 3); const poe = (i, k) => { if (i >= n) throw new Error(`${de}: desloca um ponto que não há`); for (let a = 0; a < 3; a++) d[i * 3 + a] = D[k * 3 + a] / 127 * E.r[a]; }; let k = 0; if (E.i) { let i = -1; for (const g of setes(cru(E.i))) { i += g + 1; poe(i, k++); if (k % 2048 === 0) yield; } } else for (; k < n; k++) { if (k % 2048 === 2047) yield; poe(k, k); } if (k * 3 !== D.length) throw new Error(`${de}: ${D.length / 3} deslocamentos para ${k} pontos`); return d; }
  Gt.malha = (nome, m, k) => { const P = IN.get(nome), M = P && P.st === 'pronto' ? P.malhas.get(m) : null; return M ? M.niveis[Math.min(k || 0, M.niveis.length - 1)] : null; };
  Gt.eixo = (nome, m, x, k) => { const P = IN.get(nome), M = P && P.st === 'pronto' ? P.malhas.get(m) : null; return (M && M.eixos[x] && M.eixos[x][k || 0]) || null; };
  // (its pictures, only by the blocks: guard 854)
  Gt.imagem = function (nome, t, o) { const P = IN.get(nome), T = P && P.tex[t]; return T ? G.Blocos3D.pede(nome + '/' + t, Object.assign({ fonte: T.src, tipo: T.tipo }, o)) : false; };
  Gt.larga = nome => { G.Fila.tira('gente:' + nome); return IN.delete(nome); };
  Gt.pacotes = () => { const o = {}; for (const [k, P] of IN) o[k] = { st: P.st, malhas: P.malhas.size, tris: P.tris }; for (const [k, t] of PEDIDO) if (!o[k]) o[k] = { st: t === 0 ? 'pedido' : 'falhou' }; return o; };
  // the switch (the workbench's, the proofs'; the world's day comes in one patch): the drawing of everybody begins again
  Gt.muda = function (k) { if (k !== 'velha' && k !== 'nova') return false; if (Gt.nova === k) return true; Gt.nova = k; if (G.Niveis) G.Niveis.limpa(); if (G.People3D && G.People3D.clear && G.Realm && G.Realm.on) G.People3D.clear(); return true; };
})(window.G);
