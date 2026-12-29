// A sombra de contato numa parede lisa vista de lado (js/post3d.js, AOFS; L-2699c): o canto escurece, a parede fica limpa.
//   bash qa/navegador.sh node qa/visual/oclusao.js [PASTA]      (≈ 20 s; PASTA guarda as figuras; ANTES=outro/post3d.js mede também o de antes)
// Um corredor branco e liso, desenhado pelo pós-processamento de verdade: o que não é branco na imagem é a sombra. A meia altura da parede, a mais de um
// metro do chão, do teto e do fundo, nada a tapa: ali a sombra tem de ser nenhuma, em qualquer tamanho de tela.
const fs = require('fs'), path = require('path'); const RAIZ = process.env.RAIZ || path.resolve(__dirname, '../..'), PASTA = process.argv[2] || '';
const pw = require(process.env.PLAYWRIGHT || 'playwright'); let ruim = 0; const diz = (ok, que, mais) => { console.log((ok ? 'PASSOU  ' : 'FALHOU  ') + que + (mais ? '  — ' + mais : '')); if (!ok) ruim++; };
const TELAS = [[1280, 720, 1], [1366, 768, 1], [1279, 719, 1], [844, 390, 1], [1280, 720, 2]]; // (largura, altura, a qualidade da sombra: 1 a metade do tamanho, 2 inteira)
async function mede(b, arquivo, nome) {
  const p = await b.newPage(); const erros = []; p.on('pageerror', e => erros.push(String(e))); p.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  await p.setContent('<canvas id=c></canvas>'); await p.addScriptTag({ path: path.join(RAIZ, 'js/lib/three.min.js') });
  await p.evaluate(() => { window.G = { Medidor: { peca() {} }, S: {}, clamp: (v, a, b) => Math.max(a, Math.min(b, v)), smooth: () => 0 }; }); await p.addScriptTag({ path: arquivo });
  const r = await p.evaluate(telas => {
    const THREE = window.THREE, cv = document.getElementById('c'), ren = new THREE.WebGLRenderer({ canvas: cv, preserveDrawingBuffer: true }), P3 = G.Post3D; ren.setPixelRatio(1);
    let q = { ao: telas[0][2], bloom: 0, rays: 0, vlight: 0 }; const GX = {}; for (const k of ['gxAirMap', 'gxShade', 'gxAirB', 'gxAirK', 'gxCanopy', 'gxGr', 'gxTn']) GX[k] = { value: null };
    const R3 = { renderer: () => ren, Q: () => q, GX, GLSL: { grade: 'vec3 gxTone(vec3 c) { return c; }\nvec3 gxGrade(vec3 c) { return c; }\n' } };
    const W = 4.4, H = 3.4, L = 24, cena = new THREE.Scene(), m = new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.BackSide, toneMapped: false }); const o = new THREE.Mesh(new THREE.BoxGeometry(W, H, L), m); o.position.y = H / 2; cena.add(o);
    const cam = new THREE.PerspectiveCamera(74, 16 / 9, 0.1, 1600); cam.position.set(0, 1.65, L / 2 - 0.45); cam.updateMatrixWorld(); P3.init(THREE, R3); const v = new THREE.Vector3(), saida = [];
    for (const [w, h, ao] of telas) {
      q = { ao, bloom: 0, rays: 0, vlight: 0 }; ren.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); P3.quality(q); const foi = P3.render(cena, cam);
      const gl = ren.getContext(), px = new Uint8Array(4 * w * h); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px);
      // (the place on the screen of a point of the wall; the shade there, in linear light: the screen's colour undone)
      const em = (x, y, z) => { v.set(x, y, z).project(cam); return [(v.x + 1) / 2 * w - 0.5, (v.y + 1) / 2 * h - 0.5]; }, luz = (i, j) => { const c = px[4 * (j * w + i)] / 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
      let min = 1, s = 0, n = 0, listra = 0, nl = 0; const cols = {};
      for (const lado of [-1, 1]) for (let z = cam.position.z - 1.8; z > -L / 2 + 2.5; z -= 0.02) for (let y = 1.4; y <= 2.0; y += 0.1) { const [x, t] = em(lado * W / 2, y, z), i = Math.round(x), j = Math.round(t); if (i < 0 || j < 0 || i >= w || j >= h) continue; const c = luz(i, j); min = Math.min(min, c); s += 1 - c; n++; (cols[i] || (cols[i] = [])).push(c); }
      const ks = Object.keys(cols).map(Number).sort((a, b) => a - b), med = a => a.reduce((x, y) => x + y, 0) / a.length; for (let k = 1; k < ks.length; k++) if (ks[k] - ks[k - 1] === 1) { listra += Math.abs(med(cols[ks[k]]) - med(cols[ks[k - 1]])); nl++; }
      // (the corner: the wall five centimetres over the floor, four metres on; and the floor itself, five from the wall)
      let canto = 0, nc = 0; for (let z = cam.position.z - 3; z > cam.position.z - 6; z -= 0.05) { for (const [X, Y] of [[W / 2, 0.05], [-W / 2, 0.05], [W / 2 - 0.05, 0]]) { const [x, t] = em(X, Y, z), i = Math.round(x), j = Math.round(t); if (i >= 0 && j >= 0 && i < w && j < h) { canto += luz(i, j); nc++; } } }
      saida.push({ w, h, ao, foi, min, media: s / n, listra: listra / nl, canto: canto / nc, fig: cv.toDataURL('image/png') });
    }
    return saida;
  }, TELAS);
  await p.close(); if (PASTA) { fs.mkdirSync(PASTA, { recursive: true }); for (const t of r) fs.writeFileSync(path.join(PASTA, `${nome}-${t.w}x${t.h}-${t.ao}.png`), Buffer.from(t.fig.split(',')[1], 'base64')); } for (const t of r) delete t.fig; return { r, erros };
}
(async () => {
  const b = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader'] }); const linha = t => `${t.w}×${t.h}${t.ao > 1 ? ' inteira' : ''}: o mais escuro ${t.min.toFixed(3)}, listras ${(1000 * t.listra).toFixed(2)} por mil, o canto ${t.canto.toFixed(3)}`;
  if (process.env.ANTES) { const a = await mede(b, process.env.ANTES, 'antes'); for (const t of a.r) console.log('antes   ' + linha(t)); }
  const { r, erros } = await mede(b, path.join(RAIZ, 'js/post3d.js'), 'agora'); await b.close();
  diz(!erros.length && r.every(t => t.foi), 'o0 o corredor passa pelo pós-processamento sem uma palavra de erro', erros.slice(0, 2).join(' | '));
  for (const t of r) diz(t.min > 0.97 && t.listra < 0.001, 'o1 a parede lisa fica lisa', linha(t));
  for (const t of r) diz(t.canto < 0.85 && t.canto > 0.3, 'o2 e o canto escurece', `${t.w}×${t.h}${t.ao > 1 ? ' inteira' : ''}: ${t.canto.toFixed(3)}`);
  console.log(ruim ? 'FALHOU: ' + ruim : 'TUDO PASSOU'); process.exit(ruim ? 1 : 0);
})().catch(e => { console.log('FALHOU  ' + (e.stack || e)); process.exit(1); });
