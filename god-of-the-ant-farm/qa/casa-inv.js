// casa-inv: as regras do verificador para as casas do povo (os interiores 3, a onda B; a frente B0: D-1490 a D-1494) — carregado depois
// do qa/qa.js (QA.more), como o kit-inv.js; o qa/junta-inv.js o junta. Lê só as plantas já feitas (nunca faz uma), umas poucas por volta:
//   · quem dorme numa esteira da noite (it.noite) tem o retângulo dela para si: ninguém PARADO de pé dentro dela — quem passa, a caminho da
//     cama ou da porta (In.passage), passa (S2: D-1492);
//   · a esteira em que alguém dorme é a que a partilha das camas lhe deu (In.beds: regra 930) ou, de quem não é da casa, a que tomou (S2);
//   · a planta de uma casa com quadro: o fogo nunca debaixo do jirau (S2), a peça do povo na planta, e nenhuma esteira da noite sobre
//     uma peça de pé, um lance ou um alçapão (S2)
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
      for (const [id, q] of L.by) { if (q.it && q.it.noite) continue; const v = s.villagers.get(id); if (!v || (In.passage && In.passage(v))) continue;
        const e = deita.find(([, d]) => d.lv === q.lv && q.x > d.it.r[0] + 0.02 && q.x < d.it.r[2] - 0.02 && q.z > d.it.r[1] + 0.02 && q.z < d.it.r[3] - 0.02); if (e) add('casa', 2, `${nm}: ${v.name || id} parado dentro da esteira em que alguém dorme (D-1492)`); }
    }
  };
  QA.more.push(regra); QA.casa = regra;
})();
