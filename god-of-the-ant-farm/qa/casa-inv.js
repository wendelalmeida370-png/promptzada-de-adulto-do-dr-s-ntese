// casa-inv: as regras do verificador para as casas do povo (os interiores 3, a onda B; a frente B0: D-1490 a D-1494) — carregado depois
// do qa/qa.js (QA.more), como o kit-inv.js; o qa/junta-inv.js o junta. Lê só as plantas já feitas (nunca faz uma), umas poucas por volta:
//   · quem dorme numa esteira da noite (it.noite) tem o retângulo dela para si: ninguém PARADO de pé dentro dela — quem passa, a caminho da
//     cama ou da porta (In.passage), passa (S2: D-1492);
//   · a esteira em que alguém dorme é a que a partilha das camas lhe deu (In.beds: regra 930) ou, de quem não é da casa, a que tomou (S2);
//     quem tem a sua dorme nela, nunca no chão com outro deitado na sua — salvo quem já lá estava (v.task.lugar) (S2: L-2904g); e a porta das
//     esteiras (In.esteiras: deitados) diz aberta a que tem alguém, e só essa (S2: L-2904f);
//   · ninguém dorme sobre a louça: com alguém numa esteira que cobre a de comer (plan.quadro.cobre), a mesa da casa está vazia (S3: L-2904k);
//   · a planta de uma casa com quadro: o fogo nunca debaixo do jirau (S2), a peça do povo na planta, nenhuma esteira da noite sobre
//     uma peça de pé, um lance ou um alçapão, e nada pendurado, à altura de uma cabeça, por cima de onde se anda (S2: L-2904v)
// E o que uma casa sabe de si (a frente B1: D-1500 a D-1504), em todas as casas e, os cômodos, numas poucas por volta das que têm a planta feita:
//   · como nasceu (b.nasceu), os riscos das crianças (b.riscos, doze no máximo), de quem é cada cômodo (b.lote) e o que se gastou (h.uso) na
//     forma combinada, e a memória das mudanças de cada um (v.moves) com o seu código, seis no máximo (S2);
//   · o degrau de uma casa é 0, 1 ou 2 (S2); quem mora nela está num cômodo, e num só; uma cama é de um cômodo só; uma família não tem dois; e a cama
//     que a partilha dá a cada um é uma cama só de um (os dois de uma cama de casal, dois lugares) (S2)
// QA.casaPlanta(p) → [o que está errado numa planta], para as provas das plantas (qa/casa-planta.js) e para as frentes que vêm depois
(function () {
  if (!window.QA || !QA.more) return;
  const cruza = (a, c, e) => Math.min(a[2], c[2]) - Math.max(a[0], c[0]) > e && Math.min(a[3], c[3]) - Math.max(a[1], c[1]) > e;
  const queima = k => { const D = G.Interiors.ITEMS[k]; return !!(D && D.fire); };
  QA.casaPlanta = function (p) {
    const out = [], In = G.Interiors; if (!p || !p.items) return out; const N = p.items.filter(i => i.noite), de = p.items.filter(i => !i.noite && !i.mole && !i.niche && !i.piso);
    for (const e of N) {
      for (const i of de) if (i.lv === e.lv && cruza(e.r, i.r, 0.03)) out.push(`a ${e.kind} da noite sobre ${i.kind} (piso ${e.lv})`);
      for (const s of p.stairs) if (s.kind !== 'degraus' && ((s.lv0 === e.lv && cruza(e.r, s.r, 0.03)) || (s.lv1 === e.lv && s.hole && cruza(e.r, s.hole, 0.03)))) out.push(`a ${e.kind} da noite sobre a escada (piso ${e.lv})`);
      for (const i of de) if (i.lv === e.lv && queima(i.kind)) { const g = In.fireGap(i.kind) - 0.03; if (g > 0 && cruza(e.r, [i.r[0] - g, i.r[1] - g, i.r[2] + g, i.r[3] + g], 0)) out.push(`a ${e.kind} da noite a menos de ${In.fireGap(i.kind)} m do fogo (${i.kind})`); }
    }
    for (let k = 0; k < N.length; k++) for (let j = k + 1; j < N.length; j++) if (N[k].lv === N[j].lv && cruza(N[k].r, N[j].r, 0.03)) out.push('duas esteiras da noite uma sobre a outra');
    const Q = p.quadro; if (Q) {
      const J = p.levels.find(l => l.kind === 'jirau'), leito = J && p.rooms.find(m => m.lv === J.lv); if (leito) for (const i of de) if (i.lv === Q.lv && queima(i.kind) && cruza(i.r, leito.r, 0.05)) out.push(`o fogo (${i.kind}) debaixo do jirau`);
      if (!p.items.some(i => i.id === Q.heroi)) out.push('um quadro sem a peça do povo');
      // (o que pende sem parede atrás e sem peça debaixo, mais baixo que uma cabeça: quem passa atravessa-o — L-2904v)
      const encosta = i => p.walls.some(w => w.lv === i.lv && w.kind !== 'guarda-corpo' && (Math.abs(w.a[1] - w.b[1]) < 1e-6) === (i.r[2] - i.r[0] >= i.r[3] - i.r[1]) && cruza([Math.min(w.a[0], w.b[0]) - w.t / 2, Math.min(w.a[1], w.b[1]) - w.t / 2, Math.max(w.a[0], w.b[0]) + w.t / 2, Math.max(w.a[1], w.b[1]) + w.t / 2], i.r, -0.06));
      for (const i of p.items) if (i.lv === Q.lv && i.y > 0.3 && i.y < In.BODY.h && !encosta(i) && !de.some(d => d !== i && d.lv === i.lv && !(d.y > 0.3) && d.r[0] < i.r[0] + 0.1 && d.r[2] > i.r[2] - 0.1 && cruza(d.r, i.r, 0))) out.push(`${i.kind} pendurado a ${i.y} m por cima de onde se anda: quem passa atravessa-o`);
    }
    return out;
  };
  let volta = 0;
  const regra = function (add, s) {
    const In = G.Interiors; if (!In || !In.TYPES || !In.esteiras) return;
    const casas = [...s.buildings.values()].filter(b => b.built && b.type !== 'ruin' && b.ip && In.TYPES[b.ip.t] && In.TYPES[b.ip.t].use === 'casa' && In.ready && In.ready(b)); if (!casas.length) return;
    for (let k = 0; k < Math.min(8, casas.length); k++) {
      const b = casas[(volta++ * 7919) % casas.length], p = In.plan(b); if (!p || !p.ok) continue; const nm = `${b.type}#${b.id}`;
      if (p.quadro || p.items.some(i => i.noite)) for (const q of QA.casaPlanta(p)) add('casa', 2, `${nm}: ${q} (D-1491)`);
      if (!p.items.some(i => i.noite)) continue;
      const L = In.places(b), E = In.esteiras(b); const deita = [...L.by].filter(([id, q]) => q.it && q.it.noite && s.villagers.get(id) && s.villagers.get(id).sleeping);
      for (const [id, q] of deita) { const e = E.find(o => o.it.id === q.it.id), v = s.villagers.get(id); if (v.home === b.id && E.some(o => o.donos.includes(id)) && !(e && e.donos.includes(id)) && !(v.task && v.task.lugar)) add('casa', 2, `${nm}: ${v.name || id} dorme numa esteira que a partilha das camas não lhe deu (regra 930)`); }
      { const diz = new Set(E.flatMap(e => e.deitados.map(id => id + '|' + e.it.id))), sao = new Set(deita.map(([id, q]) => id + '|' + q.it.id)); for (const x of sao) if (!diz.has(x)) add('casa', 2, `${nm}: ${x.split('|')[0]} dorme numa esteira que o jogo diz enrolada (L-2904f)`); for (const x of diz) if (!sao.has(x)) add('casa', 2, `${nm}: a esteira de ${x.split('|')[0]} aberta, e ninguém nela (L-2904f)`); }
      for (const [id, pl] of In.beds(b).by) { const q = L.by.get(id), v = s.villagers.get(id); if (!pl.it.noite || !v || !v.sleeping || !q || q.it) continue; const o = deita.find(([k, d]) => k !== id && d.it.id === pl.it.id && !((s.villagers.get(k).task || {}).lugar)); if (o) add('casa', 2, `${nm}: ${v.name || id} no chão, e outro (${o[0]}) deitado na sua esteira (L-2904g)`); }
      { const C = p.quadro && p.quadro.cobre && p.quadro.cobre.length ? p.items.filter(i => p.quadro.cobre.includes(i.id)) : [], W = C.length && deita.some(([, q]) => C.some(m => m.lv === q.lv && cruza(m.r, q.it.r, 0.01))) && G.Atmos && G.Atmos.within ? G.Atmos.within(b) : null; if (W && W.casa && W.casa.mesa && W.casa.mesa.length) add('casa', 3, `${nm}: alguém dorme sobre a louça da mesa (L-2904k)`); }
      for (const [id, q] of L.by) { if (q.it && q.it.noite) continue; const v = s.villagers.get(id); if (!v || (In.passage && In.passage(v))) continue;
        const e = deita.find(([, d]) => d.lv === q.lv && q.x > d.it.r[0] + 0.02 && q.x < d.it.r[2] - 0.02 && q.z > d.it.r[1] + 0.02 && q.z < d.it.r[3] - 0.02); if (e) add('casa', 2, `${nm}: ${v.name || id} parado dentro da esteira em que alguém dorme (D-1492)`); }
    }
  };
  // (what a house knows of itself: the records' forms in every house — a glance at each —, the rooms and the beds in a few)
  const COMO = { povo: 1, maos: 1, comprada: 1, dada: 1, aluguel: 1 }, MUDA = { comprou: 1, alugou: 1, levantou: 1, cedida: 1, maos: 1, paco: 1, voltou: 1, saiu: 1, par: 1, deixou: 1, vendeu: 1, paredes: 1, casa: 1 };
  const obj = o => !!o && typeof o === 'object' && !Array.isArray(o), int = n => Number.isInteger(n) && n >= 0;
  QA.casaSabe = function (b, s) { // → [what is wrong in the record of one house]
    const out = [], n = b.nasceu, R = b.riscos, Q = b.lote, U = b.uso;
    if (n && !(obj(n) && COMO[n.como] && int(n.dia) && n.dia <= s.day && int(n.quem))) out.push('nasceu ' + JSON.stringify(n));
    if (R) { const k = obj(R) ? Object.keys(R) : ['?']; if (!obj(R) || k.length > 12) out.push(k.length + ' riscos, ou de outra forma'); else for (const i of k) { const r = R[i]; if (!(Array.isArray(r) && int(r[0]) && int(r[1]) && (!r[1] || r[1] >= r[0]))) { out.push(`o risco de ${i}: ${JSON.stringify(r)}`); break; } } }
    if (Q && !(obj(Q) && Object.keys(Q).every(k => int(+k) && int(Q[k])))) out.push('lote ' + JSON.stringify(Q).slice(0, 80));
    if (U && !(obj(U) && Object.keys(U).every(k => Array.isArray(U[k]) && U[k][0] > 0 && int(U[k][1]) && U[k][1] <= s.day))) out.push('uso ' + JSON.stringify(U).slice(0, 80));
    if (b.ip && b.ip.q !== undefined && !(b.ip.q === 0 || b.ip.q === 1 || b.ip.q === 2)) out.push('degrau ' + b.ip.q);
    return out;
  };
  QA.casaComodos = function (b, mora) { // → [what is wrong in the rooms and the beds of one house, its plan made]; mora: the ids of who lives there
    const out = [], C = G.Lar.comodos(b), visto = new Set(), camas = new Set(), fams = new Set();
    for (const c of C) { for (const id of c.fam) { if (visto.has(id)) out.push(`${id} em dois cômodos`); visto.add(id); if (!mora.includes(id)) out.push(`${id} num cômodo de casa que não é a sua`); } for (const q of c.camas) { const k = q.join(':'); if (camas.has(k)) out.push(`a cama ${k} de dois cômodos`); camas.add(k); } for (const f of c.familias || []) { if (fams.has(f)) out.push(`a família ${f} em dois cômodos`); fams.add(f); } }
    for (const id of mora) if (!visto.has(id)) out.push(`${id} sem cômodo`);
    const r = G.Interiors.beds(b), de = new Map(); for (const [id, q] of r.by) { const k = q.it.id + ':' + q.q; if (de.has(k)) out.push(`a cama ${k} dada a ${de.get(k)} e a ${id}`); de.set(k, id); }
    const livre = r.places.some(q => !q.crib && !de.has(q.it.id + ':' + q.q)); if (livre && r.floor.some(id => mora.includes(id))) out.push('um da casa no chão com cama livre');
    return out;
  };
  let vez = 0;
  const sabe = function (add, s) {
    const In = G.Interiors; if (!G.Lar || !G.Lar.comodos || !In) return; const casas = [];
    for (const b of s.buildings.values()) { if (!b.built || !G.BDEF[b.type] || !G.BDEF[b.type].housing) continue; casas.push(b); for (const q of QA.casaSabe(b, s)) add('casa', 2, `${b.type}#${b.id}: ${q} (D-1500)`); }
    for (const v of s.villagers.values()) { const M = v.moves; if (!M) continue; if (!Array.isArray(M) || M.length > 6 || M.some(m => !Array.isArray(m) || !(m[0] <= s.day) || typeof m[1] !== 'string' || (m[2] !== undefined && !MUDA[m[2]]))) add('casa', 2, `${v.name}#${v.id}: a memória das mudanças de outra forma ${JSON.stringify(M).slice(0, 90)} (D-1503)`); }
    const feitas = casas.filter(b => b.type !== 'ruin' && b.ip && In.ready && In.ready(b)); if (!feitas.length) return; const olha = []; for (let k = 0; k < Math.min(4, feitas.length); k++) olha.push(feitas[(vez++ * 7919) % feitas.length]);
    const mora = new Map(olha.map(b => [b.id, []])); for (const v of s.villagers.values()) { const l = v.home && mora.get(v.home); if (l) l.push(v.id); }
    for (const b of new Set(olha)) for (const q of QA.casaComodos(b, mora.get(b.id))) add('casa', 2, `${b.type}#${b.id}: ${q} (D-1501)`);
  };
  QA.more.push(regra); QA.casa = regra; QA.more.push(sabe); QA.casaSabeRegra = sabe;
})();
