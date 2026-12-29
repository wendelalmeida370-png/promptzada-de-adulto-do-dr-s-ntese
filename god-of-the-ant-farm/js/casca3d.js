'use strict';
// ============================================================
//  Casca3D: the shell of a building as the hands of its people make
//  it, seen from inside — and, of who has nothing, from the street
//  too (the interiors 3, the wave of the houses, the front B4: the
//  contract of the houses §5.4; D-1530 to D-1539).
//
//  A wall of a room had one picture for the six peoples (a photograph
//  of lime, 3 m of it again and again: the same squiggle on every
//  wall) and a flat band of paint cut by a ruler; three peoples in six
//  were the same room, white over red. Here each people has its wall:
//  lime, raw earth and earth colours, put on by hand — the palm's
//  broad strokes, the line of a string that was not straight, the
//  paint rubbed off where a stool leans and a shoulder passes, the
//  foot damp, the smoke gathered under the ceiling. Drawn by the point
//  in the world, in metres: no picture, so nothing ever repeats, and
//  no triangle: a wall costs what a flat one cost.
//
//  Who draws asks for a code, and puts it as the pattern of what it
//  draws (Build3D's K.as): the code says everything the shader needs —
//  the floor's height, the people, the purse, the wear, the hand, the
//  room's height —, and the shader (C.glsl, read by B3.dress) paints.
//    C.parede(povo, { y0, h, trato, gasto, mao })  the wall of a room
//         trato: 0 who has nothing (a shack: canes, reeds, rubble,
//         logs), 1 poor, 2 middling, 3 rich; gasto 0..3; h: 0, a wall
//         with no band (a gable, the strip between two joists)
//    C.chao({ gasto, mao })                        beaten earth, swept
//    C.fora({ y0, gasto, mao, tijolo })            a limed wall seen from the street, that nobody limes again (gasto 1..3): eaten from its foot
//         up, the earth under it, or the brick it is raised of
//    C.teto(povo, { ao, trato, gasto, mao })       what is laid over the
//         joists, seen from under it; ao 1: the joists run along Z
//    C.cor(povo, trato)   the colour the points carry (what another
//         material, or a far picture, sees of it)
//    C.VIGAS              the joists each people lays under it
//    C.le(code)           what a code says (for the proofs)
//    C.lumes(fires, ways) what the fires of the insides open did to them: the
//         soot over each, the ash round it, the earth worn from the door to it
//    C.raio(THREE, q)     the cold light that comes down from the smoke's
//         mouth of a house over its fire (q: G.Luz3D.fumeiro)
//    C.PAREDE             each people's wall, by name: for whoever
//         draws the same people elsewhere (a tavern, a hall)
//  Only seen: pure, nothing read of the world here — who asks says the
//  purse (G.Atmos.rich) and the wear (G.Atmos.wear) —, no chance: the
//  hand is of the building's id.
// ============================================================
(function (G) {
  const C = G.Casca3D = {};
  // (the codes live over the anchored frieze's, 2^23: up to 2^24 every whole number is exact in a float; never add a half to one — it rounds to
  // the even one beside it)
  const BASE = C.BASE = 12582912, POVOS = C.POVOS = ['romano', 'grego', 'egipcio', 'asteca', 'nordico', 'classico'];
  const CHAO = 6, TETO = 7, H0 = 1.7, HP = 0.22;
  const nPovo = st => { const k = POVOS.indexOf(st); return k < 0 ? 5 : k; }, lim = (v, a, b) => Math.max(a, Math.min(b, Math.round(v || 0)));
  const monta = (y0, pv, trato, gasto, mao, h) => BASE + Math.round((((y0 % 8) + 8) % 8) / 0.04) % 200 + 256 * (pv + 8 * (trato + 4 * (gasto + 4 * (mao + 8 * h))));
  // ------------------------------ the six walls ------------------------------
  // from the floor up: [what it is, its colour, up to where]; tipo 0 lime, 1 a colour of earth over the lime, 2 raw earth. fio: the line the
  // string leaves between them. fumo: the smoke under its ceiling, and how much of it; onda: how far from flat its hands leave a wall
  C.PAREDE = {
    romano: { nome: 'almagre e cal', zonas: [['almagre', 1, [150, 88, 70], 0.66], ['cal', 0, [216, 207, 188]]], fio: [0.66, 0.012, [82, 46, 38]], fumo: [[118, 100, 82], 0.35], onda: 1 },
    grego: { nome: 'escuro, ocre e cal', zonas: [['escuro', 1, [92, 76, 68], 0.8], ['ocre', 1, [201, 166, 116], 1.72], ['cal', 0, [218, 211, 195]]], fio: [0.8, 0.018, [222, 212, 190]], fumo: [[128, 108, 86], 0.4], onda: 1.1 },
    egipcio: { nome: 'cal, a linha de ocre e o barro', zonas: [['cal', 0, [207, 195, 170], 1.12], ['barro', 2, [172, 146, 116]]], fio: [1.12, 0.07, [186, 128, 68]], fumo: [[112, 92, 72], 0.4], onda: 1.5 },
    asteca: { nome: 'adobe, a linha vermelha e a cal velha', zonas: [['adobe', 2, [150, 118, 92], 1.34], ['cal velha', 0, [204, 190, 165]]], fio: [1.34, 0.085, [148, 62, 48]], fumo: [[58, 48, 40], 0.85], onda: 1.5 },
    nordico: { nome: 'tábua de pé, escura de fumaça', zonas: [['tábua', 3, [115, 104, 91]]], fio: null, fumo: [[52, 45, 40], 0.9], onda: 1 },
    classico: { nome: 'cal, posta com a mão', zonas: [['cal', 0, [217, 209, 191]]], fio: null, fumo: [[134, 116, 96], 0.45], onda: 2.6 },
  };
  // (who has nothing: what lies at hand. Canes and mud of the Nile, bundles of reeds of the first cities, the Aztec town's canes tied with fibre,
  // the Roman's wattle and its mud, the field stones of Greece, the logs and moss of the north — wood, straw, stone and rope every land has)
  C.BARRACO = {
    romano: ['vara trançada e barro', [150, 122, 92]], grego: ['pedra do campo e barro', [150, 138, 118]], egipcio: ['cana e barro', [168, 142, 100]],
    asteca: ['cana amarrada', [150, 124, 84]], nordico: ['toros e musgo', [104, 86, 68]], classico: ['feixes de junco e barro', [172, 148, 104]],
  };
  // the joists each people lays under a storey or a flat roof, and what lies over them (C.teto): passo, from one to the next; r, how thick, by turns; cor; esquadria: squared by the axe
  // (the Aztec's thin poles, a hand apart, black of smoke; the Greek's trunks of two thicknesses; the palms of the Nile, split)
  C.VIGAS = {
    romano: { passo: 0.6, r: [0.045, 0.045], cor: [104, 80, 56], esquadria: 1, sobre: 'tábuas' }, grego: { passo: 0.46, r: [0.06, 0.042], cor: [110, 88, 66], sobre: 'canas e barro' }, egipcio: { passo: 0.62, r: [0.075, 0.07], cor: [136, 112, 82], sobre: 'talos de palmeira e esteira' },
    asteca: { passo: 0.21, r: [0.032, 0.028], cor: [72, 58, 48], sobre: 'varas' }, nordico: { passo: 0.7, r: [0.065, 0.06], cor: [86, 70, 55], sobre: 'casca de bétula, por baixo da turfa' }, classico: { passo: 0.5, r: [0.058, 0.046], cor: [116, 94, 70], sobre: 'juncos e barro' },
  };
  // the frame of a door or a window, seen from the room (§5.4), as each people closes a hole in its wall: w how wide its sides, d how far they stand out of the wall, h how high its lintel, sobra how far this goes past them, all in metres; cor its colour — null, the
  // wall's own: the lime the palm raised round the hole —; de, the stuff it is of; tinta: painted, and the years take the paint; gola: the small moulding over it, of who can. (the Roman's painted boards; the lintel with ears of the Greek's; the red ochre round
  // a door of the Nile; the red the Aztec's line runs into; the north's timbers as the axe left them). In a shack, the poles at hand. Nothing of a frame goes further than 0.16 from its hole: what hangs on a wall begins there
  C.MOLDURA = {
    romano: { w: 0.085, d: 0.04, h: 0.1, sobra: 0.03, cor: [118, 62, 46], de: 'jamb', tinta: 1, gola: [0.035, 0.065] }, grego: { w: 0.072, d: 0.035, h: 0.1, sobra: 0.055, cor: [138, 98, 64], de: 'jamb', tinta: 1, gola: [0.03, 0.055] },
    egipcio: { w: 0.105, d: 0.028, h: 0.15, sobra: 0, cor: [156, 86, 60], de: 'stucco', tinta: 1, gola: [0.05, 0.07] }, asteca: { w: 0.105, d: 0.022, h: 0.12, sobra: 0.05, cor: [146, 62, 48], de: 'stucco', tinta: 1 },
    nordico: { w: 0.1, d: 0.055, h: 0.13, sobra: 0.055, cor: [92, 74, 58], de: 'jamb' }, classico: { w: 0.1, d: 0.03, h: 0.1, sobra: 0, cor: null },
  };
  C.VARA = [122, 98, 70]; // (a pole with its bark off, round a hole of a shack)
  C.TERRA = [150, 124, 97]; // (the earth of a floor: every people's own colour multiplies it — Build3D's FLOOR)
  const ALTO = st => { const z = C.PAREDE[st].zonas; return z[z.length - 1][2]; };
  C.cor = (st, trato) => (trato === 0 ? C.BARRACO : 0)[st in C.PAREDE ? st : 'classico'] ? C.BARRACO[st in C.PAREDE ? st : 'classico'][1] : ALTO(st in C.PAREDE ? st : 'classico');
  C.parede = (st, o) => monta(o.y0 || 0, nPovo(st), lim(o.trato, 0, 3), lim(o.gasto, 0, 3), (o.mao | 0) & 7, o.h > 0 ? lim((o.h - H0) / HP, 1, 15) : 0);
  C.chao = o => monta(0, CHAO, 0, lim(o.gasto, 0, 3), (o.mao | 0) & 7, 0);
  C.fora = o => monta(o.y0 || 0, CHAO, o.tijolo ? 2 : 1, lim(o.gasto, 0, 3), (o.mao | 0) & 7, 0);
  C.teto = (st, o) => monta(0, TETO, lim(o.trato, 0, 3), lim(o.gasto, 0, 3), (o.mao | 0) & 7, nPovo(st) + (o.ao ? 8 : 0));
  // (the wall of a round house has a code of its own — the floor's free fourth —: its measure goes round with its face; by the world's two ways, each of the twenty panels of its ring began its drawing again, L-2946j. The people and half the purse stand where the
  // height did, the hand in two bits. C.medida: how far along its wall a point is, as the shader counts it, for the proofs)
  const RODA = C.RODA = 2.2;
  C.redonda = code => { if (code < BASE) return code; const r = C.le(code), y = (code - BASE) % 256, m = (pv, a, g, b, h) => BASE + y + 256 * (pv + 8 * (a + 4 * (g + 4 * (b + 8 * h)))); if (r.redonda) return code; return r.que === 'parede' ? m(CHAO, 3, r.gasto, (r.mao % 4) + 4 * (r.trato % 2), nPovo(r.povo) + 8 * (r.trato >> 1)) : r.que === 'fora' ? m(CHAO, r.tijolo ? 2 : 1, r.gasto, r.mao, 1) : code; };
  C.medida = (code, x, z, nx, nz) => { const r = C.le(code), l = Math.hypot(nx, nz) || 1; return r.redonda ? Math.atan2(nx, nz) * RODA : r.povo === 'classico' && r.trato > 0 ? (Math.abs(nx) > Math.abs(nz) ? z : x) : (-x * nz + z * nx) / l; };
  C.e = q => q >= BASE;
  C.le = code => { let q = code - BASE; const r = { y0: (q % 256) * 0.04 }; q = Math.floor(q / 256); const pv = q % 8; q = Math.floor(q / 8); r.trato = q % 4; q = Math.floor(q / 4); r.gasto = q % 4; q = Math.floor(q / 4); r.mao = q % 8; const h = Math.floor(q / 8);
    if (pv === CHAO && r.trato === 3) { r.que = 'parede'; r.redonda = 1; r.povo = POVOS[h % 8]; r.trato = (r.mao >> 2) + 2 * (h >> 3); r.mao %= 4; r.h = H0 + HP * 2; } else if (pv === CHAO) { r.que = r.trato ? 'fora' : 'chao'; r.tijolo = r.trato === 2 ? 1 : 0; if (r.trato && h) r.redonda = 1; } else if (pv === TETO) { r.que = 'teto'; r.povo = POVOS[h % 8]; r.ao = h > 7 ? 1 : 0; } else { r.que = 'parede'; r.povo = POVOS[pv]; r.h = h ? H0 + HP * h : 0; } return r; };
  // ------------------------------ what its fire did to a house ------------------------------
  // (a hearth burns every day under the same roof: the soot climbs from it, up the wall it leans on and over what lies above it, black where it begins and thinner as it spreads; the ash lies round it; and the earth is worn from the door to it by who walks there.
  // Who draws the insides says them, in the world's metres — [x, y, z, the top of its room, how much, how wide] and [x0, z0, x1, z1] —, the insides open together: no more than these)
  const LUMES = C.LUMES = 6, VIAS = C.VIAS = 14, LU = { a: { value: [] }, b: { value: [] }, c: { value: [] }, n: { value: 0 }, v: { value: [] }, m: { value: 0 } }; let dito = null;
  // (each hearth: how much soot it leaves, how wide it begins, how high over the floor its smoke leaves it. Charcoal hardly smokes; an oven smokes at its mouth)
  C.FUMO = { lar: [1, 0.42, 0.25], 'lareira-redonda': [1, 0.36, 0.25], 'tres-pedras': [1, 0.34, 0.28], 'lareira-baixa': [1, 0.36, 0.2], 'fogo-canto': [1.1, 0.27, 0.28], 'fogo-chao': [1, 0.3, 0.15], 'fogo-comprido': [1, 0.5, 0.3], 'lar-redondo': [1, 0.7, 0.35],
    'forno-cupula': [1.05, 0.34, 0.75], 'forno-barro': [1.05, 0.36, 0.9], fogareiro: [0.62, 0.22, 0.5], braseiro: [0.34, 0.2, 0.6], fogao: [1.25, 0.5, 0.7], lareira: [1.05, 0.46, 0.95], 'fogao-comal': [1.2, 0.42, 0.5], forno: [1.05, 0.36, 0.9] };
  // (told before any material was made — an inside open in the first frame —, the last order is kept and laid when the shader asks for its places: it was lost, and that house had no soot till another opened, L-2948c)
  C.lumesU = THREE => { if (!LU.a.value.length) { for (let i = 0; i < LUMES; i++) for (const k of ['a', 'b', 'c']) LU[k].value.push(new THREE.Vector4()); for (let i = 0; i < VIAS; i++) LU.v.value.push(new THREE.Vector4()); if (dito) C.lumes(dito[0], dito[1]); } return { uLuA: LU.a, uLuB: LU.b, uLuC: LU.c, uLuN: LU.n, uVia: LU.v, uViaN: LU.m }; };
  // (F: [x, y, z of the fire, how high what closes its room is, how much it sooties, how wide, and its room: x0, z0, x1, z1 — a hand over the walls' faces])
  C.lumes = (F, V) => { dito = [F, V]; if (!LU.a.value.length) return; LU.n.value = Math.min(F.length, LUMES); LU.m.value = Math.min(V.length, VIAS); for (let i = 0; i < LU.n.value; i++) { const q = F[i]; LU.a.value[i].set(q[0], q[1], q[2], q[3]); LU.b.value[i].set(q[4], q[5], 0, 0); LU.c.value[i].set(...(q.length > 9 ? [q[6] - 0.06, q[7] - 0.06, q[8] + 0.06, q[9] + 0.06] : [-1e6, -1e6, 1e6, 1e6])); } for (let i = 0; i < LU.m.value; i++) LU.v.value[i].set(...V[i]); };
  // ------------------------------ the shader ------------------------------
  // (every chunk of it ends in a new line, a comment only at the end of its line: rule 236)
  const lin = v => { v /= 255; return (v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4)).toFixed(5); }, v3 = c => `vec3(${c.map(lin).join(', ')})`, f = v => (Number.isInteger(v) ? v + '.0' : String(v));
  const tab = (nome, tipo, fn) => `const ${tipo} ${nome}[6] = ${tipo}[6](${POVOS.map(p => fn(C.PAREDE[p], p)).join(', ')});\n`;
  C.glsl = () => {
    const z = (P, k) => P.zonas[Math.min(k, P.zonas.length - 1)], alto = P => P.zonas[P.zonas.length - 1];
    return `// the shell's surfaces, by the point of the world — js/casca3d.js
` + tab('CA_C0', 'vec3', P => v3(z(P, 0)[2])) + tab('CA_C1', 'vec3', P => v3(z(P, 1)[2])) + tab('CA_C2', 'vec3', P => v3(alto(P)[2]))
      + tab('CA_T', 'vec3', P => `vec3(${f(z(P, 0)[1])}, ${f(z(P, 1)[1])}, ${f(alto(P)[1])})`)
      + tab('CA_L', 'vec2', P => (P.zonas.length === 1 ? 'vec2(-9.0, -9.0)' : P.zonas.length === 2 ? `vec2(${f(P.zonas[0][3])}, ${f(P.zonas[0][3])})` : `vec2(${f(P.zonas[0][3])}, ${f(P.zonas[1][3])})`))
      + tab('CA_FC', 'vec3', P => v3(P.fio ? P.fio[2] : [0, 0, 0])) + tab('CA_FY', 'vec2', P => (P.fio ? `vec2(${f(P.fio[0])}, ${f(P.fio[1])})` : 'vec2(-9.0, 0.0)'))
      + tab('CA_FU', 'vec4', P => `vec4(${v3(P.fumo[0]).slice(5, -1)}, ${f(P.fumo[1])})`) + tab('CA_ON', 'float', P => f(P.onda))
      + `const vec3 CA_B[6] = vec3[6](${POVOS.map(p => v3(C.BARRACO[p][1])).join(', ')});\n` + `const vec3 CA_CAL = ${v3([226, 217, 198])}; const vec3 CA_BARRO = ${v3([164, 134, 102])}; const vec3 CA_TERRA = ${v3(C.TERRA)};\n` + `
uniform vec4 uLuA[${LUMES}]; uniform vec4 uLuB[${LUMES}]; uniform vec4 uLuC[${LUMES}]; uniform int uLuN; uniform vec4 uVia[${VIAS}]; uniform int uViaN;
float cH(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float cN(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(cH(i), cH(i + vec2(1.0, 0.0)), f.x), mix(cH(i + vec2(0.0, 1.0)), cH(i + vec2(1.0, 1.0)), f.x), f.y); }
// the strokes of a palm, or of a trowel: two ways that cross, a stroke half a metre long and a hand wide
float cRisco(vec2 p) { vec2 a = vec2(p.x * 0.94 + p.y * 0.34, p.y * 0.94 - p.x * 0.34), b = vec2(p.x * 0.86 - p.y * 0.51, p.y * 0.86 + p.x * 0.51);
  return mix(cN(a * vec2(1.7, 10.0)), cN(b * vec2(2.0, 12.0) + 17.0), smoothstep(0.35, 0.65, cN(p * 1.1 + 5.0))); }
// how far a plastered wall stands from flat, in metres: broad hollows, the strokes, the grain of the sand
float cAlto(vec2 p, float amp) { return cN(p * vec2(1.2, 1.6) + 31.0) * 0.011 * amp + cRisco(p) * 0.0013 + cN(p * 9.0 + 3.0) * 0.0009 * amp; }
// a hair crack where a wall works, down from the beam
float cFenda(float s, float d, float mao) { float k = floor(s / 2.7), len = 0.3 + 0.7 * cH(vec2(k, 8.0 + mao)); if (cH(vec2(k, 5.0 + mao)) < 0.45 || d > len || d < 0.0) return 0.0;
  float x = s - (k + 0.2 + 0.6 * cH(vec2(k, 3.0 + mao))) * 2.7 - (cN(vec2(d * 4.0, k * 7.0)) - 0.5) * 0.12 - (cN(vec2(d * 21.0, k)) - 0.5) * 0.02;
  float w = 0.0022 * (1.0 - d / len), a = fwidth(s); return (1.0 - smoothstep(w, w + max(a, 0.0015), abs(x))) * min(1.0, w / max(a, 0.001)); }
// a joint thinner than a point of the picture is a faint line, never a row of dashes: as much of it as covers the point (d: how far from it, la: half its width, fw: how much wall a point covers)
float cJunta(float d, float la, float fw) { return clamp((la - d) / fw + 0.5, 0.0, 1.0) * min(1.0, 2.0 * la / fw + 0.12); }
// boards standing side by side, no two of a width: in a bay of 1.2 m five of them, cut by the hand of the house. x: this one's number, y: how far
// into it, z: its width
vec3 cTabua(float s, float mao) { float k = floor(s / 1.2), g = s - k * 1.2, t = 0.0; float w[5]; for (int i = 0; i < 5; i++) { w[i] = 0.55 + cH(vec2(k * 5.0 + float(i), 2.0 + mao)); t += w[i]; }
  float a = 0.0; for (int i = 0; i < 5; i++) { float b = a + w[i] / t * 1.2; if (g < b || i == 4) return vec3(k * 5.0 + float(i), g - a, b - a); a = b; } return vec3(0.0); }
// old wood: v along the grain, u across it, id the piece's. x: its light, y: a knot
vec2 cVeio(float u, float v, float id) { float n = cN(vec2(u * 9.0 + id * 3.7, v * 0.7 + id)), r = sin((u * 46.0 + n * 9.0 + id * 5.0)) * 0.5 + 0.5, fi = cN(vec2(u * 170.0 + id * 31.0, v * 3.0 + id * 7.0));
  vec2 c = vec2(u - 0.045 - 0.05 * cH(vec2(id, 4.0)), mod(v + cH(vec2(id, 6.0)) * 2.9, 2.9) - 1.4); float no = step(0.62, cH(vec2(id, 9.0))) * (1.0 - smoothstep(0.35, 1.0, length(c * vec2(52.0, 21.0))));
  return vec2(0.84 + 0.13 * r + 0.18 * (fi - 0.5) + 0.1 * (cN(vec2(u * 5.0, v * 1.3 + id * 9.0)) - 0.5), no); }
// the soot of the fires under this roof, at a point of a wall that looks at one, or of what lies over it: in tongues that climb
float cFuligem(vec3 wp, vec3 pn, vec2 p) { float k = 0.0; for (int i = 0; i < ${LUMES}; i++) { if (i >= uLuN) break; vec4 a = uLuA[i], b = uLuB[i]; vec3 v = wp - a.xyz; vec4 c = uLuC[i]; if (wp.y > a.w || v.y < -0.12 || dot(v, pn) > 0.0 || wp.x < c.x || wp.z < c.y || wp.x > c.z || wp.z > c.w) continue;
    float fora = abs(dot(v.xz, pn.xz)); vec2 h = v.xz - pn.xz * dot(v.xz, pn.xz) * 0.6 * (1.0 - smoothstep(0.45, 1.0, fora)); float w = b.y + 0.29 * max(0.0, v.y), d = dot(h, h) / (w * w); if (d < 9.0) k = max(k, b.x * exp(-d * 0.72) * smoothstep(-0.12, 0.26, v.y)); } // (h: the smoke of a fire by a wall leans on it — how far it stands off counts for less than half —; a hearth in the middle of its floor sends its own to the roof: leaning too, it blackened a round house all round)
  return k > 0.0 ? min(0.93, k * (0.55 + 0.75 * cN(vec2(p.x * 4.3, p.y * 1.1 + 77.0)) + 0.4 * cN(p * vec2(13.0, 3.1) + 5.0))) : 0.0; }
const vec3 CA_FULIGEM = vec3(0.1, 0.082, 0.072);
// the walls of who has nothing: their light and hue over the colour of their stuff (alb), their relief — canes, reeds, wattle, field stones, logs
void cBarraco(int pv, vec2 p, float y, float H, float mao, float gasto, out vec3 alb, out vec2 rel) {
  alb = CA_B[pv]; rel = vec2(0.0); float s = p.x, bar = 0.0; vec2 sz = vec2(0.0);
  if (pv == 1) {
    // (field stones as they came, a voronoi of them, the mud between)
    vec2 q = p / vec2(0.34, 0.23), c = floor(q), g = q - c; float d1 = 9.0, d2 = 9.0; vec2 id = c, dv = vec2(0.0);
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 o = vec2(float(i), float(j)), r = o + 0.18 + 0.64 * vec2(cH(c + o), cH(c + o + 41.0)) - g; float d = dot(r, r); if (d < d1) { d2 = d1; d1 = d; id = c + o; dv = r; } else if (d < d2) d2 = d; }
    float e = sqrt(d2) - sqrt(d1), face = smoothstep(0.05, 0.17, e), t = cH(id + 7.0); alb *= mix(vec3(0.72, 0.68, 0.62), mix(vec3(1.18, 1.1, 0.98), vec3(0.82, 0.86, 0.9), t) * (0.88 + 0.2 * cN(p * 14.0)), face); rel = dv * (1.0 - smoothstep(0.1, 0.5, e)) * 0.75 * vec2(1.0, 1.0);
  } else if (pv == 4) {
    // (logs laid one on another, the bark left here and there, moss in the joints, turf at the foot)
    float v = y / 0.2 + (cN(vec2(s * 0.6, 3.0)) - 0.5) * 0.12, k = floor(v), g = v - k - 0.5; vec2 w = cVeio(g * 0.2, s, k + 31.0 * mao); float jn = smoothstep(0.36, 0.5, abs(g));
    alb *= w.x * mix(vec3(0.86, 0.88, 0.92), vec3(1.16, 1.04, 0.9), cH(vec2(k, 3.0 + mao))) * (1.0 - 0.4 * w.y); alb = mix(alb, vec3(0.05, 0.062, 0.028) * (0.7 + 0.8 * cN(p * 60.0)), jn * 0.85); rel = vec2(0.0, g * 1.9 * (1.0 - jn * 0.6));
  } else if (pv == 0) {
    // (withies woven round stakes, the mud pressed into them with the palm, fallen where it was thinnest)
    float r = y / 0.03, k = floor(r), g = r - k - 0.5, ph = s / 0.44 + 0.5 * mod(k, 2.0), z = cos(ph * 6.28318); alb *= (0.66 + 0.24 * z) * (0.8 + 0.4 * cH(vec2(k, 2.0))) * (0.85 + 0.3 * cN(vec2(s * 14.0, k))); rel = vec2(sin(ph * 6.28318) * 0.35, g * 1.5); bar = 0.34;
  } else {
    // (canes and reeds standing: the Nile's and the Aztec's a cane apiece, two fingers thick; the first cities' in bundles tied with rope)
    float d = pv == 5 ? 0.13 : pv == 3 ? 0.022 : 0.03, x = s / d + (cN(vec2(s * 0.4, y * 0.9)) - 0.5) * (pv == 5 ? 0.25 : 1.6), k = floor(x), nit = 1.0 - smoothstep(0.2, 0.55, fwidth(x)), g = (x - k - 0.5) * nit, t = mix(0.5, cH(vec2(k, 1.0 + mao)), nit);
    alb *= (0.72 + 0.5 * t) * mix(vec3(1.06, 1.0, 0.86), vec3(0.84, 0.86, 0.84), cH(vec2(k, 6.0))) * (1.0 - smoothstep(0.3, 0.5, abs(g)) * 0.62); rel = vec2(g * 1.8, 0.0);
    if (pv == 5) { alb *= 0.76 + 0.48 * cN(vec2(s * 190.0, y * 1.6 + k)); } else { float n = fract(y / 0.41 + t * 3.0); alb *= 1.0 - 0.35 * (1.0 - smoothstep(0.0, 0.02, abs(n - 0.5))); }
    float L = pv == 5 ? 0.46 : 0.62, h = (fract(y / L + 0.35) - 0.5) * L; if (abs(h) < 0.02) { float c = pv == 5 ? s / 0.05 : s / 0.014; alb = ${v3([128, 104, 70])} * (0.7 + 0.45 * abs(sin((c + h * 70.0) * 3.14159))); rel = vec2(0.0, h * 38.0); } else alb *= 1.0 - 0.4 * (1.0 - smoothstep(0.02, 0.05, abs(h)));
    bar = pv == 3 ? 0.0 : pv == 5 ? 0.24 : 0.42;
  }
  // (the mud over it, thick below and gone above, by the hand)
  if (bar > 0.0) { float m = cN(p * vec2(1.5, 2.1) + mao * 5.0) * 0.72 + cN(p * 7.0 + 9.0) * 0.2 - mix(0.5 - bar, 0.86, smoothstep(0.0, H, y)) + 0.12, k = smoothstep(0.0, 0.035, m); vec3 b = CA_BARRO * (0.84 + 0.26 * cN(p * 0.9) + 0.14 * (cRisco(p) - 0.5)); alb = mix(alb * (1.0 - 0.35 * smoothstep(-0.07, 0.0, m)), b, k); rel *= 1.0 - k * 0.86; }
}
// a wall, a floor of earth, a ceiling from under it. base: the colour the points carry (the shade where things touch in it); alb: what the light
// falls on; rel: the way its face leans, along the wall and up it (or along X and Z); brilho: how much of a sheen it has
void cascaTinta(float code, vec3 wp, vec3 pn, vec3 pt, float dist, vec3 base, out vec3 alb, out vec2 rel, out float brilho) {
  float q = code - ${BASE}.0, f0 = mod(q, 256.0) * 0.04; q = floor(q / 256.0); int pv = int(mod(q, 8.0) + 0.5); q = floor(q / 8.0); float trato = mod(q, 4.0); q = floor(q / 4.0); float gasto = mod(q, 4.0); q = floor(q / 4.0); float mao = mod(q, 8.0), hk = floor(q / 8.0);
  bool roda = pv == ${CHAO} && trato > 2.5; if (roda) { trato = floor(mao / 4.0) + 2.0 * floor(hk / 8.0); mao = mod(mao, 4.0); pv = int(mod(hk, 8.0) + 0.5); hk = 2.0; } else if (pv == ${CHAO} && hk > 0.5) roda = true;
  float volta = roda ? atan(pn.x, pn.z) * ${f(RODA)} + 40.0 : 0.0; // (a round wall: C.redonda)
  rel = vec2(0.0); brilho = 0.02; float perto = 1.0 - smoothstep(9.0, 20.0, dist);
  if (pv == ${CHAO} && trato > 0.5) {
    // (the street's side of a limed wall nobody limes again: the rain's streaks, the coat eaten from the foot up along a stretch of it — to half its height where it is worst —, its lip, and under it the earth or the bricks in their courses)
    float y = mod(wp.y - f0 + 0.5, 8.0) - 0.5; vec2 p = vec2((roda ? volta : dot(wp, pt)) + mao * 13.7, wp.y - f0); float n = cN(p * 0.7 + 3.0), r = cRisco(p), g = cN(p * 27.0), fo = clamp(dot(base, vec3(0.3, 0.5, 0.2)) / 0.62, 0.25, 1.1);
    alb = base * (0.95 + 0.09 * n + 0.05 * (r - 0.5) + 0.04 * (g - 0.5)) * (1.0 - 0.05 * gasto * smoothstep(0.55, 0.9, cN(vec2(p.x * 5.0, p.y * 0.45 + 9.0)))) * mix(vec3(0.74, 0.68, 0.6), vec3(1.0), smoothstep(-0.05, 0.5 + 0.3 * n, y));
    float up = 0.2 + 0.36 * gasto, lim = up * smoothstep(0.3, 0.75, cN(vec2(p.x * 0.55, 19.0))) * (0.7 + 0.5 * cN(vec2(p.x * 2.3, 23.0))) + (cN(p * vec2(5.0, 7.0)) - 0.5) * 0.17 - 0.05, d = y - lim, k = 1.0 - smoothstep(-0.005, 0.005, d);
    vec3 so = CA_BARRO * (0.84 + 0.26 * n + 0.12 * (g - 0.5)); vec2 rb = vec2(0.0);
    if (trato > 1.5) { vec2 q2 = p / vec2(0.31, 0.078); q2.x += 0.5 * mod(floor(q2.y), 2.0); vec2 i = floor(q2), e2 = abs(q2 - i - 0.5); float j = max(smoothstep(0.462, 0.488, e2.x), smoothstep(0.36, 0.45, e2.y)); so = mix(${v3([172, 106, 78])} * (0.72 + 0.5 * cH(i)) * (0.9 + 0.2 * g), ${v3([176, 160, 134])} * 0.8, j); rb = vec2(0.0, (q2.y - i.y - 0.5) * 0.35 * (1.0 - j)); }
    alb = mix(alb * (1.0 + 0.08 * (1.0 - smoothstep(0.005, 0.02, d))), so * fo * (0.68 + 0.32 * smoothstep(0.0, 0.025, -d)), k); rel = rb * k * perto;
    return;
  }
  if (pv == ${CHAO}) {
    // (beaten earth: wetted and beaten again in broad patches, the arcs of the broom, the grit; never a crack that has no cause)
    vec2 p = wp.xz + mao * 3.7; float n = cN(p * 0.9), m = cN(p * 2.7 + 9.0), g = cN(p * 46.0), v = cN(vec2(length(fract(p / 2.4) - vec2(0.5, -0.35)) * 58.0, n * 5.0));
    alb = base * (0.86 + 0.2 * n + 0.1 * (m - 0.5) + 0.07 * (v - 0.5) + 0.07 * (g - 0.5)) * mix(vec3(1.0), vec3(1.05, 1.0, 0.93), m);
    // (the way from the door to the fire, beaten smooth and pale by the feet of the house; and round the fire its ash, and the black at its edge)
    float via = 9.0; for (int i = 0; i < ${VIAS}; i++) { if (i >= uViaN) break; vec2 a = uVia[i].xy, ab = uVia[i].zw - a, ap = wp.xz - a; via = min(via, length(ap - ab * clamp(dot(ap, ab) / max(dot(ab, ab), 1e-4), 0.0, 1.0))); }
    via = 1.0 - smoothstep(0.1, 0.4, via + (m - 0.5) * 0.22); alb = mix(alb, base * (1.12 + 0.12 * (n - 0.5)) * vec3(1.03, 1.0, 0.95), via * 0.72); brilho = 0.02 + 0.05 * via;
    for (int i = 0; i < ${LUMES}; i++) { if (i >= uLuN) break; float d = length(wp.xz - uLuA[i].xz) - uLuB[i].y, c = 1.0 - smoothstep(0.02, 0.42, d + (m - 0.5) * 0.3); if (c <= 0.0) continue; alb = mix(alb, ${v3([150, 143, 134])} * (0.62 + 0.5 * g), c * (0.22 + 0.4 * cN(p * 6.0 + 13.0))); alb *= 1.0 - 0.5 * (1.0 - smoothstep(-0.02, 0.17, d + (g - 0.5) * 0.06)); }
    #ifndef NOPAT
    if (perto > 0.0) { const float e = 0.02; vec2 k = vec2(1.6, 1.6); float h0 = cN(p * k) * 0.009 + g * 0.0004; rel = -vec2(cN((p + vec2(e, 0.0)) * k) * 0.009 + cN((p + vec2(e, 0.0)) * 46.0) * 0.0004 - h0, cN((p + vec2(0.0, e)) * k) * 0.009 + cN((p + vec2(0.0, e)) * 46.0) * 0.0004 - h0) / e * perto * (1.0 - 0.6 * via); }
    #endif
    return;
  }
  if (pv == ${TETO}) {
    int tp = int(mod(hk, 8.0) + 0.5); bool agua = abs(pn.y) < 0.92; vec3 pb = normalize(cross(pn, pt)); if (pb.y < 0.0) pb = -pb; vec2 p = (agua ? vec2(dot(wp, pb), dot(wp, pt)) : hk > 7.5 ? wp.zx : wp.xz) + mao * 5.3; // (x along the joists, y across them: what lies over them runs along y; under a slope the rafters go up it)
    vec3 fum = mix(vec3(1.0), vec3(0.5, 0.46, 0.42), 0.25 + 0.25 * gasto * 0.33 + 0.3 * cN(p * 0.7)); if (tp == 3) fum *= 0.55;
    if (tp == 1 || tp == 5 || tp == 3 || tp == 2) {
      // (reeds, canes and palm ribs laid side by side over the joists: the Greek's and the first cities' a finger thick with the mud of the roof between them, the Aztec's sticks, the Nile's ribs of palm under a mat)
      float d = tp == 3 ? 0.045 : tp == 2 ? 0.032 : 0.017, x = p.x / d + (cN(vec2(p.x * 0.5, p.y * 1.4)) - 0.5) * 1.5, k = floor(x), nit = 1.0 - smoothstep(0.2, 0.55, fwidth(x)), g = (x - k - 0.5) * nit, t = mix(0.5, cH(vec2(k, floor(p.y / 1.9 + cH(vec2(k, 4.0))))), nit);
      vec3 c = tp == 3 ? ${v3([112, 88, 64])} : tp == 2 ? ${v3([150, 122, 84])} : ${v3([168, 142, 96])}; float b = smoothstep(0.56, 0.7, cN(p * vec2(3.0, 2.0) + 21.0)) * (tp == 3 ? 0.0 : 0.85);
      alb = c * (0.7 + 0.55 * t) * mix(0.84, 1.0 - smoothstep(0.28, 0.5, abs(g)) * 0.75, nit); alb = mix(alb, CA_BARRO * (0.6 + 0.4 * cN(p * 5.0)), b); rel = vec2(g * 1.7 * (1.0 - b), 0.0) * perto; if (hk > 7.5 || agua) rel = rel.yx;
    } else if (tp == 4) {
      // (birch bark under the turf: strips an arm wide laid across the rafters, each over the next, curled at its edge, pale and brown by turns, with the dark dashes of the tree)
      float v = p.x / 0.44 + (cN(vec2(p.y * 0.6, 3.0)) - 0.5) * 0.3, k = floor(v), g = v - k, w = p.y / 1.7 + cH(vec2(k, 2.0)), kk = floor(w), id = k * 7.0 + kk, tt = cH(vec2(id, 4.0)), nit = 1.0 - smoothstep(3.0, 8.0, dist);
      float l = step(0.8, cH(vec2(floor(p.y * 9.0 + tt * 9.0 + g * 2.0), floor(p.x * 58.0) + id))) * nit; alb = mix(${v3([178, 156, 128])}, ${v3([132, 98, 72])}, clamp(tt * 0.75 + 0.5 * (cN(p * vec2(2.0, 5.0)) - 0.3), 0.0, 1.0)) * (1.0 - 0.38 * l) * (0.82 + 0.3 * cN(p * vec2(3.0, 40.0)));
      alb *= (0.4 + 0.6 * smoothstep(0.0, 0.1, g)) * (0.6 + 0.4 * smoothstep(0.0, 0.012, min(fract(w), 1.0 - fract(w)))); rel = vec2(-(1.0 - smoothstep(0.0, 0.14, g)) * 0.7 + (cN(p * vec2(9.0, 3.0)) - 0.5) * 0.25, 0.0) * perto; if (hk > 7.5 || agua) rel = rel.yx;
    } else { vec3 t = cTabua(p.x, mao); float id = t.x, jn = min(t.y, t.z - t.y); vec2 w = cVeio(t.y, p.y, id); alb = ${v3([132, 106, 80])} * w.x * (0.8 + 0.36 * cH(vec2(id, 3.0))) * (1.0 - 0.4 * w.y) * (1.0 - 0.68 * cJunta(jn, 0.0035, max(fwidth(p.x), 0.0006))); }
    alb *= fum * base / ${v3([168, 134, 96])}; alb *= mix(vec3(1.0), CA_FULIGEM, cFuligem(wp, pn, p)); return;
  }
  bool nua = hk < 0.5, deitada = abs(pn.y) > 0.92; float H = nua ? 2.6 : ${f(H0)} + ${f(HP)} * hk, y = mod(wp.y - f0 + 0.5, 8.0) - 0.5, s = roda ? volta : pv == 5 && trato > 0.5 ? (abs(pn.x) > abs(pn.z) ? wp.z : wp.x) : dot(wp, pt); vec2 p = vec2(s, deitada ? wp.z : wp.y - f0) + vec2(mao * 13.7, 0.0); float yz = nua || deitada ? 7.0 : y;
  vec3 sombra = base / (trato < 0.5 ? CA_B[pv] : CA_C2[pv]);
  if (trato < 0.5) { cBarraco(pv, p, nua ? 2.0 : y, H, mao, gasto, alb, rel); rel *= perto; }
  else if (pv == 4) {
    // (the north: boards of old oak standing, no two of a width, gone grey; rubbed pale where a shoulder passes; black under the smoke)
    vec3 t = cTabua(p.x, mao); float id = t.x, jn = min(t.y, t.z - t.y); vec2 w = cVeio(t.y, p.y, id); float ap = cH(vec2(id + step(t.z * 0.5, t.y), 12.0)), fw = max(fwidth(p.x), 0.0006), j = 1.0 - (0.5 + 0.5 * ap) * cJunta(jn, 0.0018 + 0.0024 * ap, fw), lj = 1.0 - smoothstep(0.004, 0.016, fw);
    alb = CA_C2[4] * w.x * (0.76 + 0.44 * cH(vec2(id, 3.0))) * mix(vec3(1.05, 1.0, 0.93), vec3(0.93, 0.98, 1.05), cH(vec2(id, 7.0))) * (1.0 - 0.45 * w.y);
    alb *= 1.0 + 0.16 * exp(-pow((y - 1.25) / 0.3, 2.0)) * (0.4 + cN(p * vec2(1.1, 2.0)));
    // (the band the better house carves at the height of the eyes: two strands that cross, cut into the wood; red and ochre where it was paid)
    if (trato > 1.5 && !nua) { float yb = y - 1.56, u = s * 6.28318 / 0.42, a = abs(yb - sin(u) * 0.036), b = abs(yb + sin(u) * 0.036), cx = cos(u); float na = smoothstep(0.013, 0.008, a), nb = smoothstep(0.013, 0.008, b), bo = smoothstep(0.004, 0.0, abs(abs(yb) - 0.07)), dentro = step(abs(yb), 0.07);
      vec3 ca = trato > 2.5 ? ${v3([134, 54, 42])} : alb * 0.55, cb = trato > 2.5 ? ${v3([180, 134, 66])} : alb * 0.62; alb = mix(alb, alb * 0.72, dentro * 0.5); alb = mix(alb, cx > 0.0 ? cb : ca, cx > 0.0 ? nb : na); alb = mix(alb, cx > 0.0 ? ca : cb, cx > 0.0 ? na : nb); alb = mix(alb, alb * 0.4, bo * dentro); }
    alb = mix(${v3([34, 30, 24])}, alb, j); rel = vec2(((t.y - t.z * 0.5) / t.z) * 0.1 + lj * 0.5 * (smoothstep(0.0, 0.012, t.y) - smoothstep(0.0, 0.012, t.z - t.y)), (cN(vec2(p.x * 9.0, p.y * 6.0 + id)) - 0.5) * 0.12) * perto;
  } else {
    float pobre = trato < 1.5 ? 1.0 : 0.0, aa = max(0.0025, fwidth(wp.y) * 0.75);
    float n = cN(p * 0.7 + 3.0), r = cRisco(p), g = cN(p * 27.0), onda = ((cN(vec2(p.x * 0.9, 7.0)) - 0.5) * 0.05 + (cN(vec2(p.x * 5.0, 11.0)) - 0.5) * 0.013) * (0.45 + 0.55 * pobre);
    vec2 L = CA_L[pv]; float z0 = smoothstep(-aa, aa, yz - L.x - onda), z1 = smoothstep(-aa, aa, yz - L.y - onda * 0.8); vec3 T = CA_T[pv];
    // (each coat, in its zone: the lime with the thinner coat where the earth under it shows, the raw earth with its straw, the colour of earth brushed on the lime)
    float raw = mix(mix(T.x, T.y, z0), T.z, z1); vec3 cor = mix(mix(CA_C0[pv], CA_C1[pv], z0), CA_C2[pv], z1); float tinta = 1.0 - min(1.0, abs(raw - 1.0)), barro = clamp(raw - 1.0, 0.0, 1.0);
    alb = cor * (0.94 + 0.09 * n + (0.05 + 0.09 * tinta) * (r - 0.5) + 0.045 * (g - 0.5));
    float fino = smoothstep(0.58, 0.86, cN(p * vec2(1.9, 2.7) + 41.0)); alb = mix(alb, alb * vec3(0.86, 0.79, 0.69), fino * (0.14 + 0.26 * pobre) * (1.0 - tinta) * (1.0 - barro));
    if (barro > 0.01) { vec2 k = vec2(p.x * 0.8 + p.y * 0.6, p.y * 0.8 - p.x * 0.6), k2 = vec2(p.x * 0.5 - p.y * 0.87, p.y * 0.5 + p.x * 0.87); alb *= 1.0 + barro * ((0.24 * smoothstep(0.88, 0.97, cN(k * vec2(24.0, 170.0))) + 0.2 * smoothstep(0.9, 0.97, cN(k2 * vec2(21.0, 160.0) + 7.0))) * (1.0 - smoothstep(2.5, 6.0, dist)) - 0.14 * (1.0 - n)); }
    if (tinta > 0.01) { float seco = smoothstep(0.3, 0.8, cN(p * vec2(1.5, 4.2) + 51.0)) * smoothstep(0.45, 0.85, cN(vec2(p.x * 2.2, p.y * 88.0) + 13.0)); alb = mix(alb, mix(alb * 1.35, CA_CAL * 0.8, 0.45), (seco * (0.1 + 0.15 * pobre) * (1.0 - smoothstep(2.0, 6.0, dist)) + 0.05 * pobre + 0.03 * gasto) * tinta); }
    // (rubbed: where a stool leans, where a shoulder passes, and only along the stretches of a wall somebody uses)
    float usa = smoothstep(0.42, 0.75, cN(vec2(p.x * 0.8, 71.0))) * (0.45 + 0.28 * gasto), roc = (exp(-pow((y - 0.56) / 0.13, 2.0)) + exp(-pow((y - 1.3) / 0.15, 2.0))) * usa * (0.4 + 0.6 * cN(p * vec2(3.0, 9.0)));
    if (!nua) { alb = mix(alb, mix(alb * vec3(0.88, 0.82, 0.74), CA_CAL * 0.72, tinta), clamp(roc, 0.0, 1.0) * mix(0.55, 0.38, tinta)); }
    // (the line the string left)
    vec2 Y = CA_FY[pv]; if (Y.y > 0.0) { float d = abs(yz - Y.x - onda) - Y.y * 0.5 * (0.88 + 0.24 * cN(vec2(p.x * 3.0, 91.0))), k = (1.0 - smoothstep(-aa, aa, d)) * (0.9 - 0.3 * pobre * smoothstep(0.55, 0.8, cN(vec2(p.x * 7.0, p.y * 30.0)))); alb = mix(alb, CA_FC[pv] * (0.86 + 0.24 * r), k); if (pv == 3) brilho = 0.02 + 0.16 * k;
      // (the better house: a second line, thin; the rich one: a row of steps along it for the Aztec, of leaves for the others, small, by who lives there)
      if (trato > 1.5) { float d2 = abs(yz - Y.x - onda * 0.6 - (Y.y * 0.5 + 0.045)) - 0.005; alb = mix(alb, CA_FC[pv] * 0.95, (1.0 - smoothstep(-aa, aa, d2)) * 0.85); }
      if (trato > 2.5) { float yy = yz - Y.x - onda * 0.6 - (Y.y * 0.5 + 0.06), u = fract(p.x / 0.17), m; if (pv == 3) m = step(0.0, yy) * step(yy, 0.12 - floor(abs(u - 0.5) * 8.0) * 0.03); else { vec2 c = vec2((u - 0.5) * 0.17, yy - 0.05), a = vec2(c.x * 0.8 + c.y * 0.6, c.y * 0.8 - c.x * 0.6); m = 1.0 - smoothstep(0.85, 1.05, length(a * vec2(21.0, 62.0))); } alb = mix(alb, CA_FC[pv] * (0.9 + 0.2 * r), m * 0.85); } }
    // (mended: a patch of another day's lime, whose it is seen by its tone)
    if (gasto > 0.5 && !nua) { vec2 c = vec2(2.3, 1.15), i = floor(p / c), o = (vec2(cH(i + 3.0), cH(i + 8.0)) * 0.5 + 0.25) * c, m = 0.1 + vec2(0.24, 0.13) * vec2(cH(i + 5.0), cH(i + 6.0)), d = abs(p - i * c - o + (vec2(cN(p * 5.0), cN(p * 5.0 + 9.0)) - 0.5) * 0.24) - m;
      float rm = (1.0 - smoothstep(0.0, 0.03, length(max(d, vec2(0.0))))) * step(0.78 - 0.13 * gasto, cH(i + 1.0)); alb = mix(alb, mix(alb, CA_CAL * vec3(0.84, 0.78, 0.69), 0.45) * (0.9 + 0.2 * cN(p * vec2(3.0, 31.0))), rm * (0.22 + 0.16 * pobre)); }
    // (eaten from the foot up, along a stretch of it, where nobody limed it again: the earth it is made of, and the lip of the coat over it)
    if (gasto > 1.5 && trato < 2.5 && !nua) { float up = gasto > 2.5 ? 0.66 : 0.24, lim = up * smoothstep(0.38, 0.8, cN(vec2(p.x * 0.8, 19.0))) * (0.7 + 0.5 * cN(vec2(p.x * 2.9, 23.0))) + (cN(p * vec2(6.0, 8.0)) - 0.5) * 0.11 - 0.05, d = y - lim, k = (1.0 - smoothstep(-0.004, 0.004, d)) * (1.0 - barro);
      alb = mix(alb * (1.0 + 0.1 * (1.0 - smoothstep(0.004, 0.016, d)) * (1.0 - barro)), CA_BARRO * (0.86 + 0.24 * n + 0.1 * (g - 0.5)) * (0.72 + 0.28 * smoothstep(0.0, 0.02, -d)), k); }
    if (!nua && gasto > 0.5) alb *= 1.0 - 0.62 * cFenda(p.x, H - y, mao);
    #ifndef NOPAT
    if (perto > 0.0) { const float e = 0.012; float am = CA_ON[pv] * (0.75 + 0.45 * pobre), h0 = cAlto(p, am); rel = -vec2(cAlto(p + vec2(e, 0.0), am) - h0, cAlto(p + vec2(0.0, e), am) - h0) / e * 1.5 * perto; }
    #endif
  }
  if (!nua && !deitada) { float pe = 1.0 - smoothstep(0.0, 0.1 + 0.2 * cN(vec2(p.x * 1.7, 5.0)), y); alb *= mix(vec3(1.0), vec3(0.6, 0.54, 0.48), pe * (0.45 + 0.13 * gasto)); }
  vec4 fu = CA_FU[pv]; float k = nua ? 1.0 : smoothstep(0.42, 1.08, y / H); alb *= mix(vec3(1.0), fu.rgb / CA_CAL, k * k * fu.a * (trato < 1.5 ? 1.0 : 0.72) * (0.8 + 0.4 * cN(p * vec2(0.8, 1.7) + 61.0)));
  alb *= mix(vec3(1.0), CA_FULIGEM, cFuligem(wp, pn, p) * (0.8 + 0.06 * gasto)); // (whose house is cared for limes over it now and then)
  alb *= sombra;
}
`;
  };
  // ------------------------------ the ray of the smoke's mouth ------------------------------
  // the cold light that comes down from the hole over the fire (q: one of G.Luz3D.fumeiro's), and the smoke that climbs through it: one box round the column, as wide as the opening at the rim and wider at the hearth; what the eye looks through of it is summed
  // at some points of its way. The sky's own colour (ceu: nothing by night), and near the flame the flame's (fogo). → a mesh, its foot at the middle of the floor under the mouth; .diz(eye, ceu, fogo, fumo, t) once a frame
  C.raio = function (THREE, q) {
    const H = q.y1 - q.base - 0.02, a = (q.r[2] - q.r[0]) / 2, w0 = a * 0.9, w1 = Math.min(0.5, a + H * 0.06), M = w1 * 1.6; const U = { uE: { value: new THREE.Vector3() }, uCeu: { value: new THREE.Color(0) }, uFogo: { value: new THREE.Color(0) }, uM: { value: new THREE.Vector4(w0, w1, H, M) }, uT: { value: 0 }, uFumo: { value: 0 } };
    const geo = new THREE.BoxGeometry(M * 2, H, M * 2); geo.translate(0, H / 2, 0);
    const mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, side: THREE.DoubleSide, uniforms: U,
      vertexShader: 'varying vec3 vP; void main() { vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: `uniform vec3 uE; uniform vec3 uCeu; uniform vec3 uFogo; uniform vec4 uM; uniform float uT; uniform float uFumo; varying vec3 vP;
float rH(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
float rN(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); vec2 e = vec2(0.0, 1.0);
  return mix(mix(mix(rH(i), rH(i + e.yxx), f.x), mix(rH(i + e.xyx), rH(i + e.yyx), f.x), f.y), mix(mix(rH(i + e.xxy), rH(i + e.yxy), f.x), mix(rH(i + e.xyy), rH(i + e.yyy), f.x), f.y), f.z); }
void main() {
  vec3 lo = vec3(-uM.w, 0.0, -uM.w), hi = vec3(uM.w, uM.z, uM.w); bool dentro = all(greaterThan(uE, lo)) && all(lessThan(uE, hi)); if (gl_FrontFacing && dentro) discard; // (who stands in the light has most of it behind: it is drawn on the far sides of its box, which a body hides, and a fifth of it on the near ones — all of it on the near ones washed the people out, L-2946i)
  float parte = dentro ? 1.0 : gl_FrontFacing ? 0.2 : 0.8, passos = gl_FrontFacing ? 5.0 : 16.0;
  vec3 r = normalize(vP - uE); r += vec3(lessThan(abs(r), vec3(1e-5))) * 1e-5; vec3 a = (lo - uE) / r, b = (hi - uE) / r, m = min(a, b), n = max(a, b); float t0 = max(0.0, max(m.x, max(m.y, m.z))), t1 = min(n.x, min(n.y, n.z)), l = t1 - t0; if (l <= 0.0) discard;
  float j = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))); vec3 s = vec3(0.0);
  for (int i = 0; i < 16; i++) { if (float(i) >= passos) break; vec3 p = uE + r * (t0 + l * (float(i) + j) / passos); float y = p.y / uM.z, w = mix(uM.y, uM.x, smoothstep(0.0, 0.95, y)), d = dot(p.xz, p.xz) / (w * w); if (d > 2.6) continue;
    float nv = 0.65 * rN(vec3(p.x * 3.4, p.y * 1.7 - uT * 0.42, p.z * 3.4)) + 0.35 * rN(vec3(p.x * 7.3 + 3.0, p.y * 4.1 - uT * 0.8, p.z * 7.3)), fu = mix(0.45, 0.3 + 1.9 * smoothstep(0.3, 0.85, nv), uFumo);
    float k = (exp(-d * 1.7) - 0.012) * fu * smoothstep(0.0, 0.12, y); s += uCeu * k * mix(0.16, 1.0, y) + uFogo * k * uFumo * exp(-max(0.0, p.y - 0.35) * 3.2); }
  gl_FragColor = vec4(max(vec3(0.0), s) * parte * l / passos, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}` });
    const m = new THREE.Mesh(geo, mat); m.name = 'casca:raio'; m.renderOrder = 3; m.visible = false; const E = new THREE.Vector3();
    m.diz = function (olho, ceu, fogo, fumo, t) { m.updateWorldMatrix(true, false); U.uE.value.copy(m.worldToLocal(E.copy(olho))); U.uCeu.value.setRGB(ceu[0], ceu[1], ceu[2]); U.uFogo.value.setRGB(fogo[0], fogo[1], fogo[2]); U.uFumo.value = fumo; U.uT.value = t; m.visible = Math.max(ceu[0], ceu[1], ceu[2], fogo[0]) > 0.002; };
    m.larga = function () { geo.dispose(); mat.dispose(); }; return m;
  };
})(window.G);
