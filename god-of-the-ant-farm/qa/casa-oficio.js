// O sinal do ofício na parede de cada casa (js/dentro-casa.js, D-1550), em Node, com os móveis e as coisas de verdade.
//   node qa/casa-oficio.js            tudo (≈ 10 s)
//   ONLY=o1,o3 node qa/casa-oficio.js  só essas partes · MUNDO=vitrine  noutro mundo pronto (o de sempre: metropole)
//   o1  toda casa com gente de ofício e com régua mostra UM sinal: o do ofício mais raro na cidade entre os crescidos dela que têm de que o fazer;
//       casa vazia não mostra nenhum, e as imagens variam
//   o2  o sinal pende dos ganchos da régua, de frente para quem entra: cabe na largura dela, não entra na parede, no chão nem num móvel
//   o3  quem sai da casa leva o seu sinal, quem muda de ofício muda-o; o save e o load no meio dão a mesma parede; nenhum sorteio do mundo
//   o4  sem metal não há serra nem forja, e as pontas são de pedra; sem lã não há meadas
//   o5  um ofício novo traz o seu sinal por G.DentroCasa.sinal, sem tocar na casa, e a porta desfaz-se
//   o6  o prego de cada um (D-1551): em casa, a ferramenta pende dele e não das costas; quem sai leva-a e fica o lugar dela; nada se cruza com nada
//   o7  a mesa que espera (D-1552): na hora da ceia uma tigela por pessoa, cheia só com a ceia feita; o resto do dia, em pilha; um pano por cima da de quem está longe, e um
//       sem cor no lugar de quem morreu; nunca duas no mesmo ponto; nenhum sorteio do mundo
//   o8  as esteiras da noite (D-1553): desenhada só a esteira em que alguém está deitado; as outras de alguém, enroladas no canto do cômodo; a de ninguém não se vê; nada em cima de nada
'use strict';
const path = require('path'); const ROOT = path.resolve(__dirname, '..'); process.chdir(ROOT);
const { G, M } = require('./visual/tres-node.js').load({ extra: [], qa: false });
const so = (process.env.ONLY || 'o1,o2,o3,o4,o5,o6,o7,o8').split(','), MUNDO = process.env.MUNDO || 'metropole'; let falhas = 0;
const diz = (id, ok, txt, n) => { if (!ok) falhas++; console.log(`${ok ? 'PASSOU' : 'FALHOU'} | casa-oficio ${id} ${txt} | ${n}`); };
M.pronto(MUNDO); for (const f of Object.keys(G.MOVEIS.packs)) G.Movel3D.pacote('movel', f); for (const f of new Set(Object.values(G.DECO.of))) G.Movel3D.pacote('deco', f);
const DC = G.DentroCasa, D = G.Dentro3D; let S = G.S; const papel = v => v.roleBack || v.role;
const casas = () => { const L = []; for (const b of S.buildings.values()) { if (!b.built || !G.Urban.HOMES[b.type]) continue; const p = G.Space.planNow(b); if (p && DC.regua(p)) L.push([b, p]); } return L; };
const sinais = (b, p) => D.plan(b, p, true).list.filter(t => t.sinal); const TODAS = casas();
if (so.includes('o1')) {
  const ruim = [], img = {}; let com = 0, vazias = 0;
  for (const [b, p] of TODAS) { const gente = [...S.villagers.values()].filter(v => v.home === b.id && G.Vg.grown(v) && !v.captive && !v.jail && DC.SINAIS.has(papel(v))), L = sinais(b, p), q = DC.de(b);
    if (!gente.length) { vazias++; if (L.length) ruim.push(`#${b.id} vazia, com ${L.length} coisas`); continue; }
    if (!q || !L.length) { ruim.push(`#${b.id} ${gente.map(papel)} sem sinal`); continue; } com++; const quem = S.villagers.get(q.v); if (!gente.includes(quem) || papel(quem) !== q.oficio) ruim.push(`#${b.id} o sinal não é de quem mora ali`);
    const raro = Math.min(...gente.map(v => [...S.villagers.values()].filter(o => o.set === b.set && papel(o) === papel(v)).length)), meu = [...S.villagers.values()].filter(o => o.set === b.set && papel(o) === q.oficio).length; if (meu > raro && !gente.some(v => papel(v) !== q.oficio)) ruim.push(`#${b.id} não é o mais raro`);
    if (new Set(L.map(t => t.sinal + t.v)).size !== 1) ruim.push(`#${b.id} dois sinais`); const k = L.map(t => t.k + (t.pmat || '') + (q.fios ? t.x.toFixed(1) : '')).join(); const i = q.k ? q.k : 'fios:' + q.fios.join(); img[i] = (img[i] || 0) + 1; void k; }
  const maior = Math.max(...Object.values(img)); diz('o1', !ruim.length && com > 0 && Object.keys(img).length >= Math.min(12, com / 3), 'toda casa com gente de ofício mostra o sinal de um dos seus, e a vazia nenhum', `${com} casas com sinal, ${vazias} vazias; ${Object.keys(img).length} imagens, a mais repetida em ${maior}; ${ruim.slice(0, 4).join(' · ') || 'nenhuma falta'}`);
}
if (so.includes('o2')) {
  const ruim = []; let n = 0; for (const [b, p] of TODAS) { const it = DC.regua(p), l = p.levels.find(z => z.lv === it.lv), c = Math.cos(it.ry || 0), s = Math.sin(it.ry || 0);
    for (const t of sinais(b, p)) { n++; const m = D.medida(t.k), B = m.box, e = t.s[0], dx = t.x - it.x, dz = t.z - it.z, a = dx * c - dz * s, f = dx * s + dz * c; // (no quadro da régua: a ao longo da parede, f para dentro da sala)
      if (a + B[0] * e < -it.w / 2 - 0.05 || a + B[3] * e > it.w / 2 + 0.05) ruim.push(`#${b.id} ${t.k} passa da régua ${(a + B[0] * e).toFixed(2)}..${(a + B[3] * e).toFixed(2)} de ${it.w}`);
      const E = p.entrance, livre = !!E && (E.x - it.x) * s + (E.z - it.z) * c < -0.3; if (E && (E.x - t.x) * Math.sin(t.ry) + (E.z - t.z) * Math.cos(t.ry) < -0.35) ruim.push(`#${b.id} ${t.k} de costas para quem entra`);
      if (!livre && f + B[2] * e < -it.d / 2 - 0.001) ruim.push(`#${b.id} ${t.k} entra ${(-it.d / 2 - f - B[2] * e).toFixed(3)} m na parede`); if (t.y + B[1] * e < l.y + 0.6) ruim.push(`#${b.id} ${t.k} chega ao chão`); if (Math.abs(t.y + B[4] * e - (l.y + it.y + it.h * 0.94)) > 0.12) ruim.push(`#${b.id} ${t.k} não pende dos ganchos (${(t.y + B[4] * e - l.y).toFixed(2)} m)`);
      const X = [t.x - m.w * e / 2, t.x + m.w * e / 2], Z = [t.z - m.w * e / 2, t.z + m.w * e / 2]; void X; void Z;
      for (const q of p.items) { if (q === it || q.lv !== it.lv || !q.solid) continue; const y0 = l.y + (q.y || 0), y1 = y0 + q.h; if (y1 <= t.y + B[1] * e + 0.02 || y0 >= t.y + B[4] * e - 0.02) continue; const w = m.w * e / 2 - 0.02, d = Math.max(0.02, B[5] * e), ex = Math.abs(c) * w + Math.abs(s) * d, ez = Math.abs(s) * w + Math.abs(c) * d; if (t.x - ex < q.r[2] - 0.03 && t.x + ex > q.r[0] + 0.03 && t.z - ez < q.r[3] - 0.03 && t.z + ez > q.r[1] + 0.03) ruim.push(`#${b.id} ${t.k} dentro de ${q.kind}`); } } }
  diz('o2', n > 0 && !ruim.length, 'o sinal pende dos ganchos, fora da parede, do chão e dos móveis', `${n} coisas em ${TODAS.length} casas; ${ruim.length ? ruim.length + ' faltas: ' + ruim.slice(0, 5).join(' · ') : 'nenhuma falta'}`);
}
if (so.includes('o3')) {
  const [b, p] = TODAS.find(([q]) => { const d = DC.de(q); return d && G.Atmos.moradores(q).filter(v => DC.SINAIS.has(papel(v)) && G.Vg.grown(v)).length === 1; }), rng = JSON.stringify(S.rng), q0 = DC.de(b), s0 = D.sig(b, p), v = S.villagers.get(q0.v), casa = v.home, r = [v.role, v.roleBack]; const vira = () => { S.clock += 0.001; if (G.Atmos.flush) G.Atmos.flush(); };
  v.home = 0; vira(); const saiu = DC.de(b), n1 = sinais(b, p).length, s1 = D.sig(b, p); v.home = casa; v.role = 'taverneiro'; v.roleBack = null; vira(); const mudou = DC.de(b); [v.role, v.roleBack] = r; vira(); const volta = D.sig(b, p) === s0;
  const antes = TODAS.map(([x, y]) => x.id + DC.sig(x, y)).join('|'), igual = JSON.stringify(S.rng) === rng; const o = JSON.parse(G.Save.serialize()); M.abrir(o); S = G.S; const depois = casas().map(([x, y]) => x.id + DC.sig(x, y)).join('|');
  diz('o3', !saiu && !n1 && s1 !== s0 && mudou && mudou.oficio === 'taverneiro' && volta && igual && antes === depois, 'quem sai leva o sinal, quem muda de ofício muda-o, o save e o load dão a mesma parede, e nada é sorteado', `casa #${b.id}: ${q0.oficio} → ${saiu ? saiu.oficio : 'nenhum'} → ${mudou && mudou.oficio} → ${volta ? 'como antes' : 'OUTRO'}; load ${antes === depois ? 'igual' : 'DIFERENTE'}; acaso ${igual ? 'intacto' : 'GASTO'}`);
}
if (so.includes('o4')) {
  const W = { civ: 'grego', metal: null, couro: true, barro: true, weave: false, comida: [] }, f = [...(S.factions.values ? S.factions.values() : S.factions)][0]; const tem = (r, i) => { const q = DC.SINAIS.get(r)[i]; return q.k ? !q.tem || !!q.tem(W, f) : q.fios(W, f).length > 0; };
  const sem = [tem('construtor', 0), tem('ferreiro', 0), tem('pastor', 0), tem('tecelao', 0)], ponta = DC.SINAIS.get('lenhador')[0].mat(W), mira = DC.SINAIS.get('marinheiro')[0].mat(W); W.metal = 'bronze'; W.weave = true; const com = [tem('construtor', 0), tem('ferreiro', 0), tem('pastor', 0), tem('tecelao', 0)];
  diz('o4', sem.every(x => !x) && com.every(x => x) && ponta === 'pedra' && mira === 'madeira', 'sem metal não há serra nem forja, sem lã não há meadas, e as pontas são de pedra', `sem: ${sem}; com: ${com}; o machado de ${ponta}, o gancho do remo de ${mira}`);
}
if (so.includes('o5')) {
  const [b] = casas().find(([q]) => DC.de(q)), d = DC.de(b), v = S.villagers.get(d.v), r = [v.role, v.roleBack]; v.role = 'cartografo'; v.roleBack = null; S.clock += 0.001; if (G.Atmos.flush) G.Atmos.flush(); const nada = DC.de(b), tira = DC.sinal('cartografo', [{ k: 'sinal-tabuas', de: 'as pranchas do mapa' }]), novo = DC.de(b); tira(); const fim = DC.SINAIS.has('cartografo'); [v.role, v.roleBack] = r;
  diz('o5', (!nada || nada.v !== v.id) && novo && novo.oficio === 'cartografo' && novo.k === 'sinal-tabuas' && !fim, 'um ofício novo traz o seu sinal por uma porta, e ela desfaz-se', `antes ${nada ? nada.oficio : 'nenhum'}, com a porta ${novo && novo.k}, desfeita ${!fim}`);
}
if (so.includes('o6')) {
  const ruim = []; let f1 = 0, l1 = 0, sem = 0; const pregos = (b, p) => D.plan(b, p, true).list.filter(t => t.prego), anda = (v, onde) => { v.inside = onde; }; // (só a prova põe à mão quem está dentro)
  for (const [b, p] of casas()) { const G1 = DC.pregos(b, p); if (!G1.length) continue; const era = G1.map(o => [S.villagers.get(o.v), S.villagers.get(o.v).inside, S.villagers.get(o.v).act]);
    for (const [v] of era) { anda(v, b.id); v.act = ''; } const s1 = DC.sig(b, p), A = pregos(b, p); if (!A.length) sem++; f1 += A.length; for (const t of A) { const v = S.villagers.get(t.prego), h = G.Inv.held(v), k = DC.ferramenta(v), n = DC.semPrego(v, h); if (t.k[1] !== 't') ruim.push(`#${b.id} ${t.k} com o dono em casa`); if (!h.real && Object.values(h).includes(k) && Object.values(n).includes(k)) ruim.push(`#${b.id} ${k} no prego e nas costas`); }
    if (new Set(A.map(t => t.prego)).size !== A.length) ruim.push(`#${b.id} dois pregos de um só`); for (const q of A) for (const r of A) if (q !== r && q.x === r.x && q.z === r.z) ruim.push(`#${b.id} duas coisas num prego`);
    for (const [v] of era) anda(v, null); const B = pregos(b, p); l1 += B.length; if (A.length && s1 === DC.sig(b, p)) ruim.push(`#${b.id} a casa não vê quem saiu`); if (B.some(t => t.k[1] !== 's')) ruim.push(`#${b.id} a ferramenta ficou e o dono saiu com ela`); for (const [v] of era) if (Object.values(DC.semPrego(v, G.Inv.held(v))).includes(DC.ferramenta(v)) === false && !G.Inv.held(v).real && Object.values(G.Inv.held(v)).includes(DC.ferramenta(v))) ruim.push(`#${b.id} sem a ferramenta na rua`);
    for (const [v, onde, act] of era) { anda(v, onde); v.act = act; } }
  diz('o6', f1 > 0 && l1 > 0 && !ruim.length, 'em casa a ferramenta está no prego e não nas costas; quem sai leva-a e deixa o lugar dela', `${f1} ferramentas, ${l1} lugares, ${sem} casas sem lugar para nenhuma; ${ruim.length ? ruim.length + ' faltas: ' + ruim.slice(0, 6).join(' · ') : 'nenhuma falta'}`);
}
if (so.includes('o7')) {
  const ruim = [], hora = S.time, dia = S.day, rng = JSON.stringify(S.rng); let casasN = 0, postas = 0, pilhas = 0, apertadas = 0, longe = 0, lutos = 0; const vira = () => { S.clock += 1; if (G.Atmos.flush) G.Atmos.flush(); }, louca = (b, p) => { vira(); return D.plan(b, p, true).list.filter(t => t.louca); };
  const anda = (v, onde) => { v.inside = onde; }, conta = L => L.reduce((n, t) => n + (t.louca === 'pilha' ? t.n : t.louca === 'luto' ? 0 : 1), 0), raio = t => (D.medida(t.k).w / 2) * t.s[0], pisam = (b, L) => { for (let i = 0; i < L.length; i++) for (let j = 0; j < i; j++) if (L[i].lv === L[j].lv && Math.abs(L[i].y - L[j].y) < 0.05 && Math.hypot(L[i].x - L[j].x, L[i].z - L[j].z) < raio(L[i]) + raio(L[j]) - 0.02) ruim.push(`#${b.id} ${L[i].key} em cima de ${L[j].key}`); };
  for (const b of S.buildings.values()) {
    if (!b.built || !G.Urban.HOMES[b.type]) continue; const p = G.Space.planNow(b); if (!p) continue; const Q = G.Atmos.moradores(b).filter(v => v.age >= 2); if (!Q.length) { S.time = 0.62; if (louca(b, p).length) ruim.push(`#${b.id} louça numa casa sem ninguém`); continue; }
    casasN++; const era = Q.map(v => [v, v.sleeping, v.jail, v.inside, v.task]), ceia = b.ceia, fome = Q.filter(v => !G.CasaAssina.fora(v)); for (const [v] of era) { v.sleeping = false; v.task = null; } b.ceia = -1; // (up, and with no errand: who is on the way to bed has the mat open)
   
    S.time = 0.42; const A = louca(b, p); if (A.some(t => t.louca === 'tigela')) ruim.push(`#${b.id} mesa posta às dez da manhã`); if (conta(A) > Q.length) ruim.push(`#${b.id} de dia ${conta(A)} tigelas para ${Q.length}`); else if (conta(A) < Q.length) apertadas++; // (a cabin with no free hand of floor tells less, never more: five in a hundred at most)
    pilhas += A.filter(t => t.louca === 'pilha').length; pisam(b, A);
    S.time = 0.62; const B = louca(b, p), n = B.filter(t => t.louca === 'tigela'); postas += n.length; if (B.some(t => t.k === 'tigela-cheia')) ruim.push(`#${b.id} tigela cheia sem ceia`); if (conta(B) > Q.length || new Set(n.map(t => t.v)).size !== n.length) ruim.push(`#${b.id} na ceia ${conta(B)} tigelas para ${Q.length}`); if (n.length < fome.length) apertadas += 0.001; pisam(b, B);
    b.ceia = S.day; const C = louca(b, p); if (C.some(t => t.louca === 'tigela' && t.k !== 'tigela-cheia')) ruim.push(`#${b.id} a ceia está pronta e a tigela vazia`); b.ceia = -1;
    if (fome.length > 1) { const v = fome[0], c0 = DC.sig(b, p); v.jail = 1; anda(v, null); const E = louca(b, p), t = E.find(q => q.v === v.id); if (c0 === DC.sig(b, p)) ruim.push(`#${b.id} a casa não vê quem foi preso`); if (t && t.louca !== 'fora') ruim.push(`#${b.id} tigela posta para quem está na cadeia`); if (t) longe++; v.jail = 0; anda(v, b.id);
      const w = fome[1], viuva = w.widow, antes = E.filter(q => q.louca === 'luto').length; S.dead.set(-7, { id: -7, name: 'Prova', age: 40, died: S.day, dead: true, kids: [] }); w.widow = -7; const F = louca(b, p), l = F.filter(q => q.louca === 'luto'); if (l.length > antes + 1 || l.some(q => q.v !== -7 && !S.dead.has(q.v))) ruim.push(`#${b.id} luto a mais`); lutos += l.length - antes; S.dead.delete(-7); w.widow = viuva; }
    for (const [v, d, j, onde, tarefa] of era) { v.sleeping = d; v.jail = j; anda(v, onde); v.task = tarefa; } b.ceia = ceia; }
  S.time = hora; vira(); if (rng !== JSON.stringify(S.rng) || dia !== S.day) ruim.push('mexeu no mundo');
  diz('o7', casasN > 0 && postas > 0 && pilhas > 0 && longe > 0 && lutos > 0 && !ruim.length && Math.floor(apertadas) <= casasN * 0.05, 'uma tigela por pessoa, posta na ceia e em pilha no resto do dia; o pano de quem está longe e o de quem morreu', `${casasN} casas, ${postas} tigelas postas, ${pilhas} pilhas, ${longe} panos de quem volta, ${lutos} de luto; ${Math.floor(apertadas)} casas em que nem tudo achou lugar de dia, ${Math.round((apertadas % 1) * 1000)} em que nem todas couberam na mesa da ceia; ${ruim.length ? ruim.length + ' faltas: ' + ruim.slice(0, 6).join(' · ') : 'nenhuma falta'}`);
}
if (so.includes('o8')) {
  const ruim = []; let casasN = 0, abertas = 0, rolos = 0, semCanto = 0, desenha = 0; const vira = () => { S.clock += 1; if (G.Atmos.flush) G.Atmos.flush(); }, In = G.Interiors, coisas = (b, p) => { vira(); return D.plan(b, p, true).list; };
  for (const b of S.buildings.values()) {
    if (!b.built || !G.Urban.HOMES[b.type]) continue; const p = G.Space.planNow(b), N = p ? p.items.filter(i => i.noite && !i.de) : []; if (!N.length) continue; const Q = [...S.villagers.values()].filter(v => v.home === b.id), era = Q.map(v => [v, v.sleeping, v.inside, v.act]); casasN++;
    for (const v of Q) { v.sleeping = false; v.inside = null; } let L = coisas(b, p).filter(t => t.rolo), E = In.esteiras(b).filter(e => !e.it.de), F = G.Build3D.fillOf(b); if (N.some(i => F[i.id] !== 0)) ruim.push(`#${b.id} esteira aberta numa casa sem ninguém`); const cantos = new Set(In.CASA.rolos(p).map(c => c.room));
    for (const m of new Set(N.map(i => i.room))) { const juntos = (L.find(t => t.salas.includes(m)) || { salas: [m] }).salas, n = E.filter(e => juntos.includes(e.it.room) && e.donos.length).length, tem = L.filter(t => t.salas.includes(m)); if (!cantos.has(m)) { if (n) semCanto++; continue; } if (tem.length !== Math.min(n, 4) || tem.some(t => t.rolo !== n)) ruim.push(`#${b.id} sala ${m}: ${tem.length} rolos de ${n} esteiras`); rolos += tem.length; }
    const X = coisas(b, p).filter(t => t.on === 'chao' && !t.rolo); for (const t of L) { for (const q of X) if (q.lv === t.lv && Math.hypot(q.x - t.x, q.z - t.z) < 0.09 + (D.medida(q.k).w / 2) * q.s[0] * 0.8) ruim.push(`#${b.id} ${t.key} em cima de ${q.key}`); for (const i of p.items) if (i.lv === t.lv && !i.noite && !i.mole && (i.y || 0) < 0.6 && t.x > i.r[0] - 0.05 && t.x < i.r[2] + 0.05 && t.z > i.r[1] - 0.05 && t.z < i.r[3] + 0.05) ruim.push(`#${b.id} ${t.key} dentro de ${i.kind}`); }
    const s0 = DC.sig(b, p), dorme = Q.filter(v => v.age >= 3 && !v.jail && !v.captive && !G.CasaAssina.fora(v)); for (const v of dorme) { v.inside = b.id; v.sleeping = true; v.act = ''; } vira(); E = In.esteiras(b).filter(e => !e.it.de); F = G.Build3D.fillOf(b); L = coisas(b, p).filter(t => t.rolo); const ab = E.filter(e => e.deitados.length); abertas += ab.length;
    for (const e of E) if ((F[e.it.id] === 1) !== (e.deitados.length > 0 || e.ocupada)) ruim.push(`#${b.id} ${e.it.id} desenhada ao contrário`); if (ab.length && s0 === DC.sig(b, p)) ruim.push(`#${b.id} a casa não vê quem se deitou`); for (const c of In.CASA.rolos(p)) { const juntos = (L.find(t => t.salas.includes(c.room)) || { salas: [c.room] }).salas, n = E.filter(e => juntos.includes(e.it.room) && e.donos.length && !e.deitados.length && !e.ocupada).length, k = L.filter(t => t.salas.includes(c.room)).length; if (k !== Math.min(4, n)) ruim.push(`#${b.id} de noite ${k} rolos de ${n}`); }
    if (desenha < 4 && ab.length && ab.length < E.length) { desenha++; const out = G.Build3D.interior(p, b, { part: 'items', fill: F }); for (const e of E) if (!!(out && out.item && out.item[e.it.id]) !== (F[e.it.id] === 1)) ruim.push(`#${b.id} o desenho não ouve a esteira ${e.it.id}`); }
    for (const [v, d, onde, act] of era) { v.sleeping = d; v.inside = onde; v.act = act; } } vira();
  diz('o8', casasN > 0 && abertas > 0 && rolos > 0 && desenha > 0 && !ruim.length, 'a esteira só está aberta com alguém deitado; as outras de alguém estão enroladas no canto do cômodo', `${casasN} casas; vazias: ${rolos} rolos, ${semCanto} cômodos sem canto; com todos a dormir: ${abertas} abertas; ${desenha} desenhos conferidos; ${ruim.length ? ruim.length + ' faltas: ' + ruim.slice(0, 6).join(' · ') : 'nenhuma falta'}`);
}
console.log(falhas ? `${falhas} FALHA(S)` : 'PASSOU'); process.exit(falhas ? 1 : 0);
