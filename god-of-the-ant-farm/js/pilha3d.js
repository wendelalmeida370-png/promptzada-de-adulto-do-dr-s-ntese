'use strict';
// ============================================================
//  PILHA3D: the picture in layers round the eye (D-1419). A shader
//  on some cards reads sixteen pictures and no more, and the ground
//  reads fifteen already: what is new round the eye — where the
//  crowns shut the sky, the marks of the feet, the burnt grass, the
//  height of what keeps the rain out — is a LAYER of one picture, and
//  costs every material one place in all.
//    const c = G.Pilha3D.camada('marcas');       (512 × 512, four bytes a point; nothing on the card until the first is asked for)
//    c.poe(X, Z, [r, g, b, a])   c.le(X, Z)      a point by its place in the drawing's metres (false, null: out of the window)
//    c.faixa(i0, j0, i1, j1, fn)                 fn(X, Z, out) for each point of a piece of it
//    c.pinta = (i0, j0, i1, j1) => { … }         who fills it: the whole window as soon as there is one, what is near the eye first, then what the
//                                                eye's walk brings in — by the queue (G.Fila), a piece at a time (also: camada(nome, { pinta }))
//  The window walks with the eye and the points stay in the world: a point's place in the picture is its place in the world, wrapped
//  (the shader's: Pi.GLSL — piLe(camada, xz), piTeto(xz)); what comes in is emptied first, never yesterday's ground.
//  Only seen: nothing of the world read or written.
// ============================================================
(function (G) {
  const Pi = G.Pilha3D = {}; const N = Pi.N = 512, MEIO = N / 2, FAIXA = 16; // (a strip: how far, in points, the eye walks before the window follows)
  // the layers: metres across, what an empty point says
  const CAM = Pi.CAMADAS = { copa: { k: 0, m: 128, vazio: [0, 0, 0, 0] }, marcas: { k: 1, m: 51.2, vazio: [128, 128, 0, 0] }, fogo: { k: 2, m: 128, vazio: [0, 0, 0, 0] }, teto: { k: 3, m: 64, vazio: [0, 0, 0, 0] } };
  const L = {}, NOMES = Object.keys(CAM), W = NOMES.length; let THREE = null, ren = null, tex = null, dados = null, olho = [0, 0], cru = false;
  const U = Pi.U = { tPilha: { value: null }, uPiM: { value: NOMES.map(n => CAM[n].m) }, uPiO: { value: [0, 0] } };
  Pi.init = function (three, renderer) { THREE = three; ren = renderer; tex = null; if (dados) monta(); };
  function monta() { tex = new THREE.DataArrayTexture(dados, N, N, W); tex.format = THREE.RGBAFormat; tex.type = THREE.UnsignedByteType; tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.minFilter = tex.magFilter = THREE.LinearFilter; tex.generateMipmaps = false; tex.needsUpdate = true; cru = true; U.tPilha.value = tex; }
  const em = n => ((n % N) + N) % N;
  // (a wrapped rectangle in the one or up to four pieces it is in the picture)
  function pedacos(i0, j0, i1, j1, f) { for (let j = j0; j < j1;) { const b = em(j), h = Math.min(N - b, j1 - j); for (let i = i0; i < i1;) { const a = em(i), w = Math.min(N - a, i1 - i); f(a, b, w, h, i, j); i += w; } j += h; } }
  Pi.camada = function (nome, o) {
    const D = CAM[nome]; if (!D) return null; if (L[nome]) { if (o && o.pinta) L[nome].pinta = o.pinta; return L[nome]; } if (!dados) { dados = new Uint8Array(N * N * 4 * W); if (THREE) monta(); }
    const base = D.k * N * N * 4, t = D.m / N, c = L[nome] = { nome, k: D.k, m: D.m, t, x0: 0, z0: 0, sujo: [], fila: [], pintor: null }; c.x0 = centro(olho[0], t); c.z0 = centro(olho[1], t);
    // (a layer is born empty and with nobody to fill it: the painter put on it is asked for all there is round the eye — L-2810)
    Object.defineProperty(c, 'pinta', { get: () => c.pintor, set: f => { c.pintor = f || null; c.fila.length = 0; tudo(c); } });
    const idx = (i, j) => base + (em(j) * N + em(i)) * 4, dentro = (i, j) => i >= c.x0 && i < c.x0 + N && j >= c.z0 && j < c.z0 + N;
    c.ponto = (X, Z) => [Math.floor(X / t), Math.floor(Z / t)]; c.centro = (i, j) => [(i + 0.5) * t, (j + 0.5) * t];
    c.poe = (X, Z, q) => { const i = Math.floor(X / t), j = Math.floor(Z / t); if (!dentro(i, j)) return false; dados.set(q, idx(i, j)); suja(c, i, j, i + 1, j + 1); return true; };
    c.le = (X, Z) => { const i = Math.floor(X / t), j = Math.floor(Z / t); if (!dentro(i, j)) return null; const o = idx(i, j); return [dados[o], dados[o + 1], dados[o + 2], dados[o + 3]]; };
    // (cut to the window: what is asked for beyond it is nobody's)
    c.faixa = (i0, j0, i1, j1, fn) => { i0 = Math.max(i0, c.x0); j0 = Math.max(j0, c.z0); i1 = Math.min(i1, c.x0 + N); j1 = Math.min(j1, c.z0 + N); if (i0 >= i1 || j0 >= j1) return 0; const out = [0, 0, 0, 0]; for (let j = j0; j < j1; j++) for (let i = i0; i < i1; i++) { const o = idx(i, j); out[0] = dados[o]; out[1] = dados[o + 1]; out[2] = dados[o + 2]; out[3] = dados[o + 3]; fn((i + 0.5) * t, (j + 0.5) * t, out); dados[o] = out[0]; dados[o + 1] = out[1]; dados[o + 2] = out[2]; dados[o + 3] = out[3]; } suja(c, i0, j0, i1, j1); return (i1 - i0) * (j1 - j0); };
    c.limpa = () => { esvazia(c, c.x0, c.z0, c.x0 + N, c.z0 + N); c.fila.length = 0; tudo(c); }; c.limpa(); if (o && o.pinta) c.pinta = o.pinta; return c;
  };
  const tudo = c => pede(c, c.x0, c.z0, c.x0 + N, c.z0 + N);
  const centro = (x, t) => Math.floor(x / t / FAIXA) * FAIXA - MEIO;
  function esvazia(c, i0, j0, i1, j1) { const v = CAM[c.nome].vazio, base = c.k * N * N * 4; pedacos(i0, j0, i1, j1, (a, b, w, h) => { for (let y = b; y < b + h; y++) for (let x = a; x < a + w; x++) { const o = base + (y * N + x) * 4; dados[o] = v[0]; dados[o + 1] = v[1]; dados[o + 2] = v[2]; dados[o + 3] = v[3]; } }); suja(c, i0, j0, i1, j1); }
  // (what changed and has not gone to the card: a few rectangles; many, one round them all)
  function suja(c, i0, j0, i1, j1) { const S = c.sujo, q = S[S.length - 1]; if (q && i0 <= q[2] + 8 && i1 >= q[0] - 8 && j0 <= q[3] + 8 && j1 >= q[1] - 8) { q[0] = Math.min(q[0], i0); q[1] = Math.min(q[1], j0); q[2] = Math.max(q[2], i1); q[3] = Math.max(q[3], j1); } else S.push([i0, j0, i1, j1]); if (S.length > 12) { const r = S[0].slice(); for (const s of S) { r[0] = Math.min(r[0], s[0]); r[1] = Math.min(r[1], s[1]); r[2] = Math.max(r[2], s[2]); r[3] = Math.max(r[3], s[3]); } c.sujo = [r]; } }
  // (who fills it is called by strips of the queue: sixty-four points square at a time)
  function pede(c, i0, j0, i1, j1) { if (!c.pintor || !G.Fila) return; const Q = c.fila; for (let j = j0; j < j1; j += 64) for (let i = i0; i < i1; i += 64) Q.push([i, j, Math.min(i + 64, i1), Math.min(j + 64, j1)]);
    const mi = c.x0 + MEIO - 32, mj = c.z0 + MEIO - 32, d = q => (q[0] - mi) ** 2 + (q[1] - mj) ** 2; Q.sort((a, b) => d(a) - d(b));
    G.Fila.pede('pilha:' + c.nome, { prio: 'natureza', perto: 0, passo(ms) { const t0 = performance.now(); while (Q.length) { const q = Q.shift(); if (q[2] > c.x0 && q[0] < c.x0 + N && q[3] > c.z0 && q[1] < c.z0 + N) c.pintor(q[0], q[1], q[2], q[3]); if (performance.now() - t0 >= ms) break; } return !Q.length; } }); }
  // a frame: the windows follow the eye, what changed goes to the card
  Pi.quadro = function (X, Z) {
    olho[0] = X; olho[1] = Z; if (!dados) return 0; U.uPiO.value[0] = X; U.uPiO.value[1] = Z; let n = 0;
    for (const k in L) { const c = L[k], x = centro(X, c.t), z = centro(Z, c.t), dx = x - c.x0, dz = z - c.z0; if (dx || dz) { c.x0 = x; c.z0 = z; const V = []; if (Math.abs(dx) >= N || Math.abs(dz) >= N) V.push([x, z, x + N, z + N]); else { if (dx) V.push(dx > 0 ? [x + N - dx, z, x + N, z + N] : [x, z, x - dx, z + N]); if (dz) V.push(dz > 0 ? [x, z + N - dz, x + N, z + N] : [x, z, x + N, z - dz]); } for (const q of V) { esvazia(c, ...q); pede(c, ...q); } } n += c.sujo.length; }
    if (n && tex) sobe(); return n;
  };
  // only the pieces that changed (the whole picture is four megabytes: a foot's mark, forty bytes), on the card's own doors, left as three.js leaves them
  function sobe() {
    if (cru) { cru = false; tex.needsUpdate = true; for (const k in L) L[k].sujo.length = 0; return; } // (the first time, whole)
    const P = ren && ren.properties ? ren.properties.get(tex) : null; if (!P || !P.__webglTexture) return; // (no shader has read it yet: it goes whole when one does)
    if (P.__version !== undefined && P.__version !== tex.version) { for (const k in L) L[k].sujo.length = 0; return; }
    const gl = ren.getContext(); ren.state.activeTexture(gl.TEXTURE0); ren.state.bindTexture(gl.TEXTURE_2D_ARRAY, P.__webglTexture); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.pixelStorei(gl.UNPACK_ROW_LENGTH, N); Pi.subiu = 0;
    for (const k in L) { const c = L[k], base = c.k * N * N * 4; for (const q of c.sujo) { const i0 = Math.max(q[0], c.x0), j0 = Math.max(q[1], c.z0), i1 = Math.min(q[2], c.x0 + N), j1 = Math.min(q[3], c.z0 + N); if (i0 < i1 && j0 < j1) pedacos(i0, j0, i1, j1, (a, b, w, h) => { gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, a, b, c.k, w, h, 1, gl.RGBA, gl.UNSIGNED_BYTE, dados, base + (b * N + a) * 4); Pi.subiu += w * h * 4; }); } c.sujo.length = 0; }
    gl.pixelStorei(gl.UNPACK_ROW_LENGTH, 0);
  }
  Pi.subiu = 0; // (bytes sent, the last time any were)
  // a height in two of its bytes (from 64 m under the drawing's zero to 192 over it, four millimetres a step) — read whole, never between two points
  Pi.alto = h => { const v = Math.max(0, Math.min(65535, Math.round((h + 64) * 256))); return [v >> 8, v & 255]; }; Pi.baixo = (a, b) => ((a << 8) | b) / 256 - 64;
  // (the shader's: at the edge of the window the layer fades to nothing, so its end is never a line on the ground)
  Pi.GLSL = `uniform highp sampler2DArray tPilha; uniform float uPiM[${W}]; uniform vec2 uPiO;
float piK(int k, vec2 xz) { vec2 d = abs(xz - uPiO) / uPiM[k]; return 1.0 - smoothstep(0.40, 0.46, max(d.x, d.y)); }
vec4 piLe(int k, vec2 xz) { return texture(tPilha, vec3(xz / uPiM[k], float(k))); }
float piTeto(vec2 xz) { ivec2 q = ivec2(floor(xz / uPiM[${CAM.teto.k}] * ${N}.0)) & ${N - 1}; vec4 t = texelFetch(tPilha, ivec3(q, ${CAM.teto.k}), 0); return (t.r * 255.0 * 256.0 + t.g * 255.0) / 256.0 - 64.0; }
`;
  Pi.usada = () => !!dados; Pi.limpa = () => { if (dados) for (const k in L) L[k].limpa(); };
  if (G.worldHooks) G.worldHooks.push(() => Pi.limpa()); // (another world: nothing of the last one's ground)
})(window.G);
