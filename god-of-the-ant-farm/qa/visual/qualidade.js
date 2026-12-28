// qualidade: a primeira imagem é a da placa (D-1300) — quem nunca mexeu no menu → Gráficos começa na Alta com uma placa de vídeo
// forte conhecida pelo nome, e na Média com todo o resto (o celular, o vídeo do processador, a máquina que desenha sozinha, um nome
// que ninguém conhece); a imagem dada que a placa não aguenta volta à Média sozinha, uma vez, e diz; a que corre folgada num
// computador é dita uma vez; a escolha do jogador nunca é tocada. Em Node, sem placa e sem navegador (menos de um segundo):
//   node qa/visual/qualidade.js
// a: os nomes das placas · b: o que uma corrida de quadros diz · c: do primeiro quadro ao fim, com a memória do navegador
const fs = require('fs'), path = require('path'), vm = require('vm'); const JS = path.join(__dirname, '..', '..', 'js');
let bad = 0; const ok = (c, t) => { console.log((c ? '  ok    ' : '  FALHA ') + t); if (!c) bad++; };

// o jogo só com o que esta porta usa: o util, o realm3d e os que ele abre com a tela (o medidor, os blocos, a pilha: G-G1), um navegador de mentira e um three.js que para logo depois da tela feita
function jogo(o) {
  const mem = new Map(Object.entries(o.mem || {})); const ditos = [];
  const localStorage = o.semMemoria ? new Proxy({}, { get() { throw new Error('sem memória'); } }) : { getItem: k => (mem.has(k) ? mem.get(k) : null), setItem: (k, v) => mem.set(k, String(v)), removeItem: k => mem.delete(k) };
  const noop = () => { }; const el = () => ({ style: {}, classList: { add: noop, remove: noop, toggle: noop }, addEventListener: noop, appendChild: noop, parentNode: null });
  class V { set() { return this; } } class Renderer { constructor() { this.shadowMap = {}; } getContext() { return {
    RENDERER: 1, getParameter: k => (k === 1 ? (o.rodeio ? 'WebKit WebGL' : o.placa) : k === 2 ? o.placa : null), getExtension: () => (o.rodeio ? { UNMASKED_RENDERER_WEBGL: 2 } : null) }; } setPixelRatio() { } setSize() { } }
  class Cam { updateProjectionMatrix() { } }
  const win = { innerWidth: 1280, innerHeight: 720, devicePixelRatio: 1, addEventListener: noop, matchMedia: q => ({ matches: /coarse/.test(q) ? !!o.dedo : !o.dedo }) };
  const ctx = vm.createContext(Object.assign(win, { console: Object.assign({}, console, { warn: noop }), localStorage, performance: { now: () => 0 }, setTimeout: noop, requestAnimationFrame: noop,
    document: { createElement: el, getElementById: () => ({ nextSibling: null }), querySelector: () => null, body: { insertBefore: noop }, addEventListener: noop },
    THREE: { WebGLRenderer: Renderer, Scene: class { }, PerspectiveCamera: Cam, Vector3: V, Vector4: V, Color: V, SRGBColorSpace: '', NeutralToneMapping: 0, PCFSoftShadowMap: 0 } }));
  ctx.window = ctx; vm.runInContext('var G = window.G = window.G || {};', ctx);
  for (const f of ['util.js', 'medidor.js', 'blocos3d.js', 'pilha3d.js', 'realm3d.js']) vm.runInContext(fs.readFileSync(path.join(JS, f), 'utf8'), ctx, { filename: f });
  const G = ctx.G; const vistas = [];
  G.Ceu3D = { toon: noop, init() { throw new Error('basta: a tela está feita'); }, quality: () => vistas.push(G.Realm.q) }; G.Ground3D = { init: noop, quality: noop }; G.Agua3D = { quality: noop };
  G.Input3D = { label: () => 'Esc' }; G.IncUI = { toast: t => ditos.push(t) }; G.Realm.shapes = noop;
  const R = G.Realm; try { R.start(); } catch (e) { if (!/basta/.test(e.message)) throw e; }
  const corre = (fps, seg, livre) => { for (let t = 0; t < seg; t += 1 / fps) { R.fps = fps; R.pesa(1 / fps, livre !== false); } };
  return { R, G, mem, ditos, vistas, corre };
}

console.log('— a: a placa pelo nome');
{
  const { R } = jogo({ placa: '' });
  const forte = ['ANGLE (NVIDIA, NVIDIA GeForce RTX 3060 (0x00002503) Direct3D11 vs_5_0 ps_5_0, D3D11)', 'NVIDIA GeForce RTX 4070 Laptop GPU/PCIe/SSE2', 'ANGLE (NVIDIA, NVIDIA GeForce GTX 1660 SUPER Direct3D11 vs_5_0 ps_5_0, D3D11)',
    'NVIDIA GeForce GTX 980, or similar', 'ANGLE (AMD, AMD Radeon RX 6600 XT Direct3D11 vs_5_0 ps_5_0, D3D11)', 'ANGLE (AMD, Radeon RX 580 Series Direct3D11 vs_5_0 ps_5_0, D3D11)', 'AMD Radeon RX 7800 XT (radeonsi, navi32)',
    'ANGLE (Intel, Intel(R) Arc(TM) A770 Graphics Direct3D11 vs_5_0 ps_5_0, D3D11)', 'ANGLE (Apple, ANGLE Metal Renderer: Apple M2 Pro, Unspecified Version)', 'ANGLE (Apple, ANGLE Metal Renderer: Apple M4, Unspecified Version)', 'NVIDIA RTX A2000'];
  const outra = ['', 'ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero) (0x0000C0DE)), SwiftShader driver)', 'ANGLE (Intel, Intel(R) UHD Graphics 620 Direct3D11 vs_5_0 ps_5_0, D3D11)', 'ANGLE (AMD, AMD Radeon(TM) Graphics Direct3D11 vs_5_0 ps_5_0, D3D11)',
    'ANGLE (Intel, Intel(R) Iris(R) Xe Graphics Direct3D11 vs_5_0 ps_5_0, D3D11)', 'ANGLE (NVIDIA, NVIDIA GeForce GTX 1050 Direct3D11 vs_5_0 ps_5_0, D3D11)', 'ANGLE (NVIDIA, NVIDIA GeForce MX250 Direct3D11 vs_5_0 ps_5_0, D3D11)', 'Adreno (TM) 740', 'Mali-G715', 'Apple GPU',
    'ANGLE (Apple, ANGLE Metal Renderer: Apple M1, Unspecified Version)', 'llvmpipe (LLVM 15.0.7, 256 bits)', 'ANGLE (Microsoft, Microsoft Basic Render Driver Direct3D11 vs_5_0 ps_5_0, D3D11)'];
  const e1 = forte.filter(n => R.firstQ(n, false) !== 'alta'), e2 = outra.filter(n => R.firstQ(n, false) !== 'media'), e3 = forte.filter(n => R.firstQ(n, true) !== 'media');
  ok(!e1.length, `as ${forte.length} placas fortes começam na Alta${e1.length ? ': falta ' + e1[0] : ''}`);
  ok(!e2.length, `as outras ${outra.length} (o processador, o celular, o desenho sem placa, sem nome) começam na Média${e2.length ? ': ' + e2[0] : ''}`);
  ok(!e3.length, 'num aparelho de toque, sempre a Média');
}
console.log('— b: o que uma corrida de quadros diz');
{
  const { R } = jogo({ placa: '' }); const roda = passos => { const st = {}; let q = null; for (const [fps, seg, livre] of passos) for (let t = 0; t < seg && !q; t += 1 / fps) q = R.sente(st, fps, 1 / fps, livre !== false); return q; };
  ok(roda([[18, 14]]) === 'pesada', '18 quadros por segundo durante 14 s: pesada');
  ok(roda([[18, 6], [50, 1], [18, 6], [40, 30]]) === null, 'tropeços de seis segundos, com respiro: nada');
  ok(roda([[12, 60, false], [50, 5]]) === null, 'atrás de uma cortina, com as obras adiantadas (folga): nada');
  ok(roda([[30, 120]]) === null, '30 quadros (um notebook poupando bateria): nada'); ok(roda([[60, 45]]) === 'folgada', '60 quadros durante 45 s: folgada');
  ok(R.sente({}, 5, 3, true) === null && R.sente({}, 5, NaN, true) === null && R.sente({}, 5, 0, true) === null, 'um quadro de três segundos (a janela que volta), zero ou sem número: nada');
}
console.log('— c: do primeiro quadro ao fim');
{
  let J = jogo({ placa: 'NVIDIA GeForce RTX 3060/PCIe/SSE2' }); ok(J.R.q === 'alta' && J.R.Q().scale === 1 && J.R.given(), 'placa forte, sem escolha: a Alta, antes de qualquer coisa feita');
  J.corre(60, 90); ok(J.R.q === 'alta' && !J.ditos.length, 'corre bem: fica na Alta, sem aviso');
  J = jogo({ placa: 'NVIDIA GeForce RTX 3060', rodeio: true }); ok(J.R.q === 'alta', 'o nome pela extensão, onde o navegador só diz o dele');
  J = jogo({ placa: 'NVIDIA GeForce GTX 1660' }); J.corre(15, 20); ok(J.R.q === 'media' && J.ditos.length === 1 && /mais leve sozinha/.test(J.ditos[0]) && J.mem.get('gotaf-3dq') === 'media' && !J.R.given(), 'não aguenta: volta à Média sozinha, diz uma vez, e a próxima visita já começa nela');
  J.corre(10, 60); ok(J.R.q === 'media' && J.ditos.length === 1, 'e não desce outra vez nem repete');
  J = jogo({ placa: 'ANGLE (Intel, Intel(R) Iris(R) Xe Graphics)' }); J.corre(60, 90); ok(J.R.q === 'media' && J.ditos.length === 1 && /Alta/.test(J.ditos[0]), 'na Média e folgado num computador: o convite para a Alta, uma vez');
  J = jogo({ placa: 'Adreno (TM) 740', dedo: true }); J.corre(60, 90); J.corre(12, 40); ok(J.R.q === 'media' && !J.ditos.length, 'no celular: a Média de sempre, sem convite');
  J = jogo({ placa: 'NVIDIA GeForce RTX 4090', mem: { 'gotaf-3dq': 'baixa' } }); J.corre(12, 40); ok(J.R.q === 'baixa' && !J.R.given() && !J.ditos.length, 'quem escolheu a Leve fica na Leve, com qualquer placa');
  J = jogo({ placa: 'NVIDIA GeForce GTX 1660', mem: { 'gotaf-3dq': 'ultra' } }); J.corre(12, 40); ok(J.R.q === 'ultra' && !J.ditos.length, 'quem escolheu a Ultra fica na Ultra, mesmo pesada (o aviso de sempre é da tela)');
  J = jogo({ placa: 'NVIDIA GeForce RTX 3060', mem: { 'gotaf-3dover': '{"view":300}' } }); ok(J.R.q === 'media' && !J.R.given(), 'quem mexeu numa barra do menu já escolheu: fica como estava');
  J = jogo({ placa: 'NVIDIA GeForce RTX 3060' }); J.R.setQuality('media'); J.corre(60, 90); ok(J.R.q === 'media' && !J.ditos.length && !J.R.given(), 'a escolha feita no menu vale na hora, e não se fala mais nisso');
  J = jogo({ placa: 'NVIDIA GeForce RTX 3060', mem: { 'gotaf-3dq': 'lixo' } }); ok(J.R.q === 'alta', 'uma lembrança estragada é como nenhuma');
  J = jogo({ placa: 'NVIDIA GeForce RTX 3060', semMemoria: true }); ok(J.R.q === 'alta', 'um navegador sem memória não quebra');
}
console.log(bad ? `FALHOU | qualidade | ${bad}` : 'PASSOU | qualidade | a primeira imagem é a da placa, e a escolha é do jogador'); process.exit(bad ? 1 : 0);
