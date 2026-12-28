// A beira do ouro e os quadrados da tinta (L-2638b): o que a placa faz às figuras nobres quando as junta (js/nobre3d.js, BEIRA e MACIA).
//   bash qa/navegador.sh node qa/visual/beira.js [ANTES=caminho/de/outro/nobre3d.js]      (≈ 15 s)
// Uma figura feita aqui, cujas formas se conhecem — um disco, uma faixa torta, barrinhas, um grão de pó, um azul em quadrados com um fio —, passa pela
// junção de verdade, numa placa, e lê-se o que saiu.
const fs = require('fs'), path = require('path'); const RAIZ = process.env.RAIZ || path.resolve(__dirname, '../..');
const pw = require(process.env.PLAYWRIGHT || 'playwright'); let ruim = 0; const diz = (ok, que, mais) => { console.log((ok ? 'PASSOU  ' : 'FALHOU  ') + que + (mais ? '  — ' + mais : '')); if (!ok) ruim++; };
async function placa(b, arquivo, nobre) {
  const p = await b.newPage(); const erros = []; p.on('pageerror', e => erros.push(String(e))); p.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  await p.setContent('<canvas id=c width=64 height=64></canvas>'); await p.addScriptTag({ path: path.join(RAIZ, 'js/lib/three.min.js') }); await p.evaluate(() => { window.G = { Realm: { qualAdd() {} } }; }); await p.addScriptTag({ path: arquivo });
  const r = await p.evaluate(async nobre => {
    const THREE = window.THREE, L = 512, ren = new THREE.WebGLRenderer({ canvas: document.getElementById('c') }), N = G.Nobre3D; N.init(THREE, { Q: () => ({ nobre, detail: 1, aniso: 1 }), renderer: () => ren, scene: () => null, camera: () => null });
    // (the shapes, as the workshop would write them: yes or no by the middle of the point)
    const ouro = (x, y) => { x += 0.5; y += 0.5; if (Math.hypot(x - 100, y - 100) < 18.2) return 1; if (Math.abs((y - 220) - (x - 128) / 7) < 6 && x > 20 && x < 240) return 1; if (y > 300 && y < 306 && x > 40 && x < 100 && (x | 0) % 8 < 2) return 1; return (x | 0) === 60 && (y | 0) === 400 ? 1 : 0; };
    const faz = fn => { const c = document.createElement('canvas'); c.width = c.height = L; const x = c.getContext('2d'), d = x.createImageData(L, L); for (let j = 0; j < L; j++) for (let i = 0; i < L; i++) d.data.set(fn(i, j), 4 * (j * L + i)); x.putImageData(d, 0, 0); return c.toDataURL('image/png'); };
    const passo = (i, j) => ((((i >> 3) * 7 + (j >> 3) * 13) % 5) - 2) * 1.0; // (the squares a kept picture leaves: two numbers up or down)
    const a = faz((i, j) => { if (i >= 300) { const f = i === 400 ? 14 : 0, q = passo(i, j); return [20 + q + f, 60 + q + f, 110 + q + f, 255]; } return ouro(i, j) ? [220, 170, 60, 255] : [90, 20, 26, 255]; });
    const n = faz(() => [128, 128, 255, 255]), o = faz((i, j) => (ouro(i, j) ? [255, 90, 255, 255] : [255, 200, 255, 128]));
    N.receive('prova', { v: 1, tex: { s: { a, n, o, w: L, h: L } } }); let T = null, q = 0; const quadros = []; const pinta = ren.render.bind(ren); let conta = 0; ren.render = (...z) => { conta++; return pinta(...z); };
    while (!(T = N.tex('prova', 's')) && q++ < 3000) { conta = 0; N.frame(); if (conta) quadros.push(conta); ren.getContext().finish(); await new Promise(k => setTimeout(k, 4)); } if (!T) return { nada: 1 };
    const le = rt => { const b = new Uint8Array(4 * T.w * T.h); ren.readRenderTargetPixels(rt, 0, 0, T.w, T.h, b); const s = new Uint8Array(b.length); for (let j = 0; j < T.h; j++) s.set(b.subarray(4 * T.w * (T.h - 1 - j), 4 * T.w * (T.h - j)), 4 * T.w * j); return Array.from(s); };
    return { w: T.w, h: T.h, a: le(T.ra), n: le(T.rn), quadros, erro: G.modErr || null };
  }, nobre);
  await p.close(); r.erros = erros; return r;
}
function mede(r) {
  const L = r.w, k = L / 512, v = (c, i, j) => r.a[4 * (Math.min(L - 1, Math.max(0, j)) * L + Math.min(L - 1, Math.max(0, i))) + c], bi = (c, x, y) => { x -= 0.5; y -= 0.5; const i = Math.floor(x), j = Math.floor(y), u = x - i, w = y - j; return (v(c, i, j) * (1 - u) + v(c, i + 1, j) * u) * (1 - w) + (v(c, i, j + 1) * (1 - u) + v(c, i + 1, j + 1) * u) * w; };
  // the disc: where the metal is half, along a hundred and eighty rays
  let s2 = 0, sm = 0, sr = 0; const raios = []; for (let q = 0; q < 180; q++) { const an = q * Math.PI / 90, c = Math.cos(an), s = Math.sin(an); let R = 0; for (let t = 12; t < 24; t += 0.05) if (bi(3, (100 + c * t) * k, (100 + s * t) * k) >= 127.5) R = t; raios.push(R); sm += R; } sm /= 180; for (const R of raios) s2 += (R - sm) ** 2; sr = Math.sqrt(s2 / 180);
  // the slanting band: its upper edge against the straight line
  let e2 = 0, ne = 0; const alt = Math.hypot(1, 1 / 7) * 6 / Math.hypot(1, 1 / 7); for (let x = 60; x < 200; x += 0.5) { let y0 = 0; for (let t = -9; t < 0; t += 0.05) if (bi(3, x * k, (220 + (x - 128) / 7 + t) * k) < 127.5) y0 = t; e2 += (y0 + alt) ** 2; ne++; } const reta = Math.sqrt(e2 / ne);
  // the little bars and the grain of dust
  let barra = 1e9; for (let x = 40; x < 96; x += 8) for (let y = 300; y < 306; y++) barra = Math.min(barra, v(3, x, y), v(3, x + 1, y)); const po = v(3, 60, 400);
  // the blue: the squares' means round their neighbours', and the thread
  const med = (x0, y0) => { let s = 0; for (let j = 0; j < 8; j++) for (let i = 0; i < 8; i++) s += v(2, x0 + i, y0 + j); return s / 64; }; let d2 = 0, nd = 0; for (let y = 64; y < 440; y += 8) for (let x = 304; x < 384; x += 8) { d2 += (med(x, y) - med(x + 8, y)) ** 2; nd++; } let fio = 0; for (let y = 64; y < 440; y++) fio += v(2, 400, y) - (v(2, 396, y) + v(2, 404, y)) / 2; let meio = 0; for (let y = 64; y < 440; y++) for (let x = 304; x < 384; x++) meio += v(2, x, y); 
  return { raio: sm, redondo: sr, reta, barra, po, quadrado: Math.sqrt(d2 / nd), fio: fio / 376, meio: meio / (376 * 80) };
}
(async () => {
  const b = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader'] }); const c = path.join(RAIZ, 'js/nobre3d.js');
  if (process.env.ANTES) { const v = mede(await placa(b, process.env.ANTES, 3)); console.log('antes   ', JSON.stringify(v, (k, x) => (typeof x === 'number' ? +x.toFixed(3) : x))); }
  const r = await placa(b, c, 3); if (r.nada) { diz(false, 'b0 a figura chega à placa', r.erros.join(' | ')); process.exit(1); } const m = mede(r); console.log('agora   ', JSON.stringify(m, (k, x) => (typeof x === 'number' ? +x.toFixed(3) : x)));
  diz(!r.erros.length && !r.erro, 'b0 a figura chega à placa sem uma palavra de erro', r.erros.slice(0, 2).join(' | '));
  diz(m.redondo < 0.16 && Math.abs(m.raio - 18.2) < 0.25, 'b1 o disco de ouro é redondo, do seu tamanho', 'raio ' + m.raio.toFixed(2) + ' (18,2), a beira foge ' + m.redondo.toFixed(3) + ' de ponto');
  diz(m.reta < 0.15, 'b2 a faixa torta tem a beira direita', 'foge ' + m.reta.toFixed(3) + ' de ponto');
  diz(m.barra > 215, 'b3 a barrinha de dois pontos fica barrinha', 'o menos ouro dela: ' + m.barra + ' de 255');
  diz(m.po > 110 && m.po < 145, 'b4 um grão de pó sozinho fica a meio', String(m.po));
  diz(m.quadrado < 1.1, 'b5 os quadrados do azul derretem', 'de um para o outro, ' + m.quadrado.toFixed(2) + ' de 255');
  diz(m.fio > 12 && Math.abs(m.meio - 110) < 1.2, 'b6 e o fio pintado e a cor ficam', 'o fio sobe ' + m.fio.toFixed(1) + ' (14); a cor ' + m.meio.toFixed(1) + ' (110)');
  diz(r.quadros.length > 1 && Math.max(...r.quadros) === 1, 'b7 uma passada da placa por quadro', r.quadros.join(' '));
  const q = await placa(b, c, 1); diz(!q.nada && q.w === 512 && !q.erros.length, 'b8 no tamanho menor também chega', q.w + '');
  await b.close(); console.log(ruim ? 'FALHOU: ' + ruim : 'TUDO PASSOU'); process.exit(ruim ? 1 : 0);
})().catch(e => { console.log('FALHOU  ' + (e.stack || e)); process.exit(1); });
