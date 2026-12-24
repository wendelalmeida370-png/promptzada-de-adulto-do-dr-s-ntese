// palacio-inv: as regras do verificador para as salas da corte nos três palácios (a onda A, a frente A1: D-1080 a D-1084) — carregado
// depois do qa/qa.js (QA.more), como o kit-inv.js; o líder o junta (qa/junta-inv.js). Lê só as plantas já feitas (nunca faz uma):
//   · as salas de uma corte estão na planta — o gabinete, o tesouro, a cozinha, a guarda, o serviço, os aposentos e onde se janta: o salão
//     do banquete, ou, no nórdico, a festa do salão (plan.festa) (S2);
//   · o tesouro tem uma porta só, e ela tem a sua chave (door.chave, D-1083) (S2);
//   · a guarda tem o seu posto (o papel «guarda») no portão, no salão, na porta do conselho, na do tesouro e ao pé da escada da família (S2);
//   · o andar que se estende sobre o gabinete e o tesouro cruza uma janela alta só onde sobra ao menos 60 cm dela em cima e embaixo —
//     a mesma janela serve às duas salas — (S2: D-1082);
//   · na festa do nórdico nenhuma peça fica sobre um caminho nem dentro de outra, cada conviva tem a sua mesa, e nenhum fogo arde a menos
//     de 90 cm de quem come (S2: D-1084);
//   · nenhuma escada nasce numa sala de Estado; o hóspede chega à sua cama sem passar pela cozinha, pela guarda nem pelo dormitório do
//     pessoal; quem governa vai da cama à mesa de trabalho sem pisar no pátio — menos nas duas casas grandes do nórdico, todas no chão em
//     volta do pátio: dali a cama dá para o conselho ou para o vestíbulo — (S2: D-1085);
//   · nenhuma folha de porta bate numa peça nem em quem está de pé no seu lugar, e nada sólido fica diante de uma porta, na largura dela e
//     em noventa centímetros de passagem (S3: L-2325);
//   · da porta de uma sala de Estado vê-se a sua peça nobre, nunca um catre, um armário, a lenha, um braseiro nem uma escada; e da porta do
//     gabinete vê-se a mesa de quem governa (S3: D-1085);
//   · a audiência tem quem a dê, no seu estrado, com o escriba das petições; o banquete egípcio não tem braseiro; a cama de quem governa tem
//     passagem dos dois lados (S3: D-1086)
(function () {
  if (!window.QA || !QA.more) return;
  let turn = 0; const TIPOS = new Set(['palacio', 'grande_palacio', 'palacio_colossal']);
  const cruza = (a, b, e) => a[0] < b[2] - e && a[2] > b[0] + e && a[1] < b[3] - e && a[3] > b[1] + e;
  const planta = QA.palacioPlanta = function (p, c) {
    const out = [], fns = new Set(p.rooms.map(m => m.fn)), sala = fn => p.rooms.filter(m => m.fn === fn);
    for (const fn of ['trono', 'conselho', 'gabinete', 'tesouro', 'cozinha', 'guarda', 'servico', 'aposento']) if (!fns.has(fn)) out.push(`sem a sala ${fn} (D-1086)`);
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
    // (the ways between the rooms, by their doors and flights: from a room to another without a kind of room)
    const na = (lv, q) => (p.rooms.find(m => m.lv === lv && q[0] > m.r[0] - 0.4 && q[0] < m.r[2] + 0.4 && q[1] > m.r[1] - 0.4 && q[1] < m.r[3] + 0.4) || { id: -9 }).id, elos = p.doors.map(d => d.rooms).concat(p.stairs.filter(e => e.lv0 >= 0).map(e => [na(e.lv0, e.a), na(e.lv1, e.b)]));
    const fnDe = r => (p.rooms[r] || {}).fn, vai = (de, ate, sem) => { const f = [...de], v = new Set(f); for (let k = 0; k < f.length; k++) { if (ate.has(f[k])) return true; for (const e of elos) if (e.includes(f[k])) for (const r of e) if (r >= 0 && !v.has(r) && (ate.has(r) || !sem.includes(fnDe(r)))) { v.add(r); f.push(r); } } return false; };
    const doPapel = (fn, k) => new Set(p.items.filter(i => i.papel === k && fnDe(i.room) === fn).map(i => i.room));
    for (const m of sala('hospedes')) if (!vai(ids('patio'), new Set([m.id]), ['cozinha', 'servico', 'guarda'])) out.push('o hóspede só chega à sua cama pela casa do serviço (D-1085)');
    { const cama = doPapel('aposento', 'governante'), mesa = doPapel('gabinete', 'governante'); if (cama.size && mesa.size && !(c === 'nordico' && sala('audiencia').length) && !vai(cama, mesa, ['patio'])) out.push('quem governa só chega ao gabinete pelo pátio (D-1085)'); }
    const ESTADO = new Set(['trono', 'conselho', 'audiencia', 'banquete', 'gabinete', 'tesouro', 'aposento', 'jantar']);
    for (const e of p.stairs) { const x = (e.r[0] + e.r[2]) / 2, z = (e.r[1] + e.r[3]) / 2, m = p.rooms.find(q => q.lv === e.lv0 && x > q.r[0] && x < q.r[2] && z > q.r[1] && z < q.r[3]); if (m && ESTADO.has(m.fn)) out.push(`uma escada na sala ${m.fn} (D-1085)`); }
    // (each door: the sweep of its leaf, what stands before it, what one sees from it)
    const FEIO = /^(catre|armario|despensa|lenha|anforeira|jarros$|braseiro-estado|banquinho)/; let mesaVista = false;
    for (const d of p.doors) { if (d.kind === 'grade') continue; const w = p.walls[d.wall], L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, tx = (w.b[0] - w.a[0]) / L, tz = (w.b[1] - w.a[1]) / L, cx = w.a[0] + tx * d.at, cz = w.a[1] + tz * d.at, its = p.items.filter(i => i.lv === w.lv && !i.piso && !i.sobre && (i.h || 0) > 0.08), nm = d.rooms.map(r => fnDe(r) || 'rua').join('|');
      const lado = m => { const s = ((m.r[0] + m.r[2]) / 2 - cx) * -tz + ((m.r[1] + m.r[3]) / 2 - cz) * tx >= 0 ? 1 : -1; return [-tz * s, tx * s]; }, m0 = p.rooms[d.rooms[0]];
      if (d.kind !== 'vao' && m0) { const [nx, nz] = lado(m0), o = w.t / 2 - 0.04, bad = new Set(), pes = (p.marks || []).filter(k => k.lv === w.lv).flatMap(k => k.pts.map(q => [q.x, q.z, k.use]));
        for (const [h, W] of d.w > 1.5 ? [['a', d.w / 2], ['b', d.w / 2]] : [[d.hinge, d.w]]) { const s = h === 'b' ? -1 : 1, hx = cx - tx * s * d.w / 2 + nx * o, hz = cz - tz * s * d.w / 2 + nz * o;
          for (let a = 0; a <= 1.45; a += 0.1) for (let q = 0.1; q <= W; q += 0.1) { const x = hx + (tx * s * Math.cos(a) + nx * Math.sin(a)) * q, z = hz + (tz * s * Math.cos(a) + nz * Math.sin(a)) * q; for (const i of its) if (x > i.r[0] + 0.03 && x < i.r[2] - 0.03 && z > i.r[1] + 0.03 && z < i.r[3] - 0.03) bad.add(i.kind); for (const e of pes) if (Math.hypot(e[0] - x, e[1] - z) < 0.12) bad.add('quem está em ' + e[2]); } }
        for (const b of bad) out.push(`a folha ${nm} bate em ${b} (L-2325)`); }
      for (const r of d.rooms) { const m = p.rooms[r]; if (!m) continue; const [nx, nz] = lado(m), a = w.t / 2, h = d.w / 2 - 0.05, P = [[cx - tx * h + nx * a, cz - tz * h + nz * a], [cx + tx * h + nx * (a + 0.9), cz + tz * h + nz * (a + 0.9)]], R = [Math.min(P[0][0], P[1][0]), Math.min(P[0][1], P[1][1]), Math.max(P[0][0], P[1][0]), Math.max(P[0][1], P[1][1])];
        if (d.kind === 'vao' && d.w > 1.5) { // (a wide opening keeps a way of a metre, as every aisle (D-722))
          const ts = its.filter(i => i.room === r && cruza(i.r, R, 0.02)).map(i => { const q = [i.r[0], i.r[2]].flatMap(x => [i.r[1], i.r[3]].map(z => (x - cx) * tx + (z - cz) * tz)); return [Math.min(...q), Math.max(...q), i.kind]; }).sort((x, y) => x[0] - y[0]); let livre = 0, de = -d.w / 2; for (const q of [...ts, [d.w / 2, d.w / 2]]) { livre = Math.max(livre, q[0] - de); de = Math.max(de, q[1]); }
          if (livre < 1) out.push(`o vão ${nm} com ${livre.toFixed(2)} m livres, por ${ts.map(q => q[2]).join(', ')} (L-2325)`); }
        else if (d.w >= 0.85) for (const i of its) if (i.room === r && cruza(i.r, R, 0.02)) out.push(`${i.kind} diante da porta ${nm} (L-2325)`);
        if (!ESTADO.has(m.fn)) continue; let v = null; for (let q = a + 0.1; q < 30 && !v; q += 0.05) { const x = cx + nx * q, z = cz + nz * q; if (x < m.r[0] || x > m.r[2] || z < m.r[1] || z > m.r[3]) break; const i = its.find(o => o.room === r && o.r[0] - 0.05 < x && o.r[2] + 0.05 > x && o.r[1] - 0.05 < z && o.r[3] + 0.05 > z); if (i) v = i.kind; }
        if (v && FEIO.test(v)) out.push(`da porta ${nm} vê-se ${v} (D-1085)`); if (m.fn === 'gabinete' && v === 'mesa-gabinete') mesaVista = true; } }
    if (!mesaVista) out.push('de nenhuma porta do gabinete se vê a mesa de quem governa (D-1085)');
    // (who receives in the hall of audience; the Egyptian's feast; the bed of who governs)
    for (const m of sala('audiencia')) { const l = p.items.filter(i => i.room === m.id), e = l.find(i => i.kind === 'estrado-audiencia'); if (!e || !l.some(i => /^(juiz|mordomo)$/.test(i.papel || '') && i.sobre && cruza(i.r, e.r, 0)) || !l.some(i => i.papel === 'escriba')) out.push('a audiência sem quem a dê: o estrado, a cadeira, o escriba (D-1086)'); }
    if (c === 'egipcio') for (const i of p.items) if (/^brase/.test(i.kind) && fnDe(i.room) === 'banquete') out.push('um braseiro no banquete egípcio (D-1086)');
    for (const i of p.items) if (i.papel === 'governante' && i.kind === 'cama-casal') { const f = [Math.sin(i.ry), Math.cos(i.ry)], v = Math.abs(f[1]) > 0.5; for (const s of [-1, 1]) { const R = v ? [s < 0 ? i.r[0] - 0.8 : i.r[2], i.r[1] + 0.6, s < 0 ? i.r[0] : i.r[2] + 0.8, i.r[3] - 0.3] : [i.r[0] + 0.6, s < 0 ? i.r[1] - 0.8 : i.r[3], i.r[2] - 0.3, s < 0 ? i.r[1] : i.r[3] + 0.8]; const m = p.rooms[i.room].r; if (R[0] < m[0] - 0.01 || R[1] < m[1] - 0.01 || R[2] > m[2] + 0.01 || R[3] > m[3] + 0.01) out.push('a cama de quem governa encostada de um lado (D-1086)'); } }
    // (the feast)
    const F = p.festa; if (F) { const duros = p.items.filter(i => i.room === F.room && i.lv === F.lv && !i.piso && !/^banco/.test(i.kind));
      F.pecas.forEach((q, k) => { for (const r of F.caminhos) if (cruza(q.r, r, 0.011)) out.push(`na festa, ${q.kind} sobre um caminho (D-1084)`); for (const i of duros) if (cruza(q.r, i.r, 0.011)) out.push(`na festa, ${q.kind} dentro de ${i.kind} (D-1084)`); F.pecas.forEach((o, j) => { if (j > k && cruza(q.r, o.r, 0.011)) out.push(`na festa, ${q.kind} dentro de ${o.kind} (D-1084)`); }); });
      for (const q of F.lugares) { const m = F.pecas[q.peca]; if (!m || !/^mesa/.test(m.kind) || Math.hypot(Math.max(m.r[0] - q.x, 0, q.x - m.r[2]), Math.max(m.r[1] - q.z, 0, q.z - m.r[3])) > 0.75) out.push('na festa, um conviva longe da sua mesa (D-1084)'); }
      const fogo = p.items.filter(i => i.room === F.room && i.lv === F.lv && i.fire && !(F.mudadas || []).some(q => cruza(q.de, i.r, 0.1))).map(i => i.r).concat((F.mudadas || []).map(q => q.r));
      for (const q of F.lugares) if (fogo.some(r => Math.hypot(Math.max(r[0] - q.x, 0, q.x - r[2]), Math.max(r[1] - q.z, 0, q.z - r[3])) < 0.9)) { out.push('na festa, um fogo nas costas de quem come (D-1084)'); break; }
      if (F.lugares.filter(q => q.papel === 'honra').length < 1) out.push('a festa sem o lugar de honra (D-1084)'); }
    return out;
  };
  const rule = function (add, s) {
    const In = G.Interiors; if (!In || !In.ready) return; const l = [...s.buildings.values()].filter(b => b.ip && TIPOS.has(b.ip.t) && TIPOS.has(b.type) && b.built && In.ready(b)); if (!l.length) return;
    const b = l[turn++ % l.length], p = In.plan(b); if (!p || !p.ok) return; for (const w of planta(p, b.ip.c)) add('palacio', 2, `${b.type}#${b.id}: ${w}`);
  };
  QA.more.push(rule); QA.palacio = rule;
})();
