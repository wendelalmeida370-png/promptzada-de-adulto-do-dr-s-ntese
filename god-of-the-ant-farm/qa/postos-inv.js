// postos-inv: as regras do verificador para os postos de ofício (js/int-postos.js, a frente O: D-971, D-1000 a D-1005) — carregado
// depois do qa/qa.js (QA.more), como o praca-inv.js; o líder o junta (qa/junta-inv.js). Lê só as plantas que o jogo já fez
// (In.ready: nunca faz uma) e os postos delas — nenhuma pergunta muda o mundo:
//   · cada posto com o papel que o jogo conhece (In.PAPEIS), o que se faz nele, o cômodo e o lugar (S2);
//   · alcançado a pé da porta: o corpo cabe ali, ou ao lado da peça em que se senta ou se deita (S2);
//   · quem trabalha sentado tem o assento sobre a peça, na altura dele — ninguém sentado no ar (S2: regra 271);
//   · nada no corredor de 1 m que a receita guardou: nem a peça de um posto, nem quem fica de pé no seu (S2: regra 272);
//   · dois postos nunca com o mesmo nome (S2); uma obra e uma ruína não têm posto (S2);
//   · nenhum posto de uma regra se perde (K.chao sem chão: list.semLugar, S2), e dois postos de pé no chão nunca a menos de meio metro
//     um do outro — o repartidor só dá um deles (S2);
//   · a lista guardada é a que a planta dá agora: uma regra que leia o mundo dá outra depois (S1: D-1000);
//   · nenhuma pergunta torta às portas dos postos (In.postoErr, S2).
//   QA.postosJulga(plano, postos) → as frases do que está errado (as provas perguntam a mesma coisa: qa/postos.js, qa/padrao.js)
(function () {
  if (!window.QA || !QA.more) return;
  const CELL = 0.1; const inR = (r, x, z, e) => x >= r[0] - e && x <= r[2] + e && z >= r[1] - e && z <= r[3] + e;
  const rects = it => (it.parts && it.parts.length ? it.parts : [it.r]);
  // (the corridor as P.aisle swept it: the strips on the raster of their room, 10 cm a cell — not the floor a recipe keeps by hand
  // round a fire or at a counter's ends, in which its own pieces already stand —, turned to the lot. A piece is in it where it goes
  // in by more than a cell; one standing, where his cell and the four round it are the way's)
  const strips = QA.postosCorredor = function (p) {
    const In = G.Interiors, P = p._P; if (!P || !P.zones || !P.rooms) return [];
    const on = (x, o) => { const q = (x - o) / CELL; return Math.abs(q - Math.round(q)) < 0.07; };
    const of = z => P.rooms.findIndex(m => m.lv === z.lv && m.r && on(z.r[0], m.r[0]) && on(z.r[2], m.r[0]) && on(z.r[1], m.r[1]) && on(z.r[3], m.r[1]) && inR(m.r, z.r[0], z.r[1], 0.06) && inR(m.r, z.r[2], z.r[3], 0.06));
    // (a sweep is many strips of one room; one or two that fall on the raster by chance are a floor kept by hand — the axis of State)
    const by = new Map(); for (const z of P.zones) if (z.aisle && z.r) { const k = of(z); if (k >= 0) { if (!by.has(k)) by.set(k, []); by.get(k).push(z); } }
    return [...by.values()].filter(L => L.length >= 6).flat().map(z => { const a = In.toLoc(p.side, p.lot.w, z.r[0], z.r[1]), c = In.toLoc(p.side, p.lot.w, z.r[2], z.r[3]); return { lv: z.lv, r: [Math.min(a[0], c[0]), Math.min(a[1], c[1]), Math.max(a[0], c[0]), Math.max(a[1], c[1])] }; });
  };
  const deep = (a, z) => a[0] + CELL < z[2] && a[2] - CELL > z[0] && a[1] + CELL < z[3] && a[3] - CELL > z[1];
  QA.postosJulga = function (p, L) {
    const In = G.Interiors, why = [], ids = new Set(), its = new Map(p.items.map(it => [it.id, it])), Z = strips(p);
    for (const w of L.semLugar || []) why.push(`${w}: posto perdido — a sala não tem chão livre para ele (a receita dá um P.marks ou um P.zone)`);
    const floor = L.filter(q => q.item === null && q.de === 'regra'); floor.forEach((q, i) => { for (const e of floor.slice(0, i)) if (e.lv === q.lv && Math.hypot(e.x - q.x, e.z - q.z) < 0.5) why.push(`${q.papel}/${q.faz} e ${e.papel}/${e.faz}: dois postos no mesmo chão`); });
    for (const q of L) {
      const nm = `${q.papel}/${q.faz}@${q.fn}`; if (ids.has(q.id)) why.push(`dois postos «${q.id}»`); ids.add(q.id);
      if (!In.PAPEIS[q.papel]) why.push(`${nm}: o papel não está no In.PAPEIS`); if (!q.faz) why.push(`${nm}: sem o que se faz`);
      if (!p.rooms[q.room]) why.push(`${nm}: sem cômodo`); if (!Number.isFinite(q.x) || !Number.isFinite(q.z)) { why.push(`${nm}: sem lugar`); continue; }
      if (!q.ok) why.push(`${nm}: não se chega a pé (${q.item || 'o chão'})`);
      const it = its.get(q.item), sp = it && it.spots[q.q];
      if (q.senta) { const y = sp && sp.on ? In.rootY(it, sp, 'sit') : -1; if (!sp || !sp.on || !rects(it).some(r => inR(r, sp.x, sp.z, 0.03))) why.push(`${nm}: o assento fora da peça (sentado no ar)`); else if (!(y >= 0 && y <= 0.05 + (it.y || 0))) why.push(`${nm}: sentado a ${y.toFixed(2)} m do chão`); }
      const zs = Z.filter(z => z.lv === q.lv).map(z => z.r); if (!zs.length) continue;
      if (it ? rects(it).some(r => zs.some(z => deep(r, z))) : [[0, 0], [CELL, 0], [-CELL, 0], [0, CELL], [0, -CELL]].every(([dx, dz]) => zs.some(z => inR(z, q.x + dx, q.z + dz, 0)))) why.push(`${nm}: ${it ? it.kind : 'quem fica de pé'} no corredor`);
    }
    return why;
  };
  let turn = 0;
  const rule = function (add, s) {
    const In = G.Interiors; if (!In || !In.postos) return;
    if (In.postoErr && In.postoErr.n) add('postos', 2, `${In.postoErr.n} pergunta(s) torta(s) às portas dos postos: ${In.postoErr.last}`);
    const all = [...s.buildings.values()].filter(b => b.ip && In.TYPES[b.ip.t]); if (!all.length) return;
    for (const b of all) if ((b.type === 'ruin' || !b.built) && In.postos(b).length) { add('postos', 2, `${b.type}#${b.id}: ${In.postos(b).length} postos num prédio ${b.type === 'ruin' ? 'em ruína' : 'em obra'}`); break; }
    const made = all.filter(b => b.built && b.type !== 'ruin' && In.ready(b));
    for (let k = 0; k < Math.min(6, made.length); k++) { const b = made[(turn++ * 7919) % made.length]; const p = In.plan(b); if (!p || !p.ok) continue;
      if (JSON.stringify(In.postos(b)) !== JSON.stringify(In.postosDaPlanta(p))) add('postos', 1, `${b.type}#${b.id}: os postos guardados não são os que a planta dá agora — uma regra lê o mundo (int-postos.js: só a planta)`);
      for (const w of new Set(QA.postosJulga(p, In.postos(b)))) add('postos', 2, `${b.type}#${b.id} (${b.ip.c}): ${w}`); }
  };
  QA.more.push(rule); QA.postos = rule;
})();
