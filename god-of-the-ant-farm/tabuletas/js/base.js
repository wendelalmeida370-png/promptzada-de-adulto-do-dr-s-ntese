'use strict';
// ============================================================
//  base: o nome comum de todos (T) e o que todos usam. Nada aqui
//  desenha nem toca. Roda também no Node (as provas da regra).
// ============================================================
(function (T) {
  T.VERSAO = 1;
  // (o acaso de uma partida: da semente, sempre o mesmo. xorshift de 32 bits; o estado é um número só e vai no guardado)
  T.mistura = (a, b) => { let x = (a | 0) ^ Math.imul((b | 0) + 0x9e3779b9, 0x85ebca6b); x ^= x >>> 13; x = Math.imul(x, 0xc2b2ae35); x ^= x >>> 16; return x | 0; };
  T.semente = s => { if (typeof s === 'number') return (s | 0) || 1; let h = 2166136261; for (const c of String(s)) h = Math.imul(h ^ c.codePointAt(0), 16777619); return (h | 0) || 1; };
  T.Acaso = function (s) { this.s = T.semente(s); };
  T.Acaso.prototype.um = function () { let x = this.s; x ^= x << 13; x ^= x >>> 17; x ^= x << 5; this.s = x | 0; return (x >>> 0) / 4294967296; };
  T.Acaso.prototype.inteiro = function (n) { return Math.floor(this.um() * n); };
  T.Acaso.prototype.de = function (l) { return l[this.inteiro(l.length)]; };
  T.Acaso.prototype.embaralha = function (l) { const a = l.slice(); for (let i = a.length - 1; i > 0; i--) { const j = this.inteiro(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; };

  // os recados: quem quiser saber de uma coisa escuta pelo nome dela; um ouvinte que quebra não derruba os outros
  const ouv = {};
  T.ouve = (nome, fn) => { (ouv[nome] = ouv[nome] || []).push(fn); return () => { ouv[nome] = ouv[nome].filter(f => f !== fn); }; };
  T.diz = (nome, o) => { for (const f of ouv[nome] || []) { try { f(o); } catch (e) { T.erro(nome, e); } } };

  // um módulo que quebra não derruba os outros, mas conta (e nas provas isso é falha)
  T.erros = [];
  T.erro = (onde, e) => { T.erros.push(onde + ': ' + (e && e.message || e)); if (typeof console !== 'undefined') console.error('[' + onde + ']', e); };
  T.tenta = (onde, fn) => { try { return fn(); } catch (e) { T.erro(onde, e); } };

  // uma figura pelo nome do arquivo dela: na pasta do jogo, o próprio arquivo; na página, dentro de um pacote (oficina/pagina.js diz qual e por quê)
  const abertos = new Map(); let onde = null;
  // (T.fundo = 1 enquanto se adianta o que talvez venha a ser preciso: esses pedidos vão dois de cada vez, e só quando ninguém espera por outro)
  const filas = [[], []], indo = [0, 0]; T.fundo = 0;
  const corre = () => { for (const i of [0, 1]) while (filas[i].length && indo[i] < (i ? 2 : 6) && !(i && (filas[0].length || indo[0]))) { const o = filas[i].shift(); indo[i]++; o.vai().then(o.ok, o.no).finally(() => { indo[i]--; corre(); }); } };
  const naFila = vai => { const o = { vai }, i = T.fundo ? 1 : 0, p = new Promise((ok, no) => { o.ok = ok; o.no = no; }); p.frente = () => { const k = filas[1].indexOf(o); if (k >= 0) { filas[1].splice(k, 1); filas[0].push(o); corre(); } }; filas[i].push(o); corre(); return p; };
  T.figura = function (nome) {
    if (!onde) { onde = new Map(); const P = T.ARTE && T.ARTE.pacotes || {}; for (const p in P) for (const f of P[p]) onde.set(f, p); }
    const p = onde.get(nome); if (!p) return Promise.resolve(/^(data|blob):/.test(nome) ? nome : (T.RAIZ || '') + nome);
    let q = abertos.get(p); if (!q) { const url = (T.RAIZ || '') + 'arte/pacotes/' + p + '.json'; q = naFila(() => fetch(url).then(r => { if (!r.ok) throw new Error('não veio: ' + url); return r.json(); })); abertos.set(p, q);
      q.then(() => setTimeout(() => abertos.delete(p), 40000), () => abertos.delete(p)); } else if (!T.fundo) q.frente();
    return q.then(o => o[nome]);
  };
  T.espera = ms => new Promise(r => setTimeout(r, ms));
  T.entre = (a, b, k) => a + (b - a) * k;
  T.prende = (x, a, b) => x < a ? a : x > b ? b : x;
  T.esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
})(typeof window !== 'undefined' ? (window.T = window.T || {}) : (globalThis.T = globalThis.T || {}));
