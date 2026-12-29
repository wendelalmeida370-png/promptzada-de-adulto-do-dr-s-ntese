// palco: o mundo de prova da vitrine (planos/vitrine.md §7) — um continente pequeno com as seis artes do poder de pé: um palácio de cada
// povo (grego, egípcio, romano, asteca, nórdico e o clássico, o povo sem civilização das primeiras cidades) e um grande palácio do grego
// e do egípcio; quem governa mora neles, com a corte; cada povo teve o ouro, o bronze, o ferro, o pano da sua fibra (a lã, o linho, o algodão), o couro e o barro (pelo livro); a
// praça diante de cada fachada aplainada, calçada e sem árvores, com a rua até a fogueira; casas em volta. Os lados da frente variam (os
// quatro existem). Para as fotos (qa/visual/estudio.js) e as provas do que se vê (T-2430); com MUNDO=1, também o mundo da exposição que vem
// com o jogo, «A vitrine: os seis palácios» (worlds/vitrine.js e a sua linha no worlds/lista.js; D-1281): o mesmo palco, com a marca que o
// passeio lê (G.mod('vitrine')). Não é um mundo vivido como os outros prontos, e diz isso na lista (exposicao).
//   node qa/visual/palco.js SAIDA.json          (≈ 1 min) → SAIDA.json (o save) e SAIDA.ids.json: { palacio: { grego: id, … },
//                                               grande_palacio: { grego: id, egipcio: id }, frente: { id: 'S'|'N'|'E'|'W' } }
//   env: SEED (103), ANOS (2: os anos vividos depois de fundar — a corte entra, as roupas vêm do tear), MUNDO (1: grava também worlds/vitrine.js),
//        GRANDES (de quem são os grandes palácios, e a frente: grego:N,egipcio:S),
//        TEMPLOS (1: também o templo de 24 m de cada povo, com a sua praça — ids.temple —; D-1286)
// As portas são as do jogo: o G.Main.newGame, o G.Village.handFound (a planta e a frente quem as dá é o jogo), o livro (G.Depot), a paz
// divina, o salto. A mão da prova só escolhe o lote, aplaina o chão, calça a praça e traz gente.
'use strict';
const path = require('path'), fs = require('fs');
const OUT = process.argv[2] ? path.resolve(process.argv[2]) : null; if (!OUT) { console.log('uso: node qa/visual/palco.js SAIDA.json'); process.exit(2); }
process.chdir(path.join(__dirname, '..', '..'));
const M = require('../nodemundo.js'); const G = M.load({ qa: true });
const hr = process.hrtime.bigint(); const ms = () => Number((process.hrtime.bigint() - hr) / 1000000n);
const sim = f => { G.inSim++; try { return f(); } finally { G.inSim--; } };
const POVOS = ['grego', 'egipcio', 'romano', 'asteca', 'nordico', 'classico'];
// (the side each palace looks to — its front to the town's middle —: the four of them on the stage)
const FRENTE = { grego: 'S', egipcio: 'E', romano: 'W', asteca: 'S', nordico: 'E', classico: 'W' }, GRANDE = process.env.GRANDES ? Object.fromEntries(process.env.GRANDES.split(',').map(q => q.split(':'))) : { grego: 'N', egipcio: 'S' };
const N0 = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] };

// ------------------------------ the world ------------------------------
// (six peoples: the five civilizations and the one of none, as the classic game's — G.Fac.create without a civ)
let S, sets; const V = G.Village, W = G.W; let N; const civOf = set => G.Civ.idOfFac(set.fac) || 'classico';
function nasce(seed) {
  const assign = G.Civ.assign; G.Civ.assign = () => ['grego', 'egipcio', 'romano', 'asteca', 'nordico', null];
  try { M.novo({ seed, type: 'continente', size: 128, tribes: 6, temper: 'normal' }); } finally { G.Civ.assign = assign; }
  S = G.S; N = G.N; sets = {}; for (const s of S.settlements.values()) sets[civOf(s)] = s;
}

// ------------------------------ the squares ------------------------------
// the ground of a lot and of the square before it, level: at the height of its middle, easing out over four tiles
function aplaina(x0, y0, x1, y1) {
  const V1 = N + 1, H = S.H, F = 4; const hs = []; for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) hs.push(H[y * V1 + x]); hs.sort((a, c) => a - c); const h0 = hs[hs.length >> 1];
  const dry = (vx, vy) => { for (let dy = -1; dy <= 0; dy++) for (let dx = -1; dx <= 0; dx++) { const tx = vx + dx, ty = vy + dy; if (!W.inb(tx, ty) || S.type[ty * N + tx] < G.T.SAND || S.occ[ty * N + tx]) return false; } return true; };
  for (let y = y0 - F; y <= y1 + F; y++) for (let x = x0 - F; x <= x1 + F; x++) { if (!dry(x, y)) continue; const d = Math.max(x0 - x, x - x1, y0 - y, y - y1, 0), t = Math.min(1, d / F), k = t * t * (3 - 2 * t); H[y * V1 + x] = h0 + (H[y * V1 + x] - h0) * k; }
  G.Relief.fixArea(x0 - F - 1, y0 - F - 1, x1 + F + 1, y1 + F + 1); S.typeVer = (S.typeVer || 0) + 1; W.invalidateLand(); W.touchWalk(); G.Save.computeDistances();
  for (const v of S.villagers.values()) G.Vg.reground(v);
}
const limpa = i => { const t = S.trees.get(S.treeAt[i]); if (t) G.Nature.removeTree(t); const b = S.bushes.get(S.objAt[i]); if (b) G.Nature.removeBush(b); const r = S.rocks.get(S.objAt[i]); if (r) G.Nature.removeRock(r); };
const PRACA = 5; // (tiles of square before the front: 20 m)
// the lot of n tiles whose front, to the side s, gives onto its own paved square: dry, free, the flattest nearest the town's middle on the other side
function lote(set, n, s, tem) {
  const d = N0[s]; const cx = Math.floor(set.cx), cy = Math.floor(set.cy); let best = null;
  const box = (x, y) => [x - 2 + Math.min(0, d[0] * PRACA), y - 2 + Math.min(0, d[1] * PRACA), x + n + 1 + Math.max(0, d[0] * PRACA), y + n + 1 + Math.max(0, d[1] * PRACA)];
  for (let r = 0; r <= 30; r++) for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) { if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
    const x = cx + dx - (n >> 1), y = cy + dy - (n >> 1), B = box(x, y); if (tem.some(q => q[0] <= B[2] + 1 && q[2] >= B[0] - 1 && q[1] <= B[3] + 1 && q[3] >= B[1] - 1)) continue;
    if (B[0] < 8 || B[1] < 8 || B[2] >= N - 8 || B[3] >= N - 8) continue;
    let ok = true; for (let ty = B[1]; ty <= B[3] && ok; ty++) for (let tx = B[0]; tx <= B[2]; tx++) { const i = ty * N + tx; if (S.occ[i] || S.wall[i] || S.type[i] < G.T.SAND || S.fire[i] > 0 || G.Caves.isMouth(i)) { ok = false; break; } } if (!ok) continue;
    const away = (cx - x - n / 2) * d[0] + (cy - y - n / 2) * d[1]; if (away < n / 2 + 2) continue; // (how far before the front the town's middle lies: the way from the square to it never crosses the lot)
    const sc = W.slope(B[0], B[1], B[2] - B[0] + 1, B[3] - B[1] + 1) * 1.2 + r * 0.5; if (!best || sc < best.sc) best = { sc, x, y, B, d, n, s }; }
  return best;
}
const calca = (i, l) => { if (S.occ[i] || S.type[i] < G.T.SAND) return; limpa(i); if (S.road[i] < l) S.road[i] = l; };
function prepara(set, L) { const { x, y, B, d, n } = L; aplaina(B[0], B[1], B[2] + 1, B[3] + 1);
  for (let ty = B[1]; ty <= B[3]; ty++) for (let tx = B[0]; tx <= B[2]; tx++) limpa(ty * N + tx);
  for (let k = 1; k <= PRACA; k++) for (let j = -1; j <= n; j++) { const tx = d[0] ? (d[0] > 0 ? x + n - 1 + k : x - k) : x + j, ty = d[1] ? (d[1] > 0 ? y + n - 1 + k : y - k) : y + j; calca(ty * N + tx, 3); }
  // (the way from the square to the town's fire)
  const a = [Math.floor(x + n / 2 + d[0] * (n / 2 + PRACA)), Math.floor(y + n / 2 + d[1] * (n / 2 + PRACA))]; let [px, py] = a; const cx = Math.floor(set.cx), cy = Math.floor(set.cy); for (let k = 0; k < 80 && (px !== cx || py !== cy); k++) { calca(py * N + px, 3); if (Math.abs(px - cx) > Math.abs(py - cy)) px += Math.sign(cx - px); else py += Math.sign(cy - py); }
  W.touchWalk(); G.Nature.markDirty && [...Array(B[3] - B[1] + 1)].forEach((_, j) => { for (let tx = B[0]; tx <= B[2]; tx++) G.Nature.markDirty((B[1] + j) * N + tx); });
}
// (the seed: the first whose six towns have their eight lots — dry, free, with their squares —, from SEED on: a seed a third of a second)
const PEDE = POVOS.map(p => [p, 'palacio', FRENTE[p]]).concat(Object.keys(GRANDE).map(p => [p, 'grande_palacio', GRANDE[p]])); const degrau = t => (t === 'temple' ? G.Escala.steps(t).find(q => q.n === 6) : G.Escala.steps(t).filter(q => !q.legado).pop()); const TEMPLOS = process.env.TEMPLOS ? POVOS : [], FACES = { grego: 'SEWN', egipcio: 'SNEW', romano: 'SEWN', asteca: 'WSEN', nordico: 'SWNE', classico: 'SEWN' };
let seed = +(process.env.SEED || 103), planos = null;
for (let k = 0; k < 40 && !planos; k++, seed++) { nasce(seed); if (POVOS.some(p => !sets[p])) continue; const L = [], tem = [];
  for (const [p, t, s] of PEDE) { const l = lote(sets[p], degrau(t).n, s, tem); if (!l) break; tem.push(l.B); L.push(Object.assign(l, { p, t, s })); } if (L.length !== PEDE.length) continue;
  // (the temples: each on the first side, of its people's order, that has the lot)
  for (const p of TEMPLOS) { for (const s of FACES[p]) { const l = lote(sets[p], degrau('temple').n, s, tem); if (l) { tem.push(l.B); L.push(Object.assign(l, { p, t: 'temple', s })); break; } } } if (L.length === PEDE.length + TEMPLOS.length) planos = L; }
if (!planos) { console.log('FALHOU | palco | nenhuma semente deu os lotes'); process.exit(1); }
console.log(`a semente ${seed - 1} (${ms()} ms)`); sim(() => G.Politics.divinePeace());

// ------------------------------ what each people knows and has had (the ledger's: D-440) ------------------------------
// (as much as the stores hold: the book refuses whole what does not fit whole — nine hundred of wood asked of a store for two hundred gave none at
// all, and four of the six peoples had nothing to burn in their halls — T-2413)
const poe = (f, k, a, o) => { const n = Math.min(a, G.Depot.room('f:' + f.id, k)); return n > 0 ? G.Depot.make('f:' + f.id, k, n, o) : { ok: false, n: 0 }; };
// (the cloth of each people's own fibre — the front V, D-1060 —: cloth given with no fibre named was of nothing known, and the pharaoh wore hides: L-2308)
const PANO = { egipcio: 'linho', asteca: 'algodao' };
const farta = f => { for (const [k, n] of [['wood', 240], ['stone', 300], ['food', 400], ['ouro', 60], ['ferramentas', 12], ['tecido', 40], ['couro', 20], ['ceramica', 20], ['azeite', 20], ['cobre', 20], ['estanho', 10], ['minerio', 20], ['cera', 6]]) { const a = n - (f.stock[k] || 0); if (a > 0 && (k in f.stock || G.Eco.GOODS[k] || k === 'wood' || k === 'stone' || k === 'food')) poe(f, k, a, { code: 'teste', of: k === 'food' ? 'cereal' : k === 'tecido' ? PANO[f.civ] || 'la' : undefined }); } };
sim(() => { for (const p of POVOS) { const f = G.Fac.get(sets[p].fac); G.Civ.initTech(f); for (const t in G.TECH) G.Civ.learn(f, t); farta(f); // (tools of bronze and of iron made: the metals had, as the forge's)
  for (const m of ['bronze', 'ferro']) G.Depot.make('f:' + f.id, 'ferramentas', 4, { code: 'teste', of: m }); } });

const ids = { palacio: {}, grande_palacio: {}, temple: {}, frente: {} }; const fails = [];
function ergue(L) { const { p, t: type, s } = L; const set = sets[p], st = degrau(type);
  prepara(set, L); const b = V.handFound(set, type, st.id, { built: true, x: L.x + Math.floor(st.n / 2), y: L.y + Math.floor(st.n / 2), R: 0 }); if (!b) { fails.push(`${type} ${p}: a mão do deus não fundou`); return; }
  // (the front to the side chosen, by the door the game has for it: found, it opens on the first side with a street)
  if (b.ip.s !== s) { const r = G.Interiors.renovate(b, { side: s }); if (!r.ok) fails.push(`${type} ${p}: a frente não vai para ${s} (${r.why})`); }
  G.Space.planNow(b); ids[type][p] = b.id;
}
sim(() => {
  for (const L of planos) ergue(L);
  // (homes about: a town, not a palace in a field — and beds for who comes)
  for (const p of POVOS) { const set = sets[p]; for (let k = 0; k < 7; k++) V.handFound(set, k % 3 ? 'house' : 'hut', G.Escala.n0(k % 3 ? 'house' : 'hut'), { built: true, R: 26 }); for (const t of ['storehouse', 'well', 'tecelagem', 'olaria']) if (G.BDEF[t]) V.handFound(set, t, G.Escala.n0(t), { built: true, R: 26 }); }
  // (and people: couples of many ages, each with a child)
  for (const p of POVOS) { const set = sets[p]; for (let k = 0; k < 7; k++) { const q = W.nearestLand(set.cx + (k % 3) - 1, set.cy + 2, 8) || [set.cx, set.cy]; const o = { x: q[0], y: q[1], set: set.id };
    const a = G.Vg.create(Object.assign({ g: 'f', age: 21 + k * 4 }, o)), c = G.Vg.create(Object.assign({ g: 'm', age: 23 + k * 4 }, o)); G.Vg.pair(a, c, 'inicio'); const kid = G.Vg.create(Object.assign({ age: 4 + k * 2, mother: a.id, father: c.id }, o)); a.kids.push(kid.id); c.kids.push(kid.id); } }
  V.forceUpdate();
});
console.log(`fundado em ${ms()} ms: ${JSON.stringify(ids)}`);

// ------------------------------ lived ------------------------------
const farto = () => sim(() => { G.Politics.divinePeace(); for (const p of POVOS) farta(G.Fac.get(sets[p].fac)); });
// (the god of the stage answers the prayer for rain: a hall of timber burnt to the ground in the years the stage lives, and its people had none to show — T-2443)
const chuva = () => { const F = G.Nature.fireSet; if (F.size) sim(() => { for (const i of [...F]) G.Nature.extinguish(i, 9); }); };
M.viver(20); const ANOS = +(process.env.ANOS || 2); for (let k = 0; k < ANOS * 2; k++) { farto(); M.saltar(0.5, chuva); } for (let k = 0; k < 20; k++) { M.viver(1); chuva(); }
// (the wood of the winters lived went into the building: a stage is seen by night too, and a people with no wood burns nothing at its doors — T-2473)
sim(() => { for (const p of POVOS) { const f = G.Fac.get(sets[p].fac); poe(f, 'wood', 900, { code: 'teste' }); if ((f.stock.wood || 0) < 120) fails.push(`${p}: só ${Math.round(f.stock.wood || 0)} de lenha no armazém`); }
  // (and a watch in every town: it keeps the fires before the door of who governs — G.Atmos.vela —; a town whose trades had given nobody one had them out)
  for (const p of POVOS) { const g = [...S.villagers.values()].filter(v => v.set === sets[p].id && v.age >= 18 && v.age < 50 && !v.captive && !v.jail); if (g.some(v => v.role === 'guerreiro' || v.role === 'vigia')) continue; const v = g.find(q => ['construtor', 'coletor', 'pescador', 'agricultor'].includes(q.role)); if (!v) { fails.push(`${p}: ninguém para a guarda`); continue; } v.role = 'guerreiro'; v.roleDay = S.day; } });
{ const w = S.weather; if (w) { w.rain = 0; if ('kind' in w) w.kind = 'sol'; if ('t' in w && w.t < 0) w.t = 0; } S.time = 0.42; }

// (and what each palace keeps — its people's money, the arms, the larder —: the decoration with a cause shows only what there is, L-2699e)
{ const Pb = require('./palco-bens.js'); Pb.dota(G, sim); fails.push(...Pb.falta(G)); }

// ------------------------------ what stands, said ------------------------------
for (const type of ['palacio', 'grande_palacio', 'temple']) for (const p in ids[type]) { const b = S.buildings.get(ids[type][p]); if (!b || b.type !== type || !b.built) { fails.push(`${type} ${p}: não está mais de pé (${b ? b.type + (b.built ? '' : ' em obra') : 'sumiu'}; ${S.history.slice(-400).filter(e => /queim|incênd|fogo|raio|derrub|ruína|palácio|salão/i.test(e.txt) && e.txt.includes(sets[p].name)).slice(-3).map(e => e.txt).join(' / ')})`); continue; }
  const pl = G.Space.planNow(b); if (!pl || !pl.ok) { fails.push(`${type} ${p}: a planta não se arma`); continue; } ids.frente[b.id] = pl.side; const m = pl.rooms.find(q => q.fn === 'trono'); if (!m && type !== 'temple') fails.push(`${type} ${p}: sem salão do trono`);
  const f = G.Fac.get(V.facOfSet(b.set)); const O = G.Origem, arts = f.tech.known; const sem = ['ouro', 'bronze', 'ferro', PANO[f.civ] || 'la', 'couro', 'barro'].filter(q => !O.matOK(f.id, q, arts)); if (sem.length) fails.push(`${p}: não teve ${sem.join(', ')}`);
  const mora = [...S.villagers.values()].filter(v => v.home === b.id).length; const st = G.Court.seatOf(f); const e = b.ent && G.Space.entryFits(b, G.Interiors.shellOf(b));
  console.log(`${type} ${p} #${b.id}: ${b.w}×${b.h} em ${b.x},${b.y}, a frente ${pl.side}${type === 'palacio' ? (pl.side === FRENTE[p] ? '' : ` (pedida ${FRENTE[p]})`) : type === 'temple' || pl.side === GRANDE[p] ? '' : ` (pedida ${GRANDE[p]})`}, ${pl.rooms.length} cômodos (${[...new Set(pl.rooms.map(q => q.fn))].join(', ')}), ${mora} moram nele${st && st.id === b.id ? ' — a sede' : ''}${e ? `, a entrada ${e.ok ? 'cabe' : 'NÃO CABE'}` : ''}`); }
if (new Set(Object.values(ids.frente)).size < 4) console.log('  (nota: nem todos os quatro lados da frente existem no palco)');
const bad = G.QA || global.QA ? global.QA.check().filter(q => q.sev <= 1) : []; for (const q of bad.slice(0, 4)) fails.push(`S${q.sev} ${q.sys}: ${q.msg.slice(0, 160)}`);
const er = M.erros(); if (!M.limpo()) fails.push('erros: ' + JSON.stringify(er.mod) + ' ' + er.console.slice(0, 3).join(' | '));
fs.mkdirSync(path.dirname(OUT), { recursive: true }); fs.writeFileSync(OUT, G.Save.serialize()); fs.writeFileSync(OUT.replace(/\.json$/, '') + '.ids.json', JSON.stringify(ids, null, 1));
console.log(`${OUT}: ${(fs.statSync(OUT).size / 1e6).toFixed(1)} MB, ${S.villagers.size} pessoas, ${S.buildings.size} prédios`);
// (the exhibition's world — only of a stage with nothing wrong in it: marked, checked, and its line in the menu's list)
if (process.env.MUNDO && !fails.length) {
  sim(() => G.mod('vitrine', 1)); const viol = (G.QA || global.QA) ? global.QA.check().filter(q => q.sev <= 2) : []; const str = G.Save.serialize(); const W0 = path.join(process.cwd(), 'worlds');
  let best = null; for (const s of S.settlements.values()) if (!best || (s.tier || 0) * 1000 + V.pop(s.id) > (best.tier || 0) * 1000 + V.pop(best.id)) best = s;
  const meta = { day: S.day, pop: S.villagers.size, peoples: G.Fac.all().length, towns: S.settlements.size, N: S.N, map: S.mapType, seed: S.seed, city: best ? { name: best.name, tier: best.tier || 0, pop: V.pop(best.id) } : null, wars: (S.wz && S.wz.wars || []).filter(w => !w.end).length, ww: null, world: (S.lore && S.lore.world) || null, bytes: str.length, exposicao: 1 };
  const t = fs.readFileSync(path.join(W0, 'lista.js'), 'utf8'), m = t.match(/G\.Ready\.list\(([\s\S]*)\);\s*$/); const list = m ? JSON.parse(m[1]) : null;
  if (!list) fails.push('o worlds/lista.js não se lê'); else if (viol.length) fails.push('o mundo da vitrine: ' + viol.slice(0, 4).map(q => `S${q.sev} ${q.sys} ${q.msg}`).join(' | '));
  else { delete list.vitrine; fs.writeFileSync(path.join(W0, 'vitrine.js'), `'use strict';\n// O mundo da exposição «A vitrine» — os palácios dos seis povos, postos de pé pela mão do deus (qa/visual/palco.js, MUNDO=1): não é um mundo vivido; ano ${meta.day}, ${meta.pop} habitantes.\n` + require('../mala.js').linha('vitrine', str));
    fs.writeFileSync(path.join(W0, 'lista.js'), t.slice(0, m.index) + `G.Ready.list(${JSON.stringify(Object.assign({ vitrine: meta }, list), null, 1)});\n`); console.log(`worlds/vitrine.js: ${(str.length / 1e6).toFixed(1)} MB, na lista`); }
}
console.log(fails.length ? 'FALHOU | palco | ' + fails.join(' · ') : `PASSOU | palco | o mundo de prova da vitrine em ${Math.round(ms() / 1000)} s`); process.exit(fails.length ? 1 : 0);
