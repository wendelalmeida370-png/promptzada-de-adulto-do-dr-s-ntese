// padrao: a prova padrão de um prédio (os interiores 3, a frente O — D-1006, F16): o padrão da taverna, medido em qualquer tipo, pelas
// contas desta prova (não pelas da receita), cada critério com o seu número e «passa» ou «não». A taverna tem de passar em todos: um
// critério em que ela cai é um achado, nunca se afrouxa. O que os outros tipos marcam hoje é a linha de base das ondas
// (qa/padrao-marcas.md, que «todos» escreve): uma onda acaba quando o seu tipo passa.
//   node qa/padrao.js cadeia            um tipo (ou vários: palacio,paco); sai com 1 se algum critério não passa
//   node qa/padrao.js todos             todos os tipos com planta, e escreve o qa/padrao-marcas.md (uns 20 min de CPU com o olho e a gente)
//   MARCAS=a.json … e depois JUNTA=a.json,b.json MEDE=nada node qa/padrao.js todos     em pedaços, numa máquina ocupada
//   MEDE=planta | mundo | corpo         só essa parte (vírgulas; olho ou gente, só metade da do corpo); N=6 os prédios de amostra por povo e degrau (os mesmos num tipo e no «todos»); MUNDOS=metropole,mega,vitrine
// Da PLANTA (amostras de cada povo × degrau, sem mundo):
//   valida     toda planta se arma
//   corredor   da porta do cômodo principal, um caminho de 1 m inteiro (um quadriculado de 10 cm) até toda peça que se usa ali e ao pé da
//              escada; ao que só se guarda e atrás de um balcão, o caminho de um corpo, o do motor
//   espaco     o cômodo principal com 1,8 m² ou mais por lugar (de peça ou de pé), e nunca com metade do chão tomada (numa
//              sala com arquibancada, só o chão tomado: quem assiste senta ombro a ombro)
//   mobilia    12 peças ou mais por 100 m² de chão coberto (a taverna: ≈ 26) — um prédio vazio não é um lugar vivido
//   degrau     o degrau maior tem mais lugares que o menor
//   arranjos   três arranjos ou mais por povo e degrau, e nenhum par igual entre os N — o lado da rua, a frente livre e a riqueza variam como
//              numa cidade (as da qa/taverna-padrao.js), e a planta é vista da sua rua: a mesma virada para outro lado é a mesma
//   assento    ninguém sentado no ar, nem quem usa a peça nem quem tem o posto (regra 271)
//   postos     nenhum posto pedido ao prédio falta: todas as linhas da qa/postos-lista.js, as do patch que ainda vem também (dois lugares a menos
//              de meio metro contam por um). Só fica de fora a que espera um material sem fonte no mundo (D-440) — e é dita, com o material
//   moveis     toda peça pelo modelo do seu povo (G.Movel3D, ou a arte nobre onde ela veste a sala), nenhuma pelas caixas
//   casca      a casca de longe é a da planta
//   tempo      a planta mais cara em 400 ms de CPU de uma máquina livre: cada tipo contra uma taverna de referência medida na mesma hora
//              (62 ms na máquina livre), porque com a máquina ocupada até o tempo de CPU cresce
// Do MUNDO (até três prédios do tipo, nos mundos prontos; o primeiro mundo que tem):
//   decoracao  20 coisas ou mais por 100 m², postas pela regra do uso dele (G.Atmos.withinRule), nenhuma sem causa (QA.dentro)
//   luz        com alguém acordado lá dentro à noite, uma fonte com causa no cômodo principal; de dia, o céu ou um fogo nele
//   vaza       nenhuma luz de fogo atravessa uma parede inteira nem sai dos cômodos
//   custo      64 malhas e 30 mil triângulos de móveis ou menos, ou o mesmo por m² num prédio maior que a taverna (147 m²)
// Do CORPO (as provas que já havia, com a lista aberta):
//   olho       a quarta parede no cômodo principal (ONLY=o3 TIPOS=… qa/olho-dentro.js: o QA.eye, a mediana a 1 m do ombro, metade
//              do chão à vista no PC e um terço no celular em pé)
//   gente      num dia inteiro do mundo, todo afazer que entra e que sai anda pela porta, e uma entrada e uma saída vistas no desenho, sem salto
//              nem ninguém num móvel ou numa parede (ONLY=d1 TIPO=… qa/dentro-gente.js). Um dia sem ninguém: não passa
// Três respostas: passa, não passa, e «não medido» (?), que não passa — nunca uma marca pelo que não se viu.
// O que ela não mede, e a onda prova por conta própria: o som, os gestos, a barra do lugar, a vida com os casos ruins, a beleza (a foto).
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const T = require('./visual/tres-node.js'); const { G, M } = T.load({});
const In = G.Interiors, L3 = G.Luz3D, A = require('./postos-amostra.js')(G), LISTA = require('./postos-lista.js');
const ARG = process.argv[2] || 'taverna', TODOS = ARG === 'todos'; const TIPOS = TODOS ? A.TIPOS : ARG.split(',');
for (const t of TIPOS) if (!In.TYPES[t]) { console.log(`padrao: «${t}» não é um tipo com planta (${A.TIPOS.join(', ')})`); process.exit(2); }
const MEDE = (process.env.MEDE || 'planta,mundo,corpo').split(','), mede = k => MEDE.includes(k); const N = Math.max(3, +(process.env.N || 6));
const MUNDOS = (process.env.MUNDOS || 'metropole,mega,vitrine').split(',');
const CRIT = { planta: ['valida', 'corredor', 'espaco', 'mobilia', 'degrau', 'arranjos', 'assento', 'postos', 'moveis', 'casca', 'tempo'], mundo: ['decoracao', 'luz', 'vaza', 'custo'], corpo: ['olho', 'gente'] };
const NOME = { valida: 'a planta', corredor: 'o corredor de 1 m', espaco: 'o espaço por lugar', mobilia: 'a mobília', degrau: 'cresce com o degrau', arranjos: 'os arranjos', assento: 'o assento na peça', postos: 'os postos', moveis: 'os móveis modelados', casca: 'a casca de longe', tempo: 'o tempo da planta', decoracao: 'a decoração com causa', luz: 'a luz com causa', vaza: 'a luz não vaza', custo: 'o custo do desenho', olho: 'o olho de dentro', gente: 'quem entra pela porta' };
// (MARCA: type → criterion → { v: 1 passa, 0 não, -1 não medido, null: nada a medir; t: the number and what falls short })
const MARCA = {}; const diz = (t, k, v, x) => { (MARCA[t] = MARCA[t] || {})[k] = { v: v === null ? null : v === -1 ? -1 : v ? 1 : 0, t: x }; };
const poucos = (a, n = 2) => (a.length ? ' — ' + [...new Set(a)].slice(0, n).join('; ') + (new Set(a).size > n ? ` (e mais ${new Set(a).size - n})` : '') : '');
const med = a => { const s = a.slice().sort((x, y) => x - y); return s.length ? s[s.length >> 1] : 0; };

// ---------------------------------------------------------------- the measures of a plan
const rects = it => (it.parts && it.parts.length ? it.parts : [it.r]); const real = it => !it.tier && !it.mark;
const gap = (a, b) => Math.max(0, Math.max(a[0], b[0]) - Math.min(a[2], b[2]), Math.max(a[1], b[1]) - Math.min(a[3], b[3]));
const areaR = r => (r[2] - r[0]) * (r[3] - r[1]); const inR = (r, x, z, e) => x >= r[0] - e && x <= r[2] + e && z >= r[1] - e && z <= r[3] + e;
// (the room the building is of: the largest covered one of the way in's storey; of an open one — a market, a yard — the largest)
function principal(p) { const lv = p.entryLv || 0; const by = L => L.slice().sort((a, b) => In.roomArea(b) - In.roomArea(a))[0]; const on = p.rooms.filter(m => m.lv === lv); return by(on.filter(m => !m.open)) || by(on) || p.rooms[0]; }
const doorAt = (p, d) => { const w = p.walls[d.wall]; if (!w) return null; const l = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; return { x: w.a[0] + (w.b[0] - w.a[0]) * d.at / l, z: w.a[1] + (w.b[1] - w.a[1]) * d.at / l, h: Math.abs(w.a[1] - w.b[1]) < 1e-6 }; };
const SENTA = { banquinho: 1, banco: 1, cadeira: 1, 'cadeira-honra': 1 }; const mesa = k => /^mesa/.test(k); const balcao = k => /^balcao/.test(k);
// (the corridor of a room, as the tavern's proof floods it: half a metre each side, from its door — the street's first, then a yard's, then any)
function corredor(p, m) {
  const R = m.r, CS = 0.1, nx = Math.max(1, Math.round((R[2] - R[0]) / CS)), nz = Math.max(1, Math.round((R[3] - R[1]) / CS)); const its = p.items.filter(it => it.lv === m.lv && real(it) && gap(it.r, R) <= 0);
  const obs = its.flatMap(rects); for (const st of p.stairs) if (st.lv0 === m.lv && st.kind !== 'degraus') obs.push(st.r); for (const T0 of p.tiers || []) if (T0.lv === m.lv && T0.r) obs.push(T0.r);
  const C = new Float32Array(nx * nz);
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const x = R[0] + (i + 0.5) * CS, z = R[1] + (j + 0.5) * CS; let d = Math.min(x - R[0], R[2] - x, z - R[1], R[3] - z);
    if (m.circ) { const q = Math.hypot(x - m.circ[0], z - m.circ[1]); d = m.circ[2] - q; if (m.circ[3] > 0) d = Math.min(d, q - m.circ[3]); }
    for (const r of obs) { const dx = Math.max(r[0] - x, 0, x - r[2]), dz = Math.max(r[1] - z, 0, z - r[3]); d = Math.min(d, Math.hypot(dx, dz)); if (d <= 0) break; } C[j * nx + i] = d; }
  const rank = d => (d.rooms.includes('rua') ? 0 : d.rooms.some(x => p.rooms[x] && p.rooms[x].open) ? 1 : 2);
  const ds = p.doors.filter(d => d.rooms && d.rooms.includes(m.id)).sort((a, b) => rank(a) - rank(b) || (b.w || 0) - (a.w || 0)); const best = ds.length ? ds.filter(d => rank(d) === rank(ds[0])) : [];
  const cx = (R[0] + R[2]) / 2, cz = (R[1] + R[3]) / 2; const seeds = best.map(d => doorAt(p, d)).filter(Boolean).map(q => (q.h ? [q.x, q.z + Math.sign(cz - q.z) * 0.6] : [q.x + Math.sign(cx - q.x) * 0.6, q.z]));
  if (!seeds.length) seeds.push(p.entrance ? [p.entrance.x, p.entrance.z] : [cx, cz]); // (an open floor: from where one comes in)
  const flood = half => { const seen = new Uint8Array(nx * nz), q = []; for (const s of seeds) { const si = Math.floor((s[0] - R[0]) / CS), sj = Math.floor((s[1] - R[1]) / CS); for (let dj = -4; dj <= 4; dj++) for (let di = -4; di <= 4; di++) { const i = si + di, j = sj + dj; if (i < 0 || j < 0 || i >= nx || j >= nz) continue; const k = j * nx + i; if (C[k] >= half && !seen[k]) { seen[k] = 1; q.push(k); } } }
    for (let h = 0; h < q.length; h++) { const k = q[h], i = k % nx, j = (k - i) / nx; for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) { const a = i + di, c = j + dj; if (a < 0 || c < 0 || a >= nx || c >= nz) continue; const k2 = c * nx + a; if (seen[k2] || C[k2] < half) continue; seen[k2] = 1; q.push(k2); } } return seen; };
  const S1 = flood(0.5 - 1e-6); const near = (seen, pt, r) => { const i0 = Math.floor((pt[0] - R[0]) / CS), j0 = Math.floor((pt[1] - R[1]) / CS), k = Math.ceil(r / CS); for (let j = j0 - k; j <= j0 + k; j++) for (let i = i0 - k; i <= i0 + k; i++) { if (i < 0 || j < 0 || i >= nx || j >= nz || !seen[j * nx + i]) continue; if (Math.hypot(R[0] + (i + 0.5) * CS - pt[0], R[1] + (j + 0.5) * CS - pt[1]) <= r) return true; } return false; };
  // (a table and its seats are one thing to reach, and so a fire and the benches laid along it; what is only kept — a barrel, a chest —
  // and what stands behind a counter are the ones' who serve: the engine's own way to them, a body's, as the plan is judged — D-721 asks its metre for the guest's)
  const why = [], feito = new Set(); const bals = its.filter(it => balcao(it.kind)); let n = 0; const roda = (a, b) => gap(a.r, b.r) <= (mesa(a.kind) ? 0.12 : 1), cabeca = it => mesa(it.kind) || it.kind === 'fogo-comprido';
  const usos = o => o.spots.filter(s => !s.on), guarda = o => usos(o).length && usos(o).every(s => s.use === 'guardar' || s.use === 'pegar');
  for (const it of its) { if (feito.has(it.id) || !(it.spots || []).length) continue; if (SENTA[it.kind] && its.some(o => cabeca(o) && roda(o, it))) continue; const G0 = [it]; if (cabeca(it)) for (const o of its) if (SENTA[o.kind] && roda(it, o)) G0.push(o); for (const o of G0) feito.add(o.id);
    const pts = G0.flatMap(o => usos(o).map(s => [s.x, s.z])); if (!pts.length) continue; n++; if (pts.some(pt => near(S1, pt, 0.35))) continue;
    if (guarda(it) || bals.some(b => b !== it && gap(b.r, it.r) <= 1.2)) { if (G0.some(o => usos(o).some(q => q.ok))) continue; } why.push(it.kind); }
  for (const st of p.stairs) if (st.lv0 === m.lv && st.kind !== 'degraus' && inR(R, st.a[0], st.a[1], 0.1)) { n++; if (!near(S1, st.a, 0.45)) why.push(`${st.kind} (o pé)`); }
  return { n, why };
}
const lugares = (p, m) => { let n = 0; for (const it of p.items) { if (m && (it.room !== m.id || it.lv !== m.lv)) continue; if (it.tier) continue; const on = (it.spots || []).filter(s => s.on).length; n += on || (it.mark ? 1 : (it.spots || []).some(s => s.use !== 'acesso') ? 1 : 0); } const R = p.tiers || [], all = R.reduce((q, T0) => q + T0.rows, 0); if (all && p.cap) n += Math.round((p.cap.watch || 0) * R.filter(T0 => !m || T0.room === m.id).reduce((q, T0) => q + T0.rows, 0) / all); for (const q of p.marks || []) if (!m || q.room === m.id) n += q.pts.length; return n; }; // (the rows of seats too — the engine's own count, the room's share of them —, and every place of a mark)
// (the plan seen from its street: turned so that every door is to the south — the same inside on another side of the lot is the same place)
const canon = p => { const W = p.lot.w, H = p.lot.d || p.lot.h || W, q = v => Math.round(v * 10), g = (x, z) => (p.side === 'N' ? [W - x, H - z] : p.side === 'E' ? [H - z, x] : p.side === 'W' ? [z, W - x] : [x, z]);
  const R = r => { const a = g(r[0], r[1]), b = g(r[2], r[3]); return [q(Math.min(a[0], b[0])), q(Math.min(a[1], b[1])), q(Math.max(a[0], b[0])), q(Math.max(a[1], b[1]))].join(','); };
  return p.items.filter(real).map(it => it.kind + ':' + it.lv + ':' + R(it.r)).sort().join(';') + '|' + p.rooms.map(m => m.fn + R(m.r)).sort().join(';'); };

// (the reference: one tavern's plan, made now — how much dearer a plan's time is on the machine as it is. The cheapest of three, before and after a type)
const REF_MS = 62; const ref = () => { let m = Infinity; for (let k = 0; k < 3; k++) { In.uncache(); m = Math.min(m, A.faz('taverna', 'romano', 3, { id: 70001, q: 1 }).ms); } return m; };

const FRENTE = { 2: [3, 1, 2], 3: [7, 2, 1, 4, 3], 4: [15, 6, 1, 8, 3] };

// ---------------------------------------------------------------- the noble art's pieces (the halls it dresses draw them themselves)
const Nb = G.Nobre3D, Sa = G.Sala3D; const feitos = new Set();
function nobres(b, p) {
  const out = new Set(); if (!Sa || !Nb || !Sa.CASAS.has(b.type)) return out; const pv = Sa.povoDe(b);
  if (!feitos.has(pv)) { feitos.add(pv); const js = path.join(__dirname, '..', 'js'); for (const f of fs.readdirSync(js)) if (new RegExp(`^nobre-${pv}(-\\d+)?\\.js$`).test(f)) (0, eval)(fs.readFileSync(path.join(js, f), 'utf8')); if (feitos.size === 1) { const mats = new Map(); Nb.init(global.THREE, { Q: () => ({ nobre: 2, detail: 1, aniso: 1 }), renderer: () => null }); Nb.mat = (a, s, o) => { const k = s + JSON.stringify(o); if (!mats.has(k)) { const q = new global.THREE.MeshStandardMaterial(); q.userData = { set: s, corte: o && o.corte }; mats.set(k, q); } return mats.get(k); }; Nb.want = Nb.ready = () => true; Nb.on = () => true; Nb.nivel = () => 2; } }
  for (const m of Sa.rooms(b, p)) { const ob = Sa.comeca(b, p, m, { prova: 1 }); let g = 0; while (!ob.anda(4) && g++ < 4000); for (const id of ob.toma) out.add(id); }
  return out;
}

// ---------------------------------------------------------------- the plans
M.pronto(MUNDOS[0]); let CID = [...G.S.settlements.keys()][0];
function planta(t) {
  const deg = A.degraus(t).filter(g => A.POVOS.some(c => A.vale(t, c, g.n))); if (!deg.length) { for (const k of CRIT.planta) diz(t, k, null, 'nenhum degrau'); return; }
  const bad = { valida: [], corredor: [], espaco: [], assento: [], moveis: [], casca: [], tempo: [], arranjos: [], postos: [] }; let n = 0, nC = 0, okC = 0, m2 = [], ocu = [], dens = [], pior = 0, caro = [], arr = Infinity, igual = 0, grupos = 0, nMov = 0, boaMov = 0, nPosto = 0, falta = 0; const lug = {}, espera = new Map(), carga = Math.max(1, ref() / REF_MS);
  for (const g of deg) for (const c of A.POVOS) { if (!A.vale(t, c, g.n)) continue; const sig = [];
    for (let k = 0; k < N; k++) { const x = A.faz(t, c, g.n, { id: 70001 + deg.indexOf(g) * 100003 + A.POVOS.indexOf(c) * 10007 + k * 1613, q: k % 3, s: 'SEWN'[k % 4], o: FRENTE[g.n] ? FRENTE[g.n][k % FRENTE[g.n].length] : 0 }); x.b.set = CID; x.ms /= carga; const p = x.p, nome = `${c} ${g.n * 4} m`; n++; if (x.ms > 400 && bad.tempo.length < 2) for (let r = 0; r < 3; r++) { In.uncache(); const c0 = process.cpuUsage(); In.make(x.b, x.b.ip); const c1 = process.cpuUsage(c0); x.ms = Math.min(x.ms, (c1.user + c1.system) / 1000 / carga); } /* (the dear ones again, the cheapest of four: a busy machine is not the plan's — until two have proved dear) */ caro.push(x.ms); if (x.ms > 400) bad.tempo.push(`${nome}: ${x.ms.toFixed(0)} ms`); if (!p.ok) { bad.valida.push(`${nome}: ${(p.errs || [])[0] || 'não se arma'}`); continue; }
      sig.push(canon(p)); const m = principal(p); const K = corredor(p, m); nC += K.n; okC += K.n - K.why.length; for (const w of K.why) bad.corredor.push(`${nome}: ${w}`);
      const a = In.roomArea(m), L = lugares(p, m), O = p.items.filter(it => real(it) && it.room === m.id && it.lv === m.lv).flatMap(rects).reduce((s, r) => s + areaR(r), 0) / a; if (L) { m2.push(a / L); if (a / L < 1.8 && !(p.tiers || []).some(T0 => T0.room === m.id)) bad.espaco.push(`${nome}: ${(a / L).toFixed(1)} m² por lugar`); } ocu.push(O); if (O > 0.5) bad.espaco.push(`${nome}: ${(100 * O).toFixed(0)}% do chão tomado`);
      const chao = p.rooms.filter(q => !q.open).reduce((s, q) => s + In.roomArea(q), 0) || a; dens.push(100 * p.items.filter(real).length / chao); (lug[c] = lug[c] || {})[g.n] = Math.max((lug[c] || {})[g.n] || 0, lugares(p));
      for (const it of p.items) for (const s of it.spots || []) if (s.use === 'sentar' || (s.use === 'comer' && s.on)) { const y = s.on ? In.rootY(it, s, 'sit') : -1; if (!s.on || !rects(it).some(r => inR(r, s.x, s.z, 0.03)) || !(y >= 0 && y <= 0.05 + (it.y || 0))) bad.assento.push(`${nome}: ${it.kind}`); }
      const P = In.postosDaPlanta(p); for (const q of P) if (q.senta && !q.ok) bad.assento.push(`${nome}: ${q.papel}`);
      if (k) continue; // (the rest looks at one building of each people and step)
      const des = G.Build3D.byForm && G.Build3D.byForm(x.b); const nb = nobres(x.b, p); for (const it of p.items.filter(real)) { nMov++; if ((des && it.form) || nb.has(it.id) || G.Movel3D.pick(it.kind, c, it.w, it.d, it.h, '')) boaMov++; else bad.moveis.push(it.kind); }
      const s1 = JSON.stringify(Object.assign({}, In.shellOf(x.b), { key: 0 })), s2 = In.shellOfPlan ? JSON.stringify(Object.assign({}, In.shellOfPlan(p), { key: 0 })) : s1; if (s1 !== s2) bad.casca.push(nome);
      // (every row of the list for it, those of a patch to come too; one waiting for a material nobody can have is left out, and told)
      for (const r of LISTA.LISTA.filter(r => !r.novo && LISTA.vale(r, t, g.n, c))) { const h = In.postosCabem(P.filter(q => LISTA.serve(r, q))).length >= LISTA.quantos(r, t, g.k), nm = `${r.papel.join('|')}/${r.faz.join('|')}${r.fn ? '@' + r.fn[0] : ''}`; const e = h ? [] : LISTA.espera(G, r, c); if (e.length) { espera.set(nm, e.join(' e ')); continue; } nPosto++; if (!h) { falta++; bad.postos.push(nm); } } }
    if (sig.length > 1) { grupos++; const d = new Set(sig).size; arr = Math.min(arr, d); if (d < sig.length) igual++; if (d < 3 || d < sig.length) bad.arranjos.push(`${c} ${g.n * 4} m: ${d} de ${sig.length}`); } }
  pior = Math.max(...caro);
  diz(t, 'valida', !bad.valida.length, `${n} plantas, ${deg.length} degrau(s)${poucos(bad.valida)}`);
  diz(t, 'corredor', nC ? !bad.corredor.length : null, nC ? `${Math.round(100 * okC / nC)}% das ${nC} peças e escadas do cômodo principal${poucos(bad.corredor.map(s => s.split(': ')[1]), 4)}` : 'nada que se use no cômodo principal');
  diz(t, 'espaco', m2.length ? !bad.espaco.length : null, `${med(m2).toFixed(1)} m² por lugar (o menor ${m2.length ? Math.min(...m2).toFixed(1) : '—'}), ${Math.round(100 * med(ocu))}% do chão tomado${poucos(bad.espaco)}`);
  diz(t, 'mobilia', Math.min(...dens) >= 12, `${med(dens).toFixed(0)} peças por 100 m² (a menor ${Math.min(...dens).toFixed(0)})`);
  { const cs = Object.keys(lug).filter(c => Object.keys(lug[c]).length > 1); const bd = []; for (const c of cs) { const v = Object.keys(lug[c]).sort((a, b) => a - b).map(k => lug[c][k]); if (v.some((q, i) => i && q <= v[i - 1])) bd.push(`${c}: ${v.join(' → ')}`); } const c0 = cs[0] || Object.keys(lug)[0]; diz(t, 'degrau', cs.length ? !bd.length : null, cs.length ? `${c0}: ${Object.values(lug[c0]).join(' → ')} lugares${poucos(bd)}` : `um degrau só (${c0 ? Object.values(lug[c0])[0] : 0} lugares)`); }
  diz(t, 'arranjos', grupos ? !bad.arranjos.length : null, `${arr === Infinity ? 0 : arr} diferentes de ${N} no pior; ${igual} de ${grupos} grupos com um par igual${poucos(bad.arranjos)}`);
  diz(t, 'assento', !bad.assento.length, bad.assento.length ? `no ar ou sem se alcançar${poucos(bad.assento)}` : 'todos na peça');
  diz(t, 'postos', nPosto ? !falta : null, `${nPosto - falta} de ${nPosto} linhas da lista (povo × degrau)${falta ? '; faltam' : ''}${poucos(bad.postos.sort(), 4)}${espera.size ? `; de fora, à espera de um material sem fonte: ${[...espera].map(([k, m]) => `${k} (${m})`).join(', ')}` : ''}`);
  { const cx = {}; for (const k of bad.moveis) cx[k] = (cx[k] || 0) + 1; diz(t, 'moveis', nMov ? !bad.moveis.length : null, `${nMov ? Math.round(100 * boaMov / nMov) : 0}% de ${nMov} peças${poucos(Object.entries(cx).sort((a, b) => b[1] - a[1]).map(e => e[0]), 5)}`); }
  diz(t, 'casca', !bad.casca.length, bad.casca.length ? `outra${poucos(bad.casca)}` : 'a mesma'); diz(t, 'tempo', !bad.tempo.length, `mediana ${med(caro).toFixed(0)} ms, a mais cara ${pior.toFixed(0)} ms${poucos(bad.tempo)}${carga > 1.15 ? ` (numa máquina ocupada, ${carga.toFixed(1)} vezes mais lenta: descontado pela planta de referência)` : ''}`);
}

// ---------------------------------------------------------------- in the world
const C = In.CELL;
// (the light that goes through a wall: qa/luz.js l2's question, of one building — a flame's own light outside the rooms, or where no flame of the storey is in sight)
function vaza(p) {
  const src = p.items.filter(it => it.fire || (L3.LAMPS[it.kind] && L3.LAMPS[it.kind].peca)).map(it => { const l = p.levels.find(q => q.lv === it.lv); return { x: it.x, y: (l ? l.y : 0) + Math.min(it.h, 0.6), z: it.z, lv: it.lv, forca: 0.8, raio: 9, cor: [1, 0.6, 0.3], tremor: 0.1, id: it.id }; }); if (!src.length) return { n: 0, fora: 0, tras: 0 };
  const f0 = L3.FOGO_SALA; L3.FOGO_SALA = 0; let v; try { v = L3.bake(p, src, new Set(p.doors.filter(d => d.outer).map(d => d.id))); } finally { L3.FOGO_SALA = f0; } if (!v) return { n: 0, fora: 0, tras: 0 };
  const g = p.grid; let n = 0, fora = 0, tras = 0; const ls = p.levels.slice().sort((a, b) => a.y - b.y); const cell = (lv, x, z) => { const lg = g.lv[lv], i = Math.floor(x / g.cs), j = Math.floor(z / g.cs); return !lg || i < 0 || j < 0 || i >= g.n || j >= g.n ? C.OUT : lg[j * g.n + i]; };
  const andar = (x, y, z) => { let s = null; for (const l of ls) { if (y < l.y - 0.02) break; const k = s && y < s.y + s.h ? cell(l.lv, x, z) : C.FLOOR; if (k !== C.VOID && k !== C.OUT) s = l; } return s; };
  const ve = (lv, a, s) => { const d = Math.hypot(s.x - a[0], s.z - a[1]), st = Math.max(1, Math.ceil(d / 0.06)); let run = 0; let last = -1; for (let k = 1; k < st; k++) { const x = a[0] + (s.x - a[0]) * k / st, z = a[1] + (s.z - a[1]) * k / st; if (Math.hypot(x - a[0], z - a[1]) < g.cs || Math.hypot(x - s.x, z - s.z) < g.cs * 2) continue; const c = cell(lv, x, z), id = Math.floor(z / g.cs) * g.n + Math.floor(x / g.cs); if (c === C.WALL || c === C.OUT) { if (id !== last) run++; if (run > 2) return false; } else run = 0; last = id; } return true; };
  for (let k = 0; k < v.nz; k++) for (let j = 0; j < v.ny; j++) for (let i = 0; i < v.nx; i++) { const o = ((k * v.ny + j) * v.nx + i) * 4; if (!v.d1[o + 1]) continue; n++; if (!v.d1[o + 3]) { fora++; continue; } if (v.d1[o + 3] !== 255) continue; const x = (i + 0.5) * v.vs, y = v.org[1] + (j + 0.5) * v.vy, z = (k + 0.5) * v.vs, l = andar(x, y, z); if (!l || cell(l.lv, x, z) === C.WALL || (l !== ls[ls.length - 1] && y > l.y + l.h)) continue; if (!src.some(s => s.lv === l.lv && ve(l.lv, [x, z], s))) tras++; }
  return { n, fora, tras };
}
function mundo(tipos) {
  const resta = new Set(tipos);
  for (const W of MUNDOS) { if (!resta.size) break; M.pronto(W); const S = G.S;
    for (const t of [...resta]) {
      const L = [...S.buildings.values()].filter(b => b.type === t && b.built && b.ip && In.plan(b) && In.plan(b).ok).sort((a, b) => b.w - a.w || a.id - b.id); if (!L.length) continue; resta.delete(t);
      // (the largest, the smallest and the one between; of the seats and the temples, another people's where there is)
      const esc = [...new Set([L[0], L[L.length >> 1], L[L.length - 1]])]; const bad = { decoracao: [], luz: [], vaza: [], custo: [] }; let coisas = [], fontes = [], ceus = 0, noite = 0, fora = 0, tras = 0, vx = 0, ma = 0, tr = 0; const regra = !!(G.Dentro3D.builderOf(esc[0]));
      for (const b of esc) { const p = G.Space.planNow ? G.Space.planNow(b) : In.plan(b), nome = `${t}#${b.id} (${b.ip.c}, ${W})`, m = principal(p); const chao = p.rooms.filter(q => !q.open).reduce((s, q) => s + In.roomArea(q), 0) || In.roomArea(m);
        // (the evening, and somebody awake inside: the proof's own hand, one of the town, put back after — what the world has to light the room with is the world's)
        const v = [...S.villagers.values()].filter(o => o.age >= 18 && !o.inside && !o.aboard && !o.jail && !o.sleeping).sort((a, c) => (c.set === b.set) - (a.set === b.set) || a.id - c.id)[0]; const t0 = S.time, c0 = S.clock, w0 = v && [v.inside, v.x, v.y, v.sleeping];
        const dia = L3.sources(b, p).concat([]); const vol = p.shell && p.shell.kind !== 'aberta' ? L3.bake(p, dia, new Set(p.doors.filter(d => d.outer).map(d => d.id))) : null; let ceu = !vol || m.open; const y = (p.levels.find(l => l.lv === m.lv) || { y: 0 }).y;
        if (!ceu) for (let i = 1; i < 6 && !ceu; i++) for (let j = 1; j < 6; j++) { const q = L3.sample(vol, m.r[0] + (m.r[2] - m.r[0]) * i / 6, y + 1.3, m.r[1] + (m.r[3] - m.r[1]) * j / 6); if (q && (q.ceu > 0.004 || q.fogo > 0.02)) { ceu = true; break; } } if (ceu) ceus++; else bad.luz.push(`${nome}: de dia, nem céu nem fogo`);
        if (v) { v.inside = b.id; v.x = b.x + b.w / 2; v.y = b.y + b.h / 2; v.sleeping = false; S.time = 0.86; S.clock += 1e-3; }
        const F = L3.sources(b, p), D = G.Dentro3D.plan(b, p, true); const nela = F.filter(s => s.lv === m.lv && inR(m.r, s.x, s.z, 0.05)); fontes.push(F.length); if (nela.length || m.open) noite++; else bad.luz.push(`${nome}: à noite o cômodo principal às escuras`); for (const s of F) if (!s.why) bad.luz.push(`${nome}: ${s.kind} sem o porquê`);
        coisas.push(100 * D.list.length / chao); for (const [, x] of globalThis.QA.dentro([b])) bad.decoracao.push(x);
        if (v) { [v.inside, v.x, v.y, v.sleeping] = w0; S.time = t0; S.clock = c0; }
        const q = vol ? vaza(p) : { n: 0, fora: 0, tras: 0 }; vx += q.n; fora += q.fora; tras += q.tras; if (q.fora || q.tras > 2) bad.vaza.push(`${nome}: ${q.fora} fora, ${q.tras} atrás da parede`);
        const out = G.Build3D.interior(p, b, { fine: true }), ms = G.Build3D.instGroups(out, 0).length, tri = out.inst.reduce((s, e) => s + e.tris, 0), k = Math.max(1, chao / 147); ma = Math.max(ma, ms); tr = Math.max(tr, tri); if (ms > 64 * k || tri > 30000 * k) bad.custo.push(`${nome}: ${ms} malhas, ${tri} triângulos em ${chao.toFixed(0)} m²`); }
      const nC = med(coisas); diz(t, 'decoracao', regra && nC >= 20 && !bad.decoracao.length, `${nC.toFixed(0)} coisas por 100 m²${regra ? '' : ', sem a regra do uso'}${poucos(bad.decoracao)} [${W}]`);
      diz(t, 'luz', !bad.luz.length, `à noite ${noite} de ${esc.length} acesos (${med(fontes)} fontes), de dia ${ceus} de ${esc.length} com céu ou fogo${poucos(bad.luz)}`);
      diz(t, 'vaza', vx ? !bad.vaza.length : null, vx ? `${vx} voxels com fogo${poucos(bad.vaza)}` : 'nenhuma chama na planta, ou um prédio aberto'); diz(t, 'custo', !bad.custo.length, `${ma} malhas, ${Math.round(tr / 1000)} mil triângulos no pior${poucos(bad.custo)}`); } }
  for (const t of resta) for (const k of CRIT.mundo) diz(t, k, null, `nenhum em ${MUNDOS.join(', ')}`);
}

// ---------------------------------------------------------------- the body: the proofs there were, their lists opened (one after the other)
function corpo(tipos, qual) {
  // (a child that died, or was stopped, before writing its marks: what it was asked is not measured — never «nothing to measure»)
  const caiu = new Set();
  const tmp = path.join(require('os').tmpdir(), `padrao-${process.pid}.json`); const roda = (args, env) => { try { fs.unlinkSync(tmp); } catch (e) { void e; } cp.spawnSync(process.execPath, args, { cwd: path.join(__dirname, '..'), env: Object.assign({}, process.env, env, { SAIDA: tmp }), stdio: 'ignore' }); try { return JSON.parse(fs.readFileSync(tmp, 'utf8')); } catch (e) { caiu.add(args[1]); return null; } };
  const nada = () => (caiu.size ? [-1, `a prova não acabou em ${[...caiu].join(', ')}`] : [null, `nenhum em ${MUNDOS.join(', ')}`]);
  const sem = {}; let falta = qual.includes('olho') ? tipos.slice() : []; for (const W of MUNDOS) { if (!falta.length) break; const R = roda(['qa/olho-dentro.js', W], { ONLY: 'o3', TIPOS: falta.join(','), POR: TODOS ? '1' : '2', VOLTAS: TODOS ? '4' : '8' }) || {}; for (const t of falta.slice()) { const q = R[t]; if (!q) continue; if (q.ok === null) { sem[t] = q.t; continue; } falta = falta.filter(x => x !== t); diz(t, 'olho', q.ok, q.t + ` [${W}]`); } guardaM(); } for (const t of falta) diz(t, 'olho', ...(sem[t] ? [null, sem[t]] : nada()));
  // (a day of each world for the types still wanting an answer: a world where they went and the drawing caught none, or where nobody went at all, asks the next)
  caiu.clear(); falta = qual.includes('gente') ? tipos.slice() : []; const fica = {}; for (const W of MUNDOS) { if (!falta.length) break; const R = roda(['qa/dentro-gente.js', W], { ONLY: 'd1', TIPO: falta.join(',') }) || {}; for (const t of falta.slice()) { const q = R[t]; if (!q) continue; if (q.v < 0 || !q.n) { if (!fica[t] || q.n > fica[t].n) fica[t] = { v: q.n ? -1 : 0, n: q.n, t: (q.n ? '' : 'ninguém — ') + q.t + ` [${W}]` }; continue; } falta = falta.filter(x => x !== t); diz(t, 'gente', q.v, q.t + ` [${W}]`); } guardaM(); } for (const t of falta) diz(t, 'gente', ...(fica[t] ? [fica[t].v, fica[t].t] : nada()));
}

// (JUNTA=a.json,b.json: the marks other runs saved with MARCAS=file — a part or some types each, a busy machine's pieces —, taken as measured
// here; MEDE=nada measures nothing more. MARCAS is written after every type, part and world: a run cut short keeps what it had)
const JUNTA = (process.env.JUNTA || '').split(',').filter(Boolean); for (const f of JUNTA) { const q = JSON.parse(fs.readFileSync(f, 'utf8')); for (const t in q) MARCA[t] = Object.assign(MARCA[t] || {}, q[t]); }
const guardaM = () => { if (process.env.MARCAS) fs.writeFileSync(process.env.MARCAS, JSON.stringify(MARCA)); };
const t0 = Date.now(); if (mede('planta')) for (const t of TIPOS) { planta(t); guardaM(); if (TODOS || TIPOS.length > 5) console.error(`(${t}: ${Math.round((Date.now() - t0) / 1000)} s)`); }
if (mede('mundo')) { mundo(TIPOS); guardaM(); } { const qual = CRIT.corpo.filter(k => mede('corpo') || mede(k)); if (qual.length) { corpo(TIPOS, qual); guardaM(); } }
const ks = Object.keys(CRIT).filter(m => JUNTA.length || mede(m)).flatMap(m => CRIT[m]).concat(JUNTA.length || mede('corpo') ? [] : CRIT.corpo.filter(mede)); let caem = 0;
for (const t of TIPOS) { const R = MARCA[t] || {}; const ok = ks.filter(k => R[k] && R[k].v === 1).length, no = ks.filter(k => !R[k] || R[k].v === 0 || R[k].v === -1).length; caem += no; console.log(`\n${t}: passa em ${ok}, não passa em ${no}${ks.length - ok - no ? `, ${ks.length - ok - no} sem nada a medir` : ''}`); for (const k of ks) { const q = R[k] || { v: 0, t: 'não foi medido' }; console.log(`  ${q.v === null ? '  —   ' : q.v === 1 ? 'PASSA ' : q.v === -1 ? '  ?   ' : 'NÃO   '} ${NOME[k].padEnd(24)} ${q.t}`); } }
const er = M.erros(); if (Object.keys(er.mod).length) { console.log(`ERRO DE MÓDULO: ${JSON.stringify(er.mod).slice(0, 300)}`); caem++; }
if (TODOS && TIPOS.every(t => Object.values(CRIT).flat().every(k => MARCA[t] && MARCA[t][k]))) {
  const L = ['# As marcas da prova padrão', '', '**Gerado por `node qa/padrao.js todos` — não se edita à mão.** O padrão da taverna medido em cada tipo de prédio com planta (D-1006): `x` passa, `·` não passa, `?` não medido (não conta como passa), `—` nada a medir. É a linha de base das ondas: uma onda acaba quando a linha do seu tipo só tem `x`. O que cada critério pede, e o que ela não mede, está no topo do `qa/padrao.js`; são ' + N + ' prédios de amostra por povo e degrau, no «todos» e num tipo só.', '', `| Tipo | Passa | ${ks.map(k => NOME[k]).join(' | ')} |`, `|---|---|${ks.map(() => '---').join('|')}|`];
  for (const t of TIPOS.slice().sort((a, b) => ks.filter(k => MARCA[b][k].v === 1).length - ks.filter(k => MARCA[a][k].v === 1).length || (a < b ? -1 : 1))) { const m = ks.filter(k => MARCA[t][k].v !== null); L.push(`| \`${t}\` | ${m.filter(k => MARCA[t][k].v === 1).length} de ${m.length} | ${ks.map(k => (({ null: '—', 1: 'x', 0: '·' })[MARCA[t][k].v] || '?')).join(' | ')} |`); }
  L.push('', '## Os números', ''); for (const t of TIPOS) { L.push(`### \`${t}\``, ''); for (const k of ks) L.push(`- ${({ null: '—', 1: 'passa', 0: '**não**' })[MARCA[t][k].v] || '**não medido**'} · ${NOME[k]}: ${MARCA[t][k].t}`); L.push(''); }
  fs.writeFileSync(path.join(__dirname, 'padrao-marcas.md'), L.join('\n').trimEnd() + '\n'); console.log('\n(escrito: qa/padrao-marcas.md)');
}
console.log(caem ? `\n${caem} marca(s) abaixo do padrão` : '\nTUDO PASSOU'); process.exit(caem ? 1 : 0);
