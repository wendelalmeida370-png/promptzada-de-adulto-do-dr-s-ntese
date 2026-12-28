// salao-trono: o salão do trono e a sala do conselho dos três palácios (planos/vitrine.md §6; D-1220 a D-1224) — em Node, um minuto e meio
// com a máquina livre (as plantas, s1 a s6, em vinte segundos):
//   node qa/salao-trono.js            ONLY=s1,s7 node qa/salao-trono.js     TAM=palacio_colossal ONLY=s7,s12 node qa/salao-trono.js
//   (o mundo vivido põe um palácio de cada povo, os três tamanhos por sua vez; TAM: todos daquele)
//   s1 as 72 plantas (os seis povos, os três tamanhos, os quatro lados): cada peça na medida do §6, contada do meio do salão
//   s2 os caminhos: um corpo de um metro do portal e das duas portas de lado ao pé do estrado e atrás das colunas; todo lugar alcançado
//   s3 o estrado: três degraus de 15 cm pela frente, os lados uma borda que não se anda, nem de baixo nem de cima
//   s4 quem governa sentado: no alto do estrado, virado para o salão; as colunas até o teto (as do nórdico até as águas do telhado)
//   s5 os lugares da audiência: livres, no chão, virados para o trono, o corredor aberto
//   s6 a sala do conselho: a mesa, a cabeceira de quem governa, os conselheiros virados para a mesa, um metro para andar
//   s7 o corpo pelas teclas: sobe e desce pelos degraus, sem pulo; senta no trono e levanta; do lado do estrado, atrás e diante de cada estátua, volta sempre à nave
//      (dentro de casa não há pulo: a borda do lado não se sobe nem se desce para o vão fechado atrás da estátua — L-2532)
//   s8 salvo no estrado e salvo no trono, abre no mesmo lugar e na mesma altura
//   s9 um save de antes: a planta de agora ao abrir, o verificador limpo, ninguém dentro de uma peça
//   s11 o 3D desenha cada peça das duas salas, no seu retângulo (sem o modelo, a caixa do FURN); as traves dos esteios do nórdico (L-2533)
//   s12 a audiência vivida: quem governa no trono de Estado, a cidade em pé e — numa das cidades vem muita gente — nos bancos da corte,
//       ninguém no estrado nem numa peça
//   s10 os fogos: os braseiros de Estado, as lâmpadas do estrado e o fogo do salão só com o que arde e alguém acordado, nas suas alturas
const T = require('./visual/tres-node.js'); // (the 3D's own files, for the light of inside: G.Luz3D)
const { G, M } = T.load();
const In = G.Interiors, Fo = G.Forma; const ONLY = (process.env.ONLY || '').split(',').filter(Boolean); const want = k => !ONLY.length || ONLY.includes(k);
const fails = []; const ok = (n, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | salao-trono ${n} | ${info}`); if (!c) fails.push(n); };
const some = l => l.slice(0, 4).join(' / ') + (l.length > 4 ? ` … (${l.length})` : ''); const f2 = x => (Math.round(x * 100) / 100).toFixed(2);
const POVOS = ['grego', 'romano', 'egipcio', 'nordico', 'asteca', 'classico'], LADOS = ['S', 'E', 'N', 'W'], PAL = [['palacio', 6], ['grande_palacio', 8], ['palacio_colossal', 10]];
// (the hall's own frame, §6's: x across from its middle, z down it toward the door, 0 at its middle)
const quadro = p => { const th = p.items.find(i => i.kind === 'trono-estado'); if (!th) return null; const hall = p.rooms[th.room].r; const f = [Math.round(Math.sin(th.ry)), Math.round(Math.cos(th.ry))], a = [f[1], -f[0]]; const c = [(hall[0] + hall[2]) / 2, (hall[1] + hall[3]) / 2];
  return { th, hall, f, a, W: Math.abs(a[0] * (hall[2] - hall[0]) + a[1] * (hall[3] - hall[1])), D: Math.abs(f[0] * (hall[2] - hall[0]) + f[1] * (hall[3] - hall[1])),
    de: (x, z) => [(x - c[0]) * a[0] + (z - c[1]) * a[1], (x - c[0]) * f[0] + (z - c[1]) * f[1]], para: (x, z) => [c[0] + a[0] * x + f[0] * z, c[1] + a[1] * x + f[1] * z] }; };
const no = (p, room, kind) => p.items.filter(i => i.room === room && (!kind || i.kind === kind));
const made = [];
if (['s1', 's2', 's3', 's4', 's5', 's6'].some(want)) {
  G.S = { villagers: new Map(), buildings: new Map(), dead: new Map(), settlements: new Map(), clock: 100, day: 3, time: 0.4, avatar: null, nextId: 1000, history: [], fire: new Float32Array(G.N * G.N), occ: new Int32Array(G.N * G.N) };
  let id = 96001; for (const [t, n] of PAL) for (const c of POVOS) for (const s of LADOS) {
    const b = { id: (id += 41), type: t, style: c, x: 8, y: 8, w: n, h: n, built: true };
    b.ip = { v: In.REC_V, f: 'forma.palacio', r: 0, t, u: In.TYPES[t].use, s, o: (1 << n) - 1, c, e: 3, k: 'ae', cl: c === 'egipcio' ? 'q' : 't', fl: 0, d: 1, w: 1, pw: 0, h: [], m: 0, fx: [], dr: {}, hh: 0, nm: 0, vz: 0, ab: 0, n };
    const p = In.makeFam(b, b.ip, 'forma.palacio'); G.S.buildings.set(b.id, b); made.push({ t, n, c, s, b, p, Q: quadro(p), tag: `${t}/${c}/${s}` }); }
}
// (solid to the walk of a body of radius r: the plan's own word, a point and its rim)
const pisa = (b, lv, x, z, r) => In.walk(b, lv, x, z, r);
// ---------------------------------------------------------------- s1
if (want('s1')) {
  const out = []; let pior = 0;
  for (const m of made) {
    const { p, Q, c } = m; const bad = w => out.push(`${m.tag}: ${w}`); if (!p.ok || !Q) { bad((p.errs || []).join('; ') || 'sem o trono de Estado'); continue; }
    if (Math.abs(Q.W - 14) > 0.02 || Math.abs(Q.D - 9.4) > 0.02) bad(`o salão de ${f2(Q.W)}×${f2(Q.D)}`);
    const quer = [['estrado-trono', [[0, -3.35]], 4.0, 2.7], ['trono-estado', [[0, -4.1]], 1.2, 1.0], ['coluna', [-4, -1.4, 1.2, 3.8].flatMap(z => [[-3.6, z], [3.6, z]]), c === 'nordico' ? 0.55 : 0.9, c === 'nordico' ? 0.55 : 0.9],
      ['estatua', [[-2.7, -2.75], [2.7, -2.75]], 0.9, 1.8], ['braseiro-estado', [[-3.6, -0.1], [3.6, -0.1]], 0.7, 0.7], ['lampadario', [[-1.75, -4.42], [1.75, -4.42]], 0.45, 0.45], ['banco-corte', [-3.3, -0.7].flatMap(z => [[-6.75, z], [6.75, z]]), 0.4, 2.4]];
    if (c === 'nordico') quer.push(['fogo-comprido', [[0, 0.9]], 1.0, 3.2]); if (c === 'classico') quer.push(['lar-redondo', [[0, 0.7]], 2.4, 2.4]);
    for (const [kind, at, w, d] of quer) { const l = no(p, Q.th.room, kind); if (l.length !== at.length) { bad(`${l.length} de ${kind} (${at.length})`); continue; }
      for (const [x, z] of at) { let q = null, e = 9; for (const it of l) { const [X, Z] = Q.de((it.r[0] + it.r[2]) / 2, (it.r[1] + it.r[3]) / 2); const k = Math.hypot(X - x, Z - z); if (k < e) { e = k; q = it; } } pior = Math.max(pior, e);
        if (e > 0.06) bad(`${kind} a ${f2(e)} m do lugar`); const A = Q.de(q.r[0], q.r[1]), B = Q.de(q.r[2], q.r[3]); if (Math.abs(Math.abs(A[0] - B[0]) - w) > 0.03 || Math.abs(Math.abs(A[1] - B[1]) - d) > 0.03) bad(`${kind} de ${f2(Math.abs(A[0] - B[0]))}×${f2(Math.abs(A[1] - B[1]))}`); } }
    const vig = (p.marks || []).filter(k => k.use === 'vigiar' && k.room === Q.th.room).flatMap(k => k.pts).map(q => Q.de(q.x, q.z)); if (vig.length !== 2 || vig.some(q => Math.abs(Math.abs(q[0]) - 2.6) > 0.06 || Math.abs(q[1] + 1.2) > 0.06)) bad(`a guarda em ${JSON.stringify(vig)}`);
    // (the wall behind the throne whole, 6.3 m of it; the front with its row over the portal)
    let fundo = 0, alto = 0; for (const h of p.holes) { if (h.kind !== 'janela') continue; const w = p.walls[h.wall]; if (w.lv !== 0) continue; const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; const q = Q.de(w.a[0] + (w.b[0] - w.a[0]) * h.at / L, w.a[1] + (w.b[1] - w.a[1]) * h.at / L); if (Math.abs(q[0]) > 7) continue;
      if (Math.abs(q[1] + 4.7) < 0.6 && Math.abs(q[0]) - h.w / 2 < 3.14) fundo++; if (Math.abs(q[1] - 4.7) < 0.6 && h.sill > (c === 'nordico' ? 2.8 : 5)) alto++; }
    if (fundo) bad(`${fundo} janelas atrás do trono`); if (alto < 2) bad(`${alto} janelas sobre o portal`);
  }
  ok('s1 as 72 plantas armadas, cada peça do salão na medida do §6, a parede atrás do trono inteira, a fila alta sobre o portal', !out.length, some(out) || `${made.length} plantas; a peça mais fora do lugar a ${f2(pior)} m`);
}
// ---------------------------------------------------------------- s2
if (want('s2')) {
  const out = []; let lug = 0;
  for (const m of made.filter(q => q.p.ok && q.Q)) {
    const { p, b, Q } = m; const st = 0.1, seen = new Set(), key = (i, j) => i * 1000 + j;
    // (a body a metre wide, by points 10 cm apart, from the portal — on one side a size and people, the four in turn: the hall is laid in its own frame, s1 —)
    if (LADOS[Math.floor(made.indexOf(m) / 4) % 4] === m.s) {
    const go = [[0, 4.1]]; const free = (x, z) => { const q = Q.para(x, z); for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; if (!pisa(b, 0, q[0] + Math.cos(a) * 0.42, q[1] + Math.sin(a) * 0.42, 0.05)) return false; } return pisa(b, 0, q[0], q[1], 0.05); };
    const I = x => Math.round((x + 7) / st), J = z => Math.round((z + 4.7) / st); const fila = [];
    const pushIf = (i, j) => { if (i < 0 || j < 0 || i > 140 || j > 94 || seen.has(key(i, j))) return; seen.add(key(i, j)); if (free(i * st - 7, j * st - 4.7)) { fila.push([i, j]); ok2.add(key(i, j)); } }; const ok2 = new Set();
    for (const [x, z] of go) pushIf(I(x), J(z)); for (let k = 0; k < fila.length; k++) { const [i, j] = fila[k]; pushIf(i + 1, j); pushIf(i - 1, j); pushIf(i, j + 1); pushIf(i, j - 1); }
    const chega = (x, z) => { for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) if (ok2.has(key(I(x) + i, J(z) + j))) return true; return false; };
    for (const [n, x, z] of [['o pé do estrado', 0, -1.3], ['a porta de um lado', -6.3, 2.5], ['a porta do outro', 6.3, 2.5], ['atrás das colunas', 4.6, -2.5], ['atrás das outras', -4.6, -2.5]]) if (!chega(x, z)) out.push(`${m.tag}: um metro não passa do portal a ${n}`);
    }
    // (every place of the hall and of the council's, where one stands, reached from the street)
    const W = In.walkField(p); const n = W.n; const perto = (lv, x, z) => { const D = W.D[lv]; let best = Infinity; for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const v = D[(Math.floor(z / In.CS) + j) * n + Math.floor(x / In.CS) + i]; if (v < best) best = v; } return best; };
    const cons = p.rooms.find(q => q.fn === 'conselho'); for (const it of p.items) { if (it.room !== Q.th.room && (!cons || it.room !== cons.id)) continue; const pe = it.spots.filter(q => !q.on && q.ok); for (const sp of it.spots) { if (sp.use === 'acesso') continue; lug++; if (!sp.ok) { out.push(`${m.tag}: ${it.kind} ${sp.use} sem corpo`); continue; } if (sp.on ? !pe.some(q => perto(it.lv, q.x, q.z) < Infinity) : !(perto(it.lv, sp.x, sp.z) < Infinity)) out.push(`${m.tag}: ${it.kind} ${sp.use} não alcançado`); } }
  }
  ok('s2 um metro do portal e das duas portas de lado ao estrado e atrás das colunas; todo lugar das duas salas alcançado da rua', !out.length, some(out) || `${lug} lugares em ${made.length} plantas`);
}
// ---------------------------------------------------------------- s3
if (want('s3')) {
  const out = [];
  for (const m of made.filter(q => q.p.ok && q.Q)) {
    const { p, Q } = m; const y = (x, z) => { const q = Q.para(x, z); return In.hAt(p, 0, q[0], q[1]); }; const perfil = [-1.9, -2.15, -2.45, -2.8, -3.5].map(z => f2(y(0, z))).join(' '); if (perfil !== '0.00 0.15 0.30 0.45 0.45') out.push(`${m.tag}: a subida ${perfil}`);
    const L = (a, b) => In.stepsLine(p, 0, Q.para(...a), Q.para(...b)); if (!L([0, -1.2], [0, -2.9]) || !L([1.5, -1.2], [1.5, -2.9])) out.push(`${m.tag}: os degraus não se sobem`); if (L([2.6, -3.9], [1.2, -3.9]) || L([-2.6, -3.9], [-1.2, -3.9])) out.push(`${m.tag}: o lado do estrado se sobe andando`);
    // (at the foot of its sides the plan's walk goes nowhere: what the body asks before it goes down from the top, L-2532)
    { const R = p.reach && p.reach[0], g = p.grid; let n = 0; if (!R) out.push(`${m.tag}: a planta não diz onde se chega`); else for (const s of [-1, 1]) for (let x = 2.05; x < 2.3; x += 0.05) for (let z = -4.6; z < -2.62; z += 0.05) { const q = Q.para(x * s, z); if (R[Math.floor(q[1] / g.cs) * g.n + Math.floor(q[0] / g.cs)]) n++; } if (n) out.push(`${m.tag}: ${n} pontos ao pé do lado do estrado onde a planta anda`); }
    if (p.items.some(i => i.kind === 'estrado-trono' && i.solid)) out.push(`${m.tag}: o estrado é um obstáculo`);
    const sp = Q.th.spots.find(q => q.use === 'acesso'); if (!sp || sp.fy !== 0.45) out.push(`${m.tag}: o pé diante do trono a ${sp && sp.fy}`);
  }
  ok('s3 três degraus de 15 cm pela frente, os lados uma borda, o chão diante do trono a 0,45 m', !out.length, some(out) || `${made.length} estrados`);
}
// ---------------------------------------------------------------- s4
if (want('s4')) {
  const out = []; const alt = new Map();
  for (const m of made.filter(q => q.p.ok && q.Q)) {
    const { p, b, Q } = m; const q = Q.th.spots.findIndex(x => x.use === 'sentar'); const y = In.rootY(Q.th, Q.th.spots[q], 'sit'); const no0 = In.rootY(Object.assign({}, Q.th, { sobre: 0 }), Q.th.spots[q], 'sit'); if (Math.abs(y - no0 - 0.45) > 0.011) out.push(`${m.tag}: quem senta a ${f2(y)} m (${f2(no0)} no chão)`);
    const sp = Q.th.spots[q]; if (Math.abs(Math.sin(sp.ry) - Q.f[0]) > 0.02 || Math.abs(Math.cos(sp.ry) - Q.f[1]) > 0.02) out.push(`${m.tag}: o trono não olha para o salão`);
    if (!(G.Court.throneOf ? G.Court.throneOf(b) : In.ITEMS[Q.th.kind].as === 'trono')) out.push(`${m.tag}: a corte não acha o trono`);
    const l = p.levels.find(e => e.lv === 0); const pil = no(p, Q.th.room, 'coluna');
    if (m.c === 'nordico') { const g = (p.abertos || []).find(e => e.room === Q.th.room); if (!g) { out.push(`${m.tag}: o salão não é aberto`); continue; } for (const it of pil) { const t = l.y + it.h; for (const [x, z] of [[it.r[0], it.r[1]], [it.r[2], it.r[3]], [it.r[0], it.r[3]], [it.r[2], it.r[1]]]) if (t > In.wingUnder(g, x, z) + 0.02) out.push(`${m.tag}: um esteio fura o telhado`); if (In.wingUnder(g, it.x, it.z) - t > 0.45) out.push(`${m.tag}: um esteio a ${f2(In.wingUnder(g, it.x, it.z) - t)} m do telhado`); } }
    else for (const it of pil) if (Math.abs(it.h - l.h) > 0.011) out.push(`${m.tag}: uma coluna de ${it.h} sob um teto de ${l.h}`);
    alt.set(m.c, [...new Set(pil.map(i => f2(i.h)))].sort().join(','));
  }
  ok('s4 quem governa senta 0,45 m mais alto, virado para o salão; as colunas até o teto, os esteios até as águas', !out.length, some(out) || [...alt].map(([c, h]) => `${c} ${h}`).join('; '));
}
// ---------------------------------------------------------------- s5
if (want('s5')) {
  const out = []; let min = 99;
  for (const m of made.filter(q => q.p.ok && q.Q)) {
    const { p, b, Q } = m; const pts = (p.marks || []).filter(k => k.use === 'audiencia' && k.room === Q.th.room).flatMap(k => k.pts).filter(q => q.ok); min = Math.min(min, pts.length); if (pts.length < 38) out.push(`${m.tag}: ${pts.length} lugares`);
    for (const q of pts) { const [x, z] = Q.de(q.x, q.z); if (Math.abs(x) < 1.1) out.push(`${m.tag}: um lugar no corredor (${f2(x)}, ${f2(z)})`); if (In.hAt(p, 0, q.x, q.z)) out.push(`${m.tag}: um lugar no estrado`); if (!pisa(b, 0, q.x, q.z, 0.3)) out.push(`${m.tag}: um lugar numa peça (${f2(x)}, ${f2(z)})`); if (Math.sin(q.ry) * Q.f[0] + Math.cos(q.ry) * Q.f[1] > -0.9) out.push(`${m.tag}: um lugar de costas para o trono`); }
    for (let i = 0; i < pts.length; i++) for (let j = 0; j < i; j++) if (Math.hypot(pts[i].x - pts[j].x, pts[i].z - pts[j].z) < 0.6) { out.push(`${m.tag}: dois lugares a menos de 0,6 m`); i = pts.length; break; }
  }
  ok('s5 os lugares da audiência: no chão, fora das peças e do corredor, virados para o trono, um corpo cada', !out.length, some(out) || `ao menos ${min} em pé em cada salão, mais dezesseis nos bancos da corte`);
}
// ---------------------------------------------------------------- s6
if (want('s6')) {
  const out = [], sum = new Map();
  for (const m of made.filter(q => q.p.ok)) {
    const { p, b } = m; const r = p.rooms.find(q => q.fn === 'conselho'); const T = r && no(p, r.id, 'mesa-conselho')[0]; if (!T) { out.push(`${m.tag}: sem a mesa do conselho`); continue; } const C = no(p, r.id, 'cadeira-alta');
    const cab = C.filter(i => i.spots.some(q => q.use === 'cabeceira' && q.ok)), con = C.filter(i => i.spots.some(q => q.use === 'conselho' && q.ok)); const larga = Math.min(r.r[2] - r.r[0], r.r[3] - r.r[1]) > 5; if (cab.length !== 1 || con.length !== (larga ? 12 : 4)) out.push(`${m.tag}: ${cab.length} cabeceira, ${con.length} conselheiros`);
    if (Math.abs(T.w - (larga ? 6 : 4)) > 0.03 || Math.abs(T.d - (larga ? 1.3 : 1.1)) > 0.03) out.push(`${m.tag}: a mesa de ${T.w}×${T.d}`);
    for (const c of C) { const s = c.spots.find(q => q.on); const to = [T.x - c.x, T.z - c.z]; const g = [Math.max(T.r[0] - c.x, 0, c.x - T.r[2]), Math.max(T.r[1] - c.z, 0, c.z - T.r[3])]; if (Math.hypot(...g) > 0.42) out.push(`${m.tag}: uma cadeira a ${f2(Math.hypot(...g))} m da mesa`); const nx = [T.r[0] > c.x ? 1 : T.r[2] < c.x ? -1 : 0, T.r[1] > c.z ? 1 : T.r[3] < c.z ? -1 : 0]; if (Math.sin(s.ry) * nx[0] + Math.cos(s.ry) * nx[1] < 0.9) out.push(`${m.tag}: uma cadeira de costas para a mesa`); void to; }
    if (!T.spots.some(q => q.use === 'conferir' && q.ok)) out.push(`${m.tag}: ninguém confere ao pé da mesa`); void b;
    // (its night, D-1302: a lamp stand at the ruler's back — one either side in the wide hall — and as many down the hall, each two metres or more from the others)
    const Lz = no(p, r.id, 'lampadario'), cc = C.find(i => i.spots.some(q => q.use === 'cabeceira')); if (Lz.length !== (larga ? 4 : 2)) out.push(`${m.tag}: ${Lz.length} lampadários no conselho`); else { if (cc && !Lz.some(q => Math.hypot(q.x - cc.x, q.z - cc.z) < 1.6)) out.push(`${m.tag}: nenhuma lâmpada às costas de quem governa`); for (const a of Lz) for (const e of Lz) if (a !== e && Math.hypot(a.x - e.x, a.z - e.z) < 1.9) out.push(`${m.tag}: duas lâmpadas juntas`); }
    sum.set(m.t, `mesa ${T.w}×${T.d}, ${con.length} conselheiros e a cabeceira, ${Lz.length} lampadários`);
  }
  ok('s6 a sala do conselho: a mesa, a cabeceira de quem governa, os conselheiros virados para ela, quem confere ao pé, os lampadários da noite', !out.length, some(out) || [...sum].map(q => q.join(' ')).join('; '));
}
// ---------------------------------------------------------------- the world: s7 to s11
// (a small new world, a palace founded by the god's hand in each people's capital: the body there, the saves, the drawing, the fires)
if (['s7', 's8', 's9', 's10', 's11', 's12'].some(want)) {
  // (the five civilizations and the people of none, the classic game's — as qa/visual/palco.js has them)
  { const assign = G.Civ.assign; G.Civ.assign = () => ['grego', 'egipcio', 'romano', 'asteca', 'nordico', null]; try { M.novo({ seed: 77, type: 'continente', size: 192, tribes: 6, temper: 'pacifico' }); } finally { G.Civ.assign = assign; } } let S = G.S; const Sp = G.Space, TL = Sp.TILE, Av = G.Avatar, IN = Av.input; const RDT = 1 / 30; const st = () => Av.state();
  const frame = () => { G.debug.step(RDT * Sp.TIME); Av.frame(RDT); }; const stop = () => { IN.mx = 0; IN.mz = 0; IN.run = false; IN.jump = false; };
  // (the three sizes in turn, a people each — two peoples a size —: the hall is the same in all — TAM=palacio|grande_palacio|palacio_colossal: every people in that one)
  const pals = []; { const ja = new Set(), TAM = process.env.TAM; for (const f of [...S.factions.values()].sort((a, c) => a.id - c.id)) { const cap = G.Fac.capitalOf(f.id); if (!cap || ja.has(f.civ)) continue; const t = TAM || PAL[ja.size % 3][0]; G.inSim++; let b; try { b = G.Village.handFound(cap, t, t, { built: true, R: 70 }); } finally { G.inSim--; } if (b) { ja.add(f.civ); pals.push(b); } } }
  if (pals.length !== POVOS.length) ok('os palácios de pé', false, `${pals.length} de ${POVOS.length} (${pals.map(b => b.ip.c + ' ' + b.type).join(', ')})`);
  const pos = b => { const p = Sp.planNow(b), Q = quadro(p), e = Sp.planEntry(b.id); return { b, p, Q, y0: e.y0 + (p.levels.find(l => l.lv === 0) || { y: 0 }).y + Sp.FLOOR_UP, para2: Q.para, W: (x, z) => { const q = Q.para(x, z); return [b.x * TL + q[0], b.y * TL + q[1]]; }, de: () => Q.de(st().X - b.x * TL, st().Z - b.y * TL) }; };
  const live = (b, x, z) => { const P = pos(b); if (G.Possess.body()) G.Possess.release('deus'); Av.detach(); const v = [...S.villagers.values()].filter(o => o.age >= 18 && o.age < 50 && !o.aboard && !o.jail && !o.captive && !o.inside && !o.sleeping && o.hp > 60 && G.Possess.can(o).ok).sort((a, c) => a.id - c.id)[0]; if (!v) return null;
    G.inSim++; try { G.Vg.endTask(v); const q = P.W(x, z); v.inside = b.id; v.x = q[0] / TL; v.y = q[1] / TL; v.path = null; v.moving = false; v.hunger = 5; v.energy = 95; } finally { G.inSim--; } if (!G.Possess.take(v).ok) return null; G.inSim++; { const q = P.W(x, z); v.inside = b.id; v.x = q[0] / TL; v.y = q[1] / TL; } G.inSim--; S.avatar.lv = 0; S.avatar.via = b.id; Av.attach(v, 0); stop(); for (let k = 0; k < 4; k++) frame(); P.v = v; return P; };
  // (the stick held toward a point of the hall: until there, or stopped for half a second; jump: pressed when the feet stop)
  const anda = (P, x, z, jump) => { const T = P.W(x, z); let still = 0, top = -9, air = 0, passo = 0, yP = st().Y, last = [st().X, st().Z], pulou = 0; for (let k = 0; k < 500; k++) { const dx = T[0] - st().X, dz = T[1] - st().Z; if (Math.hypot(dx, dz) < 0.15) break; IN.camYaw = Math.atan2(dz, dx); IN.mz = 1; frame(); IN.jump = false; if (st().loco === 'air') air++; else { passo = Math.max(passo, Math.abs(st().Y - yP)); } yP = st().Y; top = Math.max(top, st().Y);
      if (Math.hypot(st().X - last[0], st().Z - last[1]) < 0.004) { if (++still === 12 && jump && pulou < 3) { IN.jump = true; pulou++; still = 0; } if (still > 20) break; } else still = 0; last = [st().X, st().Z]; } stop(); for (let q = 0; q < 8; q++) frame(); return { d: Math.hypot(T[0] - st().X, T[1] - st().Z), top, air, passo, pulou }; };
  if (want('s7')) {
    const out = [], sum = [];
    for (const b0 of pals) { const b = S.buildings.get(b0.id); const bad = w => out.push(`${b.ip.c}: ${w}`); let P = live(b, 0, -0.95); if (!P) { bad('ninguém para o corpo'); continue; } const h = () => st().Y - P.y0;
      if (Math.abs(h()) > 0.02) bad(`no salão a ${f2(h())} m`);
      const a = anda(P, 0, -2.95); if (a.d > 0.3 || a.air || Math.abs(h() - 0.45) > 0.02 || a.passo > 0.17) bad(`a subida: a ${f2(a.d)} m do alto, ${f2(h())} m, ${a.air} quadros no ar, o maior passo ${f2(a.passo)}`);
      // (the verb of the place, before the throne: seated, the root the plan's; up again on the dais)
      { G.Interact.frame && G.Interact.frame(); const cand = G.Interiors.freeNear(b, 0, st().X - b.x * TL, st().Z - b.y * TL, 2.4).find(q => q.it.kind === 'trono-estado' && q.use === 'sentar'); if (!cand) bad('o trono livre não é oferecido'); else { const pl = cand; pl.at = In.standFor(b, pl, st().X - b.x * TL, st().Z - b.y * TL); G.inSim++; let u; try { u = G.Possess.use(P.v, b, pl); } finally { G.inSim--; } if (!u) bad('o corpo não toma o trono'); else { Av.seatAt(b, pl); for (let k = 0; k < 30; k++) frame(); const q = Av.seatNow(); const y = h(); if (!q || Math.abs(y - pl.y) > 0.03) bad(`sentado a ${f2(y)} m (o lugar: ${f2(pl.y)})`); sum.push(`${b.ip.c} sentado a ${f2(y)} m`);
        if (want('s8')) { M.salvarCarregar(); S = G.S; const w = G.Possess.body(); Av.attach(w, 0); for (let k = 0; k < 6; k++) frame(); const y2 = h(); ok(`s8 ${b.ip.c}: salvo no trono, abre no trono`, !!Av.seatNow() && Math.abs(y2 - y) < 0.03 && w.inside === b.id, `a ${f2(y2)} m, ${st().loco}`); P.v = w; }
        IN.camYaw = Math.atan2(P.W(0, 0)[1] - st().Z, P.W(0, 0)[0] - st().X); IN.mz = 1; for (let k = 0; k < 12; k++) frame(); stop(); for (let k = 0; k < 8; k++) frame(); if (Av.seatNow() || st().loco !== 'ground' || h() < -0.02 || h() > 0.47) bad(`de pé: ${st().loco} a ${f2(h())} m`); } } }
      if (want('s8')) { P = live(S.buildings.get(b.id), 0.9, -2.75); M.salvarCarregar(); S = G.S; const w = G.Possess.body(); if (w) { Av.attach(w, 0); for (let k = 0; k < 6; k++) frame(); } const q = P.de(); ok(`s8 ${b.ip.c}: salvo no alto do estrado, abre ali`, !!w && w.inside === b.id && Math.hypot(q[0] - 0.9, q[1] + 2.75) < 0.2 && Math.abs(st().Y - P.y0 - 0.45) < 0.02, w ? `em ${f2(q[0])}, ${f2(q[1])} a ${f2(st().Y - P.y0)} m` : 'sem corpo'); }
      P = live(S.buildings.get(b.id), 0.9, -2.75); const d = anda(P, 0.9, -1.0); if (d.d > 0.3 || Math.abs(st().Y - P.y0) > 0.02) bad(`a descida: ${f2(st().Y - P.y0)} m`);
      // (its sides, D-1220: off the top toward the nook behind each statue, at a walk and at a run, and round the statue's front — the body
      // always comes back to the nave on its own feet; found in the nook — a
      // game of before —, it is put where one walks out)
      for (const m of [-1, 1]) { const nave = w => { anda(P, 0.9 * m, -2.9); anda(P, 0.9 * m, -1.0); const f = anda(P, 2.2 * m, 0.9); if (f.d > 0.4 || Math.abs(st().Y - P.y0) > 0.02) bad(`${w}, lado ${m}: preso em ${P.de().map(f2)} a ${f2(st().Y - P.y0)} m (${st().block})`); };
        P = live(S.buildings.get(b.id), 0.9 * m, -2.9); anda(P, 1.4 * m, -3.75); anda(P, 2.65 * m, -4.1); nave('atrás da estátua');
        if ((m > 0) === (pals.indexOf(b0) % 2 > 0)) { P = live(S.buildings.get(b.id), 2.6 * m, -4.1); nave('achado no vão'); continue; } // (the rest on one side each, in turn)
        P = live(S.buildings.get(b.id), 0.6 * m, -3.2); anda(P, 1.3 * m, -3.8); IN.run = true; anda(P, 2.65 * m, -3.9); nave('a correr');
        P = live(S.buildings.get(b.id), 1.5 * m, -2.45); anda(P, 2.6 * m, -1.35); nave('diante da estátua'); } }
    ok('s7 o corpo sobe os três degraus andando, sem pulo, senta no trono, levanta no estrado e desce; do lado, atrás de cada estátua, nunca fica preso', !out.length && pals.length > 0, some(out) || sum.join('; '));
  }
  if (want('s11')) {
    const out = []; let n = 0; const B3 = G.Build3D;
    for (const b0 of pals) { const b = S.buildings.get(b0.id), p = Sp.planNow(b), Q = quadro(p); const cons = p.rooms.find(q => q.fn === 'conselho'); const L = B3.interior(p, b, { part: 'items', fill: B3.fillOf(b) }); const l = p.levels.find(q => q.lv === 0), Y = Sp.plinth(b).y0 + l.y + Sp.FLOOR_UP;
      for (const it of p.items) { if (it.room !== Q.th.room && it.room !== cons.id) continue; n++; const e = L.item[it.id]; if (!e || (e[2] <= e[1] && e.length < 4)) { out.push(`${b.ip.c}: ${it.kind} sem desenho`); continue; } const g = L.lv[e[0]].p; let y1 = -1e9; const x0 = b.x * TL + it.r[0] - 0.03, x1 = b.x * TL + it.r[2] + 0.03, z0 = b.y * TL + it.r[1] - 0.03, z1 = b.y * TL + it.r[3] + 0.03;
        for (let k = e[1] * 3; k < e[2] * 3; k += 3) { y1 = Math.max(y1, g[k + 1]); if (g[k] < x0 || g[k] > x1 || g[k + 2] < z0 || g[k + 2] > z1) { out.push(`${b.ip.c}: ${it.kind} fora do seu retângulo`); break; } } if (y1 > -1e8 && y1 > Y + (it.y || 0) + it.h + 0.08) out.push(`${b.ip.c}: ${it.kind} até ${f2(y1 - Y)} m (${f2((it.y || 0) + it.h)})`); } }
    // (the hall open to its rafters: beams tie its posts — over the heads of the people, under the slopes, inside the walls, every post
    // held by one —, and a recipe that draws the posts itself is given none of them, L-2533)
    let vigas = 0; for (const b0 of pals) { const b = S.buildings.get(b0.id), p = Sp.planNow(b), c = b.ip.c; const q = (p.abertos || [])[0]; const Q = quadro(p), l = p.levels.find(e => e.lv === 0), A = Sp.plinth(b).y0, chao = l.y + Sp.FLOOR_UP;
      const soltas = sem => { const L = B3.interior(p, b, { part: 'items', fine: true, sem }); const g = L.lv[0].p, de = new Uint8Array(g.length / 3), T3 = []; for (const id in L.item) { const e = L.item[id]; if (e[0] === 0) de.fill(1, e[1], e[2]); } for (let k = 0; k < de.length; k++) if (!de[k] && g[k * 3 + 1] - A - chao > 3.2) T3.push([g[k * 3] - b.x * TL, g[k * 3 + 1] - A, g[k * 3 + 2] - b.y * TL]); return T3; };
      const V = soltas(null); if (!q) { if (V.length) out.push(`${c}: ${V.length} pontos soltos no alto de um salão com teto`); continue; } vigas = V.length / 3; if (!V.length) { out.push(`${c}: nenhuma trave entre os esteios`); continue; }
      const rf = V.filter(e => e[1] > In.wingUnder(q, e[0], e[2]) + 0.02), fora = V.filter(e => e[0] < Q.hall[0] || e[0] > Q.hall[2] || e[2] < Q.hall[1] || e[2] > Q.hall[3]); if (rf.length || fora.length) out.push(`${c}: ${rf.length} pontos de trave acima das águas, ${fora.length} fora do salão`);
      for (const it of no(p, Q.th.room, 'coluna')) { const top = Math.max(...V.filter(e => Math.hypot(e[0] - it.x, e[2] - it.z) < 0.45).map(e => e[1] - chao), 0); if (top < it.h - 0.9 || top > it.h + 0.02) out.push(`${c}: a trave a ${f2(top)} m no esteio de ${f2(it.h)}`); }
      const sem = soltas(it => it.kind === 'coluna'); if (sem.length) out.push(`${c}: as traves ficam sem os esteios (${sem.length})`); }
    ok('s11 o 3D desenha cada peça das duas salas, no seu retângulo e até a sua altura; as traves do salão nórdico amarram os esteios e saem com eles', !out.length && n > 0 && vigas > 0, some(out) || `${n} peças em ${pals.length} palácios; ${vigas} triângulos de traves`);
  }
  if (want('s10')) {
    // (each people's palace: with nothing to burn nothing burns though someone is awake; with its fuel in the store its two braziers and
    // its two lamps on the dais, each at its height; asleep, none; the hall's own fire with the building's)
    const out = [], sum = []; const L = G.Luz3D, At = G.Atmos; const comb = [...new Set(['wood', 'cera', 'incenso', ...Object.values(At.LUZ).flatMap(q => q.oleos || [])])];
    for (const b0 of pals) { const b = S.buildings.get(b0.id), p = Sp.planNow(b), l0 = p.levels.find(q => q.lv === 0).y, c = b.ip.c, f = G.Fac.ofSet(b.set); const de = k => L.sources(b, p).filter(q => { const i = p.items.find(e => e.id === q.id); return i && i.kind === k && (k !== 'lampadario' || i.sobre) && i.room === p.items.find(e => e.kind === 'trono-estado').room; }); // (the hall's: a banquet has its own brazier, D-1080)
      const cons = p.rooms.find(q => q.fn === 'conselho'), noc = () => L.sources(b, p).filter(q => { const i = p.items.find(e => e.id === q.id); return i && i.kind === 'lampadario' && i.room === cons.id; }).length, quer = no(p, cons.id, 'lampadario').length; // (the council's own: D-1302)
      const lit = At.lit, fire = At.fire, had = comb.map(k => f.stock[k]); const tem = n => { for (const k of comb) f.stock[k] = n; };
      try { At.lit = () => true; At.fire = () => null; tem(0); const lar = c === 'nordico' ? 'fogo-comprido' : c === 'classico' ? 'lar-redondo' : null; if (de('braseiro-estado').length || de('lampadario').length || noc() || (lar && de(lar).length)) out.push(`${c}: uma chama sem nada que arda`);
        // (the hall's own fire burns its wood while someone is up in the house, whoever cooks: L-2587, L-2671)
        tem(20); if (lar && de(lar).length !== 1) out.push(`${c}: o fogo do salão (${lar}) apagado, com a lenha e a casa acordada`); const br = de('braseiro-estado'), lp = de('lampadario'); if (br.length !== 2 || br.some(q => Math.abs(q.y - l0 - 1.1) > 0.15)) out.push(`${c}: braseiros a ${br.map(q => f2(q.y - l0))}`); if (lp.length !== 2 || lp.some(q => q.y - l0 < 1.85 || q.y - l0 > 2.25)) out.push(`${c}: as lâmpadas do estrado a ${lp.map(q => f2(q.y - l0))}`); if (!quer || noc() !== quer) out.push(`${c}: ${noc()} de ${quer} lampadários acesos no conselho`);
        At.lit = () => false; if (de('braseiro-estado').length || de('lampadario').length || noc()) out.push(`${c}: aceso sem ninguém acordado`); if (lar) { if (de(lar).length) out.push(`${c}: o fogo do salão sem causa`); At.fire = () => ({ k: 1, why: 'prova' }); if (de(lar).length !== 1) out.push(`${c}: o fogo do salão não acende`); }
        sum.push(`${c}: ${br.length} braseiros, ${lp.length} lâmpadas (${(lp[0] || {}).why})`); } finally { At.lit = lit; At.fire = fire; comb.forEach((k, i) => { if (had[i] === undefined) delete f.stock[k]; else f.stock[k] = had[i]; }); } }
    ok('s10 os fogos do salão só com a causa: o que arde e alguém acordado; as lâmpadas do estrado e os braseiros na sua altura', !out.length && pals.length > 0, some(out) || sum.join('; '));
  }
  if (want('s12')) {
    const out = [], sum = []; const Co = G.Court, sim = fn => { G.inSim++; try { return fn(); } finally { G.inSim--; } };
    sim(() => { for (const f of S.factions.values()) if (f.alive && !G.Politics.ruler(f)) G.Politics.crown(f, G.Politics.pickLeader(f), 'escolha', true); });
    if (G.Possess.body()) G.Possess.release('deus'); Av.detach();
    const L = pals.map(q => S.buildings.get(q.id)).map(b => { const set = S.settlements.get(b.set), f = G.Fac.get(set.fac); return { b, set, f, r: G.Politics.ruler(f) }; });
    // (and one of the towns a big one: more come than stand before the throne, and the court's benches are sat on)
    const cheia = L.find(q => q.r); if (cheia) sim(() => { const dr = G.Vg.door(cheia.b); const n = (In.table(cheia.b).byUse.get('audiencia') || []).length + 30; for (let k = 0; k < n; k++) G.Vg.create({ set: cheia.set.id, x: dr[0], y: dr[1] + 0.5, age: 20 + k % 30, g: k % 2 ? 'm' : 'f' }); });
    for (const { b, f, r, set } of L) { if (!r) { out.push(`${b.ip.c}: sem quem governe`); continue; } set.festPlan = { day: S.day, key: null, done: true }; f.term = S.day; const dr = G.Vg.door(b); let k = 0; for (const v of [r, ...[...S.villagers.values()].filter(o => o.set === set.id && o.age >= 14 && o !== r).sort((a, c) => a.id - c.id)]) { sim(() => G.Vg.endTask(v)); v.inside = 0; v.sleeping = false; v.hunger = 5; v.energy = 95; v.path = null; if (k++) { v.x = dr[0] + (k % 3) * 0.4; v.y = dr[1] + 0.4 + (k % 4) * 0.4; } else { v.x = dr[0]; v.y = dr[1]; } } }
    // (the beasts people fear taken out of this small wild world: a wolf at the door calls the whole town off an audience, as it should)
    sim(() => { for (const a of [...S.animals.values()]) if (G.Vg.dread(a) > 0) G.Animals.remove(a); });
    S.time = 0.35; for (const q of L) if (q.r && !sim(() => Co.audiencia(q.f, 'teste'))) out.push(`${q.b.ip.c}: a audiência não foi chamada`);
    const viu = new Map(L.map(q => [q.b.id, { trono: 0, max: 0, usos: new Set() }])); for (let t = 0; t < 26; t++) { M.viver(1); for (const { b, r } of L) { if (!r) continue; const m = viu.get(b.id), p = Sp.planNow(b); const pr = In.placeOf(r); if (r.inside === b.id && pr && pr.use === 'sentar' && (p.items.find(i => i.id === pr.item) || {}).kind === 'trono-estado' && !pr.saida) m.trono++; let n = 0; for (const v of S.villagers.values()) { if (v.inside !== b.id || v === r || !v.task || v.task.kind !== 'audiencia') continue; const q = In.placeOf(v); if (!q) continue; n++; m.usos.add(q.use === 'sentar' ? (p.items.find(i => i.id === q.item) || {}).kind : q.use); if (In.hAt(p, 0, q.x, q.z)) out.push(`${b.ip.c}: alguém da audiência no estrado`); } m.max = Math.max(m.max, n); } }
    for (const { b } of L) { const m = viu.get(b.id); sum.push(`${b.ip.c}: ${m.trono} s no trono, ${m.max} diante (${[...m.usos].join(', ')})`); if (m.trono < 5) out.push(`${b.ip.c}: quem governa ${m.trono} s no trono`); if (!m.max) out.push(`${b.ip.c}: ninguém diante do trono`); if (b === cheia.b && !m.usos.has('banco-corte')) out.push(`${b.ip.c}: ${m.max} na audiência e ninguém nos bancos da corte`); }
    ok('s12 a audiência vivida: quem governa no trono de Estado, a cidade diante dele, em pé e — onde vem muita gente — nos bancos da corte, ninguém no estrado', !out.length, `${some(out)}${out.length ? ' — ' : ''}${sum.join('; ')}`);
  }
  if (want('s9')) {
    // (a body the save of before left where a column stands now: put beside it, on the floor — the small world's save with the types' versions taken off it)
    const out = [];
    for (const b of pals.slice(0, 2).map(q => S.buildings.get(q.id))) { const P = live(b, 0, 0), c = no(P.p, P.Q.th.room, 'coluna')[3]; P.v.x = b.x + c.x / TL; P.v.y = b.y + c.z / TL; const o = JSON.parse(G.Save.serialize()); delete o.intGT; if (o.S) delete o.S.intGT; G.Save.apply(o); S = G.S; const w = G.Possess.body(); if (!w) { out.push(`${b.ip.c}: o corpo se perdeu`); continue; }
      Av.attach(w, 0); stop(); for (let k = 0; k < 6; k++) frame(); const x = st().X - b.x * TL, z = st().Z - b.y * TL; if (w.inside !== b.id || !pisa(S.buildings.get(b.id), 0, x, z, 0.3)) out.push(`${b.ip.c}: o corpo salvo onde hoje há uma coluna ficou em ${f2(x)}, ${f2(z)} (dentro de ${w.inside})`); }
    // (and a ready world of before the hall of state: its palaces opened with the hall of now)
    if (G.Possess.body()) G.Possess.release('deus'); Av.detach(); M.pronto('mundial'); S = G.S; const l = [...S.buildings.values()].filter(b => b.built && In.TYPES[b.type] && PAL.some(q => q[0] === b.type));
    for (const b of l) { const p = Sp.planNow(b); const Q = p && p.ok && quadro(p); if (!Q) { out.push(`${b.type}#${b.id}: ${(p && p.errs || ['sem planta']).join('; ')}`); continue; } if (no(p, Q.th.room, 'coluna').length !== 8) out.push(`${b.type}#${b.id}: ${no(p, Q.th.room, 'coluna').length} colunas`); if (!In.table(b)) out.push(`${b.type}#${b.id}: sem os lugares`); }
    const vb = QA.check().filter(q => q.sev <= 2); if (vb.length) out.push('o verificador: ' + vb.slice(0, 2).map(q => q.msg).join(' · '));
    ok('s9 um save de antes abre com o salão de agora: a planta, os lugares, o corpo ao lado da coluna que não havia, o verificador limpo', !out.length && l.length > 0, some(out) || l.map(b => `${b.type}#${b.id} ${b.ip.c}`).join(', '));
  }
  const e = Object.keys(G.modErr || {}); ok('sem erros de módulo', !e.length, JSON.stringify(G.modErr || {}));
}
console.log(fails.length ? `FALHOU: ${fails.length}` : 'TUDO PASSOU'); process.exit(fails.length ? 1 : 0);
