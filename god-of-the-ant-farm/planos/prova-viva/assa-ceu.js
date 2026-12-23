// assa-ceu.js: bakes the clear sky of each moment (the air's own light, once and many times scattered) with the prototype's ceu.js, so that the
// page carries it as numbers and no phone has to compile those shaders. Run: VAGAS=4 bash qa/navegador.sh node planos/prova-viva/assa-ceu.js
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
const CEUS = { tempestade: { sol: [34, 2.4], neblina: 1.6 }, torre: { sol: [262, 6.5], neblina: 1.2 }, amanhecer: { sol: [8, 4], neblina: 1.4 } };
(async () => {
  const b = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--use-gl=angle', '--use-angle=swiftshader'] }), pg = await b.newPage(); pg.on('console', m => console.log(m.text().slice(0, 400)));
  await pg.goto('file://' + path.join(__dirname, '../prova-natureza/index.html'));
  const R = await pg.evaluate(CEUS => {
    const r = new THREE.WebGLRenderer(); r.autoClear = false; r.outputColorSpace = THREE.LinearSRGBColorSpace; const A = new X.Ceu(r), f = THREE.DataUtils.fromHalfFloat, h = THREE.DataUtils.toHalfFloat, out = {};
    for (const n in CEUS) { const c = CEUS[n], az = c.sol[0] * Math.PI / 180, el = c.sol[1] * Math.PI / 180; const S = [Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)]; A.u.sol.value.set(...S); A.u.neblina.value = c.neblina; A.u.alt.value = 20; A.faz();
      const px = new Uint16Array(256 * 96 * 4); r.readRenderTargetPixels(A.V, 0, 96, 256, 96, px); const d = new Uint16Array(128 * 96 * 3);
      for (let j = 0; j < 96; j++) for (let i = 0; i < 128; i++) for (let k = 0; k < 3; k++) d[(j * 128 + i) * 3 + k] = h((f(px[(j * 256 + 2 * i) * 4 + k]) + f(px[(j * 256 + 2 * i + 1) * 4 + k])) / 2);
      let s = ''; const u = new Uint8Array(d.buffer); for (let i = 0; i < u.length; i++) s += String.fromCharCode(u[i]);
      const le = (e, a) => { const j = Math.min(95, Math.floor(Math.sqrt(e / (Math.PI / 2)) * 96)), i = Math.floor(((a / (2 * Math.PI) + 5.5) % 1) * 128) % 128; return [0, 1, 2].map(k => f(d[(j * 128 + i) * 3 + k]) * 20); }, media = q => [0, 1, 2].map(k => +(q.reduce((m, p) => m + le(...p)[k], 0) / q.length).toFixed(4));
      out[n] = { sol: S.map(q => +q.toFixed(5)), solAqui: A.solAqui(20).map(q => +(q * 20).toFixed(4)), solAlto: A.solAqui(2500).map(q => +(q * 20).toFixed(4)), alto: media([[1.4, 0], [1, 1], [1, 3], [1, -2]]), baixo: media([[.25, az + .8], [.25, az - .8], [.3, az + 2.5], [.3, az - 2.5]]), d: btoa(s) }; }
    return out; }, CEUS);
  for (const n in R) console.log(n, JSON.stringify(Object.assign({}, R[n], { d: R[n].d.length })));
  fs.writeFileSync(path.join(__dirname, 'ceu-dados.js'), "'use strict';\n// The clear sky of each moment, baked by assa-ceu.js: 128 x 96 half floats (the turn, the height with its lines crowded at the horizon), in base64.\n(window.X = window.X || {}).CEUS = " + JSON.stringify(R, null, 1) + ';\n'); await b.close();
})();
