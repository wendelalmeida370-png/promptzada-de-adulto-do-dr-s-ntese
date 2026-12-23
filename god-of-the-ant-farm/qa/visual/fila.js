// fila: a fila única do trabalho em fatias (js/fila3d.js, D-1417, regra 852) — em Node, um segundo, sem o jogo: só o util e a fila.
//   q1  dois milissegundos por quadro para TODOS: dez trabalhos juntos gastam o que gastaria um; um passo que não soube parar é pago pelos quadros seguintes
//   q2  a ordem: o molde antes da natureza, a natureza antes do pacote; entre iguais, o que está perto e à vista; o que o olho não vê espera; quem espera muito passa
//   q3  as portas: o mesmo nome é um trabalho só; tirar; o que quebra sai da fila e conta em G.modErr; outro mundo larga o que era do mundo e fica com o que é da página
//   q4  a promessa de quem já se cortava sozinho (o interior, 4 ms; a sala nobre, 3,5): dentro da fila recebe a mesma fatia, e juntos a maior delas, não a soma; atrás da cortina, vezes a folga
//   node qa/visual/fila.js
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'); const JS = path.join(__dirname, '..', '..', 'js');
global.window = global; const G = global.G = { modErr: {}, worldHooks: [] }; for (const f of ['fila3d.js']) vm.runInThisContext(fs.readFileSync(path.join(JS, f), 'utf8'), { filename: f });
// (a clock of the proof's own: a work says how long it takes, and the machine's load says nothing)
let T = 0; Object.defineProperty(global, 'performance', { value: { now: () => T }, configurable: true });
const Fl = G.Fila; let ruins = 0; const ok = (k, c, t) => { console.log(`${c ? 'ok    ' : 'FALHOU'} ${k} ${t}`); if (!c) ruins++; };
const errs = []; console.error = (...a) => errs.push(a.join(' '));
// a work of n steps of g milliseconds each, that stops when its slice is over
const obra = (n, g, diz) => { let k = 0; return ms => { const t0 = T; do { if (k >= n) return true; k++; T += g; if (diz) diz(ms); } while (T - t0 + g <= ms); return k >= n; }; };

{ for (let i = 0; i < 10; i++) Fl.pede('t' + i, { prio: 1, passo: obra(20, 0.5) }); let q = 0, pior = 0, soma = 0; while (Fl.espera().length && q < 1000) { const u = Fl.quadro(1, 0.016); pior = Math.max(pior, u); soma += u; q++; }
  ok('q1', q >= 50 && q <= 52 && pior <= 2.0001 && Math.abs(soma - 100) < 1e-6, `dez trabalhos de 10 ms: ${q} quadros, o pior de ${pior.toFixed(2)} ms`);
  Fl.pede('teimoso', { prio: 1, passo: obra(30, 7) }); let g = [], t0 = T; q = 0; while (Fl.espera().length && q < 200) { g.push(Fl.quadro(1, 0.016)); q++; } const media = (T - t0) / q; ok('q1', media <= 2.4 && Math.max(...g) <= 7.0001, `um passo que não sabe parar (7 ms): ${media.toFixed(2)} ms por quadro na média, em ${q}`); Fl.limpa(true); }

{ const V = []; const um = n => () => { V.push(n); T += 0.6; return true; }; const cam = { position: { x: 0, y: 0, z: 0 }, fov: 60, aspect: 16 / 9, matrixWorld: { elements: [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1] } }; // (looking along −z)
  G.Realm = { camera: () => cam, vista: (x0, y0, z0) => z0 > -45 }; // (nothing beyond 45 m shown by the room's openings)
  Fl.pede('pacote', { prio: 'pacote', perto: 0, passo: um('pacote') }); Fl.pede('natureza', { prio: 'natureza', perto: [0, 0, -9], passo: um('natureza') }); Fl.pede('molde longe', { prio: 'molde', perto: [0, 0, -30], passo: um('molde longe') }); Fl.pede('molde atrás', { prio: 'molde', perto: [0, 0, 12], passo: um('molde atrás') });
  Fl.pede('molde perto', { prio: 'molde', perto: () => [1, 0, -4], passo: um('molde perto') }); Fl.pede('molde escondido', { prio: 'molde', perto: [0, 0, -50], passo: um('molde escondido') }); let q = 0; while (Fl.espera().length && q++ < 20) Fl.quadro(1, 0.016);
  const quer = ['molde perto', 'molde longe', 'molde atrás', 'molde escondido', 'natureza', 'pacote']; ok('q2', V.join() === quer.join(), V.join(' · '));
  V.length = 0; let n = 0; Fl.pede('longe', { prio: 'molde', perto: 80, passo: um('longe') }); for (; n < 6000 && !V.length; n++) { Fl.pede('perto' + n, { prio: 'molde', perto: 3, passo: () => { T += 2; return true; } }); Fl.quadro(1, 0.016); } ok('q2', V.length === 1 && n * 0.016 < 60, `o longe, com um perto novo a cada quadro, espera ${(n * 0.016).toFixed(0)} s e passa`); Fl.limpa(true); G.Realm = null; }

{ let a = 0, b = 0; Fl.pede('x', { passo: () => { a++; return true; } }); Fl.pede('x', { passo: () => { b++; return true; } }); Fl.pede('y', { passo: () => { a++; return true; } }); Fl.tira('y'); Fl.quadro(1); ok('q3', a === 0 && b === 1 && !Fl.tem('x') && Fl.pede('z', {}) === false, 'o mesmo nome é um só, o último pedido; o tirado não anda; sem passo não entra');
  Fl.pede('ruim:7', { passo: () => { throw new Error('quebrou'); } }); let depois = 0; Fl.pede('bom', { passo: () => { depois++; return true; } }); Fl.quadro(1); Fl.quadro(1); ok('q3', G.modErr['Fila ruim'] === 1 && errs.length === 1 && depois === 1 && !Fl.tem('ruim:7'), `o que quebra sai, conta uma vez (${JSON.stringify(G.modErr)}) e não segura os outros`);
  Fl.pede('do mundo', { passo: () => false }); Fl.pede('da página', { pagina: true, passo: () => false }); for (const h of G.worldHooks) h(); ok('q3', Fl.espera().join() === 'da página', 'outro mundo larga o que era do mundo'); Fl.limpa(true); }

{ const F = []; const c = (nome, ms, fatia) => Fl.pede(nome, { prio: 0, ms, passo: obra(40, 0.25, m => fatia.push(m)) }); const f1 = []; c('interior:1', 4, f1); let u = Fl.quadro(1, 0.016); F.push(u); const so = u; const f2 = [], f3 = []; c('sala:2', 3.5, f2); Fl.pede('molde', { prio: 0, passo: obra(40, 0.25, m => f3.push(m)) }); u = Fl.quadro(1, 0.016); Fl.limpa(true);
  const f4 = []; c('interior:3', 4, f4); const cortina = Fl.quadro(8, 0.016); ok('q4', Math.abs(so - 4) < 0.26 && u <= 4.26 && f1[0] >= 3.99 && cortina > 9.9, `sozinho ${so.toFixed(2)} ms; com mais dois ${u.toFixed(2)}, não 9,5; atrás da cortina ${cortina.toFixed(1)} (acabou)`); }
console.log(ruins ? `FALHOU | fila | ${ruins}` : 'PASSOU | fila'); process.exit(ruins ? 1 : 0);
