// bolsa: a bolsa do corpo (os interiores 3, frente B — D-1160 a D-1169), em Node, pelo qa/nodemundo.js:
//  b1 o número é o do livro depois de cada movimento, pelas portas do jogo, com o corpo do deus na metrópole pronta: a bebida à mesa, a aposta e
//     o fim das Tabuletas (ganhas ou perdidas), o copo de dados, a gorjeta, o salário (E.pay), o imposto, o ladrão de verdade; cada um com a sua
//     linha, o seu sinal e as suas palavras — o outro pelo nome que o corpo conhece, nunca o do ladrão —, e a conta do dia igual à soma
//  b2 o corpo trocado: cada um com a sua página; voltar a um corpo diz o que mudou enquanto ele não era vivido; a memória de quatro
//  b3 o corpo que morre: o que era dele vai para a casa, a memória fica inteira, e o próximo corpo começa a sua
//  b4 quem perde a casa: o bolso é que paga, a linha diz que agora é o bolso; o que ganha vai ao bolso; a casa nova, o pote dela
//  b5 o povo sem moeda: a troca dita, nenhuma linha, nenhum número inventado
//  b6 o save no meio: a memória volta igual, os dois futuros iguais; um save com ela estragada abre limpo, e um de antes sem ela também
//  b7 a taverna que cai no meio da partida (a mão do deus): a aposta volta, e a linha o diz
//  b8 o mundo sem corpo não tem memória nenhuma, e o mundo com ela e sem ela é o mesmo (nada do mundo a lê)
//  b9 a moeda de cada povo: seis figuras, seis nomes, os números escritos; a regra de um reino troca a figura
//   node qa/bolsa.js          (≈ 2 min; ONLY=b1,b4 para algumas partes)
const M = require('./nodemundo.js'); const G = M.load({ qa: true, extra: ['js/space.js', 'js/possess.js'] });
const Bo = G.Bolsa, Mo = G.Moeda, JD = G.JogoDados, C = G.Cartas, A = G.Act, D = G.Depot, T = G.Taverna, In = G.Interiors, Po = G.Possess, E = G.Eco;
const fails = []; const ok = (n, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | bolsa ${n} | ${info}`); if (!c) fails.push(n); };
const ONLY = (process.env.ONLY || '').split(',').filter(Boolean); const on = k => !ONLY.length || ONLY.includes(k);
const S = () => G.S; const god = f => { G.inSim++; try { return f(); } finally { G.inSim--; } }; const r2 = x => Math.round(x * 100) / 100;
const calm = () => { const w = S().weather; w.rain = 0; if (w.storm) w.storm = 0; if (!(S().divinePeace > G.DAY_LEN * 0.5)) god(() => G.Politics.divinePeace()); for (const s of S().settlements.values()) if (s.alarmT > 0) s.alarmT = 0; };
const at = s => { M.reseed(4242); G.Save.apply(JSON.parse(s)); G.Main.mode = 'game'; };
const ask = fn => { const a = Po.apply(fn); for (let k = 0; k < 8 && !a.res; k++) M.viver(0.05); return a.res || { ok: false, why: 'sem resposta' }; };
const free = () => { if (Po.body()) god(() => Po.release('deus')); }; const until = (f, sec, dt) => { const t0 = S().clock; while (!f() && S().clock - t0 < sec) { calm(); M.viver(dt || 0.5); } return f(); };
const adult = o => o.age >= 18 && o.age < 60 && !o.sleeping && !o.inside && Po.can(o).ok; const rich = o => D.get(E.coinRef(o), 'moedas');
const conta = x => JSON.stringify(x, (k, y) => (y && typeof y === 'object' && !Array.isArray(y) ? Object.fromEntries(Object.keys(y).sort().map(i => [i, y[i]])) : y)); // (the same in it, whatever the order it was written in)
const rec = v => (S().bolsa || []).find(r => r.id === v.id);
// (the eye of the proof: at every movement of the body's coins the number is the ledger's, and the last line is that movement)
const bad = []; let olho = 0, bodyMoves = [], cego = false; const say = m => { if (bad.length < 9 && !bad.includes(m)) bad.push(m); };
D.onMove.push(e => {
  const v = S().avatar && Po.body(); if (cego || !v || e[5] !== 'moedas') return; const ref = E.coinRef(v); if ((e[3] === ref) === (e[4] === ref)) return; olho++;
  const n = D.get(ref, 'moedas'); if (Math.abs(Bo.n(v) - n) > 1e-9) say(`«${e[8]}»: a tela diz ${Bo.n(v)}, o livro ${n}`); const q = Bo.de(v); if (Math.abs(q.n - n) > 0.0051) say(`«${e[8]}»: ${q.n} por ${n}`);
  const L = Bo.linhas(v, 1)[0]; const dn = e[4] === ref ? e[6] : -e[6]; bodyMoves.push([e[8], dn]); if (!L || L.code !== e[8] || L.dn > 0 !== dn > 0 || Math.abs(L.s - n) > 0.0051) say(`«${e[8]}» ${dn}: a última linha é ${JSON.stringify(L)}`);
  else if (!L.txt || /undefined|null|NaN|\{|#\d/.test(L.txt) || L.txt === e[8]) say(`«${e[8]}» sem palavras: «${L.txt}»`);
});
const inv = () => { for (const q of QA.check().filter(q => q.sys === 'bolsa' || q.sev <= 1)) say(`S${q.sev} ${q.sys}: ${q.msg}`); };
const close = (n, info) => { inv(); const mod = !M.limpo(); ok(n, !bad.length && !mod, `${bad.length ? 'FALHOU: ' + bad.join(' | ') + ' — ' : ''}${mod ? JSON.stringify(M.erros()) + ' — ' : ''}${info}`); bad.length = 0; };
const page = v => Bo.linhas(v, 40).map(x => `${x.solto ? '·' : Mo.sinal(x.dn)} ${x.txt}${x.quem ? ' [' + x.quem + ']' : ''}`);
const could = (v, m) => v && m && m.g && !m.zz && !m.corpo && m.st >= 2 && m.st <= 5 && v.task && v.task.type === 'tavern' && !JD.gameOf(v) && !C.vivoDe(v) && v.age >= 18;
// (a customer at its seat taken by the god, with coins and company: the tavern sees the body there in its own second, D-767)
function seat(pred) {
  for (const b of [...S().buildings.values()].filter(b => b.type === 'taverna' && b.built && T.dia(b) && T.aberta(b)).sort((a, c) => a.id - c.id)) { const op = T.dia(b); const M0 = op.data.mesa;
    for (const id of Object.keys(M0)) { const o = S().villagers.get(+id); if (o) o.energy = Math.max(o.energy, 70); } // (the hand of the proof: nobody of the table goes to bed in the middle of the case)
    const L = Object.keys(M0).map(id => [S().villagers.get(+id), M0[id]]).filter(([v, m]) => could(v, m) && Po.can(v).ok && rich(v) >= 1 && Object.keys(M0).filter(i => +i !== v.id && M0[i].g === m.g && could(S().villagers.get(+i), M0[i])).length >= 1);
    for (const [v] of L) { const pl = In.placeOf(v); if (!pl) continue; god(() => Po.take(v)); if (Po.body() !== v) continue; god(() => Po.use(v, b, pl)); M.viver(3); const s = T.corpo(v); if (s && s.seat && (!pred || pred(v, b))) return { v, b }; free(); } }
  return null;
}
let NOITE = null; const need = ['b1', 'b3', 'b6', 'b7'].some(on);
if (need || on('b2') || on('b4')) { M.pronto('metropole'); calm(); if (need) { while (S().time < 0.65) { calm(); M.viver(1); } } NOITE = G.Save.serialize(); if (S().bolsa) say('a memória do dinheiro num mundo sem corpo'); }

function tabuletas(v, b) {
  if (!until(() => C.podeCorpo(v).ok, 40)) return 'sem partida: ' + C.podeCorpo(v).why; const pc = C.podeCorpo(v); const ap = pc.apostas[1] || 0; const o = pc.o; const n0 = Bo.n(v); const d = ask(w => C.desafia(w, o, ap)); if (!d.ok) return 'não: ' + d.why;
  if (ap > 0 && Math.abs(n0 - ap - pc.aluguel - Bo.n(v)) > 1e-6 && !bodyMoves.some(x => !['aposta', 'aluguel-jogo'].includes(x[0]))) say(`a aposta de ${ap}: de ${n0} a ${Bo.n(v)}`);
  let j = C.vivoDe(v); for (let k = 0; k < 14 && j && j.fase === 'jogo'; k++) { const vv = C.doCorpo(v); if (!vv) break; if (vv.dobra === 'outro') { ask(w => C.respondeCorpo(w, j.id, true)); j = C.jogo(j.id); continue; } const rr = ask(w => C.lance(w, j.id, C.ia(j.s, j.corpo, { ousado: 0.5 }), false)); if (!rr.ok) break; j = C.jogo(j.id); }
  M.viver(1); const f = j && j.s.fim; const venceu = f && f.w === j.corpo; const txt = page(v); const nome = Po.knows.call(v, S().villagers.get(o));
  if (ap > 0 && !txt.some(t => /^−.*Tabuletas/.test(t) && t.includes(nome))) say(`a aposta sem a linha com ${nome}: ${txt.slice(0, 3).join(' / ')}`); if (ap > 0 && venceu && !txt.some(t => /^\+.*pote das Tabuletas/.test(t))) say('o pote ganho sem a linha');
  return `Tabuletas a ${ap} contra ${nome}: ${!f ? 'sem fim' : venceu ? 'venceu' : f.w === 1 - j.corpo ? 'perdeu' : 'empate'}`;
}
if (on('b1')) {
  at(NOITE); calm(); const p = seat(); bodyMoves = []; olho = 0;
  if (!p) ok('b1', false, 'nenhuma mesa para o corpo nesta noite');
  else { const { v, b } = p; const said = [];
    until(() => { const c = T.corpo(v); return c && c.cv === 'carta' && T.carta(v) && T.carta(v).items.some(x => x.ok); }, 90); const s = T.carta(v); const it = s && s.items.find(x => x.ok); if (it) { const r = ask(w => T.order(w, s.op, it.k, it.of)); if (r.ok) until(() => bodyMoves.some(x => x[0] === 'taverna'), 90); said.push(`${it.nome}: ${r.ok ? 'pedido' : r.why}`); }
    said.push(tabuletas(v, b));
    // (the cup: called, begun if someone wants, let go in the middle — the stake is the pot's)
    { until(() => { const x = JD.verbo(v); return x && x.ok && x.k === 'chamar'; }, 60); const x = JD.verbo(v); if (x && x.ok && x.k === 'chamar') { const r = ask(w => JD.chamar(w, x.apostas[0])); const c = JD.corpo(v); if (r.ok && c && c.convite.some(q => q.sim)) { const n0 = Bo.n(v); const rc = ask(w => JD.comecar(w, c.op)); said.push('o copo: ' + (rc.ok ? `apostou, de ${r2(n0)} a ${r2(Bo.n(v))}` : rc.why)); if (rc.ok) { ask(w => JD.sair(w, c.op)); M.viver(2); } } else said.push('o copo: ninguém quis'); } else said.push(`o copo: ${x ? x.k + ' ' + (x.why || '') : 'não'}`); }
    const viz = [...S().villagers.values()].find(o => o.id !== v.id && o.home && o.home !== v.home && o.inside === b.id); if (viz) { ask(w => ({ ok: E.spend(w, 0.1, E.coinRef(viz), 'gorjeta') })); if (!page(v)[0].includes(Po.knows.call(v, viz))) say(`a gorjeta sem o nome: ${page(v)[0]}`); }
    god(() => { G.Fac.ofV(v).stock.moedas = Math.max(50, G.Fac.ofV(v).stock.moedas); const w = E.pay(v, 'food', 4); if (!(w > 0)) say('o salário não veio'); }); if (!/^\+.*salário/.test(page(v)[0])) say(`o salário: ${page(v)[0]}`);
    const h = S().buildings.get(v.home); const cob = [...S().villagers.values()].find(o => adult(o) && o.home !== v.home && !o.carry); god(() => D.move('h:' + h.id, 'v:' + cob.id, 'moedas', 0.3, { code: 'imposto', by: cob.id, to: 'f:' + G.Fac.idOfV(v) })); if (!/^−0,3 o imposto$/.test(page(v)[0])) say(`o imposto: ${page(v)[0]}`);
    // (a real thief at the door: the world's own night of the theft, from the hand in the pot)
    const la = [...S().villagers.values()].find(o => adult(o) && o.home && o.home !== v.home && !o.carry && o !== cob); const n0 = Bo.n(v); god(() => { G.Vg.endTask(la); la.path = null; G.Vg.give(la, { type: 'furto', house: h.id, pri: 3, st: 2, kind: 'furto' }); la.actT = 0; }); until(() => bodyMoves.some(x => x[0] === 'roubo'), 12, 0.25);
    const rb = page(v).find(t => /ladrão/.test(t)); if (!rb || rb.includes(la.name)) say(`o ladrão: ${rb || 'sem linha'} (de ${n0} a ${Bo.n(v)})`);
    const dd = Bo.dia(v), r = rec(v); const sum = r2(r.L.filter(x => x.d === S().day && x.c[0] !== '@').reduce((a, x) => a + x.n, 0)); if (Math.abs(sum - dd.n) > 0.02) say(`o dia ${dd.n}, as linhas ${sum}`); 
    // (the night that began: its own account, of the night's movements alone)
    until(() => S().time > 0.735, 200, 1); const Lk = bodyMoves.length; ask(w => ({ ok: E.spend(w, 0.1, 'f:' + G.Fac.idOfV(w), 'termas') })); const N = Bo.noite(v), ln = r.L.filter(x => x.d === S().day && x.h > 0.73 && x.c[0] !== '@'); if (!N.agora || !ln.length || Math.abs(N.n - ln.reduce((a, x) => a + x.n, 0)) > 0.02 || bodyMoves.length === Lk) say(`a noite de agora: ${JSON.stringify(N)}, as linhas ${ln.map(x => x.n)}`);
    close('b1 o número é o do livro depois de cada movimento, com as suas palavras', `${said.join('; ')}; ${olho} movimentos do corpo, ${Bo.furos || 0} por fora do livro; hoje ${Mo.sinal(dd.n)}; a página: ${page(v).join(' / ')}`); }
}

if (on('b2')) {
  at(NOITE); calm(); bodyMoves = []; const L = [...S().villagers.values()].filter(o => adult(o) && o.home && rich(o) >= 1 && E.coinage(G.Fac.idOfV(o))).sort((a, c) => a.id - c.id); const Vs = []; for (const o of L) if (!Vs.some(x => x.home === o.home)) { Vs.push(o); if (Vs.length === 5) break; }
  for (const v of Vs) { god(() => Po.take(v)); if (Po.body() !== v) { say(`#${v.id} não encarnou`); continue; } god(() => { D.move('h:' + v.home, 'f:' + G.Fac.idOfV(v), 'moedas', 0.2, { code: 'imposto' }); }); if (page(v).length !== 1) say(`#${v.id} com ${page(v).length} linhas: ${page(v).join(' / ')}`); free(); M.viver(0.2); }
  if ((S().bolsa || []).length !== Bo.CORPOS || rec(Vs[0])) say(`a memória de ${S().bolsa && S().bolsa.length} corpos`);
  // (back to the third: its page as it was, what the world did to its pot meanwhile told in one line of no gain)
  const v = Vs[2]; const n0 = rec(v).n; god(() => D.move('f:' + G.Fac.idOfV(v), 'h:' + v.home, 'moedas', 0.5, { code: 'comum' })); if (rec(v).L.length !== 1) say('a memória escreveu de um corpo que ninguém vive');
  god(() => Po.take(v)); if (Math.abs(Bo.n(v) - n0 - 0.5) > 0.6) say('o número ao voltar'); god(() => D.move('h:' + v.home, 'f:' + G.Fac.idOfV(v), 'moedas', 0.1, { code: 'imposto' })); const pg = page(v); if (!/^· o que mudou enquanto/.test(pg[1] || '')) say(`ao voltar: ${pg.join(' / ')}`); if (Math.abs(Bo.dia(v).p - 0.3) > 0.01) say(`o dia ao voltar: ${JSON.stringify(Bo.dia(v))}`); free();
  close('b2 o corpo trocado: cada um a sua página', `${Vs.length} corpos, ${S().bolsa.length} lembrados; ao voltar: ${pg.join(' / ')}`);
}

if (on('b3')) {
  at(NOITE); calm(); bodyMoves = []; const v = [...S().villagers.values()].filter(o => adult(o) && o.home && rich(o) >= 1 && [...S().villagers.values()].filter(x => x.home === o.home).length > 1).sort((a, c) => a.id - c.id)[0];
  god(() => { Po.take(v); D.move('h:' + v.home, 'p:' + v.id, 'moedas', 0.4, { code: 'mudança', by: v.id }); }); const q = Bo.de(v); if (Math.abs(q.bolso - 0.4) > 1e-6) say(`no bolso de quem tem casa: ${q.bolso}`); const h = v.home, pot = D.get('h:' + h, 'moedas');
  god(() => G.Vg.damage(v, 1e4, 'old')); M.viver(1); if (S().avatar && S().avatar.id === v.id) say('o corpo morto ainda vivido'); const r = rec(v); if (!r || !r.L.length) say('a memória do morto se perdeu'); if (Bo.linhas(v).length !== r.L.length) say('a página do morto');
  const w = [...S().villagers.values()].find(o => adult(o) && o.home && rich(o) >= 1); god(() => { Po.take(w); D.move('h:' + w.home, 'f:' + G.Fac.idOfV(w), 'moedas', 0.1, { code: 'imposto' }); }); if (page(w).length !== 1) say('o próximo corpo com a página do morto'); free();
  close('b3 o corpo que morre', `o bolso (0,4) foi à casa: o pote de ${r2(pot)} a ${r2(D.get('h:' + h, 'moedas'))}; a página do morto: ${r.L.map(x => x.c).join(', ')}`);
}

if (on('b4')) {
  at(NOITE); calm(); bodyMoves = []; const v = [...S().villagers.values()].filter(o => adult(o) && !o.carry && D.room('v:' + o.id, 'moedas') >= 0.2 && o.home && rich(o) >= 1 && E.coinage(G.Fac.idOfV(o))).sort((a, c) => a.id - c.id)[1]; const h = v.home; const f = G.Fac.idOfV(v);
  god(() => { Po.take(v); D.move('h:' + h, 'f:' + f, 'moedas', 0.2, { code: 'imposto' }); }); if (!Bo.de(v).casa) say('com casa, o pote'); god(() => { v.home = 0; }); let q = Bo.de(v); if (q.casa || q.ref !== 'p:' + v.id || q.n !== r2(v.purse || 0)) say(`sem casa: ${JSON.stringify([q.casa, q.ref, q.n])}`);
  god(() => D.move('f:' + f, 'p:' + v.id, 'moedas', 0.5, { code: 'salario', by: v.id })); const p1 = page(v); if (!/^\+0,5 o salário/.test(p1[0]) || !/^· você está sem casa/.test(p1[1])) say(`no bolso: ${p1.join(' / ')}`); if (Math.abs(Bo.dia(v).n - 0.3) > 0.01) say(`o dia, da casa ao bolso: ${JSON.stringify(Bo.dia(v))}`);
  if (!/você tem/.test(Bo.cabe(v, 99)) || Bo.cabe(v, 0.5)) say(`o que cabe: «${Bo.cabe(v, 99)}» «${Bo.cabe(v, 0.5)}»`);
  god(() => { v.home = h; D.move('p:' + v.id, 'h:' + h, 'moedas', 0.5, { code: 'bolso', by: v.id }); }); const p2 = page(v); if (!/^\+0,5 o que você trazia no bolso/.test(p2[0]) || !/^· a sua casa agora é outra/.test(p2[1])) say(`de novo com casa: ${p2.join(' / ')}`);
  // (coins in the hands, one's own or the treasury's)
  { const m = god(() => D.move('h:' + h, 'v:' + v.id, 'moedas', 0.2, { code: 'imposto', by: v.id, to: 'f:' + f })); if (!m.ok) say('as moedas nas mãos: ' + JSON.stringify(m) + JSON.stringify(v.carry)); } q = Bo.de(v); if (!q.mao || q.mao.meu || Math.abs(q.mao.n - 0.2) > 1e-6) say(`nas mãos: ${JSON.stringify(q.mao)}`); free();
  close('b4 quem perde a casa: o bolso', p2.join(' / '));
}

if (on('b5')) {
  const Z = M.semMoeda('cidade'); bodyMoves = []; const v = [...S().villagers.values()].find(o => adult(o) && Z.povos.has(G.Fac.idOfV(o))); if (!v) ok('b5', false, 'ninguém de um povo sem moeda');
  else { god(() => Po.take(v)); M.viver(2); const q = Bo.de(v); if (!q || !q.troca || !q.M.troca || q.n !== 0) say(`o povo sem moeda: ${JSON.stringify(q && [q.troca, q.n])}`); if (S().bolsa || Bo.linhas(v).length) say('uma linha de moedas onde não há moeda'); if (Bo.dia(v).n !== 0 || Bo.noite(v).n !== 0) say('uma conta de moedas onde não há moeda');
    Z.solta(); god(() => G.Civ.learn(G.Fac.ofV(v), 'moeda')); if (Bo.de(v).troca && E.coinage(G.Fac.idOfV(v))) say('o povo aprendeu a moeda e a tela não viu'); free(); close('b5 o povo sem moeda', `${Mo.de(v).civ}: a troca dita, nada contado; aprendida a moeda, «${Mo.quanto(0, v)}»`); }
}

if (on('b6')) {
  at(NOITE); calm(); const p = seat(); if (!p) ok('b6', false, 'nenhuma mesa'); else { const v0 = p.v.id; bodyMoves = [];
    until(() => C.podeCorpo(p.v).ok, 40); const pc = C.podeCorpo(p.v); const d = pc.ok ? ask(w => C.desafia(w, pc.o, pc.apostas[1] || 0)) : pc; const antes = conta(S().bolsa), pg = page(p.v).join('|'); const s = G.Save.serialize();
    const vive = () => { for (let k = 0; k < 30; k++) { calm(); M.viver(0.5); } return JSON.stringify([S().bolsa, G.S.rng, S().ledgerN]); };
    at(s); if (conta(S().bolsa) !== antes) say(`depois do load: ${conta(S().bolsa)} por ${antes}`); if (page(S().villagers.get(v0)).join('|') !== pg) say('a página mudou no load'); inv(); const f1 = vive(); at(s); const f2 = vive(); if (f1 !== f2) say('o mesmo save, dois futuros');
    // (a broken memory, and a save from before it)
    const o = JSON.parse(s); o.bolsa = [{ id: v0, ref: 3 }, null, { id: v0, t0: 1, ref: 'h:1', n: 1, L: [null, { c: 'imposto' }, { d: 1, h: 0.5, n: -1, s: 1, c: 'imposto', k: 1 }], D: { d: 'x' } }]; at(JSON.stringify(o)); if (!S().bolsa || S().bolsa.length !== 1 || S().bolsa[0].L.length !== 1 || S().bolsa[0].D) say(`a memória estragada: ${JSON.stringify(S().bolsa)}`); Bo.linhas(S().villagers.get(v0));
    delete o.bolsa; at(JSON.stringify(o)); if (S().bolsa) say('um save de antes ganhou memória'); if (Bo.linhas(S().villagers.get(v0)).length) say('linhas do nada'); free(); close('b6 o save no meio', `${d.ok ? 'com a aposta na mesa' : 'sem partida (' + d.why + ')'}: a memória igual (${antes ? antes.length : 0} letras), os dois futuros iguais; a estragada e a de antes abrem limpas`); }
}

if (on('b7')) {
  at(NOITE); calm(); const p = seat(); if (!p) ok('b7', false, 'nenhuma mesa'); else { const { v, b } = p; bodyMoves = []; until(() => C.podeCorpo(v).ok, 40); const pc = C.podeCorpo(v); const d = pc.ok ? ask(w => C.desafia(w, pc.o, pc.apostas[1] || 0)) : pc; if (!d.ok) say('sem partida: ' + d.why);
    const n0 = Bo.n(v); god(() => G.Village.damageBuilding(b, 1e6, 'god')); M.viver(2); const pg = page(v); if (!pg.some(t => /^\+.*aposta nas Tabuletas, de volta/.test(t))) say(`a taverna caiu: ${pg.join(' / ')}`); free(); close('b7 a taverna que cai no meio da partida', `de ${r2(n0)} a ${r2(Bo.n(v))}: ${pg.join(' / ')}`); }
}

if (on('b8')) {
  if (!NOITE) { M.pronto('metropole'); calm(); NOITE = G.Save.serialize(); } const s = NOITE; const vive = (com, corpo) => { at(s); cego = !com; const k0 = D.onMove.slice(); if (!com) D.onMove.splice(0, D.onMove.length, ...k0.filter(f => f.name !== 'ouve')); if (corpo) { const v = [...S().villagers.values()].filter(o => adult(o) && o.home && rich(o) >= 0.5).sort((a, c) => a.id - c.id)[0]; god(() => { Po.take(v); D.move('h:' + v.home, 'f:' + G.Fac.idOfV(v), 'moedas', 0.2, { code: 'imposto' }); }); }
    for (let k = 0; k < 40; k++) M.viver(0.5); const mem = !!S().bolsa; delete S().bolsa; const o = JSON.parse(G.Save.serialize()); delete o.savedAt; delete o.at; D.onMove.splice(0, D.onMove.length, ...k0); cego = false; return [JSON.stringify(o), mem]; };
  const [a, ma] = vive(true, false); if (ma) say('um mundo sem corpo com memória do dinheiro'); const [c1, m1] = vive(true, true), [c2, m2] = vive(false, true); if (!m1 || m2) say(`a memória com e sem o ouvido: ${m1}, ${m2}`); if (c1 !== c2) { let i = 0; while (c1[i] === c2[i]) i++; say(`a memória mudou o mundo: …${c1.slice(i - 60, i + 40)} × ${c2.slice(i - 60, i + 40)}`); }
  close('b8 a memória não muda o mundo', `20 s da metrópole: sem corpo, nenhuma memória; com o corpo, o mundo igual com ela e sem ela (${c1.length} letras; o sem corpo, ${a.length})`);
}

if (on('b9')) {
  const K = Object.keys(Mo.TIPOS); const figs = new Set(K.map(c => Mo.svg(c))); if (K.length !== 6 || figs.size !== 6) say(`${K.length} povos, ${figs.size} figuras`); for (const c of K) { const s = Mo.svg(c); if (/<text|undefined|NaN/.test(s)) say(`a figura de ${c}`); if (s.length > 12000) say(`a figura de ${c} pesa ${s.length}`); if (!Mo.fig(c, 18).includes('width="18"')) say('o tamanho'); if (!/^data:image\/svg/.test(Mo.src(c))) say('o endereço'); }
  const casos = [[12.4, '12,4 dracmas'], [1, '1 dracma'], [0.35, '0,35 dracmas'], [0, '0 dracmas'], [1234.5, '1\u00a0234,5 dracmas']]; for (const [n, t] of casos) if (Mo.quanto(n, 'grego') !== t) say(`${n}: «${Mo.quanto(n, 'grego')}»`); if (Mo.sinal(-0.1) !== '\u22120,1' || Mo.sinal(0.4, 'grego') !== '+0,4 dracmas') say(`o sinal: ${Mo.sinal(-0.1)} ${Mo.sinal(0.4, 'grego')}`);
  for (const c of K) if (Mo.de(c).plural !== G.Falas.MONEY[c][1]) say(`o nome de ${c}`);
  if (!S()) M.pronto('cidade'); const f = [...S().factions.values()].find(x => x.alive !== false); const n = Mo.regras.length; const s0 = Mo.src(f.id); Mo.regra(x => (x === f ? { chave: 'reino:' + f.id, nome: 'soberano', plural: 'soberanos', cores: ['#fff', '#eee', '#ddd', '#ccc', '#bbb'] } : null)); if (Mo.quanto(2, f.id) !== '2 soberanos' || Mo.src(f.id) === s0) say('a regra do reino não trocou a moeda'); Mo.regras.length = n; if (Mo.src(f.id) !== s0) say('a regra tirada ficou');
  close('b9 a moeda de cada povo', K.map(c => Mo.quanto(12.4, c)).join('; '));
}
console.log(fails.length ? `FALHOU: ${fails.join(', ')}` : 'PASSOU'); process.exit(fails.length ? 1 : 0);
