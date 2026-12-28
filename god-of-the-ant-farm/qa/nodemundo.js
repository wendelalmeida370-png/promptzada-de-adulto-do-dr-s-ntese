// nodemundo: o jogo (a simulação, sem o 3D) em Node, sem navegador — segundos em vez de minutos, e a máquina livre.
// Os arquivos são os do jogo, na ordem do index.html, até o three.js (o Modo Encarnado fica de fora); a interface recebe um
// DOM de mentira, que aceita tudo o que lhe pedem (toda chamada devolve outro de mentira). O Math.random semeado e o relógio
// parado são os das provas do navegador (ev.js): a mesma semente, o mesmo mundo. Erro de módulo (G.modErr) e console.error
// ou console.warn do jogo contam como falha, como lá.
//   const M = require('./nodemundo.js'); const G = M.load({ qa: true, extra: ['qa/meu-teste.js'] });
//   M.novo({ seed: 7, type: 'ilha', size: 64, tribes: 2 })   um mundo novo, pelo G.Main.newGame
//   M.pronto('cidade')                                       um mundo pronto de worlds/, pelo menu (G.Main.openSave)
//   M.abrir(save)                                            um save (o objeto), pelo menu como um mundo pronto
//   M.semMoeda('cidade')                                     um mundo com povos sem a moeda, segurados assim (D-143)
//   M.viver(seg)    o passo normal: seg/0,1 passos de 0,1 s, contados (como o QA.run; T-131)
//   M.saltar(anos[, cada])  o salto no tempo (G.Skip.on + G.Main.skipStep(1), como o timeskip.js)
//   M.salvarCarregar()  serializa e carrega de volta (devolve o tamanho do save)
//   M.erros()       { mod: G.modErr, console: [...] }   ·   M.reseed(k)  o Math.random de novo a partir de k
//   node qa/nodemundo.js [cidade|metropole|…|<semente>] [anos]   a prova de fumaça: abre, vive, salta, salva, carrega e
//                                                                 confere (QA.check); PASSOU ou FALHOU
const fs = require('fs'), path = require('path'), vm = require('vm');
const ROOT = path.resolve(__dirname, '..');
const M = module.exports = {};
let G = null; const logs = [];

// (a thing that accepts anything: any property is another one, any call gives another one, it is 0 as a number and "" as text)
function fake() {
  const f = function () { };
  return new Proxy(f, {
    get(t, k) {
      if (k === Symbol.toPrimitive) return h => (h === 'number' ? 0 : '');
      if (k === 'then') return undefined; // (not a promise)
      if (k === 'length') return 0;
      if (k === 'querySelectorAll' || k === 'getElementsByTagName' || k === 'getElementsByClassName') return () => [];
      if (k === 'contains') return () => false;
      if (k === 'toString' || k === 'valueOf') return () => '';
      return fake();
    },
    apply() { return fake(); }, construct() { return fake(); }, set() { return true; }, has() { return true; },
  });
}

M.load = function (o) {
  o = o || {};
  const root = o.root ? path.resolve(o.root) : ROOT;
  global.window = global; global.G = {}; G = global.G;
  window.addEventListener = () => { }; window.removeEventListener = () => { };
  global.location = { search: '', hash: '', href: 'file:///nodemundo' };
  global.document = fake(); global.navigator = { userAgent: 'nodemundo', hardwareConcurrency: 4, language: 'pt-BR' };
  global.innerWidth = 1280; global.innerHeight = 800; global.devicePixelRatio = 1;
  const store = {}; global.localStorage = { getItem: k => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; }, clear: () => { for (const k in store) delete store[k]; } };
  global.requestAnimationFrame = () => 0; global.cancelAnimationFrame = () => { };
  // (the game's timers are the interface's — the world keeps its own clock): never run, never keep the process alive
  global.setTimeout = () => 0; global.clearTimeout = () => { }; global.setInterval = () => 0; global.clearInterval = () => { };
  global.MessageChannel = function () { return { port1: {}, port2: { postMessage() { } } }; };
  global.Image = function () { return fake(); }; global.AudioContext = undefined; global.webkitAudioContext = undefined;
  // the browser tests' chance and clock (ev.js): Math.random seeded, Date.now standing still
  M.reseed(o.seed === undefined ? 424242 : o.seed);
  // (what the game says in its console: an error or a warning is a failure)
  const err0 = console.error, warn0 = console.warn;
  console.error = (...a) => { logs.push('error: ' + a.map(String).join(' ').slice(0, 300)); if (process.env.LOG) err0(...a); };
  console.warn = (...a) => { logs.push('warn: ' + a.map(String).join(' ').slice(0, 300)); if (process.env.LOG) warn0(...a); };
  M.root = root;
  const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
  const files = [...html.matchAll(/<script src="(js\/[^"]+)"><\/script>/g)].map(m => m[1]);
  const stop = files.indexOf('js/lib/three.min.js'); const ran = new Set();
  for (const f of files.slice(0, stop < 0 ? files.length : stop)) {
    if (f === 'js/devmode.js' && !o.dev) continue; // (the developer's panel: the page's address and keys)
    M.run(f); ran.add(f);
  }
  if (o.qa) M.run('qa/qa.js');
  // (an extra the page already runs before three.js runs once: js/space.js, which the world asks since L-195)
  // (22a and 22c, SOCIEDADE.md §3.9: the look and the clothes (22a) and the acting, the postures, the face, the reader of the life that
  // is seen (22c) were cut from js/people3d.js into the files the page runs under their marks of index.html: a proof that runs
  // people3d.js runs them right after it, in the page's order, unless it runs them itself)
  const marked = (mk, end) => { const i = html.indexOf(mk); if (i < 0) return []; const j = html.indexOf(end, i + mk.length); return [...html.slice(i, j < 0 ? undefined : j).matchAll(/<script src="(js\/[^"]+)"><\/script>/g)].map(m => m[1]); };
  // (and the beasts, cut into js/feras3d.js under the mark G-G8: D-1486)
  const after3d = marked('<!-- G-G8: the beasts of the 3D', '<!-- 20a:').concat(marked('<!-- 22a: os personagens — os arquivos do 3D', '<!-- 22c:'), marked('<!-- 22c: a vida que se vê — os arquivos do 3D aqui', 'js/fx3d.js'));
  for (const f of o.extra || []) if (!ran.has(f)) { M.run(f); ran.add(f); if (f === 'js/people3d.js') for (const g of after3d) if (!ran.has(g) && !(o.extra || []).includes(g)) { M.run(g); ran.add(g); } }
  // (the libraries of the interiors' models in packs — js/movelmesh.js and js/decomesh.js are their indexes, F8, D-1024 —: the page asks
  // for a pack when it draws a piece of its family; a proof runs them all here, after the files, and sees every model as the page does
  // once they are in — nothing is asked later. o.pacotes === false: the indexes alone, the packs by the proof's own hand)
  if (o.pacotes !== false) for (const P of [G.MOVEIS, G.DECO]) if (P && P.packs) for (const k of Object.keys(P.packs).sort()) { const f = P.packs[k].f; if (!ran.has(f)) { M.run(f); ran.add(f); } }
  // (the body's work of the hands — the tree, the rock, the bush, the fish, 20g D-430 — lives in js/trabalho.js, which the page
  // runs with the interactions: a proof that runs these runs it too, after its own extras, or the body there has none of them)
  if ((o.extra || []).includes('js/interact.js') && !(o.extra || []).includes('js/trabalho.js') && fs.existsSync(path.join(root, 'js/trabalho.js'))) M.run('js/trabalho.js');
  // (SALT=n: the plans on other dice — In.SALT, for the proofs only, T-436 —, and so the catalogue's table, made on the game's,
  // set aside: every family probed again on those dice)
  if (process.env.SALT && G.Interiors) { G.Interiors.SALT = Number(process.env.SALT) | 0; for (const k of Object.keys(G.Interiors.PROBED || {})) delete G.Interiors.PROBED[k]; }
  G.Main.mode = 'game';
  return G;
};
M.run = function (f) { const file = path.join(M.root, f); vm.runInThisContext(fs.readFileSync(file, 'utf8'), { filename: file }); };
M.reseed = function (s) { let a = s | 0 || 1; Math.random = () => ((a = (a * 16807) % 2147483647) - 1) / 2147483646; const t0 = 1700000000000; Date.now = () => t0; };
function quiet() { G.Main.mode = 'game'; if (G.UI && G.UI.setSpeed) G.UI.setSpeed(0); if (G.Audio) { G.Audio.mute = true; G.Audio.sfxOn = false; G.Audio.musicOn = false; } }
M.novo = function (o) { M.reseed(o.seed === undefined ? 424242 : o.seed); G.Main.newGame(Object.assign({ type: 'ilha', size: 64, tribes: 2, temper: 'normal', clima: 'variado' }, o)); quiet(); return G.S; };
M.pronto = function (key) {
  const data = {}; const got = G.Ready.got; G.Ready.got = (k, s) => { data[k] = s; };
  try { M.run('worlds/' + key + '.js'); } finally { G.Ready.got = got; }
  if (!data[key]) throw new Error('mundo pronto não encontrado: ' + key);
  return M.abrir(JSON.parse(data[key]));
};
M.abrir = function (o) { G.Main.openSave(o, ''); quiet(); return G.S; };
// a world with peoples that have not learned the coin (D-143): the ready world `key` if it has one; else a new world by the
// game's own door (G.Main.newGame, the seed and the map of the «cidade»), whose peoples are born without it (the arts a people
// starts with, civs.js), lived a minute — their first huts —; either way the coin held from its first instant for the peoples
// without it, while the proof runs (the test's hand on the door of the arts, G.Civ.learn: the arts spread between peoples by
// chance, T-098). Gives { novo, povos (their ids), aprende (the door itself, to teach it on purpose), solta () (lets go) }
M.semMoeda = function (key) {
  M.pronto(key || 'cidade');
  const povos = new Set([...G.S.factions.values()].filter(f => !G.Eco.coinage(f.id)).map(f => f.id)); const aprende = G.Civ.learn;
  G.Civ.learn = function (f, t) { if (t === 'moeda' && f && povos.has(f.id)) return false; return aprende.apply(this, arguments); };
  const novo = !povos.size;
  if (novo) { M.novo({ seed: 3101, type: 'continente', size: 128, tribes: 4 }); for (const f of G.S.factions.values()) if (!G.Eco.coinage(f.id)) povos.add(f.id); M.viver(60); } else M.viver(2);
  return { novo, povos, aprende, solta: () => { G.Civ.learn = aprende; } };
};
// (seg/0.1 steps of a tenth of a second, counted — never the clock compared: its float sum falls a hair short of each tenth,
// and «while the clock has moved less than seg» took one step more, M.viver(0.1) two of them: T-131)
M.viver = function (seg) { const n = seg > 0 ? Math.max(1, Math.round(seg / 0.1)) : 0; for (let k = 0; k < n; k++) G.debug.step(0.1); };
M.saltar = function (anos, cada) { // (cada: a proof's own hand between two steps of the skip)
  const S = G.S; const d0 = S.day; const W = G.W;
  G.Skip.on = true; G.FX.off = true; W.pathGreed = 1.3;
  try { while (G.S.day - d0 < anos) { G.Main.skipStep(1); if (cada) cada(); } } finally { G.Skip.on = false; G.FX.off = false; W.pathGreed = W.PATH_EXACT; }
};
M.salvarCarregar = function () { const s = G.Save.serialize(); G.Save.apply(JSON.parse(s)); quiet(); return s.length; };
M.erros = function () { return { mod: Object.assign({}, G.modErr), console: logs.slice() }; };
M.limpo = function () { const e = M.erros(); return !Object.keys(e.mod).length && !e.console.length; };

// ------------------------------ the smoke test ------------------------------
if (require.main === module) {
  const arg = process.argv[2] || 'cidade', anos = +(process.argv[3] || 1);
  const t0 = Date.now ? process.hrtime.bigint() : 0n; const ms = () => Number((process.hrtime.bigint() - t0) / 1000000n);
  M.load({ qa: true });
  const fails = []; const ok = (name, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | nodemundo ${name} | ${info}`); if (!c) fails.push(name); };
  const seed = +arg;
  if (Number.isFinite(seed)) M.novo({ seed, size: 64, tribes: 2 }); else M.pronto(arg);
  const S = G.S; ok('abrir', !!S && S.villagers.size > 0, `${arg}: dia ${S.day}, ${S.villagers.size} pessoas, ${S.buildings.size} prédios (${ms()} ms)`);
  M.viver(30); ok('viver', M.limpo(), `30 s de passo normal, dia ${S.day} (${ms()} ms)`);
  const p0 = G.S.villagers.size; M.saltar(anos); ok('saltar', M.limpo() && G.S.day >= S.day, `${anos} ano(s) de salto: dia ${G.S.day}, ${p0} → ${G.S.villagers.size} pessoas (${ms()} ms)`);
  const rt = G.QA ? null : null; void rt;
  const n = M.salvarCarregar(); ok('salvar e carregar', M.limpo(), `${n} caracteres (${ms()} ms)`);
  const bad = QA.check().filter(q => q.sev <= 2); ok('verificador', !bad.length, bad.length ? bad.slice(0, 4).map(q => `S${q.sev} ${q.sys}: ${q.msg}`).join(' · ') : 'limpo');
  const e = M.erros(); if (!M.limpo()) console.log('  erros:', JSON.stringify(e.mod), e.console.slice(0, 5).join(' | '));
  console.log(fails.length ? `FALHOU: ${fails.join(', ')}` : `PASSOU (${ms()} ms)`);
  process.exit(fails.length ? 1 : 0);
}
