// palacio-salas: as salas da corte nos três palácios (a onda A, a frente A1: D-1080 a D-1084), em Node:
//   node qa/palacio-salas.js            ONLY=p1,p2,p3,p4,p5 node qa/palacio-salas.js   (as plantas, meio minuto)
//   p1 as 72 plantas (os seis povos, os três tamanhos, os quatro lados): armadas, as regras do verificador (qa/palacio-inv.js) limpas,
//      a mesma de lado a lado; e o verificador vê: sem a chave do tesouro, sem a guarda, uma mesa da festa num caminho — acusa
//   p2 os postos: para cada ofício da folha «A casa pronta para o ofício» um lugar com o seu papel, alcançado da rua
//   p3 os caminhos: um corpo (64 cm, o In.BODY) da porta de cada sala até tudo o que se usa nela, e um de 80 cm até o principal dela (a
//      cadeira de quem governa, o fogão, a mesa do provador, as camas, os cofres); e da cozinha ao banquete sem passar pelo trono
//   p4 as camas: as da casa (sem o pessoal, a guarda) tantas quantos os aposentos, e a família recebida antes do hóspede
//   p5 a festa do nórdico: de 24 a 40 lugares, os caminhos livres, um corpo do portal ao estrado, ao conselho e aos aposentos
//   p6 a luz: a câmara sobre o gabinete recebe a sua parte da janela alta (L-2321)
//   p7 o lugar de reclinar no mundo: uma pessoa e o corpo tomam, dormem no save, levantam; o save de antes (a versão de antes do tipo)
//   p8 o palácio que cai com a corte dentro, quem governa que morre: ninguém fica dentro, nada fica preso
'use strict';
const T = require('./visual/tres-node.js'); const { G, M } = T.load({ extra: ['qa/palacio-inv.js'] });
const In = G.Interiors; const ONLY = (process.env.ONLY || '').split(',').filter(Boolean), want = k => !ONLY.length || ONLY.includes(k);
const fails = [], ok = (n, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | palacio-salas ${n} | ${info}`); if (!c) fails.push(n); };
const some = l => l.slice(0, 4).join(' / ') + (l.length > 4 ? ` … (${l.length})` : ''), f2 = x => (Math.round(x * 100) / 100).toFixed(2);
const POVOS = ['romano', 'grego', 'egipcio', 'asteca', 'nordico', 'classico'], LADOS = ['S', 'E', 'N', 'W'], PAL = [['palacio', 6], ['grande_palacio', 8], ['palacio_colossal', 10]];
const made = [];
if (['p1', 'p2', 'p3', 'p4', 'p5', 'p6'].some(want)) {
  G.S = { villagers: new Map(), buildings: new Map(), dead: new Map(), settlements: new Map(), clock: 100, day: 3, time: 0.4, avatar: null, nextId: 1000, history: [], fire: new Float32Array(G.N * G.N), occ: new Int32Array(G.N * G.N) };
  let id = 95001; for (const [t, n] of PAL) for (const c of POVOS) for (const s of LADOS) { const b = { id: (id += 41), type: t, style: c, x: 8, y: 8, w: n, h: n, built: true };
    b.ip = { v: In.REC_V, f: 'forma.palacio', r: 0, t, u: In.TYPES[t].use, s, o: (1 << n) - 1, c, e: 3, k: 'ae', cl: c === 'egipcio' ? 'q' : 't', fl: 0, d: 1, w: 1, pw: 0, h: [], m: 0, fx: [], dr: {}, hh: 0, nm: 0, vz: 0, ab: 0, n };
    G.S.buildings.set(b.id, b); made.push({ t, n, c, s, b, p: In.makeFam(b, b.ip, 'forma.palacio'), tag: `${t}/${c}/${s}` }); }
}
const salas = (p, fn) => p.rooms.filter(m => m.fn === fn), nome = (p, r) => (p.rooms[r] || { fn: 'rua' }).fn;
// ---------------------------------------------------------------- p1
if (want('p1')) {
  const out = [], n = {}; for (const m of made) { if (!m.p.ok) { out.push(`${m.tag}: ${(m.p.errs || []).join('; ')}`); continue; } for (const w of QA.palacioPlanta(m.p, m.c)) out.push(`${m.tag}: ${w}`); if (m.p.attempt) out.push(`${m.tag}: armada só na tentativa ${m.p.attempt}`); n[m.t] = m.p.rooms.length; }
  // (the same rooms and pieces whichever side the street is on)
  for (const m of made) { const a = made.find(q => q.t === m.t && q.c === m.c), k = p => p.items.filter(i => !['trono', 'audiencia', 'vestibulo'].includes(nome(p, i.room))).map(i => i.kind).sort().join(); if (m.p.ok && a.p.ok && k(m.p) !== k(a.p)) out.push(`${m.tag}: outras peças que as do lado S`); }
  ok('p1 as 72 plantas armadas na primeira tentativa, com as salas de uma corte, as portas guardadas, as mesmas peças em todo lado', !out.length, some(out) || `${made.length} plantas; ${Object.entries(n).map(e => e.join(' ')).join(', ')} salas`);
  const cl = p => JSON.parse(JSON.stringify(Object.assign({}, p, { _P: undefined, grid: undefined, hgt: undefined }))), ve = [], base = made.find(q => q.t === 'palacio' && q.c === 'grego').p, NO = made.find(q => q.t === 'palacio' && q.c === 'nordico').p;
  const caso = (w, p, c, f, re) => { const q = cl(p); f(q); if (!QA.palacioPlanta(q, c).some(x => re.test(x))) ve.push(w); };
  caso('a chave', base, 'grego', q => q.doors.forEach(d => { delete d.chave; }), /sem a chave/); caso('a guarda', base, 'grego', q => { q.marks = q.marks.filter(k => k.papel !== 'guarda'); }, /posto da guarda/); caso('a cozinha', base, 'grego', q => { q.rooms.find(m => m.fn === 'cozinha').fn = 'sala'; }, /sala cozinha/);
  caso('a laje na janela', base, 'grego', q => { q.levels.find(l => l.areas).y += 2.2; }, /corta uma janela/); caso('a mesa no caminho', NO, 'nordico', q => { const c = q.festa.caminhos[0], r = q.festa.pecas[0].r; r[0] = c[0]; r[2] = c[2]; r[1] = c[1]; r[3] = c[3]; }, /sobre um caminho/); caso('a festa', NO, 'nordico', q => { delete q.festa; }, /onde a corte janta/);
  ok('p1b o verificador vê o que falta', !ve.length, ve.length ? 'não viu: ' + ve.join(', ') : 'a chave, a guarda, a cozinha, a laje na janela, a mesa no caminho, a festa');
}
// ---------------------------------------------------------------- p2
if (want('p2')) {
  const out = [], conta = {}; const QUER = { governante: 1, escriba: 2, arquivista: 1, mordomo: 1, camareiro: 1, cozinheiro: 1, provador: 1, criado: 1, pessoal: 4, guarda: 5, musico: 1, honra: 1, arauto: 1, testemunha: 1, suplicante: 5, hospede: 1 };
  for (const m of made.filter(q => q.p.ok)) { const { p } = m, tem = {}; const soma = (k, n) => { if (k) tem[k] = (tem[k] || 0) + n; };
    for (const it of p.items) soma(it.papel, Math.max(1, it.spots.filter(s => s.use !== 'acesso').length)); for (const k of p.marks || []) soma(k.papel, k.pts.length); if (p.festa) for (const q of p.festa.lugares) soma(q.papel, 1);
    // (the Norse's: the law is remembered, no archive; the musicians' and the servants' places of a hall set up for a feast are the feast's; a guest sleeps on the hall's benches)
    for (const k in QUER) { if (m.c === 'nordico' && ['arquivista', 'musico', 'criado', 'hospede'].includes(k) && !tem[k]) { (conta.nordico = conta.nordico || new Set()).add(k); continue; } if ((tem[k] || 0) < QUER[k]) out.push(`${m.tag}: ${tem[k] || 0} de ${k}`); }
    const W = In.walkField(p), n = W.n; for (const k of p.marks || []) for (const q of k.pts) { let best = Infinity; for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const v = W.D[k.lv][(Math.floor(q.z / In.CS) + j) * n + Math.floor(q.x / In.CS) + i]; if (v < best) best = v; } if (!(best < Infinity)) out.push(`${m.tag}: o posto ${k.papel || k.use} em ${nome(p, k.room)} não é alcançado`); } }
  ok('p2 cada ofício da folha tem o seu posto na planta, alcançado da rua', !out.length, some(out) || `${Object.keys(QUER).length} papéis; no nórdico, sem ${[...(conta.nordico || [])].join(', ') || 'nenhuma falta'}`);
}
// ---------------------------------------------------------------- p3
// (a disc of radius r walking the plan's own floor on one storey, by points 10 cm apart, from a point: the points it gets to)
function anda(b, lv, x0, z0, r, proibe) {
  const st = 0.1, seen = new Set(), key = (i, j) => i * 2000 + j, ok2 = new Set(), fila = []; const livre = (x, z) => { if (proibe && proibe(x, z)) return false; if (!In.walk(b, lv, x, z, 0.05)) return false; for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; if (!In.walk(b, lv, x + Math.cos(a) * (r - 0.05), z + Math.sin(a) * (r - 0.05), 0.05)) return false; } return true; };
  const I = v => Math.round(v / st), poe = (i, j) => { const k = key(i, j); if (seen.has(k)) return; seen.add(k); if (livre(i * st, j * st)) { ok2.add(k); fila.push([i, j]); } };
  for (let a = -5; a <= 5; a++) for (let c = -5; c <= 5; c++) if (Math.hypot(a, c) <= 5) poe(I(x0) + a, I(z0) + c); for (let k = 0; k < fila.length; k++) { const [i, j] = fila[k]; poe(i + 1, j); poe(i - 1, j); poe(i, j + 1); poe(i, j - 1); }
  return (x, z, perto) => { const n = Math.ceil(perto / st); for (let a = -n; a <= n; a++) for (let c = -n; c <= n; c++) if (Math.hypot(a, c) * st <= perto && ok2.has(key(I(x) + a, I(z) + c))) return true; return false; };
}
const meio = (p, d) => { const w = p.walls[d.wall], L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; return [w.lv, w.a[0] + (w.b[0] - w.a[0]) * d.at / L, w.a[1] + (w.b[1] - w.a[1]) * d.at / L]; };
if (want('p3')) {
  const out = []; let q0 = 0, vias = 0;
  for (const m of made.filter((q, k) => q.p.ok && LADOS[Math.floor(k / 4) % 4] === q.s)) { const { p, b } = m;
    for (const r of p.rooms) { if (['patio', 'trono', 'galeria'].includes(r.fn)) continue; const d = p.doors.find(q => q.rooms.includes(r.id)), st = p.stairs.find(s => { const q = s.lv1 === r.lv ? s.b : s.lv0 === r.lv ? s.a : null; return q && q[0] > r.r[0] && q[0] < r.r[2] && q[1] > r.r[1] && q[1] < r.r[3]; });
      const de = d ? meio(p, d).slice(1) : st ? (st.lv1 === r.lv ? st.b : st.a) : null; if (!de) { out.push(`${m.tag}: ${r.fn} sem porta nem escada`); continue; } const [chega, larga] = [In.BODY.r - 0.05, 0.4 - 0.05].map( // (half a step of the lattice less: a way as wide as the body has no point of it in its middle)
        q => anda(b, r.lv, de[0], de[1], q, (x, z) => x < r.r[0] - 0.4 || x > r.r[2] + 0.4 || z < r.r[1] - 0.4 || z > r.r[3] + 0.4));
      for (const it of p.items.filter(i => i.room === r.id && i.lv === r.lv)) { const usos = it.spots.filter(s => s.use !== 'acesso' && !s.on), acesso = it.spots.filter(s => s.use === 'acesso'); const l = usos.length ? usos : acesso; if (!l.length || it.yard) continue; q0++; const main = ['governante', 'cozinheiro', 'provador', 'pessoal', 'mordomo'].includes(it.papel); if (!l.some(s => (main ? larga : chega)(s.x, s.z, 0.45))) out.push(`${m.tag}: na sala ${r.fn}, ${main ? '80 cm não chegam' : 'um corpo não chega'} a ${it.kind}`); } }
    // (the kitchen to the banquet over the court's floor, never by the hall of state)
    const cz = salas(p, 'cozinha')[0], bq = salas(p, 'banquete')[0]; if (cz && bq) { const passa = new Set([cz.id]), f = [cz.id]; for (let k = 0; k < f.length; k++) for (const d of p.doors) if (d.rooms.includes(f[k])) for (const r of d.rooms) if (r >= 0 && !passa.has(r) && nome(p, r) !== 'trono') { passa.add(r); f.push(r); } if (!passa.has(bq.id)) out.push(`${m.tag}: a cozinha só chega ao banquete pelo salão do trono`); else vias++; } }
  ok('p3 um corpo chega da porta de cada sala a tudo o que se usa nela, e um de 80 cm ao principal; da cozinha ao banquete sem atravessar o salão do trono', !out.length, some(out) || `${q0} peças, ${vias} caminhos do serviço`);
}
// ---------------------------------------------------------------- p4
if (want('p4')) {
  const out = [], sum = []; for (const m of made.filter(q => q.p.ok)) { const { p, t } = m, L = p.items.filter(i => i.spots.some(s => s.use === 'deitar')), n = l => l.reduce((a, i) => a + i.spots.filter(s => s.use === 'deitar').length, 0); const casa = L.filter(i => !['pessoal', 'guarda'].includes(i.papel)), fam = casa.filter(i => i.papel !== 'hospede');
    const quer = G.BDEF[t].aposentos; if (n(casa) < quer) out.push(`${m.tag}: ${n(casa)} lugares de deitar da casa (${quer} aposentos)`);
    // (given out in the order of the pieces: the ruler's household's, then the guests', the staff's and the guard's; and near one another — the family's on its own storey)
    const ord = L.map(i => (fam.includes(i) ? 0 : 1)); if (ord.some((v, k) => k && v < ord[k - 1])) out.push(`${m.tag}: uma cama de fora da família antes das dela`); if (m.s === 'S') sum.push(`${m.n * 4}/${m.c[0]}${m.c[1]} ${n(fam)}+${n(casa) - n(fam)}+${n(L) - n(casa)}`); }
  for (const m of made.filter(q => q.p.ok)) for (const i of m.p.items) if (i.kind === 'leito-banquete' && !m.p.items.some(t => /^mes(a|inha)/.test(t.kind) && t.room === i.room && i.spots.some(s => s.use === 'reclinar' && Math.hypot(Math.max(t.r[0] - s.x, 0, s.x - t.r[2]), Math.max(t.r[1] - s.z, 0, s.z - t.r[3])) < 1.35))) out.push(`${m.tag}: um leito de banquete sem mesa ao alcance`);
  ok('p4 as camas da casa são tantas quantos os aposentos, a família primeiro', !out.length, some(out) || 'família + hóspedes + pessoal e guarda: ' + sum.join(', '));
}
// ---------------------------------------------------------------- p5
if (want('p5')) {
  const out = []; let nl = 0; for (const m of made.filter(q => q.p.ok && q.c === 'nordico')) { const { p, b } = m, F = p.festa; if (!F) { out.push(`${m.tag}: sem a festa`); continue; } nl = F.lugares.length; if (nl < 24 || nl > 40) out.push(`${m.tag}: ${nl} lugares`);
    const portal = p.doors.filter(d => d.rooms.includes(F.room) && d.rooms.some(r => nome(p, r) === 'patio')).map(d => meio(p, d))[0]; const dentro = (x, z) => F.pecas.some(q => { const dx = Math.max(q.r[0] - x, 0, x - q.r[2]), dz = Math.max(q.r[1] - z, 0, z - q.r[3]); return Math.hypot(dx, dz) < 0.4; });
    const r = p.rooms[F.room].r, chega = anda(b, 0, portal[1], portal[2], 0.4, (x, z) => dentro(x, z) || x < r[0] - 0.4 || x > r[2] + 0.4 || z < r[1] - 0.4 || z > r[3] + 0.4); const es = p.items.find(i => i.kind === 'trono-estado');
    const f = [Math.sin(es.ry), Math.cos(es.ry)]; if (!chega(es.x + f[0] * 2.7, es.z + f[1] * 2.7, 0.3)) out.push(`${m.tag}: com a festa armada, do portal não se chega ao pé do estrado`); for (const d of p.doors.filter(q => q.rooms.includes(F.room))) { const q = meio(p, d); if (!chega(q[1], q[2], 0.6)) out.push(`${m.tag}: com a festa armada, a porta para ${d.rooms.filter(k => k !== F.room).map(k => nome(p, k)).join()} fica fechada`); }
    // (a bench is got onto at its end, and along it to one's place: within a stride and a half of the way)
    for (const q of F.lugares) if (!chega(q.x, q.z, 1.7)) out.push(`${m.tag}: um lugar da festa a que não se chega`); for (const q of F.postos) if (!chega(q.x, q.z, 0.3)) out.push(`${m.tag}: a guarda da festa sem chão`); }
  ok('p5 a festa do nórdico: os lugares, os caminhos livres do portal ao estrado, às duas portas e a cada lugar', !out.length, some(out) || `${nl} lugares em cada salão`);
}
// ---------------------------------------------------------------- p6
if (want('p6')) {
  const out = [], sum = []; for (const m of made.filter(q => q.p.ok && q.s === 'S')) for (const fn of ['aposento', 'gabinete', 'banquete', 'conselho']) for (const r of salas(m.p, fn)) { const k = G.Luz3D.clara(m.p, r); if (m.t === 'palacio' && (fn === 'aposento' || m.c === 'romano')) sum.push(`${m.c[0]}${m.c[1]} ${fn} ${f2(k)}`); if (fn === 'aposento' && !(k > (m.c === 'nordico' ? 0.01 : 0.05))) out.push(`${m.tag}: ${fn} sem nada do céu (${f2(k)})`); }
  ok('p6 a câmara de quem governa tem a luz da sua janela', !out.length, some(out) || sum.join(', '));
}
// ---------------------------------------------------------------- the world: p7, p8
if (['p7', 'p8'].some(want)) {
  { const assign = G.Civ.assign; G.Civ.assign = () => ['grego', 'egipcio', 'romano', 'asteca', 'nordico', null]; try { M.novo({ seed: 77, type: 'continente', size: 192, tribes: 6, temper: 'pacifico' }); } finally { G.Civ.assign = assign; } }
  let S = G.S; const Sp = G.Space, TL = Sp.TILE, Av = G.Avatar, sim = f => { G.inSim++; try { return f(); } finally { G.inSim--; } }; const st = () => Av.state(), RDT = 1 / 30, frame = () => { G.debug.step(RDT * Sp.TIME); Av.frame(RDT); };
  const pals = []; { const ja = new Set(); for (const f of [...S.factions.values()].sort((a, c) => a.id - c.id)) { const cap = G.Fac.capitalOf(f.id); if (!cap || ja.has(f.civ)) continue; const t = PAL[ja.size % 3][0], b = sim(() => G.Village.handFound(cap, t, t, { built: true, R: 70 })); if (b) { ja.add(f.civ); pals.push(b.id); } } }
  const B = id => S.buildings.get(id), limpo = () => QA.check().filter(q => q.sev <= 2).map(q => `${q.sys}: ${q.msg.slice(0, 160)}`), livreDe = (n, menos) => [...S.villagers.values()].filter(o => o.age >= 18 && o.age < 50 && !o.aboard && !o.jail && !o.captive && !o.inside && !o.sleeping && o.hp > 60 && !(menos || []).includes(o.id) && G.Possess.can(o).ok).sort((a, c) => a.id - c.id).slice(0, n);
  const poe = (v, b, x, z) => sim(() => { G.Vg.endTask(v); v.inside = b.id; v.x = b.x + x / TL; v.y = b.y + z / TL; v.path = null; v.moving = false; v.hunger = 5; v.energy = 95; });
  const senta = (v, b, pl) => { pl.at = pl.at || In.standFor(b, pl, pl.x, pl.z); poe(v, b, pl.at[0], pl.at[1]); if (!G.Possess.take(v).ok) return false; poe(v, b, pl.at[0], pl.at[1]); S.avatar.lv = pl.lv || 0; S.avatar.via = b.id; Av.attach(v, S.avatar.lv); if (!sim(() => G.Possess.use(v, b, pl))) return false; Av.seatAt(b, pl); for (let k = 0; k < 20; k++) frame(); return !!Av.seatNow(); };
  if (want('p7')) {
    const out = [], sum = []; let n = 0; if (pals.length !== POVOS.length) out.push(`${pals.length} palácios de ${POVOS.length}`);
    for (const id of pals) { const b = B(id), p = Sp.planNow(b), c = b.ip.c; const bad = w => out.push(`${c}: ${w}`); if (!p.ok) { bad((p.errs || []).join('; ')); continue; }
      // (a seat of the banquet — a couch where the people reclines —, or the family's table; taken by the body, held through a save, left on its feet)
      const alvo = p.items.find(i => i.spots.some(s => s.use === 'reclinar')) || p.items.find(i => nome(p, i.room) === 'banquete' && i.spots.some(s => s.on && s.use === 'comer')) || p.items.find(i => i.spots.some(s => s.on && s.use === 'comer')); const s = alvo.spots.findIndex(q => q.on && /reclinar|comer/.test(q.use)), pl = (In.freeNear(b, alvo.lv, alvo.x, alvo.z, 4) || []).find(q => q.item === alvo.id); void s;
      if (!pl) { bad(`${alvo.kind} livre não é oferecido`); continue; } if (pl.use === 'reclinar' && !(G.Interact.PURE.has('reclinar'))) bad('reclinar não é um lugar que se toma'); const v = livreDe(1)[0]; if (!senta(v, b, pl)) { bad(`o corpo não toma ${alvo.kind}`); continue; } n++;
      const ry = (b.id), at0 = [st().X, st().Y, st().Z]; void ry; M.salvarCarregar(); S = G.S; let w = G.Possess.body(); Av.attach(w, S.avatar.lv | 0); for (let k = 0; k < 6; k++) frame(); if (!Av.seatNow() || Math.hypot(st().X - at0[0], st().Y - at0[1], st().Z - at0[2]) > 0.1) bad(`salvo em ${alvo.kind}, abriu noutro lugar`);
      // (the hand moves it: up, on the floor, never inside a piece)
      Av.input.mz = 1; Av.input.camYaw = 0.3; for (let k = 0; k < 20; k++) frame(); Av.input.mz = 0; for (let k = 0; k < 6; k++) frame(); if (Av.seatNow() || st().loco !== 'ground') bad(`de ${alvo.kind} não se levanta (${st().loco})`);
      // (a save of before: the type's version of before in it — its body seated, someone asleep in the bed, the records judged when it opens)
      G.Possess.release('deus'); Av.detach(); const pl2 = (In.freeNear(B(id), alvo.lv, alvo.x, alvo.z, 4) || []).find(q => q.item === alvo.id); if (pl2 && senta(livreDe(1, [w.id])[0], B(id), pl2)) { const dorme = livreDe(1, [w.id, G.Possess.body().id])[0]; poe(dorme, B(id), alvo.x, alvo.z); const o = JSON.parse(G.Save.serialize()); for (const q of [o, o.S]) if (q && q.intGT) for (const [t] of PAL) q.intGT[t] = 3;
        G.Save.apply(o); S = G.S; w = G.Possess.body(); if (!w) { bad('o corpo sentado num save de antes se perdeu'); continue; } Av.attach(w, S.avatar.lv | 0); for (let k = 0; k < 8; k++) frame(); const q = Av.seatNow(), x = st().X - b.x * TL, z = st().Z - b.y * TL; if (w.inside !== id || (!q && !In.walk(B(id), S.avatar.lv | 0, x, z, 0.2))) bad(`num save de antes o corpo ficou em ${f2(x)}, ${f2(z)} (${st().loco})`); sum.push(`${c} ${alvo.kind}${q ? ' (sentado ao abrir)' : ' (de pé ao abrir)'}`); }
      if (G.Possess.body()) G.Possess.release('deus'); Av.detach(); const vb = limpo(); if (vb.length) bad('o verificador: ' + vb.slice(0, 2).join(' · ')); }
    // (someone of the world at the banquet's couches by the plan's share-out: taken, held, left by the door)
    { const b = pals.map(B).find(q => Sp.planNow(q).items.some(i => i.kind === 'leito-banquete')); if (b) { const g = livreDe(3), p = Sp.planNow(b), l = p.items.filter(i => i.kind === 'leito-banquete'); const grp = In.groupOf(b, l[0].id); if (!/:/.test(grp) || grp === l[0].id) out.push(`o leito ${l[0].id} sem a sua mesa (${grp})`); const hs = g.map(v => sim(() => { G.Vg.endTask(v); G.Vg.setTask(v, { type: 'visit', kind: 'talk', t: 0, b: b.id, use: 'reclinar' }); v.inside = b.id; v.saiT = 0; v.x = b.x + l[0].x / TL; v.y = b.y + l[0].z / TL; return In.hold(v, b, ['reclinar'], q => q.find(e => e.item === l[0].id)); })).filter(Boolean); if (hs.length !== 3) out.push(`${hs.length} de 3 no leito do banquete`); else if (new Set(hs.map(h => h.q)).size !== 3) out.push('dois no mesmo lugar do leito'); for (const v of g) sim(() => { G.Vg.endTask(v); v.inside = 0; const d = G.Vg.door(b); v.x = d[0]; v.y = d[1]; }); } }
    { const viv = pals.length; M.viver(20); S = G.S; const vb = limpo(); if (vb.length) out.push('depois de vinte segundos, o verificador: ' + vb.slice(0, 2).join(' · ')); void viv; }
    ok('p7 o lugar de banquete tomado pelo corpo e pelo mundo, salvo e aberto no mesmo lugar, largado de pé; num save de antes o corpo e quem dorme acham onde ficar', !out.length && n > 0, `${some(out)}${out.length ? ' — ' : ''}${sum.join('; ')}`);
  }
  if (want('p8')) {
    const out = [], sum = []; if (G.Possess.body()) G.Possess.release('deus'); Av.detach();
    for (const [k, id] of pals.slice(0, 3).entries()) { const b = B(id), c = b.ip.c, p = Sp.planNow(b), f = G.Fac.ofSet(b.set); sim(() => { if (!G.Politics.ruler(f)) G.Politics.crown(f, G.Politics.pickLeader(f), 'escolha', true); G.Casa.reign(); }); const gente = livreDe(3), l = p.items.filter(i => i.spots.some(s => s.on && /reclinar|comer/.test(s.use))); gente.forEach((v, q) => poe(v, b, l[q % l.length].x, l[q % l.length].z)); const rei = G.Politics.ruler(f); const corpo = livreDe(1, gente.map(v => v.id))[0], pl = (In.freeNear(b, l[0].lv, l[0].x, l[0].z, 4) || [])[0]; if (pl) senta(corpo, b, pl);
      // (the ruler dies: another is chosen, or none; then the palace falls — burnt, struck down by the god's hand, or a ruin)
      if (rei && k !== 1) sim(() => G.Village.kill(rei, 'old')); M.viver(4); S = G.S; sim(() => { const q = B(id); if (!q) return; if (k === 2) G.Village.damageBuilding(q, 1e9, 'war'); else G.Village.damageBuilding(q, 1e9, 'deus'); }); M.viver(3); S = G.S; for (let j = 0; j < 30; j++) frame(); const q = B(id), pe = q && q.built && q.type !== 'ruin'; if (pe) out.push(`${c}: o palácio não caiu`); const dentro = [...S.villagers.values()].filter(v => v.inside === id); if (!pe && dentro.length) out.push(`${c}: ${dentro.length} dentro do que caiu`);
      const w = G.Possess.body(); if (w && Av.seatNow && Av.seatNow() && !pe) out.push(`${c}: o corpo sentado num palácio que caiu`); if (w) G.Possess.release('deus'); Av.detach(); M.salvarCarregar(); S = G.S; const vb = limpo(); if (vb.length) out.push(`${c}: o verificador: ` + vb.slice(0, 2).join(' · ')); sum.push(`${c}: ${rei ? rei.name : 'ninguém governava'}`); }
    ok('p8 quem governa morre, o palácio cai com a corte à mesa e o corpo no leito: ninguém fica dentro, o save abre limpo', !out.length && pals.length > 0, `${some(out)}${out.length ? ' — ' : ''}${sum.join('; ')}`);
  }
  const e = M.erros(); ok('sem erros de módulo', !Object.keys(e.mod).length && !e.console.length, JSON.stringify(e).slice(0, 300));
}
console.log(fails.length ? `FALHOU: ${fails.length}` : 'TUDO PASSOU'); process.exit(fails.length ? 1 : 0);
