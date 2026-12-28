// pela-porta: o mundo pela porta (os interiores 3, a frente Q; D-1040 a D-1046), em Node.
//  q1 ninguém aparece dentro nem some de dentro: um mundo pronto vivido, cada entrada e cada saída de cada afazer olhada a cada passo —
//     entrar é andar da porta ao lugar (t.inW), sair é andar do lugar à porta (v.saiT) —; as exceções são as que o G.Vg.saltos diz, contadas e
//     impressas pelo porquê (G.Vg.PORQUE), e nenhuma mais: nem o perigo nem a pressa perdoam (L-2289); o verificador limpo;
//  q2 a porta de dentro (D-1041): fechada, aberta para quem chega ao vão, fechada de novo atrás dele — na ida, na volta e de um lugar a
//     outro —, em cada tipo de prédio do mundo que tem uma; nenhuma aberta sem ninguém nela;
//  q3 o preso (D-1042): vai amarrado pela rua até a porta da cadeia, entra por ela, a grade da cela abre para ele e fecha, fica sobre a
//     palha sozinho; a pena cumprida, sai andando pela grade e pela porta;
//  q4 os casos ruins no meio da caminhada: o save e o load (na entrada e na saída), a morte, a mão do deus, o prédio que cai — ninguém
//     preso num vão, nenhuma porta esquecida aberta, nenhum erro;
//  q5 as portas a ler e a dizer (G.Portas): quem passa, quem está à soleira, a sala de cada um, a chave, a cela; a regra de um ofício
//     (o porteiro que segura a porta aberta, o carcereiro que tranca, o ladrão que arromba), um nome uma regra, ninguém sem chave
//     trancado (a regra 440), e perguntar não muda o mundo; de um lugar a outro do prédio há sempre caminho a pé — da cama encostada à
//     parede, do trono, da fileira —, com os metros da linha dele, por nenhuma parede, e nenhuma porta de dentro fica de fora (L-2289).
//  q6 o que chama quem está na cama (D-1044, D-1045, L-2289): a cadeia da justiça, a execução, o golpe, a fuga do exército — cada um anda até a
//     porta, os de pressa correndo —; a guerra em casa e a que chega a quem já se levantava (ninguém sai para se esconder: dá meia-volta);
//     a casa em chamas e o inimigo à porta, no passo e no salto: a correr até a porta uma vez só (L-2548, L-2549);
//     o corpo tomado no meio da saída; o desmaiado levado para casa pelos dois; o preso sem guarda na rua e a fuga da noite; o fogo com
//     alguém no vão; a troca de lugar depois de um load; a sala de quem ainda anda; a tranca de um ofício que recusa quem não tem a
//     chave, na rua e por dentro; a regra que quebra, contada, sem derrubar as outras portas.
//   node qa/pela-porta.js [mundo]     ONLY=q2,q5 algumas partes (segundos); SEG=200 os segundos do q1 (minutos na metrópole)
const M = require('./nodemundo.js');
const G = M.load({ qa: true, extra: ['js/space.js', 'js/people3d.js', 'js/possess.js', 'js/interact.js', 'js/avatar.js', 'qa/interiores-inv.js', 'qa/porta-inv.js'], pacotes: false });
const ONLY = process.env.ONLY ? new Set(process.env.ONLY.split(',')) : null; const on = k => !ONLY || ONLY.has(k);
const fails = []; const ok = (name, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | pela-porta ${name} | ${info}`); if (!c) fails.push(name.split(' ')[0]); };
const WORLD = process.argv[2] || 'metropole', SEG = Number(process.env.SEG || 120);
const In = G.Interiors, P = G.Portas, Vg = G.Vg, V = G.Village; const god = f => { G.inSim++; try { return f(); } finally { G.inSim--; } };
const ruins = () => QA.check().filter(q => q.sev <= 2 || q.sys === 'porta').map(q => `[S${q.sev}] ${q.sys}: ${q.msg}`);
const novas = base => ruins().filter(q => !base.includes(q));
const solto = v => v.age >= 18 && v.age < 55 && v.hp > 60 && !v.captive && !v.jail && !v.aboard && !v.ug && !v.held && !(v.role === 'pescador' || v.role === 'marinheiro') && !G.Crime.law(v) && !(v.task && v.task.pri >= 3);
const livre = v => solto(v) && !v.inside;
const paz = () => { if (!(G.S.divinePeace > G.DAY_LEN * 0.5)) god(() => G.Politics.divinePeace()); for (const s of G.S.settlements.values()) { if (s.alarmT > 0) s.alarmT = 0; if (!(s.festPlan && s.festPlan.day === G.S.day && s.festPlan.done)) s.festPlan = { day: G.S.day, key: null, done: true }; } };
const nome = t => (t ? t.type : '-');

if (on('q1')) {
  M.pronto(WORLD); const base = ruins(); const ent = {}, sai = {}, ruim = {}; const inc = (o, k) => { o[k] = (o[k] || 0) + 1; }; let prev = new Map(), longe = 0; const andou = {}, dito = {};
  const snap = () => { prev = new Map(); for (const v of G.S.villagers.values()) prev.set(v.id, { i: v.inside, s: v.saiT, x: v.x, y: v.y, t: v.task, at: v.inside > 0 ? In.placeOf(v) : null, w: Vg.wayIn(v), c: G.S.clock }); };
  // (the exceptions said, by who did each — G.Vg.saltos —, since the last look: the last one of each person)
  const ditos = () => { const L = Vg.saltos().L, M = new Map(); for (const o of L) if (o.t > G.S.clock - 0.11) M.set(o.id + (o.out ? '>' : '<'), o); return M; };
  snap();
  for (let k = 0; k < SEG * 10; k++) {
    G.debug.step(0.1); const D = ditos();
    for (const v of G.S.villagers.values()) {
      const p = prev.get(v.id); if (!p || v.age < 2 || v.carried || v.inside === p.i) continue; const t = v.task;
      if (v.inside > 0) { const b = G.S.buildings.get(v.inside); if (!b) continue; const d = Vg.door(b); if (Math.hypot(p.x - d[0], p.y - d[1]) > Vg.IN_R + 0.6) { longe++; inc(ruim, `${nome(t)} de longe: ${v.name} #${v.id} em ${b.type}`); }
        if (t && t.inW > G.S.clock - 0.11) { inc(ent, nome(t)); inc(andou, 'entrou'); } else { const o = D.get(v.id + '<'); if (o && Vg.PORQUE[o.why] && o.why !== 'deus') inc(dito, 'entrou: ' + o.why); else inc(ruim, `${nome(t)} apareceu em ${b.type} (${v.name} #${v.id}${o ? ', «' + o.why + '»' : ''})`); } }
      if (p.i > 0) { const b = G.S.buildings.get(p.i); if (!b || !b.built) continue; if (p.s > 0) { inc(sai, nome(p.t)); inc(andou, 'saiu'); continue; }
        // (a walk shorter than the look: a step or two from the door — no more metres than a run makes in it)
        const o = D.get(v.id + '>'); if (o && Vg.PORQUE[o.why] && o.why !== 'deus') { inc(dito, `saiu: ${o.why}`); continue; }
        const w = p.w && !p.w.out && !p.w.from ? p.w : null; const m = w ? (w.s - (w.until - p.c)) * w.pace : p.at && p.at.use !== 'saida' && b.ip ? In.walkIn(b, p.at) : 0; if (o || m > Vg.walkMS(v) * Vg.RUN * 0.11 + 0.3) inc(ruim, `${nome(p.t)} → ${nome(t)} sumiu de ${b.type} (${v.name} #${v.id}, a ${m.toFixed(1)} m da porta${o ? ', «' + o.why + '»' : ''})`); else { inc(andou, 'saiu'); inc(sai, nome(p.t)); } }
    }
    snap();
  }
  // (and nobody taken from a place to another of a building, or in and out of it, for want of a way on foot in its plan)
  for (const o of Vg.saltos().L) if (o.why === 'sem caminho') { const v = G.S.villagers.get(o.id), b = G.S.buildings.get(o.b); inc(ruim, `${v ? v.name + ' #' + v.id : '#' + o.id} sem caminho a pé em ${b ? b.type + '#' + b.id : '#' + o.b}`); }
  const nv = novas(base), er = M.erros(); const R = Object.keys(ruim);
  ok('q1 ninguém aparece dentro nem some de dentro: cada um entra e sai andando pela porta, em todo afazer', (andou.entrou || 0) > 20 && (andou.saiu || 0) > 20 && !R.length && !longe && !nv.length && !Object.keys(er.mod).length,
    `${WORLD}, ${SEG} s: ${andou.entrou || 0} entradas andadas (${Object.keys(ent).sort().map(k => k + ' ' + ent[k]).join(', ')}), ${andou.saiu || 0} saídas (${Object.keys(sai).sort().map(k => k + ' ' + sai[k]).join(', ')}); sem a caminhada, com o porquê dito: ${Object.keys(dito).sort().map(k => k + ' ' + dito[k]).join(', ') || 'ninguém'}; sem porquê ${R.length ? R.slice(0, +(process.env.MAIS || 6)).map(k => `${k} ×${ruim[k]}`).join('; ') : 'nenhuma'}; verificador ${nv.length ? nv.slice(0, 3).join(' · ') : 'limpo'}; erros ${JSON.stringify(er.mod)}`);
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
    t.type = 'rest'; anda(b, v, () => Vg.goIn(v, b, t, uses, { choose: L => L.find(q => q.item === alvo.item && q.q === alvo.q) || L[0] })); const r2 = anda(b, v, () => { Vg.endTask(v); return Math.max(0, v.saiT - G.S.clock); }); if (r2.vaos.size) { voltas++; conf(r2, 'na volta'); }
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
      // (and one whose sentence ends between the jail's door and the straw: let go there, from where they are, and not once at the straw — L-2286)
      if (fora >= 0) {
        god(() => { Vg.endTask(v); v.jail = jail.id; v.jailUntil = G.S.day + 2; Vg.setTask(v, { type: 'wander', pri: 0 }); }); let k2 = 0; while (k2++ < 600 && v.jail && !(v.inside === jail.id && Vg.entering(v))) { if (k2 % 10 === 0) paz(); M.viver(0.1); }
        const vinha = v.inside === jail.id && Vg.entering(v); if (vinha) M.viver(0.1); const falta = vinha && Vg.entering(v) ? v.task.inW - G.S.clock : 0, a = P.em(v); god(() => { v.jailUntil = G.S.day; }); M.viver(0.1); const c = P.em(v), pulo = a && c ? Math.hypot(a.x - c.x, a.z - c.z) : 0;
        const solto = !v.jail && (Vg.leaving(v) || !v.inside); bom = bom && falta > 0.1 && solto && pulo < 1; info += `; a pena que acaba a caminho da palha, a ${falta.toFixed(1)} s dela: ${solto ? `solto ali${c ? `, a ${pulo.toFixed(2)} m de onde ia` : ''}` : `${v.name} NÃO foi solto (ainda a caminho da cela)`}`;
      }
      // (and one led on the rope whose sentence ends on the road: let go there, and the one who led goes back to their day — L-2286. The world may take
      // the first one off the rope before that — a beast by the last houses, a bolt of the storm the ready metropole opens in: then another is led)
      { const L = [...G.S.villagers.values()].filter(o => o !== v && o.set === set.id && livre(o)).sort((a, b) => G.dist2(b.x, b.y, dx, dy) - G.dist2(a.x, a.y, dx, dy) || a.id - b.id); let ia = false, dito = '; sem dois livres para a corda';
        for (const w of L.slice(0, 8)) {
          const g = livre(w) && L.filter(o => o !== w && livre(o) && G.W.canWalk(o.x, o.y, dx, dy)).sort((a, b) => G.dist2(a.x, a.y, w.x, w.y) - G.dist2(b.x, b.y, w.x, w.y) || a.id - b.id)[0]; if (!g) continue;
          god(() => { G.S.weather.rain = 0; if (G.S.weather.storm) G.S.weather.storm = 0; w.jail = jail.id; w.jailUntil = G.S.day + 2; Vg.setTask(w, { type: 'levado', by: g.id, pri: 5.4, kind: 'levado', anda: 1 }); Vg.setTask(g, { type: 'levar', id: w.id, jail: jail.id, pri: 3.2, kind: 'levar', st: 0 }); }); paz(); M.viver(1);
          ia = !!w.task && w.task.type === 'levado' && !w.inside && !!g.task && g.task.type === 'levar';
          if (!ia) { dito = `; a que acaba na corda: ${w.name} NÃO ia levado (${w.task ? w.task.type : 'sem afazer'})`; god(() => { w.jail = 0; w.jailUntil = 0; Vg.endTask(w); if (g.task && g.task.type === 'levar') Vg.endTask(g); }); continue; }
          const wx = w.x, wy = w.y; god(() => { w.jailUntil = G.S.day; }); M.viver(0.2); const ali = G.dist(w.x, w.y, wx, wy) < 1;
          const solto = !w.jail && !(w.task && w.task.type === 'levado') && !(g.task && g.task.type === 'levar'); bom = bom && solto && ali; dito = `; a que acaba na corda: ${solto ? `${w.name} solto na rua${ali ? '' : ', LONGE dali'}, ${g.name} largou a corda` : `${w.name} NÃO foi solto`}`; break;
        }
        bom = bom && ia; info += dito; }
      // (two of them, each in a cell; a save and a load: the same cells — the errand is not in the save, and the cells were given again in the order of the ids, at
      // every look —; one let go, the other stays where they are: through the bars before, L-2699)
      { for (const q of [...G.S.villagers.values()]) if (q.jail) god(() => { q.jail = 0; q.jailUntil = 0; Vg.endTask(q); }); M.viver(1); const dois = [...G.S.villagers.values()].filter(o => o.set === set.id && livre(o)).sort((a, b) => b.id - a.id).slice(0, 2); const [ax, ay] = Vg.door(jail);
        // (the one of the greater id goes in first: by the order of the ids they would change cells)
        for (const q of dois) { god(() => { Vg.endTask(q); q.jail = jail.id; q.jailUntil = G.S.day + 3; q.x = ax; q.y = ay; q.path = null; q.traits = q.traits.filter(t => t !== 'Corajoso'); Vg.setTask(q, { type: 'wander', pri: 0 }); }); let g = 0; while (g++ < 300 && !(q.inside === jail.id && !Vg.onWay(q))) { if (g % 10 === 0) paz(); M.viver(0.1); } }
        // (a save of before, without the list: each takes for theirs the cell they are in, whichever it is, and stays there)
        const soVelho = ids => { const q = G.S.villagers.get(ids[1]), j = G.S.buildings.get(jail.id), [px, py] = Vg.door(j); god(() => { Vg.endTask(q); q.jail = j.id; q.jailUntil = G.S.day + 3; q.x = px; q.y = py; q.path = null; Vg.setTask(q, { type: 'wander', pri: 0 }); }); let g = 0; while (g++ < 300 && !(q.inside === j.id && !Vg.onWay(q))) { if (g % 10 === 0) paz(); M.viver(0.1); }
          const o = JSON.parse(G.Save.serialize()); delete o.celas; M.abrir(o); paz(); M.viver(0.5); const b0 = onde(); god(() => { G.S.villagers.get(ids[1]).jailUntil = G.S.day; }); M.viver(0.2); const b1 = onde(); const ok2 = !/sem|fora/.test(b0.join()) && b0[0] !== b0[1] && b1[0] === b0[0]; bom = bom && ok2; velho = `; um save de antes, sem a lista: ${b0.join(' e ')}; solto o segundo, o primeiro em ${b1[0]}${ok2 ? '' : ' — ATRAVESSOU as grades'}`; }; let velho = '';
        const ids = dois.map(q => q.id), onde = () => ids.map(id => { const q = G.S.villagers.get(id), pl = q && q.inside === jail.id ? In.placeOf(q) : null; return pl ? `${pl.item}/${pl.q}` : q && q.inside ? 'sem lugar' : 'fora'; });
        const a0 = onde(); M.salvarCarregar(); const b2 = G.S.buildings.get(jail.id); void b2; const a1 = onde(); paz(); M.viver(0.5); const a2 = onde(); god(() => { G.S.villagers.get(ids[1]).jailUntil = G.S.day; }); M.viver(0.2); const a3 = onde();
        const certo = a0[0] !== a0[1] && !/sem|fora/.test(a0.join()) && a1.join() === a0.join() && a2.join() === a0.join() && a3[0] === a0[0]; bom = bom && certo; soVelho(ids); info += `; dois presos (#${ids[0]} e #${ids[1]}) nas celas ${a0.join(' e ')}, depois do load ${a2.join(' e ')}${a2.join() === a0.join() ? '' : ' — TROCARAM'}; solto o segundo, o primeiro em ${a3[0]}${a3[0] === a0[0] ? '' : ' — ATRAVESSOU as grades'}${velho}`; }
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
    if (!(v.inside === h.id) || !Vg.wayIn(v)) return null; if (sai) { G.S.clock += Vg.wayIn(v).s + 0.05; god(() => Vg.endTask(v)); if (!Vg.leaving(v)) return null; } G.S.clock += Vg.wayIn(v).s * 0.4; return Vg.wayIn(v) ? h : null;
  };
  const acha = sai => { for (const v of L()) { const h = poe(v, sai); if (h) return [v, h]; god(() => Vg.putOut(v, 'força')); } return [null, null]; };
  const portas = h => In.plan(h).doors.filter(d => !d.outer && d.kind !== 'vao' && In.doorState(h, d.id).by === 'passagem').length;
  const fim = (nm, c, x) => { M.viver(12); const nv = novas(base), er = Object.keys(M.erros().mod); casos.push([nm, c && !nv.length && !er.length, `${x}${nv.length ? '; ' + nv.slice(0, 2).join(' · ') : ''}${er.length ? '; erro em ' + er.join() : ''}`]); };
  { const [v, h] = acha(false); if (v) { const id = v.id, hid = h.id; M.salvarCarregar(); const w = G.S.villagers.get(id); const d = Vg.door(G.S.buildings.get(hid)); const at = Math.hypot(w.x - d[0], w.y - d[1]) < 0.3; const semW = !Vg.wayIn(w); fim('o save e o load no meio da entrada', at && semW, `${w.name}: ${w.inside === hid ? 'dentro, no lugar' : 'à porta'} (nenhuma caminhada velha: ${semW})`); } else casos.push(['o save e o load no meio da entrada', false, 'ninguém']); }
  base = ruins();
  { const [v, h] = acha(true); if (v) { const id = v.id, hid = h.id; M.salvarCarregar(); const w = G.S.villagers.get(id); fim('o save e o load no meio da saída', (!Vg.wayIn(w) || w.inside === hid) && !(w.saiT > G.S.clock && !w.inside), `${w.name}: ${w.inside === hid ? 'dentro' : 'à porta, fora'} ao abrir${w.saiT > G.S.clock && !w.inside ? ', com o relógio da saída ainda a correr' : ''}`); const w2 = G.S.villagers.get(id); if (w2 && w2.saiT > G.S.clock + Vg.WALK_MAX) casos.push(['a saída sem fim', false, String(w2.saiT)]); } else casos.push(['o save e o load no meio da saída', false, 'ninguém']); }
  base = ruins();
  for (const [nm, sai, faz] of [['a morte no meio da entrada', false, (v) => V.kill(v, 'doença')], ['a morte no meio da saída', true, v => V.kill(v, 'doença')], ['a mão do deus no meio da saída', true, v => { Vg.endTask(v); Vg.putOut(v, 'deus'); v.x += 3; }], ['o prédio que cai no meio da entrada', false, (v, h) => V.destroyBuilding(h, 'quake')]]) {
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
  // (from every place to every other of a building — two of each kind and people, twenty places of each spread over its plan —: there is a way on foot,
  // by no wall; its line and the world's metres of it agree — pulled straight it is a tenth shorter at the most —; and from the door to
  // each place, no inner door of the line lies before its first step)
  { const vist = {}, K = In.CELL, CS = In.CS; let nb = 0, pares = 0, pernas = 0; const sem = [], difer = [], muro = [], perdida = []; const tag = (b, a, c) => `${b.type}#${b.id} ${a ? a.it.kind + '.' + a.q : 'a porta'} → ${c.it.kind}.${c.q}`;
    const parede = (p, A, C) => { const g = p.grid.lv[A[2]], n = p.grid.n, d = Math.hypot(C[0] - A[0], C[1] - A[1]), k = Math.max(1, Math.ceil(d / 0.05)); let m = 0; for (let i = 1; i < k; i++) if (g && g[Math.floor((A[1] + (C[1] - A[1]) * i / k) / CS) * n + Math.floor((A[0] + (C[0] - A[0]) * i / k) / CS)] === K.WALL) m += d / k; return m; };
    const confere = (b, p, a, c, m) => { const w = In.pathIn(b, c, a || undefined); if (!w || m === Infinity) { sem.push(tag(b, a, c)); return null; } if (Math.abs(w.len - m) > 0.9 + 0.12 * Math.max(m, w.len)) difer.push(`${tag(b, a, c)}: ${m.toFixed(1)} m e a linha ${w.len}`);
      const em = q => !!q && !!(q.it.spots[q.q] || {}).on; w.pts.forEach((C, i) => { const A = w.pts[i - 1]; if (!A || A[2] !== C[2] || (i === 1 && em(a)) || (i === w.pts.length - 1 && em(c))) return; pernas++; if (parede(p, A, C) > 0.08) muro.push(tag(b, a, c)); }); return w; };
    for (const b of [...G.S.buildings.values()].sort((x, y) => x.id - y.id)) { if (!b.built || !b.ip || !In.has(b)) continue; const k0 = b.type + ':' + b.ip.c; if ((vist[k0] = (vist[k0] || 0) + 1) > 2) continue; const p = In.plan(b); if (!p || !p.ok) continue; nb++;
      const L = []; for (const [, Q] of In.table(b).byUse) for (const e of Q) if (e.ok) L.push({ b, lv: e.lv, x: e.x, z: e.z, use: e.use, item: e.it.id, it: e.it, q: e.q }); const S = L.filter((e, i) => i % Math.max(1, Math.ceil(L.length / 20)) === 0);
      for (const c of S) { const m = In.walkIn(b, c), w = confere(b, p, null, c, m); if (!w) continue; const t = v.task; v.task = { type: 'prova', pri: 0 }; Vg.still(v); god(() => { v.inside = b.id; G.Vg.within(v, b, { b, lv: p.entrance.lv || 0, x: p.entrance.x, z: p.entrance.z, use: 'caminho', item: null, it: null, q: -1 }, c); }); const cam = P.caminho(v); const quer = P.cruza(p, w.pts).filter(q => !p.doors[q.id].outer).length; if (cam && cam.portas.filter(q => !p.doors[q.id].outer).length < quer) perdida.push(tag(b, null, c)); Vg.still(v); v.inside = 0; v.task = t;
        for (const a of S) if (a.it !== c.it) { pares++; confere(b, p, a, c, In.walkBetween(b, a, c)); } } }
    const diz = (L, q) => (L.length ? `${L.length} ${q}: ${L.slice(0, 3).join('; ')}` : ''); const ruim = [diz(sem, 'SEM CAMINHO'), diz(difer, 'com os metros longe da linha'), diz(muro, 'por uma PAREDE'), diz(perdida, 'com uma porta de dentro de fora')].filter(Boolean);
    ok('q5d de todo lugar a todo lugar de um prédio há caminho a pé, pela sua linha, e por nenhuma parede', nb > 20 && pares > 1000 && !ruim.length, `${nb} prédios, ${pares} idas de um lugar a outro, ${pernas} pernas; ${ruim.join(' | ') || 'todas certas'}`); }
}
if (on('q6')) {
  M.pronto(WORLD); paz(); M.viver(1); let base = ruins(); const casos = []; const caso = (nm, c, x) => { const er = Object.keys(M.erros().mod); casos.push([nm, c && !er.length, x + (er.length ? '; erro em ' + er.join() : '')]); };
  const limpo = () => { const nv = novas(base); base = ruins(); return nv.length ? '; ' + nv.slice(0, 2).join(' · ') : ''; };
  // (one of the world put to bed at home by the proof's hand — by the door, the walk over —, m metres of the plan from the door at the least)
  const casaDe = v => { const h = G.S.buildings.get(v.home); return h && h.built && h.ip && In.has(h) && In.plan(h).ok ? h : null; };
  const deita = (v, m) => { const h = casaDe(v); if (!h) return null; god(() => { if (v.inside) Vg.putOut(v, 'deus'); Vg.endTask(v); const [dx, dy] = Vg.door(h); v.x = dx; v.y = dy; v.path = null; const t = Vg.setTask(v, { type: 'sleep', pri: 2.9, st: 2, home: h.id }); Vg.goIn(v, h, t, ['deitar'], { choose: Vg.bedChoice ? Vg.bedChoice(v, h) : null }); });
    // (the place is the sleeper's — read in the step, as asleep —: read as of one awake it was a bed, and the case began on the floor by the door, T-2187)
    const w = Vg.wayIn(v); let pl = null; god(() => { v.sleeping = true; pl = In.placeOf(v); v.sleeping = false; }); if (v.inside !== h.id || !w || !pl || !['deitar', 'chao'].includes(pl.use) || !(In.walkIn(h, pl) >= m)) { god(() => { Vg.endTask(v); Vg.putOut(v, 'deus'); }); return null; } G.S.clock += w.s + 0.05; v.sleeping = true; return h; };
  const L = f => [...G.S.villagers.values()].filter(v => livre(v) && (!f || f(v))).sort((a, b) => a.id - b.id);
  // (to be put to bed: of the street, or at home already — the town's world opens past midnight, and of its first people all but one were indoors, T-2187)
  const deCasa = f => [...G.S.villagers.values()].filter(v => solto(v) && (!v.inside || v.inside === v.home) && (!f || f(v))).sort((a, b) => a.id - b.id);
  const cama = (n, m, f) => { const out = []; for (const q of [m, m / 2]) for (const v of deCasa(f)) { if (out.length >= n) return out; if (!out.includes(v) && deita(v, q)) out.push(v); } return out; };
  // (after a call: still inside, on foot to the door — not in the street in the same step —, then out in the seconds of the walk)
  const olha = vs => { const m = vs.map(v => { const w = Vg.wayIn(v); return { v, h: v.inside, ok: v.inside > 0 && Vg.leaving(v) && !!w && w.s > 0.15, s: w ? w.s : 0, pressa: !!(w && w.run) }; }); let fora = 0; const t0 = G.S.clock; while (G.S.clock - t0 < Vg.WALK_MAX + 1 && m.some(q => q.ok && !q.t)) { paz(); M.viver(0.1); for (const q of m) if (!q.t && q.v.inside !== q.h) { q.t = G.S.clock - t0; fora++; } } return { ok: m.length > 0 && m.every(q => q.ok && q.t && q.t > q.s - 0.15 && q.t < q.s + 0.25), txt: m.map(q => `${q.v.name} ${q.ok ? `${q.s.toFixed(1)} s ${q.pressa ? 'a correr' : 'a pé'}, na rua aos ${q.t ? q.t.toFixed(1) : '—'}` : q.v.inside ? `NÃO saiu a pé (uma caminhada de ${q.s.toFixed(2)} s)` : 'NA RUA no mesmo passo'}`).join(', ') || 'ninguém', pressa: m.every(q => q.pressa) }; };
  const fac = f => v => G.Fac.idOfV(v) === f.id;
  const povo = G.Fac.all().filter(f => !f.dead && G.Fac.capitalOf(f.id)).sort((a, b) => G.Fac.pop(b.id) - G.Fac.pop(a.id))[0];
  const adulto = v => { const f = G.Fac.ofV(v); return !f || f.leader !== v.id; };
  { const vs = cama(3, 4, v => fac(povo)(v) && adulto(v)); god(() => G.Justice.jail(povo, vs, 'prova')); const r = olha(vs); caso('a cadeia da justiça', r.ok && vs.every(v => v.task && ['jail', 'condemned'].includes(v.task.type)), r.txt); god(() => { povo.execQ = []; for (const v of vs) Vg.endTask(v); }); }
  { const vs = cama(1, 4, v => fac(povo)(v) && adulto(v)); god(() => { povo.exec = null; G.Justice.sentence(povo, vs, 'prova', { quiet: true }); }); const r = olha(vs); caso('o condenado', r.ok, r.txt); god(() => { const e = (povo.exec && povo.exec.j) || 0; for (const v of vs) Vg.endTask(v); povo.exec = null; if (Array.isArray(G.S.execs)) G.S.execs = G.S.execs.filter(q => q.id !== e); }); }
  { const vs = cama(1, 4, v => { const q = G.Fac.ofV(v); return !!q && !q.coup && adulto(v) && !!G.Politics.ruler(q) && G.Politics.ruler(q) !== v; }); const f = vs.length ? G.Fac.ofV(vs[0]) : null; if (f && vs.length) god(() => G.Politics.startCoup(f, vs[0])); const r = olha(vs); caso('o golpe', r.ok && r.pressa, r.txt); god(() => { if (f) f.coup = null; for (const v of G.S.villagers.values()) if (v.coup) { v.coup = 0; if (v.task && v.task.type === 'combat') Vg.endTask(v); } }); }
  { const s = [...G.S.settlements.values()]; const vs = cama(2, 4); god(() => { for (const v of vs) { const para = s.find(q => q.id !== v.set && q.fac === G.Fac.idOfV(v)) || s.find(q => q.id !== v.set); Vg.endTask(v); Vg.setTask(v, { type: 'refugio', to: para.id, from: v.set, pri: 3.05, kind: 'refugio', st: 0 }); } }); const r = olha(vs); caso('quem foge do exército', r.ok && r.pressa, r.txt); god(() => { for (const v of vs) Vg.endTask(v); }); }
  // (the war at home: an enemy of the hand's in the street, seen by one in bed — one goes on in the house, hidden: never out to come in)
  { // (the emergency's own words, by its own door: a real enemy at war, fighting, 15 tiles off)
    const v = cama(1, 4, q => q.role !== 'guerreiro' && q.courage < 0.5 && !q.fury && q.role !== 'cacador')[0]; let saiu = 0, viu = 0, info = 'ninguém', morto = 0, leva = 0; const af = {};
    if (v) { const h = v.inside, meu = G.Fac.idOfV(v); const o = [...G.S.villagers.values()].find(q => livre(q) && q.id > v.id && G.Fac.idOfV(q) !== meu && G.Fac.idOfV(q) > 0 && q.role !== 'guerreiro');
      const ache = () => { for (let r = 4; r < 7.5; r += 0.5) for (let a = 0; a < 6.28; a += 0.4) { const x = v.x + Math.cos(a) * r, y = v.y + Math.sin(a) * r; if (G.W.walkableXY(x, y)) return [x, y]; } return null; }; const at = ache();
      if (o && at) { const guerra = () => god(() => { const R = G.Fac.rel(meu, G.Fac.idOfV(o)); if (R.st !== 'guerra' && G.S.clock > t0 && !paz1) paz1 = `; o mundo fez a paz aos ${(G.S.clock - t0).toFixed(1)} s (${R.st}), e o caso repôs a guerra`; R.st = 'guerra'; G.S.divinePeace = 0; }); const t0 = G.S.clock; let paz1 = '';
        while (G.S.clock - t0 < 20) { guerra(); if (o.task && o.task.type !== 'combat' || !o.task) god(() => { if (o.inside) Vg.putOut(o, 'deus'); o.task = { type: 'combat', id: v.id, pri: 9, age: 0, any: true, prova: 1 }; }); o.x = at[0]; o.y = at[1]; o.path = null; o.hp = 100; o.downT = 0; M.viver(0.1); if (!G.S.villagers.has(o.id)) { morto = (G.S.clock - t0).toFixed(1); break; } // (called to arms by the war of the case — into a band, or made a warrior by the town —: a force of the world, and no more one at home, T-2187)
          if (v.role === 'guerreiro' || v.role === 'cacador' || (v.task && ['band', 'muster'].includes(v.task.type))) { leva = (G.S.clock - t0).toFixed(1); break; } if (v.task) af[v.task.type] = (af[v.task.type] || 0) + 1; o.x = at[0]; o.y = at[1]; if (v.task && v.task.type === 'hide') viu++; if (v.inside !== h) saiu++; if (!G.S.villagers.has(v.id)) break; }
        info = `${v.name}, um inimigo a ${G.dist(v.x, v.y, at[0], at[1]).toFixed(1)} casas por 20 s: escondido ${(viu / 10).toFixed(1)} s, na rua ${(saiu / 10).toFixed(1)} s (${Object.keys(af).map(k => k + ' ' + (af[k] / 10).toFixed(1)).join(', ')}${morto ? '; o inimigo MORREU aos ' + morto : ''}${leva ? `; a guerra chamou às armas aos ${leva}` : ''}${paz1})`; god(() => { Vg.endTask(o); G.Politics.divinePeace(); }); } }
    caso('a guerra a quem está em casa', viu > 20 && !saiu, info); }
  { const v = cama(1, 4, q => q.home)[0]; let ok1 = false, info = 'ninguém'; if (v) { const h = v.inside; god(() => Vg.endTask(v)); G.S.clock += Vg.wayIn(v) ? Vg.wayIn(v).s * 0.4 : 0; const t = { type: 'hide', pri: 4.4, kind: 'hide', st: 2, stay: h }; god(() => Vg.setTask(v, t)); const volta = Vg.wayIn(v); const de = P.em ? P.em(v) : null; let rua = 0; for (let k = 0; k < 30; k++) { t.age = 0; t.chk = 5; M.viver(0.1); if (v.inside !== h) rua++; } ok1 = !rua && !!volta && !volta.out && v.task === t; info = `${v.name}, já a caminho da porta: ${volta && !volta.out ? `deu meia-volta, ${volta.s.toFixed(1)} s até o lugar (de ${de ? de.x.toFixed(1) + ';' + de.z.toFixed(1) : '?'})` : 'NÃO deu meia-volta'}; ${rua ? 'POSTO NA RUA' : 'ficou dentro'}`; god(() => { Vg.endTask(v); Vg.putOut(v, 'deus'); }); G.S.clock += 0.01; }
    caso('a guerra chega a quem já se levantou', ok1, info + limpo()); }
  // (driven out by a danger that goes on: the house on fire, an enemy at its door who lives before the one inside in the list of the people. Out at a run, once: in the
  // step the walk ends one is at the door, whoever speaks first in it. The danger read before the walk's end began it again from the bed for as long as it
  // lasted (L-2548), and at the skip who was put out by the enemy turned back to hide at every half-step (L-2549): both at the step and at the skip)
  const foge = (v, faz, salto) => { const h = v.inside, c0 = G.S.clock, w = In.walkIn(G.S.buildings.get(h), In.placeOf(v)) / Vg.walkMS(v) / Vg.RUN; let t = -1, n = 0, ult = 0, dono = 0; const ds = salto ? 1 : 0.1;
    for (let k = 0; k < 16 / ds && t < 0; k++) { faz(); if (salto) G.Main.skipStep(1); else G.debug.step(0.1); if (!G.S.villagers.has(v.id)) return { t: -1, n, w, morto: 1 }; if (v.saiT > ult + 1e-6) { n++; ult = v.saiT; } if (v.task && v.task.type === 'hide') dono++; if (v.inside !== h) t = G.S.clock - c0; } return { t, n, w, dono }; };
  // (from the place of the house the farthest from its door: a walk one can count)
  const longe = v => { const b = G.S.buildings.get(v.inside); god(() => In.hold(v, b, ['deitar', 'sentar', 'estar'], L => L.filter(p => Number.isFinite(p.din)).sort((p, q) => q.din - p.din)[0] || null)); };
  const contaFuga = (v, r) => `${v.name}, a ${(r.w || 0).toFixed(1)} s da porta: ${r.t < 0 ? `NUNCA saiu em 16 s${r.morto ? ' (morreu)' : ''}, ${r.n} caminhadas começadas` : `na rua aos ${r.t.toFixed(1)} s, ${r.n} caminhada(s)`}${r.dono ? `, ${r.dono} meias-voltas a esconder-se` : ''}`;
  for (const salto of [0, 1]) { const v = cama(1, 3, q => q.home)[0]; let certo = false, info = 'ninguém';
    if (v) { longe(v); const h = G.S.buildings.get(v.inside), k = h.y * G.N + h.x, hp = h.hp, f0 = G.S.fire[k]; v.hunger = 10; const r = foge(v, () => { G.S.fire[k] = 0.6; h.hp = hp; v.hp = 100; }, salto); G.S.fire[k] = f0; h.hp = hp; certo = r.t >= 0 && r.n <= 1 && r.t < r.w + (salto ? 1.6 : 0.5); info = contaFuga(v, r); god(() => { Vg.endTask(v); if (v.inside) Vg.putOut(v, 'deus'); }); }
    caso(`a casa em chamas, ${salto ? 'no salto' : 'no passo'}`, certo, info); limpo(); }
  { const ordem = new Map([...G.S.villagers.keys()].map((id, i) => [id, i])); const povoDe = q => G.Fac.idOfV(q);
    for (const salto of [0, 1]) { const o = [...G.S.villagers.values()].find(q => livre(q) && povoDe(q) > 0 && q.role !== 'guerreiro'); const v = o && cama(1, 3, q => ordem.get(q.id) > ordem.get(o.id) && povoDe(q) > 0 && povoDe(q) !== povoDe(o) && q.role !== 'guerreiro' && q.role !== 'cacador' && q.courage < 0.5 && !q.fury)[0]; let certo = false, info = 'ninguém';
      if (v) { longe(v); const h = G.S.buildings.get(v.inside), [dx, dy] = Vg.door(h), meu = povoDe(v), dele = povoDe(o); const R0 = G.Fac.rel(meu, dele).st; v.hunger = 10;
        const r = foge(v, () => { god(() => { const R = G.Fac.rel(meu, dele); R.st = 'guerra'; G.S.divinePeace = 0; if (!o.task || o.task.type !== 'combat' || o.task.id !== v.id) { if (o.inside) Vg.putOut(o, 'deus'); o.task = { type: 'combat', id: v.id, pri: 9, age: 0, any: true, prova: 1 }; } }); o.x = dx; o.y = dy; o.path = null; o.hp = 100; o.downT = 0; v.hp = 100; }, salto);
        certo = r.t >= 0 && r.t < r.w + (salto ? 2.1 : 0.7); info = `${contaFuga(v, r)} (${o.name} #${o.id}, antes de #${v.id} na lista)`; god(() => { G.Fac.rel(meu, dele).st = R0; Vg.endTask(o); Vg.endTask(v); if (v.inside) Vg.putOut(v, 'deus'); G.Politics.divinePeace(); }); }
      caso(`o inimigo à porta, ${salto ? 'no salto' : 'no passo'}`, certo, info); limpo(); } }
  // the body the god takes in the middle of the way out, and lets go in the room
  { const v = cama(1, 4, q => !q.captive)[0]; let certo = false, info = 'ninguém'; if (v && G.Possess) { const h = v.inside; god(() => Vg.endTask(v)); G.S.clock += Vg.wayIn(v) ? Vg.wayIn(v).s * 0.4 : 0; const em = P.em ? P.em(v) : null; const r = god(() => G.Possess.take(v)); const b = G.S.buildings.get(h); const px = [(v.x - b.x) * 4, (v.y - b.y) * 4]; const d = em ? Math.hypot(px[0] - em.x, px[1] - em.z) : 99; const relogio = v.saiT > 0; M.viver(0.3); const ficou = v.inside === h; god(() => G.Possess.release('deus')); const x0 = [v.x, v.y, v.inside]; G.debug.step(0.05); const salto = x0[2] && !v.inside; certo = r && r.ok && !relogio && !salto && ficou && d < 1.5; info = `${v.name}: tomado ${r && r.ok ? 'a ' + d.toFixed(1) + ' m de onde andava' : 'NÃO'}, o relógio da saída ${relogio ? 'FICOU nele' : 'desfeito'}; solto, ${salto ? 'POSTO NA RUA num passo' : 'segue de onde está'}`; }
    caso('o corpo tomado e solto na saída', certo, info + limpo()); }
  // (put down in the street by a hand in the middle of the walk out: there they stay, out — the walk's end does not bring them back to the door)
  { const v = cama(1, 4)[0]; let certo = false, info = 'ninguém'; if (v) { const h = G.S.buildings.get(v.inside); god(() => Vg.endTask(v)); const [dx, dy] = Vg.door(h); const p = G.W.nearestLand ? G.W.nearestLand(dx + 6, dy + 5, 8) : null; const at = p || [dx + 6, dy + 5]; const foi = Vg.leaving(v); v.x = at[0]; v.y = at[1]; v.path = null; M.viver(0.1); const d = G.dist(v.x, v.y, at[0], at[1]); certo = foi && !v.inside && d < 1; info = `${v.name}, a caminho da porta, posto na rua a ${G.dist(dx, dy, at[0], at[1]).toFixed(1)} casas: ${v.inside ? 'AINDA DENTRO' : 'fora'}, a ${d.toFixed(1)} casa de onde foi posto`; }
    caso('posto noutro lugar no meio da saída', certo, info + limpo()); }
  // the one fainted carried home: in by the door the two of them, the bed, the friend out again on foot
  { const v = L(q => casaDe(q) && !q.partner && In.walkIn && In.bedOf && In.bedOf(q))[0]; let certo = false, info = 'ninguém'; if (v && G.Ebrio) { const h = casaDe(v); const f = L(q => q !== v && q.home !== v.home)[0]; const [dx, dy] = Vg.door(h); god(() => { for (const q of [v, f]) { Vg.endTask(q); q.x = dx; q.y = dy; q.path = null; } G.Ebrio.prova(v, 1.5); v.ebrioD = 400; Vg.setTask(v, { type: 'arrastado', id: f.id, pri: 5, kind: 'arrastado', b: 0 }); Vg.setTask(f, { type: 'arrastar', id: v.id, pri: 5, kind: 'arrastar', b: 0, para: 'casa', st: 0 }); });
      let salto = false, juntos = 0, dentro = 0, cama1 = false, saiuF = false; for (let k = 0; k < 400; k++) { const a = v.inside; paz(); G.debug.step(0.1); if (!a && v.inside === h.id && !Vg.wayIn(v) && In.walkIn(h, In.placeOf(v)) > 1) salto = true; if (v.inside === h.id) dentro++; if (Vg.wayIn(v) && Vg.wayIn(f) && f.inside === h.id) juntos++; if (v.inside === h.id && v.task && v.task.type === 'desmaio' && !Vg.wayIn(v)) { const pl = In.placeOf(v); cama1 = !!pl && pl.use === 'deitar'; } if (cama1 && f.inside !== h.id) { saiuF = true; break; } }
      certo = !salto && juntos > 2 && cama1 && saiuF; info = `${v.name}, levado por ${f.name}: ${salto ? 'APARECEU na cama' : `os dois andaram ${(juntos / 10).toFixed(1)} s dentro`}, ${cama1 ? 'na cama' : 'NÃO na cama'}, o amigo ${saiuF ? 'saiu a pé' : 'NÃO saiu'}`; god(() => { G.Ebrio.prova(v, 0); v.ebrioD = 0; Vg.endTask(v); }); }
    caso('o desmaiado levado para casa', certo, info + limpo()); }
  // one on the way to the jail alone: no cell to break from; the guard called away with another of the watch near: the other takes the rope
  { const [set, jail] = cadeia(); let certo = false, info = 'nenhuma cadeia'; if (jail) { const [dx, dy] = Vg.door(jail); const v = L(q => q.set === set.id && G.W.canWalk(q.x, q.y, dx, dy) && G.dist(q.x, q.y, dx, dy) > 12)[0]; const gs = L(q => q.set === set.id && q !== v); if (v && gs.length > 1) { const tr = v.traits, r0 = gs.slice(0, 2).map(q => q.role), h0 = G.S.time; const perto = [v.x, v.y];
        god(() => { v.traits = ['Corajoso']; gs[0].role = gs[1].role = 'vigia'; for (const q of gs.slice(0, 2)) { Vg.endTask(q); q.x = perto[0]; q.y = perto[1]; q.path = null; q.think = 9; } v.jail = jail.id; v.jailUntil = G.S.day + 3; Vg.setTask(v, { type: 'levado', by: gs[0].id, pri: 5.4, kind: 'levado' }); Vg.setTask(gs[0], { type: 'levar', id: v.id, jail: jail.id, pri: 3.2, kind: 'levar', st: 0 }); });
        M.viver(0.3); god(() => { Vg.endTask(gs[0]); gs[0].role = 'agricultor'; });
        // (the town gives its people their trades back within the second: the other of the watch held to the watch, T-2187)
        for (let k = 0; k < 3; k++) { gs[1].role = 'vigia'; M.viver(0.1); } const tomou = v.task && v.task.type === 'levado' && v.task.by === gs[1].id && gs[1].task && gs[1].task.type === 'levar';
        for (const q of L(q => q.set === set.id)) if (q !== v && ['vigia', 'guerreiro'].includes(q.role)) { q._r = q.role; q.role = 'agricultor'; } const cr = gs[1]; cr._r = r0[1]; cr.role = 'agricultor'; god(() => Vg.endTask(cr)); M.viver(0.3); const fugiu = !v.jail && !v.inside; for (const q of G.S.villagers.values()) if (q._r) { q.role = q._r; delete q._r; } gs[0].role = r0[0]; gs[1].role = r0[1];
        // (the night's draw forced: every bold prisoner breaks out that can)
        const R = G.R; god(() => { v.jail = jail.id; v.jailUntil = G.S.day + 3; Vg.setTask(v, { type: 'cela', id: jail.id, pri: 5.3, kind: 'cela', st: 0 }); }); G.S.time = 0.95; let solto = false; for (let k = 0; k < 40 && !solto; k++) { G.R = () => 0.001; try { G.inSim++; G.Crime.update(0.5); } finally { G.inSim--; G.R = R; } if (!v.jail) solto = true; } G.S.time = h0;
        certo = tomou && fugiu && !solto; info = `${v.name}: chamado o guarda, ${tomou ? gs[1].name + ' tomou a corda' : 'NINGUÉM tomou a corda'}; sem ninguém da lei, ${fugiu ? 'fugiu na rua' : 'NÃO fugiu'}; a caminho da cadeia, de noite, ${solto ? '«FUGIU DA CADEIA» sem ter entrado' : 'nenhuma cela de que fugir'}`; god(() => { v.jail = 0; v.jailUntil = 0; v.traits = tr; Vg.endTask(v); }); } }
    caso('o preso na rua', certo, info); limpo(); }
  // the fire with someone in the doorway, the change of place after a load, the room of one still walking
  { const e = [...G.S.buildings.values()].filter(b => b.built && b.ip && In.has(b) && In.plan(b).ok && In.plan(b).doors.some(d => !d.outer && d.kind !== 'vao') && !In.insideOf(b.id).length); const v = L()[0]; let fogo = null, sala = null; const vt = v.task;
    for (const b of e) { const t = v.task = { type: 'prova', pri: 0 }; let alvo = null; const s = god(() => Vg.goIn(v, b, t, usosDe(b), { choose: Q => (alvo = atras(b, Q) || null) || Q[0] })); const cam = alvo && s > 0 ? P.caminho(v) : null; const q = cam && cam.portas.find(o => !In.plan(b).doors[o.id].outer);
      if (q && !fogo) { const c0 = G.S.clock; G.S.clock = Math.max(c0 + 0.02, q.t - 0.2); const s0 = P.sala(v), d0 = P.destino ? P.destino(v) : null, vazia = s0 && P.sozinha(b, s0); G.S.clock = q.t; const k = b.y * G.N + b.x; const antes = G.S.fire[k]; G.S.fire[k] = 0.5; const st = In.doorState(b, q.id), fg = ruins().filter(x => x.includes('no vão')); G.S.clock = q.t + 5; const st2 = In.doorState(b, q.id); G.S.fire[k] = antes; fogo = [st.state === 'aberta' && !fg.length && st2.state === 'bloqueada', `${b.type}#${b.id}: no vão ${st.state}, sem ninguém nele ${st2.state}`]; G.S.clock = c0 + s + 0.1; const s1 = P.sala(v); sala = [!!s0 && !!s1 && s0.id !== s1.id && !vazia && d0 && d0.id === s1.id, `${b.type}#${b.id}: ao entrar em ${s0 ? s0.fn + '#' + s0.id : '—'}${vazia ? ' (dada por VAZIA)' : ''}, a caminho de ${d0 ? d0.fn + '#' + d0.id : '—'}; ao chegar em ${s1 ? s1.fn + '#' + s1.id : '—'}`]; }
      god(() => { v.task = t; Vg.putOut(v, 'força'); }); G.S.clock += 0.01; if (fogo) break; }
    v.task = vt; caso('o fogo com alguém no vão', !!fogo && fogo[0], fogo ? fogo[1] : 'nenhuma porta'); caso('a sala de quem ainda anda', !!sala && sala[0], sala ? sala[1] : 'nenhuma'); limpo(); }
  // (the uses are those the house gives one with this errand, G.Lar.want: a place of another use is not given them, T-2187)
  { const vs = cama(1, 4); const v = vs[0]; let certo = false, info = 'ninguém'; if (v) { const h = casaDe(v); const outro = () => { const t = G.S.villagers.get(id).task || {}; return god(() => { const w = G.S.villagers.get(id); const nt = Vg.setTask(w, { type: 'lar', pri: 2, st: 1, stay: h.id }); return Vg.goIn(w, G.S.buildings.get(h.id), nt, ['aquecer', 'sentar', 'comer']); }); }; const id = v.id; const s1 = outro(); G.S.clock += s1 + 0.05; god(() => { const w = G.S.villagers.get(id); const nt = Vg.setTask(w, { type: 'sleep', pri: 2.9, st: 2, stay: h.id }); Vg.goIn(w, h, nt, ['deitar'], { choose: Vg.bedChoice ? Vg.bedChoice(w, h) : null }); const y = Vg.wayIn(w); if (y) G.S.clock += y.s + 0.05; w.sleeping = true; });
      M.salvarCarregar(); const w = G.S.villagers.get(id); const b2 = G.S.buildings.get(h.id); if (w.inside !== h.id) god(() => Vg.putIn(w, b2, 'save')); w.task = w.task || { type: 'sleep', pri: 2.9, st: 2 }; w.sleeping = true; const s2 = god(() => { const nt = Vg.setTask(w, { type: 'lar', pri: 2, st: 1, stay: h.id }); return Vg.goIn(w, b2, nt, ['aquecer', 'sentar', 'comer']); }); certo = s1 > 0.05 && s2 > 0.05; info = `${w.name}, da cama a outro lugar da casa: ${s1.toFixed(2)} s; a mesma troca depois do load: ${s2.toFixed(2)} s`; }
    caso('a troca de lugar depois de um load', certo, info); base = ruins(); }
  // a trade's lock (D-1045): one with no key refused at the door, the errand ended there, the reading says whose; the household goes in; an
  // inner door locked refuses the way to it; a rule that throws is counted, and the others go on
  { const v = L()[0]; const h = [...G.S.buildings.values()].find(b => b.built && b.ip && In.has(b) && G.BDEF[b.type].housing && In.plan(b).ok && In.plan(b).entrance && !P.chave(v, b) && [...G.S.villagers.values()].some(q => q.home === b.id && livre(q)) && G.W.canWalk(v.x, v.y, ...Vg.door(b))); const dono = [...G.S.villagers.values()].find(q => q.home === h.id && livre(q)); const e = In.plan(h).entrance.door;
    P.regra('prova-tranca', (b, d) => (b === h && d.id === e ? 'trancada' : null)); let r = {}; god(() => { const [dx, dy] = Vg.door(h); for (const q of [v, dono]) { Vg.endTask(q); const t = Vg.setTask(q, { type: 'visita-prova', pri: 1, st: 0 }); const g = Vg.gotoDoor(q, h); q.x = dx; q.y = dy; q.path = null; const s = Vg.goIn(q, h, t, ['sentar', 'deitar']); r[q === v ? 'v' : 'd'] = { g, s, in: q.inside === h.id, t: q.task === t, rec: P.recusado ? P.recusado(q) : null }; } });
    const V1 = r.v, D1 = r.d; god(() => { Vg.endTask(dono); Vg.putOut(dono, 'deus'); Vg.endTask(v); if (v.inside) Vg.putOut(v, 'deus'); }); G.S.clock += 0.01; P.semRegra('prova-tranca'); const livreAgora = P.pode ? P.pode(v, h) : null;
    const recusa = !V1.g && !V1.in && !V1.t && V1.rec && V1.rec.b === h.id && V1.rec.nome === 'prova-tranca' && D1.g && D1.in && !D1.rec && livreAgora === true;
    P.regra('prova-quebrada', b => b.nada.x); P.regra('prova-aberta', (b, d) => (b === h && d.id === e ? 'aberta' : null)); let st = '', lanca = ''; try { st = In.doorState(h, e).state; P.lista(h); } catch (x) { lanca = x.message; } const conta = G.modErr['Porta: prova-quebrada'] || 0; P.semRegra('prova-quebrada'); P.semRegra('prova-aberta'); delete G.modErr['Porta: prova-quebrada'];
    caso('a tranca de um ofício', !!recusa, `${h.type}#${h.id}: ${v.name}, sem a chave, ${V1.in ? 'ENTROU' : 'recusado à porta'}${V1.rec ? ` (${V1.rec.nome}, o afazer ${V1.rec.afazer} acabou)` : ''}; ${dono.name}, de casa, ${D1.in ? 'entrou' : 'RECUSADO'}`);
    caso('a regra que quebra', !lanca && st === 'aberta' && conta > 0, `${lanca ? 'DERRUBOU a porta: ' + lanca : `a outra regra respondeu «${st}»`}; contada ${conta} vez(es) no G.modErr`); }
  ok('q6 o que chama quem está na cama, a pé até a porta; a guerra, a casa em chamas, o inimigo à porta, o corpo, o desmaiado, o preso, o fogo, o load, a sala, a tranca e a regra que quebra', casos.every(c => c[1]), casos.map(c => `${c[1] ? '' : 'RUIM — '}${c[0]}: ${c[2]}`).join(' | '));
}

console.log(fails.length ? `PELA-PORTA: FALHOU (${fails.length}: ${fails.join(', ')})` : 'PELA-PORTA: PASSOU'); process.exit(fails.length ? 1 : 0);
