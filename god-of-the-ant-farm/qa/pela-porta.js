// pela-porta: o mundo pela porta (os interiores 3, a frente Q; D-1040 a D-1046), em Node.
//  q1 ninguém aparece dentro nem some de dentro: um mundo pronto vivido, cada entrada e cada saída de cada afazer olhada a cada passo —
//     entrar é andar da porta ao lugar (t.inW), sair é andar do lugar à porta (v.saiT) —; as exceções são as ditas (o prédio sem planta,
//     quem acha o lugar na própria porta, uma força do mundo, um perigo); a porta do guarda e do verificador limpas;
//  q2 a porta de dentro (D-1041): fechada, aberta para quem chega ao vão, fechada de novo atrás dele — na ida, na volta e de um lugar a
//     outro —, em cada tipo de prédio do mundo que tem uma; nenhuma aberta sem ninguém nela;
//  q3 o preso (D-1042): vai amarrado pela rua até a porta da cadeia, entra por ela, a grade da cela abre para ele e fecha, fica sobre a
//     palha sozinho; a pena cumprida, sai andando pela grade e pela porta;
//  q4 os casos ruins no meio da caminhada: o save e o load (na entrada e na saída), a morte, a mão do deus, o prédio que cai — ninguém
//     preso num vão, nenhuma porta esquecida aberta, nenhum erro;
//  q5 as portas a ler e a dizer (G.Portas): quem passa, quem está à soleira, a sala de cada um, a chave, a cela; a regra de um ofício
//     (o porteiro que segura a porta aberta, o carcereiro que tranca, o ladrão que arromba), um nome uma regra, ninguém sem chave
//     trancado (a regra 440), e perguntar não muda o mundo.
//   node qa/pela-porta.js [mundo]     ONLY=q2,q5 algumas partes (segundos); SEG=200 os segundos do q1 (minutos na metrópole)
const M = require('./nodemundo.js');
const G = M.load({ qa: true, extra: ['js/space.js', 'qa/interiores-inv.js', 'qa/porta-inv.js'], pacotes: false });
const ONLY = process.env.ONLY ? new Set(process.env.ONLY.split(',')) : null; const on = k => !ONLY || ONLY.has(k);
const fails = []; const ok = (name, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | pela-porta ${name} | ${info}`); if (!c) fails.push(name.split(' ')[0]); };
const WORLD = process.argv[2] || 'metropole', SEG = Number(process.env.SEG || 120);
const In = G.Interiors, P = G.Portas, Vg = G.Vg, V = G.Village; const god = f => { G.inSim++; try { return f(); } finally { G.inSim--; } };
const ruins = () => QA.check().filter(q => q.sev <= 2 || q.sys === 'porta').map(q => `[S${q.sev}] ${q.sys}: ${q.msg}`);
const novas = base => ruins().filter(q => !base.includes(q));
const livre = v => v.age >= 18 && v.age < 55 && v.hp > 60 && !v.captive && !v.jail && !v.aboard && !v.ug && !v.held && !v.inside && !(v.role === 'pescador' || v.role === 'marinheiro') && !G.Crime.law(v) && !(v.task && v.task.pri >= 3);
const paz = () => { if (!(G.S.divinePeace > G.DAY_LEN * 0.5)) god(() => G.Politics.divinePeace()); for (const s of G.S.settlements.values()) { if (s.alarmT > 0) s.alarmT = 0; if (!(s.festPlan && s.festPlan.day === G.S.day && s.festPlan.done)) s.festPlan = { day: G.S.day, key: null, done: true }; } };
const nome = t => (t ? t.type : '-');

if (on('q1')) {
  M.pronto(WORLD); const base = ruins(); const ent = {}, sai = {}, ruim = {}; const inc = (o, k) => { o[k] = (o[k] || 0) + 1; }; let prev = new Map(), longe = 0; const andou = {};
  const snap = () => { prev = new Map(); for (const v of G.S.villagers.values()) prev.set(v.id, { i: v.inside, s: v.saiT, x: v.x, y: v.y, t: v.task, at: v.inside > 0 ? In.placeOf(v) : null, w: Vg.wayIn(v), c: G.S.clock }); };
  // (the exceptions said, each with its reason in the world — not a pardon: a building with no plan; a place at the door itself; the
  // danger that cannot wait, a force of the world, the building fallen)
  const semVez = (v, b) => { if (!b.ip) return true; const pl = In.placeOf(v); const m = pl ? In.walkIn(b, pl) : 0; return !(m > 0.05) || !Number.isFinite(m); };
  snap();
  for (let k = 0; k < SEG * 10; k++) {
    G.debug.step(0.1);
    for (const v of G.S.villagers.values()) {
      const p = prev.get(v.id); if (!p || v.age < 2 || v.carried || v.inside === p.i) continue; const t = v.task;
      if (v.inside > 0) { const b = G.S.buildings.get(v.inside); if (!b) continue; const d = Vg.door(b); if (Math.hypot(p.x - d[0], p.y - d[1]) > Vg.IN_R + 0.6) { longe++; inc(ruim, `${nome(t)} de longe: ${v.name} #${v.id} em ${b.type}`); }
        if (t && t.inW > G.S.clock - 0.11) { inc(ent, nome(t)); inc(andou, 'entrou'); } else if (!semVez(v, b)) inc(ruim, `${nome(t)} apareceu em ${b.type} (${v.name} #${v.id})`); }
      if (p.i > 0) { const b = G.S.buildings.get(p.i); if (!b || !b.built) continue; if (p.s > 0) { inc(sai, nome(p.t)); inc(andou, 'saiu'); continue; }
        const forca = t && !Vg.waits(t); // (one turned back a step after the door — the storm over as they came in — is at the door: what they had walked is what they walk out)
        const w = p.w && !p.w.out && !p.w.from ? p.w : null; const m = w ? (w.s - (w.until - p.c)) * w.pace : p.at && p.at.use !== 'saida' && b.ip ? In.walkIn(b, p.at) : 0; if (!forca && m > (w ? 0.6 : 0.05) && Number.isFinite(m)) inc(ruim, `${nome(p.t)} → ${nome(t)} sumiu de ${b.type} (${v.name} #${v.id}, a ${m.toFixed(1)} m da porta)`); }
    }
    snap();
  }
  const nv = novas(base), er = M.erros(); const R = Object.keys(ruim);
  ok('q1 ninguém aparece dentro nem some de dentro: cada um entra e sai andando pela porta, em todo afazer', (andou.entrou || 0) > 20 && (andou.saiu || 0) > 20 && !R.length && !longe && !nv.length && !Object.keys(er.mod).length,
    `${WORLD}, ${SEG} s: ${andou.entrou || 0} entradas andadas (${Object.keys(ent).sort().map(k => k + ' ' + ent[k]).join(', ')}), ${andou.saiu || 0} saídas (${Object.keys(sai).sort().map(k => k + ' ' + sai[k]).join(', ')}); à força ${R.length ? R.slice(0, +(process.env.MAIS || 6)).map(k => `${k} ×${ruim[k]}`).join('; ') : 'nenhuma'}; verificador ${nv.length ? nv.slice(0, 3).join(' · ') : 'limpo'}; erros ${JSON.stringify(er.mod)}`);
}

// one of the hand's, in a building, its walk watched on the world's clock alone (the doors are read, nothing else lives): the states of
// the inner doors of its way, sampled every twentieth of a second. → { id: 'fechada>aberta>fechada' }, and any other inner door seen open
function anda(b, v, faz) {
  const p = In.plan(b); const L = p.doors.filter(d => !d.outer && d.kind !== 'vao'); const seq = new Map(L.map(d => [d.id, []])); let fora = 0, c0 = G.S.clock; const s = god(faz); const cam = P.caminho(v); const vaos = new Set(cam ? cam.portas.map(q => q.id) : []);
  const olha = () => { for (const d of L) { const st = In.doorState(b, d.id).state, q = seq.get(d.id); if (q[q.length - 1] !== st) q.push(st); if (st === 'aberta' && !P.passa(b, d.id).length) fora++; } };
  for (; G.S.clock < c0 + s + 0.3; G.S.clock += 0.05) olha(); olha(); return { s, vaos, seq, fora };
}
const USOS = ['deitar', 'sentar', 'comer', 'guardar', 'oficiar', 'cozinhar', 'rezar', 'trabalhar'];
// (the uses of a building's plan, those with a place behind an inner door first)
const usosDe = b => { const T = Object.fromEntries(In.table(b).byUse); const L = USOS.concat(Object.keys(T)).filter((u, i, a) => a.indexOf(u) === i && T[u]); return L.filter(u => atras(b, T[u])).concat(L.filter(u => !atras(b, T[u]))); };
const atras = (b, L) => L.find(q => { const w = In.pathIn(b, q); return w && P.cruza(In.plan(b), w.pts).some(o => !In.plan(b).doors[o.id].outer); });
if (on('q2')) {
  M.pronto(WORLD); const v = [...G.S.villagers.values()].find(livre); const porTipo = {}; const ruim = []; let n = 0, voltas = 0, dentro = 0;
  for (const b of G.S.buildings.values()) {
    if (!b.built || !b.ip || !In.has(b) || (porTipo[b.type] || 0) >= 3) continue; const p = In.plan(b); if (!p || !p.ok || !p.doors.some(d => !d.outer && d.kind !== 'vao')) continue;
    // (empty for the case: whoever is in is not looked at — the doors of others' walks would be in the count)
    if (In.insideOf(b.id).some(o => Vg.wayIn(o))) continue; const t = { type: 'prova', pri: 0 }; const old = v.task; v.task = t; const uses = usosDe(b);
    let alvo = null; const r = anda(b, v, () => Vg.goIn(v, b, t, uses, { choose: L => (alvo = atras(b, L) || null) || L[0] }));
    if (!alvo || !(r.s > 0) || !r.vaos.size) { god(() => { v.task = t; t.lugar = null; Vg.putOut(v, 'força'); }); v.task = old; continue; }
    n++; porTipo[b.type] = (porTipo[b.type] || 0) + 1; const conf = (x, q) => { for (const [id, s] of x.seq) { const want = x.vaos.has(id) ? /^(fechada,)?aberta,fechada$/ : /^fechada$/; if (!want.test(s.join())) ruim.push(`${q} ${b.type}#${b.id} porta ${id}: ${s.join('>')}`); } if (x.fora) ruim.push(`${q} ${b.type}#${b.id}: aberta sem ninguém (${x.fora})`); };
    conf(r, 'na ida');
    // (from there to a place on this side of the door, and out)
    const r1 = anda(b, v, () => Vg.goIn(v, b, t, uses, { choose: L => L.find(q => q.item !== alvo.item && !atras(b, [q])) || L[0] })); if (r1.vaos.size) { dentro++; conf(r1, 'de um lugar a outro'); }
    t.type = 'rest'; anda(b, v, () => Vg.goIn(v, b, t, uses, { choose: L => L.find(q => q.item === alvo.item && q.q === alvo.q) || L[0] })); const r2 = anda(b, v, () => { Vg.endTask(v, { walk: 1 }); return Math.max(0, v.saiT - G.S.clock); }); if (r2.vaos.size) { voltas++; conf(r2, 'na volta'); }
    god(() => Vg.putOut(v, 'força')); v.task = null;
  }
  ok('q2 a porta de dentro abre para quem passa e fecha atrás dele, na ida, na volta e de um lugar a outro; nenhuma abre sem ninguém', n >= 5 && voltas >= 5 && dentro >= 1 && !ruim.length, `${n} prédios (${Object.keys(porTipo).map(k => k + ' ' + porTipo[k]).join(', ')}), ${voltas} voltas, ${dentro} idas de um lugar a outro; ${ruim.length ? ruim.length + ' ruins: ' + ruim.slice(0, 4).join('; ') : 'todas as portas certas'}`);
}

function cadeia() {
  for (const s of [...G.S.settlements.values()].sort((a, b) => V.pop(b.id) - V.pop(a.id) || a.id - b.id)) { if ([...G.S.villagers.values()].filter(v => v.set === s.id && livre(v)).length < 2) continue;
    const b = [...G.S.buildings.values()].find(q => q.type === 'cadeia' && q.built && q.set === s.id) || god(() => V.handFound(s, 'cadeia', G.Escala.n0('cadeia'), { built: true, R: 30 })); if (b) return [s, b]; }
  return [null, null];
}
if (on('q3')) {
  M.pronto(WORLD); paz(); const [set, jail] = cadeia(); M.viver(1); const base = ruins(); let info = 'nenhuma cadeia'; let bom = false;
  if (jail && In.plan(jail) && In.plan(jail).ok) {
    const [dx, dy] = Vg.door(jail); const v = [...G.S.villagers.values()].filter(o => o.set === set.id && livre(o) && G.W.canWalk(o.x, o.y, dx, dy) && G.dist(o.x, o.y, dx, dy) > 5).sort((a, b) => G.dist2(a.x, a.y, dx, dy) - G.dist2(b.x, b.y, dx, dy) || a.id - b.id)[0];
    if (v) {
      god(() => { v.jail = jail.id; v.jailUntil = G.S.day + 2; Vg.setTask(v, { type: 'wander', pri: 0 }); }); const x0 = [v.x, v.y]; let rua = 0, na = -1, andou = 0, vaos = 0, grade = new Set(), palha = 0, sozinho = true, k = 0;
      let salto = 0, px = v.x, py = v.y; for (; k < 1500 && v.jail; k++) { if (k % 10 === 0) paz(); M.viver(0.1); if (!v.inside) { rua++; if (Math.hypot(v.x - px, v.y - py) > 1) salto++; px = v.x; py = v.y; continue; } if (na < 0) { na = k; if (Vg.entering(v)) andou = +(v.task.inW - G.S.clock).toFixed(2); }
        const c = P.caminho(v); if (c) { vaos = Math.max(vaos, c.portas.length); for (const q of c.portas) if (In.doorState(jail, q.id).state === 'aberta') grade.add(q.id); }
        if (!Vg.onWay(v)) { palha++; if (palha > 100) break; } }
      const cel = P.cela(v); const fecha = cel ? In.doorState(jail, cel.porta).state : '-'; sozinho = !!cel && P.presos(jail).filter(q => q.sala === cel.sala).length === 1;
      // (the sentence served: up, out through the grating and the door, on foot)
      god(() => { v.jailUntil = G.S.day; }); let saiu = 0, abriu = false, fora = -1; for (let j = 0; j < 150; j++) { paz(); M.viver(0.1); if (v.inside === jail.id && v.saiT > G.S.clock) { saiu++; if (cel && In.doorState(jail, cel.porta).state === 'aberta') abriu = true; } if (!v.inside) { fora = j; break; } }
      const nv = novas(base); bom = rua > 0 && !salto && andou > 0 && !!cel && grade.has(cel.porta) && fecha !== 'aberta' && sozinho && saiu > 0 && abriu && fora >= 0 && !nv.length;
      info = `${v.name} #${v.id}, cadeia#${jail.id}: ${rua / 10} s amarrado pela rua desde ${x0.map(q => q.toFixed(1))}${salto ? ' COM ' + salto + ' SALTOS' : ''}, entrou pela porta e andou ${andou} s até a cela ${cel ? cel.sala : '—'} (a grade ${cel ? cel.porta : '—'} ${cel && grade.has(cel.porta) ? 'abriu' : 'NÃO abriu'} e está ${fecha}); ${sozinho ? 'sozinho nela' : 'NÃO sozinho'}; solto, andou ${saiu / 10} s para fora (a grade ${abriu ? 'abriu' : 'NÃO abriu'})${fora < 0 ? ', NÃO saiu' : ''}; verificador ${nv.slice(0, 3).join(' · ') || 'limpo'}`;
    } else info = 'ninguém livre com caminho até a cadeia';
  }
  ok('q3 o preso entra pela porta da cadeia e pela grade da cela, e sai por elas', bom, info);
}

if (on('q4')) {
  M.pronto(WORLD); paz(); M.viver(1); let base = ruins(); const casos = []; const L = () => [...G.S.villagers.values()].filter(livre).sort((a, b) => a.id - b.id);
  // (each case: one of the world sent home to bed by the proof's hand, stopped half way in or half way out)
  const poe = (v, sai) => {
    const h = G.S.buildings.get(v.home); if (!h || !h.ip || !In.plan(h) || !In.plan(h).ok) return null;
    god(() => { const [dx, dy] = Vg.door(h); Vg.endTask(v); v.x = dx; v.y = dy; v.path = null; const t = Vg.setTask(v, { type: 'shelter', id: h.id, pri: 2.9, kind: 'shelter', st: 0, dur: 60 }) || v.task; Vg.goIn(v, h, v.task, ['deitar', 'sentar']); void t; });
    if (!(v.inside === h.id) || !Vg.wayIn(v)) return null; if (sai) { G.S.clock += Vg.wayIn(v).s + 0.05; god(() => Vg.endTask(v, { walk: 1 })); if (!Vg.leaving(v)) return null; } G.S.clock += Vg.wayIn(v).s * 0.4; return Vg.wayIn(v) ? h : null;
  };
  const acha = sai => { for (const v of L()) { const h = poe(v, sai); if (h) return [v, h]; god(() => Vg.putOut(v, 'força')); } return [null, null]; };
  const portas = h => In.plan(h).doors.filter(d => !d.outer && d.kind !== 'vao' && In.doorState(h, d.id).by === 'passagem').length;
  const fim = (nm, c, x) => { M.viver(12); const nv = novas(base), er = Object.keys(M.erros().mod); casos.push([nm, c && !nv.length && !er.length, `${x}${nv.length ? '; ' + nv.slice(0, 2).join(' · ') : ''}${er.length ? '; erro em ' + er.join() : ''}`]); };
  { const [v, h] = acha(false); if (v) { const id = v.id, hid = h.id; M.salvarCarregar(); const w = G.S.villagers.get(id); const d = Vg.door(G.S.buildings.get(hid)); const at = Math.hypot(w.x - d[0], w.y - d[1]) < 0.3; const semW = !Vg.wayIn(w); fim('o save e o load no meio da entrada', at && semW, `${w.name}: ${w.inside === hid ? 'dentro, no lugar' : 'à porta'} (nenhuma caminhada velha: ${semW})`); } else casos.push(['o save e o load no meio da entrada', false, 'ninguém']); }
  base = ruins();
  { const [v, h] = acha(true); if (v) { const id = v.id, hid = h.id; M.salvarCarregar(); const w = G.S.villagers.get(id); fim('o save e o load no meio da saída', (!Vg.wayIn(w) || w.inside === hid) && !(w.saiT > G.S.clock && !w.inside), `${w.name}: ${w.inside === hid ? 'dentro' : 'à porta, fora'} ao abrir${w.saiT > G.S.clock && !w.inside ? ', com o relógio da saída ainda a correr' : ''}`); const w2 = G.S.villagers.get(id); if (w2 && w2.saiT > G.S.clock + Vg.WALK_MAX) casos.push(['a saída sem fim', false, String(w2.saiT)]); } else casos.push(['o save e o load no meio da saída', false, 'ninguém']); }
  base = ruins();
  for (const [nm, sai, faz] of [['a morte no meio da entrada', false, (v) => V.kill(v, 'doença')], ['a morte no meio da saída', true, v => V.kill(v, 'doença')], ['a mão do deus no meio da saída', true, v => { Vg.endTask(v); v.x += 3; }], ['o prédio que cai no meio da entrada', false, (v, h) => V.destroyBuilding(h, 'quake')]]) {
    const [v, h] = acha(sai); if (!v) { casos.push([nm, false, 'ninguém']); continue; } god(() => faz(v, h)); const vivo = G.S.villagers.has(v.id); const livreJa = !Vg.wayIn(v) && !(vivo && v.inside === h.id && nm !== 'x'); const ab = G.S.buildings.has(h.id) && h.built && h.ip ? portas(h) : 0;
    fim(nm, livreJa && !ab, `${v.name}, ${h.type}#${h.id}: ${vivo ? 'vivo, ' + (v.inside ? 'dentro' : 'fora') : 'morto'}, ${ab} portas de dentro esquecidas abertas`); base = ruins();
  }
  ok('q4 os casos ruins no meio da caminhada: o save e o load, a morte, a mão do deus, o prédio que cai', casos.every(c => c[1]), casos.map(c => `${c[1] ? '' : 'RUIM — '}${c[0]}: ${c[2]}`).join(' | '));
}

if (on('q5')) {
  M.pronto(WORLD); const save0 = JSON.stringify(G.Save.serialize ? G.Save.serialize() : null), rng0 = G.S.rng; let n = 0, portasN = 0, erro = '';
  try { for (const b of G.S.buildings.values()) { if (!b.built || !b.ip || !In.has(b)) continue; n++; const L = P.lista(b); portasN += L.length; for (const d of L) { P.passa(b, d.id); if (!['aberta', 'fechada', 'trancada', 'arrombada'].includes(d.state)) erro = `${b.type}#${b.id}/${d.id}: ${d.state}`; } P.soleira(b); P.sozinha(b); P.presos(b); }
    for (const v of G.S.villagers.values()) { P.caminho(v); P.sala(v); P.cela(v); if (v.home && G.S.buildings.get(v.home) && !P.chave(v, G.S.buildings.get(v.home))) erro = `${v.name} sem a chave da própria casa`; } } catch (e) { erro = e.message; }
  const igual = JSON.stringify(G.Save.serialize ? G.Save.serialize() : null) === save0 && G.S.rng === rng0;
  ok('q5a as portas a ler: toda porta de todo prédio responde, e perguntar não muda o mundo', n > 20 && portasN > n && !erro && igual, `${n} prédios, ${portasN} portas${erro ? ', ERRO ' + erro : ''}; o save ${igual ? 'igual' : 'MUDOU'}`);
  // the rules of a trade, each on a door of a real building
  const casa = [...G.S.buildings.values()].find(b => b.built && b.ip && In.has(b) && G.BDEF[b.type].housing && In.plan(b) && In.plan(b).ok && In.plan(b).entrance && !In.insideOf(b.id).length);
  const e = In.plan(casa).entrance.door; let diz = null; const r1 = P.regra('prova-porteiro', (b, d) => (b === casa && d.id === e ? diz : null)), r2 = P.regra('prova-porteiro', () => 'aberta'); const est = {};
  for (const x of [null, 'aberta', 'fechada', 'trancada', 'arrombada']) { diz = x; const s = In.doorState(casa, e); est[x || 'nada'] = `${s.state}/${s.by}`; }
  const hosp = [...G.S.villagers.values()].find(v => livre(v) && !P.chave(v, casa)), dono = [...G.S.villagers.values()].find(v => v.home === casa.id); diz = 'trancada'; const t0 = hosp.task; god(() => { hosp.task = { type: 'rest', pri: 0 }; Vg.putIn(hosp, casa, 'força'); }); G.S.clock += 0.01; const comHosp = In.doorState(casa, e).state; god(() => Vg.putOut(hosp, 'força')); G.S.clock += 0.01; hosp.task = t0; const semHosp = In.doorState(casa, e).state;
  P.semRegra('prova-porteiro'); const depois = In.doorState(casa, e).by;
  ok('q5b a regra de um ofício: a porta segura, trancada, arrombada; um nome uma regra; ninguém sem chave trancado', r1 && !r2 && P.regraErr.join() === 'prova-porteiro' && est.aberta === 'aberta/oficio' && est.trancada === 'trancada/oficio' && est.arrombada === 'arrombada/oficio' && est.fechada === 'fechada/oficio' && est.nada !== '' && comHosp !== 'trancada' && semHosp === 'trancada' && depois !== 'oficio',
    `${casa.type}#${casa.id}: ${Object.keys(est).map(k => k + ' → ' + est[k]).join(', ')}; o nome repetido ${r2 ? 'ACEITO' : 'recusado'}; com ${hosp.name}, sem a chave, dentro: ${comHosp}; sozinha: ${semHosp}; sem a regra: ${depois}; o dono ${dono ? 'tem a chave: ' + P.chave(dono, casa) : '—'}`);
  P.regraErr.length = 0;
  // (an inner door — the gaoler's grating, a strongroom —: locked with nobody behind it, shut and no more with a guest without the key there)
  let dentro = 'nenhum prédio com porta de dentro', certo = false; const v = hosp, vt = v.task;
  for (const b of G.S.buildings.values()) { if (!b.built || !b.ip || !In.has(b) || P.chave(v, b) || In.insideOf(b.id).length) continue; const p = In.plan(b); if (!p || !p.ok || !p.doors.some(d => !d.outer && d.kind !== 'vao')) continue;
    const t = v.task = { type: 'prova', pri: 0 }; let alvo = null; const s = god(() => Vg.goIn(v, b, t, usosDe(b), { choose: L => (alvo = atras(b, L) || null) || L[0] })); const cam = alvo && s > 0 ? P.caminho(v) : null; G.S.clock += s + 0.2; const sala = P.sala(v);
    const q = cam && sala && cam.portas.map(o => o.id).find(id => !p.doors[id].outer && p.doors[id].rooms.includes(sala.id) && p.doors.filter(o => o.rooms.includes(sala.id)).length === 1);
    if (q !== undefined && q !== null) { P.regra('prova-carcereiro', (c, d) => (c === b && d.id === q ? 'trancada' : null)); const com = In.doorState(b, q).state; const só = P.sozinha(b, sala); god(() => Vg.putOut(v, 'força')); G.S.clock += 0.01; const sem = In.doorState(b, q).state; P.semRegra('prova-carcereiro'); certo = com === 'fechada' && sem === 'trancada' && !só && P.sozinha(b, sala); dentro = `${b.type}#${b.id} porta ${q}: com ${v.name} atrás dela, ${com}; vazia, ${sem}`; break; }
    god(() => { v.task = t; Vg.putOut(v, 'força'); }); G.S.clock += 0.01; }
  v.task = vt; ok('q5c a tranca de uma porta de dentro: nunca sobre quem não tem a chave', certo, dentro);
}
console.log(fails.length ? `PELA-PORTA: FALHOU (${fails.length}: ${fails.join(', ')})` : 'PELA-PORTA: PASSOU'); process.exit(fails.length ? 1 : 0);
