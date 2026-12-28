'use strict';
// ============================================================
//  BLOCOS3D: the pictures of the people and of the beasts, squeezed
//  into the card's own blocks here, on the player's machine (D-1414).
//  A picture of 2048 is 22 MB on the card as it comes; in blocks,
//  2,7 (colour) or 5,3 (relief). A file of blocks would be three
//  times the WebP it came in, so the WebP travels and the blocks are
//  made as it opens: a slice at a time, in the one queue (G.Fila).
//    cor      BC1, four bits a point        (the skin, the cloth: opaque)
//    corte    BC3, eight bits: BC1 and an alpha of its own (the lock, the fringe)
//    relevo   BC5, eight bits: two numbers of a normal, the third found in the shader (Bl.GLSL)
//    mascara  BC4, four bits: one number
//  Each with its smaller pictures down to one point — the colour's halved in the light's own scale, the relief's as directions.
//  Where the card has no such blocks (most telephones), the picture of 512 as it is (Bl.SEM).
//    G.Blocos3D.pede(nome, { fonte, tipo, lado, perto, pronto(tex) })   fonte: an address, an image, or { px, w, h } in RGBA
//    G.Blocos3D.pilha(nome, { lado, camadas, tipo })                    one picture of many layers (the body's four stacks), .poe(k, fonte)
//  The squeezing is pure — numbers in, numbers out —, and measured in Node: qa/visual/blocos.js.
//  Only seen: nothing of the world read or written, nothing taken from its chance.
// ============================================================
(function (G) {
  const Bl = G.Blocos3D = {}; Bl.SEM = 512; const agora = () => performance.now();
  const BYTES = Bl.BYTES = { cor: 8, corte: 16, relevo: 16, mascara: 8 }; // (a block of four by four points)
  // ------------------------------ one block of colour (BC1) ------------------------------
  // the sixteen points lie near a line: its direction, its two ends in 5, 6 and 5 bits, each point the nearest of four steps between them;
  // then the ends that suit those steps best (least squares), kept if the error came down
  const R = new Float64Array(16), Gg = new Float64Array(16), B = new Float64Array(16), I0 = new Uint8Array(16), I1 = new Uint8Array(16); let c0 = 0, c1 = 0;
  const q5 = v => (v <= 0 ? 0 : v >= 255 ? 31 : (v * 31 / 255 + 0.5) | 0), q6 = v => (v <= 0 ? 0 : v >= 255 ? 63 : (v * 63 / 255 + 0.5) | 0);
  function passos(a, b, I) { // (the points' steps between the ends a and b, a > b; the error, squared)
    const r0 = (a >> 11) * 255 / 31, g0 = ((a >> 5) & 63) * 255 / 63, b0 = (a & 31) * 255 / 31, r1 = (b >> 11) * 255 / 31, g1 = ((b >> 5) & 63) * 255 / 63, b1 = (b & 31) * 255 / 31, dr = r1 - r0, dg = g1 - g0, db = b1 - b0, dd = dr * dr + dg * dg + db * db, k = dd > 0 ? 3 / dd : 0; let e = 0;
    for (let i = 0; i < 16; i++) { const x = R[i] - r0, y = Gg[i] - g0, z = B[i] - b0; let t = (x * dr + y * dg + z * db) * k; const s = t <= 0.5 ? 0 : t >= 2.5 ? 3 : t < 1.5 ? 1 : 2; I[i] = s; t = s / 3; const u = x - dr * t, v = y - dg * t, w = z - db * t; e += u * u + v * v + w * w; } return e;
  }
  function pontas(r0, g0, b0, r1, g1, b1) { c0 = (q5(r0) << 11) | (q6(g0) << 5) | q5(b0); c1 = (q5(r1) << 11) | (q6(g1) << 5) | q5(b1); }
  let LISO = null; // (a block of one colour: the two ends whose second step is nearest to it — a third of the way: closer than either end)
  function liso() { LISO = {}; for (const n of [31, 63]) { const T = LISO[n] = new Uint8Array(512); for (let v = 0; v < 256; v++) { let m = 1e9; for (let a = 0; a <= n; a++) for (let d = -8; d <= 8; d++) { const b = a + d; if (b < 0 || b > n) continue; const e = Math.abs((a * 2 + b) * 255 / n / 3 - v) + Math.abs(d) * 0.02; if (e < m) { m = e; T[v * 2] = a; T[v * 2 + 1] = b; } } } } }
  const VEZ = new Uint8Array([0, 2, 3, 1]); // (the step along the line → the card's number for it)
  function escreve1(a, b, I, out, o) {
    let vira = 0; if (a < b) { const t = a; a = b; b = t; vira = 1; } out[o] = a & 255; out[o + 1] = a >> 8; out[o + 2] = b & 255; out[o + 3] = b >> 8;
    for (let j = 0; j < 4; j++) { let v = 0; if (a !== b) for (let i = 0; i < 4; i++) v |= VEZ[vira ? 3 - I[j * 4 + i] : I[j * 4 + i]] << (i * 2); out[o + 4 + j] = v; }
  }
  // (a point wholly cut out comes black from a canvas, and the card mixes it with its neighbour at the edge: a dark rim round every lock. It
  // takes the colour of what is seen in the block and two points round it, each by how much it is seen; false: nothing is — L-2809)
  const VI = [0, 0, 0]; function vista(px, w, h, x0, y0) {
    let a = 0, x = 0, y = 0, z = 0; const i1 = Math.min(w, x0 + 6), j1 = Math.min(h, y0 + 6); for (let j = Math.max(0, y0 - 2); j < j1; j++) for (let i = Math.max(0, x0 - 2); i < i1; i++) { const p = (j * w + i) * 4, k = px[p + 3]; if (k) { a += k; x += px[p] * k; y += px[p + 1] * k; z += px[p + 2] * k; } }
    if (!a) return false; VI[0] = x / a; VI[1] = y / a; VI[2] = z / a; return true;
  }
  function vazia(px, w, h, x0, y0) { const i1 = Math.min(w, x0 + 4), j1 = Math.min(h, y0 + 4); for (let j = y0; j < j1; j++) for (let i = x0; i < i1; i++) if (!px[(j * w + i) * 4 + 3]) return true; return false; }
  function cor(px, w, h, x0, y0, out, o, corte) {
    const V = corte && vazia(px, w, h, x0, y0) && vista(px, w, h, x0, y0); let mr = 0, mg = 0, mb = 0, lo = 1e9, hi = -1e9; for (let j = 0, k = 0; j < 4; j++) { const y = Math.min(h - 1, y0 + j) * w; for (let i = 0; i < 4; i++, k++) { const p = (y + Math.min(w - 1, x0 + i)) * 4; if (V && !px[p + 3]) { mr += R[k] = VI[0]; mg += Gg[k] = VI[1]; mb += B[k] = VI[2]; continue; } mr += R[k] = px[p]; mg += Gg[k] = px[p + 1]; mb += B[k] = px[p + 2]; } } mr /= 16; mg /= 16; mb /= 16;
    let rr = 0, rg = 0, rb = 0, gg = 0, gb = 0, bb = 0; for (let k = 0; k < 16; k++) { const r = R[k] - mr, g = Gg[k] - mg, b = B[k] - mb; rr += r * r; rg += r * g; rb += r * b; gg += g * g; gb += g * b; bb += b * b; }
    if (rr + gg + bb < 6) { if (!LISO) liso(); const r = Math.round(mr) * 2, g = Math.round(mg) * 2, b = Math.round(mb) * 2, a = LISO[31], c = LISO[63]; I0.fill(1); const e0 = (a[r] << 11) | (c[g] << 5) | a[b], e1 = (a[r + 1] << 11) | (c[g + 1] << 5) | a[b + 1]; return escreve1(e0, e1, I0, out, o); }
    let x = rr, y = gg, z = bb; if (rr >= gg && rr >= bb) { y = rg; z = rb; } else if (gg >= bb) { x = rg; z = gb; } else { x = rb; y = gb; }
    for (let n = 0; n < 4; n++) { const a = rr * x + rg * y + rb * z, b = rg * x + gg * y + gb * z, c = rb * x + gb * y + bb * z, m = Math.max(Math.abs(a), Math.abs(b), Math.abs(c)); if (!(m > 1e-9)) break; x = a / m; y = b / m; z = c / m; } const l = Math.sqrt(x * x + y * y + z * z) || 1; x /= l; y /= l; z /= l;
    for (let k = 0; k < 16; k++) { const t = (R[k] - mr) * x + (Gg[k] - mg) * y + (B[k] - mb) * z; if (t < lo) lo = t; if (t > hi) hi = t; } const s = (hi - lo) / 32; lo += s; hi -= s;
    pontas(mr + x * hi, mg + y * hi, mb + z * hi, mr + x * lo, mg + y * lo, mb + z * lo); let a = c0, b = c1, I = I0, J = I1, e = passos(a, b, I);
    for (let n = 0; n < 2 && e > 0; n++) {
      let aa = 0, ab = 0, b2 = 0, ar = 0, ag = 0, az = 0, br = 0, bg = 0, bz = 0; for (let k = 0; k < 16; k++) { const v = I[k] / 3, u = 1 - v; aa += u * u; ab += u * v; b2 += v * v; ar += u * R[k]; ag += u * Gg[k]; az += u * B[k]; br += v * R[k]; bg += v * Gg[k]; bz += v * B[k]; }
      const D = aa * b2 - ab * ab; if (!(D > 1e-6)) break; pontas((ar * b2 - br * ab) / D, (ag * b2 - bg * ab) / D, (az * b2 - bz * ab) / D, (br * aa - ar * ab) / D, (bg * aa - ag * ab) / D, (bz * aa - az * ab) / D); if (c0 === a && c1 === b) break; const f = passos(c0, c1, J); if (f >= e) break; e = f; a = c0; b = c1; const t = I; I = J; J = t;
    }
    escreve1(a, b, I, out, o);
  }
  // ------------------------------ one block of one number (BC4) ------------------------------
  // the two ends and six steps between; the ends drawn in a hair, for the values are seldom at them
  const N = new Float64Array(16), PA = new Uint8Array(16), PB = new Uint8Array(16);
  function oito(a, b, P) { const d = a - b, k = d > 0 ? 7 / d : 0; let e = 0; for (let i = 0; i < 16; i++) { let s = ((a - N[i]) * k + 0.5) | 0; if (s < 0) s = 0; else if (s > 7) s = 7; P[i] = s; const u = a - d * s / 7 - N[i]; e += u * u; } return e; }
  function numero(px, w, h, x0, y0, canal, out, o) {
    let lo = 255, hi = 0; for (let j = 0, k = 0; j < 4; j++) { const y = Math.min(h - 1, y0 + j) * w; for (let i = 0; i < 4; i++, k++) { const v = N[k] = px[(y + Math.min(w - 1, x0 + i)) * 4 + canal]; if (v < lo) lo = v; if (v > hi) hi = v; } }
    out[o] = hi; out[o + 1] = lo; if (hi === lo) { for (let k = 2; k < 8; k++) out[o + k] = 0; return; } let a = hi, b = lo, P = PA, Q = PB, e = oito(a, b, P);
    if (hi - lo > 8) for (let n = 0; n < 2 && e > 0; n++) { let aa = 0, ab = 0, bb = 0, x = 0, y = 0; for (let k = 0; k < 16; k++) { const v = P[k] / 7, u = 1 - v; aa += u * u; ab += u * v; bb += v * v; x += u * N[k]; y += v * N[k]; } const D = aa * bb - ab * ab; if (!(D > 1e-6)) break; const c = Math.max(0, Math.min(255, Math.round((x * bb - y * ab) / D))), d = Math.max(0, Math.min(255, Math.round((y * aa - x * ab) / D))); if (c <= d || (c === a && d === b)) break; const f = oito(c, d, Q); if (f >= e) break; e = f; a = c; b = d; const t = P; P = Q; Q = t; }
    out[o] = a; out[o + 1] = b; for (let m = 0; m < 2; m++) { let v = 0; for (let i = 0; i < 8; i++) { const s = P[m * 8 + i]; v |= (s === 0 ? 0 : s === 7 ? 1 : s + 1) << (i * 3); } out[o + 2 + m * 3] = v & 255; out[o + 3 + m * 3] = (v >> 8) & 255; out[o + 4 + m * 3] = (v >> 16) & 255; }
  }
  // (a block of a picture that stays as it is, its cut out points tinted)
  function tinge(px, w, h, x0, y0, m) { const V = vazia(px, w, h, x0, y0) && vista(px, w, h, x0, y0), i1 = Math.min(w, x0 + 4), j1 = Math.min(h, y0 + 4); for (let j = y0; j < j1; j++) for (let i = x0; i < i1; i++) { const p = (j * w + i) * 4, c = V && !px[p + 3]; for (let k = 0; k < 3; k++) m[p + k] = c ? VI[k] + 0.5 | 0 : px[p + k]; m[p + 3] = px[p + 3]; } }
  function bloco(tipo, px, w, h, x, y, out, o) { if (tipo === 'cor') cor(px, w, h, x, y, out, o); else if (tipo === 'corte') { numero(px, w, h, x, y, 3, out, o); cor(px, w, h, x, y, out, o + 8, true); } else if (tipo === 'relevo') { numero(px, w, h, x, y, 0, out, o); numero(px, w, h, x, y, 1, out, o + 8); } else numero(px, w, h, x, y, 0, out, o); }
  // ------------------------------ the smaller pictures ------------------------------
  let LIN = null, VOLTA = null; function escalas() { LIN = new Float32Array(256); for (let i = 0; i < 256; i++) { const c = i / 255; LIN[i] = c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); } VOLTA = new Uint8Array(4097); for (let i = 0; i <= 4096; i++) { const c = i / 4096; VOLTA[i] = Math.round((c <= 0.0031308 ? c * 12.92 : 1.055 * Math.pow(c, 1 / 2.4) - 0.055) * 255); } }
  // (a row of the half-size picture; the colour of what is cut out weighs what it is seen: no dark rim round a lock of hair)
  function linhaMenor(tipo, a, w, h, b, y) {
    if (!LIN) escalas(); const W = Math.max(1, w >> 1), y0 = Math.min(h - 1, y * 2) * w, y1 = Math.min(h - 1, y * 2 + 1) * w; for (let x = 0; x < W; x++) {
      const xa = Math.min(w - 1, x * 2), xb = Math.min(w - 1, x * 2 + 1), p = (y0 + xa) * 4, q = (y0 + xb) * 4, r = (y1 + xa) * 4, s = (y1 + xb) * 4, o = (y * W + x) * 4;
      if (tipo === 'relevo') { const nx = (a[p] + a[q] + a[r] + a[s]) / 127.5 - 4, ny = (a[p + 1] + a[q + 1] + a[r + 1] + a[s + 1]) / 127.5 - 4; let nz = 0; for (const k of [p, q, r, s]) { const u = a[k] / 127.5 - 1, v = a[k + 1] / 127.5 - 1; nz += Math.sqrt(Math.max(0, 1 - u * u - v * v)); } const l = Math.sqrt(nx * nx + ny * ny + nz * nz) || 1; b[o] = Math.round((nx / l + 1) * 127.5); b[o + 1] = Math.round((ny / l + 1) * 127.5); b[o + 2] = Math.round((nz / l + 1) * 127.5); b[o + 3] = 255; } else if (tipo === 'mascara') { b[o] = (a[p] + a[q] + a[r] + a[s] + 2) >> 2; b[o + 1] = b[o + 2] = b[o]; b[o + 3] = 255; } else {
        let ka = 1, kb = 1, kc = 1, kd = 1, t = 4; if (tipo === 'corte') { ka = a[p + 3] + 0.01; kb = a[q + 3] + 0.01; kc = a[r + 3] + 0.01; kd = a[s + 3] + 0.01; t = ka + kb + kc + kd; } const f = 4096 / t; for (let c = 0; c < 3; c++) b[o + c] = VOLTA[(LIN[a[p + c]] * ka + LIN[a[q + c]] * kb + LIN[a[r + c]] * kc + LIN[a[s + c]] * kd) * f + 0.5 | 0]; b[o + 3] = tipo === 'corte' ? (a[p + 3] + a[q + 3] + a[r + 3] + a[s + 3] + 2) >> 2 : 255; } }
  }
  // ------------------------------ a picture, in slices ------------------------------
  // px: RGBA of w × h (each a power of two, four at the least) → { passo(ms) → true when done, mips: [{ data, width, height }] }
  // cru: the same smaller pictures as they are, four bytes a point — for the card without blocks, whose own halving knows no light and no lock
  Bl.obra = function (px, w, h, tipo, cru) {
    if (!BYTES[tipo] || !Bl.vale(w) || !Bl.vale(h)) throw new Error(`uma imagem ${tipo} de ${w}×${h} não se faz em blocos`); const by = BYTES[tipo], O = { mips: [], feito: false, w, h, tipo }; let a = px, b = null, y = 0, x = 0, meia = 0; const novo = () => O.mips.push({ data: !cru ? new Uint8Array(Math.ceil(w / 4) * Math.ceil(h / 4) * by) : tipo === 'corte' ? new Uint8Array(w * h * 4) : a, width: w, height: h }); novo();
    O.passo = function (ms) {
      if (O.feito) return true; const t0 = agora(); let n = 0; for (;;) {
        if (meia) { const H = Math.max(1, h >> 1); linhaMenor(tipo, a, w, h, b, y); n += w >> 3; if (++y >= H) { a = b; b = null; w = Math.max(1, w >> 1); h = H; y = 0; meia = 0; novo(); } } else {
          const m = O.mips[O.mips.length - 1].data, W = Math.ceil(w / 4); if (!cru) bloco(tipo, a, w, h, x * 4, y * 4, m, (y * W + x) * by); else if (tipo === 'corte') tinge(a, w, h, x * 4, y * 4, m); else { x = W; y = h; } n++; if (++x >= W) { x = 0; if (++y * 4 >= h) { y = 0; if (w === 1 && h === 1) { a = null; O.feito = true; return true; } b = new Uint8Array(Math.max(1, w >> 1) * Math.max(1, h >> 1) * 4); meia = 1; } } }
        if (n >= 48) { n = 0; if (agora() - t0 >= ms) return false; } }
    }; return O;
  };
  Bl.vale = n => n >= 4 && (n & (n - 1)) === 0;
  Bl.peso = (w, h, tipo) => { let s = 0; for (;;) { s += Math.ceil(w / 4) * Math.ceil(h / 4) * BYTES[tipo]; if (w === 1 && h === 1) return s; w = Math.max(1, w >> 1); h = Math.max(1, h >> 1); } };
  // (the relief's third number, in the shader: what the two leave of a direction one long)
  Bl.GLSL = 'vec3 blRelevo(vec2 c) { vec2 n = c * 2.0 - 1.0; return vec3(n, sqrt(max(0.0, 1.0 - dot(n, n)))); }\n';

  // ------------------------------ on the card ------------------------------
  let THREE = null, ren = null, EXT = null; Bl.init = function (three, renderer) { THREE = three; ren = renderer; EXT = null; };
  // which kinds this card has: the colours' blocks in the eye's scale (sRGB), the numbers'
  Bl.tem = function (tipo) { if (!ren) return false; if (!EXT) { const x = ren.extensions, h = n => !!(x.has ? x.has(n) : x.get(n)); const c = h('WEBGL_compressed_texture_s3tc') && h('WEBGL_compressed_texture_s3tc_srgb'), r = h('EXT_texture_compression_rgtc'); EXT = { cor: c, corte: c, relevo: r, mascara: r }; } return EXT[tipo]; };
  const FORM = tipo => ({ cor: THREE.RGB_S3TC_DXT1_Format, corte: THREE.RGBA_S3TC_DXT5_Format, relevo: THREE.RED_GREEN_RGTC2_Format, mascara: THREE.RED_RGTC1_Format })[tipo]; const olho = tipo => (tipo === 'cor' || tipo === 'corte' ? THREE.SRGBColorSpace : THREE.NoColorSpace);
  const VIVAS = new Map(); Bl.pesa = () => { let s = 0; for (const v of VIVAS.values()) s += v; return s; }; const conta = (t, by) => { VIVAS.set(t, by); t.addEventListener('dispose', () => VIVAS.delete(t)); return t; };
  function veste(t, tipo, o) { t.colorSpace = olho(tipo); t.wrapS = t.wrapT = o.repete === false ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = o.aniso || 4; t.userData = Object.assign(t.userData || {}, { tipo }); t.needsUpdate = true; return t; }
  // the picture's points: from an address, an image or numbers, at the side asked; its foot first, as the card reads it. All in slices — read by
  // strips of rows at its own size, then halved row by row (in the light's scale, or as directions: linhaMenor) —: halved whole in one step it
  // was a frame of thirty to a hundred milliseconds (L-2807)
  const pot = n => Math.max(4, 1 << Math.round(Math.log2(n))), FAIXA = 32;
  function pontos(fonte, lado, tipo) {
    const E = { px: null, w: 0, h: 0, erro: null }; let b = null, j = 0;
    const metade = (t0, ms) => { while (Math.max(E.w, E.h) > lado) { const W = Math.max(1, E.w >> 1), H = Math.max(1, E.h >> 1); if (!b) { b = new Uint8Array(W * H * 4); j = 0; } while (j < H) { linhaMenor(tipo, E.px, E.w, E.h, b, j++); if (agora() - t0 >= ms) return false; } E.px = b; b = null; E.w = W; E.h = H; } return true; };
    if (fonte && fonte.px) { E.w = fonte.w; E.h = fonte.h; E.px = fonte.px; E.passo = ms => metade(agora(), ms); return E; }
    let im = null, lida = false, w = 0, h = 0, cx = null, y = 0; const abre = abreImagem(fonte, i => { im = i; }, m => { E.erro = m; });
    E.passo = function (ms) {
      if (E.erro) throw new Error(E.erro); const t0 = agora(); if (lida) return metade(t0, ms); if (!im) { if (abre) while (abre() && agora() - t0 < ms); return false; }
      if (!cx) { w = im.naturalWidth || im.width; h = im.naturalHeight || im.height; if (!(w > 0 && h > 0)) throw new Error('a imagem veio vazia'); E.w = pot(w); E.h = pot(h); const c = document.createElement('canvas'); c.width = E.w; c.height = FAIXA; cx = c.getContext('2d', { willReadFrequently: true, colorSpace: 'srgb' }); cx.imageSmoothingQuality = 'high'; cx.globalCompositeOperation = 'copy'; E.px = new Uint8Array(E.w * E.h * 4); return false; }
      // (a strip: turned over, its foot first; an image whose sides are no powers of two is stretched to the nearest as it is read)
      for (const k = h / E.h; y < E.h;) { const n = Math.min(FAIXA, E.h - y); cx.setTransform(1, 0, 0, -1, 0, n); cx.drawImage(im, 0, (E.h - y - n) * k, w, n * k, 0, 0, E.w, n); E.px.set(cx.getImageData(0, 0, E.w, n).data, y * E.w * 4); y += n; if (agora() - t0 >= ms) return false; }
      if (im.close) im.close(); im = cx = null; lida = true; return false;
    }; return E;
  }
  // an image opened out of the page's own thread: a pack's own (data:…;base64,…) as a file in memory, its letters read a piece at a time; anything
  // else, and where a browser has no such door, by an Image. Answers what is left to do in slices, or null
  function abreImagem(fonte, veio, erro) {
    if (typeof fonte !== 'string') { veio(fonte); return null; } const M = typeof createImageBitmap === 'function' && /^data:(image\/[\w.+-]+);base64,/.exec(fonte.slice(0, 64));
    const porImagem = () => { const i = new Image(); i.onload = () => { if (i.decode) i.decode().then(() => veio(i), () => veio(i)); else veio(i); }; i.onerror = () => erro('a imagem não abriu'); i.src = fonte; }; if (!M) { porImagem(); return null; }
    const P = []; let k = M[0].length; return () => { if (k < 0) return false; if (k < fonte.length) { const t = atob(fonte.slice(k, k += 65536)), u = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) u[i] = t.charCodeAt(i); P.push(u); return true; } k = -1; createImageBitmap(new Blob(P, { type: M[1] }), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }).then(veio, porImagem); return false; };
  }
  // (a name that broke is refused by the queue for half a minute: whoever asks again is told so at once, never left waiting)
  const fila = (nome, o, nao) => { if (G.Fila.pede(nome, o)) return true; nao(); return false; };
  // a picture asked for: pronto(tex) when it is on the card (null: it did not come). The queue's 'molde', unless said otherwise
  Bl.pede = function (nome, o) {
    const tipo = o.tipo || 'cor', bom = Bl.tem(tipo), lado = Math.min(o.lado || 1024, bom ? 1 << 13 : Bl.SEM); let P = null, O = null;
    return fila('blocos:' + nome, { prio: o.prio === undefined ? 'molde' : o.prio, perto: o.perto, pagina: o.pagina !== false, passo(ms) {
      try {
        if (!P) P = pontos(o.fonte, lado, tipo); if (!O) { if (!P.passo(ms)) return false; O = Bl.obra(P.px, P.w, P.h, tipo, !bom); P = { passo: () => true }; return false; }
        if (!O.passo(ms)) return false; if (!bom) { const q = new THREE.DataTexture(O.mips[0].data, O.w, O.h, THREE.RGBAFormat); q.mipmaps = O.mips; conta(veste(q, tipo, o), O.w * O.h * 16 / 3 | 0); q.generateMipmaps = false; o.pronto(q); return true; } const t = conta(veste(new THREE.CompressedTexture(O.mips, O.w, O.h, FORM(tipo)), tipo, o), Bl.peso(O.w, O.h, tipo)); t.generateMipmaps = false; o.pronto(t);
      } catch (e) { o.pronto(null); throw e; } return true; } }, () => o.pronto(null)); // (the queue counts it as a module's error)
  };
  // one picture of many layers, all of a side: { tex, poe(k, fonte, perto, feito) } — a layer is empty until its picture is made
  Bl.pilha = function (nome, o) {
    const tipo = o.tipo || 'cor', bom = Bl.tem(tipo), L = bom ? o.lado : Math.min(o.lado, Bl.SEM), n = o.camadas; let t, by; if (!Bl.vale(L)) throw new Error('a pilha ' + nome + ' pede um lado potência de dois');
    if (bom) { const M = []; let w = L; for (;;) { M.push({ data: new Uint8Array(Math.ceil(w / 4) ** 2 * BYTES[tipo] * n), width: w, height: w }); if (w === 1) break; w >>= 1; } t = new THREE.CompressedArrayTexture(M, L, L, n, FORM(tipo)); t.generateMipmaps = false; by = Bl.peso(L, L, tipo) * n; } else { t = new THREE.DataArrayTexture(new Uint8Array(L * L * 4 * n), L, L, n); t.format = THREE.RGBAFormat; t.generateMipmaps = true; by = L * L * n * 16 / 3 | 0; }
    conta(veste(t, tipo, o), by); const S = { tex: t, lado: L, camadas: n, tipo, tem: new Set() };
    S.poe = function (k, fonte, perto, feito) { if (!(k >= 0 && k < n)) return false; let P = null, O = null; return fila('blocos:' + nome + ':' + k, { prio: 'molde', perto, pagina: true, passo(ms) {
      try { if (!P) P = pontos(fonte, L, tipo); if (!O) { if (!P.passo(ms)) return false; if (P.w !== L || P.h !== L) throw new Error(`a camada ${k} de ${nome} é ${P.w}×${P.h}, a pilha ${L}`); O = Bl.obra(P.px, L, L, tipo, !bom); return false; } if (!O.passo(ms)) return false; if (bom) O.mips.forEach((m, i) => t.mipmaps[i].data.set(m.data, m.data.length * k)); else t.image.data.set(O.mips[0].data, L * L * 4 * k);
        t.addLayerUpdate(k); t.needsUpdate = true; S.tem.add(k); if (feito) feito(true); } catch (e) { if (feito) feito(false); throw e; } return true; } }, () => { if (feito) feito(false); }); };
    S.larga = () => { for (let k = 0; k < n; k++) G.Fila.tira('blocos:' + nome + ':' + k); t.dispose(); }; return S;
  };
  // (what they may weigh on the card: the ladder's, by the quality of now — 200 MB on the Alta, 450 on the Ultra (§5.3). The 64 MB are the FILES': guard 857 — L-2808)
  Bl.teto = () => (G.Niveis ? G.Niveis.teto().memoria[1] : 200) * 1048576;
  Bl.check = () => { const t = Bl.teto(), p = Bl.pesa(); return p > t ? [`as imagens de gente e de bicho pesam ${(p / 1048576).toFixed(1)} MB na placa, o teto é ${t / 1048576}`] : []; };
})(window.G);
