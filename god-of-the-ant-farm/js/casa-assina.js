'use strict';
// ============================================================
//  casa-assina: o que uma família assina na sua casa (a onda B dos
//  interiores 3, a frente B5: planos/interiores-3-onda-b.md §2, §3.2,
//  §5.2; D-1544, D-1545).
//
//  1. A peça do seu povo, na matéria da arte nobre — o larário pintado
//     do romano, a lareira redonda e as taças negras do grego, a
//     cama-altar de Bes e o nicho dos bustos, as três pedras e o altar
//     das miniaturas, os dois postes entalhados, a parede e a cama
//     brancas das primeiras cidades: peças POBRES (cal, barro, madeira,
//     fuligem, cor de terra), pela mão dos palácios. São as receitas
//     `casa` do G.Sala3D (D-1541), no grupo do pacote que vem sozinho
//     (js/nobre-<povo>-casa.js, D-1540); até ele chegar, e na qualidade
//     leve, fica o modelo da oficina. O que nelas é da família vem do
//     mundo: a idade do Gênio é a de quem manda na casa; um busto por
//     morto da família; uma miniatura por quem nasceu ali, com a
//     ferramenta de quem a fez; uma taça por pessoa, virada para a
//     parede a de quem está fora e volta.
//  2. As mãos na parede branca (as primeiras cidades): cada um deixou a
//     sua, na altura dele, no ano em que chegou — e outra, já crescido.
//     A tinta é a da família; as velhas desbotam, e a de quem se foi
//     fica onde estava (G.Lar.palmas). Numa casa alugada, nada.
//  3. Os riscos das crianças na madeira da porta, por dentro (no norte,
//     no poste): uma coluna por filho, seis no máximo, um traço por ano
//     até os catorze, na altura média da idade; os de quem saiu ficam.
//
//  As mãos e os riscos são pintados aqui, por programa, do que a casa
//  guarda (G.Lar.riscos, G.Lar.familias, G.Lar.nasceu) e da idade: nada
//  do genoma nem da feição de ninguém (regra 981). São tinta sobre a
//  parede: escurecem o que está por baixo, com a luz que ali houver.
//
//  Portas (só leem; nada aqui escreve no mundo nem sorteia: a escolha é
//  da história da casa, e só no empate do id dela):
//    As.alto(idade)     a altura média de uma idade, em metros;
//    As.maos(b)         [{ id, x, y, t, gira, esq, cor, k }] — onde está
//                       cada mão (metros do canto de baixo da faixa de
//                       As.FAIXA), o tamanho, o quanto resta dela (0 a 1);
//    As.colunas(b, fam, rua)  [{ id, saiu, ate, alturas: [metros] }] —
//                       as colunas, da mais velha à mais nova (fam: só
//                       os desta família e os de quem saiu dela; rua: e
//                       os de quem já não é de família nenhuma da casa);
//    As.mortos(b)       os mortos da família que mora ali [ids], do mais
//                       recente ao mais antigo, cinco no máximo;
//    As.nascidos(b)     [{ id, ofício }] quem nasceu na casa, sete;
//    As.dono(b)         { id, ofício } de quem a levantou, ou a tem;
//    As.mestre(b)       a idade de quem manda na casa, ou 0;
//    As.fora(v)         está fora e volta (no mar, na guerra, preso);
//    As.forma(b, n, k)  a forma, entre n, que a história da casa escolhe;
//    As.pinta(L, q)     o desenho (um canvas) das mãos ou dos riscos;
//    As.malhas(o)       [{ m, … }] as folhas pintadas de um dentro aberto
//                       (desenha-as o js/dentro3d.js);
//    As.sig(b, p)       a assinatura delas: muda, desenha-se de novo.
// ============================================================
(function (G) {
  const As = G.CasaAssina = {}; const NADA = Object.freeze([]); const TAU = Math.PI * 2; const clamp = G.clamp;
  const dado = (n, k) => G.hash(Math.imul((n | 0) + 11, 6151) + k * 1013); // (a number of [0, 1) that is this thing's: never a chance)
  const ano = () => (G.Lar && G.Lar.ano ? G.Lar.ano(G.S.day) : 0);

  // ------------------------------ what the house knows ------------------------------
  // (the mean height of an age: nobody's own — a mark on a door says «so tall at seven», never whose child is short)
  const ALTO = [0.52, 0.76, 0.87, 0.96, 1.03, 1.10, 1.16, 1.22, 1.28, 1.33, 1.38, 1.43, 1.49, 1.55, 1.60, 1.63, 1.65, 1.66, 1.67];
  As.alto = a => { a = clamp(a, 0, 18); const i = Math.floor(a), j = Math.min(18, i + 1); return ALTO[i] + (ALTO[j] - ALTO[i]) * (a - i); };
  // (whoever raised the house, or came to it, chose the painter and the carver: a family has one hand; one nobody has lived in yet, by its own id)
  const raiz = b => { const n = G.Lar && G.Lar.nasceu ? G.Lar.nasceu(b) : null; return (n && n.quem) || b.id; };
  As.forma = (b, n, k) => Math.min(n - 1, Math.floor(dado(raiz(b), 40 + (k | 0)) * n));
  const familias = b => (G.Lar && G.Lar.familias ? G.Lar.familias(b) : NADA), pessoa = id => (G.person ? G.person(id) : G.S.villagers.get(id));
  As.mestre = b => { const f = familias(b)[0], v = f && G.S.villagers.get(f.id); return v ? v.age : 0; };
  const LONGE = new Set(['mar', 'guerra', 'preso', 'caverna']); As.fora = v => { const q = v && G.Lar && G.Lar.why ? G.Lar.why(v) : null; return !!q && !q.home && LONGE.has(q.code); };
  // the dead of who lives there: a father, a mother, a couple's other half, a child (the busts of the niche)
  As.mortos = function (b) {
    const S = G.S, q = new Map(); if (!b || !S || !S.dead) return NADA; const poe = id => { const d = id && S.dead.get(id); if (d) q.set(id, d.died || 0); };
    for (const f of familias(b)) for (const id of f.gente) { const v = S.villagers.get(id); if (!v) continue; poe(v.father); poe(v.mother); poe(v.widow); for (const c of v.kids || NADA) poe(c); }
    return [...q].sort((a, z) => z[1] - a[1] || z[0] - a[0]).slice(0, 5).map(a => a[0]);
  };
  // who was born under this roof (G.Lar.nascidos), the seven first — and what the one who raised it lived by, whose tool its little one carries
  As.nascidos = b => (G.Lar && G.Lar.nascidos && b ? G.Lar.nascidos(b) : NADA).slice(0, 7).map(([id]) => { const v = pessoa(id), p = v && (pessoa(v.father) || pessoa(v.mother)); return { id, oficio: (p && p.role) || '' }; });
  // (whoever raised the house, or has it: the tool on an altar where no child was born yet — an altar never stands empty, as a niche without its dead has its flower)
  As.dono = b => { const id = raiz(b), v = pessoa(id) || pessoa((familias(b)[0] || { id: 0 }).id); return { id, oficio: (v && v.role) || '' }; };

  // ------------------------------ the hands on the white wall ------------------------------
  As.FAIXA = { w: 1.5, h: 1.3, y: 0.6 }; // (the bare strip of the wall between its two little pilasters: metres, y the floor's)
  const palma = a => 0.080 + 0.0078 * clamp(a, 0, 15) - 0.00018 * a * a * (a < 15 ? 1 : 0); // (a hand's length by the age)
  As.CABEM = 22; // (as many as are seen: the older ones are under the new)
  As.maos = function (b) {
    const L = G.Lar; if (!b || !L || !L.palmas || !G.S) return NADA; const hoje = ano(), R = L.palmas(b), q = [];
    for (const k of Object.keys(R)) { const id = +k, che = L.ano(R[k][0]), nas = L.ano(R[k][2]), ate = R[k][1] ? L.ano(R[k][1]) : hoje, a = Math.max(che, nas + 1), g = nas + 15; if (a > ate) continue; q.push([id, a, clamp(a - nas, 1, 99), 0, R[k][3]]); if (g > a && ate >= g) q.push([id, g, 15, 1, R[k][3]]); }
    q.sort((x, y) => x[1] - y[1] || x[0] - y[0] || x[3] - y[3]); const W = As.FAIXA, out = [], cor0 = dado(raiz(b), 3) < 0.6 ? 0 : 1;
    // (each beside the ones pressed before it that are still seen with it, never over one: tried across the wall from where its own number says, a little up and down. Nothing that comes after moves it, nor any that goes: L-2959i)
    for (const [id, a, idade, g, c] of q) {
      const t = palma(idade), y0 = clamp(As.alto(idade) * 0.95 - W.y, t * 0.62, W.h - t * 0.62), antes = out.slice(1 - As.CABEM); let foi = null;
      for (let k = 0; k < 40 && !foi; k++) { const x = t * 0.6 + (W.w - t * 1.2) * ((dado(id, 7 + g) + k * 0.6180339887) % 1), y = clamp(y0 + (dado(id, 60 + k + g * 30) - 0.5) * (0.06 + k * 0.012), t * 0.6, W.h - t * 0.6); if (antes.every(o => Math.hypot((o.x - x) * 1.12, o.y - y) > (o.t + t) * 0.56)) foi = [x, y]; }
      if (!foi) continue;
      out.push({ id, x: foi[0], y: foi[1], t, gira: (dado(id, 21 + g) - 0.5) * 0.7, esq: dado(id, 22 + g) < 0.4 ? 1 : 0, cor: (cor0 + c) % 2, k: clamp(1 - (hoje - a) / 42, 0.24, 1), g });
    }
    return out.slice(-As.CABEM);
  };

  // ------------------------------ the marks of the children on the door post ------------------------------
  As.COLUNAS = 6; As.ATE = 14;
  // the charms of a Roman house (the bulla: a round purse of leather a child wears till it is grown — never of gold here): one for every child who grew up in it, hung by the altar the day it put on a grown one's
  // clothes, whoever left or died since. From what the house remembers of its children (G.Lar.riscos), the oldest first; none of who came grown, and none in a house let (L-2959t)
  As.CRESCE = 16; As.BULAS = 4;
  As.bulas = function (b) {
    const L = G.Lar; if (!b || b.aluga || !L || !L.riscos) return NADA; const R = L.riscos(b), hoje = ano();
    return Object.keys(R).filter(k => { const [veio, saiu, nas] = R[k]; return veio - nas < As.CRESCE && (saiu || hoje) - nas >= As.CRESCE; }).map(Number).sort((x, y) => R[x][2] - R[y][2] || x - y).slice(0, As.BULAS);
  };
  // (on a family's own door, its children and the ones who went from it — of a father, a mother, a brother or a sister of it —; who is of no family of the house any more, on the first door alone. A child who had
  // left was marked on every door of the building, the neighbours' too: L-2959j. In a house let, none: D-1545)
  As.colunas = function (b, fam, rua) {
    const L = G.Lar; if (!b || b.aluga || !L || !L.riscos) return NADA; const R = L.riscos(b), hoje = ano(), F = fam ? familias(b) : NADA, out = [];
    const de = id => { const v = pessoa(id); if (!v) return null; const irmao = o => !!o && ((!!v.mother && o.mother === v.mother) || (!!v.father && o.father === v.father)); for (const teste of [o => o.id === v.mother || o.id === v.father, irmao]) for (const f of F) if (f.gente.some(q => teste(pessoa(q) || { id: q }))) return f; return null; };
    for (const k of Object.keys(R)) { const id = +k, [che, foi, nas] = R[k]; if (fam && !fam.includes(id)) { if (!foi) continue; const f = de(id); if (f ? !f.gente.some(q => fam.includes(q)) : !rua) continue; }
      const a0 = Math.max(1, che - nas), a1 = Math.min(As.ATE, (foi || hoje) - nas); if (a1 < a0) continue; const alturas = []; for (let a = a0; a <= a1; a++) alturas.push(As.alto(a)); out.push({ id, nas, saiu: foi ? 1 : 0, ate: a1, alturas }); }
    out.sort((x, y) => x.nas - y.nas || x.id - y.id); return out.slice(-As.COLUNAS);
  };

  // ------------------------------ the painting of them ------------------------------
  // (a paint takes from the wall behind it what light it holds back: the sheet is white where there is none, and is multiplied over the wall)
  const TINTA = [[150, 44, 26], [44, 36, 33]]; // (madder of the hills, soot of the hearth)
  const folha = (w, h) => { const d = typeof document !== 'undefined' ? document : null; if (!d || !d.createElement) return null; const c = d.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext && c.getContext('2d'); return g ? [c, g] : null; };
  // one hand, t long, pressed: the palm in two mounds, the four fingers and the thumb, each of its own pad; dry in its hollows, a drop more at an edge
  function umaMao(g, P, o) {
    const t = o.t * P, r = k => dado(o.id * 3 + o.g, 100 + k), [R, V, B] = TINTA[o.cor]; const f = folha(Math.ceil(t * 1.9), Math.ceil(t * 1.9)); if (!f) return; const [c, m] = f, s = c.width; m.translate(s / 2, s / 2); m.rotate(o.gira); if (o.esq) m.scale(-1, 1); m.fillStyle = m.strokeStyle = `rgb(${R},${V},${B})`; m.lineCap = 'round';
    const gota = (x, y, a, b, q) => { m.save(); m.translate(x * t, y * t); m.rotate(q || 0); m.beginPath(); m.ellipse(0, 0, a * t, b * t, 0, 0, TAU); m.fill(); m.restore(); }, dedo = (x0, y0, x1, y1, w0, w1) => { for (let i = 0; i <= 9; i++) { const u = i / 9; gota(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, w0 + (w1 - w0) * u - 0.008 * Math.sin(u * TAU * 1.5) ** 2, (w0 + (w1 - w0) * u) * 0.95); } };
    gota(-0.075, 0.27, 0.120, 0.165, 0.25); gota(0.090, 0.27, 0.112, 0.150, -0.2); gota(0.005, 0.135, 0.195, 0.090, -0.05); gota(0, 0.36, 0.13, 0.085);
    dedo(-0.150, 0.080, -0.205, -0.230, 0.047, 0.036); dedo(-0.052, 0.050, -0.072, -0.330, 0.049, 0.038); dedo(0.052, 0.058, 0.066, -0.290, 0.047, 0.037); dedo(0.148, 0.100, 0.198, -0.140, 0.040, 0.031); dedo(-0.150, 0.250, -0.330, 0.045, 0.055, 0.042);
    // (pressed: the hollow of the palm and the joints took less, and the wall's own grain everywhere)
    m.globalCompositeOperation = 'destination-out'; m.fillStyle = '#000'; const vazio = (x, y, a, b, q, al) => { m.globalAlpha = al; gota(x, y, a, b, q); }; vazio(0.030, 0.232, 0.060, 0.085, 0.3, 0.42); vazio(0.022, 0.222, 0.034, 0.055, 0.3, 0.40); for (const [x, y] of [[-0.170, -0.060], [-0.062, -0.095], [0.058, -0.075], [0.172, 0.010], [-0.225, 0.160]]) vazio(x, y, 0.045, 0.010, 0, 0.38);
    for (let i = 0; i < 150; i++) { m.globalAlpha = 0.25 + 0.5 * r(300 + i); const x = (r(i) - 0.5) * 0.9, y = (r(500 + i) - 0.45) * 1.0, k = 0.004 + 0.011 * r(800 + i) ** 2; gota(x, y, k, k * (0.6 + r(900 + i)), i); }
    m.globalCompositeOperation = 'source-over'; m.globalAlpha = 1; g.save(); g.globalAlpha = o.k * 0.94; g.drawImage(c, o.x * P - s / 2, (As.FAIXA.h - o.y) * P - s / 2); g.restore();
  }
  // the net of lozenges a grandmother painted at the foot of it, between two lines, worn through: under every hand
  function rede(g, P, q) {
    if (!q.rede) return; const k = 0.045, Y = y => (q.h - y) * P; g.save(); g.lineJoin = 'round'; g.strokeStyle = 'rgb(150,56,36)';
    for (let i = 0; i < 14; i++) for (let j = 0; j < 2; j++) { const x = q.w / 2 + (i - 6.5) * 0.09, y = 0.055 + j * 1.8 * k, e = i * 2 + j; g.globalAlpha = 0.20 + 0.30 * dado(q.id, 700 + e); g.lineWidth = (0.0085 + 0.004 * dado(q.id, 740 + e)) * P; g.beginPath(); g.moveTo(x * P, Y(y)); g.lineTo((x + k) * P, Y(y + k * 0.9)); g.lineTo(x * P, Y(y + 1.8 * k)); g.lineTo((x - k) * P, Y(y + k * 0.9)); g.closePath(); g.stroke(); }
    for (const [y, w] of [[0.035, 0.010], [0.238, 0.008]]) for (let i = 0; i < 26; i++) { const a = q.w / 2 - 0.68 + 1.36 * i / 26, y1 = y + 0.004 * Math.sin(i * 0.9 + y * 40); g.globalAlpha = 0.18 + 0.42 * dado(q.id, 780 + i); g.lineWidth = w * P; g.beginPath(); g.moveTo(a * P, Y(y1)); g.lineTo((a + 1.36 / 26) * P, Y(y + 0.004 * Math.sin((i + 1) * 0.9 + y * 40))); g.stroke(); }
    g.restore();
  }
  // L: As.maos | As.colunas; q: { w, h (metres), y (its foot over the floor), ppm, povo, modo: 'maos' | 'riscos' } → the canvas, or null
  As.pinta = function (L, q) {
    const P = q.ppm, f = folha(Math.max(8, Math.round(q.w * P)), Math.max(8, Math.round(q.h * P))); if (!f) return null; const [c, g] = f; g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height);
    if (q.modo === 'maos') { rede(g, P, q); for (const o of L) umaMao(g, P, o); return c; }
    // (a column a child, a stroke a year: a knife's cut in the north's wood and the stone towns', a stroke of the scribe's red on the Nile, a finger of paint by the lake and in the first cities)
    const n = Math.max(L.length, 3), lw = c.width / n, dedo = q.povo === 'asteca' || q.povo === 'classico', cor = q.povo === 'egipcio' ? '#a5452c' : q.povo === 'classico' ? '#96301e' : q.povo === 'asteca' ? '#3a2a24' : '#57402e';
    L.forEach((o, i) => { const x0 = lw * (i + 0.5 + (n - L.length) / 2), larg = lw * (0.58 + 0.14 * dado(o.id, 5)), incl = (dado(o.id, 6) - 0.5) * 0.18; g.globalAlpha = o.saiu ? 0.62 : 0.95; g.strokeStyle = g.fillStyle = cor; g.lineCap = dedo ? 'round' : 'butt';
      o.alturas.forEach((y, k) => { const Y = c.height - (y - q.y) * P, w = larg * (0.86 + 0.28 * dado(o.id * 31 + k, 8)), e = (dedo ? 0.0105 : 0.0052) * P * (0.85 + 0.35 * dado(o.id * 31 + k, 9)); if (Y < e || Y > c.height - e) return; g.lineWidth = e; g.beginPath(); g.moveTo(x0 - w / 2, Y + incl * w / 2); g.quadraticCurveTo(x0, Y + (dado(o.id * 31 + k, 10) - 0.5) * e, x0 + w / 2, Y - incl * w / 2); g.stroke();
        if (!dedo) { g.save(); g.globalAlpha *= 0.35; g.lineWidth = e * 0.55; g.beginPath(); g.moveTo(x0 - w / 2, Y + incl * w / 2 + e * 0.8); g.lineTo(x0 + w / 2, Y - incl * w / 2 + e * 0.8); g.stroke(); g.restore(); } }); });
    g.globalAlpha = 1; return c;
  };

  // ------------------------------ where they are ------------------------------
  // the places of a plan the family writes on: [{ modo, x, y, z, ry, w, h, y0 (its foot over the floor), fam, rua (the first door) }] — the lot's frame, y over the plinth
  // (a post of a tall room is a stouter one too: the carving drawn out by half as much)
  As.RENTE = 0.004; // (metres off the wall: a paint on it, not a board before it — L-2959l)
  As.gordo = h => (h > 2.3 ? Math.sqrt(h / 1.85) : 1);
  As.lugares = function (b, p) {
    const out = []; if (!p || !p.items || !b || !G.Sala3D || !G.Sala3D.MORADAS.has(b.type)) return out; const nv = lv => { const l = p.levels.find(q => q.lv === lv); return l ? l.y : 0; }; let poste = null;
    for (const it of p.items) { if (it.kind === 'parede-maos') { const s = Math.sin(it.ry || 0), c = Math.cos(it.ry || 0), z = -(it.d || 0.07) / 2 + 0.017; out.push({ modo: 'maos', it: it.id, x: it.x + s * z, y: nv(it.lv) + (it.y || 0), z: it.z + c * z, ry: it.ry || 0, w: As.FAIXA.w, h: Math.min(As.FAIXA.h, it.h || 9), y0: As.FAIXA.y }); }
      if (it.kind === 'quadro-larario') { const s = Math.sin(it.ry || 0), c = Math.cos(it.ry || 0), z = As.RENTE - (it.d || 0.12) / 2; out.push({ modo: 'larario', it: it.id, x: it.x + s * z, y: nv(it.lv) + (it.y || 0) + 0.012, z: it.z + c * z, ry: it.ry || 0, w: it.w, h: it.h, y0: it.y || 0 }); }
      if (it.kind === 'poste-entalhado' && (!p.quadro || !p.quadro.postos || p.quadro.postos.riscos === undefined || p.quadro.postos.riscos === it.id)) poste = poste || it; }
    const Q = G.Lar && G.Lar.comodos ? G.Lar.comodos(b) : NADA, y0 = 0.62, h = 1.06;
    if (poste) { const s = Math.sin(poste.ry || 0), c = Math.cos(poste.ry || 0), g = As.gordo(poste.h || 0), z = -(poste.d || 0.15) / 2 * g - 0.0025; out.push({ modo: 'riscos', x: poste.x + s * z, y: nv(poste.lv) + y0, z: poste.z + c * z, ry: (poste.ry || 0) + Math.PI, w: 0.12, h, y0, fam: null }); return out; }
    // (on the wood of the door, inside: the post its leaf does not hang on)
    // (each family's own door; where nobody has one — a house whose families all live upstairs, behind a stair and no leaf —, the street's, for the children of the whole house)
    const comPorta = Q.filter(q => q.porta !== null && q.porta !== undefined);
    // (the first of them has too the children of the families with no door of their own, up the stairs, and the marks of who is of nobody there any more)
    let rua = 1; const semPorta = [].concat(...Q.filter(q => !comPorta.includes(q)).map(q => q.fam || NADA));
    for (const q of comPorta.length ? comPorta : [{ porta: p.entrance ? p.entrance.door : null, fam: null }]) {
      const d = q.porta === null || q.porta === undefined ? null : p.doors[q.porta]; const l = d && p.holes.find(o => o.door === d.id), w = l && p.walls.find(o => o.id === l.wall); if (!w) continue; const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, tx = (w.b[0] - w.a[0]) / L, tz = (w.b[1] - w.a[1]) / L, m = p.rooms.find(r => r.id === q.id) || p.rooms.find(r => r.lv === w.lv); if (!m) continue;
      const mx = (m.r[0] + m.r[2]) / 2, mz = (m.r[1] + m.r[3]) / 2, cx = w.a[0] + tx * l.at, cz = w.a[1] + tz * l.at; let nx = -tz, nz = tx; if ((mx - cx) * nx + (mz - cz) * nz < 0) { nx = -nx; nz = -nz; } const lado = As.semFolha(p, d, tx, tz), u = lado * (l.w / 2 + 0.04), z = w.t / 2 + 0.0425;
      out.push({ modo: 'riscos', x: cx + tx * u + nx * z, y: nv(w.lv) + y0, z: cz + tz * u + nz * z, ry: Math.atan2(nx, nz), w: 0.076, h, y0, fam: Q.length > 1 && q.fam ? (rua ? q.fam.concat(semPorta) : q.fam) : null, rua }); rua = 0;
    }
    return out;
  };
  // (which of its two posts a door's leaf leaves bare: +1 along the wall, or −1)
  As.semFolha = (p, d) => (d.hinge === 'a' ? 1 : -1);
  As.sig = function (b, p) {
    if (!b || !p || !G.Sala3D || !G.Sala3D.MORADAS.has(b.type)) return ''; const R = G.Lar && G.Lar.riscos ? G.Lar.riscos(b) : null; let s = ''; if (R) for (const k in R) s += k + ':' + R[k].join() + ';'; const maos = p.items.some(i => i.kind === 'parede-maos'); if (!s && !maos) return ''; if (b.aluga) s = 'aluga'; if (maos && G.Lar.palmas) { const M = G.Lar.palmas(b); for (const k in M) s += k + ':' + M[k].join() + '/'; } return '#as' + ano() + '|' + s;
  };

  // ------------------------------ the sheets, on the walls of an inside open ------------------------------
  // (each building's own, kept while its inside is open: the ones of who is seen no more go first, never one still on a wall — L-2959k)
  const FOLHAS = new Map(); As.GUARDA = 12; const larga = f => { if (f.tex) f.tex.dispose(); f.geo.dispose(); f.mat.dispose(); }; // (tex: its own; the painted altar's is the pack's)
  G.worldHooks.push(() => { for (const f of FOLHAS.values()) larga(f); FOLHAS.clear(); });
  const aberta = id => !!(G.Build3D && G.Build3D.isOpen && G.Build3D.isOpen(id));
  function sobra(b) { if (FOLHAS.size <= As.GUARDA) return; for (const [k, f] of FOLHAS) { if (f.b === b || aberta(f.b)) continue; larga(f); FOLHAS.delete(k); if (FOLHAS.size <= As.GUARDA) return; } }
  // (paint has no light of its own: what is behind it, lit as it is, times the paint. It gives way before the eye with the wall it is on — B3.eyeGLSL)
  function materia(THREE, tex) {
    const m = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, blending: THREE.MultiplyBlending, premultipliedAlpha: true, toneMapped: false, fog: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }); const B3 = G.Build3D;
    if (B3 && B3.eyeGLSL) { m.defines = { M3FADE: '' }; m.onBeforeCompile = sh => { const E = B3.eyeGLSL(); Object.assign(sh.uniforms, E.u); sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vPP;').replace('#include <project_vertex>', '#include <project_vertex>\nvPP = (modelMatrix * vec4(transformed, 1.0)).xyz;'); sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vPP;\n' + E.pars).replace('#include <clipping_planes_fragment>', E.frag + '#include <clipping_planes_fragment>'); }; m.customProgramCacheKey = () => 'casa-assina'; }
    return m;
  }
  // ---- the altar painted over the hearth (Rome): the pack's picture as paint on this very wall. On a canvas of its own, with a rim, a shadow and a shelf under it, it was a poster hung there (L-2959l): of the
  // picture only the paint is taken — what it holds back of its own lime —, so its ground is the wall's lime, with the wall's light and its smoke, and it wears away towards its edges
  const LARARIO = `
	vec4 laT = texture2D( map, vMapUv );
	vec2 laG = ( vLar - uGen.xy ) / max( uGen.zw, vec2( 1e-4 ) );
	vec4 laH = texture2D( map, uGuv.xy + clamp( laG, 0.0, 1.0 ) * uGuv.zw );
	if ( uGen.z > 0.0 && laG.x > 0.0 && laG.x < 1.0 && laG.y > 0.0 && laG.y < 1.0 ) laT = laH;
	vec2 laE = min( vLar - uTela.xy, uTela.zw - vLar );
	float laN = laR( vLar * 31.0 + uTela.z ) * 0.6 + laR( vLar * 97.0 ) * 0.4;
	float laK = smoothstep( 0.0, 0.050, min( laE.x, laE.y ) + ( laN - 0.70 ) * 0.075 ) * ( 0.90 + 0.10 * smoothstep( 0.30, 0.46, laN ) );
	diffuseColor = vec4( mix( vec3( 1.0 ), pow( min( laT.rgb * 1.05 / uCal, vec3( 1.0 ) ), vec3( 1.55 ) ), laK ), 1.0 ); // (two coats: lit from as near as the hearth, one of them was a ghost)
`, RUIDO = `
varying vec2 vLar;
uniform vec4 uTela; uniform vec4 uGen; uniform vec4 uGuv; uniform vec3 uCal;
float laH2( vec2 p ) { p = fract( p * vec2( 0.1031, 0.1030 ) ); p += dot( p, p.yx + 33.33 ); return fract( ( p.x + p.y ) * p.x ); }
float laR( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( laH2( i ), laH2( i + vec2( 1.0, 0.0 ) ), f.x ), mix( laH2( i + vec2( 0.0, 1.0 ) ), laH2( i + vec2( 1.0, 1.0 ) ), f.x ), f.y ); }
`;
  As.CAL = ['#e9dfca', '#e7dabd', '#ebe3d0', '#e3d5ba']; // (each painter's own lime: MAOS, arte/nobre/povos/casas.py — what is not of it is paint)
  // (the front of a flat model of the pack: where it is, in metres, and where in its picture — u and v at its left foot, and how far they go to its right top)
  const frente = (povo, nome) => { const N = G.Nobre3D, M = N.modelo(povo, nome), g = M && N.geo(povo, nome, 0); if (!g) return null; const P = g.attributes.position.array, Q = g.attributes.normal.array, U = g.attributes.uv.array; let z = -9, a = -1, b = -1; for (let i = 2; i < P.length; i += 3) z = Math.max(z, P[i]);
    for (let i = 0; i < P.length / 3; i++) { if (Q[i * 3 + 2] < 0.98 || P[i * 3 + 2] < z - 0.0005) continue; const s = P[i * 3] + P[i * 3 + 1]; if (a < 0 || s < P[a * 3] + P[a * 3 + 1] - 1e-6) a = i; if (b < 0 || s > P[b * 3] + P[b * 3 + 1] + 1e-6) b = i; }
    return a < 0 ? null : { set: M.set, x: P[a * 3], y: P[a * 3 + 1], w: P[b * 3] - P[a * 3], h: P[b * 3 + 1] - P[a * 3 + 1], u: U[a * 2], v: U[a * 2 + 1], du: U[b * 2] - U[a * 2], dv: U[b * 2 + 1] - U[a * 2 + 1] }; };
  As.larario = function (THREE, b, q) {
    const N = G.Nobre3D, mao = As.forma(b, 4), g = cabelo(b), F = frente('romano', 'casa-tela-' + mao), H = g ? frente('romano', `casa-genio-${mao}-${g}`) : null, T = F && N.tex('romano', F.set); if (!T) return null; const kx = q.w / 1.1, ky = q.h;
    const geo = new THREE.PlaneGeometry(F.w * kx, F.h * ky); geo.translate((F.x + F.w / 2) * kx, (F.y + F.h / 2) * ky, 0); const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, F.u + uv.getX(i) * F.du, F.v + uv.getY(i) * F.dv); const lar = new Float32Array(uv.count * 2), P = geo.attributes.position; for (let i = 0; i < uv.count; i++) { lar[i * 2] = P.getX(i) / kx; lar[i * 2 + 1] = P.getY(i) / ky; } geo.setAttribute('lar', new THREE.BufferAttribute(lar, 2));
    const mat = materia(THREE, T.a), antes = mat.onBeforeCompile, U = { uTela: { value: new THREE.Vector4(F.x, F.y, F.x + F.w, F.y + F.h) }, uGen: { value: H ? new THREE.Vector4(H.x, H.y, H.w, H.h) : new THREE.Vector4(0, 0, 0, 0) }, uGuv: { value: H ? new THREE.Vector4(H.u, H.v, H.du, H.dv) : new THREE.Vector4(0, 0, 0, 0) }, uCal: { value: new THREE.Color(As.CAL[mao]) } };
    mat.onBeforeCompile = (sh, r) => { if (antes) antes(sh, r); Object.assign(sh.uniforms, U); sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 lar;\nvarying vec2 vLar;').replace('#include <uv_vertex>', '#include <uv_vertex>\nvLar = lar;'); sh.fragmentShader = sh.fragmentShader.replace('#include <common>', () => '#include <common>\n' + RUIDO).replace('#include <map_fragment>', () => LARARIO); }; mat.customProgramCacheKey = () => 'casa-larario'; mat.userData.u = U;
    return { tex: null, geo, mat };
  };
  As.malhas = function (o, at) {
    const THREE = (G.Realm && G.Realm.three && G.Realm.three()) || (typeof window !== 'undefined' && window.THREE), b = o && o.b, p = o && o.p, out = []; if (!THREE || !b || !p) return out;
    const base = As.sig(b, p), povo = b.style || (b.ip && b.ip.c) || 'classico';
    As.lugares(b, p).forEach((q, i) => {
      // (rente: the noble room took the piece and draws nothing for it — the paint is the wall's own. Without it, the workshop's board stands there, and what is written is on the board)
      const rente = q.it !== undefined && !!G.Sala3D.owns(o, { id: q.it }), lar = q.modo === 'larario'; if (lar && !rente) return; const L = lar ? NADA : q.modo === 'maos' ? As.maos(b) : As.colunas(b, q.fam, q.rua); if (!lar && !L.length && !(rente && q.modo === 'maos')) return;
      if (q.modo === 'maos' && rente) { const e = As.RENTE - 0.017; q.x += Math.sin(q.ry) * e; q.z += Math.cos(q.ry) * e; }
      const sig = lar ? 'l' + As.forma(b, 4) + cabelo(b) + '|' + G.Nobre3D.gen('romano', 'casa') : base + (rente ? '|r' : ''); const k = b.id + '/' + i, v = FOLHAS.get(k); let f = v && v.sig === sig ? v : null;
      if (!f && lar) { const n = As.larario(THREE, b, q); if (!n) return; if (v) larga(v); f = Object.assign(n, { sig, b: b.id }); }
      if (!f) { const c = As.pinta(L, { modo: q.modo, w: q.w, h: q.h, y: q.y0, povo, id: b.id, rede: rente, ppm: q.modo === 'maos' ? 640 : 980 }); if (!c) return; const tex = new THREE.CanvasTexture(c); if (THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4; const geo = new THREE.PlaneGeometry(q.w, q.h); geo.translate(0, q.h / 2, 0); if (v) larga(v); f = { sig, tex, geo, mat: materia(THREE, tex), b: b.id }; } FOLHAS.delete(k); FOLHAS.set(k, f); // (the last looked at, at the end)
      const m = new THREE.Mesh(f.geo, f.mat); m.name = 'dentro:assina/' + q.modo; m.matrixAutoUpdate = false; m.matrix.makeRotationY(q.ry); m.matrix.setPosition(at[0] + q.x, at[1] + q.y, at[2] + q.z); m.renderOrder = 2; out.push(m);
    });
    sobra(b.id); return out;
  };

  // ------------------------------ the people's own piece, in its noble stuff ------------------------------
  const Sa = G.Sala3D; if (!Sa || !Sa.estilo) return;
  const casa = (pecas, fn, quer) => { fn.grupo = 'casa'; fn.pecas = new Set(pecas); if (quer) fn.quer = (p, m, b) => ({ sinal: b ? quer(b, p) : '', grupo: 'casa' }); return fn; };
  const loc = (q, x, y, z) => { const c = Math.cos(q.ry), s = Math.sin(q.ry); return [q.x + x * c + z * s, q.y + y, q.z - x * s + z * c]; }; // (a place of a piece, in the room)
  const cabelo = b => { const a = As.mestre(b); return a > 60 ? 2 : a > 45 ? 1 : 0; };
  Sa.estilo('romano', { casa: casa(['quadro-larario', 'edicula'], (S, K) => {
    const mao = As.forma(S.b, 4), g = cabelo(S.b); // (one of the street's four painters; the Genius has the age of who rules the house)
    for (const q of S.itens) { if (q.kind === 'quadro-larario' && K.tem('modelo', 'casa-tela-' + mao)) K.toma(q); // (painted on the wall itself: As.larario. The niche of who did well is a piece of wood and lime, and has its picture inside)
      if (q.kind !== 'edicula' || !K.item(q, 'edicula', { ajusta: 1, k: [1, q.h / 1.1, 1], y: 0 })) continue; const kx = q.w / 1.1 * 0.815, ky = q.h / 1.1 * 0.815, at = loc(q, 0, 0.055, -0.055);
      K.modelo('casa-tela-' + mao, { p: at, ry: q.ry, k: [kx, ky, 1] }); if (g) K.modelo(`casa-genio-${mao}-${g}`, { p: at, ry: q.ry, k: [kx, ky, 1], sombra: false }); } }, b => 'g' + cabelo(b)) });
  const barro = b => { const l = G.Movel3D && G.Movel3D.look ? G.Movel3D.look(b) : null; return !l || !!l.barro; }; // (has its people potters: no ware on the peg nor over the fire where none ever was — D-440)
  Sa.estilo('grego', { casa: casa(['lareira-redonda', 'regua-tacas'], (S, K) => {
    for (const q of S.itens) { if (q.kind === 'lareira-redonda') K.item(q, 'lareira-redonda', { ajusta: 1, y: 0 }); if (q.kind !== 'regua-tacas' || !K.item(q, 'regua-tacas', { ajusta: 1, y: 0 })) continue; if (!barro(S.b)) continue; const M = G.Nobre3D.modelo(S.povo, 'regua-tacas'), A = (M && M.anc) || {}, kx = M ? q.w / (M.box[3] - M.box[0]) : 1, T = As.tacas(S.b), n = kx < 0.85 ? 4 : 8, L = T.slice(0, n), passo = L.length * 2 <= n + 1 && kx > 0.85 ? 2 : 1, i0 = Math.max(0, Math.floor((n - 1 - (L.length - 1) * passo) / 2)), cada = kx < 0.85 ? 2 : 1; // (a narrow rail: every other peg; from its middle out, and where they are few, a peg between: the row was a cluster at one end — L-2959l)
      L.forEach((t, i) => { const a = A['gancho' + ((i0 + i * passo) * cada + 1)]; if (a) K.modelo('casa-taca-' + t.k, { p: loc(q, a[0] * kx, a[1], a[2]), ry: q.ry + (t.fora ? Math.PI : 0) + (dado(t.id, 9) - 0.5) * 0.24 }); }); } }, b => (barro(b) ? 'b' : '') + As.tacas(b).map(t => t.id + t.k[0] + (t.fora ? 1 : 0)).join()) });
  // (a cup each, by its handle: the man's and the woman's of the house as they chose them, a child's its own; eight pegs. Turned to the wall, who is away and comes back)
  As.tacas = b => { const S = G.S, L = []; for (const f of familias(b)) for (const id of f.gente) { const v = S.villagers.get(id); if (v && v.age >= 3) L.push({ id, k: v.age < 12 ? 'crianca' : dado(id, 12) < 0.5 ? 'alta' : 'funda', fora: As.fora(v) }); } return L.slice(0, 8); };
  Sa.estilo('egipcio', { casa: casa(['cama-altar', 'nicho-bustos', 'tronco'], (S, K) => {
    for (const q of S.itens) { if (q.kind === 'cama-altar') K.item(q, 'cama-altar-' + As.forma(S.b, 3), { ajusta: 1, y: 0 }); if (q.kind === 'tronco') K.item(q, 'tronco-pintado', { k: [1, q.h / 2.4, 1], y: 0 });
      if (q.kind !== 'nicho-bustos' || !K.item(q, 'nicho-bustos', { ajusta: 1, y: 0 })) continue; const kx = q.w / 1.25, M = As.mortos(S.b).slice(0, kx < 0.85 ? 3 : 5); if (!M.length) { K.modelo('casa-flor', { p: loc(q, 0, 0.4 * (1 - kx), 0), ry: q.ry, k: [kx, kx, 1], sombra: false }); continue; }
      // (one by one of the dead of the family, the latest in the middle: the child the smallest; none, a flower painted on the back wall)
      M.forEach((id, i) => { const v = pessoa(id), j = v && v.g === 'f' ? 1 : v && v.age > 50 ? 2 : 0, k = (v && v.age < 14 ? 0.72 : 0.90 + 0.14 * dado(id, 4)) * Math.min(1, 1.02), x = kx * 0.21 * ((i + 1) >> 1) * (i % 2 ? 1 : -1) * (M.length > 3 ? 1 : 1.18); K.modelo('casa-busto-' + j, { p: loc(q, x, 0.1005, 0.006), ry: q.ry + (dado(id, 5) - 0.5) * 0.24, k }); }); } }, b => As.mortos(b).join()) });
  // (what the little one carries: the tool of who raised it)
  const FERRAMENTA = {}, TODAS = ['coa', 'fuso', 'pote', 'rede', 'machado', 'martelo', 'escudo']; // (the seven carved; who has another trade, the one the child was given: by its id)
  for (const [t, L] of [['machado', 'lenhador'], ['escudo', 'guerreiro cacador arqueiro vigia carcereiro'], ['rede', 'pescador marinheiro mergulhador estivador'], ['fuso', 'tecelao pastor'], ['pote', 'oleiro cozinheiro taverneiro cervejeiro acougueiro curandeiro'], ['martelo', 'construtor mineiro ferreiro ourives foguista'], ['coa', 'agricultor coletor lavrador']]) for (const o of L.split(' ')) FERRAMENTA[o] = t;
  const ferramenta = q => FERRAMENTA[q.oficio] || TODAS[Math.floor(dado(q.id, 31) * TODAS.length)];
  Sa.estilo('asteca', { casa: casa(['tres-pedras', 'altar-miniaturas'], (S, K) => {
    for (const q of S.itens) { if (q.kind === 'tres-pedras' && K.item(q, 'tres-pedras', { ajusta: 1, y: 0 }) && barro(S.b)) K.modelo('casa-comal', { p: loc(q, 0.02 * (dado(S.id, 5) - 0.5), 0, -0.055), ry: q.ry + dado(S.id, 6) * TAU }); // (a little to the back: the embers and the stones are seen before it)
      if (q.kind !== 'altar-miniaturas' || !K.item(q, 'altar-miniaturas', { y: 0 })) continue; const M = G.Nobre3D.modelo(S.povo, 'altar-miniaturas'), A = (M && M.anc) || {}, N = As.nascidos(S.b), L = N.length ? N : [As.dono(S.b)], LUGAR = [2, 1, 3, 4, 5, 6, 7];
      L.forEach((c, i) => { const a = A['apoio' + LUGAR[i]], v = pessoa(c.id); if (a) K.modelo('casa-miniatura-' + ferramenta(c), { p: loc(q, a[0], a[1] + 0.0005, a[2]), ry: q.ry + (dado(c.id, 8) - 0.5) * 0.5, k: 0.74 + 0.26 * Math.min(1, (v ? v.age : 20) / 20) + 0.10 * dado(c.id, 7) }); }); } }, b => { const N = As.nascidos(b); return (barro(b) ? 'b' : '') + (N.length ? N : [As.dono(b)]).map(q => q.id + ferramenta(q)[0]).join(); }) });
  Sa.estilo('nordico', { casa: casa(['poste-entalhado'], (S, K) => { let i = As.forma(S.b, 4); const P = S.p.quadro && S.p.quadro.postos, outro = 1 + As.forma(S.b, 3, 1); let n = 0; // (the two posts never the same carving)
    for (const q of S.itens) if (q.kind === 'poste-entalhado') { const j = (i + (n++ ? outro : 0)) % 4; if (K.item(q, 'poste-entalhado-' + j, { k: [As.gordo(q.h), q.h / 1.85, As.gordo(q.h)], y: 0 }) && (P ? P.ganchos === q.id : n === 2)) K.modelo('casa-ganchos', { p: loc(q, 0, 0, 0), ry: q.ry, k: [As.gordo(q.h), 1, As.gordo(q.h)] }); } }) });
  Sa.estilo('classico', { casa: casa(['plataforma', 'parede-maos'], (S, K) => { for (const q of S.itens) { if (q.kind === 'plataforma') K.item(q, 'plataforma', { ajusta: 1, y: 0 }); if (q.kind === 'parede-maos') K.toma(q); } }) }); // (the hands are on the wall, not on a white plate stood before it: L-2959l)
})(window.G);
