// relogio: o segundo do relógio dos fogos (js/fx3d.js) em que cada fotografia da abertura foi tirada. Uma chama é só o desenho do seu segundo e da sua
// semente: a sala viva espera com as mesmas línguas que a fotografia apanhou, e é a fotografia que se põe a arder (js/passeio.js, naFoto; L-2319am).
//   bash qa/navegador.sh node arte/capa/relogio.js [grego-dia …]
// Confere o que o js/capa.js diz: os fogos das seis salas, desenhados pelo próprio jogo do olho das fotografias, no quadro do estúdio de cada uma, nos dez de
// antes e nos dez de depois. A semelhança com a figura do capa/larga — do desenho da chama, de 0 a 1, sem o que nela é largo (o clarão), e só onde a parede não
// é clara, que o clarão da noite a come: vê-se na fotografia da outra hora — tem de ser a maior ali, com um quadro de folga, e 0,15 acima da de segundos
// quaisquer: um que não seja o da fotografia não dá as duas coisas. Só desenha os fogos, sem sala nenhuma: um minuto as doze. env: PLAYWRIGHT
'use strict';
const fs = require('fs'), path = require('path'); const JOGO = path.join(__dirname, '..', '..'), SO = process.argv.slice(2), QUADRO = 0.033, VOLTA = 141.1;
const le = f => fs.readFileSync(path.join(JOGO, 'js', f), 'utf8'), figura = n => 'data:image/webp;base64,' + fs.readFileSync(path.join(JOGO, 'capa', 'larga', n + '.webp')).toString('base64');
// the fires of the six halls as the drawing lays them (js/luz3d.js, LEITO; js/fx3d.js, leito), and the eye the photographs were taken from
function salas() {
  const { G, M, THREE } = require(path.join(JOGO, 'qa', 'visual', 'tres-node.js')).load({ extra: [], pacotes: false }); M.pronto('vitrine'); const Pa = G.Passeio, T = G.Space.TILE, out = {};
  for (const b of Pa.sedes()) { const povo = Pa.povo(b); if (out[povo]) continue; const q = Pa.daPorta(b), p = G.Space.planNow(b), y0 = G.Space.plinth(b).y0, cam = new THREE.PerspectiveCamera(q.f, 16 / 9, 0.08, 500); cam.position.set(...q.e); cam.lookAt(...q.a); cam.updateMatrixWorld(true);
    const fogos = p.items.filter(i => G.Luz3D.LEITO[i.kind]).map(i => { const L = G.Luz3D.LEITO[i.kind], r = L.r ? L.r * Math.min(i.w, i.d) : 0, at = [b.x * T + i.x, y0 + ((p.levels.find(l => l.lv === i.lv) || {}).y || 0) + (i.y || 0) + i.h * L.y, b.y * T + i.z], v = new THREE.Vector3(at[0], at[1] + 0.3, at[2]).project(cam);
      return { at, lt: { r, w: r ? r * 2 : L.w * i.w, d: r ? r * 2 : L.d * i.d, ry: i.ry || 0, alto: L.alto }, semente: +i.id || 1, x: (v.x + 1) / 2, y: (1 - v.y) / 2, longe: Math.hypot(...at.map((x, k) => x - q.e[k])), largo: !L.r || L.r * Math.min(i.w, i.d) > 0.5 }; }).filter(g => g.x > 0 && g.x < 1 && g.y > 0 && g.y < 1 && g.longe < 12);
    out[povo] = { e: q.e, a: q.a, f: q.f, fogos }; }
  return { povos: out, capa: G.CAPA };
}
(async () => {
  const { povos, capa } = salas(), NOMES = Object.keys(povos).flatMap(p => [p + '-dia', p + '-noite']).filter(n => !SO.length || SO.includes(n)); if (NOMES.length !== (SO.length || 12)) { console.log('uso: relogio.js [grego-dia grego-noite …]'); process.exit(1); }
  const { chromium } = require(process.env.PLAYWRIGHT || 'playwright'), nav = await chromium.launch({ args: ['--enable-unsafe-swiftshader'] }), page = await nav.newPage({ viewport: { width: 860, height: 740 } }); let mau = 0; page.on('pageerror', e => { mau++; console.log('ERRO ' + e.message); });
  const grade = (/const GXGRADE = `uniform vec4 gxGr; uniform vec4 gxTn;([\s\S]*?)`;/.exec(le('ceu3d.js')) || [])[1]; await page.setContent('<body style="margin:0;background:#000"></body>'); for (const f of ['lib/three.min.js', 'util.js']) await page.addScriptTag({ path: path.join(JOGO, 'js', f) });
  await page.evaluate(() => { G.worldHooks = G.worldHooks || []; G.S = { time: 0.9 }; G.W = {}; G.Fila = { pede: (k, o) => { let n = 0; while (!o.passo(60) && n++ < 9999); } }; G.Medidor = { peca() { } }; }); await page.addScriptTag({ content: le('fogo3d.js') });
  await page.evaluate(grade => {
    const TW = 104, TH = 120, W = TW * 8, H = TH * 6, v = x => ({ value: x }), ren = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); ren.setSize(W, H); document.body.appendChild(ren.domElement); ren.autoClear = false; ren.toneMapping = THREE.NeutralToneMapping;
    THREE.ShaderChunk.tonemapping_pars_fragment += '\nconst vec4 gxGr = vec4(0.0, 0.09, 0.25, 1.0); const vec4 gxTn = vec4(0.5, 0.0, 0.0, 0.0);\n' + grade + '\n'; THREE.ShaderChunk.tonemapping_fragment = '#if defined( TONE_MAPPING )\n gl_FragColor.rgb = gxGrade( gxTone( gl_FragColor.rgb * toneMappingExposure ) );\n#endif\n';
    const cena = new THREE.Scene(), cam = new THREE.PerspectiveCamera(74, 16 / 9, 0.08, 500), U = { time: v(0) }, R3 = { U, Q: () => ({ lights: 3 }), camera: () => cam, renderer: () => ren, scene: () => cena }, Fg = G.Fogo3D, gl = ren.getContext(); G.Realm = R3;
    Fg.init(THREE, R3, { uFogN: v(100), uFogF: v(500), uFogC: v(new THREE.Color(0, 0, 0)), uDireto: v(0), gxGr: v(new THREE.Vector4(0, 0.09, 0.25, 1)), gxTn: v(new THREE.Vector4(0.5, 0, 0, 0)) });
    // (what is broad taken off: of a flame, its drawing)
    const passa = (o, w, h, r) => { const S = new Float64Array((w + 1) * (h + 1)); for (let y = 0; y < h; y++) { let l = 0; for (let x = 0; x < w; x++) { l += o[y * w + x]; S[(y + 1) * (w + 1) + x + 1] = S[y * (w + 1) + x + 1] + l; } } return o.map((a, i) => { const x = i % w, y = (i - x) / w, x0 = Math.max(0, x - r), x1 = Math.min(w, x + r + 1), y0 = Math.max(0, y - r) * (w + 1), y1 = Math.min(h, y + r + 1) * (w + 1); return a - (S[y1 + x1] - S[y0 + x1] - S[y1 + x0] + S[y0 + x0]) / ((x1 - x0) * (y1 - y0) / (w + 1)); }); };
    const cor = (d, n) => { const o = new Float32Array(n); for (let i = 0; i < n; i++) o[i] = (d[i * 4] + d[i * 4 + 1] - d[i * 4 + 2]) / 2; return o; };
    // (as many instants as a canvas holds, each a fire alone over the dark)
    const w = TW, h = TH, nx = 8, pinta = (g, ts) => { const r = []; for (let k = 0; k < ts.length; k += 48) { const P = ts.slice(k, k + 48); for (let q = 0; q < 2; q++) { Fg.comeca(); Fg.poe(...g.at, g.lt, g.semente, Math.min(1, Math.max(0.38, 1.15 - g.longe / 34))); Fg.fecha(1); } ren.setScissorTest(true); P.forEach((t, i) => { const x = i % nx * w, y = Math.floor(i / nx) * h; ren.setViewport(x, y, w, h); ren.setScissor(x, y, w, h); U.time.value = t; ren.clear(); ren.render(cena, cam); });
      const b = new Uint8Array(W * H * 4); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, b); P.forEach((t, i) => { const d = new Uint8Array(w * h * 4); for (let y = 0; y < h; y++) d.set(b.subarray(((Math.floor(i / nx) * h + h - 1 - y) * W + i % nx * w) * 4, ((Math.floor(i / nx) * h + h - 1 - y) * W + i % nx * w + w) * 4), y * w * 4); r.push(passa(cor(d, w * h), w, h, 9)); }); } return r; };
    // (alike by how much, over the points a flame ever takes: M; dx, dy: the photograph a point or two off the reckoned place)
    const igual = (o, f, M, dx, dy) => { let n = 0, sa = 0, sb = 0, aa = 0, bb = 0, ab = 0; for (let y = Math.max(0, -dy); y < Math.min(h, h - dy); y++) for (let x = Math.max(0, -dx); x < Math.min(w, w - dx); x++) { const p = y * w + x; if (!M[p]) continue; const a = o[p], b = f[p + dy * w + dx]; n++; sa += a; sb += b; aa += a * a; bb += b * b; ab += a * b; } return (ab - sa * sb / n) / Math.sqrt((aa - sa * sa / n) * (bb - sb * sb / n) || 1); };
    window.abreFoto = async (o, url, outra) => { const im = new Image(), ou = new Image(); im.src = url; ou.src = outra; await im.decode(); await ou.decode(); cam.position.set(...o.e); cam.fov = o.f; cam.lookAt(...o.a);
      window.L = o.fogos.map(g => { const lar = im.width * (g.largo ? 0.217 : 0.1085), alt = lar * TH / TW, x0 = g.x * im.width - lar / 2, y0 = g.y * im.height - alt * (g.largo ? 0.6 : 0.62), mira = () => { cam.setViewOffset(im.width, im.height, x0, y0, lar, alt); cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); }; mira();
        const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingQuality = 'high'; const le = im => { x.drawImage(im, x0, y0, lar, alt, 0, 0, w, h); return x.getImageData(0, 0, w, h).data; }, f = passa(cor(le(im), w * h), w, h, 9), B = le(ou);
        const m = new Float32Array(w * h); for (const s of pinta(g, Array.from({ length: 48 }, (_, i) => 3.7 + i * 2.91))) s.forEach((a, i) => { m[i] += Math.abs(a); }); const t = Math.max(...m) * 0.12, M = m.map((a, i) => a > t && B[i * 4] + B[i * 4 + 1] < 300 ? 1 : 0);
        return ts => { mira(); return pinta(g, ts).map(s => { let k = -1; for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) k = Math.max(k, igual(s, f, M, dx, dy)); return k; }); }; }); };
    window.nota = ts => { const N = L.map(f => f(ts)); return ts.map((t, i) => [N.reduce((a, q) => a + q[i], 0) / N.length, N.map(q => +q[i].toFixed(2))]); };
  }, grade);
  for (const nome of NOMES) {
    const [p, h] = nome.split('-'), t = (capa.povos[p].chama || {})[h]; if (!(t >= 0)) { mau++; console.log(`FALHOU ${nome}: o js/capa.js não diz o segundo dos seus fogos`); continue; }
    await page.evaluate(a => abreFoto(...a), [povos[p], figura(nome), figura(`${p}-${h === 'dia' ? 'noite' : 'dia'}`)]);
    const [N, O] = await page.evaluate(([t, q, V]) => [nota(Array.from({ length: 21 }, (_, i) => Math.max(0, t + (i - 10) * q))), nota(Array.from({ length: 48 }, (_, i) => (i + 0.37) * V / 48))], [t, QUADRO, VOLTA]);
    const md = O.reduce((a, q) => a + q[0], 0) / O.length, k = N.reduce((a, q, i) => q[0] > N[a][0] ? i : a, 0) - 10, certo = Math.abs(k) < 2 && N[10][0] > md + 0.15; if (!certo) mau++;
    console.log(`${certo ? 'certo ' : 'FALHOU'} ${nome}: aos ${t.toFixed(3)} s, a semelhança dos fogos ${N[10][0].toFixed(2)} (${N[10][1].join(', ')}); ${k ? `a maior ali, ${N[k + 10][0].toFixed(2)}, a ${k} quadros` : 'a maior ali'}; a de segundos quaisquer, ${md.toFixed(2)}`); }
  await nav.close(); console.log(mau ? `FALHOU: ${mau}` : 'PASSOU'); process.exit(mau ? 1 : 0);
})().catch(e => { console.log('FALHOU: ' + (e.stack || e.message)); process.exit(1); });
