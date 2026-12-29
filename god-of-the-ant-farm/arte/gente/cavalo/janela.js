/* janela: the eye and the hands of the living page, without a browser: its own script, in a window whose WebGL does nothing. In every window, at every way of being and whoever turns it, the whole horse is inside;
   two fingers opened over a point of him bring it near and it stays under them; when he changes gait from near, what one was looking at is still in the window; the fingers closed, the whole horse is in the middle again.
     node arte/gente/cavalo/janela.js PAGINA.html      (the page that vivo.js made; leaves with 1 if one of these is not so) */
const fs = require('fs'), vm = require('vm'), guioes = [...fs.readFileSync(process.argv[2], 'utf8').matchAll(/<script>([\s\S]*?)<\/script>/g)].map(x => x[1]), ANDARES = [0, 1.7, 3.6, 11];
function abre(w, h) {
  const nada = () => ({}), g = new Proxy({}, { get: (_, k) => /^[A-Z_0-9]+$/.test(String(k)) ? 1 : ({ getParameter: () => 4, getShaderParameter: () => true, getProgramParameter: () => true, getExtension: () => null, getError: () => 0 })[k] || nada });
  const q = { clientWidth: w, clientHeight: h, width: 0, height: 0, getContext: () => g, setPointerCapture() {} }, bt = ANDARES.map(v => ({ dataset: { v: String(v) }, setAttribute() {} })), diz = { textContent: '' };
  const c = { console, performance, atob: x => Buffer.from(x, 'base64').toString('latin1'), document: { getElementById: a => a === 'q' ? q : diz, querySelectorAll: () => bt }, location: { hash: '' }, matchMedia: () => ({ matches: false }), requestAnimationFrame() {}, Image: class { set src(_) { this.onload(); } }, innerWidth: w, innerHeight: h, devicePixelRatio: 1 };
  c.window = c.self = c; vm.createContext(c); for (const s of guioes) vm.runInContext(s, c); const E = c.CENA; return { E, q, vai: v => bt[ANDARES.indexOf(v)].onclick(), anda: s => { for (let i = 0; i < s * 30; i++) E.quadro(1 / 30, true); } };
}
/** Where a point of the horse is in the window, in half windows from its middle. */
const onde = (E, M, p) => { const V = E.V, k = M[3] * V[p] + M[7] * V[p + 1] + M[11] * V[p + 2] + M[15]; return [(M[0] * V[p] + M[4] * V[p + 1] + M[8] * V[p + 2] + M[12]) / k, (M[1] * V[p] + M[5] * V[p + 1] + M[9] * V[p + 2] + M[13]) / k]; };
let mau = 0; const conta = (bem, ...t) => { console.log(...t, bem ? '' : '  FAILS'); if (!bem) mau++; };

for (const [w, h] of [[360, 640], [390, 780], [412, 915], [768, 1024], [1000, 900], [844, 390], [1280, 720], [1920, 1080]]) {
  const { E, vai, anda } = abre(w, h), L = []; let pior = 0;
  for (const v of ANDARES) { vai(v); anda(3); let x = 0, y = 0; for (let t = 0; t < 8; t++) { E.quadro(1 / 15, true); for (E.giro = 0; E.giro < 360; E.giro += 15) { const { M } = E.olhar(); for (let p = 0; p < E.V.length; p += 9) { const o = onde(E, M, p); x = Math.max(x, Math.abs(o[0])); y = Math.max(y, Math.abs(o[1])); } } } L.push(x.toFixed(2) + ' ' + y.toFixed(2)); pior = Math.max(pior, x, y); }
  conta(pior < 1, w + ' x ' + h + ': how far to the edge he goes, across and up, standing | walk | trot | gallop:', L.join(' | '));
}
for (const [w, h, v, u] of [[390, 780, 0, 11], [390, 780, 11, 0], [1280, 720, 1.7, 3.6]]) {
  const { E, q, vai, anda } = abre(w, h), toca = (id, x, y) => ({ pointerId: id, clientX: x, clientY: y }), px = p => { const o = onde(E, E.olhar().M, p); return [w / 2 * (1 + o[0]), h / 2 * (1 - o[1])]; }; vai(v); anda(3); E.giro = 62;
  let p = 0; for (let i = 0, d = 9; i < E.V.length; i += 3) { const a = Math.hypot(E.V[i] - .085, E.V[i + 1] - (v > 5 ? 1.72 : 1.81), E.V[i + 2] - (v > 5 ? 1.25 : 1.10)); if (a < d) { d = a; p = i; } }  // (his left eye, or near it)
  // (a telephone keeps the first millimetres of a touch to itself: the fingers jump as they begin)
  const [x, y] = px(p), D0 = E.olhar().D, abertos = (l, a, b) => { q.onpointermove(toca(1, a - l, b)); q.onpointermove(toca(2, a + l, b)); }, longe = (a, b) => { const o = px(p); return Math.hypot(o[0] - a, o[1] - b); }; let foge = 0;
  q.onpointerdown(toca(1, x - 15, y)); q.onpointerdown(toca(2, x + 15, y)); for (let l = 31; l <= 91; l += 2.5) { abertos(l, x, y); foge = Math.max(foge, longe(x, y)); } for (let k = 1; k <= 20; k++) abertos(91, x + k * 2, y + k * 3); const leva = longe(x + 40, y + 60), D1 = E.olhar().D;
  vai(u); let fora = 0; for (let i = 0; i < 40; i++) { anda(.1); fora = Math.max(fora, ...onde(E, E.olhar().M, p).map(Math.abs)); } for (let l = 90; l >= 8; l -= 2) abertos(l, x + 40, y + 60); const o = E.olhar();
  conta(foge < 1 && leva < 16 && fora < 1 && Math.abs(o.c[2]) < .3 && o.D > D0, w + ' x ' + h + ', at ' + v + ' m/s: the fingers opened, ' + D0.toFixed(1) + ' to ' + D1.toFixed(1) + ' m, his eye left them by ' + foge.toFixed(1) + ' px; dragged, by ' + leva.toFixed(1) + '; gone to ' + u + ' m/s it is at ' + fora.toFixed(2) + ' of the half window at the farthest; closed, ' + o.D.toFixed(1) + ' m and the middle of him');
}
console.log(mau ? 'FAILS' : 'passes'); process.exit(mau ? 1 : 0);
