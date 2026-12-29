// escada-volta: a escada que dá a volta (P.volta, D-1494: dois lanços lado a lado e um patamar a meia altura, na mesma caixa do chão ao
// último andar), em Node — a forma, o corpo, o olho e a gente nela (interiores 3, a onda B, a frente B0):
//   node qa/escada-volta.js              ONLY=v1,v2,v3,v4,v5 node qa/escada-volta.js   (≈ 20 s com a máquina livre)
//   v1 a planta: a pilha de três andares pelos quatro lados, com a porta em três lugares e a volta para as duas mãos: arma-se, sem erro do
//      validador, o pé e o topo onde o corpo fica, 1,25 m de esteira de casal e duas de um em cada andar ao lado dela; e onde não cabe
//      (uma casa de 2,2 m) a receita diz o porquê e volta
//   v2 a altura do chão nela: sobe sempre pelo caminho dos pés, o patamar no meio, nenhum salto maior que um degrau
//   v3 o corpo: sobe do chão ao último andar e desce, andando (as mãos empurram, nenhuma tecla de escada), nos quatro lados; o rumo
//      gira, nunca estala; os pés na altura da escada; ninguém entra nela pelo lado nem passa por baixo do segundo lanço; largada a tecla no
//      meio, chega ao fim; um save e um load no meio dela, o corpo de pé num chão
//   v4 o olho: subindo e descendo com o olho atrás, de lado e olhando para baixo, nunca na cabeça, sem salto, o verificador do olho limpo
//   v5 a gente: o caminho desenhado de quem sobe da porta à cama do último andar vai pelos dois lanços e pelo patamar, e nunca atravessa um
//      piso (o caminho do 3D, como o people3d o faz: P3.ways)
'use strict';
const path = require('path'); const M = require(path.join(__dirname, 'nodemundo.js'));
const G = M.load({ qa: true, extra: ['js/space.js', 'js/people3d.js', 'js/possess.js', 'js/interact.js', 'js/avatar.js', 'js/cam3d.js', 'js/input3d.js', 'js/incui.js', 'js/modes.js', 'qa/visual/corpo-qa.js'] });
const fails = [], ok = (n, c, i) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | escada-volta ${n} | ${i}`); if (!c) fails.push(n); };
const ONLY = (process.env.ONLY || '').split(',').filter(Boolean), want = k => !ONLY.length || ONLY.includes(k); const some = l => l.slice(0, 4).join(' / ') + (l.length > 4 ? ` … (${l.length})` : '');
const In = G.Interiors, TL = G.Space.TILE, Av = G.Avatar, C3 = G.Cam3D, IN = Av.input, C = require('./casa-prova.js')(G), r2 = x => Math.round(x * 100) / 100;
const wrap = a => { while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a; };
M.novo({ seed: 7, type: 'ilha', size: 64, tribes: 2 }); M.viver(5); const S = () => G.S;
const set = [...S().settlements.values()][0]; const casa = o => Object.assign({ povo: 'romano', t: 'insula', W: 3.18, D: 3.18, u: 0.75, dw: 0.92, sub: 'volta', andares: 4, lugares: 16 }, o);
const LADOS = ['S', 'E', 'N', 'W'];
// ---------------------------------------------------------------- v1
if (want('v1')) {
  const out = []; let n = 0;
  for (const lado of LADOS) for (const [u, mao] of [[0.75, 1], [1.55, 1], [2.43, -1]]) { const p = C.planta(casa({ lado, u, mao })), tag = `${lado} porta ${u} mão ${mao}`; n++;
    if (!p.ok) { out.push(`${tag}: ${(p.errs || []).join('; ')}`); continue; } const V = p.stairs.filter(s => s.volta); if (V.length !== 3) out.push(`${tag}: ${V.length} lances`);
    for (const s of V) { if (!In.landsAt(p, s.lv0, s.a[0], s.a[1]) || !In.landsAt(p, s.lv1, s.b[0], s.b[1])) out.push(`${tag}: o corpo não fica no pé ou no topo`); if (s.volta.via.length !== 6 || s.cls === 'mao') out.push(`${tag}: a forma do lance`); }
    for (const l of p.levels) { const E = p.items.filter(i => i.noite && i.lv === l.lv); const d = E.reduce((a, i) => a + (i.kind === 'esteira-casal' ? 2 : 1), 0); if (d < 4) out.push(`${tag}: só ${d} dormem no piso ${l.lv}`); } }
  const pq = C.planta(casa({ W: 2.2, D: 2.2, u: 1.1 })); if (pq.ok || !(pq.errs || []).some(e => /escada de volta/.test(e))) out.push('numa casa de 2,2 m não disse que não cabe');
  ok('v1 a planta', !out.length, some(out) || `${n} pilhas de quatro andares; quatro dormem ao lado dela em cada um; onde não cabe, diz`);
}
// ---------------------------------------------------------------- v2
if (want('v2')) {
  const out = [];
  for (const lado of LADOS) for (const mao of [1, -1]) { const p = C.planta(casa({ lado, mao, u: mao > 0 ? 0.75 : 2.43 })); if (!p.ok) { out.push(lado + ' não se armou'); continue; } const s = p.stairs[0], V = s.volta.via, y = l => p.levels.find(q => q.lv === l).y, H = y(1) - y(0); let was = 0;
    for (let k = 1; k < V.length; k++) for (let f = 0.02; f < 1; f += 0.02) { const x = V[k - 1][0] + (V[k][0] - V[k - 1][0]) * f, z = V[k - 1][1] + (V[k][1] - V[k - 1][1]) * f, q = (V[k - 1][2] + (V[k][2] - V[k - 1][2]) * f) * H; const h = In.floorYOf(p, 0, x, z) - y(0);
      if (h < was - 0.02 || h - was > 0.3) out.push(`${lado}/${mao}: de ${r2(was)} a ${r2(h)} m`); if (Math.abs(h - q) > 0.12 && f > 0.1 && f < 0.9) out.push(`${lado}/${mao}: o chão a ${r2(h)}, os pés a ${r2(q)}`); was = Math.max(was, h); } }
  ok('v2 a altura', !out.length, some(out) || 'do pé ao topo sem salto, o patamar no meio');
}
// ---------------------------------------------------------------- the body on it
const CAM = { position: { set() { } }, lookAt() { }, updateProjectionMatrix() { }, fov: 58, near: 0.1, far: 1000, aspect: 16 / 9 }; const RDT = 1 / 60;
const stop = () => { IN.mx = IN.mz = 0; IN.run = false; }; let olha = null;
const frame = () => { IN.camYaw = C3.yaw; G.debug.step(RDT * G.Space.TIME); Av.frame(RDT); const p = Av.pos(); if (p) C3.update(RDT, Object.assign({ h: 1.75 }, p), CAM); if (olha) olha(p); };
const gente = b => [...S().villagers.values()].filter(o => o.age >= 20 && o.age < 50 && !o.inside && !o.aboard && !(o.lost && o.lost.leg) && !(o.sick > 0) && G.Possess.can(o).ok).sort((a, c) => G.dist(a.x, a.y, b.x, b.y) - G.dist(c.x, c.y, b.x, b.y) || a.id - c.id)[0];
const larga = () => { if (G.Possess.body()) G.Possess.release('deus'); Av.detach(); };
function pousa(b, at, lv) { larga(); const v = gente(b); if (!v) return null; G.Vg.endTask(v); v.path = null; v.hp = 100; v.sleeping = false; v.hunger = 10; v.energy = 90; v.carry = null; v.downT = 0; if (!G.Possess.take(v).ok) return null; Av.attach(v, 0); if (G.Possess.pousa({ b: b.id, x: at[0], z: at[1], lv }) !== true) return null; Av.attach(v, 0); stop(); C3.attach(Av.pos(), 0); C3.unlock(); C3.pitch = 0.26; C3.dist = C3.OPT.dist = 4.8; for (let k = 0; k < 30; k++) frame(); return Av.indoors() ? v : null; }
// (pushed toward a heading of the world till it is on another storey, or t seconds)
const empurra = (x, z, t, ate) => { for (let k = 0; k < t / RDT; k++) { const a = wrap(Math.atan2(z, x) - C3.yaw); IN.mz = Math.cos(a); IN.mx = Math.sin(a); frame(); if (ate()) { stop(); return true; } } stop(); return false; };
const vaiA = (b, x, z, t) => { const st = Av.state(), X = b.x * TL + x, Z = b.y * TL + z; for (let k = 0; k < (t || 6) / RDT; k++) { const dx = X - st.X, dz = Z - st.Z; if (Math.hypot(dx, dz) < 0.12) { stop(); return true; } const a = wrap(Math.atan2(dz, dx) - C3.yaw); IN.mz = Math.cos(a); IN.mx = Math.sin(a); frame(); } stop(); return false; };
const nasce = o => { const b = C.ergue(casa(o), set); if (b) G.Space.planNow(b); return b; };
if (want('v3')) {
  const out = []; let subidas = 0; S().paz = 1;
  for (const lado of LADOS) { const mao = lado === 'N' || lado === 'W' ? -1 : 1, b = nasce({ lado, mao, u: mao > 0 ? 0.75 : 2.43 }); if (!b) { out.push(lado + ': sem lote'); continue; } const p = G.Space.planNow(b); if (!p.ok) { out.push(lado + ': ' + p.errs.join('; ')); continue; }
    const L = p.stairs.filter(s => s.volta).sort((a, c) => a.lv0 - c.lv0); if (!pousa(b, L[0].a, 0)) { out.push(lado + ': o corpo não pousou'); continue; }
    let was = Av.state().yaw, giro = 0, fundo = 0, y0 = G.Space.plinth(b).y0; olha = P => { const st = Av.state(); giro = Math.max(giro, Math.abs(wrap(st.yaw - was))); was = st.yaw; const f = Av.flight(); if (f) { const s = p.stairs.find(q => q.id === f.s); const h = In.floorYOf(p, s.lv0, st.X - b.x * TL, st.Z - b.y * TL); if (f.k > 0.12 && f.k < 0.88) fundo = Math.max(fundo, Math.abs(st.Y - y0 - h)); } };
    for (const s of L) { vaiA(b, s.a[0], s.a[1]); was = Av.state().yaw; if (!empurra(s.dir[0], s.dir[1], 14, () => !Av.flight() && Av.indoors() && Av.indoors().lv === s.lv1)) { out.push(`${lado}: não subiu ${s.lv0}→${s.lv1} (${JSON.stringify(Av.indoors() && Av.indoors().lv)})`); break; } subidas++; }
    // (under the second lane, on the ground storey: no way in; from beside it, a wall)
    for (const s of L.slice().reverse()) { vaiA(b, s.b[0], s.b[1]); const d = s.volta.dt; if (!empurra(-d[0], -d[1], 14, () => !Av.flight() && Av.indoors() && Av.indoors().lv === s.lv0)) { out.push(`${lado}: não desceu ${s.lv1}→${s.lv0}`); break; } }
    if (giro > 0.35) out.push(`${lado}: o rumo estalou ${r2(giro)} rad num quadro`); if (fundo > 0.3) out.push(`${lado}: os pés a ${r2(fundo)} m da escada`);
    { const s = L[0], c = s.volta.l2, m = [(c[0] + c[2]) / 2, (c[1] + c[3]) / 2]; vaiA(b, s.b[0], s.b[1]); empurra(s.dir[0], s.dir[1], 2, () => false); const st = Av.state(), x = st.X - b.x * TL, z = st.Z - b.y * TL; if (x > c[0] && x < c[2] && z > c[1] && z < c[3]) out.push(lado + ': entrou por baixo do segundo lanço'); void m; if (Av.indoors().lv !== 0) out.push(lado + ': subiu pelo lanço de descer'); }
    olha = null;
    if (lado === 'E') { // (the key let go in the middle: to the end; a save in the middle: opened, the body on a floor it stands on)
      const s = L[0]; vaiA(b, s.a[0], s.a[1]); empurra(s.dir[0], s.dir[1], 6, () => Av.flight() && Av.flight().k > 0.45); for (let k = 0; k < 600 && Av.flight(); k++) frame(); if (!Av.indoors() || Av.indoors().lv !== 1) out.push('largada a tecla, não chegou');
      vaiA(b, s.b[0], s.b[1]); const d = s.volta.dt; empurra(-d[0], -d[1], 6, () => Av.flight() && Av.flight().k > 0.45); const bid = b.id; M.salvarCarregar(); const nb = S().buildings.get(bid); const v = G.Possess.body(); if (!nb) out.push('o prédio sumiu no load'); else if (v) { Av.attach(v, 0); C3.attach(Av.pos(), 0); for (let k = 0; k < 60; k++) frame(); const i = Av.indoors(); const st = Av.state(); if (!i || Av.flight()) out.push('depois do load o corpo não está num chão'); else { const x0 = st.X; void x0; const c = In.cell && In.passable(i.p, i.lv, Math.floor((st.X - nb.x * TL) / In.CS), Math.floor((st.Z - nb.y * TL) / In.CS)); if (c === false) out.push('depois do load o corpo está num lugar em que não se anda'); } } else out.push('o corpo se perdeu no load'); }
  }
  larga(); const mod = M.erros(); if (Object.keys(mod.mod).length || mod.console.length) out.push('erros: ' + JSON.stringify(mod).slice(0, 200));
  ok('v3 o corpo', !out.length, some(out) || `${subidas} lances subidos e descidos nos quatro lados; largada a tecla, e um save no meio`);
}
// ---------------------------------------------------------------- v4
if (want('v4')) {
  const out = []; const med = []; const set2 = [...S().settlements.values()][0]; const b = C.ergue(casa({ lado: 'S' }), set2), p = b && G.Space.planNow(b);
  if (!p || !p.ok) out.push('sem casa'); else for (const s of p.stairs.filter(q => q.volta && q.lv0 < 2)) for (const [giro, tilt] of [[0, 0.26], [Math.PI / 2, 0.26], [0, 0.9]]) {
    if (!pousa(b, s.a, s.lv0)) { out.push('o corpo não pousou'); continue; } const dir = Math.atan2(s.dir[1], s.dir[0]);
    for (const [tag, vai] of [['sobe', () => Av.up(s.id)], ['desce', () => Av.down(s.id)]]) { C3.pitch = tilt; C3.yaw = dir + giro; for (let k = 0; k < 40; k++) frame(); if (!vai()) { out.push(`não ${tag}`); break; }
      let prev = null, salto = 0, cab = 0, n = 0, mau = ''; olha = () => { C3.yaw = dir + giro; const l = C3.last; if (prev) salto = Math.max(salto, Math.hypot(l.pos[0] - prev[0], l.pos[1] - prev[1], l.pos[2] - prev[2])); prev = l.pos.slice(); const d = Math.hypot(l.pos[0] - l.piv[0], l.pos[1] - l.piv[1], l.pos[2] - l.piv[2]); n++; if (d < 0.6) cab++; med.push(d); const e = QA.eye(); if (e.length && !mau) mau = e[0]; };
      for (let k = 0; k < 900; k++) { frame(); if (!Av.flight()) break; } olha = null; const nm = `${s.lv0}→${s.lv1} ${tag} ${r2(giro)}/${tilt}`;
      if (cab) out.push(`${nm}: ${cab} de ${n} quadros com o olho na cabeça`); if (salto > 0.5) out.push(`${nm}: salto de ${r2(salto)} m`); if (mau) out.push(`${nm}: ${mau.slice(0, 140)}`); } }
  larga(); med.sort((a, c) => a - c); ok('v4 o olho', !out.length, some(out) || `doze passagens, o olho a ${r2(med[med.length >> 1] || 0)} m no meio delas, o menos ${r2(med[0] || 0)}`);
}
// ---------------------------------------------------------------- v5
if (want('v5')) {
  const out = []; let n = 0;
  for (const lado of LADOS) for (const mao of [1, -1]) { const b = C.lote(casa({ lado, mao, u: mao > 0 ? 0.75 : 2.43 })), p = C.planta(b.q || casa({ lado, mao, u: mao > 0 ? 0.75 : 2.43 }), b); if (!p.ok) { out.push(lado + ' não se armou'); continue; }
    const W = G.People3D.wayPoints; if (!W) { out.push('sem a porta P3.wayPoints'); break; }
    for (const s of p.stairs.filter(q => q.volta)) for (const [de, a, para, c] of [[s.lv0, s.a, s.lv1, s.b], [s.lv1, s.b, s.lv0, s.a]]) { n++; const P = W(b, p, 0, [[b.x * TL + a[0], b.y * TL + a[1], p.levels.find(l => l.lv === de).y, de, ''], [b.x * TL + c[0], b.y * TL + c[1], p.levels.find(l => l.lv === para).y, para, '']]);
      if (P.length !== 8) { out.push(`${lado}/${mao} ${de}→${para}: ${P.length} pontos`); continue; } for (let k = 1; k < P.length; k++) { const d = Math.hypot(P[k][0] - P[k - 1][0], P[k][1] - P[k - 1][1]), h = Math.abs(P[k][2] - P[k - 1][2]); if (h > 0.1 && Math.atan2(h, d) > 1.05) out.push(`${lado}/${mao} ${de}→${para}: a pique no trecho ${k}`); } } }
  ok('v5 a gente', !out.length, some(out) || `${n} passagens pelos dois lanços e pelo patamar`);
}
console.log(fails.length ? `FALHOU (${fails.join(', ')})` : 'PASSOU'); process.exit(fails.length ? 1 : 0);
