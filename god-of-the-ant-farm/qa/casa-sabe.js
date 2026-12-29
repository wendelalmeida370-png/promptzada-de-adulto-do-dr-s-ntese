// casa-sabe: o que uma casa sabe de si, provocado de propósito (os interiores 3, a onda B, a frente B1: D-1500 a D-1504; planos/interiores-3-onda-b.md
// §3.2, §3.5 e §4.5, e os casos ruins do §8, r6). Em Node, no mundo pronto «metrópole»:   node qa/casa-sabe.js      ONLY=s3,s4 node qa/casa-sabe.js
//   s1 os cômodos: em toda casa com planta, quem mora nela está num cômodo, e num só; uma família não tem dois; o casal é de gente crescida (regra
//      745); a casa vazia, a de um cômodo e a de uma família são uma casa só; perguntar não muda o mundo nem gasta o acaso dele
//   s2 as camas: uma pessoa, uma cama; ninguém da casa no chão com cama livre; cada família nas camas do seu cômodo; o casal lado a lado onde há
//      onde; o bebê com a mãe; o menino mais perto da mãe do que antes da onda; um menino nunca conta como par de ninguém
//   s3 o lote: um nascimento e uma morte não mudam o cômodo dos outros; a viúva fica com o do marido; a família que chega fica com um que é de
//      ninguém, ou com os parentes; a que sai não move ninguém; save e load; o mesmo lote no dia seguinte; quatro por dia em cada cidade
//   s4 como a casa nasceu e as mudanças (K.moved): comprada, dada, de aluguel, levantada pela família, a do povo; o parceiro que chega à casa do
//      outro não a faz nascer de novo; a troca de casa; a que se esvazia; a que sobe por cima da família; anos de salto: toda mudança com o seu
//      código, e a de quem comprou com o seu lançamento no livro
//   s5 os riscos: o menino que cresce fica com o seu; o que vai embora leva o ano em que foi; o que volta; doze no máximo, sai o mais velho dos que foram
//   s6 o uso: o que o livro diz que a casa consumiu no dia, e nada quando o deus leva a comida
//   s7 a bolsa: cada sinal um ponto, a folga para descer, a bandeira, a casa vazia; a mesma família na rua rica e na pobre tem o mesmo degrau (D-1226)
//   s8 a noite em casa: do fogo aceso ao último que se deita, só com o corpo do deus acordado dentro da sua casa — e a pergunta não muda nada
//   s9 os casos ruins: save no meio da ceia e com gente deitada; o save de antes (sem campo nenhum; com alguém numa cama que a planta nova não tem:
//      o load não decide, o primeiro passo dá outra); os campos estragados; alguém morre à mesa; a casa cai com o dono na esteira; doze pessoas
//      numa casa de seis; ninguém; a cabana; o órfão com o seu tutor; duas famílias numa casa
//   s10 o verificador (qa/casa-inv.js) vê cada regra quebrada de propósito
//   s11 um mundo novo: as cabanas dos fundadores são do povo, e os anos dele com o verificador
'use strict';
const M = require('./nodemundo.js');
const PARTES = {};
let G, S, L, K, In, D, V; const fails = [];
const ok = (n, c, i) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | casa-sabe ${n} | ${i || ''}`); if (!c) fails.push(n); };
const casaDe = b => !!(b && b.built && b.type !== 'ruin' && G.BDEF[b.type] && G.BDEF[b.type].housing);
const casas = () => [...S.buildings.values()].filter(b => casaDe(b) && b.ip);
const moram = b => [...S.villagers.values()].filter(v => v.home === b.id);
const mundo = () => { M.pronto('metropole'); S = G.S; M.viver(1); S.weather.storm = 0; };
const passo = f => { G.inSim++; try { return f(); } finally { G.inSim--; } }; // (the test's hand is the world's step)
const dia = () => { const d = S.day; S.time = Math.max(S.time, 0.9995); for (let k = 0; k < 40 && S.day === d; k++) M.viver(0.1); for (let k = 0; k < S.settlements.size + 4; k++) M.viver(0.1); };
const comodoDe = (b, v) => { const c = L.comodos(b).find(q => q.fam.includes(v.id)); return c ? c.id : null; };
const sal = o => JSON.stringify(o);
const maos = (ref, k, n) => { const c = D.get(ref, k); if (c > n) D.use(ref, k, c - n, { code: 'teste' }); else if (c < n) D.make(ref, k, n - c, { code: 'teste' }); };
const regras = () => QA.check().filter(q => q.sys === 'casa' && q.sev <= 2).map(q => q.msg);
const gente = (b, o) => { const v = G.Vg.create(Object.assign({ g: 'f', age: 30, x: b.x + 0.5, y: b.y + 1.2, set: b.set }, o || {})); v.home = b.id; v.hhType = b.type; b.res = (b.res || 0) + 1; return v; };
const casa2 = b => { const a = gente(b, { g: 'f', age: 28 }), c = gente(b, { g: 'm', age: 31 }); a.partner = c.id; c.partner = a.id; return [a, c]; };
const comMais = (n, f) => casas().filter(b => L.familias(b).length >= n && L.comodos(b).length >= 2 && (!f || f(b))).sort((a, c) => a.id - c.id);

PARTES.s1 = function () {
  const mora = new Map(); for (const v of S.villagers.values()) if (v.home) { if (!mora.has(v.home)) mora.set(v.home, []); mora.get(v.home).push(v.id); }
  const antes = G.Save.serialize(), r0 = G.S.rng, acaso = G.R; let sorteios = 0; G.R = function () { sorteios++; return acaso.apply(this, arguments); };
  const mal = []; let n = 0, com2 = 0; const guarda = new Map(); try {
    for (const b of casas()) { n++; const C = L.comodos(b), M1 = mora.get(b.id) || []; guarda.set(b.id, sal(C)); for (const q of QA.casaComodos(b, M1)) mal.push(`${b.type}#${b.id} ${q}`); if (C.length > 1) com2++;
      const p = In.plan(b), salas = new Set(p.rooms.map(r => r.id)); for (const c of C) { if (!salas.has(c.id)) mal.push(`#${b.id}: o cômodo ${c.id} não é da planta`); if (c.porta !== null && !(p.doors[c.porta] && p.doors[c.porta].id === c.porta)) mal.push(`#${b.id}: a porta ${c.porta} não é da planta`); }
      if (!M1.length && !(C.length === 1 && !C[0].fam.length)) mal.push(`#${b.id}: a casa vazia tem ${C.length} cômodos`);
      for (const f of L.familias(b)) if (!f.gente.includes(f.id)) mal.push(`#${b.id}: uma família sem quem a encabeça`); }
    for (const b of casas().slice(0, 60)) if (sal(L.comodos(b)) !== guarda.get(b.id)) mal.push(`#${b.id}: a mesma pergunta, outra resposta`);
  } finally { G.R = acaso; }
  const igual = G.Save.serialize() === antes && r0 === G.S.rng;
  ok('s1 os cômodos', n > 100 && com2 > 10 && !mal.length && !sorteios && igual, mal.length ? mal.slice(0, 4).join(' / ') + ` (${mal.length})` : `${n} casas, ${com2} com mais de um cômodo de família; ${sorteios} sorteios, o mundo ${igual ? 'igual' : 'MUDOU'}`);
  // (a child never counted in a couple, though a damaged world says so)
  const b = casas().find(q => moram(q).length >= 3 && L.familias(q).length === 1), v = passo(() => gente(b, { g: 'm', age: 16 })), w = passo(() => gente(b, { g: 'f', age: 17 })); v.partner = w.id; w.partner = v.id;
  const F = L.familias(b), juntos = F.some(f => f.gente.includes(v.id) && f.gente.includes(w.id) && f.gente.length === 2), par = L.beds(b, moram(b)).pair; ok('s1 um casal é de gente crescida (745)', !juntos && !par.has(v.id) && !par.has(w.id), `um de 16 e uma de 17: na mesma cama ${par.has(v.id) ? 'SIM' : 'não'}, uma família de dois ${juntos ? 'SIM' : 'não'}`);
  passo(() => { V.kill(v, 'old', true); V.kill(w, 'old', true); });
};

PARTES.s2 = function () {
  let n = 0, chao = 0, fora = 0, duplaFalta = 0, casais = 0, bebe = 0, meninos = 0, longe = 0; const mal = [];
  for (const b of casas()) {
    const r = In.beds(b), C = L.comodos(b), g = moram(b); if (!g.length) continue; n++; const vistos = new Set();
    for (const [id, q] of r.by) { const k = q.it.id + ':' + q.q; if (vistos.has(k)) mal.push(`#${b.id} a cama ${k} de dois`); vistos.add(k); const c = C.find(o => o.fam.includes(id)); if (C.length > 1 && c && !c.salas.includes(q.it.room)) fora++; }
    const livres = r.places.filter(q => !q.crib && !vistos.has(q.it.id + ':' + q.q)).length; const noChao = r.floor.filter(id => S.villagers.get(id).home === b.id); chao += noChao.length; if (livres && noChao.length) mal.push(`#${b.id}: ${noChao.length} no chão com ${livres} camas livres`);
    for (const v of g) { if (!r.by.has(v.id) && !r.floor.includes(v.id) && !r.with.has(v.id)) mal.push(`#${b.id}: ${v.id} sem lugar nenhum`);
      const o = v.partner && v.id < v.partner ? S.villagers.get(v.partner) : null; if (o && o.home === b.id && v.age >= 18 && o.age >= 18) { casais++; const a = r.by.get(v.id), c = r.by.get(o.id); if (!(a && c && (a.it === c.it || (In.touching && In.touching(a.it, c.it))))) duplaFalta++; }
      const m = v.age < 14 && v.mother ? S.villagers.get(v.mother) : null; if (m && m.home === b.id) { const a = r.by.get(v.id), c = r.by.get(m.id); if (v.age < 2 && (r.with.get(v.id) === m.id || (a && a.crib))) bebe++; else if (a && c && C.length > 1) { meninos++; if (a.it.lv !== c.it.lv) longe++; } } }
  }
  ok('s2 as camas por família', n > 100 && !mal.length && casais > 50 && duplaFalta <= casais * 0.15 && meninos > 8 && longe <= meninos * 0.4, mal.length ? mal.slice(0, 4).join(' / ') + ` (${mal.length})` : `${n} casas; no chão ${chao}; ${casais} casais, ${duplaFalta} sem cama que os junte; nas casas de mais de uma família, ${meninos} meninos com a mãe em casa, ${longe} noutro andar que o dela; ${fora} numa cama de sobra de outro cômodo`);
};

PARTES.s3 = function () {
  const b = comMais(2, q => L.familias(q).length === 2 && L.comodos(q).length === 2 && !q.elite)[0]; if (!b) { ok('s3 o lote', false, 'nenhuma casa de duas famílias em dois cômodos'); return; }
  // (the second family of the case: a couple and their little one, of nobody's blood there, by the test's hand)
  const set = S.settlements.get(b.set); passo(() => { for (const id of L.familias(b)[1].gente) { S.villagers.get(id).home = 0; b.res--; } const c = casa2(b); gente(b, { age: 6, mother: c[0].id, father: c[1].id }); b.lote = null; for (let k = 0; k < 40 && !b.lote; k++) K.saber(set); });
  const F = L.familias(b), tem = () => Object.fromEntries(moram(b).map(v => [v.id, comodoDe(b, v)])), l0 = sal(b.lote), q0 = tem(); ok('s3 o lote escrito no dia da cidade', !!b.lote && Object.keys(b.lote).length === 2 && F.every(f => f.gente.some(id => b.lote[id] !== undefined)), `${b.type}#${b.id}: ${l0}`);
  const iguais = (q, menos) => Object.keys(q0).filter(id => !(menos || []).includes(+id)).every(id => q[id] === q0[id]);
  // (a birth in the first family)
  const f1 = F[0].gente.map(id => S.villagers.get(id)), mae = f1.find(v => v.g === 'f' && v.age >= 18) || f1[0]; const antes = new Set(S.villagers.keys()); passo(() => V.birth(mae)); const nene = [...S.villagers.values()].filter(v => !antes.has(v.id)); passo(() => K.saber(set));
  ok('s3 um nascimento não muda o cômodo de ninguém', nene.length > 0 && iguais(tem()) && nene.every(v => comodoDe(b, v) === q0[mae.id]) && sal(b.lote) === l0, `${nene.length} nasceu, com a mãe; o lote ${sal(b.lote)}`);
  // (the head of the second family dies: the widowed one and the child keep the room)
  const f2 = L.familias(b).find(f => !f.gente.includes(mae.id)), chefe = S.villagers.get(Number(Object.keys(b.lote).find(k => f2.gente.includes(+k)))), resta = f2.gente.filter(id => id !== chefe.id);
  const outros = f1.map(v => v.id), sala = q0[chefe.id]; passo(() => V.kill(chefe, 'old')); passo(() => { for (let k = 0; k < 10; k++) K.saber(set); }); const q2 = tem();
  ok('s3 a morte de quem encabeça: a família fica no seu cômodo', outros.every(id => q2[id] === q0[id]) && resta.filter(id => S.villagers.has(id) && S.villagers.get(id).home === b.id).every(id => q2[id] === sala) && b.lote && b.lote[chefe.id] === undefined, `${chefe.name} morreu; ficam ${sal(q2)}; o lote ${sal(b.lote)}`);
  // (a family more in the house)
  const nova = passo(() => casa2(b)); passo(() => { for (let k = 0; k < 10; k++) K.saber(set); }); const q3 = tem(); ok('s3 a família que chega não move quem estava', Object.keys(q2).every(id => q3[id] === q2[id]) && q3[nova[0].id] !== null && q3[nova[0].id] === q3[nova[1].id] && L.familias(b).every(f => f.gente.some(id => b.lote[id] !== undefined)), `chegam dois: ${sal(q3)}; o lote ${sal(b.lote)}`);
  // (it goes away: the lot loses its line, and nothing else)
  passo(() => { for (const v of nova) { v.home = 0; b.res--; } for (let k = 0; k < 6; k++) K.saber(set); }); const q4 = tem(); ok('s3 a que sai não move ninguém', Object.keys(q4).every(id => q4[id] === q2[id]) && nova.every(v => !b.lote || b.lote[v.id] === undefined), `o lote ${sal(b.lote)}`);
  const l1 = sal(b.lote), c1 = sal(L.comodos(b)), id = b.id; M.salvarCarregar(); S = G.S; const b2 = S.buildings.get(id); ok('s3 save e load', sal(b2.lote) === l1 && sal(L.comodos(b2)) === c1, `o mesmo lote e os mesmos cômodos: ${l1}`);
  // (every lot of a town within a few days, no more than K.LOTES a day; then nothing drawn again)
  const T = [...S.settlements.values()].map(s => [s, casas().filter(q => q.set === s.id && L.familias(q).length > 1).length]).sort((x, y) => y[1] - x[1])[0]; for (const q of casas()) q.lote = null; let feitos = 0; const real = L.loteia; L.loteia = function () { feitos++; return real.apply(this, arguments); }; const porDia = [];
  try { passo(() => { for (let k = 0; k < Math.ceil(T[1] / K.LOTES) + 2; k++) { feitos = 0; K.saber(T[0]); porDia.push(feitos); } }); } finally { L.loteia = real; }
  const falta = casas().filter(q => q.set === T[0].id && L.familias(q).length > 1 && !q.lote).length; ok('s3 os lotes de uma cidade em poucos dias', Math.max(...porDia) <= K.LOTES && !falta && porDia[porDia.length - 1] === 0, `${T[1]} casas de mais de uma família em ${T[0].name}: por dia ${porDia.join(', ')}; ficam ${falta}`);
};

PARTES.s4 = function () {
  // (each way by the one door, in a house as the world leaves it at that moment)
  const E = G.Eco, set = [...S.settlements.values()].filter(s => E.coinage(s.fac)).sort((a, c) => V.pop(c.id) - V.pop(a.id))[0]; const pos = () => { const p = V.findSite(set, 'house'); return p && !p.demolish ? V.addBuilding('house', p[0], p[1], set.id, true) : null; };
  const vaga = () => { const b = [...S.buildings.values()].filter(q => q.set === set.id && casaDe(q) && q.type !== 'barraco' && !moram(q).length && !q.usada).sort((a, c) => a.id - c.id)[0] || passo(pos); if (b) { b.dono = 0; b.custo = 0; b.aluga = null; b.usada = 1; } return b; };
  const nova = passo(() => { const b = pos(); if (b) { K.saber(set); } return b; }); ok('s4 uma casa nova é a do povo', !!nova && sal(L.nasceu(nova)) === sal({ como: 'povo', dia: nova.born || 0, quem: 0 }), nova ? sal(L.nasceu(nova)) : 'sem lugar para uma casa');
  const out = []; const caso = (cod, por, espera) => { const b = vaga(); if (!b) { out.push(cod + ': sem casa'); return null; } const L2 = passo(() => { const f = casa2(b); f[0].moves = null; por(b, f); K.moved(f[0], 'uma frase qualquer', cod, f); return f; }); const n = L.nasceu(b), m = L2[0].moves; if (!(n && n.como === espera && n.quem === L2[0].id && n.dia === S.day)) out.push(`${cod}: ${sal(n)}, esperava ${espera}`); if (!(m && m.length === 1 && m[0][0] === S.day && m[0][1] === 'uma frase qualquer' && m[0][2] === cod && L.mudou(L2[0]) === cod)) out.push(`${cod}: a memória ${sal(m)}`); return [b, L2]; };
  const q1 = caso('comprou', (b, f) => { b.dono = f[0].id; b.custo = 20; }, 'comprada'); caso('cedida', (b, f) => { b.dono = f[0].id; }, 'dada'); caso('alugou', () => { }, 'aluguel'); caso('levantou', (b, f) => { b.dono = f[0].id; b.custo = 18; }, 'comprada'); caso('levantou', (b, f) => { b.dono = f[0].id; }, 'povo'); caso('maos', (b, f) => { b.dono = f[0].id; }, 'maos'); caso('casa', () => { }, 'dada');
  ok('s4 como a casa nasceu, pela porta de cada mudança', !out.length, out.length ? out.join(' / ') : 'comprada, dada, de aluguel, levantada e paga, levantada pelo povo, pelas mãos dela, com lugar');
  if (q1) { const [b, f] = q1, antes = sal(b.nasceu); passo(() => { const v = gente(b, { age: 25, g: 'm' }); v.partner = 0; K.moved(v, 'mudou para a casa de quem ama', 'par', [v]); }); ok('s4 quem chega à casa do outro não a faz nascer de novo', sal(b.nasceu) === antes, sal(b.nasceu));
    // (the family changes house: the one it left is the people's again, the new one its own)
    const c = vaga(); passo(() => { for (const v of moram(b)) { v.home = c.id; } c.dono = f[0].id; c.custo = 12; b.dono = 0; K.moved(f[0], 'trocou de casa', 'comprou', moram(c)); K.saber(set); }); const n1 = L.nasceu(b), n2 = L.nasceu(c); ok('s4 a família troca de casa', n1 && !n1.quem && n2 && n2.como === 'comprada' && n2.quem === f[0].id && L.mudou(f[0]) === 'comprou', `a que ficou vazia ${sal(n1)}; a nova ${sal(n2)}`);
    // (and with no word from who moved them — the town's housing —: the day finds it)
    const e = vaga(); passo(() => { for (const v of moram(c)) v.home = e.id; K.saber(set); }); const n3 = L.nasceu(e); ok('s4 quem muda sem dizer: o dia da cidade acha', n3 && n3.quem && moram(e).some(v => v.id === n3.quem) && n3.dia === S.day, sal(n3));
    // (raised higher over its family)
    const d0 = sal(n3); passo(() => { e.lote = { 1: 1 }; e.upgradeFrom = e.type; e.built = false; V.completeBuilding(e); }); ok('s4 a casa que sobe por cima da família', sal(L.nasceu(e)) === d0 && !e.lote, `${sal(L.nasceu(e))}, o lote ${sal(e.lote || null)}`); }
  // (six lines of memory at most, the newest last)
  { const v = [...S.villagers.values()].find(o => o.home && o.age > 20); v.moves = null; passo(() => { for (let k = 0; k < 9; k++) K.moved(v, 'frase ' + k, 'casa'); }); ok('s4 seis linhas de memória', v.moves.length === 6 && v.moves[5][1] === 'frase 8', `${v.moves.length}, a última «${v.moves[5][1]}»`); }
  // (years of the world: every move with its code, and what was bought with its entry in the ledger)
  mundo(); const visto = new Map(); for (const v of S.villagers.values()) visto.set(v.id, (v.moves || []).length); const d0 = S.day, livro = []; const mv = D.move; D.move = function (a, b, k, n, o) { const r = mv.apply(this, arguments); if (r && r.ok && o && (o.code === 'compra-casa' || o.code === 'obra-casa')) livro.push([S.day, o.by, o.code]); return r; };
  const anda = K.moved, feitas = []; K.moved = function (v, frase, cod) { const r = anda.apply(this, arguments); const m = v.moves[v.moves.length - 1]; feitas.push([v.id, m[0], m[2], v.home, v.home && S.buildings.get(v.home) ? sal(S.buildings.get(v.home).nasceu) : null, cod]); return r; };
  try { M.saltar(+process.env.ANOS || 3); } finally { D.move = mv; K.moved = anda; }
  const cods = {}; for (const f of feitas) cods[f[2]] = (cods[f[2]] || 0) + 1; const semCod = feitas.filter(f => !f[2]), semLivro = feitas.filter(f => f[2] === 'comprou' && G.Eco.coinage(G.Village.facOfSet((S.buildings.get(f[3]) || { set: 0 }).set)) && !livro.some(q => q[2] === 'compra-casa' && q[1] === f[0] && q[0] === f[1]) && f[5]); const r = regras(), er = M.erros();
  ok('s4 anos do mundo', feitas.length > 5 && !semCod.length && !semLivro.length && !r.length && !Object.keys(er.mod).length, `${S.day - d0} anos: ${feitas.length} mudanças ${sal(cods)}; sem o lançamento ${semLivro.length}; o verificador ${r.length ? r.slice(0, 3).join(' / ') : 'limpo'}${Object.keys(er.mod).length ? ' ' + sal(er.mod) : ''}`);
  const nn = {}; for (const b of casas()) { const n = L.nasceu(b); const k = n ? n.como : 'nada'; nn[k] = (nn[k] || 0) + 1; } console.log('   como nasceram as casas depois:', sal(nn));
};

PARTES.s5 = function () {
  const set = [...S.settlements.values()].sort((a, c) => V.pop(c.id) - V.pop(a.id))[0]; const b = casas().find(q => q.set === set.id && moram(q).length >= 2 && moram(q).some(v => v.age >= 18)); passo(() => { for (const v of moram(b)) if (v.age < K.RISCO) { v.home = 0; b.res--; } b.riscos = null; K.saber(set); });
  ok('s5 sem criança, sem risco', !b.riscos, sal(b.riscos || null)); const v = passo(() => { const q = gente(b, { age: 8, mother: moram(b).find(o => o.age >= 18).id }); K.saber(set); return q; }); const r = L.riscos(b)[v.id]; ok('s5 a primeira vez que se olha uma casa: o menino veio com a família, ou nasceu nela', !!r && r[0] <= L.ano(S.day) && r[0] >= L.ano(v.born || 0) && r[1] === 0, `${sal(r)}, hoje é o ano ${L.ano(S.day)}`); { const w = passo(() => { const q = gente(b, { age: 7 }); K.saber(set); return q; }), r2 = L.riscos(b)[w.id]; ok('s5 o menino que chega depois', !!r2 && r2[0] === L.ano(S.day) && r2[1] === 0, sal(r2)); passo(() => { V.kill(w, 'old'); b.riscos = { [v.id]: r }; }); }
  v.age = 20; passo(() => K.saber(set)); ok('s5 o que cresce fica com o seu', !!L.riscos(b)[v.id] && L.riscos(b)[v.id][1] === 0, sal(L.riscos(b)[v.id])); const d0 = S.day; S.day += 3; passo(() => { v.home = 0; K.saber(set); }); ok('s5 o que vai embora leva o ano', L.riscos(b)[v.id][1] === L.ano(d0 + 3), sal(L.riscos(b)[v.id])); passo(() => { v.home = b.id; K.saber(set); }); ok('s5 o que volta', L.riscos(b)[v.id][1] === 0, sal(L.riscos(b)[v.id]));
  const N = passo(() => { const l = []; for (let k = 0; k < 11; k++) l.push(gente(b, { age: 6 })); K.saber(set); S.day++; l[3].home = 0; K.saber(set); S.day++; l[5].home = 0; K.saber(set); const o = gente(b, { age: 5 }); K.saber(set); l.push(o); return l; }); const R = L.riscos(b); ok('s5 doze no máximo, sai o mais velho dos que foram', Object.keys(R).length === 12 && !R[N[3].id] && !!R[N[5].id] && !!R[N[11].id], `${Object.keys(R).length}: o de quem foi primeiro ${sal(R[N[3].id] || null)}`);
  passo(() => { const o = gente(b, { age: 5 }), o2 = gente(b, { age: 5 }); K.saber(set); void o; void o2; }); ok('s5 com todos em casa, doze', Object.keys(L.riscos(b)).length === 12, `${Object.keys(L.riscos(b)).length}`);
  S.day = d0;
};

PARTES.s6 = function () {
  const b = casas().filter(q => moram(q).length >= 3 && moram(q).every(v => !v.captive) && D.get('h:' + q.id, 'comida') >= 0).sort((a, c) => Object.keys(D.list('h:' + c.id)).length - Object.keys(D.list('h:' + a.id)).length || a.id - c.id)[0], ref = 'h:' + b.id;
  // (a good near the end of a unit in the house's own tally, by the test's hand: the day's use then takes it, as it would in its time)
  passo(() => { b.useAcc = b.useAcc || {}; for (const k of ['tecido', 'ceramica', 'couro']) { maos(ref, k, 3); b.useAcc[k] = 0.99999; } });
  const uso = [], us = D.use; D.use = function (r, k, n, o) { const q = us.apply(this, arguments); if (r === ref && q && q.ok && o && o.code === 'consumo') uso.push([k, Math.round(q.n * 100) / 100, S.day]); return q; }; try { for (let k = 0; k < 3 && !uso.length; k++) dia(); } finally { D.use = us; }
  const U = L.uso(b), ult = {}; for (const [k, n, d] of uso) ult[k] = [n, d]; const mal = Object.keys(ult).filter(k => sal(U[k]) !== sal(ult[k])); ok('s6 o uso é o do livro', uso.length > 0 && !mal.length, `${b.type}#${b.id}: o livro ${sal(ult)}; a casa ${sal(U)}`);
  // (the god takes everything: what was used stays what it was, dated; nothing invented)
  const ant = sal(L.uso(b)); passo(() => { for (const [k, n] of Object.entries(D.list(ref))) if (n > 0) D.use(ref, k, n, { code: 'teste' }); }); dia(); const nov = L.uso(b), hoje = Object.keys(nov).filter(k => nov[k][1] === S.day); ok('s6 o deus levou tudo', M.limpo() && Object.keys(nov).every(k => nov[k][0] > 0), `antes ${ant}; hoje usou ${hoje.length ? hoje.join(', ') : 'nada'}`);
};

PARTES.s7 = function () {
  const b = casas().filter(q => moram(q).filter(v => v.age >= 16).length === 2 && !q.elite && q.type === 'house').sort((a, c) => a.id - c.id)[0], ref = 'h:' + b.id; const zera = () => passo(() => { for (const k of ['moedas', 'couro', 'ceramica', 'tecido']) maos(ref, k, 0); b.dono = 0; b.nasceu = { como: 'dada', dia: S.day, quem: moram(b)[0].id }; }); const deg = () => { const w = passo(() => In.wealthOf(b)); return w ? [w.up, w.keep, w.pontos] : null; };
  zera(); const v0 = deg(), out = []; if (v0[0] !== 0) out.push('sem nada: ' + sal(v0));
  const um = [['moedas', 8, 1], ['moedas', 7.9, 0], ['moedas', 24, 2], ['couro', 1, 1], ['ceramica', 1, 1], ['tecido', 1, 1]]; for (const [k, n, e] of um) { zera(); passo(() => maos(ref, k, n)); const q = deg(); if (q[0] !== e) out.push(`${n} de ${k}: ${sal(q)}, esperava ${e}`); }
  zera(); passo(() => { b.dono = moram(b).find(v => v.age >= 16).id; b.nasceu.dia = S.day - L.PROPRIA; b.born = Math.min(b.born || 0, S.day - 40); }); if (deg()[0] !== 1) out.push('a casa própria de trinta dias: ' + sal(deg())); b.nasceu.dia = S.day - 5; if (deg()[0] !== 0) out.push('a casa própria de cinco dias: ' + sal(deg()));
  zera(); passo(() => { maos(ref, 'moedas', 6); maos(ref, 'couro', 0.4); }); const f = deg(); if (!(f[0] === 0 && f[1] === 2)) out.push('a folga para descer: ' + sal(f)); zera(); b.elite = 1; if (deg()[0] !== 2) out.push('a bandeira: ' + sal(deg())); b.elite = 0;
  ok('s7 os sinais da bolsa', !out.length, out.length ? out.join(' / ') : 'quatro moedas por adulto, doze, o couro, a louça, o pano, a casa própria de trinta dias: um ponto cada; a folga para descer; a bandeira');
  const vaz = casas().find(q => !moram(q).length); ok('s7 a casa vazia fica com o degrau de quem saiu', !vaz || deg0(vaz) === null, vaz ? `#${vaz.id}` : 'nenhuma vazia');
  // (the two cities, D-1226: the same family and the same goods, on the dearest ground and the cheapest: the same step, no more no less — the street is no purse)
  const T = casas().filter(q => q.type === b.type && moram(q).length).map(q => [q, passo(() => G.Urban.valueAt(S.settlements.get(q.set), q.x + q.w / 2, q.y + q.h / 2))]).sort((x, y) => x[1] - y[1] || x[0].id - y[0].id); const iguala = q => { const r = 'h:' + q.id; passo(() => { for (const k of ['couro', 'ceramica', 'tecido']) maos(r, k, 0); q.dono = 0; q.elite = 0; const n = Math.max(1, moram(q).filter(v => v.age >= 16).length); maos(r, 'moedas', 5 * n); }); const w = passo(() => In.wealthOf(q)); return w.up; };
  const a = T[0], z = T[T.length - 1], ga = iguala(a[0]), gz = iguala(z[0]); ok('s7 a mesma bolsa, a mesma casa na rua rica e na pobre', z[1] > a[1] * 1.5 && ga === gz && ga === 1, `a terra vale ${a[1].toFixed(1)} e ${z[1].toFixed(1)}: degraus ${ga} e ${gz}`);
  // (the measured share of §3.5, each city within eight in a hundred; the great one only when asked, MEGA=1: a minute more)
  const reparte = (nome, alvo) => { const c = [0, 0, 0]; for (const q of casas()) { const w = passo(() => In.wealthOf(q)); if (w) c[w.up]++; } const t = c[0] + c[1] + c[2], pc = c.map(n => Math.round(100 * n / t)); ok('s7 a cidade de verdade: ' + nome, pc.every((n, k) => Math.abs(n - alvo[k]) <= 8), `${pc.join(' / ')} em cada 100 de ${t} casas (o alvo medido do §3.5: ${alvo.join(' / ')})`); };
  if (process.env.MEGA) { M.pronto('mega'); S = G.S; M.viver(1); reparte('a megalópole', [44, 39, 17]); }
  mundo(); reparte('a metrópole', [48, 24, 28]);
  // (what the drawing reads: the step of the record, and nothing else)
  passo(() => { for (const q of S.settlements.values()) K.day(q); }); const e1 = casas().filter(q => moram(q).length && G.Atmos.rich(q) !== (q.ip.q | 0)); ok('s7 o desenho lê o degrau', !e1.length, `${e1.length} casas de outro degrau no G.Atmos.rich`);
};
const deg0 = b => { const w = passo(() => In.wealthOf(b)); return w ? w.up : null; };

PARTES.s8 = function () {
  const b = casas().filter(q => moram(q).filter(v => v.age >= 18).length >= 2 && !q.elite).sort((a, c) => a.id - c.id)[0], [v, o] = moram(b).filter(q => q.age >= 18).sort((x, y) => x.id - y.id); const out = []; const pergunta = (nome, espera) => { const a = G.Save.serialize(), r = L.noiteEmCasa(); if (r !== espera) out.push(`${nome}: ${r}`); if (G.Save.serialize() !== a) out.push(`${nome}: a pergunta mudou o mundo`); };
  const poe = (q, d) => { q.inside = d ? b.id : 0; q.sleeping = false; q.task = null; q.x = b.x + 0.5; q.y = b.y + 0.5; }; for (const q of S.villagers.values()) if (q.inside === b.id) { q.inside = 0; q.sleeping = false; }
  S.avatar = null; S.time = 0.75; pergunta('sem corpo', false); S.avatar = { id: v.id }; poe(v, 1); poe(o, 1); b.ceia = S.day; const vv = L.clock(v).bed; S.time = Math.min(0.75, vv - 0.02); pergunta('à noite, a ceia feita, os dois acordados', true); o.sleeping = true; pergunta('só o corpo acordado, antes da sua hora', true); S.time = 0.85; if (L.sleepy(v)) pergunta('só o corpo acordado, passada a sua hora', false); o.sleeping = false; pergunta('mais um acordado, tarde', true); S.time = 0.9; pergunta('passada a noite da casa', false);
  S.time = 0.4; pergunta('de dia', false); S.time = 0.7; v.inside = 0; pergunta('na rua', false); v.inside = b.id; v.sleeping = true; pergunta('o corpo dorme', false); v.sleeping = false; const c = casas().find(q => q.id !== b.id); v.inside = c.id; pergunta('na casa dos outros', false); v.inside = b.id; b.ceia = -1; b.fogo = 0; o.task = null; const f = G.Atmos && G.Atmos.fire; let foi; try { if (f) G.Atmos.fire = () => null; pergunta('sem fogo nem ceia', false); foi = 1; } finally { if (f) G.Atmos.fire = f; } void foi;
  v.home = 0; b.ceia = S.day; pergunta('sem casa', false); S.avatar = null; ok('s8 a noite em casa', !out.length, out.length ? out.join(' / ') : 'só com o corpo acordado na sua casa, do fogo aceso até o último se deitar; a pergunta não muda nada');
};

PARTES.s9 = function () {
  // (the evening in every house: at the table, at the fire, in bed)
  S.time = 0.7; let g = 0; for (; g < 400 && [...S.villagers.values()].filter(v => v.inside && v.inside === v.home && v.task && v.task.type === 'lar' && v.task.what === 'ceia').length < 5; g++) M.viver(0.5); const ceia = [...S.villagers.values()].filter(v => v.inside && v.inside === v.home && v.task && v.task.type === 'lar'); const nc = ceia.length; const em = new Map(ceia.map(v => [v.id, v.home])); M.salvarCarregar(); S = G.S; M.viver(0.3); const ficou = [...em].filter(([id, h]) => { const v = S.villagers.get(id); return v && v.inside === h; }).length; const r1 = regras(); ok('s9 save no meio da ceia', nc >= 5 && ficou >= nc * 0.9 && M.limpo() && !r1.length, `${nc} em casa, ${ficou} continuam depois do load; ${r1.slice(0, 2).join(' / ') || 'o verificador limpo'}`);
  // (somebody dies at the table)
  { const v = [...S.villagers.values()].find(o => o.inside && o.inside === o.home && o.task && o.task.type === 'lar' && o.age >= 16 && moram(S.buildings.get(o.home)).length > 2); const b = v && S.buildings.get(v.home); if (v) { passo(() => V.kill(v, 'old')); M.viver(1); passo(() => K.saber(S.settlements.get(b.set))); } const c = b ? QA.casaComodos(b, moram(b).map(o => o.id)) : ['ninguém à mesa']; ok('s9 alguém morre à mesa', !!v && !c.length && M.limpo() && !L.comodos(b).some(q => q.fam.includes(v.id)), c.join(' / ') || `#${b.id}: ${moram(b).length} ficam, cada um no seu cômodo`); }
  // (deep night, everybody lying down: the save, and the load on plans of another grammar — In.SALT, other dice: other pieces, other rooms)
  S.time = 0.93; for (let k = 0; k < 400 && [...S.villagers.values()].filter(v => v.sleeping && v.inside === v.home && v.home && v.task && v.task.lugar).length < 150; k++) M.viver(0.5);
  const dorme = [...S.villagers.values()].filter(v => v.sleeping && v.inside && v.inside === v.home); const lote0 = casas().filter(b => b.lote).length; const txt = G.Save.serialize(), velho = JSON.parse(txt); velho.intG = 1; delete velho.intGT; velho.mod['casa.gram'] = 1;
  { M.abrir(JSON.parse(txt)); S = G.S; const semLugar = dorme.filter(v => S.villagers.get(v.id).task && S.villagers.get(v.id).task.lugar).length; M.viver(0.3); const L2 = dorme.map(v => S.villagers.get(v.id)); const deita = L2.filter(v => v.sleeping && v.inside === v.home).length, r = regras(); ok('s9 save com gente deitada', dorme.length > 100 && deita >= dorme.length * 0.95 && !semLugar && M.limpo() && !r.length, `${dorme.length} dormiam em casa, ${deita} dormem depois; ${semLugar} lugares guardados no load; ${r.slice(0, 2).join(' / ') || 'o verificador limpo'}`); }
  const sal0 = In.SALT; In.SALT = 7; try {
    M.abrir(velho); S = G.S; const noLoad = dorme.filter(v => { const o = S.villagers.get(v.id); return o && o.task && o.task.lugar; }).length; const lotesNoLoad = casas().filter(b => b.lote).length; M.viver(0.3); let outra = 0, naPlanta = 0, soltos = 0; for (const v0 of dorme) { const v = S.villagers.get(v0.id); if (!v || !v.sleeping || v.inside !== v.home) continue; const b = S.buildings.get(v.home), t = In.table(b), h = v.task && v.task.lugar; if (h) { if (t && t.spots.some(s => s.it.id === h[0] && s.q === h[1])) naPlanta++; else soltos++; if (v0.task && v0.task.lugar && sal(v0.task.lugar) !== sal(h)) outra++; } }
    const r = regras(), er = M.erros(); ok('s9 um save de antes: a cama que a planta nova não tem', noLoad === 0 && lotesNoLoad === lote0 && naPlanta > 100 && !soltos && outra > 10 && !Object.keys(er.mod).length && !r.length, `o load não deu lugar a ninguém (${noLoad}) nem mexeu nos lotes (${lotesNoLoad}); no primeiro passo ${naPlanta} têm uma cama da planta de agora (${outra} outra do que era), ${soltos} uma que ela não tem; ${r.slice(0, 2).join(' / ') || 'o verificador limpo'}`);
    // (the lots of those plans drawn again on the town's day, and valid)
    passo(() => { for (let k = 0; k < 12; k++) for (const s of S.settlements.values()) K.saber(s); }); const mal = []; for (const b of casas()) if (b.lote) { const p = In.plan(b), ids = new Set(p.rooms.map(q => q.id)); for (const k in b.lote) if (!ids.has(b.lote[k])) mal.push(`#${b.id} ${k}: ${b.lote[k]}`); } const redesenhados = casas().filter(b => b.lote).length; ok('s9 os lotes da planta nova', !mal.length && G.mod('casa.gram') !== 1 && redesenhados > 0, mal.slice(0, 3).join(' / ') || `${casas().filter(b => b.lote).length} casas com lote, todos de cômodos da planta de agora`);
  } finally { In.SALT = sal0; }
  // (a save with none of the fields, and one with every field ruined)
  { const o = JSON.parse(txt); for (const b of o.buildings) { delete b.nasceu; delete b.riscos; delete b.lote; delete b.uso; } for (const v of o.villagers) if (v.moves) for (const m of v.moves) m.length = 2; if (o.mod) { delete o.mod['casa.desde']; delete o.mod['casa.gram']; } M.abrir(o); S = G.S; const antes = casas().filter(b => b.nasceu || b.riscos || b.lote || b.uso).length; const c = casas().every(b => L.nasceu(b) === null && !Object.keys(L.riscos(b)).length) && [...S.villagers.values()].every(v => L.mudou(v) === ''); M.viver(1); dia(); const r = regras(); const povo = casas().filter(b => moram(b).length && L.nasceu(b)).length; ok('s9 um save de antes, sem campo nenhum', !antes && c && M.limpo() && !r.length, `no load, nada; depois de um dia ${povo} casas habitadas dizem como nasceram (as mudanças de hoje, os barracos); ${r.slice(0, 2).join(' / ') || 'o verificador limpo'}`); }
  { const LIXO = [7, 'x', [1, 2], { a: { b: 1 } }, true, { como: 'roubada', dia: 'ontem' }, null]; const o = JSON.parse(txt); let k = 0; for (const b of o.buildings) { b.nasceu = LIXO[k++ % 7]; b.riscos = LIXO[k++ % 7]; b.lote = LIXO[k++ % 7]; b.uso = LIXO[k++ % 7]; k++; } M.abrir(o); S = G.S; let erro = ''; try { for (const b of casas()) { L.comodos(b); L.nasceu(b); L.riscos(b); L.uso(b); L.lote(b); passo(() => In.wealthOf(b)); G.Atmos.within(b); } M.viver(1); dia(); dia(); } catch (e) { erro = e.message; } passo(() => { for (let q = 0; q < 12; q++) for (const s of S.settlements.values()) K.saber(s); }); const r = regras(); ok('s9 um save com os campos estragados', !erro && M.limpo() && !r.length, erro || r.slice(0, 3).join(' / ') || (M.limpo() ? 'nada quebra: o que não tinha forma caiu no load, e o dia da cidade escreveu o que sabe' : sal(M.erros().mod) + ' ' + M.erros().console.slice(0, 2).join(' / '))); }
  // (the house falls with its owner on the mat)
  mundo(); S.time = 0.93; { const b = comMais(2)[0], set = S.settlements.get(b.set), L1 = moram(b), dn = L1.find(v => v.age >= 18); passo(() => { K.saber(set); for (const v of L1) if (!(S.avatar && S.avatar.id === v.id)) { G.Vg.setTask(v, { type: 'sleep', pri: 1.5, st: 2, home: b.id, kind: 'sleep' }); G.Vg.putIn(v, b, 'save'); v.sleeping = true; } }); M.viver(0.3); const deitou = L1.filter(v => v.inside === b.id && v.sleeping).length; passo(() => V.removeBuilding(b)); M.viver(2); dia(); const r = regras(); ok('s9 a casa cai com o dono na esteira', deitou > 0 && dn && M.limpo() && !r.length && L1.every(v => !S.villagers.has(v.id) || v.home !== b.id) && L.comodos(b).length <= 1, `${deitou} dormiam; ninguém mais mora nela; ${r.slice(0, 2).join(' / ') || 'o verificador limpo'}`); }
  // (twelve in a house for six, nobody, the hut, the orphan with who has them in charge, two families under one roof)
  { const b = casas().filter(q => q.type === 'house' && moram(q).length >= 3 && moram(q).length < 8).sort((a, c) => a.id - c.id)[0]; passo(() => { while (moram(b).length < 11) casa2(b); gente(b, { age: 9 }); K.saber(S.settlements.get(b.set)); }); const c = QA.casaComodos(b, moram(b).map(v => v.id)), r = In.beds(b), n = moram(b).length; ok('s9 doze numa casa de seis', n >= 12 && !c.length && r.by.size + r.floor.length + r.with.size === n && r.floor.length === Math.max(0, n - r.with.size - r.places.filter(q => !q.crib || [...r.by.values()].includes(q)).length), c.join(' / ') || `${n} moram, ${r.by.size} com cama, ${r.floor.length} no chão, ${L.familias(b).length} famílias em ${L.comodos(b).length} cômodos`);
    const saiu = moram(b); passo(() => { for (const v of saiu) v.home = 0; for (let k = 0; k < 2; k++) K.saber(S.settlements.get(b.set)); }); const C = L.comodos(b); ok('s9 ninguém', C.length === 1 && !C[0].fam.length && !b.lote && !L.familias(b).length && L.nasceu(b) && Object.values(L.riscos(b)).every(q => q[1] > 0), `um cômodo, ninguém; ${sal(L.nasceu(b))}`); }
  // (the god's body lives there, and walks out with a thing of the house in its hands: its room, its bed and the lot are its own still; what left is no sign of the house any more)
  { const b = comMais(2, q => !q.elite)[0], v = moram(b).find(o => o.age >= 18 && !(o.carry && o.carry.n > 0)), ref = 'h:' + b.id, set = S.settlements.get(b.set); passo(() => { for (let k = 0; k < 40 && !b.lote; k++) K.saber(set); }); const c0 = sal(L.comodos(b)), l0 = sal(b.lote); S.avatar = { id: v.id }; passo(() => { maos(ref, 'couro', 1); K.saber(set); }); const p0 = L.sinais(b)[2]; const r = passo(() => D.move(ref, 'v:' + v.id, 'couro', 1, { code: 'teste' })); passo(() => K.saber(set)); const p1 = L.sinais(b)[2];
    ok('s9 o corpo mora ali e leva uma coisa da casa', r && r.ok && p0 && !p1 && sal(L.comodos(b)) === c0 && sal(b.lote) === l0 && !!In.beds(b).by.get(v.id) === true, `${v.name}: o mesmo cômodo e a mesma cama; o couro saiu (${sal(r && (r.ok || r.why))}), e o sinal com ele`); S.avatar = null; }
  { const h = casas().filter(q => q.type === 'hut' && moram(q).length > 1)[0]; const c = h ? L.comodos(h) : []; ok('s9 a cabana', !h || (c.length === 1 && c[0].fam.length === moram(h).length && c[0].porta !== undefined), h ? `#${h.id}: ${sal(c[0]).slice(0, 120)}` : 'nenhuma cabana habitada'); }
  { const b = comMais(2)[0], F = L.familias(b), tutor = S.villagers.get(F[F.length - 1].gente.find(id => S.villagers.get(id).age >= 18)); const o = passo(() => gente(b, { age: 7 })); const de = G.Tutela && G.Tutela.de; if (G.Tutela) G.Tutela.de = v => (v.id === o.id ? tutor : de(v)); let junto; try { junto = L.familias(b).find(f => f.gente.includes(o.id)); } finally { if (G.Tutela) G.Tutela.de = de; } ok('s9 o órfão com quem o tem a cargo', !!junto && junto.gente.includes(tutor.id), `${o.name} no cômodo de ${tutor.name}`);
    const c = L.comodos(b); ok('s9 duas famílias numa casa', c.length > 1 && new Set(c.flatMap(q => q.camas.map(String))).size === c.flatMap(q => q.camas).length, `${F.length} famílias, ${c.length} cômodos: ${c.map(q => `cômodo ${q.id}, andar ${q.andar}, porta ${q.porta}, ${q.fam.length} pessoas, ${q.camas.length} camas`).join('; ')}`); }
};

PARTES.s10 = function () {
  const visto = []; const quebra = (nome, faz, desfaz, sinal) => { const a = regras().filter(m => sinal.test(m)).length; faz(); let v = 0; for (let k = 0; k < 90 && !v; k++) v = regras().filter(m => sinal.test(m)).length; desfaz(); if (a || !v) visto.push(`${nome}: ${a ? 'já acusava' : 'não viu'}`); };
  const b = comMais(2)[0], v = moram(b)[0]; let g; const troca = (o, k, n) => [() => { g = o[k]; o[k] = n; }, () => { o[k] = g; }];
  quebra('nasceu', ...troca(b, 'nasceu', { como: 'roubada', dia: 1, quem: 0 }), /nasceu/); quebra('riscos', ...troca(b, 'riscos', Object.fromEntries(Array.from({ length: 13 }, (_, i) => [i + 1, [1, 0]]))), /13 riscos/); quebra('lote', ...troca(b, 'lote', { a: 1 }), /lote/); quebra('uso', ...troca(b, 'uso', { comida: [0, 1] }), /uso/); quebra('mudanças', ...troca(v, 'moves', [[1, 'x', 'voou']]), /memória das mudanças/);
  const q0 = b.ip.q; quebra('degrau', () => { b.ip.q = 5; }, () => { b.ip.q = q0; }, /degrau/); const c0 = L.comodos; for (const q of casas()) In.plan(q); quebra('dois cômodos', () => { L.comodos = q => { const C = c0(q); return C.length ? C.concat([C[0]]) : C; }; }, () => { L.comodos = c0; }, /em dois cômodos|de dois cômodos/); quebra('sem cômodo', () => { L.comodos = q => c0(q).map(c => Object.assign({}, c, { fam: [] })); }, () => { L.comodos = c0; }, /sem cômodo/);
  const b0 = In.beds; quebra('uma cama de dois', () => { In.beds = q => { const r = b0(q), l = [...r.by]; if (l.length > 1) { const by = new Map(l); by.set(l[1][0], l[0][1]); return Object.assign({}, r, { by }); } return r; }; }, () => { In.beds = b0; }, /dada a/);
  ok('s10 o verificador vê cada regra quebrada', !visto.length, visto.join(' / ') || 'nove regras, cada uma quebrada de propósito e vista');
};

PARTES.s11 = function () {
  M.novo({ seed: 4177, type: 'ilha', size: 64, tribes: 2 }); S = G.S; M.viver(20); M.saltar(+process.env.ANOS || 3); M.viver(5); const c = casas(), sem = c.filter(b => !L.nasceu(b)), r = regras(), nn = {}; for (const b of c) { const n = L.nasceu(b); const k = (n ? n.como : 'nada') + (n && !n.quem ? ' (vazia)' : ''); nn[k] = (nn[k] || 0) + 1; }
  const s = G.Save.serialize(), g = G.mod('casa.gram'), d = G.mod('casa.desde'); M.salvarCarregar(); S = G.S; ok('s11 um mundo novo', c.length > 3 && !sem.length && !r.length && M.limpo() && G.mod('casa.gram') === g && G.mod('casa.desde') === d && Number.isFinite(g), `dia ${S.day}: ${c.length} casas ${sal(nn)}; sem dizer como nasceram ${sem.length}; a gramática e o começo passam pelo save (${g}, ${d}); ${r.slice(0, 2).join(' / ') || 'o verificador limpo'}`); void s;
};

function roda(g, so) { // (the same cases for qa/casa-retrato.js, r6: → the names of the ones that failed)
  G = g; L = G.Lar; K = G.Casa; In = G.Interiors; D = G.Depot; V = G.Village;
  for (const k in PARTES) { if (so && so.length && !so.includes(k)) continue; mundo(); const t = process.hrtime.bigint(); try { PARTES[k](); } catch (e) { ok(k, false, 'a prova caiu: ' + (e && e.stack || e).toString().split('\n').slice(0, 4).join(' ')); } console.log(`   (${k}: ${Math.round(Number(process.hrtime.bigint() - t) / 1e6)} ms)`); }
  return fails;
}
module.exports = { roda };
if (require.main === module) {
  const f = roda(M.load({ qa: true, pacotes: false }), (process.env.ONLY || '').split(',').filter(Boolean));
  console.log(f.length ? `FALHOU: ${f.join(', ')}` : 'PASSOU'); process.exit(f.length ? 1 : 0);
}
