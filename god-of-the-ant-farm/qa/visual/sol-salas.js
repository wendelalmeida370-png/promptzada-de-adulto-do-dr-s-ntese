'use strict';
// a que hora do dia o sol entra em cada sala de cada palácio: node qa/visual/sol-salas.js [vitrine|MUNDO.json] [povo,povo|-] [fn,fn]
// de cada ponto do chão e de três paredes, uma reta até o sol de cada hora do relógio: quanto da sala ele acende. Cada linha diz as três melhores horas
// (c o chão, f o fundo, l os lados) e a conta de hora em hora do dia inteiro. As horas são as do passeio (js/passeio.js SOL, D-1228): S.time × 24, 0 o amanhecer, 17,6 o pôr
const fs = require('fs'); const T = require('./tres-node.js'); const MUNDO = process.argv[2] || 'vitrine';
const { G, M } = T.load({ extra: [], qa: false }); if (MUNDO === 'vitrine') M.pronto('vitrine'); else M.abrir(JSON.parse(fs.readFileSync(MUNDO, 'utf8')));
const Pv = process.argv[3] && process.argv[3] !== '-' ? process.argv[3].split(',') : null, FN = (process.argv[4] || 'trono,banquete,gabinete,tesouro,aposento,familia,hospedes').split(',');
const S = G.S, C3 = G.Cam3D, TL = G.Space.TILE, Sa = G.Sala3D; const FR = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] };
const HORAS = []; for (let h = 0.5; h <= 16.5; h += 1) HORAS.push(h);
for (const b of S.buildings.values()) {
  if (!/^(palacio|grande_palacio|palacio_colossal)$/.test(b.type) || !b.built) continue; const povo = b.style || 'classico'; if (Pv && !Pv.includes(povo)) continue; const p = G.Space.planNow(b); if (!p) continue;
  for (const fn of FN) { const L = p.rooms.filter(m => m.fn === fn).sort((a, c) => (c.r[2] - c.r[0]) * (c.r[3] - c.r[1]) - (a.r[2] - a.r[0]) * (a.r[3] - a.r[1]) || a.id - c.id); const m = L[0]; if (!m) continue;
    const f = FR[p.side] || FR.S, ex = [f[1], -f[0]], l = p.levels.find(q => q.lv === m.lv), r = m.r, o = [b.x * TL + (r[0] + r[2]) / 2, G.Space.plinth(b).y0 + l.y, b.y * TL + (r[1] + r[3]) / 2];
    const W = Math.abs((r[2] - r[0]) * ex[0] + (r[3] - r[1]) * ex[1]) / 2, D = Math.abs((r[2] - r[0]) * f[0] + (r[3] - r[1]) * f[1]) / 2, H = Math.min(l.h, 5); const pt = (x, y, z) => [o[0] + ex[0] * x + f[0] * z, o[1] + y, o[2] + ex[1] * x + f[1] * z];
    const Q = []; const passo = Math.max(0.35, Math.sqrt(W * D) / 6); // (os pontos: o chão e três paredes, longe da frente de quem olha)
    for (let x = -W + 0.2; x < W - 0.1; x += passo) for (let z = -D + 0.2; z < D - 0.1; z += passo) Q.push([pt(x, 0.08, z), [0, 1, 0], 1, 'c']);
    const nrm = (x, z) => [ex[0] * x + f[0] * z, 0, ex[1] * x + f[1] * z];
    for (let y = 0.5; y < H - 0.3; y += passo) { for (let x = -W + 0.2; x < W - 0.1; x += passo) Q.push([pt(x, y, -D + 0.12), nrm(0, 1), 1, 'f']); for (let z = -D + 0.2; z < D - 0.1; z += passo) { Q.push([pt(-W + 0.12, y, z), nrm(1, 0), 0.7, 'l']); Q.push([pt(W - 0.12, y, z), nrm(-1, 0), 0.7, 'l']); } }
    const res = [];
    for (const h of HORAS) { const s = G.Ceu.sun(h / 24), d = [s.x, s.y, s.z]; if (s.y < 0.02) { res.push([h, 0, '']); continue; } let soma = 0, tot = 0; const onde = {};
      for (const [q, n, k, w] of Q) { tot += k; const c = n[0] * d[0] + n[1] * d[1] + n[2] * d[2]; if (c <= 0.03) continue; let ok = true;
        for (let t = 0.12; t < 70; t += t < 12 ? 0.16 : 0.7) { const X = q[0] + d[0] * t, Y = q[1] + d[1] * t, Z = q[2] + d[2] * t; if (C3.solidAll(X, Y, Z)) { ok = false; break; } }
        if (ok) { soma += k * c; onde[w] = (onde[w] || 0) + 1; } }
      res.push([h, 100 * soma / tot, Object.entries(onde).map(([a, c]) => a + c).join(' ')]); }
    const bom = [...res].sort((a, c) => c[1] - a[1]).slice(0, 3); console.log(`${povo.padEnd(9)} ${b.type.padEnd(16)} #${b.id} ${fn.padEnd(9)} ${(2 * W).toFixed(1)}x${(2 * D).toFixed(1)} lado ${p.side} | ` + bom.map(q => `${q[0]}h ${q[1].toFixed(1)} (${q[2]})`).join(' · ') + ' | ' + res.map(q => q[1].toFixed(1)).join(' '));
  } }
