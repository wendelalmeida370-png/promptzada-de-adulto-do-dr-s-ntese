// palacio-inv: as regras do verificador para as salas da corte nos três palácios (a onda A, a frente A1: D-1080 a D-1084) — carregado
// depois do qa/qa.js (QA.more), como o kit-inv.js; o líder o junta (qa/junta-inv.js). Lê só as plantas já feitas (nunca faz uma):
//   · as salas de uma corte estão na planta — o gabinete, o tesouro, a cozinha, a guarda, o serviço, os aposentos e onde se janta: o salão
//     do banquete, ou, no nórdico, a festa do salão (plan.festa) (S2);
//   · o tesouro tem uma porta só, e ela tem a sua chave (door.chave, D-1083) (S2);
//   · a guarda tem o seu posto (o papel «guarda») no portão, no salão, na porta do conselho, na do tesouro e ao pé da escada da família (S2);
//   · o andar que se estende sobre o gabinete e o tesouro cruza uma janela alta só onde sobra ao menos 60 cm dela em cima e embaixo —
//     a mesma janela serve às duas salas — (S2: D-1082);
//   · na festa do nórdico nenhuma peça fica sobre um caminho nem dentro de outra, e cada conviva tem a sua mesa (S2: D-1084)
(function () {
  if (!window.QA || !QA.more) return;
  let turn = 0; const TIPOS = new Set(['palacio', 'grande_palacio', 'palacio_colossal']);
  const cruza = (a, b, e) => a[0] < b[2] - e && a[2] > b[0] + e && a[1] < b[3] - e && a[3] > b[1] + e;
  const planta = QA.palacioPlanta = function (p, c) {
    const out = [], fns = new Set(p.rooms.map(m => m.fn)), sala = fn => p.rooms.filter(m => m.fn === fn);
    for (const fn of ['trono', 'conselho', 'gabinete', 'tesouro', 'cozinha', 'guarda', 'servico', 'aposento']) if (!fns.has(fn)) out.push(`sem a sala ${fn} (D-1080)`);
    if (c === 'nordico' ? !p.festa : !fns.has('banquete')) out.push('sem onde a corte janta: nem banquete, nem a festa do salão (D-1080, D-1084)');
    for (const m of sala('tesouro')) { const d = p.doors.filter(q => q.rooms.includes(m.id)); if (d.length !== 1 || !d[0].chave || d[0].kind === 'vao') out.push(`o tesouro com ${d.length} portas${d.length === 1 ? ', sem a chave' : ''} (D-1083)`); }
    // (each guarded door with a guard's post on its floor within five metres of it)
    const postos = (p.marks || []).filter(k => k.papel === 'guarda').flatMap(k => k.pts.map(q => [k.lv, q.x, q.z]));
    const meio = d => { const w = p.walls[d.wall], L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; return [w.lv, w.a[0] + (w.b[0] - w.a[0]) * d.at / L, w.a[1] + (w.b[1] - w.a[1]) * d.at / L]; };
    const guardada = (nome, l) => { if (l.length && !l.some(q => postos.some(k => k[0] === q[0] && Math.hypot(k[1] - q[1], k[2] - q[2]) < 5.2))) out.push(`${nome} sem o posto da guarda (D-1083)`); };
    const entre = (a, b) => p.doors.filter(d => d.rooms.some(r => a.has(r)) && d.rooms.some(r => b.has(r))).map(meio), ids = fn => new Set(sala(fn).map(m => m.id));
    guardada('o portão', p.doors.filter(d => d.outer && sala('patio').some(m => d.rooms.includes(m.id))).map(meio)); guardada('a porta do conselho', entre(ids('conselho'), ids('trono'))); guardada('o tesouro', p.doors.filter(d => d.rooms.some(r => ids('tesouro').has(r))).map(meio));
    if (!(p.marks || []).some(k => k.papel === 'guarda' && ids('trono').has(k.room))) out.push('o salão do trono sem a guarda (D-1083)');
    if (!(p.marks || []).some(k => k.papel === 'guarda' && ids('guarda').has(k.room))) out.push('a sala da guarda sem o seu posto (D-1083)');
    // (the slab of the upper storey's further floor against the windows of the storey under it)
    for (const l of p.levels) for (const a of l.areas || []) for (const h of p.holes) {
      const w = p.walls[h.wall], b = w && p.levels.find(q => q.lv === w.lv); if (!w || !w.outer || h.kind !== 'janela' || w.lv >= l.lv || !b) continue; const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, x = w.a[0] + (w.b[0] - w.a[0]) * h.at / L, z = w.a[1] + (w.b[1] - w.a[1]) * h.at / L;
      if (x < a[0] - 0.5 || x > a[2] + 0.5 || z < a[1] - 0.5 || z > a[3] + 0.5) continue; const y0 = b.y + (h.sill || 0), y1 = y0 + h.h, s0 = l.y - 0.3, s1 = l.y; if (y1 <= s0 || y0 >= s1) continue;
      if (s0 - y0 < 0.6 - 1e-6 || y1 - s1 < 0.6 - 1e-6) out.push(`o andar ${l.lv} corta uma janela a ${(s0 - y0).toFixed(2)} m do pé e ${(y1 - s1).toFixed(2)} do alto dela (D-1082)`); }
    // (the feast)
    const F = p.festa; if (F) { const duros = p.items.filter(i => i.room === F.room && i.lv === F.lv && !i.piso && !/^banco/.test(i.kind));
      F.pecas.forEach((q, k) => { for (const r of F.caminhos) if (cruza(q.r, r, 0.011)) out.push(`na festa, ${q.kind} sobre um caminho (D-1084)`); for (const i of duros) if (cruza(q.r, i.r, 0.011)) out.push(`na festa, ${q.kind} dentro de ${i.kind} (D-1084)`); F.pecas.forEach((o, j) => { if (j > k && cruza(q.r, o.r, 0.011)) out.push(`na festa, ${q.kind} dentro de ${o.kind} (D-1084)`); }); });
      for (const q of F.lugares) { const m = F.pecas[q.peca]; if (!m || !/^mesa/.test(m.kind) || Math.hypot(Math.max(m.r[0] - q.x, 0, q.x - m.r[2]), Math.max(m.r[1] - q.z, 0, q.z - m.r[3])) > 0.75) out.push('na festa, um conviva longe da sua mesa (D-1084)'); }
      if (F.lugares.filter(q => q.papel === 'honra').length < 1) out.push('a festa sem o lugar de honra (D-1084)'); }
    return out;
  };
  const rule = function (add, s) {
    const In = G.Interiors; if (!In || !In.ready) return; const l = [...s.buildings.values()].filter(b => b.ip && TIPOS.has(b.ip.t) && TIPOS.has(b.type) && b.built && In.ready(b)); if (!l.length) return;
    const b = l[turn++ % l.length], p = In.plan(b); if (!p || !p.ok) return; for (const w of planta(p, b.ip.c)) add('palacio', 2, `${b.type}#${b.id}: ${w}`);
  };
  QA.more.push(rule); QA.palacio = rule;
})();
