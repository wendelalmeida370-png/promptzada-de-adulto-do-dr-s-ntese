// porta-folha: a folha de uma porta de dentro diante de quem o olho vê passar (os interiores 3, a frente Q — D-1041, L-2287). Em Node, pelo
// 3D do jogo só como geometria (qa/visual/tres-node.js), quadro a quadro como o jogo desenha: um prédio de cada tipo com uma porta de
// dentro no caminho de um lugar; alguém da rua, já desenhado, posto a entrar pela porta do mundo (G.Vg.goIn), andando até o lugar.
//  f1 no vão, a folha está aberta — nunca um corpo que atravessa as tábuas —, e fecha atrás dele; o corpo do deus longe e no cômodo;
//  f2 o relógio do mundo adiantado (a passagem do mundo já acabou, o olho ainda o vê no vão): a folha espera por quem se vê.
//  f3 um quarteirão com mais cortes do que o sombreador guarda: os mais perto do olho entram, o do pátio nunca fica de fora (L-2287).
//   node qa/visual/porta-folha.js [mundo]     TIPOS=house,quarteirao   POR=2 (quantos prédios de cada tipo)
const path = require('path'); const T = require(path.join(__dirname, 'tres-node.js')); const { G, M, THREE } = T.load();
const WORLD = process.argv[2] || 'metropole', POR = +(process.env.POR || 1), TIPOS = process.env.TIPOS ? new Set(process.env.TIPOS.split(',')) : null;
const P3 = G.People3D, B3 = G.Build3D, In = G.Interiors, P = G.Portas, Vg = G.Vg; const TL = G.Space.TILE, RDT = 1 / 30;
const scene = new THREE.Scene(), MI = new THREE.MeshBasicMaterial(); G.Realm.scene = () => scene; const m0 = G.Realm.mats; G.Realm.mats = () => Object.assign({}, m0 ? m0() : {}, { inner: MI, solid: MI });
const god = f => { G.inSim++; try { return f(); } finally { G.inSim--; } }; let FOCUS = null;
// (the world held but for its clock: only this walk is looked at)
const frame = dt => { if (dt) G.S.clock += dt; B3.insideTick(RDT, FOCUS); P3.update(RDT, FOCUS); };
const bad = [], feitos = []; M.pronto(WORLD); M.viver(1); const S = G.S; P3.clear(); B3.insideClear();
const feito = {}; // (a place behind an inner door, with a step or two past it: the one asked for may be another's, so any free one like it)
const atras = (b, p, pl) => { const w = In.pathIn(b, pl); if (!w) return false; const z = P.cruza(p, w.pts).filter(q => !p.doors[q.id].outer && p.doors[q.id].kind !== 'vao'); return z.length > 0 && w.len - z[z.length - 1].d > 1.2; };
const cases = [...S.buildings.values()].filter(q => q.built && q.ip && In.has(q) && (!TIPOS || TIPOS.has(q.type))).sort((a, c) => a.id - c.id).map(b => ({ b }));
const livre = () => [...S.villagers.values()].filter(o => o.age >= 18 && o.age < 55 && !o.aboard && !o.jail && !o.captive && !o.inside && !o.carry && !o.sleeping).sort((a, c) => a.id - c.id)[0];
let n = 0;
for (const { b } of cases) for (const adianta of [false, true]) {
  if ((feito[b.type + adianta] || 0) >= POR) continue; const p = G.Space.planNow(b); if (!p || !p.ok) continue; const usos = [...In.table(b).byUse].filter(([, L]) => L.some(pl => atras(b, p, pl))).map(q => q[0]); if (!usos.length) continue; let alvo = null; P3.clear(); B3.insideClear(); FOCUS = { X: (b.x + b.w / 2) * TL, Z: (b.y + b.h / 2) * TL }; const v = livre(); if (!v) { bad.push('ninguém livre'); break; }
  god(() => { const [dx, dy] = Vg.door(b); Vg.endTask(v); v.x = dx; v.y = dy; v.path = null; v.moving = false; v.task = { type: 'prova', pri: 0 }; });
  for (let k = 0; k < 12; k++) frame(0);
  god(() => { Vg.goIn(v, b, v.task, usos, { choose: L => (alvo = L.find(pl => atras(b, p, pl)) || null) || L[0] }); if (adianta) S.clock += 20; });
  const larga = () => god(() => { v.task.lugar = null; Vg.putOut(v, 'força'); v.task = null; }); if (!alvo) { larga(); continue; } // (every place behind a door taken: another building)
  feito[b.type + adianta] = (feito[b.type + adianta] || 0) + 1; const min = {}; let k = 0, parado = 0;
  for (; k < 900 && parado < 90; k++) {
    frame(RDT * G.Space.TIME); const s = P3.visOf(v.id), w = s && s.way; const o = B3.opened().find(q => q.id === b.id); if (!o) { if (k > 60) break; continue; }
    if (!w || !w.len) { parado++; continue; } parado = 0; P3.nasPortas(b);
    for (const z of w.dz || []) { const i = o.portas.indexOf(z.id); if (i < 0) continue; const a = Math.abs(o.leaves[i]); if (Math.abs(w.d - z.d) < 0.25) min[z.id] = Math.min(min[z.id] === undefined ? 9 : min[z.id], a); }
  }
  const o = B3.opened().find(q => q.id === b.id); const nome = `${b.type}#${b.id}${adianta ? ' (o relógio adiantado)' : ''}`; n++;
  if (!o) { bad.push(nome + ': não abriu'); larga(); continue; } if (!Object.keys(min).length) { bad.push(nome + ': ninguém visto no vão'); larga(); continue; }
  for (const id in min) { if (min[id] < 1) bad.push(`${nome} porta ${id}: a folha a ${min[id].toFixed(2)} rad com ${v.name} no vão`); const a = Math.abs(o.leaves[o.portas.indexOf(+id)]); if (a > 0.1) { const st = In.doorState(b, +id); const q = P3.nasPortas(b); if (st.state !== 'aberta' && !(q && q.has(+id))) bad.push(`${nome} porta ${id}: ficou aberta a ${a.toFixed(2)}`); } }
  feitos.push(`${b.type}${adianta ? '+' : ''} ${Object.values(min).map(x => x.toFixed(2)).join('/')}`);
  larga();
}
const lim = M.limpo(); if (!lim) bad.push('erro: ' + JSON.stringify(M.erros()).slice(0, 400));
// (a block with more cuts than the shader has room for: the court's stays in, the town's wall never over its doors — L-2287)
{ const f = { X: 1, Y: 1, Z: 1 }, L = []; for (let k = 0; k < 40; k++) L.push([20 + k, 0, 0, 21 + k, 1, 1]); const pt = [0, 0, 0, 2, 9, 2]; L.push(pt); const q = B3.cutsNear(L, 28, f); if (q.length !== 28 || !q.includes(pt) || q[0] !== L[0] || B3.cutsNear(L.slice(0, 5), 28, f).length !== 5) bad.push('os cortes: o do pátio ficou de fora'); }
console.log(`${bad.length || !n ? 'FALHOU' : 'PASSOU'} | porta-folha a folha aberta diante de quem se vê no vão, também com o relógio do mundo adiantado, e fechada depois | ${n} passagens: ${feitos.join(', ')}${bad.length ? ' — ' + bad.slice(0, 12).join(' · ') : ''}`);
process.exit(bad.length || !n ? 1 : 0);
