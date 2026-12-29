// olho-soleira: o olho da porta (os interiores 3, a onda B, a frente B4 — D-1538; planos/interiores-3-onda-b.md §2.1), em Node, com o corpo, a planta e o olho
// do próprio jogo quadro a quadro (o arreio do qa/olho-dentro.js), nas moradias de pé de um mundo pronto:
//   s1 quem para no vão, voltado para dentro, tem o olho no ombro: a 0,95 m das costas, a 0,60 m para o lado largo (menos, com uma parede ali), a 1,50 m
//      do chão, na lente do jogo, em meio segundo — sem salto num quadro, e com o verificador do olho (QA.eye) limpo
//   s2 é o olho que julga as casas: numa casa composta (plan.quadro), o ponto é o do qa/casa-olho.js, a menos de 5 cm
//   s3 nunca gira: o rumo e a inclinação do jogador são, no fim, os mesmos, bit a bit; o olhar segue-os
//   s4 devolve-se: andando, girando o olho, mirando — e não volta enquanto o corpo não sair do vão; saiu e voltou, vem outra vez
//   s5 e só ali: nem a passar sem parar, nem de costas para a sala, nem fora do vão, nem num prédio que não é casa
//   s6 e a quem parou um passo antes da porta: aberta, o olho vem e a parede diante dele cede; fechada, nunca
//   [ONLY=s1,s3] [TODAS=1] node qa/olho-soleira.js [mundo]          (padrão: «cidade»; ≈ 1 min)
'use strict';
const path = require('path'), M = require(path.join(__dirname, 'nodemundo.js'));
const G = M.load({ qa: true, extra: ['js/space.js', 'js/people3d.js', 'js/possess.js', 'js/interact.js', 'js/avatar.js', 'js/cam3d.js', 'js/input3d.js', 'js/incui.js', 'js/modes.js', 'qa/visual/corpo-qa.js'] });
const fails = [], ok = (n, c, i) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | olho-soleira ${n} | ${i}`); if (!c) fails.push(n); }, ONLY = (process.env.ONLY || '').split(',').filter(Boolean), want = k => !ONLY.length || ONLY.includes(k);
M.pronto(process.argv[2] || 'cidade'); const S = G.S, TL = G.Space.TILE, Av = G.Avatar, C3 = G.Cam3D, IN = Av.input, Sp = G.Space, In = G.Interiors, DT = 1 / 60, N0 = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }, r2 = x => Math.round(x * 100) / 100;
const CAM = { position: { set() { } }, lookAt() { }, updateProjectionMatrix() { }, fov: 58, near: 0.1, far: 1000, aspect: 16 / 9 }; let olhos = null; try { olhos = require(path.join(__dirname, 'casa-olho.js'))(G); } catch (e) { olhos = null; }
const para = () => { IN.mx = 0; IN.mz = 0; IN.run = IN.walk = IN.jump = IN.dodge = IN.crouch = false; };
let sujo = [], salto = 0, antes = null; // (what the eye's checker says while it is watched, and the longest way of the eye in a frame)
function quadro(n, o) { for (let k = 0; k < (n || 1); k++) { IN.camYaw = C3.yaw; IN.lock = C3.locked(); IN.aim = C3.aiming(); G.debug.step(DT * Sp.TIME); Av.frame(DT); const p = Av.pos(); if (!p) return; C3.update(DT, Object.assign({ h: 1.75 }, p), CAM);
  if (o) { for (const q of QA.eye()) sujo.push(`${o}: ${q}`); const e = C3.last.pos; if (antes) salto = Math.max(salto, Math.hypot(e[0] - antes[0], e[1] - antes[1], e[2] - antes[2])); antes = e.slice(); } } }
const QA = G.QA || globalThis.QA, LAR = { hut: 1, house: 1, sobrado: 1, insula: 1, barraco: 1 };
const gente = b => [...S.villagers.values()].filter(o => o.age >= 20 && o.age < 50 && !o.inside && !o.aboard && !(o.lost && o.lost.leg) && !(o.sick > 0) && G.Possess.can(o).ok).sort((a, c) => G.dist(a.x, a.y, b.x, b.y) - G.dist(c.x, c.y, b.x, b.y) || a.id - c.id)[0];
const solta = () => { if (G.Possess.body()) G.Possess.release('deus'); Av.detach(); };
// (a body put a step out of the street door, its doors opened by the hands, facing in with the eye behind it; anda(k): walked along the door's axis to k metres out — negative, in)
function naPorta(b) {
  const p = Sp.planNow(b); if (!p || !p.ok || !p.entrance) return null; const e = p.entrance, n = N0[p.side || 'S'], v = gente(b); if (!v) return null;
  const at = k => [b.x * TL + e.x + n[0] * k, b.y * TL + e.z + n[1] * k]; const F = at(1.5); if (!G.W.walkableXY(F[0] / TL, F[1] / TL)) return null;
  G.Vg.endTask(v); v.path = null; v.hp = 100; v.sleeping = false; v.hunger = 10; v.energy = 90; v.carry = null; v.downT = 0; v.x = F[0] / TL; v.y = F[1] / TL; const yaw = Math.atan2(-n[1], -n[0]);
  if (!G.Possess.take(v).ok) return null; Av.attach(v, yaw); para(); C3.attach(Av.pos(), yaw); C3.unlock(); C3.aim(false); C3.vista(false); C3.pitch = 0.1; for (const d of p.doors) G.Possess.apply(w => { In.useDoor(b, d.id, 'destrancar', w); return In.useDoor(b, d.id, 'abrir', w); }); quadro(10);
  const st = Av.state(), fora = () => (st.X - b.x * TL - e.x) * n[0] + (st.Z - b.y * TL - e.z) * n[1];
  const anda = (k, o) => { for (let j = 0; j < 400; j++) { const T = at(k), dx = T[0] - st.X, dz = T[1] - st.Z; if (Math.hypot(dx, dz) < 0.06) break; const a = Math.atan2(dz, dx) - C3.yaw; IN.mz = Math.cos(a); IN.mx = Math.sin(a); IN.walk = Math.hypot(dx, dz) < 0.8; quadro(1, o); } para(); return Math.abs(fora() - k) < 0.2; };
  return { b, p, e, n, v, yaw, st, fora, anda, at };
}
const casas = () => { const L = [...S.buildings.values()].filter(b => b.built && LAR[b.type] && In.has(b)).sort((a, c) => a.id - c.id), out = [], n = {}; for (const b of L) { const k = b.type + '/' + b.style; n[k] = (n[k] || 0) + 1; if (n[k] <= (process.env.TODAS ? 99 : 2)) out.push(b); } return out; };

const vistas = [], maus = [], s2 = [], s3 = []; let n2 = 0; const pior = { t: 0, l: 0, a: 0, j: 0, q: 0 };
if (want('s1') || want('s2') || want('s3')) for (const b of casas()) { const c = naPorta(b); if (!c) { solta(); continue; } const tag = `${b.type}#${b.id}(${b.style})`; if (!c.anda(0)) { solta(); continue; } sujo = []; salto = 0; antes = null;
  const y0 = C3.yaw, p0 = C3.pitch; let q = 0; for (; q < 90; q++) { quadro(1, 'a chegar'); const s = C3.soleira(); if (s && s.k >= 1) break; } quadro(20, 'na porta'); const s = C3.soleira(), l = C3.last; if (!s || s.k < 1) { maus.push(`${tag}: o olho não veio (${JSON.stringify(s && r2(s.k))}, a ${r2(c.fora())} m do vão)`); solta(); continue; }
  const E = l.pos, tras = (E[0] - c.st.X) * c.n[0] + (E[2] - c.st.Z) * c.n[1], lado = (E[0] - c.st.X) * c.n[1] - (E[2] - c.st.Z) * c.n[0], piso = Sp.plinth(b).y0 + (c.p.levels.find(z => z.lv === (c.p.walls[c.p.doors[c.e.door].wall].lv || 0)) || { y: 0 }).y, alto = E[1] - Math.max(piso, c.st.Y || piso); vistas.push(tag);
  if (Math.abs(tras - 0.95) > 0.04 || Math.abs(lado) > 0.63 || Math.abs(lado) < 0.12 || Math.sign(lado) !== s.lado || Math.abs(alto - 1.5) > 0.06 || Math.abs(l.fov - C3.OPT.fov) > 1.5) maus.push(`${tag}: ${r2(tras)} m atrás, ${r2(lado)} ao lado, ${r2(alto)} de alto, lente ${r2(l.fov)}`); if (sujo.length) maus.push(`${tag}: ${sujo[0]}`); if (salto > 0.5) maus.push(`${tag}: salto de ${r2(salto)} m num quadro`); pior.j = Math.max(pior.j, salto); pior.q = Math.max(pior.q, q);
  if (Math.abs(lado) < 0.55) pior.l++;
  if (c.p.quadro && olhos) { const J = olhos.olho(c.p, 'livro').E, X = [b.x * TL + J[0], b.y * TL + J[2]], dx = E[0] - X[0] - (c.st.X - c.at(0)[0]), dz = E[2] - X[1] - (c.st.Z - c.at(0)[1]); n2++; if (Math.hypot(dx, dz) > 0.05 && Math.abs(lado) > 0.55) s2.push(`${tag}: a ${r2(Math.hypot(dx, dz))} m do olho que julga`); }
  { const f = [l.at[0] - E[0], l.at[1] - E[1], l.at[2] - E[2]], h = Math.atan2(f[2], f[0]); let d = h - C3.yaw; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; if (C3.yaw !== y0 || C3.pitch !== p0) s3.push(`${tag}: o rumo ou a inclinação mudou`); if (Math.abs(d) > 0.12) s3.push(`${tag}: olha ${r2(d)} rad para o lado do rumo do jogador`); }
  solta(); }
if (want('s1')) ok('s1 quem para no vão tem o olho no ombro', vistas.length >= 6 && !maus.length, `${vistas.length} casas (${[...new Set(vistas.map(v => v.replace(/#\d+/, '')))].join(', ')}); chega em até ${pior.q + 1} quadros, o maior passo do olho ${r2(pior.j)} m; ${pior.l} com menos de 0,55 m ao lado${maus.length ? '; ' + maus.length + ': ' + maus.slice(0, 5).join('; ') : ''}`);
if (want('s2')) ok('s2 é o olho que julga as casas', !s2.length && !!olhos, `${n2} casas compostas${s2.length ? '; ' + s2.slice(0, 5).join('; ') : ''}`);
if (want('s3')) ok('s3 nunca gira', !s3.length, s3.length ? s3.slice(0, 5).join('; ') : 'o rumo e a inclinação iguais bit a bit');
if (want('s4')) { const m = []; let n = 0; for (const b of casas().slice(0, 8)) { const c = naPorta(b); if (!c) { solta(); continue; } const tag = `${b.type}#${b.id}`, vem = () => { quadro(60); const s = C3.soleira(); return !!s && s.k >= 1; }, foi = () => { const s = C3.soleira(); return !s; }; if (!c.anda(0) || !vem()) { solta(); continue; } n++;
    C3.look(40, 0); quadro(30); if (!foi()) m.push(tag + ': girou-se o olho, e ele ficou'); quadro(60); if (!foi()) m.push(tag + ': voltou, com o corpo ainda no vão'); C3.yaw = c.yaw; c.anda(1.3); quadro(5); c.anda(0); if (!vem()) m.push(tag + ': saiu do vão e voltou, e o olho não veio');
    C3.aim(true); quadro(30); if (!foi()) m.push(tag + ': mirou, e o olho ficou'); C3.aim(false); c.anda(1.3); c.anda(0); vem(); c.anda(-0.95); quadro(25); if (!foi()) m.push(tag + ': entrou, e o olho ficou na porta'); solta(); }
  ok('s4 devolve-se', n >= 4 && !m.length, `${n} casas${m.length ? '; ' + m.slice(0, 5).join('; ') : ''}`); }
if (want('s5')) { const m = []; let n = 0, o = 0; const nunca = () => !C3.soleira(); for (const b of casas().slice(0, 6)) { const c = naPorta(b); if (!c) { solta(); continue; } const tag = `${b.type}#${b.id}`; n++; let veio = 0; const passo = k => { for (let j = 0; j < 200 && c.fora() > k; j++) { const T = c.at(k - 0.4), a = Math.atan2(T[1] - c.st.Z, T[0] - c.st.X) - C3.yaw; IN.mz = Math.cos(a); IN.mx = Math.sin(a); quadro(1); const s = C3.soleira(); if (s && s.k > 0.35) veio++; } para(); };
    quadro(60); if (!nunca()) m.push(tag + ': veio com o corpo a metro e meio da porta'); passo(-0.6); if (veio) m.push(tag + ': veio a quem passou sem parar'); solta();
    const c2 = naPorta(b); if (c2 && c2.anda(0)) { C3.yaw = c2.yaw + Math.PI; IN.mz = 0; quadro(60); if (!nunca()) m.push(tag + ': veio com o olhar para a rua'); } solta(); }
  for (const b of [...S.buildings.values()].filter(b => b.built && { taverna: 1, workshop: 1, temple: 1, storehouse: 1 }[b.type] && In.has(b)).slice(0, 5)) { const c = naPorta(b); if (!c) { solta(); continue; } o++; if (c.anda(0)) { quadro(60); if (!nunca()) m.push(`${b.type}#${b.id}: veio num prédio que não é casa`); } solta(); }
  ok('s5 e só ali', n >= 4 && !m.length, `${n} casas, ${o} outros prédios${m.length ? '; ' + m.slice(0, 5).join('; ') : ''}`); }
if (want('s6')) { const m = []; let n = 0; for (const b of casas().slice(0, 9)) { const c = naPorta(b); if (!c) { solta(); continue; } const tag = `${b.type}#${b.id}(${b.style})`; if (!c.anda(0.36) || Av.indoors()) { solta(); continue; } n++; sujo = []; salto = 0; antes = null; quadro(60, 'diante da porta'); const s = C3.soleira(); if (!s || s.k < 1) m.push(`${tag}: a porta aberta, e o olho não veio`); else { const X0 = b.x * TL + c.e.x, Z0 = b.y * TL + c.e.z, E = C3.last.pos, f = [-c.n[0], -c.n[1]], d = (X0 - E[0]) * f[0] + (Z0 - E[2]) * f[1]; if (!C3.inCut(E[0] + f[0] * d, E[1] - 0.1, E[2] + f[1] * d)) m.push(`${tag}: a parede da rua inteira diante do olho`); } if (sujo.length) m.push(`${tag}: ${sujo[0]}`); if (salto > 0.5) m.push(`${tag}: salto de ${r2(salto)} m`);
    c.anda(1.4); G.Possess.apply(w => In.useDoor(b, c.e.door, 'fechar', w)); quadro(20); const ds = In.doorState(b, c.p.doors[c.e.door].id); if (ds && ds.state !== 'aberta') { c.anda(0.4); quadro(50); if (C3.soleira()) m.push(`${tag}: a porta ${ds.state}, e o olho veio`); } solta(); }
  ok('s6 um passo antes da porta', n >= 4 && !m.length, `${n} casas${m.length ? '; ' + m.length + ': ' + m.slice(0, 5).join('; ') : ''}`); }
console.log(fails.length ? `FALHOU: ${fails.length} (${fails.join(', ')})` : 'TUDO PASSOU'); process.exit(fails.length ? 1 : 0);
