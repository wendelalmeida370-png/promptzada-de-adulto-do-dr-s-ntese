'use strict';
// ============================================================
//  A mala: o que viaja apertado com o jogo, e se abre aqui (D-1288b).
//  Um mundo pronto é um texto de até dez megas; apertado (deflate, o
//  mesmo do zip) e posto em letras (base64), fica em um quarto disso
//  e o arquivo continua a ser um script, que se abre de um servidor
//  e de uma pasta do disco. A página tem um teto de peso, e o que se
//  aperta aqui é o lugar das casas que ainda vêm.
//  Abre-se na hora, sem espera: quem lê (o menu, a abertura, as
//  provas) recebe o mesmo texto de sempre. Quem aperta é o node
//  (qa/mala.js), nunca o jogo.
//    G.Mala.abre(letras, n)   os n bytes, ou null se veio danificado
//    G.Mala.bytes(s)          um campo de um pacote de formas (os bichos, os corpos, os móveis: D-1288c): «~n~letras» veio
//                             apertado, sem o til veio em claro; danificado, um erro, e o módulo que o lê diz que não abriu
//    G.Mala.texto(letras, n)  o texto (n: os seus bytes); danificado,
//                             um texto que não é mundo nenhum, e quem
//                             o lê diz que veio danificado
// ============================================================
(function (G) {
  const Ma = G.Mala = {};
  // o que valem os sinais de comprimento e de distância do deflate, e quantos bits a mais cada um lê (RFC 1951, 3.2.5)
  const LB = new Uint16Array([3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258]);
  const LX = new Uint8Array([0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0]);
  const DB = new Uint16Array([1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577]);
  const DX = new Uint8Array([0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13]);
  const ORDEM = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];
  const ruim = () => { throw new Error('mala danificada'); };
  // a tábua de um código: para os M bits que vêm, o sinal e quantos deles gastou (sinal << 4 | bits; 0: código que não existe)
  function tabua(len, de, n) {
    const q = new Uint16Array(16), prox = new Uint16Array(17); let M = 1;
    for (let i = 0; i < n; i++) { const l = len[de + i]; q[l]++; if (l > M) M = l; }
    q[0] = 0; for (let l = 1, c = 0; l <= M; l++) { c = (c + q[l - 1]) << 1; prox[l] = c; }
    const t = new Uint16Array(1 << M), T = 1 << M;
    for (let i = 0; i < n; i++) {
      const l = len[de + i]; if (!l) continue; let c = prox[l]++, r = 0; if (c >> l) ruim(); // (mais códigos do que cabem)
      for (let k = 0; k < l; k++) { r = r << 1 | c & 1; c >>= 1; }
      for (let k = r; k < T; k += 1 << l) t[k] = i << 4 | l;
    }
    return { t, m: T - 1 };
  }
  let FIXO = null; // (as duas tábuas que não viajam: as do bloco de código fixo)
  function fixo() {
    const l = new Uint8Array(320); l.fill(8, 0, 144); l.fill(9, 144, 256); l.fill(7, 256, 280); l.fill(8, 280, 288); l.fill(5, 288, 320);
    return FIXO = { L: tabua(l, 0, 288), D: tabua(l, 288, 32) };
  }
  // o deflate aberto: n bytes certos, ou um erro — nunca um laço sem fim, nunca um byte fora do lugar
  function infla(u, n) {
    const out = new Uint8Array(n), fim = u.length * 8; let p = 0, o = 0, ultimo = 0;
    const le = k => { const i = p >> 3, v = (u[i] | u[i + 1] << 8 | u[i + 2] << 16) >> (p & 7) & (1 << k) - 1; p += k; if (p > fim) ruim(); return v; };
    while (!ultimo) {
      ultimo = le(1); const tipo = le(2); let A = null;
      if (tipo === 0) { // (em claro)
        p = p + 7 & ~7; const k = le(16), c = le(16), i = p >> 3; if ((k ^ c) !== 65535 || i + k > u.length || o + k > n) ruim();
        out.set(u.subarray(i, i + k), o); o += k; p += k * 8; continue;
      }
      if (tipo === 1) A = FIXO || fixo();
      else if (tipo === 2) { // (as tábuas deste bloco, elas mesmas num código)
        const nl = le(5) + 257, nd = le(5) + 1, nc = le(4) + 4, cl = new Uint8Array(19), len = new Uint8Array(nl + nd);
        for (let i = 0; i < nc; i++) cl[ORDEM[i]] = le(3);
        const C = tabua(cl, 0, 19);
        for (let i = 0; i < nl + nd;) {
          const j = p >> 3, e = C.t[(u[j] | u[j + 1] << 8 | u[j + 2] << 16) >> (p & 7) & C.m], s = e >> 4; if (!e) ruim(); p += e & 15;
          if (s < 16) { len[i++] = s; continue; }
          const v = s === 16 ? (i ? len[i - 1] : ruim()) : 0; let k = s === 16 ? 3 + le(2) : s === 17 ? 3 + le(3) : 11 + le(7);
          if (i + k > nl + nd) ruim(); while (k--) len[i++] = v;
        }
        A = { L: tabua(len, 0, nl), D: tabua(len, nl, nd) };
      } else ruim();
      const lt = A.L.t, lm = A.L.m, dt = A.D.t, dm = A.D.m; let q = p; // (o lugar da leitura, à mão deste laço: é aqui que passa quase todo o tempo)
      for (;;) {
        let i = q >> 3, v = (u[i] | u[i + 1] << 8 | u[i + 2] << 16 | u[i + 3] << 24) >>> (q & 7);
        const e = lt[v & lm], b = e & 15; let s = e >> 4; q += b; if (!b || q > fim) ruim();
        if (s < 256) { if (o >= n) ruim(); out[o++] = s; continue; }
        if (s === 256) break;
        s -= 257; if (s > 28) ruim(); const k = LB[s] + (v >>> b & (1 << LX[s]) - 1); q += LX[s];
        i = q >> 3; v = (u[i] | u[i + 1] << 8 | u[i + 2] << 16) >> (q & 7);
        const f = dt[v & dm], d = f >> 4; q += f & 15; if (!f || d > 29) ruim();
        i = q >> 3; const z = DB[d] + ((u[i] | u[i + 1] << 8 | u[i + 2] << 16) >> (q & 7) & (1 << DX[d]) - 1); q += DX[d];
        if (z > o || o + k > n || q > fim) ruim();
        let a = o - z; const g = o + k; if (k > 32 && z >= k) { out.copyWithin(o, a, a + k); o = g; } else while (o < g) out[o++] = out[a++];
      }
      p = q;
    }
    if (o !== n) ruim();
    return out;
  }
  const cru = b => { if (Uint8Array.fromBase64) return Uint8Array.fromBase64(b); const s = atob(b), u = new Uint8Array(s.length); for (let k = 0; k < s.length; k++) u[k] = s.charCodeAt(k); return u; };
  Ma.bytes = function (s) { if (s.charCodeAt(0) !== 126) return cru(s); const k = s.indexOf('~', 1); return infla(cru(s.slice(k + 1)), +s.slice(1, k)); };
  Ma.abre = function (letras, n) { try { return infla(cru(letras), n); } catch (e) { return null; } };
  Ma.texto = function (letras, n) { const u = Ma.abre(letras, n); try { if (u) return new TextDecoder('utf-8', { fatal: true }).decode(u); } catch (e) { /* (letras que não são texto: danificado também) */ } return '(danificado)'; };
})(window.G);
