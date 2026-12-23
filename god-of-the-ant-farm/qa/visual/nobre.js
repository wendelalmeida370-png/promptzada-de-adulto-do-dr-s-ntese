// nobre: a arte nobre dos salões do poder (js/nobre3d.js, planos/vitrine.md §3 e §4; D-1190 a D-1199) — em Node, em segundos, sem
// placa de vídeo: os pacotes que existem (js/nobre-<povo>.js) lidos e dentro do orçamento do contrato, os remendos do sombreador no
// lugar, os lados das figuras por qualidade, o reflexo parado, as figuras uma por quadro e devolvidas, e o pacote que não vem.
//   n1 os pacotes: o peso, os triângulos, os níveis, os índices, as normais, o lado das faces, as figuras (só WebP e JPEG, potência de 2,
//      do tamanho dito), as faixas, os ladrilhos e os murais com o seu jogo de figuras
//   n2 o sombreador: cada remendo acha o seu lugar (e o que não acha é dito e contado), nada escondido depois de um comentário ou de uma
//      diretiva, as leituras da luz da sala no programa
//   n3 os lados por qualidade · n4 o reflexo parado: a média 1, as janelas do dia no alto, o fogo da noite embaixo
//   n5 as figuras: um passo da placa por quadro, abertas aos pedaços, pronto só com tudo, a qualidade que muda, a memória devolvida em um
//      minuto de quadros (a página escondida não conta), devolvida também a quem sai do corpo, a volta
//   n6 o pacote que não vem: dito uma vez, contado, o salão de antes fica, tentado de novo depois — e cada um dos seus outros arquivos
//   n7 a sonda: a caixa pela sala, uma face por quadro, a luz da cena a mesma, o corte do olho de volta, refeita quando a hora muda e
//      quando o olho passa a outro salão do mesmo prédio
//   n8 o que o povo tem: o ouro, o bronze e o ferro pelas portas do mundo, num mundo pronto e em povos postos à mão
//   [ONLY=n1,n2] [PACOTES=arquivo.js,…] node qa/visual/nobre.js
const fs = require('fs'), path = require('path');
const { G, THREE } = require('./tres-node.js').load({});
const N = G.Nobre3D; const JS = path.join(__dirname, '..', '..', 'js'); const fails = [];
const ok = (name, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | nobre ${name} | ${info}`); if (!c) fails.push(name); };
const ONLY = process.env.ONLY ? process.env.ONLY.split(',') : null; const on = k => !ONLY || ONLY.includes(k);
const err0 = console.error; const mudo = fn => { const out = []; console.error = (...a) => out.push(a.join(' ')); try { fn(); } finally { console.error = err0; } return out; };
G.Ceu3D.toon(THREE); N.init(THREE, G.Realm);

// (a small pack of the proof's own, in the contract's format: a box of a metre, its two levels — so the reader is proved with no people's pack)
const b64 = a => Buffer.from(a.buffer, a.byteOffset, a.byteLength).toString('base64');
function caixote() { const p = [], n = [], t = [], i = []; const F = [[[1, 0, 0], [0, 0, -1], [0, 1, 0]], [[-1, 0, 0], [0, 0, 1], [0, 1, 0]], [[0, 1, 0], [1, 0, 0], [0, 0, -1]], [[0, -1, 0], [1, 0, 0], [0, 0, 1]], [[0, 0, 1], [1, 0, 0], [0, 1, 0]], [[0, 0, -1], [-1, 0, 0], [0, 1, 0]]];
  F.forEach(([m, u, v], f) => { for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { for (let k = 0; k < 3; k++) p.push(Math.round((m[k] + a * u[k] + b * v[k] + 1) / 2 * 65535)); n.push(...(m[2] < 0 ? [127, 127] : [m[0] * 127, m[1] * 127])); t.push((a + 1) / 2 * 65535, (b + 1) / 2 * 65535); } const o = f * 4; i.push(o, o + 1, o + 2, o, o + 2, o + 3); });
  return { p: b64(Uint16Array.from(p)), n: b64(Int8Array.from(n)), t: b64(Uint16Array.from(t)), i: b64(Uint16Array.from(i)) }; }
const PNG1 = 'data:image/webp;base64,UklGRhoAAABXRUJQVlA4TA0AAAAvAAAAEAcQERGIiP4HAA==';
const DADOS = () => ({ v: 1, tex: { pedra: { w: 1024, h: 512, a: PNG1, n: PNG1, o: PNG1 }, trono: { w: 2048, h: 2048, heroi: 1, a: PNG1, n: PNG1, o: PNG1 } }, modelos: { caixote: { set: 'pedra', box: [-0.5, 0, -0.5, 0.5, 1, 0.5], lod: [caixote()] } }, trims: { friso: { set: 'pedra', v: [0, 0.5], h: 0.4, len: 2 } } });

// the size said by the picture itself: WebP (VP8, VP8L, VP8X) or JPEG — the relief in either: side by side, enlarged, a good WebP is not told from the JPEG and weighs a third (T-2418)
function lado(uri) { const m = /^data:image\/(webp|jpeg);base64,/.exec(uri); if (!m) return null; const b = Buffer.from(uri.slice(m[0].length), 'base64');
  if (m[1] === 'webp') { if (b.toString('latin1', 0, 4) !== 'RIFF' || b.toString('latin1', 8, 12) !== 'WEBP') return null; const k = b.toString('latin1', 12, 16);
    if (k === 'VP8 ') return [b.readUInt16LE(26) & 0x3fff, b.readUInt16LE(28) & 0x3fff]; if (k === 'VP8L') { const v = b.readUInt32LE(21); return [(v & 0x3fff) + 1, ((v >>> 14) & 0x3fff) + 1]; } if (k === 'VP8X') return [b.readUIntLE(24, 3) + 1, b.readUIntLE(27, 3) + 1]; return null; }
  if (b[0] !== 0xff || b[1] !== 0xd8) return null; let o = 2; while (o < b.length - 9) { if (b[o] !== 0xff) return null; const c = b[o + 1]; if (c >= 0xc0 && c <= 0xcf && c !== 0xc4 && c !== 0xc8 && c !== 0xcc) return [b.readUInt16BE(o + 7), b.readUInt16BE(o + 5)]; o += 2 + b.readUInt16BE(o + 2); } return null; }
const TETO = nome => (/trono/.test(nome) ? 20000 : /colun|pilar/.test(nome) ? 9000 : /estatua|deusa|leao|touro|colosso|quimera|esfinge/.test(nome) ? 12000 : 6000);
// (a level of a shape, read as the game reads it: what is wrong with it)
function forma(povo, nome, k) { const bad = []; const g = N.geo(povo, nome, k); if (!g) return { bad: ['não se lê'], tri: 0 }; const p = g.attributes.position.array, n = g.attributes.normal.array, u = g.attributes.uv.array, I = g.index.array; const nv = p.length / 3;
  if (n.length !== p.length || u.length !== nv * 2) bad.push(`os vértices não batem: ${nv} pontos, ${n.length / 3} normais, ${u.length / 2} uv`); if (I.length % 3) bad.push('um triângulo pela metade'); let mx = 0; for (const q of I) if (q > mx) mx = q; if (mx >= nv) { bad.push(`índice ${mx} de ${nv} pontos`); return { bad, tri: I.length / 3 }; }
  let ruins = 0; for (let q = 0; q < n.length; q += 3) if (Math.abs(Math.hypot(n[q], n[q + 1], n[q + 2]) - 1) > 0.02) ruins++; if (ruins) bad.push(`${ruins} normais fora do tamanho 1`);
  let de = 0, m = 0; for (let t = 0; t < I.length; t += 3) { const [A, B, C] = [I[t] * 3, I[t + 1] * 3, I[t + 2] * 3]; const a = [0, 1, 2].map(q => p[B + q] - p[A + q]), b = [0, 1, 2].map(q => p[C + q] - p[A + q]); const c = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; const ar = Math.hypot(...c); m += ar; if (c[0] * (n[A] + n[B] + n[C]) + c[1] * (n[A + 1] + n[B + 1] + n[C + 1]) + c[2] * (n[A + 2] + n[B + 2] + n[C + 2]) > 0) de += ar; }
  if (m > 0 && de / m < 0.97) bad.push(`só ${(de / m * 100).toFixed(0)} % da pele virada para fora`); for (const q of p) if (!Number.isFinite(q)) { bad.push('um ponto sem número'); break; } return { bad, tri: I.length / 3 }; }

if (on('n1')) {
  N.receive('caixote', DADOS()); const q = forma('caixote', 'caixote', 0); ok('n1 a leitura', !q.bad.length && q.tri === 12 && N.geo('caixote', 'caixote', 0) === N.geo('caixote', 'caixote', 3) && N.trim('caixote', 'friso').h === 0.4, `o caixote da prova: ${q.tri} triângulos${q.bad.length ? ' — ' + q.bad.join('; ') : ', as normais e as faces para fora'}`); N.devolve('caixote');
  const arqs = process.env.PACOTES ? process.env.PACOTES.split(',') : fs.readdirSync(JS).filter(f => /^nobre-.+\.js$/.test(f)).map(f => path.join(JS, f)); const vistos = new Map(); const rec = N.receive;
  // (each file read by itself, its more files by the disk: the script tags are the browser's — answered at once, or the queue of the
  // files waited for ever and n5 with it: T-2447)
  const scr = G.Movel3D.script; G.Movel3D.script = (f, done) => done(true); const mais = new Set(); let atual = null; N.receive = (povo, d) => { const V = vistos.get(povo) || vistos.set(povo, { kb: 0, arqs: [] }).get(povo); V.kb += atual.kb; V.arqs.push(atual.nome); for (const f of d.mais || []) mais.add(f); rec(povo, d); };
  for (const f of arqs) { atual = { nome: path.basename(f), kb: fs.statSync(f).size / 1024 }; (0, eval)(fs.readFileSync(f, 'utf8')); if (atual.kb > 8 * 1024) ok(`n1 ${atual.nome}`, false, `${(atual.kb / 1024).toFixed(1)} MB num arquivo (o teto é 8)`); } N.receive = rec; G.Movel3D.script = scr;
  for (const f of mais) if (!arqs.some(a => path.basename(a) === f)) ok('n1 mais', false, `o pacote promete ${f}, que não existe`);
  for (const [povo, V] of vistos) { const P = N.pack(povo), bad = []; let tris = 0, figs = 0; if (V.kb > 14 * 1024) bad.push(`${(V.kb / 1024).toFixed(1)} MB no povo (o teto é 14)`);
    for (const s in P.tex) { const D = P.tex[s]; const p2 = v => v >= 4 && v <= 2048 && (v & (v - 1)) === 0; if (!p2(D.w) || !p2(D.h)) bad.push(`${s}: ${D.w}×${D.h} não é potência de 2 até 2048`); if (!D.a || !D.n || !D.o) bad.push(`${s}: falta uma das três figuras`);
      for (const k of ['a', 'n', 'o']) if (D[k]) { figs++; const l = lado(D[k]); if (!l) bad.push(`${s}.${k}: não é WebP nem JPEG (${D[k].slice(0, 24)})`); else if (l[0] !== D.w || l[1] !== D.h) bad.push(`${s}.${k}: ${l.join('×')}, dito ${D.w}×${D.h}`); } }
    for (const m in P.modelos) { const M = P.modelos[m]; if (!P.tex[M.set]) bad.push(`${m}: o jogo de figuras «${M.set}» não existe`); const L = M.lod.map((_, k) => { const r = forma(povo, m, k); for (const b of r.bad) bad.push(`${m} nível ${k}: ${b}`); return r.tri; }); tris += L[0]; if (L[0] > TETO(m)) bad.push(`${m}: ${L[0]} triângulos (o teto é ${TETO(m)})`); if (L[0] > 400 && L.length < 2) bad.push(`${m}: sem o nível de longe`); if (L.length > 1 && L[1] > 0.3 * L[0] + 60) bad.push(`${m}: o nível de longe com ${L[1]} de ${L[0]}`); }
    for (const [k, um] of [['trims', q => q.v && q.v[1] > q.v[0] && q.h > 0 && q.len > 0], ['tiles', q => q.m && q.m[0] > 0 && q.m[1] > 0], ['murais', q => q.uv && q.uv[2] > q.uv[0] && q.uv[3] > q.uv[1] && q.m && q.m[0] > 0]]) for (const x in P[k]) { const q = P[k][x]; if (!P.tex[q.set]) bad.push(`${k}.${x}: o jogo «${q.set}» não existe`); if (!um(q)) bad.push(`${k}.${x}: sem as suas medidas`); }
    ok(`n1 ${povo}`, !bad.length, `${V.arqs.length} arquivo(s), ${(V.kb / 1024).toFixed(1)} MB, ${figs} figuras, ${Object.keys(P.modelos).length} modelos com ${tris} triângulos${bad.length ? ' — ' + bad.slice(0, 6).join('; ') + (bad.length > 6 ? ` (+${bad.length - 6})` : '') : ''}`); }
  if (!vistos.size) console.log('       | nobre n1 | nenhum pacote de povo em js/ ainda');
}
const programa = () => ({ vertexShader: THREE.ShaderLib.standard.vertexShader, fragmentShader: THREE.ShaderLib.standard.fragmentShader });
if (on('n2')) {
  const bad = []; let luz = 0;
  for (const corte of ['', 'olho', 'trama']) { const sh = programa(); const e = mudo(() => { const n = N.remenda(sh, corte); if (n) bad.push(`${corte || 'sem corte'}: ${n} sem lugar`); }); if (e.length) bad.push(e[0]); const f = sh.fragmentShader;
    const inc = s => s.replace(/^[ \t]*#include +<([\w\d./]+)>/gm, (m, k) => { if (THREE.ShaderChunk[k] === undefined) { bad.push('pedaço que não existe: ' + k); return ''; } return inc(THREE.ShaderChunk[k]); });
    for (const [q, t] of [['v', sh.vertexShader], ['f', f]]) { t.split('\n').forEach(l => { if (/#(endif|else)[ \t]+(?!\/\/)[^\s\\]/.test(l) || /#ifn?def[ \t]+\w+[ \t]+(?!\/\/)[^\s\\]/.test(l) || /\/\/.*\b(float|vec[234]|int|bool)\s+\w+\s*(=|;)/.test(l) || /\S.*[ \t]#(if|ifdef|ifndef|endif|else|elif|include)\b/.test(l.replace(/\/\/.*/, ''))) bad.push('escondido: ' + l.trim().slice(0, 80)); });
      const w = inc(t).replace(/\/\/.*|\/\*[\s\S]*?\*\//g, ''); const ab = s => w.split(s).length - 1; if (ab('(') !== ab(')')) bad.push(`${corte}${q}: parênteses ${ab('(')} e ${ab(')')}`); if ((w.match(/#if/g) || []).length !== ab('#endif')) bad.push(`${corte}${q}: #if sem #endif`); }
    const w = inc(f); luz += [/gxVolAt\( gxWP/, /gxLampK\( gxLamp/, /textureCubeUV\( nbS/, /textureCubeUV\( nbA/, /BRDF_GGX\( nbD/, /multiScattering \* radiance/, /smoothstep\( -0\.06, 0\.4, nbNl \)/, /irradiance \* nbVe\( dotNL/, /nbVe\( nbNV/, /nbSol\( directionalShadowMap/].filter(r => r.test(w)).length;
    if (corte === 'olho' && !/M3EYE/.test(f)) bad.push('o corte do olho não está no programa'); if (corte === 'trama' && !/M3FADE/.test(f)) bad.push('a trama não está no programa'); if (/iblIrradiance \+= (?!getIBLIrradiance)/.test(w)) bad.push('o reflexo acende a parte difusa'); }
  ok('n2 os remendos', !bad.length && luz === 30, `${N.remendos('olho').length} remendos nos três cortes; as leituras da luz ${luz} de 30${bad.length ? ' — ' + bad.slice(0, 4).join('; ') : ''}`);
  const antes = (G.modErr || {}).Nobre || 0; const sh = programa(); sh.fragmentShader = sh.fragmentShader.replace('#include <aomap_fragment>', ''); let n = 0; const dito = mudo(() => { n = N.remenda(sh, ''); }); const conta = ((G.modErr || {}).Nobre || 0) - antes; if (G.modErr) delete G.modErr.Nobre;
  ok('n2 o que não acha lugar é dito', n === 1 && conta === 1 && dito.length === 1, `um pedaço tirado do three.js: ${n} sem lugar, ${conta} contado, «${(dito[0] || '').slice(0, 70)}»`);
}
if (on('n3')) {
  const D = { w: 2048, h: 1024 }, H = { w: 2048, h: 2048, heroi: 1 }, P = { w: 256, h: 512 }; const g = [1, 2, 3].map(n => [N.lado(D, n), N.lado(H, n), N.lado(P, n)].join('/'));
  ok('n3 os lados', g.join(' ') === '512/1024/512 1024/2048/512 2048/2048/512', `a comum/a de herói/a pequena: Média ${g[0]}, Alta ${g[1]}, Ultra ${g[2]}`);
}
if (on('n4')) {
  const n = 32, F = N.parado(n); let w = 0; const m = [0, 0, 0]; let min = 1e9, alto = [0, 0], baixo = [0, 0], fin = true; const at = [(s, t) => -t, (s, t) => -t, () => 1, () => -1, (s, t) => -t, (s, t) => -t];
  F.forEach((a, k) => { for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const s = 2 * (i + 0.5) / n - 1, t = 2 * (j + 0.5) / n - 1, l = Math.hypot(1, s, t), da = 1 / (l * l * l), y = at[k](s, t) / l; const o = (j * n + i) * 4; w += da; for (let q = 0; q < 3; q++) { const v = a[o + q]; if (!Number.isFinite(v)) fin = false; m[q] += v * da; min = Math.min(min, v); } const c = y > 0.25 ? alto : baixo; if (c) { c[0] = Math.max(c[0], a[o]); c[1] = Math.max(c[1], a[o + 1]); } } });
  const M = m.map(v => v / w); ok('n4 o reflexo parado', fin && M.every(v => Math.abs(v - 1) < 1e-3) && min > 0 && alto[0] > 4 && alto[0] > baixo[0] * 1.5 && baixo[1] > alto[1] * 1.5, `a média ${M.map(v => v.toFixed(3)).join(' ')}, o mais escuro ${min.toFixed(2)}; de dia o mais claro no alto ${alto[0].toFixed(1)} (embaixo ${baixo[0].toFixed(1)}), de noite embaixo ${baixo[1].toFixed(1)} (no alto ${alto[1].toFixed(1)})`);
}
// (a card of the proof's own: it counts what is put on it and what is given back, and the browser's clock is ours)
function placa(nivel) {
  const C = { sobe: 0, passes: 0, vivos: new Set(), faces: [], luzes: [], t: 1e6, nivel }; const T3 = Object.assign({}, THREE);
  T3.WebGLRenderTarget = class extends THREE.WebGLRenderTarget { constructor(...a) { super(...a); C.vivos.add(this); this.addEventListener('dispose', () => C.vivos.delete(this)); } };
  T3.PMREMGenerator = class { fromCubemap(c, alvo) { C.pmrem = (C.pmrem || 0) + 1; return alvo || new T3.WebGLRenderTarget(384, 512); } dispose() { } };
  let rt = null, fc = 0; const scene = new THREE.Scene(); const sol = new THREE.DirectionalLight(), lua = new THREE.PointLight(), ret = new THREE.DirectionalLight(); ret.layers.set(30); scene.add(sol, lua, ret); const camera = new THREE.PerspectiveCamera();
  const ren = { domElement: new EventTarget(), shadowMap: { autoUpdate: true, needsUpdate: true }, autoClear: true, info: { render: { calls: 7 } }, coordinateSystem: THREE.WebGLCoordinateSystem, extensions: { has: () => false }, compile() { C.fez = (C.fez || 0) + 1; }, compileAsync() { }, clear() { }, getRenderTarget: () => rt, setRenderTarget(r, f) { rt = r; fc = f || 0; }, initTexture() { C.sobe++; }, render(s, cam) { C.passes++; C.sombra = ren.shadowMap.autoUpdate || ren.shadowMap.needsUpdate; if (s === scene) { C.faces.push(fc); C.olho = G.Build3D.eyeGLSL().u.uEyeN.value; C.luzes.push(s.children.filter(l => l.isLight && l.layers.test(cam.layers)).length); C.auto = s.matrixWorldAutoUpdate; } } };
  const R3 = Object.assign(Object.create(G.Realm), { renderer: () => ren, scene: () => scene, camera: () => camera, Q: () => ({ nobre: C.nivel, aniso: 4 }), skyMesh: null }); return Object.assign(C, { T3, R3, ren, scene, camera });
}
const espera = () => new Promise(r => setImmediate(r));
(async () => {
  const p0 = performance.now.bind(performance); const G3 = G.Movel3D.script;
  if (on('n5') || on('n7')) {
    const C = placa(2); let fechadas = 0, abertas = 0; global.createImageBitmap = async (b, o) => { abertas++; if (o.imageOrientation !== 'flipY' || o.colorSpaceConversion !== 'none' || o.premultiplyAlpha !== 'none') throw new Error('opções'); return { width: o.resizeWidth, height: o.resizeHeight, close() { fechadas++; } }; };
    Object.defineProperty(global.performance, 'now', { value: () => C.t, configurable: true, writable: true }); N.init(C.T3, C.R3); N.FEITOS.push('caixote'); G.Movel3D.script = (f, done) => { N.receive('caixote', DADOS()); done(true); };
    const passa = ms => { for (let k = 0; k < ms; k += 400) { C.t += 400; N.frame(); } }; // (frames drawn, 400 ms each)
    let maior = 0, quadros = 0, cedo = false; const g0 = N.gen('caixote'); for (; quadros < 60; quadros++) { const s0 = C.sobe, p1 = C.passes; const w = N.want('caixote'); if (w) break; if (C.sobe < 6 && w) cedo = true; N.frame(); maior = Math.max(maior, (C.sobe - s0) + (C.passes - p1 ? 1 : 0)); C.t += 16; await espera(); }
    const T = N.tex('caixote', 'trono'), T2 = N.tex('caixote', 'pedra'); const g1 = N.gen('caixote');
    if (on('n5')) {
      ok('n5 uma por quadro', N.ready('caixote') && !cedo && C.sobe === 6 && maior === 1 && fechadas === 6 && T.w === 2048 && T2.w === 1024 && T2.h === 512 && g1 !== g0 && !C.sombra, `pronto em ${quadros} quadros, ${C.sobe} figuras, no máximo ${maior} passo da placa num quadro; o herói a ${T.w}, a pedra a ${T2.w}×${T2.h}; ${(N.pesa() / 1048576).toFixed(0)} MB; ${fechadas} de ${abertas} abertas fechadas`);
      const m = N.mat('caixote', 'pedra', { corte: 'trama' }); const outra = N.mat('caixote', 'pedra', { corte: 'trama', precioso: 'bronze', cor: 0x112233, brilho: 2 }); ok('n5 o material', !!m && m === N.mat('caixote', 'pedra', { corte: 'trama' }) && outra !== m && m.map === T2.a && m.defines.M3FADE === '' && !m.envMap && m.customProgramCacheKey() === outra.customProgramCacheKey(), 'o mesmo pedido, o mesmo material; o precioso, a cor e o brilho num programa só');
      // (a quality on: the old pictures stay until the new are in, then go)
      const v0 = C.vivos.size; C.nivel = 3; N.quality(); const saiu = N.want('caixote'); let k = 0; for (; k < 60 && !N.want('caixote'); k++) { N.frame(); C.t += 16; await espera(); } const juntas = C.vivos.size; C.t += 6000; N.want('caixote'); N.frame(); ok('n5 a qualidade que muda', !saiu && k < 60 && N.tex('caixote', 'pedra').w === 1024 && juntas > v0 && C.vivos.size <= v0 + 3, `as de antes até as novas (${juntas} imagens na placa), depois só as novas (${C.vivos.size})`);
      N.want('caixote'); C.t += 70000; N.frame(); const escondida = N.ready('caixote') && N.pesa() > 0; passa(59000); const ainda = N.pesa(); passa(2000); const vazio = N.pesa(), resta = [...C.vivos].filter(r => r.width >= 512 && r.height >= 512 && r.width !== 384).length; let v = 0; for (; v < 60 && !N.want('caixote'); v++) { N.frame(); C.t += 16; await espera(); }
      ok('n5 a memória devolvida', escondida && ainda > 0 && vazio === 0 && resta === 0 && v > 0 && v < 60 && N.pesa() === ainda, `a página escondida por 70 s com o salão aberto não o larga; sem salão aberto, aos 59 s de quadros ${(ainda / 1048576).toFixed(0)} MB, aos 61 s ${vazio}; pedida de novo, pronta em ${v} quadros`);
      // (the body left: no frame comes any more, the browser's clock gives it back — and not if a body is lived again before)
      const sT = global.setTimeout, cT = global.clearTimeout; let tim = null, ms = 0; global.setTimeout = (fn, t) => { tim = fn; ms = t; return 7; }; global.clearTimeout = k => { if (k === 7) tim = null; }; N.sai(); const pedida = !!tim && ms === N.SOLTA; N.frame(); const volta = tim === null && N.ready('caixote'); N.sai(); if (tim) tim(); global.setTimeout = sT; global.clearTimeout = cT; const grandes = [...C.vivos].filter(r => r.width >= 512 && r.height >= 512).length; const saiu2 = N.pesa(); let v2 = 0; for (; v2 < 60 && !N.want('caixote'); v2++) { N.frame(); C.t += 16; await espera(); }
      ok('n5 quem sai do corpo', pedida && volta && saiu2 === 0 && grandes === 0 && v2 > 0 && v2 < 60 && /Nobre3D\.sai\(\)/.test(String(G.Realm.stop)), `o 3D deixado: devolvida pelo relógio do navegador em ${ms / 1000} s (${saiu2} MB, ${grandes} imagens grandes), não antes, nem se volta ao corpo; de volta, pronta em ${v2} quadros`);
      // (the card taken from the page and given back: what was drawn on it is empty — all of it asked for again, the halls told; L-2582)
      const g2 = N.gen('caixote'), cheio = N.pesa(); C.ren.domElement.dispatchEvent(new Event('webglcontextrestored')); const oco = N.pesa(), ja = N.ready('caixote'); let v3 = 0; for (; v3 < 60 && !N.want('caixote'); v3++) { N.frame(); C.t += 16; await espera(); }
      ok('n5 a placa que volta', cheio > 0 && oco === 0 && !ja && v3 > 0 && v3 < 60 && N.pesa() === cheio && N.gen('caixote') !== g2, `a placa perdida e devolvida: as figuras largadas (${oco} MB) e postas de novo em ${v3} quadros, os salões avisados`);
      // (the letters of the pictures opened a slice a frame)
      const U0 = Uint8Array.fromBase64, a0 = global.atob; let letras = 0, pior = 0, total = 0; if (U0) Uint8Array.fromBase64 = b => { letras += b.length; return U0.call(Uint8Array, b); }; else global.atob = b => { letras += b.length; return a0(b); };
      let corpo = null; const cib = global.createImageBitmap; global.createImageBitmap = async (b, o) => { corpo = b; return cib(b, o); }; const cru = Buffer.alloc(1100001, 7); for (let k = 0; k < cru.length; k += 997) cru[k] = k & 255; const G1 = 'data:image/webp;base64,' + cru.toString('base64'); N.receive('caixote', { v: 1, tex: { grande: { w: 512, h: 512, a: G1 } } });
      let q5 = 0; for (; q5 < 60 && !N.want('caixote'); q5++) { letras = 0; N.frame(); pior = Math.max(pior, letras); total += letras; C.t += 16; await espera(); } if (U0) Uint8Array.fromBase64 = U0; else global.atob = a0; global.createImageBitmap = cib; const igual = corpo && Buffer.from(await corpo.arrayBuffer()).equals(cru);
      ok('n5 abertas aos pedaços', q5 < 60 && igual && total >= G1.length - 23 && pior <= N.LETRAS, `uma figura de ${(G1.length / 1e6).toFixed(1)} milhões de letras: no máximo ${pior} por quadro, os bytes iguais`);
    }
    if (on('n7')) {
      C.nivel = 2; N.quality(); C.faces.length = 0; C.luzes.length = 0; for (let k = 0; k < 40 && !N.want('caixote'); k++) { N.frame(); C.t += 16; await espera(); } const S = G.S = G.S || {}; const t0 = S.time, w0 = S.weather; S.time = 0.4; S.weather = S.weather || { rain: 0 }; const olho = G.Build3D.eyeGLSL().u.uEyeN; const e0 = olho.value; olho.value = 3;
      const o = { b: { id: 77 } }, sala = { o: [10, 5, 20], yaw: Math.PI / 2, W: 14, D: 8, H: 9 }; C.camera.position.set(10, 7, 20); const F = C.faces; const f0 = F.length; let mais = 0; const vive = n => { for (let k = 0; k < n; k++) { const q = F.length; N.sonda(o, sala); N.frame(); mais = Math.max(mais, F.length - q); C.t += 33; } };
      vive(60); const seis = F.slice(f0).join(''), pronta = N.sondaPronta(77); const U = N.UN; const box = [U.nbBl.value, U.nbBh.value].map(v => [v.x, v.y, v.z].join(',')).join(' '); vive(30); const parada = F.length; S.time = 0.6; vive(60); const outra = F.length;
      ok('n7 a sonda', seis === '012345' && mais === 1 && pronta && parada === f0 + 6 && outra === f0 + 12 && box === '6,5,13 14,14,27', `as faces ${seis}, ${mais} por quadro, pronta; parada enquanto a luz é a mesma, refeita com a hora (${outra - f0} faces); a caixa ${box}`);
      ok('n7 a cena como era', C.luzes.every(n => n === 2) && C.olho === 0 && olho.value === 3 && C.auto === false && C.scene.matrixWorldAutoUpdate && C.ren.shadowMap.autoUpdate && !C.sombra, `as luzes vistas pela sonda ${[...new Set(C.luzes)].join(',')} (as do olho, 2 — o estúdio do retrato fora); a sala inteira na foto, o corte do olho de volta, as sombras como estavam`);
      // (the night's grade: whole in the open and in a hall with no flame, less where the hall's lamps burn, eased; the kitchen's fire behind the wall is not the hall's)
      { const Lz = G.Luz3D, st = Lz.state, TL = G.Space.TILE; o.b.x = 0; o.b.y = 0; const src = l => { Lz.state = () => ({ sig: 'x', src: l }); }; const noite = () => { let v, a = N.noite(), passo = 0; for (let k = 0; k < 120; k++) { N.sonda(o, sala); C.t += 33; v = N.noite(); passo = Math.max(passo, Math.abs(v - a)); a = v; } return [v, passo]; };
        src([]); const escura = noite()[0]; src([{ x: 40, z: 40, forca: 2 }]); const cozinha = noite()[0]; src([{ x: 8, z: 18, forca: 0.55 }, { x: 8, z: 22, forca: 0.55 }]); const [acesa, passo] = noite(); C.camera.position.set(60, 7, 20); const fora = noite()[0]; C.camera.position.set(10, 7, 20); Lz.state = st;
        ok('n7 o olho da noite', escura > 0.99 && cozinha > 0.99 && acesa < 0.35 && passo < 0.12 && fora > 0.99 && TL > 0, `a cor que a noite tira: toda sem chama no salão (${escura.toFixed(2)}) e com o fogo só na cozinha (${cozinha.toFixed(2)}), um terço com os lampadários acesos (${acesa.toFixed(2)}, aos poucos), toda na rua (${fora.toFixed(2)})`); }
      // (from the throne to the council of the same palace, the light the same: photographed again, with its own box)
      vive(60); const fc = F.length, cons = { o: [21, 5, 20], yaw: 0, W: 7.4, D: 9.4, H: 4.8 }; const sai0 = N.sondaPronta(77); C.camera.position.set(21, 6.6, 20); N.sonda(o, cons); const mente = N.sondaPronta(77); for (let k = 0; k < 40; k++) { N.sonda(o, cons); N.frame(); C.t += 33; } const box2 = [U.nbBl.value, U.nbBh.value].map(v => [v.x, v.y, v.z].map(x => +x.toFixed(1)).join(',')).join(' ');
      ok('n7 outro salão do mesmo palácio', sai0 && !mente && F.length === fc + 6 && N.sondaPronta(77) && box2 === '17.3,5,15.3 24.7,9.8,24.7', `do trono ao conselho, a luz a mesma: ${F.length - fc} faces novas, a caixa ${box2}; não se diz pronta antes`);
      passa(20000); const larga = !U.nbB.value && U.nbK.value.z === 0; C.nivel = 1; N.quality(); const f1 = F.length; vive(10); ok('n7 devolvida', larga && F.length === f1, 'sem salão aberto por dez segundos a foto é devolvida; na Média não há sonda'); olho.value = e0; S.time = t0; S.weather = w0;
    }
    performance.now = p0;
  }
  if (on('n6')) {
    N.init(THREE, Object.assign(Object.create(G.Realm), { Q: () => ({ nobre: 1 }), renderer: () => null })); N.FEITOS.push('fantasma'); let pedidos = 0; G.Movel3D.script = (f, done) => { pedidos++; done(false); }; const antes = (G.modErr || {}).Nobre || 0; let r = null; const dito = mudo(() => { for (let k = 0; k < 5; k++) r = N.want('fantasma'); }); const conta = ((G.modErr || {}).Nobre || 0) - antes; const T0 = N.RETRY; N.RETRY = -1; const dito2 = mudo(() => N.want('fantasma')); N.RETRY = T0; const q2 = pedidos;
    const e1 = [N.estado('fantasma'), N.estado('ninguem')]; let veio; G.Movel3D.script = (f, done) => { N.receive('fantasma', { v: 1 }); done(true); }; N.RETRY = -1; mudo(() => { N.want('fantasma'); }); N.RETRY = T0; veio = !!N.pack('fantasma'); if (G.modErr) delete G.modErr.Nobre;
    // (how it stands, for who waits behind a title: failed, then in; one with a file still on its way; nothing drawn at the light quality — L-2622)
    { const e2 = N.estado('fantasma'); let solta = null; N.FEITOS.push('vagaroso'); G.Movel3D.script = (f, done) => { solta = () => { N.receive('vagaroso', { v: 1 }); done(true); }; }; const e3 = N.estado('vagaroso'); solta(); const e4 = N.estado('vagaroso');
      N.init(THREE, Object.assign(Object.create(G.Realm), { Q: () => ({ nobre: 0 }), renderer: () => null })); const e5 = N.estado('fantasma'); N.init(THREE, Object.assign(Object.create(G.Realm), { Q: () => ({ nobre: 1 }), renderer: () => null }));
      const E = [...e1, e2, e3, e4, e5].join(' '); ok('n6 como está a arte de um povo', E === 'falhou sem pronta vindo pronta sem', E); }
    // (a second file that fails once is asked for again too)
    let ped2 = 0; N.FEITOS.push('duplo'); G.Movel3D.script = (f, done) => { if (f === 'js/nobre-duplo.js') { N.receive('duplo', { v: 1, mais: ['nobre-duplo-2.js'] }); return done(true); } ped2++; if (ped2 > 1) N.receive('duplo', { v: 1 }); done(ped2 > 1); }; const dito3 = mudo(() => { for (let k = 0; k < 5; k++) N.want('duplo'); }); const p2 = ped2, r2 = N.ready('duplo'); N.RETRY = -1; mudo(() => N.want('duplo')); N.RETRY = T0; if (G.modErr) delete G.modErr.Nobre;
    ok('n6 o segundo arquivo que falha', p2 === 1 && !r2 && dito3.length === 1 && ped2 === 2 && N.ready('duplo'), `pedido uma vez, dito («${(dito3[0] || '').slice(0, 40)}»), pedido de novo depois (${ped2}) e pronto`);
    ok('n6 o pacote que não vem', r === false && pedidos === 2 && conta === 1 && dito.length === 1 && !dito2.length && q2 === 2 && veio && N.want('ninguem') === false, `pedido uma vez em cinco olhares, dito e contado uma vez («${(dito[0] || '').slice(0, 60)}»), tentado de novo depois, e lido quando veio; um povo sem pacote não é pedido`);
  }
  if (on('n8')) {
    // (four peoples told by hand, the origin's own doors asked; then every people of a ready world against the door the smiths use)
    const O = G.Origem, S0 = G.S, C0 = G.Civ, F0 = G.Fac; const quer = [['ouro e bronze', { ouro: 1, bronze: 1, ferro: 1 }, ['bronze', 'ferro'], 'ouro', 7], ['ouro só', { ouro: 1, bronze: 1 }, [], 'dourado', 1], ['bronze só', { bronze: 1, la: 1 }, ['bronze'], 'bronze', 10], ['nada', { couro: 1 }, ['bronze'], 'tinta', 16]]; const bad = [];
    G.S = { orig: { had: {} } }; let artes = []; G.Civ = Object.assign({}, C0, { has: (f, m) => artes.includes(m) }); G.Fac = Object.assign({}, F0, { ofSet: () => ({ id: 1 }) }); try { for (const [nome, had, a, p, sig] of quer) { G.S.orig.had = { 1: had }; artes = a; const m = N.materia({ set: 1 }); if (m.precioso !== p || m.sig !== sig) bad.push(`${nome}: ${m.precioso} ${m.sig}`); } } finally { G.S = S0; G.Civ = C0; G.Fac = F0; }
    ok('n8 os quatro povos', !bad.length, bad.length ? bad.join('; ') : 'ouro e bronze: como pintado; ouro sem a arte do bronze: o bronze dourado; só bronze: bronze; nada: tinta; a assinatura diz os cinco');
    { const m = require('../nodemundo.js'); m.pronto('metropole', G); let n = 0, dif = 0, met = 0; const visto = new Set(); for (const b of G.S.buildings.values()) { const f = b.set ? G.Fac.ofSet(b.set) : null; if (!f || visto.has(f.id)) continue; visto.add(f.id); n++; const x = N.materia(b), br = O.forged(f.id, 'bronze'), fe = O.forged(f.id, 'ferro'), ou = !!O.had(f.id, 'ouro'); if (br || fe) met++; if (x.bronze !== br || x.ferro !== fe || x.ouro !== ou || (x.precioso === 'tinta') !== (!ou && !br)) dif++; }
      ok('n8 um mundo pronto', n > 1 && met > 0 && dif === 0, `a metrópole: ${n} povos, ${met} com um metal de verdade, ${dif} ditos errado`); }
  }
  G.Movel3D.script = G3; console.log(fails.length ? `FALHOU: ${fails.join(', ')}` : 'PASSOU | nobre'); process.exit(fails.length ? 1 : 0);
})().catch(e => { console.log('FALHOU | nobre | ' + (e && e.stack || e)); process.exit(1); });
