// passeio: a prova do passeio pelos palácios (js/passeio.js, a porta G.Possess.pousa — D-1241 a D-1243), em Node, nos mundos prontos com
// palácios (e no da vitrine, quando ele existe). Segundos.
//   p1  todo palácio tem os seus lugares, e cada lugar um chão onde os pés ficam, olhando para o que se vai ver; do ponto do salão ao trono
//       há caminho pela planta
//   p2  a mão do deus só põe o corpo onde se fica: uma parede, um móvel, a água, um chão aberto, um prédio em obra — recusados, e o corpo
//       onde estava; no salão, dentro (o prédio, o andar, a porta)
//   p3  só ler não muda nada: o mundo inteiro (o save) e o acaso são os mesmos depois de perguntar tudo ao passeio
//   p4  no meio de uma visita, o save e o load: o corpo no mesmo lugar, o verificador limpo, e o mundo vivendo vinte segundos
//   p5  o dia e a noite a um toque só no mundo da vitrine
//   p6  de quem é o corpo: quem governa quando mora ali; nunca uma criança nem quem a cidade não pode mandar, nem quem leva carga nos braços
//       havendo quem não leve (L-2621)
//   p7  quando o palácio cai com o corpo dentro, o passeio não quebra e a lista não o tem mais
//   p8  a primeira vista (D-1282): todo palácio tem a do salão e a da fachada, o olho passa livre do começo ao fim e acaba atrás do corpo, e a
//       do trono começa perto dele
//   node qa/passeio.js [mundo ou save.json,…]        ONLY=p1,p2
const path = require('path'), fs = require('fs'); const T = require(path.join(__dirname, 'visual', 'tres-node.js')); const { G, M } = T.load({ extra: [] });
const Pa = G.Passeio, TL = G.Space.TILE; const has = k => fs.existsSync(path.join(__dirname, '..', 'worlds', k + '.js'));
const MUNDOS = (process.argv[2] || ['vitrine', 'metropole', 'mega'].filter(has).join(',')).split(','); const ONLY = (process.env.ONLY || '').split(',').filter(Boolean); const on = p => !ONLY.length || ONLY.includes(p);
const bad = []; let n = 0; const ok = (c, m) => { n++; if (!c) bad.push(m); return c; };
const dig = () => { const s = JSON.stringify(G.Save.serialize()); let h = 5381; for (let i = 0; i < s.length; i++) h = ((h << 5) + h + s.charCodeAt(i)) | 0; return s.length + ':' + h; };
const inteiro = b => b.w * TL;
for (const M0 of MUNDOS) {
  const W = path.basename(M0, '.json'); if (/\.json$/.test(M0)) M.abrir(JSON.parse(fs.readFileSync(M0, 'utf8'))); else M.pronto(M0); const L = Pa.sedes(); console.log(`[${W}] ${L.length} palácios: ${L.map(b => Pa.nome(b).titulo).join(', ')}`); ok(L.length > 0, `${W}: nenhum palácio`); if (!L.length) continue;
  if (on('p3')) { const a = dig(); for (const b of L) { Pa.nome(b); for (const q of Pa.lugares(b)) Pa.ponto(b, q.id); Pa.corpo(b); Pa.planos(b); } ok(dig() === a, `${W}: perguntar ao passeio mudou o mundo`); }
  if (on('p1')) for (const b of L) { const p = G.Space.planNow(b); const Q = Pa.lugares(b); ok(Q[0].id === 'fora' && Q.some(q => q.id === 'trono'), `${W} #${b.id}: sem fachada ou sem salão (${Q.map(q => q.id)})`);
    for (const q of Q) { const at = Pa.ponto(b, q.id); if (!ok(at, `${W} #${b.id}: ${q.id} sem ponto`)) continue;
      if (q.id === 'fora' || q.id === 'templo') { const a = q.id === 'fora' ? b : Pa.templo(b); ok(G.W.walkableXY(at.x, at.y), `${W} #${b.id}: a fachada (${q.id}) vista de onde não se anda`); const dx = (a.x + a.w / 2) - at.x, dy = (a.y + a.h / 2) - at.y; let d = Math.atan2(dy, dx) - at.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); ok(Math.abs(d) < 0.05, `${W} #${b.id}: na fachada o corpo olha para outro lado (${d.toFixed(2)})`); }
      else { const ins = G.Space.indoor(b.x * TL + at.x, b.y * TL + at.z, at.lv, b.id); ok(ins && ins.b === b && ins.walk && ins.shell, `${W} #${b.id}: ${q.id} num ponto onde os pés não ficam`); const r = p.rooms.find(m => m.lv === at.lv && at.x >= m.r[0] && at.x <= m.r[2] && at.z >= m.r[1] && at.z <= m.r[3]); ok(r && r.fn === q.id, `${W} #${b.id}: o ponto de ${q.id} fica em ${r && r.fn}`); } }
    const at = Pa.ponto(b, 'trono'), tr = p.items.find(i => /^trono/.test(i.kind) && p.rooms.find(m => m.id === i.room && m.fn === 'trono')); if (at && tr) { const cx = (tr.r[0] + tr.r[2]) / 2, cz = (tr.r[1] + tr.r[3]) / 2, d = Math.hypot(at.x - cx, at.z - cz); ok(d > 3, `${W} #${b.id}: o trono visto de perto demais (${d.toFixed(1)} m)`); } }
  if (on('p8')) for (const b of L) for (const id of ['trono', 'fora'].concat(Pa.templo(b) ? 'templo' : [])) { const q = Pa.revelacao(b, id); if (!ok(q, `${W} #${b.id} (${b.style}, ${b.w}): sem a primeira vista de ${id}`)) continue; const at = Pa.ponto(b, id); const X = at.b ? b.x * TL + at.x : at.x * TL, Z = at.b ? b.y * TL + at.z : at.y * TL; const m = (a, c, k) => [0, 1, 2].map(i => a[i] + (c[i] - a[i]) * k);
      let toca = 0; for (let i = 0; i <= 80; i++) { const e = m(q.e0, q.e1, i / 80); if (G.Cam3D.solidAll(e[0], e[1], e[2])) toca++; } ok(!toca, `${W} #${b.id}: o olho da primeira vista (${id}) atravessa um sólido em ${toca} de 81 pontos`);
      const d1 = Math.hypot(q.e1[0] - X, q.e1[2] - Z); ok(d1 < (id === 'trono' ? 3 : 5.5), `${W} #${b.id}: a primeira vista (${id}) acaba a ${d1.toFixed(1)} m do corpo`); if (id === 'trono') { const d0 = Math.hypot(q.e0[0] - q.a0[0], q.e0[2] - q.a0[2]); ok(d0 < 3.2 && d0 > 1.2, `${W} #${b.id}: a primeira vista começa a ${d0.toFixed(1)} m do trono`); } }
  if (on('p6')) for (const b of L) { const v = Pa.corpo(b); if (!ok(v, `${W} #${b.id}: ninguém para viver ali`)) continue; const l = G.Casa.lordOf(b); if (l && G.Possess.can(l).ok && l.age >= 16) ok(v === l, `${W} #${b.id}: o corpo é de ${v.name}, e quem governa é ${l.name}`); ok(v.age >= 16, `${W} #${b.id}: o corpo é de uma criança (${v.age})`); ok(v === l || G.Vg.canSend(v), `${W} #${b.id}: o corpo é de quem a cidade não pode mandar (${v.name})`);
    if (v !== l) { const livre = [...G.S.villagers.values()].some(q => q.set === b.set && q.age >= 16 && G.Possess.can(q).ok && G.Vg.canSend(q) && !(q.carry && q.carry.n > 0)); ok(!livre || !(v.carry && v.carry.n > 0), `${W} #${b.id}: o corpo é de quem leva carga nos braços (${v.name}), havendo quem não leve`); } }
  if (on('p5')) { const t = G.S.time, m = G.S.mod.vitrine; delete G.S.mod.vitrine; Pa.hora(); ok(G.S.time === t, `${W}: a hora virou fora do mundo da vitrine`); G.mod('vitrine', 1); Pa.hora(); ok(G.S.time !== t, `${W}: a hora não virou no mundo da vitrine`); G.S.time = t; if (m === undefined) delete G.S.mod.vitrine; else G.S.mod.vitrine = m; }
  if (on('p2') || on('p4') || on('p7')) {
    const b = L[L.length - 1], v = Pa.corpo(b); const r = G.Possess.take(v); ok(r.ok, `${W}: ${v.name} não se deixa viver (${r.why})`);
    if (on('p2')) { const ficou = () => [v.inside, v.x, v.y, G.S.avatar.lv].join('/'); const a = ficou(); const p = G.Space.planNow(b); const nao = (at, q) => { ok(G.Possess.pousa(at) === false && ficou() === a, `${W}: a mão do deus pôs o corpo ${q}`); };
      nao({ b: b.id, x: 0.02, z: 0.02, lv: 0 }, 'na parede do canto'); const it = p.items.find(i => i.r && /^(trono|mesa)/.test(i.kind)); if (it) nao({ b: b.id, x: (it.r[0] + it.r[2]) / 2, z: (it.r[1] + it.r[3]) / 2, lv: it.lv || 0 }, `dentro de um móvel (${it.kind})`);
      let agua = null; for (let y = 0; y < G.S.H && !agua; y++) for (let x = 0; x < G.S.W; x++) if (!G.W.walkableXY(x + 0.5, y + 0.5)) { agua = { x: x + 0.5, y: y + 0.5 }; break; } if (agua) nao(agua, 'onde o mundo não anda'); nao({ x: NaN, y: 3 }, 'em lugar nenhum'); nao({ b: 999999, x: 1, z: 1, lv: 0 }, 'num prédio que não existe');
      const ab = [...G.S.buildings.values()].find(c => c.built && G.Interiors.has(c) && G.Possess.openShell(c)); if (ab) nao({ b: ab.id, x: inteiro(ab) / 2, z: inteiro(ab) / 2, lv: 0 }, `num chão aberto (${ab.type})`); const ob = [...G.S.buildings.values()].find(c => !c.built); if (ob) nao({ b: ob.id, x: 2, z: 2, lv: 0 }, 'numa obra'); }
    if (on('p4')) for (const c of [b, L[0]]) { const at = Pa.ponto(c, 'trono'); ok(G.Possess.pousa(at) === true && v.inside === c.id && G.S.avatar.lv === at.lv && G.S.avatar.via === c.id, `${W}: o corpo não ficou no salão do #${c.id}`); ok(G.Possess.onPlan(v), `${W}: o corpo no salão do #${c.id} não está na planta`);
      const q0 = QA.check().filter(e => e.sys === 'avatar' || /corpo/.test(e.sys)); ok(!q0.length, `${W}: o verificador com o corpo no salão: ${q0.map(e => e.msg).slice(0, 2)}`); const x = v.x, y = v.y, id = v.id, cid = c.id; M.salvarCarregar(); const u = G.Possess.body(); ok(u && u.id === id && u.inside === cid && Math.hypot(u.x - x, u.y - y) < 0.05, `${W}: o load não devolveu o corpo ao salão (${u && [u.inside, u.x, u.y]})`); break; }
    if (on('p4')) { const antes = QA.check().map(e => e.sys + e.msg); M.viver(20); const novos = QA.check().filter(e => e.sev <= 2 && !antes.includes(e.sys + e.msg)); ok(!novos.length, `${W}: vinte segundos depois: ${novos.map(e => e.sys + ': ' + e.msg).slice(0, 2)}`); }
    if (on('p7')) { const c = G.S.buildings.get((G.Possess.body() || {}).inside) || Pa.sedes()[0]; const antes = Pa.sedes().length; G.Village.damageBuilding(c, 1e9, 'prova'); M.viver(3); ok(Pa.sedes().length === antes - 1, `${W}: o palácio caído ficou na lista`); for (const q of Pa.sedes()) ok(Pa.ponto(q, 'trono'), `${W} #${q.id}: sem ponto depois da queda do outro`); }
  }
}
const er = M.erros(); if (Object.keys(er.mod).length) bad.push('erros de módulo: ' + JSON.stringify(er.mod).slice(0, 300)); if (er.console.length) bad.push('o console: ' + er.console.slice(0, 2).join(' | '));
console.log(bad.length ? `FALHOU: ${bad.length} de ${n}\n` + bad.slice(0, 20).join('\n') : `PASSOU | o passeio: ${n} conferências em ${MUNDOS.join(', ')}`); process.exit(bad.length ? 1 : 0);
