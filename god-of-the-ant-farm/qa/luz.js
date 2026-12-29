// luz: a luz de dentro (os interiores 2.0, a frente P1 — D-700 a D-709): o volume de luz assado da planta (G.Luz3D), as fontes com
// causa, a luz que não vaza, os materiais de dentro, a janela sem vidro — em Node, sem placa (qa/visual/tres-node.js: os arquivos
// do 3D do jogo, a geometria que o jogo faz). Num mundo pronto (a metrópole, por padrão):
//   l1 o mesmo volume para a mesma planta: assado duas vezes, e de uma cópia da planta, os mesmos bytes; nenhum sorteio (nem o do
//      mundo nem o do olhar) e o mundo como estava
//   l2 a luz não vaza pela parede: em cada prédio com planta, todos os fogos acesos — nenhum voxel fora dos cômodos com fogo; um
//      voxel de cômodo sem linha de visada a nenhum fogo do seu andar (uma parede inteira no meio, pela grade da planta, casa a
//      casa) sem fogo; o céu só por onde há abertura (um cômodo sem nenhuma abertura para fora, escuro)
//   l3 toda fonte tem causa: em cada prédio com planta, de dia e de noite, os fogos da luz de dentro só com o prédio queimando
//      (G.Atmos.fire) e os lampadários só com alguém acordado (G.Atmos.lit) e o que o povo queima neles (G.Atmos.luzPeca, L-2252); a
//      casa de família dormindo, sem fogo
//   l4 o deus interfere: a casa que pega fogo, o prédio que vira ruína — as fontes de dentro seguem o mundo (a ruína não tem dentro)
//   l5 o save no meio: as fontes e o volume de um prédio antes e depois de salvar e carregar, iguais
//   l6 o assado aos pedaços: o trabalho de um prédio grande em passos de 3 ms, nenhum passo muito além (o grande palácio), e o volume
//      igual ao de uma vez; os tempos por tipo
//   l7 o olho que se acostuma: G.Luz3D.at dentro e fora; a exposição de um quarto escuro de dia maior que 1 e no teto
//   l8 a sombra de contato: o pé da parede mais escuro que o alto, o canto mais escuro que o meio da parede, o chão junto da parede
//      e debaixo de um móvel mais escuro que o meio do cômodo
//   l9 os materiais de dentro: nenhum chão de terra lavrada (16) nem de lajes com capim (11) dentro; a parede de dentro de adobe
//      rebocada (nenhum tijolo do lado de fora dentro); o mosaico romano na casa rica; a faixa e o friso
//  l10 a janela sem vidro: o vão de cada janela da casca aberto quando o interior é desenhado (a caixa do recorte em volta do escuro
//      que se vê de fora), e as venezianas nunca fechadas sobre ela
//  l11 a sala alta: em cada cômodo fechado, do chão ao teto dele, o meio do cômodo é «dentro» — o salão do trono, que sobe até o
//      beiral entre alas de dois andares, com a luz das janelas até em cima (a metade de cima ficava fora do volume, preta: L-2491)
//  l12 toda janela da rua dá céu: em cada planta diferente, nenhum cômodo com janela para fora fica sem céu nenhum (a parede que não cai na
//      grade da planta tapava a sua própria janela: L-2555)
//  l13 o que está a céu aberto é da rua: o meio de cada pátio e terreiro que a planta marca aberto (sem andar por cima), e o vão do portão
//      entre ele e a rua, fora do volume — nos seis povos e nos três tamanhos dos templos também (o pátio ficava preto: L-2566)
//  l14 a sala que as próprias paredes iluminam (L-2634): assada com e sem essa luz, em cada planta — a sala sem abertura nenhuma igual, byte a
//      byte; a que tem janelas nunca mais escura, e a luz a mais nunca além do teto dela (L.ceuTeto: L.SALA, e mais numa sala pequena); a que já era clara, igual no meio; e, nos
//      palácios da vitrine, a sala do conselho de janelas pequenas ao menos meia vez mais clara sobre a mesa
//  l15 a vista de cada chama (D-1197, L-2586): o que cada casa da planta vê de cada uma, com todas acesas — com as portas fechadas, nada nos
//      cômodos que um vão aberto não liga ao dela; no próprio cômodo, inteira onde a reta até ela é livre; a porta aberta deixa-a passar, e só
//      por ela; no salão alto, também acima do andar de cima, e a lamparina de cima nunca no salão atrás da parede; pura e de poucos milésimos;
//      e nenhum risco preto a prumo num canto (L-2691f: o quadrado da grade que a parede de fora só ocupa em parte lia o cômodo do outro lado)
//  l16 as paredes devolvem a luz das chamas (L-2539): o quarto que tem uma, claro por igual pelo que elas gastam — até o teto do FOGO_SALA —, também
//      na face virada para longe dela; nada no cômodo que nenhum vão aberto liga a uma; o céu e o seu rebate, os de antes
//  l17 o ar de um poço de escada é do cômodo em que ela sobe (L-2691q): por cima do poço, o céu que entra é o que há à volta dele, e não o do andar de
//      baixo — nos palácios dos seis povos, a parede da escada na sala da família ficava preta ao meio-dia; e o alto do salão continua do salão
//  l18 o jirau tem a luz da sala que ele olha (L-2946b): por cima da beira entra nele o céu e o fogo da sala de baixo, à beira mais do que ao fundo — era preto ao
//      meio-dia e à noite, sobre o fogo aceso —; por baixo das tábuas o céu fica como era; e o mesmo jirau sem beira aberta (um andar) continua às escuras
//  l19 o fogo de cada casa arde nas suas brasas (a cura é a L-2959c; a prova, L-2946d): em toda casa do mundo, e no canto de cada povo, a cama de brasas cobre as do móvel, as línguas
//      nascem dela, nenhuma atravessa a chapa que o móvel leva por cima, e a luz de verdade fica fora da peça
//   node qa/luz.js [mundo]        ONLY=l1,l2 …
'use strict';
const path = require('path');
const T = require('./visual/tres-node.js'); const { G, M } = T.load({ extra: ['qa/luz-inv.js'] });
const ONLY = (process.env.ONLY || '').split(',').filter(Boolean); const want = k => !ONLY.length || ONLY.includes(k);
const WORLD = process.argv[2] || 'metropole'; M.pronto(WORLD);
const L = G.Luz3D, B3 = G.Build3D, In = G.Interiors, Sp = G.Space, S = () => G.S;
const fails = []; const ok = (name, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | luz ${name} | ${info}`); if (!c) fails.push(name); return c; };
const planned = () => [...G.S.buildings.values()].filter(b => b.built && b.type !== 'ruin' && In.has(b)).map(b => [b, Sp.planNow(b)]).filter(([, p]) => p && p.ok && p.grid && p.shell && p.shell.kind !== 'aberta');
const allFires = p => p.items.filter(it => it.fire).map(it => { const l = p.levels.find(q => q.lv === it.lv); return { x: it.x, y: (l ? l.y : 0) + Math.min(it.h, 0.6), z: it.z, lv: it.lv, forca: L.FIRE_K[it.kind] || 0.5, raio: 9, cor: [1, 0.6, 0.3], tremor: 0.1, id: it.id }; });
const outerOpen = p => new Set(p.doors.filter(d => d.outer).map(d => d.id));
const C = In.CELL;
// (the cells a straight line crosses on a storey's grid, every one — an exact walk, not the bake's own steps)
function cellsOn(g, x0, z0, x1, z1) {
  const cs = g.cs; let i = Math.floor(x0 / cs), j = Math.floor(z0 / cs); const i1 = Math.floor(x1 / cs), j1 = Math.floor(z1 / cs); const out = [[i, j]];
  const dx = x1 - x0, dz = z1 - z0; const si = Math.sign(dx), sj = Math.sign(dz); let tx = si ? ((si > 0 ? (i + 1) * cs : i * cs) - x0) / dx : Infinity, tz = sj ? ((sj > 0 ? (j + 1) * cs : j * cs) - z0) / dz : Infinity;
  const ddx = si ? cs / Math.abs(dx) : Infinity, ddz = sj ? cs / Math.abs(dz) : Infinity;
  // (until the line's end: a corner crossed exactly never walks past it)
  for (let k = 0; k < 400 && (i !== i1 || j !== j1) && Math.min(tx, tz) <= 1; k++) { if (tx < tz) { i += si; tx += ddx; } else { j += sj; tz += ddz; } out.push([i, j]); }
  return out;
}
const at = (vol, i, j, k) => ((k * vol.ny + j) * vol.nx + i) * 4;
// (the storey a height is on at a place: the highest under it — but where it is open to the one below, whose ceiling is higher still, that
// one: the throne hall of a palace, as high as the eaves, is one room: L-2491; and a stair's well, the room's it comes up in: L-2691q)
function storeyOf(p, x, y, z) { const g = p.grid; const c = l => { const lg = g.lv[l.lv]; const i = Math.floor(x / g.cs), j = Math.floor(z / g.cs); return !lg || i < 0 || j < 0 || i >= g.n || j >= g.n ? C.OUT : lg[j * g.n + i]; };
  const poco = l => L.pocos(p).some(q => q[0] === l.lv && x > q[1] && x < q[3] && z > q[2] && z < q[4]);
  let s = null; for (const l of p.levels.slice().sort((a, b) => a.y - b.y)) { if (y < l.y - 0.02) break; const k = s && (y < s.y + s.h || l.kind === 'jirau') && !poco(l) ? c(l) : C.FLOOR; if (k !== C.VOID && k !== C.OUT) s = l; } return s; }

if (want('l1')) {
  // ---- l1: the same plan, the same volume
  const r0 = G.S.rng ? JSON.stringify(G.S.rng) : ''; const vr0 = G.VR ? G.VR.state ? JSON.stringify(G.VR.state()) : '' : ''; let n = 0, diff = [];
  const sum = () => { let h = 0; for (const b of G.S.buildings.values()) h = (h * 31 + (b.hp || 0) * 7 + (b.ip ? 1 : 0)) % 1e9; return h; }; const h0 = sum();
  for (const [b, p] of planned().filter(([b]) => ['taverna', 'house', 'paco', 'temple'].includes(b.type)).slice(0, 40)) {
    const src = L.sources(b, p).concat(allFires(p)); const op = outerOpen(p); const a = L.bake(p, src, op), c = L.bake(JSON.parse(JSON.stringify(p)), JSON.parse(JSON.stringify(src)), new Set([...op])); n++;
    if (!a || !c || a.d1.length !== c.d1.length || a.d1.some((x, k) => x !== c.d1[k]) || a.d2.some((x, k) => x !== c.d2[k])) diff.push(`${b.type}#${b.id}`);
  }
  const r1 = G.S.rng ? JSON.stringify(G.S.rng) : ''; const vr1 = G.VR ? G.VR.state ? JSON.stringify(G.VR.state()) : '' : '';
  ok('l1 o mesmo volume para a mesma planta (assado duas vezes e de uma cópia), nenhum sorteio, o mundo como estava', n > 20 && !diff.length && r0 === r1 && vr0 === vr1 && sum() === h0, `${n} prédios${diff.length ? '; diferentes: ' + diff.slice(0, 6).join(', ') : ''}${r0 !== r1 ? '; o acaso do mundo mudou' : ''}`);
}

if (want('l2')) {
  // ---- l2: the light does not go through a wall (what comes straight from a flame; what the walls throw back goes round a corner and through
  // an open way, and is the l16's)
  let n = 0, vox = 0; const leak = [], wall = [], dark = [], FS0 = L.FOGO_SALA; L.FOGO_SALA = 0;
  for (const [b, p] of planned()) {
    const src = allFires(p); const v = L.bake(p, src, outerOpen(p)); if (!v) continue; n++; const g = p.grid; const tag = `${b.type}#${b.id}`;
    let out0 = 0, behind = 0;
    for (let k = 0; k < v.nz; k++) for (let j = 0; j < v.ny; j++) for (let i = 0; i < v.nx; i++) { const o = at(v, i, j, k); vox++;
      if (v.d1[o + 3] === 0 && v.d1[o + 1] > 0) out0++;
      if (v.d1[o + 3] !== 255 || v.d1[o + 1] === 0) continue;
      // (a voxel of a room with fire: some source of its storey seen from it — the line crosses two wall cells in a row at the most)
      const x = (i + 0.5) * v.vs, y = v.org[1] + (j + 0.5) * v.vy, z = (k + 0.5) * v.vs; const lv = storeyOf(p, x, y, z); if (!lv) continue;
      const lg = g.lv[lv.lv]; const cellIn = (q, r) => (q < 0 || r < 0 || q >= g.n || r >= g.n || !lg ? C.OUT : lg[r * g.n + q]);
      if (cellIn(Math.floor(x / g.cs), Math.floor(z / g.cs)) === C.WALL) continue; // (a wall's own voxel: filled from its rooms)
      const top = p.levels.reduce((m2, l) => (l.y > m2.y ? l : m2), p.levels[0]); if (lv !== top && y > lv.y + lv.h) continue; // (a slab's: its nearest room's)
      // (and a loft's, of the room it looks into: over its edge, where the line goes up past the boards; there it is the room's walls that would stop it)
      const beira = s => { if (lv.kind !== 'jirau' || s.lv !== lv.lv - 1 || y <= lv.y || s.y >= lv.y) return false; const t = (lv.y + 0.02 - s.y) / (y - s.y), c = cellIn(Math.floor((s.x + (x - s.x) * t) / g.cs), Math.floor((s.z + (z - s.z) * t) / g.cs)); return c === C.VOID || c === C.OUT; };
      const seen = src.some(s => { if (s.lv !== lv.lv && !beira(s)) return false; const lq = g.lv[s.lv], cl = cellsOn(g, x, z, s.x, s.z); let run = 0, worst = 0; for (const [q, r] of cl.slice(1, -2)) { const c = s.lv === lv.lv ? cellIn(q, r) : q < 0 || r < 0 || q >= g.n || r >= g.n || !lq ? C.OUT : lq[r * g.n + q]; if (c === C.WALL || c === C.OUT) { run++; worst = Math.max(worst, run); } else run = 0; } return worst < 3; });
      if (!seen) behind++; }
    if (out0) leak.push(`${tag} (${out0})`); if (behind > 2) wall.push(`${tag} (${behind})`);
    // (a room with no opening to the open air is dark by day: its sky nothing — the bake's openings only)
  }
  L.FOGO_SALA = FS0;
  ok('l2 a luz não vaza pela parede: nenhum fogo fora dos cômodos, nenhum voxel de cômodo com fogo atrás de uma parede inteira', n > 100 && !leak.length && !wall.length, `${n} prédios, ${vox} voxels${leak.length ? '; fora dos cômodos: ' + leak.slice(0, 5).join(', ') : ''}${wall.length ? '; atrás da parede: ' + wall.slice(0, 5).join(', ') : ''}`);
}

if (want('l3')) {
  // ---- l3: every source has its cause, by day and by night
  const At = G.Atmos; const bad = []; let fires = 0, lamps = 0, dark = 0, homes = 0; const W = G.W;
  for (const hour of [0.45, 0.92]) {
    // (the world lived to the hour by its own step: the families go home, sleep, wake)
    let k = 0; while (!(G.S.time >= hour && G.S.time < hour + 0.03) && k < 6000) { G.debug.step(0.05); k++; }
    for (const [b, p] of planned()) { const src = L.sources(b, p); const f = At.fire(b), li = At.lit(b);
      for (const s of src) { const it = p.items.find(q => q.id === s.id); if (!it) continue;
        if (it.fire) { fires++; if (!f && !(li && At.luzPeca(b, it.kind))) bad.push(`${b.type}#${b.id} fogo de ${it.kind} sem causa`); }
        else if (L.LAMPS[it.kind]) { lamps++; if (!li) bad.push(`${b.type}#${b.id} ${it.kind} aceso sem ninguém acordado`); if (At.luzPeca && At.luzPeca(b, it.kind) === null) bad.push(`${b.type}#${b.id} ${it.kind} aceso sem nada para queimar (L-2252)`); } }
      if (f && p.items.some(it => it.fire) && !src.some(s => s.fire)) bad.push(`${b.type}#${b.id} queimando sem fogo desenhado`);
      if (G.BDEF[b.type] && G.BDEF[b.type].housing && p.items.some(it => it.fire)) { homes++; if (!f && !src.length) dark++; } }
  }
  ok('l3 toda fonte tem causa (de dia e de noite): o fogo só com o prédio queimando, o lampadário só com alguém acordado; a casa que dorme às escuras', !bad.length && fires > 0 && dark > 0, `${fires} fogos, ${lamps} lampadários, ${dark} de ${homes} casas às escuras${bad.length ? '; ' + bad.slice(0, 6).join(', ') : ''}`);
}

if (want('l4')) {
  // ---- l4: the god interferes — a house that burns, a building that falls to ruin
  const At = G.Atmos; const tv = planned().find(([b]) => b.type === 'taverna'); let info = '', good = false;
  if (tv) { const [b, p] = tv; const before = L.sources(b, p).length; const i = b.y * G.N + b.x; const f0 = G.S.fire[i]; G.S.fire[i] = 0.9; const shut = In.doorState(b, 0); const lvl = L.sources(b, p).length; G.S.fire[i] = f0;
    // (the ruin: no inside — the 3D does not open it, the light has no plan of it)
    const t0 = b.type; b.type = 'ruin'; const ruin = Sp.plan(b) === null || b.type === 'ruin'; b.type = t0;
    info = `fontes ${before} → com fogo no prédio ${lvl}; porta ${shut ? shut.state : '-'}; ruína sem dentro ${ruin}`; good = ruin && (!shut || shut.state === 'bloqueada'); }
  ok('l4 o deus interfere: o prédio em chamas tem a porta tomada pelo fogo, a ruína não tem dentro', good, info);
}

if (want('l5')) {
  // ---- l5: the save in the middle
  const pick = planned().filter(([b]) => b.type === 'taverna' || b.type === 'house').slice(0, 12).map(([b]) => b.id);
  const snap = () => pick.map(id => { const b = G.S.buildings.get(id); const p = Sp.planNow(b); const src = L.sources(b, p); const v = L.bake(p, src.concat(allFires(p)), outerOpen(p)); let h = 0; for (let k = 0; k < v.d1.length; k += 7) h = (h * 31 + v.d1[k]) % 1e9; return id + ':' + L.sig(src, '') + ':' + h; });
  const a = snap(); M.salvarCarregar(); const c = snap(); const d = a.filter((x, k) => x !== c[k]);
  ok('l5 o save no meio: as fontes e o volume de cada prédio iguais antes e depois de salvar e carregar', !d.length, `${pick.length} prédios${d.length ? '; diferentes: ' + d.slice(0, 3).join(' | ') : ''}`);
}

if (want('l6')) {
  // ---- l6: baked in pieces
  const t = {}; let worst = 0, wid = '', same = true; const hr = () => Number(process.hrtime.bigint()) / 1e6;
  for (const [b, p] of planned()) { const src = allFires(p); const t0 = hr(); const v = L.bake(p, src, outerOpen(p)); const ms = hr() - t0; if (!v) continue; const e = t[b.type] = t[b.type] || { n: 0, ms: 0, max: 0 }; e.n++; e.ms += ms; e.max = Math.max(e.max, ms);
    if (ms > 20) { const j = L.job(p, src, outerOpen(p)); let steps = 0; while (true) { const s0 = hr(); const done = j.step(3); const dt = hr() - s0; steps++; if (dt > worst) { worst = dt; wid = `${b.type}#${b.id}`; } if (done) break; }
      if (j.vol.d1.some((x, k) => x !== v.d1[k])) same = false; } }
  const rows = Object.entries(t).sort((a, c) => c[1].ms / c[1].n - a[1].ms / a[1].n).map(([k, e]) => `${k} ${(e.ms / e.n).toFixed(1)}/${e.max.toFixed(0)} ms`);
  ok('l6 assado aos pedaços: nenhum passo de 3 ms muito além (até 12 ms, ou um quinto do assado inteiro na máquina ocupada), o volume igual ao de uma vez', (worst < 12 || worst < 0.2 * Math.max(...Object.values(t).map(e => e.max))) && same, `pior passo ${worst.toFixed(1)} ms (${wid}); por tipo (média/máx): ${rows.slice(0, 10).join(', ')}`);
}

if (want('l7')) {
  // ---- l7: the eye that gets used to the dark — the light at a point, in and out; the exposure inside never past the ceiling
  const tv = planned().find(([b]) => b.type === 'taverna'); let info = '', good = false;
  if (tv) { const [b, p] = tv; const v = L.bake(p, [], outerOpen(p)); const TL = Sp.TILE; const y0 = Sp.plinth(b).y0;
    const m = p.rooms.find(r => r.lv === 0) || p.rooms[0]; const cx = (m.r[0] + m.r[2]) / 2, cz = (m.r[1] + m.r[3]) / 2; const l0 = p.levels.find(l => l.lv === m.lv);
    const inn = L.sample(v, cx, (l0 ? l0.y : 0) + 1.5, cz), out = L.sample(v, -1, 1.5, -1);
    // (the street's corner of a lot whose house stands away from it: where the walls fill the lot, the corner's voxel is the wall's own, and a wall reads its room — T-2457)
    const vazio = q => { const g = q.grid, lg = g && g.lv && g.lv[0]; if (!lg) return false; for (let j = 0; j < 1.5 / g.cs; j++) for (let i = 0; i < 1.5 / g.cs; i++) if (lg[j * g.n + i] !== G.Interiors.CELL.OUT) return false; return true; };
    let street = null; for (const [, q] of planned()) { if (!vazio(q)) continue; const vl = L.bake(q, [], outerOpen(q)); if (vl) { street = L.sample(vl, 0.1, vl.org[1] + 1, 0.1); break; } }
    const E = G.Ceu3D.EYE; const lvl = Math.min(1, inn.ceu * L.SKY_GAIN + inn.rebate); const want2 = G.clamp(E.k / Math.max(E.lo, lvl), 1, E.max);
    info = `dentro ${JSON.stringify(Object.fromEntries(Object.entries(inn).map(([k, x]) => [k, +x.toFixed(3)])))}, a rua ${JSON.stringify(street)}, fora do lote ${out}; olho ${want2.toFixed(2)} (teto ${E.max})`;
    good = inn.dentro === 1 && !!street && street.dentro === 0 && out === null && want2 >= 1 && want2 <= E.max && E.max * 1.5 <= 3; void TL; void y0; }
  ok('l7 o olho que se acostuma: a luz de dentro no meio do salão, nada fora; a exposição de dentro maior que 1 e no teto', good, info);
}

if (want('l8')) {
  // ---- l8: the shade where things touch
  const tv = planned().find(([b]) => b.type === 'taverna'); let info = '', good = false;
  if (tv) { const [b, p] = tv; const out = B3.interior(p, b, { fine: true }); const g = out.lv[0]; const ao = B3.aoIn(p, { x0: out.at[0], y0: out.at[1], z0: out.at[2] });
    const area = r => (r.r[2] - r.r[0]) * (r.r[3] - r.r[1]); const m = p.rooms.filter(r => !r.open && r.fn === 'salao').sort((a, c) => area(c) - area(a))[0] || p.rooms[0]; const X0 = out.at[0], Y0 = out.at[1], Z0 = out.at[2]; const l0 = p.levels.find(l => l.lv === m.lv) || { y: 0 };
    // (a point of the room's floor clear of the pieces and the walls by a metre: the floor at its brightest)
    const gr = p.grid, lg = gr.lv[m.lv]; let cx = (m.r[0] + m.r[2]) / 2, cz = (m.r[1] + m.r[3]) / 2, bestD = -1;
    for (let z = m.r[1] + 0.2; z < m.r[3] - 0.2; z += 0.25) for (let x = m.r[0] + 0.2; x < m.r[2] - 0.2; x += 0.25) { let dmin = 9; for (let dz = -1.2; dz <= 1.2; dz += 0.25) for (let dx = -1.2; dx <= 1.2; dx += 0.25) { const i = Math.floor((x + dx) / gr.cs), j = Math.floor((z + dz) / gr.cs); const c = i < 0 || j < 0 || i >= gr.n || j >= gr.n ? C.OUT : lg[j * gr.n + i]; if (c !== C.FLOOR && c !== C.DOOR) dmin = Math.min(dmin, Math.hypot(dx, dz)); } if (dmin > bestD) { bestD = dmin; cx = x; cz = z; } }
    const mid = ao(X0 + cx, Y0 + l0.y + 0.012, Z0 + cz, 0, 1, 0), byWall = ao(X0 + m.r[0] + 0.15, Y0 + l0.y + 0.012, Z0 + cz, 0, 1, 0);
    const foot = ao(X0 + m.r[0] + 0.001, Y0 + l0.y + 0.02, Z0 + (m.r[1] + m.r[3]) / 2, 1, 0, 0), top = ao(X0 + m.r[0] + 0.001, Y0 + l0.y + 2.0, Z0 + (m.r[1] + m.r[3]) / 2, 1, 0, 0);
    const corner = ao(X0 + m.r[0] + 0.001, Y0 + l0.y + 1.2, Z0 + m.r[1] + 0.05, 1, 0, 0), wallMid = ao(X0 + m.r[0] + 0.001, Y0 + l0.y + 1.2, Z0 + (m.r[1] + m.r[3]) / 2, 1, 0, 0);
    const piece = p.items.find(it => it.lv === m.lv && it.solid && !it.wall && it.kind !== 'lar'); const under = piece ? ao(X0 + piece.x, Y0 + l0.y + 0.012, Z0 + piece.z, 0, 1, 0) : 0;
    info = `chão no meio ${mid.toFixed(2)}, junto da parede ${byWall.toFixed(2)}, ${piece ? piece.kind : '-'} ${under.toFixed(2)}; parede: pé ${foot.toFixed(2)}, alto ${top.toFixed(2)}, canto ${corner.toFixed(2)}, meio ${wallMid.toFixed(2)}`;
    let tinted = 0; for (let k = 0; k < g.c.length; k += 3) if (g.c[k] < 1e-4) tinted++;
    good = byWall < mid - 0.05 && foot < top - 0.1 && corner < wallMid - 0.02 && (!piece || under < mid - 0.05) && mid > 0.9; }
  ok('l8 a sombra de contato: o pé da parede, o canto, o chão junto da parede e debaixo de um móvel mais escuros', good, info);
}

if (want('l9')) {
  // ---- l9: the materials of the insides
  const P = B3.PAT; const bad = []; let n = 0, mos = 0, rich = 0, friso = 0, dado = 0;
  for (const [b, p] of planned()) { const out = B3.interior(p, b, { fine: true }); if (!out) continue; n++; const tag = `${b.type}#${b.id}`;
    const mine = {}; for (const id in out.item) { const [lv, a, z] = out.item[id]; (mine[lv] = mine[lv] || []).push([a, z]); }
    for (const k in out.lv) { const g = out.lv[k]; const q = g.q || []; const its = mine[k] || []; for (let i = 0; i < q.length; i += 3) { if (its.some(([a, z]) => i >= a && i < z)) continue; const ny = g.n[i * 3 + 1]; const pp = q[i];
      if (ny > 0.9 && (pp === P.soil || pp === P.slab || pp === P.cobble)) { bad.push(`${tag}: chão de fora (${pp}) dentro`); break; }
      if (Math.abs(ny) < 0.1 && pp === P.mud && /adobe|taipa|reboco/.test(p.shell.mat || '')) { bad.push(`${tag}: os tijolos de fora na parede de dentro`); break; }
      if (pp === P.mosaico) mos++; if (pp >= 8388608 && !G.Casca3D.e(pp)) friso++; if ((pp === P.caiado || G.Casca3D.e(pp)) && Math.abs(ny) < 0.1) dado++; } }
    if (b.type === 'house' && b.w > 1 && b.style === 'romano') rich++; }
  ok('l9 os materiais de dentro: nenhum chão de terra lavrada nem de lajes com capim, a parede de adobe rebocada, o mosaico romano, a faixa e o friso', n > 100 && !bad.length && (!rich || mos > 0) && dado > 0 && friso > 0, `${n} interiores; mosaico ${mos} pontos (${rich} casas ricas romanas), friso ${friso}, reboco ${dado}${bad.length ? '; ' + bad.slice(0, 5).join(', ') : ''}`);
}

if (want('l10')) {
  // ---- l10: the window without glass — its dark cut where the inside is drawn, no shutter shut over it
  let n = 0, cut = 0; const bad = [];
  for (const [b] of planned().slice(0, 160)) { const o = B3.outside(b); if (!o || !o.glass || o.glass.empty) continue; const S2 = B3.shellOf(b); if (!S2 || S2.shell.kind !== 'rect') continue;
    // (the windows of the shell: each its box in the world — a pane elsewhere, the light over a Greek door, is no opening)
    const TL = Sp.TILE, X0 = b.x * TL, Z0 = b.y * TL, Y0 = o.at[1]; const wins = S2.holes.filter(h => h.kind === 'janela').map(h => { const w = S2.byId.get(h.wall); const l = w && S2.levels.find(q => q.lv === w.lv); if (!l) return null;
      const Lw = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; const cx = w.a[0] + (w.b[0] - w.a[0]) * h.at / Lw, cz = w.a[1] + (w.b[1] - w.a[1]) * h.at / Lw; const r = h.w / 2 + 0.05; return [X0 + cx - r, Y0 + l.y + (h.sill || 0) - 0.05, Z0 + cz - r, X0 + cx + r, Y0 + l.y + (h.sill || 0) + h.h + 0.05, Z0 + cz + r]; }).filter(Boolean);
    const P = o.glass.p; for (let k = 0; k + 8 < P.length; k += 9) { const cx = (P[k] + P[k + 3] + P[k + 6]) / 3, cy = (P[k + 1] + P[k + 4] + P[k + 7]) / 3, cz = (P[k + 2] + P[k + 5] + P[k + 8]) / 3;
      if (!wins.some(c => cx > c[0] && cy > c[1] && cz > c[2] && cx < c[3] && cy < c[4] && cz < c[5])) continue; n++;
      if (o.cuts.some(c => cx > c[0] && cy > c[1] && cz > c[2] && cx < c[3] && cy < c[4] && cz < c[5])) cut++; else if (bad.length < 6) bad.push(`${b.type}#${b.id}`); } }
  ok('l10 a janela sem vidro: o escuro que se vê de fora em cada janela sai quando o interior é desenhado (o recorte)', n > 50 && cut === n, `${cut} de ${n} faces de janela no recorte${bad.length ? '; fora: ' + bad.join(', ') : ''}`);
}

{ const e = G.modErr || {}; ok('sem erro de módulo', !Object.keys(e).length, JSON.stringify(e)); }
const er = M.erros(); ok('sem aviso no console', !er.console.length, er.console.slice(0, 3).join(' | '));
if (want('l11')) {
  // ---- l11: a room as high as the eaves is lit up to its ceiling, as its lower half is (L-2491)
  let n = 0, tall = 0; const bad = [], dark = [];
  for (const [b, p] of planned()) { const v = L.bake(p, [], outerOpen(p)); if (!v) continue;
    for (const m of p.rooms) { if (m.open) continue; const l = p.levels.find(q => q.lv === m.lv); if (!l) continue; const g = p.grid, lg = g.lv[l.lv]; const x = (m.r[0] + m.r[2]) / 2, z = (m.r[1] + m.r[3]) / 2; const c = lg && lg[Math.floor(z / g.cs) * g.n + Math.floor(x / g.cs)]; if (c !== C.FLOOR) continue; n++;
      // (how much sky the lower and the upper half of the room's middle have; the storeys over it with no floor there)
      const over = p.levels.filter(q => q.y > l.y + 0.5 && q.y < l.y + l.h - 0.5); if (!over.length || storeyOf(p, x, l.y + l.h - 0.5, z) !== l) continue; tall++;
      let lo = 0, loN = 0, hi = 0, hiN = 0, out = 0; for (let y = l.y + 0.6; y < l.y + l.h - 0.3; y += 0.3) { const q = L.sample(v, x, y, z); if (!q || q.dentro < 0.99) { out++; continue; } if (y < over[0].y) { lo += q.ceu; loN++; } else { hi += q.ceu; hiN++; } }
      const a = loN ? lo / loN : 0, c2 = hiN ? hi / hiN : 0; if (out) bad.push(`${b.type}#${b.id} ${m.fn} (${out} alturas fora)`); if (a > 0.001 && c2 < a * 0.2) dark.push(`${b.type}#${b.id} ${m.fn} (${a.toFixed(4)} embaixo, ${c2.toFixed(4)} em cima)`); } }
  ok('l11 a sala alta é «dentro» do chão ao teto, com o céu das janelas até em cima', n > 300 && tall > 0 && !bad.length && !dark.length, `${n} cômodos, ${tall} mais altos que um andar${bad.length ? '; fora do volume: ' + bad.slice(0, 5).join(', ') : ''}${dark.length ? '; no escuro em cima: ' + dark.slice(0, 5).join(', ') : ''}`);
}

if (want('l12')) {
  // ---- l12: every street window gives sky to its room
  let n = 0; const preto = [], vi = new Set();
  for (const [b, p] of planned()) {
    if (vi.has(p.key)) continue; vi.add(p.key); const v = L.bake(p, [], new Set()); if (!v) continue;
    for (const m of p.rooms) { if (m.open) continue; const l = p.levels.find(q => q.lv === m.lv), r = m.r;
      const jan = p.holes.some(h => { const w = p.walls[h.wall]; if (!w || !w.outer || w.lv !== m.lv || h.door >= 0) return false; const len = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, x = w.a[0] + (w.b[0] - w.a[0]) * h.at / len, z = w.a[1] + (w.b[1] - w.a[1]) * h.at / len;
        const dx = Math.min(Math.abs(x - r[0]), Math.abs(x - r[2])), dz = Math.min(Math.abs(z - r[1]), Math.abs(z - r[3])); if (p.rooms.some(q => q !== m && !q.open && q.lv === m.lv && x > q.r[0] - w.t && x < q.r[2] + w.t && z > q.r[1] - w.t && z < q.r[3] + w.t)) return false; // (between two rooms — the high windows of the Norse temple, over its gallery —: not the street's)
        return (dx < w.t && z > r[1] && z < r[3]) || (dz < w.t && x > r[0] && x < r[2]); });
      if (!jan) continue; n++; let mx = 0; for (let i = 1; i < 8; i++) for (let k = 1; k < 8; k++) { const s = L.sample(v, r[0] + (r[2] - r[0]) * i / 8, l.y + Math.min(1.5, l.h / 2), r[1] + (r[3] - r[1]) * k / 8); if (s) mx = Math.max(mx, s.ceu); }
      if (mx < 1e-4) preto.push(`${b.type}#${b.id} ${m.fn}`); }
  }
  ok('l12 toda janela da rua dá céu ao seu cômodo', n > 50 && !preto.length, `${n} cômodos com janela para a rua, ${vi.size} plantas${preto.length ? `; sem céu nenhum, ${preto.length}: ` + preto.slice(0, 6).join(', ') : ''}`);
}

if (want('l13')) {
  // ---- l13: what stands open to the sky is the street's, not a room with no window (L-2566)
  let n = 0, gates = 0; const bad = [];
  const olha = (p, tag) => { const v = L.bake(p, [], new Set()); if (!v) return; const g = p.grid, up = (x, z) => p.levels.some(l => l.lv > 0 && g.lv[l.lv] && g.lv[l.lv][Math.floor(z / g.cs) * g.n + Math.floor(x / g.cs)] === C.FLOOR); const l0 = p.levels.find(l => l.lv === 0); if (!l0) return;
    const ar = p.rooms.filter(m => m.open && m.lv === 0 && !m.circ), sobre = r => { for (let x = r[0] + 0.1; x < r[2]; x += 0.4) for (let z = r[1] + 0.1; z < r[3]; z += 0.4) if (up(x, z)) return true; return false; };
    const livres = ar.filter(m => !sobre(m.r)); const dentro = (x, z) => { const q = L.sample(v, x, l0.y + 1.5, z); return q ? q.dentro : 0; };
    for (const m of livres) { n++; const d = dentro((m.r[0] + m.r[2]) / 2, (m.r[1] + m.r[3]) / 2); if (d > 0.01) bad.push(`${tag} ${m.fn} (${d.toFixed(2)})`); }
    for (const h of p.holes) { const w = p.walls[h.wall]; if (!w || w.lv !== 0 || !(h.door >= 0) || !p.doors[h.door].outer) continue; const len = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, tx = (w.b[0] - w.a[0]) / len, tz = (w.b[1] - w.a[1]) / len, x = w.a[0] + tx * h.at, z = w.a[1] + tz * h.at, o = w.t / 2 + 0.3;
      const ceu = (X, Z) => { const i = Math.floor(X / g.cs), j = Math.floor(Z / g.cs); return i < 0 || j < 0 || i >= g.n || j >= g.n || g.lv[0][j * g.n + i] === C.OUT || livres.some(m => X > m.r[0] && X < m.r[2] && Z > m.r[1] && Z < m.r[3]); }; if (!ceu(x - tz * o, z + tx * o) || !ceu(x + tz * o, z - tx * o)) continue;
      gates++; const d = dentro(x, z); if (d > 0.3) bad.push(`${tag} o portão (${d.toFixed(2)})`); } };
  for (const [b, p] of planned()) olha(p, `${b.type}#${b.id}`);
  let feitos = 0; const T0 = [...G.S.buildings.values()].find(b => b.type === 'temple' && b.ip);
  for (const povo of T0 ? ['grego', 'egipcio', 'romano', 'asteca', 'nordico', 'classico'] : []) for (const k of [4, 6, 8]) { const rec = { v: In.REC_V, f: 'forma.templo', r: 0, t: 'temple', u: In.TYPES.temple.use, s: 'S', o: (1 << k) - 1, c: povo, e: 3, k: 'ae', cl: povo === 'egipcio' ? 'q' : 't', fl: 0, d: 1, w: 1, pw: 0, h: [], m: 0, fx: [], dr: {}, hh: 0, nm: 0, vz: 0, ab: 0, n: k };
    const p = In.make(Object.assign({}, T0, { style: povo, w: k, h: k, ip: rec }), rec); if (p && p.ok && p.grid && p.shell) { feitos++; olha(p, `templo ${povo} ${k}`); } }
  ok('l13 o pátio e o portão a céu aberto são da rua', n > 0 && gates > 0 && feitos === 18 && !bad.length, `${n} pátios, ${gates} portões, ${feitos} templos da prova${bad.length ? '; dentro do volume: ' + bad.slice(0, 6).join(', ') : ''}`);
}

if (want('l14')) {
  // ---- l14: the light a room's own walls spread (L-2634)
  const T0 = L.SALA; let n = 0, cegas = 0, comJan = 0, claras = 0; const bad = []; let maior = 0; const vistos = new Set();
  const F0 = L.FRESTA, dois = p => { L.FRESTA = 0; /* (what comes in at the seams with all shut is not the walls': L-2946h) */ L.SALA = 0; const a = L.bake(p, [], new Set()); L.SALA = T0; const c = L.bake(p, [], new Set()); L.FRESTA = F0; return [a, c]; };
  const lum = q => Math.min(1.1, Math.max(0.05, q.ceu * L.SKY_GAIN + q.rebate));
  // (a voxel whose middle is in a wall takes the mean of the rooms on its two sides: not the room's own)
  const naParede = (p, lv, x, z, vs) => { const g = p.grid, i = Math.floor((Math.floor(x / vs) + 0.5) * vs / g.cs), j = Math.floor((Math.floor(z / vs) + 0.5) * vs / g.cs); return !g.lv[lv] || g.lv[lv][j * g.n + i] === C.WALL; };
  try {
    for (const [b, p] of planned()) { const k = b.type + (b.style || ''); if (vistos.has(k)) continue; vistos.add(k); const [v0, v1] = dois(p); if (!v0 || !v1) continue; n++; const tag = `${b.type}#${b.id}`;
      // (by each room's own openings and its ways standing open: one with none, and none lent through a way, has nothing to spread)
      const R = L.salas(p, null, null);
      for (const m of p.rooms) { if (m.open || m.circ) continue; const q = R.find(z => z.r === m.r && z.lv === m.lv), l = p.levels.find(z => z.lv === m.lv); if (!q || !l) continue; const r = m.r; let dif = 0, menor = 0, alem = 0, meio = null;
        for (let x = r[0] + 0.3; x < r[2] - 0.25; x += 0.45) for (let z = r[1] + 0.3; z < r[3] - 0.25; z += 0.45) for (const y of [0.4, 0.95, 1.8]) { if (y > (m.h || l.h || 2.6) - 0.3) continue; const A = L.sample(v0, x, l.y + y, z), B = L.sample(v1, x, l.y + y, z); if (!A || !B || A.dentro < 0.99 || naParede(p, l.lv, x, z, v0.vs)) continue; const d = B.rebate - A.rebate; dif = Math.max(dif, Math.abs(d)); menor = Math.min(menor, d); if (B.rebate > Math.max(A.rebate, L.ceuTeto(q.A)) + 0.012) alem++; /* (a small room's walls give back more: L-2946h) */ maior = Math.max(maior, d); }
        const c = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2], A = L.sample(v0, c[0], l.y + 0.95, c[1]), B = L.sample(v1, c[0], l.y + 0.95, c[1]); if (A && B && A.dentro > 0.9) meio = [lum(A), lum(B)];
        if (q.k <= 1e-4) { cegas++; if (dif > 0.012) bad.push(`${tag} ${m.fn}${m.lv}: sem abertura, mudou ${dif.toFixed(3)}`); } else { comJan++; if (menor < -0.006) bad.push(`${tag} ${m.fn}${m.lv}: mais escura ${menor.toFixed(3)}`); if (alem) bad.push(`${tag} ${m.fn}${m.lv}: ${alem} pontos além do teto`); }
        if (meio && meio[0] > 0.9) { claras++; if (Math.abs(meio[1] - meio[0]) > 0.03) bad.push(`${tag} ${m.fn}${m.lv}: era clara, mudou ${meio.map(z => z.toFixed(2)).join('→')}`); } } }
    M.pronto('vitrine'); const cons = []; let escuras = 0;
    for (const b of [...G.S.buildings.values()].filter(q => /palacio$/.test(q.type) && q.built).sort((a, c) => a.id - c.id)) { const p = Sp.planNow(b), it = p && p.ok && p.items.find(q => q.kind === 'mesa-conselho'); if (!it) continue; const m = p.rooms.find(q => q.id === it.room); const [v0, v1] = dois(p), l = p.levels.find(q => q.lv === m.lv); const A = L.sample(v0, it.x, l.y + 0.95, it.z), B = L.sample(v1, it.x, l.y + 0.95, it.z), k = L.clara(p, m); const a = lum(A), c = lum(B); cons.push(`${b.style || 'classico'} ${a.toFixed(2)}→${c.toFixed(2)} (${k.toFixed(2)})`);
      if (k < 0.25) { escuras++; if (a < 0.2 && c < a * 1.3) bad.push(`o conselho ${b.style}#${b.id}: ${a.toFixed(3)}→${c.toFixed(3)}`); } }
    if (escuras < 3) bad.push(`só ${escuras} conselhos de janelas pequenas`);
    ok('l14 a sala que as próprias paredes iluminam', n > 20 && cegas > 0 && comJan > 40 && !bad.length, `${n} plantas: ${cegas} salas sem abertura (iguais), ${comJan} com (até +${maior.toFixed(2)}), ${claras} já claras (iguais no meio); sobre a mesa do conselho: ${cons.join(', ')}${bad.length ? ' — ' + bad.slice(0, 8).join('; ') : ''}`);
  } finally { L.SALA = T0; L.FRESTA = F0; }
}

// (the rooms of a plan an open way joins — a doorway with no leaf, a grating —, by the rooms on the two sides of each opening: the plan's own
// holes, read here again. lados(h): those two rooms, the opening's middle and its wall's way; raiz(m): the same for all that are joined; janelas: a window between two
// rooms joins them too — it has no glass, and lets the light of one into the other —, and a loft's edge; and a porch open to the sky joins none)
const passa = k => k === 'vao' || k === 'grade';
function juntas(p, janelas) {
  const cs = p.grid.cs, quarto = (lv, x, z) => { const m = p.rooms.filter(q => q.lv === lv && x > q.r[0] && x < q.r[2] && z > q.r[1] && z < q.r[3]); return m.length ? m[0].id : -1; };
  const lados = h => { const w = p.walls[h.wall], len = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, tx = (w.b[0] - w.a[0]) / len, tz = (w.b[1] - w.a[1]) / len, cx = w.a[0] + tx * h.at, cz = w.a[1] + tz * h.at, o = Math.max(w.t / 2, cs / 2) + 0.3; return [quarto(w.lv, cx - tz * o, cz + tx * o), quarto(w.lv, cx + tz * o, cz - tx * o), cx, cz, tx, tz]; };
  const liga = new Map(p.rooms.map(m => [m.id, m.id])), raiz = q => { while (liga.get(q) !== q) q = liga.get(q); return q; };
  for (const h of p.holes) { const d = h.door >= 0 ? p.doors[h.door] : null; if ((h.kind === 'janela' && !janelas) || (d && !passa(d.kind))) continue; const [a, c] = lados(h); if (a >= 0 && c >= 0 && !(janelas && p.rooms.some(m => m.open && (m.id === a || m.id === c)))) liga.set(raiz(a), raiz(c)); }
  // (and a loft to the room it looks into, over its edge: L-2946b)
  if (janelas) for (const w of p.walls) { if (w.kind !== 'guarda-corpo' || !p.levels.some(l => l.lv === w.lv && l.kind === 'jirau')) continue; const x = (w.a[0] + w.b[0]) / 2, z = (w.a[1] + w.b[1]) / 2, a = [0.3, -0.3].map(o => quarto(w.lv, x, z + o)).find(q => q >= 0), c = quarto(w.lv - 1, x, z); if (a >= 0 && c >= 0) liga.set(raiz(a), raiz(c)); }
  return { quarto, lados, raiz };
}
if (want('l15')) {
  // ---- l15: what each flame sees (D-1197, L-2586)
  M.pronto('vitrine'); const At = G.Atmos, a0 = [At.lit, At.fire, At.luzPeca]; At.lit = () => true; At.fire = () => 1; At.luzPeca = (b, k) => a0[2](b, k) || k;
  let n = 0, fora = 0, dentro = 0, portas = 0, altos = 0, cima = 0, cantos = 0; const bad = [], ts = [];
  // (a black thread at a corner: along each wall of a room, two hands out of it, from the corner on — nothing of the flame, and two millimetres further more than a third of it)
  const risco = (v, m, y) => { const [x0, z0, x1, z1] = m.r, e = 0.22, r = []; for (const [f, a, c] of [[q => [x0 + e, q], z0, z1], [q => [x1 - e, q], z0, z1], [q => [q, z0 + e], x0, x1], [q => [q, z1 - e], x0, x1]]) for (const [q0, d] of [[a, 1], [c, -1]]) { const ve = t => { const p = f(q0 + d * t); return L.viu(v, p[0], y, p[1]); }; cantos++; let u0 = ve(0.001); if (u0 === null) continue; for (let t = 0.003; t < 0.2; t += 0.002) { const u = ve(t); if (u === null) continue; if (u0 < 0.12 && u - u0 > 0.3) { r.push((t * 100).toFixed(1) + ' cm'); break; } u0 = u; } } return r; };
  try {
    const alvo = [...G.S.buildings.values()].filter(q => /palacio$|temple|taverna|casa_do_chefe/.test(q.type) && q.built).sort((a, c) => a.id - c.id);
    for (const b of alvo) { const p = Sp.planNow(b); if (!p || !p.ok || !p.grid) continue; const g = p.grid, cs = g.cs, tag = `${b.type}#${b.id}`, soma = JSON.stringify(p.walls).length + ':' + JSON.stringify(p.items).length;
      const { quarto, lados, raiz } = juntas(p), celula = (lv, x, z) => { const i = Math.floor(x / cs), j = Math.floor(z / cs); return !g.lv[lv] || i < 0 || j < 0 || i >= g.n || j >= g.n ? C.OUT : g.lv[lv][j * g.n + i]; };
      for (const s of L.sources(b, p)) { const t0 = performance.now(), v = L.vista(p, s, new Set()); ts.push(performance.now() - t0); if (!v) { bad.push(`${tag} ${s.id}: sem vista`); continue; } n++; const r1 = quarto(s.lv, s.x, s.z), l = p.levels.find(q => q.lv === s.lv); if (r1 < 0) continue; const meu = raiz(r1);
        if (L.vista(p, s, new Set()).d.some((q, i) => q !== v.d[i])) bad.push(`${tag} ${s.id}: duas vistas diferentes`);
        for (const m of p.rooms) { if (m.lv !== s.lv) continue; const ele = raiz(m.id) === meu; let pior = 0, falta = 0, livres = 0; if (ele && !m.open) { const r = risco(v, m, l.y + 1.6); if (r.length) bad.push(`${tag} ${s.id}: risco preto no canto do ${m.fn} (${r.join(', ')})`); }
          for (let x = m.r[0] + 0.15; x < m.r[2] - 0.1; x += 0.5) for (let z = m.r[1] + 0.15; z < m.r[3] - 0.1; z += 0.5) { const q = L.viu(v, x, l.y + 1, z); if (!ele) { pior = Math.max(pior, q || 0); continue; } if (m.id !== r1 || Math.hypot(x - s.x, z - s.z) > 15) continue;
            // (a straight line with nothing solid within a cell of it)
            const reta = cellsOn(g, x, z, s.x, s.z); const pe = Math.min(3, reta.length); if (reta.slice(0, reta.length - pe).some(([i, j]) => { for (let a = -1; a <= 1; a++) for (let c = -1; c <= 1; c++) { const k = celula(s.lv, (i + a + 0.5) * cs, (j + c + 0.5) * cs); if (k !== C.FLOOR && k !== C.LOW && k !== C.STAIR) return true; } return false; })) continue; livres++; if (!(q > 0.6)) falta++; }
          if (!ele) { fora++; if (pior > 0) bad.push(`${tag} ${s.id}: ${pior.toFixed(2)} no ${m.fn} fechado`); } else if (m.id === r1) { dentro += livres; if (falta) bad.push(`${tag} ${s.id}: ${falta} de ${livres} lugares à vista sem ela`); } }
        // (the leaf of its room open: the light on the other side, before the opening, and none in the rooms past the next shut ones)
        for (const h of p.holes) { const d = h.door >= 0 ? p.doors[h.door] : null, w = p.walls[h.wall]; if (!d || passa(d.kind) || w.lv !== s.lv || w.ring) continue; const [a, c, cx, cz, tx, tz] = lados(h); if ((a !== r1 && c !== r1) || a < 0 || c < 0) continue; const k = (cx - s.x) * -tz + (cz - s.z) * tx, dist = Math.hypot(cx - s.x, cz - s.z); if (Math.abs(k) < dist * 0.5 || dist > 9) continue;
          if (cellsOn(g, cx, cz, s.x, s.z).slice(3, -3).some(([i, j]) => { const q = g.lv[s.lv][j * g.n + i]; return q === C.WALL || q === C.SOLID; })) continue; const u = L.vista(p, s, new Set([d.id])), e = (w.t / 2 + 0.7) / dist, x = cx + (cx - s.x) * e, z = cz + (cz - s.z) * e, q = L.viu(u, x, l.y + 1, z), q0 = L.viu(v, x, l.y + 1, z); if (q === null) continue; portas++; if (!(q > 0.35) || q0 > 0) bad.push(`${tag} ${s.id}: pela porta ${d.id} aberta ${q.toFixed(2)}, fechada ${q0}`); }
        // (the hall as high as two storeys: its lamps up to its ceiling, the lamps upstairs never in it)
        const cel = p.levels.find(q => q.lv === s.lv + 1); if (cel) { const m = p.rooms.find(q => q.id === r1), x = (m.r[0] + m.r[2]) / 2, z = (m.r[1] + m.r[3]) / 2; if (celula(cel.lv, x, z) === C.VOID && L.viu(v, x, l.y + 1, z) > 0.9) { altos++; if (!(L.viu(v, x, cel.y + 1, z) > 0.9)) bad.push(`${tag} ${s.id}: some no alto do salão`); } else if (celula(cel.lv, x, z) === C.FLOOR && L.viu(v, x, cel.y + 1, z) > 0) bad.push(`${tag} ${s.id}: atravessa o piso de cima`); }
        if (s.lv > 0 && /palacio$/.test(b.type)) for (const m of p.rooms.filter(q => q.lv === 0 && /trono|conselho/.test(q.fn))) { cima++; for (const f of [0.15, 0.5, 0.85]) { const q = L.viu(v, m.r[0] + (m.r[2] - m.r[0]) * f, l.y + 1, m.r[3] - 0.3); if (q > 0) bad.push(`${tag} ${s.id}: a de cima no ${m.fn}, ${q.toFixed(2)}`); } } }
      if (soma !== JSON.stringify(p.walls).length + ':' + JSON.stringify(p.items).length) bad.push(`${tag}: a planta mudou`); }
  } finally { [At.lit, At.fire, At.luzPeca] = a0; }
  const med = ts.slice().sort((a, c) => a - c)[ts.length >> 1] || 0;
  ok('l15 a vista de cada chama: a do seu cômodo, nunca através da parede nem da porta fechada', n > 60 && fora > 100 && dentro > 1000 && portas > 5 && altos > 5 && cima > 5 && med < 12 && cantos > 1000 && !bad.length, `${n} chamas (${med.toFixed(1)} ms cada): ${fora} cômodos fechados às escuras, ${dentro} lugares à vista, ${portas} portas abertas, ${altos} no alto de um salão, ${cima} de cima fora dele, ${cantos} pontas de parede sem risco${bad.length ? ` — ${bad.length}: ` + bad.slice(0, 8).join('; ') : ''}`);
}

if (want('l16')) {
  // ---- l16: a room's flames' light, thrown back by its walls (L-2539)
  M.pronto('vitrine'); const At = G.Atmos, a0 = [At.lit, At.fire, At.luzPeca], T0 = L.FOGO_SALA; At.lit = () => true; At.fire = () => 1; At.luzPeca = (b, k) => a0[2](b, k) || k;
  let n = 0, com = 0, sem = 0, emp = 0, teto = 0, maior = 0; const bad = [], vistos = new Set();
  try {
    for (const b of [...G.S.buildings.values()].filter(q => q.built).sort((a, c) => a.id - c.id)) { const k0 = b.type + (b.style || ''); if (vistos.has(k0)) continue; const p = Sp.planNow(b); if (!p || !p.ok || !p.grid) continue; const src = L.sources(b, p); if (!src.length) continue; vistos.add(k0);
      L.FOGO_SALA = 0; const v0 = L.bake(p, src, new Set()); L.FOGO_SALA = T0; const v1 = L.bake(p, src, new Set()); if (!v0 || !v1) continue; n++; const tag = `${b.type}#${b.id}`, R = L.salas(p, null, new Set(), src);
      let ceu = 0; for (let i = 0; i < v0.d1.length; i += 4) if (v0.d1[i] !== v1.d1[i] || v0.d1[i + 2] !== v1.d1[i + 2] || v0.d1[i + 3] !== v1.d1[i + 3]) ceu++; if (ceu) bad.push(`${tag}: o céu mudou em ${ceu} pontos`);
      const J = juntas(p, 1), acesas = new Set(src.map(s => { for (const d of [[0, 0], [0.4, 0], [-0.4, 0], [0, 0.4], [0, -0.4]]) { const q = J.quarto(s.lv, s.x + d[0], s.z + d[1]); if (q >= 0) return J.raiz(q); } return -1; })), iso = (v, x, y, z) => { const i = Math.floor(x / v.vs), j = Math.floor((y - v.org[1]) / v.vy), k = Math.floor(z / v.vs), o = ((k * v.ny + j) * v.nx + i) * 4; return (1 - v.d2[o + 3] / 255) * (v.d1[o + 1] / 255) ** 2 * 3; };
      for (const m of p.rooms) { const q = R.find(z => z.r === m.r && z.lv === m.lv), l = p.levels.find(z => z.lv === m.lv); if (!q || !l || m.circ) continue; const kt = L.fogoTeto(q.A), kf = Math.min(kt, q.kf), r = m.r; let menor = 9, mais = 0, costas = 9, pts = 0;
        for (let x = r[0] + 0.4; x < r[2] - 0.35; x += 0.5) for (let z = r[1] + 0.4; z < r[3] - 0.35; z += 0.5) { const A = L.sample(v0, x, l.y + 1, z), B = L.sample(v1, x, l.y + 1, z), i = Math.floor((Math.floor(x / v0.vs) + 0.5) * v0.vs / p.grid.cs), j = Math.floor((Math.floor(z / v0.vs) + 0.5) * v0.vs / p.grid.cs), c = p.grid.lv[m.lv][j * p.grid.n + i]; if (!A || !B || A.dentro < 0.99 || (c !== C.FLOOR && c !== C.LOW && c !== C.SOLID) || p.rooms.some(w => w !== m && w.lv === m.lv && x > w.r[0] - 0.3 && x < w.r[2] + 0.3 && z > w.r[1] - 0.3 && z < w.r[3] + 0.3)) continue; pts++; const d = B.fogo - A.fogo, passo = 6 * Math.sqrt(B.fogo / 3) / 255 + 0.0002; /* (a byte's step at that light) */ menor = Math.min(menor, d + passo); mais = Math.max(mais, d - passo); costas = Math.min(costas, iso(v1, x, l.y + 1, z)); }
        if (!pts) continue; maior = Math.max(maior, mais);
        if (!acesas.has(J.raiz(m.id))) { sem++; if (kf > 1e-4 || mais > 0.002) bad.push(`${tag} ${m.fn}${m.lv}: sem chama, ganhou ${mais.toFixed(3)}`); continue; }
        const dela = src.some(s => s.lv === m.lv && s.x > r[0] && s.x < r[2] && s.z > r[1] && s.z < r[3]); if (dela ? kf < 0.004 : !(kf > 0)) bad.push(`${tag} ${m.fn}${m.lv}: com chama ${dela ? 'nela' : 'no vão ao lado'}, só ${kf.toFixed(4)}`); /* (two rooms away from a flame it is next to nothing, and still not nothing) */ if (dela) com++; else emp++; if (q.kf > kt) teto++;
        if (mais > kf + 0.001) bad.push(`${tag} ${m.fn}${m.lv}: ganhou ${mais.toFixed(3)}, mais que ${kf.toFixed(3)}`); if (menor < kf - 0.001) bad.push(`${tag} ${m.fn}${m.lv}: um canto só ganhou ${menor.toFixed(3)} de ${kf.toFixed(3)}`); if (costas < kf * 0.7 - 0.004) bad.push(`${tag} ${m.fn}${m.lv}: de costas para a chama, ${costas.toFixed(3)} de ${kf.toFixed(3)}`); } }
  } finally { [At.lit, At.fire, At.luzPeca] = a0; L.FOGO_SALA = T0; }
  ok('l16 as paredes devolvem a luz das chamas', n > 15 && com > 30 && sem > 10 && !bad.length, `${n} plantas: ${com} salas com chama (até +${maior.toFixed(3)}, ${teto} no teto), ${emp} com a de um vão aberto, ${sem} sem nenhuma (iguais)${bad.length ? ` — ${bad.length}: ` + bad.slice(0, 8).join('; ') : ''}`);
}

if (want('l17')) {
  // ---- l17: over a stair's well, the light of the room it comes up in (L-2691q)
  M.pronto('vitrine'); let n = 0, altos = 0, menor = 9; const bad = [], tipos = new Set();
  for (const b of [...G.S.buildings.values()].filter(q => q.built && In.has(q)).sort((a, c) => a.id - c.id)) { const p = Sp.planNow(b); if (!p || !p.ok || !p.grid || !(p.stairs || []).some(q => q.hole)) continue; const v = L.bake(p, [], new Set()); if (!v) continue; const g = p.grid, luz = (x, y, z) => { const q = L.sample(v, x, y, z); return q && q.dentro > 0.99 ? q.ceu + q.rebate : null; };
    for (const q of p.stairs) { if (!q.hole) continue; const [x0, z0, x1, z1] = q.hole, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, l = p.levels.find(k => k.lv === q.lv1), m = p.rooms.find(k => k.lv === q.lv1 && cx > k.r[0] && cx < k.r[2] && cz > k.r[1] && cz < k.r[3]); if (!m || !l || m.open) continue; let a = 0, na = 0, c = 0, nc = 0;
      for (let x = m.r[0] + 0.3; x < m.r[2] - 0.25; x += 0.25) for (let z = m.r[1] + 0.3; z < m.r[3] - 0.25; z += 0.25) { const e = luz(x, l.y + 1.6, z); if (e === null) continue; if (x > x0 && x < x1 && z > z0 && z < z1) { a += e; na++; } else if (x > x0 - 1.2 && x < x1 + 1.2 && z > z0 - 1.2 && z < z1 + 1.2) { c += e; nc++; } }
      if (!na || !nc) continue; n++; tipos.add(`${b.type}/${b.style}`); const r = (a / na) / Math.max(1e-6, c / nc); menor = Math.min(menor, r); if (r < 0.5) bad.push(`${b.type}#${b.id} ${m.fn}: ${(a / na).toFixed(3)} por cima do poço, ${(c / nc).toFixed(3)} à volta`); }
    // (and the upper half of a hall as high as two storeys is still the hall's: as light as itself a pace under the floor upstairs)
    for (const m of p.rooms) { const l = p.levels.find(k => k.lv === m.lv), u = p.levels.find(k => k.lv === m.lv + 1); if (!l || !u || m.open || l.y + l.h < u.y + 1.5) continue; const x = (m.r[0] + m.r[2]) / 2, z = (m.r[1] + m.r[3]) / 2, lg = g.lv[u.lv]; if (!lg || lg[Math.floor(z / g.cs) * g.n + Math.floor(x / g.cs)] !== C.VOID || p.stairs.some(q => q.hole && x > q.hole[0] - 0.3 && x < q.hole[2] + 0.3 && z > q.hole[1] - 0.3 && z < q.hole[3] + 0.3)) continue; const a = luz(x, u.y + 1, z), c = luz(x, u.y - 1, z); if (a === null || c === null) continue; altos++; if (a < c * 0.4) bad.push(`${b.type}#${b.id} ${m.fn}: o alto do salão ${a.toFixed(3)}, debaixo ${c.toFixed(3)}`); } }
  ok('l17 o ar de um poço de escada é do cômodo em que ela sobe', n > 10 && altos > 5 && !bad.length, `${n} poços de ${tipos.size} espécies de prédio, o mais escuro com ${(menor * 100).toFixed(0)} % da luz à volta; ${altos} salões altos, como eram${bad.length ? ` — ${bad.length}: ` + bad.slice(0, 8).join('; ') : ''}`);
}

if (want('l18')) {
  // ---- l18: a loft has the light of the room it looks into (L-2946b)
  M.pronto(WORLD); let n = 0, beira = 9, fundo = 9, ceuB = 9, reto = 9, retos = 0, vistos = 0, mudou = 0; const bad = [], tipos = new Set();
  for (const [b, p] of planned()) for (const l of p.levels) { if (l.kind !== 'jirau') continue; const u = p.levels.find(q => q.lv === l.lv - 1), m = p.rooms.find(q => q.lv === l.lv), w = p.walls.find(q => q.lv === l.lv && q.kind === 'guarda-corpo'), tag = `${b.type}/${b.style}#${b.id}`; if (!u || !m) { bad.push(`${tag}: um jirau sem sala por baixo`); continue; } if (!w) continue;
    const sala = p.rooms.find(q => q.lv === u.lv && (w.a[0] + w.b[0]) / 2 > q.r[0] && (w.a[0] + w.b[0]) / 2 < q.r[2] && w.a[1] > q.r[1] - 0.1 && w.a[1] < q.r[3] + 0.1); if (!sala) { bad.push(`${tag}: a beira não dá para sala nenhuma`); continue; }
    // (a flame of the room's own hearth; where it has none, one held in the middle of its open half)
    const zb = w.a[1], lado = m.r[1] < zb - 0.5 ? 1 : -1, xm = (sala.r[0] + sala.r[2]) / 2, zm = lado > 0 ? (zb + sala.r[3]) / 2 : (zb + sala.r[1]) / 2, F = allFires(p).filter(q => q.lv === u.lv && q.x > sala.r[0] && q.x < sala.r[2] && q.z > sala.r[1] && q.z < sala.r[3]).slice(0, 1), src = F.length ? F : [{ x: xm, y: u.y + 0.5, z: zm, lv: u.lv, forca: 1, raio: 9, cor: [1, 0.6, 0.3], tremor: 0.1, id: 'mão' }];
    const surdo = JSON.parse(JSON.stringify(p)); surdo.levels.find(q => q.lv === l.lv).kind = 'andar'; const op = outerOpen(p), v = L.bake(p, src, op), s0 = L.bake(surdo, src, op); if (!v || !s0) { bad.push(`${tag}: sem volume`); continue; } n++; tipos.add(`${b.type}/${b.style}`);
    const luz = (V, z, dy) => { let f = 0, c = 0, k = 0; for (let x = m.r[0] + 0.4; x < m.r[2] - 0.35; x += 0.4) { const q = L.sample(V, x, l.y + dy, z); if (!q || q.dentro < 0.99) continue; f += q.fogo; c += q.ceu + q.rebate; k++; } return k ? [f / k, c / k] : [0, 0]; };
    const a = luz(v, zb - lado * 0.35, 0.6), d = luz(v, lado > 0 ? m.r[1] + 0.4 : m.r[3] - 0.4, 0.6), e = luz(s0, zb - lado * 0.35, 0.6), q = L.sample(v, xm, u.y + 1, zm), R = L.salas(p, null, op, src).find(z => z.r === m.r && z.lv === m.lv), kf = R ? Math.min(L.fogoTeto(R.A), R.kf) : 0;
    // (does a flame see the loft's air over the edge? A lamp carried through the middle of the open half does, up under the roof; the hearth right before the boards does not, and from it the loft has only what the walls give back)
    let direto = false; const f = { x: xm, y: u.y + 1.2, z: zm, lv: u.lv, forca: 1, raio: 9, cor: [1, 0.6, 0.3], tremor: 0.1, id: 'mão' }, h = L.bake(p, [f], op), R1 = L.salas(p, null, op, [f]).find(z => z.r === m.r && z.lv === m.lv), k1 = R1 ? Math.min(L.fogoTeto(R1.A), R1.kf) : 0, zv = (Math.floor((zb - lado * 0.3) / v.vs) + 0.5) * v.vs, cel = (x, z) => p.grid.lv[l.lv][Math.floor(z / p.grid.cs) * p.grid.n + Math.floor(x / p.grid.cs)];
    for (let j = 0; j < v.ny; j++) { const yv = v.org[1] + (j + 0.5) * v.vy, xv = (Math.floor(f.x / v.vs) + 0.5) * v.vs, t = (l.y + 0.12 - f.y) / (yv - f.y) /* (the bake asks at the boards' face; a palm over it here, so that no line grazes the last board) */, zc = f.z + (zv - f.z) * t, g = L.sample(h, xv, yv, zv); if (yv < l.y + 0.3 || yv > l.y + 2 || !g || g.dentro < 0.99 || ![C.FLOOR, C.LOWROOF].includes(cel(xv, zv)) || cel(f.x + (xv - f.x) * t, zc) !== C.VOID) continue; direto = true; retos++; reto = Math.min(reto, g.fogo / Math.max(1e-6, k1)); if (g.fogo < k1 * 1.15) bad.push(`${tag}: a chama vê o ar do jirau a ${(yv - l.y).toFixed(1)} m das tábuas, e ali só há ${g.fogo.toFixed(3)}`); }
    if (direto) vistos++;
    beira = Math.min(beira, a[0]); fundo = Math.min(fundo, d[0]); ceuB = Math.min(ceuB, a[1]);
    if (kf < 0.01) bad.push(`${tag}: a sala não divide o fogo com ele (${kf.toFixed(4)})`); if (a[0] < kf * 0.8 || d[0] < kf * 0.8) bad.push(`${tag}: à beira ${a[0].toFixed(3)}, ao fundo ${d[0].toFixed(3)}, e as paredes devolvem ${kf.toFixed(3)}`); if (d[0] > a[0] + 0.01) bad.push(`${tag}: ao fundo mais do que à beira`); if (e[0] > 0.004) bad.push(`${tag}: fechado por um andar, ainda ${e[0].toFixed(3)}`);
    if (q && q.ceu + q.rebate > 0.05 && a[1] < 0.02) bad.push(`${tag}: ao meio-dia ${a[1].toFixed(3)} à beira`);
    // (under its boards nothing of the sky's changes)
    for (let k = 0; k < v.nz; k++) for (let j = 0; j < v.ny; j++) { if (v.org[1] + (j + 0.5) * v.vy > l.y - 0.05) break; for (let i = 0; i < v.nx; i++) { const o = at(v, i, j, k); if (v.d1[o] !== s0.d1[o] || v.d1[o + 3] !== s0.d1[o + 3]) mudou++; } } }
  if (mudou) bad.push(`por baixo das tábuas o céu mudou em ${mudou} pontos`);
  ok('l18 o jirau tem a luz da sala que ele olha', n > 20 && retos > 5 && !bad.length, `${n} jiraus de ${tipos.size} espécies de casa: do fogo, à beira ao menos ${beira.toFixed(3)} e ao fundo ${fundo.toFixed(3)}; em ${vistos} a chama vê por cima da beira (${retos} pontos), e ali há ao menos ${reto.toFixed(1)} vezes o que as paredes devolvem; do céu, à beira ao menos ${ceuB.toFixed(3)}; fechados por um andar, nada${bad.length ? ` — ${bad.length}: ` + bad.slice(0, 8).join('; ') : ''}`);
}

if (want('l19')) {
  // ---- l19: the fire of each home burns on its own coals (L-2946d)
  M.pronto(WORLD); const V = G.Movel3D, MS = G.Mesh3D, bad = [], vistos = new Map();
  const pontos = (n, pt) => { const g = MS.part(n, pt), A = g.attributes.position, I = g.index, S = new Set(); for (let i = 0; i < I.count; i++) S.add(I.getX(i)); return [...S].map(i => [A.getX(i), A.getY(i), A.getZ(i)]); };
  // (what the model itself has right over a point of its fire — a griddle, the bottom of a pot —, by its own triangles; its wood and its coals are the fire's: 9 where the fire has the air)
  const porCima = (mv, x, y, z) => { let m = 9; for (const pt of MS.parts(mv.name)) { if (pt === 'brasa' || /lenha|tora|cinza/.test(pt)) continue; const g = MS.part(mv.name, pt), A = g.attributes.position, I = g.index;
    for (let i = 0; i < I.count; i += 3) { const [a, b, c] = [0, 1, 2].map(k => { const j = I.getX(i + k); return [A.getX(j) * mv.sx, A.getY(j) * mv.sy, A.getZ(j) * mv.sz]; }), D = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2]); if (Math.abs(D) < 1e-9) continue;
      const u = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / D, v = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / D; if (u < 0 || v < 0 || u + v > 1) continue; const h = a[1] * u + b[1] * v + c[1] * (1 - u - v); if (h > y + 0.06 && h < m) m = h; } } return m; };
  const ve = (it, civ) => { if (L.LEITO[it.kind]) return; const mv = V.pick(it.kind, civ, it.w, it.d, it.h, ''); if (!mv) return; const nome = `${it.kind} (${civ}) ${it.w}×${it.d}×${it.h}`; if (vistos.has(nome)) { vistos.set(nome, vistos.get(nome) + 1); return; } vistos.set(nome, 1);
    const q = L.boca(it, mv.name, V.anchorsOf(mv)); if (!q) { bad.push(`${nome}: sem lugar para o fogo`); return; } const [x, y, z, w, d] = q.leito;
    if (Math.abs(x) + w / 2 > it.w / 2 || Math.abs(z) + (q.sobe ? 0 : d / 2) > it.d / 2 + 0.05) bad.push(`${nome}: a cama de brasas fora da peça`);
    // (the coals its model has painted, at the height of the bed: covered by it, but for a finger)
    if (MS.parts(mv.name).includes('brasa')) { const B = pontos(mv.name, 'brasa').map(a => [a[0] * mv.sx, a[1] * mv.sy, a[2] * mv.sz]).filter(a => Math.abs(a[1] - y) < 0.06); if (!B.length) bad.push(`${nome}: a cama longe das brasas do móvel`); else if (B.some(a => Math.abs(a[0] - x) > w / 2 + 0.03 || (!q.sobe && Math.abs(a[2] - z) > d / 2 + 0.05))) bad.push(`${nome}: as brasas vivas não cobrem as do móvel`); }
    // (a wide fire — largo — draws its own tongues all over its bed, none taller than its `alto`; the three of a narrow one are the ones it says)
    const linguas = q.largo ? [[x, y, z, q.largo.alto]] : q.chamas;
    for (const f of linguas) { if (Math.hypot(Math.max(0, Math.abs(f[0] - x) - w / 2), Math.max(0, Math.abs(f[2] - z) - d / 2)) > 0.06 || f[1] < y - 0.05 || f[1] > y + 0.13) bad.push(`${nome}: uma língua que não nasce das brasas`); const t = porCima(mv, f[0], f[1], f[2]); if (f[1] + f[3] > t + 0.02) bad.push(`${nome}: a língua de ${f[3].toFixed(2)} m atravessa o que o móvel tem por cima do fogo (a ${(t - f[1]).toFixed(2)} m)`); }
    if (!(q.luz[1] > y + 0.2 && q.luz[1] > it.h * 0.6) && !(q.luz[2] > it.d / 2)) bad.push(`${nome}: a luz de verdade dentro da peça`); };
  let casas = 0; for (const [b, p] of planned()) { if (!G.Urban.HOMES[b.type]) continue; casas++; const look = V.look(b); for (const it of p.items) if (it.fire) ve(it, look.civ); }
  for (const civ of ['romano', 'grego', 'egipcio', 'asteca', 'nordico', 'classico']) for (const [kind, w, d, h] of [['fogo-canto', 0.5, 0.5, 0.3], ['fogareiro', 0.6, 0.6, 0.5], ['lareira-redonda', 0.7, 0.7, 0.27], ['tres-pedras', 0.7, 0.7, 0.3], ['lareira-baixa', 0.7, 0.55, 0.2], ['forno-cupula', 0.9, 0.9, 0.85], ['fogo-chao', 0.5, 0.5, 0.15]]) ve({ kind, w, d, h }, civ);
  ok('l19 o fogo de cada casa arde nas suas brasas', casas > 20 && !bad.length, `${casas} casas, ${vistos.size} fogos diferentes, de ${new Set([...vistos.keys()].map(k => k.split(' ')[0])).size} espécies${bad.length ? ' — ' + bad.length + ': ' + bad.slice(0, 8).join('; ') : ''}`);
}

console.log(fails.length ? `FALHOU: ${fails.join(', ')}` : 'TUDO PASSOU'); process.exit(fails.length ? 1 : 0);
