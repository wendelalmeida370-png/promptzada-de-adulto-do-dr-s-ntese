'use strict';
// ============================================================
//  Build3D: every real building in three dimensions. Each one
//  is drawn from what the world knows of it — its type, its
//  footprint and place (b.x, b.y, b.w, b.h), the style of the
//  people who built it (b.style → Arch.PAL: walls, roofs, trim),
//  the side its door opens to (Vg.door: where people come out),
//  how far its building has got (progress), how hurt it is (hp),
//  its crops, its graves — and on a stone base that meets the
//  slope, so nothing floats and nothing sinks. A small kit of
//  boxes, prisms, columns and cones, put into one geometry per
//  chunk. The city walls and gates, and the aqueducts, too.
// ============================================================
(function (G) {
  let N = G.N; const T = G.T, W = G.W;
  G.mapHooks.push(n => { N = n; });
  const B3 = G.Build3D = {};
  B3.chim = new Map(); G.worldHooks.push(() => B3.chim.clear()); // (the tops of the chimneys drawn: building id → [X, Y, Z])
  B3.tops = new Map(); G.worldHooks.push(() => B3.tops.clear()); // (how high each building's near picture reaches: id → Y)
  // (the panes that light up at night, for FX3D's light on the street: building id → [[X, Y, Z, out x, out z], ...] — kept by the
  // chunk that drew them, so a building gone takes its panes with it when its chunk is drawn again)
  B3.lamps = new Map(); const litOf = new Map(); G.worldHooks.push(() => { B3.lamps.clear(); litOf.clear(); });
  // (the trades of the people of each house — home id → roles: what lies about a home tells of who lives there, a fisher's nets,
  // a hunter's hide. Only read; made again when the world's clock or its people have changed)
  let rolesMap = null, rolesKey = ''; G.worldHooks.push(() => { rolesMap = null; rolesKey = ''; });
  B3.roles = function () {
    const S = G.S; const key = S.clock + ':' + S.villagers.size; if (rolesMap && key === rolesKey) return rolesMap;
    rolesMap = new Map(); rolesKey = key;
    for (const v of S.villagers.values()) { if (!v.home || !v.role) continue; let l = rolesMap.get(v.home); if (!l) rolesMap.set(v.home, l = []); if (!l.includes(v.role)) l.push(v.role); }
    return rolesMap;
  };
  let THREE = null, R3 = null, SH = null, glass = null, PM = null, IDM = null, PEG = null, PLANK = null, QUINA = null;
  const TAU = Math.PI * 2;
  B3.init = function (three, realm) {
    // (the window of the Antiquity is an opening — no glass, D-652, D-704 —: from out, what is seen in it is the dark of the room
    // behind, and at night its lamp; where the inside is drawn, the opening is open — the cut, as a door's — and the room and the
    // street are seen through it)
    THREE = three; R3 = realm; SH = realm.SH; glass = new THREE.MeshLambertMaterial({ color: WIN_DARK, emissive: 0xffb860, emissiveIntensity: 0 });
    PM = new THREE.Matrix4(); IDM = new THREE.Matrix4(); // (a slanted box's frame, and the frame of the sheets already in place)
    for (let k = 0; k < CUT_N; k++) { CUTU.a.value.push(new THREE.Vector3()); CUTU.b.value.push(new THREE.Vector3()); }
    for (let k = 0; k < EYE_N; k++) { EYEU.a.value.push(new THREE.Vector3()); EYEU.b.value.push(new THREE.Vector3()); }
    for (let k = 0; k < KEEP_N; k++) { KEEPU.a.value.push(new THREE.Vector3()); KEEPU.b.value.push(new THREE.Vector3()); } CUTU.lo.value = new THREE.Vector3(); CUTU.hi.value = new THREE.Vector3();
    for (let k = 0; k < 4; k++) { SUNKU.a.value.push(new THREE.Vector3()); SUNKU.b.value.push(new THREE.Vector3()); }
    // (a timber's end out of a gable: eight sides, its end chamfered — a purlin, a peg; open at its foot, in the wall)
    PEG = new THREE.LatheGeometry([[0.5, 0], [0.5, 0.88], [0.4, 1], [0, 1]].map(([r, y]) => new THREE.Vector2(r, y)), 8);
    // (a plank lying on the ground: a box standing on its base, without the underside nobody sees)
    { const bx = new THREE.BoxGeometry(1, 1, 1).toNonIndexed(); bx.translate(0, 0.5, 0); const p = bx.attributes.position.array, nn = bx.attributes.normal.array; const P = [], Nn = [];
      for (let k = 0; k < p.length; k += 9) { if (nn[k + 1] < -0.5) continue; for (let q = 0; q < 9; q++) { P.push(p[k + q]); Nn.push(nn[k + q]); } }
      PLANK = new THREE.BufferGeometry(); PLANK.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); PLANK.setAttribute('normal', new THREE.Float32BufferAttribute(Nn, 3)); bx.dispose(); }
    // (a room's corner gone round: a quarter of a hollow round, of radius one and height one, from the foot of one wall — along X — to the other's — along Z —, its face to the room)
    { const n = 7, P = [], Nn = [], q = k => { const a = Math.PI / 2 * k / n; return [1 - Math.sin(a), 1 - Math.cos(a), Math.sin(a), Math.cos(a)]; }; for (let k = 0; k < n; k++) { const u = q(k), v = q(k + 1); for (const [e, y] of [[u, 0], [u, 1], [v, 1], [u, 0], [v, 1], [v, 0]]) { P.push(e[0], y, e[1]); Nn.push(e[2], 0, e[3]); } }
      QUINA = new THREE.BufferGeometry(); QUINA.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); QUINA.setAttribute('normal', new THREE.Float32BufferAttribute(Nn, 3)); }
    glass.onBeforeCompile = sh => {
      // (each opening carries how dark its house is — aDark: 0 its lamp lit at night, 1 nobody awake behind it; B3.night keeps it)
      sh.vertexShader = 'attribute float aDark; varying float vDark; varying vec3 vGW;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vDark = aDark;')
        .replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\n vGW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
      // (and it gives way where the inside is drawn: the cut — the town's solid's own boxes)
      Object.assign(sh.uniforms, { uCutA: CUTU.a, uCutB: CUTU.b, uCutN: CUTU.n, uCutLo: CUTU.lo, uCutHi: CUTU.hi });
      sh.fragmentShader = 'varying float vDark; varying vec3 vGW;\nuniform vec3 uCutA[' + CUT_N + ']; uniform vec3 uCutB[' + CUT_N + ']; uniform int uCutN; uniform vec3 uCutLo; uniform vec3 uCutHi;\n' + sh.fragmentShader
        .replace('#include <clipping_planes_fragment>', CUTFRAG.replace(/vPP/g, 'vGW').replace('#ifdef M3CUT', '#if 1') + '#include <clipping_planes_fragment>')
        .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance *= (1.0 - vDark);');
    };
  };
  // ------------------------------ the surfaces: what walls and roofs are made of ------------------------------
  // (each point of a building carries a pattern — Geo.pat when it was put — and the solid material draws it on the
  // surface, in metres of the world: blocks of stone, planks, courses of tiles, straw, turf; the god's view draws the
  // same with its lines: the planks of a longhouse, the tile courses of a hip roof)
  // (13 'frame' is the half-timbered wall — plaster with its timbers; 'jamb' is the planed wood of a door's or a window's
  // frame. The stack's materials of the things of a town: a door's leaf (anchored: doorPat), wicker (a basket; 'wattle' the
  // same three times bigger: the fences and woven walls of the north), canvas, rope, linen. 30–33: the beam and the jamb lying
  // along X or Z, the picture turned so their grain runs with them — kit.box picks them for a lying piece)
  const PAT = B3.PAT = { plaster: 1, stone: 2, brick: 3, plankV: 4, plankH: 5, tile: 6, shingle: 7, thatch: 8, turf: 9, marble: 10, slab: 11, beam: 12, frame: 13, mud: 14, cloth: 15, soil: 16, rock: 17, bark: 18, iron: 19,
    door: 20, jamb: 21, wicker: 22, wattle: 23, canvas: 24, rope: 25, linen: 26, leather: 27, fur: 28, wool: 29, beamX: 30, beamZ: 31, jambX: 32, jambZ: 33,
    // (the other peoples' own stuff — A1's arte/mat_culturas.py: dressed stone, Roman roof tiles, Greek whitewash, painted wood,
    // sandstone, the Aztec's stucco and red volcanic stone; the Egyptian's mud brick is 'mud'. Until the stack has them, each draws
    // as the nearest it has)
    ashlar: 34, tegula: 35, whitewash: 36, painted: 37, sandstone: 38, stucco: 39, tezontle: 40,
    // (the insides' own — P1's arte/mat_dentro.py, D-703: the beaten earth of a house's floor, the boards, the fired tiles, the flags
    // swept clean, the Roman mosaic, the lime plaster of a room, the painted frieze (anchored at its foot: friso), the reed mat, the
    // rug; the stuff of the furniture and of what is on it — planed wood light and dark, bronze, glazed and bare clay. Until the
    // stack has them, each draws as the nearest it has)
    terra: 41, tabuado: 42, lajota: 43, lajes: 44, mosaico: 45, caiado: 46, friso: 47, esteira: 48, tapete: 49, madeira: 50, madeira2: 51, bronze: 52, vidrado: 53, barro: 54 };
  // a door's leaf with one leaf of the stack's door picture across its own width and from its own foot up (the patterns are
  // drawn in the world's metres: the shader is told where the leaf starts along the wall and up — each to 2 cm, modulo 4 m —
  // how wide it is, to 5 cm, and which of the picture's two leaves, hinged left or right; a flat varying keeps it exact).
  // X, Y0, Z: the middle of its foot in the world; o: the way it faces
  const DOORQ = 4194304;
  const WIN_DARK = 0x18130f; // (what is seen in a window from out by day: the dark of the room behind it, D-704)
  const doorPat = (X, Y0, Z, o, dw, leaf) => {
    const q = v => Math.round((((v % 4) + 4) % 4) / 0.02) % 200; const u0 = -o[1] * X + o[0] * Z - dw / 2;
    return DOORQ + q(u0) + 256 * (q(Y0) + 256 * (G.clamp(Math.round((dw - 0.6) / 0.05), 0, 15) + 16 * (leaf ? 1 : 0)));
  };
  B3.doorPat = doorPat;
  // a painted frieze along a room's wall, anchored at its foot: the picture's height is the band's (from Y0, its foot in the world,
  // to 2 cm, modulo 4 m; its height, 10 to 65 cm, to the centimetre) — the shader reads the band from them (D-703)
  const FRISOQ = 8388608;
  const frisoPat = (Y0, hh) => FRISOQ + Math.round((((Y0 % 4) + 4) % 4) / 0.02) % 200 + 256 * G.clamp(Math.round((hh - 0.1) / 0.01), 0, 55);
  B3.frisoPat = frisoPat;
  // an upright round thing — a column's shaft, a post, a jar —: its pattern with its own round, in quarters of a metre, so that the shader
  // lays the picture by the turn about its axis, a whole number of times round (L-2497: by the world's metres along a tangent that turns
  // with it, the picture ran hundreds of times too fast and came out in streaks, with a dashed line where it stood still)
  const RODAQ = 2097152;
  const rodaPat = (pat, r) => (pat > 0 && pat < 64 ? RODAQ + pat + 64 * G.clamp(Math.round(r * Math.PI * 2 / 0.25), 1, 32000) : pat);
  // a smooth sheet — a roof of turf or straw, swelling and sagging, an awning —: its pattern with the one plane it was laid in, its bearing in 128
  // parts of a turn and its pitch in 64 of half a turn. By each point's own turned normal, hundreds of metres from the world's corner, a finger of
  // swell carried the picture metres off: every thatch and every turf of the town came out flat, or in rings like a thumb's print (L-2945)
  const LENQ = 1048576;
  const lencolPat = (pat, n) => { if (!(pat > 0 && pat < 64)) return pat; const l = Math.hypot(n[0], n[1], n[2]) || 1, az = Math.round(Math.atan2(n[2], n[0]) / Math.PI * 64), al = Math.round(Math.asin(G.clamp(n[1] / l, -1, 1)) / Math.PI * 64); return LENQ + pat + 64 * ((az + 128) % 128) + 8192 * (al + 32); };
  B3.lencolPat = lencolPat;
  // (the paint of a house's own wall at a storey — its code and its colour —, as the day it was limed: what a tool's place on it is drawn with, D-1551)
  B3.paredeDe = function (b, plan, lv, y0) { const l = plan.levels.find(q => q.lv === lv); if (!l || !G.Casca3D) return null; const w = plan.walls.find(q => q.lv === lv && q.outer) || {}, K = { b, st: styleOf(b), y0 }, C0 = cascaOf(K); if (!C0) return null; K.casca = Object.assign({}, C0, { gasto: 0 }); const q = innerMat(K, w.mat || plan.shell.mat, l.y, w.h || 0); return G.Casca3D.e(q[0]) ? { pat: q[0], cor: q[1] } : null; };
  B3.rodaPat = rodaPat; B3.patOf = q => (q >= RODAQ && q < DOORQ ? (q - RODAQ) % 64 : q >= LENQ && q < RODAQ ? (q - LENQ) % 64 : q); // (the pattern itself, whatever it carries)
  // what each people builds with: the walls of a house, its base, its roofs
  const STUFF = {
    classico: { wall: 'frame', base: 'stone', tile: 'tile' }, grego: { wall: 'whitewash', base: 'marble', tile: 'tile' }, romano: { wall: 'plaster', base: 'ashlar', tile: 'tegula' },
    egipcio: { wall: 'mud', base: 'sandstone', tile: 'mud' }, asteca: { wall: 'stucco', base: 'tezontle', tile: 'thatch' }, nordico: { wall: 'plankV', base: 'stone', tile: 'shingle' },
  };
  const stuff = b => STUFF[styleOf(b)] || STUFF.classico;
  const PFRAG = `
uniform sampler2D uDet; varying vec3 vPP; varying vec3 vPN; flat varying float vPat; flat varying float vPA;
float pHash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float rodaU(float g, float n) { return n < 0.75 ? abs(g) * n : g * floor(n + 0.5); } // (L-2497)
vec3 pattern(float p, vec2 uv, vec3 wp, out vec2 bump) {
  bump = vec2(0.0);
  // (the other peoples' stuff, before the stack is in: drawn as its nearest — stone, tiles, plaster, planks)
  if (p == 34.0 || p == 38.0 || p == 40.0) p = 2.0; else if (p == 35.0) p = 6.0; else if (p == 36.0 || p == 39.0) p = 1.0; else if (p == 37.0) p = 4.0;
  else if (p == 41.0) p = 16.0; else if (p == 42.0) p = 5.0; else if (p == 43.0) p = 6.0; else if (p == 44.0 || p == 45.0) p = 11.0; else if (p == 46.0 || p == 47.0) p = 1.0;
  else if (p == 48.0) p = 22.0; else if (p == 49.0) p = 29.0; else if (p == 50.0 || p == 51.0) p = 21.0; else if (p == 52.0) p = 19.0; else if (p > 52.5 && p < 54.5) p = 0.0;
  vec4 d = texture2D(uDet, uv / 1.7); float big = texture2D(uDet, uv / 11.0).r; float huge = texture2D(uDet, uv / 31.0 + 0.3).r;
  // (the weather on every wall and roof: broad stains, a warmer or cooler patch, streaks the rain ran down)
  float streak = texture2D(uDet, vec2(uv.x * 0.45, uv.y * 0.035) + 0.17).r;
  vec3 wthr = vec3(0.93 + (huge - 0.5) * 0.24) * (1.0 - smoothstep(0.55, 0.8, streak) * 0.13) * mix(vec3(1.03, 1.0, 0.95), vec3(0.96, 0.99, 1.04), big);
  if (p == 1.0) {
    // (plaster: mottled, mended, worn through to the bricks here and there)
    float m = 0.93 + (d.g - 0.5) * 0.16 + (big - 0.5) * 0.22;
    float pk = texture2D(uDet, uv / 13.0 + 0.41).r * 0.75 + texture2D(uDet, uv / 3.1 + 0.2).g * 0.25; float here = step(0.56, texture2D(uDet, uv / 37.0 + 0.7).g);
    float hole = smoothstep(0.66, 0.69, pk) * here;
    vec2 q = uv / vec2(0.42, 0.19); q.x += 0.5 * mod(floor(q.y), 2.0); vec2 f = fract(q); float e = min(min(f.x, 1.0 - f.x) * 0.42, min(f.y, 1.0 - f.y) * 0.19);
    vec3 brick = mix(vec3(0.5, 0.4, 0.35), vec3(0.95, 0.66, 0.5) * (0.85 + pHash(floor(q)) * 0.3), smoothstep(0.012, 0.03, e));
    float rim = smoothstep(0.6, 0.66, pk) * here * (1.0 - hole);
    return mix(vec3(m) * wthr * (1.0 - rim * 0.2), brick, hole);
  }
  if (p == 2.0 || p == 3.0) {
    vec2 sz = p == 2.0 ? vec2(0.9, 0.5) : vec2(0.42, 0.19);
    vec2 q = uv / sz; q.x += 0.5 * mod(floor(q.y), 2.0) + (p == 2.0 ? (pHash(vec2(floor(q.y), 7.0)) - 0.5) * 0.4 : 0.0); vec2 f = fract(q);
    float e = min(min(f.x, 1.0 - f.x) * sz.x, min(f.y, 1.0 - f.y) * sz.y); float m = smoothstep(0.012, 0.032, e); float h = pHash(floor(q));
    bump = vec2(f.x < 0.5 ? -1.0 : 1.0, f.y < 0.5 ? -1.0 : 1.0) * (1.0 - smoothstep(0.0, 0.07, e)) * 0.35;
    // (each block its own: warmer or cooler, now and then a dark one; moss in the joints low on the wall)
    vec3 tn = mix(vec3(1.08, 1.0, 0.9), vec3(0.9, 0.97, 1.08), pHash(floor(q) + 3.1)) * (pHash(floor(q) + 8.3) > 0.9 ? 0.78 : 1.0);
    vec3 joint = mix(vec3(0.5), vec3(0.42, 0.5, 0.32), smoothstep(0.55, 0.75, big) * (p == 2.0 ? 1.0 : 0.3));
    return mix(joint, vec3(0.84 + h * 0.26) * tn, m) * (0.9 + d.g * 0.2) * wthr;
  }
  if (p == 4.0 || p == 5.0 || p == 12.0) {
    float w = p == 5.0 ? 0.3 : 0.24; float a = p == 5.0 ? uv.y : uv.x; float o = p == 5.0 ? uv.x : uv.y;
    float q = a / w; float f = fract(q); float h = pHash(vec2(floor(q), 3.0));
    float seam = p == 12.0 ? 1.0 : smoothstep(0.0, 0.07, f) * smoothstep(0.0, 0.07, 1.0 - f);
    float grain = 0.92 + 0.08 * sin(o * 7.0 + h * 20.0 + sin(o * 1.9 + h * 7.0) * 2.5) + (d.g - 0.5) * 0.08;
    bump = (p == 5.0 ? vec2(0.0, 1.0) : vec2(1.0, 0.0)) * (f - 0.5) * (p == 12.0 ? 0.0 : 0.3);
    // (a plank greyed by the years beside a fresher one; a knot here and there)
    vec3 tn = mix(vec3(1.08, 1.0, 0.9), vec3(0.86, 0.88, 0.92), h * h);
    vec2 kq = vec2(f, o / 0.9 + h * 7.0); vec2 kf = fract(kq) - 0.5; float knot = (1.0 - smoothstep(0.05, 0.12, length(kf * vec2(1.0, 2.8)))) * step(0.72, pHash(floor(kq) + vec2(h, 9.0)));
    return mix(vec3(0.52), vec3(0.84 + h * 0.24) * tn, seam) * grain * (1.0 - knot * 0.45) * wthr;
  }
  if (p == 6.0 || p == 7.0) {
    float rh = p == 6.0 ? 0.34 : 0.26; float rw = p == 6.0 ? 0.26 : 0.36;
    float r = uv.y / rh; float fr = fract(r); float row = floor(r);
    float x = uv.x / rw + (p == 7.0 ? 0.5 * mod(row, 2.0) : 0.0); float fx = fract(x); float h = pHash(vec2(floor(x), row));
    float sh = 0.62 + 0.38 * (1.0 - smoothstep(0.5, 1.0, fr));
    float lat = p == 6.0 ? 0.8 + 0.2 * sin(fx * 3.14159) : mix(0.72, 1.0, smoothstep(0.0, 0.06, fx) * smoothstep(0.0, 0.06, 1.0 - fx));
    bump = vec2(p == 6.0 ? cos(fx * 3.14159) * 0.4 : 0.0, (fr - 0.5) * 0.45);
    // (no two tiles alike, a darker one replaced now and then, moss creeping over the old ones)
    vec3 tn = (1.0 + (h - 0.5) * vec3(0.24, 0.13, 0.06)) * (pHash(vec2(floor(x), row) + 5.0) > 0.92 ? 0.76 : 1.0);
    tn = mix(tn, vec3(0.6, 0.76, 0.42), smoothstep(0.62, 0.78, texture2D(uDet, uv / 5.0 + 0.9).r) * 0.5);
    return vec3(sh * lat * (0.86 + h * 0.22) * (0.94 + d.g * 0.12)) * tn * wthr;
  }
  if (p == 8.0) {
    float r = uv.y / 0.42; float fr = fract(r + (pHash(vec2(floor(uv.x / 0.3), floor(r))) - 0.5) * 0.25);
    float st = texture2D(uDet, vec2(uv.x * 1.9, uv.y * 0.16)).r;
    bump = vec2(0.0, (fr - 0.5) * 0.4);
    return vec3((0.68 + 0.32 * (1.0 - smoothstep(0.45, 1.0, fr))) * (0.76 + st * 0.48)) * mix(vec3(1.05, 1.0, 0.9), vec3(0.84, 0.84, 0.8), big) * wthr;
  }
  if (p == 9.0) {
    // (turf: tufts in rows down the slope, dark in the hollows between them, patches gone straw-brown or mossy, a flower now
    // and then — never one flat green)
    float tuft = texture2D(uDet, vec2(uv.x / 2.4, uv.y / 6.0) + 0.31).r; float fine = texture2D(uDet, uv / 1.2 + 0.6).r;
    float blade = 0.58 + 0.5 * smoothstep(0.32, 0.7, tuft) + (fine - 0.5) * 0.3;
    float dry = smoothstep(0.52, 0.72, texture2D(uDet, uv / 7.0 + 0.13).a) * 0.8; float moss = smoothstep(0.5, 0.72, texture2D(uDet, uv / 5.0 + 0.77).a) * 0.6;
    vec3 c = mix(mix(vec3(0.8, 0.9, 0.64), vec3(1.1, 0.88, 0.56), dry), vec3(0.62, 0.78, 0.6), moss) * blade;
    vec2 fq = floor(uv * 3.0); float fl = step(0.97, pHash(fq)) * (1.0 - smoothstep(0.12, 0.26, length(fract(uv * 3.0) - 0.5)));
    c = mix(c, pHash(fq + 2.0) > 0.5 ? vec3(1.9, 1.75, 1.2) : vec3(1.7, 1.0, 1.45), fl);
    bump = vec2(tuft - 0.5, fine - 0.5) * 0.7;
    return c;
  }
  if (p == 10.0) { float v = sin(uv.x * 2.6 + uv.y * 1.3 + big * 9.0); return vec3(0.97 + 0.03 * v - smoothstep(0.95, 1.0, abs(v)) * 0.09) * mix(vec3(1.0), wthr, 0.5); }
  if (p == 11.0) {
    vec2 q = wp.xz / 1.1; q.x += 0.5 * mod(floor(q.y), 2.0); vec2 f = fract(q); float e = min(min(f.x, 1.0 - f.x), min(f.y, 1.0 - f.y));
    return vec3(mix(0.62, 0.88 + pHash(floor(q)) * 0.2, smoothstep(0.01, 0.04, e)) * (0.92 + d.g * 0.16)) * wthr;
  }
  if (p == 13.0) {
    float px = fract(uv.x / 1.35); float py = fract(wp.y / 1.25);
    float post = 1.0 - smoothstep(0.075, 0.1, min(px, 1.0 - px) * 1.35);
    float beam = 1.0 - smoothstep(0.06, 0.085, min(py, 1.0 - py) * 1.25);
    float br = 1.0 - smoothstep(0.05, 0.075, abs(px - py) * 1.2);
    float tim = max(max(post, beam), br * step(0.5, pHash(vec2(floor(uv.x / 1.35), floor(wp.y / 1.25)))));
    return mix(vec3(0.95 + (d.g - 0.5) * 0.12 + (big - 0.5) * 0.14) * wthr, vec3(0.3, 0.26, 0.22), tim);
  }
  if (p == 14.0) {
    vec2 q = uv / vec2(0.5, 0.25); q.x += 0.5 * mod(floor(q.y), 2.0); vec2 f = fract(q); float e = min(min(f.x, 1.0 - f.x) * 0.5, min(f.y, 1.0 - f.y) * 0.25);
    return vec3((0.9 + (d.g - 0.5) * 0.24 + (big - 0.5) * 0.22) * mix(0.88, 1.0, smoothstep(0.004, 0.02, e))) * wthr;
  }
  if (p == 15.0) return vec3(0.9 + 0.1 * sin(uv.x * 5.0));
  // (earth at the edge of a turf roof, a field stone, the bark of a log, iron: their grain only — the stack has the rest)
  if (p == 16.0) return vec3(0.82 + d.g * 0.3 + (big - 0.5) * 0.2);
  if (p == 17.0) return vec3(0.84 + d.r * 0.24 + (big - 0.5) * 0.24) * wthr;
  if (p == 18.0) { float gr = texture2D(uDet, vec2(uv.x * 2.2, uv.y * 0.25)).r; return vec3(0.7 + smoothstep(0.35, 0.65, gr) * 0.45); }
  if (p == 19.0) return vec3(0.9 + d.g * 0.2);
  // (the things' materials before the stack is in: a door, a jamb and lying timber as planed wood; wicker woven; cloth; rope)
  if (p == 20.0 || p == 21.0 || (p > 29.5 && p < 33.5)) return vec3(0.88 + 0.07 * sin(uv.x * 26.0 + d.g * 5.0) + (d.g - 0.5) * 0.1) * wthr;
  if (p == 22.0 || p == 23.0) { vec2 q = uv / (p == 22.0 ? 0.05 : 0.15); return vec3(0.8 + 0.2 * abs(sin(q.x * 3.14159 + step(0.5, fract(q.y)) * 1.57)) * (0.85 + 0.15 * sin(q.y * 6.28318))); }
  if (p == 24.0 || p == 26.0 || p == 29.0) return vec3(0.92 + 0.08 * sin(uv.x * 5.0) + (d.g - 0.5) * 0.08);
  if (p == 27.0 || p == 28.0) return vec3(0.86 + (d.g - 0.5) * 0.22 + (big - 0.5) * 0.12);
  if (p == 25.0) return vec3(0.82 + 0.18 * sin((uv.x + uv.y) * 40.0));
  return vec3(1.0);
}
// (the timbers of a framed wall: posts, rails and a brace now and then)
float frameMask(vec2 uv, vec3 wp) {
  float px = fract(uv.x / 1.35); float py = fract(wp.y / 1.25);
  float post = 1.0 - smoothstep(0.075, 0.1, min(px, 1.0 - px) * 1.35); float beam = 1.0 - smoothstep(0.06, 0.085, min(py, 1.0 - py) * 1.25);
  float br = 1.0 - smoothstep(0.05, 0.075, abs(px - py) * 1.2);
  return max(max(post, beam), br * step(0.5, pHash(vec2(floor(uv.x / 1.35), floor(wp.y / 1.25)))));
}
// (which picture of the stack each pattern reads: -1 keeps the drawn one — marble, cloth)
float m3layer(float p) {
  #ifdef M3_ADOBE
  if (p == 14.0) return M3_ADOBE;
  #endif
  if (p == 1.0 || p == 13.0 || p == 14.0) return M3_PLASTER; if (p == 2.0) return M3_STONE; if (p == 3.0) return M3_BRICK; if (p == 4.0) return M3_PLANKS;
  if (p == 5.0) return M3_PLANKSH; if (p == 6.0) return M3_TILE; if (p == 7.0) return M3_SHINGLE; if (p == 8.0) return M3_THATCH; if (p == 9.0) return M3_TURF;
  if (p == 11.0) return M3_SLAB; if (p == 12.0) return M3_BEAM;
  // (the ground's own pictures lent to buildings — only if the stack has them: a stack without one draws the old way)
  #ifdef M3_SOIL
  if (p == 16.0) return M3_SOIL;
  #endif
  #ifdef M3_ROCK
  if (p == 17.0) return M3_ROCK;
  #endif
  #ifdef M3_BARK
  if (p == 18.0) return M3_BARK;
  #endif
  if (p == 30.0 || p == 31.0) return M3_BEAM;
  // (the things' materials — each only if the stack has it)
  #ifdef M3_IRON
  if (p == 19.0) return M3_IRON;
  #endif
  #ifdef M3_DOOR
  if (p == 20.0) return M3_DOOR;
  #endif
  #ifdef M3_FRAME
  if (p == 21.0 || p == 32.0 || p == 33.0) return M3_FRAME;
  #endif
  #ifdef M3_WICKER
  if (p == 22.0 || p == 23.0) return M3_WICKER;
  #endif
  #ifdef M3_CANVAS
  if (p == 15.0 || p == 24.0) return M3_CANVAS;
  #endif
  #ifdef M3_ROPE
  if (p == 25.0) return M3_ROPE;
  #endif
  #ifdef M3_LINEN
  if (p == 26.0) return M3_LINEN;
  #endif
  #ifdef M3_LEATHER
  if (p == 27.0) return M3_LEATHER;
  #endif
  #ifdef M3_FUR
  if (p == 28.0) return M3_FUR;
  #endif
  #ifdef M3_WOOL
  if (p == 29.0) return M3_WOOL;
  #endif
  #ifdef M3_MARBLE
  if (p == 10.0) return M3_MARBLE;
  #endif
  #ifdef M3_ASHLAR
  if (p == 34.0) return M3_ASHLAR;
  #endif
  #ifdef M3_TEGULA
  if (p == 35.0) return M3_TEGULA;
  #endif
  #ifdef M3_WHITEWASH
  if (p == 36.0) return M3_WHITEWASH;
  #endif
  #ifdef M3_PAINTED
  if (p == 37.0) return M3_PAINTED;
  #endif
  #ifdef M3_SANDSTONE
  if (p == 38.0) return M3_SANDSTONE;
  #endif
  #ifdef M3_STUCCO
  if (p == 39.0) return M3_STUCCO;
  #endif
  #ifdef M3_TEZONTLE
  if (p == 40.0) return M3_TEZONTLE;
  #endif
  if (p == 34.0 || p == 38.0 || p == 40.0) return M3_STONE; if (p == 35.0) return M3_TILE; if (p == 36.0 || p == 39.0) return M3_PLASTER; if (p == 37.0) return M3_PLANKS;
  #ifdef M3_TERRA
  if (p == 41.0) return M3_TERRA; if (p == 42.0) return M3_TABUADO; if (p == 43.0) return M3_LAJOTA; if (p == 44.0) return M3_LAJES; if (p == 45.0) return M3_MOSAICO;
  if (p == 46.0) return M3_CAIADO; if (p == 47.0) return M3_FRISO; if (p == 48.0) return M3_ESTEIRA; if (p == 49.0) return M3_TAPETE; if (p == 50.0) return M3_MADEIRA;
  if (p == 51.0) return M3_MADEIRA2; if (p == 52.0) return M3_BRONZE; if (p == 53.0) return M3_VIDRADO; if (p == 54.0) return M3_BARRO;
  #endif
  if (p == 41.0) return M3_DIRT; if (p == 42.0) return M3_PLANKSH; if (p == 43.0) return M3_TILE; if (p == 44.0 || p == 45.0) return M3_SLAB; if (p == 46.0 || p == 47.0) return M3_PLASTER;
  return -1.0;
}
// (the sheen of an inside's surface, the Alta's and the Ultra's — D-706: the waxed wood, the polished floor, the bronze, the glaze; the
// plaster, the earth and the cloth dull)
float m3spec(float p) {
  if (p == 52.0) return 1.0; if (p == 53.0) return 0.85; if (p == 50.0 || p == 51.0 || p == 37.0) return 0.42; if (p == 42.0 || p == 5.0 || p == 4.0 || p == 21.0 || (p > 29.5 && p < 33.5)) return 0.3;
  if (p == 44.0 || p == 45.0 || p == 10.0 || p == 43.0) return 0.32; if (p == 19.0) return 0.5; if (p == 54.0 || p == 6.0) return 0.12; return 0.03;
}
float m3scale(float p) {
  #ifdef M3S_ADOBE
  if (p == 14.0) return M3S_ADOBE;
  #endif
  if (p == 1.0 || p == 13.0 || p == 14.0) return M3S_PLASTER; if (p == 2.0) return M3S_STONE; if (p == 3.0) return M3S_BRICK; if (p == 4.0) return M3S_PLANKS;
  if (p == 5.0) return M3S_PLANKSH; if (p == 6.0) return M3S_TILE; if (p == 7.0) return M3S_SHINGLE; if (p == 8.0) return M3S_THATCH; if (p == 9.0) return M3S_TURF;
  if (p == 11.0) return M3S_SLAB; if (p == 12.0 || p == 30.0 || p == 31.0) return M3S_BEAM;
  #ifdef M3S_SOIL
  if (p == 16.0) return M3S_SOIL * 2.0;
  #endif
  #ifdef M3S_ROCK
  if (p == 17.0) return M3S_ROCK * 3.0;
  #endif
  #ifdef M3S_BARK
  if (p == 18.0) return M3S_BARK;
  #endif
  #ifdef M3S_IRON
  if (p == 19.0) return M3S_IRON;
  #endif
  #ifdef M3S_DOOR
  if (p == 20.0) return M3S_DOOR;
  #endif
  #ifdef M3S_FRAME
  if (p == 21.0 || p == 32.0 || p == 33.0) return M3S_FRAME;
  #endif
  #ifdef M3S_WICKER
  if (p == 22.0) return M3S_WICKER; if (p == 23.0) return M3S_WICKER / 3.0;
  #endif
  #ifdef M3S_CANVAS
  if (p == 15.0 || p == 24.0) return M3S_CANVAS;
  #endif
  #ifdef M3S_ROPE
  if (p == 25.0) return M3S_ROPE;
  #endif
  #ifdef M3S_LINEN
  if (p == 26.0) return M3S_LINEN;
  #endif
  #ifdef M3S_LEATHER
  if (p == 27.0) return M3S_LEATHER;
  #endif
  #ifdef M3S_FUR
  if (p == 28.0) return M3S_FUR;
  #endif
  #ifdef M3S_WOOL
  if (p == 29.0) return M3S_WOOL;
  #endif
  #ifdef M3S_MARBLE
  if (p == 10.0) return M3S_MARBLE;
  #endif
  #ifdef M3S_ASHLAR
  if (p == 34.0) return M3S_ASHLAR;
  #endif
  #ifdef M3S_TEGULA
  if (p == 35.0) return M3S_TEGULA;
  #endif
  #ifdef M3S_WHITEWASH
  if (p == 36.0) return M3S_WHITEWASH;
  #endif
  #ifdef M3S_PAINTED
  if (p == 37.0) return M3S_PAINTED;
  #endif
  #ifdef M3S_SANDSTONE
  if (p == 38.0) return M3S_SANDSTONE;
  #endif
  #ifdef M3S_STUCCO
  if (p == 39.0) return M3S_STUCCO;
  #endif
  #ifdef M3S_TEZONTLE
  if (p == 40.0) return M3S_TEZONTLE;
  #endif
  if (p == 34.0 || p == 38.0 || p == 40.0) return M3S_STONE; if (p == 35.0) return M3S_TILE; if (p == 36.0 || p == 39.0) return M3S_PLASTER; if (p == 37.0) return M3S_PLANKS;
  #ifdef M3S_TERRA
  if (p == 41.0) return M3S_TERRA; if (p == 42.0) return M3S_TABUADO; if (p == 43.0) return M3S_LAJOTA; if (p == 44.0) return M3S_LAJES; if (p == 45.0) return M3S_MOSAICO;
  if (p == 46.0) return M3S_CAIADO; if (p == 47.0) return M3S_FRISO; if (p == 48.0) return M3S_ESTEIRA; if (p == 49.0) return M3S_TAPETE; if (p == 50.0) return M3S_MADEIRA;
  if (p == 51.0) return M3S_MADEIRA2; if (p == 52.0) return M3S_BRONZE; if (p == 53.0) return M3S_VIDRADO; if (p == 54.0) return M3S_BARRO;
  #endif
  if (p == 41.0) return M3S_DIRT; if (p == 42.0) return M3S_PLANKSH; if (p == 43.0) return M3S_TILE; if (p == 44.0 || p == 45.0) return M3S_SLAB; if (p == 46.0 || p == 47.0) return M3S_PLASTER;
  return 1.0;
}
`;
  // the solid material learns to draw the patterns (and fades them far away, where they would only shimmer)
  // (the cut — M3CUT, the town's solid material: what stands in the boxes the inside drawn takes is not drawn; the box round
  // them all first, so the rest of the town pays one test)
  // (as many boxes as the cut holds: the doors, the arches and — the window being an opening, D-704 — the windows of the three insides
  // drawn, the court, a yard's pieces, the eye's own box of the front P4)
  const CUT_N = 32;
  const EYE_N = 8; // (the eye's own boxes the inside's material gives way in: the camera's, up to six, and B3.eyeBox's)
  // (and the eye's own box — the front P4's quarta parede, G.Cam3D.cutBox, given by B3.eyeBox —: the inside's material gives way in it
  // too, so the wall behind the body is not drawn between the eye and the room: M3EYE, the inside's only — the town's own cut holds the
  // doors of the outside, the inside keeps its reveals and its leaves there)
  // (the furniture and the decoration — M3FADE, their own material: never cut by the eye, L-1872 —: in the eye's boxes a weave of
  // holes, the screen's noise, the same pixels from frame to frame; never in the boxes of the pieces the body sits on and
  // uses — Cam3D.keepBoxes: the stool, the table at it and what stands on it. Two fifths of it left at two metres and a half from the
  // eye, and less the nearer it is, none at one: a bookcase at the eye's own nose filled half the screen of a phone with dots, L-2482.
  // The box of a noble wall cut whole, the last ones — from uEyeF on —, weaves only what is near the eye: a bench along the far end of
  // it stands as it is, L-2635)
  const KEEP_N = 4;
  // (and what stands out of a wall — the frame of a hole, its sill, the poles of a shack: the only planed wood, stucco and bark of an inside's shell — goes with its wall: the box of a wall ends 4 cm before its face, and a sill a hand deep hung in the air
  // before the eye. M3SAI: the shell's own material, whose vPat says what a point is of. vPC: the point of the world as vPP is, but never read outside its triangle: the underside of a sill at the eye's own height, seen edge-on, covers
  // samples of a pixel and not its middle, and vPP there is metres away, out of every box — a thread of light right across the room)
  // (and what hangs on a wall that gave way — a shelf with what is on it, the pegs, a lamp in its bracket — goes with it whole: a piece whose own place, vOrg, is higher than a table and within a hand of the box of a wall. uEyeP: which of the boxes are walls, a bit
  // each — Cam3D's .parede —; the line from the eye to the body hides nothing whole, it only weaves. B3.vaiComParede says the same to who draws its flame: L-2904s)
  const PENDE = [0.2, 0.85];
  const EYEFRAG = `#ifdef M3EYE
  vec3 eS = vec3(0.0), eQ = vPP;
  #ifdef M3SAI
  eQ = vPC;
  { float eP = floor(vPat + 0.5); if (eP == ${PAT.bark}.0 || eP == ${PAT.jamb}.0 || eP == ${PAT.jambX}.0 || eP == ${PAT.jambZ}.0 || eP == ${PAT.stucco}.0) eS = vec3(0.17, 0.0, 0.17); }
  #endif
  for (int i = 0; i < ${EYE_N}; i++) { if (i >= uEyeN) break; vec3 ea = uEyeA[i] - eS, eb = uEyeB[i] + eS; if (eQ.x > ea.x && eQ.y > ea.y && eQ.z > ea.z && eQ.x < eb.x && eQ.y < eb.y && eQ.z < eb.z) discard; }
  #endif
  #ifdef M3FADE
  #ifdef M3SAI
  for (int i = 0; i < ${EYE_N}; i++) { if (i >= uEyeN) break; if (((uEyeP >> i) & 1) == 0) continue; vec3 ea = uEyeA[i] - vec3(${PENDE[0]}, ${-PENDE[1]}, ${PENDE[0]}), eb = uEyeB[i] + vec3(${PENDE[0]}, 0.3, ${PENDE[0]}); if (vOrg.x > ea.x && vOrg.y > ea.y && vOrg.z > ea.z && vOrg.x < eb.x && vOrg.y < eb.y && vOrg.z < eb.z) discard; }
  #endif
  { float fD = distance(vPP, cameraPosition), fK = 1.0; for (int i = 0; i < ${EYE_N}; i++) { if (i >= uEyeN) break; bool fN = i >= uEyeF; if (fN && fD > 2.4) break; vec3 ea = uEyeA[i], eb = uEyeB[i]; if (vPP.x > ea.x && vPP.y > ea.y && vPP.z > ea.z && vPP.x < eb.x && vPP.y < eb.y && vPP.z < eb.z) { fK = smoothstep(1.0, 2.4, fD) * (fN ? 1.0 : 0.4); break; } }
    if (fK < 1.0) { bool fKeep = false; for (int j = 0; j < ${KEEP_N}; j++) { if (j >= uKeepN) break; vec3 ka = uKeepA[j], kb = uKeepB[j]; if (vPP.x > ka.x && vPP.y > ka.y && vPP.z > ka.z && vPP.x < kb.x && vPP.y < kb.y && vPP.z < kb.z) { fKeep = true; break; } }
      if (!fKeep && fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) >= fK) discard; } }
  #endif
  `;
  const CASCAFRAG = G.Casca3D ? `if (vPat > ${G.Casca3D.BASE - 1}.0) { vec3 cn = normalize(vPN), ct = abs(cn.y) > 0.92 ? vec3(1.0, 0.0, 0.0) : normalize(vec3(-cn.z, 0.0, cn.x)), cu = abs(cn.y) > 0.92 ? vec3(0.0, 0.0, 1.0) : normalize(cross(cn, ct)); if (cu.y < 0.0) cu = -cu;
          vec3 cA; vec2 cR; cascaTinta(vPat, vPP, cn, ct, length(vViewPosition), diffuseColor.rgb, cA, cR, caB); diffuseColor.rgb = cA; normal = normalize(normal + (viewMatrix * vec4(ct * cR.x + cu * cR.y, 0.0)).xyz); pp = 0.0; }` : '';
  const CUTFRAG = `#ifdef M3CUT
  if (uCutN > 0 && vPP.x > uCutLo.x && vPP.y > uCutLo.y && vPP.z > uCutLo.z && vPP.x < uCutHi.x && vPP.y < uCutHi.y && vPP.z < uCutHi.z) {
    for (int i = 0; i < ${CUT_N}; i++) { if (i >= uCutN) break; vec3 ca = uCutA[i], cb = uCutB[i]; if (vPP.x > ca.x && vPP.y > ca.y && vPP.z > ca.z && vPP.x < cb.x && vPP.y < cb.y && vPP.z < cb.z) discard; }
  }
  #endif
  `;
  // (the eye's boxes and their reading, for the noble material — G.Nobre3D: its walls and its ceilings give way as the shell does, M3EYE, its
  // furniture stands in a weave, M3FADE; the varying vPP, the point in the world, is the material's own to write)
  B3.eyeGLSL = () => ({ u: { uEyeA: EYEU.a, uEyeB: EYEU.b, uEyeN: EYEU.n, uEyeF: EYEU.f, uKeepA: KEEPU.a, uKeepB: KEEPU.b, uKeepN: KEEPU.n }, pars: `uniform vec3 uEyeA[${EYE_N}]; uniform vec3 uEyeB[${EYE_N}]; uniform int uEyeN; uniform int uEyeF; uniform vec3 uKeepA[${KEEP_N}]; uniform vec3 uKeepB[${KEEP_N}]; uniform int uKeepN;\n`, frag: EYEFRAG });
  B3.dress = function (mat) {
    mat.onBeforeCompile = sh => {
      sh.uniforms.uDet = { value: G.Ground3D.detail() }; Object.assign(sh.uniforms, G.Ground3D.U3());
      if (G.Agua3D && mat === (G.Realm.mats && G.Realm.mats().solid)) { Object.assign(sh.uniforms, G.Agua3D.wetU()); sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n' + G.Agua3D.solidGLSL()).replace('#include <opaque_fragment>', 'outgoingLight += gAgSheen;\n#include <opaque_fragment>'); } // (21c: the rain wets the roofs and the walls out of doors)
      Object.assign(sh.uniforms, { uCutA: CUTU.a, uCutB: CUTU.b, uCutN: CUTU.n, uCutLo: CUTU.lo, uCutHi: CUTU.hi, uEyeA: EYEU.a, uEyeB: EYEU.b, uEyeN: EYEU.n, uEyeF: EYEU.f, uEyeP: EYEU.p, uKeepA: KEEPU.a, uKeepB: KEEPU.b, uKeepN: KEEPU.n }); if (G.Casca3D) Object.assign(sh.uniforms, G.Casca3D.lumesU(THREE));
      // (the world's place of a point — a piece drawn as one of many, the furniture of an inside (Movel3D, D-712): its own frame first,
      // then the object's; its normal through the instance as three's own normal is, the stretch undone —, and with M3UV its own
      // coordinates in metres, so a piece's grain runs along it: the leg of a table, the board of a bench, D-709)
      // (and, with the insides' high pictures — M3HI, P8 —, a piece of furniture reads them by its own uv too: vM3hi says it is one)
      sh.vertexShader = 'attribute float aP; varying vec3 vPP; varying vec3 vPN; flat varying float vPat; flat varying float vPA;\n#ifdef M3FADE\nflat varying vec3 vOrg;\n#endif\n#ifdef M3EYE\ncentroid varying vec3 vPC;\n#endif\n#ifdef M3UV\nvarying vec2 vM3uv;\n#endif\n#ifdef M3HI\nvarying vec2 vM3hu; flat varying float vM3hi;\n#endif\n' + sh.vertexShader.replace('#include <worldpos_vertex>', `#include <worldpos_vertex>
 #ifdef USE_INSTANCING
 mat3 pIM = mat3(instanceMatrix); vec3 pIN = objectNormal / vec3(dot(pIM[0], pIM[0]), dot(pIM[1], pIM[1]), dot(pIM[2], pIM[2]));
 vPP = (modelMatrix * instanceMatrix * vec4(transformed, 1.0)).xyz; vPN = normalize(mat3(modelMatrix) * (pIM * pIN));
 vec3 pIX = mat3(modelMatrix) * pIM[0]; vPA = atan(pIX.z, pIX.x);
 #ifdef M3HI
 vM3hu = uv; vM3hi = 1.0;
 #endif
 #ifdef M3FADE
 vOrg = (modelMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
 #endif
 #else
 #ifdef M3FADE
 vOrg = vec3(0.0, -1e5, 0.0);
 #endif
 vPP = (modelMatrix * vec4(transformed, 1.0)).xyz; vPN = normalize(mat3(modelMatrix) * objectNormal);
 vPA = -9.0;
 #ifdef M3HI
 vM3hu = vec2(0.0); vM3hi = 0.0;
 #endif
 #endif
 vPat = aP;
 #ifdef M3EYE
 vPC = vPP;
 #endif
 #ifdef M3UV
 vM3uv = uv;
 #endif
`);
      if (G.Ground3D.hiU) Object.assign(sh.uniforms, G.Ground3D.hiU());
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n#ifdef M3FADE\nflat varying vec3 vOrg;\n#endif\n#ifdef M3EYE\ncentroid varying vec3 vPC;\n#endif\n#ifdef M3UV\nvarying vec2 vM3uv;\n#endif\n#ifdef M3HI\nvarying vec2 vM3hu; flat varying float vM3hi;\n#endif\n#ifdef M3CUT\nuniform vec3 uCutA[' + CUT_N + ']; uniform vec3 uCutB[' + CUT_N + ']; uniform int uCutN; uniform vec3 uCutLo; uniform vec3 uCutHi;\n#endif\n#if defined(M3EYE) || defined(M3FADE)\nuniform vec3 uEyeA[' + EYE_N + ']; uniform vec3 uEyeB[' + EYE_N + ']; uniform int uEyeN; uniform int uEyeF; uniform int uEyeP;\n#endif\n#ifdef M3FADE\nuniform vec3 uKeepA[' + KEEP_N + ']; uniform vec3 uKeepB[' + KEEP_N + ']; uniform int uKeepN;\n#endif\n' + [G.Ground3D.texGLSL(), PFRAG, G.Casca3D ? '#define CASCAON\n' + G.Casca3D.glsl() : '', G.Ground3D.hiGLSL ? G.Ground3D.hiGLSL(PAT) : ''].join('\n'))
        .replace('#include <clipping_planes_fragment>', CUTFRAG + '#define M3SAI\n' + EYEFRAG + '#include <clipping_planes_fragment>').replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        float pp = vPat > 8388607.0 ? vPat : floor(vPat + 0.5); // (over 2^23 a half added to an odd number rounds to the even one beside it: the anchor of a frieze stood 2 cm off — L-2940)
        #ifdef M3SPEC
        float m3shin = shininess; float hSpec = 1.0; // (the sheen's sharpness and strength: the high pictures' roughness sets them — P8)
        #endif
        // (an anchored frieze — Build3D.frisoPat: its foot and its height)
        float fY = -1.0, fH = 1.0;
        if (pp > ${FRISOQ - 0.5} && pp < ${FRISOQ + DOORQ}.0) { float q = pp - ${FRISOQ}.0; fY = mod(q, 256.0) * 0.02; fH = 0.1 + floor(q / 256.0) * 0.01; pp = 47.0; }
        // (an anchored door — Build3D.doorPat: where its leaf starts along the wall and up, its width, which leaf of the picture)
        vec4 dA = vec4(0.0);
        if (pp > ${DOORQ - 0.5} && pp < ${FRISOQ - 0.5}) { float q = pp - ${DOORQ}.0; dA.x = mod(q, 256.0) * 0.02; q = floor(q / 256.0); dA.y = mod(q, 256.0) * 0.02; q = floor(q / 256.0); dA.z = 0.6 + mod(q, 16.0) * 0.05; dA.w = floor(q / 16.0); pp = 20.0; }
        // (a round thing's — Build3D.rodaPat: its own round, in metres)
        float rC = 0.0;
        if (pp > ${RODAQ - 0.5} && pp < ${DOORQ - 0.5}) { float q = pp - ${RODAQ}.0; pp = mod(q, 64.0); rC = floor(q / 64.0) * 0.25; }
        // (a sheet's — Build3D.lencolPat: the plane it was laid in, one for all its points)
        vec3 pL = vec3(0.0);
        if (pp > ${LENQ - 0.5} && pp < ${RODAQ - 0.5}) { float q = pp - ${LENQ}.0; pp = mod(q, 64.0); q = floor(q / 64.0); float la = mod(q, 128.0) * 0.049087385, lh = (floor(q / 128.0) - 32.0) * 0.049087385; pL = vec3(cos(la) * cos(lh), sin(lh), sin(la) * cos(lh)); }
        // (the shell of a house, as the hands of its people make it — its walls, its beaten earth, what lies over its joists: G.Casca3D, D-1530.
        // By the point of the world alone, no picture: every quality has it. Its codes are over the friezes': each kind reads its own and no other)
        float caB = -1.0;
        ${CASCAFRAG}
        #ifdef NOPAT
        pp = 0.0;
        #endif
        if (pp > 0.5) {
          vec3 pn = normalize(vPN), pf = dot(pL, pL) > 0.5 ? pL : pn; vec3 pt = abs(pf.y) > 0.92 ? vec3(1.0, 0.0, 0.0) : normalize(vec3(-pf.z, 0.0, pf.x)); vec3 pb = normalize(cross(pf, pt)); if (pb.y < 0.0) pb = -pb;
          // (what is woven — a mat, a cloth, a basket — runs along the sides of its own piece, as the loom made it, never by the way its face is turned: on a
          // mat with a belly the thread went round with the slope, and drew eyes on it like the ones of a finger — L-2959f)
          if (vPA > -8.0 && rC <= 0.0 && (pp == 22.0 || pp == 24.0 || pp == 26.0 || pp == 29.0 || pp == 48.0 || pp == 49.0)) {
            vec3 ax = vec3(cos(vPA), 0.0, sin(vPA)), az = vec3(-ax.z, 0.0, ax.x); bool deita = abs(pn.y) > 0.6;
            pt = deita || abs(dot(pn, az)) >= abs(dot(pn, ax)) ? ax : az; pb = deita ? az : vec3(0.0, 1.0, 0.0);
          }
          vec2 puv = vec2(dot(vPP, pt), dot(vPP, pb));
          #ifdef M3UV
          puv = vM3uv;
          #endif
          // (round: how far about its axis, -0.5 to 0.5, or 0 to 1 where that one breaks — a whole number of pictures round, both read the
          // same —; a slender one, too small for a whole picture, takes its share of it there and back: rodaU)
          float giro = 0.0, gsg = 1.0; if (abs(pn.y) > 0.92) rC = 0.0;
          if (rC > 0.0) { float g1 = atan(pn.z, pn.x) / 6.2831853; gsg = g1 < 0.0 ? -1.0 : 1.0; giro = fwidth(g1) > 0.5 ? fract(g1) : g1; puv.x = giro * rC; if (pb.y < 0.97) puv.y = vPP.y / max(0.2, pb.y); } // (a round slope, a cone's: down it by its height — its own way down turns with it)
          vec2 bump; vec3 pk = pattern(pp, puv, vPP, bump);
          float fade = 1.0 - smoothstep(30.0, 90.0, length(vViewPosition));
          // (the material's picture once the stack is in — mipmapped, so it never shimmers far off; roofs read down the slope)
          float L = m3layer(pp);
          #ifdef M3HI
          // (the insides' own pictures, high — P8, D-773: on the Alta and the Ultra, once a material is in. Its brightness and its hue
          // over the world's colour, its relief by its normal, its sheen by its roughness; a piece of furniture by its own uv along its
          // grain, the relief by the frame of that uv; where it has no grid — the plaster, the earth, the clay — the repeat broken by a
          // second read, shifted, blended in; and over all a broad patch lighter or darker, rougher or smoother: the eye never finds
          // the picture's edge). A mat's reeds run along its own sides, as every woven thing's here above, never by the furniture's uv:
          // a mat with a belly is a fan of faces, and its reeds were a star of yellow and black (L-2959s)
          int hk = m3hiOf(pp); bool hp = vM3hi > 0.5; if (hp && hk >= 0) hk = m3hiPiece(hk); vec4 hA, hS; m3hiInfo(hk, hA, hS);
          if (hk >= 0 && hA.w > 0.5 && dA.z <= 0.0) {
            bool hturn = !hp && ((pp > 29.5 && pp < 33.5 && (abs(pn.y) < 0.92 || mod(pp, 2.0) < 0.5)) || m3hiTurn(pp));
            vec2 hm = hp && !(pp == 48.0 && vPA > -8.0 && rC <= 0.0) ? vM3hu : puv; vec2 hu = (hturn ? hm.yx : hm) * hS.xy; vec2 hv = hm;
            if (rC > 0.0 && !hp) { hv.x = (pn.x + pn.z) * rC * 0.16; float n = rC * (hturn ? hS.y : hS.x), u1 = rodaU(giro, n); if (n >= 0.75) gsg = 1.0; if (hturn) hu.y = u1; else hu.x = u1; }
            if (fY >= 0.0) hu.y = clamp((mod(vPP.y - fY + 0.5, 4.0) - 0.5) / fH, 0.004, 0.996);
            float lum, rgh; vec2 nxy, ch; m3hiRead(hA, hu, lum, nxy, rgh, ch);
            if (hS.z > 0.5) { float bw = smoothstep(0.3, 0.7, m3hiN(hv * 0.55 + 7.3));
              if (bw > 0.004) { float l2, r2; vec2 n2, c2; m3hiRead(hA, hu + vec2(0.437, 0.291), l2, n2, r2, c2); float vn = inversesqrt((1.0 - bw) * (1.0 - bw) + bw * bw);
                lum = max(0.05, 1.0 + ((lum - 1.0) * (1.0 - bw) + (l2 - 1.0) * bw) * vn); nxy = (nxy * (1.0 - bw) + n2 * bw) * vn; rgh = mix(rgh, r2, bw); ch = mix(ch, c2, bw); } }
            float mv = m3hiN(hv * 0.21 + 3.1) * 0.6 + m3hiN(hv * 0.53 + 1.7) * 0.4;
            lum *= 0.9 + mv * 0.2; rgh = clamp(rgh + (mv - 0.5) * 0.16, 0.04, 1.0);
            pk = lum * vec3(ch.x, (1.0 - 0.2126 * ch.x - 0.0722 * ch.y) / 0.7152, ch.y) * 0.94;
            if (pp == 13.0 && uTexOn > 0.5) { float fm = frameMask(puv, vPP); vec4 tb = m3raw(M3_BEAM, puv * M3S_BEAM); pk = mix(pk, m3col(tb) * 0.34, fm); nxy *= 1.0 - fm; }
            diffuseColor.rgb *= pk;
            vec3 hT = pt, hB = pb;
            if (hp) { vec3 q1 = dFdx(vPP), q2 = dFdy(vPP); vec2 s1 = dFdx(hm), s2 = dFdy(hm); vec3 q2p = cross(q2, pn), q1p = cross(pn, q1);
              vec3 T = q2p * s1.x + q1p * s2.x, B = q2p * s1.y + q1p * s2.y; float im = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-12)); hT = T * im; hB = B * im; }
            if (hturn) nxy = nxy.yx; if (rC > 0.0) nxy.x *= gsg;
            float hz = sqrt(max(0.0, 1.0 - dot(nxy, nxy)));
            normal = normalize(normal * mix(1.0, hz, fade) + (viewMatrix * vec4(hT * nxy.x + hB * nxy.y, 0.0)).xyz * fade); bump = vec2(0.0);
            #ifdef M3SPEC
            float hg = 1.0 - rgh; hSpec = 0.75 + 1.25 * hg; m3shin = mix(10.0, 64.0, hg); // (round the pattern's own sheen of before: the joint duller, the worn face brighter)
            #endif
          } else
          #endif
          if (uTexOn > 0.5 && L >= 0.0) {
            bool roof = (pp > 5.5 && pp < 9.5) || pp == 35.0; vec2 tu = puv * m3scale(pp); if (roof) tu.y = -tu.y;
            // (a lying beam or jamb — along X: 30, 32; along Z: 31, 33 — its grain level on every upright face, and along it on top)
            bool turn = pp > 29.5 && pp < 33.5 && (abs(pn.y) < 0.92 || mod(pp, 2.0) < 0.5);
            if (turn) tu = tu.yx;
            if (rC > 0.0) { float n = rC * m3scale(pp); tu.x = rodaU(giro, n); if (n >= 0.75) gsg = 1.0; }
            // (an anchored door: one leaf of the picture across its own width, from its foot up)
            vec2 ts = vec2(m3scale(pp));
            // (half a metre of slack before the start: the 2 cm the anchor is rounded to never wraps round to the far edge)
            if (dA.z > 0.0) { tu = vec2((dA.w + clamp((mod(puv.x - dA.x + 0.5, 4.0) - 0.5) / dA.z, 0.004, 0.996)) * 0.5, (mod(puv.y - dA.y + 0.5, 4.0) - 0.5) * ts.y); ts.x = 0.5 / dA.z; }
            if (fY >= 0.0) { tu.y = clamp((mod(vPP.y - fY + 0.5, 4.0) - 0.5) / fH, 0.004, 0.996); ts.y = 1.0 / fH; }
            vec4 tx = m3raw(L, tu); pk = m3col(tx) * 0.94;
            if (pp == 13.0) { vec4 tb = m3raw(M3_BEAM, puv * M3S_BEAM); pk = mix(pk, m3col(tb) * 0.34, frameMask(puv, vPP)); }
            vec2 sl = m3slope(L, tu, tx.a); if (roof) sl.y = -sl.y; if (turn) sl = sl.yx; if (rC > 0.0) sl.x *= gsg;
            bump = -sl * ts * 0.03;
            diffuseColor.rgb *= pk;
          } else diffuseColor.rgb *= mix(vec3(0.88), pk, fade);
          #ifdef CASCAON
          // (a coat of lime or of stucco stands out by the palm that laid it — the hollows and the strokes of the walls inside, G.Casca3D —, and hardly by its photograph's own relief: under a torch beside it that one swelled into worms and blisters, the same on every wall of the street: L-2946e)
          if (pp == 1.0 || pp == 36.0 || pp == 39.0) { bump *= 0.14; float pe = 1.0 - smoothstep(9.0, 20.0, length(vViewPosition));
            if (pe > 0.0 && rC <= 0.0) { const float e = 0.012; float h0 = cAlto(puv, 1.0); bump -= vec2(cAlto(puv + vec2(e, 0.0), 1.0) - h0, cAlto(puv + vec2(0.0, e), 1.0) - h0) / e * 1.2 * pe; } }
          #endif
          normal = normalize(normal + (viewMatrix * vec4(pt * bump.x + pb * bump.y, 0.0)).xyz * fade);
          #ifdef M3SPEC
          specularStrength = m3spec(pp) * hSpec;
          #endif
        }
        #ifdef M3SPEC
        else specularStrength = caB < 0.0 ? 0.15 : caB;
        #endif
        #ifdef AGUA_WET
        aguaWetSolid(diffuseColor.rgb, vPP, vPN, uAgSky); // (21c: the rain that wets)
        #endif`);
      // (the Phong's sheen as sharp as the high picture's roughness says: the chunk's own line, the shininess the dress set — P8)
      if (sh.fragmentShader.includes('#include <lights_phong_fragment>')) sh.fragmentShader = sh.fragmentShader.replace('#include <lights_phong_fragment>', THREE.ShaderChunk.lights_phong_fragment.replace('material.specularShininess = shininess;', '#ifdef M3SPEC\nmaterial.specularShininess = m3shin;\n#else\nmaterial.specularShininess = shininess;\n#endif'));
    };
    mat.needsUpdate = true;
  };
  B3.glassMat = () => glass;
  // (the plants on a building — the grass of a turf roof, the pots of a terrace, a field's crop — give way in the town's cut like its walls and its panes: a
  // material of their own, the grass of the world pays nothing. Left whole, the tufts of a Nordic eave hung before the eye at the door, green spikes in the
  // air, the log they grow on cut away: L-2904t)
  B3.plantMat = M => {
    const m = M.clone();
    m.onBeforeCompile = (sh, rn) => {
      M.onBeforeCompile(sh, rn); Object.assign(sh.uniforms, { uCutA: CUTU.a, uCutB: CUTU.b, uCutN: CUTU.n, uCutLo: CUTU.lo, uCutHi: CUTU.hi });
      sh.vertexShader = 'varying vec3 vGW;\n' + sh.vertexShader.replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\n vGW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
      sh.fragmentShader = 'varying vec3 vGW;\nuniform vec3 uCutA[' + CUT_N + ']; uniform vec3 uCutB[' + CUT_N + ']; uniform int uCutN; uniform vec3 uCutLo; uniform vec3 uCutHi;\n' + sh.fragmentShader
        .replace('#include <clipping_planes_fragment>', CUTFRAG.replace(/vPP/g, 'vGW').replace('#ifdef M3CUT', '#if 1') + '#include <clipping_planes_fragment>');
    };
    return m;
  };
  // (the windows light up at night: the hour's light, only seen)
  B3.night = k => { if (glass) glass.emissiveIntensity = k * 0.9; if (k > 0.02) { const t = performance.now(); if (t - paneT > 250 || t < paneT) { paneT = t; B3.paneStep(); } } };
  // the panes of the chunks drawn near, by building: a window is lit at night only with someone awake behind it (G.Atmos.lit,
  // D-164) — each pane's own mark (aDark) set again when its house wakes or goes to sleep; nothing drawn again for it. Kept
  // by the geometry they are in: gone with it. Only seen
  const GLASS = new Set(); let paneT = 0; G.worldHooks.push(() => { GLASS.clear(); paneT = 0; });
  function litGeo(geo, panes) {
    const at = new THREE.BufferAttribute(new Float32Array(geo.attributes.position.count), 1); at.setUsage(THREE.DynamicDrawUsage); geo.setAttribute('aDark', at);
    const rec = { geo, panes, dark: new Map() }; geo.userData.panes = panes; GLASS.add(rec); geo.addEventListener('dispose', () => GLASS.delete(rec));
    paneSet(rec);
  }
  function paneSet(rec) {
    const S = G.S, At = G.Atmos, P = rec.panes, at = rec.geo.attributes.aDark, A = at.array; let any = false;
    for (let k = 0; k < P.length; k += 3) {
      const b = S.buildings.get(P[k]); const d = At && At.lit && b && !At.lit(b) ? 1 : 0; if (rec.dark.get(P[k]) === d) continue;
      rec.dark.set(P[k], d); A.fill(d, P[k + 1], P[k + 2]); any = true;
    }
    if (any) at.needsUpdate = true;
  }
  B3.paneStep = () => { for (const rec of GLASS) paneSet(rec); };
  B3.panes = () => [...GLASS]; // (for the proofs: each near picture's panes — its geometry, [building, first point, past the last]…, who is dark)
  const TL = () => G.Space.TILE, HM = () => G.Space.HM;
  // (a home is painted with the earths dug beside any town — the red one, the yellow one —, with lime and soot, or its wood is left as it came: the blue and the green of the
  // palettes are the powders of a far trade, and the world has no source of them yet. The Greek's blue door and shutters, the turquoise of the Nile's and of the Aztec's stood on the poorest hut:
  // D-1539b. Which of them, by the building's id. The seats of who rules, the temples and the halls of the town keep their palette: they pay the far trade)
  const ALMAGRE = [150, 68, 48], OCRE = [180, 134, 76], CRUA = [116, 90, 64], PALT = new Map();
  const terra = (c, st, r) => (c[0] >= c[1] && c[1] >= c[2] - 6 ? (c[0] > 1.7 * c[1] ? mixc(c, ALMAGRE, 0.7) : c) : st === 'asteca' || st === 'egipcio' ? OCRE : r < 0.5 ? ALMAGRE : r < 0.78 ? OCRE : CRUA); // (red over green over blue: an earth, a wood, a soot; a red too pure for one is the almagre)
  function palTerra(P, st, b) { const r = hv0(b, 861), k = st + (r < 0.5 ? 0 : r < 0.78 ? 1 : 2); let q = PALT.get(k); if (q) return q; q = Object.assign({}, P);
    for (const n of ['trim', 'trim2', 'door']) if (P[n]) q[n] = '#' + terra(rgbOf(P[n]), st, r).map(v => Math.round(v).toString(16).padStart(2, '0')).join(''); PALT.set(k, q); return q; }
  const palOf = b => { const P = G.Arch && G.Arch.PAL || {}; const st = b.style || ((G.Fac.ofSet ? G.Fac.ofSet(b.set) : null) || {}).civ || 'classico'; if (b.type && !NOBLE[b.type] && (P[st] || P.classico)) return palTerra(P[st] || P.classico, P[st] ? st : 'classico', b); return P[st] || P.classico || { wl: '#efe2c4', wr: '#d2c19e', base: ['#8a8478', '#6f6a60', '#a09a8e'], roof: ['#b85a3c', '#94452d', '#7a3826'], gable: '#dccba6', trim: '#6b4a30', win: '#2f3a48', door: '#5a3b25', kind: 'gable' }; };
  const styleOf = b => b.style || ((G.Fac.ofSet ? G.Fac.ofSet(b.set) : null) || {}).civ || 'classico';
  const dim = (c, f) => { const r = typeof c === 'string' ? G.hex2rgb(c) : c; return [r[0] * f, r[1] * f, r[2] * f]; };
  // what grows in a window's box — by the house's id: poppies, roses, daisies —: short leaves in tufts, and the heads over them on their stems. at(a, d) = its earth, a along the wall, d outward from the box's middle. (Six
  // flags of paper, drawn in two places: L-2963)
  const TERRA_VASO = [74, 56, 40];
  function flores(K, at, ww, k) {
    const fl = [[168, 46, 38], [200, 108, 126], [228, 222, 204]][Math.floor(K.hv(125 + k) * 3)], n = Math.max(4, Math.round(ww / 0.075)), R = G.Realm;
    for (let q = 0; q < n; q++) { const u = K.hv(140 + k * 16 + q), at2 = (a, d) => { const e = at(((q + 0.5) / n - 0.5) * (ww - 0.04) + a, d); return [K.x0 + e[0], K.y0 + e[1], K.z0 + e[2]]; }, [X, Y, Z] = at2(0, 0.05);
      for (let i = 0; i < 7; i++) { const g = i * 0.9 + q * 2.1 + u, h = 0.075 + ((i * 5 + q * 3) % 7) * 0.012, [tx, , tz] = at2(Math.cos(g) * 0.055, 0.062 + Math.sin(g) * 0.04); K.gp.blade(X, Y, Z, 0.05, g + 1.57, tx, Y + h, tz, [46, 78, 36], [96, 136, 62], 0.2); }
      for (const e of q % 3 ? [0] : [-1, 1]) { const H = 0.095 + ((u * 7 + e * 0.5 + 1) % 1) * 0.05, [hx, , hz] = at2(e * 0.022 + (u - 0.5) * 0.03, 0.06), w = 0.034 + u * 0.012; K.gp.blade(X, Y, Z, 0.018, q, hx, Y + H, hz, [58, 90, 42], [84, 118, 54], 0.3);
        K.g.put(R.SH.sph, R.mat(hx, Y + H, hz, q, w, w * 0.78, w), K.c(fl.map(v => Math.min(255, v * (0.86 + u * 0.24))))); if (fl[1] > 200) K.g.put(R.SH.ico0, R.mat(hx, Y + H + w * 0.3, hz, q, w * 0.45, w * 0.3, w * 0.45), K.c([214, 160, 54])); } }
  }
  const rgbOf = c => (typeof c === 'string' ? G.hex2rgb(c) : c);
  const mixc = (a, b, t) => { a = rgbOf(a); b = rgbOf(b); return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; };
  // (a colour calmed: less saturated (sat) and darker (val) — the palette's bright paint as weathered stuff has it)
  const calm = (c, sat, val) => { c = rgbOf(c); const l = c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11; return [G.clamp((l + (c[0] - l) * sat) * val, 0, 255), G.clamp((l + (c[1] - l) * sat) * val, 0, 255), G.clamp((l + (c[2] - l) * sat) * val, 0, 255)]; };
  // (a colour to a step of 3: the colours of a sheet repeat, and the colour cache keeps up)
  const qc = c => [Math.round(G.clamp(c[0], 0, 255) / 3) * 3, Math.round(G.clamp(c[1], 0, 255) / 3) * 3, Math.round(G.clamp(c[2], 0, 255) / 3) * 3];
  // soft noise over the world's metres: the patches of moss and dry turf, the damp, the stains — the same at every visit
  function vnoise(x, z, s) {
    const xi = Math.floor(x), zi = Math.floor(z), fx = x - xi, fz = z - zi; const u = fx * fx * (3 - 2 * fx), v = fz * fz * (3 - 2 * fz);
    const h = (a, b) => G.hash((a * 73856093) ^ (b * 19349663) ^ (s * 83492791));
    const a = h(xi, zi), b = h(xi + 1, zi), c = h(xi, zi + 1), d = h(xi + 1, zi + 1);
    return (a + (b - a) * u) * (1 - v) + (c + (d - c) * u) * v;
  }
  // (heights of the buildings, in metres: the camera and the far picture use them too)
  // (a type with a form, G.Forma, stands as high as its form: maravilha, monument, estatua — the others by this table)
  const HEIGHT = { hut: 4.4, house: 5.2, sobrado: 8.4, insula: 14, quarteirao: 15, barraco: 3, storehouse: 6.5, armazem: 7, celeiro: 7, workshop: 5.5, forja: 6, olaria: 5, tecelagem: 5.5, ourives: 5.5, perolaria: 5, sericultura: 5, acougue: 5, temple: 10, monument: 13, estatua: 7, palacio: 14, paco: 12, administracao: 9, coletoria: 7, biblioteca: 9, teatro: 7, banhos: 7, cadeia: 6, quartel: 6, torre: 12, taverna: 7.5, mercado: 3.2, feira: 3, mercado_negro: 3, doca: 1.2, mina: 4, apiario: 1.6, curral: 1.4, estabulo: 5, cercado: 1.5, farm: 1, horta: 0.8, plantacao: 1.2, vinhedo: 1.8, pomar: 4, well: 2.6, campfire: 0.6, cemetery: 1.2, praca: 3, aqueduto: 7, ruin: 2.5 };
  // (the form of a building — its type's in its people's style —, or null: the shell, or the kit's own shapes, are its form)
  const formOf = b => (G.Forma && G.Forma.has(b.type, styleOf(b), b.w) ? G.Forma.of(b.type, styleOf(b), b.w) : null);
  const heightOf = b => { const F = formOf(b); return F ? F.top : HEIGHT[b.type] || 5; };
  B3.height = heightOf;
  B3.formOf = formOf; // (for the proofs)
  // (is a building drawn by its form — for the proofs: its kit's form with no shell, an open shell's (the square's), or a shell
  // raised on the form's body; a shell of a plan's family from before its form is drawn as that shell)
  B3.byForm = b => { if (!formOf(b)) return false; const S = B3.shellOf(b); return !S || S.shell.kind === 'aberta' || !!bodyForm(b) || !!riskForm(b); };

  // ------------------------------ the kit ------------------------------
  // (everything in metres, from the corner of the footprint: a building is a little world of its own, then put in place)
  function kit(g, b, gp, gq, fine) {
    const L = TL(); const x0 = b.x * L, z0 = b.y * L, w = b.w * L, d = b.h * L;
    // the ground under the footprint: the base stands on the lowest point and reaches the highest
    // (the floor: a house stands on a plinth, as the god's view draws it; a field, a fence, a square lies on the ground — L-105;
    // the body's feet read the same: Space.plinth)
    const { lo, hi, y0 } = G.Space.plinth(b);
    g.ao = () => lo; // (its walls darken toward the ground)
    // (and the grime of its years where nobody cares for the walls, a little darker: G.Atmos.wear)
    const worn = b.built ? wornBy(b) : null; const hvw = [-1, -1];
    const P = palOf(b); const hurt = inteiro(b); const soot = B3.fuligem(b) * (worn ? 1 - worn.grime * 0.12 : 1);
    const c = cc => (soot < 1 ? (typeof cc === 'function' ? (X, Y, Z, a, b2, d2) => dim(cc(X, Y, Z, a, b2, d2), soot) : dim(cc, soot)) : cc);
    const K = {
      g, b, P, L, x0, z0, w, d, y0, lo, hi, st: styleOf(b), cx: x0 + w / 2, cz: z0 + d / 2, c, built: b.built, prog: b.built ? 1 : G.clamp(b.progress || 0, 0, 1), hurt,
      gp: gp || R3.Geo(), gq: gq || R3.WGeo(), // (the plants that sway, and the water of a paddy)
      // (a beam or a jamb lying down — longer across than up — takes its turned picture, the grain along it)
      box(x, y, z, sx, sy, sz, col, ry) { const p = g.pat; if (!ry && (p === 12 || p === 21) && Math.max(sx, sz) > sy * 1.3) g.pat = (p === 12 ? 30 : 32) + (sz > sx ? 1 : 0);
        g.put(SH.box, R3.mat(x0 + x, y0 + y, z0 + z, ry || 0, sx, sy, sz), c(col)); g.pat = p; },
      cyl(x, y, z, r, h, col, top) { const p = g.pat; g.pat = rodaPat(p, r); g.put(r > 0.2 && h > 1 ? SH.fuste : SH.cyl, R3.mat(x0 + x, y0 + y, z0 + z, 0, r * 2, h, r * 2), c(col)); g.pat = p; void top; },
      cone(x, y, z, r, h, col) { const p = g.pat; g.pat = rodaPat(p, r); g.put(SH.cone, R3.mat(x0 + x, y0 + y, z0 + z, 0, r * 2, h, r * 2), c(col)); g.pat = p; },
      sph(x, y, z, r, col, sy) { g.put(SH.sph, R3.mat(x0 + x, y0 + y, z0 + z, 0, r * 2, (sy || r) * 2, r * 2), c(col)); },
      gable(x, y, z, sx, h, sz, col, alongZ) { g.put(SH.gable, R3.mat(x0 + x, y0 + y, z0 + z, alongZ ? Math.PI / 2 : 0, alongZ ? sz : sx, h, alongZ ? sx : sz), c(col)); },
      hip(x, y, z, sx, h, sz, col) { g.put(SH.hip, R3.mat(x0 + x, y0 + y, z0 + z, 0, sx, h, sz), c(col)); },
      // a box turned on its own axes (ry, then rx, then rz), its base at (x, y, z)
      rbox(x, y, z, sx, sy, sz, col, ry, rx, rz) { g.put(SH.box, R3.mat(x0 + x, y0 + y, z0 + z, ry || 0, sx, sy, sz, rx || 0, rz || 0), c(col)); },
      // a triangle (and a quad) in the building's frame, turned to face 'out' (a direction), so it is seen from outside
      tri(a, b2, d2, col, out) { const A = [x0 + a[0], y0 + a[1], z0 + a[2]], B = [x0 + b2[0], y0 + b2[1], z0 + b2[2]], D = [x0 + d2[0], y0 + d2[1], z0 + d2[2]];
        const ux = B[0] - A[0], uy = B[1] - A[1], uz = B[2] - A[2], vx = D[0] - A[0], vy = D[1] - A[1], vz = D[2] - A[2]; const n = [uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx];
        if (out && n[0] * out[0] + n[1] * out[1] + n[2] * out[2] < 0) g.tri(A, D, B, c(col)); else g.tri(A, B, D, c(col)); },
      quad(a, b2, d2, e, col, out) { K.tri(a, b2, d2, col, out); K.tri(a, d2, e, col, out); },
      // (a triangle with a colour at each corner)
      tri3(a, b2, d2, ca, cb, cd, out) { const A = [x0 + a[0], y0 + a[1], z0 + a[2]], B = [x0 + b2[0], y0 + b2[1], z0 + b2[2]], D = [x0 + d2[0], y0 + d2[1], z0 + d2[2]];
        const ux = B[0] - A[0], uy = B[1] - A[1], uz = B[2] - A[2], vx = D[0] - A[0], vy = D[1] - A[1], vz = D[2] - A[2];
        if (out && (uy * vz - uz * vy) * out[0] + (uz * vx - ux * vz) * out[1] + (ux * vy - uy * vx) * out[2] < 0) g.tri(A, D, B, c(ca), c(cd), c(cb)); else g.tri(A, B, D, c(ca), c(cb), c(cd)); },
      // the pattern of what is put next (Build3D.PAT, or a code: an anchored door), and back to plain after fn
      as(pat, fn) { const o = g.pat; g.pat = typeof pat === 'number' ? pat : PAT[pat] || 0; fn(); g.pat = o; },
      // the house's own dice: the same house is always the same house (its id, never chance)
      hv: k => (k === 3 || k === 4 ? (hvw[k - 3] < 0 ? (hvw[k - 3] = hvOf(b, k)) : hvw[k - 3]) : hvOf(b, k)),
      // a slanted box: its base's middle at o, u its length, v its height, w its depth (vectors in metres) — boards that
      // follow a slope, braces, rafters
      para(o, u, v, w, col) {
        const s = (u[1] * v[2] - u[2] * v[1]) * w[0] + (u[2] * v[0] - u[0] * v[2]) * w[1] + (u[0] * v[1] - u[1] * v[0]) * w[2] < 0 ? -1 : 1; // (never a mirror: its faces would turn inside out)
        PM.set(u[0], v[0], w[0] * s, x0 + o[0], u[1], v[1], w[1] * s, y0 + o[1], u[2], v[2], w[2] * s, z0 + o[2], 0, 0, 0, 1); g.put(SH.box, PM, c(col));
      },
      // a board along the line from a to b (its middle), wv across it and tv through it (whole widths)
      bar(a, b2, wv, tv, col) { K.para([(a[0] + b2[0] - wv[0]) / 2, (a[1] + b2[1] - wv[1]) / 2, (a[2] + b2[2] - wv[2]) / 2], [b2[0] - a[0], b2[1] - a[1], b2[2] - a[2]], wv, tv, col); },
      // a log, a round post or a rail from a to b, r its radius (r2: squashed, the second way round)
      log(a, b2, r, col, r2, geo) {
        const d = [b2[0] - a[0], b2[1] - a[1], b2[2] - a[2]]; const l = Math.hypot(d[0], d[1], d[2]) || 1;
        let e1 = Math.abs(d[1]) / l > 0.9 ? [1, 0, 0] : [-d[2], 0, d[0]]; const l1 = Math.hypot(e1[0], e1[1], e1[2]) || 1; e1 = [e1[0] / l1, e1[1] / l1, e1[2] / l1];
        let e2 = [(d[1] * e1[2] - d[2] * e1[1]) / l, (d[2] * e1[0] - d[0] * e1[2]) / l, (d[0] * e1[1] - d[1] * e1[0]) / l];
        if ((e1[1] * d[2] - e1[2] * d[1]) * e2[0] + (e1[2] * d[0] - e1[0] * d[2]) * e2[1] + (e1[0] * d[1] - e1[1] * d[0]) * e2[2] < 0) e2 = [-e2[0], -e2[1], -e2[2]];
        const ra = r * 2, rb = (r2 || r) * 2; PM.set(e1[0] * ra, d[0], e2[0] * rb, x0 + a[0], e1[1] * ra, d[1], e2[1] * rb, y0 + a[1], e1[2] * ra, d[2], e2[2] * rb, z0 + a[2], 0, 0, 0, 1); g.put(geo || SH.cyl, PM, c(col));
      },
      // (a timber's end from a, in the wall, out to b: eight sides, chamfered at b)
      peg(a, b2, r, col) { K.log(a, b2, r, col, r, PEG || SH.cyl); },
      // a smooth sheet: a grid of points (nu + 1 across, nv + 1 down, row after row), its normals rounded between them,
      // seen from 'out'; col a colour or a function of the point and its normal (patches of moss, a damp edge)
      sheet(Pp, nu, nv, col, out) {
        const n1 = nu + 1; const NN = new Float32Array(n1 * (nv + 1) * 3);
        for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
          const a = Pp[j * n1 + Math.max(0, i - 1)], b2 = Pp[j * n1 + Math.min(nu, i + 1)], e = Pp[Math.max(0, j - 1) * n1 + i], f = Pp[Math.min(nv, j + 1) * n1 + i];
          const ux = b2[0] - a[0], uy = b2[1] - a[1], uz = b2[2] - a[2], vx = f[0] - e[0], vy = f[1] - e[1], vz = f[2] - e[2];
          const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz) || 1; const q = (j * n1 + i) * 3; NN[q] = nx / l; NN[q + 1] = ny / l; NN[q + 2] = nz / l;
        }
        const mq = ((nv >> 1) * n1 + (nu >> 1)) * 3; const flip = !!out && NN[mq] * out[0] + NN[mq + 1] * out[1] + NN[mq + 2] * out[2] < 0; const sg = flip ? -1 : 1;
        const pos = new Float32Array(nu * nv * 18), nor = new Float32Array(nu * nv * 18); let k = 0;
        const push = (i, j) => { const p = Pp[j * n1 + i], q = (j * n1 + i) * 3; pos[k] = x0 + p[0]; pos[k + 1] = y0 + p[1]; pos[k + 2] = z0 + p[2]; nor[k] = NN[q] * sg; nor[k + 1] = NN[q + 1] * sg; nor[k + 2] = NN[q + 2] * sg; k += 3; };
        for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {
          if (!flip) { push(i, j); push(i + 1, j); push(i + 1, j + 1); push(i, j); push(i + 1, j + 1); push(i, j + 1); }
          else { push(i, j); push(i + 1, j + 1); push(i + 1, j); push(i, j); push(i, j + 1); push(i + 1, j + 1); }
        }
        const p0 = g.pat; g.pat = lencolPat(p0, [NN[mq] * sg, NN[mq + 1] * sg, NN[mq + 2] * sg]);
        g.put({ attributes: { position: { array: pos }, normal: { array: nor } }, index: null }, IDM, typeof col === 'function' ? (X, Y, Z, a, b2, d2) => c(col(X, Y, Z, a, b2, d2)) : c(col)); g.pat = p0;
      },
      // (detail that only the closer qualities carry: hinges, hooks, battens)
      fine: fine !== undefined ? !!fine : !!(R3.Q && R3.Q().detail),
      lit: null, // (while a chunk is drawn near: the panes that light up at night — B3.lamps)
      // the base: stone from the lowest ground up to the floor (on a slope it shows; on flat ground it is a step) — under
      // the whole lot, unless the building laid its own footing of stones under its walls (footed)
      footed: false,
      plinth() { if (!BASELESS[b.type]) K.as(stuff(b).base, () => g.put(SH.box, R3.mat(x0 + w / 2, lo - 0.2, z0 + d / 2, 0, w - 0.2, y0 - lo + 0.2, d - 0.2), c(P.base ? P.base[0] : '#8a8478'))); },
      // the podium of a bigger step (D-120: the lot's drop under its floor, up to 4.5 m): dressed stone in the people's colours —
      // courses every 0.75 m of the world's height, blocks of 2 m from each side's west or north end, each course half a block on
      // from the one under it, each block its tone (the house's dice), the mortar dark behind them at the joints and at the foot;
      // each face down to the ground drawn along it; the coping a hand out in the stone's top colour; its top. The god's view lays
      // the same (V's render.js)
      terrace() {
        const base = P.base || ['#8a8478', '#6f6a60', '#a09a8e']; const m = 0.1, COP = 0.33, CH = 0.75, BL = 2.0; const r = [m, m, w - m, d - m];
        const mortar = dim(rgbOf(base[1]), 0.5), top = rgbOf(base[2]), stone = rgbOf(base[0]);
        let any = false;
        K.as(stuff(b).base, () => {
          ['N', 'E', 'S', 'W'].forEach((sd, si) => {
            const ax = sd === 'N' || sd === 'S', o = sd === 'N' ? [0, -1] : sd === 'S' ? [0, 1] : sd === 'W' ? [-1, 0] : [1, 0]; const out = [o[0], 0, o[1]];
            const line = sd === 'N' ? r[1] : sd === 'S' ? r[3] : sd === 'W' ? r[0] : r[2], u0 = ax ? r[0] : r[1], len = ax ? r[2] - r[0] : r[3] - r[1];
            const Pt = (u, y, n) => (ax ? [u0 + u, y, line + o[1] * n] : [line + o[0] * n, y, u0 + u]);
            const gyAt = u => { const p = Pt(u, 0, 0.15); return K.gy(p[0], p[2]); }; // (the street's ground just out of the face)
            // (the mortar behind, in strips of half a metre, from under the ground to the coping)
            const ns = Math.max(1, Math.ceil(len / 0.5)); let low = 0;
            for (let k = 0; k < ns; k++) { const a = len * k / ns, b2 = len * (k + 1) / ns; const ga = gyAt(a), gb = gyAt(b2); low = Math.min(low, ga, gb); if (Math.min(ga, gb) >= -COP) continue;
              K.quad(Pt(a, ga - 0.25, 0), Pt(b2, gb - 0.25, 0), Pt(b2, -COP, 0), Pt(a, -COP, 0), mortar, out); }
            if (low >= -0.02) return; // (no drop along this side: no stone shows — the ground there is the floor's)
            any = true;
            // (the courses, the world's: their blocks in front of the mortar, the joints between them)
            const k0 = Math.floor((y0 + low) / CH), k1 = Math.floor((y0 - COP - 1e-6) / CH);
            for (let k = k0; k <= k1; k++) {
              const yc0 = k * CH - y0, yc1 = Math.min((k + 1) * CH - y0, -COP); if (yc1 <= yc0 + 0.02) continue;
              const off = (k & 1) ? BL / 2 : 0; const cuts = [0]; for (let u = off; u < len; u += BL) if (u > 0.05 && u < len - 0.05) cuts.push(u); cuts.push(len);
              for (let j = 0; j + 1 < cuts.length; j++) { const a = cuts[j], b2 = cuts[j + 1]; const ga = gyAt(a), gb = gyAt(b2); if (ga >= yc1 - 0.02 && gb >= yc1 - 0.02) continue;
                const ba = Math.max(yc0 + 0.02, ga - 0.05), bb = Math.max(yc0 + 0.02, gb - 0.05), tn = 0.88 + 0.16 * K.hv(400 + ((si * 7919 + (k & 1023) * 131 + j * 17) % 5000));
                K.quad(Pt(a + 0.02, Math.min(ba, yc1 - 0.02), 0.012), Pt(b2 - 0.02, Math.min(bb, yc1 - 0.02), 0.012), Pt(b2 - 0.02, yc1 - 0.02, 0.012), Pt(a + 0.02, yc1 - 0.02, 0.012), dim(stone, tn), out); }
            }
            // (the coping: a hand out, round the corner, its lip on top)
            K.quad(Pt(-0.04, -COP, 0.04), Pt(len + 0.04, -COP, 0.04), Pt(len + 0.04, 0.006, 0.04), Pt(-0.04, 0.006, 0.04), top, out);
            K.quad(Pt(-0.04, 0.006, 0), Pt(len + 0.04, 0.006, 0), Pt(len + 0.04, 0.006, 0.04), Pt(-0.04, 0.006, 0.04), top, UP);
            K.quad(Pt(-0.04, -COP, 0.04), Pt(len + 0.04, -COP, 0.04), Pt(len + 0.04, -COP, 0), Pt(-0.04, -COP, 0), dim(top, 0.7), DOWN);
          });
          // (its top a hair over the floor's height: where the lot is flat the ground is the top, and no stone is laid)
          if (any) K.quad([r[0], 0.006, r[1]], [r[2], 0.006, r[1]], [r[2], 0.006, r[3]], [r[0], 0.006, r[3]], dim(top, 0.92), UP);
        });
      },
      // (the local height of the ground at a point of the lot: what stands outside the walls of a footed house stands on it —
      // the ground as its mesh draws it, so what lies on it lies on what is seen: drawnAt)
      gy: (x, z) => drawnAt(Math.min(N - 0.001, (x0 + x) / L), Math.min(N - 0.001, (z0 + z) / L)) - y0,
    };
    return K;
  }
  const BASELESS = G.Space.BASELESS;
  // (a bigger step of a type's ladder — its lot more than the type's classic one: D-106 — stands on its podium of dressed stone,
  // D-120; the others on the plinth of before, unless on their own footing — a form's base, a house's stones)
  const bigStep = b => { const d = G.BDEF[b.type]; return !!d && !G.Space.baseless(b) && b.w > (d.w || 1); };
  B3.bigStep = bigStep;
  function baseOf(K) { if (bigStep(K.b)) K.terrace(); else if (!K.footed) K.plinth(); }
  // a building drawn whole: its type's shapes, then its base (the plinth under the lot, unless it stands on its own footing),
  // then what lies about it (Props3D: only seen, and only where the machine carries detail)
  function draw(g, gw, K, props) {
    const S = B3.shellOf(K.b);
    if (S && !K.b.built && K.b.upgradeFrom) upgrading(g, gw, K, S);
    else if (S) shellHouse(g, gw, K, S); else { const f = KIT[K.b.type]; if (f) f(g, gw, K); else house(g, gw, K); }
    baseOf(K);
    if (props && K.fine && G.Props3D && K.prog >= 1) G.Props3D.into(K);
  }
  // (stones laid round a footing: courses from the floor down to the ground, each stone its own size and tone — the
  // house's id, not chance; the core behind them reaches below the lowest ground)
  function footing(K, x, z, sx, sz, dressed, ring, body) {
    const P = K.P; const base = P.base || ['#8a8478', '#6f6a60', '#a09a8e']; K.footed = true; // (dressed: squared blocks in even courses, as the classical lands lay them — for who can pay a mason; of the poorest home, stones of the field: portal)
    // (body: the house an annex leans on — the shell's rectangle —: on the annex's side against it no face and no stones, which
    // stood into the house below its floor, and into its cellar there: the hut#3289 of the metropole, L-492)
    const against = (px, pz) => !!body && px > body[0] + 1e-3 && px < body[2] - 1e-3 && pz > body[1] + 1e-3 && pz < body[3] - 1e-3;
    // (ring: a building drawn from its shell stands on the faces of its footing and its top's ledge round the walls — never a
    // block under its floor: a cellar is there)
    if (ring) { const lo = K.lo - K.y0 - 0.2; const c0 = dim(base[1], 0.78), c1 = dim(base[1], 0.86); const R = [x - sx / 2, z - sz / 2, x + sx / 2, z + sz / 2], RR = [R[0] - 0.04, R[1] - 0.04, R[2] + 0.04, R[3] + 0.04];
      K.as('stone', () => { for (const sd of ['N', 'E', 'S', 'W']) { const F = rside(RR, sd); const mid = F.P((F.u0 + F.u1) / 2, 0, 0.06); if (against(mid[0], mid[2])) continue; K.quad(F.P(F.u0, lo, 0), F.P(F.u1, lo, 0), F.P(F.u1, 0, 0), F.P(F.u0, 0, 0), c0, F.out); }
        for (const r of cutRect(RR, [R])) flatQ(K, r, 0, c1, 1); }); }
    else K.as('stone', () => K.box(x, K.lo - K.y0 - 0.2, z, sx + 0.08, K.y0 - K.lo + 0.2, sz + 0.08, dim(base[1], 0.78)));
    if (!K.fine) return;
    // (an old house on damp ground has moss on its stones — more on the lower courses, on some stones more than others)
    const mossy = G.clamp((K.hv(3) + K.hv(4)) * 0.5 - 0.28, 0, 0.42) * (dressed ? 0.5 : 1);
    const sides = [[[x - sx / 2, z + sz / 2], [x + sx / 2, z + sz / 2], [0, 1]], [[x + sx / 2, z - sz / 2], [x - sx / 2, z - sz / 2], [0, -1]], [[x + sx / 2, z + sz / 2], [x + sx / 2, z - sz / 2], [1, 0]], [[x - sx / 2, z - sz / 2], [x - sx / 2, z + sz / 2], [-1, 0]]];
    let n = 0;
    K.as(dressed ? (K.st === 'grego' ? 'marble' : 'ashlar') : 'rock', () => { for (const [A0, B, o] of sides) { // (dressed: the people's cut stone)
      const len0 = Math.hypot(B[0] - A0[0], B[1] - A0[1]); const dx = (B[0] - A0[0]) / len0, dz = (B[1] - A0[1]) / len0;
      const A = [A0[0] - dx * 0.17, A0[1] - dz * 0.17], len = len0 + 0.17; // (each side starts round its corner: no notch there)
      for (let row = 0, top = 0; row < 6; row++) {
        const ch = dressed ? 0.3 : 0.27 + K.hv(200 + row) * 0.1; let any = false;
        for (let t = row % 2 ? (dressed ? -0.3 : -0.18) : 0; t < len;) {
          const h1 = K.hv(300 + n), h2 = K.hv(500 + n), h3 = K.hv(700 + n); n++;
          const l = Math.min(len - t, dressed ? 0.6 : 0.34 + h1 * 0.34); if (l < 0.12) break; const m = Math.max(0, t) + (Math.min(len, t + l) - Math.max(0, t)) / 2;
          const pr = dressed ? 0.05 : 0.05 + h2 * 0.035; const px = A[0] + dx * m + o[0] * pr, pz = A[1] + dz * m + o[1] * pr;
          if (against(A[0] + dx * m + o[0] * 0.06, A[1] + dz * m + o[1] * 0.06)) { t += l; continue; } // (inside the house it leans on)
          // (a stone shows where its top clears the ground at both its ends and its face — on a slope the ground came through
          // the top of the stones at the ground's line: Build3D.check, lying faces cut by the ground; the core shows there)
          const hl = (Math.min(len, t + l) - Math.max(0, t)) / 2, gHi = Math.max(K.gy(px - dx * hl, pz - dz * hl), K.gy(px + dx * hl, pz + dz * hl), K.gy(px + o[0] * 0.2, pz + o[1] * 0.2));
          if (top - ch * 0.15 > K.gy(px, pz) && top - 0.03 > gHi) { any = true; let cc = dressed ? mixc(base[0], base[2], h1 * 0.6).map(v => v * (0.94 + h3 * 0.1)) : mixc(base[Math.floor(h1 * 3)], base[Math.floor(h3 * 2.99)], 0.5 * h2).map(v => v * (0.86 + h3 * 0.26));
            if (mossy) cc = mixc(cc, [84, 100, 60], mossy * (0.45 + row * 0.22) * (h2 > 0.45 ? 1 : 0.25));
            K.rbox(px, top - ch + 0.01, pz, Math.min(len, t + l) - Math.max(0, t) - (dressed ? 0.02 : 0.035), ch - (dressed ? 0.02 : 0.035), dressed ? 0.2 : 0.2 + h3 * 0.08, cc, Math.atan2(-dz, dx) + (dressed ? 0 : (h2 - 0.5) * 0.08), 0, dressed ? 0 : (h3 - 0.5) * 0.05); }
          t += l;
        }
        top -= ch; if (!any) break;
      }
    } });
  }
  // tall grass at the foot of the walls, where the ground round the house is grass and the snow does not lie (the ground's own
  // snow: Realm.snowAt, the one the land, the trees and the grass read), none before the door: the house sits in the ground
  function wallGrass(K, x, z, sx, sz, door) {
    if (!K.fine) return; const S = G.S, T = G.T, L = K.L; let k = 0;
    const grassy = (X, Z) => { const tx = Math.floor((K.x0 + X) / L), ty = Math.floor((K.z0 + Z) / L); if (!W.inb(tx, ty)) return false; const i = ty * N + tx;
      const t = S.type[i]; const snow = R3.snowAt ? R3.snowAt(i) : S.temp ? G.clamp((0.235 - S.temp[i] / 255) / 0.07, 0, 1) : 0; return (t === T.GRASS || t === T.MEADOW) && snow < 0.45 && !(S.burnt[i] > 0) && !S.road[i]; };
    for (const W2 of wallsOf(sx, sz)) { const n = Math.floor(W2.len / 0.24);
      for (let q = 0; q < n; q++) { const h1 = K.hv(800 + k), h2 = K.hv(1000 + k); k++; const a = -W2.len / 2 + (q + 0.2 + h1 * 0.6) * W2.len / n;
        if (door && door.side === W2.side && Math.abs(a - door.a) < door.w / 2 + 0.35) continue; if (h2 < 0.25) continue;
        const out = 0.2 + h2 * 0.14; const px = x + (W2.ax ? a : W2.o[0] * (sx / 2 + out)), pz = z + (W2.ax ? W2.o[1] * (sz / 2 + out) : a); if (!grassy(px, pz)) continue;
        const X = K.x0 + px, Z = K.z0 + pz, Y = K.y0 + K.gy(px, pz) - 0.02; const len = 0.22 + h1 * 0.3;
        for (let b = 0; b < 2; b++) { const ang = h1 * 9 + b * 2.2; const lean = 0.08 + b * 0.05; K.gp.blade(X, Y, Z, 0.07, ang, X + W2.o[0] * lean + Math.cos(ang) * 0.05, Y + len * (1 - b * 0.25), Z + W2.o[1] * lean + Math.sin(ang) * 0.05, [74, 96, 48], mixc([128, 146, 78], [176, 168, 104], h2 * 0.7), 0.7); } } }
  }
  // (how far it is from a wall of a body (centre x, z, sx × sz) facing o to the edge of its lot)
  const stripOf = (K, x, z, sx, sz, o) => (o[0] > 0 ? K.w - (x + sx / 2) : o[0] < 0 ? x - sx / 2 : o[1] > 0 ? K.d - (z + sz / 2) : z - sz / 2);
  // the steps before a door, from its sill (top, local) down to the ground: one stone where the drop is small (sd1 its depth
  // at most); else a flight, each riser what the drop needs (at most 26 cm), each stone down to its own ground — on a slope a
  // door is reached, not climbed to: straight out where the room before the door allows (treads of 22–32 cm), or else a
  // landing before the door and the flight down along the wall, to the side with more of it (free: how much wall there is
  // from the door's middle to each end); else as many as fit. D, bx: the door's frame (a along the wall, y up, n out of it);
  // w the steps' width; room how far out from n0 they may go. Gives back where a flight along the wall stands ([a, width]
  // from the door's middle — nothing else is put there), or null
  function doorSteps(K, D, bx, w, room, n0, top, sd1, col, pat, free) {
    const gAt = (a, n) => { if (!K.footed) return -0.4; const p = D(a, 0, n); return K.gy(p[0], p[2]); };
    // (the highest ground under a tread a along the wall and n out, ta × tn: a step it would come through is not laid — the
    // ground is reached there)
    const under = (a, n, ta, tn) => Math.max(gAt(a, n), gAt(a - ta / 2, n), gAt(a + ta / 2, n), gAt(a, n - tn / 2), gAt(a, n + tn / 2), gAt(a - ta / 2, n + tn / 2), gAt(a + ta / 2, n + tn / 2));
    const tone = k => dim(col, 0.94 + K.hv(260 + k) * 0.1);
    // (how deep a tread of ta at a, from n, may go before the ground as it is drawn — on a plinth too: beyond the lot it may
    // rise — comes up to its top yt: a step stops where the ground meets it)
    const gT = (a, n) => { const p = D(a, 0, n); return K.gy(p[0], p[2]); };
    const reach = (a, ta, n, sd, yt) => { let d = 0; for (let j = 1; j <= 4; j++) { const q = n + sd * j / 4; if (Math.max(gT(a, q), gT(a - ta / 2, q), gT(a + ta / 2, q)) > yt - 0.025) break; d = sd * j / 4; } return d; };
    const drop = top - gAt(0, n0 + 0.3), need = Math.min(8, Math.ceil(drop / 0.26)), nOut = Math.floor(room / 0.22);
    const out = (n, rise) => { const t = Math.min(0.32, room / n); K.as(pat, () => { for (let k = 0; k < n; k++) { const sn = n0 + (k + 0.5) * t, yt = top - k * rise; if (k && yt < under(0, sn, w, t) + 0.03) break; const gy = Math.min(yt - rise, gAt(0, sn)) - 0.04;
      bx((K.hv(262 + k) - 0.5) * 0.04, gy, sn, w - k * 0.02, yt - gy, t + 0.02, tone(k)); } }); };
    const one = () => { const sd = reach(0, w, n0, Math.min(sd1, room), top); if (sd < 0.1) return null; const sn = n0 + sd / 2; const gy = Math.min(top - 0.4, gAt(0, sn) - 0.04); K.as(pat, () => bx(0, gy, sn, w, top - gy, sd, col)); return null; };
    if (drop <= 0.5 || need < 2 || (nOut < 2 && !free)) return one();
    if (nOut >= need) { out(need, drop / need); return null; }
    // (the side with room for it; of two, the one whose ground is higher where the flight would end — the shorter way down)
    const dp = Math.min(room, 0.6), sn = n0 + dp / 2; let sg = 0, run = 0, hi = -1e9;
    if (free && room >= 0.3) for (const s of [1, -1]) { const r = free[s > 0 ? 1 : 0] - w / 2 - 0.3; if (r < (need - 1) * 0.24) continue; const g = gAt(s * (w / 2 + (need - 1) * 0.28), sn); if (g > hi) { hi = g; sg = s; run = r; } }
    if (sg) {
      const rise = G.clamp((top - hi) / need, 0.12, 0.26), t = Math.min(0.32, run / (need - 1));
      K.as(pat, () => { const gy = Math.min(top - rise, gAt(0, sn)) - 0.04; bx(0, gy, sn, w, top - gy, dp, col); // (the landing)
        for (let k = 1; k < need; k++) { const a = sg * (w / 2 + (k - 0.5) * t), yt = top - k * rise; if (yt < under(a, sn, t, dp) + 0.03) break; const gk = Math.min(yt - rise, gAt(a, sn)) - 0.04; bx(a, gk, sn, t + 0.02, yt - gk, dp - k * 0.01, tone(k)); } });
      return [sg * (need - 1) * t / 2, w + (need - 1) * t];
    }
    if (nOut < 2) return one();
    out(nOut, 0.26); return null;
  }
  // which side the door opens to (the side people come out of — the world's own door)
  function doorSide(b) {
    const dr = G.Vg.door(b); const cx = b.x + b.w / 2, cy = b.y + b.h / 2; const dx = dr[0] - cx, dy = dr[1] - cy;
    return Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 'E' : 'W') : (dy > 0 ? 'S' : 'N');
  }
  B3.doorSide = doorSide;
  // windows and a door on the walls of a box-shaped house, as each people makes them: panes (lit at night) in frames of
  // the people's trim, a sill of stone under each, a lintel over it; shutters in the classical and the Greek towns (open
  // against the wall, or half shut: the house's id), a grille of wood high in an Egyptian wall, iron bars on a Roman
  // street, a painted frame in the Aztec's. The door of planks with its panels, frame and lintel, its iron, the step before
  // it down to the ground; a little pediment over a Roman door, a light over a Greek one, the stepped lintel of the Aztec
  function openings(g, gw, K, x, z, sx, sz, y, h, floors, door) {
    const side = doorSide(K.b); const P = K.P; const fh = h / floors; const st = styleOf(K.b);
    const framed = st !== 'nordico' && st !== 'egipcio'; const shut = (st === 'classico' || st === 'grego') && K.b.type !== 'insula'; const tc = st === 'asteca' ? (P.trim2 || P.trim) : (P.trim || '#6b4a30');
    const stone = P.base ? P.base[2] : '#a09a8e'; const cut = st === 'grego' ? 'marble' : st === 'romano' ? 'ashlar' : st === 'egipcio' ? 'sandstone' : 'stone'; const sh2 = st === 'grego' ? (P.trim || '#3f6fb0') : [[86, 104, 70], [104, 74, 50], [70, 92, 104]][Math.floor(K.hv(17) * 3)];
    let wk = 0; const fc = calm(tc, 0.75, 0.9); // (the people's trim calmed on a frame: a strong red only in small things)
    const wcol = K.wallCol || P.wl || '#efe2c4', wpat = K.wallPat || (stuff(K.b).wall === 'frame' ? 'plaster' : stuff(K.b).wall); const RV = st === 'egipcio' ? 0.22 : 0.16; // (the wall's thickness: 15–25 cm of reveal)
    // (a window on the face whose outward direction is (ox, oz), at (px, py, pz), ww wide and hh high: the pane at the back of a
    // reveal as deep as the wall is thick — its sides of the wall's own stuff — the frame at its mouth, a sill under it; what
    // closes it by the people and the house's id: shutters, iron bars, a grille, a rolled mat)
    const win = (px, py, pz, ox, oz, ww, hh) => {
      const ax = oz !== 0; const k = wk++; // (the face runs along X)
      gw.put(SH.box, R3.mat(K.x0 + px + ox * 0.004, K.y0 + py, K.z0 + pz + oz * 0.004, ax ? 0 : Math.PI / 2, ww, hh, 0.02), '#2a3440'); if (K.lit) K.lit.push([K.x0 + px + ox * 0.05, K.y0 + py + hh / 2, K.z0 + pz + oz * 0.05, ox, oz]);
      // (a piece at dx along the face, dy up from the pane's foot, n out of the wall; w2 along, h2 high, d2 deep)
      const fx = (dx, dy, w2, h2, d2, col, n) => { const nn = n === undefined ? RV + 0.02 : n; K.box(px + ox * nn + (ax ? dx : 0), py + dy, pz + oz * nn + (ax ? 0 : dx), ax ? w2 : d2, h2, ax ? d2 : w2, col || fc); };
      const tw = 0.1; K.as(wpat, () => { for (const s2 of [-1, 1]) fx(s2 * (ww / 2 + tw / 2), -0.06, tw, hh + 0.06 + tw, RV, wcol, RV / 2); fx(0, hh, ww, tw, RV, wcol, RV / 2); fx(0, -0.06, ww, 0.06, RV, wcol, RV / 2); });
      if (framed) { const fw = st === 'asteca' ? 0.13 : 0.09;
        fx(0, -0.08, ww + 0.2, 0.08, 0.05, fc); fx(0, hh, ww + 0.2, 0.09, 0.05, fc); fx(-ww / 2 - 0.05, 0, fw, hh, 0.05, fc); fx(ww / 2 + 0.05, 0, fw, hh, 0.05, fc); if (st === 'classico' || st === 'grego') fx(0, 0, 0.05, hh, 0.04, fc, 0.03); }
      K.as(cut, () => K.box(px + ox * (RV + 0.06), py - 0.14, pz + oz * (RV + 0.06), ax ? ww + 0.3 : 0.2, 0.08, ax ? 0.2 : ww + 0.3, stone));
      // (a lintel of stone over it in the stone-building lands)
      if (st === 'romano' || st === 'grego' || st === 'egipcio') K.as(st === 'egipcio' ? 'stucco' : cut, () => fx(0, hh + 0.09, ww + 0.34, 0.12, 0.08, st === 'egipcio' ? (P.trim || '#2f8f8a') : stone));
      const r = K.hv(130 + k); // (what closes it, by the house's id)
      if (st === 'egipcio') K.as('beam', () => { for (const e of [-0.22, 0, 0.22]) fx(e * ww, 0, 0.035, hh, 0.04, '#5a4430', 0.06); });
      if (st === 'romano' && K.fine && r < 0.45) { const gr = grade(K); K.as(gr.pat, () => { for (const e of [-0.25, 0.25]) fx(e * ww, 0, 0.025 * gr.k, hh, 0.04, gr.col, 0.08); fx(0, hh * 0.5, ww, 0.025 * gr.k, 0.03, gr.col, 0.08); }); }
      if (st === 'asteca' && K.fine && r < 0.4) K.as('wicker', () => fx(0, hh - 0.16, ww + 0.04, 0.16, 0.16, [176, 150, 98], RV + 0.1)); // (a mat of reed, rolled up)
      // (a box of flowers under some windows of the classical and the southern towns, by the house's id)
      if (K.fine && (st === 'classico' || st === 'grego' || st === 'romano') && K.hv(120 + k) < 0.32) {
        const cx = px + ox * (RV + 0.18), cz = pz + oz * (RV + 0.18), L = ww + 0.08; K.as('jamb', () => K.box(cx, py - 0.36, cz, ax ? L : 0.2, 0.2, ax ? 0.2 : L, dim(fc, 0.9))); K.box(cx, py - 0.17, cz, ax ? L - 0.05 : 0.15, 0.022, ax ? 0.15 : L - 0.05, TERRA_VASO);
        flores(K, (a, d) => [cx + (ax ? a : ox * d), py - 0.155, cz + (ax ? oz * d : a)], ww, k);
      }
      // (shutters: open flat on the wall beside the reveal, or half shut over its mouth — the classical town's all, most Greek ones,
      // some Roman ones)
      const sh = shut ? (st === 'grego' ? r < 0.78 : true) : st === 'romano' && K.b.type !== 'insula' && r >= 0.45 && r < 0.75;
      if (sh) K.as('painted', () => { const open = K.hv(110 + k) < 0.7; for (const s2 of [-1, 1]) { if (open) fx(s2 * (ww / 2 + tw + ww / 4 + 0.03), 0, ww * 0.5, hh, 0.04, sh2, 0.03); else fx(s2 * ww * 0.25, 0, ww * 0.5, hh, 0.05, sh2, RV + 0.06); } });
    };
    for (let f = 0; f < floors; f++) {
      const wy = y + f * fh + fh * 0.36, wh = Math.min(1.15, fh * 0.38);
      // (an Egyptian house opens little to the sun: its windows small and high)
      const ww = st === 'egipcio' ? 0.5 : 0.72, wh2 = st === 'egipcio' ? wh * 0.6 : wh, wy2 = st === 'egipcio' ? wy + wh * 0.45 : wy;
      const nx = Math.max(1, Math.floor(sx / 2.3)), nz = Math.max(1, Math.floor(sz / 2.3));
      for (let k = 0; k < nx; k++) { const px = x - sx / 2 + sx * (k + 0.5) / nx; if (!(f === 0 && side === 'S' && k === Math.floor(nx / 2))) win(px, wy2, z + sz / 2, 0, 1, ww, wh2); if (!(f === 0 && side === 'N' && k === Math.floor(nx / 2))) win(px, wy2, z - sz / 2, 0, -1, ww, wh2); }
      for (let k = 0; k < nz; k++) { const pz = z - sz / 2 + sz * (k + 0.5) / nz; if (!(f === 0 && side === 'E' && k === Math.floor(nz / 2))) win(x + sx / 2, wy2, pz, 1, 0, ww, wh2); if (!(f === 0 && side === 'W' && k === Math.floor(nz / 2))) win(x - sx / 2, wy2, pz, -1, 0, ww, wh2); }
    }
    if (door === false) return;
    const dc = P.door || '#5a3b25', dw = 1.0, dh = Math.min(2.1, fh * 0.82);
    const o = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[side]; const ax = o[1] !== 0;
    const dx = x + o[0] * (sx / 2), dz = z + o[1] * (sz / 2);
    // (in the door's frame: a along the wall, n out of it)
    const bx = (a, yy, n, wa, hy, wn, col) => K.box(dx + (ax ? a : 0) + o[0] * n, yy, dz + (ax ? 0 : a) + o[1] * n, ax ? wa : wn, hy, ax ? wn : wa, col);
    // (the leaf, as each people makes it: the classical town's planks with strap hinges and nails — one leaf of the stack's door
    // picture, hinged left or right by the house's id; the Greek's and the Aztec's painted; the Roman's and the Greek's panelled,
    // rails and a stile of planed wood; the Egyptian's plain planks)
    const strap = st === 'classico', painted = st === 'grego' || st === 'asteca', panel = st === 'romano' || st === 'grego'; const lf = K.hv(19) < 0.5 ? 0 : 1;
    K.as(strap ? doorPat(K.x0 + dx + o[0] * 0.03, K.y0 + y, K.z0 + dz + o[1] * 0.03, o, dw, lf) : painted ? 'painted' : 'plankV', () => bx(0, y, 0.03, dw, dh, 0.1, dc));
    if (panel) K.as(painted ? 'painted' : 'jamb', () => { for (const f of [0.2, 0.55, 0.88]) bx(0, y + dh * f - 0.04, 0.085, dw - 0.06, 0.08, 0.02, dim(dc, 0.82)); bx(0, y + 0.08, 0.085, 0.07, dh - 0.16, 0.02, dim(dc, 0.82)); });
    // (its frame and lintel, and the step)
    const tr = P.trim || '#6b4a30'; const sl = st === 'romano' || st === 'grego' || st === 'egipcio' || st === 'asteca';
    K.as('beam', () => { for (const s2 of [-1, 1]) bx(s2 * (dw / 2 + 0.07), y, 0.07, 0.14, dh, 0.14, tr); });
    K.as(sl ? (st === 'asteca' ? 'stucco' : cut) : 'beam', () => bx(0, y + dh, 0.08, dw + 0.42, 0.2, 0.18, sl ? (st === 'asteca' ? (P.trim || '#b33a2a') : stone) : tr));
    // (the classical house's porch, now and then: a little roof of tiles over the door on two brackets)
    if (st === 'classico' && floors <= 2 && K.hv(26) < 0.6) { const D2 = (a, yy, n) => [dx + (ax ? a : 0) + o[0] * n, yy, dz + (ax ? 0 : a) + o[1] * n]; const yb = y + dh + 0.36, dep = 0.62, wdt = dw + 0.7;
      K.as('beam', () => { for (const s2 of [-1, 1]) K.bar(D2(s2 * (wdt / 2 - 0.1), yb - 0.45, 0.03), D2(s2 * (wdt / 2 - 0.1), yb + 0.02, dep - 0.08), [0, 0.07, 0], ax ? [0.06, 0, 0] : [0, 0, 0.06], tr); bx(0, yb - 0.03, dep / 2, wdt - 0.1, 0.03, dep, dim(tr, 0.8)); });
      const c0 = D2(0, yb, dep / 2); K.as('tile', () => K.gable(c0[0], c0[1], c0[2], ax ? wdt : dep + 0.1, 0.4, ax ? dep + 0.1 : wdt, (P.roof && P.roof[1]) || '#94452d', ax)); }
    if (st === 'romano') K.as('stone', () => { for (const s2 of [-1, 1]) { const a = s2 * (dw / 2 + 0.28); const A = [dx + (ax ? a : 0) + o[0] * 0.13, y + dh + 0.22, dz + (ax ? 0 : a) + o[1] * 0.13], B = [dx + o[0] * 0.13, y + dh + 0.58, dz + o[1] * 0.13]; const da = -a, dy = 0.36, l = Math.hypot(da, dy); K.bar(A, B, [ax ? -dy / l * 0.12 : 0, da / l * 0.12, ax ? 0 : -dy / l * 0.12], [o[0] * 0.12, 0, o[1] * 0.12], stone); } });
    if (st === 'grego') gw.put(SH.box, R3.mat(K.x0 + dx + o[0] * 0.03, K.y0 + y + dh + 0.22, K.z0 + dz + o[1] * 0.03, ax ? 0 : Math.PI / 2, dw * 0.8, 0.26, 0.05), '#2a3440');
    if (st === 'asteca') K.as('stucco', () => { bx(0, y + dh + 0.2, 0.1, dw + 0.7, 0.14, 0.2, P.trim2 || '#2fae8f'); bx(0, y + dh + 0.34, 0.1, dw + 0.25, 0.1, 0.2, P.trim || '#b33a2a'); });
    // (the iron: on the strap door only the pin of the picture's ring, in relief where the picture has it; on a plain one its two
    // straps; on a panelled one a knob of bronze)
    if (K.fine) K.as('iron', () => { const su = ax ? -o[1] : o[0]; const ra = strap ? su * ((lf ? 0.16 : 0.84) - 0.5) * dw : dw * 0.3;
      if (!strap && !panel) for (const f of [0.22, 0.78]) bx(-dw * 0.3, y + dh * f, 0.09, dw * 0.36, 0.045, 0.012, '#2e2b28');
      const r = [dx + (ax ? ra : 0) + o[0] * 0.09, y + (strap ? 1.06 : dh * 0.5), dz + (ax ? 0 : ra) + o[1] * 0.09]; K.log(r, [r[0] + o[0] * 0.03, r[1], r[2] + o[1] * 0.03], strap ? 0.03 : 0.055, st === 'grego' || st === 'romano' ? '#8a7440' : '#2e2b28'); });
    // (the step: down to the ground before a footed house — no further out than a hand past the lot)
    { const wl = (ax ? sx : sz) / 2; const cut = doorSteps(K, (a, yy, n) => [dx + (ax ? a : 0) + o[0] * n, yy, dz + (ax ? 0 : a) + o[1] * n], bx, dw + 0.5, stripOf(K, x, z, sx, sz, o) + 0.15, 0.1, 0.02, 0.7, stone, 'stone', [wl, wl]);
      if (cut && K.body && K.body.door) K.body.door.cut = cut; }
  }
  // a roof of the people's kind over a box of sx × sz (centre x, z) whose walls end at y: gable, hip, flat with its
  // parapet, thatch or turf — with the god's pitches (the roof of a cottage is as tall as its walls), eaves that stand
  // out, the ends of a gable closed in the wall's colour, a ridge; the pattern of its tiles, straw or grass
  // (rise: the shell's own height of the roof over its eaves; shell: drawn from a shell — a flat roof's slab is flatTop's, and on
  // a terrace its parapet too ('terrace'); a hip's boards are under its eaves only, outside the walls: the inside is under it)
  // (cut: the sides — 'N', 'E', 'S', 'W' — whose eaves stand no further out than the wall: an annex's lean-to meets it there)
  function roofOf(K, x, z, sx, sz, y, kind, cols, ridgeZ, rise, shell, cut) {
    const P = K.P; const r = cols || P.roof || ['#b85a3c', '#94452d', '#7a3826']; kind = kind || P.kind || 'gable';
    const st = stuff(K.b); const ov = 0.42, alongZ = ridgeZ !== undefined ? ridgeZ : sz > sx + 0.01 || (K.b.v === 1 && Math.abs(sx - sz) < 0.01);
    if (kind === 'flat') {
      if (!shell) K.as(st.tile === 'mud' ? 'mud' : 'slab', () => K.box(x, y, z, sx + 0.12, 0.25, sz + 0.12, P.top || P.wl));
      const pc = (P.par && P.par[0]) || P.wl; const civ = K.st;
      if (civ === 'egipcio') {
        // (the Egyptian cornice: the wall's top curving out in a gorge, the round moulding under it, a flat band over it)
        const yb = y + 0.08, H2 = 0.5, F = 0.26; const c2 = (P.par && P.par[1]) || dim(pc, 0.88);
        K.as('mud', () => { for (const W2 of wallsOf(sx, sz)) {
          const a0 = -W2.len / 2, a1 = W2.len / 2; const p = (a, up, out) => [x + (W2.ax ? a * (1 + out * 2 / W2.len) : W2.o[0] * (sx / 2 + out)), yb + up, z + (W2.ax ? W2.o[1] * (sz / 2 + out) : a * (1 + out * 2 / W2.len))];
          // (the gorge in three bands, flaring more as it rises)
          const prof = [[0, 0], [0.18, 0.05], [0.34, 0.14], [H2, F]];
          for (let k = 0; k < 3; k++) { const [u0, f0] = prof[k], [u1, f1] = prof[k + 1]; K.tri3(p(a0, u0, f0), p(a1, u0, f0), p(a1, u1, f1), k ? pc : c2, k ? pc : c2, pc, [W2.o[0], 0.3, W2.o[1]]); K.tri3(p(a0, u0, f0), p(a1, u1, f1), p(a0, u1, f1), k ? pc : c2, pc, pc, [W2.o[0], 0.3, W2.o[1]]); }
          // (the gorge's inside, from the roof's slab up to the parapet: the gorge shows its front only — without it the sky
          // was seen through it from the terrace, L-271; a terrace's own parapet hides it, and the face stood 2 cm proud of the
          // parapet's inner face: L-273)
          if (shell !== 'terrace') K.quad(p(a0, 0.16, -0.16), p(a1, 0.16, -0.16), p(a1, H2 + 0.1, -0.16), p(a0, H2 + 0.1, -0.16), dim(pc, 0.9), [-W2.o[0], 0, -W2.o[1]]);
          K.box(...(W2.ax ? [x, yb + H2, z + W2.o[1] * (sz / 2 + F / 2 - 0.02), sx + F * 2, 0.1, F + 0.04] : [x + W2.o[0] * (sx / 2 + F / 2 - 0.02), yb + H2, z, F + 0.04, 0.1, sz + F * 2]), dim(pc, 0.95));
          if (shell !== 'terrace') K.box(...(W2.ax ? [x, yb + H2 + 0.1, z + W2.o[1] * (sz / 2 - 0.05), sx + 0.1, 0.32, 0.22] : [x + W2.o[0] * (sx / 2 - 0.05), yb + H2 + 0.1, z, 0.22, 0.32, sz + 0.1]), pc);
        }
        // (the torus: a round moulding along the top of the walls, under the gorge)
        for (const W2 of wallsOf(sx, sz)) { const a = W2.len / 2 + 0.06; const A = W2.ax ? [x - a, yb - 0.02, z + W2.o[1] * (sz / 2 + 0.03)] : [x + W2.o[0] * (sx / 2 + 0.03), yb - 0.02, z - a], B = W2.ax ? [x + a, yb - 0.02, z + W2.o[1] * (sz / 2 + 0.03)] : [x + W2.o[0] * (sx / 2 + 0.03), yb - 0.02, z + a]; K.log(A, B, 0.07, dim(pc, 0.9)); } });
        return y + H2 + 0.42;
      }
      // (a parapet round the terrace, its coping a little wider, spouts to throw the rain off; the Aztec's crowned with
      // stepped merlons — a shell's terrace has its own parapet: the spouts only)
      if (shell === 'terrace') { if (K.fine) K.as('stone', () => { for (const W2 of wallsOf(sx, sz)) { const n = Math.max(1, Math.floor(W2.len / 3)); for (let k = 0; k < n; k++) { const a = -W2.len / 2 + W2.len * (k + 0.5) / n; K.box(x + (W2.ax ? a : W2.o[0] * (sx / 2 + 0.2)), y + 0.3, z + (W2.ax ? W2.o[1] * (sz / 2 + 0.2) : a), W2.ax ? 0.12 : 0.36, 0.1, W2.ax ? 0.36 : 0.12, P.base ? P.base[1] : '#8a8478'); } } }); return y + 1.15; }
      K.as(st.wall, () => { for (const [px, pz, a, bb] of [[x, z - sz / 2, sx + 0.12, 0.25], [x, z + sz / 2, sx + 0.12, 0.25], [x - sx / 2, z, 0.25, sz], [x + sx / 2, z, 0.25, sz]]) K.box(px, y + 0.25, pz, a, 0.6, bb, pc); });
      K.as('slab', () => { for (const [px, pz, a, bb] of [[x, z - sz / 2, sx + 0.22, 0.34], [x, z + sz / 2, sx + 0.22, 0.34], [x - sx / 2, z, 0.34, sz], [x + sx / 2, z, 0.34, sz]]) K.box(px, y + 0.85, pz, a, 0.06, bb, (P.par && P.par[1]) || dim(pc, 0.9)); });
      if (K.fine) K.as('stone', () => { for (const W2 of wallsOf(sx, sz)) { const n = Math.max(1, Math.floor(W2.len / 3)); for (let k = 0; k < n; k++) { const a = -W2.len / 2 + W2.len * (k + 0.5) / n; K.box(x + (W2.ax ? a : W2.o[0] * (sx / 2 + 0.2)), y + 0.3, z + (W2.ax ? W2.o[1] * (sz / 2 + 0.2) : a), W2.ax ? 0.12 : 0.36, 0.1, W2.ax ? 0.36 : 0.12, P.base ? P.base[1] : '#8a8478'); } } });
      if (civ === 'asteca') K.as('stucco', () => { for (const W2 of wallsOf(sx, sz)) { const n = Math.max(2, Math.round(W2.len / 0.9)); for (let k = 0; k < n; k++) { const a = -W2.len / 2 + W2.len * (k + 0.5) / n; const px = x + (W2.ax ? a : W2.o[0] * sx / 2), pz = z + (W2.ax ? W2.o[1] * sz / 2 : a);
        K.box(px, y + 0.91, pz, W2.ax ? 0.44 : 0.24, 0.16, W2.ax ? 0.24 : 0.44, pc); K.box(px, y + 1.07, pz, W2.ax ? 0.26 : 0.2, 0.14, W2.ax ? 0.2 : 0.26, k % 2 ? (P.trim || '#b33a2a') : pc); } } });
      return y + 0.91;
    }
    const L = alongZ ? sz : sx, D = alongZ ? sx : sz; // (along the ridge, and across it)
    const pitch = kind === 'turf' ? 1.25 : kind === 'thatch' ? 1.05 : (P.pitch || 0.8);
    const h = rise > 0 ? rise : Math.min(4.6, D * pitch * 0.82);
    const pat = kind === 'thatch' ? 'thatch' : kind === 'turf' ? 'turf' : st.tile === 'mud' ? 'tile' : st.tile;
    const col = kind === 'thatch' ? ((P.thatch && P.thatch[0]) || '#c8a85a') : r[0];
    // (a point in the roof's frame — u along the ridge, v across it — to the building's)
    const at = (u, yy, v) => alongZ ? [x + v, yy, z + u] : [x + u, yy, z + v];
    if (kind === 'hip') {
      // (four slopes of tiles over the eaves all round: the edge of the tiles thick, the boards under the eaves, ridge tiles
      // along the ridge and down the four hips, a course of round tiles at the eaves; each slope its own stains)
      const e = ov; const U = L / 2 + e, V = D / 2 + e; const ru = Math.max(0, U - V); const yt = y + h + 0.15, yb = y - e * (h / (D / 2)) + 0.15;
      const seed = K.b.id & 1023; const base = rgbOf(col); const tone = k => { const f = 0.93 + K.hv(40 + k) * 0.12; return qc([base[0] * f, base[1] * f, base[2] * f]); };
      const mossy = k => mixc(tone(k), [104, 112, 72], G.clamp((K.hv(3) - 0.35) * 0.5, 0, 0.3));
      const C = [at(-U, yb, V), at(U, yb, V), at(U, yb, -V), at(-U, yb, -V)], Ra = at(-ru, yt, 0), Rb = at(ru, yt, 0);
      // (a side with an annex under it: its eave at the wall, on its own slope — the ends' slopes rise to meet it there)
      if (cut && cut.size) { const sideOf = (du, dv) => (alongZ ? (du ? (du > 0 ? 'S' : 'N') : (dv > 0 ? 'E' : 'W')) : (du ? (du > 0 ? 'E' : 'W') : (dv > 0 ? 'S' : 'N')));
        const yw = y + 0.15; for (const [k0, k1, dv] of [[0, 1, 1], [2, 3, -1]]) if (cut.has(sideOf(0, dv))) { C[k0] = at(k0 === 0 ? -U : U, yw, dv * (D / 2 + 0.02)); C[k1] = at(k1 === 1 ? U : -U, yw, dv * (D / 2 + 0.02)); }
        for (const [k0, k1, du] of [[1, 2, 1], [3, 0, -1]]) if (cut.has(sideOf(du, 0))) { const a0 = C[k0], a1 = C[k1]; const toU = q => { const p2 = alongZ ? [q[2] - z, q[0] - x] : [q[0] - x, q[2] - z]; return at(du * (L / 2 + 0.02), yw, p2[1]); }; C[k0] = toU(a0); C[k1] = toU(a1); } }
      K.as(pat, () => {
        K.tri3(C[0], C[1], Rb, tone(0), tone(0), mossy(0), alongZ ? [1, 1, 0] : [0, 1, 1]); K.tri3(C[0], Rb, Ra, tone(0), mossy(0), mossy(0), alongZ ? [1, 1, 0] : [0, 1, 1]);
        K.tri3(C[2], C[3], Ra, mossy(1), mossy(1), tone(1), alongZ ? [-1, 1, 0] : [0, 1, -1]); K.tri3(C[2], Ra, Rb, mossy(1), tone(1), tone(1), alongZ ? [-1, 1, 0] : [0, 1, -1]);
        K.tri3(C[1], C[2], Rb, tone(2), tone(2), tone(2), alongZ ? [0, 1, 1] : [1, 1, 0]);
        K.tri3(C[3], C[0], Ra, tone(3), tone(3), tone(3), alongZ ? [0, 1, -1] : [-1, 1, 0]);
        // (the thick edge of the tiles all round the eaves)
        const ed = dim(col, 0.62); for (let k = 0; k < 4; k++) { const a = C[k], b2 = C[(k + 1) % 4]; const lo = [a[0], a[1] - 0.16, a[2]], lo2 = [b2[0], b2[1] - 0.16, b2[2]]; const m = [(a[0] + b2[0]) / 2 - x, 0, (a[2] + b2[2]) / 2 - z]; K.quad(a, b2, lo2, lo, ed, m); }
      });
      // (the underside of the eaves: the boards)
      if (shell) { const cs = cut || new Set(); const E = [x - sx / 2 - (cs.has('W') ? 0 : e - 0.02), z - sz / 2 - (cs.has('N') ? 0 : e - 0.02), x + sx / 2 + (cs.has('E') ? 0 : e - 0.02), z + sz / 2 + (cs.has('S') ? 0 : e - 0.02)];
        K.as('plankH', () => { for (const q of cutRect(E, [[x - sx / 2, z - sz / 2, x + sx / 2, z + sz / 2]])) flatQ(K, q, yb - 0.2, dim('#6a5038', 0.8), -1); }); }
      else K.as('plankH', () => K.box(x, yb - 0.2, z, (alongZ ? D : L) + e * 2 - 0.04, 0.05, (alongZ ? L : D) + e * 2 - 0.04, dim('#6a5038', 0.8)));
      // (ridge tiles on the ridge and down the hips, round tiles along the eaves)
      K.as(pat, () => { const rc = r[1] || dim(col, 0.82);
        if (ru > 0.1) K.log([Ra[0], Ra[1] + 0.02, Ra[2]], [Rb[0], Rb[1] + 0.02, Rb[2]], 0.12, rc, 0.1);
        for (let k = 0; k < 4; k++) { const R0 = k === 1 || k === 2 ? Rb : Ra; K.log([C[k][0], C[k][1] + 0.01, C[k][2]], [R0[0], R0[1] + 0.03, R0[2]], 0.09, rc, 0.08); }
        if (K.fine) for (let k = 0; k < 4; k++) { const a = C[k], b2 = C[(k + 1) % 4]; K.log([a[0], a[1] - 0.04, a[2]], [b2[0], b2[1] - 0.04, b2[2]], 0.075, dim(col, 0.9)); } });
      void seed;
      return y + h;
    }
    return gableRoof(K, x, z, sx, sz, y, kind, r, alongZ, rise, cut);
  }
  // the turf of one roof: the green of the people's palette calmed to a living roof's, and its age — fresh, greying,
  // mossy, damp — by the house's id
  // (and the age and the damp a building shows — the moss and the sag of its roof, the moss on its footing, the planks of a
  // wall replaced — are the world's: its years, the water by its walls, the care of its quarter and of who lives in it,
  // G.Atmos.wear (D-165), each house a little its own by its id; a monument drawn by its form keeps the id's, as it always
  // had. Every other number is the id's)
  const hv0 = (b, k) => G.hash(b.id * 7919 + k * 104729 + 13);
  // (how whole a building is, 0 to 1, and the soot of one badly hurt — the same factor on its plain drawing and on its people's art over it:
  // js/fachada3d.js, D-1235)
  const inteiro = b => (b.maxHp ? G.clamp(b.hp / b.maxHp, 0, 1) : 1);
  B3.fuligem = b => { const h = inteiro(b); return h < 0.6 ? 0.55 + h * 0.75 : 1; };
  const wornBy = b => (G.Atmos && G.Atmos.wear && !formOf(b) ? G.Atmos.wear(b) : null);
  const hvOf = (b, k) => { if (k !== 3 && k !== 4) return hv0(b, k); const w = wornBy(b); return w ? G.clamp((k === 3 ? w.age : w.damp) * 0.75 + hv0(b, k) * 0.25, 0, 1) : hv0(b, k); };
  // (on a square lot a timber house of the north turns its ridge along the wall with its door — the door in the long side,
  // as the north builds — save now and then one entered by its gable)
  const ridgeX = (b, side) => (side === 'N' || side === 'S') !== (hvOf(b, 14) < 0.2);
  function turfTone(K) {
    const age = K.hv(3), wet = K.hv(4); const base = calm((K.P.roof && K.P.roof[0]) || '#71903f', 0.66, 0.86);
    const grass = mixc(base, [114, 108, 70], age * 0.42);
    return { age, wet, grass, moss: mixc(calm(base, 0.45, 0.68), [56, 78, 54], 0.4 + wet * 0.25), dry: mixc(base, [158, 138, 90], 0.62),
      soil: [64, 50, 38], tuft: mixc(grass, [66, 86, 44], 0.4), tip: mixc(grass, [172, 168, 106], 0.45) };
  }
  // the carved end of a barge board past the ridge, as the north carves them: a scroll, a horse's head, a dragon's with
  // its jaws open (tip: where the board ends; dir: the way it runs; out: level, away from the ridge; tv: through the board)
  function bargeEnd(K, tip, dir, out, tv, wd, style, col, paint, eye) {
    // (in the gable's own plane: a = along 'out', b = up)
    const P2 = (p, a, b) => [p[0] + out[0] * a, p[1] + b, p[2] + out[2] * a];
    const da = dir[0] * out[0] + dir[2] * out[2], db = dir[1];
    const seg = (p, a, b, l, w, cc, th) => { const n = Math.hypot(a, b) || 1; a /= n; b /= n; const e = P2(p, a * l, b * l); K.bar(p, e, [-out[0] * b * w, a * w, -out[2] * b * w], [tv[0] * (th || 1), tv[1] * (th || 1), tv[2] * (th || 1)], cc); return e; };
    if (style === 1) { const e = seg(tip, da + 1.1, db, 0.2, wd * 0.8, col); seg(e, 0.45, -0.9, 0.14, wd * 0.6, col); return; }
    const head = paint || col;
    if (style === 2) {
      const n = seg(tip, da, db, 0.1, wd, col); const h = seg(n, 0.93, 0.36, 0.3, 0.15, head, 1.25);
      seg(h, 0.6, -0.8, 0.1, 0.09, head, 1.25); seg(P2(n, 0.06, 0.05), -0.3, 0.95, 0.13, 0.05, head); return;
    }
    // (the dragon: the head, the open jaw, the crest curling back, the eye, the tongue)
    const n = seg(tip, da, db, 0.08, wd, col); const h = seg(n, 0.9, 0.44, 0.36, 0.15, head, 1.3);
    seg(P2(n, 0.08, -0.03), 0.85, -0.53, 0.26, 0.06, head, 1.2);
    const c1 = seg(P2(n, -0.02, 0.06), -0.45, 0.9, 0.2, 0.05, head); seg(c1, -0.9, 0.1, 0.12, 0.04, head);
    seg(P2(n, 0.12, -0.02), 0.98, -0.25, 0.22, 0.025, K.P.trim || '#a23c2a', 0.6);
    if (eye) for (const s of [-1, 1]) { const m = P2(n, 0.2, 0.12); K.bar([m[0] + tv[0] * s * 0.68, m[1], m[2] + tv[2] * s * 0.68], [m[0] + tv[0] * s * 0.68 + out[0] * 0.05, m[1], m[2] + tv[2] * s * 0.68 + out[2] * 0.05], [0, 0.05, 0], [tv[0] * 0.2, 0, tv[2] * 0.2], eye); }
    void h;
  }
  // a gable roof: two slopes of the roof's own thickness from the ridge down past the walls — turf in lumps on its boards,
  // patches of moss and of dry grass, its grass hanging over the log that holds it at the eaves; straw thick and soft;
  // tiles and shingles — the edges where the stuff shows, the roof boards under the eaves, the ridge (a roll of turf,
  // ridge tiles, the ridge boards), the barge boards (crossed in the north, their ends carved), the purlins' ends
  function gableRoof(K, x, z, sx, sz, y, kind, r, alongZ, rise, cut) {
    const P = K.P; const st = stuff(K.b); const nord = styleOf(K.b) === 'nordico';
    const L = alongZ ? sz : sx, D = alongZ ? sx : sz; // (along the ridge, and across it)
    const turf = kind === 'turf', thatch = kind === 'thatch';
    const pat = thatch ? 'thatch' : turf ? 'turf' : st.tile === 'mud' ? 'tile' : st.tile;
    const col = thatch ? ((P.thatch && P.thatch[0]) || '#c8a85a') : r[0];
    // (turf is laid at the pitch it holds on — about fifty degrees, not the god's steep stroke; straw and tiles as he draws them)
    const pitch = turf ? 0.76 : thatch ? 1.05 : (P.pitch || 0.8);
    const h = rise > 0 ? rise : Math.min(4.6, D * pitch * 0.82);
    const ov = turf ? 0.46 : thatch ? 0.5 : 0.42, T = thatch ? 0.4 : turf ? 0.26 : 0.16;
    const half = D / 2, ang = Math.atan2(h, half), ca = Math.cos(ang), sa = Math.sin(ang);
    const sw = Math.hypot(half, h), run = sw + ov / ca, eu = L / 2 + (turf ? 0.34 : thatch ? 0.38 : ov * 0.8), s0 = -T * sa / ca;
    // (the roof's frame: u along the ridge, v across it, from the middle of the house; S: a point of the slope sd, s down it
    // from the ridge along the boards, n out of it)
    const vec = (u, yy, v) => (alongZ ? [v, yy, u] : [u, yy, v]);
    const at = (u, yy, v) => (alongZ ? [x + v, yy, z + u] : [x + u, yy, z + v]);
    const S = (u, s, n, sd) => at(u, y + h - sa * s + ca * n, sd * (ca * s + sa * n));
    const nN = sd => vec(0, ca, sd * sa), tD = sd => vec(0, -sa, sd * ca), rU = vec(1, 0, 0);
    const sc = (v, k) => [v[0] * k, v[1] * k, v[2] * k], add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
    const seed = K.b.id & 1023;
    // (an old turf or straw roof sags a little between its gables)
    const sag = (turf ? 0.07 : thatch ? 0.05 : 0) * K.hv(31) * (0.5 + K.hv(3));
    const sagY = u => sag * Math.max(0, 1 - (u / eu) * (u / eu));
    const amp = turf ? 0.055 : thatch ? 0.03 : 0;
    const nu = Math.max(3, Math.round(2 * eu / (turf ? 0.5 : thatch ? 0.6 : 0.9))), ns = Math.max(2, Math.round((run - s0) / (turf ? 0.45 : thatch ? 0.55 : 0.9)));
    // (a slope over an annex stops at the wall: its run that far)
    const runOf = sd => (cut && cut.has(alongZ ? (sd > 0 ? 'E' : 'W') : (sd > 0 ? 'S' : 'N')) ? sw + 0.02 : run);
    const uOf = i => -eu + 2 * eu * i / nu, sOf = (j, sd) => s0 + (runOf(sd) - s0) * j / ns;
    // (the lumps of the turf, the swell of the straw: none at the gable edges or on the ridge, a bulge over the eave)
    const lump = (i, j, sd) => { if (!amp) return 0; const fu = G.clamp((eu - Math.abs(uOf(i))) / 0.45, 0, 1), fs = G.clamp((sOf(j, sd) - s0) / 0.4, 0, 1);
      return (amp * (G.hash(seed * 977 + i * 131 + j * 31 + (sd > 0 ? 7 : 0)) - 0.5) * 2 * fs + (j === ns ? amp * 0.6 : 0)) * fu; };
    const top = (i, j, sd) => { const u = uOf(i); const p = S(u, sOf(j, sd), T + lump(i, j, sd), sd); p[1] -= sagY(u); return p; };
    const bot = (u, s, sd) => { const p = S(u, s, 0, sd); p[1] -= sagY(u); return p; };
    // the colours of the top: turf by patches (drier on the sunny side, mossy in the shade, damp at the eaves); tiles,
    // shingles and straw by their stains and a little moss where the sun does not reach
    const yR = K.y0 + y + h, drop = sa * run; let topCol;
    if (turf) {
      const tc = turfTone(K); K.turf = tc;
      topCol = (X, Y, Z, nx, ny, nz) => {
        const a = vnoise(X * 0.6, Z * 0.6, seed), q = vnoise(X * 2.1 + 3.1, Z * 2.1, seed + 7); const dn = G.clamp((yR - Y) / drop, 0, 1);
        const dry = G.clamp((a - 0.55 + nz * 0.16 + (1 - dn) * 0.08 - tc.wet * 0.12) * 3.2, 0, 0.8), moss = G.clamp((0.45 - a - nz * 0.12 + tc.wet * 0.14 + tc.age * 0.12 + dn * 0.1) * 3, 0, 0.85);
        const cc = mixc(mixc(tc.grass, tc.dry, dry), tc.moss, moss); const f = (0.88 + q * 0.24) * (1 - G.clamp((dn - 0.8) * 2.5, 0, 0.3));
        return qc([cc[0] * f, cc[1] * f, cc[2] * f]);
      };
    } else {
      const base = rgbOf(col), moss = [92, 108, 64];
      topCol = thatch ? (X, Y, Z, nx, ny, nz) => palhaTom(K, X, Z, 1 - G.clamp((yR - Y) / drop, 0, 1), nz, seed) : (X, Y, Z, nx, ny, nz) => {
        const a = vnoise(X * 0.5, Z * 0.5, seed + 3), q = vnoise(X * 1.6, Z * 1.6, seed + 5); const dn = G.clamp((yR - Y) / drop, 0, 1);
        const m = G.clamp((0.42 - a - nz * 0.12 + K.hv(3) * 0.16 + dn * 0.08) * 2.4, 0, 0.4);
        const cc = mixc(base, moss, m); const f = 0.9 + q * 0.18; return qc([cc[0] * f, cc[1] * f, cc[2] * f]);
      };
    }
    const eb = turf ? [K.turf.tuft, [84, 64, 46], K.turf.soil] : thatch ? [[178, 152, 104], [152, 130, 92], [116, 98, 68]] : [dim(col, 0.78), dim(col, 0.62), dim(col, 0.5)];
    const under = dim(nord ? P.wr || '#5f4630' : '#6a5038', 0.78);
    for (const sd of [-1, 1]) {
      // (the top: a sheet of points following the slope, lumped and sagging)
      const pts = []; for (let j = 0; j <= ns; j++) for (let i = 0; i <= nu; i++) pts.push(top(i, j, sd));
      K.as(pat, () => K.sheet(pts, nu, ns, topCol, nN(sd)));
      // (the roof boards seen under the eaves and the gables)
      const und = []; for (let j = 0; j <= 1; j++) for (let i = 0; i <= nu; i++) und.push(bot(uOf(i), j ? runOf(sd) + (turf ? 0.17 : 0.02) : 0, sd));
      K.as('plankH', () => K.sheet(und, nu, 1, under, sc(nN(sd), -1)));
      // (the eave's edge — the earth and roots of the turf, the cut ends of the straw, the edge of the tiles — and the gables')
      K.as(turf ? 'soil' : pat, () => {
        for (let i = 0; i < nu; i++) { const a = top(i, ns, sd), b2 = top(i + 1, ns, sd), c2 = bot(uOf(i + 1), runOf(sd), sd), d2 = bot(uOf(i), runOf(sd), sd); K.tri3(a, b2, c2, eb[0], eb[0], eb[2], tD(sd)); K.tri3(a, c2, d2, eb[0], eb[2], eb[2], tD(sd)); }
        for (const e of [-1, 1]) for (let j = 0; j < ns; j++) { const i = e < 0 ? 0 : nu; const a = top(i, j, sd), b2 = top(i, j + 1, sd), c2 = bot(uOf(i), Math.max(0, sOf(j + 1, sd)), sd), d2 = bot(uOf(i), Math.max(0, sOf(j, sd)), sd);
          K.tri3(a, b2, c2, eb[1], eb[1], eb[2], sc(rU, e)); K.tri3(a, c2, d2, eb[1], eb[2], eb[2], sc(rU, e)); }
      });
    }
    // (the gable ends: triangles of wall up to the ridge, in the people's gable colour)
    const gc = turf || nord ? P.gable || P.wr : P.gable || P.wl;
    K.as(nord ? 'plankV' : st.wall === 'frame' ? 'plaster' : st.wall, () => { for (const e of [-1, 1]) K.tri(at(e * L / 2, y, -half), at(e * L / 2, y, half), at(e * L / 2, y + h, 0), gc, alongZ ? [0, 0, e] : [e, 0, 0]); });
    const ridgeY = y + h + T / ca;
    // the ridge: a roll of turf, ridge tiles, a thick cap of straw, two ridge boards over shingles
    { const segs = turf || thatch ? 4 : 1; const rr = turf ? [0.2, 0.12, -0.05] : thatch ? [0.27, 0.19, -0.08] : st.tile === 'shingle' ? null : [0.13, 0.11, -0.03];
      if (rr) K.as(turf || thatch ? lencolPat(PAT[pat], [0, 1, 0]) : pat, () => { for (let k = 0; k < segs; k++) { const u0 = -eu + 0.04 + (2 * eu - 0.08) * k / segs, u1 = -eu + 0.04 + (2 * eu - 0.08) * (k + 1) / segs; const um = (u0 + u1) / 2;
        K.log(at(u0, ridgeY + rr[2] - sagY(um), 0), at(u1, ridgeY + rr[2] - sagY(um), 0), rr[0], turf || thatch ? topCol : (r[1] || dim(col, 0.85)), rr[1]); } });
      // (and the straw's cap is tied down: rods of hazel along it on both sides, and the short ones crossed over them)
      if (rr && thatch && K.fine) K.as('bark', () => { const n = Math.max(3, Math.round(2 * eu / 0.5)), p = (u, s, e, sd) => { const q = S(u, s, T + e, sd); q[1] -= sagY(u); return q; }; for (const sd of [-1, 1]) { K.log(p(-eu + 0.1, s0 + 0.62, 0.05, sd), p(eu - 0.1, s0 + 0.62, 0.05, sd), 0.02, [122, 98, 66]); for (let k = 0; k < n; k++) { const u = -eu + 0.12 + (2 * eu - 0.24) * k / n, v = u + (2 * eu - 0.24) / n; K.log(p(u, s0 + 0.24, 0.1, sd), p(v, s0 + 0.62, 0.05, sd), 0.016, [112, 90, 60]); K.log(p(v, s0 + 0.24, 0.1, sd), p(u, s0 + 0.62, 0.05, sd), 0.016, [112, 90, 60]); } } });
      if (!rr) K.as('beam', () => { for (const sd of [-1, 1]) K.bar(S(-eu, s0 + 0.13, T + 0.025, sd), S(eu, s0 + 0.13, T + 0.025, sd), sc(tD(sd), 0.26), sc(nN(sd), 0.05), dim(col, 0.72)); }); }
    // the barge boards: crossed over the ridge in the north, their ends carved by how rich the house is; elsewhere a plain board
    if (!thatch) {
      const bw = turf ? 0.3 : T + 0.12, bt = 0.06, cross = nord; const cls = K.cls || 0; const hv = K.hv(5);
      let style = !cross ? 0 : cls >= 3 ? 3 : cls === 2 ? (hv < 0.7 ? 3 : 2) : cls === 1 ? (hv < 0.5 ? 2 : 1) : (hv < 0.55 ? 1 : 0);
      // (the dragon of a rich house carved whole — the model made in Blender, G.Mesh3D 'dragao' — standing where the boards cross
      // at each end of the ridge, looking out along it, the boards' own ends then cut plain; where the machine carries no
      // detail, the dragon cut in boards as before)
      // (every hall has its dragons, most big houses; now and then a house or a cabin whose people carved theirs too, smaller)
      const carved = cross && (style === 3 || (cls === 1 && K.hv(7) < 0.45) || (cls === 0 && K.hv(7) < 0.3));
      // (A1's two heads — 'dragao2' the deeper S of the neck, the long snout, lower: 0.88 m to 1.1 — one or the other by the house's id)
      const DRG = G.Mesh3D && K.hv(8) < 0.5 && G.Mesh3D.has('dragao2') && G.Mesh3D.part('dragao2', 'madeira') ? 'dragao2' : 'dragao';
      const mesh = carved && K.fine && !!(G.Mesh3D && G.Mesh3D.has(DRG) && G.Mesh3D.part(DRG, 'madeira')); if (mesh) style = 0; // (the dragon rides the cross: the boards' ends plain)
      const EMP = cross && K.fine && !!(G.Mesh3D && G.Mesh3D.has('empena') && G.Mesh3D.part('empena', 'cavalo') && G.Mesh3D.part('empena', 'voluta'));
      const bc = nord ? nordWood(K).dark : (P.trim || '#6b4a30'); const ext = cross ? (mesh ? 0.2 : 0.4 + Math.min(0.35, D * 0.06)) : 0;
      const paint = cls >= 2 || (cls === 1 && K.hv(6) < 0.4) ? (P.trim || '#a23c2a') : null;
      if (mesh) { const s = [0.68, 0.76, 0.84, 1][Math.min(3, cls)]; const wc = mixc(paint || bc, bc, 0.35); const ec = cls >= 2 ? (P.acc || '#d8b25a') : '#2a2016'; const M3 = G.Mesh3D;
        for (const e of [-1, 1]) { const p = at(e * (eu + bt / 2 + 0.005), y + h + T / (2 * ca) + bw * 0.42, 0); const d = vec(e, 0, 0); const ry = Math.atan2(d[0], d[2]);
          const m = R3.mat(K.x0 + p[0], K.y0 + p[1], K.z0 + p[2], ry, s, s, s);
          K.as('jamb', () => K.g.put(M3.part(DRG, 'madeira'), m, K.c(wc))); const eye = M3.part(DRG, 'olho'); if (eye) K.g.put(eye, m, K.c(ec)); } }
      K.as('beam', () => { for (const e of [-1, 1]) for (const sd of [-1, 1]) {
        const ub = e * (eu + bt / 2 + 0.005); const sMid = -(T / 2) * sa / ca;
        const a = S(ub, runOf(sd) + (turf ? 0.06 : 0.03), T / 2, sd), b2 = S(ub, cross ? sMid - ext : sMid, T / 2, sd);
        K.bar(a, b2, sc(nN(sd), bw), sc(rU, bt), bc);
        if (cross && style > 0) {
          // (the board's end cut in a horse's head or a scroll — the model made in Blender, G.Mesh3D 'empena': a board's thickness in
          // the gable's plane, growing out from the ridge and up — where the machine carries detail; the boards' own cut elsewhere)
          // (the horse on the houses, the scroll on the big ones: a cabin's own cut is boards)
          if (EMP && (style === 2 ? cls >= 1 : cls >= 2)) { const out = vec(0, 0, -sd); const s = 0.9 + cls * 0.07; const m = R3.mat(K.x0 + b2[0], K.y0 + b2[1], K.z0 + b2[2], Math.atan2(out[0], out[2]), s, s, s);
            K.g.put(G.Mesh3D.part('empena', style === 2 ? 'cavalo' : 'voluta'), m, K.c(style === 2 ? (paint || bc) : bc)); const eye = style === 2 && G.Mesh3D.part('empena', 'olho'); if (eye) K.g.put(eye, m, K.c('#1e1610')); }
          else { const d = [b2[0] - a[0], b2[1] - a[1], b2[2] - a[2]]; const l = Math.hypot(d[0], d[1], d[2]); bargeEnd(K, b2, [d[0] / l, d[1] / l, d[2] / l], vec(0, 0, -sd), sc(rU, bt), bw * 0.8, style, bc, paint, cls >= 2 ? (P.acc || '#d8b25a') : '#1e1610'); } }
      } });
      // (the purlins' ends under the gables, round logs past the boards, their feet in the gable wall — a hand in from its face, a
      // finger short of its inside where the wall is thinner than that: the 6 cm of a shack's let them 4 cm into its room, the
      // barraco#27206 of the generation-15 megalopolis, L-617)
      const inW = K.wallT ? Math.min(0.1, Math.max(0.01, K.wallT - 0.01)) : 0.1;
      if (nord) K.as('beam', () => { for (const e of [-1, 1]) { for (const sd of [-1, 1]) for (const f of [0.42, 0.8]) K.peg(S(e * (L / 2 - inW), sw * f, -0.16, sd), S(e * (eu + 0.07), sw * f, -0.16, sd), 0.075, dim(bc, 0.95));
        K.peg(at(e * (L / 2 - inW), y + h - 0.17, 0), at(e * (eu + 0.08), y + h - 0.17, 0), 0.085, dim(bc, 0.95)); } });
    }
    // a turf roof's log along the eaves, on its hooks, that holds the turf from sliding; the grass growing over it all
    if (turf) {
      const tc = K.turf; const lc = mixc([104, 94, 80], tc.soil, 0.2);
      K.as('bark', () => { for (const sd of [-1, 1]) for (let k = 0; k < 3; k++) { const u0 = -eu + 0.03 + (2 * eu - 0.06) * k / 3, u1 = -eu + 0.03 + (2 * eu - 0.06) * (k + 1) / 3, um = (u0 + u1) / 2;
        const a = S(u0, runOf(sd) + 0.07, 0.09, sd), b2 = S(u1, runOf(sd) + 0.07, 0.09, sd); a[1] -= sagY(um); b2[1] -= sagY(um); K.log(a, b2, 0.085, lc); } });
      if (K.fine) K.as('beam', () => { const n = Math.max(2, Math.round(2 * eu / 0.62)); const dk = dim(P.wr || '#5f4630', 0.8);
        for (const sd of [-1, 1]) for (let k = 0; k < n; k++) { const u = -eu + 2 * eu * (k + 0.5) / n; const sy = -sagY(u);
          const rn = runOf(sd); const a = S(u, rn - 0.12, -0.03, sd), b2 = S(u, rn + 0.2, -0.03, sd), c2 = S(u, rn + 0.19, -0.06, sd), d2 = S(u, rn + 0.19, 0.16, sd); for (const p of [a, b2, c2, d2]) p[1] += sy;
          K.bar(a, b2, sc(nN(sd), 0.045), sc(rU, 0.05), dk); K.bar(c2, d2, sc(tD(sd), 0.045), sc(rU, 0.05), dk); } });
      // (tufts: hanging over the log, standing on the ridge and over the barge boards, scattered on the slopes; a flower now and then)
      const gp = K.gp; const W0 = [K.x0, K.y0, K.z0]; let kk = 0;
      const blade = (p, d, len, w, sw2, tip) => { const k = kk++; const l = Math.hypot(d[0], d[1], d[2]) || 1; const X = W0[0] + p[0], Y = W0[1] + p[1], Z = W0[2] + p[2]; const a = G.hash(seed * 613 + k) * TAU;
        gp.blade(X, Y, Z, w, a, X + d[0] / l * len, Y + d[1] / l * len, Z + d[2] / l * len, tc.tuft, tip || mixc(tc.tip, tc.grass, G.hash(seed + k * 3) * 0.6), sw2); };
      // (a bunch: a few blades a finger wide, no two of a length, from one root, the colour of the turf they grow in, some of them dry. One broad leaf every hand's breadth, all of a size and greener than the roof, was a string of paper flags: L-2945b)
      const SECA = [150, 134, 88]; const tufo = (p, d, lo, hi, q0, ab) => { const n = 3 + Math.floor(G.hash(q0) * 3); for (let q = 0; q < n; q++) { const r = i => G.hash(q0 * 5 + q * 17 + i); blade([p[0] + rU[0] * (r(1) - 0.5) * 0.07, p[1], p[2] + rU[2] * (r(1) - 0.5) * 0.07], add(d, add(sc(rU, (r(2) - 0.5) * ab), [0, (r(3) - 0.5) * 0.3, 0])), lo + (hi - lo) * r(4) * r(5), 0.022 + 0.014 * r(6), 0.6, r(7) < 0.34 ? SECA : mixc(tc.grass, tc.tuft, 0.1 + 0.5 * r(8))); } };
      for (const sd of [-1, 1]) {
        const ne = Math.round(2 * eu / 0.17);
        for (let k = 0; k < ne; k++) { const hh = G.hash(seed * 31 + k * 7 + (sd > 0 ? 1 : 0)), falta = G.hash(seed * 7 + Math.floor(k / 3) * 13 + (sd > 0 ? 5 : 0)); if (hh < 0.18 || falta < 0.22) continue; const u = -eu + 0.08 + (2 * eu - 0.16) * (k + hh * 0.9) / ne; const p = S(u, runOf(sd) + 0.09, T * 0.55, sd); p[1] -= sagY(u); // (over the log and down its face, in patches, with gaps)
          tufo(p, add(sc(tD(sd), 0.34), [0, -0.8, 0]), 0.07, 0.4, seed * 3 + k * 11 + (sd > 0 ? 7 : 0), 0.7); }
        const nsf = Math.round(2 * eu * run * 0.9);
        for (let k = 0; k < nsf; k++) { const i = G.hash(seed * 17 + k * 11 + sd) * nu, j = 0.6 + G.hash(seed * 23 + k * 13 + sd) * (ns - 1.2); const i0 = Math.floor(i), j0 = Math.floor(j);
          const p = top(Math.min(nu, i0), Math.min(ns, j0), sd); const lean = add(nN(sd), add(sc(tD(sd), 0.35), sc(rU, (G.hash(k + seed) - 0.5) * 0.8)));
          for (let q = 0; q < 3; q++) blade([p[0] + (q - 1) * 0.04, p[1] - 0.02, p[2] + (q - 1) * 0.03], add(lean, [0, q * 0.2, 0]), 0.12 + 0.14 * G.hash(k * 3 + q), 0.07, 0.7); }
        for (const e of [-1, 1]) for (let j = 1; j < ns; j++) { const p = top(e < 0 ? 0 : nu, j, sd); tufo([p[0], p[1] + 0.02, p[2]], add(sc(rU, e * 0.5), add(nN(sd), [0, 0.3, 0])), 0.08, 0.26, j * 7 + seed + e, 0.6); }
      }
      const nr = Math.round(2 * eu / 0.2);
      for (let k = 0; k < nr; k++) { if (G.hash(k * 19 + seed) < 0.2) continue; const u = -eu + 0.1 + (2 * eu - 0.2) * (k + G.hash(k * 23 + seed)) / nr; const p = at(u, ridgeY + 0.04 - sagY(u), (G.hash(k * 3 + seed) - 0.5) * 0.2); tufo(p, [(G.hash(k + seed * 5) - 0.5) * 0.5, 1, (G.hash(k * 7 + seed) - 0.5) * 0.5], 0.1, 0.42, k * 29 + seed, 0.8); }
      // (flowers on the old roofs: yellow, white, a pink thrift)
      const nf = Math.round(tc.age * 10); const FL = [[236, 206, 84], [238, 234, 220], [214, 128, 168]];
      for (let k = 0; k < nf; k++) { const sd = k % 2 ? 1 : -1; const p = top(Math.floor(G.hash(seed * 41 + k) * nu), 1 + Math.floor(G.hash(seed * 43 + k) * (ns - 2)), sd); const fc = FL[Math.floor(G.hash(k * 9 + seed) * 3)];
        blade(p, add(nN(sd), [0, 0.6, 0]), 0.2, 0.03, 0.8, [90, 120, 60]); const tp = add(p, sc(add(nN(sd), [0, 0.6, 0]), 0.16)); for (let q = 0; q < 3; q++) blade(tp, [Math.cos(q * 2.1), 0.3, Math.sin(q * 2.1)], 0.06, 0.06, 0.8, fc); }
    }
    K.roof = { at, S, nN, tD, rU, vec, eu, run, T, h, ang, ridgeY, alongZ, L, D, sw, sagY, y };
    return y + h;
  }
  // (where the windows of a wall are, as openings() puts them: their middles along it, the door's place on the ground floor)
  const winAt = (len, n) => { const out = []; for (let k = 0; k < n; k++) out.push(-len / 2 + len * (k + 0.5) / n); return out; };
  // the walls of the classical and the warm lands, as each people builds them — the half-timber of the classical towns as
  // timber standing out of the plaster (posts by the windows and at the corners, rails at the sills and the lintels, braces
  // in the corner panels), the stone socle and the cornice of the Greek and the Roman house, the Egyptian's cornice curving
  // out over its walls with the round moulding at its corners, the Aztec's painted socle and band
  function warmWalls(K, x, z, sx, sz, h, floors, o) {
    const P = K.P; const st = stuff(K.b); const civ = K.st; const fh = h / floors; const wc = o.wall || (K.b.v === 2 ? P.wr : P.wl);
    const frame = st.wall === 'frame' && !o.wall && !o.pat;
    // (the wall itself: plaster where the timber is geometry, the people's stuff otherwise; under eaves, its top band in their shade)
    const w0 = frame ? mixc(wc, [244, 236, 214], 0.25) : wc; const eave = !o.noRoof && (o.roof || P.kind) !== 'flat';
    K.wallCol = w0; K.wallPat = o.pat || (st.wall === 'frame' ? 'plaster' : st.wall); // (the windows' reveals are of the wall: openings())
    K.as(K.wallPat, () => { if (eave) { K.box(x, 0, z, sx, h - 0.45, sz, w0); K.box(x, h - 0.45, z, sx, 0.45, sz, eaveShade(K, w0, h)); } else K.box(x, 0, z, sx, h, sz, w0); });
    const tr = P.trim || '#6b4a30';
    if (frame) {
      const side = doorSide(K.b); const wt = mixc(tr, [74, 52, 36], 0.25); const t = 0.15, pr = 0.035;
      K.as('beam', () => {
        for (const W2 of wallsOf(sx, sz)) {
          const n = Math.max(1, Math.floor(W2.len / 2.3)); const ws = winAt(W2.len, n);
          // (a timber on this face: a along it, from y0 up hy high, wa wide)
          const tb = (a, y0, wa, hy) => K.box(x + (W2.ax ? a : W2.o[0] * (sx / 2 + pr / 2)), y0, z + (W2.ax ? W2.o[1] * (sz / 2 + pr / 2) : a), W2.ax ? wa : pr, hy, W2.ax ? pr : wa, wt);
          const br = (a0, y0, a1, y1) => { const A = [x + (W2.ax ? a0 : W2.o[0] * (sx / 2 + pr / 2)), y0, z + (W2.ax ? W2.o[1] * (sz / 2 + pr / 2) : a0)], B = [x + (W2.ax ? a1 : W2.o[0] * (sx / 2 + pr / 2)), y1, z + (W2.ax ? W2.o[1] * (sz / 2 + pr / 2) : a1)];
            const dx = a1 - a0, dy = y1 - y0, l = Math.hypot(dx, dy); K.bar(A, B, [W2.ax ? -dy / l * t : 0, dx / l * t, W2.ax ? 0 : -dy / l * t], [W2.o[0] * pr, 0, W2.o[1] * pr], wt); };
          for (let f = 0; f < floors; f++) {
            const yb = f * fh, wy = yb + fh * 0.36, wh = Math.min(1.15, fh * 0.38);
            tb(0, yb + 0.02, W2.len, t); tb(0, wy - 0.12, W2.len, 0.1); tb(0, wy + wh + 0.02, W2.len, 0.1);
            const posts = []; ws.forEach((a, k) => { if (f === 0 && W2.side === side && k === Math.floor(n / 2)) posts.push(a - 0.67, a + 0.67); else posts.push(a - 0.48, a + 0.48); });
            for (const a of posts) tb(a, yb + 0.02, t, fh - 0.04);
            // (a brace in each corner panel, leaning toward the corner)
            const first = Math.min(...posts), last = Math.max(...posts);
            if (first + W2.len / 2 > 0.55) { br(-W2.len / 2 + 0.12, yb + 0.12, first - 0.06, wy - 0.12); br(-W2.len / 2 + 0.12, wy + wh + 0.08, first - 0.06, yb + fh - 0.22); }
            if (W2.len / 2 - last > 0.55) { br(W2.len / 2 - 0.12, yb + 0.12, last + 0.06, wy - 0.12); br(W2.len / 2 - 0.12, wy + wh + 0.08, last + 0.06, yb + fh - 0.22); }
          }
        }
        for (const [px, pz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) K.box(x + px * (sx / 2 - 0.06), 0, z + pz * (sz / 2 - 0.06), 0.2, h, 0.2, wt);
      });
    } else if (civ === 'grego' || civ === 'romano' || civ === 'classico') {
      // (a socle of stone round the foot, a band at each floor, a cornice under the eaves)
      K.as(st.base === 'marble' || st.base === 'ashlar' ? st.base : 'stone', () => K.box(x, 0, z, sx + 0.06, 0.42, sz + 0.06, P.base ? P.base[1] : '#8a8478'));
      for (let f = 1; f < floors; f++) K.as(st.wall === 'frame' ? 'plaster' : st.wall, () => K.box(x, f * fh - 0.1, z, sx + 0.08, 0.16, sz + 0.08, dim(wc, 0.86)));
      // (quoins: the Roman house's corners of cut stone, long and short in turn up the wall — the box's edges broken)
      if (K.fine && civ === 'romano' && floors <= 2) K.as(st.base === 'ashlar' ? 'ashlar' : 'stone', () => { const q0 = P.base ? P.base[2] : '#a09a8e'; let k = 0;
        for (const [px, pz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) for (let yy = 0.44, i = 0; yy < h - 0.42; yy += 0.32, i++) { const lng = (i + (px * pz > 0 ? 0 : 1)) % 2 === 0; const la = lng ? 0.46 : 0.26, lb = lng ? 0.26 : 0.46;
          K.box(x + px * (sx / 2 - la / 2 + 0.03), yy, z + pz * (sz / 2 + 0.015), la, 0.29, 0.06, dim(q0, 0.92 + K.hv(240 + k) * 0.12)); K.box(x + px * (sx / 2 + 0.015), yy, z + pz * (sz / 2 - lb / 2 + 0.03), 0.06, 0.29, lb, dim(q0, 0.92 + K.hv(241 + k) * 0.12)); k += 2; } });
    } else if (civ === 'egipcio') {
      K.as('sandstone', () => K.box(x, 0, z, sx + 0.08, 0.36, sz + 0.08, P.base ? P.base[1] : '#cdb98f')); // (a low socle of sandstone under the mud brick)
      // (the round moulding up the corners)
      K.as('mud', () => { for (const [px, pz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) K.cyl(x + px * sx / 2, 0.1, z + pz * sz / 2, 0.09, h - 0.1, dim(wc, 0.92)); });
    } else if (civ === 'asteca') {
      K.as('stucco', () => { K.box(x, 0, z, sx + 0.05, 0.5, sz + 0.05, P.trim2 || '#2fae8f'); K.box(x, 0.5, z, sx + 0.04, 0.08, sz + 0.04, P.trim || '#b33a2a'); });
    }
    // (the floors between storeys and the band at the top: timber in the timber lands, a band of plaster elsewhere)
    if (!frame) K.as(civ === 'grego' || civ === 'romano' || civ === 'egipcio' || civ === 'asteca' ? 'plaster' : 'beam', () => { for (let f = 1; f < floors; f++) if (civ !== 'grego' && civ !== 'romano') K.box(x, f * fh - 0.12, z, sx + 0.14, 0.24, sz + 0.14, civ === 'asteca' ? (P.trim || '#b33a2a') : tr); });
  }
  // the Aztec town house as the god's view draws it: storey on storey, each set back from the one under it, a terrace with its
  // parapet and its pots of flowers at every step, the painted bands at each floor
  function stepped(g, gw, K, o, x, z, sx, sz, h, floors) {
    const P = K.P; const fh = h / floors; const back = Math.min(0.5, Math.min(sx, sz) * 0.12); let top = h;
    for (let f = 0; f < floors; f++) {
      const fx = sx - f * back * 2, fz = sz - f * back * 2, yb = f * fh;
      K.as(stuff(K.b).wall, () => K.box(x, yb, z, fx, fh, fz, f % 2 ? P.wr : P.wl));
      if (!f) K.as('stucco', () => { K.box(x, 0, z, fx + 0.05, 0.5, fz + 0.05, P.trim2 || '#2fae8f'); K.box(x, 0.5, z, fx + 0.04, 0.08, fz + 0.04, P.trim || '#b33a2a'); });
      K.as('stucco', () => K.box(x, yb + fh - 0.36, z, fx + 0.06, 0.3, fz + 0.06, f % 2 ? (P.trim2 || '#2fae8f') : (P.trim || '#b33a2a')));
      K.wallCol = f % 2 ? P.wr : P.wl; K.wallPat = stuff(K.b).wall; openings(g, gw, K, x, z, fx, fz, yb, fh, 1, f === 0 ? o.door : false);
      if (f < floors - 1) {
        // (the terrace: the floor of the step, its low parapet, flowers along it)
        const tx = fx + 0.1, tz = fz + 0.1, pc = (P.par && P.par[0]) || P.wl;
        K.as('slab', () => K.box(x, yb + fh, z, tx, 0.12, tz, P.top || P.wl));
        K.as('stucco', () => { for (const [px, pz, a2, b2] of [[x, z - tz / 2 + 0.07, tx, 0.14], [x, z + tz / 2 - 0.07, tx, 0.14], [x - tx / 2 + 0.07, z, 0.14, tz], [x + tx / 2 - 0.07, z, 0.14, tz]]) K.box(px, yb + fh + 0.12, pz, a2, 0.34, b2, pc); });
        const n = Math.max(2, Math.round(fx / 1.2)); const side = doorSide(K.b); const so = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[side];
        for (let k = 0; k < n; k++) { const a2 = -fx / 2 + fx * (k + 0.5) / n; const px = x + (so[1] ? a2 : so[0] * (tx / 2 - 0.22)), pz = z + (so[1] ? so[1] * (tz / 2 - 0.22) : a2); const py = yb + fh + 0.12;
          K.as('mud', () => K.cyl(px, py, pz, 0.15, 0.26, '#b8683a'));
          const fl = K.hv(130 + k + f * 9) < 0.5 ? [224, 90, 122] : K.hv(140 + k) < 0.5 ? [236, 196, 70] : [96, 164, 72];
          for (let q = 0; q < 3; q++) { const a3 = q * 2.1 + k; K.gp.blade(K.x0 + px, K.y0 + py + 0.24, K.z0 + pz, 0.14, a3, K.x0 + px + Math.cos(a3) * 0.12, K.y0 + py + 0.62, K.z0 + pz + Math.sin(a3) * 0.12, [70, 120, 50], q ? [90, 156, 70] : fl, 0.5); } }
      } else top = roofOf(K, x, z, fx, fz, yb + fh, 'flat');
    }
    K.body = { x, z, sx, sz, door: K.body && K.body.door };
    return top;
  }
  // a balcony of planks on brackets along the wall with the door, on the top floor: its posts and its rail
  function balcony(K, x, z, sx, sz, h, floors) {
    const side = doorSide(K.b); const o = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[side]; const ax = o[1] !== 0;
    const len = (ax ? sx : sz) * 0.72, dep = 0.62, yb = (floors - 1) * h / floors + 0.02; const wc = [118, 86, 58];
    const fx = x + o[0] * sx / 2, fz = z + o[1] * sz / 2; const D = (a, y, n) => [fx + (ax ? a : 0) + o[0] * n, y, fz + (ax ? 0 : a) + o[1] * n];
    const bx = (a, y, n, wa, hy, wn, col) => { const q = D(a, y, n); K.box(q[0], q[1], q[2], ax ? wa : wn, hy, ax ? wn : wa, col); };
    K.as('plankH', () => bx(0, yb, dep / 2, len, 0.07, dep, wc));
    K.as('beam', () => {
      const n = Math.max(3, Math.round(len / 0.32)); for (let k = 0; k <= n; k++) bx(-len / 2 + 0.03 + (len - 0.06) * k / n, yb + 0.07, dep - 0.04, 0.045, 0.85, 0.045, dim(wc, 0.9));
      for (const e of [-1, 1]) bx(e * (len / 2 - 0.03), yb + 0.07, dep / 2, 0.045, 0.85, dep, dim(wc, 0.9));
      bx(0, yb + 0.92, dep - 0.04, len + 0.04, 0.06, 0.08, dim(wc, 0.82));
      // (the brackets under it, into the wall)
      for (const e of [-0.36, 0.36]) K.bar(D(e * len, yb - 0.55, 0.04), D(e * len, yb - 0.02, dep - 0.08), [0, 0.07, 0], ax ? [0.07, 0, 0] : [0, 0, 0.07], dim(wc, 0.85));
    });
  }
  // a plain house body: walls, windows, door, roof — the base of most buildings; the walls of the people's stuff
  // (half-timber in the classical lands, plaster, mud brick, planks), floors between the storeys, a chimney
  function house(g, gw, K, o) {
    o = o || {}; const P = K.P; const inset = o.inset === undefined ? 0.35 : o.inset; const B0 = o.body; // (body: a box given — the shop of a smithy)
    let sx = B0 ? B0.sx : K.w - inset * 2, sz = B0 ? B0.sz : K.d - inset * 2, x = B0 ? B0.x : K.w / 2, z = B0 ? B0.z : K.d / 2; const floors = o.floors || 1; const h = (o.h || 2.6) * floors;
    // (a yard before the door, where a store's goods and a potter's pots stand: the body that much shallower, pushed back)
    if (o.yard && !B0 && K.prog >= 1) { const od0 = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[doorSide(K.b)]; if ((od0[1] ? sz : sx) - o.yard < 3) o = Object.assign({}, o, { yard: 0 }); // (a lot too shallow keeps its whole body)
      else if (od0[1]) { sz -= o.yard; z -= od0[1] * o.yard / 2; } else { sx -= o.yard; x -= od0[0] * o.yard / 2; } }
    const built = K.prog; const st = stuff(K.b);
    if (built >= 1 || o.body) { const sd = doorSide(K.b); K.body = { x, z, sx, sz, door: o.door === false ? null : { side: sd, o: { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[sd], a: 0, w: 1.42 } }; }
    // (the north builds in timber whatever the house is for: its walls, door, windows and turf as the longhouse's)
    if (styleOf(K.b) === 'nordico' && built >= 1 && (!o.pat || o.pat === 'plankV') && (o.roof || P.kind) === 'turf' && !o.noRoof) { const t = nordHouse(g, gw, K, o, x, z, sx, sz, h, floors); if (o.yard) yardFence(K, o.yard); return t; }
    const wallsH = h * (built < 1 ? G.clamp(built / 0.8, 0.08, 1) : 1);
    if (built < 1) {
      // (going up: its walls as high as the work has got, the scaffold round them)
      K.as(o.pat || (o.wall ? 'plaster' : st.wall), () => K.box(x, 0, z, sx, wallsH, sz, o.wall || (K.b.v === 2 ? P.wr : P.wl)));
      K.as('beam', () => { for (let f = 1; f < floors && wallsH > f * h / floors; f++) K.box(x, f * h / floors - 0.12, z, sx + 0.14, 0.24, sz + 0.14, P.trim || '#6b4a30'); });
      scaffold(K, x, z, sx, sz, h); return h;
    }
    // (a house stands on its own footing of stones; the halls and the yards whose things stand round them keep the plinth)
    if (!o.plinth) footing(K, x, z, sx, sz, K.st !== 'egipcio' && K.st !== 'asteca' && portal(K) > 1);
    if (K.st === 'asteca' && floors > 1 && (o.roof || P.kind) === 'flat' && !o.noRoof && !o.wall) return stepped(g, gw, K, o, x, z, sx, sz, h, floors);
    warmWalls(K, x, z, sx, sz, h, floors, o);
    // (the band under the eaves: a cornice of cut stone in two steps in the Roman and the Greek town, timber in the classical,
    // painted in the Egyptian)
    if (K.st === 'romano' || K.st === 'grego') { const cs = P.base ? P.base[2] : '#a09a8e'; K.as(K.st === 'grego' ? 'marble' : 'ashlar', () => { K.box(x, h - 0.24, z, sx + 0.08, 0.13, sz + 0.08, cs); K.box(x, h - 0.11, z, sx + 0.2, 0.11, sz + 0.2, dim(cs, 0.95)); }); }
    else K.as(K.st === 'egipcio' ? 'stucco' : 'beam', () => K.box(x, h - 0.2, z, sx + 0.1, 0.2, sz + 0.1, K.st === 'egipcio' ? (P.trim || '#2f8f8a') : (P.trim || '#6b4a30')));
    openings(g, gw, K, x, z, sx, sz, 0, h, floors, o.door);
    // (the wooden balcony of the classical and the southern town houses, on the floor under the roof, over the door)
    if (floors >= 2 && (K.st === 'classico' || K.st === 'grego' || K.st === 'romano') && (K.b.type === 'sobrado' || K.b.type === 'insula') && K.hv(18) < 0.75) balcony(K, x, z, sx, sz, h, floors);
    const top = o.noRoof ? h : roofOf(K, x, z, sx, sz, h, o.roof, o.roofCols);
    // (the flat roofs of the south, as the god draws them: the Egyptian house with its awning of cloth and its wind-catcher,
    // the Aztec one with a band of colour under the parapet and pots of plants on the terrace)
    const civ = styleOf(K.b);
    if (!o.noRoof && (o.roof || P.kind) === 'flat' && K.b.type !== 'cadeia') {
      if (civ === 'egipcio') {
        K.as('beam', () => { for (const [px, pz] of [[-0.3, -0.25], [0.05, -0.25], [0.05, 0.2], [-0.3, 0.2]]) K.box(x + px * sx, h + 0.25, z + pz * sz, 0.1, 1.5, 0.1, '#7a5a3a'); });
        K.as('cloth', () => K.rbox(x - 0.12 * sx, h + 1.72, z - 0.02 * sz, sx * 0.42, 0.05, sz * 0.52, '#e8e0c8', 0, 0.08));
        K.as(stuff(K.b).wall, () => { K.box(x + 0.3 * sx, h + 0.25, z - 0.28 * sz, 0.7, 1.6, 0.7, P.wl); }); K.box(x + 0.3 * sx, h + 1.1, z - 0.28 * sz + 0.36, 0.5, 0.55, 0.04, '#3a2a1c');
      } else if (civ === 'asteca') {
        K.as('stucco', () => K.box(x, h - 0.35, z, sx + 0.08, 0.3, sz + 0.08, P.trim || '#b33a2a'));
        for (let k = 0; k < 3; k++) { const px = x - sx * 0.3 + k * sx * 0.3, pz = z + sz * 0.3; K.as('mud', () => K.cyl(px, h + 0.25, pz, 0.22, 0.32, '#b8683a')); K.gp.blade(K.x0 + px, K.y0 + h + 0.55, K.z0 + pz, 0.18, k, K.x0 + px + 0.1, K.y0 + h + 1.05, K.z0 + pz, [70, 120, 50], k % 2 ? [90, 160, 70] : [224, 90, 122], 0.5); K.gp.blade(K.x0 + px, K.y0 + h + 0.55, K.z0 + pz, 0.18, k + 1.6, K.x0 + px - 0.12, K.y0 + h + 0.95, K.z0 + pz + 0.05, [70, 120, 50], [96, 164, 72], 0.5); }
      }
    }
    if (o.chimney) { K.as('stone', () => { const cx = x + sx * 0.28, cz = z - sz * 0.18; K.box(cx, h * 0.6, cz, 0.62, top - h * 0.6 + 0.8, 0.62, P.base ? P.base[1] : '#6f6a60'); K.box(cx, top + 0.8, cz, 0.78, 0.14, 0.78, P.base ? P.base[0] : '#8a8478'); });
      B3.chim.set(K.b.id, [K.x0 + x + sx * 0.28, K.y0 + top + 0.95, K.z0 + z - sz * 0.18]); } // (where its smoke comes out: FX3D)
    if (o.yard) yardFence(K, o.yard);
    return top;
  }
  // a rune stone (the model made in Blender, G.Mesh3D 'runa': its foot a quarter of a metre in the ground), at (x, z) of the lot,
  // its carved face turned ry from +Z, s its size: granite, the serpent band painted red, the runes cut dark. False: no model
  B3.runeStone = (...a) => runeStone(...a); // (for what lies about a building: the stone at a northern town's first well, Props3D)
  function runeStone(K, x, z, ry, s) {
    const M3 = G.Mesh3D; if (!M3 || !M3.has('runa') || !M3.part('runa', 'pedra')) return false;
    const y = K.footed || BASELESS[K.b.type] ? Math.min(K.gy(x - 0.4, z), K.gy(x + 0.4, z), K.gy(x, z)) : 0; const m = R3.mat(K.x0 + x, K.y0 + y, K.z0 + z, ry, s, s, s);
    const P = K.P; const rock = mixc(P.base ? P.base[1] : '#6f6a60', [128, 124, 116], 0.5);
    K.as('rock', () => K.g.put(M3.part('runa', 'pedra'), m, K.c(rock)));
    for (const [part, col] of [['faixa', P.trim || '#a23c2a'], ['runas', dim(rock, 0.42)], ['olho', '#e8e0c8']]) { const pg = M3.part('runa', part); if (pg) K.g.put(pg, m, K.c(col)); }
    return true;
  }
  // the inn's sign beside its door: an iron arm out of the wall at the height of the lintel, the board hanging from it on two
  // chains, painted (a jug, the people's gold on it)
  B3.innSignSide = b => (hv0(b, 23) < 0.5 ? -1 : 1); // (the side of its door the sign hangs on — the slate at the door goes under it: G.Dentro3D, P5, D-749)
  function innSign(K) {
    const B = K.body; if (!B || !B.door) return; const d = B.door, o = d.o, ax = o[1] !== 0; const P = K.P;
    const wall = ax ? B.z + o[1] * B.sz / 2 : B.x + o[0] * B.sx / 2; const side = B3.innSignSide(K.b); const a = (ax ? B.x : B.z) + d.a + side * (d.w / 2 + 0.35);
    const at = (aa, y, n) => (ax ? [aa, y, wall + o[1] * n] : [wall + o[0] * n, y, aa]); const y = 2.45;
    K.as('iron', () => { K.bar(at(a, y, 0), at(a, y, 0.82), [0, 0.04, 0], ax ? [0.03, 0, 0] : [0, 0, 0.03], '#2e2b28'); K.bar(at(a, y - 0.35, 0), at(a, y - 0.02, 0.5), [0, 0.03, 0], ax ? [0.02, 0, 0] : [0, 0, 0.02], '#2e2b28');
      for (const n of [0.22, 0.68]) K.log(at(a, y - 0.2, n), at(a, y, n), 0.008, '#3a3632'); });
    const c = at(a, y - 0.66, 0.45); K.as('jamb', () => K.box(c[0], c[1], c[2], ax ? 0.05 : 0.62, 0.46, ax ? 0.62 : 0.05, P.trim || '#6b4a30'));
    K.as('jamb', () => { for (const s2 of [-1, 1]) { const q = at(a + s2 * 0.032, y - 0.6, 0.45); K.box(q[0], q[1], q[2], ax ? 0.012 : 0.4, 0.3, ax ? 0.4 : 0.012, P.acc || '#d8b25a'); } });
  }
  // the yard before the door of a store, a barn, a potter's (house's o.yard): fenced from the body's front corners to the edge
  // of the lot, the gate open before the door — in the north stakes and wattle and a walk of planks over the mud to the door,
  // elsewhere a low wall of the people's stuff with its cap. What stands in it is Props3D's (K.body.yard: how deep it is)
  function yardFence(K, deep) {
    const B = K.body; if (!B || !B.door || K.prog < 1) return; const P = K.P; const d = B.door; const o = d.o; const ax = o[1] !== 0; const sg = o[0] + o[1];
    const len = ax ? B.sx : B.sz, mid = ax ? B.x : B.z, wall = ax ? B.z + o[1] * B.sz / 2 : B.x + o[0] * B.sx / 2;
    const n1 = Math.abs((sg > 0 ? (ax ? K.d : K.w) : 0) - wall) - 0.16; if (n1 < 0.8) return; B.yard = { deep, n1, side: d.side };
    // (a point of the yard: a along the wall, n out from it; the ground there)
    const at = (a, n) => (ax ? [a, wall + o[1] * n] : [wall + o[0] * n, a]); const gyA = (a, n) => { const p = at(a, n); return K.footed ? K.gy(p[0], p[1]) : 0; };
    const a0 = mid - len / 2 + 0.06, a1 = mid + len / 2 - 0.06, ga = mid + d.a, gh = 0.72; // (the gate: its half width, before the door)
    const runs = [[a0, n1, ga - gh, n1], [ga + gh, n1, a1, n1], [a0, 0.32, a0, n1], [a1, 0.32, a1, n1]].filter(r => Math.hypot(r[2] - r[0], r[3] - r[1]) > 0.3); // (the sides from clear of the footing's stones)
    const nord = K.st === 'nordico'; const hv = k => K.hv(600 + k);
    if (nord) {
      // (stakes driven in a little crooked, wattle woven between them, its top uneven; the gate's posts taller)
      const stake = [96, 78, 58], wat = mixc([142, 118, 84], [118, 104, 82], hv(1) * 0.6); let q = 0;
      for (const [aA, nA, aB, nB] of runs) {
        const L = Math.hypot(aB - aA, nB - nA), n = Math.max(1, Math.round(L / 0.9));
        for (let k = 0; k <= n; k++) { const f = k / n, a = aA + (aB - aA) * f, nn = nA + (nB - nA) * f; const p = at(a, nn), y = gyA(a, nn), lean = (hv(10 + q++) - 0.5) * 0.06;
          K.as('bark', () => K.log([p[0], y - 0.2, p[1]], [p[0] + lean, y + 0.92 + hv(40 + q) * 0.1, p[1] - lean], 0.042, stake)); }
        for (let k = 0; k < n; k++) { const fa = k / n, fb = (k + 1) / n; const A = at(aA + (aB - aA) * fa, nA + (nB - nA) * fa), Bp = at(aA + (aB - aA) * fb, nA + (nB - nA) * fb);
          const yA = gyA(aA + (aB - aA) * fa, nA + (nB - nA) * fa), yB = gyA(aA + (aB - aA) * fb, nA + (nB - nA) * fb); const y = Math.min(yA, yB) - 0.06, top = Math.max(yA, yB) + 0.74 + hv(70 + q++) * 0.08;
          const l = Math.hypot(Bp[0] - A[0], Bp[1] - A[1]); K.as('wattle', () => K.rbox((A[0] + Bp[0]) / 2, y, (A[1] + Bp[1]) / 2, l, top - y, 0.07, wat, -Math.atan2(Bp[1] - A[1], Bp[0] - A[0]))); }
      }
      K.as('beam', () => { for (const s of [-1, 1]) { const a = ga + s * gh; const p = at(a, n1), y = gyA(a, n1); K.box(p[0], y - 0.25, p[1], 0.15, 1.42, 0.15, nordWood(K).dark); } });
      // (the walk of planks laid across the mud from the step to the gate)
      const nP = Math.floor((n1 - 0.42) / 0.27);
      // (each plank on the ground as it is drawn — on a slope a plank laid flat went into the ground at its high end)
      K.as(ax ? 'beamX' : 'beamZ', () => { for (let k = 0; k < nP; k++) { const nn = 0.5 + k * 0.27, a0 = ga + (hv(90 + k) - 0.5) * 0.06, hl = (1.05 + hv(110 + k) * 0.1) / 2, sk = (hv(150 + k) - 0.5) * 0.08;
        const pa = at(a0 - hl, nn - sk), pb = at(a0 + hl, nn + sk); laid(K.g, [K.x0 + pa[0], K.z0 + pa[1]], [K.x0 + pb[0], K.z0 + pb[1]], 0.24, 0.05, K.c(mixc([128, 104, 74], [104, 92, 78], hv(130 + k)))); } });
    } else {
      // (a low wall of stone, mud brick or plastered, its cap of slabs; the gate between two piers)
      const pat = K.st === 'egipcio' ? 'mud' : K.st === 'grego' ? 'whitewash' : K.st === 'asteca' ? 'stucco' : 'stone'; const wc = pat === 'stone' ? (P.base ? P.base[1] : '#8a8478') : (P.wl || '#efe2c4');
      for (const [aA, nA, aB, nB] of runs) { const A = at(aA, nA), Bp = at(aB, nB); const l = Math.hypot(Bp[0] - A[0], Bp[1] - A[1]); const yA = gyA(aA, nA), yB = gyA(aB, nB), y = Math.min(yA, yB) - 0.1, top = Math.max(yA, yB) + 0.78; const ry = -Math.atan2(Bp[1] - A[1], Bp[0] - A[0]);
        K.as(pat, () => K.rbox((A[0] + Bp[0]) / 2, y, (A[1] + Bp[1]) / 2, l + 0.24, top - y, 0.24, wc, ry));
        K.as('slab', () => K.rbox((A[0] + Bp[0]) / 2, top, (A[1] + Bp[1]) / 2, l + 0.3, 0.07, 0.32, K.st === 'asteca' ? (P.trim || '#b33a2a') : dim(P.base ? P.base[2] : '#a09a8e', 0.95), ry)); }
      K.as(pat, () => { for (const s of [-1, 1]) { const a = ga + s * (gh + 0.1); const p = at(a, n1), y = gyA(a, n1); K.box(p[0], y - 0.1, p[1], 0.38, 1.12, 0.38, dim(pat === 'stone' ? wc : P.wl || '#efe2c4', 0.94)); } });
    }
  }
  // a timber building of the north that is not a home — the workshop, the store, the barn, the hall: the longhouse's walls,
  // door, windows and turf over the body the house's kind asks for, a chimney of stone where a fire works, the smoke hole
  // elsewhere; the hall-like ones (temple, chief's house, barracks, inn) carved as the rich carve theirs
  function nordHouse(g, gw, K, o, x, z, sx, sz, h, floors) {
    const P = K.P; const cls = K.cls = ({ temple: 2, palacio: 3, paco: 3, quartel: 2, taverna: 2, administracao: 2, coletoria: 1, biblioteca: 2 })[K.b.type] || 1;
    const side = doorSide(K.b); const along = sx > sz + 0.01 ? true : sz > sx + 0.01 ? false : ridgeX(K.b, side); const hf = h / floors;
    if (!o.plinth) footing(K, x, z, sx, sz);
    nordWalls(K, x, z, sx, sz, h, cls, side, o.wall);
    if (floors > 1) K.as('beam', () => { for (let f = 1; f < floors; f++) K.box(x, f * hf - 0.12, z, sx + 0.12, 0.22, sz + 0.12, P.wr || '#5f4630'); });
    const door = o.door === false ? null : nordDoor(K, x, z, sx, sz, hf, side, cls, along);
    for (let f = 0; f < floors; f++) nordWindows(gw, K, x, z, sx, sz, hf, cls, along, door, f * hf);
    if (K.footed) wallGrass(K, x, z, sx, sz, door);
    const top = roofOf(K, x, z, sx, sz, h, 'turf', null, !along);
    nordGables(gw, K, cls);
    if (o.chimney) {
      // (a chimney of fieldstone through the turf, its cap a flat stone)
      const R = K.roof; const u = R.L * 0.22, v = -R.D * 0.18; const c0 = R.at(u, 0, v); const yTop = top + 0.75;
      K.as('rock', () => { K.box(c0[0], h * 0.6, c0[2], 0.7, yTop - h * 0.6, 0.7, P.base ? P.base[1] : '#6f6a60'); K.box(c0[0], yTop, c0[2], 0.86, 0.12, 0.86, P.base ? P.base[0] : '#8a8478'); });
      B3.chim.set(K.b.id, [K.x0 + c0[0], K.y0 + yTop + 0.2, K.z0 + c0[2]]);
    } else smokeHole(K, cls);
    K.body = { x, z, sx, sz, door };
    return top;
  }
  // the smithy and the workshop, as the god's view draws the forge: the shop behind and, on the side of its door, the open
  // work floor under a roof on posts — for the smith, the hearth of stone against the shop's wall with its hood and its tall
  // chimney. What is worked there (the anvil, the tub, the coal and the tools; the bench, the trestle, the planks) is
  // Props3D's, on the floor this leaves (K.body.floor)
  function smithy(g, gw, K, o) {
    if (K.prog < 1) return house(g, gw, K, o);
    const P = K.P; const side = doorSide(K.b); const od = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[side]; const ax = od[1] !== 0;
    // (the lot's frame: a along the door's wall, n from the back toward the door)
    const hd = (ax ? K.d : K.w) / 2, inset = 0.35; const wid = (ax ? K.w : K.d) - inset * 2, dep = hd * 2 - inset * 2;
    const at = (a, y, n) => [K.w / 2 + (ax ? a : od[0] * n), y, K.d / 2 + (ax ? od[1] * n : a)];
    const fd = Math.min(2.7, dep * 0.36), bd = dep - fd, nb = -hd + inset + bd / 2, nf0 = -hd + inset + bd, nf1 = hd - 0.16;
    const c = at(0, 0, nb); const top = house(g, gw, K, Object.assign({}, o, { body: { x: c[0], z: c[2], sx: ax ? wid : bd, sz: ax ? bd : wid }, chimney: o.kind === 'forge' ? false : o.chimney }));
    const B = K.body; const doorA = B && B.door ? B.door.a : 0; const h = o.h || 3.2;
    // (the floor: on a footing house, beaten earth a step over the ground, its edge of stones; on a plinth, the plinth)
    const fy = K.footed ? -0.24 : 0; const nord = K.st === 'nordico';
    if (K.footed) { const m = at(0, 0, (nf0 + nf1) / 2); K.as('soil', () => K.box(m[0], K.lo - K.y0 - 0.1, m[2], ax ? wid : nf1 - nf0, K.y0 - K.lo + 0.1 + fy, ax ? nf1 - nf0 : wid, [112, 94, 72]));
      const e = at(0, 0, nf1 - 0.1); K.as('rock', () => K.box(e[0], fy - 0.18, e[2], ax ? wid + 0.06 : 0.2, 0.22, ax ? 0.2 : wid + 0.06, P.base ? P.base[2] : '#8e877b')); }
    // (the posts and the beam along the front, the roof of the floor sloping down from the shop's wall)
    const ph = Math.min(2.3, h - 0.5), wc = nord ? (P.wr || '#5f4630') : '#6a5038'; const np = wid > 5.5 ? 3 : 2;
    K.as('beam', () => { for (let k = 0; k < np; k++) { const a = -wid / 2 + 0.12 + (wid - 0.24) * k / (np - 1); if (np === 3 && k === 1 && Math.abs(a - doorA) < 0.9) continue; const p = at(a, 0, nf1 - 0.14); K.box(p[0], fy, p[2], 0.2, ph - fy, 0.2, wc); }
      const p = at(0, 0, nf1 - 0.14); K.box(p[0], ph - 0.18, p[2], ax ? wid : 0.22, 0.2, ax ? 0.22 : wid, wc); });
    const rA = at(0, h - 0.06, nf0 - 0.04), rB = at(0, ph - 0.05, nf1 + 0.22);
    const tt = nord ? turfTone(K) : null; const seed = K.b.id & 1023;
    K.as(nord ? 'turf' : (stuff(K.b).tile === 'mud' ? 'tile' : stuff(K.b).tile), () => K.bar(rA, rB, [0, 0.14, 0], ax ? [wid + 0.36, 0, 0] : [0, 0, wid + 0.36], nord ? (X, Y, Z) => { const a = vnoise(X * 0.6, Z * 0.6, seed); return qc(mixc(mixc(tt.grass, tt.dry, G.clamp((a - 0.55) * 3, 0, 0.7)), tt.moss, G.clamp((0.45 - a) * 3, 0, 0.8))); } : ((P.roof && P.roof[1]) || '#94452d')));
    K.as('plankH', () => K.bar([rA[0], rA[1] - 0.09, rA[2]], [rB[0], rB[1] - 0.09, rB[2]], [0, 0.04, 0], ax ? [wid + 0.3, 0, 0] : [0, 0, wid + 0.3], dim(wc, 0.85)));
    // (the smith's hearth against the wall, away from the door, its hood and the chimney through the roof)
    let hearthA = null;
    if (o.kind === 'forge') {
      hearthA = (doorA > 0.2 ? -1 : doorA < -0.2 ? 1 : K.hv(15) < 0.5 ? -1 : 1) * (wid / 2 - 0.95); const hc = P.base ? P.base[1] : '#6f6a60';
      const p = at(hearthA, 0, nf0 + 0.5); K.as('rock', () => { K.box(p[0], fy, p[2], 1.3, 0.82 - fy, 1.0, hc); K.hip(p[0], 1.65, p[2], 1.3, 0.75, 1.0, dim(hc, 0.9)); });
      K.box(p[0], 0.83, p[2], 0.95, 0.05, 0.62, '#2a1a14'); for (let k = 0; k < 4; k++) K.sph(p[0] + (K.hv(16 + k) - 0.5) * 0.6, 0.86, p[2] + (K.hv(20 + k) - 0.5) * 0.36, 0.07, k % 2 ? '#a8401c' : '#d06428', 0.04);
      const R = K.roof; const q = at(hearthA, 0, nf0 - 0.36); let yT = top + 0.8;
      if (R) { const v = R.alongZ ? q[0] - B.x : q[2] - B.z; yT = Math.max(R.y + 1.2, R.y + R.h - Math.tan(R.ang) * Math.abs(v) + R.T / Math.cos(R.ang) + 1.1); }
      K.as('rock', () => { K.box(q[0], 1.6, q[2], 0.66, yT - 1.6, 0.66, hc); K.box(q[0], yT, q[2], 0.82, 0.12, 0.82, P.base ? P.base[0] : '#8a8478'); });
      B3.chim.set(K.b.id, [K.x0 + q[0], K.y0 + yT + 0.2, K.z0 + q[2]]);
    }
    if (B) B.floor = { ax, od, a0: -wid / 2 + 0.2, a1: wid / 2 - 0.2, n0: nf0 + 0.08, n1: nf1 - 0.3, y: fy, doorA, hearthA, kind: o.kind, at };
    return top;
  }
  // the longhouse of the northern people (the god's view: low planked walls, a roof of turf on them, the door in the long
  // side; f: its length and walls grow with the storeys). It stands on a sill on a footing of stones — corner posts, posts
  // between the planks, the wall plate under the eaves; a door in its portal, with its iron; a few small windows with
  // shutters; the turf roof with its log and its crossed, carved barge boards; the smoke hole on the ridge. How rich it is
  // (cls: 0 a cabin, 1 a house, 2 a big house, 3 a hall) shows in its size, its carving, its paint, its shields; its own id
  // picks the rest — a woodshed at one end, the door off the middle, the windows and shutters, the age of its turf
  function longhouse(g, gw, K, f) {
    f = f || 1; const cls = f < 0.8 ? 0 : f < 1.5 ? 1 : f < 2.5 ? 2 : 3; K.cls = cls;
    const side = doorSide(K.b); const od = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[side];
    // (the ridge along the lot's long side; on a square lot along the wall with the door — the door in the long side, as
    // the north builds — save now and then a house entered by its gable)
    const along = K.w > K.d + 0.01 ? true : K.d > K.w + 0.01 ? false : ridgeX(K.b, side);
    const Ll = along ? K.w : K.d, Dl = along ? K.d : K.w;
    let ll = Math.min(Ll - 0.4, Ll * (0.84 + f * 0.04)); const dd = Dl * 0.64; const h = 1.7 + f * 0.45;
    let x = K.w / 2, z = K.d / 2;
    if (K.prog < 1) {
      // (going up: the footing laid, the sill and the corner posts standing, the planks rising with the work; the scaffold round)
      const lx = along ? ll : dd, lz = along ? dd : ll, k = K.prog; const wd = K.P.wr || '#5f4630';
      if (k > 0.08) footing(K, x, z, lx, lz);
      if (k > 0.2) K.as('beam', () => { K.box(x, 0, z, lx + 0.1, 0.2, lz + 0.1, dim(wd, 0.92)); const ph = h * G.clamp((k - 0.2) / 0.4, 0.1, 1); for (const [px, pz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) K.box(x + px * (lx / 2 - 0.08), 0, z + pz * (lz / 2 - 0.08), 0.26, ph, 0.26, wd); });
      if (k > 0.45) K.as('plankV', () => K.box(x, 0.2, z, lx - 0.06, h * G.clamp((k - 0.45) / 0.45, 0.05, 1) - 0.2, lz - 0.06, mixc(K.P.wl || '#7e5e40', [168, 132, 92], 0.35)));
      scaffold(K, x, z, lx, lz, h + 2); return;
    }
    const gableDoor = along ? od[0] !== 0 : od[1] !== 0;
    // (a woodshed against one gable — never the door's — the house itself that much shorter)
    let lean = 0, lt = 0; if (cls <= 1 && K.hv(1) < 0.42) { lean = gableDoor ? -(along ? od[0] : od[1]) : (K.hv(2) < 0.5 ? -1 : 1); lt = Math.min(1.05, ll * 0.27); ll -= lt; if (along) x -= lean * lt / 2; else z -= lean * lt / 2; }
    const lx = along ? ll : dd, lz = along ? dd : ll;
    footing(K, x, z, lx, lz);
    nordWalls(K, x, z, lx, lz, h, cls, side);
    const door = nordDoor(K, x, z, lx, lz, h, side, cls, along);
    nordWindows(gw, K, x, z, lx, lz, h, cls, along, door); wallGrass(K, x, z, lx, lz, door);
    const top = roofOf(K, x, z, lx, lz, h, 'turf', null, !along);
    nordGables(gw, K, cls);
    smokeHole(K, cls);
    if (lean) leanTo(K, x, z, lx, lz, h, lean, lt, along);
    if (cls >= 3) shields(K, x, z, lx, lz, h, along, door);
    // (the body's box and its door, for what lies about the house: Props3D; a woodshed's end is taken)
    K.body = { x, z, sx: lx, sz: lz, door, lean: lean ? (along ? [lean, 0] : [0, lean]) : null, along };
    return top;
  }
  // the straw of a roof: gold the year it is laid, silvered by its years, mossy on the side the sun does not reach, gold again in the patches somebody mended — none where nobody mends (G.Atmos.wear)
  function palhaTom(K, X, Z, up, nz, seed) {
    const w = wornBy(K.b), y = K.hv(3), a = vnoise(X * 0.5, Z * 0.5, seed + 3), q = vnoise(X * 1.7, Z * 1.7, seed + 5), m = vnoise(X * 0.8 + 9, Z * 0.8, seed + 11);
    let cc = mixc([196, 164, 100], [146, 134, 112], G.clamp(0.36 + y * 0.44 + (q - 0.5) * 0.3 - nz * 0.1, 0, 0.92)); cc = mixc(cc, [98, 102, 66], G.clamp((0.4 - a - nz * 0.14 + y * 0.18 + (1 - up) * 0.1) * 2.2, 0, 0.42));
    if (m > 0.74 && !(w && w.care === 0)) cc = mixc(cc, [212, 172, 92], G.clamp((m - 0.74) * 9, 0, 0.7)); const f = 0.88 + q * 0.22; return qc([cc[0] * f, cc[1] * f, cc[2] * f]);
  }
  // the walls of a timber house of the north: planks standing on a sill, corner posts, posts between the planks (not on the
  // wall with the door), the wall plate under the eaves; a painted band on the houses of the rich
  // (the timber of the north: dark and weathered, not the paint-box brown — each house its own shade of the years)
  function nordWood(K) {
    const P = K.P; const base = mixc(P.wl || '#7e5e40', K.hv(10) < 0.5 ? [92, 82, 70] : [120, 92, 66], 0.2 + K.hv(11) * 0.3);
    return { wall: calm(base, 0.68, 0.86), dark: calm(P.wr || '#5f4630', 0.7, 0.88) };
  }
  function nordWalls(K, x, z, lx, lz, h, cls, side, wallCol) {
    const P = K.P; const NW = nordWood(K); const wd = NW.dark;
    const wall = wallCol ? calm(mixc(wallCol, [126, 94, 64], 0.08 + K.hv(11) * 0.1), 0.8, 0.88) : NW.wall;
    // (the wall, its top band in the shade of the eaves — the roof's volume where no shadow of contact is drawn)
    K.as('plankV', () => { K.box(x, 0, z, lx, h - 0.45, lz, wall); K.box(x, h - 0.45, z, lx, 0.45, lz, eaveShade(K, wall, h)); });
    // (an old house mended: a plank or three replaced, fresher than the grey ones round them — where, by its id)
    const age = K.hv(3); if (K.fine && age > 0.45) K.as('plankV', () => { const n = 1 + Math.floor((age - 0.45) * 5.5); let k = 0;
      for (const W2 of wallsOf(lx, lz)) { if (k >= n) break; if (K.hv(230 + k * 3) < 0.35) continue; const a = (K.hv(231 + k * 3) - 0.5) * (W2.len - 0.9); const w2 = 0.2 + K.hv(232 + k * 3) * 0.08; k++;
        K.box(x + (W2.ax ? a : W2.o[0] * (lx / 2 + 0.006)), 0.22, z + (W2.ax ? W2.o[1] * (lz / 2 + 0.006) : a), W2.ax ? w2 : 0.02, h - 0.44, W2.ax ? 0.02 : w2, mixc(wall, [168, 132, 92], 0.42)); } });
    K.as('beam', () => {
      K.box(x, 0, z, lx + 0.1, 0.2, lz + 0.1, dim(wd, 0.92)); K.box(x, h - 0.2, z, lx + 0.09, 0.2, lz + 0.09, wd);
      for (const [px, pz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) K.box(x + px * (lx / 2 - 0.08), 0, z + pz * (lz / 2 - 0.08), 0.26, h, 0.26, wd);
      if (K.fine) for (const W2 of wallsOf(lx, lz)) { if (W2.side === side) continue; const nb = bays(W2.len);
        for (let k = 1; k < nb; k++) { const a = -W2.len / 2 + W2.len * k / nb; K.box(x + (W2.ax ? a : W2.o[0] * (lx / 2 + 0.012)), 0.2, z + (W2.ax ? W2.o[1] * (lz / 2 + 0.012) : a), W2.ax ? 0.15 : 0.05, h - 0.4, W2.ax ? 0.05 : 0.15, dim(wd, 1.06)); } }
    });
    if (cls >= 2) K.as('beam', () => K.box(x, h - 0.31, z, lx + 0.03, 0.09, lz + 0.03, P.trim || '#a23c2a'));
  }
  // (a wall's colour darkening up to the eaves over it: ×0.78 at the top h — a colour of the point, for the band's box)
  const eaveShade = (K, col, h) => { const top = K.y0 + h - 0.02, lo = dim(col, 0.78); return (X, Y) => (Y > top ? lo : col); };
  // (the four walls of a box: the side each faces, its outward way, whether it runs along X, its length; and how many bays)
  const wallsOf = (lx, lz) => [{ side: 'S', o: [0, 1], ax: true, len: lx }, { side: 'N', o: [0, -1], ax: true, len: lx }, { side: 'E', o: [1, 0], ax: false, len: lz }, { side: 'W', o: [-1, 0], ax: false, len: lz }];
  const bays = len => Math.max(1, Math.round(len / 1.25));
  // the door of a timber house of the north: planks in a portal of posts and a lintel, a threshold, the iron straps of its
  // hinges and a ring; on the better houses a carved peak over it and paint, on a gable a little roof on brackets; the
  // stone step before it, down to the ground. Gives back where it is (for the windows to keep clear of it)
  function nordDoor(K, x, z, lx, lz, h, side, cls, along) {
    const P = K.P; const o = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[side]; const ax = o[1] !== 0;
    const len = ax ? lx : lz; const gable = along ? !ax : ax;
    const dw = cls >= 3 ? 1.25 : cls >= 2 ? 1.05 : 0.9; let dh = Math.min(cls >= 2 ? 2.05 : 1.8, gable ? h + 0.45 : h - 0.24); // (widths in steps of 5 cm: the door picture's own)
    // (the carved portal — the model made in Blender, G.Mesh3D 'portal': two jambs and a heavy lintel round a door of 1.0 × 1.9 m,
    // the interlace in relief, its threshold half in the ground — where the machine carries detail: scaled to this door, its
    // lintel kept under the eaves, so a cabin's door is a low one, as the north's were)
    const PT = K.fine && (cls >= 1 || K.hv(27) < 0.5) && !!(G.Mesh3D && G.Mesh3D.has('portal') && G.Mesh3D.part('portal', 'madeira')); let psy = 0; // (every house and hall; half the cabins)
    if (PT) { psy = Math.min(dh / 1.9, (gable ? h + 0.7 : h - 0.04) / 2.3); dh = 1.9 * psy; }
    const nb = bays(len); const off = gable || nb < 3 ? 0 : (K.hv(6) < 0.5 ? -1 : 1) * (K.hv(6) < 0.25 || K.hv(6) > 0.75 ? len / nb : 0);
    const fx = x + o[0] * lx / 2 + (ax ? off : 0), fz = z + o[1] * lz / 2 + (ax ? 0 : off);
    // (in the door's frame: a along the wall, n out of it)
    const D = (a, y, n) => [fx + (ax ? a : 0) + o[0] * n, y, fz + (ax ? 0 : a) + o[1] * n];
    const bx = (a, y, n, wa, hy, wn, col) => { const p = D(a, y, n); K.box(p[0], p[1], p[2], ax ? wa : wn, hy, ax ? wn : wa, col); };
    const hv = K.hv(12); const leaf = hv < 0.3 ? mixc(P.door || '#3a2616', [104, 98, 88], 0.18) : cls >= 2 && hv > 0.6 ? mixc(P.trim || '#a23c2a', P.door || '#3a2616', 0.5) : (P.door || '#3a2616');
    // (the leaf: planks with their iron straps, nails and ring — one leaf of the stack's door picture, hinged left or right by the
    // house's id, across the leaf's own width from its foot)
    const lf = K.hv(19) < 0.5 ? 0 : 1; const fp = D(0, 0.06, 0.04);
    K.as(doorPat(K.x0 + fp[0], K.y0 + 0.06, K.z0 + fp[2], o, dw, lf), () => bx(0, 0.06, 0.04, dw, dh - 0.06, 0.07, leaf));
    const fc = nordWood(K).dark;
    if (PT) { const M3 = G.Mesh3D; const p = D(0, 0, 0); const m = R3.mat(K.x0 + p[0], K.y0 + p[1], K.z0 + p[2], Math.atan2(o[0], o[1]), dw, psy, 1);
      K.as('beam', () => K.g.put(M3.part('portal', 'madeira'), m, K.c(fc))); const ent = M3.part('portal', 'entalhe');
      if (ent) K.as('jamb', () => K.g.put(ent, m, K.c(cls >= 2 || (cls === 1 && K.hv(6) < 0.4) ? (P.trim || '#a23c2a') : mixc(fc, [150, 118, 82], 0.5)))); }
    else K.as('beam', () => {
      for (const s of [-1, 1]) bx(s * (dw / 2 + 0.08), 0, 0.07, 0.16, dh + 0.02, 0.17, fc);
      bx(0, dh, 0.08, dw + 0.52, 0.2, 0.2, fc); bx(0, 0, 0.1, dw + 0.36, 0.07, 0.25, dim(fc, 0.85));
      if (cls >= 2) for (const s of [-1, 1]) bx(s * (dw / 2 + 0.08), 0.15, 0.16, 0.06, dh - 0.3, 0.02, P.trim || '#a23c2a');
      // (a carved peak over the lintel: two boards meeting)
      if (cls >= 1 && (gable || h - dh > 0.62)) for (const s of [-1, 1]) { const a = D(s * (dw / 2 + 0.22), dh + 0.2, 0.09), b2 = D(0, dh + 0.42 + cls * 0.05, 0.09); const da = -s * (dw / 2 + 0.22), dy = b2[1] - a[1]; const l = Math.hypot(da, dy);
        K.bar(a, b2, [ax ? -dy / l * 0.1 : 0, da / l * 0.1, ax ? 0 : -dy / l * 0.1], [o[0] * 0.06, 0, o[1] * 0.06], cls >= 2 ? (P.trim || '#a23c2a') : fc); }
    });
    // (the iron is the picture's; in relief only the pin the ring hangs from, on the latch side, where the picture has the ring —
    // its leaf runs along the wall the way the shader reads it: su)
    if (K.fine) K.as('iron', () => { const su = ax ? -o[1] : o[0]; const a = su * ((lf ? 0.16 : 0.84) - 0.5) * dw; const r = D(a, 1.12, 0.075), r2 = D(a, 1.12, 0.11); K.log(r, r2, 0.03, '#2e2b28'); });
    // (on a gable, a little roof over the door on two brackets)
    if (gable && cls >= 1 && K.hv(13) < 0.7) { const yb = PT ? Math.max(dh + 0.3, 2.3 * psy + 0.08) : dh + 0.3, dep = 0.62, wdt = dw + 0.6;
      K.as('beam', () => { for (const s of [-1, 1]) K.bar(D(s * (wdt / 2 - 0.1), yb - 0.45, 0.03), D(s * (wdt / 2 - 0.1), yb + 0.02, dep - 0.08), [0, 0.07, 0], ax ? [0.06, 0, 0] : [0, 0, 0.06], fc); bx(0, yb - 0.03, dep / 2, wdt - 0.1, 0.03, dep, dim(fc, 0.8)); });
      const c0 = D(0, yb, dep / 2); K.as('shingle', () => K.gable(c0[0], c0[1], c0[2], ax ? wdt : dep + 0.1, 0.42, ax ? dep + 0.1 : wdt, dim(fc, 0.9), ax)); }
    // (the stone step before it, from the ground up to the floor — no further out than a hand past the lot)
    const cut = doorSteps(K, D, bx, dw + 0.4, stripOf(K, x, z, lx, lz, o) + 0.12, 0.06, 0.04, 0.36, P.base ? P.base[2] : '#a09a8e', 'rock', [len / 2 + off, len / 2 - off]);
    return { o, a: off, w: dw + 0.5, side, cut: cut ? [off + cut[0], cut[1]] : null };
  }
  // the windows of a timber house of the north: small and high in the bays between the posts of the long walls (and the
  // gables of a hall), each in its frame with a sill and its shutter — open against the wall, or shut (no light in it)
  function nordWindows(gw, K, x, z, lx, lz, h, cls, along, door, yb) {
    const P = K.P; const fc = nordWood(K).dark; let k = yb ? 100 : 0; yb = yb || 0;
    for (const W2 of wallsOf(lx, lz)) {
      const long = along ? W2.ax : !W2.ax; if (!long && cls < 2) continue;
      const nb = bays(W2.len); const ww = cls >= 2 ? 0.56 : 0.46, wh = cls >= 2 ? 0.46 : 0.38, wy = yb + Math.min(h - 0.34 - wh, h * 0.5);
      if (yb) door = null; // (the upper floor: windows over the door too)
      // (which bays have a window: every other one, shifted by the house's id; one fewer in a cabin)
      const want = long ? Math.max(cls === 0 ? 0 : 1, Math.round(nb / 2) - (cls === 0 && K.hv(20 + k) < 0.5 ? 1 : 0)) : 1; let made = 0;
      for (let q = 0; q < nb && made < want; q++) {
        const bi = (q * 2 + Math.floor(K.hv(21 + k) * nb)) % nb; const a = -W2.len / 2 + W2.len * (bi + 0.5) / nb; k++;
        if (door && door.side === W2.side && Math.abs(a - door.a) < door.w / 2 + ww / 2 + 0.2) continue;
        if (Math.abs(a) > W2.len / 2 - ww / 2 - 0.25) continue; made++;
        const o = W2.o, ax = W2.ax; const fx = x + o[0] * lx / 2 + (ax ? a : 0), fz = z + o[1] * lz / 2 + (ax ? 0 : a);
        const bx = (da, y, n, wa, hy, wn, col) => K.box(fx + (ax ? da : 0) + o[0] * n, y, fz + (ax ? 0 : da) + o[1] * n, ax ? wa : wn, hy, ax ? wn : wa, col);
        const open = K.hv(40 + k) < 0.62; const s = Math.abs(a) + ww * 1.5 + 0.25 > W2.len / 2 ? -Math.sign(a) || 1 : K.hv(60 + k) < 0.5 ? -1 : 1; // (the shutter swings toward the middle near a corner)
        if (open) { gw.put(SH.box, R3.mat(K.x0 + fx + o[0] * 0.03, K.y0 + wy, K.z0 + fz + o[1] * 0.03, ax ? 0 : Math.PI / 2, ww, wh, 0.05), '#28303a'); if (K.lit) K.lit.push([K.x0 + fx + o[0] * 0.07, K.y0 + wy + wh / 2, K.z0 + fz + o[1] * 0.07, o[0], o[1]]); }
        K.as('beam', () => { bx(0, wy - 0.07, 0.05, ww + 0.16, 0.07, 0.1, fc); bx(0, wy + wh, 0.05, ww + 0.16, 0.07, 0.1, fc); for (const e of [-1, 1]) bx(e * (ww / 2 + 0.04), wy, 0.05, 0.07, wh, 0.1, fc);
          bx(0, wy - 0.12, 0.09, ww + 0.22, 0.05, 0.16, dim(fc, 0.9)); if (cls >= 2) bx(0, wy + wh + 0.07, 0.07, ww + 0.3, 0.08, 0.1, P.trim || '#a23c2a'); });
        const sc2 = mixc(fc, P.wl || '#7e5e40', 0.4);
        K.as('plankV', () => { if (open) bx(s * (ww + 0.12), wy - 0.02, 0.05, ww + 0.02, wh + 0.04, 0.04, sc2); else bx(0, wy - 0.02, 0.1, ww + 0.04, wh + 0.04, 0.04, sc2); });
        // (the shutter's two hinge straps, from its hinge side — toward the window when open, the side it swings to when shut)
        if (K.fine) K.as('iron', () => { const sw = ww + 0.03, c0 = open ? s * (ww + 0.12) : 0, hin = open ? c0 - s * sw / 2 : c0 + s * sw / 2, dir = open ? s : -s;
          for (const f of [0.2, 0.8]) bx(hin + dir * sw * 0.3, wy - 0.02 + (wh + 0.04) * f - 0.017, open ? 0.076 : 0.126, sw * 0.6, 0.034, 0.012, '#2e2b28'); });
      }
    }
  }
  // the gables of a timber house: a small vent high in each (dark: the smoke and the light go through it), lit at night
  // in a hall
  function nordGables(gw, K, cls) {
    const R = K.roof; if (!R) return; const fc = nordWood(K).dark;
    for (const e of [-1, 1]) { const c0 = R.at(e * (R.L / 2 + 0.02), R.y + R.h * 0.4, 0); const ax = R.alongZ; // (the gable faces along the ridge)
      const w = cls >= 2 ? 0.42 : 0.3, hh = cls >= 2 ? 0.3 : 0.22;
      (cls >= 3 ? gw : K.g).put(SH.box, R3.mat(K.x0 + c0[0], K.y0 + c0[1], K.z0 + c0[2], ax ? 0 : Math.PI / 2, w, hh, 0.05), cls >= 3 ? '#28303a' : K.c('#16110c'));
      if (cls >= 3 && K.lit) K.lit.push([K.x0 + c0[0] + (ax ? 0 : e * 0.08), K.y0 + c0[1] + hh / 2, K.z0 + c0[2] + (ax ? e * 0.08 : 0), ax ? 0 : e, ax ? e : 0]);
      K.as('beam', () => { for (const dy of [-0.06, hh]) K.box(c0[0] + (ax ? 0 : e * 0.03), c0[1] + dy, c0[2] + (ax ? e * 0.03 : 0), ax ? w + 0.14 : 0.07, 0.06, ax ? 0.07 : w + 0.14, fc); });
    }
  }
  // the smoke hole on the ridge: a box of boards over it and a little roof on four pegs; the house's smoke comes out there
  function smokeHole(K, cls) {
    const R = K.roof; if (!R) return; const fc = nordWood(K).dark;
    const us = cls >= 3 ? [-0.22, 0.22] : [(K.hv(9) - 0.5) * 0.36];
    us.forEach((f, k) => { const u = f * R.L; const yb = R.ridgeY - 0.08 - R.sagY(u); const c0 = R.at(u, yb, 0);
      K.as('beam', () => { K.box(c0[0], c0[1], c0[2], 0.5, 0.28, 0.5, dim(fc, 0.86)); if (K.fine) for (const [a, b2] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) K.box(c0[0] + a * 0.2, c0[1] + 0.28, c0[2] + b2 * 0.2, 0.04, 0.12, 0.04, fc); });
      K.as('shingle', () => K.gable(c0[0], c0[1] + 0.4, c0[2], 0.66, 0.22, 0.62, dim(fc, 0.95), R.alongZ));
      if (!k) B3.chim.set(K.b.id, [K.x0 + c0[0], K.y0 + c0[1] + 0.3, K.z0 + c0[2]]); });
  }
  // a woodshed against a gable: posts at its open front, sides of planks, a roof of boards sloping away, firewood stacked in it
  function leanTo(K, x, z, lx, lz, h, e, lt, along) {
    const P = K.P; const fc = nordWood(K).dark; const wdt = (along ? lz : lx) * 0.84; const hHi = h * 0.9, hLo = h * 0.6;
    // (in the shed's frame: a out from the gable wall, b across it)
    const at = (a, y, b2) => (along ? [x + e * (lx / 2 + a), y, z + b2] : [x + b2, y, z + e * (lz / 2 + a)]);
    const bx = (a, y, b2, sa, hy, sb, col) => { const p = at(a, y, b2); K.box(p[0], p[1], p[2], along ? sa : sb, hy, along ? sb : sa, col); };
    footing(K, ...(along ? [x + e * (lx / 2 + lt / 2), z, lt, wdt] : [x, z + e * (lz / 2 + lt / 2), wdt, lt]));
    K.as('beam', () => { for (const s of [-1, 1]) bx(lt - 0.08, 0, s * (wdt / 2 - 0.08), 0.14, hLo, 0.14, fc); bx(lt - 0.08, hLo - 0.14, 0, 0.16, 0.14, wdt, fc); });
    K.as('plankV', () => { for (const s of [-1, 1]) bx(lt / 2 - 0.04, 0, s * (wdt / 2 - 0.03), lt - 0.08, hLo - 0.05, 0.05, dim(P.wl || '#7e5e40', 0.92)); });
    const a = at(-0.05, hHi + 0.08, 0), b2 = at(lt + 0.22, hLo - 0.06, 0);
    K.as('shingle', () => K.bar(a, b2, [0, 0.07, 0], along ? [0, 0, wdt + 0.3] : [wdt + 0.3, 0, 0], dim(fc, 0.9)));
    // (the firewood in it is the woodcutter's who lives there — Atmos.about, D-163 —: any other house's shed stands empty)
    if (G.Props3D && K.fine && G.Props3D.aboutOf(K).wood) { const c0 = at(lt / 2 - 0.05, 0, 0); G.Props3D.woodpile(K, c0[0], 0, c0[2], wdt - 0.24, lt - 0.3, hLo * 0.72, along ? Math.PI / 2 : 0); }
  }
  // the shields of a hall along its long walls, in the colours of the house (its id), each with its iron boss
  function shields(K, x, z, lx, lz, h, along, door) {
    const P = K.P; const cols = [P.trim || '#a23c2a', P.acc || '#d8b25a', '#3f6fb0', '#e8e0c8']; let k = 0;
    for (const W2 of wallsOf(lx, lz)) { const long = along ? W2.ax : !W2.ax; if (!long) continue; const n = Math.floor(W2.len / 1.15);
      for (let q = 0; q < n; q++) { const a = -W2.len / 2 + W2.len * (q + 0.5) / n; if (door && door.side === W2.side && Math.abs(a - door.a) < door.w / 2 + 0.4) continue;
        const o = W2.o; const p = [x + o[0] * lx / 2 + (W2.ax ? a : 0), h * 0.6, z + o[1] * lz / 2 + (W2.ax ? 0 : a)];
        K.log([p[0] + o[0] * 0.02, p[1], p[2] + o[1] * 0.02], [p[0] + o[0] * 0.07, p[1], p[2] + o[1] * 0.07], 0.34, cols[Math.floor(K.hv(80 + k++) * 4)]);
        K.as('iron', () => K.sph(p[0] + o[0] * 0.08, p[1] - 0.06, p[2] + o[1] * 0.08, 0.08, '#6a6660', 0.06)); } }
  }
  // a house extended over its family (L-371): the old house whole, from the shell of its record — the old one until the work
  // is done —, and round it the scaffold of the new one, from over the old walls up to over the new ones with the work (the god's
  // view draws the same: Render.siteOld, Render.siteTop)
  function upgrading(g, gw, K, S) {
    const pg = K.prog; K.prog = 1; shellHouse(g, gw, K, S); K.prog = pg;
    const sh = S.shell; const R = sh.kind === 'round' ? [sh.cx - sh.r, sh.cz - sh.r, sh.cx + sh.r, sh.cz + sh.r] : sh.r;
    // (from over the old walls up to over the new ones — over the old roof's top at least: the work goes up over the family)
    const h0 = (sh.eave || 2.5) + 0.4, h1 = Math.max((sh.eave || 2.5) + ((sh.roof && sh.roof.h) || 0) + 1.5, HEIGHT[K.b.type] || 0);
    scaffold(K, (R[0] + R[2]) / 2, (R[1] + R[3]) / 2, R[2] - R[0] + 0.2, R[3] - R[1] + 0.2, h0 + Math.max(0, h1 - h0) * pg);
  }
  // a building going up: the poles of the scaffold at its corners and along its long sides, the ledgers lashed across them
  // at two heights, a deck of planks on one, braces, a ladder leaning on it; and in the lot what it is being made of — a
  // pile of logs, a stack of planks, a heap of stones (by the house's id: never two sites alike)
  function scaffold(K, x, z, sx, sz, h) {
    const pc = '#8a6a44', lc = '#9a7a50'; const hv = k => K.hv(400 + k); const m = 0.3;
    // (the poles: never out past the lot)
    const X0 = Math.max(0.12, x - sx / 2 - m), X1 = Math.min(K.w - 0.12, x + sx / 2 + m), Z0 = Math.max(0.12, z - sz / 2 - m), Z1 = Math.min(K.d - 0.12, z + sz / 2 + m);
    const along = X1 - X0 >= Z1 - Z0; const nP = Math.max(2, Math.round((along ? X1 - X0 : Z1 - Z0) / 2.4) + 1); const ph = h + 0.6;
    K.as('bark', () => {
      for (const s2 of [0, 1]) for (let k = 0; k < nP; k++) { const f = k / (nP - 1); const px = along ? X0 + (X1 - X0) * f : (s2 ? X1 : X0), pz = along ? (s2 ? Z1 : Z0) : Z0 + (Z1 - Z0) * f;
        K.log([px, Math.min(0, K.gy(px, pz)) - 0.1, pz], [px + (hv(k + s2 * 7) - 0.5) * 0.08, ph, pz + (hv(k * 3 + s2) - 0.5) * 0.08], 0.065, pc); }
      // (the ledgers lashed across the poles, at two heights, on both long sides; the end poles tied too)
      for (const s2 of [0, 1]) for (const yy of [ph * 0.4, ph * 0.8]) { if (along) K.log([X0 - 0.05, yy, s2 ? Z1 : Z0], [X1 + 0.05, yy, s2 ? Z1 : Z0], 0.05, lc); else K.log([s2 ? X1 : X0, yy, Z0 - 0.05], [s2 ? X1 : X0, yy, Z1 + 0.05], 0.05, lc); }
      for (const yy of [ph * 0.4, ph * 0.8]) { if (along) { K.log([X0, yy, Z0], [X0, yy, Z1], 0.045, lc); K.log([X1, yy, Z0], [X1, yy, Z1], 0.045, lc); } else { K.log([X0, yy, Z0], [X1, yy, Z0], 0.045, lc); K.log([X0, yy, Z1], [X1, yy, Z1], 0.045, lc); } }
      // (a brace across the first bay)
      if (along) K.log([X0, 0.1, Z1], [X0 + (X1 - X0) / (nP - 1), ph * 0.8, Z1], 0.04, lc); else K.log([X1, 0.1, Z0], [X1, ph * 0.8, Z0 + (Z1 - Z0) / (nP - 1)], 0.04, lc);
    });
    // (a deck of planks on the lower ledgers along one side, the ladder up to it)
    const sd = hv(9) < 0.5 ? 0 : 1; const dy = ph * 0.4 + 0.05;
    K.as('plankH', () => { if (along) K.box((X0 + X1) / 2, dy, sd ? Z1 - 0.2 : Z0 + 0.2, X1 - X0 - 0.1, 0.05, 0.42, lc); else K.box(sd ? X1 - 0.2 : X0 + 0.2, dy, (Z0 + Z1) / 2, 0.42, 0.05, Z1 - Z0 - 0.1, lc); });
    if (K.fine) K.as('beam', () => { const lx = along ? X0 + (X1 - X0) * (0.25 + hv(10) * 0.5) : (sd ? X1 : X0), lz = along ? (sd ? Z1 : Z0) : Z0 + (Z1 - Z0) * (0.25 + hv(10) * 0.5); const o = along ? [0, sd ? 1 : -1] : [sd ? 1 : -1, 0];
      const fx2 = G.clamp(lx + o[0] * 0.55, 0.06, K.w - 0.06), fz2 = G.clamp(lz + o[1] * 0.55, 0.06, K.d - 0.06); const foot = [fx2, Math.min(0, K.gy(fx2, fz2)), fz2], topP = [lx + o[0] * 0.02, dy + 0.9, lz + o[1] * 0.02];
      const side = along ? [0.22, 0, 0] : [0, 0, 0.22];
      for (const e of [-1, 1]) K.log([foot[0] + side[0] * e, foot[1], foot[2] + side[2] * e], [topP[0] + side[0] * e, topP[1], topP[2] + side[2] * e], 0.03, pc);
      for (let k = 1; k < 7; k++) { const f = k / 7; const a = [foot[0] + (topP[0] - foot[0]) * f, foot[1] + (topP[1] - foot[1]) * f, foot[2] + (topP[2] - foot[2]) * f]; K.log([a[0] - side[0], a[1], a[2] - side[2]], [a[0] + side[0], a[1], a[2] + side[2]], 0.022, pc); } });
    // (what it is being made of, in a corner of the lot: logs, planks, stones)
    const cx = hv(11) < 0.5 ? Math.min(K.w - 0.9, X1 - 0.6) : Math.max(0.9, X0 + 0.6), cz = hv(12) < 0.5 ? Math.min(K.d - 0.7, Z1 - 0.45) : Math.max(0.7, Z0 + 0.45);
    // (on the top of the plinth where the lot has one — the work stands on it; on the ground as it is drawn on a footed lot,
    // each piece on its own ground: laid flat at the height of the pile's middle, a slope put the high end of the planks under
    // the ground, inside the plinth where there was one — Build3D.check: lying faces cut by the ground)
    const on = (x2, z2) => (K.footed ? K.gy(x2, z2) : 0);
    K.as('bark', () => { for (let k = 0; k < 5; k++) { const row = k < 3 ? 0 : 1; const off = row ? (k - 3.5) * 0.24 : (k - 1) * 0.24; const xa = cx - 0.75, xb = cx + 0.75, zz = cz + off;
      K.log([xa, on(xa, zz) + 0.1 + row * 0.2, zz], [xb, on(xb, zz) + 0.1 + row * 0.2, zz], 0.11, k % 2 ? [128, 98, 66] : [112, 86, 58]); } });
    if (K.fine) { const pz = cz + (cz > z ? -1 : 1) * 0.6;
      K.as('plankH', () => { for (let k = 0; k < 4; k++) { if (K.footed) laid(K.g, [K.x0 + cx - 0.7, K.z0 + pz], [K.x0 + cx + 0.7, K.z0 + pz], 0.3, 0.045, K.c([168, 134, 92]), k * 0.05); else K.box(cx, k * 0.05, pz, 1.4, 0.045, 0.3, [168, 134, 92], 0); } });
      const R3r = G.Realm; const bs = K.P.base || ['#8a8478']; K.as('rock', () => { for (let k = 0; k < 4; k++) { const sx2 = cx + (cx > x ? -1 : 1) * (0.95 + (k % 2) * 0.32), sz2 = cz + (k < 2 ? -0.18 : 0.18); K.g.put(R3r.SH.ico0, R3r.mat(K.x0 + sx2, K.y0 + on(sx2, sz2) + 0.1, K.z0 + sz2, k, 0.4, 0.28, 0.34), K.c(bs[k % bs.length])); } }); }
  }
  // columns in a row
  function colonnade(K, x0, z0, x1, z1, n, h, r, col) { for (let k = 0; k < n; k++) { const f = n === 1 ? 0.5 : k / (n - 1); K.cyl(x0 + (x1 - x0) * f, 0, z0 + (z1 - z0) * f, r, h, col); } }
  function fence(K, x0, z0, x1, z1, h, col) {
    const len = Math.hypot(x1 - x0, z1 - z0); const n = Math.max(2, Math.round(len / 1.6));
    for (let k = 0; k <= n; k++) { const f = k / n; K.box(x0 + (x1 - x0) * f, 0, z0 + (z1 - z0) * f, 0.14, h, 0.14, col); }
    const a = Math.atan2(z1 - z0, x1 - x0);
    for (const yy of [h * 0.45, h * 0.85]) K.box((x0 + x1) / 2, yy, (z0 + z1) / 2, len, 0.09, 0.07, col, -a);
  }
  function fenceAround(K, h, col, gate) {
    const w = K.w, d = K.d, e = 0.25;
    fence(K, e, e, w - e, e, h, col); fence(K, w - e, e, w - e, d - e, h, col); fence(K, e, e, e, d - e, h, col);
    if (gate) { fence(K, e, d - e, w / 2 - 1, d - e, h, col); fence(K, w / 2 + 1, d - e, w - e, d - e, h, col); } else fence(K, e, d - e, w - e, d - e, h, col);
  }
  // (the side of a quay its water is on: the world's — Naval.dockInfo writes it when the quay works —, or, for one still building,
  // reckoned here by the same rule — the side with most water along it — and never written: the drawing reads the world. None
  // with water on any side: null — L-188)
  function quaySide(b) {
    if (b.wd) return b.wd; const S = G.S, T = G.T; let best = null, bw = 0;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { let n = 0;
      for (let k = 0; k < b.w; k++) { const x = dx > 0 ? b.x + b.w : dx < 0 ? b.x - 1 : b.x + k, y = dy > 0 ? b.y + b.h : dy < 0 ? b.y - 1 : b.y + k; if (G.W.inb(x, y)) { const i = G.W.idx(x, y); if (S.type[i] <= T.SEA && !(S.dry && S.dry[i])) n++; } }
      if (n > bw) { bw = n; best = [dx, dy]; } }
    return best;
  }
  // ------------------------------ the form: the architecture as one definition (G.Forma) ------------------------------
  // a building whose type has a form (js/forma.js: the shapes the god's view paints, in metres) is built from it — each
  // element by its builder, in the people's stuff and the god's colours, turned to the side its door opens to. The form
  // stands on the ground of its lot: its own base reaches down to the lowest ground (no plinth under it), and its heights
  // are over the lot's highest ground, as the god's picture has them (the kit's own are over the plinth's top)
  // (onPlan: the form of a shell raised on its body — Interiors' forma.* —, over the plinth's top as its plan and the feet are)
  function formCtx(K, F, side, onPlan) {
    const L = F.L, lift = onPlan ? 0 : K.y0 - K.hi, foot = K.lo - K.y0 - 0.2; // (foot: the lot's lowest ground, in the kit's frame)
    const XZ = (u, v) => G.Forma.toLot(side, L, u, v);
    const P = K.P;
    // (a colour's name: the palette's own whole name first — 'trim2', 'acc2' are colours of their own, as arch.js's fcol reads them,
    // L-564 —, then a list's place — 'roof1' — or its first)
    const col = s => { if (Array.isArray(s)) return s; if (typeof s !== 'string') return '#8a8478'; if (s[0] === '#') return s; if (typeof P[s] === 'string') return P[s];
      const m = s.match(/^([a-z]+)(\d)?$/); if (!m) return '#8a8478'; const v = P[m[1]]; return m[2] !== undefined ? (Array.isArray(v) ? v[+m[2]] : v) || '#8a8478' : (Array.isArray(v) ? v[0] : v) || '#8a8478'; };
    return {
      F, side, L, K, col, lift,
      Y: y => y - lift, // (the form's height to the kit's)
      foot: y0 => (y0 <= 0.001 ? foot : y0 - lift), // (a foot on the ground reaches the lowest ground of the lot)
      XZ, front: G.Forma.dirLot(side, 0, 1), across: G.Forma.dirLot(side, 1, 0),
      rect: r => { const a = XZ(r[0], r[1]), b2 = XZ(r[2], r[3]); return [Math.min(a[0], b2[0]), Math.min(a[1], b2[1]), Math.max(a[0], b2[0]), Math.max(a[1], b2[1])]; },
      // (a point of the form, [u, v, y], in the kit's frame)
      pt: (u, v, y) => { const q = XZ(u, v); return [q[0], y - lift, q[1]]; },
      mat: (e, dflt) => (e.mat === 'base' ? stuff(K.b).base : e.mat === 'parede' ? stuff(K.b).wall : e.mat) || dflt || stuff(K.b).base,
    };
  }
  // (the four sides and the top of a block, x0..x1 × z0..z1 in the kit's frame, y0..y1: its sides one colour — the light of
  // the hour shades them, as the god's two tones —, its top its own)
  function formBox(K, x0, z0, x1, z1, y0, y1, side, top) {
    const sides = [[[x0, z1], [x1, z1], [0, 0, 1]], [[x1, z1], [x1, z0], [1, 0, 0]], [[x1, z0], [x0, z0], [0, 0, -1]], [[x0, z0], [x0, z1], [-1, 0, 0]]];
    for (const [a, b2, o] of sides) K.quad([a[0], y0, a[1]], [b2[0], y0, b2[1]], [b2[0], y1, b2[1]], [a[0], y1, a[1]], side, o);
    if (top) K.quad([x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1], top, UP);
  }
  // (does a block of a form stand on another part of it — the top of a block, of a battered one, of a level of a stepped mass
  // — at its middle: its underside hidden there)
  const standsOn = (F, e) => { const u = (e.r[0] + e.r[2]) / 2, v = (e.r[1] + e.r[3]) / 2; const on = r => u > r[0] && u < r[2] && v > r[1] && v < r[3];
    return F.els.some(q => q !== e && (((q.k === 'bloco') && Math.abs(q.y1 - e.y0) < 0.02 && on(q.r)) || (q.k === 'talude' && Math.abs(q.y1 - e.y0) < 0.02 && on(q.r1)) || (q.k === 'escalonada' && q.niveis.some(([s, , yb]) => Math.abs(yb - e.y0) < 0.02 && on([q.c[0] - s, q.c[1] - s, q.c[0] + s, q.c[1] + s]))))); };
  // (where a flight up the front is — its v — at a height: on the line from its foot to its top)
  const stairV = (st, y) => st.a[1] - (st.a[1] - st.b[1]) * (y - st.a[2]) / (st.b[2] - st.a[2]);
  // (a round of n segments on a plane: its middle c, its normal out, r; the fan of triangles, seen from out)
  function formDisc(K, c, out, r, col, n) {
    const a = Math.abs(out[1]) > 0.9 ? [1, 0, 0] : [-out[2], 0, out[0]]; const la = Math.hypot(...a); const e1 = a.map(q => q / la);
    const e2 = [out[1] * e1[2] - out[2] * e1[1], out[2] * e1[0] - out[0] * e1[2], out[0] * e1[1] - out[1] * e1[0]];
    const P = k => { const t = k / n * TAU; return [c[0] + (Math.cos(t) * e1[0] + Math.sin(t) * e2[0]) * r, c[1] + (Math.cos(t) * e1[1] + Math.sin(t) * e2[1]) * r, c[2] + (Math.cos(t) * e1[2] + Math.sin(t) * e2[2]) * r]; };
    for (let k = 0; k < n; k++) K.tri(c, P(k), P(k + 1), col, out);
  }
  // (how far out of its face a form paints a door: a hair, its dark leaf over the wall — the proofs read it)
  const PAINT = B3.PAINT = 0.02;
  // (a curb round an opening — a bloco hollow, oco its boards' thickness: a lantern's, D-1245 —: its four sides out and in, its rim,
  // nothing over the opening nor under it; its inner faces a hair behind the shaft's, which the inside draws — lanternShaft;
  // pe: its foot rises to that height at the middle of the two sides across the ridge, following the slopes: nothing hangs in an open hall)
  function curbInto(K, e, X, r, y0, y1, c) {
    const t = e.oco - 0.012, q = [r[0] + t, r[1] + t, r[2] - t, r[3] - t]; const co = X.col(c[0]);
    K.as(X.mat(e, e.tabuas && K.st === 'nordico' ? 'plankV' : null), () => { for (const p of cutRect(r, [q])) flatQ(K, p, y1, co, 1);
      const yp = e.pe === undefined ? y0 : X.Y(e.pe), alongX = Math.abs(X.across[0]) > 0.5; // (a side: its foot straight, or peaked where it stands across the ridge)
      const face = (a, z, b, w, cor, o) => { const pk = alongX === (Math.abs(o[0]) > 0.5) ? yp : y0, m = (a + b) / 2, n = (z + w) / 2; const y = (c, d) => pk - (pk - y0) * Math.max(Math.abs(c - m) / ((r[2] - r[0]) / 2), Math.abs(d - n) / ((r[3] - r[1]) / 2)); for (const [p, q2] of [[[a, z], [m, n]], [[m, n], [b, w]]]) K.quad([p[0], y(...p), p[1]], [q2[0], y(...q2), q2[1]], [q2[0], y1, q2[1]], [p[0], y1, p[1]], cor, o); };
      for (const [a, z, b, w, nx, nz] of [[r[0], r[3], r[2], r[3], 0, 1], [r[2], r[3], r[2], r[1], 1, 0], [r[2], r[1], r[0], r[1], 0, -1], [r[0], r[1], r[0], r[3], -1, 0]]) face(a, z, b, w, co, [nx, 0, nz]);
      const ci = dim(rgbOf(co), 0.7); for (const [x0, z0, x1, z1, nx, nz] of [[q[0], q[1], q[2], q[1], 0, 1], [q[0], q[3], q[2], q[3], 0, -1], [q[0], q[1], q[0], q[3], 1, 0], [q[2], q[1], q[2], q[3], -1, 0]]) face(x0, z0, x1, z1, ci, [nx, 0, nz]); });
  }
  const FORMK = {
    bloco(K, e, X) {
      const r = X.rect(e.r), y0 = X.foot(e.y0), y1 = X.Y(e.y1); const c = e.cor || ['wl', 'wr', 'top']; const cut = e.topCut ? X.rect(e.topCut) : null;
      if (e.oco) return curbInto(K, e, X, r, y0, y1, c);
      K.as(e.crista ? 'stucco' : X.mat(e, e.tabuas ? (K.st === 'nordico' ? 'plankV' : stuff(K.b).wall) : null), () => { formBox(K, r[0], r[1], r[2], r[3], y0, y1, X.col(c[0]), cut ? null : X.col(c[2] || c[0]));
        // (a cornice out over a palace's walls — sob: its wings; a temple's entablature, its cella —: its underside where it stands
        // out of them, over the street, the court, the porch; over the rooms, the inside's ceiling)
        if (e.sob) for (const q of cutRect(r, e.sob.map(X.rect))) K.quad([q[0], y0, q[1]], [q[2], y0, q[1]], [q[2], y0, q[3]], [q[0], y0, q[3]], dim(rgbOf(X.col(c[0])), 0.8), DOWN);
        else if (e.y0 > 0.05 && !standsOn(X.F, e)) K.quad([r[0], y0, r[1]], [r[2], y0, r[1]], [r[2], y0, r[3]], [r[0], y0, r[3]], dim(rgbOf(X.col(c[0])), 0.8), DOWN);
        // (its top but over topCut: a shell's walls under it, the roof's underside their ceiling)
        if (cut) for (const q of cutRect(r, [cut])) K.quad([q[0], y1, q[1]], [q[2], y1, q[1]], [q[2], y1, q[3]], [q[0], y1, q[3]], X.col(c[2] || c[0]), UP); });
      // (the god's line under each level's top: a course a little darker, standing out a finger)
      if (e.friso && K.fine) K.as(X.mat(e), () => formBox(K, r[0] - 0.02, r[1] - 0.02, r[2] + 0.02, r[3] + 0.02, y1 - e.friso - 0.08, y1 - e.friso, dim(rgbOf(X.col(c[0])), 0.82)));
    },
    talude(K, e, X) {
      const a = X.rect(e.r), b2 = X.rect(e.r1), y0 = X.foot(e.y0), y1 = X.Y(e.y1); const c = e.cor;
      const lo = [[a[0], a[3]], [a[2], a[3]], [a[2], a[1]], [a[0], a[1]]], hi = [[b2[0], b2[3]], [b2[2], b2[3]], [b2[2], b2[1]], [b2[0], b2[1]]], outs = [[0, 0, 1], [1, 0, 0], [0, 0, -1], [-1, 0, 0]];
      K.as(X.mat(e, 'rock'), () => { for (let k = 0; k < 4; k++) { const q = (k + 1) % 4; K.quad([lo[k][0], y0, lo[k][1]], [lo[q][0], y0, lo[q][1]], [hi[q][0], y1, hi[q][1]], [hi[k][0], y1, hi[k][1]], X.col(c[0]), outs[k]); }
        K.quad([b2[0], y1, b2[1]], [b2[2], y1, b2[1]], [b2[2], y1, b2[3]], [b2[0], y1, b2[3]], X.col(c[2] || c[0]), UP); });
    },
    piramide(K, e, X) {
      const C = X.XZ(e.c[0], e.c[1]), y0 = X.foot(e.y0), ya = X.Y(e.y0), y1 = X.Y(e.y1); const s = e.e; const f = e.ponta ? e.ponta.f : 0; const yc = y1 - (y1 - ya) * f, sc = s * f;
      const corner = (q, h, sz) => [C[0] + q[0] * sz, h, C[1] + q[1] * sz]; const Q = [[-1, 1], [1, 1], [1, -1], [-1, -1]], outs = [[0, 0.5, 1], [1, 0.5, 0], [0, 0.5, -1], [-1, 0.5, 0]];
      // (its way in, D-108 — the entrada: the face toward the front open over the corridor, its width from its floor to its top,
      // and that face in four pieces round it: under it, where the ground falls away, its two sides, over it. The face was one
      // quad across the mouth of the corridor the plan walks — the body walked into the stone, the eye from the corridor met
      // the back of the face a hand over its head: L-579)
      const en = e.entrada, kf = en ? outs.findIndex(o => Math.abs(o[0] - X.front[0]) < 1e-6 && Math.abs(o[2] - X.front[1]) < 1e-6) : -1;
      K.as(X.mat(e, 'sandstone'), () => { for (let k = 0; k < 4; k++) { const q = (k + 1) % 4;
        // (from the ground under its foot to its capstone, the courses' stone; the foot a little out where the ground falls away)
        const s0 = s + (ya - y0) * 0.02; const c = X.col(e.cor[0]), o = outs[k];
        const whole = () => K.quad(corner(Q[k], y0, s0), corner(Q[q], y0, s0), corner(Q[q], yc, sc), corner(Q[k], yc, sc), c, o);
        if (k !== kf) { whole(); continue; }
        // (the face in its own terms: t along its foot from the middle — the corner Q[k] at -sz —, sz its half width at a height)
        const d = [(Q[q][0] - Q[k][0]) / 2, (Q[q][1] - Q[k][1]) / 2], nn = [o[0], o[2]];
        const sz = h => s0 + (sc - s0) * (h - y0) / ((yc - y0) || 1);
        const P = (t, h) => [C[0] + d[0] * t + nn[0] * sz(h), h, C[1] + d[1] * t + nn[1] * sz(h)];
        const m = X.XZ(en.u, e.c[1]); const t0 = (m[0] - C[0]) * d[0] + (m[1] - C[1]) * d[1]; const ta = t0 - en.w / 2, tb = t0 + en.w / 2;
        const ha = Math.max(y0, X.Y(en.y0)), hb = Math.min(yc, X.Y(en.y1));
        if (!(hb > ha + 1e-3) || ta < -sz(hb) || tb > sz(hb)) { whole(); continue; }
        if (ha > y0 + 1e-3) K.quad(P(-sz(y0), y0), P(sz(y0), y0), P(sz(ha), ha), P(-sz(ha), ha), c, o);
        K.quad(P(-sz(ha), ha), P(ta, ha), P(ta, hb), P(-sz(hb), hb), c, o);
        K.quad(P(tb, ha), P(sz(ha), ha), P(sz(hb), hb), P(tb, hb), c, o);
        K.quad(P(-sz(hb), hb), P(sz(hb), hb), P(sz(yc), yc), P(-sz(yc), yc), c, o); } });
      if (f > 0) K.as('slab', () => { for (let k = 0; k < 4; k++) { const q = (k + 1) % 4; K.tri(corner(Q[k], yc, sc), corner(Q[q], yc, sc), [C[0], y1, C[1]], X.col(e.ponta.cor[0]), outs[k]); } });
    },
    escalonada(K, e, X) {
      const st = X.F.els.find(q => q.k === 'escada');
      // (the stair up its front is set into it: each level it climbs split round the stair's strip, and the strip behind the
      // stair the level's own back part, to where the flight is at the level's top — the steps fill the rest)
      const half = st ? st.w / 2 + (st.alfarda || 0) : 0; const cols = e.cor;
      e.niveis.forEach(([s, ya, yb], k) => {
        const y0 = k ? X.Y(ya) : X.foot(ya), y1 = X.Y(yb);
        const u0 = e.c[0] - s, u1 = e.c[0] + s, v0 = e.c[1] - s, v1 = e.c[1] + s;
        const cut = st && ya < st.b[2] - 1e-6; const parts = cut ? [[u0, st.a[0] - half], [st.a[0] + half, u1]] : [[u0, u1]];
        K.as(X.mat(e, 'stucco'), () => { for (const [a, b2] of parts) { const r = X.rect([a, v0, b2, v1]); formBox(K, r[0], r[1], r[2], r[3], y0, y1, X.col(cols[0]), X.col(cols[2] || cols[0])); }
          if (cut) { const r = X.rect([st.a[0] - half, v0, st.a[0] + half, Math.min(v1, stairV(st, yb))]); if (r[2] > r[0] + 1e-3 && r[3] > r[1] + 1e-3) formBox(K, r[0], r[1], r[2], r[3], y0, y1, X.col(cols[0]), X.col(cols[2] || cols[0])); } });
        // (the god's darker line under each level's top, standing out a finger)
        if (e.friso && K.fine) K.as(X.mat(e, 'stucco'), () => { for (const [a, b2] of parts) { const r = X.rect([a, v0, b2, v1]); formBox(K, r[0] - 0.02, r[1] - 0.02, r[2] + 0.02, r[3] + 0.02, y1 - e.friso - 0.07, y1 - e.friso, dim(rgbOf(X.col(cols[0])), 0.84)); } });
      });
    },
    // a flight up the front, set into the levels: its steps from its foot to its top, each from the level under it (or the
    // ground) to its tread; its ramps at its sides (the alfardas) a hand over the treads; the painted line down its middle
    escada(K, e, X) {
      const lv = X.F.els.find(q => q.k === 'escalonada'); const run = e.a[1] - e.b[1], rise = e.b[2] - e.a[2];
      const n = Math.max(2, Math.ceil(rise / 0.26)); const u = e.a[0], hw = e.w / 2; const col = dim(rgbOf(X.col(e.cor)), e.clara || 1);
      // (the base of the level a height is in: the step stands on the level below it)
      const levelUnder = y => { if (!lv) return null; for (const [, ya, yb] of lv.niveis) if (y > ya + 1e-6 && y <= yb + 1e-6) return ya > 1e-6 ? ya : null; return null; };
      K.as(X.mat(e, stuff(K.b).base), () => { for (let k = 0; k < n; k++) {
        const yT = e.a[2] + rise * (k + 1) / n, vF = e.a[1] - run * k / n; const under = levelUnder(yT); const y0 = under === null ? X.foot(0) : X.Y(under);
        // (the step reaches back to where the next one's tread begins over it, and the last into the level it climbs to)
        const vB = k === n - 1 ? e.b[1] - 0.4 : e.a[1] - run * (k + 1) / n - 0.02; const r = X.rect([u - hw, vB, u + hw, vF]);
        formBox(K, r[0], r[1], r[2], r[3], y0, X.Y(yT), col, dim(col, 1.04)); } });
      // (the ramps at its sides: a slanted slab each, its upper face a hand over the treads, from the foot to the top)
      if (e.alfarda) { const ac = dim(rgbOf(X.col('wr')), 0.92);
        K.as(X.mat(e, stuff(K.b).base), () => { for (const sg of [-1, 1]) { const uu = u + sg * (hw + e.alfarda / 2);
          const A = X.pt(uu, e.a[1], e.a[2]), B = X.pt(uu, e.b[1], e.b[2]);
          K.bar([A[0], A[1] - 0.12, A[2]], [B[0], B[1] - 0.12, B[2]], [0, 0.42, 0], [X.across[0] * e.alfarda, 0, X.across[1] * e.alfarda], ac); } }); }
      // (the painted line down its middle: on each step's riser and tread, a hair over them — the feet walk on it. One slab from
      // the foot to the top lay along the risers' feet, inside the steps, and only its edge showed at each riser: a row of
      // dashes where the god paints a line, L-801). The tread's from the riser back: from the hair before it the line stood out
      // over the step below, a riser over its tread — the Templo Mayor's, 25 cm over the feet at 5 mm from a riser, L-752
      if (e.divisor) { const d = e.divisor, ua = u + d.u - d.w / 2, ub = u + d.u + d.w / 2, dc = X.col(d.cor), fo = [X.front[0], 0, X.front[1]], h = 0.006;
        K.as('stucco', () => { for (let k = 0; k < n; k++) { const yA = e.a[2] + rise * k / n, yT = e.a[2] + rise * (k + 1) / n, vF = e.a[1] - run * k / n, vN = k === n - 1 ? e.b[1] : e.a[1] - run * (k + 1) / n;
          K.quad(X.pt(ua, vF + h, yA), X.pt(ub, vF + h, yA), X.pt(ub, vF + h, yT + h), X.pt(ua, vF + h, yT + h), dc, fo);
          K.quad(X.pt(ua, vF, yT + h), X.pt(ub, vF, yT + h), X.pt(ub, vN, yT + h), X.pt(ua, vN, yT + h), dc, UP); } }); }
    },
    // the drum of arcades: one flat bay a segment round, each tier's arch in it — its piers, the sill under the arch (not on
    // the ground tier: its arches are the ways in), the wall over it, the corners round its round head, the reveals through
    // the wall and the dark of the gallery behind (not behind an open one: e.abertos, the way in — D-095); the cornice between
    // the tiers; the walk on its top. Its bays centred on the lot's sides, as the plan's ring of walls (P.ringWall)
    tambor(K, e, X) {
      const C = X.XZ(e.c[0], e.c[1]); const N = e.arcos, R = e.r, t = e.t; const th = (e.y1 - e.y0) / e.andares; const ap = R * Math.cos(Math.PI / N);
      const bw = 2 * R * Math.sin(Math.PI / N), aw = bw * e.arcoW; const lit = rgbOf(X.col(e.cor[0])); const dark = X.col(e.escuro || '#2a1e18'); const M = 6;
      const yBase = X.foot(e.y0);
      const open = (e.abertos || []).map(ac => { const d = G.Forma.dirLot(X.side, Math.cos(ac), Math.sin(ac)); return Math.atan2(d[1], d[0]); });
      const isOpen = a => open.some(b => { const g = Math.abs(((a - b) % TAU + TAU + Math.PI) % TAU - Math.PI); return g < Math.PI / N; });
      K.as(X.mat(e, 'ashlar'), () => { for (let q = 0; q < N; q++) {
        const a = q / N * TAU; const o = [Math.cos(a), 0, Math.sin(a)], tg = [-Math.sin(a), 0, Math.cos(a)]; const way = isOpen(a);
        const P = (s, y, d) => [C[0] + o[0] * (ap - d) + tg[0] * s, y, C[1] + o[2] * (ap - d) + tg[2] * s]; // (s along the bay, d in from its face)
        const face = (s0, y0, s1, y1, cc) => K.quad(P(s0, y0, 0), P(s1, y0, 0), P(s1, y1, 0), P(s0, y1, 0), cc || lit, o);
        // (the stone's tone a little its own, bay by bay: the id's dice)
        const tone = dim(lit, 0.95 + K.hv(600 + q) * 0.08);
        for (let k = 0; k < e.andares; k++) {
          const yb = k ? X.Y(e.y0 + k * th) : yBase, ytop = X.Y(e.y0 + (k + 1) * th); const ya = k ? X.Y(e.y0 + k * th + e.arcoA * th) : X.Y(e.y0), yt = X.Y(e.y0 + k * th + e.arcoB * th); const yh = yt - aw / 2;
          face(-bw / 2, yb, -aw / 2, ytop, tone); face(aw / 2, yb, bw / 2, ytop, tone); // (the piers)
          if (k) face(-aw / 2, yb, aw / 2, ya, tone); // (the sill)
          face(-aw / 2, yt, aw / 2, ytop, tone); // (over the arch)
          // (the corners round the arch's head, and its intrados through the wall)
          const arc = []; for (let j = 0; j <= M * 2; j++) { const f = j / (M * 2) * Math.PI; arc.push([-Math.cos(f) * aw / 2, yh + Math.sin(f) * aw / 2]); }
          for (let j = 0; j < M * 2; j++) { const c0 = arc[j], c1 = arc[j + 1]; const corner = j < M ? [-aw / 2, yt] : [aw / 2, yt];
            K.tri(P(corner[0], corner[1], 0), P(c0[0], c0[1], 0), P(c1[0], c1[1], 0), tone, o);
            // (the soffit faces the arch's middle: in along the bay and down)
            const fm = (j + 0.5) / (M * 2) * Math.PI; const inw = [tg[0] * Math.cos(fm), -Math.sin(fm), tg[2] * Math.cos(fm)];
            K.quad(P(c0[0], c0[1], 0), P(c1[0], c1[1], 0), P(c1[0], c1[1], t), P(c0[0], c0[1], t), dim(tone, 0.7), inw); }
          // (the jambs, the sill's top through the wall — the threshold of a way in —, and the dark of the gallery behind)
          for (const sg of [-1, 1]) K.quad(P(sg * aw / 2, ya, 0), P(sg * aw / 2, yh, 0), P(sg * aw / 2, yh, t), P(sg * aw / 2, ya, t), dim(tone, 0.78), [tg[0] * -sg, 0, tg[2] * -sg]);
          K.quad(P(-aw / 2, ya, 0), P(aw / 2, ya, 0), P(aw / 2, ya, t), P(-aw / 2, ya, t), dim(tone, 0.88), UP);
          if (!(way && !k)) { K.quad(P(-aw / 2, ya, t), P(aw / 2, ya, t), P(aw / 2, yh, t), P(-aw / 2, yh, t), dark, o);
            for (let j = 0; j < M * 2; j++) K.tri(P(0, yh, t), P(arc[j][0], arc[j][1], t), P(arc[j + 1][0], arc[j + 1][1], t), dark, o); }
          // (the cornice over the tier: a band standing out of the wall)
          if (K.fine) { const yc = ytop; K.quad(P(-bw / 2 - 0.01, yc - 0.22, -0.09), P(bw / 2 + 0.01, yc - 0.22, -0.09), P(bw / 2 + 0.01, yc, -0.09), P(-bw / 2 - 0.01, yc, -0.09), dim(tone, 1.04), o);
            K.quad(P(-bw / 2, yc, -0.09), P(bw / 2, yc, -0.09), P(bw / 2, yc, 0), P(-bw / 2, yc, 0), dim(tone, 1.08), UP); }
        }
        // (the walk on top of the wall: from its face to its inner face)
        K.quad(P(-bw / 2, X.Y(e.y1), 0), P(bw / 2, X.Y(e.y1), 0), P(bw / 2, X.Y(e.y1), t), P(-bw / 2, X.Y(e.y1), t), dim(tone, 1.06), UP);
      } });
    },
    // the rings of seats: each a flat ring at its height, from the next one's edge to its own, and the face down from it to the
    // next (the seats in rows, where the machine carries detail); the lowest one's inner edge is the arena's. Every edge on the
    // polygon of its radius, as the plan walks it (G.Forma.ringEdge, L-494 (2)): a point of a ring of radius r at the angle a laid
    // where that ring is drawn at a — on the round at the polygon's corners, inside it between them —, the corners the polygon's
    // own and the pieces' ends: every piece about one middle, whatever its arc, on the same polygon at the same radius
    cavea(K, e, X) {
      const Fo = G.Forma; const C = X.XZ(e.c[0], e.c[1]); const A = e.aneis, n = A.length; const col = rgbOf(X.col(e.cor));
      // (the angles it spans, in the canonical frame — a part of the round: a theatre's half bowl —, turned to the lot)
      const a0 = e.arco ? e.arco[0] : 0, a1 = e.arco ? e.arco[1] : TAU; const dir = a => Fo.dirLot(X.side, Math.cos(a), Math.sin(a));
      const at = (r, a, y) => { const d = dir(a), q = Fo.ringEdge(r, a); return [C[0] + d[0] * q, y, C[1] + d[1] * q]; };
      // (the stairways up the rows — the form's escadas, the plan's aisles (In.tierH): within half their width of their line, by
      // the arc at each radius, a row's tread there in n steps up from the row before it. Drawn on every machine: the body stands
      // on them — with the rows drawn whole it stood 0.2 m inside the stone, L-493)
      const E = e.escadas && e.escadas.a.length ? e.escadas : null, hw = E ? E.l / 2 : 0, nP = E ? E.a.length + 1 : 1;
      const rise = n > 1 ? A[n - 2][1] - A[n - 1][1] : 0.4; // (the plan's: the two lowest rows apart; a lone row, 0.4)
      // (at a radius, the angles that bound the pieces — the arc's ends, each stairway's edges —: piece i of the rows between two of
      // them, or of the stairways (st))
      const cutsAt = r => { const o = [a0]; if (E) for (const a of E.a) o.push(a - hw / r, a + hw / r); o.push(a1); return o; };
      const span = (r, i, st) => { const c = cutsAt(r); return st ? [c[2 * i + 1], c[2 * i + 2]] : [c[2 * i], c[2 * i + 1]]; };
      // (a flat ring between two radii over a piece: the corners of its two edges zipped — a quad where both have one at the same
      // angle, the polygon's own; a triangle where a piece's end falls at an angle of its own at each radius)
      const flat = (r0, r1, y, i, st, cc) => { const p = span(r0, i, st), q = span(r1, i, st); const P = Fo.ringVerts(p[0], p[1]), Q = Fo.ringVerts(q[0], q[1]); let a = 0, b = 0;
        while (a < P.length - 1 || b < Q.length - 1) {
          if (a < P.length - 1 && b < Q.length - 1 && P[a + 1] === Q[b + 1]) { K.quad(at(r0, P[a], y), at(r1, Q[b], y), at(r1, Q[b + 1], y), at(r0, P[a + 1], y), cc, UP); a++; b++; }
          else if (b === Q.length - 1 || (a < P.length - 1 && P[a + 1] < Q[b + 1])) { K.tri(at(r0, P[a], y), at(r1, Q[b], y), at(r0, P[a + 1], y), cc, UP); a++; }
          else { K.tri(at(r0, P[a], y), at(r1, Q[b], y), at(r1, Q[b + 1], y), cc, UP); b++; } } };
      // (an upright face on the edge of radius r from the angle p0 to p1, a quad on each side of the polygon)
      const upright = (r, p0, p1, ya, yb, cc, out) => { const V = Fo.ringVerts(p0, p1);
        for (let j = 0; j + 1 < V.length; j++) { const u = V[j], w = V[j + 1]; const dm = dir((u + w) / 2); const o = out ? [dm[0], 0, dm[1]] : [-dm[0], 0, -dm[1]];
          K.quad(at(r, u, ya), at(r, w, ya), at(r, w, yb), at(r, u, yb), cc, o); } };
      const face = (r, ya, yb, i, st, cc, out) => { const p = span(r, i, st); upright(r, p[0], p[1], ya, yb, cc, out); };
      // (the rows and the faces up to them: the pieces between the stairways; the back wall whole)
      const ring = (r0, r1, y, cc) => { for (let i = 0; i < nP; i++) flat(r0, r1, y, i, false, cc); };
      const riser = (r, ya, yb, cc, out) => { for (let i = 0; i < nP; i++) face(r, ya, yb, i, false, cc, out); };
      const wall = (r, ya, yb, cc, out) => upright(r, a0, a1, ya, yb, cc, out);
      // (the steps of row k in the stairways: tread j of n at its height, the face up to it from the step before — from the row
      // inside, yIn, for the first —, and the row's ends either side of the stairway down to it)
      // (the steps within a row's depth — the next ring's —, the rest of a deeper ring flat in the stairway: the top ring of a wedge
      // of the Colosseum is its top row and the walk behind it, and spread over all of it the steps stood the body 0.21 m over the
      // last one, as the plan lays them — In.tierH)
      const rIn = k => (k < n - 1 ? A[k + 1][0] : e.fundo);
      const tread = k => Math.min(A[k][0] - rIn(k), k < n - 1 ? A[k + 1][0] - rIn(k + 1) : Infinity);
      const rAt = (k, j) => rIn(k) + tread(k) * j / E.n;
      const yAt = (k, j) => X.Y(A[k][1] - rise + (j + 1) * rise / E.n);
      const steps = (k, yIn, cc, mc) => {
        if (A[k][0] - rIn(k) - tread(k) > 1e-3) for (let i = 0; i < E.a.length; i++) flat(rIn(k) + tread(k), A[k][0], X.Y(A[k][1]), i, true, cc);
        for (let i = 0; i < E.a.length; i++) for (let j = 0; j < E.n; j++) {
          const r0 = rAt(k, j), r1 = rAt(k, j + 1), y = yAt(k, j); flat(r0, r1, y, i, true, cc);
          const ya = j ? yAt(k, j - 1) : yIn; if (ya !== null && y - ya > 1e-6) face(r0, ya, y, i, true, mc, false);
          if (j < E.n - 1) for (const [ed, sg] of [[2 * i + 1, 1], [2 * i + 2, -1]]) { const pa = cutsAt(r0)[ed], pb = cutsAt(r1)[ed]; const t = Fo.dirLot(X.side, -Math.sin((pa + pb) / 2), Math.cos((pa + pb) / 2));
            K.quad(at(r0, pa, y), at(r1, pb, y), at(r1, pb, X.Y(A[k][1])), at(r0, pa, X.Y(A[k][1])), mc, [t[0] * sg, 0, t[1] * sg]); }
        } };
      K.as(X.mat(e, 'slab'), () => {
        for (let k = e.fecho ? 0 : 1; k < n; k++) { const rIn = k < n - 1 ? A[k + 1][0] : e.fundo; ring(rIn, A[k][0], X.Y(A[k][1]), dim(col, 0.96 + (k % 2) * 0.06)); }
        // (the face up to the top ring — the drum's walk, the rim — whole where no step reaches it: with no fecho the top ring has
        // no steps, and between the stairways' lines its face left holes onto the sky, the width of a stairway)
        for (let k = 0; k < n - 1; k++) (k === 0 && E && !e.fecho ? wall : riser)(A[k + 1][0], X.Y(A[k + 1][1]), X.Y(A[k][1]), e.muro ? rgbOf(X.col(e.muro)) : dim(col, 0.8));
        if (E) for (let k = e.fecho ? 0 : 1; k < n; k++) steps(k, k < n - 1 ? X.Y(A[k + 1][1]) : null, dim(col, 0.96 + (k % 2) * 0.06), e.muro ? rgbOf(X.col(e.muro)) : dim(col, 0.8));
        // (a balcony's parapet at the edge of each row over the drop — D-084, the maeniana: 0.12 m thick, its two faces and top)
        if (e.parapeito) for (let k = e.fecho ? 0 : 1; k < n; k++) { const r = k < n - 1 ? A[k + 1][0] : e.fundo, y = X.Y(A[k][1]), pc = e.muro ? rgbOf(X.col(e.muro)) : dim(col, 0.85);
          // (open where a flight comes out on the balcony: half its width each side of its line, by the arc at that radius — D-095;
          // cut there, not by whole segments: round an arena of 10 m a segment is 1.3 m, and an opening of 1.1 m between the
          // middles of two of them left the parapet shut over the steps)
          const gaps = (e.vaos || []).filter(g => g.anel === k).map(g => [g.a - g.w / 2 / r, g.a + g.w / 2 / r]);
          const open = (q0, q1) => { let out = [[q0, q1]]; for (const [g0, g1] of gaps) for (let s = -1; s <= 1; s++) { const p0 = g0 + s * TAU, p1 = g1 + s * TAU;
            out = out.flatMap(([c0, c1]) => (p1 <= c0 || p0 >= c1 ? [[c0, c1]] : [[c0, Math.max(c0, p0)], [Math.min(c1, p1), c1]].filter(([u0, u1]) => u1 - u0 > 1e-4))); } return out; };
          const V = Fo.ringVerts(a0, a1);
          for (let j = 0; j + 1 < V.length; j++) for (const [u, w] of gaps.length ? open(V[j], V[j + 1]) : [[V[j], V[j + 1]]]) { const dm = dir((u + w) / 2);
            K.quad(at(r, u, y), at(r, w, y), at(r, w, y + e.parapeito), at(r, u, y + e.parapeito), pc, [-dm[0], 0, -dm[1]]);
            K.quad(at(r + 0.12, u, y), at(r + 0.12, w, y), at(r + 0.12, w, y + e.parapeito), at(r + 0.12, u, y + e.parapeito), dim(pc, 1.05), [dm[0], 0, dm[1]]);
            K.quad(at(r, u, y + e.parapeito), at(r + 0.12, u, y + e.parapeito), at(r + 0.12, w, y + e.parapeito), at(r, w, y + e.parapeito), dim(pc, 1.1), UP); } }
      });
      // (a bowl that stands on the ground, no drum round it: its back wall from the ground to its rim, the lowest ring's face
      // down to the ground, and its two ends, stepped as its rings are)
      if (!e.fecho) return; const fc = rgbOf(X.col(e.fecho)); const yF = X.foot(0);
      K.as(X.mat(e, stuff(K.b).base), () => {
        wall(A[0][0], yF, X.Y(A[0][1]), fc, true); riser(e.fundo, yF, X.Y(A[n - 1][1]), dim(col, 0.8), false);
        if (E) for (let i = 0; i < E.a.length; i++) face(e.fundo, yF, yAt(n - 1, 0), i, true, dim(col, 0.8), false); // (in a stairway, up to its first step)
        if (e.arco) for (const [a, sg] of [[a0, -1], [a1, 1]]) { const t = Fo.dirLot(X.side, -Math.sin(a), Math.cos(a)); const o = [t[0] * sg, 0, t[1] * sg];
          for (let k = 0; k < n; k++) { const rIn = k < n - 1 ? A[k + 1][0] : e.fundo, y = X.Y(A[k][1]); K.quad(at(rIn, a, yF), at(A[k][0], a, yF), at(A[k][0], a, y), at(rIn, a, y), dim(fc, 0.94), o); } }
      });
    },
    arena(K, e, X) {
      // (the round's polygon — the cávea's at its radius, G.Forma.ringEdge: the lowest ring's edge on the sand's own)
      const C = X.XZ(e.c[0], e.c[1]); const y = X.Y(e.y); const S = G.Forma.SEG;
      if (!e.buraco) K.as('soil', () => { for (let k = 0; k < S; k++) { const a0 = k / S * TAU, a1 = (k + 1) / S * TAU; K.tri([C[0], y, C[1]], [C[0] + Math.cos(a0) * e.r, y, C[1] + Math.sin(a0) * e.r], [C[0] + Math.cos(a1) * e.r, y, C[1] + Math.sin(a1) * e.r], X.col(e.cor), UP); } });
      else {
        // (a floor with a hatch round its middle — D-095: the sand from the hatch's edge out to the round, the ray from the middle
        // at each angle — the round's and the hatch's corners —; its underside 0.2 m lower over the undercroft, the hatch's sides)
        const h = X.rect(e.buraco); const d0 = 0.2;
        const inner = a => { const c = Math.cos(a), s = Math.sin(a); const tx = c > 1e-9 ? (h[2] - C[0]) / c : c < -1e-9 ? (h[0] - C[0]) / c : Infinity, tz = s > 1e-9 ? (h[3] - C[1]) / s : s < -1e-9 ? (h[1] - C[1]) / s : Infinity; return Math.min(tx, tz); };
        const As = []; for (let k = 0; k <= S; k++) As.push(k / S * TAU); for (const [x, z] of [[h[0], h[1]], [h[2], h[1]], [h[2], h[3]], [h[0], h[3]]]) As.push(((Math.atan2(z - C[1], x - C[0]) % TAU) + TAU) % TAU); As.sort((p, q) => p - q);
        const pt = (a, r, yy) => [C[0] + Math.cos(a) * r, yy, C[1] + Math.sin(a) * r];
        K.as('soil', () => { for (let k = 0; k < As.length - 1; k++) { const a0 = As[k], a1 = As[k + 1]; if (a1 - a0 < 1e-6) continue;
          const r0 = G.Forma.ringEdge(e.r, a0), r1 = G.Forma.ringEdge(e.r, a1);
          K.quad(pt(a0, inner(a0), y), pt(a0, r0, y), pt(a1, r1, y), pt(a1, inner(a1), y), X.col(e.cor), UP);
          K.quad(pt(a1, inner(a1), y - d0), pt(a1, r1, y - d0), pt(a0, r0, y - d0), pt(a0, inner(a0), y - d0), dim(rgbOf(X.col(e.cor)), 0.55), [0, -1, 0]); } });
        K.as('wood', () => { for (const [ax, az, bx, bz, nx, nz] of [[h[0], h[1], h[2], h[1], 0, 1], [h[2], h[1], h[2], h[3], -1, 0], [h[2], h[3], h[0], h[3], 0, -1], [h[0], h[3], h[0], h[1], 1, 0]])
          K.quad([ax, y - d0, az], [bx, y - d0, bz], [bx, y, bz], [ax, y, az], [96, 72, 48], [nx, 0, nz]); });
      }
      // (the wall round the arena, from its floor up to the lowest ring of seats)
      if (e.muro) K.as('ashlar', () => { const yb = X.Y(e.muro); for (let k = 0; k < S; k++) { const a0 = k / S * TAU, a1 = (k + 1) / S * TAU, am = (a0 + a1) / 2; const p = (a, yy) => [C[0] + Math.cos(a) * e.r, yy, C[1] + Math.sin(a) * e.r];
        K.quad(p(a0, y), p(a1, y), p(a1, yb), p(a0, yb), '#b8a888', [-Math.cos(am), 0, -Math.sin(am)]); } });
    },
    // the arcaded ring round an arena (the Colosseum's facade on the split oval, D-107): each bay a flat prism from its outer face
    // (pts[k] to pts[k+1]) to its inner one (pts1), its storeys from the ground up — each with its arch (the piers, the sill but on
    // the ground storey, the wall over it, the corners round its round head, the soffit and the jambs through the wall, the dark of
    // the gallery behind; on a bay of abertos the ground arch a way in through the whole ring, its soffit the passage's vault, no
    // dark), or its window every few bays (the attic's), or its plain wall —; the cornice over each storey and a pilaster at each
    // pier where the machine carries detail; the inner face from dentro.y0 up, the same arches, their dark at the gallery's middle;
    // the walk on its top
    arcada(K, e, X) {
      const n = e.pts.length; const lit = rgbOf(X.col(e.cor[0])); const dark = X.col(e.escuro || '#2a1e18');
      const open = new Set(e.abertos || []); const yFoot = X.foot(e.y0); const din = e.dentro ? e.dentro.y0 : Infinity;
      // (a face of a bay: the middle of its line, the way along it, the way out of it — away from the other face —, its length)
      const frame = (p0, p1, q0, q1) => { const m = [(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2], mq = [(q0[0] + q1[0]) / 2, (q0[1] + q1[1]) / 2]; const bw = Math.hypot(p1[0] - p0[0], p1[1] - p0[1]) || 1e-6;
        const tg = [(p1[0] - p0[0]) / bw, (p1[1] - p0[1]) / bw]; let o = [-tg[1], tg[0]]; if ((m[0] - mq[0]) * o[0] + (m[1] - mq[1]) * o[1] < 0) o = [-o[0], -o[1]]; return { m, tg, o, bw }; };
      // (one storey of one face, from yb to ytop: dd how deep its openings go — the dark behind at dd, but through a way in)
      // (plain: no order on it — the inner face's storey that stands on the walk behind the top row)
      const storey = (f, st, yb, ytop, tone, dd, through, q, plain) => {
        const P = (s, y, d) => [f.m[0] + f.tg[0] * s - f.o[0] * d, y, f.m[1] + f.tg[1] * s - f.o[1] * d]; const out = [f.o[0], 0, f.o[1]], T3 = [f.tg[0], 0, f.tg[1]];
        const face = (s0, y0, s1, y1) => { if (y1 - y0 > 1e-4 && s1 - s0 > 1e-4) K.quad(P(s0, y0, 0), P(s1, y0, 0), P(s1, y1, 0), P(s0, y1, 0), tone, out); };
        const h = st.y1 - st.y0, bw = f.bw; const win = !st.arco && st.janela && q % (st.janela.cada || 1) === 0 ? st.janela : null;
        // (an arch's half-round in 12 pieces where an eye comes near it — the ground storey from the street, the inner face's on
        // the walk behind the top row —, in 8 over them, a storey and more over every head, and beyond the fine detail: D-178)
        const M = K.fine && (plain || st.y0 <= 0.001) ? 6 : 4;
        if (st.arco) {
          const aw = Math.min(bw - 0.3, bw * st.arco.w); const ya = X.Y(st.y0 + st.arco.a * h), yt = X.Y(st.y0 + st.arco.b * h); const yh = yt - aw / 2;
          face(-bw / 2, yb, -aw / 2, ytop); face(aw / 2, yb, bw / 2, ytop); face(-aw / 2, yb, aw / 2, ya); face(-aw / 2, yt, aw / 2, ytop);
          const arc = []; for (let j = 0; j <= M * 2; j++) { const fj = j / (M * 2) * Math.PI; arc.push([-Math.cos(fj) * aw / 2, yh + Math.sin(fj) * aw / 2]); }
          for (let j = 0; j < M * 2; j++) { const c0 = arc[j], c1 = arc[j + 1]; const corner = j < M ? [-aw / 2, yt] : [aw / 2, yt];
            K.tri(P(corner[0], corner[1], 0), P(c0[0], c0[1], 0), P(c1[0], c1[1], 0), tone, out);
            const fm = (j + 0.5) / (M * 2) * Math.PI; const inw = [T3[0] * Math.cos(fm), -Math.sin(fm), T3[2] * Math.cos(fm)];
            K.quad(P(c0[0], c0[1], 0), P(c1[0], c1[1], 0), P(c1[0], c1[1], dd), P(c0[0], c0[1], dd), dim(tone, 0.7), inw); }
          for (const sg of [-1, 1]) K.quad(P(sg * aw / 2, ya, 0), P(sg * aw / 2, yh, 0), P(sg * aw / 2, yh, dd), P(sg * aw / 2, ya, dd), dim(tone, 0.78), [T3[0] * -sg, 0, T3[2] * -sg]);
          K.quad(P(-aw / 2, ya, 0), P(aw / 2, ya, 0), P(aw / 2, ya, dd), P(-aw / 2, ya, dd), dim(tone, 0.88), UP);
          // (the dark of the gallery behind: one sheet as wide and as tall as the opening — its corners over the round head lie
          // behind the soffit, where no eye reaches them; it was the head's fan of 12 more, D-178)
          if (!through) K.quad(P(-aw / 2, ya, dd), P(aw / 2, ya, dd), P(aw / 2, yt, dd), P(-aw / 2, yt, dd), dark, out);
        } else if (win) {
          const ww = Math.min(bw - 0.4, win.w), wa = X.Y(st.y0 + win.a * h), wb = X.Y(st.y0 + win.b * h), wd = Math.min(0.4, dd);
          face(-bw / 2, yb, -ww / 2, ytop); face(ww / 2, yb, bw / 2, ytop); face(-ww / 2, yb, ww / 2, wa); face(-ww / 2, wb, ww / 2, ytop);
          for (const sg of [-1, 1]) K.quad(P(sg * ww / 2, wa, 0), P(sg * ww / 2, wb, 0), P(sg * ww / 2, wb, wd), P(sg * ww / 2, wa, wd), dim(tone, 0.78), [T3[0] * -sg, 0, T3[2] * -sg]);
          K.quad(P(-ww / 2, wa, 0), P(ww / 2, wa, 0), P(ww / 2, wa, wd), P(-ww / 2, wa, wd), dim(tone, 0.88), UP);
          K.quad(P(-ww / 2, wb, wd), P(ww / 2, wb, wd), P(ww / 2, wb, 0), P(-ww / 2, wb, 0), dim(tone, 0.6), DOWN);
          K.quad(P(-ww / 2, wa, wd), P(ww / 2, wa, wd), P(ww / 2, wb, wd), P(-ww / 2, wb, wd), dark, out);
        } else face(-bw / 2, yb, bw / 2, ytop);
        if (!K.fine) return;
        // (the cornice over the storey, standing out of the wall; at the bay's first pier, up to the cornice, the half-column of its
        // order — or the attic's pilaster)
        const yc = ytop; K.quad(P(-bw / 2 - 0.01, yc - 0.24, -0.1), P(bw / 2 + 0.01, yc - 0.24, -0.1), P(bw / 2 + 0.01, yc, -0.1), P(-bw / 2 - 0.01, yc, -0.1), dim(tone, 1.04), out);
        K.quad(P(-bw / 2, yc, -0.1), P(bw / 2, yc, -0.1), P(bw / 2, yc, 0), P(-bw / 2, yc, 0), dim(tone, 1.08), UP);
        if (st.ordem && !plain) { const pw = Math.min(0.55, bw * 0.11) / 2, y1 = yc - 0.24, s = -bw / 2 + pw + 0.02; const pc = dim(tone, 1.03);
          // (a slab out of the face — along s0..s1, ya..yb2, d out —: its front, its ends, its top and its underside)
          const slab = (s0, s1, ya, yb2, d, col) => { K.quad(P(s0, ya, -d), P(s1, ya, -d), P(s1, yb2, -d), P(s0, yb2, -d), col, out); K.quad(P(s0, yb2, 0), P(s1, yb2, 0), P(s1, yb2, -d), P(s0, yb2, -d), dim(col, 1.04), UP);
            K.quad(P(s0, ya, 0), P(s1, ya, 0), P(s1, ya, -d), P(s0, ya, -d), dim(col, 0.7), DOWN); for (const [u, sg] of [[s0, -1], [s1, 1]]) K.quad(P(u, ya, -d), P(u, ya, 0), P(u, yb2, 0), P(u, yb2, -d), dim(col, 0.9), [T3[0] * sg, 0, T3[2] * sg]); };
          if (st.ordem === 'pilastra') { const pd = 0.07; K.quad(P(s - pw, yb, -pd), P(s + pw, yb, -pd), P(s + pw, y1, -pd), P(s - pw, y1, -pd), pc, out);
            for (const sg of [-1, 1]) K.quad(P(s + sg * pw, yb, -pd), P(s + sg * pw, yb, 0), P(s + sg * pw, y1, 0), P(s + sg * pw, y1, -pd), dim(pc, 0.9), [T3[0] * sg, 0, T3[2] * sg]); }
          else {
            // (the half-column: its shaft a half-round out of the pier, from a low base to its capital under the cornice — the Tuscan's
            // a plain slab, the Ionic's with its two volutes, the Corinthian's tall and flaring, in two courses)
            const hc = st.ordem === 'corintia' ? 0.4 : 0.18, ys = y1 - hc, yB = yb + 0.16, ar = j => j / M * Math.PI; const sp = (a, y, r) => P(s + Math.cos(a) * r, y, -Math.sin(a) * r);
            for (let j = 0; j < M; j++) { const a0 = ar(j), a1 = ar(j + 1), am = (a0 + a1) / 2; const nn = [T3[0] * Math.cos(am) + f.o[0] * Math.sin(am), 0, T3[2] * Math.cos(am) + f.o[1] * Math.sin(am)];
              K.quad(sp(a0, yB, pw), sp(a1, yB, pw), sp(a1, ys, pw), sp(a0, ys, pw), pc, nn); }
            slab(s - pw - 0.05, s + pw + 0.05, yb, yB, pw + 0.05, dim(pc, 0.96)); // (its base)
            if (st.ordem === 'corintia') { slab(s - pw - 0.03, s + pw + 0.03, ys, ys + hc * 0.55, pw + 0.03, dim(pc, 1.02)); slab(s - pw - 0.1, s + pw + 0.1, ys + hc * 0.55, y1, pw + 0.1, dim(pc, 1.05)); }
            else slab(s - pw - 0.07, s + pw + 0.07, ys, y1, pw + 0.07, dim(pc, 1.04));
            if (st.ordem === 'jonica') for (const sg of [-1, 1]) formDisc(K, P(s + sg * (pw + 0.02), ys + hc * 0.45, -(pw + 0.075)), out, 0.07, dim(pc, 0.92), 8); } }
      };
      K.as(X.mat(e, 'ashlar'), () => { for (let q = 0; q < n; q++) {
        const r = (q + 1) % n; const p0 = X.XZ(e.pts[q][0], e.pts[q][1]), p1 = X.XZ(e.pts[r][0], e.pts[r][1]), q0 = X.XZ(e.pts1[q][0], e.pts1[q][1]), q1 = X.XZ(e.pts1[r][0], e.pts1[r][1]);
        const fo = frame(p0, p1, q0, q1), fi = frame(q0, q1, p0, p1); const t = Math.abs((fo.m[0] - fi.m[0]) * fo.o[0] + (fo.m[1] - fi.m[1]) * fo.o[1]);
        const tone = dim(lit, 0.95 + K.hv(600 + q) * 0.08); const way = open.has(q);
        e.andares.forEach((st, k) => {
          const yb = st.y0 <= 0.001 ? yFoot : X.Y(st.y0), ytop = X.Y(st.y1); const inner = st.y0 >= din - 1e-6;
          storey(fo, st, yb, ytop, tone, way && k === 0 ? t : inner ? t / 2 : t * 0.85, way && k === 0, q);
          // (the attic's shields of gilded bronze — the clipea —: a round on the outer face of each bay with no window, D-179)
          if (st.escudo && K.fine && !(st.janela && q % (st.janela.cada || 1) === 0)) { const ym = (yb + ytop) / 2 - 0.12;
            K.as('iron', () => formDisc(K, [fo.m[0] + fo.o[0] * 0.05, ym, fo.m[1] + fo.o[1] * 0.05], [fo.o[0], 0, fo.o[1]], st.escudo.r, X.col(st.escudo.cor), 10)); }
          // (the inner face's storey on the walk plain of its order: its half-columns' bases stood 0.16 m over the plan's floor of the
          // walk, 0.3 m out of the face — the body walked through them)
          if (inner) storey(fi, st, yb, ytop, dim(tone, 0.94), t / 2, false, q, st.y0 < din + 0.5);
        });
        // (the walk on its top, from its outer face to its inner one)
        const yT = X.Y(e.y1); K.quad([p0[0], yT, p0[1]], [p1[0], yT, p1[1]], [q1[0], yT, q1[1]], [q0[0], yT, q0[1]], dim(tone, 1.06), UP);
      } });
    },
    // the floor of an arena whose outline is no circle (the split oval, D-107): its top over the outline, its underside d lower
    // over the undercroft, the sides of its openings (the hatch over the undercroft's flight) — the outline and the openings laid
    // as one shape (three's triangulation): the rays from the middle of a round arena do not go round an opening off its middle
    areia(K, e, X) {
      const y = X.Y(e.y), d = e.d || 0.2; const V2 = p => new THREE.Vector2(p[0], p[1]);
      const cv = e.pts.map(p => V2(X.XZ(p[0], p[1]))); const hv = (e.buracos || []).map(b => { const r = X.rect(b); return [[r[0], r[1]], [r[2], r[1]], [r[2], r[3]], [r[0], r[3]]].map(V2); });
      const tris = THREE.ShapeUtils.triangulateShape(cv, hv); const all = cv.concat(...hv); const col = X.col(e.cor), under = dim(rgbOf(col), 0.55);
      K.as('soil', () => { for (const [a, b2, c] of tris) { const A = all[a], B = all[b2], C = all[c];
        K.tri([A.x, y, A.y], [B.x, y, B.y], [C.x, y, C.y], col, UP); K.tri([A.x, y - d, A.y], [B.x, y - d, B.y], [C.x, y - d, C.y], under, DOWN); } });
      K.as('wood', () => { for (const h of hv) { const mx = (h[0].x + h[2].x) / 2, mz = (h[0].y + h[2].y) / 2;
        for (let k = 0; k < 4; k++) { const a = h[k], b2 = h[(k + 1) % 4]; const ex = (a.x + b2.x) / 2 - mx, ez = (a.y + b2.y) / 2 - mz; const l = Math.hypot(ex, ez) || 1;
          K.quad([a.x, y - d, a.y], [b2.x, y - d, b2.y], [b2.x, y, b2.y], [a.x, y, a.y], [96, 72, 48], [-ex / l, 0, -ez / l]); } } });
    },
    mastros(K, e, X) {
      const C = X.XZ(e.c[0], e.c[1]); K.as('beam', () => { for (let k = 0; k < e.n; k++) { const a = (k + 0.5) / e.n * TAU; const x = C[0] + Math.cos(a) * e.r, z = C[1] + Math.sin(a) * e.r;
        K.log([x, X.Y(e.y0) - 0.3, z], [x, X.Y(e.y0 + e.h), z], 0.07, X.col(e.cor)); } });
    },
    colunata(K, e, X) {
      const y0 = X.Y(e.y0), y1 = X.Y(e.y1), h = y1 - y0; const c = X.col(e.cor[0]);
      K.as(X.mat(e, 'marble'), () => { for (const p of e.pts) { const q = X.XZ(p[0], p[1]);
        K.cyl(q[0], y0, q[1], e.r, h, c); // (the shaft)
        K.box(q[0], y0, q[1], e.r * 2.3, 0.12, e.r * 2.3, c); // (its base)
        K.box(q[0], y1 - 0.18, q[1], e.r * 2.8, 0.18, e.r * 2.8, c); // (its capital)
        if (e.papiro) K.cyl(q[0], y1 - e.papiro.h, q[1], e.papiro.r, e.papiro.h, X.col(e.papiro.cor)); } }); // (the papyrus of Egypt, wider)
    },
    // a roof: its two slopes from the eaves to the ridge, the ridge the way it runs, out over the walls by ov; the gables in
    // their own colour (the pediment, the end of a hall); a roof of shields, the shields in rows down both its slopes
    telhado(K, e, X) {
      if (e.quatro) return hipInto(K, e, X);
      const r = X.rect(e.r), y0 = X.Y(e.y0), y1 = X.Y(e.y1); const along = e.ao === 'u' ? X.across : X.front; const alongX = Math.abs(along[0]) > 0.5;
      const ov = e.ov || 0; const x0 = r[0] - ov, x1 = r[2] + ov, z0 = r[1] - ov, z1 = r[3] + ov; const c = e.cor;
      // (open under a lantern — furo, D-1245 —: its two slopes laid round the opening, so the sun's light goes in by it)
      if (e.furo) { const h = X.rect(e.furo), m = alongX ? (z0 + z1) / 2 : (x0 + x1) / 2, w = alongX ? z1 - m : x1 - m; const y = (x, z) => y1 - (y1 - y0) * Math.abs((alongX ? z : x) - m) / w; const n = w / Math.hypot(w, y1 - y0), k = (y1 - y0) / Math.hypot(w, y1 - y0);
        K.as(X.mat(e, stuff(K.b).tile), () => { for (const s of [-1, 1]) for (const q of cutRect(alongX ? [x0, s < 0 ? z0 : m, x1, s < 0 ? m : z1] : [s < 0 ? x0 : m, z0, s < 0 ? m : x1, z1], [h])) K.quad([q[0], y(q[0], q[1]), q[1]], [q[2], y(q[2], q[1]), q[1]], [q[2], y(q[2], q[3]), q[3]], [q[0], y(q[0], q[3]), q[3]], X.col(c[0]), alongX ? [0, n, s * k] : [s * k, n, 0]); });
      } else K.as(e.escudos ? 'slab' : X.mat(e, stuff(K.b).tile), () => K.gable((x0 + x1) / 2, y0, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, X.col(c[0]), !alongX));
      // (the gables: the triangles at the ridge's two ends, a hair out)
      const g2 = X.col(c[2] || c[0]); K.as(X.mat(e, 'marble'), () => {
        if (alongX) for (const [xx, s] of [[x0 - 0.01, -1], [x1 + 0.01, 1]]) K.tri([xx, y0, z0], [xx, y0, z1], [xx, y1, (z0 + z1) / 2], g2, [s, 0, 0]);
        else for (const [zz, s] of [[z0 - 0.01, -1], [z1 + 0.01, 1]]) K.tri([x0, y0, zz], [x1, y0, zz], [(x0 + x1) / 2, y1, zz], g2, [0, 0, s]); });
      if (e.escudos) { const sc = e.escudos; const span = alongX ? (z1 - z0) / 2 : (x1 - x0) / 2, len = alongX ? x1 - x0 : z1 - z0, rise = y1 - y0;
        const slope = Math.hypot(span, rise); const rr = Math.min(len / sc.n, slope / sc.linhas) * 0.46;
        K.as('iron', () => { for (const sg of [-1, 1]) for (let row = 0; row < sc.linhas; row++) for (let k = 0; k < sc.n; k++) {
          const f = (row + 0.5) / sc.linhas, a = -len / 2 + (k + 0.5) * len / sc.n; const off = span * (1 - f), y = y0 + rise * f;
          const nrm = alongX ? [0, span / slope, sg * rise / slope] : [sg * rise / slope, span / slope, 0];
          const ctr = alongX ? [(x0 + x1) / 2 + a, y, (z0 + z1) / 2 + sg * off] : [(x0 + x1) / 2 + sg * off, y, (z0 + z1) / 2 + a];
          formDisc(K, [ctr[0] + nrm[0] * 0.04, ctr[1] + nrm[1] * 0.04, ctr[2] + nrm[2] * 0.04], nrm, rr, sc.cor[(k + row) % 2], 10); } }); }
    },
    // (lados: only those faces — [a, b, out] in the form's frame, a band 4 cm out of each: a palace's wings, where they face out
    // or onto the court — riskSkip)
    faixa(K, e, X) { const r = X.rect(e.r); const y0 = X.Y(e.y0), y1 = X.Y(e.y1);
      if (e.lados) { K.as('stucco', () => { for (const [a, b2, n] of e.lados) { const A = X.XZ(a[0] + n[0] * 0.04, a[1] + n[1] * 0.04), B = X.XZ(b2[0] + n[0] * 0.04, b2[1] + n[1] * 0.04); const o = G.Forma.dirLot(X.side, n[0], n[1]);
        K.quad([A[0], y0, A[1]], [B[0], y0, B[1]], [B[0], y1, B[1]], [A[0], y1, A[1]], X.col(e.cor), [o[0], 0, o[1]]); } }); return; }
      K.as('stucco', () => formBox(K, r[0] - 0.02, r[1] - 0.02, r[2] + 0.02, r[3] + 0.02, y0, y1, X.col(e.cor))); },
    // a door or a dark opening on a face: on the form's front at v, or on the face of its pyramid; sealed or not, a dark
    // leaf a hair out of the face (the god's door is where it draws it)
    porta(K, e, X) {
      let A, B, Cc, D, out;
      if (e.na === 'piramide') { const p = X.F.els.find(q => q.k === 'piramide'); const vAt = y => p.c[1] + p.e * (1 - (y - p.y0) / (p.y1 - p.y0)); const nn = [X.front[0], (p.e / (p.y1 - p.y0)), X.front[1]];
        const l = Math.hypot(...nn); out = nn.map(q => q / l); const d = 0.03;
        A = X.pt(e.u - e.w / 2, vAt(e.y0) + d, e.y0); B = X.pt(e.u + e.w / 2, vAt(e.y0) + d, e.y0); Cc = X.pt(e.u + e.w / 2, vAt(e.y1) + d, e.y1); D = X.pt(e.u - e.w / 2, vAt(e.y1) + d, e.y1); }
      else { const v = e.v + PAINT; A = X.pt(e.u - e.w / 2, v, e.y0); B = X.pt(e.u + e.w / 2, v, e.y0); Cc = X.pt(e.u + e.w / 2, v, e.y1); D = X.pt(e.u - e.w / 2, v, e.y1); out = [X.front[0], 0, X.front[1]]; }
      K.as(e.luz ? 'linen' : 'door', () => K.quad(A, B, Cc, D, X.col(e.cor), out)); // (a door of light: the hall's fire through a cloth)
    },
    disco(K, e, X) {
      // (on the front, or — na 'direita' — on the right face at u: a shield on a rack)
      const right = e.na === 'direita'; const c = right ? X.pt(e.u + 0.03, e.v, e.y) : X.pt(e.u, e.v + 0.03, e.y); const out = right ? [X.across[0], 0, X.across[1]] : [X.front[0], 0, X.front[1]];
      K.as('slab', () => { formDisc(K, c, out, e.r, X.col(e.cor), 14);
        if (e.olho) formDisc(K, [c[0] + out[0] * 0.02, c[1], c[2] + out[2] * 0.02], out, e.r * 0.32, X.col(e.olho), 10); });
    },
    // a statue in gold: its figure's parts (Forma.figure) — the robe, the belt and the shoulders, the head, the spear upright
    // at its right hand and the round shield on its left arm; the throne and the nemes; the serpent's coils, its neck, its
    // head and its crest — the god's figure, in metres, turned to the lot
    estatua(K, e, X) {
      const fr = [X.front[0], 0, X.front[1]], ac = [X.across[0], 0, X.across[1]];
      const col = (c, f) => (f && f !== 1 ? dim(rgbOf(X.col(c)), f) : rgbOf(X.col(c)));
      K.as('slab', () => { for (const p of G.Forma.figure(e)) {
        if (p.k === 'caixa') K.para(X.pt(p.c[0], p.c[1], p.c[2]), [ac[0] * p.a, 0, ac[2] * p.a], [0, p.h, 0], [fr[0] * p.d, 0, fr[2] * p.d], col(p.cor, p.tom));
        else if (p.k === 'bola') { const o = X.pt(p.c[0], p.c[1], p.c[2]); K.sph(o[0], o[1], o[2], p.r, col(p.cor, p.tom), p.ry); }
        else if (p.k === 'haste') K.log(X.pt(p.a[0], p.a[1], p.a[2]), X.pt(p.b[0], p.b[1], p.b[2]), p.r, col(p.cor, p.tom));
        else if (p.k === 'escudo') formDisc(K, X.pt(p.c[0], p.c[1], p.c[2]), fr, p.r, col(p.cor, p.tom), 12);
        else if (p.k === 'espira') {
          // (the tube winding up: a round bar from point to point of its line, twelve to a turn, its turns by the tones)
          const N = p.voltas * 12, y0 = p.t0, y1 = p.h - p.t1; const at = j => { const f = j / N, a = Math.PI + f * p.voltas * TAU, R = p.R0 + (p.R1 - p.R0) * f;
            return X.pt(p.c[0] + Math.cos(a) * R, p.c[1] + Math.sin(a) * R, p.c[2] + y0 + (y1 - y0) * f); };
          for (let j = 0; j < N; j++) { const f = (j + 0.5) / N; K.log(at(j), at(j + 1), p.t0 + (p.t1 - p.t0) * f, col(p.cor, p.toms[Math.floor(f * p.voltas) % p.toms.length])); } }
      } });
    },
    // a dragon's head at a gable's end: the carved neck rising from the ridge and curling out a hand, the head at its end — the
    // god's thin line and its round, kept over the lot (the gable is at its edge)
    dragao(K, e, X) {
      const p = X.pt(e.p[0], e.p[1], e.p[2]); const ax = e.ao === 'v' ? X.front : X.across; const d = [ax[0] * e.dir, 0, ax[1] * e.dir]; const col = X.col(e.cor);
      const pts = [0, 0.33, 0.66, 1].map(f => [p[0] + d[0] * (f * f * 0.1 - 0.14), p[1] + Math.sin(f * Math.PI * 0.5) * 1.0, p[2] + d[2] * (f * f * 0.1 - 0.14)]);
      K.as('beam', () => { for (let k = 0; k < 3; k++) K.log(pts[k], pts[k + 1], 0.06 - k * 0.01, col); K.sph(pts[3][0] + d[0] * 0.02, pts[3][1], pts[3][2] + d[2] * 0.02, 0.12, col, 0.1); });
    },
    braseiro(K, e, X) {
      const p = X.pt(e.p[0], e.p[1], e.p[2]); K.as('iron', () => { K.cyl(p[0], p[1], p[2], 0.07, 0.55, '#4a3a2a'); K.sph(p[0], p[1] + 0.62, p[2], e.r, '#5a4030', e.r * 0.45); });
      K.as('soil', () => K.sph(p[0], p[1] + 0.72, p[2], e.r * 0.75, [226, 98, 40], e.r * 0.2)); // (the embers)
    },
    // a round shaft standing alone: sixteen faces from its foot to its top — lados of them where the form says: a milestone's
    // eight —, and its top; the frieze winding up it — a band standing out a finger, the shaft's stone a little darker — from
    // espiral.y0, a turn every espiral.passo
    coluna(K, e, X) {
      const C = X.XZ(e.c[0], e.c[1]), y0 = X.foot(e.y0), y1 = X.Y(e.y1), r = e.r, N = e.lados >= 3 ? Math.round(e.lados) : 16; const col = X.col(e.cor[0]);
      const p = (a, rr, y) => [C[0] + Math.cos(a) * rr, y, C[1] + Math.sin(a) * rr];
      K.as(X.mat(e, 'marble'), () => { for (let k = 0; k < N; k++) { const a0 = k / N * TAU, a1 = (k + 1) / N * TAU, am = (a0 + a1) / 2;
        K.quad(p(a0, r, y0), p(a1, r, y0), p(a1, r, y1), p(a0, r, y1), col, [Math.cos(am), 0, Math.sin(am)]); K.tri([C[0], y1, C[1]], p(a0, r, y1), p(a1, r, y1), col, UP); } });
      const sp = e.espiral; if (!sp) return;
      const ya = X.Y(sp.y0), yb = y1 - sp.w, rr = r + 0.03, hw = sp.w / 2; const fc = dim(rgbOf(col), 0.8); const n = Math.ceil((yb - ya) / sp.passo * N);
      K.as(X.mat(e, 'marble'), () => { for (let k = 0; k < n; k++) { const t0 = k / N, t1 = (k + 1) / N; const a0 = t0 * TAU, a1 = t1 * TAU, am = (a0 + a1) / 2;
        const ya0 = ya + t0 * sp.passo, ya1 = Math.min(yb, ya + t1 * sp.passo); if (ya0 >= yb) break;
        K.quad(p(a0, rr, ya0 - hw), p(a1, rr, ya1 - hw), p(a1, rr, ya1 + hw), p(a0, rr, ya0 + hw), fc, [Math.cos(am), 0, Math.sin(am)]); } });
    },
    // a standing stone: its four faces from its foot (half side e) to its top (e1), its top falling from its front corner on
    // the right toward the left and the back; the serpent carved down its front — a red band a hair out of the face, curling
    // from a fifth of its height to four fifths, as wide across the face as the face lets it
    pedra(K, e, X) {
      const y0 = X.foot(e.y0); const S = [[-1, 1], [1, 1], [1, -1], [-1, -1]]; // (the corners: front-left, front-right, back-right, back-left)
      const top = q => X.Y(e.y1 - (1 - q[0]) / 2 * e.cai[0] - (1 - q[1]) / 2 * e.cai[1]);
      const lo = S.map(q => { const a = X.XZ(e.c[0] + q[0] * e.e, e.c[1] + q[1] * e.e); return [a[0], y0, a[1]]; });
      const hi = S.map(q => { const a = X.XZ(e.c[0] + q[0] * e.e1, e.c[1] + q[1] * e.e1); return [a[0], top(q), a[1]]; });
      const outs = [[X.front[0], 0, X.front[1]], [X.across[0], 0, X.across[1]], [-X.front[0], 0, -X.front[1]], [-X.across[0], 0, -X.across[1]]];
      K.as('rock', () => { for (let k = 0; k < 4; k++) { const q = (k + 1) % 4; K.quad(lo[k], lo[q], hi[q], hi[k], X.col(k === 1 ? e.cor[1] : e.cor[0]), outs[k]); }
        K.quad(hi[0], hi[1], hi[2], hi[3], X.col(e.cor[0]), UP); });
      if (!e.cobra) return;
      // (the band in the face's own measure: s across it from -1 to 1, f up it from its foot to its top)
      const h = e.y1 - e.y0; const face = (s2, f) => { const half = e.e + (e.e1 - e.e) * f; return X.pt(e.c[0] + s2 * half, e.c[1] + half + 0.02, e.y0 + f * h); };
      const B = [[-0.55, 0.2], [0.75, 0.38], [-0.75, 0.62], [0.3, 0.8]]; const bz = t => [0, 1].map(i => (1 - t) ** 3 * B[0][i] + 3 * (1 - t) ** 2 * t * B[1][i] + 3 * (1 - t) * t * t * B[2][i] + t ** 3 * B[3][i]);
      const n = 14, hw = 0.07; const fc = X.col(e.cobra); const nn = [X.front[0], 0, X.front[1]];
      K.as('stucco', () => { for (let j = 0; j < n; j++) { const a = bz(j / n), b2 = bz((j + 1) / n); const A = face(a[0], a[1]), Bq = face(b2[0], b2[1]);
        const dx = Bq[0] - A[0], dy = Bq[1] - A[1], dz = Bq[2] - A[2]; const l = Math.hypot(dx, dy, dz) || 1;
        // (across the band: in the face, square to its run)
        const w = [(dy * nn[2] - dz * nn[1]) / l * hw, (dz * nn[0] - dx * nn[2]) / l * hw, (dx * nn[1] - dy * nn[0]) / l * hw];
        K.quad([A[0] - w[0], A[1] - w[1], A[2] - w[2]], [Bq[0] - w[0], Bq[1] - w[1], Bq[2] - w[2]], [Bq[0] + w[0], Bq[1] + w[1], Bq[2] + w[2]], [A[0] + w[0], A[1] + w[1], A[2] + w[2]], fc, nn); } });
    },
    // a stone wheel standing on its edge, facing the front: its rim, its two faces, and on the front one the painted rings
    // and the rays between them, each a hair out of it
    roda(K, e, X) {
      const N = 32; const fr = [X.front[0], 0, X.front[1]], ac = [X.across[0], 0, X.across[1]]; const C = X.pt(e.c[0], e.c[1], e.y); const t2 = e.t / 2;
      const P = (a, rr, d) => [C[0] + ac[0] * Math.cos(a) * rr + fr[0] * d, C[1] + Math.sin(a) * rr, C[2] + ac[2] * Math.cos(a) * rr + fr[2] * d];
      const rim = X.col(e.cor[0]), face = X.col(e.cor[1]); const back = [-fr[0], 0, -fr[2]];
      K.as(X.mat(e, 'stone'), () => { for (let k = 0; k < N; k++) { const a0 = k / N * TAU, a1 = (k + 1) / N * TAU, am = (a0 + a1) / 2;
        K.quad(P(a0, e.r, -t2), P(a1, e.r, -t2), P(a1, e.r, t2), P(a0, e.r, t2), rim, [ac[0] * Math.cos(am), Math.sin(am), ac[2] * Math.cos(am)]);
        K.tri(P(0, 0, t2), P(a0, e.r, t2), P(a1, e.r, t2), face, fr); K.tri(P(0, 0, -t2), P(a0, e.r, -t2), P(a1, e.r, -t2), rim, back); } });
      const hw = (e.larg || 0.09) * e.r / 2;
      K.as('stucco', () => {
        for (const [f, c] of e.aneis || []) { const r0 = f * e.r - hw, r1 = f * e.r + hw;
          for (let k = 0; k < N; k++) { const a0 = k / N * TAU, a1 = (k + 1) / N * TAU; K.quad(P(a0, r0, t2 + 0.01), P(a1, r0, t2 + 0.01), P(a1, r1, t2 + 0.01), P(a0, r1, t2 + 0.01), X.col(c), fr); } }
        const ry = e.raios; if (ry) for (let k = 0; k < ry.n; k++) { const a = k / ry.n * TAU; K.tri(P(a, ry.r0 * e.r, t2 + 0.012), P(a + ry.a, ry.r1 * e.r, t2 + 0.012), P(a - ry.a, ry.r1 * e.r, t2 + 0.012), X.col(ry.cor), fr); }
      });
    },
    // the flower beds: a handful of blooms in the god's colours round each point, on the floor
    flores(K, e, X) {
      const n = e.n || 6, bb = e.b || 0.13;
      e.pts.forEach((q, j) => { for (let k = 0; k < n; k++) { const o = X.pt(q[0] + Math.cos(k + j) * e.r, q[1] + Math.sin((k + j) * 1.7) * e.r * 0.6, e.y); const cc = X.col(e.cor[(k + j) % e.cor.length]);
        if (e.chato) K.sph(o[0], o[1] + 0.03, o[2], bb, cc, 0.03); else K.sph(o[0], o[1] + 0.1, o[2], bb, cc); } });
    },
    // still water in its basin: a sheet of the chunk's water (it shines as the water of a paddy does)
    lamina(K, e, X) {
      const r = X.rect(e.r), y = X.Y(e.y); const cw = rgbOf(X.col(e.cor));
      K.gq.quad([[K.x0 + r[0], K.y0 + y, K.z0 + r[1]], [K.x0 + r[0], K.y0 + y, K.z0 + r[3]], [K.x0 + r[2], K.y0 + y, K.z0 + r[3]], [K.x0 + r[2], K.y0 + y, K.z0 + r[1]]], [cw, cw, cw, cw], [0.6, 0.6, 0.6, 0.6], [2, 2, 2, 2]);
    },
    // a palm: its trunk bending a little as the god's does, thinner up, and its seven fronds from the top arching out and
    // down as far as the god's reach
    palmeira(K, e, X) {
      const p = X.pt(e.p[0], e.p[1], e.p[2]); const h = e.h, s = e.s; const ac = [X.across[0], 0, X.across[1]];
      const pts = [0, 0.33, 0.66, 1].map(f => [p[0] + ac[0] * Math.sin(f * 2.2) * 0.25 * f, p[1] + h * f, p[2] + ac[2] * Math.sin(f * 2.2) * 0.25 * f]);
      K.as('bark', () => { for (let k = 0; k < 3; k++) K.log(pts[k], pts[k + 1], 0.13 - k * 0.02, '#8a6a44'); });
      const T = pts[3]; for (let k = 0; k < 7; k++) { const a = k / 7 * TAU + 0.3; const d = [Math.cos(a), Math.sin(a)];
        const mid = [T[0] + d[0] * s * 0.55, T[1] + 0.25, T[2] + d[1] * s * 0.55], end = [T[0] + d[0] * s, T[1] - 0.45, T[2] + d[1] * s];
        K.log(T, mid, 0.08, '#4f9d45', 0.025); K.log(mid, end, 0.07, '#5aa84e', 0.02); }
    },
    // a row of windows on a face: the panes a hair out of it — the glass, lit at night —, or openings painted (tinta: the dark
    // of an arch, a patch of boards); grade: the bars before the pane
    janelas(K, e, X) {
      const spans = []; if (!e.n) spans.push([e.de, e.ate]); else { const w = (e.ate - e.de) / (e.n * 2 + 1); for (let k = 0; k < e.n; k++) spans.push([e.de + w * (1 + 2 * k), e.de + w * (2 + 2 * k)]); }
      const fr = e.na === 'frente' ? [0, 1] : e.na === 'fundo' ? [0, -1] : e.na === 'direita' ? [1, 0] : [-1, 0]; const o = G.Forma.dirLot(X.side, fr[0], fr[1]);
      const y0 = X.Y(e.y0), y1 = X.Y(e.y1); const ax = Math.abs(o[1]) > 0.5; // (a face looking along z runs along x)
      const onFace = (m, d) => (fr[1] ? X.XZ(m, e.em + fr[1] * d) : X.XZ(e.em + fr[0] * d, m));
      for (const [a, b2] of spans) { const len = b2 - a;
        if (e.tinta) { const A = onFace(a, 0.02), B = onFace(b2, 0.02); K.as('plaster', () => K.quad([A[0], y0, A[1]], [B[0], y0, B[1]], [B[0], y1, B[1]], [A[0], y1, A[1]], X.col(e.tinta), [o[0], 0, o[1]])); continue; }
        const c = onFace((a + b2) / 2, 0.03);
        X.gw.put(SH.box, R3.mat(K.x0 + c[0], K.y0 + y0, K.z0 + c[1], ax ? 0 : Math.PI / 2, len, y1 - y0, 0.04), '#2a3440');
        if (K.lit) K.lit.push([K.x0 + c[0] + o[0] * 0.05, K.y0 + (y0 + y1) / 2, K.z0 + c[1] + o[1] * 0.05, o[0], o[1]]);
        if (e.grade) K.as('iron', () => { for (let j = 1; j <= e.grade; j++) { const q = onFace(a + len * j / (e.grade + 1), 0.08); K.box(q[0], y0, q[1], 0.035, y1 - y0, 0.035, '#3a3a40'); } });
      }
    },
    // a plate on the front: a sign, a painted relief, an iron band — a hair out of the face
    placa(K, e, X) { const v = e.v + 0.03; K.as('slab', () => K.quad(X.pt(e.u - e.w / 2, v, e.y0), X.pt(e.u + e.w / 2, v, e.y0), X.pt(e.u + e.w / 2, v, e.y1), X.pt(e.u - e.w / 2, v, e.y1), X.col(e.cor), [X.front[0], 0, X.front[1]])); },
    // a flag: its pole, and the pennant at its top out to the right of one who faces the front, seen from both sides
    bandeira(K, e, X) {
      const a = X.pt(e.p[0], e.p[1], e.p[2] <= 0.001 ? X.foot(0) + X.lift : e.p[2] - (e.desce || 0)), b = X.pt(e.p[0], e.p[1], e.p[2] + e.h); K.as('beam', () => K.log(a, b, 0.05, '#5a3c22'));
      const ac = [X.across[0], 0, X.across[1]], fr = [X.front[0], 0, X.front[1]]; const t = [b[0], b[1] - 0.04, b[2]]; const w = 1.25, hh = 1.0;
      const A = t, B = [t[0] + ac[0] * w, t[1] - hh / 2, t[2] + ac[2] * w], C = [t[0], t[1] - hh, t[2]];
      K.as('linen', () => { K.tri(A, B, C, X.col(e.cor), fr); K.tri(A, C, B, X.col(e.cor), [-fr[0], 0, -fr[2]]); });
    },
    // a turned shape — a pot, a granary of clay, a jar, a cap of thatch —: its rings from its foot up (perfil [[r, dy], …],
    // metres over y0), sixteen faces round each band between two of them, turned out and up by the band's slope, darker toward
    // its foot; its top closed where its last ring is wide
    vaso(K, e, X) {
      const C = X.XZ(e.c[0], e.c[1]); const yb = e.y0 <= 0.001 ? X.foot(0) : X.Y(e.y0), ya = X.Y(e.y0), N = 16, pf = e.perfil;
      const hi = rgbOf(X.col(e.cor[0])), lo = e.cor[1] ? rgbOf(X.col(e.cor[1])) : dim(hi, 0.8);
      const R = pf.map(([r, dy], j) => { const y = j === 0 ? yb : ya + dy; const out = []; for (let i = 0; i < N; i++) { const a = i / N * TAU; out.push([C[0] + Math.cos(a) * Math.max(0.01, r), y, C[1] + Math.sin(a) * Math.max(0.01, r)]); } return out; });
      K.as(X.mat(e, 'mud'), () => {
        for (let j = 0; j + 1 < R.length; j++) { const up = (pf[j][0] - pf[j + 1][0]) / Math.max(0.01, pf[j + 1][1] - pf[j][1]); const cc = mixc(lo, hi, (j + 0.5) / (R.length - 1));
          for (let i = 0; i < N; i++) { const i2 = (i + 1) % N, am = (i + 0.5) / N * TAU; K.quad(R[j][i], R[j][i2], R[j + 1][i2], R[j + 1][i], cc, [Math.cos(am), up, Math.sin(am)]); } }
        const L = R.length - 1; if (pf[L][0] > 0.02) for (let i = 0; i < N; i++) K.tri([C[0], ya + pf[L][1], C[1]], R[L][i], R[L][(i + 1) % N], hi, UP);
      });
    },
    // a ball — ry: as high as that, a spindle (the court's cypresses, the plumes on a parapet) —, of its stuff; a green one, a tree's crown
    bola(K, e, X) { if (e.mat === 'turf' && e.r > 0.3) { copa(K, e, X); return; } const c = X.pt(e.c[0], e.c[1], e.c[2]); K.as(e.mat || 'slab', () => K.sph(c[0], c[1], c[2], e.r, X.col(e.cor), e.ry)); },
    // a round timber from end to end: a leg, a brace, a post
    tora(K, e, X) { K.as(e.mat || 'beam', () => K.log(X.pt(e.a[0], e.a[1], e.a[2]), X.pt(e.b[0], e.b[1], e.b[2]), e.r, X.col(e.cor))); },
    // a round basin of stone: its floor under the water, its rim — of so many dressed blocks round it (each its own tone, by the
    // house's id) under their coping, or a ring of flat faces —, the still water in it (A5's material: the sky in it)
    bacia(K, e, X) {
      const C = X.XZ(e.c[0], e.c[1]); const y0 = X.foot(e.y0), y1 = X.Y(e.y1); const col = rgbOf(X.col(e.cor)); const ri = e.r - e.t, yw = y1 - (e.nivel || 0.1); const n = e.blocos || 0;
      K.as(X.mat(e, 'stone'), () => {
        K.cyl(C[0], y0, C[1], ri + 0.02, Math.max(0.04, yw - 0.06 - y0), e.fundo ? rgbOf(X.col(e.fundo)) : dim(col, 0.8)); // (its floor, under the water)
        if (n) { const rm = e.r - e.t / 2, len = TAU * rm / n + 0.02;
          for (let k = 0; k < n; k++) { const a = (k + 0.5) / n * TAU; K.rbox(C[0] + Math.cos(a) * rm, y0, C[1] + Math.sin(a) * rm, len, y1 - 0.07 - y0, e.t, dim(col, 0.92 + K.hv(160 + k) * 0.14), -a - Math.PI / 2); } }
        else { const m = 20; const p = (r, a, y) => [C[0] + Math.cos(a) * r, y, C[1] + Math.sin(a) * r];
          for (let k = 0; k < m; k++) { const a0 = k / m * TAU, a1 = (k + 1) / m * TAU, am = (a0 + a1) / 2, o = [Math.cos(am), 0, Math.sin(am)];
            K.quad(p(e.r, a0, y0), p(e.r, a1, y0), p(e.r, a1, y1), p(e.r, a0, y1), col, o); // (its outside)
            K.quad(p(ri, a1, y0), p(ri, a0, y0), p(ri, a0, y1), p(ri, a1, y1), dim(col, 0.85), [-o[0], 0, -o[2]]); // (its inside)
            K.quad(p(ri, a0, y1), p(e.r, a0, y1), p(e.r, a1, y1), p(ri, a1, y1), dim(col, 1.05), UP); } } // (its top)
      });
      // (the coping of the blocks: a slab on each, a finger out of the rim both ways)
      if (n) K.as('slab', () => { const rm = e.r - e.t / 2, len = TAU * rm / n + 0.03; for (let k = 0; k < n; k++) { const a = (k + 0.5) / n * TAU; K.rbox(C[0] + Math.cos(a) * rm, y1 - 0.07, C[1] + Math.sin(a) * rm, len, 0.07, e.t + 0.02, dim(col, 1.04 + K.hv(180 + k) * 0.08), -a - Math.PI / 2); } });
      K.gq.disc(K.x0 + C[0], K.y0 + yw, K.z0 + C[1], ri, rgbOf(X.col(e.agua || '#4a9ac0')), 0.55, n ? 24 : 12);
    },
    // a hill of rock, a heap — the god's dome turned round (Forma.dome): rounds of flat faces up its curve, its stones out or in
    // by the building's id, darker at its foot (a mine of gold, ouro: K.b.v — only seen), the glints of ore in its face
    morro(K, e, X) {
      // (liso: a dome — the baths', the palace's —, smooth: its round true all the way up, finer)
      const C = X.XZ(e.c[0], e.c[1]); const y0 = X.foot(e.y0), yb = X.Y(e.y0), H = e.y1 - e.y0; const big = e.r > 1; const nu = e.liso ? 20 : big ? 18 : 10, nv = e.liso ? 6 : big ? 6 : 3;
      const cols = e.ouro && K.b.v === 1 ? e.ouro : e.cor; const hi = rgbOf(X.col(cols[0])), lo = rgbOf(X.col(cols[1]));
      const ring = []; for (let j = 0; j <= nv; j++) { const d = G.Forma.dome(j / nv); const row = [];
        for (let i = 0; i < nu; i++) { const a = i / nu * TAU; const jr = e.liso || j === 0 || j === nv ? 1 : 0.86 + K.hv(300 + i + j * 17) * 0.14; const r = Math.max(0.02, e.r * d[0] * jr); // (in, never out past its round: the lot)
          row.push([C[0] + Math.cos(a) * r, j === 0 ? y0 : yb + H * d[1], C[1] + Math.sin(a) * r]); }
        ring.push(row); }
      K.as(e.mat || 'rock', () => { for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const i2 = (i + 1) % nu; const am = (i + 0.5) / nu * TAU; const f = G.clamp((ring[j][i][1] + ring[j + 1][i][1]) / 2 - yb, 0, H) / H;
        K.quad(ring[j][i], ring[j][i2], ring[j + 1][i2], ring[j + 1][i], mixc(lo, hi, f), [Math.cos(am), 0.4, Math.sin(am)]); } });
      if (e.veios) K.as('slab', () => { const ore = K.b.v === 1 ? '#f2c14e' : '#a8522e'; for (let k = 0; k < e.veios; k++) { const j = 1 + Math.floor(K.hv(520 + k) * (nv - 2)), a = K.hv(540 + k) * TAU; const d = G.Forma.dome((j + 0.5) / nv);
        K.box(C[0] + Math.cos(a) * e.r * d[0] * 0.98, yb + H * d[1], C[1] + Math.sin(a) * e.r * d[0] * 0.98, 0.16, 0.08, 0.16, ore); } });
    },
    // a bench: its plank, on its two feet of stone a little in from its ends
    banco(K, e, X) {
      const r = X.rect(e.r), y = X.Y(e.y), y0 = X.foot(0); const along = r[2] - r[0] >= r[3] - r[1]; const len = along ? r[2] - r[0] : r[3] - r[1];
      const cx = (r[0] + r[2]) / 2, cz = (r[1] + r[3]) / 2; const wood = X.col(e.cor), stone = X.col(e.pes);
      K.as('plankH', () => formBox(K, r[0], r[1], r[2], r[3], y - 0.08, y, wood, wood));
      K.as('stone', () => { for (const sg of [-1, 1]) { const o = sg * (len / 2 - 0.2); const a = along ? [cx + o - 0.07, r[1] + 0.03, cx + o + 0.07, r[3] - 0.03] : [r[0] + 0.03, cz + o - 0.07, r[2] - 0.03, cz + o + 0.07]; formBox(K, a[0], a[1], a[2], a[3], y0, y - 0.08, stone, stone); } });
    },
    // a tub of staves: its round side, its hoops, its rim and the water in it
    tina(K, e, X) {
      const C = X.XZ(e.c[0], e.c[1]); const y0 = X.Y(e.y0), y1 = X.Y(e.y1), h = y1 - y0; const n = e.aros || 0;
      // (its staves, boards each turned its own way: twenty flat faces round it — a round tube's smooth sides, at the outline,
      // turn away from the eye by their normals while their faces still show)
      K.as('plankV', () => { const col = X.col(e.cor); for (let k = 0, m = 20; k < m; k++) { const a0 = k / m * TAU, a1 = (k + 1) / m * TAU, am = (a0 + a1) / 2; const p = (a, y) => [C[0] + Math.cos(a) * e.r, y, C[1] + Math.sin(a) * e.r];
        K.quad(p(a0, y0), p(a1, y0), p(a1, y1), p(a0, y1), col, [Math.cos(am), 0, Math.sin(am)]); } });
      // (the hoops, each with its top edge closed over the staves: an open tube shows its inside from over it)
      const ring = (y, ri, ro, col) => { for (let k = 0, m = 20; k < m; k++) { const a0 = k / m * TAU, a1 = (k + 1) / m * TAU; const p = (r, a) => [C[0] + Math.cos(a) * r, y, C[1] + Math.sin(a) * r]; K.quad(p(ri, a0), p(ro, a0), p(ro, a1), p(ri, a1), col, [0, 1, 0]); } };
      if (n) K.as('iron', () => { for (let k = 0; k < n; k++) { const yh = y0 + h * (k + 1) / (n + 1) - 0.04; K.cyl(C[0], yh, C[1], e.r + 0.02, 0.08, X.col(e.aro || '#3a3a40')); ring(yh + 0.08, e.r - 0.01, e.r + 0.02, X.col(e.aro || '#3a3a40')); } });
      if (e.borda) K.as('plankH', () => K.cyl(C[0], y1 - 0.06, C[1], e.r + 0.03, 0.12, X.col(e.borda)));
      // (its inside closed under the water, and the rim's top a ring round the water — the staves' inner faces never seen from
      // over it)
      K.as('plankH', () => { const dk = dim(rgbOf(X.col(e.cor)), 0.6), top = X.col(e.borda || e.cor), ri = e.r * 0.83, ro = e.r + 0.03, n = 20, yr = y1 + 0.06;
        formDisc(K, [C[0], y1 - 0.005, C[1]], [0, 1, 0], e.r + 0.02, dk, n); // (at the staves' top, out to the rim: none of their inside over it)
        for (let k = 0; k < n; k++) { const a0 = k / n * TAU, a1 = (k + 1) / n * TAU; const p = (r, a) => [C[0] + Math.cos(a) * r, yr, C[1] + Math.sin(a) * r];
          K.quad(p(ri, a0), p(ro, a0), p(ro, a1), p(ri, a1), top, [0, 1, 0]); } });
      if (e.agua) K.gq.disc(K.x0 + C[0], K.y0 + y1 + 0.03, K.z0 + C[1], e.r * 0.83, rgbOf(X.col(e.agua)), 0.6, 16);
    },
    // a sheet of four corners seen from both sides — a lean-to of boards (grosso: as thick as that, its edges), a curtain
    pano(K, e, X) {
      const P = e.p.map(q => X.pt(q[0], q[1], q[2])); const col = X.col(e.cor); const g = e.grosso || 0;
      const u1 = [P[1][0] - P[0][0], P[1][1] - P[0][1], P[1][2] - P[0][2]], u2 = [P[3][0] - P[0][0], P[3][1] - P[0][1], P[3][2] - P[0][2]];
      let n = [u1[1] * u2[2] - u1[2] * u2[1], u1[2] * u2[0] - u1[0] * u2[2], u1[0] * u2[1] - u1[1] * u2[0]]; const l = Math.hypot(n[0], n[1], n[2]) || 1; n = n.map(q => q / l);
      K.as(e.mat || 'plaster', () => {
        if (!g) { K.quad(P[0], P[1], P[2], P[3], col, n); K.quad(P[0], P[1], P[2], P[3], col, n.map(q => -q)); return; }
        const up = n[1] < 0 ? n.map(q => -q) : n; const Q = P.map(p => [p[0] + up[0] * g, p[1] + up[1] * g, p[2] + up[2] * g]);
        K.quad(Q[0], Q[1], Q[2], Q[3], col, up); K.quad(P[0], P[1], P[2], P[3], dim(rgbOf(col), 0.7), up.map(q => -q));
        const mx = (P[0][0] + P[2][0]) / 2, mz = (P[0][2] + P[2][2]) / 2;
        for (let k = 0; k < 4; k++) { const j = (k + 1) % 4; K.quad(P[k], P[j], Q[j], Q[k], dim(rgbOf(col), 0.85), [(P[k][0] + P[j][0]) / 2 - mx, 0, (P[k][2] + P[j][2]) / 2 - mz]); } });
    },
    // a sign on its arm out of a corner: the arm out of the right face, the board hanging from it facing the front, its coin
    letreiro(K, e, X) {
      const a = X.pt(e.p[0], e.p[1], e.p[2]); const ac = [X.across[0], 0, X.across[1]], fr = [X.front[0], 0, X.front[1]];
      // (the arm of 0.6 m and the board of 0.45 under it — the god's 4 px and 3.4 —, kept to the lot from its corner: Build3D.check)
      K.as('beam', () => K.log(a, [a[0] + ac[0] * 0.6, a[1], a[2] + ac[2] * 0.6], 0.04, '#4a3422'));
      const m = [a[0] + ac[0] * 0.36, a[1] - 0.1, a[2] + ac[2] * 0.36];
      K.as('plankV', () => K.para([m[0], m[1] - 0.5, m[2]], [ac[0] * 0.45, 0, ac[2] * 0.45], [0, 0.5, 0], [fr[0] * 0.05, 0, fr[2] * 0.05], X.col(e.cor)));
      if (e.moeda) K.as('slab', () => formDisc(K, [m[0] + fr[0] * 0.035, m[1] - 0.25, m[2] + fr[2] * 0.035], fr, 0.13, X.col(e.moeda), 10));
    },
    // a ring of stone standing, facing along the front (dir ±1): twelve lengths of its round — the ball court's
    aro(K, e, X) {
      const C = X.pt(e.c[0], e.c[1], e.c[2]); const ac = [X.across[0], 0, X.across[1]]; const R = e.r;
      const P = a => [C[0] + ac[0] * Math.cos(a) * R, C[1] + Math.sin(a) * R, C[2] + ac[2] * Math.cos(a) * R];
      K.as('stone', () => { for (let k = 0; k < 12; k++) K.log(P(k / 12 * TAU), P((k + 1) / 12 * TAU), e.t, X.col(e.cor)); });
    },
  };
  // a hip roof (the god's hip): its four slopes from the eaves to the ridge along its longer way, and the eaves' underside
  function hipInto(K, e, X) {
    const c = X.col(e.cor[0]); const ov = e.ov || 0;
    K.as(X.mat(e, stuff(K.b).tile), () => {
      for (const f of G.Forma.hip(e.r, e.y0, e.y1, ov)) { const P = f.p.map(q => X.pt(q[0], q[1], q[2])); const o = G.Forma.dirLot(X.side, f.n[0], f.n[1]); const out = [o[0], f.n[2], o[1]];
        if (P.length === 4) K.quad(P[0], P[1], P[2], P[3], c, out); else K.tri(P[0], P[1], P[2], c, out); }
      const r = X.rect([e.r[0] - ov, e.r[1] - ov, e.r[2] + ov, e.r[3] + ov]); const y = X.Y(e.y0);
      K.quad([r[0], y, r[1]], [r[2], y, r[1]], [r[2], y, r[3]], [r[0], y, r[3]], dim(rgbOf(c), 0.7), [0, -1, 0]); });
  }
  // a building's form, built: every element in order (the god's own, back to front) — but those skip leaves out, or gives
  // another for (an element) —, the generic plinth not under it (onPlan: a shell's form, on the plinth's top — formCtx)
  // (a big form's own geometry — a monument of 24 m and more: the palace, the Colosseum —, kept by what draws it: the building,
  // its form, the side it is turned to, its people and their colours, its state, its ground, the fine detail — and laid into the
  // chunk again as it was, when the chunk is drawn again for what changed about it: a house hurt, a crop grown, the monument's own
  // plan made took 20 to 60 ms of a frame each time (T-435). Only seen: nothing of the world written, no chance taken; a new
  // world, a loaded one, starts with none)
  const FKEEP = new Map(), FKEEP_MAX = 8; let fkMade = 0;
  G.worldHooks.push(() => { FKEEP.clear(); fkMade = 0; });
  B3.formKept = () => ({ n: FKEEP.size, made: fkMade }); B3.formKeep = true; // (for the proofs: how many kept, how many drawn; false: none kept)
  const packG = g => ({ p: Float32Array.from(g.p), n: Float32Array.from(g.n), c: Float32Array.from(g.c), q: g.q ? Float32Array.from(g.q) : null, k: g.k ? Float32Array.from(g.k) : null, uv: g.uv ? Float32Array.from(g.uv) : null });
  // (laid at the end of a builder's arrays: the patterns and the sway as the Geo keeps them — none till one is laid, then every
  // point before it plain)
  function unpackG(g, m) {
    const nv0 = g.p.length / 3, nv = m.p.length / 3; if (!nv) return;
    for (let i = 0; i < m.p.length; i++) { g.p.push(m.p[i]); g.n.push(m.n[i]); g.c.push(m.c[i]); }
    for (const a of ['q', 'k']) { if (!m[a] && !g[a]) continue; if (!g[a]) g[a] = new Array(nv0).fill(0); const A = g[a]; if (m[a]) for (let i = 0; i < nv; i++) A.push(m[a][i]); else for (let i = 0; i < nv; i++) A.push(0); }
  }
  // a tree of a building — a court's, a precinct's: the cypress, the olive —: the dark heart of its crown, solid (its shadow), and over it the
  // sprays, blades that sway, lit round the crown: a cypress's lie up along the flame, their tips out; an olive's all ways, its underside
  // the silver one. By the building's id: no two alike (L-2498: it was a smooth ball, a cone of wax near the eye)
  function copa(K, e, X) {
    const c = X.pt(e.c[0], e.c[1], e.c[2]), r = e.r, ry = e.ry || r, alta = ry > r * 2; const gp = K.gp, base = rgbOf(X.col(e.cor)); const hv = k => K.hv(700 + k + Math.round((e.c[0] * 7 + e.c[1] * 13) * 10) % 997);
    const o = [K.x0 + c[0], K.y0 + c[1], K.z0 + c[2]]; const raio = v => r * 1.06 * Math.pow(Math.sin(Math.PI * Math.min(1, 0.10 + 0.90 * Math.pow(v, 0.78))), 0.72); // (the flame's outline, v from its foot to its tip)
    const folha = (p, q, w, a, n, ca, cb, sw) => { const dx = Math.cos(a) * w / 2, dz = Math.sin(a) * w / 2, A = R3.lin(ca), B = R3.lin(cb); gp.p.push(p[0] - dx, p[1], p[2] - dz, p[0] + dx, p[1], p[2] + dz, q[0], q[1], q[2]); for (let k = 0; k < 3; k++) gp.n.push(n[0], n[1], n[2]); gp.c.push(...A, ...A, ...B); gp._k([sw * 0.2, sw * 0.2, sw], 3); };
    const nor = (x, y, z) => { const l = Math.hypot(x, y, z) || 1; return [x / l, y / l, z / l]; };
    if (alta) {
      const y0 = o[1] - ry, H = ry * 2; const N = 8, R = 11; const at = (v, a, k) => { const q = raio(v) * k; return [c[0] + Math.sin(a) * q, c[1] - ry + v * H, c[2] + Math.cos(a) * q]; };
      K.as('turf', () => { for (let j = 0; j < N; j++) for (let i = 0; i < R; i++) { const v0 = 0.05 + j / N * 0.90, v1 = 0.05 + (j + 1) / N * 0.90, a0 = i / R * TAU, a1 = (i + 1) / R * TAU, am = (a0 + a1) / 2; const cor = dim(base, 0.62 + 0.10 * hv(i + j * 13)); K.quad(at(v0, a0, 0.84), at(v0, a1, 0.84), at(v1, a1, 0.84), at(v1, a0, 0.84), cor, [Math.sin(am), 0.1, Math.cos(am)]); } });
      const M = K.fine ? 24 : 16, V = K.fine ? 15 : 10; let k = 0;
      for (let j = 0; j < M; j++) for (let i = 0; i < V; i++) { const v = (j + 0.2 + 0.6 * hv(k)) / (M + 0.6), a = (i + (j % 2) * 0.5 + 0.35 * (hv(k + 1) - 0.5)) / V * TAU, L = (0.34 + 0.26 * hv(k + 2)) * Math.min(1, H / 5) * (K.fine ? 1 : 1.35); k += 3; if (v > 0.985) continue;
        const v1 = Math.min(1.03, v + L / H), q0 = raio(v) * 0.80, q1 = raio(Math.min(1, v1)) * 1.0 + 0.035 + 0.05 * hv(k); const s = Math.sin(a), z = Math.cos(a), t = 0.10 * (hv(k + 4) - 0.5); const tom = 0.86 + 0.34 * hv(k + 5);
        folha([o[0] + s * q0, y0 + v * H, o[2] + z * q0], [o[0] + Math.sin(a + t) * q1, y0 + v1 * H, o[2] + Math.cos(a + t) * q1], (0.20 + 0.10 * hv(k + 6)) * Math.min(1, 0.45 + raio(v) / r) * (K.fine ? 1 : 1.5), a + Math.PI / 2 * 0 + (hv(k + 7) - 0.5) * 0.7, nor(s, 0.42, z), dim(base, 0.60 * tom), mixc(dim(base, 1.25 * tom), [132, 158, 84], 0.16 + 0.22 * hv(k + 8)), 0.10 + 0.32 * v); }
    } else {
      K.as('turf', () => K.sph(c[0], c[1], c[2], r * 0.80, dim(base, 0.66), ry * 0.80));
      const n = Math.round((K.fine ? 330 : 170) * Math.min(1.6, r * ry)); for (let i = 0; i < n; i++) { const y = 1 - 2 * (i + 0.5) / n, q = Math.sqrt(Math.max(0, 1 - y * y)), a = i * 2.39996 + hv(i * 5) * 0.6, d = [Math.sin(a) * q, y, Math.cos(a) * q], tom = 0.84 + 0.36 * hv(i * 5 + 1), L = 0.20 + 0.16 * hv(i * 5 + 2); const p = [o[0] + d[0] * r * 0.76, o[1] + d[1] * ry * 0.76, o[2] + d[2] * r * 0.76];
        folha(p, [p[0] + d[0] * (r * 0.24 + L) + (hv(i * 5 + 3) - 0.5) * 0.2, p[1] + d[1] * (ry * 0.24) + L * (0.35 + 0.5 * hv(i * 5 + 4)), p[2] + d[2] * (r * 0.24 + L)], 0.16 + 0.10 * hv(i * 5 + 3), a + (hv(i * 5 + 4) - 0.5) * 1.2, nor(d[0], d[1] + 0.25, d[2]), dim(base, 0.62 * tom), mixc(dim(base, 1.22 * tom), [164, 176, 138], 0.20 + 0.20 * hv(i * 5 + 2)), 0.28); }
    }
  }
  function formInto(g, gw, K, F, side, skip, onPlan) {
    // (kept only where what is left out is known by its form — none, or a palace's — and laid into the kit's own builders)
    const keep = B3.formKeep && F.L >= 24 && K.g === g && (!skip || skip === riskSkips.get(F) || !!skip.chave); // (chave: what a noble front takes over it — Fachada3D)
    if (keep) {
      const b = K.b; const set = G.S.settlements.get(b.set);
      const key = [b.id, F.type, F.style, F.L, side, onPlan ? 1 : 0, skip ? 'r' + (skip.chave || '') : '-', K.fine ? 1 : 0, (R3.Q && R3.Q() ? R3.Q().lod + '/' + R3.Q().detail : ''), K.prog >= 1 ? 1 : 0, Math.floor(K.hurt * 20), b.v || 0, (set && set.fac) || 0, G.S.typeVer || 0, K.lo.toFixed(2), K.hi.toFixed(2), K.y0.toFixed(2)].join('|');
      let m = FKEEP.get(b.id);
      if (!m || m.key !== key || m.F !== F) {
        const g1 = R3.Geo(), gw1 = R3.Geo(), gp1 = R3.Geo(), gq1 = R3.WGeo(); const K1 = kit(g1, b, gp1, gq1, K.fine); K1.lit = []; // (its lit windows kept always: laid where the chunk asks for them)
        const top = formIn(g1, gw1, K1, F, side, skip, onPlan);
        // (a form that lays water too — the pools —: drawn straight into the chunk, every time; its plants — the precinct's trees — kept with it)
        if (!gq1.empty || gp1.uv) { FKEEP.delete(b.id); return formIn(g, gw, K, F, side, skip, onPlan); }
        m = { key, F, g: packG(g1), gw: packG(gw1), gp: gp1.empty ? null : packG(gp1), lit: K1.lit, body: K1.body, top }; fkMade++;
      }
      FKEEP.delete(b.id); FKEEP.set(b.id, m); if (FKEEP.size > FKEEP_MAX) FKEEP.delete(FKEEP.keys().next().value); // (the one drawn longest ago let go)
      unpackG(g, m.g); unpackG(gw, m.gw); if (m.gp) unpackG(K.gp, m.gp); if (K.lit) for (const q of m.lit) K.lit.push(q); K.body = m.body; K.footed = true;
      return m.top;
    }
    return formIn(g, gw, K, F, side, skip, onPlan);
  }
  function formIn(g, gw, K, F, side, skip, onPlan) {
    const X = formCtx(K, F, side, onPlan); X.gw = gw; K.footed = true;
    for (const e0 of F.els) { const s = skip ? skip(e0) : false; if (s === true) continue; const e = s || e0; const f = FORMK[e.k]; if (f) f(K, e, X); }
    // (the body's box — what the form covers from above —, for what reads it: Props3D, the door's side)
    const R = [1e9, 1e9, -1e9, -1e9]; for (const f of G.Forma.foot(F)) { const r = f.k === 'circ' ? [f.c[0] - f.r, f.c[1] - f.r, f.c[0] + f.r, f.c[1] + f.r] : f.r; R[0] = Math.min(R[0], r[0]); R[1] = Math.min(R[1], r[1]); R[2] = Math.max(R[2], r[2]); R[3] = Math.max(R[3], r[3]); }
    const rr = X.rect(R[0] < R[2] ? R : [0, 0, F.L, F.L]); const od = SIDEO[side] || [0, 1];
    K.body = { x: (rr[0] + rr[2]) / 2, z: (rr[1] + rr[3]) / 2, sx: rr[2] - rr[0], sz: rr[3] - rr[1], door: F.door ? { side, o: od, a: 0, w: F.door.w } : null, form: true };
    return X.Y(F.top);
  }
  B3.formInto = formInto; // (for the proofs)
  // (the far figure of a form: its masses alone — a block, a battered rock, a pyramid, a drum, a roof — on the lot, in world
  // metres; g the far chunk's builder)
  function massInto(g, b, F, side) {
    const L = TL(), P = palOf(b); const pl = G.Space.plinth(b); const hi = bodyForm(b) || riskForm(b) ? pl.y0 : pl.hi, lo = pl.lo; const X0 = b.x * L, Z0 = b.y * L; // (a shell's form on the plinth's top: formCtx)
    // (a colour's name: the palette's own whole name first — 'trim2', 'acc2', L-564 —, then a list's place or its first)
    const col = s => { if (typeof s !== 'string') return P.wl || '#efe2c4'; if (s[0] === '#') return s; if (typeof P[s] === 'string') return P[s]; const m = s.match(/^([a-z]+)(\d)?$/); const v = m ? P[m[1]] : null; return (m && m[2] !== undefined && Array.isArray(v) ? v[+m[2]] : Array.isArray(v) ? v[0] : v) || '#8a8478'; };
    const W = (u, v, y) => { const q = G.Forma.toLot(side, F.L, u, v); return [X0 + q[0], hi + y, Z0 + q[1]]; };
    // (a face turned out: its corners in the order that shows it from out — the far material shows one side)
    const tri = (a, b2, c, cc, out) => { const n = [(b2[1] - a[1]) * (c[2] - a[2]) - (b2[2] - a[2]) * (c[1] - a[1]), (b2[2] - a[2]) * (c[0] - a[0]) - (b2[0] - a[0]) * (c[2] - a[2]), (b2[0] - a[0]) * (c[1] - a[1]) - (b2[1] - a[1]) * (c[0] - a[0])];
      if (n[0] * out[0] + n[1] * out[1] + n[2] * out[2] < 0) g.tri(a, c, b2, cc); else g.tri(a, b2, c, cc); };
    const quad = (a, b2, c, d, cc, out) => { tri(a, b2, c, cc, out); tri(a, c, d, cc, out); };
    const mid = (a, b2) => { const c = [(a[0] + b2[0]) / 2, 0, (a[2] + b2[2]) / 2]; return c; };
    // (a big form from afar — a lot of 24 m and more —: its masses only; its small pieces — the parapets, the treads, the posts, the
    // masts — are under a pixel there, and the Colosseum has some 180 of them. The classic forms keep theirs: the god's figures)
    const big = F.L >= 24; const small = m => (m.k === 'box' && (Math.min(m.r[2] - m.r[0], m.r[3] - m.r[1]) < 0.5 || (m.r[2] - m.r[0]) * (m.r[3] - m.r[1]) * (m.y1 - m.y0) < 3)) || (m.k === 'tronco' && Math.max(m.r0, m.r1) < 0.25);
    for (const m of G.Forma.mass(F)) {
      if (m.fino || (big && small(m))) continue; // (fino: a palisade's stakes and their points, at any size — its planks are the fence from afar, L-800)
      const y0 = m.y0 <= 0.001 ? lo - hi - 0.2 : m.y0; g.pat = PAT[m.k === 'piramide' ? 'sandstone' : m.k === 'telhado' ? 'tile' : 'stone']; const cc = col(m.cor);
      if (m.k === 'box' || m.k === 'talude') { const a = m.r, t2 = m.r1 || m.r; const lo4 = [[a[0], a[3]], [a[2], a[3]], [a[2], a[1]], [a[0], a[1]]], hi4 = [[t2[0], t2[3]], [t2[2], t2[3]], [t2[2], t2[1]], [t2[0], t2[1]]];
        const C = W((a[0] + a[2]) / 2, (a[1] + a[3]) / 2, 0);
        for (let k = 0; k < 4; k++) { const q = (k + 1) % 4; const A = W(lo4[k][0], lo4[k][1], y0), B = W(lo4[q][0], lo4[q][1], y0); const md = mid(A, B);
          quad(A, B, W(hi4[q][0], hi4[q][1], m.y1), W(hi4[k][0], hi4[k][1], m.y1), cc, [md[0] - C[0], 0, md[2] - C[2]]); }
        quad(W(t2[0], t2[3], m.y1), W(t2[2], t2[3], m.y1), W(t2[2], t2[1], m.y1), W(t2[0], t2[1], m.y1), cc, UP); }
      else if (m.k === 'piramide') { const Q = [[-1, 1], [1, 1], [1, -1], [-1, -1]]; const C = W(m.c[0], m.c[1], 0);
        for (let k = 0; k < 4; k++) { const q = (k + 1) % 4; const A = W(m.c[0] + Q[k][0] * m.e, m.c[1] + Q[k][1] * m.e, y0), B = W(m.c[0] + Q[q][0] * m.e, m.c[1] + Q[q][1] * m.e, y0); const md = mid(A, B);
          tri(A, B, W(m.c[0], m.c[1], m.y1), cc, [md[0] - C[0], 0.5, md[2] - C[2]]); } }
      // (a part of the round as finely as the whole — a side every 15° —; of a big form's, a narrow wedge of rows in as few as
      // that gives: four sides to each of the hundred wedges of a great theatre made its far figure 3,276 triangles, over the
      // ceiling of two thousand — L-802)
      else if (m.k === 'anel') { const A0 = m.a0 !== undefined ? m.a0 : 0, A1 = m.a1 !== undefined ? m.a1 : TAU; const S = Math.max(big ? 1 : 4, Math.round(24 * (A1 - A0) / TAU)); const yi = m.yi !== undefined ? m.yi : m.y1; const p = (r, a, y) => W(m.c[0] + Math.cos(a) * r, m.c[1] + Math.sin(a) * r, y);
        for (let k = 0; k < S; k++) { const a0 = A0 + (A1 - A0) * k / S, a1 = A0 + (A1 - A0) * (k + 1) / S, am = (a0 + a1) / 2;
          const o = G.Forma.dirLot(side, Math.cos(am), Math.sin(am)); const out = [o[0], 0, o[1]], inn = [-o[0], 0, -o[1]];
          // (its top the slope of its rows where the mass has one — yi at its inner edge, L-803 —, flat else: a drum's walk)
          quad(p(m.r, a0, y0), p(m.r, a1, y0), p(m.r, a1, m.y1), p(m.r, a0, m.y1), cc, out); quad(p(m.r - m.t, a0, yi), p(m.r, a0, m.y1), p(m.r, a1, m.y1), p(m.r - m.t, a1, yi), cc, UP);
          quad(p(m.r - m.t, a1, y0), p(m.r - m.t, a0, y0), p(m.r - m.t, a0, yi), p(m.r - m.t, a1, yi), dim(rgbOf(cc), 0.8), inn); }
        // (a part of the round: its two ends)
        if (A1 - A0 < TAU - 1e-6) for (const [a, sg] of [[A0, -1], [A1, 1]]) { const t = G.Forma.dirLot(side, -Math.sin(a), Math.cos(a)); quad(p(m.r - m.t, a, y0), p(m.r, a, y0), p(m.r, a, m.y1), p(m.r - m.t, a, yi), cc, [t[0] * sg, 0, t[1] * sg]); } }
      else if (m.k === 'telhado' && m.quatro) for (const f of G.Forma.hip(m.r, m.y0, m.y1, m.ov || 0)) { const P = f.p.map(q => W(q[0], q[1], q[2])); const o = G.Forma.dirLot(side, f.n[0], f.n[1]); const out = [o[0], f.n[2], o[1]];
        if (P.length === 4) quad(P[0], P[1], P[2], P[3], cc, out); else tri(P[0], P[1], P[2], cc, out); }
      else if (m.k === 'telhado') { const ov = m.ov || 0; const a = W(m.r[0] - ov, m.r[1] - ov, 0), b2 = W(m.r[2] + ov, m.r[3] + ov, 0); const x0 = Math.min(a[0], b2[0]), x1 = Math.max(a[0], b2[0]), z0 = Math.min(a[2], b2[2]), z1 = Math.max(a[2], b2[2]);
        const along = m.ao === 'u' ? G.Forma.dirLot(side, 1, 0) : G.Forma.dirLot(side, 0, 1); const ax = Math.abs(along[0]) > 0.5;
        g.put(SH.gable, R3.mat((x0 + x1) / 2, hi + m.y0, (z0 + z1) / 2, ax ? 0 : Math.PI / 2, ax ? x1 - x0 : z1 - z0, m.y1 - m.y0, ax ? z1 - z0 : x1 - x0), col(m.cor)); }
      else if (m.k === 'tronco') for (const f of G.Forma.faces(m)) { const o = G.Forma.dirLot(side, f.n[0], f.n[1]); tri(W(...f.p[0]), W(...f.p[1]), W(...f.p[2]), cc, [o[0], f.n[2], o[1]]); }
      // (a sheet — boards, a roof of one slope, a curtain —: both its faces)
      else if (m.k === 'pano') { const P = m.p.map(q => W(q[0], q[1], q[2])); for (let k = 1; k + 1 < P.length; k++) { g.tri(P[0], P[k], P[k + 1], cc); g.tri(P[0], P[k + 1], P[k], cc); } }
    }
    // (the water of a form — a lake, a pool, a tank, a trough —: the near picture lays its sheet on the water's own layer, which
    // the far picture has not, and from afar the sacred garden's lake showed the floor under it, brown ground with no water: its
    // sheet here, flat in its colour)
    g.pat = 0; for (const e of F.els) if (e.k === 'lamina') { const r = e.r; quad(W(r[0], r[3], e.y), W(r[2], r[3], e.y), W(r[2], r[1], e.y), W(r[0], r[1], e.y), col(e.cor), UP); }
  }
  // ------------------------------ the types ------------------------------
  const KIT = {
    hut(g, gw, K) {
      if (styleOf(K.b) === 'nordico') return longhouse(g, gw, K, 0.6);
      const r = K.w * 0.36;
      if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, r * 2, r * 2, 2.4); return; }
      roundHut(g, gw, K, r);
    },
    house(g, gw, K) { if (styleOf(K.b) === 'nordico') return longhouse(g, gw, K, 1); const st = styleOf(K.b); house(g, gw, K, { chimney: st === 'classico' || st === 'romano' || K.b.v === 1 }); },
    sobrado(g, gw, K) { if (styleOf(K.b) === 'nordico') return longhouse(g, gw, K, 2); house(g, gw, K, { floors: 2, h: 2.7, roof: K.P.kind === 'flat' ? 'flat' : K.P.kind === 'hip' ? 'hip' : undefined, inset: 0.25, chimney: styleOf(K.b) === 'classico' }); },
    insula(g, gw, K) { if (styleOf(K.b) === 'nordico') return longhouse(g, gw, K, 3); house(g, gw, K, { floors: styleOf(K.b) === 'romano' ? 4 : 3, h: 2.8, roof: K.P.kind === 'flat' || styleOf(K.b) === 'romano' ? 'flat' : undefined, inset: 0.15 }); },
    quarteirao(g, gw, K) { house(g, gw, K, { floors: 4, h: 2.9, roof: K.P.kind === 'flat' ? 'flat' : 'hip', inset: 0.3 }); },
    barraco(g, gw, K) {
      const sx = K.w * 0.7, sz = K.d * 0.6;
      K.wallCol = ['#8a7a5a', '#7a6a4a', '#9a8a6a'][K.b.v || 0]; K.wallPat = 'plankV'; K.as('plankV', () => K.box(K.w / 2, 0, K.d / 2, sx, 2.1, sz, K.wallCol));
      g.put(SH.box, R3.mat(K.x0 + K.w / 2, K.y0 + 2.1, K.z0 + K.d / 2, 0, sx + 0.4, 0.12, sz + 0.5, 0.18), '#6a6a6a');
      openings(g, gw, K, K.w / 2, K.d / 2, sx, sz, 0, 2.1, 1);
    },
    storehouse(g, gw, K) { house(g, gw, K, { h: 3.8, inset: 0.4, yard: 1.3 }); }, // (its people's stock, heaped in the yard: Props3D.piles)
    armazem(g, gw, K) { KIT.storehouse(g, gw, K); },
    // (the granary of the Egyptians and of the Aztecs from its form — the domes, the pots: phase E —; the others' a hall)
    celeiro(g, gw, K) {
      if (!G.Forma.has('celeiro', styleOf(K.b))) { house(g, gw, K, { h: 4, inset: 0.4, wall: '#9a4a32', pat: 'plankV', yard: 1.1 }); return; }
      if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, K.w - 1, K.d - 1, 7); return; }
      formInto(g, gw, K, G.Forma.of('celeiro', styleOf(K.b), K.b.w), doorSide(K.b));
    },
    workshop(g, gw, K) { smithy(g, gw, K, { h: 3.2, chimney: true, kind: 'wood' }); },
    forja(g, gw, K) { smithy(g, gw, K, { h: 3.3, wall: K.P.base ? K.P.base[2] : '#a09a8e', pat: 'stone', kind: 'forge' }); },
    olaria(g, gw, K) {
      house(g, gw, K, { h: 3, yard: 1.4 });
      // (the kiln: a dome of clay in the yard, on the ground, away from the door; its smoke)
      if (K.prog >= 1 && K.body) { const B = K.body; const d = B.door; const o = d ? d.o : [0, 1]; const ax = o[1] !== 0; const a = (d && d.a > 0 ? -1 : 1) * ((ax ? B.sx : B.sz) / 2 - 0.9);
        const px = ax ? B.x + a : B.x + o[0] * (B.sx / 2 + 0.75), pz = ax ? B.z + o[1] * (B.sz / 2 + 0.75) : B.z + a; const gy = K.footed ? Math.min(0, K.gy(px, pz)) - 0.05 : 0;
        K.as('mud', () => { K.sph(px, gy, pz, 0.62, '#b86a44', 0.66); K.box(px + o[0] * 0.5, gy, pz + o[1] * 0.5, ax ? 0.34 : 0.3, 0.32, ax ? 0.3 : 0.34, '#2a1a12'); });
        B3.chim.set(K.b.id, [K.x0 + px, K.y0 + gy + 0.7, K.z0 + pz]); B.kiln = { side: d ? d.side : 'S', at: ax ? px : pz }; } },
    tecelagem(g, gw, K) { house(g, gw, K, { h: 3.2 }); if (K.prog >= 1) for (const [cc, k] of [['#c8483a', 0], ['#3f6fb0', 1], ['#e8b83a', 2]]) K.box(K.w * (0.25 + k * 0.25), 2.2, K.d - 0.3, 0.9, 1.4, 0.05, cc); },
    ourives(g, gw, K) { house(g, gw, K, { h: 3.2, wall: K.P.wr }); },
    // the divers' hut, the silk house and the salting yard, from their forms
    perolaria(g, gw, K) { if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, K.w - 1.4, K.d - 1.4, 2.5); return; } formInto(g, gw, K, G.Forma.of('perolaria', styleOf(K.b), K.b.w), doorSide(K.b)); },
    sericultura(g, gw, K) { if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, K.w - 1, K.d - 1, 4); return; } formInto(g, gw, K, G.Forma.of('sericultura', styleOf(K.b), K.b.w), doorSide(K.b)); },
    salga(g, gw, K) { if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, K.w - 1, K.d - 1, 4); return; } formInto(g, gw, K, G.Forma.of('salga', styleOf(K.b), K.b.w), doorSide(K.b)); },
    acougue(g, gw, K) { house(g, gw, K, { h: 3 }); if (K.prog >= 1) K.box(K.w * 0.75, 1.6, K.d - 0.3, 1.2, 0.08, 0.08, '#6a4a30'); },
    // the inn: its yard before the door (barrels, a table and its benches: Props3D), its sign hung from an iron arm by the door
    taverna(g, gw, K) { house(g, gw, K, { floors: 2, h: 2.9, chimney: true, plinth: true, yard: 1.2 }); if (K.prog >= 1) innSign(K); },
    temple(g, gw, K) {
      const st = styleOf(K.b); const P = K.P;
      if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, K.w - 1, K.d - 1, 5); return; }
      if (G.Forma && G.Forma.has('temple', st, K.b.w)) { formInto(g, gw, K, G.Forma.of('temple', st, K.b.w), doorSide(K.b)); return; } // (D-093: the form)
      if (st === 'asteca' || st === 'maia' || st === 'inca') { K.as('tezontle', () => { for (let k = 0; k < 4; k++) { const s = (K.w - 0.5) * (1 - k * 0.2); K.box(K.w / 2, k * 1.6, K.d / 2, s, 1.6, s, P.base ? P.base[k % 2] : '#b9ad93'); } }); K.as('stucco', () => K.box(K.w / 2, 6.4, K.d / 2, K.w * 0.3, 2, K.d * 0.3, P.wl)); K.as('stucco', () => K.box(K.w / 2, 0.8, K.d - 0.6, 1.2, 0.2, 2.6, P.trim || '#b33a2a')); return; }
      if (st === 'egipcio') { K.as('sandstone', () => K.box(K.w / 2, 0, K.d / 2, K.w - 0.6, 6, K.d - 0.6, P.wl)); K.box(K.w / 2, 6, K.d / 2, K.w - 0.4, 0.5, K.d - 0.4, P.trim || '#2f8f8a'); K.as('plankV', () => K.box(K.w / 2, 0, K.d - 0.25, 1.6, 3.4, 0.2, P.door || '#3e2e1c')); K.as('sandstone', () => { for (const s of [-1, 1]) K.box(K.w / 2 + s * 2.6, 0, K.d + 0.4, 0.6, 7.5, 0.6, P.wr); }); return; }
      if (st === 'nordico') { house(g, gw, K, { h: 3.4, roof: 'turf', inset: 0.3 }); return; }
      // the classical temple: steps, columns all round, a pediment roof
      K.as('stone', () => { K.box(K.w / 2, 0, K.d / 2, K.w - 0.3, 0.4, K.d - 0.3, P.base ? P.base[1] : '#8a8478'); K.box(K.w / 2, 0.4, K.d / 2, K.w - 0.8, 0.4, K.d - 0.8, P.base ? P.base[2] : '#a09a8e'); });
      const cs = (P.col && P.col[0]) || '#fbf6ea'; const hh = 5.6;
      K.as('marble', () => { K.box(K.w / 2, 0.8, K.d / 2, K.w - 3.2, hh, K.d - 3.2, P.wl); colonnade(K, 1, 1, K.w - 1, 1, 4, hh, 0.32, cs); colonnade(K, 1, K.d - 1, K.w - 1, K.d - 1, 4, hh, 0.32, cs); colonnade(K, 1, 1, 1, K.d - 1, 4, hh, 0.32, cs); colonnade(K, K.w - 1, 1, K.w - 1, K.d - 1, 4, hh, 0.32, cs);
        K.box(K.w / 2, 0.8 + hh, K.d / 2, K.w - 1.2, 0.5, K.d - 1.2, P.gable || P.wl); });
      // (the pediment and its roof of tiles)
      K.as('tile', () => roofOf(K, K.w / 2, K.d / 2, K.w - 1.6, K.d - 1.6, 1.3 + hh, 'gable', P.roof));
    },
    // the monument of each people and the golden statue, from their forms (G.Forma): the obelisk, the god's statue, the
    // triumphal column, the Sun Stone, the rune stones; the god in gold on his column — the god's own, in metres
    monument(g, gw, K) {
      if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, 3, 3, 6); return; }
      formInto(g, gw, K, G.Forma.of('monument', styleOf(K.b), K.b.w), doorSide(K.b));
    },
    estatua(g, gw, K) {
      if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, 2.2, 2.2, 3); return; }
      formInto(g, gw, K, G.Forma.of('estatua', styleOf(K.b), K.b.w), doorSide(K.b));
    },
    // the theatre of each people, from its form: the arena, the half bowl with its stage, the sacred garden, the ball court,
    // the mead hall (L-263)
    teatro(g, gw, K) {
      if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, K.w - 1, K.d - 1, 6); return; }
      formInto(g, gw, K, G.Forma.of('teatro', styleOf(K.b), K.b.w), doorSide(K.b));
    },
    // the wonder of each people, from its form (G.Forma): the Colosseum, the Great Pyramid, the Templo Mayor, the Acropolis,
    // Valhalla, the ziggurat — the god's own, in metres (L-260, L-261)
    maravilha(g, gw, K) {
      if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, K.w - 1, K.d - 1, 10); return; }
      formInto(g, gw, K, G.Forma.of('maravilha', styleOf(K.b), K.b.w), doorSide(K.b));
    },
    // the palace and the baths of each people, from their forms: the god's own (D-093)
    palacio(g, gw, K) {
      if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, K.w - 1, K.d - 1, 8); return; }
      formInto(g, gw, K, G.Forma.of('palacio', styleOf(K.b), K.b.w), doorSide(K.b));
    },
    banhos(g, gw, K) {
      if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, K.w - 1, K.d - 1, 4); return; }
      formInto(g, gw, K, G.Forma.of('banhos', styleOf(K.b), K.b.w), doorSide(K.b));
    },
    // (the chief's house and the palaces of the court, from their forms: the god's own — court.js)
    paco(g, gw, K) {
      if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, K.w - 1, K.d - 1, 8); return; }
      formInto(g, gw, K, G.Forma.of('paco', styleOf(K.b), K.b.w), doorSide(K.b));
    },
    grande_palacio(g, gw, K) {
      if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, K.w - 1, K.d - 1, 10); return; }
      formInto(g, gw, K, G.Forma.of('grande_palacio', styleOf(K.b), K.b.w), doorSide(K.b));
    },
    palacio_colossal(g, gw, K) {
      if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, K.w - 1, K.d - 1, 12); return; }
      formInto(g, gw, K, G.Forma.of('palacio_colossal', styleOf(K.b), K.b.w), doorSide(K.b));
    },
    // the seat of the scribes, the tax office and the library of each people, from their forms: the god's own (Phase E)
    administracao(g, gw, K) {
      if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, K.w - 1, K.d - 1, 6); return; }
      formInto(g, gw, K, G.Forma.of('administracao', styleOf(K.b), K.b.w), doorSide(K.b));
    },
    coletoria(g, gw, K) {
      if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, K.w - 0.8, K.d - 0.8, 5); return; }
      formInto(g, gw, K, G.Forma.of('coletoria', styleOf(K.b), K.b.w), doorSide(K.b));
    },
    biblioteca(g, gw, K) {
      if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, K.w - 1, K.d - 1, 6); return; }
      formInto(g, gw, K, G.Forma.of('biblioteca', styleOf(K.b), K.b.w), doorSide(K.b));
    },
    cadeia(g, gw, K) { const P = K.P; house(g, gw, K, { h: 3.6, wall: P.base ? P.base[1] : '#6f6a60', pat: 'stone', roof: 'flat' }); },
    quartel(g, gw, K) { house(g, gw, K, { h: 3.4, plinth: true }); if (K.prog >= 1) { K.box(K.w - 0.4, 0, 0.4, 0.12, 7, 0.12, '#5a4a3a'); K.box(K.w - 0.4 + 0.6, 6.2, 0.4, 1.2, 0.7, 0.05, G.Fac.hex(G.Village.facOfSet(K.b.set))); } },
    // the watchtower of each people, from its form: of stone with its merlons; of timber on its legs (the classical and the Norse)
    torre(g, gw, K) {
      if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, K.w - 0.8, K.d - 0.8, 10); return; }
      formInto(g, gw, K, G.Forma.of('torre', styleOf(K.b), K.b.w), doorSide(K.b));
    },
    // the market of each people from its form: the stalls, the bays, the macellum, the stoa, the sheds (phase E)
    mercado(g, gw, K) {
      if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, K.w - 1, K.d - 1, 3); return; }
      formInto(g, gw, K, G.Forma.of('mercado', styleOf(K.b), K.b.w), doorSide(K.b));
    },
    feira(g, gw, K) { stalls(K, 3); },
    // the smugglers' shack, from its form: boards and a lean-to, the curtain, the crates, the lantern
    mercado_negro(g, gw, K) {
      if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, K.w - 1, K.d - 1, 2.5); return; }
      formInto(g, gw, K, G.Forma.of('mercado_negro', styleOf(K.b), K.b.w), doorSide(K.b));
    },
    doca(g, gw, K) {
      // the quay: planks out over the water on the side of the sea, on posts
      const b = K.b; const wd = quaySide(b); const L = K.L; const sea = G.SEA * HM() + 0.5;
      if (wd) {
        const len = 2.6 * L; const x = K.w / 2 + wd[0] * (K.w / 2 + len / 2 - L * 0.3), z = K.d / 2 + wd[1] * (K.d / 2 + len / 2 - L * 0.3);
        const half = (wd[0] ? K.d : K.w) * 0.3, top = sea + 0.27, P = u => [x + wd[0] * (u - len / 2), z + wd[1] * (u - len / 2)];
        // (the deck only over ground below its top, as the steps of the street (L-178): from where the bank comes below it, in
        // lengths of planks each as wide as the ground under its edges lets it — a stride at least —, out to where the ground
        // comes above it again — a rock by the planks, the other bank —, and no further: the posts under it — L-188)
        const gAt = (u, s) => { const p = P(u); return K.gy(p[0] + wd[1] * s, p[1] + wd[0] * s) + K.y0; };
        const clear = (a, e, h) => [a, (a + e) / 2, e].every(u => gAt(u, -h) <= top && gAt(u, 0) <= top && gAt(u, h) <= top);
        const NL = 13, dl = len / NL, segs = [];
        for (let j = 0; j < NL; j++) { const a = j * dl, e = a + dl; let hw = half; while (hw > 0.6 && !clear(a, e, hw)) hw -= 0.1;
          if (!clear(a, e, hw)) { if (segs.length) break; continue; }
          const q = segs[segs.length - 1]; if (q && Math.abs(q.hw - hw) < 1e-6) { q.e = e; continue; }
          let a0 = a; if (!q) while (a0 - len / 40 >= 0 && clear(a0 - len / 40, a0, hw)) a0 -= len / 40; // (the first length from as near the bank as its edge lets it)
          segs.push({ a: a0, e, hw }); }
        K.as('plankH', () => { for (const q of segs) { const c = P((q.a + q.e) / 2), ln = q.e - q.a; g.put(SH.box, R3.mat(K.x0 + c[0], sea, K.z0 + c[1], 0, wd[0] ? ln : 2 * q.hw, 0.3, wd[1] ? ln : 2 * q.hw), K.c('#8a6a44')); } });
        if (segs.length) { const u0 = segs[0].a, u1 = segs[segs.length - 1].e;
          for (let k = 0; k < 4; k++) { const u = u0 + (u1 - u0) * (0.1 + k * 0.8 / 3); const q = segs.find(s => u >= s.a - 1e-6 && u <= s.e + 1e-6) || segs[0]; const c = P(u);
            g.put(SH.cyl, R3.mat(K.x0 + c[0] + (wd[0] ? 0 : q.hw - 0.15), sea - 3, K.z0 + c[1] + (wd[0] ? q.hw - 0.15 : 0), 0, 0.3, 3.2, 0.3), K.c('#6a4a2c')); } }
      }
      house(g, gw, K, { h: 2.4, inset: Math.min(K.w, K.d) * 0.22, wall: '#9a7a50', pat: 'plankH', door: true });
    },
    // the mine, from its form: the hill over the galleries filling the lot, the mouth at its foot, the rails and the cart in the
    // front corner (D-092) — the hill was there before the mine, going up as built
    mina(g, gw, K) { formInto(g, gw, K, G.Forma.of('mina', styleOf(K.b), K.b.w), doorSide(K.b)); },
    // the salt pans, as the god paints them on their ground: nine pans, a tile each, their low rims of clay, the brine in them
    // white as the sun leaves its salt (the world's b.salt: read, never written — only seen), the heap raked in the middle of
    // a pan where enough is left; on the ground, no plinth under them
    salina(g, gw, K) {
      K.footed = true; const L = K.L, salt = K.b.salt || []; const rim = [154, 138, 112];
      for (let k = 0; k < 9; k++) {
        const x0 = (k % 3) * L, z0 = Math.floor(k / 3) * L; const s = (salt[k] || 0) / 3; const a = 0.16, i = 0.48; // (the rim's outer and inner edges in from the tile's)
        const gy = K.gy(x0 + L / 2, z0 + L / 2);
        K.as('mud', () => { for (const [ux0, uz0, ux1, uz1] of [[a, a, L - a, i], [a, L - i, L - a, L - a], [a, i, i, L - i], [L - i, i, L - a, L - i]]) formBox(K, x0 + ux0, z0 + uz0, x0 + ux1, z0 + uz1, gy - 0.1, gy + 0.12, rim, dim(rim, 1.06)); });
        const brine = mixc([120, 190, 215], [246, 246, 240], Math.min(1, s * 1.2));
        K.as(s > 0.5 ? 'slab' : 'mud', () => K.quad([x0 + i, gy + 0.06, z0 + i], [x0 + L - i, gy + 0.06, z0 + i], [x0 + L - i, gy + 0.06, z0 + L - i], [x0 + i, gy + 0.06, z0 + L - i], brine, UP));
        if ((salt[k] || 0) >= 1.6) { const h = (1.5 + ((salt[k] || 0) - 1.6) * 1.6) / G.Forma.ZPX; K.as('slab', () => K.cone(x0 + L / 2, gy + 0.06, z0 + L / 2, 0.53, h, [246, 246, 242])); }
      }
    },
    // (the estates as the god draws them: their plants as the world grows them, the skeps among the flowers — estate, T-150)
    apiario(g, gw, K) { estate(K); },
    // the pens, from their forms: the fence round, the stable along the back, the shelter in its corner (as the god draws them)
    curral(g, gw, K) { formInto(g, gw, K, G.Forma.of('curral', styleOf(K.b), K.b.w), doorSide(K.b)); },
    estabulo(g, gw, K) { if (K.prog < 1) { scaffold(K, K.w / 2, 1.9, K.w - 0.6, 3.4, 3.6); return; } formInto(g, gw, K, G.Forma.of('estabulo', styleOf(K.b), K.b.w), doorSide(K.b)); },
    cercado(g, gw, K) { fenceAround(K, 1.6, '#6a5a44', true); },
    farm(g, gw, K) { fields(K, '#d4ac44', '#6a9a3a'); },
    horta(g, gw, K) { fields(K, '#7aaa4a', '#4a8a2a', true); },
    plantacao(g, gw, K) { estate(K); },
    vinhedo(g, gw, K) { estate(K); },
    pomar(g, gw, K) { estate(K); },
    // the well, from its form: the god's well-house at the scale of people (D-092); the rune stone at a northern town's first well
    // is among what lies about it (Props3D)
    well(g, gw, K) { formInto(g, gw, K, G.Forma.of('well', styleOf(K.b), K.b.w), doorSide(K.b)); },
    // the campfire: a ring of broken stones half sunk in the ground — each its size, its tilt and its grey by the fire's id,
    // sooted on the side the fire is — round a bed of ash and embers, and the logs leaning in on one another, their bark on,
    // their upper ends burnt to charcoal (where they meet, 0.6 m over the ground, FX3D's flames rise)
    campfire(g, gw, K) {
      const cx = K.w / 2, cz = K.d / 2, gc = K.gy(cx, cz), X0 = K.x0 + cx, Z0 = K.z0 + cz; const n = 9 + Math.floor(K.hv(40) * 3);
      const stone = (X, Y, Z, nx, ny, nz) => { const dx = X0 - X, dz = Z0 - Z, l = Math.hypot(dx, dz) || 1; const s = G.clamp((nx * dx + nz * dz) / l, 0, 1) * 0.55 + G.clamp(1 - (Y - K.y0 - gc) * 3, 0, 1) * 0.15; return mixc([118, 114, 106], [40, 36, 32], s); };
      K.as('rock', () => { for (let k = 0; k < n; k++) { const h = q => K.hv(50 + k * 7 + q); const a = (k + (h(0) - 0.5) * 0.5) / n * TAU, r = 0.68 + (h(1) - 0.5) * 0.1;
        const x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r, s = 0.62 + h(2) * 0.55; const sy = (0.2 + h(3) * 0.12) * s;
        const m = R3.mat(K.x0 + x, K.y0 + K.gy(x, z) + sy * 0.12, K.z0 + z, a + h(4) * 1.4, (0.3 + h(5) * 0.14) * s, sy, (0.26 + h(6) * 0.12) * s, (h(3) - 0.5) * 0.5, (h(5) - 0.5) * 0.5);
        g.put(h(0) < 0.5 ? SH.dode : SH.ico0, m, K.c(stone)); } });
      // (the bed of ash on the ground as it is drawn, a hand over it; the embers in it)
      { const nu = 12, RR = [0.52, 0.28, 0.06], UP = [0.02, 0.026, 0.045], pts = []; for (let j = 0; j <= 2; j++) for (let i = 0; i <= nu; i++) { const a = i / nu * TAU; const x = cx + Math.cos(a) * RR[j], z = cz + Math.sin(a) * RR[j]; pts.push([x, K.gy(x, z) + UP[j], z]); }
        K.as('soil', () => K.sheet(pts, nu, 2, (X, Y, Z) => mixc([92, 88, 82], [44, 40, 36], G.clamp(1 - Math.hypot(X - X0, Z - Z0) / 0.5, 0, 1)), [0, 1, 0])); }
      for (let k = 0; k < 5; k++) { const a = K.hv(90 + k) * TAU, r = K.hv(95 + k) * 0.26; const x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r;
        g.put(SH.ico0, R3.mat(K.x0 + x, K.y0 + K.gy(x, z) + 0.03, K.z0 + z, a, 0.1, 0.06, 0.08), K.c(k % 2 ? [150, 62, 28] : [96, 40, 22])); }
      // (the logs: five or six leaning in, their feet on the ground, their bark below and the charcoal above)
      const nl = 5 + (K.hv(41) < 0.5 ? 1 : 0); const top = [X0 - K.x0, gc + 0.62, Z0 - K.z0];
      for (let k = 0; k < nl; k++) { const a = (k + K.hv(60 + k) * 0.4) / nl * TAU, rr = 0.07 + K.hv(70 + k) * 0.03; const fx = cx + Math.cos(a) * 0.48, fz = cz + Math.sin(a) * 0.48;
        const foot = [fx, K.gy(fx, fz) + rr * 0.6, fz], tip = [top[0] + Math.cos(a) * 0.06, top[1] - K.hv(80 + k) * 0.12, top[2] + Math.sin(a) * 0.06];
        const mid = [foot[0] + (tip[0] - foot[0]) * 0.62, foot[1] + (tip[1] - foot[1]) * 0.62, foot[2] + (tip[2] - foot[2]) * 0.62];
        K.as('bark', () => K.log(foot, mid, rr, mixc([112, 86, 58], [92, 78, 62], K.hv(85 + k))));
        K.as('bark', () => K.log(mid, tip, rr * 0.92, mixc([46, 38, 32], [26, 22, 20], K.hv(86 + k)), rr * 0.85)); }
    },
    cemetery(g, gw, K) {
      fenceAround(K, 1, '#5a4a3a', true);
      if (K.st === 'nordico') runeStone(K, K.w / 2, 0.75, 0, 0.75); // (the north's memorial: a rune stone at the head of its graves)
      const n = Math.min(12, (K.b.graves || []).length);
      for (let k = 0; k < n; k++) { const px = 1 + (k % 4) * (K.w - 2) / 3.2, pz = 1.2 + Math.floor(k / 4) * (K.d - 2.4) / 2.5; K.box(px, 0, pz, 0.6, 0.8, 0.18, '#9a968e'); K.box(px, 0, pz + 0.7, 0.6, 0.06, 1.2, '#6a5a44'); }
    },
    // the square of each people, from its form (D-093: the pieces the plan uses where the form puts them); going up, its pavement
    praca(g, gw, K) { formInto(g, gw, K, G.Forma.of('praca', styleOf(K.b), K.b.w), doorSide(K.b), K.prog < 1 ? e => !e.piso : null); },
    // the cistern an aqueduct fills, of each people from its form: the walls with their arches, the water in it, the hip over
    // it (the classical lands); the Egyptian's tank and its shaduf; the Norse's tub on its legs
    aqueduto(g, gw, K) {
      if (K.prog < 1) { scaffold(K, K.w / 2, K.d / 2, K.w - 0.8, K.d - 0.8, 4); return; }
      formInto(g, gw, K, G.Forma.of('aqueduto', styleOf(K.b), K.b.w), doorSide(K.b));
    },
    ruin(g, gw, K) { const P = K.P; for (let k = 0; k < 5; k++) { const h = 0.6 + G.hash(K.b.id * 7 + k) * 2.4; const px = 0.6 + G.hash(K.b.id + k * 3) * (K.w - 1.2), pz = 0.6 + G.hash(K.b.id * 3 + k) * (K.d - 1.2); K.box(px, 0, pz, 1.2, h, 0.5, dim(P.wl || '#efe2c4', 0.7), G.hash(k) * 3); } },
  };
  // the round hut, as the god's view draws it: a round wall of plaster or mud on a ring of stones (a painted band on the
  // Aztec's), a deep cone of straw over it — thick at its eaves, in courses, knotted at the top — the door in its frame on
  // the side people come out of, a small window
  function roundHut(g, gw, K, r) {
    const P = K.P; const cx = K.w / 2, cz = K.d / 2; const H = 2.3, N2 = 18; const wallPat = stuff(K.b).wall === 'frame' ? 'plaster' : stuff(K.b).wall;
    // (the ring of stones under it, and its core down to the ground)
    K.footed = true; const base = P.base || ['#8a8478', '#6f6a60', '#a09a8e'];
    K.as('stone', () => K.cyl(cx, K.lo - K.y0 - 0.2, cz, r + 0.04, K.y0 - K.lo + 0.2, dim(base[1], 0.78)));
    if (K.fine) K.as('rock', () => { const n = Math.round(TAU * r / 0.42); for (let k = 0; k < n; k++) { const a = k / n * TAU; const h1 = K.hv(300 + k), h2 = K.hv(500 + k); const px = cx + Math.cos(a) * (r + 0.1), pz = cz + Math.sin(a) * (r + 0.1);
      const gy = K.gy(px, pz); const ht = Math.max(0.3, -gy + 0.05); K.rbox(px, -ht + 0.01, pz, 0.4, ht - 0.02, 0.24 + h2 * 0.06, mixc(base[Math.floor(h1 * 3)], base[Math.floor(h2 * 2.99)], 0.5).map(v => v * (0.88 + h1 * 0.2)), -a + Math.PI / 2, 0, (h2 - 0.5) * 0.06); } });
    // (the wall: a smooth ring, darker where the rain splashes at its foot; the Aztec's painted band under the eaves)
    // (a ring's middle point faces -X: what 'out' is told for the rings)
    const wc = rgbOf(P.wl || '#efe2c4'); const ring = (rr, y0, y1, f0, f1) => { const pts = []; for (let j = 0; j <= 1; j++) for (let i = 0; i <= N2; i++) { const a = i / N2 * TAU; pts.push([cx + Math.cos(a) * rr, j ? y1 : y0, cz + Math.sin(a) * rr]); } return pts; };
    K.as(rodaPat(PAT[wallPat] || 0, r), () => K.sheet(ring(r, 0, H), N2, 1, (X, Y) => { const f = 0.78 + 0.22 * G.clamp((Y - K.y0) / 0.7, 0, 1); return qc([wc[0] * f, wc[1] * f, wc[2] * f]); }, [-1, 0, 0]));
    if (K.st === 'asteca') K.as(rodaPat(PAT.stucco, r), () => { K.sheet(ring(r + 0.015, H - 0.5, H - 0.3), N2, 1, P.trim || '#b33a2a', [-1, 0, 0]); K.sheet(ring(r + 0.015, 0.06, 0.42), N2, 1, P.trim2 || '#2fae8f', [-1, 0, 0]); });
    // (the straw: a cone in three courses swelling a little, its eaves thick, the underside, the knot at the top)
    const th = rgbOf((P.thatch && P.thatch[0]) || '#c8a85a'), th2 = rgbOf((P.thatch && P.thatch[1]) || '#a3843f'); const R0 = r * 1.36, Y0 = H - 0.25, HT = 2.6;
    const cone = []; const rows = 4; for (let j = 0; j <= rows; j++) for (let i = 0; i <= N2; i++) { const a = i / N2 * TAU, f = j / rows; const rr = R0 * (1 - f) + (f > 0 && f < 1 ? 0.05 : 0) + 0.02; cone.push([cx + Math.cos(a) * rr, Y0 + HT * f, cz + Math.sin(a) * rr]); }
    const seed = K.b.id & 1023; const thCol = (X, Y, Z, nx, ny, nz) => palhaTom(K, X, Z, G.clamp((Y - K.y0 - Y0) / HT, 0, 1), nz || 0, seed);
    K.as(rodaPat(PAT.thatch, R0), () => { K.sheet(cone, N2, rows, thCol, [0, 1, 0]); K.sheet(ring(R0 + 0.02, Y0 - 0.32, Y0 + 0.01), N2, 1, (X, Y, Z) => mixc(thCol(X, Y, Z), [70, 56, 36], 0.25), [-1, 0, 0]); });
    { const und = []; for (let j = 0; j <= 1; j++) for (let i = 0; i <= N2; i++) { const a = i / N2 * TAU, rr = j ? r : R0; und.push([cx + Math.cos(a) * rr, j ? H - 0.05 : Y0 - 0.32, cz + Math.sin(a) * rr]); }
      K.as(rodaPat(PAT.thatch, R0), () => K.sheet(und, N2, 1, dim(th2, 0.6), [0, -1, 0])); }
    K.as('thatch', () => { K.cyl(cx, Y0 + HT - 0.42, cz, 0.16, 0.32, dim(th2, 0.85)); K.cone(cx, Y0 + HT - 0.12, cz, 0.15, 0.32, dim(th2, 0.75)); });
    // (the door in its frame on its side, a step before it, a window on another side)
    const side = doorSide(K.b); const od = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[side]; const ax = od[1] !== 0; const dw = 0.85, dh = 1.75;
    const D = (a, y, n) => [cx + (ax ? a : od[0] * (r + n)), y, cz + (ax ? od[1] * (r + n) : a)];
    const bx = (a, y, n, wa, hy, wn, col) => { const q = D(a, y, n); K.box(q[0], q[1], q[2], ax ? wa : wn, hy, ax ? wn : wa, col); };
    // (its leaf as the people make theirs — openings(): planks with straps in the classical lands, painted by the Greek and the Aztec)
    { const lp = D(0, 0, -0.02); const pat = K.st === 'classico' ? doorPat(K.x0 + lp[0], K.y0, K.z0 + lp[2], od, dw, K.hv(19) < 0.5 ? 0 : 1) : K.st === 'grego' || K.st === 'asteca' ? 'painted' : 'plankV';
      K.as(pat, () => bx(0, 0, -0.02, dw, dh, 0.1, P.door || '#3a2a1c')); }
    K.as('beam', () => { for (const e of [-1, 1]) bx(e * (dw / 2 + 0.06), 0, 0.02, 0.12, dh + 0.04, 0.14, P.trim || '#6b4a30'); bx(0, dh, 0.02, dw + 0.34, 0.16, 0.16, P.trim || '#6b4a30'); });
    const sp = D(0, 0, 0.35); const gy = Math.min(-0.36, K.gy(sp[0], sp[2]) - 0.04); K.as('stone', () => bx(0, gy, 0.33, dw + 0.3, 0.04 - gy, 0.42, base[2]));
    const wo = [-od[1], od[0]]; const wq = [cx + wo[0] * (r - 0.02), 1.2, cz + wo[1] * (r - 0.02)];
    gw.put(SH.box, R3.mat(K.x0 + wq[0], K.y0 + wq[1], K.z0 + wq[2], wo[1] !== 0 ? 0 : Math.PI / 2, 0.42, 0.4, 0.12), '#2a3440'); if (K.lit) K.lit.push([K.x0 + wq[0] + wo[0] * 0.08, K.y0 + wq[1] + 0.2, K.z0 + wq[2] + wo[1] * 0.08, wo[0], wo[1]]);
    K.as('beam', () => { K.box(wq[0] + wo[0] * 0.04, wq[1] - 0.07, wq[2] + wo[1] * 0.04, wo[1] !== 0 ? 0.6 : 0.12, 0.07, wo[1] !== 0 ? 0.12 : 0.6, P.trim || '#6b4a30'); K.box(wq[0] + wo[0] * 0.04, wq[1] + 0.4, wq[2] + wo[1] * 0.04, wo[1] !== 0 ? 0.6 : 0.12, 0.07, wo[1] !== 0 ? 0.12 : 0.6, P.trim || '#6b4a30'); });
    K.body = { x: cx, z: cz, sx: r * 2, sz: r * 2, door: { side, o: od, a: 0, w: dw + 0.5 } };
  }
  // stalls of a market: tables under coloured awnings, goods on them
  function stalls(K, n, cols) {
    const cl = cols || ['#c8483a', '#3f6fb0', '#e8b83a', '#4a9a5a'];
    // (the stall made in Blender, G.Mesh3D 'banca' — a counter of planks on its legs, the striped awning of canvas falling to the
    // front, baskets of what is sold, sacks — where the machine carries detail; facing the buyers: out to the street from a
    // market one cannot walk into, in toward the middle of a fair one walks through)
    const BM = K.fine && K.w > 7.9 && K.d > 7.9 && !!(G.Mesh3D && G.Mesh3D.has('banca') && G.Mesh3D.part('banca', 'madeira')); const inward = !(G.BDEF[K.b.type] || {}).blocks; // (2.7 m wide with its sacks: a lot of two tiles)
    const FRUIT = [[176, 76, 54], [198, 152, 66], [120, 140, 70], [122, 86, 118]]; K.banca = BM; // (Props3D: its own baskets then not needed)
    for (let k = 0; k < n; k++) {
      const px = K.w * ((k % 2) * 0.5 + 0.25), pz = K.d * (Math.floor(k / 2) * 0.5 + 0.25);
      if (BM) { const M3 = G.Mesh3D; const dx = px - K.w / 2, dz = pz - K.d / 2; const s = inward ? -1 : 1; // (the way it faces: the axis nearer its own from the middle)
        const ry = Math.abs(dx) > Math.abs(dz) ? Math.atan2(s * Math.sign(dx), 0) : Math.atan2(0, s * Math.sign(dz || 1));
        const m = R3.mat(K.x0 + px, K.y0, K.z0 + pz, ry, 1, 1, 1);
        for (const [part, pat, col] of [['madeira', 'plankH', '#8a6a44'], ['lona', 'canvas', cl[k % cl.length]], ['lona2', 'canvas', [232, 222, 196]], ['vime', 'wicker', [168, 132, 76]], ['fruta', null, FRUIT[(k + K.b.id) % 4]], ['saco', 'linen', [196, 178, 136]]]) {
          const pg = M3.part('banca', part); if (pg) K.as(pat, () => K.g.put(pg, m, K.c(col))); }
        continue; }
      K.box(px, 0, pz, 1.8, 0.85, 1, '#8a6a44');
      for (const [sx, sz] of [[-0.85, -0.45], [0.85, -0.45], [-0.85, 0.45], [0.85, 0.45]]) K.box(px + sx, 0, pz + sz, 0.08, 2.3, 0.08, '#6a4a2c');
      K.gable(px, 2.2, pz, 2.2, 0.6, 1.4, cl[k % cl.length]);
      for (let q = 0; q < 3; q++) K.sph(px - 0.5 + q * 0.5, 1, pz, 0.18, ['#e85a3a', '#f2c14e', '#7ab84a'][q]);
    }
  }
  // the rows of a field, each tile with its own crop at its own stage (the world's crops), drawn as the god's view draws
  // them: the grain of the land (wheat, barley, flooded rice, tall maize, red sorghum — Estates.grainFor), four rows of
  // plants on the ridges of the furrows, stalks that grow with the crop, green, then golden with their heads and ears
  // and beards when ripe; sprouts when just sown; the water of a paddy; posts at the corners
  function fields(K, ripe, green, small) {
    const b = K.b; const L = K.L; const S = G.S; const gp = K.gp;
    const GR = (G.Estates && b.built && G.Estates.grainFor ? G.Estates.grainFor(b) : null) || { ripe: ripe, head: ripe, green: G.hex2rgb(green), h: small ? 2.5 : 5 };
    const grn = Array.isArray(GR.green) ? GR.green : G.hex2rgb(GR.green);
    for (let ty = 0; ty < b.h; ty++) for (let tx = 0; tx < b.w; tx++) {
      const k = ty * b.w + tx; const x = b.x + tx, y = b.y + ty; const i = y * N + x; if (!W.inb(x, y)) continue;
      // (a paddy's water over the earth)
      if (b.built && GR.flood && !(S.burnt[i] > 0)) { const wy = W.hAt(x + 0.5, y + 0.5) * HM() + 0.1; K.gq.quad([[x * L + 0.3, wy, y * L + 0.3], [x * L + 0.3, wy, (y + 1) * L - 0.3], [(x + 1) * L - 0.3, wy, (y + 1) * L - 0.3], [(x + 1) * L - 0.3, wy, y * L + 0.3]], [[120, 180, 200], [120, 180, 200], [120, 180, 200], [120, 180, 200]], [0.5, 0.5, 0.5, 0.5], [0, 0, 0, 0]); }
      const c = b.crops && b.crops[k]; if (!b.built || !c || !c.s || S.burnt[i] > 0) continue; // (bare earth: just ploughed, or harvested; or burnt)
      const g = G.clamp(c.g || 0, 0, 1); const ripeNow = c.s === 3;
      // (the god's pixels of stalk, in metres: a cob of maize stands over a person, wheat to the waist)
      const hgt = c.s === 1 ? 0.16 : (2 + g * GR.h) * (GR.ear ? 0.26 : 0.15) * (small ? 0.7 : 1);
      const stalk = ripeNow ? G.hex2rgb(GR.ripe) : G.lerpColor(grn, [200, 190, 90], Math.max(0, g - 0.6) * 2);
      const foot = [stalk[0] * 0.55, stalk[1] * 0.6, stalk[2] * 0.45]; const head = G.hex2rgb(GR.head || GR.ripe);
      for (let r = 0; r < 4; r++) for (let q = 0; q < 9; q++) {
        const hh = G.hash(i * 37 + r * 11 + q * 3); const px = x * L + 0.22 + q * 0.44 + (hh - 0.5) * 0.16, pz = y * L + 0.5 + r + (G.hash(i * 7 + r * 5 + q) - 0.5) * 0.12;
        const Y = W.hAt(px / L, pz / L) * HM() - 0.02; const h = hgt * (0.85 + hh * 0.3);
        if (c.s === 1) { for (let s = 0; s < 3; s++) { const a = s * 2.1 + hh * 6; gp.blade(px, Y, pz, 0.05, a + 1.57, px + Math.cos(a) * 0.07, Y + h, pz + Math.sin(a) * 0.07, [70, 120, 50], [126, 196, 90], 0.3); } continue; }
        // (a hill of rice: narrow leaves fanning out, each its own height, lean and shade; when it is ripe, two stems whose heavy
        // heads hang over — 8 triangles a hill against the 9 of the three stalks with their two crossed heads it had)
        if (GR.flood) {
          const hr = q => G.hash(i * 131 + r * 29 + q * 7 + 3);
          const nl = ripeNow || g >= 0.75 ? 4 : 3; // (three leaves while it grows: never more triangles than the stalks it had)
          for (let s = 0; s < nl; s++) { const a = hh * 9 + s * TAU / nl + (hr(s) - 0.5) * 0.7, lh = h * (0.62 + hr(s + 4) * 0.4), le = lh * (0.16 + hr(s + 8) * 0.16);
            const tip = G.lerpColor(stalk, ripeNow ? [150, 152, 74] : [96, 150, 62], hr(s + 12) * 0.45); gp.blade(px, Y, pz, 0.022 + hr(s + 16) * 0.012, a + 1.57, px + Math.cos(a) * le, Y + lh, pz + Math.sin(a) * le, foot, tip); }
          if (ripeNow || g >= 0.75) for (let s = 0; s < 2; s++) { const a = hh * 5 + s * 3.1 + hr(s + 20); const sh = h * (0.86 + hr(s + 22) * 0.16), dr = 0.1 + hr(s + 24) * 0.08;
            const top = [px + Math.cos(a) * 0.05, Y + sh, pz + Math.sin(a) * 0.05], hc = ripeNow ? G.lerpColor(head, [172, 140, 62], hr(s + 26) * 0.5) : G.lerpColor(stalk, head, 0.5);
            gp.blade(px, Y, pz, 0.016, a + 1.57, top[0], top[1], top[2], foot, stalk, 0.6); // (the stem)
            gp.blade(top[0], top[1], top[2], 0.045, a + 1.57, top[0] + Math.cos(a) * dr * 1.4, top[1] - dr - 0.04, top[2] + Math.sin(a) * dr * 1.4, hc, dim(hc, 0.9), 0.9); } // (the head, hanging)
          continue;
        }
        // (a clump: three stalks, a little apart, leaning their own ways)
        for (let s = 0; s < 3; s++) {
          const a = hh * 9 + s * 2.1; const lx = Math.cos(a) * h * 0.12, lz = Math.sin(a) * h * 0.12; const sx = px + Math.cos(a + 1) * 0.04, sz = pz + Math.sin(a + 1) * 0.04;
          gp.blade(sx, Y, sz, GR.ear ? 0.09 : 0.055, a, sx + lx, Y + h, sz + lz, foot, stalk);
          // (the leaves of a tall stalk: maize, sorghum)
          if (GR.ear && g > 0.4) for (const f of [0.45, 0.65]) { const la = a + f * 7; gp.blade(sx + lx * f, Y + h * f, sz + lz * f, 0.06, la, sx + lx * f + Math.cos(la) * 0.35, Y + h * f + 0.12, sz + lz * f + Math.sin(la) * 0.35, stalk, ripeNow ? [184, 160, 74] : [90, 154, 58], 0.8); }
          if (!ripeNow && g < 0.75) continue;
          const tx2 = sx + lx, ty2 = Y + h, tz2 = sz + lz;
          if (GR.ear) { // (a cob on the side of the stalk)
            const ex = sx + lx * 0.62, ey = Y + h * 0.62, ez = sz + lz * 0.62;
            gp.blade(ex, ey, ez, 0.07, a + 1.57, ex + Math.cos(a) * 0.12, ey + 0.26, ez + Math.sin(a) * 0.12, ripeNow ? head : [120, 170, 80], ripeNow ? head : [150, 190, 90], 0.6);
          } else { // (the head of the grain, and its beard)
            const hc = ripeNow ? head : G.lerpColor(stalk, head, 0.5); const hl = GR.flood ? 0.12 : 0.16;
            gp.blade(tx2, ty2 - hl * 0.4, tz2, GR.flood ? 0.05 : 0.07, a + 1.57, tx2 + lx * 0.3, ty2 + hl, tz2 + lz * 0.3, hc, hc);
            gp.blade(tx2, ty2 - hl * 0.4, tz2, GR.flood ? 0.05 : 0.07, a, tx2 + lx * 0.3, ty2 + hl, tz2 + lz * 0.3, hc, hc);
            if (GR.beard && ripeNow) gp.blade(tx2, ty2 + hl * 0.6, tz2, 0.02, a, tx2 + lx * 0.5, ty2 + hl + 0.14, tz2 + lz * 0.5, hc, [216, 200, 144]);
          }
        }
      }
    }
    // (fence posts at the corners of the tiles, round the field)
    if (!small) for (let k = 0; k <= b.w; k++) for (let q = 0; q <= b.h; q++) {
      if (k !== 0 && k !== b.w && q !== 0 && q !== b.h) continue; const fx = b.x + k, fy = b.y + q;
      const gy = W.hAt(Math.min(fx, N - 0.01), Math.min(fy, N - 0.01)) * HM(); K.g.put(SH.box, R3.mat(fx * L, gy - 0.1, fy * L, G.hash(fx * 7 + fy) * 0.4, 0.14, 1.0, 0.14), K.c('#6e4a2c'));
    }
  }

  // ------------------------------ the estates (estates.js): as the god draws them (T-150) ------------------------------
  // The orchard's, the plantation's and the vineyard's nine plants at their places (Estates.plantPos: the middle of each tile),
  // each as the world grows it (b.pl: g its growth — a sapling under a quarter —, f its fruit) and of its field's crop
  // (b.crop); the vat or the press at the ninth place of a crop crushed first; the apiary's skeps on their planks among its
  // flowers; while the field is being laid out, its stakes. The god's pictures (art.js: the sapling, the trunk and the crown of
  // each kind of tree, its fruit; estates.js: drawPlant, drawVine, drawVat, drawSkep, drawStakes) in metres, as a statue's
  // figure is (Forma.figure): a px of the god's picture to the right is 1/5.657 m across the view — an eighth of a metre along
  // x and back along z —, a px up 1/3.04 m (Forma.ZPX); a round of the picture a ball as round and as high as keeps it that
  // round on the picture; what the god paints over a crown — its fruit — on the crown's near side, raised as much as it comes
  // nearer, where the god's picture has it. Each on the ground of its place: no plinth (the god's field has none). Only seen:
  // read from the world, never written (B3.sig draws the chunk again when a plant grows a stage, bears or is picked)
  const EPX = 5.657;
  // (a point of a plant's picture from its foot F, in the kit's frame: a m across the picture, up m, near m toward the eye —
  // coming nearer keeps its place on the picture: 2.83 px lower a metre, raised as much)
  const pic = (F, a, up, near) => { const n = near || 0; return [F[0] + (a + n) * Math.SQRT1_2, F[1] + up + n * 2 * Math.SQRT2 / G.Forma.ZPX, F[2] + (n - a) * Math.SQRT1_2]; };
  // (a point of a sprite drawn at scale s from F: sx px right, sy px down)
  const spx = (F, s, sx, sy, near) => pic(F, sx * s / EPX, -sy * s / G.Forma.ZPX, near);
  // (a round of the picture rx × ry px at scale s: the ball's round and half height, m — a ball r m round is 5.657 r px wide and
  // √(8 r² + 3.04² h²) px high on the picture)
  const roundOf = (rx, ry, s) => { const a = rx * s / EPX, q = ry * s * ry * s - 8 * a * a; return [a, Math.max(0.04, Math.sqrt(Math.max(0, q)) / G.Forma.ZPX)]; };
  // (the trees of the fields, art.js: the trunk — its height and half width at the foot, px, and its tone —, the crown's rounds
  // [x, y, rx, ry] px and its three tones [base, dark, light] in each of the three variants; the kinds without a trunk of their
  // own draw their own)
  const ETREE = {
    apple: { t: [7, 1.8, '#6e4a2b'], c: [[-4.2, -12.5, 4.8], [4.2, -12.5, 4.8], [0, -17.5, 5.4], [0, -11, 5]], pal: [['#5aa040', '#3e7a2e', '#88c860'], ['#64a646', '#447e30', '#94ce6a'], ['#58983c', '#3a722a', '#82be5a']] },
    mulberry: { t: [10, 1.8, '#6e4a2b'], c: [[-5, -13, 5.4], [5, -13.5, 5.4], [0, -19, 6], [-1, -11, 5.6]], pal: [['#3e7e36', '#2a5a26', '#5e9e4a'], ['#448238', '#2e5e28', '#64a250'], ['#3a7632', '#285624', '#5a9646']] },
    olive: { t: [7.5, 2.1, '#7a6a58'], c: [[-6, -13, 6, 3.4], [5.5, -14, 6.4, 3.6], [0, -18, 5.4, 3], [-1, -11.5, 7, 2.8]], pal: [['#8a9a6a', '#687852', '#b4c094'], ['#909e70', '#6e7c56', '#bac69a'], ['#84966a', '#647450', '#aebc90']] },
    cacao: { t: [7, 1.8, '#7a5a3a'], c: [[-5, -12, 5, 3.6], [5, -12.5, 5, 3.6], [0, -16.5, 5.6, 3.8]], pal: [['#2e6e30', '#1e4a20', '#4e8e3e'], ['#347434', '#224e24', '#56964a'], ['#2a6a2e', '#1a461e', '#4a8a3a']] },
    pepper: { t: [16, 2.2, '#7a6448'], c: [[-6, -17, 5.6, 4], [6, -17, 5.6, 4], [0, -22, 6.4, 4.4], [0, -15, 6, 3.6]], pal: [['#2f8a3a', '#1e6228', '#4fae4a'], ['#3a9440', '#246a2c', '#5cbc52'], ['#28803e', '#18582a', '#44a452']] },
  };
  // (the round of a bar as thick on the picture as the god's line w px at scale s, the way it runs there: a bar standing up is
  // 11.3 px a metre across, one lying across the picture 8.3 — its round seen from 30° up)
  const rodR = (w, s, dx, dy) => { const l = dx * dx + dy * dy || 1; return w * s / (8.3 * dx * dx / l + 11.31 * dy * dy / l); };
  // (a bar along a curve of the picture: from p0 by the control c to p2, in n pieces, as thick as the god's line w px — px at
  // scale s, near m; w a number, or of the piece's middle t)
  function sprCurve(K, F, s, p0, c, p2, w, col, n, near) {
    const at = t => [(1 - t) * (1 - t) * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p2[0], (1 - t) * (1 - t) * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p2[1]];
    for (let j = 0; j < n; j++) { const a = at(j / n), b2 = at((j + 1) / n); const ww = typeof w === 'function' ? w((j + 0.5) / n) : w;
      K.log(spx(F, s, a[0], a[1], near), spx(F, s, b2[0], b2[1], near), Math.max(0.01, rodR(ww, s, b2[0] - a[0], b2[1] - a[1])), col); }
  }
  // (a ball where the picture has a round: rx × ry px about [x, y] at scale s, near m)
  const sprBall = (K, F, s, x, y, rx, ry, col, near) => { const [a, h] = roundOf(rx, ry, s); const p = spx(F, s, x, y, near); K.sph(p[0], p[1], p[2], a, col, h); };
  // (a leaf where the picture has one: an ellipse rx × ry px about [x, y], turned rot on it as the god turns it, t m thick)
  function sprLeaf(K, F, s, x, y, rx, ry, rot, t, col, near) {
    const Z = G.Forma.ZPX, c = Math.cos(rot), sn = Math.sin(rot); const R = [Math.SQRT1_2, 0, -Math.SQRT1_2], D = [Math.SQRT1_2, 0, Math.SQRT1_2];
    const ax = (ac, up) => [2 * ac * R[0], 2 * up, 2 * ac * R[2]]; const e1 = ax(rx * s * c / EPX, -rx * s * sn / Z), e2 = ax(ry * s * sn / EPX, ry * s * c / Z); // (e2 up the picture: never a mirror)
    const p = spx(F, s, x, y, near); PM.set(e1[0], e2[0], 2 * t * D[0], K.x0 + p[0], e1[1], e2[1], 0, K.y0 + p[1], e1[2], e2[2], 2 * t * D[2], K.z0 + p[2], 0, 0, 0, 1);
    K.g.put(SH.sph, PM, K.c(col));
  }
  // one plant of a field at its foot F (art.js and estates.js drawPlant): a sapling, or a tree of its crop's kind at the god's
  // scale for its growth, with its fruit
  function fieldPlant(K, F, b, k, p) {
    const cr = G.Estates && G.Estates.CROPS[b.crop]; if (!cr) return;
    if (cr.fibra && G.Fibra3D) { G.Fibra3D.planta(K, b, k, p); return; } // (the flax and the cotton: a herb thick over its tile, D-1060)
    if (p.g < 0.25) { // (the god's sapling, 0.5 to 0.875 of it as it grows: its stem and three leaves)
      const s = 0.5 + 1.5 * Math.max(0, p.g);
      K.log(F, spx(F, s, 0, -6), 0.35 * s / EPX, '#6a4a2a');
      sprLeaf(K, F, s, -1.8, -6, 2, 1.1, -0.5, 0.06, '#6fb04a'); sprLeaf(K, F, s, 1.8, -7, 2, 1.1, 0.5, 0.06, '#86c65a'); sprLeaf(K, F, s, 0, -8.5, 1.3, 1.8, 0, 0.06, '#5a9a3c');
      return;
    }
    const kind = cr.tree, v = (b.id + k) % 3; const s = (kind === 'coffee' || kind === 'pepper' || kind === 'incense' ? 0.75 : 0.5) * (0.45 + 0.55 * Math.min(1, p.g));
    const T = ETREE[kind]; let front = 0; // (how near the eye the crown's face comes: the fruit lies on it)
    if (T) {
      // (the trunk from the foot to its height, as thick as the god's at two thirds of the way; the olive's twisted and split)
      const [h, w, tc] = T.t; K.as('bark', () => K.log(F, spx(F, s, kind === 'olive' ? -0.4 : 0, -h), (kind === 'olive' ? 1.6 : 0.83 * w) * s / EPX, tc));
      if (kind === 'pepper') for (let q = 1; q < 14; q += 2) sprBall(K, F, s, Math.sin(q * 0.9) * w * 0.8 + 0.6, -q * 1.1, 0.8, 0.45, '#4e9a34', 0.83 * w * s / EPX);
      // (the crown as the god paints it: each round dark behind, 0.8 px right and 1.2 down; the round itself a little smaller over
      // it; the light ones over the left of it, half as big, 1.4 px left and 1.6 up — on the near side, as much nearer as they lie
      // over it)
      const [base, dark, light] = T.pal[v];
      for (const [x, y, rx, ry] of T.c) { const a = roundOf(rx, ry || rx, s)[0]; sprBall(K, F, s, x + 0.8, y + 1.2, rx, ry || rx, dark, -0.25 * a); front = Math.max(front, a); }
      for (const [x, y, rx, ry] of T.c) sprBall(K, F, s, x, y, rx * 0.93, (ry || rx) * 0.93, base);
      for (const [x, y, rx, ry] of T.c) if (x <= 3) sprBall(K, F, s, x - 1.4, y - 1.6, rx * 0.45, (ry || rx) * 0.42, light, 0.75 * roundOf(rx, ry || rx, s)[0]);
      if (kind === 'cacao') sprBall(K, F, s, -2, -16, 1.4, 0.7, '#c8402a', front); // (its new leaves come in red)
    } else if (kind === 'coffee') {
      // (three stems and the bush of seven leafy layers, darker and lighter by turns)
      for (const x of [-2.4, 0, 2.4]) K.log(spx(F, s, x * 0.3, 0), spx(F, s, x, -10), 0.3 * s / EPX, '#6a5a3a');
      const tone = [['#2e6e34', '#1e4a24'], ['#347434', '#224e28'], ['#2a6a30', '#1a4620']][v];
      for (let q = 0; q < 7; q++) { const y = -2.6 - q * 1.25, w = 4.6 - Math.abs(q - 3) * 0.6; const a = w * s / EPX; const p = spx(F, s, 0, y); K.sph(p[0], p[1], p[2], a, tone[q % 2], Math.max(0.12, 0.6 * 1.25 * s / G.Forma.ZPX)); front = Math.max(front, a); }
    } else if (kind === 'banana') {
      // (the false stem and six broad leaves from its top, a dry one hanging)
      K.log(F, spx(F, s, 0, -13), 1.15 * s / EPX, '#8a9a42');
      const leaves = [[-1, -0.7], [1, -0.6], [-0.85, 0.3], [0.95, 0.35], [0.12, -1.1], [-1.15, -0.15]];
      // (each blade between the god's two edges: the upper from the stem's top by 6.4 px over its middle, the lower back by 1.6 —
      // along their middle, as wide as they are apart)
      leaves.forEach(([dx, dy], q) => { const tip = [dx * 13, -13 + dy * 7 + 3], cu = [dx * 7, -13 + dy * 6 - 6.4], cl = [dx * 6, -13 + dy * 6 - 1.6];
        const wide = t => Math.hypot(2 * (1 - t) * t * (cu[0] - cl[0]), -0.8 * (1 - t) * (1 - t) + 2 * (1 - t) * t * (cu[1] - cl[1]));
        sprCurve(K, F, s, [0, -12.6], [(cu[0] + cl[0]) / 2, (cu[1] + cl[1]) / 2], tip, wide, q % 2 ? '#4e9a34' : ['#62b040', '#5aa83c', '#6ab846'][v], 4); });
      sprCurve(K, F, s, [-0.6, -11], [-3.4, -9], [-3, -4], 1.2, '#a88a4a', 2);
      front = 1.2 * s / EPX;
    } else if (kind === 'acai' || kind === 'date') {
      // (the palm: its stem — the açaí's slender and leaning, the date's thick and scaled — and its fronds from the top)
      const acai = kind === 'acai'; const top = acai ? [0.6, -22] : [0, -18];
      if (acai) sprCurve(K, F, s, [0, 0], [-1.2, -11], top, 1.1, '#7a7058', 3); else K.log(F, spx(F, s, 0.15, -18), 1.1 * s / EPX, '#8a7050');
      const fr = acai ? [[-1, 0.2], [1, 0.3], [-0.6, 0.9], [0.7, 1], [0, -0.6], [-1.2, -0.3], [1.2, -0.2]] : [[-1, -0.5], [1, -0.45], [-0.75, 0.4], [0.8, 0.45], [0, -1], [-1.15, 0], [1.15, 0.05]];
      fr.forEach(([dx, dy], q) => acai
        ? sprCurve(K, F, s, top, [0.6 + dx * 5, -25 + dy * 3], [0.6 + dx * 10, -22 + dy * 5 + 4], 0.5, '#3e8a34', 3)
        : sprCurve(K, F, s, top, [dx * 7, -18 + dy * 5 - 4.4], [dx * 12.5, -18 + dy * 6 + 4], 2 - (q % 2) * 0.5, ['#7a9a5a', '#6a8a4c', '#8aa866'][q % 3], 3));
      front = 0.8 * s / EPX;
    } else if (kind === 'incense') {
      // (the frankincense: a short pale trunk forking into three branches, the leaves in tufts at their ends)
      sprCurve(K, F, s, [0, 0], [-1.4, -4], [0.4, -7], 1.5, '#c8b89a', 2);
      for (const [c, e] of [[[-3, -9], [-5, -12]], [[3, -9], [4.6, -13]], [[0.4, -10], [0.6, -13]]]) sprCurve(K, F, s, [0.4, -7], c, e, 0.8, '#c8b89a', 2);
      const lc = ['#8a9a5a', '#7a8e52', '#96a464'][v];
      for (const [x, y] of [[-5, -12.5], [-3.6, -11.6], [4.6, -13.5], [3.4, -12.2], [0.6, -13.6], [-0.6, -12.8]]) sprBall(K, F, s, x, y, 1.6, 0.9, lc);
      front = 0.75 * s / EPX;
    }
    // (the fruit, as much as the tree carries now: art.js Art.fruit, on the crown's near face)
    const FR = G.Art && G.Art.FRUITS && G.Art.FRUITS[kind]; if (!FR || !(p.f > 0.2)) return;
    const n = Math.max(1, Math.round(FR.at.length * Math.min(1, p.f / 3))); const near = front + 0.03;
    if (FR.bunch) { const [bx, by] = FR.bunch; sprBall(K, F, s, bx, by + 0.55, 1.2, 1.55, p.f >= 1.5 ? FR.col : FR.hi, near); sprBall(K, F, s, bx + 0.2, by + 4.6, 0.8, 1.3, '#7a2a4a', near); return; }
    for (let q = 0; q < n; q++) { const [x, y] = FR.at[q];
      if (FR.pod) sprBall(K, F, s, x, y, 0.7, 1.3, q % 2 ? '#c8702a' : FR.col, near);
      else if (FR.cluster) sprBall(K, F, s, x, y + 0.35, FR.r + 0.35, FR.r + 0.35, FR.col, near);
      else sprBall(K, F, s, x, y, FR.r, FR.r, FR.col, near); }
  }
  // the vine at its place (estates.js drawVine): its two stakes along the row, 1.75 m each side, the two wires between them,
  // the twisted stem, the leaves along the wires as many as it has grown, the bunches as it bears — purple when ripe
  function fieldVine(K, F, p) {
    const g = Math.min(1, Math.max(0, p.g)); const Z = G.Forma.ZPX;
    const end = d => { const x = F[0] + d, z = F[2]; return [x, K.gy(Math.max(0.01, Math.min(K.w - 0.01, x)), z), z]; };
    const A = end(-1.75), B = end(1.75); const along = (f, up) => [F[0] + f * 1.75, A[1] + (B[1] - A[1]) * (f + 1) / 2 + up, F[2]];
    for (const e of [A, B]) K.as('beam', () => K.log(e, [e[0], e[1] + 9 / Z, e[2]], 0.35 / EPX, '#6a4a2c'));
    for (const hgt of [4.5, 8]) K.log(along(-1, hgt / Z), along(1, hgt / Z), 0.15 / EPX, '#6c513a');
    K.log(F, [F[0] - 0.06, F[1] + 2.5 * Math.max(0.3, g) / Z, F[2] + 0.06], 0.5 / EPX, '#5a3a22'); K.log([F[0] - 0.06, F[1] + 2.5 * Math.max(0.3, g) / Z, F[2] + 0.06], [F[0], F[1] + 5 * Math.max(0.3, g) / Z, F[2]], 0.5 / EPX, '#5a3a22');
    const n = Math.round(3 + g * 9);
    for (let q = 0; q < n; q++) { const f = (q / Math.max(1, n - 1)) * 2 - 1; const c = along(f * 6.5 / 7, (6 + (q % 2) * 2.4) / Z); sprLeaf(K, c, 1, 0, 0, 1.7, 1.2, 0.4, 0.12, q % 3 ? '#5a8a32' : '#6a9a3a'); }
    const nb = Math.round(Math.min(3, p.f) * 1.7); const [ba, bh] = roundOf(0.8, 1.0, 1);
    for (let q = 0; q < nb; q++) { const f = ((q + 0.5) / 6) * 2 - 1; const c = along(f * 6 / 7, (4.6 - 0.6) / Z); K.sph(c[0], c[1], c[2], ba, p.f >= 1 ? '#4a1a4a' : '#7a8a3a', bh); }
  }
  // the vat at the ninth place (estates.js drawVat): the wide tub of the grape — its hoops, the must in it — or the olive's
  // press — the stone basin, the upright millstone, the beam —, and the jars of what it has made waiting beside it
  function fieldVat(K, F, b) {
    const Z = G.Forma.ZPX, wine = b.crop === 'grape', m = Math.min(1, (b.must || 0) / 4);
    if (wine) {
      const R = 7 / EPX, H = 4.6 / Z;
      K.as('plankV', () => K.cyl(F[0], F[1], F[2], R, H, '#6a4a2c'));
      for (const y of [1.8, 3.4]) K.cyl(F[0], F[1] + y / Z - 0.04, F[2], R + 0.02, 0.08, '#8a6a44');
      K.cyl(F[0], F[1] + H, F[2], R, 0.02, '#4a3020'); K.cyl(F[0], F[1] + H, F[2], 6.2 / EPX, 0.035, m > 0 ? '#5a1a3a' : '#3a2a1a');
    } else {
      const R = 6 / EPX, H = 3.4 / Z;
      K.as('stone', () => { K.cyl(F[0], F[1], F[2], R, H, '#9a958c'); K.cyl(F[0], F[1] + H, F[2], R, 0.02, '#b8b2a6'); });
      K.cyl(F[0], F[1] + H, F[2], 4.6 / EPX, 0.035, m > 0 ? '#6a6a3a' : '#7a7468');
      K.as('stone', () => K.log(pic(F, -0.32, 5.2 / Z), pic(F, 0.32, 5.2 / Z), 0.7, '#8a8478'));
      K.as('beam', () => K.log(pic(F, -7 / EPX, 6 / Z), pic(F, 7 / EPX, 4.4 / Z), 0.5 / EPX, '#6a4a2c'));
    }
    // (the jars of wine or oil: 1.4 m along x and 0.9 m back of the vat's middle, 0.65 m apart)
    const n = Math.min(3, Math.floor((b.inv && (wine ? b.inv.vinho : b.inv.azeite)) || 0)); const [ja, jh] = roundOf(1.6, 2.1, 0.8);
    for (let q = 0; q < n; q++) { const x = F[0] + 1.375 + 0.65 * q, z = F[2] - 0.875; const y = K.gy(Math.min(K.w - 0.01, x), Math.max(0.01, z)); K.sph(x, y + jh, z, ja, '#b8704a', jh); }
  }
  // a skep of the apiary at its place (estates.js drawSkep), at the scale of people as the god draws it now (D-092: 0.4 of his
  // first picture — SKEP3): the plank 0.57 m across, the straw dome on it to 1.3 m — its round the god's curve —, the dark
  // door low on its near side
  const SKEP3 = 0.4;
  function fieldSkep(K, F) {
    const Z = G.Forma.ZPX, k = SKEP3;
    K.as('beam', () => { K.box(F[0], F[1] + 1.0 * k / Z, F[2], 8 * k / EPX, 1.4 * k / Z, 0.2, '#6a4a2c', Math.PI / 4); for (const d of [-0.22, 0.22]) { const q = pic(F, d, 0); K.box(q[0], F[1], q[2], 0.05, 1.0 * k / Z, 0.05, '#5a3c22'); } });
    // (the dome: the god's side from 3.6 px out at the plank to the top 9.8 px up, by its control 3.8 px out at 9.4)
    const nu = 12, nv = 6; const Pp = [];
    for (let j = 0; j <= nv; j++) { const t = j / nv; const x = (1 - t) * (1 - t) * 3.6 + 2 * (1 - t) * t * 3.8, y = (1 - t) * (1 - t) * 2.4 + 2 * (1 - t) * t * 9.4 + t * t * 9.8;
      const r = Math.max(0.001, x * k / EPX); for (let i = 0; i <= nu; i++) { const a = i / nu * TAU; Pp.push([F[0] + Math.cos(a) * r, F[1] + y * k / Z, F[2] + Math.sin(a) * r]); } }
    K.as('wicker', () => K.sheet(Pp, nu, nv, '#d8b062', [0, 1, 0]));
    const d = pic(F, 0.6 * k / EPX, 3.4 * k / Z, 3.6 * k / EPX); K.sph(d[0], d[1], d[2], 0.9 * k / EPX, '#3a2a1a', 0.05);
  }
  // the estate whole: its plants, or its skeps and its flowers; its stakes while it is laid out (estates.js drawStakes)
  function estate(K) {
    const b = K.b, L = K.L; K.footed = true;
    const foot = (x, y) => { const X = (x - b.x) * L, Zz = (y - b.y) * L; return [X, K.gy(X, Zz), Zz]; };
    if (!b.built) { const n = Math.round(4 + (b.progress || 0) * 8); const Z = G.Forma.ZPX;
      for (let q = 0; q < n; q++) { const F = foot(b.x + b.w / 2 + ((q % 4) - 1.5) * 0.7, b.y + b.h / 2 + (Math.floor(q / 4) - 1) * 0.7); K.log(F, [F[0], F[1] + 4 / Z, F[2]], 0.35 / EPX, '#7a5a3a'); }
      return; }
    if (b.type === 'apiario') {
      for (let q = 0; q < 4; q++) fieldSkep(K, foot(b.x + 0.5 + (q % 2), b.y + 0.5 + Math.floor(q / 2)));
      // (the flowers among the hives: where the god scatters them, by the apiary's own number)
      const FL = ['#f2d05a', '#e86a8a', '#ffffff', '#b88ae8'];
      for (let q = 0; q < 16; q++) { const F = foot(b.x + 0.15 + G.hash(b.id + q) * 1.7, b.y + 0.15 + G.hash(b.id * 3 + q) * 1.7); sprBall(K, F, 1, 0, -0.4, 0.6, 0.6, FL[q % 4]); } // (a blossom where the god's square is)
      return;
    }
    const pl = b.pl; if (!pl) return; // (not planted yet: the god's field is its soil alone)
    for (let k = 0; k < 9; k++) { const p = pl[k]; if (!p) continue; const P = G.Estates.plantPos(b, k); const F = foot(P[0], P[1]);
      if (p.g < 0) fieldVat(K, F, b); else if (b.type === 'vinhedo') fieldVine(K, F, p); else fieldPlant(K, F, b, k, p); }
  }
  // the estate from afar (B3.farGeo): each tree's crown as one round where the near crown is — its rounds' bounds on the
  // picture, px [middle x, middle y, half width, half height] at the tree's scale — on its trunk [px high, px half wide, tone];
  // each vine's leaves as one hedge between its two stakes; the vat; each skep's dome on its plank, the apiary's flowers; the
  // saplings and the fruit too small to be seen
  const EFAR = { coffee: [0, -6.35, 4.6, 4.9, ['#2e6e34', '#347434', '#2a6a30'], null], banana: [0, -12.5, 13, 6.5, ['#62b040', '#5aa83c', '#6ab846'], [13, 1.15, '#8a9a42']],
    acai: [0.6, -22, 10, 5, ['#3e8a34', '#3e8a34', '#3e8a34'], [22, 0.55, '#7a7058']], date: [0, -18, 12.5, 6, ['#7a9a5a', '#7a9a5a', '#7a9a5a'], [18, 1.1, '#8a7050']],
    incense: [0, -12.5, 5.5, 2.5, ['#8a9a5a', '#7a8e52', '#96a464'], [7, 0.75, '#c8b89a']] };
  for (const kind in ETREE) { const T = ETREE[kind]; let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const [x, y, rx, ry] of T.c) { x0 = Math.min(x0, x + 0.4 - rx); x1 = Math.max(x1, x + 0.4 + rx); y0 = Math.min(y0, y + 0.6 - (ry || rx)); y1 = Math.max(y1, y + 0.6 + (ry || rx)); }
    EFAR[kind] = [(x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, T.pal, [T.t[0], kind === 'olive' ? 1.6 : 0.83 * T.t[1], T.t[2]]]; }
  const ESTATE3 = { pomar: 1, plantacao: 1, vinhedo: 1, apiario: 1 };
  function estateFar(g, b, L) {
    if (!b.built) return; const Z = G.Forma.ZPX; const at = (x, y) => [x * L, W.groundH(x, y) * HM(), y * L];
    const ball = (F, s, x, y, rx, ry, col) => { const [a, h] = roundOf(rx, ry, s); const p = spx(F, s, x, y); g.put(SH.sph, R3.mat(p[0], p[1], p[2], 0, a * 2, h * 2, a * 2), col); };
    if (b.type === 'apiario') { const k = SKEP3; for (let q = 0; q < 4; q++) { const F = at(b.x + 0.5 + (q % 2), b.y + 0.5 + Math.floor(q / 2)); g.pat = PAT.beam; g.put(SH.box, R3.mat(F[0], F[1] + 1.0 * k / Z, F[2], Math.PI / 4, 8 * k / EPX, 1.4 * k / Z, 0.2), '#6a4a2c');
      g.pat = PAT.wicker; g.put(SH.sph, R3.mat(F[0], F[1] + (2.4 + 3.7) * k / Z, F[2], 0, 7.2 * k / EPX, 7.4 * k / Z, 7.2 * k / EPX), '#d8b062'); } g.pat = 0;
      // (its flowers, as near: the god's squares are a good part of an apiary's picture now its skeps are of people's size)
      const FL = ['#f2d05a', '#e86a8a', '#ffffff', '#b88ae8']; const [fa, fh] = roundOf(0.6, 0.6, 1);
      for (let q = 0; q < 16; q++) { const F = at(b.x + 0.15 + G.hash(b.id + q) * 1.7, b.y + 0.15 + G.hash(b.id * 3 + q) * 1.7); const p = spx(F, 1, 0, -0.4); g.put(SH.ico0, R3.mat(p[0], p[1], p[2], 0, fa * 2, fh * 2, fa * 2), FL[q % 4]); }
      return; }
    const pl = b.pl; const cr = G.Estates && G.Estates.CROPS[b.crop]; if (!pl || !cr) return;
    for (let k = 0; k < 9; k++) { const p = pl[k]; if (!p) continue; const P = G.Estates.plantPos(b, k); const F = at(P[0], P[1]);
      if (p.g < 0) { const wine = b.crop === 'grape'; g.put(SH.cyl, R3.mat(F[0], F[1], F[2], 0, (wine ? 7 : 6) / EPX * 2, (wine ? 4.6 : 3.4) / Z, (wine ? 7 : 6) / EPX * 2), wine ? '#6a4a2c' : '#9a958c'); continue; }
      if (b.type === 'vinhedo') { for (const d of [-1.75, 1.75]) { const e = at(P[0] + d / L, P[1]); g.put(SH.box, R3.mat(e[0], e[1], e[2], 0, 0.12, 9 / Z, 0.12), '#6a4a2c'); }
        if (Math.min(1, Math.max(0, p.g)) >= 0.15) g.put(SH.box, R3.mat(F[0], F[1] + 5.2 / Z, F[2], 0, 3.25, 3.6 / Z, 0.2), '#5a8a32'); continue; } // (the leaves' band, 5.2 to 8.8 px up)
      if (cr.fibra && G.Fibra3D) { G.Fibra3D.longe(g, b, k, p); continue; }
      if (p.g < 0.25) continue;
      const E = EFAR[cr.tree]; if (!E) continue; const s = (cr.tree === 'coffee' || cr.tree === 'pepper' || cr.tree === 'incense' ? 0.75 : 0.5) * (0.45 + 0.55 * Math.min(1, p.g));
      if (E[5]) { const r = E[5][1] * s / EPX; g.put(SH.cyl, R3.mat(F[0], F[1], F[2], 0, 2 * r, E[5][0] * s / Z, 2 * r), E[5][2]); }
      const pc = E[4][(b.id + k) % 3]; ball(F, s, E[0], E[1], E[2], E[3], Array.isArray(pc) ? pc[0] : pc); }
  }
  // (what of an estate the 3D shows, for B3.sig: its crop, each plant's stage — a sapling, or its tree a twentieth of its growth
  // at a time —, the fruit it shows and the jars by its vat)
  B3.estateSig = function (b) {
    if (!b.built || !b.pl) return b.built ? 1 : 0;
    let s = (b.crop || '').length * 31; const cr = G.Estates && G.Estates.CROPS[b.crop]; const FR = cr && G.Art && G.Art.FRUITS && G.Art.FRUITS[cr.tree];
    for (let k = 0; k < b.pl.length; k++) { const p = b.pl[k]; const st = p.g < 0 ? 99 : Math.floor(Math.min(1, p.g) * 20); const fr = p.f > 0.2 ? (FR ? Math.max(1, Math.round(FR.at.length * Math.min(1, p.f / 3))) + (p.f >= 1.5 ? 50 : 0) : Math.round(Math.min(3, p.f) * 1.7) + (p.f >= 1 ? 50 : 0)) : 0;
      s = (s * 7 + st * 13 + fr * 17 + k) | 0; }
    return (s + ((b.must || 0) > 0 ? 3 : 0) + Math.min(3, Math.floor((b.inv && (b.inv.vinho || b.inv.azeite)) || 0)) * 5) | 0;
  };

  // ------------------------------ walls, gates, aqueducts ------------------------------
  // the stones of one wall tile, as boxes [x, base, z, width, height, depth, colour] (metres): the drawing puts them,
  // the camera asks them — one shape for both, so the eye goes through a gate's passage the body walks through
  function wallBoxes(x, y) {
    const S = G.S; const L = TL(); const H = HM(); const i = y * N + x; const w = S.wall[i]; if (!w || w === 3) return null;
    const gy = W.hAt(x + 0.5, y + 0.5) * H; const col = '#9a948a'; const out = [];
    const nb = (dx, dy) => W.inb(x + dx, y + dy) && S.wall[(y + dy) * N + x + dx] && S.wall[(y + dy) * N + x + dx] !== 3;
    const E = nb(1, 0), Wn = nb(-1, 0), S2 = nb(0, 1), Nn = nb(0, -1);
    const cx = (x + 0.5) * L, cz = (y + 0.5) * L;
    if (w === 2 || w === 4) {
      // a gate: two piers, the lintel, the doors (shut, or open against the walls)
      const alongX = E || Wn;
      for (const s of [-1, 1]) out.push([cx + (alongX ? s * 1.5 : 0), gy - 0.5, cz + (alongX ? 0 : s * 1.5), alongX ? 1 : 1.8, 7, alongX ? 1.8 : 1, col]);
      out.push([cx, gy + 4.6, cz, alongX ? 4 : 1.8, 1.4, alongX ? 1.8 : 4, col]);
      if (w === 4) out.push([cx, gy, cz, alongX ? 2.2 : 0.3, 4.4, alongX ? 0.3 : 2.2, '#6a4a2c']);
      return out;
    }
    out.push([cx, gy - 0.5, cz, 1.6, 5.5, 1.6, col]);
    if (E) out.push([cx + L / 4, gy - 0.5, cz, L / 2, 5.5, 1.4, col]);
    if (Wn) out.push([cx - L / 4, gy - 0.5, cz, L / 2, 5.5, 1.4, col]);
    if (S2) out.push([cx, gy - 0.5, cz + L / 4, 1.4, 5.5, L / 2, col]);
    if (Nn) out.push([cx, gy - 0.5, cz - L / 4, 1.4, 5.5, L / 2, col]);
    // (the battlements)
    for (let k = 0; k < 2; k++) out.push([cx + (k ? 0.5 : -0.5), gy + 5, cz, 0.5, 0.7, 1.7, '#8a847a']);
    return out;
  }
  function wallsInto(g, x0, y0, n, gq) { // (gq: the water of the chunk, for the aqueducts' channels)
    const S = G.S; const L = TL(); const H = HM();
    for (let y = y0; y < y0 + n; y++) for (let x = x0; x < x0 + n; x++) {
      if (!W.inb(x, y)) continue; const bs = wallBoxes(x, y); if (!bs) continue;
      g.pat = PAT.stone; for (const q of bs) { g.pat = q[6] === '#6a4a2c' ? PAT.plankV : PAT.stone; g.put(SH.box, R3.mat(q[0], q[1], q[2], 0, q[3], q[4], q[5]), q[6]); } g.pat = 0;
    }
    // (the aqueducts: piers along the run at each end of the tile, a round arch of voussoirs between them, the deck over
    // the arches and the water running in its channel on top — in the stone of the people who built it)
    for (const a of S.aqueducts || []) { const P = palOf({ set: a.set }); const col = P.base ? P.base[2] : '#b0a898', deck = P.wl || '#d8d0c0';
      for (let k = 0; k < a.built; k++) {
        const [x, y] = a.tiles[k]; if (x < x0 || y < y0 || x >= x0 + n || y >= y0 + n) continue;
        const i = y * N + x; if (S.occ[i]) { const ob = S.buildings.get(S.occ[i]); if (ob && ob.blocks) continue; }
        const pv = a.tiles[k - 1], nx = a.tiles[k + 1]; const ddx = (nx ? nx[0] : x) - (pv ? pv[0] : x), ddy = (nx ? nx[1] : y) - (pv ? pv[1] : y); const ax = Math.abs(ddx) >= Math.abs(ddy);
        const gy = W.hAt(x + 0.5, y + 0.5) * H; const cx = (x + 0.5) * L, cz = (y + 0.5) * L; const top = 6.2, r = L / 2 - 0.85, spring = top - r - 0.75;
        const at = (u, yy) => (ax ? [cx + u, yy, cz] : [cx, yy, cz + u]); const ry = ax ? 0 : Math.PI / 2;
        g.pat = PAT.stone;
        for (const sd of [-1, 1]) { const p = at(sd * (L / 2 - 0.42), gy - 0.5); g.put(SH.box, R3.mat(p[0], p[1], p[2], ry, 0.84, spring + 0.5, 1.3), col); }
        for (let j = 0; j < 7; j++) { const th = Math.PI * (j + 0.5) / 7; const p = at(Math.cos(th) * r * (ax ? 1 : -1), gy + spring + Math.sin(th) * r); g.put(SH.box, R3.mat(p[0], p[1], p[2], ry, Math.PI * r / 7 + 0.06, 0.6, 1.3, 0, th - Math.PI / 2), col); }
        // (the spandrels over the piers, then the deck)
        for (const sd of [-1, 1]) { const p = at(sd * (L / 2 - 0.5), gy + spring); g.put(SH.box, R3.mat(p[0], p[1], p[2], ry, 1.0, top - spring, 1.3), col); }
        const d = at(0, gy + top); g.put(SH.box, R3.mat(d[0], d[1], d[2], ry, L, 1.1, 1.4), deck);
        // (the water running in the channel between its two kerbs: the water of the chunk, flowing — a quad over the channel's floor)
        g.pat = 0; if (gq) { const wy = gy + top + 1.1 + 0.16, e = 0.43, h0 = L / 2; const A = at(-h0, wy), B = at(h0, wy); const cw = [62, 136, 156], al = 0.6;
          gq.quad(ax ? [[A[0], wy, A[2] - e], [A[0], wy, A[2] + e], [B[0], wy, B[2] + e], [B[0], wy, B[2] - e]] : [[A[0] - e, wy, A[2]], [A[0] - e, wy, B[2]], [A[0] + e, wy, B[2]], [A[0] + e, wy, A[2]]], [cw, cw, cw, cw], [al, al, al, al], [0, 0, 0, 0]);
          g.pat = PAT.slab; const f = at(0, gy + top + 1.1); g.put(SH.box, R3.mat(f[0], f[1], f[2], ry, L, 0.02, 0.86), dim(deck, 0.7)); g.pat = 0; }
        else { const w = at(0, gy + top + 1.1); g.put(SH.box, R3.mat(w[0], w[1], w[2], ry, L, 0.12, 0.8), '#3a8ab0'); }
        g.pat = PAT.stone; for (const sd of [-1, 1]) { const q = at(0, gy + top + 1.1); g.put(SH.box, R3.mat(q[0] + (ax ? 0 : sd * 0.55), q[1], q[2] + (ax ? sd * 0.55 : 0), ry, L, 0.3, 0.25), deck); }
        g.pat = 0;
      } }
  }

  // ------------------------------ a chunk's buildings ------------------------------
  const inChunk = (b, x0, y0, n) => b.x >= x0 && b.y >= y0 && b.x < x0 + n && b.y < y0 + n;
  // ------------------------------ the walks of planks over the mud ------------------------------
  // the streets of the north are walks of planks laid across the way over the mud, as Hedeby's were: on the trodden and the
  // paved ways of a town of the north (the people of the nearest house, within ten tiles), a deck two metres wide down the
  // middle of the tile and out to each road beside it, its planks across the way, each its own width and grey of old oak, a
  // little longer or shorter at its ends, three centimetres over the ground as its mesh is drawn — no flicker, no plank lost
  // under it. Only where the machine carries detail; the bridges are the realm's. Only seen: deckAt gives their top
  const decks = new Map(), deckOf = new Map(); G.worldHooks.push(() => { decks.clear(); deckOf.clear(); });
  // (the near ground as its mesh draws it — realm3d's terrainGeo: a point every half tile, each cell cut from its +x corner
  // to its +y corner — so what lies on it lies on what is seen; Space's, so that the steps before a door and the feet on them
  // read the same)
  const drawnAt = (x, y) => G.Space.drawnAt(x, y);
  const DW = 1.0, DT = 0.06, DUP = 0.03; // (the deck's half width, a plank's thickness, how far its top stands over the ground)
  // (a plank from A to B — the middles of its two ends, on its top — wv across it, t thick under its top)
  function plank(g, A, B, wv, t, col) {
    const v = [0, t, 0], w = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], u = wv;
    const s = (u[1] * v[2] - u[2] * v[1]) * w[0] + (u[2] * v[0] - u[0] * v[2]) * w[1] + (u[0] * v[1] - u[1] * v[0]) * w[2] < 0 ? -1 : 1;
    PM.set(u[0], v[0], w[0] * s, (A[0] + B[0]) / 2, u[1], v[1], w[1] * s, (A[1] + B[1]) / 2 - t, u[2], v[2], w[2] * s, (A[2] + B[2]) / 2, 0, 0, 0, 1); g.put(PLANK || SH.box, PM, col);
  }
  // (a plank laid on the ground as it is drawn: A, B the middles of its ends (world metres, x and z), wd its width, t its
  // thickness — its top DUP over the highest ground under each end, lifted where the ground bulges between them)
  function laid(g, A, B, wd, t, col, up) { // (up: how much higher than that its top stands — a plank on others)
    const L = TL(), dx = B[0] - A[0], dz = B[1] - A[1], l = Math.hypot(dx, dz) || 1; const wv = [-dz / l * wd, 0, dx / l * wd];
    const top = (X, Z) => Math.max(drawnAt(X / L, Z / L), drawnAt((X - wv[0] / 2) / L, (Z - wv[2] / 2) / L), drawnAt((X + wv[0] / 2) / L, (Z + wv[2] / 2) / L)) + DUP + (up || 0);
    let yA = top(A[0], A[1]), yB = top(B[0], B[1]); const lift = Math.max(0, top((A[0] + B[0]) / 2, (A[1] + B[1]) / 2) - (yA + yB) / 2); yA += lift; yB += lift;
    plank(g, [A[0], yA, A[1]], [B[0], yB, B[1]], wv, t, col);
  }
  function walksInto(g, x0, y0, n, reg) {
    const S = G.S, T = G.T, L = TL(); const mine = []; if (reg !== false) deckOf.set(x0 + ',' + y0, mine); // (reg false: the proof's own drawing, nothing kept)
    const near = []; for (const b of S.buildings.values()) { const cx = b.x + b.w / 2, cy = b.y + b.h / 2; if (cx > x0 - 10 && cx < x0 + n + 10 && cy > y0 - 10 && cy < y0 + n + 10) near.push([cx, cy, styleOf(b) === 'nordico']); }
    if (!near.some(q => q[2])) return;
    const road = (x, y) => W.inb(x, y) && S.road[y * N + x] > 0;
    for (let y = y0; y < y0 + n; y++) for (let x = x0; x < x0 + n; x++) {
      if (!W.inb(x, y)) continue; const i = y * N + x; const r = S.road[i]; if (!r || r > 2 || S.type[i] <= T.RIVER || S.occ[i] || S.wall[i]) continue;
      let best = null, bd = 100; for (const q of near) { const d = (q[0] - x - 0.5) ** 2 + (q[1] - y - 0.5) ** 2; if (d < bd) { bd = d; best = q; } } if (!best || !best[2]) continue;
      const E = road(x + 1, y), Wt = road(x - 1, y), So = road(x, y + 1), No = road(x, y - 1);
      if (reg !== false) { decks.set(i, (E ? 1 : 0) | (Wt ? 2 : 0) | (So ? 4 : 0) | (No ? 8 : 0)); mine.push(i); }
      const cx = (x + 0.5) * L, cz = (y + 0.5) * L; const alongX = (E || Wt) && !(So || No) ? true : (So || No) && !(E || Wt) ? false : G.hash(i * 7 + 1) < 0.5;
      // (a run of planks across the way, from a0 to a1 along it from the tile's middle; ax: the way runs along X)
      const run = (ax, a0, a1, k0) => { const m = Math.max(1, Math.round((a1 - a0) / 0.34)), p = (a1 - a0) / m; g.pat = ax ? PAT.beamZ : PAT.beamX;
        for (let k = 0; k < m; k++) { const h = G.hash(i * 131 + k0 + k), h2 = G.hash(i * 37 + k0 + k * 3); const a = a0 + (k + 0.5) * p + (h - 0.5) * 0.03;
          const e0 = -DW - h2 * 0.08, e1 = DW + G.hash(i * 53 + k0 + k) * 0.08; // (each a little longer or shorter at its ends)
          const A = ax ? [cx + a, cz + e0] : [cx + e0, cz + a], B = ax ? [cx + a, cz + e1] : [cx + e1, cz + a];
          laid(g, A, B, p - 0.035, DT, mixc([128, 106, 80], [112, 106, 98], h2 * 0.8).map(c => c * (0.88 + h * 0.2))); } };
      run(alongX, -DW, DW, 0);
      if (E) run(true, DW, L / 2, 20); if (Wt) run(true, -L / 2, -DW, 40); if (So) run(false, DW, L / 2, 60); if (No) run(false, -L / 2, -DW, 80);
    }
    g.pat = 0;
  }
  // (the top of a walk's planks under a point of the world, in metres, or null — for the feet, Space.surface, to stand on)
  B3.deckAt = function (X, Z) {
    const L = TL(), x = X / L, z = Z / L, tx = Math.floor(x), ty = Math.floor(z); if (!W.inb(tx, ty)) return null; const m = decks.get(ty * N + tx); if (m === undefined) return null;
    const lx = X - (tx + 0.5) * L, lz = Z - (ty + 0.5) * L; const inC = Math.abs(lx) <= DW && Math.abs(lz) <= DW;
    const inArm = (Math.abs(lz) <= DW && ((lx > DW && (m & 1)) || (lx < -DW && (m & 2)))) || (Math.abs(lx) <= DW && ((lz > DW && (m & 4)) || (lz < -DW && (m & 8))));
    return inC || inArm ? drawnAt(x, z) + DUP : null;
  };
  // (how far round the body the near houses keep their finest form — the iron, the pieces made in Blender, what lies about
  // them: 35 m × the preset's lod (Realm.Q().lod; all the near ones where the preset has none), a chunk at a time by its nearest edge. Once
  // fine it stays so until the body is 8 m further: walking along a chunk's edge does not draw it again and again. Only seen)
  const fineOf = new Map(); G.worldHooks.push(() => fineOf.clear());
  // (what a chunk draws reaches past its edge: a building is drawn whole by the chunk of its corner, and a monument of 10 or 13
  // tiles runs into the next ones — the chunk's tiles and its buildings' lots, in tiles, [x0, y0, x1, y1])
  function reachOf(x0, y0, n) {
    let x1 = x0 + n, y1 = y0 + n;
    for (const b of G.S.buildings.values()) if (inChunk(b, x0, y0, n)) { if (b.x + b.w > x1) x1 = b.x + b.w; if (b.y + b.h > y1) y1 = b.y + b.h; }
    return [x0, y0, x1, y1];
  }
  B3.reachOf = reachOf; // (for the proofs)
  function fineAt(x0, y0, n) {
    const q = R3 && R3.Q ? R3.Q() : null; if (!q || !q.detail) return false;
    const f = G.Possess && G.Possess.body && G.Possess.body(); if (!f || q.lod === undefined) return true; // (no body, or a preset without lod: every near picture fine, as before)
    // (by the nearest edge of all it draws: beside the far end of the Colosseum, whose corner is in the chunk before, the
    // monument is fine — reckoned by the chunk's own tiles it was coarse there, 36 m from them at the medium quality)
    const L = TL(), X = f.x * L, Z = f.y * L, D = 35 * q.lod; const key = x0 + ',' + y0; const r = reachOf(x0, y0, n);
    const d = Math.hypot(Math.max(r[0] * L - X, 0, X - r[2] * L), Math.max(r[1] * L - Z, 0, Z - r[3] * L));
    const now = fineOf.get(key) ? d < D + 8 : d < D; fineOf.set(key, now); return now;
  }
  B3.fineAt = fineAt; // (for the proofs)
  B3.sig = function (x0, y0, n) {
    let s = 0; const fine = fineAt(x0, y0, n);
    // (and the trees about the steps its doors run on into the street: the steps go round a tree come, and back where it went —
    // Space.doorFlight, L-197)
    for (const b of G.S.buildings.values()) { if (!inChunk(b, x0, y0, n)) continue; s = (s * 31 + b.id * 7 + (b.built ? 1 : 0) + Math.floor((b.progress || 0) * 5) * 3 + Math.floor((b.hp / (b.maxHp || 1)) * 4) * 11 + (b.type === 'salina' && b.salt ? b.salt.reduce((a, q, k) => a + Math.floor(q * 2) * (k + 3), 0) * 13 : 0) + (b.crops ? b.crops.reduce((a, c) => a + c.s + Math.floor((c.g || 0) * 3), 0) : 0) * 13 + (ESTATE3[b.type] ? B3.estateSig(b) * 41 : 0) + (b.graves ? b.graves.length : 0) * 17 + B3.shellSig(b) * 19 + G.Space.treeSig(b) * 37) | 0;
      // (a store's heaps are its people's stock: drawn again, where they are drawn — fine, in its yard —, when a count of them
      // changes; a store drawn from its plan shows its stock inside, in its keeping pieces — Build3D.fillOf —, and heaps only
      // where its lot leaves a yard beside its walls: Props3D.yardOf)
      if (fine && b.built && G.Props3D && G.Props3D.shows && G.Props3D.shows(b) && G.Props3D.yardOf(b)) { const p = G.Props3D.piles(b); s = (s * 7 + p[0] * 19 + p[1] * 23 + p[2] * 29) | 0; }
      // (its wear and what lies about it are the world's — G.Atmos: drawn again when a step of them is crossed; what lies
      // about it, only where its picture has room for things — one drawn from its plan fills its lot: Props3D.yardOf)
      if (b.built && G.Atmos && G.Atmos.sig) s = (s * 5 + G.Atmos.sig(b, !!formOf(b), !fine || !(G.Props3D && G.Props3D.yardOf && G.Props3D.yardOf(b))) * 43) | 0;
      if (G.Fachada3D) s = (s + G.Fachada3D.codigo(b) * 37) | 0; // (what a noble front takes over it)
      if (b.built && LAR[b.type]) s = (s + ferroSig(b) * 47) | 0; } // (and the metal of its hinges and grilles, the day its people learn it: D-1536c)
    // (the arches standing in this chunk: one built across the map does not change it)
    for (const a of G.S.aqueducts || []) for (let k = 0; k < a.built; k++) { const t = a.tiles[k]; if (t[0] >= x0 && t[1] >= y0 && t[0] < x0 + n && t[1] < y0 + n) s = (s + (k + 1) * 23 + (a.dead ? 5 : 0)) | 0; }
    // (a chunk with buildings or ways the body comes near is drawn again, finer — its walks of planks too; one without has
    // nothing to make finer)
    let rd = s !== 0; if (!rd) { const S = G.S; for (let y = y0; y < y0 + n && !rd; y++) for (let x = x0; x < x0 + n; x++) if (W.inb(x, y) && S.road[y * N + x]) { rd = true; break; } }
    return rd ? (s * 3 + (fine ? 1 : 0)) | 0 : 0;
  };
  B3.nearGeo = function (x0, y0, n) {
    const g = R3.Geo(), gw = R3.Geo(), gp = R3.Geo(), gq = R3.WGeo();
    const ck = x0 + ',' + y0; for (const id of litOf.get(ck) || []) B3.lamps.delete(id); const lit = []; litOf.set(ck, lit); const fine = fineAt(x0, y0, n); const panes = [];
    for (const b of G.S.buildings.values()) {
      if (!inChunk(b, x0, y0, n)) continue;
      const K = kit(g, b, gp, gq, fine); const n0 = g.p.length; K.lit = []; const w0 = gw.p.length / 3;
      draw(g, gw, K, true);
      if (gw.p.length / 3 > w0) panes.push(b.id, w0, gw.p.length / 3); // (its panes among the chunk's: lit by who is awake in it)
      if (K.lit.length) { const L = K.lit, m = Math.min(8, L.length); B3.lamps.set(b.id, Array.from({ length: m }, (_, i) => L[Math.floor(i * L.length / m)])); lit.push(b.id); } // (eight at most, spread round it)
      // (how high it really stands, for the eye that must not go into its roof)
      let top = -1e9; for (let k = n0 + 1; k < g.p.length; k += 3) if (g.p[k] > top) top = g.p[k]; if (G.Fachada3D && G.Fachada3D.codigo(b)) top = Math.max(top, B3.tops.get(b.id) || -1e9); if (top > -1e9) B3.tops.set(b.id, top); // (a roof the noble front draws is there all the same)
      if (G.Fachada3D) G.Fachada3D.desenhou(b); // (the picture without what the noble front takes: it goes in now)
    }
    for (const i of deckOf.get(ck) || []) decks.delete(i); deckOf.delete(ck); if (fine) walksInto(g, x0, y0, n);
    g.ao = (X, Z) => W.hAt(X / TL(), Z / TL()) * HM();
    wallsInto(g, x0, y0, n, gq);
    const glassGeo = gw.empty ? null : gw.build(); if (glassGeo) litGeo(glassGeo, panes);
    return { solid: g.empty ? null : g.build(true), glass: glassGeo, plants: gp.empty ? null : gp.build(), water: gq.empty ? null : gq.build() };
  };
  // a yard from afar (B2d), from the shell alone: its floor on the plinth's top with its edge down to the ground, the fence's
  // runs (the plan's walls of kind 'cerca', whole: from afar the gate is one with them), what stands in it as blocks — the
  // kiln its ring of stone and its dome of clay, as near
  function farYard(g, b, Sh, P, y0, L) {
    const Y = Sh.shell.yard, l = Sh.levels.find(q => q.lv === (Y.lv || 0)) || Sh.levels[0], fy = y0 + (l ? l.y : 0), X0 = b.x * L, Z0 = b.y * L, r = Y.r; const st = styleOf(b);
    g.pat = PAT.soil; g.put(SH.box, R3.mat(X0 + (r[0] + r[2]) / 2, y0 - 0.3, Z0 + (r[1] + r[3]) / 2, 0, r[2] - r[0], fy - y0 + 0.3, r[3] - r[1]), [164, 138, 104]);
    const wc = st === 'nordico' ? [130, 108, 78] : st === 'egipcio' || st === 'grego' || st === 'asteca' ? (P.wl || '#efe2c4') : ((P.base && P.base[1]) || '#6f6a60');
    g.pat = PAT[st === 'nordico' ? 'bark' : st === 'egipcio' ? 'mud' : st === 'grego' || st === 'asteca' ? 'plaster' : 'stone'];
    for (const w of Sh.walls) {
      if (w.kind !== 'cerca' || w.lv !== (Y.lv || 0)) continue; const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], len = Math.hypot(dx, dz); if (len < 0.05) continue;
      g.put(SH.box, R3.mat(X0 + (w.a[0] + w.b[0]) / 2, fy, Z0 + (w.a[1] + w.b[1]) / 2, -Math.atan2(dz, dx), len, w.h, w.t), wc);
    }
    g.pat = 0;
    for (const it of Sh.yard || []) {
      const q = it.r, cx = X0 + (q[0] + q[2]) / 2, cz = Z0 + (q[1] + q[3]) / 2, sx = q[2] - q[0], sz = q[3] - q[1]; if (!(it.h > 0.08)) continue;
      if (it.kind === 'forno-olaria') { g.put(SH.cyl, R3.mat(cx, fy, cz, 0, sx * 0.97, it.h * 0.32, sz * 0.97), ISTONE); g.put(SH.sph, R3.mat(cx, fy + it.h * 0.5, cz, 0, sx * 0.92, it.h, sz * 0.92), ICLAY); }
      else g.put(SH.box, R3.mat(cx, fy, cz, 0, sx, it.h, sz), it.kind === 'pilha-tijolos' ? [184, 104, 58] : it.kind === 'tanque-barro' ? ICLAY : IWOOD);
    }
  }
  // the far picture: a block and a roof for each house, the height of what it is
  B3.farGeo = function (x0, y0, n) {
    const g = R3.Geo(); const L = TL();
    for (const b of G.S.buildings.values()) {
      if (!inChunk(b, x0, y0, n)) continue;
      // (a building with a form: its masses, as the form has them — the drum, the pyramid, the levels, the roof —; with a plan
      // too, the form all the same: what is seen is the form, D-093)
      // (turned as near: to its plan's side — formSide —, the world's door only where it has no shell)
      const Fm = b.built && B3.byForm(b) && formOf(b); if (Fm) { massInto(g, b, Fm, formSide(b, B3.shellOf(b))); continue; }
      const P = palOf(b); const Sh = B3.shellOf(b);
      if (Sh && Sh.shell.kind !== 'round') { const sh = Sh.shell, R = sh.r; const y0 = G.Space.plinth(b).y0; const X = b.x * L + (R[0] + R[2]) / 2, Z = b.y * L + (R[1] + R[3]) / 2; const st = stuff(b); const rk = ROOFK[sh.roof && sh.roof.kind] || P.kind;
        g.pat = PAT[OUTPAT[sh.mat] || 'plaster']; g.put(SH.box, R3.mat(X, y0 - 0.3, Z, 0, R[2] - R[0], sh.eave + 0.3, R[3] - R[1]), P.wl || '#efe2c4');
        if (rk !== 'flat' && sh.roof && sh.roof.h > 0) { const az = sh.roof.along === 'z'; const rc = rk === 'thatch' ? ((P.thatch && P.thatch[0]) || '#c8a85a') : rk === 'turf' ? mixc(calm((P.roof && P.roof[0]) || '#71903f', 0.66, 0.86), [114, 108, 70], hvOf(b, 3) * 0.42) : (P.roof && P.roof[0]) || '#b85a3c';
          g.pat = PAT[rk === 'turf' ? 'turf' : rk === 'thatch' ? 'thatch' : st.tile]; g.put(SH.gable, R3.mat(X, y0 + sh.eave, Z, az ? Math.PI / 2 : 0, (az ? R[3] - R[1] : R[2] - R[0]) + 0.84, sh.roof.h, (az ? R[2] - R[0] : R[3] - R[1]) + 0.84), rc); }
        // (the room on a terrace, as near — its walls and its roof of reed —; a home's wind-catcher and awning over its flat
        // roof, as near: Forma.deck)
        const rm = sh.roof && sh.roof.room, tl = rk === 'flat' && rm && rm.r && Sh.levels.find(l => l.kind === 'terraco');
        if (tl) { g.pat = PAT[OUTPAT[sh.mat] || 'plaster']; g.put(SH.box, R3.mat(b.x * L + (rm.r[0] + rm.r[2]) / 2, y0 + tl.y, b.y * L + (rm.r[1] + rm.r[3]) / 2, 0, rm.r[2] - rm.r[0], rm.h + 0.14, rm.r[3] - rm.r[1]), P.wl || '#efe2c4'); }
        if (rk === 'flat' && DECKED[b.type] && Sh.entrance && G.Forma) { const yt = y0 + sh.eave + 0.25; const dk = G.Forma.deck(R, Sh.entrance.side, b.w * L, styleOf(b), G.Forma.lived(Sh)); g.pat = 0;
          for (const it of dk.items) { const ax = Math.abs(dk.across[0]) > 0.5; if (it.k === 'torre') g.put(SH.box, R3.mat(b.x * L + it.x, yt, b.y * L + it.z, 0, it.w, it.h, it.w), P.wl || '#efe2c4');
            else if (it.k === 'toldo') g.put(SH.box, R3.mat(b.x * L + it.x, yt + it.h1, b.y * L + it.z, 0, ax ? it.w : it.d, it.h - it.h1 + 0.05, ax ? it.d : it.w), '#e8e0c8'); } }
        // (a yard before the roofed part — the pottery's, the tavern's: B2d —, as near and as the god draws it)
        if (sh.yard) farYard(g, b, Sh, P, y0, L);
        g.pat = 0; continue; }
      // (an estate from afar: its crowns, its hedges of vines, its vat, its skeps — as near, in their simplest rounds; it had a
      // house's block and roof, T-150)
      if (ESTATE3[b.type]) { estateFar(g, b, L); continue; }
      // (the salt pans from afar: their nine pans flat on the ground in the brine's colour, as the near picture lays them)
      if (b.type === 'salina' && b.built) { const X = (b.x + b.w / 2) * L, Z = (b.y + b.h / 2) * L, Y = W.maxH(b.x, b.y, b.w, b.h) * HM(); g.pat = 0; g.put(SH.box, R3.mat(X, Y - 0.1, Z, 0, b.w * L - 0.32, 0.22, b.h * L - 0.32), [170, 196, 204]); continue; }
      // (a house being extended over its family — L-371 —: the old one, whole, as near)
      const h = (HEIGHT[!b.built && b.upgradeFrom ? b.upgradeFrom : b.type] || 5) * (b.built || b.upgradeFrom ? 1 : 0.4); if (h < 1.5) continue;
      const X = (b.x + b.w / 2) * L, Z = (b.y + b.h / 2) * L, Y = W.maxH(b.x, b.y, b.w, b.h) * HM();
      const st = stuff(b); const flat = P.kind === 'flat';
      g.pat = PAT[st.wall === 'frame' ? 'plaster' : st.wall]; g.put(SH.box, R3.mat(X, Y - 0.3, Z, 0, b.w * L * 0.85, h * (flat ? 0.95 : 0.6), b.h * L * 0.85), P.wl || '#efe2c4');
      // (a turf roof in the same calm green as its near picture, its own by its age)
      const rc = P.kind === 'thatch' ? ((P.thatch && P.thatch[0]) || '#c8a85a') : P.kind === 'turf' ? mixc(calm((P.roof && P.roof[0]) || '#71903f', 0.66, 0.86), [114, 108, 70], hvOf(b, 3) * 0.42) : (P.roof && P.roof[0]) || '#b85a3c';
      // (the ridge the way the near picture turns it: a longhouse on a square lot along the wall with its door)
      let ax = b.w >= b.h; if (P.kind === 'turf' && b.w === b.h && b.built) ax = ridgeX(b, doorSide(b));
      if (!flat) { g.pat = PAT[P.kind === 'turf' ? 'turf' : P.kind === 'thatch' ? 'thatch' : st.tile]; g.put(SH.gable, R3.mat(X, Y + h * 0.6 - 0.3, Z, ax ? 0 : Math.PI / 2, (b.w >= b.h ? b.w : b.h) * L * 0.95, h * 0.5, (b.w >= b.h ? b.h : b.w) * L * 0.95), rc); }
      g.pat = 0;
    }
    return g.empty ? null : g.build(true);
  };
  // the box a building's 3D body fills, in metres (the tests ask: does it stand where the world says, on the ground?)
  // — the building itself; what lies about it is Props3D's, asked by its own check
  // ------------------------------ the inside: the plan of G.Interiors, drawn ------------------------------
  // the inside of a building from its plan — the storeys' floors and ceilings, the walls' inner faces with their doors and
  // windows cut through them (and the reveals), the partitions whole, the stairs, the ladders and the steps, the roof seen
  // from under it, the furniture by its kind — in the plan's own metres (from the lot's corner; y = 0 the plinth's top: the
  // kit's frame), so the body walks on what it sees. Only the inside: the outer faces are the outside's (its chunk draws
  // them), and what is drawn here faces in. Pure: the plan in, the geometry out — it never changes the world nor draws on
  // the dice (the same plan, the same picture). The doors' leaves come apart, each to turn on its hinge as the world has it.
  //   → { lv: {storey: Geo}, roof: Geo, leaf: [{ id, lv, at: the hinge's foot [X, Y, Z], yaw: shut, swing: ±1 the turn that
  //     opens it into its room, w, h, g: Geo in its own frame }], hatch: [{ id: the stair's, lv, at: the hinge [X, Y, Z], yaw,
  //     w, d, g }] (the lids over the stairs' holes: shut, they are floor — Interiors' HATCH —; one opens a lid by turning it
  //     up about its hinge, rotation.x = −angle after yaw), item: {id: [storey, from, to] its points in the storey's Geo},
  //     light: [[X, Y, Z, k]] its fires, cut: the inner room where the outside's own faces are not drawn while the inside
  //     is, box: all of it, tris }
  const INMAT = { tabua: ['plankH', [146, 114, 80]], taipa: ['mud', [178, 146, 110]], adobe: ['mud', [192, 164, 124]], 'adobe-caiado': ['whitewash', [236, 230, 216]],
    'adobe-estuque': ['stucco', [222, 208, 180]], reboco: ['plaster', [222, 213, 196]], 'pau-a-pique': ['mud', [170, 144, 110]], pedra: ['stone', [158, 152, 142]], enxaimel: ['frame', [230, 222, 205]] };
  const inMat = m => INMAT[m] || INMAT.reboco;
  // the room's face of a wall (D-703): its stuff finished as a room is — the plaster and the mud plastered smooth and washed with
  // lime (never the courses of bricks of the outside: the Egyptian tavern showed its adobe's bricks inside), the planks, the
  // stone, the half-timber —, a little of its people's own white; and the band at its foot (the dado, painted where the wall is
  // plaster: Pompeii's red, the Greek's, Egypt's dark band, the Aztec's red; the mud house's, its foot plastered again in earth),
  // the frieze along it in the rooms that show their wealth, and the dark line where it meets the floor
  const INNER = { tabua: ['plankV', [148, 112, 78]], taipa: ['caiado', [204, 182, 150], 1], adobe: ['caiado', [214, 194, 160], 1], 'adobe-caiado': ['caiado', [238, 232, 218]],
    'adobe-estuque': ['caiado', [234, 226, 206]], reboco: ['caiado', [232, 224, 206]], 'pau-a-pique': ['caiado', [198, 176, 144], 1], pedra: ['stone', [158, 152, 142]], enxaimel: ['frame', [230, 222, 205]] };
  const WHITE = { grego: [1.02, 1.02, 1.03], romano: [1.0, 0.97, 0.9], egipcio: [1.0, 0.96, 0.88], asteca: [1.02, 1.0, 0.97], classico: [1.0, 0.98, 0.93], nordico: [1, 1, 1] };
  const DADO = { romano: { h: 0.95, col: [150, 56, 42] }, grego: { h: 0.85, col: [128, 58, 44] }, egipcio: { h: 0.45, col: [66, 70, 78] }, asteca: { h: 0.6, col: [168, 62, 46] }, classico: { h: 0.7, col: [138, 104, 72] } };
  const FRISO = { romano: [176, 66, 48], grego: [58, 86, 128], egipcio: [46, 112, 122], asteca: [44, 128, 112], classico: [150, 108, 58] };
  // (the buildings that show their wealth inside: the seats of who rules, the temples, the halls of the town, the tavern, the rich house)
  const SHOWN = { palacio: 1, paco: 1, grande_palacio: 1, palacio_colossal: 1, temple: 1, biblioteca: 1, banhos: 1, administracao: 1, coletoria: 1, taverna: 1 };
  const NOBLE = { palacio: 1, paco: 1, grande_palacio: 1, palacio_colossal: 1, temple: 1, biblioteca: 1, banhos: 1, administracao: 1, coletoria: 1 };
  const richOf = b => b.type === 'house' && b.w > 1; // (the rich house: the house of the greater step — D-177)
  B3.shownIn = b => !!(SHOWN[b.type] || richOf(b));
  // (the shell by its people's hand — G.Casca3D, D-1530 —: every building but the halls of who rules, of the gods and of the town, whose rooms
  // are the noble material's. Its purse is G.Atmos.rich and nothing else (one account: rules 673, 941); how worn it is, the care of its street
  // and its years, G.Atmos.wear; the hand, the building's own id. K.casca keeps them while it is drawn. trato 0: who has nothing, a shack)
  const NUA = { celeiro: 1, armazem: 1, storehouse: 1, mina: 1, estabulo: 1, curral: 1 }; // (the stores of the town: limed, or mud, and nobody paints a band there)
  function cascaOf(K) {
    if (K.casca !== undefined) return K.casca; const b = K.b, CA = G.Casca3D; if (!CA || NOBLE[b.type]) return (K.casca = null);
    const w = b.built ? wornBy(b) : null, rico = G.Atmos && G.Atmos.rich ? G.Atmos.rich(b) : 1;
    return (K.casca = { trato: b.type === 'barraco' ? 0 : 1 + G.clamp(rico | 0, 0, 2), gasto: Math.round((w ? w.grime : hv0(b, 3) * 0.6) * 3), mao: Math.floor(hv0(b, 11) * 8) });
  }
  // (y: the floor of the wall's storey, in the kit's metres; h: how high that room is — neither: a face over the eaves, a gable's, where no band goes)
  function innerMat(K, m, y, h) {
    const f = INNER[m] || INNER.reboco; const t = WHITE[K.st] || WHITE.classico; const C0 = cascaOf(K);
    if (C0 && (f[0] === 'caiado' || f[0] === 'plankV')) { const st = C0.trato && f[0] === 'plankV' ? 'nordico' : C0.trato && K.st === 'nordico' ? 'classico' : K.st, tr = f[0] === 'plankV' && K.st !== 'nordico' ? Math.min(C0.trato, 1) : C0.trato; // (boards are the north's; a wall of mud in the north, the plain limed one)
      return [G.Casca3D.parede(st, { y0: K.y0 + (y || 0) + FLOOR_UP, h: h > 0 && !NUA[K.b.type] ? h : 0, trato: tr, gasto: C0.gasto, mao: C0.mao }), G.Casca3D.cor(st, tr), !!f[2], 1]; }
    return [f[0], f[0] === 'caiado' ? [f[1][0] * t[0], f[1][1] * t[1], f[1][2] * t[2]] : f[1], !!f[2]];
  }
  // (the underside of what is over a room, and the joists under it, as its people lays them: G.Casca3D.teto and C.VIGAS, D-1533. alongX: the joists run along X. Over a hall of the noble
  // material, boards and squared beams, as ever)
  function tetoOf(K, alongX, st) { const C0 = cascaOf(K); return C0 ? G.Casca3D.teto(st || (G.Casca3D.VIGAS[K.st] ? K.st : 'classico'), { ao: alongX ? 0 : 1, trato: C0.trato, gasto: C0.gasto, mao: C0.mao }) : 'tabuado'; }
  function vigasOf(K) { return cascaOf(K) ? G.Casca3D.VIGAS[K.st] || G.Casca3D.VIGAS.classico : null; }
  // (the bands of a room's wall face: [from, to, colour, pattern] up from its storey's floor)
  function bandsOf(K, m, H) {
    const f = INNER[m] || INNER.reboco; if (f[0] !== 'caiado') return [];
    const [, col, mud, feita] = innerMat(K, m); const out = feita ? [] : [[0, 0.035, dim(col, 0.5), 'caiado']]; // (feita: its bands are in its own coats — Casca3D —, and only the frieze is laid over it)
    const d = feita ? null : mud ? { h: 0.5, col: dim(col, 0.78) } : DADO[K.st]; if (d) { const h = Math.min(d.h, H * 0.4); out.push([0.035, h, d.col, 'caiado'], [h, h + 0.03, dim(d.col, 0.55), 'caiado']); }
    const f0 = FRISO[K.st], fc = f0 && LAR[K.b.type] ? terra(f0, K.st, hv0(K.b, 861)) : f0; if (fc && !mud && B3.shownIn(K.b) && H >= 2.4) { const fy = Math.min(1.95, H - 0.62); out.push([fy, fy + 0.26, fc, 'friso']); }
    return out;
  }
  const IWOOD = [132, 98, 66], IDARK = [98, 72, 48], ILINEN = [224, 216, 198], ISTRAW = [198, 174, 112], IIRON = [54, 52, 50], ICLAY = [178, 106, 68], ISTONE = [152, 146, 136], IASH = [72, 66, 62], ICARVAO = [52, 45, 41], IWOOL = [160, 116, 82];
  // (ICARVAO: the coals of a hearth are painted dead, black under their ash. What glows in it is drawn by the fire, while the world has it burning — G.Luz3D's bed and its tongues —: painted orange, a cold hearth glowed all night, L-2902)
  // the metal of a pot, a brazier, a lamp's stand is the one the people has — iron, bronze —; who has neither has them of clay (cx.look: Movel3D.look; told nothing, iron): the colour and the pattern
  const FERRO = cx => { const m = cx && cx.look ? cx.look.metal : 'ferro'; return m === 'ferro' ? [IIRON, 'iron'] : m ? [[132, 96, 54], 'iron'] : [dim(ICLAY, 0.82), 'mud']; };
  const IGOLD = [196, 160, 78], IRUG = [146, 64, 50], IWATER = [72, 126, 144];
  const ICEIL = [168, 134, 96]; // (the boards of a ceiling: a paler wood than the walls' and the furniture's — the planes of a room part, D-703) // (the god's image and the chief's seat; a prayer mat; the water of a pool, a tub, a fountain)
  const UP = [0, 1, 0], DOWN = [0, -1, 0];
  const FLOOR_UP = 0.012; // (a floor a hair over the plinth's top it lies on: the two faces never fight)
  const PANE = 0.024; // (half what a window's pane takes of its wall's middle: the inside's half of the opening starts that far past it)
  // (what a storey's floor is: boards over a room below and in a loft, flags in the stone towns, beaten earth on the ground)
  // (D-703: the beaten earth of a house swept smooth — no more the ploughed land's clods, stretched —, the boards over a room, the
  // fired tiles, the flags of the halls without the street's grass in their joints, the Roman's mosaic where a house shows its
  // wealth; each people its own: their colour is the mean the picture keeps)
  const FLOOR = {
    romano: { noble: ['mosaico', [222, 216, 202]], mid: ['lajota', [180, 104, 70]], low: ['terra', [150, 124, 96]] },
    grego: { noble: ['mosaico', [214, 206, 190]], mid: ['lajes', [180, 170, 150]], low: ['terra', [160, 134, 104]] },
    egipcio: { noble: ['lajes', [206, 194, 172]], mid: ['terra', [172, 142, 106]], low: ['terra', [164, 134, 100]] },
    asteca: { noble: ['lajes', [208, 200, 186]], mid: ['terra', [156, 124, 94]], low: ['terra', [150, 118, 90]] },
    classico: { noble: ['lajes', [178, 170, 152]], mid: ['lajota', [176, 102, 70]], low: ['terra', [146, 120, 92]] },
    nordico: { noble: ['tabuado', [136, 104, 72]], mid: ['terra', [112, 92, 70]], low: ['terra', [106, 88, 68]] },
  };
  // (beaten earth is laid by the same hands as the walls — G.Casca3D.chao —, also in the cellar of a palace: nobody asks for its photograph any more, and the big one left the page — D-1537)
  function floorMat(K, l) { const q = floorOf(K, l); if (q[0] !== 'terra' || !G.Casca3D) return q; const C0 = cascaOf(K) || { gasto: 0, mao: Math.floor(hv0(K.b, 11) * 8) }; return [G.Casca3D.chao({ gasto: C0.gasto, mao: C0.mao }), q[1]]; }
  function floorOf(K, l) {
    if (l.kind === 'terraco') return ['lajes', [204, 190, 164]];
    if (l.lv > 0 || l.kind === 'jirau' || l.kind === 'elevado') return ['tabuado', [150, 114, 80]];
    if (l.kind === 'porao') return ['terra', [118, 98, 76]];
    const F = FLOOR[K.st] || FLOOR.classico; return NOBLE[K.b.type] || richOf(K.b) ? F.noble : K.b.type === 'taverna' ? F.mid : F.low;
  }
  // (a rectangle less the holes in it: the pieces left, cut along the holes' edges, each row's run of pieces joined)
  function cutRect(R, holes) {
    const hs = holes.filter(h => h[0] < R[2] - 1e-4 && h[2] > R[0] + 1e-4 && h[1] < R[3] - 1e-4 && h[3] > R[1] + 1e-4); if (!hs.length) return [R];
    const xs = [R[0], R[2]], zs = [R[1], R[3]];
    for (const h of hs) { for (const x of [h[0], h[2]]) if (x > R[0] && x < R[2]) xs.push(x); for (const z of [h[1], h[3]]) if (z > R[1] && z < R[3]) zs.push(z); }
    xs.sort((a, b) => a - b); zs.sort((a, b) => a - b); const out = [];
    for (let j = 0; j + 1 < zs.length; j++) {
      if (zs[j + 1] - zs[j] < 1e-4) continue; let run = null;
      for (let i = 0; i + 1 < xs.length; i++) {
        if (xs[i + 1] - xs[i] < 1e-4) continue; const cx = (xs[i] + xs[i + 1]) / 2, cz = (zs[j] + zs[j + 1]) / 2;
        if (hs.some(h => cx > h[0] && cx < h[2] && cz > h[1] && cz < h[3])) { run = null; continue; }
        if (run) run[2] = xs[i + 1]; else out.push(run = [xs[i], zs[j], xs[i + 1], zs[j + 1]]);
      }
    }
    return out;
  }
  const clipR = (r, A) => { const o = [Math.max(r[0], A[0]), Math.max(r[1], A[1]), Math.min(r[2], A[2]), Math.min(r[3], A[3])]; return o[2] - o[0] > 1e-3 && o[3] - o[1] > 1e-3 ? o : null; };
  // (a level face over a rectangle at height y, seen from above (1) or from under it (-1))
  const flatQ = (K, R, y, col, dir) => K.quad([R[0], y, R[1]], [R[2], y, R[1]], [R[2], y, R[3]], [R[0], y, R[3]], col, dir > 0 ? UP : DOWN);
  // (a floor in squares of half a metre: the shade where it meets the walls and the pieces needs its points there — D-705)
  const flatUp = (K, R, y, col) => { const nx = Math.max(1, Math.ceil((R[2] - R[0]) / 0.5)), nz = Math.max(1, Math.ceil((R[3] - R[1]) / 0.5));
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const x0 = R[0] + (R[2] - R[0]) * i / nx, x1 = R[0] + (R[2] - R[0]) * (i + 1) / nx, z0 = R[1] + (R[3] - R[1]) * j / nz, z1 = R[1] + (R[3] - R[1]) * (j + 1) / nz; K.quad([x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1], col, UP); } };
  // the shade where things touch in a room (D-705), at a point of the inside (the world's metres) and its normal: the foot of a wall
  // darker toward the floor, a corner darker than a wall's middle, the floor darker by the walls and under and round the pieces —
  // read from the plan's grid. Pure: the plan in, a number out
  function aoIn(plan, K) {
    const g = plan.grid; if (!g || !g.lv) return null; const C = G.Interiors.CELL, n = g.n, cs = g.cs; const lvs = plan.levels.slice().sort((a, c) => a.y - c.y);
    const Rr = 0.45, rc = Math.ceil(Rr / cs); const disc = []; for (let j = -rc; j <= rc; j++) for (let i = -rc; i <= rc; i++) if ((i * i + j * j) * cs * cs <= Rr * Rr) disc.push([i, j]);
    const memo = new Map();
    const block = (lv, x, z, solid) => { const i0 = Math.floor(x / cs), j0 = Math.floor(z / cs); const key = ((lv + 8) * 4096 + i0 + 64) * 4096 + j0 + 64 + (solid ? 0.5 : 0); let v = memo.get(key); if (v !== undefined) return v;
      const lg = g.lv[lv]; let bl = 0;
      for (const [di, dj] of disc) { const i = i0 + di, j = j0 + dj; const c = !lg || i < 0 || j < 0 || i >= n || j >= n ? C.OUT : lg[j * n + i]; if (c === C.WALL || c === C.OUT || (solid && c === C.SOLID)) bl++; }
      v = bl / disc.length; memo.set(key, v); return v; };
    return (X, Y, Z, nx, ny, nz) => {
      const x = X - K.x0, y = Y - K.y0, z = Z - K.z0; let l = lvs[0]; for (const q of lvs) if (y >= q.y - 0.05) l = q;
      const dy = y - l.y; let f = 1;
      if (ny > 0.7) { if (dy < 0.08) f = 1 - 0.55 * block(l.lv, x, z, true); }
      else if (Math.abs(ny) < 0.5) { const bl = block(l.lv, x + nx * 0.15, z + nz * 0.15, false); f = (1 - 0.6 * Math.max(0, bl - 0.36) / 0.64) * (0.74 + 0.26 * G.smooth(0, 0.55, dy)); }
      return G.clamp(f, 0.45, 1);
    };
  }
  B3.aoIn = aoIn; // (for the proofs)
  // (the side of an outer wall that is in: toward a room of its storey — or toward the middle of the storey)
  function sideIn(plan, w, l) {
    const ax = w.b[0] - w.a[0], az = w.b[1] - w.a[1]; const L = Math.hypot(ax, az) || 1; const nx = -az / L, nz = ax / L; const mx = (w.a[0] + w.b[0]) / 2, mz = (w.a[1] + w.b[1]) / 2; const d = w.t / 2 + 0.12;
    for (const sg of [1, -1]) { const px = mx + nx * d * sg, pz = mz + nz * d * sg; if (plan.rooms.some(m => m.lv === w.lv && px > m.r[0] && px < m.r[2] && pz > m.r[1] && pz < m.r[3])) return sg; }
    const A = l.area; return ((A[0] + A[2]) / 2 - mx) * nx + ((A[1] + A[3]) / 2 - mz) * nz >= 0 ? 1 : -1;
  }
  // (an outer wall with a room of its storey on each side: the one between the hall and its annex)
  function roomsBoth(plan, w) {
    const ax = w.b[0] - w.a[0], az = w.b[1] - w.a[1]; const L = Math.hypot(ax, az) || 1; const nx = -az / L, nz = ax / L; const mx = (w.a[0] + w.b[0]) / 2, mz = (w.a[1] + w.b[1]) / 2; const d = w.t / 2 + 0.12;
    const has = sg => { const px = mx + nx * d * sg, pz = mz + nz * d * sg; return plan.rooms.some(m => m.lv === w.lv && px > m.r[0] && px < m.r[2] && pz > m.r[1] && pz < m.r[3]); };
    return has(1) && has(-1);
  }
  // a wall of the plan on its storey: its faces between the openings (an outer wall's inner face; a partition whole), the
  // reveals of the openings through it and its top; a rail is posts and rails
  function inWall(K, plan, w, l) {
    if (w.kind === 'borda') return; // (the edge where a flight meets a platform, all of it the way in: nothing stands there — P4's temple)
    const ax = w.b[0] - w.a[0], az = w.b[1] - w.a[1]; const L = Math.hypot(ax, az); if (L < 0.02) return;
    const tx = ax / L, tz = az / L, nx = -tz, nz = tx; const H = w.h, t = w.t; const ry = Math.atan2(-tz, tx);
    const P = (s, y, o) => [w.a[0] + tx * s + nx * o, l.y + y, w.a[1] + tz * s + nz * o];
    const holes = plan.holes.filter(h => h.wall === w.id).sort((p, q) => p.at - q.at);
    if (w.kind === 'guarda-corpo') {
      const runs = []; let s = 0; for (const h of holes) { const h0 = h.at - h.w / 2, h1 = h.at + h.w / 2; if (h0 > s + 0.05) runs.push([s, h0]); s = Math.max(s, h1); } if (s < L - 0.05) runs.push([s, L]);
      K.as('beam', () => { for (const [s0, s1] of runs) { const n = Math.max(1, Math.ceil((s1 - s0) / 0.9)); for (let k = 0; k <= n; k++) { const c = P(s0 + (s1 - s0) * k / n, 0, 0); K.box(c[0], c[1], c[2], 0.07, H, 0.07, IDARK, ry); }
        for (const yy of [H - 0.07, H * 0.45]) { const c = P((s0 + s1) / 2, yy, 0); K.box(c[0], c[1], c[2], s1 - s0, 0.07, 0.07, IWOOD, ry); } } });
      return;
    }
    const wm = w.mat || plan.shell.mat; const [pat, col] = innerMat(K, wm, l.y, H); const sg = w.outer && !roomsBoth(plan, w) ? sideIn(plan, w, l) : 0;
    // (the niches cut into it: a blind opening of the inner face, its recess as deep as the niche)
    const nich = sg ? plan.items.filter(it => it.niche && it.lv === w.lv).map(it => { const s0 = (it.x - w.a[0]) * tx + (it.z - w.a[1]) * tz, o0 = (it.x - w.a[0]) * nx + (it.z - w.a[1]) * nz; return Math.abs(o0) <= t / 2 + 0.02 && s0 > -0.01 && s0 < L + 0.01 ? { at: s0, w: it.w, h: it.h, sill: it.y || 0, d: it.d } : null; }).filter(Boolean) : [];
    // (the face's spans: [from, to along it, foot, top] — round the openings, stretch by stretch between their edges: two over
    // each other — the two rows of windows of a hall a storey high, the paço's — with the wall between them, each one open)
    const tiras = vs => { const sp = [];
    const gaps = vs.map(h => ({ h0: G.clamp(h.at - h.w / 2, 0, L), h1: G.clamp(h.at + h.w / 2, 0, L), ya: h.sill || 0, yb: (h.sill || 0) + h.h }));
    const edges = [...new Set([0, L].concat(...gaps.map(q => [q.h0, q.h1])))].sort((p, q) => p - q);
    for (let i = 0; i + 1 < edges.length; i++) { const s0 = edges[i], s1 = edges[i + 1]; let y = 0;
      for (const q of gaps.filter(q2 => q2.h0 <= s0 && q2.h1 >= s1).sort((p, q2) => p.ya - q2.ya)) { if (q.ya > y) sp.push([s0, s1, y, Math.min(H, q.ya)]); y = Math.max(y, q.yb); }
      if (y < H) sp.push([s0, s1, y, H]); }
    return sp; }, sp = tiras(holes.concat(nich));
    // (the bands of its room's faces — the dark line at the floor, the dado, the frieze —, a few millimetres before the face over
    // each span of it they cover: the frieze anchored at its foot, the picture stretched over its height)
    const bands = bandsOf(K, wm, H);
    const band = (o, out) => { for (const [a, b2, bc, bp] of bands) for (const [s0, s1, ya, yb] of sp) { if (s1 - s0 < 0.05) continue; const y0 = Math.max(a, ya), y1 = Math.min(b2, yb); if (y1 - y0 < (bp === 'friso' ? b2 - a - 1e-3 : 0.005)) continue;
      K.as(bp === 'friso' ? frisoPat(K.y0 + l.y + a, b2 - a) : bp, () => K.quad(P(s0, y0, o), P(s1, y0, o), P(s1, y1, o), P(s0, y1, o), bc, out)); } };
    if (bands.length && !sg) { band(t / 2 + 0.004, [nx, 0, nz]); band(-t / 2 - 0.004, [-nx, 0, -nz]); }
    else if (bands.length) band(sg * (t / 2 + 0.004), [nx * sg, 0, nz * sg]);
    K.as(pat, () => {
      if (!sg) { for (const [s0, s1, ya, yb] of sp) { if (s1 - s0 < 1e-3 || yb - ya < 1e-3) continue; const c = P((s0 + s1) / 2, ya, 0); K.box(c[0], c[1], c[2], s1 - s0, yb - ya, t, col, ry); }
        // (the floor through a partition's door: a board over the gap between the two rooms)
        for (const h of holes) if (h.sill <= 0.001) { const c = P(h.at, 0, 0); K.as('plankH', () => K.box(c[0], c[1], c[2], h.w, FLOOR_UP + 0.008, t + 0.02, IDARK, ry)); }
        return; }
      const o = sg * t / 2, out = [nx * sg, 0, nz * sg];
      for (const [s0, s1, ya, yb] of sp) { if (s1 - s0 <= 1e-3 || yb - ya <= 1e-3) continue; const ns = Math.max(1, Math.ceil((s1 - s0) / 1.0)); const ys = ya < 0.5 && yb > 0.6 ? [ya, 0.5, yb] : [ya, yb];
        for (let k = 0; k < ns; k++) { const a0 = s0 + (s1 - s0) * k / ns, a1 = s0 + (s1 - s0) * (k + 1) / ns; for (let q = 0; q + 1 < ys.length; q++) K.quad(P(a0, ys[q], o), P(a1, ys[q], o), P(a1, ys[q + 1], o), P(a0, ys[q + 1], o), col, out); } }
      // (and in the masonry — its middle, or past it in a home, whose walls stand plumb: a great building's may lean —, seen by nobody, a face for the sun's picture of the shadows, as a terrace has: that picture draws only the faces turned from the sun, and of this wall it was the one in the room. Where a wall the sun grazes meets it, two hands of that wall took the
      // light of the street through the corner, in coarse stripes — L-2909. To the outer face of the walls at its ends, up to the floor over it, and behind the niches)
      const cima = plan.levels.find(q => q.lv === l.lv + 1), alto = cima && cima.y - l.y > H ? cima.y - l.y : H, fu = LAR[K.b.type] ? -sg * t * 0.25 : 0;
      for (const [s0, s1, ya, yb] of tiras(holes.concat(nich.filter(q => (q.d || 0) > t / 2 + Math.abs(fu) - 0.01)))) if (s1 - s0 > 0.04 && yb - ya > 0.04) { const pe = ya < 1e-3, te = yb > H - 1e-3, r = pe && te ? 0.015 : -0.03;
        // (its edge a finger short of an opening, or it drew a dotted thread down the reveal; what is over or under the opening laps the sides)
        const a = s0 < 1e-3 ? 0.02 - t / 2 : s0 + r, c = s1 > L - 1e-3 ? L + t / 2 - 0.02 : s1 - r, y0 = pe ? ya : ya + 0.015, y1 = te ? alto : yb - 0.015; K.quad(P(a, y0, fu), P(c, y0, fu), P(c, y1, fu), P(a, y1, fu), col, out); }
      // (the reveals: the opening's sides through the wall, its sill, its lintel — a door's threshold a board on the floor)
      for (const h of holes) {
        const h0 = G.clamp(h.at - h.w / 2, 0, L), h1 = G.clamp(h.at + h.w / 2, 0, L), ya = h.sill, yb = Math.min(H, h.sill + h.h);
        // (a window's from the pane in the wall's middle to the room — the outside has the rest; a door's and an arch's through. A hair past
        // the middle: what puts the pane aside — B3.cuts — takes as much of the outside's half with it, and the sky came in between: L-2604)
        const o0 = h.kind === 'janela' ? -sg * PANE : -sg * t / 2, o1 = sg * t / 2;
        K.quad(P(h0, ya, o0), P(h0, ya, o1), P(h0, yb, o1), P(h0, yb, o0), col, [tx, 0, tz]); K.quad(P(h1, ya, o0), P(h1, ya, o1), P(h1, yb, o1), P(h1, yb, o0), col, [-tx, 0, -tz]);
        if (yb < H) K.quad(P(h0, yb, o0), P(h1, yb, o0), P(h1, yb, o1), P(h0, yb, o1), col, DOWN);
        if (ya > 0) K.quad(P(h0, ya, o0), P(h1, ya, o0), P(h1, ya, o1), P(h0, ya, o1), col, UP);
      }
      // (a niche: its back, its sides, its floor and its top, into the wall from the inner face)
      for (const h of nich) { const h0 = h.at - h.w / 2, h1 = h.at + h.w / 2, ya = h.sill, yb = h.sill + h.h, ob = o - sg * h.d;
        K.quad(P(h0, ya, ob), P(h1, ya, ob), P(h1, yb, ob), P(h0, yb, ob), dim(col, 0.9), out);
        K.quad(P(h0, ya, o), P(h0, ya, ob), P(h0, yb, ob), P(h0, yb, o), dim(col, 0.94), [tx, 0, tz]); K.quad(P(h1, ya, o), P(h1, ya, ob), P(h1, yb, ob), P(h1, yb, o), dim(col, 0.94), [-tx, 0, -tz]);
        K.quad(P(h0, ya, o), P(h1, ya, o), P(h1, ya, ob), P(h0, ya, ob), col, UP); K.quad(P(h0, yb, o), P(h1, yb, o), P(h1, yb, ob), P(h0, yb, ob), dim(col, 0.85), DOWN); }
      K.quad(P(0, H, -t / 2), P(L, H, -t / 2), P(L, H, t / 2), P(0, H, t / 2), col, UP);
    });
    // (the frames round the openings, on the inside: a home's as its people makes them — molduras —; elsewhere, jambs and a lintel of the people's wood; a door's threshold; the sill of a home's window a hand deep, to put a thing on: §5.4)
    const C0 = LAR[K.b.type] ? cascaOf(K) : null; if (C0) molduras(K, P, holes, sg, { L, H, t, ry, pat, col }, C0);
    if (sg) K.as('jamb', () => { const o = sg * (t / 2 + 0.02);
      for (const h of holes) { const h0 = h.at - h.w / 2, h1 = h.at + h.w / 2, ya = h.sill, yb = h.sill + h.h;
        if (!C0) for (const e of [h0 - 0.04, h1 + 0.04]) { const c = P(e, ya, o); K.box(c[0], c[1], c[2], 0.08, yb - ya + 0.08, 0.04, IDARK, ry); }
        if (!C0 && yb + 0.08 < H) { const c = P(h.at, yb, o); K.box(c[0], c[1], c[2], h1 - h0 + 0.16, 0.08, 0.04, IDARK, ry); }
        if (ya <= 0.001) { const c = P(h.at, FLOOR_UP, 0); K.box(c[0], c[1], c[2], h1 - h0, 0.02, t, IDARK, ry); } else { const cal = C0 && C0.trato && K.st !== 'nordico' && K.st !== 'romano', f = C0 && C0.trato ? 0.17 : 0.08, c = P(h.at, ya - 0.04, sg * (t / 2 - 0.02 + f / 2)); K.as(cal ? 'stucco' : 'jamb', () => K.box(c[0], c[1], c[2], h1 - h0 + 0.12, 0.04, f, cal ? col : IWOOD, ry)); } } });
  }
  // (the frame of each opening of a home's wall, on the side of the room — on both, of a wall between two, where it has the place —: G.Casca3D.MOLDURA)
  function molduras(K, P, holes, sg, w, C0) {
    const { L, H, t, ry, pat, col } = w, M = C0.trato ? G.Casca3D.MOLDURA[K.st] || G.Casca3D.MOLDURA.classico : null; if (!sg && !K.fine) return; const cor = !M || !M.cor ? col : M.tinta ? pinta(K, M.cor, M.de === 'stucco' ? col : null) : M.cor;
    for (const h of holes) { const h0 = h.at - h.w / 2, h1 = h.at + h.w / 2, ya = h.sill, yb = h.sill + h.h; if (!sg && (!M || h0 < M.w + 0.03 || h1 > L - M.w - 0.03)) continue;
      for (const sd of sg ? [sg] : [-1, 1]) {
        if (!M) { const o = sd * (t / 2 + 0.01), v = k => K.hv(780 + Math.round(h.at * 9) + k), r = 0.03 + 0.008 * v(0); K.as('bark', () => { // (three poles, no two alike, the one across tied over the others)
          for (const [s, k] of [[h0 - 0.035, 1], [h1 + 0.035, 2]]) K.log(P(s + (v(k) - 0.5) * 0.02, ya, o), P(s + (v(k + 2) - 0.5) * 0.03, Math.min(H, yb + 0.1), o), r, dim(G.Casca3D.VARA, 0.86 + 0.24 * v(k + 4)));
          if (yb + 0.1 < H) K.log(P(h0 - 0.1 - 0.05 * v(5), yb + 0.03 + 0.02 * v(6), o + sd * 0.03), P(h1 + 0.1 + 0.05 * v(7), yb + 0.03 + 0.02 * v(8), o + sd * 0.03), r + 0.004, G.Casca3D.VARA); }); continue; }
        // (let a finger into the wall and three millimetres over the opening's edge: laid on the face, flush with the reveal, its joint was a dotted thread of light down the window)
        const d = M.d + 0.015, o = sd * (t / 2 + M.d - d / 2), ht = Math.min(M.h, H - yb); K.as(M.cor ? M.de : pat, () => {
          for (const e of [h0 - M.w / 2 + 0.0015, h1 + M.w / 2 - 0.0015]) { const c = P(e, ya, o); K.box(c[0], c[1], c[2], M.w + 0.003, yb - ya, d, cor, ry); }
          if (ht < 0.03) return; const c = P(h.at, yb - 0.003, o), lg = h1 - h0 + 2 * (M.w + M.sobra); K.box(c[0], c[1], c[2], lg, ht + 0.003, d + (M.sobra ? 0.006 : 0), cor, ry);
          if (M.gola && C0.trato > 1 && K.fine && yb + ht + M.gola[0] < H) { const q = P(h.at, yb + ht, sd * (t / 2 + M.gola[1] / 2)); K.box(q[0], q[1], q[2], lg + 0.05, M.gola[0], M.gola[1], dim(cor, 1.08), ry); } }); } }
  }
  // the rooms of the first cities have no sharp corner: their lime is put on by the palm, and the palm goes round (the houses' contract, §5.4: a radius of 0.30). Where two whole walls of a room meet, with nothing cut into either so near —
  // a door's frame, a window, a niche: rounder than what is left there, or not at all —, a quarter of a round from the floor to the walls' top
  function quinas(K, plan, l) {
    if (K.st !== 'classico' || !K.fine || plan.shell.kind !== 'rect' || l.kind === 'jirau' || l.kind === 'terraco' || l.kind === 'porao') return; const C0 = cascaOf(K); if (!C0 || !C0.trato) return;
    const W = plan.walls.filter(w => w.lv === l.lv && w.kind !== 'borda' && w.kind !== 'guarda-corpo' && w.h > 1.9);
    for (const m of plan.rooms) { if (m.lv !== l.lv || m.open || m.circ) continue;
      for (const [i, j, ry] of [[0, 1, 0], [2, 1, -Math.PI / 2], [2, 3, Math.PI], [0, 3, Math.PI / 2]]) { const c = [m.r[i], m.r[j]], s = [i ? -1 : 1, j === 3 ? -1 : 1]; let r = 0.3, H = 9, mat = null;
        for (const a of [0, 1]) { const o = 1 - a, w = W.find(q => Math.abs(q.a[o] - q.b[o]) < 0.01 && Math.abs(q.a[o] + s[o] * q.t / 2 - c[o]) < 0.025 && Math.min(q.a[a], q.b[a]) < Math.min(c[a], c[a] + s[a] * 0.4) + 0.12 && Math.max(q.a[a], q.b[a]) > Math.max(c[a], c[a] + s[a] * 0.4) - 0.12); if (!w || Math.abs(w.b[a] - w.a[a]) < 2) { r = 0; break; }
          const d = Math.sign(w.b[a] - w.a[a]), cortes = plan.holes.filter(h => h.wall === w.id).map(h => [w.a[a] + d * h.at, h.w / 2]);
          for (const [u, e] of cortes) r = Math.min(r, Math.abs(u - c[a]) - e - 0.1);
          // (a niche is a cut as well; what hangs on the wall — the family's cloth, the tools of the trade — comes nearer: the round may reach it a finger deep, no more)
          for (const it of plan.items) if (it.niche && it.lv === l.lv) { const fora = Math.abs((o ? it.z : it.x) - w.a[o]), e = Math.max(0, Math.abs((o ? it.x : it.z) - c[a]) - it.w / 2); if (fora < w.t / 2 + 0.2) r = Math.min(r, fora <= w.t / 2 + 0.02 ? e - 0.1 : e + 0.012 + Math.sqrt(0.024 * e)); }
          H = Math.min(H, w.h); mat = w.mat || plan.shell.mat; }
        if (r < 0.14) continue; const [pat, col] = innerMat(K, mat, l.y, H); if (!G.Casca3D.e(pat)) continue; K.as(pat, () => K.g.put(QUINA, R3.mat(K.x0 + c[0], K.y0 + l.y, K.z0 + c[1], ry, r, H, r), K.c(col))); } }
  }
  // a wall under a storey (sobre: the storeys over its own): the joists stand on it and the boards are a hand over their feet, so it goes on between
  // the joists up to the boards, a hair behind its face. Ended at the joists' feet, it left a strip of 7 cm open all round the room, and the street
  // or the sky in it as a line of light under the ceiling: L-2906
  function wallUp(K, plan, w, l, sobre) {
    if (w.kind === 'borda' || w.kind === 'guarda-corpo') return; const ax = w.b[0] - w.a[0], az = w.b[1] - w.a[1], L = Math.hypot(ax, az); if (L < 0.02) return;
    const tx = ax / L, tz = az / L, H = w.h, t = w.t, P = (s, y, o) => [w.a[0] + tx * s - tz * o, l.y + y, w.a[1] + tz * s + tx * o], k = Math.abs(tx) > 0.99 ? 0 : Math.abs(tz) > 0.99 ? 1 : -1;
    for (const q of sobre) { const S = slabOf(K, q, l); if (!S.jh || Math.abs(l.y + H - S.yb) > 0.03) continue;
      const [pat, col] = innerMat(K, w.mat || plan.shell.mat, l.y, H), sg = w.outer && !roomsBoth(plan, w) ? sideIn(plan, w, l) : 0, y0 = H - 0.01, y1 = S.yb + S.jh + 0.004 - l.y;
      for (const r of [q.area, ...(q.areas || []).filter(e => !clipR(e, q.area))]) { let s0 = 0, s1 = L; // (only along what of it is under that storey)
        if (k >= 0) { const m = t + 0.06, c = w.a[1 - k], d = k ? tz : tx; if (c < r[1 - k] - m || c > r[3 - k] + m) continue; const u = (r[k] - m - w.a[k]) / d, v = (r[2 + k] + m - w.a[k]) / d; s0 = Math.max(0, Math.min(u, v)); s1 = Math.min(L, Math.max(u, v)); if (s1 - s0 < 0.02) continue; }
        K.as(pat, () => { for (const e of sg ? [sg] : [1, -1]) { const o = e * (t / 2 - 0.003); K.quad(P(s0, y0, o), P(s1, y0, o), P(s1, y1, o), P(s0, y1, o), col, [-tz * e, 0, tx * e]); } }); } }
  }
  // the ring of a round hut: its inner face from the floor to the eaves, open where the straight piece with the door stands
  const redondo = pat => (typeof pat === 'number' && G.Casca3D ? G.Casca3D.redonda(pat) : pat);
  function inRing(K, plan, l) {
    const sh = plan.shell; const ri = sh.r - sh.t; const H = sh.eave - l.y; if (H <= 0) return; const [pat, col] = innerMat(K, sh.mat, l.y, H);
    const seg = plan.walls.find(w => w.kind === 'anel' && w.lv === l.lv); const n = 22; const pts = [];
    const ang = p => Math.atan2(p[1] - sh.cz, p[0] - sh.cx); const on = a => [sh.cx + Math.cos(a) * ri, sh.cz + Math.sin(a) * ri];
    if (seg) {
      // (from the piece's one inner corner round the long way to its other)
      const ax = seg.b[0] - seg.a[0], az = seg.b[1] - seg.a[1]; const L = Math.hypot(ax, az) || 1; const o = sideIn(plan, seg, l) * seg.t / 2;
      const A = [seg.a[0] - az / L * o, seg.a[1] + ax / L * o], B = [seg.b[0] - az / L * o, seg.b[1] + ax / L * o];
      const aB = ang(B), aA = ang(A), e = ang([(A[0] + B[0]) / 2, (A[1] + B[1]) / 2]); const md = x => ((x % TAU) + TAU) % TAU;
      const d = md(aA - aB); const sw = md(e - aB) < d ? d - TAU : d;
      pts.push(B); for (let k = 1; k < n; k++) pts.push(on(aB + sw * k / n)); pts.push(A);
    } else for (let k = 0; k <= n; k++) pts.push(on(TAU * k / n));
    // (one sheet, its light and its drawing going round without a joint: twenty flat panels showed as slices — L-2946j)
    const m = pts[pts.length >> 1], P = []; for (let j = 0; j <= 1; j++) for (const p of pts) P.push([p[0], l.y + j * H, p[1]]);
    K.as(redondo(pat), () => K.sheet(P, pts.length - 1, 1, col, [sh.cx - m[0], 0, sh.cz - m[1]]));
    // (and in its masonry, seen by nobody, the face for the sun's picture of the shadows that a straight wall has — L-2909 —, up to the straw's underside: the sun came through the ring and under its eaves, L-2946k)
    const rise = (sh.roof && sh.roof.h) || 2.4, sob = r => l.y + H + rise * (1 - r / sh.r) + 0.15, Q = [], alem = (p, q) => { const d = 0.08 / (Math.hypot(p[0] - q[0], p[1] - q[1]) || 1); return [p[0] + (p[0] - q[0]) * d, p[1] + (p[1] - q[1]) * d]; }, V = seg ? [alem(pts[0], pts[1]), ...pts, alem(pts[pts.length - 1], pts[pts.length - 2])] : pts; // (and from the wall's head a lid of it inside the straw, over the room's edge: who stands by the wall looks to the sun just over it)
    for (const [dr, alto] of [[sh.t * 0.7, 0], [sh.t * 0.7, 1], [-0.35, 1]]) for (const p of V) { const dx = p[0] - sh.cx, dz = p[1] - sh.cz, d = Math.hypot(dx, dz) || 1, k = (d + dr) / d; Q.push([sh.cx + dx * k, alto ? sob(ri + dr) : l.y, sh.cz + dz * k]); }
    K.as(0, () => K.sheet(Q, V.length - 1, 2, col, [sh.cx - m[0], -0.2, sh.cz - m[1]]));
  }
  // (a round as rows of the plan's cells: in each row, the cells whose middle is in it — one rectangle a row)
  function discRows(cx, cz, r) {
    const cs = G.Interiors.CS, out = []; const k0 = Math.floor((cz - r) / cs), k1 = Math.ceil((cz + r) / cs);
    for (let k = k0; k < k1; k++) { const dz = (k + 0.5) * cs - cz; if (Math.abs(dz) >= r) continue; const w = Math.sqrt(r * r - dz * dz);
      const i0 = Math.ceil((cx - w) / cs - 0.5), i1 = Math.floor((cx + w) / cs - 0.5); if (i1 >= i0) out.push([i0 * cs, k * cs, (i1 + 1) * cs, (k + 1) * cs]); }
    return out;
  }
  // the floor of the closed part of a ground open to the sky (D-131): over each closed room of the storey, less the holes of the
  // stairs that come up through it — under it the form's floor —, and a board through each door of it (its walls are the
  // form's: the doorway's floor is the form's paving, a hair lower)
  function closedFloor(K, plan, l, CP) {
    const holes = plan.stairs.filter(s => s.lv1 === l.lv && s.hole).map(s => s.hole);
    const [pat, col] = floorMat(K, l); const y = l.y + FLOOR_UP;
    K.as(pat, () => { for (const m of CP.rooms) if (m.lv === l.lv) for (const r of cutRect(m.r, holes)) flatUp(K, r, y, col); });
    K.as('plankH', () => { for (const h of plan.holes) { const d = h.door >= 0 && plan.doors[h.door]; const w = plan.walls[h.wall];
      if (!d || !w || w.lv !== l.lv || (h.sill || 0) > 0.001 || !(d.rooms || []).some(id => CP.ids.has(id))) continue;
      const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; const tx = (w.b[0] - w.a[0]) / L, tz = (w.b[1] - w.a[1]) / L;
      K.box(w.a[0] + tx * h.at, l.y, w.a[1] + tz * h.at, h.w, FLOOR_UP + 0.008, w.t + 0.02, IDARK, Math.atan2(-tz, tx)); } });
  }
  // (the slab of a storey over another: the feet of its joists — the ceiling of the room below — and how much higher the boards between them are)
  const slabOf = (K, l, below) => { const th = l.slab > 0 ? l.slab : G.clamp(l.y - (below.y + below.h), 0.1, 0.3); return { yb: l.y - th, jh: K.fine ? Math.min(0.07, th - 0.03) : 0 }; };
  // a storey's floor over its area less the holes of the ladders and stairs that come up through it; where another storey
  // is under it, its slab — the underside (the ceiling of the room below), the edges (a loft's front, a hatch's sides), the
  // joists under it
  function inFloor(K, plan, l, below) {
    const holes = plan.stairs.filter(s => s.lv1 === l.lv && s.hole).map(s => s.hole);
    // (and where the steps come up to it from the street — a storey over the ground: a flight cut into its base, the feet on
    // its treads, never on a floor over them; the steps down into a sunken floor stand on it)
    const steps = l.y > 0.05 ? plan.stairs.filter(s => s.kind === 'degraus' && s.lv1 === l.lv).map(s => s.r) : [];
    // (over a court open to the sky a storey has no floor — its grid has none there: the court's own storey has its paving; the
    // slab's edge round it is the court walls' own face — drawn there too, it stood on their face as a beam: L-555)
    const court = plan.shell.court; const open = court && courtOpenOn(plan, l, court) ? court : null; if (open) holes.push(open);
    // (a storey whose room is a ring round an open middle no room of it has — the amphitheatre's podium round its arena —: no
    // floor over the middle — the sand, the flight up from it, under it —, the ring's inner round cut out row by row of the
    // plan's cells, as its grid has it)
    for (const m of plan.rooms) if (m.lv === l.lv && m.circ && m.circ.length > 3 && !plan.rooms.some(q => q.lv === l.lv && q !== m && inRect(q.r, m.circ[0], m.circ[1]))) holes.push(...discRows(m.circ[0], m.circ[1], m.circ[3]));
    const [pat, col] = floorMat(K, l); const y = l.y + FLOOR_UP;
    if (plan.shell.kind === 'round' && l.lv === Math.min(...plan.levels.map(q => q.lv))) {
      const sh = plan.shell, ri = sh.r - sh.t + 0.02, n = 22; K.as(pat, () => { for (let k = 0; k < n; k++) { const a0 = TAU * k / n, a1 = TAU * (k + 1) / n; K.tri([sh.cx, y, sh.cz], [sh.cx + Math.cos(a0) * ri, y, sh.cz + Math.sin(a0) * ri], [sh.cx + Math.cos(a1) * ri, y, sh.cz + Math.sin(a1) * ri], col, UP); } });
      return;
    }
    const pieces = cutRect(l.area, holes.concat(steps));
    // (and the rooms beyond the storey's own area — an annex against its side)
    const A0 = l.area; const extra = plan.rooms.filter(m => m.lv === l.lv && (m.r[0] < A0[0] - 0.05 || m.r[1] < A0[1] - 0.05 || m.r[2] > A0[2] + 0.05 || m.r[3] > A0[3] + 0.05) && !clipR(m.r, A0));
    K.as(pat, () => { for (const r of pieces) flatUp(K, r, y, col); for (const m of extra) for (const r of cutRect(m.r, holes.concat(steps))) flatUp(K, r, y, col); });
    if (!below) return;
    // (the slab the plan gives the storey — from y − slab to y —, the joists within it, their feet at the ceiling of the room
    // below — the boards between them a hand higher: the headroom drawn is the plan's)
    const { yb, jh } = slabOf(K, l, below); const A = below.area; const more = (l.areas || []).filter(r => !clipR(r, l.area)); const wd = l.kind === 'jirau' ? IWOOD : dim(ICEIL, 0.95);
    const RA = clipR(l.area, A), aoX = !RA || RA[2] - RA[0] <= RA[3] - RA[1], sob = tetoOf(K, aoX, l.kind === 'jirau' ? 'romano' : ''); // (a loft is boards in every land: they were brought up one by one)
    K.as('tabuado', () => {
      K.as(sob, () => { for (const r of pieces) { const q = clipR(r, A); if (q) flatQ(K, q, yb + jh, wd, -1); } });
      // (and inside the slab of a terrace, seen by nobody, a face for the sun's picture of the shadows — it draws the faces turned from the sun, and of a terrace that was the ceiling's alone: a hand under it the slack of that picture let the sun in, a bright band along the top of the wall — L-2909)
      if (l.kind === 'terraco') for (const r of pieces) flatQ(K, r, y - 0.015, wd, -1);
      // (the edges: of the storey's own area where it stands free over the room, and round each hole)
      const R = l.area; const edge = (x0, z0, x1, z1, out) => K.quad([x0, yb, z0], [x1, yb, z1], [x1, y, z1], [x0, y, z0], wd, out);
      // (an edge of the storey's area where it runs over the court open through it — the palace of six's open front, its court's
      // back: no slab there, the court's —, left out: L-555)
      const side = (x0, z0, x1, z1, out) => { const ax = Math.abs(z1 - z0) < 1e-6; const c = open, m = 0.05;
        if (!c || !(ax ? z0 > c[1] - m && z0 < c[3] + m : x0 > c[0] - m && x0 < c[2] + m)) return edge(x0, z0, x1, z1, out);
        const a = ax ? Math.min(x0, x1) : Math.min(z0, z1), b2 = ax ? Math.max(x0, x1) : Math.max(z0, z1), c0 = ax ? c[0] : c[1], c1 = ax ? c[2] : c[3];
        for (const [s, e] of [[a, Math.min(b2, c0)], [Math.max(a, c1), b2]]) if (e - s > 0.02) edge(ax ? s : x0, ax ? z0 : s, ax ? e : x0, ax ? z0 : e, out); };
      side(R[0], R[1], R[2], R[1], [0, 0, -1]); side(R[2], R[1], R[2], R[3], [1, 0, 0]); side(R[2], R[3], R[0], R[3], [0, 0, 1]); side(R[0], R[3], R[0], R[1], [-1, 0, 0]);
      for (const h of holes) { if (h === open) continue; edge(h[0], h[1], h[2], h[1], [0, 0, 1]); edge(h[2], h[1], h[2], h[3], [-1, 0, 0]); edge(h[2], h[3], h[0], h[3], [0, 0, -1]); edge(h[0], h[3], h[0], h[1], [1, 0, 0]); }
      // (a storey that goes on over one room beyond its own rectangle — areas: the chamber over a palace's study and treasury, the inn's
      // galleries —: the same boards there; it had a top to walk on and, from below, nothing: L-2320)
      for (const e of more) { K.as(sob, () => { for (const r of cutRect(e, holes)) { const q = clipR(r, A); if (q) flatQ(K, q, yb + jh, wd, -1); } }); edge(e[0], e[1], e[2], e[1], [0, 0, -1]); edge(e[2], e[1], e[2], e[3], [1, 0, 0]); edge(e[2], e[3], e[0], e[3], [0, 0, 1]); edge(e[0], e[3], e[0], e[1], [-1, 0, 0]); }
    });
    // (the joists, across the short way, every 60 cm: cut where a hole is)
    if (!K.fine) return;
    // (— and round trunks, thick and thin by turns, thin poles a hand apart, as its people lays them: C.VIGAS)
    const V = l.kind === 'jirau' ? null : vigasOf(K), passo = V ? V.passo : 0.6;
    for (const a of [l.area, ...more]) { const R = clipR(a, A); if (!R) continue; const alongX = R[2] - R[0] <= R[3] - R[1];
    K.as('beam', () => { const len = alongX ? R[3] - R[1] : R[2] - R[0]; const n = Math.max(1, Math.floor(len / passo));
      for (let k = 1; k <= n; k++) { const c = (alongX ? R[1] : R[0]) + len * (k - 0.5) / n; const strip = alongX ? [R[0], c - 0.045, R[2], c + 0.045] : [c - 0.045, R[1], c + 0.045, R[3]];
        for (const q of cutRect(strip, holes)) { if (!V || V.esquadria) { K.box((q[0] + q[2]) / 2, yb, (q[1] + q[3]) / 2, q[2] - q[0], jh, q[3] - q[1], V ? V.cor : IDARK); continue; }
          const r = Math.min(V.r[k % 2], jh / 2), y = yb + jh - r; if (alongX) K.log([q[0], y, c], [q[2], y, c], r, V.cor); else K.log([c, y, q[1]], [c, y, q[3]], r, V.cor); } } }); }
  }
  // the roof seen from under it: the gable's two slopes and its ends, the hip's four, the hut's cone, the flat ceiling — a
  // little under the outside's roof (its slopes from the walls' inner faces at the eaves), with the rafters and the ridge beam
  function inRoof(K, plan) {
    const sh = plan.shell, R = sh.roof || { kind: 'plano' }; const eave = sh.eave; const wall = innerMat(K, sh.mat); const wood = ICEIL;
    // (the roof's underside as Interiors measures a loft's headroom under it — Interiors.roofY, a hand under the outside's
    // slopes: from the eaves at the shell's outer edge to the ridge; so the room the plan gives a loft is the room drawn)
    const rise = R.h || 0, DN = 0.25, bocas = G.Luz3D ? G.Luz3D.fumeiro(plan) : [];
    if (sh.kind === 'round') {
      const ri = sh.r - sh.t; const yAt = d => eave + rise * Math.max(0, 1 - d / sh.r) - DN; const yk = Math.max(eave, yAt(ri)), yr = yAt(0); const n = 22; const C = [sh.cx, yr, sh.cz];
      const on = (a, y) => [sh.cx + Math.cos(a) * ri, y, sh.cz + Math.sin(a) * ri], rc = yk > eave + 0.005 ? ri : sh.r - 0.012, oc = (a, y) => [sh.cx + Math.cos(a) * rc, y, sh.cz + Math.sin(a) * rc]; // (with no knee wall the straw starts over the wall's outer edge, not at its face: the straight piece the door is in stands a hand out of the ring, and the two rings have their corners in other places — the night came in between, L-2947)
      // (its tip open over the fire, the smoke's mouth — G.Luz3D.fumeiro —: the straw ends at a ring)
      const rb = bocas.length ? (bocas[0].r[2] - bocas[0].r[0]) / 2 : 0, yb = yr - (yr - yk) * rb / ri, Pb = a => [sh.cx + Math.cos(a) * rb, yb, sh.cz + Math.sin(a) * rb];
      K.as(R.kind === 'palha-conica' || R.kind === 'palha' ? 'thatch' : 'beam', () => { for (let k = 0; k < n; k++) { const a0 = TAU * k / n, a1 = TAU * (k + 1) / n; if (rb) K.quad(oc(a0, yk), oc(a1, yk), Pb(a1), Pb(a0), ISTRAW, DOWN); else K.tri(oc(a0, yk), oc(a1, yk), C, ISTRAW, DOWN); } });
      if (rb && K.fine) K.as('beam', () => { for (let k = 0; k < 10; k++) { const p = Pb(TAU * k / 10), q = Pb(TAU * (k + 1) / 10); K.log([p[0], p[1] - 0.02, p[2]], [q[0], q[1] - 0.02, q[2]], 0.035, IDARK); } });
      if (yk > eave + 0.005) K.as(wall[0], () => { for (let k = 0; k < n; k++) { const a0 = TAU * k / n, a1 = TAU * (k + 1) / n, am = (a0 + a1) / 2; K.quad(on(a0, eave), on(a1, eave), on(a1, yk), on(a0, yk), wall[1], [-Math.cos(am), 0, -Math.sin(am)]); } });
      if (K.fine) K.as('beam', () => { for (let k = 0; k < 8; k++) { const a = TAU * k / 8, p = rb ? Pb(a) : [sh.cx, yr, sh.cz]; K.log(on(a, yk - 0.06), [p[0], p[1] - 0.06, p[2]], 0.04, IDARK); } });
      return;
    }
    // (under the roof: the widest of the storeys under it — the upper storeys' walls are thinner than the ground's; from no
    // box at all: one from 9 m held the slopes of Valhalla's hall, 13.6 m into its lot of 40, at 9 m — out through its wall,
    // too shallow, over the form's roof of shields: L-751)
    const I = [Infinity, Infinity, -Infinity, -Infinity]; for (const l of plan.levels) { if (l.kind === 'porao') continue; I[0] = Math.min(I[0], l.area[0]); I[1] = Math.min(I[1], l.area[1]); I[2] = Math.max(I[2], l.area[2]); I[3] = Math.max(I[3], l.area[3]); }
    // (a court: the sky over it, the roof all round it — the court's walls taken up to the roof's underside)
    const court = sh.court || R.court || null; const covered = court && courtCovered(plan, court);
    // (a palace by its risk: the ceiling flat at the eaves — the form's cornices and roofs stand over the walls' tops)
    // (— but over a hall open to its rafters: hallRoof)
    if (court && riskForm(K.b)) { const open = (plan.abertos || []).map(q => ({ q, r: (plan.rooms[q.room] || {}).r })).filter(o => o.r); const lan = plan.lanternas || [];
      K.as('tabuado', () => { for (const q of cutRect(I, [court].concat(open.map(o => o.r), lan.map(q => q.r)))) flatQ(K, q, eave, dim(wood, 0.95), -1); }); for (const o of open) hallRoof(K, o.q, o.r, eave, wall, lan.filter(q => q.room === o.q.room));
      for (const q of lan) if (!open.some(o => o.q.room === q.room)) lanternShaft(K, q, () => eave, wall); return; }
    if (rise <= DN || R.kind === 'plano') {
      // (a flat roof: the ceiling under it — unless a terrace's floor is the ceiling)
      const V = vigasOf(K); if (!plan.levels.some(l => l.kind === 'terraco')) K.as(tetoOf(K, I[2] - I[0] <= I[3] - I[1]), () => { for (const q of court ? cutRect(I, [court]) : [I]) flatQ(K, q, eave, dim(wood, 0.95), -1); });
      if (court && !covered) courtKnees(K, plan, court, () => eave, () => eave);
      if (K.fine && !court && !plan.levels.some(l => l.kind === 'terraco')) { const alongX = I[2] - I[0] <= I[3] - I[1]; const len = alongX ? I[3] - I[1] : I[2] - I[0]; const n = Math.max(1, Math.floor(len / (V ? V.passo : 0.55)));
        K.as('beam', () => { for (let k = 1; k <= n; k++) { const c = (alongX ? I[1] : I[0]) + len * (k - 0.5) / n, r = V ? V.r[k % 2] : 0.06, y = eave - r - 0.01, cor = V ? V.cor : IDARK; if (alongX) K.log([I[0], y, c], [I[2], y, c], r, cor); else K.log([c, y, I[1]], [c, y, I[3]], r, cor); } }); }
      return;
    }
    const pat = R.kind === 'palha' ? 'thatch' : tetoOf(K, true, R.kind === 'turfa' ? 'nordico' : ''); const cl = R.kind === 'palha' ? ISTRAW : dim(wood, 0.9); // (the turf lies on birch bark)
    const ax = R.along !== 'z'; // (the ridge along X: the slopes go down to the walls at the low and high Z)
    const O = sh.r; const [ou0, ov0, ou1, ov1] = ax ? O : [O[1], O[0], O[3], O[2]]; const um = (ou0 + ou1) / 2, vm = (ov0 + ov1) / 2, hu = (ou1 - ou0) / 2, hv = (ov1 - ov0) / 2;
    const [u0, v0, u1, v1] = ax ? I : [I[1], I[0], I[3], I[2]];
    const Pt = (u, y, v) => (ax ? [u, y, v] : [v, y, u]);
    const hip = R.kind === 'quatro-aguas';
    const yAt = (u, v) => { const across = Math.abs(v - vm) / hv; const end = hip ? (Math.abs(u - um) - (hu - hv)) / hv : -1; return eave + rise * Math.max(0, 1 - Math.max(across, end)) - DN; };
    const r0 = hip ? G.clamp(um - (hu - hv), u0, um) : u0, r1 = hip ? G.clamp(um + (hu - hv), um, u1) : u1; const yr = yAt((r0 + r1) / 2, vm);
    const P2 = (u, v) => Pt(u, Math.max(eave, yAt(u, v)), v); const H = court || hip ? [] : bocas.map(q => (ax ? q.r : [q.r[1], q.r[0], q.r[3], q.r[2]])); // (the smoke's mouth, along the ridge and across it: G.Luz3D.fumeiro)
    if (court) {
      // (round a court: the underside a field of points, every half metre and at the court's edges and the ridge — as the
      // outside's roof is laid —, none over the court)
      const yX = (x, z) => Math.max(eave, ax ? yAt(x, z) : yAt(z, x));
      const lines = (a0, a1, extra) => { const st = new Set(); const n = Math.ceil((a1 - a0) / 0.5); for (let k = 0; k <= n; k++) st.add(+(a0 + (a1 - a0) * k / n).toFixed(4)); for (const e of extra) if (e > a0 && e < a1) st.add(+e.toFixed(4)); return [...st].sort((a, b) => a - b); };
      const xs = lines(I[0], I[2], [court[0], court[2], (O[0] + O[2]) / 2]), zs = lines(I[1], I[3], [court[1], court[3], (O[1] + O[3]) / 2]);
      K.as(pat, () => { for (let j = 0; j + 1 < zs.length; j++) for (let i = 0; i + 1 < xs.length; i++) { const x0 = xs[i], x1 = xs[i + 1], z0 = zs[j], z1 = zs[j + 1]; if (inRect(court, (x0 + x1) / 2, (z0 + z1) / 2)) continue;
        K.quad([x0, yX(x0, z0), z0], [x1, yX(x1, z0), z0], [x1, yX(x1, z1), z1], [x0, yX(x0, z1), z1], cl, DOWN); } });
      if (!covered) courtKnees(K, plan, court, (x, z) => yX(x, z), (x, z) => yX(x, z) + DN);
    } else K.as(pat, () => {
      // (open over the fire: the slopes in pieces round the hole, each on its own plane)
      if (H.length) { for (const [e, m] of [[v0, 1], [v1, -1]]) { const y0 = P2(u0, e)[1], ys = v => y0 + (yr - y0) * (v - e) / (vm - e); for (const p of cutRect(m > 0 ? [u0, e, u1, vm] : [u0, vm, u1, e], H)) K.quad(Pt(p[0], ys(p[1]), p[1]), Pt(p[2], ys(p[1]), p[1]), Pt(p[2], ys(p[3]), p[3]), Pt(p[0], ys(p[3]), p[3]), cl, DOWN); } return; }
      K.quad(P2(u0, v0), P2(u1, v0), P2(r1, vm), P2(r0, vm), cl, DOWN); K.quad(P2(u0, v1), P2(u1, v1), P2(r1, vm), P2(r0, vm), cl, DOWN);
      if (hip) { K.tri(P2(u0, v0), P2(u0, v1), P2(r0, vm), cl, DOWN); K.tri(P2(u1, v0), P2(u1, v1), P2(r1, vm), cl, DOWN); }
    });
    // (the walls' inner faces from the eaves up to the underside — the knee walls under the slopes — and the gable ends,
    // of the wall's own stuff)
    K.as(wall[0], () => {
      const knee = (a, b2, out) => { const ya = yAt(a[0], a[1]), yb = yAt(b2[0], b2[1]); if (Math.max(ya, yb) < eave + 0.005) return; K.quad(Pt(a[0], eave, a[1]), Pt(b2[0], eave, b2[1]), Pt(b2[0], Math.max(eave, yb), b2[1]), Pt(a[0], Math.max(eave, ya), a[1]), wall[1], out); };
      const Vin = ax ? [0, 0, 1] : [1, 0, 0], Uin = ax ? [1, 0, 0] : [0, 0, 1];
      knee([u0, v0], [u1, v0], Vin); knee([u0, v1], [u1, v1], Vin.map(q => -q));
      if (hip) { knee([u0, v0], [u0, v1], Uin); knee([u1, v0], [u1, v1], Uin.map(q => -q)); }
      else for (const [u, o] of [[u0, Uin], [u1, Uin.map(q => -q)]]) { knee([u, v0], [u, v1], o); K.tri(P2(u, v0), P2(u, v1), Pt(u, yr, vm), wall[1], o); }
    });
    if (!K.fine || court) return;
    // (the rafters from the walls to the ridge, a hand under the slope; the ridge beam)
    const V = vigasOf(K);
    K.as('beam', () => { const n = Math.max(2, Math.round((u1 - u0) / (V ? Math.max(0.42, V.passo) : 0.6))); const dn = 0.06, cor = V ? V.cor : IDARK;
      for (let k = 0; k <= n; k++) { const u = u0 + 0.05 + (u1 - u0 - 0.1) * k / n; if (u < r0 - 0.01 || u > r1 + 0.01) continue; const h = H.find(e => u > e[0] - 0.09 && u < e[2] + 0.09); for (const v of [v0, v1]) { const p = P2(u, v), yv = w => p[1] + (yr - p[1]) * (w - v) / (vm - v), s = v < vm ? 1 : -1, r = V ? V.r[k % 2] * 0.8 : 0.04, log = (a, b2) => { if (s * (b2 - a) > 0.04) K.log(Pt(u, yv(a) - dn, a), Pt(u, yv(b2) - dn, b2), r, cor); }; if (h && s * ((s > 0 ? h[1] : h[3]) - vm) < -0.01) { log(v, (s > 0 ? h[1] : h[3]) - s * 0.05); log((s > 0 ? h[3] : h[1]) + s * 0.05, vm); } else log(v, vm); } }
      // (the ridge beam, stopped at the frame of the hole; and the frame, four poles under the straw or the bark)
      let a = r0; if (r1 - r0 > 0.05) { for (const e of H) { if (e[1] > vm - 0.06 || e[3] < vm + 0.06) continue; K.log(Pt(a, yr - 0.1, vm), Pt(e[0] - 0.03, yr - 0.1, vm), 0.07, cor); a = e[2] + 0.03; } K.log(Pt(a, yr - 0.1, vm), Pt(r1, yr - 0.1, vm), 0.07, cor); }
      for (const e of H) { const w = 0.045, u2 = [e[0] - w, e[2] + w], v2 = [e[1] - w, e[3] + w]; for (const v of v2) K.log(Pt(u2[0] - 0.12, yAt(e[0], v) - 0.05, v), Pt(u2[1] + 0.12, yAt(e[0], v) - 0.05, v), 0.05, cor); for (const u of u2) { const c = v2[0] < vm && v2[1] > vm ? [v2[0], vm, v2[1]] : v2; for (let k = 1; k < c.length; k++) K.log(Pt(u, yAt(e[0], c[k - 1]) - 0.05, c[k - 1]), Pt(u, yAt(e[0], c[k]) - 0.05, c[k]), 0.045, cor); } } });
  }
  // the shaft of a lantern (plan.lanternas, D-1245): its four sides from the hall's roof seen from under it — the flat ceiling, the
  // slopes of the open hall: yAt(x, z), a straight line but at its peak, the middle — up to the lantern's sill, facing in; round
  // the opening a frame of four boards
  function lanternShaft(K, q, yAt, wall, wood) {
    const [x0, z0, x1, z1] = q.r, y1 = q.y1, xm = (x0 + x1) / 2, zm = (z0 + z1) / 2; const [pat, col] = wood ? ['plankV', dim(ICEIL, 0.86)] : wall;
    K.as(pat, () => { for (const [a, m, b2, o] of [[[x0, z0], [xm, z0], [x1, z0], [0, 0, 1]], [[x0, z1], [xm, z1], [x1, z1], [0, 0, -1]], [[x0, z0], [x0, zm], [x0, z1], [1, 0, 0]], [[x1, z0], [x1, zm], [x1, z1], [-1, 0, 0]]])
      for (const [p, e] of [[a, m], [m, b2]]) K.quad([p[0], yAt(p[0], p[1]), p[1]], [e[0], yAt(e[0], e[1]), e[1]], [e[0], y1, e[1]], [p[0], y1, p[1]], col, o); });
    if (!K.fine) return; const w = 0.09;
    K.as('beam', () => { for (const [a, m, b2] of [[[x0 - w, z0 - w], [xm, z0 - w], [x1 + w, z0 - w]], [[x0 - w, z1 + w], [xm, z1 + w], [x1 + w, z1 + w]], [[x0 - w, z0 - w], [x0 - w, zm], [x0 - w, z1 + w]], [[x1 + w, z0 - w], [x1 + w, zm], [x1 + w, z1 + w]]])
      for (const [p, e] of [[a, m], [m, b2]]) K.log([p[0], yAt(p[0], p[1]) - 0.05, p[1]], [e[0], yAt(e[0], e[1]) - 0.05, e[1]], 0.08, IDARK); });
  }
  // the smoke's mouth of a house over the roof it opens (G.Luz3D.fumeiro): the little shaft up through the turf or the straw — of boards in the north, of clay in the first cities, black low down and the sky's light at its
  // sill —, four pegs and the cap over them, as the eye under it sees them. A drawing of its own (out.boca), there only while the eye is under it: from the street the roof is the street's, whole, with its own smoke's box
  function bocaPoco(K, plan, q) {
    const [x0, z0, x1, z1] = q.r, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, sh = plan.shell, R = sh.roof, h = R.h, n = K.st === 'nordico'; const cor = n ? [[34, 29, 26], [62, 52, 44], [150, 136, 118]] : [[52, 45, 39], [98, 84, 70], [190, 176, 154]];
    const eixo = R.along === 'z' ? 0 : 1, meia = q.cone ? sh.r : (sh.r[eixo + 2] - sh.r[eixo]) / 2, m = q.cone ? 0 : (sh.r[eixo] + sh.r[eixo + 2]) / 2, yAt = (x, z) => sh.eave + h * Math.max(0, 1 - (q.cone ? Math.hypot(x - cx, z - cz) : Math.abs((eixo ? z : x) - m)) / meia) - 0.25;
    const pts = q.cone ? Array.from({ length: 12 }, (_, k) => { const a = TAU * k / 12, r = (x1 - x0) / 2; return [cx + Math.cos(a) * r, cz + Math.sin(a) * r]; }) : [[x0, z0], [cx, z0], [x1, z0], [x1, cz], [x1, z1], [cx, z1], [x0, z1], [x0, cz]];
    K.as(n ? 'beam' : 'mud', () => { for (let k = 0; k < pts.length; k++) { const a = pts[k], b2 = pts[(k + 1) % pts.length], out = [cx - (a[0] + b2[0]) / 2, 0, cz - (a[1] + b2[1]) / 2], ya = yAt(...a), yb = yAt(...b2);
      for (const [f, g, c0, c1] of [[0, 0.45, cor[0], cor[1]], [0.45, 1, cor[1], cor[2]]]) { const P = (p, y, t) => [p[0], y + (q.y1 - y) * t, p[1]]; K.tri3(P(a, ya, f), P(b2, yb, f), P(b2, yb, g), c0, c0, c1, out); K.tri3(P(a, ya, f), P(b2, yb, g), P(a, ya, g), c0, c1, c1, out); } } });
    K.as('beam', () => { const e = 0.03; for (const [x, z] of [[x0 + e, z0 + e], [x1 - e, z0 + e], [x1 - e, z1 - e], [x0 + e, z1 - e]]) K.box(x, q.y1 - 0.02, z, 0.04, q.yc - q.y1 + 0.03, 0.04, [92, 78, 64]); K.box(cx, q.yc, cz, x1 - x0 + q.aba * 2, 0.04, z1 - z0 + q.aba * 2, [70, 58, 48]); });
  }
  // a hall of a palace open to its rafters — the great hall of the Norse, D-1221 —: the underside of its wing's gable over the room (q:
  // plan.abertos, Interiors.wingUnder), the walls' faces taken up to it from the eaves, the rafters, the ridge (the beams
  // that tie its posts go with the posts: hallTies); open under its lanterns (lan), the rafters and the ridge ending at the frame round each
  function hallRoof(K, q, r, eave, wall, lan) {
    const ax = q.ao === 'x', i = ax ? 1 : 0, u0 = r[1 - i], u1 = r[3 - i], v0 = r[i], v1 = r[i + 2], vm = (q.r[i] + q.r[i + 2]) / 2; const y = v => G.Interiors.wingUnder(q, ax ? 0 : v, ax ? v : 0); const Pt = (u, h, v) => (ax ? [u, h, v] : [v, h, u]); const yr = y(vm);
    const Vin = ax ? [0, 0, 1] : [1, 0, 0], Uin = ax ? [1, 0, 0] : [0, 0, 1], neg = d => d.map(k => -k); const wd = dim(ICEIL, 0.8); const H = (lan || []).map(l => (ax ? l.r : [l.r[1], l.r[0], l.r[3], l.r[2]])); // (the openings, along the ridge and across it)
    K.as('plankH', () => { for (const [a, b2] of [[v0, vm], [vm, v1]]) for (const p of cutRect([u0, a, u1, b2], H)) K.quad(Pt(p[0], y(p[1]), p[1]), Pt(p[2], y(p[1]), p[1]), Pt(p[2], y(p[3]), p[3]), Pt(p[0], y(p[3]), p[3]), wd, DOWN); });
    for (const l of lan || []) lanternShaft(K, l, (x, z) => y(ax ? z : x), wall, 1);
    K.as(wall[0], () => {
      for (const [v, o] of [[v0, Vin], [v1, neg(Vin)]]) if (y(v) > eave + 0.005) K.quad(Pt(u0, eave, v), Pt(u1, eave, v), Pt(u1, y(v), v), Pt(u0, y(v), v), wall[1], o);
      for (const [u, o] of [[u0, Uin], [u1, neg(Uin)]]) { K.quad(Pt(u, eave, v0), Pt(u, eave, v1), Pt(u, y(v1), v1), Pt(u, y(v0), v0), wall[1], o); K.tri(Pt(u, y(v0), v0), Pt(u, y(v1), v1), Pt(u, yr, vm), wall[1], o); } });
    if (!K.fine) return;
    K.as('beam', () => { const n = Math.max(2, Math.round((u1 - u0) / 0.8)); for (let k = 0; k <= n; k++) { const u = u0 + 0.06 + (u1 - u0 - 0.12) * k / n, h = H.find(p => u > p[0] - 0.12 && u < p[2] + 0.12); for (const v of [v0, v1]) { const e = h ? (v < vm ? h[1] - 0.09 : h[3] + 0.09) : vm; K.log(Pt(u, y(v) - 0.07, v), Pt(u, y(e) - 0.07, e), 0.055, IDARK); } }
      let a = u0; for (const p of H.slice().sort((p, q2) => p[0] - q2[0])) { K.log(Pt(a, yr - 0.14, vm), Pt(p[0] - 0.05, yr - 0.14, vm), 0.12, IDARK); a = p[2] + 0.05; } K.log(Pt(a, yr - 0.14, vm), Pt(u1, yr - 0.14, vm), 0.12, IDARK); });
  }
  // the beams of a hall open to its rafters: its posts tied down the slopes (one long beam through each frame, near the heads of its lower
  // posts, a collar between its taller ones) and across from row to row, a brace at every joint. Drawn with the posts, not with the
  // roof: a noble room whose recipe draws the posts (Sala3D's owns) draws their beams too, and these go with them
  function hallTies(K, plan, l, sem) {
    for (const q of plan.abertos || []) {
      const posts = plan.items.filter(i => i.room === q.room && i.lv === l.lv && i.kind === 'coluna' && !(sem && sem(i))); if (posts.length < 4) continue;
      const ax = q.ao === 'x', U = i => (ax ? i.x : i.z), V = i => (ax ? i.z : i.x), Pt = (u, h, v) => (ax ? [u, h, v] : [v, h, u]), foot = l.y + FLOOR_UP; const roof = v => G.Interiors.wingUnder(q, ax ? 0 : v, ax ? v : 0);
      const us = [...new Set(posts.map(i => Math.round(U(i) * 20) / 20))].sort((a, c) => a - c), rows = [...new Set(posts.map(i => Math.round(V(i) * 20) / 20))].sort((a, c) => a - c); const lo = Math.min(...posts.map(i => i.h)), hi = Math.max(...posts.map(i => i.h)), W = 0.2, H = 0.26;
      const beam = (a, b2, wd) => K.bar(a, b2, wd, [0, H, 0], IDARK), du = ax ? [W, 0, 0] : [0, 0, W], dv = ax ? [0, 0, W] : [W, 0, 0]; const yl = foot + lo - 0.45, yh = foot + hi - 0.6; const brace = (a, b2, wd) => K.bar(a, b2, wd.map(k => k * 0.6), [0, 0.12, 0], IDARK);
      K.as('beam', () => {
        const top = rows.filter(v => posts.some(i => Math.abs(V(i) - v) < 0.05 && i.h > lo + 1)); const yOf = v => (top.includes(v) ? yh : yl);
        for (const u of us) { let a = rows[0] - 0.5, b2 = rows[rows.length - 1] + 0.5; while (roof(a) < yl + H && a < rows[0]) a += 0.05; while (roof(b2) < yl + H && b2 > rows[rows.length - 1]) b2 -= 0.05; beam(Pt(u, yl, a), Pt(u, yl, b2), du);
          if (top.length > 1) beam(Pt(u, yh, top[0]), Pt(u, yh, top[top.length - 1]), du);
          for (const v of rows) for (const s of [-1, 1]) if (v + s * 0.9 > rows[0] && v + s * 0.9 < rows[rows.length - 1]) brace(Pt(u, yl - 0.75, v + s * 0.2), Pt(u, yl - 0.05, v + s * 0.85), du); }
        for (const v of rows) for (let k = 1; k < us.length; k++) { const y = yOf(v) - (top.includes(v) ? 0 : H * 0.8); beam(Pt(us[k - 1], y, v), Pt(us[k], y, v), dv); for (const [u, s] of [[us[k - 1], 1], [us[k], -1]]) brace(Pt(u + s * 0.2, y - 0.9, v), Pt(u + s * 1.0, y - 0.05, v), dv); } });
    }
  }
  // (a storey whose grid has nothing to stand on over the court — no floor, stair nor hatch there: the court is open through it)
  function courtOpenOn(plan, l, c) {
    const g = plan.grid && plan.grid.lv[l.lv]; if (!g) return false; const n = plan.grid.n, cs = plan.grid.cs, C = G.Interiors.CELL; let inner = 0;
    for (let z = Math.max(0, Math.floor(c[1] / cs)); z < Math.min(n, Math.ceil(c[3] / cs)); z++) for (let x = Math.max(0, Math.floor(c[0] / cs)); x < Math.min(n, Math.ceil(c[2] / cs)); x++) {
      const px = (x + 0.5) * cs, pz = (z + 0.5) * cs; if (!(px > c[0] && px < c[2] && pz > c[1] && pz < c[3])) continue; inner++; const k = g[z * n + x];
      if (k === C.FLOOR || k === C.STAIR || k === C.HATCH || k === C.DOOR) return false; }
    return inner > 0;
  }
  // (a court a storey over the ground has floor over — the grid's: where the body walks there, nothing of the court's stands)
  function courtCovered(plan, c) {
    const n = plan.grid.n, cs = plan.grid.cs, F = G.Interiors.CELL.FLOOR;
    for (const l of plan.levels) { if (l.lv <= 0) continue; const g = plan.grid.lv[l.lv]; if (!g) continue;
      for (let z = Math.max(0, Math.floor(c[1] / cs)); z < Math.min(n, Math.ceil(c[3] / cs)); z++) for (let x = Math.max(0, Math.floor(c[0] / cs)); x < Math.min(n, Math.ceil(c[2] / cs)); x++) { const px = (x + 0.5) * cs, pz = (z + 0.5) * cs; if (px > c[0] && px < c[2] && pz > c[1] && pz < c[3] && g[z * n + x] === F) return true; } }
    return false;
  }
  // the court's walls from their tops up to the roof: on the rooms' side to the underside the inside draws (yIn), on the court's
  // to the outside's roof over it (yOut) — the court's own sides, the outside's from afar, are put aside where the inside is
  function courtKnees(K, plan, c, yIn, yOut) {
    const [pat, col] = innerMat(K, plan.shell.mat);
    for (const sd of ['N', 'E', 'S', 'W']) {
      const F = rside(c, sd); let t = 0.2, top = 0;
      for (const w of plan.walls) { if (w.lv < 0) continue; const l = plan.levels.find(q => q.lv === w.lv); if (!l) continue; const along = F.ax ? Math.abs(w.b[1] - w.a[1]) < 1e-3 : Math.abs(w.b[0] - w.a[0]) < 1e-3; if (!along) continue;
        const cl = F.ax ? w.a[1] : w.a[0]; if (Math.abs(cl - (F.line + (F.ax ? F.o[1] : F.o[0]) * w.t / 2)) > 0.04) continue; t = w.t; top = Math.max(top, l.y + w.h); }
      if (!top) continue; const n = Math.max(1, Math.ceil((F.u1 - F.u0 + 2 * t) / 0.25)); const a0 = F.u0 - t, a1 = F.u1 + t;
      K.as(pat, () => { for (let k = 0; k < n; k++) { const a = a0 + (a1 - a0) * k / n, b2 = a0 + (a1 - a0) * (k + 1) / n;
        const pa = F.P(a, 0, 0), pb = F.P(b2, 0, 0), ra = F.P(a, 0, t), rb = F.P(b2, 0, t);
        const ya = yOut(pa[0], pa[2]), yb = yOut(pb[0], pb[2]); if (Math.max(ya, yb) > top + 0.005 && a >= F.u0 - 1e-3 && b2 <= F.u1 + 1e-3) K.quad(F.P(a, top, 0), F.P(b2, top, 0), F.P(b2, Math.max(top, yb), 0), F.P(a, Math.max(top, ya), 0), col, [-F.o[0], 0, -F.o[1]]);
        const za = yIn(ra[0], ra[2]), zb = yIn(rb[0], rb[2]); if (Math.max(za, zb) > top + 0.005) K.quad(F.P(a, top, t), F.P(b2, top, t), F.P(b2, Math.max(top, zb), t), F.P(a, Math.max(top, za), t), col, F.out); } });
    }
  }
  // the stairs between the storeys, the ladders up to a loft and down to a cellar, the steps from the ground to the door
  // (into a sunken floor, up to a house on stilts): each over its footprint, from its foot to its top as Interiors.floorY has it
  function inStair(K, plan, s) {
    if (s.volta) { voltaStair(K, plan, s); return; }
    const lv = lv => plan.levels.find(l => l.lv === lv) || (s.ys && { y: s.ys[lv === s.lv0 ? 0 : 1] }); const r = s.r; const dx = s.dir[0], dz = s.dir[1];
    const len = dx ? r[2] - r[0] : r[3] - r[1], wid = dx ? r[3] - r[1] : r[2] - r[0];
    // (a point along it — from the end it starts at — and across it, at a height)
    const at = (t, a, y) => { const sx0 = dx > 0 ? r[0] : r[2], sz0 = dz > 0 ? r[1] : r[3]; return dx ? [sx0 + dx * t, y, (r[1] + r[3]) / 2 + a] : [(r[0] + r[2]) / 2 + a, y, sz0 + dz * t]; };
    const ry = dx ? 0 : Math.PI / 2; // (a box along it: X along, as the flight runs)
    const y0 = s.kind === 'degraus' ? 0 : (lv(s.lv0) || { y: 0 }).y, y1 = s.kind === 'degraus' ? (lv(s.lv1) || { y: 0 }).y : (lv(s.lv1) || { y: y0 + 2.4 }).y;
    if (s.kind === 'escada-de-mao') {
      // (a ladder: its feet at the start, leaning to the far end — up through a hatch to its floor, under the lid; against a
      // loft's edge, a hand-hold over it)
      const top = s.hole ? Math.max(y0, y1) - 0.02 : Math.max(y0, y1) + 0.9, bot = Math.min(y0, y1); const tb = len - 0.08, ta = 0.08;
      K.as('beam', () => { for (const a of [-wid / 2 + 0.06, wid / 2 - 0.06]) K.log(at(ta, a, bot + FLOOR_UP), at(tb, a, top), 0.03, IWOOD);
        const n = Math.max(2, Math.round((top - bot) / 0.28)); for (let k = 1; k < n; k++) { const f = k / n; const p = at(ta + (tb - ta) * f, -wid / 2 + 0.06, bot + (top - bot) * f), q = at(ta + (tb - ta) * f, wid / 2 - 0.06, bot + (top - bot) * f); K.log(p, q, 0.02, IDARK); } });
      return;
    }
    const rise = y1 - y0; const n = Math.max(2, Math.round(Math.abs(rise) / 0.19)); const run = len / n; const lo = Math.min(y0, y1), hi = Math.max(y0, y1);
    const put = (c, sx, sy, sz, col, ch) => K.g.put(bevelGeo(sx, sy, sz, ch), R3.mat(K.x0 + c[0], K.y0 + c[1], K.z0 + c[2], ry), K.c(col));
    // (the low flight of stone to a door: solid, each block from the floor up to its tread — the last one the floor it reaches —,
    // its edges eased)
    if (s.kind === 'degraus' && !(y1 > 0.6)) {
      K.as('stone', () => { for (let k = 0; k < n; k++) { const tr = y0 + rise * (k + 1) / n; const hh = tr - lo; if (hh < 0.01) continue; put(at(run * (k + 0.5), 0, lo), run + 0.002, hh + FLOOR_UP, wid, ISTONE, 0.02); } });
      return;
    }
    // (a stair of wood — between the storeys, up to a floor on posts — is open, D-713: its two strings along the slope, a tread for
    // each step housed between them, the room seen under the treads, a rail with its posts on the side no wall stands along; the
    // rail stays under the floor above where a lid shuts the hole it comes up through)
    const WD0 = (G.Movel3D && G.Movel3D.WOOD[K.st]) || [IWOOD, IDARK], S = 0.055, D = 0.26;
    // (a home's stair is one carpenter's, of the same boards from the foot to the head — the pine of the land, not the dark wood of a hall: beside the fire its strings were two strokes of ink, L-2946c)
    const WD = LAR[K.b.type] ? [WD0[0], WD0[1].map((v, i) => Math.round(v + (WD0[0][i] - v) * 0.62))] : WD0;
    const nose = t => y0 + rise / n + rise * t / len; // (the line over the treads' upper corners)
    const along = dx ? [dx, 0, 0] : [0, 0, dz], across = dx ? [0, 0, 1] : [1, 0, 0];
    const clipY = (poly, yv, above) => { const o = []; for (let i = 0; i < poly.length; i++) { const p = poly[i], q = poly[(i + 1) % poly.length]; const pin = above ? p[1] >= yv - 1e-6 : p[1] <= yv + 1e-6, qin = above ? q[1] >= yv - 1e-6 : q[1] <= yv + 1e-6; if (pin) o.push(p); if (pin !== qin) { const f = (yv - p[1]) / (q[1] - p[1]); o.push([p[0] + (q[0] - p[0]) * f, yv]); } } return o; };
    // (a board of the profile poly — [t along, y up] —, from a0 to a1 across: its two faces and its rim)
    const prism = (poly, a0, a1, col) => {
      if (poly.length < 3) return; const P0 = poly.map(([t, y]) => at(t, a0, y)), P1 = poly.map(([t, y]) => at(t, a1, y));
      for (let i = 1; i + 1 < poly.length; i++) { K.tri(P0[0], P0[i], P0[i + 1], col, across.map(v => -v)); K.tri(P1[0], P1[i], P1[i + 1], col, across); }
      const ct = poly.reduce((s2, p) => s2 + p[0], 0) / poly.length, cy = poly.reduce((s2, p) => s2 + p[1], 0) / poly.length;
      for (let i = 0; i < poly.length; i++) { const j = (i + 1) % poly.length; const et = poly[j][0] - poly[i][0], ey = poly[j][1] - poly[i][1]; let nt = ey, ny = -et;
        if (nt * ((poly[i][0] + poly[j][0]) / 2 - ct) + ny * ((poly[i][1] + poly[j][1]) / 2 - cy) < 0) { nt = -nt; ny = -ny; }
        K.quad(P0[i], P0[j], P1[j], P1[i], col, [along[0] * nt, ny, along[2] * nt]); }
    };
    // (the strings' top a hair under the line of the treads' fronts: the treads ride over them, and no foot finds them higher)
    K.as('beam', () => { for (const sd of [-1, 1]) { const a = sd * (wid / 2 - S / 2);
      let poly = [[0, nose(0) - 0.005], [len, nose(len) - 0.005], [len, nose(len) - 0.005 - D], [0, nose(0) - 0.005 - D]];
      poly = clipY(clipY(poly, lo, true), hi, false); prism(poly, a - S / 2, a + S / 2, WD[1]); } });
    // (the treads: a board each over its step's run — never over the next one's: the foot finds each step where the plan has it —;
    // the one that would lie on the floor below — a stair down — is that floor)
    K.as('plankH', () => { for (let k = 0; k < n; k++) { const tr = y0 + rise * (k + 1) / n; if (Math.abs(tr - lo) < 0.01) continue;
      put(at(run * (k + 0.5), 0, tr - 0.045), run + 0.002, 0.045 + FLOOR_UP, wid - 2 * S + 0.012, WD[0], 0.008); } });
    // (the hand-rail, on the side a wall stands along — the plan's grid just past the side, along the flight —: a rail on its brackets
    // out of the wall, where the body never is (the plan keeps it a body's half off a wall). The open side has none: the plan lets the
    // body walk to that edge, and nothing is drawn where it can stand — T-1720)
    const g = plan.grid, C = G.Interiors && G.Interiors.CELL, lg = g && C && g.lv[rise >= 0 ? s.lv0 : s.lv1];
    const walled = sd => { if (!lg) return false; let n2 = 0; for (const f of [0.2, 0.5, 0.8]) { const p = at(len * f, sd * (wid / 2 + 0.15), 0); const i = Math.floor(p[0] / g.cs), j = Math.floor(p[2] / g.cs);
      if (i < 0 || j < 0 || i >= g.n || j >= g.n) continue; const c = lg[j * g.n + i]; if (c === C.WALL) n2++; } return n2 >= 2; };
    const lid = s.hole && !grandWell(s); const top = lid ? hi - 0.15 : hi + 2;
    let ta = 0.1, tb = len - 0.1; const railY = t => nose(t) + 0.88;
    if (rise >= 0) tb = Math.min(tb, (top - 0.88 - y0 - rise / n) * len / rise); else ta = Math.max(ta, (top - 0.88 - y0 - rise / n) * len / rise);
    if (tb - ta > 0.45) K.as('beam', () => { for (const sd of [-1, 1]) { if (!walled(sd)) continue; const a = sd * (wid / 2 - 0.06), aw = sd * (wid / 2 - 0.005);
      K.log(at(ta, a, railY(ta)), at(tb, a, railY(tb)), 0.024, WD[0]);
      const m = Math.max(1, Math.round((tb - ta) / 0.9)); for (let q = 0; q <= m; q++) { const t = ta + (tb - ta) * q / m; K.log(at(t, aw, railY(t) - 0.05), at(t, a, railY(t) - 0.01), 0.012, IIRON); } } });
  }
  // (a box of a size, its edges eased ch wide — the faces' normals their own, the chamfer bending the light from one face to the
  // next: no raw box, BIBLIA §1 —, centred on x and z, its foot at 0: made once a size)
  const BEV = new Map();
  function bevelGeo(sx, sy, sz, ch) {
    const key = sx.toFixed(3) + '|' + sy.toFixed(3) + '|' + sz.toFixed(3) + '|' + ch; let gg = BEV.get(key); if (gg) return gg;
    ch = Math.max(0, Math.min(ch, sx * 0.3, sy * 0.3, sz * 0.3)); const h = [sx / 2, sy / 2, sz / 2], c = [0, sy / 2, 0]; const P = [], Nn = [];
    const oth = a => (a === 0 ? [1, 2] : a === 1 ? [0, 2] : [0, 1]);
    const pt = (a, sg) => { const b = oth(a); const p = [0, 0, 0]; p[a] = c[a] + sg[a] * h[a]; p[b[0]] = c[b[0]] + sg[b[0]] * (h[b[0]] - ch); p[b[1]] = c[b[1]] + sg[b[1]] * (h[b[1]] - ch); return p; };
    const nrm = (a, s) => { const n = [0, 0, 0]; n[a] = s; return n; };
    const tri = (A, B, Cc, nA, nB, nC, out) => { const u = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], v = [Cc[0] - A[0], Cc[1] - A[1], Cc[2] - A[2]];
      if ((u[1] * v[2] - u[2] * v[1]) * out[0] + (u[2] * v[0] - u[0] * v[2]) * out[1] + (u[0] * v[1] - u[1] * v[0]) * out[2] < 0) { const t = B; B = Cc; Cc = t; const tn = nB; nB = nC; nC = tn; }
      P.push(A[0], A[1], A[2], B[0], B[1], B[2], Cc[0], Cc[1], Cc[2]); Nn.push(nA[0], nA[1], nA[2], nB[0], nB[1], nB[2], nC[0], nC[1], nC[2]); };
    const sg3 = (a, s, e1, e2) => { const b = oth(a); const sg = [0, 0, 0]; sg[a] = s; sg[b[0]] = e1; sg[b[1]] = e2; return sg; };
    for (let a = 0; a < 3; a++) for (const s of [-1, 1]) { const n = nrm(a, s); const q = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([e1, e2]) => pt(a, sg3(a, s, e1, e2))); tri(q[0], q[1], q[2], n, n, n, n); tri(q[0], q[2], q[3], n, n, n, n); }
    if (ch > 0) {
      for (let a = 0; a < 3; a++) for (let b = a + 1; b < 3; b++) { const t = 3 - a - b; for (const sa of [-1, 1]) for (const sb of [-1, 1]) {
        const sg = st => { const q = [0, 0, 0]; q[a] = sa; q[b] = sb; q[t] = st; return q; };
        const A0 = pt(a, sg(-1)), A1 = pt(a, sg(1)), B0 = pt(b, sg(-1)), B1 = pt(b, sg(1)); const nA = nrm(a, sa), nB = nrm(b, sb); const out = sg(0);
        tri(A0, A1, B1, nA, nA, nB, out); tri(A0, B1, B0, nA, nB, nB, out); } }
      for (const x of [-1, 1]) for (const y of [-1, 1]) for (const z of [-1, 1]) { const sg = [x, y, z]; tri(pt(0, sg), pt(1, sg), pt(2, sg), nrm(0, x), nrm(1, y), nrm(2, z), sg); }
    }
    gg = { attributes: { position: { array: new Float32Array(P) }, normal: { array: new Float32Array(Nn) } }, index: null }; BEV.set(key, gg); return gg;
  }
  // a piece of furniture in its own frame: a across its front, n out of it (its users stand at +n), y up from its foot
  function piece(K, it, y0) {
    const c = Math.cos(it.ry || 0), s = Math.sin(it.ry || 0); const P = (a, n) => [it.x + a * c + n * s, it.z - a * s + n * c];
    const F = {
      // (a part of no size is not drawn turned inside out: a piece the plan gave no length — the Norse inn's bench-bed, L-578 —
      // had its pelts −6 cm wide, their faces the wrong way)
      box(a, y, n, sa, sy, sn, col, pat, ry2) { if (sa < 0 || sy < 0 || sn < 0) return; const p = P(a, n); K.as(pat || 0, () => K.box(p[0], y0 + y, p[1], sa, sy, sn, col, (it.ry || 0) + (ry2 || 0))); },
      cyl(a, y, n, r, h, col, pat) { const p = P(a, n); K.as(pat || 0, () => K.cyl(p[0], y0 + y, p[1], r, h, col)); },
      sph(a, y, n, r, col, sy, pat) { const p = P(a, n); K.as(pat || 0, () => K.sph(p[0], y0 + y, p[1], r, col, sy)); },
      log(a0, ya, n0, a1, yb, n1, r, col, pat) { const p = P(a0, n0), q = P(a1, n1); K.as(pat || 0, () => K.log([p[0], y0 + ya, p[1]], [q[0], y0 + yb, q[1]], r, col)); },
      legs(w, d, h, r, col) { for (const ea of [-1, 1]) for (const en of [-1, 1]) F.box(ea * (w / 2 - r), 0, en * (d / 2 - r), r * 2, h, r * 2, col, 'beam'); },
      hv: k => K.hv(9000 + (it.k | 0) * 37 + k),
    };
    return F;
  }
  // the furniture by its kind (Interiors' catalogue, int-moveis.js): w across its front, d deep, h high — what each is made of
  const FURN = {
    cama(F, it) { const { w, d } = it; F.legs(w, d, 0.3, 0.035, IDARK); F.box(0, 0.25, 0, w, 0.12, d, IWOOD, 'plankH'); F.box(0, 0.37, 0.02, w - 0.08, 0.13, d - 0.1, ILINEN, 'linen'); F.box(0, 0.25, -d / 2 + 0.025, w, 0.55, 0.05, IDARK, 'plankV');
      const k = it.places >= 2 || w > 1.2 ? 2 : 1; for (let q = 0; q < k; q++) F.box(k === 2 ? (q ? 1 : -1) * w / 4 : 0, 0.5, -d / 2 + 0.25, k === 2 ? w / 2 - 0.12 : w - 0.3, 0.08, 0.32, ILINEN, 'linen');
      F.box(0, 0.5, d * 0.16, w - 0.04, 0.03, d * 0.6, F.hv(1) < 0.5 ? IWOOL : [128, 92, 70], 'wool'); },
    'cama-casal'(F, it) { FURN.cama(F, it); },
    esteira(F, it) { const { w, d } = it; F.box(0, 0, 0, w, 0.03, d, ISTRAW, 'esteira'); F.log(-w / 2 + 0.08, 0.1, -d / 2 + 0.16, w / 2 - 0.08, 0.1, -d / 2 + 0.16, 0.07, IWOOL, 'wool'); },
    'esteira-casal'(F, it) { const { w, d } = it; F.box(0, 0, 0, w, 0.04, d, ISTRAW, 'esteira'); for (const e of [-1, 1]) F.log(e * w / 4 - w / 5, 0.11, -d / 2 + 0.16, e * w / 4 + w / 5, 0.11, -d / 2 + 0.16, 0.07, IWOOL, 'wool');
      F.box(0, 0.04, d * 0.12, w - 0.06, 0.025, d * 0.55, F.hv(2) < 0.5 ? IWOOL : [128, 92, 70], 'wool'); },
    fogareiro(F, it, cx) { const { w, h } = it; F.cyl(0, 0, 0, w / 2 - 0.05, h - 0.06, ICLAY, 'mud'); F.box(0, 0.08, w / 2 - 0.1, 0.18, 0.14, 0.1, [40, 32, 28]); F.cyl(0, h - 0.06, 0, w / 2 - 0.12, 0.05, ICARVAO); F.cyl(0.03, h - 0.03, 0, 0.12, 0.14, ...FERRO(cx)); },
    nicho(F, it) { const { w, d } = it; F.box(w * 0.18, 0, 0, w * 0.34, 0.12, d - 0.06, IWOOD, 'plankH'); }, // (its jar and bowl were drawn without cause: L-1880)
    'banco-cama'(F, it) { const { w, d, h } = it; F.box(0, 0, 0, w, h - 0.05, d, dim(IWOOD, 0.9), 'plankH'); F.box(0, h - 0.05, 0, w, 0.05, d, IWOOD, 'plankH');
      const k = Math.max(1, Math.floor(w / 0.7 + 1e-6)); for (let q = 0; q < k; q++) F.box(-w / 2 + w * (q + 0.5) / k, h, -0.04, Math.min(0.62, w / k - 0.06), 0.05, d - 0.18, q % 2 ? [120, 96, 70] : [150, 126, 92], 'fur'); },
    // (the board that opens a northern bench, there while somebody sleeps on it — fill: B3.fillOf —; by day it stands behind the bench: L-2929e)
    'tabua-noite'(F, it, cx) { if (!(cx && cx.fill > 0)) return; const { w, d, h } = it, k = Math.max(1, Math.floor(w / 0.7 + 1e-6)); F.box(0, h - 0.06, 0, w, 0.06, d, IWOOD, 'plankH'); for (const e of [-1, 1]) F.box(e * (w / 2 - 0.1), 0, d / 2 - 0.08, 0.08, h - 0.06, 0.08, IDARK, 'beam');
      for (let q = 0; q < k; q++) F.box(-w / 2 + w * (q + 0.5) / k, h, -0.04, Math.min(0.62, w / k - 0.06), 0.05, d - 0.12, q % 2 ? [120, 96, 70] : [150, 126, 92], 'fur'); },
    berco(F, it) { const { w, d } = it; F.box(0, 0.12, 0, w, 0.3, d, IWOOD, 'plankH'); F.box(0, 0.3, 0, w - 0.08, 0.1, d - 0.08, ILINEN, 'linen'); for (const e of [-1, 1]) F.box(0, 0, e * (d / 2 - 0.1), w + 0.06, 0.12, 0.06, IDARK, 'beam'); },
    lar(F, it) { const { w, d } = it; F.box(0, 0, -d / 2 + 0.06, w, 0.25, 0.12, ISTONE, 'stone'); F.box(0, 0, d / 2 - 0.06, w, 0.25, 0.12, ISTONE, 'stone'); F.box(-w / 2 + 0.06, 0, 0, 0.12, 0.25, d - 0.24, ISTONE, 'stone'); F.box(w / 2 - 0.06, 0, 0, 0.12, 0.25, d - 0.24, ISTONE, 'stone');
      F.box(0, 0, 0, w - 0.24, 0.06, d - 0.24, IASH, 'soil'); F.box(0, 0.06, 0, w * 0.35, 0.05, d * 0.3, ICARVAO); F.log(-w * 0.2, 0.1, -d * 0.2, w * 0.2, 0.12, d * 0.2, 0.045, IDARK, 'bark'); F.log(w * 0.2, 0.1, -d * 0.2, -w * 0.2, 0.12, d * 0.2, 0.045, IDARK, 'bark'); },
    fogao(F, it, cx) { const { w, d, h } = it; F.box(0, 0, 0, w, h, d, ISTONE, 'stone'); F.box(0, 0.15, d / 2, w * 0.42, 0.3, 0.02, [36, 30, 28]); F.box(0, 0.17, d / 2 - 0.02, w * 0.3, 0.08, 0.04, ICARVAO);
      F.cyl(-w * 0.22, h, 0, 0.13, 0.18, ...FERRO(cx)); const hy = Math.min(cx.ceil - 0.25, h + 0.75); F.box(0, hy, -0.04, w * 0.9, 0.35, d * 0.7, dim(ISTONE, 0.9), 'stone'); if (cx.ceil > hy + 0.36) F.box(0, hy + 0.35, -d / 2 + 0.18, 0.34, cx.ceil - hy - 0.35, 0.32, dim(ISTONE, 0.85), 'stone'); },
    forno(F, it) { const { w, d, h } = it; F.box(0, 0, 0, w, h * 0.45, d, ISTONE, 'stone'); F.sph(0, h * 0.5, 0, w / 2 - 0.04, ICLAY, h * 0.5, 'mud'); F.box(0, h * 0.45, d / 2 - 0.08, 0.3, 0.22, 0.12, [40, 32, 28]); },
    // (on three legs of metal; who has none keeps his charcoal in a bowl of clay on a foot of clay)
    braseiro(F, it, cx) { const { h } = it, M = FERRO(cx); if (M[1] === 'mud') { F.cyl(0, 0, 0, 0.17, 0.06, ...M); F.cyl(0, 0.06, 0, 0.1, h - 0.24, ...M); F.cyl(0, h - 0.18, 0, 0.19, 0.08, ...M); F.cyl(0, h - 0.1, 0, 0.23, 0.08, ...M); F.cyl(0, h - 0.025, 0, 0.18, 0.025, ICARVAO); return; }
      for (let k = 0; k < 3; k++) { const a = k * TAU / 3; F.log(Math.cos(a) * 0.2, 0, Math.sin(a) * 0.2, Math.cos(a) * 0.08, h - 0.1, Math.sin(a) * 0.08, 0.015, ...M); }
      F.cyl(0, h - 0.14, 0, 0.22, 0.12, ...M); F.cyl(0, h - 0.03, 0, 0.17, 0.03, ICARVAO); },
    mesa(F, it) { const { w, d, h } = it; F.legs(w, d, h - 0.05, 0.035, IDARK); F.box(0, h - 0.05, 0, w, 0.05, d, IWOOD, 'plankH'); },
    'mesa-baixa'(F, it) { FURN.mesa(F, it); },
    // (the table of a house between its two benches along its depth — one bench, the board to the wall's side, where the piece
    // is narrow —: the plan seats who eats on the benches, w/2 − 0.16 out; a bowl, a jug and the bread on the board — D-196)
    'mesa-casa'(F, it) { const { w, d, h } = it; const sy = it.seat || 0.45, two = w >= 1.05, tw = two ? w - 0.72 : w - 0.4, ta = two ? 0 : -0.2;
      for (const ea of [-1, 1]) for (const en of [-1, 1]) F.box(ta + ea * (tw / 2 - 0.05), 0, en * (d / 2 - 0.12), 0.07, h - 0.05, 0.07, IDARK, 'beam');
      F.box(ta, h - 0.05, 0, tw, 0.05, d - 0.06, IWOOD, 'plankH');
      for (const e of two ? [-1, 1] : [1]) { const a = e * (w / 2 - 0.16); F.box(a, sy - 0.05, 0, 0.3, 0.05, d - 0.04, IWOOD, 'plankH'); for (const s of [-1, 1]) F.box(a, 0, s * (d / 2 - 0.16), 0.24, sy - 0.05, 0.05, IDARK, 'plankV'); } },
    'banco-comer'(F, it) { FURN.banco(F, it); },
    // (the mat a household eats round, on the ground — D-196: the pot and the bowls on it are the house's own, with their cause — the
    // decoration, G.Dentro3D —, never drawn here: L-1880)
    'esteira-comer'(F, it) { const { w, d } = it; F.box(0, 0, 0, w, 0.025, d, ISTRAW, 'esteira'); },
    banco(F, it) { const { w, d, h } = it; for (const e of [-1, 1]) F.box(e * (w / 2 - 0.12), 0, 0, 0.05, h - 0.05, d - 0.04, IDARK, 'plankV'); F.box(0, h - 0.05, 0, w, 0.05, d, IWOOD, 'plankH'); },
    arca(F, it) { const { w, d, h } = it; F.box(0, 0, 0, w, h - 0.06, d, IWOOD, 'plankH'); F.box(0, h - 0.06, 0, w + 0.02, 0.06, d + 0.02, IDARK, 'plankH'); for (const e of [-1, 1]) F.box(e * w / 4, 0, 0, 0.04, h + 0.005, d + 0.025, IIRON, 'iron'); },
    // (a keeping piece shows how full it is when the world says — cx.fill, Interiors.state: its share of the store it holds —, the
    // shelves filled from the bottom up; told nothing, as a piece of furniture is)
    despensa(F, it, cx) { const { w, d, h } = it; for (const e of [-1, 1]) F.box(e * (w / 2 - 0.02), 0, 0, 0.04, h, d, IDARK, 'plankV'); for (const y of [0.04, 0.6, 1.12, h - 0.04]) F.box(0, y, 0, w - 0.08, 0.03, d, IWOOD, 'plankH'); if (cx && cx.nua) return;
      const told = cx && Number.isFinite(cx.fill); const shown = told ? Math.round(G.clamp(cx.fill, 0, 1) * 9) : 9; let q = 0;
      for (const y of [0.07, 0.63, 1.15]) for (let k = 0; k < 3; k++) { const a = -w / 2 + 0.2 + (w - 0.4) * k / 2; if (told ? q++ < shown : F.hv(k + y * 10) < 0.7) F.cyl(a, y, 0, 0.08 + F.hv(k + 5) * 0.04, 0.2 + F.hv(k + 7) * 0.12, ICLAY); } },
    jarros(F, it) { const { w, d, h } = it; const n = w > 0.8 ? 3 : 2; for (let k = 0; k < n; k++) { const a = -w / 2 + w * (k + 0.5) / n, r = Math.min(d / 2 - 0.03, w / n / 2 - 0.02) * (0.85 + F.hv(k) * 0.15), hh = h * (0.75 + F.hv(k + 3) * 0.25);
      F.sph(a, hh / 2 - 0.02, 0, r, dim(ICLAY, 0.85 + F.hv(k + 6) * 0.2), hh / 2 - 0.04, 'mud'); F.cyl(a, hh - 0.12, 0, r * 0.45, 0.12, dim(ICLAY, 0.8)); } },
    cesto(F, it) { const { w, d, h } = it; F.cyl(-w * 0.22, 0, 0, Math.min(d / 2, w / 4) - 0.02, h * 0.7, ISTRAW, 'wicker'); F.cyl(w * 0.24, 0, 0.03, Math.min(d / 2, w / 4) - 0.06, h * 0.5, dim(ISTRAW, 0.9), 'wicker'); },
    lenha(F, it) { const { w, d, h } = it; const rows = Math.max(2, Math.round(h / 0.15)), per = Math.max(2, Math.round(d / 0.15)); for (let j = 0; j < rows; j++) for (let k = 0; k < per; k++) { const n = -d / 2 + d * (k + 0.5) / per + (j % 2 ? 0.035 : 0); if (Math.abs(n) > d / 2 - 0.05) continue;
      F.log(-w / 2 + 0.02, 0.07 + j * 0.13, n, w / 2 - 0.02, 0.07 + j * 0.13, n, 0.065, dim(IWOOD, 0.85 + F.hv(j * 7 + k) * 0.25), 'bark'); } },
    tear(F, it) { const { w, d, h } = it; for (const e of [-1, 1]) F.box(e * (w / 2 - 0.05), 0, -d / 2 + 0.1, 0.08, h, 0.08, IDARK, 'beam'); for (const y of [0.3, h - 0.1]) F.box(0, y, -d / 2 + 0.1, w, 0.08, 0.1, IWOOD, 'beam');
      F.box(0, 0.42, -d / 2 + 0.1, w - 0.22, h - 0.6, 0.015, F.hv(2) < 0.5 ? [176, 70, 54] : [72, 104, 150], 'linen'); F.box(0, 0, d / 2 - 0.18, w * 0.6, 0.45, 0.3, IWOOD, 'plankH'); },
    baia(F, it, cx) { const { w, d, h } = it; F.box(0, 0, 0, w, 0.04, d, dim(IWOOD, 0.8), 'plankH'); F.box(0, 0, -d / 2 + 0.03, w, Math.min(1, h), 0.06, IWOOD, 'plankH'); for (const e of [-1, 1]) F.box(e * (w / 2 - 0.03), 0, 0, 0.06, Math.min(1, h), d, IWOOD, 'plankH');
      // (the sacks heaped in the bay, as many as it holds: rows of three, a second layer over the first)
      const n = cx && Number.isFinite(cx.fill) ? Math.round(G.clamp(cx.fill, 0, 1) * 6) : 0;
      for (let q = 0; q < n; q++) { const row = Math.floor(q / 3) % 2, i = q % 3; F.sph(-w / 2 + 0.36 + (w - 0.72) * i / 2, 0.24 + row * 0.36, -d / 2 + 0.38 + row * 0.12, 0.26, dim(ILINEN, 0.82 + F.hv(q) * 0.12), 0.2, 'linen'); } },
    prateleira(F, it, cx) { FURN.despensa(F, it, cx); },
    tulha(F, it, cx) { const { w, d, h } = it; F.box(0, 0, 0, w, h - 0.05, d, IWOOD, 'plankV'); F.box(0, h - 0.05, 0, w + 0.04, 0.05, d + 0.04, IDARK, 'plankH');
      // (the grain up to how full it is — a bin of the people's stock shows its share —; told nothing, near the top)
      const f = cx && Number.isFinite(cx.fill) ? G.clamp(cx.fill, 0, 1) : 1; if (f > 0.01) F.box(0, 0.06 + (h - 0.14) * f, 0, w - 0.1, 0.02, d - 0.1, [214, 186, 120]); },
    pipas(F, it) { const { w, d, h } = it; for (const e of [-1, 1]) F.box(0, 0, e * (d / 2 - 0.08), w, 0.12, 0.08, IDARK, 'beam'); const r = Math.min(h / 2 - 0.08, w / 4 - 0.02);
      for (const e of [-1, 1]) F.log(e * w / 4, 0.12 + r, -d / 2 + 0.04, e * w / 4, 0.12 + r, d / 2 - 0.04, r, IWOOD, 'plankV'); },
    'mesa-conferencia'(F, it) { const { w, d, h } = it; FURN.mesa(F, it); F.box(w * 0.25, h, -0.05, 0.03, 0.4, 0.03, IIRON, 'iron'); F.box(w * 0.25, h + 0.38, -0.05, 0.4, 0.02, 0.02, IIRON, 'iron'); for (const e of [-1, 1]) F.cyl(w * 0.25 + e * 0.18, h + 0.18, -0.05, 0.07, 0.02, [168, 136, 70]);
      F.box(-w * 0.2, h, 0.02, 0.3, 0.02, 0.22, [200, 184, 150]); },
    banca(F, it) { const { w, d, h } = it; F.box(0, 0, d / 2 - 0.025, w, h - 0.05, 0.05, IWOOD, 'plankV'); F.legs(w, d, h - 0.05, 0.035, IDARK); F.box(0, h - 0.05, 0, w, 0.05, d, IWOOD, 'plankH');
      for (let k = 0; k < 3; k++) F.cyl(-w / 2 + w * (k + 0.5) / 3, h, 0, 0.16, 0.1, k === 1 ? ISTRAW : dim(ISTRAW, 0.85), 'wicker'); },
    balcao(F, it) { const { w, d, h } = it; F.box(0, 0, 0, w, h - 0.05, d - 0.06, IWOOD, 'plankV'); F.box(0, h - 0.05, 0, w + 0.06, 0.05, d, IDARK, 'plankH'); },
    // (a shop's little stall: a banca of its own size)
    banquinha(F, it) { FURN.banca(F, it); },
    // (a board on two brackets against the wall, a hand and a half up, and on it only what the house keeps there — cx.fill, its share of the
    // store it holds; told nothing, nothing —, in pots of its people's clay, or, where it never had the potter's ware, in turned wood with a
    // lid: a pot and a bowl of one red clay stood on every shelf of every people, full or empty — L-2257)
    'prateleira-parede'(F, it, cx) { const { w, d, h } = it; for (const e of [-1, 1]) F.box(e * (w / 2 - 0.1), 0, -d / 2 + 0.03, 0.035, 0.11, 0.06, IDARK, 'beam'); F.box(0, 0.11, 0, w, 0.03, d, IWOOD, 'plankH');
      const L = cx && cx.look, n = Math.max(2, Math.min(5, Math.floor((w - 0.06) / 0.17))), shown = cx && Number.isFinite(cx.fill) ? Math.ceil(G.clamp(cx.fill, 0, 1) * n - 0.02) : 0;
      const wood = !!L && !L.barro, base = wood ? IWOOD : (L && G.Movel3D.CLAY[L.civ]) || ICLAY, top = h - 0.15;
      for (let k = 0; k < shown; k++) { const a = -w / 2 + w * (k + 0.5) / n, r = 0.052 + F.hv(k + 3) * 0.02, hh = top * (wood ? 0.62 + F.hv(k + 5) * 0.2 : 0.7 + F.hv(k + 5) * 0.3), z = (F.hv(k + 9) - 0.5) * 0.04, c = dim(base, 0.84 + F.hv(k + 7) * 0.24);
        if (wood) { F.cyl(a, 0.14, z, r, hh, c, 'plankV'); F.cyl(a, 0.14 + hh, z, r * 1.08, 0.014, dim(c, 0.8), 'plankH'); }
        else { F.cyl(a, 0.14, z, r * 0.72, 0.012, dim(c, 0.86), 'mud'); F.cyl(a, 0.152, z, r, hh * 0.66 - 0.012, c, 'mud'); F.cyl(a, 0.14 + hh * 0.66, z, r * 0.58, hh * 0.34, dim(c, 0.92), 'mud'); } } },
    // (a rail of pegs high on the wall, the baskets hung from it on their cords)
    'cesto-pendurado'(F, it) { const { w, d, h } = it; F.box(0, h - 0.06, -d / 2 + 0.03, w, 0.06, 0.06, IDARK, 'beam'); const n = w > 0.6 ? 2 : 1;
      for (let k = 0; k < n; k++) { const a = n === 1 ? 0 : (k ? 1 : -1) * w / 4; const r = Math.min(d / 2 - 0.02, w / n / 2 - 0.03); const hb = h * (0.5 + F.hv(k) * 0.12);
        F.cyl(a, 0.02, 0.02, r, hb, dim(ISTRAW, 0.9 + F.hv(k + 2) * 0.15), 'wicker'); F.box(a, hb, -d / 2 + 0.06, 0.012, h - 0.06 - hb, 0.012, [120, 104, 76], 'rope'); } },
    // (a loading pallet: planks laid on three battens, a hand off the floor)
    estrado(F, it) { const { w, d, h } = it; for (const e of [-1, 0, 1]) F.box(e * (w / 2 - 0.06), 0, 0, 0.09, h - 0.05, d, IDARK, 'beam'); const n = Math.max(3, Math.round(d / 0.16));
      for (let k = 0; k < n; k++) F.box(0, h - 0.05, -d / 2 + d * (k + 0.5) / n, w, 0.05, d / n - 0.02, dim(IWOOD, 0.88 + F.hv(k) * 0.18), 'plankH'); },
    bancada(F, it) { const { w, d, h } = it; F.legs(w, d, h - 0.08, 0.045, IDARK); F.box(0, h - 0.08, 0, w, 0.08, d, IWOOD, 'plankH'); F.box(0, 0.15, 0, w - 0.1, 0.03, d - 0.1, dim(IWOOD, 0.85), 'plankH');
      F.log(-w * 0.25, h + 0.03, 0.05, -w * 0.25 + 0.28, h + 0.03, 0.05, 0.02, IDARK); F.box(-w * 0.25 + 0.3, h, 0.05, 0.12, 0.07, 0.07, IWOOD); F.box(w * 0.3, h, -0.05, 0.22, 0.1, 0.12, IIRON, 'iron'); },
    'forja-fogo'(F, it, cx) { const { w, d, h } = it; F.box(0, 0, 0, w, h - 0.1, d, ISTONE, 'stone'); F.box(0, h - 0.1, 0, w * 0.55, 0.06, d * 0.55, ICARVAO); F.box(0, h - 0.1, -d / 2 + 0.1, w, 0.25, 0.2, dim(ISTONE, 0.9), 'stone');
      const hy = Math.min(cx.ceil - 0.3, h + 0.8); F.box(0, hy, -0.05, w * 0.85, 0.3, d * 0.8, dim(ISTONE, 0.85), 'stone'); if (cx.ceil > hy + 0.31) F.box(0, hy + 0.3, -d / 2 + 0.2, 0.4, cx.ceil - hy - 0.3, 0.4, dim(ISTONE, 0.8), 'stone');
      F.box(-w / 2 + 0.2, h - 0.1, d / 2 - 0.14, 0.3, 0.14, 0.24, [112, 82, 60], 'leather'); },
    bigorna(F, it) { F.cyl(0, 0, 0, 0.2, 0.5, IWOOD, 'bark'); F.box(0, 0.5, 0, 0.42, 0.17, 0.16, IIRON, 'iron'); F.box(0.2, 0.58, 0, 0.14, 0.07, 0.09, IIRON, 'iron'); },
    tina(F, it) { const { w, h } = it; F.cyl(0, 0, 0, w / 2 - 0.02, h, IWOOD, 'plankV'); F.cyl(0, h - 0.08, 0, w / 2 - 0.05, 0.01, [52, 70, 82]); },
    'roda-oleiro'(F, it) { F.cyl(0, 0.04, 0, 0.32, 0.07, IWOOD, 'plankH'); F.cyl(0, 0.1, 0, 0.03, 0.52, IDARK); F.cyl(0, 0.62, 0, 0.18, 0.04, IWOOD); F.cyl(0, 0.66, 0, 0.09, 0.12, ICLAY, 'mud'); },
    'forno-olaria'(F, it) { const { w, h } = it; F.cyl(0, 0, 0, w / 2 - 0.02, h * 0.32, ISTONE, 'stone'); F.sph(0, h * 0.5, 0, w / 2 - 0.05, ICLAY, h * 0.5, 'mud'); F.box(0, 0.1, w / 2 - 0.12, 0.36, 0.34, 0.2, [40, 32, 28]); },
    // (a rack of boards with the pots drying on them: as many boards as its height holds — the god's low racks of the potter's
    // yard, 0.7 m, two; a tall one, three —, the pots on each to under its top; a post every 1.2 m along it)
    secador(F, it) { const { w, d, h } = it; const m = Math.max(1, Math.ceil((w - 0.06) / 1.2)); for (let k = 0; k <= m; k++) F.box(-w / 2 + 0.03 + (w - 0.06) * k / m, 0, 0, 0.05, h, d, IDARK, 'beam');
      const n = Math.max(1, Math.min(3, Math.round(h / 0.45))), np = Math.max(2, Math.round((w - 0.3) / 0.36));
      for (let j = 0; j < n; j++) { const y = (h - 0.2) * (j + 1) / n; F.box(0, y, 0, w - 0.06, 0.03, d, IWOOD, 'plankH'); for (let k = 0; k < np; k++) F.cyl(-w / 2 + 0.2 + (w - 0.4) * k / (np - 1), y + 0.03, 0, 0.08, 0.15, dim(ICLAY, 0.92 + F.hv(j * 9 + k) * 0.12), 'mud'); } },
    // (the fire on the floor of a round hut — T-161 —: eight stones round its ashes, the embers, two logs across; its light, FIRE_K)
    'fogo-chao'(F, it) { const r = Math.min(it.w, it.d) / 2;
      for (let k = 0; k < 8; k++) { const a = k * TAU / 8; F.cyl(Math.cos(a) * (r - 0.06), 0, Math.sin(a) * (r - 0.06), 0.06, Math.min(it.h || 0.15, 0.12), k % 2 ? ISTONE : dim(ISTONE, 0.88), 'stone'); }
      F.cyl(0, 0, 0, r - 0.11, 0.03, IASH, 'soil'); F.cyl(0, 0.03, 0, r * 0.42, 0.03, ICARVAO);
      F.log(-r * 0.55, 0.07, -r * 0.3, r * 0.55, 0.09, r * 0.3, 0.035, IDARK, 'bark'); F.log(-r * 0.55, 0.07, r * 0.3, r * 0.55, 0.09, -r * 0.3, 0.035, IDARK, 'bark'); },
    // (the trestle table of a yard and its two benches, one piece: the board on its two trestles in the middle, a bench along
    // each side where the plan seats the eaters — d/2 − 0.175 out, the seat's height —; a jug, a cup and a bowl on it)
    'mesa-terreiro'(F, it) { const { w, d, h } = it; const sy = it.seat || 0.45, nb = d / 2 - 0.175;
      for (const e of [-1, 1]) { F.box(e * (w / 2 - 0.3), 0, 0, 0.08, h - 0.05, 0.62, IDARK, 'plankV'); F.box(0, sy - 0.05, e * nb, w - 0.1, 0.05, 0.3, IWOOD, 'plankH'); for (const s of [-1, 1]) F.box(s * (w / 2 - 0.2), 0, e * nb, 0.06, sy - 0.05, 0.24, IDARK, 'plankV'); }
      F.box(0, 0.22, 0, w - 0.66, 0.06, 0.06, IDARK, 'beam'); F.box(0, h - 0.05, 0, w - 0.1, 0.05, 0.78, IWOOD, 'plankH');
    }, // (its jar, its cup and its bowl stood on it by day and by night, whoever was at home: what is on a table is the table's hour, G.Dentro3D's — L-2902)
    // (the potter's tank: four walls of clay and in it the wet clay, up to how full it is — told nothing, near the brim)
    'tanque-barro'(F, it, cx) { const { w, d, h } = it; for (const e of [-1, 1]) { F.box(0, 0, e * (d / 2 - 0.04), w, h, 0.08, ICLAY, 'mud'); F.box(e * (w / 2 - 0.04), 0, 0, 0.08, h, d - 0.16, ICLAY, 'mud'); }
      const f = cx && Number.isFinite(cx.fill) ? G.clamp(cx.fill, 0, 1) : 0.85; const top = 0.04 + (h - 0.14) * f;
      F.box(0, 0, 0, w - 0.16, top, d - 0.16, [128, 92, 66], 'mud'); F.box(0, top, 0, w - 0.22, 0.008, d - 0.22, [102, 78, 60]); },
    // (the moulding floor: a bed of sand, the wooden mould at its corner and rows of fresh bricks drying on it)
    eira(F, it) { const { w, d } = it; F.box(0, 0, 0, w, 0.02, d, [204, 180, 136], 'soil');
      const ma = -w / 2 + 0.32, mn = d / 2 - 0.26; for (const e of [-1, 1]) { F.box(ma, 0.02, mn + e * 0.11, 0.5, 0.05, 0.025, IWOOD, 'plankH'); F.box(ma + e * 0.24, 0.02, mn, 0.025, 0.05, 0.22, IWOOD, 'plankH'); }
      for (let j = 0; j < 3; j++) for (let k = 0; k < 4; k++) { const a = -w / 2 + 0.75 + k * (w - 1.0) / 3, n = -d / 2 + 0.3 + j * (d - 0.75) / 2; if (F.hv(j * 5 + k) < 0.85) F.box(a, 0.02, n, 0.26, 0.07, 0.13, dim([158, 112, 78], 0.9 + F.hv(j * 5 + k + 40) * 0.15), 'mud'); } },
    // (a stack of bricks on its boards, as high as the store it holds is full — told nothing, most of the way)
    'pilha-tijolos'(F, it, cx) { const { w, d, h } = it; F.box(0, 0, 0, w, 0.06, d, IDARK, 'plankH');
      const f = cx && Number.isFinite(cx.fill) ? G.clamp(cx.fill, 0, 1) : 0.8; const hh = Math.max(0.08, (h - 0.06) * f);
      F.box(0, 0.06, 0, w - 0.06, hh, d - 0.06, [176, 92, 62], 'brick'); if (hh < h - 0.2) F.box(-w * 0.18, 0.06 + hh, 0, w * 0.45, 0.08, d - 0.2, [170, 88, 60], 'brick'); },
    // (the great jar: its foot, the swelling body, the neck and the rim, a lid of wood)
    talha(F, it) { const { w, h } = it; const r = w / 2 - 0.03, hb = h * 0.37;
      F.cyl(0, 0, 0, 0.14, 0.06, dim(ICLAY, 0.8), 'mud'); F.sph(0, 0.06 + hb, 0, r, ICLAY, hb, 'mud'); F.cyl(0, h * 0.72, 0, r * 0.45, h * 0.2, dim(ICLAY, 0.92), 'mud'); F.cyl(0, h * 0.92, 0, r * 0.58, 0.05, dim(ICLAY, 0.8), 'mud'); F.cyl(0, h * 0.92 + 0.05, 0, r * 0.52, 0.025, IWOOD, 'plankH'); },
    // (the case of scrolls: its sides, back and top, five shelves, and on them the rolls lying front to back, as many as it
    // keeps — the scrolls of the building's own store; told nothing, most of them)
    estante(F, it, cx) { const { w, d, h } = it; for (const e of [-1, 1]) F.box(e * (w / 2 - 0.02), 0, 0, 0.04, h, d, IDARK, 'plankV'); F.box(0, 0, -d / 2 + 0.015, w - 0.08, h, 0.03, dim(IWOOD, 0.8), 'plankV'); F.box(0, h - 0.04, 0, w, 0.04, d, IDARK, 'plankH');
      const ys = [0.06, 0.46, 0.86, 1.26, 1.66].filter(y => y < h - 0.3); for (const y of ys) F.box(0, y, 0, w - 0.08, 0.03, d - 0.03, IWOOD, 'plankH');
      const per = Math.max(2, Math.floor((w - 0.12) / 0.075)); const told = cx && Number.isFinite(cx.fill); const all = ys.length * per; const shown = told ? Math.round(G.clamp(cx.fill, 0, 1) * all) : all; let q = 0;
      for (const y of ys) for (let k = 0; k < per; k++) { if (told ? q++ >= shown : F.hv(k * 7 + y * 31) > 0.78) continue; const a = -w / 2 + 0.08 + (w - 0.16) * (k + 0.5) / per, r = 0.03 + F.hv(k + y * 13) * 0.008;
        F.log(a, y + 0.03 + r, -d / 2 + 0.06, a, y + 0.03 + r, d / 2 - 0.05, r, F.hv(k * 3 + y * 17) < 0.5 ? [214, 200, 164] : [196, 172, 128], 'linen'); } },
    // (the reading table: its legs and board, a scroll open on each side where the readers sit, the rolls at its ends; a lamp)
    'mesa-leitura'(F, it) { const { w, d, h } = it; F.legs(w, d, h - 0.05, 0.035, IDARK); F.box(0, h - 0.05, 0, w, 0.05, d, IWOOD, 'plankH');
      for (const [a, n] of [[-w * 0.2, d * 0.2], [w * 0.2, -d * 0.2]]) { F.box(a, h, n, 0.4, 0.006, 0.22, [224, 210, 172]); for (const e of [-1, 1]) F.log(a + e * 0.2, h + 0.026, n - 0.12, a + e * 0.2, h + 0.026, n + 0.12, 0.026, [202, 186, 148]); }
      F.cyl(0, h, 0, 0.05, 0.04, ICLAY, 'mud'); },
    // (the speaker's stone where no form draws it: a block of the people's stone, a slab a little wider over it)
    tribuna(F, it) { const { w, d, h } = it; F.box(0, 0, 0, w - 0.06, h - 0.06, d - 0.06, ISTONE, 'stone'); F.box(0, h - 0.06, 0, w, 0.06, d, dim(ISTONE, 1.06), 'stone'); },
    'bancada-ourives'(F, it) { FURN.bancada(F, it); },
    fornalha(F, it) { const { w, h } = it; F.cyl(0, 0, 0, w / 2 - 0.02, h, ISTONE, 'stone'); F.box(0, 0.12, w / 2 - 0.08, 0.2, 0.22, 0.12, ICARVAO); },
    cepo(F, it) { const { w, h } = it; F.cyl(0, 0, 0, w / 2 - 0.04, h, dim(IWOOD, 0.85), 'bark'); F.box(0.05, h, 0, 0.26, 0.02, 0.12, IIRON, 'iron', 0.4); },
    ganchos(F, it) { const { w, d, h } = it; F.box(0, h - 0.08, -d / 2 + 0.1, w, 0.08, 0.08, IDARK, 'beam'); for (let k = 0; k < 4; k++) { const a = -w / 2 + w * (k + 0.5) / 4; F.box(a, h - 0.3, -d / 2 + 0.1, 0.015, 0.22, 0.015, IIRON, 'iron');
      if (F.hv(k) < 0.75) F.sph(a, h - 0.62, -d / 2 + 0.12, 0.13, [150, 70, 60], 0.32, 'leather'); } },
    'mesa-escriba'(F, it, cx) { const { w, d, h } = it; FURN.mesa(F, it); if (cx && cx.nua) return; for (let k = 0; k < 3; k++) F.log(-w * 0.3 + k * 0.12, h + 0.03, -0.1, -w * 0.3 + k * 0.12, h + 0.03, 0.14, 0.025, [214, 200, 164]); F.cyl(w * 0.3, h, -0.12, 0.04, 0.06, [40, 34, 30]); },
    cofre(F, it) { const { w, d, h } = it; F.box(0, 0, 0, w, h, d, IDARK, 'plankH'); for (const e of [-1, 0, 1]) F.box(e * w * 0.35, 0, 0, 0.05, h + 0.01, d + 0.015, IIRON, 'iron'); F.box(0, h * 0.55, d / 2, 0.1, 0.12, 0.03, [168, 136, 70]); },
    redes(F, it) { const { w, d, h } = it; F.box(0, h - 0.06, -d / 2 + 0.06, w, 0.06, 0.06, IDARK, 'beam'); F.box(0, 0.5, -d / 2 + 0.08, w - 0.1, h - 0.6, 0.03, [150, 140, 110], 'rope'); F.cyl(-w * 0.25, 0, 0.05, 0.18, 0.4, ISTRAW, 'wicker'); F.cyl(w * 0.25, 0, 0.05, 0.16, 0.32, ISTRAW, 'wicker'); },
    entulho(F, it) { const { w, d, h } = it; for (let k = 0; k < 6; k++) F.box((F.hv(k) - 0.5) * w * 0.8, 0, (F.hv(k + 9) - 0.5) * d * 0.8, 0.2 + F.hv(k + 3) * 0.3, h * (0.3 + F.hv(k + 5) * 0.7), 0.2 + F.hv(k + 7) * 0.3, dim(ISTONE, 0.75 + F.hv(k + 11) * 0.3), 'rock', F.hv(k + 13) * 3); },
    // ---- the temple (int-civicos.js): the god's image on its plinth, the altar, the benches and the mats of the faithful, a lamp
    idolo(F, it) { const { w, d, h } = it; const ph = Math.min(0.7, h * 0.3); F.box(0, 0, 0, w, ph, d, ISTONE, 'stone'); F.box(0, ph - 0.06, 0, w + 0.04, 0.06, d + 0.04, dim(ISTONE, 0.9), 'stone');
      const s = h - ph; F.cyl(0, ph, -0.02, Math.min(w, d) * 0.3, s * 0.62, IGOLD); F.box(0, ph + s * 0.5, -0.02, Math.min(w * 0.7, 0.56), s * 0.14, Math.min(d * 0.5, 0.3), IGOLD);
      F.sph(0, ph + s * 0.74, -0.02, Math.min(w, d) * 0.2, IGOLD, Math.min(w, d) * 0.22); F.cyl(0, ph + s * 0.86, -0.02, Math.min(w, d) * 0.12, s * 0.12, dim(IGOLD, 0.85)); },
    altar(F, it) { const { w, d, h } = it; F.box(0, 0, 0, w - 0.06, h - 0.07, d - 0.06, ISTONE, 'stone'); F.box(0, h - 0.07, 0, w, 0.07, d, dim(ISTONE, 1.06), 'stone');
      F.cyl(0, h, 0.04, 0.12, 0.06, dim(IGOLD, 0.9)); for (const e of [-1, 1]) { F.cyl(e * (w / 2 - 0.12), h, -0.1, 0.03, 0.14, ILINEN); F.cyl(e * (w / 2 - 0.12), h + 0.14, -0.1, 0.012, 0.03, ICARVAO); } },
    'banco-fieis'(F, it) { FURN.banco(F, it); },
    'esteira-oracao'(F, it) { const { w, d, h } = it; F.box(0, 0, 0, w, Math.max(0.015, h - 0.01), d, IRUG, 'wool'); F.box(0, 0.002, 0, w - 0.12, Math.max(0.016, h - 0.008), d - 0.12, dim(IRUG, 1.25), 'wool'); },
    lampadario(F, it, cx) { const { w, h } = it, M = FERRO(cx), P = M[1] === 'mud' ? [IDARK, 'beam'] : M; F.cyl(0, 0, 0, w * 0.38, 0.05, ...P); F.cyl(0, 0.05, 0, 0.022, h - 0.16, ...P); F.cyl(0, h - 0.11, 0, w * 0.28, 0.05, ...M); F.cyl(0, h - 0.06, 0, 0.03, 0.05, ICARVAO); },
    // ---- the barracks: the cots, the weapons' rack, the training post
    catre(F, it) { const { w, d } = it; F.legs(w, d, 0.3, 0.03, IDARK); F.box(0, 0.3, 0, w, 0.05, d, IWOOD, 'plankH'); F.box(0, 0.35, 0.02, w - 0.08, 0.07, d - 0.12, ILINEN, 'linen');
      F.box(0, 0.42, d / 2 - 0.32, w - 0.1, 0.03, 0.4, F.hv(1) < 0.5 ? IWOOL : [118, 98, 72], 'wool'); },
    armeiro(F, it) { const { w, d, h } = it; for (const e of [-1, 1]) F.box(e * (w / 2 - 0.04), 0, -d / 2 + 0.06, 0.07, h, 0.07, IDARK, 'beam'); for (const y of [0.25, h * 0.55, h - 0.12]) F.box(0, y, -d / 2 + 0.06, w, 0.06, 0.06, IWOOD, 'beam'); }, // (the rack alone: the arms on it are the people's own — js/dentro-poder.js, L-2340)
    manequim(F, it) { const { w, h } = it; for (const r of [0, Math.PI / 2]) F.box(0, 0, 0, w, 0.08, 0.1, IDARK, 'beam', r); F.cyl(0, 0.08, 0, 0.06, h - 0.1, IWOOD, 'bark'); F.box(0, h * 0.72, 0, w * 0.95, 0.07, 0.08, IWOOD, 'beam');
      F.sph(0, h * 0.42, 0, 0.17, ISTRAW, 0.24, 'wicker'); F.sph(0, h - 0.12, 0, 0.11, ISTRAW, 0.11, 'wicker'); },
    // ---- the jail: the straw to sleep on, the bucket, the board of the keys
    palha(F, it) { const { w, d, h } = it; F.box(0, 0, 0, w, Math.max(0.03, h - 0.04), d, ISTRAW, 'wicker');
      for (let k = 0; k < 4; k++) { const r = Math.min(w, d) * (0.16 + F.hv(k + 8) * 0.06); F.sph((F.hv(k) - 0.5) * (w - 2 * r - 0.04), h * 0.5, (F.hv(k + 4) - 0.5) * (d - 2 * r - 0.04), r, dim(ISTRAW, 0.9 + F.hv(k + 2) * 0.15), h * 0.45, 'wicker'); } },
    balde(F, it) { const { w, h } = it; const r = w / 2 - 0.03; F.cyl(0, 0, 0, r, h - 0.08, IWOOD, 'plankV'); for (const y of [0.05, h - 0.16]) F.cyl(0, y, 0, r + 0.006, 0.02, IIRON, 'iron');
      F.log(-r, h - 0.08, 0, 0, h - 0.01, 0, 0.008, IIRON); F.log(0, h - 0.01, 0, r, h - 0.08, 0, 0.008, IIRON); },
    chaves(F, it) { const { w, d, h } = it; F.box(0, 0, -d / 2 + 0.02, w, h, 0.03, IWOOD, 'plankH'); for (let k = 0; k < 4; k++) { const a = -w / 2 + 0.1 + (w - 0.2) * k / 3; F.box(a, h * 0.7, -d / 2 + 0.05, 0.015, 0.015, 0.04, IIRON, 'iron'); if (F.hv(k) < 0.8) F.box(a, h * 0.38, -d / 2 + 0.06, 0.035, 0.16, 0.012, dim(IGOLD, 0.7), 'iron'); } },
    // ---- the baths: the pool one goes down into, the tub, the furnace, the pegs for the clothes
    piscina(F, it) { const { w, d, h } = it; const t = 0.16; F.box(0, 0, 0, w - 2 * t, 0.03, d - 2 * t, dim(ISTONE, 1.1), 'tile');
      for (const e of [-1, 1]) { F.box(0, 0, e * (d / 2 - t / 2), w, h, t, ISTONE, 'stone'); F.box(e * (w / 2 - t / 2), 0, 0, t, h, d - 2 * t, ISTONE, 'stone'); } F.box(0, h - 0.14, 0, w - 2 * t, 0.02, d - 2 * t, IWATER); },
    'tina-banho'(F, it) { const { w, d, h } = it; F.box(0, 0, 0, w, h - 0.04, d, IWOOD, 'plankV'); for (const y of [0.08, h - 0.16]) F.box(0, y, 0, w + 0.012, 0.03, d + 0.012, IIRON, 'iron'); F.box(0, h - 0.12, 0, w - 0.1, 0.02, d - 0.1, IWATER); },
    'fornalha-banho'(F, it) { const { w, d, h } = it; F.box(0, 0, 0, w, h, d, ISTONE, 'stone'); F.box(0, 0.1, d / 2 - 0.02, w * 0.45, 0.32, 0.03, [36, 30, 28]); F.box(0, 0.12, d / 2 - 0.04, w * 0.32, 0.12, 0.04, ICARVAO);
      F.box(0, h - 0.04, 0, w + 0.04, 0.04, d + 0.04, dim(ISTONE, 0.9), 'stone'); },
    cabide(F, it) { const { w, d, h } = it; F.box(0, h - 0.08, -d / 2 + 0.03, w, 0.07, 0.05, IDARK, 'beam'); const n = Math.max(2, Math.round(w / 0.3));
      for (let k = 0; k < n; k++) { const a = -w / 2 + w * (k + 0.5) / n; F.box(a, h - 0.1, -d / 2 + 0.08, 0.02, 0.02, 0.07, IWOOD); if (F.hv(k) < 0.7) F.box(a, 0, -d / 2 + 0.1, w / n - 0.06, h - 0.12, 0.03, F.hv(k + 3) < 0.5 ? ILINEN : [156, 92, 70], 'linen'); } },
    // ---- the tavern's vat, the chief's seat, the court's fountain
    cuba(F, it) { const { w, h } = it; const r = w / 2 - 0.03; F.cyl(0, 0, 0, r, h - 0.05, IWOOD, 'plankV'); for (const y of [0.1, h * 0.5, h - 0.2]) F.cyl(0, y, 0, r + 0.008, 0.035, IIRON, 'iron'); F.cyl(0, h - 0.08, 0, r - 0.04, 0.02, [118, 72, 46]); },
    trono(F, it) { const { w, d, h } = it; F.box(0, 0, 0, w, 0.12, d, IDARK, 'plankH'); F.box(0, 0.12, 0.04, w - 0.12, 0.36, d - 0.14, IWOOD, 'plankV'); F.box(0, 0.48, 0.05, w - 0.16, 0.08, d - 0.2, IRUG, 'wool');
      F.box(0, 0.12, -d / 2 + 0.07, w, h - 0.12, 0.12, IWOOD, 'plankV'); F.box(0, h - 0.1, -d / 2 + 0.07, w + 0.06, 0.1, 0.16, dim(IGOLD, 0.85)); for (const e of [-1, 1]) F.box(e * (w / 2 - 0.05), 0.48, 0.02, 0.1, 0.32, d - 0.1, IDARK, 'beam'); },
    // ---- the hall of state (D-1220): each piece's plain shape, drawn where its people's own model is not
    // (the dais: its three steps of stone, as the plan's own — Interiors' piso —, a runner of wool up its middle)
    'estrado-trono'(F, it) { const { w, d, h } = it; F.box(0, 0, 0, w, 0.15, d, dim(ISTONE, 0.94), 'ashlar'); F.box(0, 0.15, -0.15, w, 0.15, d - 0.3, ISTONE, 'ashlar'); F.box(0, 0.3, -0.3, w, h - 0.3, d - 0.6, dim(ISTONE, 1.06), 'ashlar');
      F.box(0, h, -0.3, 1.3, 0.008, d - 0.6, IRUG, 'wool'); F.box(0, 0.3, d / 2 - 0.45, 1.3, 0.008, 0.3, IRUG, 'wool'); F.box(0, 0.15, d / 2 - 0.15, 1.3, 0.008, 0.3, IRUG, 'wool'); },
    'trono-estado'(F, it) { const { w, d, h } = it; F.box(0, 0, 0, w, 0.1, d, dim(ISTONE, 0.85), 'ashlar'); F.box(0, 0.1, 0.02, w - 0.14, 0.34, d - 0.14, IWOOD, 'plankV'); F.box(0, 0.44, 0.06, w - 0.26, 0.06, d - 0.24, IRUG, 'wool');
      F.box(0, 0.1, -d / 2 + 0.09, w - 0.06, h - 0.32, 0.14, IWOOD, 'plankV'); F.box(0, h - 0.22, -d / 2 + 0.09, w + 0.04, 0.09, 0.2, dim(IGOLD, 0.9)); F.box(0, h - 0.13, -d / 2 + 0.09, w * 0.5, 0.13, 0.12, dim(IGOLD, 0.8));
      for (const e of [-1, 1]) { F.box(e * (w / 2 - 0.09), 0.44, 0.04, 0.14, 0.3, d - 0.2, IDARK, 'beam'); F.sph(e * (w / 2 - 0.09), 0.76, d / 2 - 0.14, 0.09, dim(IGOLD, 0.9), 0.08); } },
    // (a column: its base, its shaft in two drums, its head under the ceiling; the posts of the hall of planks — thinner — of wood)
    coluna(F, it) { const { w, h } = it; const post = w < 0.7, st = post ? IDARK : dim(ISTONE, 1.08), pt = post ? 'bark' : 'marble', r = w / 2;
      F.box(0, 0, 0, w, post ? 0.18 : 0.24, w, post ? ISTONE : dim(ISTONE, 0.95), 'marble'); F.cyl(0, post ? 0.18 : 0.24, 0, r * 0.82, h - (post ? 0.4 : 0.8), st, pt); if (post) { F.box(0, h - 0.22, 0, w * 0.8, 0.22, w * 0.8, IDARK, 'beam'); return; }
      F.cyl(0, 0.24, 0, r * 0.92, 0.12, dim(ISTONE, 1.0), 'marble'); F.cyl(0, h - 0.56, 0, r * 0.94, 0.28, dim(ISTONE, 1.0), 'marble'); F.box(0, h - 0.28, 0, w, 0.28, w, dim(ISTONE, 1.1), 'marble'); },
    // (a statue lying watch on its plinth: a great cat at rest, facing the door)
    // (its body low and long, its head square with its ears up and a broad mane over the shoulders: a beast at once from any side)
    estatua(F, it) { const { w, d, h } = it; const p = h * 0.4, c = dim(ISTONE, 1.05), M = 'marble', r = w * 0.3, m = d * 0.14; F.box(0, 0, 0, w, p - 0.06, d, ISTONE, 'ashlar'); F.box(0, p - 0.06, 0, w - 0.06, 0.06, d - 0.06, dim(ISTONE, 1.08), M);
      F.box(0, p, -d * 0.12, w * 0.46, r * 1.5, d * 0.62, c, M); F.box(0, p + r * 1.5, -d * 0.12, w * 0.32, r * 0.35, d * 0.58, c, M); F.box(w * 0.14, p, -d * 0.45, w * 0.6, 0.1, 0.1, c, M);
      for (const e of [-1, 1]) { F.box(e * w * 0.27, p, -d * 0.29, 0.14, r * 1.35, d * 0.24, c, M); F.box(e * w * 0.28, p, -d * 0.14, 0.15, 0.13, d * 0.26, c, M); F.box(e * w * 0.19, p, d * 0.27, 0.17, 0.14, d * 0.34, c, M); F.box(e * w * 0.15, h - 0.13, m + 0.1, 0.1, 0.13, 0.07, c, M); }
      F.box(0, p, m, w * 0.6, h * 0.24, 0.42, c, M); F.box(0, p + h * 0.2, m, w * 0.66, h * 0.33, 0.3, dim(ISTONE, 0.98), M); F.box(0, h - 0.56, m + 0.24, w * 0.42, 0.44, 0.34, c, M); F.box(0, h - 0.54, m + 0.44, w * 0.24, 0.19, 0.14, c, M); },
    'braseiro-estado'(F, it) { const { w, h } = it; for (let k = 0; k < 3; k++) { const a = k * TAU / 3 + 0.5; F.log(Math.cos(a) * w * 0.4, 0, Math.sin(a) * w * 0.4, Math.cos(a) * w * 0.26, h - 0.22, Math.sin(a) * w * 0.26, 0.03, IIRON, 'iron'); }
      F.cyl(0, h * 0.35, 0, w * 0.3, 0.03, IIRON, 'iron'); F.cyl(0, h - 0.26, 0, w * 0.36, 0.1, IIRON, 'iron'); F.cyl(0, h - 0.16, 0, w * 0.48, 0.13, IIRON, 'iron'); F.cyl(0, h - 0.05, 0, w * 0.4, 0.05, IASH); F.cyl(0, h - 0.02, 0, w * 0.26, 0.03, ICARVAO); },
    'banco-corte'(F, it) { const { w, d, h } = it; F.box(0, h - 0.07, 0, w, 0.07, d, IWOOD, 'plankH'); for (const e of [-1, 0, 1]) F.box(e * (w / 2 - 0.16), 0, 0, 0.1, h - 0.07, d - 0.06, IDARK, 'plankV'); },
    // (the low hearths of the small houses, till their models come — the interiors 3, B5 —: open, the ash seen in them and the flame over it. By the box of what has no drawing
    // the light of the evening came out of a closed lid, and a flame was seen in the north's houses only: L-2904l)
    'lareira-redonda'(F, it) { const r = Math.min(it.w, it.d) / 2, n = 12; F.cyl(0, 0, 0, r - 0.1, 0.05, IASH, 'soil'); for (let k = 0; k < n; k++) { const a = TAU * k / n; F.box(Math.cos(a) * (it.w / 2 - 0.07), 0, Math.sin(a) * (it.d / 2 - 0.07), 0.14, it.h * (0.5 + F.hv(k) * 0.12), TAU * r / n + 0.01, dim(ICLAY, 0.8 + F.hv(k + 5) * 0.14), 'mud', -a); } },
    'lareira-baixa'(F, it) { FURN['lareira-redonda'](F, it); }, 'fogo-canto'(F, it) { FURN['lareira-redonda'](F, it); },
    'forno-cupula'(F, it) { FURN.forno(F, it); }, // (the game's oven, its dome and its mouth to the room)
    // (the north's long fire where its model, made for the hall's three metres, does not reach — a house's metre —: a kerb of stones, the ash and the embers between them)
    'fogo-comprido'(F, it) { const { w, d, h } = it, m = Math.max(3, Math.round(w / 0.3)), q = Math.max(1, Math.round((d - 0.28) / 0.3)); F.box(0, 0, 0, w - 0.2, h * 0.38, d - 0.2, IASH, 'soil'); F.box(0, h * 0.38, 0, w * 0.6, 0.03, d * 0.34, ICARVAO);
      for (const s of [0, 1]) { for (let k = 0; k < m; k++) F.box(w * ((k + 0.5) / m - 0.5), 0, (s - 0.5) * (d - 0.14), w / m - 0.012, h * (0.84 + F.hv(k + s * 13) * 0.16), 0.14, dim(ISTONE, 0.8 + F.hv(k + s * 13 + 5) * 0.2), 'stone');
        for (let k = 0; k < q; k++) F.box((s - 0.5) * (w - 0.14), 0, (d - 0.28) * ((k + 0.5) / q - 0.5), 0.14, h * (0.84 + F.hv(k + s * 13 + 40) * 0.16), (d - 0.28) / q - 0.012, dim(ISTONE, 0.8 + F.hv(k + s * 13 + 45) * 0.2), 'stone'); } },
    'tres-pedras'(F, it) { const r = Math.min(it.w, it.d) / 2; F.cyl(0, 0, 0, r - 0.06, 0.03, IASH, 'soil'); for (let k = 0; k < 3; k++) { const a = TAU * (k / 3 + 0.0833 + F.hv(k) * 0.03); F.box(Math.cos(a) * (r - 0.13), 0, Math.sin(a) * (r - 0.13), 0.19, it.h * 0.78, 0.22, dim(ISTONE, 0.82 + F.hv(k + 3) * 0.16), 'stone', -a); } },
    'lar-redondo'(F, it) { const { w, h } = it; const r = w / 2; F.cyl(0, 0, 0, r - 0.12, h * 0.4, IASH, 'soil'); const n = 16; for (let k = 0; k < n; k++) { const a = TAU * k / n; F.box(Math.cos(a) * (r - 0.16), 0, Math.sin(a) * (r - 0.16), 0.3, h * (0.92 + F.hv(k) * 0.08), TAU * (r - 0.16) / n - 0.02, dim(ISTONE, 0.92 + F.hv(k + 5) * 0.14), 'stone', -a); }
      F.cyl(0, h * 0.4, 0, r * 0.42, 0.05, ICARVAO); for (let k = 0; k < 4; k++) { const a = k * Math.PI / 4 + 0.3; F.log(Math.cos(a) * r * 0.5, h * 0.4 + 0.06, Math.sin(a) * r * 0.5, -Math.cos(a) * r * 0.5, h * 0.4 + 0.1 + k * 0.03, -Math.sin(a) * r * 0.5, 0.06, IDARK, 'bark'); } },
    // ---- the hall of the council: its table on trestles, its high-backed seats
    'mesa-conselho'(F, it) { const { w, d, h } = it; const n = Math.max(2, Math.round(w / 2) + 1); for (let k = 0; k < n; k++) { const a = -w / 2 + 0.4 + (w - 0.8) * k / (n - 1); F.box(a, 0, 0, 0.12, 0.08, d - 0.24, IDARK, 'beam'); F.box(a, 0.08, 0, 0.1, h - 0.2, d * 0.42, IDARK, 'plankV'); F.box(a, h - 0.12, 0, 0.12, 0.05, d - 0.2, IDARK, 'beam'); }
      F.box(0, 0.2, 0, w - 0.9, 0.08, 0.08, IDARK, 'beam'); F.box(0, h - 0.07, 0, w, 0.07, d, IWOOD, 'plankH'); },
    'cadeira-alta'(F, it) { const { w, d, h } = it; F.legs(w - 0.06, d - 0.06, 0.42, 0.035, IDARK); F.box(0, 0.42, 0, w - 0.04, 0.05, d - 0.04, IWOOD, 'plankH'); F.box(0, 0.47, -d / 2 + 0.05, w - 0.06, h - 0.47, 0.06, IWOOD, 'plankV'); F.box(0, h - 0.06, -d / 2 + 0.05, w, 0.06, 0.08, IDARK, 'beam');
      for (const e of [-1, 1]) { F.box(e * (w / 2 - 0.04), 0.66, 0, 0.05, 0.05, d - 0.08, IDARK, 'beam'); F.box(e * (w / 2 - 0.04), 0.47, d / 2 - 0.07, 0.05, 0.19, 0.05, IDARK, 'beam'); } },
    cadeira(F, it) { const { w, d, h } = it; F.legs(w - 0.06, d - 0.06, 0.41, 0.03, IDARK); F.box(0, 0.41, 0, w - 0.04, 0.04, d - 0.04, IWOOD, 'plankH'); for (const e of [-1, 1]) F.box(e * (w / 2 - 0.06), 0.45, -d / 2 + 0.05, 0.05, h - 0.45, 0.05, IDARK, 'beam'); for (const y of [0.6, 0.76, h - 0.09]) F.box(0, y, -d / 2 + 0.05, w - 0.14, 0.09, 0.03, IWOOD, 'plankH'); },
    // ---- the rooms of a court (int-poder.js, D-1080): each piece's plain shape, until its people's own model comes
    // (the couch of a feast: its legs, its frame, the mattress, the cushion rolled at its right hand's end — the diners' left elbow — and one between them)
    'leito-banquete'(F, it) { const { w, d } = it; F.legs(w, d, 0.36, 0.045, IDARK); F.box(0, 0.32, 0, w, 0.08, d, IWOOD, 'plankH'); F.box(0, 0.4, 0, w - 0.06, 0.1, d - 0.06, IRUG, 'wool'); const s = it.hand < 0 ? -1 : 1;
      F.box(s * (w / 2 - 0.04), 0.32, 0, 0.08, 0.33, d, IDARK, 'plankV'); for (let k = 0; k < 3; k++) F.log(s * (w / 2 - 0.2 - k * w / 3), 0.57, -d / 2 + 0.1, s * (w / 2 - 0.2 - k * w / 3), 0.57, d / 2 - 0.12, 0.08, k % 2 ? ILINEN : IWOOL, 'wool'); },
    'mesa-banquete'(F, it) { const { w, d, h } = it; F.box(0, h - 0.05, 0, w, 0.05, d, IWOOD, 'plankH'); for (const e of [-1, 1]) { F.box(e * (w / 2 - 0.12), 0, 0, 0.08, h - 0.05, d * 0.6, IDARK, 'plankV'); F.box(e * (w / 2 - 0.12), 0, 0, 0.12, 0.05, d * 0.8, IDARK, 'beam'); } },
    'mesinha-banquete'(F, it) { const { w, d, h } = it; F.legs(w, d, h - 0.04, 0.025, IDARK); F.box(0, h - 0.04, 0, w, 0.04, d, IWOOD, 'plankH'); },
    'mesa-cavalete'(F, it) { const { w, d, h } = it; F.box(0, h - 0.05, 0, w, 0.05, d, IWOOD, 'plankH'); for (const e of [-1, 1]) for (const s of [-1, 1]) F.log(e * (w / 2 - 0.4), 0, s * d * 0.42, e * (w / 2 - 0.4), h - 0.05, s * d * 0.12, 0.035, IDARK, 'bark'); for (const e of [-1, 1]) F.box(e * (w / 2 - 0.4), h - 0.12, 0, 0.08, 0.07, d - 0.1, IDARK, 'beam'); },
    'cadeira-leao'(F, it) { const { w, d, h } = it; F.legs(w - 0.04, d - 0.04, 0.4, 0.035, IDARK); for (const e of [-1, 1]) F.box(e * (w / 2 - 0.06), 0, d / 2 - 0.03, 0.09, 0.05, 0.12, IDARK, 'beam'); F.box(0, 0.4, 0, w - 0.04, 0.05, d - 0.04, ISTRAW, 'wicker'); F.box(0, 0.45, -d / 2 + 0.05, w - 0.06, h - 0.45, 0.05, IWOOD, 'plankV'); },
    'esteira-banquete'(F, it) { const { w, d, h } = it; F.box(0, 0, 0, w, h - 0.015, d, ISTRAW, 'esteira'); F.box(0, h - 0.015, 0, w - 0.16, 0.015, d - 0.16, dim(ISTRAW, 0.8), 'esteira'); },
    braseirinho(F, it) { const { w, h } = it; for (let k = 0; k < 3; k++) { const a = k * TAU / 3; F.cyl(Math.cos(a) * w * 0.28, 0, Math.sin(a) * w * 0.28, 0.03, 0.08, ICLAY, 'mud'); } F.cyl(0, 0.06, 0, w * 0.34, 0.05, ICLAY, 'mud'); F.cyl(0, 0.11, 0, w * 0.46, h - 0.11, dim(ICLAY, 0.9), 'mud'); F.cyl(0, h - 0.004, 0, w * 0.38, 0.008, IASH); },
    'assento-junco'(F, it) { const { w, d, h } = it; F.box(0, 0, 0.03, w, 0.28, d - 0.06, ISTRAW, 'wicker'); F.box(0, 0.28, 0.03, w - 0.08, 0.03, d - 0.14, IRUG, 'wool'); F.box(0, 0, -d / 2 + 0.05, w, h, 0.09, dim(ISTRAW, 0.92), 'wicker'); F.box(0, h - 0.05, -d / 2 + 0.05, w + 0.02, 0.05, 0.11, IRUG, 'wool'); },
    biombo(F, it) { const { w, d, h } = it; for (let k = 0; k < 3; k++) F.box((k - 1) * w / 3, 0, (k - 1) * 0.015, w / 3 - 0.02, h, d * 0.5, k === 1 ? [150, 108, 60] : dim(IWOOD, 0.95), 'plankV'); F.box(0, h - 0.05, 0, w, 0.05, d * 0.8, dim(IGOLD, 0.85)); F.box(0, 0, 0, w, 0.06, d, IDARK, 'beam'); },
    'cratera-suporte'(F, it) { const { w, h } = it; const s = h * 0.45; for (let k = 0; k < 3; k++) { const a = k * TAU / 3; F.log(Math.cos(a) * w * 0.4, 0, Math.sin(a) * w * 0.4, Math.cos(a) * w * 0.24, s, Math.sin(a) * w * 0.24, 0.025, IDARK, 'bark'); } F.cyl(0, s - 0.03, 0, w * 0.3, 0.04, IDARK, 'plankH');
      F.cyl(0, s, 0, w * 0.18, 0.08, ICLAY, 'mud'); F.sph(0, s + h * 0.24, 0, w * 0.42, ICLAY, h * 0.2, 'mud'); F.cyl(0, h - 0.18, 0, w * 0.4, 0.12, dim(ICLAY, 0.9), 'mud'); F.cyl(0, h - 0.06, 0, w * 0.48, 0.06, dim(ICLAY, 0.8), 'mud'); },
    'aparador-tacas'(F, it) { const { w, d, h } = it; F.legs(w, d, h - 0.05, 0.035, IDARK); F.box(0, 0.35, 0, w - 0.06, 0.04, d - 0.04, IWOOD, 'plankH'); F.box(0, h - 0.05, 0, w, 0.05, d, IWOOD, 'plankH'); F.box(0, h * 0.62, -d / 2 + 0.03, w - 0.06, h * 0.36, 0.03, dim(IWOOD, 0.85), 'plankV'); },
    'parede-tacas'(F, it) { const { w, d, h } = it; for (const e of [-1, 0, 1]) F.box(e * (w / 2 - 0.03), 0, 0, 0.06, h, d, IDARK, 'plankV'); F.box(0, 0, -d / 2 + 0.02, w - 0.06, h, 0.03, dim(IWOOD, 0.8), 'plankV'); for (let y = 0.25; y < h; y += 0.3) F.box(0, y, 0, w - 0.06, 0.03, d - 0.04, IWOOD, 'plankH'); F.box(0, h - 0.04, 0, w, 0.04, d, IDARK, 'plankH'); },
    'jarros-pe'(F, it) { const { w, d, h } = it; F.box(0, 0.24, 0, w, 0.06, d, IWOOD, 'plankH'); F.legs(w, d, 0.24, 0.035, IDARK); const n = 3, r = Math.min(w / n, d) / 2 - 0.03; for (let k = 0; k < n; k++) { const a = -w / 2 + w * (k + 0.5) / n; F.cyl(a, 0.3, 0, r * 0.4, 0.04, dim(ICLAY, 0.8), 'mud'); F.sph(a, 0.3 + (h - 0.3) * 0.4, 0, r, ICLAY, (h - 0.3) * 0.4, 'mud'); F.cyl(a, 0.3 + (h - 0.3) * 0.74, 0, r * 0.4, (h - 0.3) * 0.26, dim(ICLAY, 0.9), 'mud'); } },
    harpa(F, it) { const { w, d, h } = it; F.box(0, 0, -d * 0.12, w * 0.6, 0.3, d * 0.62, IDARK, 'plankH'); F.log(0, 0.26, -d / 2 + 0.1, 0, h - 0.04, -d * 0.12, 0.05, IWOOD, 'bark'); F.log(0, 0.3, d / 2 - 0.1, 0, h - 0.04, -d * 0.12, 0.03, IDARK, 'bark'); for (let k = 0; k < 9; k++) { const t = (k + 0.7) / 9.6; F.log(0, 0.28, -d * 0.4 + d * 0.76 * t, 0, 0.28 + (h - 0.4) * (1 - t * 0.9), -d * 0.12 + d * 0.5 * t * 0.86, 0.004, [222, 210, 176]); } },
    'mesa-gabinete'(F, it) { const { w, d, h } = it; F.box(0, h - 0.06, 0, w, 0.06, d, IWOOD, 'plankH'); for (const e of [-1, 1]) { F.box(e * (w / 2 - 0.16), 0, 0, 0.16, h - 0.06, d - 0.16, IDARK, 'plankV'); F.box(e * (w / 2 - 0.16), 0, 0, 0.2, 0.08, d - 0.08, IDARK, 'beam'); } F.box(0, h - 0.2, -d / 2 + 0.08, w - 0.4, 0.14, 0.03, IWOOD, 'plankH'); },
    'mesa-mapa'(F, it) { const { w, d, h } = it; F.legs(w - 0.08, d - 0.08, h - 0.07, 0.05, IDARK); F.box(0, 0.18, 0, w - 0.2, 0.05, 0.06, IDARK, 'beam'); F.box(0, h - 0.07, 0, w, 0.07, d, IWOOD, 'plankH'); F.box(0, h - 0.2, 0, w - 0.12, 0.13, d - 0.12, IDARK, 'plankH'); },
    // (the archive's shelves: bays of pigeon-holes; what lies in them is the decoration's, by what the study really keeps)
    'estante-arquivo'(F, it) { const { w, d, h } = it; for (const e of [-1, -0.33, 0.33, 1]) F.box(e * (w / 2 - 0.02), 0, 0, 0.04, h, d, IDARK, 'plankV'); F.box(0, 0, -d / 2 + 0.015, w - 0.06, h, 0.03, dim(IWOOD, 0.8), 'plankV'); for (let y = 0.1; y < h - 0.1; y += 0.32) F.box(0, y, 0, w - 0.06, 0.03, d - 0.03, IWOOD, 'plankH'); F.box(0, h - 0.05, 0, w + 0.04, 0.05, d, IDARK, 'plankH'); },
    'arca-ferro'(F, it) { const { w, d, h } = it; F.box(0, 0, 0, w, h - 0.12, d, IDARK, 'plankH'); F.box(0, h - 0.12, 0, w + 0.02, 0.12, d + 0.02, IDARK, 'plankH'); for (const e of [-1, -0.34, 0.34, 1]) F.box(e * (w / 2 - 0.04), 0, 0, 0.06, h + 0.008, d + 0.03, IIRON, 'iron'); for (const y of [0.04, h * 0.45]) F.box(0, y, 0, w + 0.02, 0.05, d + 0.025, IIRON, 'iron'); F.box(0, h * 0.55, d / 2 + 0.01, 0.14, 0.16, 0.04, [168, 136, 70]); },
    'estante-tesouro'(F, it) { const { w, d, h } = it; for (const e of [-1, 1]) F.box(e * (w / 2 - 0.04), 0, 0, 0.08, h, d, IDARK, 'plankV'); F.box(0, 0, -d / 2 + 0.02, w - 0.1, h, 0.04, dim(IWOOD, 0.8), 'plankV'); for (const y of [0.12, 0.56, 1.0, 1.44]) if (y < h - 0.2) { F.box(0, y, 0, w - 0.1, 0.05, d - 0.03, IWOOD, 'plankH'); F.box(0, y, d / 2 - 0.02, w - 0.1, 0.06, 0.02, IIRON, 'iron'); } F.box(0, h - 0.05, 0, w, 0.05, d, IDARK, 'plankH'); },
    // (the bed shut in its boards: its box, its roof, the mattress and the pelts, open in front between two carved posts)
    'cama-fechada'(F, it) { const { w, d, h } = it; F.box(0, 0, -d / 2 + 0.03, w, h, 0.06, IWOOD, 'plankV'); for (const e of [-1, 1]) { F.box(e * (w / 2 - 0.03), 0, 0, 0.06, h, d, IWOOD, 'plankV'); F.box(e * (w / 2 - 0.06), 0, d / 2 - 0.05, 0.12, h + 0.12, 0.1, IDARK, 'beam'); } F.box(0, h - 0.06, 0, w, 0.06, d, IDARK, 'plankH'); F.box(0, 0, d / 2 - 0.05, w - 0.12, 0.42, 0.06, IDARK, 'plankH');
      F.box(0, 0.3, 0, w - 0.12, 0.08, d - 0.12, IWOOD, 'plankH'); F.box(0, 0.38, 0, w - 0.14, 0.12, d - 0.16, ILINEN, 'linen'); F.box(0, 0.5, d * 0.14, w - 0.16, 0.05, d * 0.6, [112, 88, 68], 'wool'); for (const e of [-1, 1]) F.box(e * w * 0.23, 0.5, -d / 2 + 0.28, w * 0.36, 0.09, 0.32, ILINEN, 'linen'); },
    armario(F, it) { const { w, d, h } = it; F.box(0, 0.08, 0, w, h - 0.08, d, IWOOD, 'plankV'); F.box(0, 0, 0, w - 0.06, 0.08, d - 0.06, IDARK, 'beam'); F.box(0, h - 0.06, 0, w + 0.06, 0.06, d + 0.03, IDARK, 'plankH'); for (const e of [-1, 1]) { F.box(e * w * 0.235, 0.16, d / 2 + 0.005, w * 0.44, h - 0.3, 0.02, dim(IWOOD, 0.88), 'plankV'); F.box(e * 0.05, h * 0.5, d / 2 + 0.02, 0.03, 0.1, 0.03, IIRON, 'iron'); } },
    // (the one step who receives sits on: its boards within a frame)
    'estrado-audiencia'(F, it) { const { w, d, h } = it; F.box(0, 0, 0, w, h - 0.03, d, IDARK, 'beam'); F.box(0, h - 0.03, 0, w - 0.06, 0.03, d - 0.06, IWOOD, 'plankH'); },
    oratorio(F, it) { const { w, d, h } = it; F.box(0, 0, 0, w, 0.75, d, IWOOD, 'plankV'); F.box(0, 0.75, 0, w + 0.04, 0.05, d + 0.02, IDARK, 'plankH'); for (const e of [-1, 1]) F.box(e * (w / 2 - 0.05), 0.8, 0.04, 0.08, h - 1.02, 0.08, IDARK, 'beam'); F.box(0, 0.8, -d / 2 + 0.03, w - 0.04, h - 1.0, 0.05, dim(IWOOD, 0.85), 'plankV'); F.box(0, h - 0.22, 0, w, 0.08, d, IDARK, 'plankH'); F.box(0, h - 0.14, 0, w * 0.5, 0.14, d * 0.6, IDARK, 'plankH'); },
    fonte(F, it) { const { w, h } = it; const r = w / 2 - 0.02; F.cyl(0, 0, 0, r, h - 0.1, ISTONE, 'stone'); F.cyl(0, h - 0.1, 0, r + 0.02, 0.06, dim(ISTONE, 1.08), 'stone'); F.cyl(0, h - 0.12, 0, r - 0.1, 0.02, IWATER);
      F.cyl(0, h - 0.1, 0, 0.09, 0.45, dim(ISTONE, 0.95), 'stone'); F.sph(0, h + 0.38, 0, 0.13, dim(ISTONE, 0.95), 0.07, 'stone'); },
  };
  B3.FURN = FURN; // (for the tests: the kinds the 3D knows how to draw)
  const FIRE_K = { lar: 1, 'fogo-chao': 0.9, fogao: 0.7, forno: 0.5, fogareiro: 0.45, braseiro: 0.6, 'forja-fogo': 1, 'forno-olaria': 0.6, fornalha: 0.5, 'fornalha-banho': 0.55, 'fogo-comprido': 1.2, 'lar-redondo': 1.3 };
  // the door's leaf, apart, in its own frame: from its hinge (the origin) across the opening along +X, its foot at 0 — planks
  // with their battens on the room's side, the iron straps
  // (its two hinges: straps of iron or of bronze where the people forges it and the house could pay it, of leather where hides came to it, a rope's turns where neither: b's own people and its book — G.Origem, D-1536. An
  // iron strap hung every door of the world, the Aztec's too)
  function ferragemOf(b) {
    const O = G.Origem, V = G.Village; if (!b || !O || !O.forged || !V || !V.facOfSet) return null; const f = V.facOfSet(b.set), rico = G.Atmos && G.Atmos.rich ? G.Atmos.rich(b) : 1; if (!f) return null;
    if (rico >= 1 && O.forged(f, 'ferro')) return [IIRON, 'iron', 0.62, 0.04]; if (rico >= 1 && O.forged(f, 'bronze')) return [[146, 108, 58], 'bronze', 0.5, 0.045]; return O.matOK(f, 'couro') ? [[98, 66, 42], 'leather', 0.22, 0.085] : [[158, 130, 88], 'rope', 0.14, 0.06];
  }
  // (what the metal of a people says of its homes, a small number, kept a day: nothing asked twice while a town is drawn)
  const FESIG = new Map(); let feDia = -1; G.worldHooks.push(() => { FESIG.clear(); feDia = -1; });
  function ferroSig(b) { const O = G.Origem, V = G.Village; if (!O || !O.forged || !V || !V.facOfSet) return 0; if (feDia !== G.S.day) { feDia = G.S.day; FESIG.clear(); } const f = V.facOfSet(b.set) || 0; let k = FESIG.get(f); if (k === undefined) FESIG.set(f, k = f ? (O.forged(f, 'ferro') ? 1 : 0) + (O.forged(f, 'bronze') ? 2 : 0) + (O.matOK(f, 'couro') ? 4 : 0) : 0); return k; }
  function leafParts(w, h, col, fer) {
    const lw = w - 0.03, lh = h - 0.02; const out = [[lw / 2 + 0.015, 0.01, 0, lw, lh, 0.05, col, 'plankV']];
    for (const y of [0.25, lh / 2, lh - 0.35]) out.push([lw / 2 + 0.015, y, 0.04, lw - 0.1, 0.1, 0.03, dim(col, 0.85), 'plankH']);
    const [fc, fp, fl, fh] = fer || [IIRON, 'iron', 0.62, 0.04]; for (const y of [0.3, lh - 0.3]) out.push([0.05 * lw + lw * fl / 2, y, -0.03, lw * fl, fh, 0.012, fc, fp]);
    return out;
  }
  function leafGeo(w, h, col, fer) {
    const g = R3.Geo(); for (const [x, y, z, sx, sy, sz, c, pat] of leafParts(w, h, col, fer)) { g.pat = PAT[pat] || 0; g.put(SH.box, R3.mat(x, y, z, 0, sx, sy, sz), c); }
    g.pat = 0; return g;
  }
  // (a grate — a cell's door: iron bars in a frame, in the same frame as a leaf)
  function gradeGeo(w, h) {
    const g = R3.Geo(); g.pat = PAT.iron; const lw = w - 0.03, lh = h - 0.02; const put = (x, y, sx, sy, sz) => g.put(SH.box, R3.mat(x, y, 0, 0, sx, sy, sz), IIRON);
    for (const x of [0.04, lw - 0.01]) put(x, 0.01, 0.05, lh, 0.05); for (const y of [0.04, lh * 0.5, lh - 0.05]) put(lw / 2 + 0.015, y, lw, 0.05, 0.04);
    const n = Math.max(3, Math.round(lw / 0.12)); for (let k = 1; k < n; k++) put(0.015 + lw * k / n, 0.01, 0.022, lh, 0.022);
    g.pat = 0; return g;
  }
  // (a grand stair's well — a flight of 1.2 m across and more: a palace's — open, no lid over it: its rail round it on the storey
  // it comes up to, but at its far end, where the flight comes up, and where a wall stands along it. The plan's rule, one for the
  // plan's grid — its void there —, the 3D and the body: Interiors.grandWell, L-562)
  const grandWell = s => !!(G.Interiors && G.Interiors.grandWell && G.Interiors.grandWell(s));
  // (the rail round a turning stair's well on the storey it comes up to: on the sides no wall stands along, but the mouth of the lane one comes out
  // of — and, where the stair goes on from here in the same well, the mouth of the next one's first lane)
  function voltaLados(plan, s, l) {
    const r = s.hole; const g = plan.grid, C = G.Interiors.CELL, lg = g && g.lv[l.lv]; const segue = plan.stairs.some(q => q !== s && q.volta && q.lv0 === l.lv && Math.abs(q.r[0] - s.r[0]) + Math.abs(q.r[1] - s.r[1]) < 0.05);
    const cega = (x, z) => { if (!lg) return false; const i = Math.floor(x / g.cs), j = Math.floor(z / g.cs); if (i < 0 || j < 0 || i >= g.n || j >= g.n) return true; const k = lg[j * g.n + i]; return k === C.WALL || k === C.OUT; };
    const [dx, dz] = s.dir, L1 = s.volta.l1, borda = dx ? (dx > 0 ? r[0] : r[2]) : dz > 0 ? r[1] : r[3]; const T = [];
    for (const [a, b2, o] of [[[r[0], r[1]], [r[2], r[1]], [0, -1]], [[r[2], r[1]], [r[2], r[3]], [1, 0]], [[r[2], r[3]], [r[0], r[3]], [0, 1]], [[r[0], r[3]], [r[0], r[1]], [-1, 0]]]) {
      if (o[0] * dx + o[1] * dz < -0.5) { if (!segue) T.push(dx ? [[borda, L1[1]], [borda, L1[3]], o] : [[L1[0], borda], [L1[2], borda], o]); }
      else if (!cega((a[0] + b2[0]) / 2 + o[0] * 0.15, (a[1] + b2[1]) / 2 + o[1] * 0.15)) T.push([a, b2, o]);
    }
    return T;
  }
  function voltaRail(K, plan, s, l) {
    const T = voltaLados(plan, s, l), y = l.y + FLOOR_UP, H = 0.95; K.as('beam', () => { for (const [a, b2, o] of T) { const A = [a[0] + o[0] * 0.04, a[1] + o[1] * 0.04], B = [b2[0] + o[0] * 0.04, b2[1] + o[1] * 0.04]; const len = Math.hypot(B[0] - A[0], B[1] - A[1]);
      K.log([A[0], y + H, A[1]], [B[0], y + H, B[1]], 0.03, IWOOD); K.log([A[0], y + 0.1, A[1]], [B[0], y + 0.1, B[1]], 0.022, IDARK);
      const n = Math.max(2, Math.round(len / (K.fine ? 0.2 : 0.6))); for (let q = 0; q <= n; q++) { const f = q / n, e = q === 0 || q === n; const p = [A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f]; K.log([p[0], y, p[1]], [p[0], y + H, p[1]], e ? 0.035 : 0.016, e ? IDARK : IWOOD); } } });
  }
  // a turning stair (Interiors' P.volta, D-1494): its two lanes as two open stairs of wood, the landing between them on its own posts and joists, the
  // newel where they turn and the rail between the lanes
  function voltaStair(K, plan, s) {
    const y = l => (plan.levels.find(q => q.lv === l) || { y: 0 }).y; const V = s.volta, y0 = y(s.lv0), y1 = y(s.lv1), ym = (y0 + y1) / 2; const WD = (G.Movel3D && G.Movel3D.WOOD[K.st]) || [IWOOD, IDARK];
    const lance = (r, dir, a, c) => inStair(K, { levels: [], grid: null }, { kind: 'escada', lv0: 100, lv1: 101, ys: [a, c], r, dir, hole: null });
    lance(V.l1, s.dir, y0, ym); lance(V.l2, V.dt, ym, y1);
    const p = V.pat, c = [(p[0] + p[2]) / 2, (p[1] + p[3]) / 2], sx = p[2] - p[0], sz = p[3] - p[1], de = sx > sz; // (the landing's boards lie across the way one comes, its joists under their ends)
    const put = (x, yb, z, w, h, d, col, ch) => K.g.put(bevelGeo(w, h, d, ch), R3.mat(K.x0 + x, K.y0 + yb, K.z0 + z, 0), K.c(col));
    K.as('plankH', () => { const n = Math.max(3, Math.round((de ? sz : sx) / 0.17)); for (let k = 0; k < n; k++) { const f = (k + 0.5) / n; put(de ? c[0] : p[0] + sx * f, ym - 0.045, de ? p[1] + sz * f : c[1], de ? sx : sx / n - 0.004, 0.045 + FLOOR_UP, de ? sz / n - 0.004 : sz, WD[0], 0.006); } });
    K.as('beam', () => {
      for (const f of [0.06, 0.94]) put(de ? p[0] + sx * f : c[0], ym - 0.16, de ? c[1] : p[1] + sz * f, de ? 0.07 : sx, 0.115, de ? sz : 0.07, WD[1], 0.006);
      for (const [x, z] of [[p[0], p[1]], [p[2], p[1]], [p[0], p[3]], [p[2], p[3]]]) put(x + Math.sign(c[0] - x) * 0.045, y0, z + Math.sign(c[1] - z) * 0.045, 0.075, ym - y0 - 0.05, 0.075, WD[1], 0.008);
      // (the newel at the turn, and the rail from it down the first lane and up the second)
      const A = V.via, nx = (A[1][0] + A[4][0]) / 2, nz = (A[1][1] + A[4][1]) / 2, ex = (A[0][0] + A[5][0]) / 2, ez = (A[0][1] + A[5][1]) / 2; const H = 0.86, t = 0.86; // (to near the lanes' ends)
      put(nx, y0, nz, 0.08, ym - y0 + H + 0.1, 0.08, WD[1], 0.01); const lx = nx + (ex - nx) * t, lz = nz + (ez - nz) * t;
      K.log([lx, y0 + (ym - y0) * (1 - t) + H, lz], [nx, ym + H, nz], 0.024, WD[0]); K.log([lx, y0, lz], [lx, y0 + (ym - y0) * (1 - t) + H + 0.02, lz], 0.03, WD[1]);
      const q = Math.min(t, (y1 - 0.25 - H - ym) / (y1 - ym)); if (q > 0.15) K.log([nx, ym + H + 0.02, nz], [nx + (ex - nx) * q, ym + (y1 - ym) * q + H, nz + (ez - nz) * q], 0.022, WD[0]);
    });
  }
  // (the sides of a well that ask for a rail on the storey l it comes up to: [[a, b, out], …] in the plan's metres, end to end where they meet. One
  // answer for the engine's own posts and for a noble room that builds its own there — Sala3D, K.guarda: D-1095g)
  B3.guardaDe = (plan, s, l) => (!s.hole || !grandWell(s) ? [] : s.volta ? voltaLados(plan, s, l) : wellLados(plan, s, l));
  function wellLados(plan, s, l) {
    const r = s.hole, dx = s.dir[0], dz = s.dir[1]; const g = plan.grid, C = G.Interiors.CELL; const lg = g && g.lv[l.lv];
    const blocked = (x, z) => { if (!lg) return false; const i = Math.floor(x / g.cs), j = Math.floor(z / g.cs); if (i < 0 || j < 0 || i >= g.n || j >= g.n) return true; const k = lg[j * g.n + i]; return k === C.WALL || k === C.SOLID || k === C.OUT; };
    // (its sides — N, E, S, W —, each [a, b, out]; the far end along the climb left open)
    const sides = [[[r[0], r[1]], [r[2], r[1]], [0, -1]], [[r[2], r[1]], [r[2], r[3]], [1, 0]], [[r[2], r[3]], [r[0], r[3]], [0, 1]], [[r[0], r[3]], [r[0], r[1]], [-1, 0]]];
    const far = dx > 0 ? 1 : dx < 0 ? 3 : dz > 0 ? 2 : 0;
    return sides.filter(([a, b2, o], k) => k !== far && !blocked((a[0] + b2[0]) / 2 + o[0] * 0.15, (a[1] + b2[1]) / 2 + o[1] * 0.15));
  }
  function wellRail(K, plan, s, l) {
    if (s.volta) { voltaRail(K, plan, s, l); return; }
    const y = l.y + FLOOR_UP, H = 0.95; K.as('beam', () => { for (const [a, b2, o] of wellLados(plan, s, l)) {
      const len = Math.hypot(b2[0] - a[0], b2[1] - a[1]); const A = [a[0] + o[0] * 0.04, a[1] + o[1] * 0.04], B = [b2[0] + o[0] * 0.04, b2[1] + o[1] * 0.04];
      K.log([A[0], y + H, A[1]], [B[0], y + H, B[1]], 0.035, IWOOD); if (K.fine) K.log([A[0], y + 0.1, A[1]], [B[0], y + 0.1, B[1]], 0.025, IDARK);
      const n = Math.max(1, Math.round(len / (K.fine ? 0.2 : 0.9)));
      for (let q = 0; q <= n; q++) { const f = q / n, end = q === 0 || q === n; const p = [A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f]; K.log([p[0], y, p[1]], [p[0], y + H, p[1]], end || !K.fine ? 0.04 : 0.018, end ? IDARK : IWOOD); } } });
  }
  // a lid over a stair's hole, apart, in its own frame: its hinge along X at the origin, the lid out along +Z, its top at 0 —
  // boards across, two battens under them
  function lidGeo(w, d) {
    const g = R3.Geo(); const put = (x, y, z, sx, sy, sz, c, pat) => { g.pat = PAT[pat] || 0; g.put(SH.box, R3.mat(x, y, z, 0, sx, sy, sz), c); };
    put(0, -0.05, d / 2, w, 0.05, d, [140, 108, 74], 'plankH'); for (const e of [-0.3, 0.3]) put(e * w, -0.09, d / 2, 0.08, 0.04, d - 0.1, IDARK, 'beam'); put(0, 0, d - 0.12, 0.12, 0.008, 0.05, IIRON, 'iron');
    g.pat = 0; return g;
  }
  // (a wall of a plan the form draws: on a form's body, out of its shell — the pylon's gate, the rows of a porch's or a
  // peristyle's columns —: the form stands there, the plan's walls are its way through; the inside does not draw it again)
  // (and a palace's by its risk: the walls out of its wings — the court's front, its screen of columns, the court of honour's
  // balustrade, the porch's columns: the form's —; the wings' own walls, outer, round the court and between the rooms, the plan's)
  function formWall(b, plan, w) {
    const sh = plan.shell; if (sh.kind !== 'rect') return false; const mx = (w.a[0] + w.b[0]) / 2, mz = (w.a[1] + w.b[1]) / 2;
    if (bodyForm(b)) return !inRect(sh.r, mx, mz);
    const RF = riskForm(b); if (!RF) return false;
    // (a temple's: its precinct's walls and gate, and every line of its columns — the porch's in the antae too —, the form's)
    if (templeOf(RF)) return w.kind === 'colunata' || !inRect(sh.r, mx, mz);
    return !!sh.court && (!inRect(sh.r, mx, mz) || inRect(sh.court, mx, mz));
  }
  B3.formWall = formWall; // (for the proofs)
  // the closed part of a ground open to the sky (D-131: the theater's skene) — the plan's rooms that are not open, under a roof of
  // the form — or null (a fair has none; a passage through the cávea's stone is no building of its own): { rooms, ids, lvs (each
  // storey's), at(lv, x, z) — the closed room there }. The 3D opens it as a closed building (B3.interior: its floors, pieces,
  // leaves, its ceiling at its storey's top — the plan's, the foot of what the form lays over it: the roof, or a solid under it,
  // whose own underside is the ceiling there, L-795 —; its walls are the form's, drawn outside), the rest of the ground the
  // outside's
  const closedMemo = new WeakMap();
  function closedPart(plan, b) {
    if (!plan || !plan.shell || plan.shell.kind !== 'aberta') return null;
    if (closedMemo.has(plan)) return closedMemo.get(plan);
    const F = b && formOf(b), side = F && formSide(b, plan);
    const roofs = F ? G.Forma.mass(F).filter(m => m.k === 'telhado').map(m => { const a = G.Forma.toLot(side, F.L, m.r[0], m.r[1]), q = G.Forma.toLot(side, F.L, m.r[2], m.r[3]); return [Math.min(a[0], q[0]), Math.min(a[1], q[1]), Math.max(a[0], q[0]), Math.max(a[1], q[1])]; }) : [];
    const rooms = plan.rooms.filter(r => !r.open && roofs.some(q => inRect(q, (r.r[0] + r.r[2]) / 2, (r.r[1] + r.r[3]) / 2))); let c = null;
    if (rooms.length) c = { rooms, ids: new Set(rooms.map(r => r.id)), lvs: new Set(rooms.map(r => r.lv)),
      at: (lv, x, z) => rooms.find(r => r.lv === lv && x > r.r[0] && x < r.r[2] && z > r.r[1] && z < r.r[3]) || null };
    closedMemo.set(plan, c); return c;
  }
  B3.closedPart = closedPart; // (for the proofs)
  // (the undersides a building's form draws at a height of the kit, in the lot's metres — as FORMK.bloco draws them: a block in
  // the air, where it does not stand on another, or out of what it is over (sob) —: one lying on a closed room's ceiling is
  // that ceiling, L-795)
  function soffitsAt(b, plan, K, y) {
    const F = formOf(b); if (!F) return []; const side = formSide(b, plan), lift = K.y0 - K.hi, out = [];
    for (const e of F.els) { if (e.k !== 'bloco' || !(e.y0 > 0.05) || Math.abs(e.y0 - lift - y) > 0.01) continue;
      for (const q of e.sob ? cutRect(e.r, e.sob) : standsOn(F, e) ? [] : [e.r]) { const a = G.Forma.toLot(side, F.L, q[0], q[1]), c = G.Forma.toLot(side, F.L, q[2], q[3]); out.push([Math.min(a[0], c[0]), Math.min(a[1], c[1]), Math.max(a[0], c[0]), Math.max(a[1], c[1])]); } }
    return out;
  }
  // (an inside whole at once — who asks for a drawing: the outside, the proofs —, and the same in steps — B3.interiorG: a floor, a wall, a
  // flight, a piece of furniture a step, never within a K.as nor with a shared matrix in the hand —, for a few milliseconds of it a frame:
  // a palace's shell in one went took a tenth of a second, D-1071)
  const deUma = g => { let q = g.next(); while (!q.done) q = g.next(); return q.value; };
  B3.interior = (plan, b, o) => deUma(B3.interiorG(plan, b, o));
  B3.interiorG = function* (plan, b, o) {
    o = o || {}; if (!plan || !plan.levels || !plan.levels.length || !plan.shell) return null;
    const levels = plan.levels.slice().sort((p, q) => p.y - q.y); const fine = o.fine !== undefined ? !!o.fine : undefined; const fill = o.fill || null;
    // (o.part: 'shell' — the floors, the walls, the stairs, the roof, the leaves —, or 'items' — the furniture —: made in two frames, and
    // the furniture made again alone when what it keeps changes, D-708; neither: both)
    const shellOn = o.part !== 'items', itemsOn = o.part !== 'shell';
    const out = { lv: {}, roof: null, leaf: [], hatch: [], guarda: [], item: {}, inst: [], light: [], cut: null, box: null, boca: null, tris: 0, look: null }; // (guarda: with o.guardas, the rail round each open well, apart from its storey: a noble room may have its own)
    // (what this building's pieces are made of: its people, its metals, its cloth, its wealth — Movel3D.look, read from the world)
    const MVL = itemsOn && G.Movel3D && G.Movel3D.look && G.MESH3D ? G.Movel3D.look(b) : null; out.look = MVL ? MVL.sig : null;
    const Ks = {}; let K0 = null;
    for (const l of levels) { const g = R3.Geo(); const K = kit(g, b, undefined, undefined, fine); g.ao = null; g.ao3 = aoIn(plan, K); Ks[l.lv] = K; out.lv[l.lv] = g; if (!K0) K0 = K; }
    out.at = [K0.x0, K0.y0, K0.z0]; // (the plan's origin in the world: the lot's corner, the plinth's top)
    const sh = plan.shell; const round = sh.kind === 'round';
    const Fm = formOf(b); // (the pieces of use its form draws — marked form, D-093 —: the outside's, not drawn again here)
    const RF0 = riskForm(b); const RT = RF0 && templeOf(RF0) ? { R: riskOf(RF0), side: formSide(b, B3.shellOf(b)), lv: (levels.find(q => q.kind !== 'porao') || levels[0]).lv } : null;
    // (what the outside draws, from the same shell: the steps outside it; a terrace's walls)
    const outSteps = new Set(outOfPlan(plan).steps);
    // (the storey under another: the one whose area its own lies over, highest first)
    const under = l => { let best = null; for (const q of levels) if (q.y < l.y - 0.01 && clipR(q.area, l.area) && (!best || q.y > best.y)) best = q; return best; };
    // (a ground open to the sky: only its closed part — D-131 —, the rest the outside's; its walls the form's, drawn outside)
    const CP = closedPart(plan, b); const mid = r => [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2];
    const inCP = (lv, r) => !CP || !!CP.at(lv, ...mid(r));
    for (const l of levels) {
      if (CP && !CP.lvs.has(l.lv)) continue;
      const K = Ks[l.lv]; const g = out.lv[l.lv];
      if (shellOn) {
        if (CP) closedFloor(K, plan, l, CP); else inFloor(K, plan, l, under(l)); yield;
        const sobre = levels.filter(q => under(q) === l);
        if (!CP) for (const w of plan.walls) if (w.lv === l.lv && l.kind !== 'terraco' && !formWall(b, plan, w)) { inWall(K, plan, w, l); wallUp(K, plan, w, l, sobre); yield; }
        if (!CP) quinas(K, plan, l);
        if (round && l.lv === levels[0].lv) inRing(K, plan, l);
        for (const s of plan.stairs) if ((s.kind === 'degraus' ? s.lv1 : s.lv0) === l.lv && !outSteps.has(s) && inCP(l.lv, s.r)) { inStair(K, plan, s); yield; }
        for (const s of plan.stairs) if (s.lv1 === l.lv && grandWell(s) && inCP(l.lv, s.r)) { if (o.guardas) { const gr = R3.Geo(), Kr = kit(gr, b, undefined, undefined, fine); gr.ao = null; gr.ao3 = g.ao3; wellRail(Kr, plan, s, l); if (!gr.empty) out.guarda.push({ id: s.id, lv: l.lv, g: gr }); } else wellRail(K, plan, s, l); yield; }
      }
      if (itemsOn) for (const it of plan.items) {
        if (it.lv !== l.lv || (it.form && Fm) || !inCP(it.lv, it.r) || (o.sem && o.sem(it)) || (it.noite && !it.de && fill && fill[it.id] === 0)) continue; const from = g.p.length / 3; const foot = l.y + (it.y || 0) + FLOOR_UP; const F = piece(K, it, foot);
        // (the ceiling a piece reaches up to from its foot — a hood, a flue: the storey's own, or the eaves; in a closed part of a
        // ground open to the sky, its storey's)
        // (and never past the floor of a room over it, in a storey as tall as the hall beside it: the kitchen's flue stood in the king's chamber — L-2573)
        let topo = CP ? l.y + l.h : Math.min(l.y + l.h, sh.eave); for (const q of levels) if (q.y > l.y + 1 && q.y - 0.12 < topo && plan.rooms.some(m => m.lv === q.lv && clipR(m.r, it.r))) topo = q.y - 0.12;
        const ceil = topo - foot;
        // (a piece with a model of its people — Movel3D, D-712 — is one of the inside's instances: its own frame, its parts' colours;
        // the rest the boxes of FURN, in the storey's geometry. item: [storey, first point, past the last, its first instance])
        let mv = MVL && G.Movel3D.pick(it.kind, MVL.civ, it.w, it.d, it.h, MVL.rico >= 2 ? 'rico' : '');
        // (a hearth whose hood would not stand under this room's ceiling — a low loft —: the boxes, which keep the hood under it)
        if (mv && mv.e.anc.some(a => a.k === 'chamine') && G.Movel3D.top(mv) > ceil + 0.005) mv = null;
        if (mv) { out.item[it.id] = [l.lv, from, from, out.inst.length]; modelled(out, K, it, l.lv, foot, mv, MVL, ceil, fill ? fill[it.id] : undefined); }
        else { const f = FURN[it.kind]; if (f) f(F, it, { ceil, fill: fill ? fill[it.id] : undefined, nua: !!(G.Dentro3D && G.Dentro3D.arrumada && G.Dentro3D.arrumada(b, it)), look: MVL }); else F.box(0, 0, 0, it.w, it.h, it.d, IWOOD, 'plankH'); // (nua: what is on it is laid by the decoration, with its cause — L-2340)
          out.item[it.id] = [l.lv, from, g.p.length / 3]; }
        if (it.fire) out.light.push([K.x0 + it.x, K.y0 + l.y + (it.y || 0) + Math.min(it.h, 0.6), K.z0 + it.z, FIRE_K[it.kind] || 0.5]);
        yield;
      }
      if (itemsOn && K.fine) hallTies(K, plan, l, o.sem);
      // (a temple's pieces inside its cella — the papyrus columns of the hypostyle hall, the hof's rows of posts —: solid in the
      // plan, marked the form's, and the form paints only the courts' — the god does not see in —: drawn here as the form draws
      // the court's, where the plan stands them)
      if (shellOn && RT && l.lv === RT.lv) { const X = formCtx(K, Fm, RT.side, true); for (const e of innerEls(RT.R)) { FORMK[e.k](K, e, X); yield; } }
    }
    if (!shellOn) out.roof = R3.Geo();
    else { const g = R3.Geo(); const K = kit(g, b, undefined, undefined, fine); g.ao = null;
      // (the closed part of a ground open to the sky: over each of its rooms the ceiling at its storey's top — the plan's, the
      // foot of what the form lays over it: D-131 —, turned down to the room; but where the form draws its own underside there
      // — the Acropolis's entablature, on the cella's walls and over the colonnade's walk —, that is the ceiling, and the inside
      // lays none on it: two faces in one plane, the wood and the marble, fought over every room of it, L-795)
      if (CP) K.as('beam', () => { for (const m of CP.rooms) { const l = levels.find(q => q.lv === m.lv); if (!l) continue; const y = l.y + l.h;
        for (const r of cutRect(m.r, soffitsAt(b, plan, K, y))) flatQ(K, r, y, dim(ICEIL, 0.95), -1); } });
      else { inRoof(K, plan); const Bc = G.Luz3D ? G.Luz3D.fumeiro(plan) : []; if (Bc.length) { const g2 = R3.Geo(), K2 = kit(g2, b, undefined, undefined, fine); g2.ao = null; for (const q of Bc) bocaPoco(K2, plan, q); out.boca = g2; } }
      yield;
      // (an annex's lean-to, its ceiling at its own height — the room on a terrace is the outside's, whole; a palace's porch, a
      // temple's peristyle and gallery, the form's entablature and skirt roofs over its columns)
      if (!riskForm(b)) K.as('tabuado', () => { for (const a of sh.annex || []) { const l = levels.find(q => q.lv === (a.lv || 0)) || levels[0]; flatQ(K, a.r, l.y + a.h, dim(ICEIL, 0.9), -1); } });
      out.roof = g; }
    // the leaves of the doors, shut where the plan has them, to turn as the world has them (of a ground open to the sky, its
    // closed part's: a door one of whose rooms is closed)
    const TLm = TL();
    if (shellOn) for (const d of plan.doors) {
      if (d.kind === 'vao' || (CP && !(d.rooms || []).some(id => CP.ids.has(id)))) continue; const w = plan.walls[d.wall]; const l = w && levels.find(q => q.lv === w.lv); if (!l) continue;
      const ax = w.b[0] - w.a[0], az = w.b[1] - w.a[1]; const L = Math.hypot(ax, az) || 1; const nx = -az / L, nz = ax / L;
      // (it swings into its first room: the house's for a street door, the hall's for the door into an annex)
      let sg = w.outer ? sideIn(plan, w, l) : 1;
      { const m = plan.rooms.find(q => q.id === d.rooms[0]); if (m) { const cx = (m.r[0] + m.r[2]) / 2 - (w.a[0] + w.b[0]) / 2, cz = (m.r[1] + m.r[3]) / 2 - (w.a[1] + w.b[1]) / 2; sg = cx * nx + cz * nz >= 0 ? 1 : -1; } }
      // (turning by +θ carries the free end along (uz, −ux): toward the room, or the other way — leafPose; the foot at the sill)
      const hole = plan.holes.find(h => h.door === d.id); const ps = leafPose(w, Object.assign({}, d, { sill: hole ? hole.sill || 0 : d.sill || 0 }), l, sg);
      out.leaf.push({ id: d.id, lv: w.lv, at: [b.x * TLm + ps.hx, K0.y0 + ps.y, b.y * TLm + ps.hz], yaw: ps.yaw, swing: ps.swing, abre: abreFolha(plan, b, d, w, ps), w: d.w, h: d.h, g: d.kind === 'grade' ? gradeGeo(d.w, d.h) : leafModel(d.w, d.h, K0, MVL, fine === false ? 1 : 0) || leafGeo(d.w, d.h, pinta(K0, (K0.P && K0.P.door) || '#5a3b25'), ferragemOf(K0.b)) });
      yield;
    }
    // the lids over the holes the stairs come up through, shut — hinged along the hole's edge at the stair's top (a grand
    // stair's well open: its rail round it, wellRail)
    if (shellOn) for (const s of plan.stairs) {
      const l = s.hole && !grandWell(s) && inCP(s.lv0, s.r) && levels.find(q => q.lv === s.lv1); if (!l) continue; const r = s.hole, dx = s.dir[0], dz = s.dir[1];
      const w = dx ? r[3] - r[1] : r[2] - r[0], d = dx ? r[2] - r[0] : r[3] - r[1];
      // (the hinge: the middle of the far edge along the climb; the lid lies back from it, against the climb)
      const hx = dx ? (dx > 0 ? r[2] : r[0]) : (r[0] + r[2]) / 2, hz = dz ? (dz > 0 ? r[3] : r[1]) : (r[1] + r[3]) / 2;
      out.hatch.push({ id: s.id, lv: s.lv1, at: [b.x * TL() + hx, K0.y0 + l.y + FLOOR_UP, b.y * TL() + hz], yaw: Math.atan2(-dx, -dz), w, d, g: lidGeo(w, d) });
    }
    // (the room inside the outer walls, where the outside's own faces give way to these; and all of it)
    const ylo = levels[0].y - 0.3; let yhi = sh.eave + Math.max(0.3, ((sh.roof && sh.roof.h) || 0) + 0.3);
    for (const l of levels) yhi = Math.max(yhi, l.y + l.h + 0.3);
    const X0 = b.x * TLm, Z0 = b.y * TLm, Y0 = K0.y0;
    if (round) { const ri = sh.r - sh.t; out.cut = { round: 1, at: [X0 + sh.cx, Z0 + sh.cz], r: ri - 0.02, y: [Y0 + ylo, Y0 + sh.eave + 0.05] }; out.box = [X0 + sh.cx - sh.r, Y0 + ylo, Z0 + sh.cz - sh.r, X0 + sh.cx + sh.r, Y0 + yhi, Z0 + sh.cz + sh.r]; }
    else { const I = [sh.r[0] + sh.t, sh.r[1] + sh.t, sh.r[2] - sh.t, sh.r[3] - sh.t]; out.cut = { at: [X0 + I[0] + 0.02, Y0 + ylo, Z0 + I[1] + 0.02, X0 + I[2] - 0.02, Y0 + sh.eave + 0.05, Z0 + I[3] - 0.02] }; out.box = [X0 + sh.r[0], Y0 + ylo, Z0 + sh.r[1], X0 + sh.r[2], Y0 + yhi, Z0 + sh.r[3]]; }
    for (const k in out.lv) out.tris += out.lv[k].p.length / 9; out.tris += out.roof.p.length / 9 + (out.boca ? out.boca.p.length / 9 : 0); for (const f of out.leaf.concat(out.hatch, out.guarda)) out.tris += f.g.p.length / 9;
    for (const q of out.inst) out.tris += q.tris;
    return out;
  };
  // ------------------------------ the furniture modelled (Movel3D, D-710 to D-714) ------------------------------
  // a piece of the plan drawn by its model: one instance of the model — its frame in the world (where the plan stands it, turned
  // as it is, the model turned a quarter where it lies the other way, stretched to its rectangle) and each part's colour and
  // pattern, by what the building's people has (Movel3D.paint) and the house's soot (K.c). And what goes with it: the flue of a
  // hearth's hood up to the ceiling there (ceil: the room's height over the piece's foot), the amphorae in the rack's places as
  // the store fills them (told nothing, as a piece is told: a full rack). Pure: the plan and the world in, the records out
  const HALF = Math.PI / 2;
  function modelled(out, K, it, lv, foot, mv, look, ceil, fill) {
    const MV = G.Movel3D; const c = Math.cos(it.ry || 0), s = Math.sin(it.ry || 0);
    const at = (a, n) => [K.x0 + it.x + a * c + n * s, K.z0 + it.z - a * s + n * c];
    const rec = (p, a, n, y, ry, sx, sy, sz, k) => {
      const q = at(a, n); const m = R3.mat(q[0], K.y0 + foot + y, q[1], (it.ry || 0) + ry + (p.rot ? HALF : 0), sx, sy, sz);
      const parts = []; for (const pt of MV.parts(p.name)) { const pp = MV.paint(pt, look, k); if (pp) parts.push([pt, K.c(pp.c), PAT[pp.p] || 0]); }
      out.inst.push({ id: it.id, lv, name: p.name, lod1: p.lod1, m: Array.from(m.elements), parts, tris: MV.tris(p.name) });
    };
    rec(mv, 0, 0, 0, 0, mv.sx, mv.sy, mv.sz, it.k | 0);
    const anc = MV.anchorsOf(mv), slots = anc.filter(q => q.k === 'nicho'); // (once: asked again, the anchors are other objects, and none is found among them — the rack always full, L-2340)
    for (const a of anc) {
      if (a.k === 'chamine') {
        // (the flue: from the hood's top to the ceiling, against the wall behind)
        const fl = MV.pick('chamine', look.civ, a.w, a.d, 1); const hh = ceil - a.y; if (fl && hh > 0.05) rec(fl, a.x, a.z, a.y, 0, fl.sx, hh / fl.e.h, fl.sz, (it.k | 0) + 1);
      } else if (a.k === 'nicho' && it.kind === 'anforeira') {
        const am = MV.pick('anfora', look.civ, 0.3, 0.3, 1.0); if (!am) continue;
        const i = slots.indexOf(a), n = Number.isFinite(fill) ? Math.round(G.clamp(fill, 0, 1) * slots.length) : slots.length; if (i >= n) continue;
        rec(am, a.x, a.z, a.y - 0.04, TAU * G.hash((it.k | 0) * 17 + i), 1, 1, 1, (it.k | 0) * 5 + i);
      }
    }
  }
  // (the door's leaf by its people's model — the plank door, the panelled one painted, the Norse one strapped with iron, the Aztec's mat
  // on its frame —, stretched to its opening, in its own frame as leafGeo makes it: from the hinge across +X, its foot at 0; its wood
  // the people's door's colour. Null where there is no model)
  function leafModel(w, h, K, look, lod) {
    const MV = G.Movel3D; if (!MV || !look || !G.Mesh3D) return null; const p = MV.pick('folha', look.civ, 1, 0.14, 2); if (!p) return null;
    const name = lod ? p.lod1 : p.name; const g = R3.Geo(); const door = pinta(K, (K.P && K.P.door) || '#5a3b25');
    const sx = (w - 0.03) / 0.97, sy = (h - 0.02) / 1.98; const m = R3.mat(w / 2, 0.01 - 0.01 * sy, 0, 0, sx, sy, 1).clone(), fe = ferragemOf(K.b);
    for (const pt of MV.parts(p.name)) { const geo = G.Mesh3D.part(name, pt); const pp = MV.paint(pt, look, 7); if (!geo || !pp) continue;
      const col = pt === 'madeira' ? rgbOf(door) : pt === 'madeira2' ? dim(door, 0.78) : fe && (pt === 'ferro' || pt === 'bronze') ? fe[0] : pp.c; g.pat = PAT[fe && (pt === 'ferro' || pt === 'bronze') ? fe[1] : pp.p] || 0; g.put(geo, m, K.c(col)); }
    // (its two hinges, on both its faces, of what the house has — the street's leaf has them, and near to, the modelled one had none, or iron nobody forged: D-1536c)
    if (fe) for (const [x, y, , a, b, , c, pat] of leafParts(w, h, door, fe).slice(-2)) for (const z of [-1, 1]) { g.pat = PAT[pat] || 0; g.put(SH.box, R3.mat(x, y, z * 0.045, 0, a, b, 0.034), K.c(c)); }
    g.pat = 0; return g.empty ? null : g;
  }
  B3.leafModel = leafModel; // (for the proofs)
  // (a piece of a yard drawn from the street: its model's middle level put into the town's own geometry, part by part — a yard has
  // a few pieces, and what is out of doors goes into its chunk, BIBLIA §6 —; false where it has no model, or none whose hood fits)
  function yardModel(K, q, foot, look) {
    const MV = G.Movel3D; if (!look || !G.Mesh3D) return false; const p = MV.pick(q.kind, look.civ, q.w, q.d, q.h, look.rico >= 2 ? 'rico' : '');
    if (!p || p.e.anc.some(a => a.k === 'chamine')) return false;
    const m = R3.mat(K.x0 + q.x, K.y0 + foot, K.z0 + q.z, (q.ry || 0) + (p.rot ? HALF : 0), p.sx, p.sy, p.sz).clone();
    for (const pt of MV.parts(p.name)) { const geo = G.Mesh3D.part(p.lod1, pt), pp = MV.paint(pt, look, q.k | 0); if (!geo || !pp) continue; K.as(pp.p, () => K.g.put(geo, m, K.c(pp.c))); }
    return true;
  }
  // (the points of a modelled piece in the world, for the proofs: the model's own, through its instance's frame — lod 1, the middle
  // level)
  B3.instPts = function (q, lod) {
    const geo = G.Mesh3D && G.Mesh3D.geo(lod ? q.lod1 : q.name); if (!geo) return [];
    const P = geo.attributes.position.array, e = q.m, out = new Float32Array(P.length);
    for (let k = 0; k < P.length; k += 3) { const x = P[k], y = P[k + 1], z = P[k + 2]; out[k] = e[0] * x + e[4] * y + e[8] * z + e[12]; out[k + 1] = e[1] * x + e[5] * y + e[9] * z + e[13]; out[k + 2] = e[2] * x + e[6] * y + e[10] * z + e[14]; }
    return out;
  };
  // ------------------------------ the outside from the shell ------------------------------
  // A building with a plan is drawn outside from its shell — Interiors.shellOf from afar, the plan's own once it is made:
  // the same shell, so a building does not change as one comes to it. The four sides of the shell from its foot to its
  // eaves, each storey's band in its own stuff (the half-timber of an upper storey over a ground floor of adobe), cut round
  // the doors, windows and arches of its walls: the reveals into the wall — in to the pane in its middle, through it for a
  // door or an arch —, the pane, a door's leaf shut on the room's side where the inside hangs it, the dark of an arch; the
  // people's dressing (the socle, the storeys' bands, the cornice, the timbers of the half-timber, the frames, sills and
  // shutters, the door's frame and its step); the stones it stands on, or the posts of a raised floor; an annex's sides
  // and its lean-to; the court's sides; the roof of the shell's kind, pitch and ridge (the people's own, roofOf), open over
  // the court; a terrace's parapet and the room on it; the steps from the ground to a raised door. Nothing of it stands
  // inside the walls — there the inside is (Build3D.interior), when it is drawn —, so the two meet at the walls and never
  // fight: only a door's own opening and the court are the inside's then (Build3D.cuts: the outside's copy put aside)
  const ROOFK = { 'duas-aguas': 'gable', 'quatro-aguas': 'hip', plano: 'flat', turfa: 'turf', palha: 'thatch', 'palha-conica': 'thatch' };
  const OUTPAT = { tabua: 'plankV', taipa: 'mud', adobe: 'mud', 'adobe-caiado': 'whitewash', 'adobe-estuque': 'stucco', reboco: 'plaster', 'pau-a-pique': 'mud', pedra: 'stone', enxaimel: 'plaster' };
  const SIDEO = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] };
  const NCLS = { temple: 2, palacio: 3, paco: 3, quartel: 2, taverna: 2, administracao: 2, coletoria: 1, biblioteca: 2, insula: 2, sobrado: 2 };
  const FLUE = { fogao: 1, 'forja-fogo': 1, forno: 1, fornalha: 1, 'forno-olaria': 1 }; // (the fires with a flue: a chimney over them)
  const inRect = (r, x, z, m) => x > r[0] + (m || 0) && x < r[2] - (m || 0) && z > r[1] + (m || 0) && z < r[3] - (m || 0);
  // (the shell as the outside reads it — the same from the plan and from Interiors.shellOf: the walls the shell raises, their
  // openings, the steps outside it, its fires; walls and doors by their ids)
  const outMemo = new WeakMap();
  const outsideShell = (sh, s) => { const cx = (s.r[0] + s.r[2]) / 2, cz = (s.r[1] + s.r[3]) / 2; return sh.kind === 'round' ? Math.hypot(cx - sh.cx, cz - sh.cz) > sh.r : !inRect(sh.r, cx, cz); };
  function outOfPlan(p) {
    let S = outMemo.get(p); if (S) return S;
    const kindOf = new Map(p.levels.map(l => [l.lv, l.kind])); const marked = p.walls.some(w => w.shell);
    const walls = p.walls.filter(w => kindOf.get(w.lv) !== 'porao' && (marked ? w.shell : w.outer || kindOf.get(w.lv) === 'terraco'));
    const ids = new Set(walls.map(w => w.id)); const sh = p.shell;
    S = { shell: sh, levels: p.levels, walls, holes: p.holes.filter(h => ids.has(h.wall)), doors: p.doors, rooms: p.rooms, entrance: p.entrance,
      steps: p.stairs.filter(s => s.kind === 'degraus' && outsideShell(sh, s)), items: [], yard: p.yard || null, p };
    S.byId = new Map(p.walls.map(w => [w.id, w])); outMemo.set(p, S); return S;
  }
  function outOfShell(s, p) {
    let S = outMemo.get(s); if (S && S.p === p) return S;
    const kindOf = new Map(s.levels.map(l => [l.lv, l.kind])); const walls = (s.walls || []).filter(w => kindOf.get(w.lv) !== 'porao'); const ids = new Set(walls.map(w => w.id));
    // (the steps outside it: the shell's own; a door's hinge and the room it swings into, the plan's once made)
    const P0 = p && p.ok ? outOfPlan(p) : null;
    S = { shell: s.shell, levels: s.levels, walls, holes: (s.holes || []).filter(h => ids.has(h.wall)), doors: P0 ? P0.doors : null, rooms: P0 ? P0.rooms : null, entrance: s.entrance,
      steps: (s.steps || (P0 ? P0.steps : [])).filter(q => q.kind === 'degraus' && outsideShell(s.shell, q)), items: [], yard: s.yard || null, p };
    S.byId = new Map((s.walls || []).map(w => [w.id, w])); outMemo.set(s, S); return S;
  }
  // the shell a building is drawn from outside — Interiors.shellOf (cheap, from afar), else its plan once made (Space's, or
  // Interiors' cache: nothing is made here) — or null: the old drawing (a building going up, a ruin, a type without plans)
  // (kept by building while its record is the same and its plan as it was: a chunk drawn again does not ask again)
  let shellMemo = new Map(); G.worldHooks.push(() => { shellMemo = new Map(); });
  B3.shellOf = function (b) {
    // (a house being extended over its family — L-371 —: the shell of its record, the old house's, until the work is done)
    const In = G.Interiors; if (!In || !In.has || !b || (!b.built && !b.upgradeFrom) || b.type === 'ruin' || !In.has(b)) return null;
    const p = G.Space.planMade ? G.Space.planMade(b) : In.ready && In.ready(b) ? In.plan(b) : null;
    const k = (In.keyOf ? In.keyOf(b) : b.type + ':' + (b.ip ? b.ip.r + ':' + b.ip.f + ':' + b.ip.s + ':' + (b.ip.fx || []).length : '')); const m = shellMemo.get(b.id);
    if (m && m.k === k && m.p === p) return m.S;
    const s = In.shellOf ? In.shellOf(b) : p && p.ok && In.shellOfPlan ? In.shellOfPlan(p) : null;
    const S = s && s.shell && s.levels && s.levels.length ? outOfShell(s, p) : p && p.ok && p.shell && p.levels && p.levels.length ? outOfPlan(p) : null;
    shellMemo.set(b.id, { k, p, S }); if (shellMemo.size > 4000) shellMemo.delete(shellMemo.keys().next().value);
    return S;
  };
  // (what makes a building's outside change: its shell's record — a number for the chunk's signature)
  B3.shellSig = function (b) {
    const In = G.Interiors; if (!In || !In.has || !b.built || b.type === 'ruin' || !In.has(b)) return 0;
    if (!In.shellOf && !(G.Space.planMade ? G.Space.planMade(b) : In.ready && In.ready(b))) return 0;
    const k = In.keyOf ? In.keyOf(b) : (b.ip ? b.ip.r + ':' + b.ip.f + ':' + b.ip.s + ':' + (b.ip.fx || []).length : ''); let h = 7;
    for (let i = 0; i < k.length; i++) h = (Math.imul(h, 31) + k.charCodeAt(i)) | 0;
    // (an open shell shows its plan's pieces: drawn again once they are there)
    const S = B3.shellOf(b); if (S && S.shell.kind === 'aberta' && S.p) h = (Math.imul(h, 31) + 1) | 0;
    // (and its yard's pieces drawn by their packs: the number of the packs in, so the chunk is drawn again when one comes — D-1027)
    if (S && S.yard && G.Movel3D && G.Movel3D.yardSig) h = (Math.imul(h, 31) + G.Movel3D.yardSig(S.yard)) | 0;
    return h || 1;
  };
  // (a side of a rectangle: its line, the way out of it, its run — u from its west or north end — and a point on it: u along,
  // y up, n out of its line)
  function rside(r, sd) {
    const ax = sd === 'N' || sd === 'S', o = SIDEO[sd]; const line = sd === 'N' ? r[1] : sd === 'S' ? r[3] : sd === 'W' ? r[0] : r[2];
    return { sd, ax, o, line, u0: ax ? r[0] : r[1], u1: ax ? r[2] : r[3], out: [o[0], 0, o[1]], P: (u, y, n) => (ax ? [u, y, line + o[1] * n] : [line + o[0] * n, y, u]) };
  }
  // (the side of a wall of the shell that is out — its outer face's line —, for a wall not on the shell's rectangle: the
  // straight piece of a round hut)
  function wside(w, out) {
    const ax = Math.abs(w.b[1] - w.a[1]) < 1e-3; const o = ax ? [0, out] : [out, 0]; const line = (ax ? w.a[1] : w.a[0]) + out * w.t / 2;
    const u0 = ax ? Math.min(w.a[0], w.b[0]) : Math.min(w.a[1], w.b[1]), u1 = ax ? Math.max(w.a[0], w.b[0]) : Math.max(w.a[1], w.b[1]);
    return { sd: ax ? (out > 0 ? 'S' : 'N') : (out > 0 ? 'E' : 'W'), ax, o, line, u0: u0 - w.t / 2, u1: u1 + w.t / 2, out: [o[0], 0, o[1]], P: (u, y, n) => (ax ? [u, y, line + o[1] * n] : [line + o[0] * n, y, u]) };
  }
  // (a wall of the shell on a side: along it, its outer face on the side's line, over part of its run)
  function wallOn(w, F) {
    const along = F.ax ? Math.abs(w.b[1] - w.a[1]) < 1e-3 : Math.abs(w.b[0] - w.a[0]) < 1e-3; if (!along) return false;
    const face = (F.ax ? w.a[1] : w.a[0]) + (F.ax ? F.o[1] : F.o[0]) * w.t / 2; if (Math.abs(face - F.line) > 0.03) return false;
    const a = F.ax ? Math.min(w.a[0], w.b[0]) : Math.min(w.a[1], w.b[1]), b = F.ax ? Math.max(w.a[0], w.b[0]) : Math.max(w.a[1], w.b[1]);
    return b > F.u0 + 0.05 && a < F.u1 - 0.05;
  }
  // (a round hut's straight piece — the wall its door is in — and its side, out from the ring's middle)
  function roundPiece(S) {
    const sh = S.shell, seg = S.walls.find(w => w.kind === 'anel' || (w.outer && w.kind === 'parede')); if (!seg) return null;
    const mx = (seg.a[0] + seg.b[0]) / 2, mz = (seg.a[1] + seg.b[1]) / 2; const ax = Math.abs(seg.b[1] - seg.a[1]) < 1e-3;
    return { seg, mx, mz, F: wside(seg, ax ? Math.sign(mz - sh.cz) || 1 : Math.sign(mx - sh.cx) || 1) };
  }
  // (the faces whose openings the outside draws and dresses — sideFace —: the shell's sides, a lean-to's (a form's porch is the
  // form's), a round hut's straight piece)
  function dressedSides(b, S) {
    const sh = S.shell, four = r => ['N', 'E', 'S', 'W'].map(sd => rside(r, sd));
    if (sh.kind === 'round') { const RP = roundPiece(S); return RP ? [RP.F] : []; }
    if (sh.kind !== 'rect') return [];
    return four(sh.r).concat(bodyForm(b) || riskForm(b) ? [] : (sh.annex || []).flatMap(a => four(a.r)));
  }
  // (what a wall of the shell is made of outside: the people's own colour for the shell's stuff, another stuff's own colour —
  // the half-timber over the adobe —, the north's weathered planks)
  function outStuff(K, S, w) {
    const m = (w && w.mat) || S.shell.mat; const P = K.P; const main = m === S.shell.mat;
    // (a shack's walls are, from the street, the same canes and mud, bundles of reeds, field stones or logs that they are from its room — one stuff, one hand: G.Casca3D, D-1534)
    if (main && K.b.type === 'barraco' && cascaOf(K)) { const C0 = cascaOf(K), l = S.levels.find(q => q.lv === (w ? w.lv : 0)) || S.levels[0], pv = G.Casca3D.PAREDE[K.st] ? K.st : 'classico';
      return { pat: G.Casca3D.parede(pv, { y0: K.y0 + l.y + FLOOR_UP, h: (w && w.h) || 2.1, trato: 0, gasto: C0.gasto, mao: C0.mao }), col: G.Casca3D.cor(pv, 0), mat: m, frame: false }; }
    let col = main ? (K.b.v === 2 ? P.wr : P.wl) || '#efe2c4' : inMat(m)[1];
    // (the lime of a home whose street nobody cares for: eaten from the foot up, whole where it is limed again — G.Atmos.wear, in the save —, over its earth or over the brick the work took: D-1535)
    if (main && LAR[K.b.type] && CAIADA[m] && K.b.built && !bodyForm(K.b)) { const C0 = cascaOf(K), l = S.levels.find(q => q.lv === (w ? w.lv : 0)) || S.levels[0]; if (C0 && C0.gasto >= 2 && C0.trato < 3 && l.lv === Math.min(...S.levels.filter(q => q.kind !== 'porao').map(q => q.lv))) return { pat: G.Casca3D.fora({ y0: K.y0 + l.y, gasto: C0.gasto, mao: C0.mao, tijolo: tijoloOf(K.b) === 'tijolo' }), col: rgbOf(col), mat: m, frame: false }; }
    if (m === 'tabua' && K.st === 'nordico') col = nordWood(K).wall;
    if (m === 'enxaimel') col = mixc(col, [244, 236, 214], 0.25);
    return { pat: OUTPAT[m] || 'plaster', col: rgbOf(col), mat: m, frame: m === 'enxaimel' };
  }
  // (the homes; the walls that are limed; and the brick the work of a building took in the place of its stone — b.brick, D-075, kept from its foundation —, where who lives there could pay to show it: the corners, over the door, the foot of the wall)
  const LAR = { hut: 1, house: 1, sobrado: 1, insula: 1, quarteirao: 1 }, CAIADA = { 'adobe-caiado': 1, 'adobe-estuque': 1, reboco: 1 }, TIJ = { tijolo: [168, 106, 82], adobe: [175, 154, 124] /* (over the red of the bricks' own picture, the mud of its wall dried in the sun: of its own colour it came out fired — L-2946m) */ }, OUTFR = { enxaimel: 1 };
  const tijoloOf = b => (b && b.built && b.brick && b.brick.n > 0 ? b.brick.k : '');
  const tijoloVisto = K => { const k = tijoloOf(K.b), C0 = k && LAR[K.b.type] ? cascaOf(K) : null; return C0 && C0.trato >= 2 ? TIJ[k] || TIJ.tijolo : null; }; // (its colour, or null: the foot of the wall — dressSide — is of it too)
  function tijolos(K, ctx, F, ws, ops, cuts, ya, yb) {
    const col = K.fine ? tijoloVisto(K) : null; if (!col) return; const lo = Math.max(ya, 0) + 0.42, st = { pat: 'brick', col };
    for (const w of ws) if (OUTFR[w.mat]) { const l = ctx.byLv.get(w.lv); yb = Math.min(yb, w.lv === ctx.l0.lv ? ya : l.y - (l.slab || 0) - 0.06); } // (as high as the masonry goes: a storey of timber and clay over it has none — L-2944)
    if (yb < lo + 0.5) return;
    const L = []; if (F.u1 - F.u0 >= 1.2) for (const e of [0, 1]) for (let y = lo, j = 0; y < yb - 0.05; y += 0.24, j++) { const w = (j + e) % 2 ? 0.2 : 0.36; L.push(e ? [F.u1 - w, y, F.u1, Math.min(yb, y + 0.24)] : [F.u0, y, F.u0 + w, Math.min(yb, y + 0.24)]); } // (the corners: long and short, turn and turn)
    faceRects(K, F, L.flatMap(r => cutRect(r, cuts)), st, 0.018);
    // (over the door, a flat arch: bricks on edge, leaning out from the middle one)
    for (const q of ops) { if (tijoloOf(K.b) !== 'tijolo' || q.h.kind === 'janela' || q.y0 > lo || q.y1 + 0.3 > yb) continue; const n = 9, a = (q.u1 - q.u0) / 2 + 0.1; K.as('brick', () => { for (let i = 0; i < n; i++) { const f = i / n * 2 - 1, h = (i + 1) / n * 2 - 1, g2 = 0.012, s = 1.28; K.quad(F.P(q.uc + f * a + g2, q.y1 + 0.02, 0.03), F.P(q.uc + h * a - g2, q.y1 + 0.02, 0.03), F.P(q.uc + h * a * s - g2, q.y1 + 0.26, 0.03), F.P(q.uc + f * a * s + g2, q.y1 + 0.26, 0.03), dim(col, 0.82 + 0.3 * K.hv(610 + i)), F.out); } }); }
  }
  // (the paint of a home's posts, frames, shutters and leaf: fresh where its street is kept, gone back to its grey wood where nobody cares for it, and thinner from the start where the family has little — G.Atmos.wear and .rich: D-1539)
  const PAU = [152, 138, 118], TINTA = [0, 0.14, 0.34, 0.56];
  function pinta(K, col, sob) { const C0 = K.b && LAR[K.b.type] ? cascaOf(K) : null; if (!C0) return col; const c = terra(rgbOf(col), K.st, hv0(K.b, 861)); return mixc(sob || C0.trato > 1 ? c : mixc(c, CRUA, 0.72), sob || PAU, TINTA[C0.gasto] + (C0.trato === 1 ? 0.14 : 0)); } // (sob: what shows under the paint where it goes — a wood's grey, a wall's lime; of the poorest the wood is left bare, and only a wall has its brush of earth)
  // (what a home could pay for at its openings — G.Atmos.rich, D-1539c —: 1 a board and a beam of wood, 2 stone cut for the sill and the lintel, 3 the little gable and the second band; what is no home, as ever)
  const portal = K => { const C0 = K.b && LAR[K.b.type] ? cascaOf(K) : null; return C0 ? C0.trato : 3; };
  // (what bars a window: iron where the people forged it and the house could pay it, rods of wood where not. A Roman street had its grille of iron in 33 houses out of 35, and nobody had ever forged any: D-1536b)
  const grade = K => { const O = G.Origem, V = G.Village, f = O && O.forged && V && V.facOfSet ? V.facOfSet(K.b.set) : null; return f && O.forged(f, 'ferro') && portal(K) > 1 ? { pat: 'iron', col: '#2e2c2a', k: 1 } : { pat: 'beam', col: [104, 82, 58], k: 1.5 }; };
  // (what nobody mends, on the worst of the streets and there in some houses only, by their id: a shutter gone, a board gone from a wall of planks, a prop against a side)
  const largada = (K, k) => { const C0 = LAR[K.b.type] && K.b.built ? cascaOf(K) : null; return !!C0 && C0.gasto >= 3 && C0.trato < 3 && K.hv(k) < 0.4; };
  // (the prop: a raking pole flat along a side without a street door, from its block on the ground to a pad of plank on the wall — the lot leaves a hand
  // beside a wall, no more —, where the wall has no opening)
  function escora(K, F, ops, ya, yb) {
    if (!K.fine || !largada(K, 720) || 'NESW'[Math.floor(K.hv(721) * 4) % 4] !== F.sd || ops.some(q => q.h.kind !== 'janela')) return;
    const lote = F.ax ? (F.o[1] > 0 ? K.d - F.line : F.line) : F.o[0] > 0 ? K.w - F.line : F.line, s = K.hv(722) < 0.5 ? -1 : 1, livre = (a, z) => !ops.some(q => q.u0 < z + 0.12 && q.u1 > a - 0.12); if (lote < 0.115) return;
    let u = null; for (const f of [0.3, 0.7, 0.5, 0.2, 0.8]) { const a = F.u0 + (F.u1 - F.u0) * f, e = a + s * 0.62; if (Math.min(a, e) > F.u0 + 0.3 && Math.max(a, e) < F.u1 - 0.3 && livre(Math.min(a, e), Math.max(a, e))) { u = a; break; } } if (u === null) return;
    const y1 = Math.min(yb - 0.35, Math.max(ya, 0) + 1.8), c = F.P(u + s * 0.62, 0, 0.055), g = K.gy(c[0], c[2]), al = F.ax ? [0.095, 0, 0] : [0, 0, 0.095], fo = [F.o[0] * 0.07, 0, F.o[1] * 0.07], T0 = F.P(u, y1, 0.055), pd = F.P(u, y1 - 0.02, 0.03);
    K.as('bark', () => { K.bar([c[0], g - 0.1, c[2]], T0, al, fo, [118, 98, 76]); K.box(c[0], g - 0.12, c[2], F.ax ? 0.3 : 0.1, 0.24, F.ax ? 0.1 : 0.3, [96, 80, 62]); }); K.as('plankH', () => K.box(pd[0], pd[1], pd[2], F.ax ? 0.62 : 0.05, 0.15, F.ax ? 0.05 : 0.62, [142, 118, 88]));
  }
  // (the bands of stuff up a side: each wall's from its storey's foot — the slab under it with it — to its top; the stuff
  // below where no wall says)
  function stuffBands(K, ctx, ws, ya, yb) {
    const marks = ws.map(w => { const l = ctx.byLv.get(w.lv); return [w.lv === ctx.l0.lv ? ya : l.y - (l.slab || 0), w.h ? l.y + w.h : null, w]; }).sort((p, q) => p[0] - q[0]);
    const out = []; let y = ya; const shellSt = outStuff(K, ctx.S, null);
    for (let k = 0; k < marks.length && y < yb - 1e-3; k++) {
      const [a, b0, w] = marks[k]; const nx = marks[k + 1]; const b = Math.min(yb, b0 !== null ? b0 : nx ? nx[0] : yb);
      if (a > y + 1e-3) { out.push([y, Math.min(a, yb), out.length ? out[out.length - 1][2] : shellSt]); y = Math.min(a, yb); }
      const lo = Math.max(y, a); if (b > lo + 1e-3) { out.push([lo, b, outStuff(K, ctx.S, w)]); y = b; }
    }
    if (y < yb - 1e-3) out.push([y, yb, out.length ? out[out.length - 1][2] : shellSt]);
    return out;
  }
  // (rectangles of a side's face — u along, y up — at n out of its line, turned out: darker toward the ground as the kit's
  // boxes are, and under the eaves the top of it in their shade)
  function faceRects(K, F, rects, st, n, shadeY) {
    const lo = K.lo - K.y0; const ao = y => 0.6 + 0.4 * G.clamp((y - lo) / 2.6, 0, 1);
    const cut = [lo + 2.6]; if (shadeY !== undefined) cut.push(shadeY - 0.45);
    const colAt = y => { const f = ao(y) * (shadeY !== undefined && y > shadeY - 0.03 ? 0.78 : 1); return [st.col[0] * f, st.col[1] * f, st.col[2] * f]; };
    K.as(st.pat, () => { for (const r0 of rects) { let ys = [r0[1], r0[3]]; for (const c of cut) if (c > r0[1] + 1e-3 && c < r0[3] - 1e-3) ys.push(c); ys = ys.sort((a, b) => a - b);
      for (let j = 0; j + 1 < ys.length; j++) { const y0 = ys[j], y1 = ys[j + 1]; const A = F.P(r0[0], y0, n), B = F.P(r0[2], y0, n), C = F.P(r0[2], y1, n), D = F.P(r0[0], y1, n); const c0 = colAt(y0), c1 = colAt(y1);
        K.tri3(A, B, C, c0, c0, c1, F.out); K.tri3(A, C, D, c0, c1, c1, F.out); } } });
  }
  // the outside of a building from its shell (rect; round: shellRound)
  // (a shell the plan raised on a form's body — Interiors' family forma.*, D-093: the library —: its walls are the shell's, with
  // the plan's openings, which are the form's; the rest is the form's — its base and its treads, its porch and its columns, its
  // entablature, its roof —, and not the shell's footing, annexes, roof nor flights: what is seen is the form)
  // (and one whose record says it, forma: 1, whatever the name of its plan's family — the taverns of the wave T, D-1532)
  const bodyForm = b => { const F = b.ip && (b.ip.forma === 1 || /^forma\./.test(b.ip.f || '')) && G.Forma && G.Forma.of(b.type, styleOf(b), b.w); return F && F.body ? F : null; };
  // (a palace laid out from its form's risk — the bigger steps' palace of courts, D-106: forma-poder.js, and the plan of the
  // family forma.palacio by its risk, int-palacio.js —: no body; its shell the plan's wings round the court, with the plan's
  // openings; all else the form's — the podium and its flight, the cornices and the roofs, the columns, the dome, the court's
  // pieces, the court of honour's balustrade, the palisade, the flags —: what is seen is the form, T-407)
  // (and a temple of the bigger steps laid out from its form's risk — forma-poder.js riscoTemplo, the plan of the family
  // forma.templo by it (e.risco), int-palacio.js —: its shell the cella's block (the Greek's, the Roman's), the hall's (the
  // Egyptian's, the Norse's), with the plan's openings; all else the form's — the platform and its flight, the precinct's walls
  // and its gate, the columns, the entablature and the roof, the pylon's towers and their flags, the hof's skirt roofs, its
  // shingles, its tower and spire —: T-439, T-410)
  const riskMemo = new WeakMap();
  const riskRec = F => { let k = riskMemo.get(F); if (k === undefined) { const e = F.els.find(q => q.palacio || q.risco); k = e ? { R: e.palacio || e.risco, temple: !e.palacio } : null; riskMemo.set(F, k); } return k; };
  const riskForm = b => { if (!b || !b.ip || !/^forma\./.test(b.ip.f || '') || !G.Forma) return null; const F = formOf(b); if (!F || F.body) return null; return riskRec(F) ? F : null; };
  // (the risk itself — its block, its court, its wings, in the form's frame —, and whether it is a temple's)
  const riskOf = F => { const k = riskRec(F); return k ? k.R : null; };
  const templeOf = F => { const k = riskRec(F); return !!(k && k.temple); };
  // (a temple's shell in its form: the cella's — the hall's — block on the platform, the shell's walls)
  const nearR = (r, s) => r.every((x, i) => Math.abs(x - s[i]) < 0.02);
  const cellaEl = (R, e) => e.k === 'bloco' && e.mat === 'parede' && Math.abs(e.y0 - R.Hp) < 0.01 && nearR(e.r, R.B);
  // (the Greek's porch between the antae — the pronaos, inside the cella's block —: open to the front, its back the cella's front
  // wall with the portal; in the lot's frame, its faces up to the entablature's underside, its ceiling)
  const pronaosOf = (F, side) => { const R = riskOf(F); if (!R || !R.GR || R.vF === undefined || !R.Hc) return null; const B = R.B, t = R.t;
    const a = G.Forma.toLot(side, F.L, B[0] + t, R.vF + t / 2), c = G.Forma.toLot(side, F.L, B[2] - t, B[3]);
    return { r: [Math.min(a[0], c[0]), Math.min(a[1], c[1]), Math.max(a[0], c[0]), Math.max(a[1], c[1])], y1: R.Hp + R.Hc }; };
  B3.riskForm = riskForm; // (for the proofs)
  // (for the proofs: a Greek temple's porch — its rect in the lot's frame, its ceiling —: the form's there, in the plan's storey)
  B3.pronaos = b => { const RF = riskForm(b); return RF && templeOf(RF) ? pronaosOf(RF, formSide(b, B3.shellOf(b))) : null; };
  // (the side a form with a plan is turned to: the plan's — its entrance's —, where its rooms, its pieces and its way in are;
  // the world's door only where the shell has no entrance: while the plan's way in is not open ground, the world's door falls
  // back to the old corner rule — a day, till the turn of the day moves it —, and the form would turn round from its plan)
  const formSide = (b, S) => (S && S.entrance && S.entrance.side) || doorSide(b);
  // is a point of the world (metres) in the stone of a building drawn by its form — the eye's question (Cam3D: it does not go
  // through what is drawn): its masses as the 3D builds them, each down to the lot's lowest ground where it stands on it — a
  // block, a battered rock, a pyramid, the levels of a stepped one, the drum's ring, the rows of a cávea down to the ground (its
  // stairways and arches left solid: the eye keeps out of a notch), the arena's floor but its hatch, a column. What the plan
  // walks inside them — the passage under the rows — is the plan's to say. Pure: the form and the plinth read, nothing kept
  const fromLot = (s, L, x, z) => (s === 'S' ? [x, z] : s === 'N' ? [L - x, L - z] : s === 'E' ? [L - z, x] : [z, L - x]);
  // (a point in a closed outline [[u, v], …]: the crossings of a ray along +u)
  const inPoly = (P, u, v) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const a = P[i], b = P[j]; if ((a[1] > v) !== (b[1] > v) && u < (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
  function inStone(e, u, v, y) {
    const lo = y0 => (y0 <= 0.001 ? -Infinity : y0); const inR = r => u >= r[0] && u <= r[2] && v >= r[1] && v <= r[3];
    switch (e.k) {
      case 'bloco': return y >= lo(e.y0) && y <= e.y1 && inR(e.r) && !(e.oco && inR([e.r[0] + e.oco, e.r[1] + e.oco, e.r[2] - e.oco, e.r[3] - e.oco]));
      case 'talude': { if (y > e.y1 || y < lo(e.y0)) return false; const f = G.clamp((y - e.y0) / ((e.y1 - e.y0) || 1), 0, 1); return inR(e.r.map((q, k) => q + (e.r1[k] - q) * f)); }
      case 'piramide': { if (y > e.y1 || y < lo(e.y0)) return false; const s = e.e * (1 - G.clamp((y - e.y0) / ((e.y1 - e.y0) || 1), 0, 1)); return Math.abs(u - e.c[0]) <= s && Math.abs(v - e.c[1]) <= s; }
      case 'escalonada': { const N0 = e.niveis; if (y > N0[N0.length - 1][2]) return false; let s = N0[0][0]; for (const [ss, ya, yb] of N0) if (y >= ya && y <= yb) { s = ss; break; } return y >= lo(N0[0][1]) && Math.abs(u - e.c[0]) <= s && Math.abs(v - e.c[1]) <= s; }
      case 'tambor': { if (y > e.y1 || y < lo(e.y0)) return false; const r = Math.hypot(u - e.c[0], v - e.c[1]); return r >= e.r - e.t && r <= e.r; }
      case 'cavea': {
        // (its rings as drawn: by the distance over the polygon's at that angle — G.Forma.ringEdge, the plan's too)
        const a = Math.atan2(v - e.c[1], u - e.c[0]); const r = Math.hypot(u - e.c[0], v - e.c[1]) / G.Forma.ringEdge(1, a); const A = e.aneis, n = A.length; if (r < e.fundo || r > A[0][0]) return false;
        if (e.arco) { const t = ((a - e.arco[0]) % TAU + TAU) % TAU; if (t > e.arco[1] - e.arco[0]) return false; }
        for (let k = 0; k < n; k++) { const rIn = k < n - 1 ? A[k + 1][0] : e.fundo; if (r >= rIn && r <= A[k][0]) return y <= A[k][1]; }
        return false;
      }
      case 'arena': { if (y > e.y || Math.hypot(u - e.c[0], v - e.c[1]) > e.r) return false; return !(e.buraco && inR(e.buraco)); }
      case 'arcada': return y <= e.y1 && y >= lo(e.y0) && inPoly(e.pts, u, v) && !inPoly(e.pts1, u, v);
      case 'areia': return y <= e.y && inPoly(e.pts, u, v) && !(e.buracos || []).some(inR);
      case 'coluna': return y >= lo(e.y0) && y <= e.y1 && Math.hypot(u - e.c[0], v - e.c[1]) <= e.r;
      default: return false;
    }
  }
  B3.stoneAt = function (b, X, Y, Z) {
    const F = b && b.built && B3.byForm(b) && formOf(b); if (!F) return false;
    const RF = riskForm(b); const L = TL(); const pl = G.Space.plinth(b); const y = Y - (bodyForm(b) || RF ? pl.y0 : pl.hi);
    const q = fromLot(formSide(b, B3.shellOf(b)), F.L, X - b.x * L, Z - b.y * L);
    // (a palace's wings are its shell's rooms and walls — the plan's to say, Cam3D.planSolid —, not stone; a temple's cella too,
    // from its floor to its eaves: the entablature over it, the columns of its porch)
    const R = RF && templeOf(RF) ? riskOf(RF) : null;
    if (R && q[0] > R.B[0] && q[0] < R.B[2] && q[1] > R.B[1] && q[1] < R.B[3] && y >= R.Hp && y <= R.eave) return false;
    for (const e of F.els) if (!(RF && e.ala) && inStone(e, q[0], q[1], y)) return true;
    return false;
  };
  B3.formSide = formSide;
  function shellHouse(g, gw, K, S) {
    const sh = S.shell, P = K.P; if (sh.kind === 'round') return shellRound(g, gw, K, S); if (sh.kind === 'aberta') return shellOpen(g, gw, K, S);
    const FB = bodyForm(K.b), RF = !FB ? riskForm(K.b) : null, FO = FB || RF;
    const R = sh.r, x = (R[0] + R[2]) / 2, z = (R[1] + R[3]) / 2, sx = R[2] - R[0], sz = R[3] - R[1];
    const byLv = new Map(S.levels.map(l => [l.lv, l]));
    const body = S.levels.filter(l => l.kind !== 'porao' && l.kind !== 'terraco' && l.kind !== 'jirau').sort((a, c) => a.y - c.y);
    const l0 = body[0] || S.levels[0], raised = l0.kind === 'elevado' || sh.base === 'esteios';
    // (a palace by its risk: its walls from the podium's top — the podium is the form's)
    const foot = raised ? l0.y - (l0.slab || 0.2) : RF ? l0.y : 0, eave = sh.eave;
    const rk = ROOFK[sh.roof && sh.roof.kind] || P.kind || 'gable', flat = rk === 'flat';
    const e = S.entrance, side = formSide(K.b, S), od = SIDEO[side] || [0, 1];
    K.cls = K.st === 'nordico' ? NCLS[K.b.type] || 1 : 0;
    K.body = { x, z, sx, sz, door: e ? { side, o: od, a: od[1] ? e.x - x : e.z - z, w: (e.w || 1) + 0.5 } : null, shell: true };
    const ctx = { S, byLv, l0, foot, eave, rk, flat, raised, k: 0, gw, form: !!FO };
    // the base: stones under the walls (an annex's too), or the posts of a raised floor — a form's, its own plinth
    if (raised) stilts(K, ctx, R); else if (!FO) { footing(K, x, z, sx, sz, K.st !== 'egipcio' && K.st !== 'asteca' && portal(K) > 1, true); for (const a of sh.annex || []) footing(K, (a.r[0] + a.r[2]) / 2, (a.r[1] + a.r[3]) / 2, a.r[2] - a.r[0], a.r[3] - a.r[1], false, true, R); }
    // the sides — the shell's from its foot to the eaves (where an annex stands against one, from its lean-to up) — and the
    // annexes' own, and their lean-tos; where the court comes out to a side — the palace of six's, open to its front —, none
    // there: the court's front is its own (the form's screen of columns, the pylon's wall, the palisade)
    const leans = FO ? [] : (sh.annex || []).map(a => leanOf(ctx, a)).filter(Boolean); // (a form's porch is the form's)
    // (the Greek temple's porch between its antae: the cella open to the front there — the form's columns —, as a court)
    const PR = RF && templeOf(RF) ? pronaosOf(RF, side) : null;
    const open = sh.court ? courtOpen(R, sh.court) : PR ? courtOpen(R, PR.r) : {};
    for (const sd of ['N', 'E', 'S', 'W']) { const covers = leans.filter(ln => ln.on === sd).map(ln => [ln.u0, foot - 0.01, ln.u1, ln.hi]); if (open[sd]) covers.push([open[sd][0], foot - 0.01, open[sd][1], eave + 0.5]); sideFace(g, gw, K, ctx, rside(R, sd), foot, eave, covers, true); }
    for (const ln of leans) { for (const sd of ln.free) sideFace(g, gw, K, ctx, rside(ln.a.r, sd), foot, ln.a.h, [], false); leanRoof(K, ctx, ln); }
    // (a palace's court: its faces from its floor to the eaves — the form's cornice over them —, none on its open front; its floor
    // the form's paving)
    if (sh.court) courtSides(K, ctx, sh.court, RF ? { y0: l0.y, top: () => eave, open, floor: false } : { open });
    // (the pronaos: its back — the cella's front wall, the form's portal painted on it — and the antae's inner faces, from its
    // floor to the entablature's underside — its ceiling —, a hair inside the inside's own faces: the back gives way to the
    // inside when it is drawn — its portal, its leaf —, B3.cuts)
    if (PR) courtSides(K, ctx, PR.r, { y0: l0.y, top: () => PR.y1, open, floor: false, inset: 0.002 });
    // the roof: the people's, as steep as the shell says, its ridge where it says; a flat one with its terrace; open over a court
    let top;
    if (FB) top = flat ? formLid(K, R, eave) : eave; // (the form's roof, below — a flat one the walls' top: here)
    else if (RF) top = eave; // (a palace's roofs over its wings, their cornices, the Egyptian's slabs: the form's, below)
    else if (!sh.roof) top = wallTops(K, S, R, eave); // (no roof at all — a shell open above, as a ruin's: the tops of its walls)
    else if (flat) top = flatTop(g, gw, K, ctx, x, z, sx, sz);
    else if (sh.court) top = courtRoof(K, ctx, rk);
    else { K.wallT = sh.t; top = roofOf(K, x, z, sx, sz, eave, rk, null, sh.roof.along === 'z', sh.roof.h, true, new Set(leans.map(ln => ln.on))); } // (the walls' thickness: the purlins' feet in them)
    if (!FO && K.st === 'nordico' && rk === 'turf' && K.roof && !sh.court) nordGables(gw, K, K.cls);
    // (an outside flight, and the steps before its foot down to the ground — Space.feet; L-163 —: a form's flight its treads)
    for (const s of S.steps || []) { if (!FO) inStair(K, S, s); const f = G.Space.feet(s); const fl = G.Space.doorFlight(K.b, sh, { w: K.w, d: K.d }, f.w, f.h, 0, false, f.F, f.uc); if (fl) layFlight(K, fl, (K.P.base || [])[2] || '#a09a8e'); }
    if (sh.yard && !FO && K.prog >= 1) shellYard(K, ctx); // (a palace's court of honour: the form's paving and balustrade)
    smokeOf(K, ctx, top);
    if (K.b.type === 'taverna') innSign(K);
    if (!FO && K.footed && !raised && K.body.door) wallGrass(K, x, z, sx, sz, { side, a: K.body.door.a, w: K.body.door.w });
    // (a palace by its risk: the form, all but its wings — the shell's walls — and the openings on their outer faces — the
    // shell's, the plan's —; the bands wrapped round each wing only on the outer faces and the court's, not where two wings meet
    // inside — they stood in the rooms —; the windows on the court's faces painted, as the god's, till the inside is drawn — the
    // court's sides give way to it then, B3.cuts —; the pavings a finger over the podium: the plan's floors are where the feet are)
    if (RF) { const kb = K.body; top = Math.max(top, formInto(g, gw, K, RF, side, G.Fachada3D ? G.Fachada3D.skip(K.b, RF, riskSkip(RF)) : riskSkip(RF), true) || 0); K.body = kb; // (and all but what the noble front near the eye draws in its place: D-1231)
      // (the smoke of the hall's hearth out by its lantern, under the cap — D-1245: FX3D)
      const la = riskOf(RF).lanterna; if (la) { const q = G.Forma.toLot(side, RF.L, (la.r[0] + la.r[2]) / 2, (la.r[1] + la.r[3]) / 2); B3.chim.set(K.b.id, [K.x0 + q[0], K.y0 + (la.y1 + la.yc) / 2, K.z0 + q[1]]); } }
    // (the form, all but its walls and the door and the windows on them: the shell's own, with the plan's openings)
    if (FB) { const kb = K.body, fw = FB.body.walls, fr = fw.r; const face = { frente: fr[3], fundo: fr[1], direita: fr[2], esquerda: fr[0] };
      // (a block from the walls' top up to the roof over them — the entablature —: its top only out of the walls, under the roof)
      const T = G.Forma.body(FB).telhado; const lid = q => q.k === 'bloco' && q.y0 >= fw.y1 - 0.01 && q.y1 <= T.y0 + 0.01 && q.r[0] <= fr[0] + 0.01 && q.r[1] <= fr[1] + 0.01 && q.r[2] >= fr[2] - 0.01 && q.r[3] >= fr[3] - 0.01;
      // (a temple by its risk with a body — the Aztec's pyramid, its forecourt on the top —: its pavings a finger over the
      // platform, as the risk's own (riskSkip) — the plan's floor is where the feet are; they stood 5 cm in the paving, L-750)
      // (and all but what a noble front near the eye draws in its place: D-1286)
      const pave = templeOf(FB); const base = q => q === fw || q.k === 'porta' || (q.k === 'janelas' && face[q.na] !== undefined && Math.abs(q.em - face[q.na]) <= 0.3) || (lid(q) ? Object.assign({}, q, { topCut: fr }) : false) || (pave && q.piso ? Object.assign({}, q, { y1: q.y0 + 0.004 }) : false);
      top = Math.max(top, formInto(g, gw, K, FB, side, G.Fachada3D ? G.Fachada3D.skip(K.b, FB, base) : base, true) || 0); K.body = kb; }
    return top;
  }
  // the yard before a shell's roofed part (B2d: the pottery's, the tavern's): its floor of beaten earth on the plinth's top —
  // the plan's storey, where the feet walk —, its edge down to the lowest ground as a footing's where the house's own does not
  // stand; the plan's fence round it (its walls of kind 'cerca': in the north stakes and wattle, elsewhere a low wall of the
  // people's stuff with its cap — yardFence's), the gate in it between its posts under its lintel, its leaf shut as the inside
  // hangs it (leafPose), its steps down to the street (Space.doorFlight: the feet's); and what stands in it — the shell's yard,
  // the plan's pieces laid with the shell —, as the inside draws them (the cut puts them aside where the inside is drawn)
  const spansOut = (a, b, c0, c1) => (c1 <= a + 0.05 || c0 >= b - 0.05 ? [[a, b]] : [[a, c0], [c1, b]].filter(q => q[1] - q[0] > 0.05));
  function shellYard(K, ctx) {
    const S = ctx.S, sh = S.shell, Y = sh.yard, P = K.P; const l = ctx.byLv.get(Y.lv || 0) || ctx.l0; const y = l.y;
    const base = P.base || ['#8a8478', '#6f6a60', '#a09a8e']; const lo = K.lo - K.y0 - 0.2; const R = sh.r, RR = [R[0] - 0.04, R[1] - 0.04, R[2] + 0.04, R[3] + 0.04];
    K.as('soil', () => { for (const r of cutRect(Y.r, [RR])) flatQ(K, r, y, [164, 138, 104], 1); });
    K.as('stone', () => { for (const sd of ['N', 'E', 'S', 'W']) { const F = rside(Y.r, sd), H = rside(RR, sd);
      for (const [u0, u1] of Math.abs(F.line - H.line) < 0.06 ? spansOut(F.u0, F.u1, H.u0, H.u1) : [[F.u0, F.u1]]) K.quad(F.P(u0, lo, 0), F.P(u1, lo, 0), F.P(u1, y, 0), F.P(u0, y, 0), dim(base[1], 0.78), F.out); } });
    // (the fence, broken at its gates)
    const nord = K.st === 'nordico'; const pat = K.st === 'egipcio' ? 'mud' : K.st === 'grego' ? 'whitewash' : K.st === 'asteca' ? 'stucco' : 'stone'; const wc = pat === 'stone' ? base[1] : (P.wl || '#efe2c4');
    const stake = [96, 78, 58], wat = mixc([142, 118, 84], [118, 104, 82], K.hv(601) * 0.6);
    for (const w of S.walls) {
      if (w.kind !== 'cerca' || w.lv !== (Y.lv || 0)) continue; const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]); if (L < 0.05) continue;
      const tx = (w.b[0] - w.a[0]) / L, tz = (w.b[1] - w.a[1]) / L; const ry = -Math.atan2(tz, tx); const at = s => [w.a[0] + tx * s, w.a[1] + tz * s];
      const gates = S.holes.filter(h => h.wall === w.id && h.kind !== 'janela').sort((p, q) => p.at - q.at); let s0 = 0; const runs = [];
      for (const h of gates) { runs.push([s0, h.at - h.w / 2 - 0.15]); s0 = h.at + h.w / 2 + 0.15; } runs.push([s0, L]);
      // (out of the yard: the wattle of the north on the fence's outer face — the plan's wall is its full thickness, its outer
      // face the yard's edge —, its stakes behind it)
      const mid = at(L / 2), ox = Math.abs(tz) < 0.5 ? 0 : (mid[0] > (Y.r[0] + Y.r[2]) / 2 ? 1 : -1), oz = Math.abs(tz) < 0.5 ? (mid[1] > (Y.r[1] + Y.r[3]) / 2 ? 1 : -1) : 0; const off = w.t / 2 - 0.035;
      for (const [a, b] of runs) { if (b - a < 0.05) continue; const m = at((a + b) / 2), len = b - a;
        if (nord) { const n = Math.max(1, Math.round(len / 0.9)); K.as('bark', () => { for (let k = 0; k <= n; k++) { const p = at(a + len * k / n); K.log([p[0] + ox * (off - 0.08), y - 0.1, p[1] + oz * (off - 0.08)], [p[0] + ox * (off - 0.08), y + w.h - 0.04 + K.hv(640 + k) * 0.08, p[1] + oz * (off - 0.08)], 0.042, stake); } });
          K.as('wattle', () => K.rbox(m[0] + ox * off, y, m[1] + oz * off, len, w.h - 0.1, 0.07, wat, ry)); }
        else { K.as(pat, () => K.rbox(m[0], y, m[1], len, w.h - 0.07, w.t, wc, ry)); K.as('slab', () => K.rbox(m[0], y + w.h - 0.07, m[1], len + 0.04, 0.07, w.t + 0.08, K.st === 'asteca' ? (P.trim || '#b33a2a') : dim(base[2], 0.95), ry)); } }
      // (the gate: its posts and its lintel, its leaf shut where the inside hangs it, its steps down to the street)
      for (const h of gates) {
        const d = doorOf(S, h); const hy = Math.max(w.h + 0.2, (h.sill || 0) + h.h + 0.02);
        K.as(nord ? 'beam' : pat, () => { for (const s2 of [-1, 1]) { const p = at(h.at + s2 * (h.w / 2 + 0.11)); K.box(p[0], y - 0.05, p[1], 0.22, hy + 0.2, 0.22, nord ? nordWood(K).dark : dim(wc, 0.94)); } });
        const c = at(h.at); K.as('beam', () => K.rbox(c[0], y + hy, c[1], h.w + 0.5, 0.18, 0.2, nord ? nordWood(K).dark : (P.trim || '#6b4a30'), ry));
        const F = wside(w, Math.abs(tz) < 0.5 ? (c[1] > (Y.r[1] + Y.r[3]) / 2 ? 1 : -1) : (c[0] > (Y.r[0] + Y.r[2]) / 2 ? 1 : -1)); // (out: away from the yard)
        const ps = leafPose(w, d, l, roomSide(S, w, d, F)); const cy = Math.cos(ps.yaw), sy = Math.sin(ps.yaw);
        for (const [px, py, pz, ssx, ssy, ssz, col, pt] of leafParts(d.w, d.h, pinta(K, (P && P.door) || '#5a3b25'), ferragemOf(K.b))) K.as(pt, () => K.box(ps.hx + px * cy + pz * sy, ps.y + py, ps.hz - px * sy + pz * cy, ssx, ssy, ssz, col, ps.yaw));
        const fl = G.Space.doorFlight(K.b, sh, { w: K.w, d: K.d }, w, h, y, false); if (fl) layFlight(K, fl, base[2]);
      }
    }
    // (what stands in the yard: the kiln, the racks, the tables, the barrels — the plan's pieces, as the inside draws them; the
    // kiln's smoke out of its top)
    // (the yard's pieces seen from the street by their people's models too, at the middle level — the same piece the inside draws
    // when it opens, D-712 —; the boxes where there is none)
    const LK = (S.yard || []).length && G.Movel3D && G.MESH3D ? G.Movel3D.look(K.b) : null;
    for (const it of S.yard || []) {
      const r = it.r, side = Math.abs(Math.sin(it.rot || 0)) > 0.5; const q = { k: +String(it.id).split(':').pop() || 0, kind: it.kind, x: (r[0] + r[2]) / 2, z: (r[1] + r[3]) / 2, w: side ? r[3] - r[1] : r[2] - r[0], d: side ? r[2] - r[0] : r[3] - r[1], h: it.h, ry: it.rot || 0 };
      if (!yardModel(K, q, y + FLOOR_UP, LK)) { const F = piece(K, q, y + FLOOR_UP); const f = FURN[it.kind]; if (f) f(F, q, { ceil: 9 }); else F.box(0, 0, 0, q.w, q.h, q.d, IWOOD, 'plankH'); }
      if (it.fire && it.kind === 'forno-olaria') B3.chim.set(K.b.id, [K.x0 + q.x, K.y0 + y + q.h + 0.1, K.z0 + q.z]);
    }
  }
  // (the tops of a shell's walls with no roof over them: each side's wall, its thickness, at the eaves)
  function wallTops(K, S, R, eave) {
    const t = S.shell.t || 0.3; const st = outStuff(K, S, null);
    K.as(st.pat, () => { for (const q of [[R[0], R[1], R[2], R[1] + t], [R[0], R[3] - t, R[2], R[3]], [R[0], R[1] + t, R[0] + t, R[3] - t], [R[2] - t, R[1] + t, R[2], R[3] - t]])
      K.quad([q[0], eave, q[1]], [q[2], eave, q[1]], [q[2], eave, q[3]], [q[0], eave, q[3]], st.col, UP); });
    return eave;
  }
  // an open shell (a fair): no sides and no roof — the lot's own ground —; under awnings, their cloths over the lot at the eaves'
  // height, in strips along the way the shell says, on posts at their ends; and what stands there, seen from the street as
  // from inside — there is no inside to it —: the plan's own pieces (the stalls, the fountain), once the plan is made (asked
  // for here: Space.plan; the frame's pump makes it, and the chunk is drawn again with them). A type with a form (the square):
  // what is seen is its form, the plan's pieces of use laid on the form's own (form: 1) not drawn again — D-093
  const AWN = [[196, 84, 62], [222, 192, 118], [88, 120, 162], [234, 226, 204], [160, 104, 64]];
  function shellOpen(g, gw, K, S) {
    const sh = S.shell, R = sh.r, x = (R[0] + R[2]) / 2, z = (R[1] + R[3]) / 2, sx = R[2] - R[0], sz = R[3] - R[1];
    const Fm = G.Forma && G.Forma.of(K.b.type, styleOf(K.b), K.b.w); const top = Fm ? formInto(g, gw, K, Fm, formSide(K.b, S)) : 0;
    K.body = { x, z, sx, sz, door: null, shell: true, open: true };
    if (sh.roof && sh.roof.kind === 'toldo' && sh.eave > 0.5) {
      const az = sh.roof.along === 'z'; const len = (az ? sz : sx) - 0.2, wide = az ? sx : sz; const sw = 2.1, gap = 0.55;
      const n = Math.max(1, Math.floor((wide + gap) / (sw + gap))); const off = (wide - (n * sw + (n - 1) * gap)) / 2;
      const P = (u, y, w) => (az ? [R[0] + w, y, R[1] + 0.1 + u] : [R[0] + 0.1 + u, y, R[1] + w]); const sag = Math.min(0.28, len * 0.025);
      for (let k = 0; k < n; k++) {
        const w0 = off + k * (sw + gap), w1 = w0 + sw, e = sh.eave; const col = AWN[Math.floor(K.hv(40 + k) * AWN.length) % AWN.length];
        // (the cloth: two slopes down to its middle, seen from above and from under it)
        for (const [ua, ub, ya, yb] of [[0, len / 2, e, e - sag], [len / 2, len, e - sag, e]]) {
          K.as('linen', () => { K.quad(P(ua, ya, w0), P(ub, yb, w0), P(ub, yb, w1), P(ua, ya, w1), col, [0, 1, 0]); K.quad(P(ua, ya - 0.012, w0), P(ub, yb - 0.012, w0), P(ub, yb - 0.012, w1), P(ua, ya - 0.012, w1), dim(col, 0.8), [0, -1, 0]); });
        }
        // (its posts, at its four corners — and in the middle, when it runs long)
        const us = len > 7 ? [0.05, len / 2, len - 0.05] : [0.05, len - 0.05];
        K.as('beam', () => { for (const u of us) for (const w of [w0 + 0.05, w1 - 0.05]) { const q = P(u, 0, w); const top = u === len / 2 ? e - sag : e; K.box(q[0], 0, q[2], 0.08, top + 0.04, 0.08, IDARK); } });
      }
    }
    // (what stands on the ground of the fair: the plan's own pieces, as the inside draws them)
    const p = S.p && S.p.ok ? S.p : null;
    if (!p && G.Space.plan) G.Space.plan(K.b);
    if (p) for (const it of p.items) { if (it.form && Fm) continue; const l = p.levels.find(q => q.lv === it.lv) || p.levels[0]; const foot = l.y + (it.y || 0) + FLOOR_UP; const F = piece(K, it, foot); const f = FURN[it.kind]; if (f) f(F, it, { ceil: (sh.eave || 3) - foot }); else F.box(0, 0, 0, it.w, it.h, it.d, IWOOD, 'plankH'); }
    // (the steps before its ways in, the ones the feet go up — Space's reckoning, as its flights of the plan list them: before
    // each door of a ground on its own base, as a house's (Space.doorFlight, L-163), and before the foot of each flight of the
    // form up a solid one — the Egyptian granary's, a monument's —; where the lot falls away to the street, the feet stood on
    // steps nobody drew: L-390)
    if (p) {
      const stone = (K.P.base || [])[2] || '#a09a8e', lot = { w: K.w, d: K.d }, ps = p.shell;
      const l0 = p.levels.filter(l => l.kind !== 'porao' && l.kind !== 'terraco' && l.kind !== 'jirau').sort((a, c) => a.y - c.y)[0] || p.levels[0];
      const raised = !!l0 && (l0.kind === 'elevado' || ps.base === 'esteios' || ps.base === 'macica');
      if (!raised) for (const h of p.holes) { const d = h.door >= 0 ? p.doors[h.door] : null; const w = d && d.outer && h.kind !== 'janela' ? p.walls[h.wall] : null; if (!w) continue;
        const l = p.levels.find(q => q.lv === w.lv); const fl = G.Space.doorFlight(K.b, ps, lot, w, h, l ? l.y : 0, false); if (fl) layFlight(K, fl, stone); }
      for (const st of p.stairs) { const cx = (st.r[0] + st.r[2]) / 2, cz = (st.r[1] + st.r[3]) / 2; if (st.kind !== 'degraus' || (cx > ps.r[0] && cx < ps.r[2] && cz > ps.r[1] && cz < ps.r[3])) continue;
        const f = G.Space.feet(st); const fl = G.Space.doorFlight(K.b, ps, lot, f.w, f.h, 0, false, f.F, f.uc); if (fl) layFlight(K, fl, stone); }
    }
    return Math.max(sh.eave || 0.3, top);
  }
  // (a building of the world drawn open to the sky, with nothing to open — a fair: its people are seen where they are)
  B3.openShell = id => { const b = G.S.buildings.get(id); const S = b && B3.shellOf(b); return !!(S && S.shell.kind === 'aberta'); };
  // one side of the outside: its face round its openings, the openings, its dressing
  function sideFace(g, gw, K, ctx, F, ya, yb, covers, main) {
    if (yb <= ya + 0.01 || F.u1 - F.u0 < 0.02) return; const S = ctx.S;
    const ws = S.walls.filter(w => w.kind !== 'parapeito' && w.kind !== 'guarda-corpo' && ctx.byLv.has(w.lv) && ctx.byLv.get(w.lv).kind !== 'terraco' && wallOn(w, F));
    const wid = new Set(ws.map(w => w.id)); const ops = [];
    for (const h of S.holes) {
      if (!wid.has(h.wall)) continue; const w = S.byId.get(h.wall); const l = ctx.byLv.get(w.lv); if (!l) continue;
      const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; const uc = F.ax ? w.a[0] + (w.b[0] - w.a[0]) / L * h.at : w.a[1] + (w.b[1] - w.a[1]) / L * h.at;
      const y0 = l.y + (h.sill || 0); const q = { h, w, l, u0: uc - h.w / 2, u1: uc + h.w / 2, uc, y0, y1: y0 + h.h, t: w.t };
      // (an opening behind an annex is the annex's door: the inside's)
      if (covers.some(c => q.u0 >= c[0] - 0.01 && q.u1 <= c[2] + 0.01 && q.y1 <= c[3] + 0.01)) continue;
      ops.push(q);
    }
    const cuts = ops.map(q => [q.u0, q.y0, q.u1, q.y1]).concat(covers);
    const shade = main && !ctx.flat ? yb : undefined;
    for (const [b0, b1, st] of stuffBands(K, ctx, ws, ya, yb)) faceRects(K, F, cutRect([F.u0, b0, F.u1, b1], cuts), st, 0, b1 >= yb - 1e-3 ? shade : undefined);
    if (main) tijolos(K, ctx, F, ws, ops, cuts, ya, yb);
    for (const q of ops) opening(gw, K, ctx, F, q, ops);
    if (!(G.Fachada3D && G.Fachada3D.nua(K.b))) dressSide(K, ctx, F, ws, ops, ya, yb, main, covers);
    if (main) escora(K, F, ops, ya, yb);
  }
  // (a flight of steps of Space's reckoning laid in stone — before a door, before the foot of an outside flight: Space.doorFlight)
  function layFlight(K, fl, stone) {
    const tone = k => dim(stone, 0.94 + K.hv(260 + k) * 0.1); const F = fl.F;
    K.as('stone', () => { for (const t of fl.treads) { const a = t.a + (t.kind === 'out' ? (K.hv(262 + t.k) - 0.5) * 0.04 : 0); const p = fl.P(a, t.n); const sx = F.ax ? t.wa : t.wn, sz = F.ax ? t.wn : t.wa;
      K.box(p[0], t.gy, p[1], sx, t.y - t.gy, sz, t.kind === 'one' || t.kind === 'landing' ? stone : tone(t.k));
      (K.steps || (K.steps = [])).push([K.x0 + p[0] - sx / 2, K.x0 + p[0] + sx / 2, K.z0 + p[1] - sz / 2, K.z0 + p[1] + sz / 2]); } }); // (where they stand, for the proof: Build3D.check)
  }
  // (the way along a side, +1 toward its u1 end)
  const alongV = (F, s) => (F.ax ? [s, 0, 0] : [0, 0, s]);
  // an opening of a side: its reveals of the wall's stuff (in to the pane, through the wall for a door or an arch), the pane
  // and its lamp, a door's leaf shut, an arch's dark; their frames
  function opening(gw, K, ctx, F, q, ops) {
    const st = outStuff(K, ctx.S, q.w), t = q.t, kind = q.h.kind; const deep = kind === 'janela' ? t / 2 : t; const { u0, u1, y0, y1 } = q; const P = F.P;
    K.as(st.pat, () => {
      K.quad(P(u0, y0, 0), P(u0, y0, -deep), P(u0, y1, -deep), P(u0, y1, 0), dim(st.col, 0.9), alongV(F, 1));
      K.quad(P(u1, y0, 0), P(u1, y0, -deep), P(u1, y1, -deep), P(u1, y1, 0), dim(st.col, 0.9), alongV(F, -1));
      K.quad(P(u0, y1, 0), P(u1, y1, 0), P(u1, y1, -deep), P(u0, y1, -deep), dim(st.col, 0.8), DOWN);
      if (kind === 'janela' || (q.h.sill || 0) > 0.001) K.quad(P(u0, y0, 0), P(u1, y0, 0), P(u1, y0, -deep), P(u0, y0, -deep), dim(st.col, 0.95), UP);
    });
    if (kind === 'janela') {
      const c = P(q.uc, y0, -t / 2); gw.put(SH.box, R3.mat(K.x0 + c[0], K.y0 + c[1], K.z0 + c[2], F.ax ? 0 : Math.PI / 2, u1 - u0, y1 - y0, 0.02), '#2a3440');
      if (K.lit) { const l = P(q.uc, y0 + (y1 - y0) / 2, -t / 2 + 0.05); K.lit.push([K.x0 + l[0], K.y0 + l[1], K.z0 + l[2], F.o[0], F.o[1]]); }
      winDress(K, F, q, ctx.k++, ops); return;
    }
    // (a door's or an arch's floor through the wall: its threshold, a hair under the inside's)
    if ((q.h.sill || 0) <= 0.001) K.as('plankH', () => K.quad(P(u0, y0 + 0.006, 0), P(u1, y0 + 0.006, 0), P(u1, y0 + 0.006, -t), P(u0, y0 + 0.006, -t), IDARK, UP));
    if (kind === 'vao') K.as(0, () => K.quad(P(u0, y0, -t + 0.005), P(u1, y0, -t + 0.005), P(u1, y1, -t + 0.005), P(u0, y1, -t + 0.005), [26, 22, 20], F.out));
    else leafShut(K, ctx, q, F);
    doorDress(K, ctx, F, q);
  }
  // (the door a hole is the opening of: the plan's, or as the shell says it)
  const doorOf = (S, h) => (S.doors && h.door >= 0 && S.doors[h.door]) || { at: h.at, w: h.w, h: h.h, hinge: h.hinge || 'a', sill: h.sill || 0 };
  // (which side of a door's wall its room is: the plan's first room for the door; else in, away from the side it opens on)
  function roomSide(S, w, d, F) {
    const ax = w.b[0] - w.a[0], az = w.b[1] - w.a[1]; const L = Math.hypot(ax, az) || 1; const nx = -az / L, nz = ax / L;
    const m = S.rooms && d.rooms && S.rooms.find(q => q.id === d.rooms[0]);
    if (m) { const cx = (m.r[0] + m.r[2]) / 2 - (w.a[0] + w.b[0]) / 2, cz = (m.r[1] + m.r[3]) / 2 - (w.a[1] + w.b[1]) / 2; return cx * nx + cz * nz >= 0 ? 1 : -1; }
    return F.o[0] * nx + F.o[1] * nz > 0 ? -1 : 1;
  }
  // how far a leaf stands open: 83°; a home's street door goes on past the square, till it lies at the wall beside it or at the first thing it would touch — a piece, a flight, the place of
  // who sits or sleeps there —: at 83° it hid a third of the room from who stood in the doorway (L-2904s). ps: leafPose's
  const ABRE = 1.45, FECHA = 2.9;
  function abreFolha(plan, b, d, w, ps) {
    const e = plan.entrance; if (!LAR[b.type] || !e || plan.doors[e.door] !== d || d.kind === 'grade' || d.w > 1.5 || (plan.shell && plan.shell.kind === 'round')) return ABRE;
    const lv = w.lv, tx = (w.b[0] - w.a[0]) / (Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1), tz = (w.b[1] - w.a[1]) / (Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1);
    const R = plan.items.filter(i => (i.lv || 0) === lv && i.r && !i.piso && !i.sobre && (i.h || 0) > 0.08 && (i.y || 0) < d.h).map(i => i.r).concat((plan.stairs || []).filter(s => s.lv0 === lv && s.r).map(s => s.r)), pes = (plan.marks || []).filter(k => k.lv === lv).flatMap(k => k.pts || []);
    const W = plan.walls.filter(q => q !== w && q.lv === lv && q.kind !== 'cerca' && (q.h === undefined || q.h > 0.4)).filter(q => { const l = Math.hypot(q.b[0] - q.a[0], q.b[1] - q.a[1]) || 1, o = Math.abs((q.a[0] - w.a[0]) * -tz + (q.a[1] - w.a[1]) * tx); return !(Math.abs((q.b[0] - q.a[0]) * tx + (q.b[1] - q.a[1]) * tz) / l > 0.98 && o < 0.1); }); // (not the wall it hangs in)
    const longe = (q, x, z) => { const dx = q.b[0] - q.a[0], dz = q.b[1] - q.a[1], k = G.clamp(((x - q.a[0]) * dx + (z - q.a[1]) * dz) / (dx * dx + dz * dz || 1), 0, 1); return Math.hypot(x - q.a[0] - dx * k, z - q.a[1] - dz * k) - (q.t || 0.2) / 2; };
    let fim = ABRE; for (let a = ABRE + 0.05; a <= FECHA; a += 0.05) { const th = ps.yaw + ps.swing * a, ux = Math.cos(th), uz = -Math.sin(th);
      for (let q = 0.12; q <= d.w + 0.01; q += 0.08) { const x = ps.hx + ux * q, z = ps.hz + uz * q; if (R.some(r => x > r[0] - 0.03 && x < r[2] + 0.03 && z > r[1] - 0.03 && z < r[3] + 0.03) || pes.some(m => Math.hypot(m.x - x, m.z - z) < 0.2) || W.some(k => longe(k, x, z) < 0.04)) return fim; }
      fim = a; }
    return fim;
  }
  // where a door's leaf hangs, shut: its hinge's foot (lot metres; y up from the plinth's top) and its turn — the inside's own
  // rule (Build3D.interior hangs it there too: the outside's copy and the inside's are one)
  function leafPose(w, d, l, sg) {
    const ax = w.b[0] - w.a[0], az = w.b[1] - w.a[1]; const L = Math.hypot(ax, az) || 1; const tx = ax / L, tz = az / L, nx = -tz, nz = tx;
    const ds = d.hinge === 'b' ? -1 : 1; const sH = d.at - ds * d.w / 2; const off = sg * Math.max(0, w.t / 2 - 0.04);
    const ux = tx * ds, uz = tz * ds;
    return { hx: w.a[0] + tx * sH + nx * off, hz: w.a[1] + tz * sH + nz * off, y: l.y + (d.sill || 0) + FLOOR_UP, yaw: Math.atan2(-uz, ux), swing: (uz * nx * sg - ux * nz * sg) >= 0 ? 1 : -1 };
  }
  function leafShut(K, ctx, q, F) {
    const d = doorOf(ctx.S, q.h); const ps = leafPose(q.w, d, q.l, roomSide(ctx.S, q.w, d, F)); const c = Math.cos(ps.yaw), s = Math.sin(ps.yaw);
    for (const [x, y, z, sx, sy, sz, col, pat] of leafParts(d.w, d.h, pinta(K, (K.P && K.P.door) || '#5a3b25'), ferragemOf(K.b))) K.as(pat, () => K.box(ps.hx + x * c + z * s, ps.y + y, ps.hz - x * s + z * c, sx, sy, sz, col, ps.yaw));
  }
  // the frame of a window at its mouth, as each people makes it — the frame of the people's trim, a sill of stone, a lintel
  // of stone in the stone lands; the grille of the Egyptian, the bars of a Roman street, the Aztec's rolled mat; a box of
  // flowers under some in the classical and the southern towns; shutters open flat on the wall or half shut (the house's id) —
  // but on the walls of a form's body (D-093: the palace, the baths, the library), the god's windows: the frame, the sill and the
  // lintel, no shutters nor flowers (the god paints none on the town's buildings: the thermae's arches with their shutters open
  // ran into one dark band: nine windows of the god's, four in the 3D)
  function winDress(K, F, q, k, ops) {
    const P = K.P, st = K.st; const ww = q.u1 - q.u0, hh = q.y1 - q.y0, py = q.y0; const formed = !!(bodyForm(K.b) || riskForm(K.b));
    const framed = st !== 'nordico' && st !== 'egipcio'; const shut = (st === 'classico' || st === 'grego') && K.b.type !== 'insula' && !formed;
    const tc = pinta(K, st === 'asteca' ? (P.trim2 || P.trim) : (P.trim || '#6b4a30')); const fc = st === 'nordico' ? nordWood(K).dark : calm(tc, 0.75, 0.9);
    const stone = P.base ? P.base[2] : '#a09a8e'; const cut = st === 'grego' ? 'marble' : st === 'romano' ? 'ashlar' : st === 'egipcio' ? 'sandstone' : 'stone';
    const sh2 = pinta(K, st === 'grego' ? (P.trim || '#3f6fb0') : [[86, 104, 70], [104, 74, 50], [70, 92, 104]][Math.floor(K.hv(17) * 3)]), cai = largada(K, 730 + k) ? (K.hv(740 + k) < 0.5 ? -1 : 1) : 0;
    // (a piece dx along the face from the window's middle, dy up from its foot, its middle n out of the face: w2 along, h2 high, d2 deep)
    // (beyond the preset's fine reach a piece a hand deep or less is its front face: its depth is nothing at that distance)
    const fx = (dx, dy, w2, h2, d2, col, n) => { if (!K.fine && d2 <= 0.06) { const f = n + d2 / 2; K.quad(F.P(q.uc + dx - w2 / 2, py + dy, f), F.P(q.uc + dx + w2 / 2, py + dy, f), F.P(q.uc + dx + w2 / 2, py + dy + h2, f), F.P(q.uc + dx - w2 / 2, py + dy + h2, f), col || fc, F.out); return; }
      const c = F.P(q.uc + dx, py + dy, n); K.box(c[0], c[1], c[2], F.ax ? w2 : d2, h2, F.ax ? d2 : w2, col || fc); };
    if (framed || st === 'nordico') K.as('jamb', () => { const fw = st === 'asteca' ? 0.13 : 0.09;
      fx(0, -0.08, ww + 0.2, 0.08, 0.05, fc, 0.025); fx(0, hh, ww + 0.2, 0.09, 0.05, fc, 0.025); fx(-ww / 2 - fw / 2, 0, fw, hh, 0.05, fc, 0.025); fx(ww / 2 + fw / 2, 0, fw, hh, 0.05, fc, 0.025);
      if ((st === 'classico' || st === 'grego') && !(G.Fachada3D && G.Fachada3D.nua(K.b))) fx(0, 0, 0.05, hh, 0.04, fc, -0.03); }); // (a noble front has a lattice of its own: L-2550)
    const po = portal(K), viga = mixc(PAU, CRUA, 0.6), rico = po > 1; // (of the poorest, the sill is a board and the lintel a beam)
    if (st !== 'nordico') K.as(rico ? cut : 'beam', () => fx(0, rico ? -0.14 : -0.13, ww + (rico ? 0.3 : 0.18), rico ? 0.08 : 0.05, rico ? 0.2 : 0.14, rico ? stone : viga, 0.06));
    if (st === 'romano' || st === 'grego' || st === 'egipcio') K.as(!rico ? 'beam' : st === 'egipcio' ? 'stucco' : cut, () => fx(0, hh + 0.09, ww + (rico ? 0.34 : 0.26), rico ? 0.12 : 0.09, 0.08, !rico ? viga : st === 'egipcio' ? pinta(K, P.trim || '#b8452f', P.wl) : stone, 0.04));
    const r = K.hv(130 + k);
    if (st === 'egipcio') K.as('beam', () => { for (const e of [-0.22, 0, 0.22]) fx(e * ww, 0, 0.035, hh, 0.04, '#5a4430', -0.03); });
    // (the bars of a jail's windows, three up and one across — the god's —; now and then a Roman street's grille)
    const gr = grade(K);
    if (K.b.type === 'cadeia') K.as(gr.pat, () => { for (const e of [-0.25, 0, 0.25]) fx(e * ww, 0, 0.03 * gr.k, hh, 0.04, gr.col, -0.03); fx(0, hh * 0.5, ww, 0.03 * gr.k, 0.03, gr.col, -0.03); });
    else if (st === 'romano' && K.fine && r < 0.45) K.as(gr.pat, () => { for (const e of [-0.25, 0.25]) fx(e * ww, 0, 0.025 * gr.k, hh, 0.04, gr.col, -0.03); fx(0, hh * 0.5, ww, 0.025 * gr.k, 0.03, gr.col, -0.03); });
    if (st === 'asteca' && K.fine && r < 0.4) K.as('wicker', () => fx(0, hh - 0.16, ww + 0.04, 0.16, 0.16, [176, 150, 98], 0.09));
    if (K.fine && !formed && (st === 'classico' || st === 'grego' || st === 'romano') && K.b.type !== 'cadeia' && K.hv(120 + k) < 0.32 && hh < 1.4) {
      K.as('jamb', () => fx(0, -0.36, ww + 0.08, 0.2, 0.2, dim(fc, 0.9), 0.12));
      fx(0, -0.17, ww + 0.03, 0.022, 0.15, TERRA_VASO, 0.12); flores(K, (a, d) => F.P(q.uc + a, py - 0.155, 0.12 + d), ww, k);
    }
    const sh = K.b.type === 'cadeia' || formed ? false : shut ? (st === 'grego' ? r < 0.78 : true) : (st === 'romano' && K.b.type !== 'insula' && r >= 0.45 && r < 0.75) || (st === 'nordico' && r < 0.6);
    // (opened flat on the wall only where both leaves lie on it, clear of the face's other openings and their frames — beside a
    // door one lay over its post and into its opening, L-571 —: shut over the window there)
    const reach = ww + 0.13; const clear = q.uc - reach >= F.u0 && q.uc + reach <= F.u1 && !(ops || []).some(o => o !== q && o.u0 - 0.17 < q.uc + reach && o.u1 + 0.17 > q.uc - reach && o.y0 < q.y1 && o.y1 > q.y0);
    // (the shutters folded back flat on the wall where both leaves fit — by day the sun and the sky come in through the opening, and
    // the light of the room the light is baked from goes out of it: never shut over it, D-704)
    if (sh && clear) K.as(st === 'nordico' ? 'plankV' : 'painted', () => { const sc = st === 'nordico' ? nordWood(K).dark : sh2;
      for (const s2 of [-1, 1]) if (s2 !== cai) fx(s2 * (ww / 2 + 0.1 + ww / 4 + 0.03), 0, ww * 0.5, hh, 0.04, sc, 0.03); });
  }
  // the frame of a door at its mouth, as each people makes it — the posts and the lintel (of stone in the stone lands), the
  // classical porch now and then, the Roman's pediment, the Greek's light over it, the Aztec's bands, the north's portal —
  // and the step down to the ground before it (a raised door has the shell's steps)
  function doorDress(K, ctx, F, q) {
    const P = K.P, st = K.st; const dw = q.u1 - q.u0, dh = q.y1 - q.y0, y = q.y0;
    const bx = (a, yy, n, wa, hy, wn, col) => { const c = F.P(q.uc + a, yy, n); K.box(c[0], c[1], c[2], F.ax ? wa : wn, hy, F.ax ? wn : wa, col); };
    const tr = pinta(K, P.trim || '#6b4a30'), po = portal(K); const stone = P.base ? P.base[2] : '#a09a8e'; const cut = st === 'grego' ? 'marble' : st === 'romano' ? 'ashlar' : st === 'egipcio' ? 'sandstone' : 'stone';
    // (a noble front has its own portal: no plain posts, lintel or little gable over it — L-2573)
    if (G.Fachada3D && G.Fachada3D.nua(K.b)) { /* the front's */ } else if (st === 'nordico') { const wd = nordWood(K).dark; K.as('beam', () => { for (const s2 of [-1, 1]) bx(s2 * (dw / 2 + 0.08), y, 0.06, 0.16, dh + 0.1, 0.12, wd); bx(0, y + dh, 0.07, dw + 0.4, 0.18, 0.14, wd); }); }
    else {
      const sl = po > 1 && (st === 'romano' || st === 'grego' || st === 'egipcio' || st === 'asteca');
      K.as('beam', () => { for (const s2 of [-1, 1]) bx(s2 * (dw / 2 + 0.07), y, 0.07, 0.14, dh, 0.14, tr); });
      if (!(K.fine && tijoloOf(K.b) === 'tijolo' && tijoloVisto(K))) K.as(sl ? (st === 'asteca' ? 'stucco' : cut) : 'beam', () => bx(0, y + dh, 0.08, dw + 0.42, 0.2, 0.18, sl ? (st === 'asteca' ? tr : stone) : tr)); // (none where the brick makes its flat arch over the door: tijolos)
      if (st === 'classico' && po > 1 && y < 0.3 && K.hv(26) < 0.6 && q.y1 + 0.9 < ctx.eave) { const D2 = (a, yy, n) => F.P(q.uc + a, yy, n); const yb = y + dh + 0.36, dep = 0.62, wdt = dw + 0.7;
        K.as('beam', () => { for (const s2 of [-1, 1]) K.bar(D2(s2 * (wdt / 2 - 0.1), yb - 0.45, 0.03), D2(s2 * (wdt / 2 - 0.1), yb + 0.02, dep - 0.08), [0, 0.07, 0], F.ax ? [0.06, 0, 0] : [0, 0, 0.06], tr); bx(0, yb - 0.03, dep / 2, wdt - 0.1, 0.03, dep, dim(tr, 0.8)); });
        const c0 = D2(0, yb, dep / 2); K.as('tile', () => K.gable(c0[0], c0[1], c0[2], F.ax ? wdt : dep + 0.1, 0.4, F.ax ? dep + 0.1 : wdt, (P.roof && P.roof[1]) || '#94452d', F.ax)); }
      if (st === 'romano' && po > 2) K.as('stone', () => { for (const s2 of [-1, 1]) { const a = s2 * (dw / 2 + 0.28); const A = F.P(q.uc + a, y + dh + 0.22, 0.13), B = F.P(q.uc, y + dh + 0.58, 0.13); const da = -a, dy = 0.36, l = Math.hypot(da, dy);
        K.bar(A, B, [F.ax ? -dy / l * 0.12 : 0, da / l * 0.12, F.ax ? 0 : -dy / l * 0.12], [F.o[0] * 0.12, 0, F.o[1] * 0.12], stone); } });
      if (st === 'grego' && po > 1 && ctx.gw && q.y1 + 0.5 < ctx.eave) { const c = F.P(q.uc, y + dh + 0.24, 0.03), a = dw * 0.36; ctx.gw.put(SH.box, R3.mat(K.x0 + c[0], K.y0 + c[1], K.z0 + c[2], F.ax ? 0 : Math.PI / 2, a * 2, 0.2, 0.05), '#2a3440');
        if (K.fine) K.as('jamb', () => { for (const s2 of [-1, 1]) { bx(s2 * (a + 0.03), y + dh + 0.2, 0.05, 0.07, 0.28, 0.1, tr); bx(0, y + dh + (s2 < 0 ? 0.19 : 0.43), 0.05, a * 2, 0.06, 0.1, tr); } for (const e of [-0.5, 0, 0.5]) bx(e * a, y + dh + 0.24, 0.058, 0.035, 0.2, 0.03, tr); }); } // (a light over the door: a hole in its frame, with its bars of wood — bare, it hung there as a black board)
      if (st === 'asteca' && po > 1) K.as('stucco', () => { bx(0, y + dh + 0.2, 0.1, dw + 0.7, 0.14, 0.2, pinta(K, P.trim2 || '#2fae8f', P.wl)); if (po > 2) bx(0, y + dh + 0.34, 0.1, dw + 0.25, 0.1, 0.2, pinta(K, P.trim || '#b33a2a', P.wl)); });
    }
    // (the step: down to the ground before the door — no further out than a hand past the lot): Space's reckoning, the one the
    // feet go up (Space.doorFlight; L-163)
    // (none where the door opens onto its yard — the plan's storey at the floor's own height: no step there, B2d)
    const fy = F.P(q.uc, 0, 0.5), Yr = ctx.S.shell.yard && ctx.S.shell.yard.r; const toYard = !!Yr && fy[0] > Yr[0] && fy[0] < Yr[2] && fy[2] > Yr[1] && fy[2] < Yr[3];
    const fl = toYard ? null : G.Space.doorFlight(K.b, ctx.S.shell, { w: K.w, d: K.d }, q.w, q.h, q.l.y, ctx.raised);
    if (fl) { layFlight(K, fl, stone); if (fl.cut && K.body && K.body.door && K.body.door.side === fl.F.sd) K.body.door.cut = fl.cut; }
  }
  // the people's dressing of a side: the socle at its foot, the bands of its storeys, the cornice under the eaves (none under
  // a flat roof: its own top), the timbers of a half-timbered storey, the north's corner posts, sill and plate — all of it a
  // hand out of the face, broken where an opening is
  function dressSide(K, ctx, F, ws, ops, ya, yb, main, covers) {
    const P = K.P, st = K.st; const S = ctx.S; const wc = outStuff(K, S, null).col; const tr = pinta(K, P.trim || '#6b4a30'), po = portal(K), muro = c => pinta(K, c, P.wl); // (muro: a band brushed on the wall itself, earth on lime)
    const gaps = ops.map(q => [q.u0 - 0.03, q.y0, q.u1 + 0.03, q.y1]).concat(covers || []);
    const band = (y0, hy, d, col, pat, pad) => { if (y0 + hy <= ya + 1e-3 || y0 >= yb) return; const spans = cutRect([F.u0 - pad, Math.max(ya, y0), F.u1 + pad, Math.min(yb, y0 + hy)], gaps);
      K.as(pat, () => { for (const r of spans) { if (r[2] - r[0] < 0.04 || r[3] - r[1] < 0.01) continue;
        if (!K.fine && d <= 0.07) { const f = d - 0.01; K.quad(F.P(r[0], r[1], f), F.P(r[2], r[1], f), F.P(r[2], r[3], f), F.P(r[0], r[3], f), col, F.out); continue; }
        const c = F.P((r[0] + r[2]) / 2, r[1], d / 2 - 0.01); K.box(c[0], c[1], c[2], F.ax ? r[2] - r[0] : d, r[3] - r[1], F.ax ? d : r[2] - r[0], col); } }); };
    const base = P.base || ['#8a8478', '#6f6a60', '#a09a8e']; const frameAll = ws.length && ws.every(w => outStuff(K, S, w).frame);
    if (st === 'nordico') {
      const wd = nordWood(K).dark;
      band(ya, 0.2, 0.06, dim(wd, 0.92), 'beam', 0.06); band(yb - 0.2, 0.2, 0.05, wd, 'beam', 0.05);
      if (main) K.as('beam', () => { for (const u of [F.u0, F.u1]) { const c = F.P(u, ya, 0.03); K.box(c[0], c[1], c[2], 0.2, yb - ya, 0.2, wd); } });
      if (main && K.fine && largada(K, 750 + 'NESW'.indexOf(F.sd))) { const w2 = 0.19, h2 = Math.min(1.5, yb - ya - 0.7), y0 = ya + 0.3, u = [0.24, 0.76, 0.5, 0.12, 0.88].map(f => F.u0 + (F.u1 - F.u0) * f).find(a => a > F.u0 + 0.35 && a < F.u1 - 0.35 && !ops.some(q => q.u0 < a + 0.4 && q.u1 > a - 0.4)); // (a board gone, two slats nailed over the gap)
        if (u !== undefined && h2 > 0.6) { K.as('beam', () => K.quad(F.P(u - w2 / 2, y0, 0.012), F.P(u + w2 / 2, y0, 0.012), F.P(u + w2 / 2, y0 + h2, 0.012), F.P(u - w2 / 2, y0 + h2, 0.012), dim(wd, 0.34), F.out)); K.as('plankH', () => { for (const [f, r] of [[0.24, 0.05], [0.7, -0.06]]) { const A = F.P(u - 0.24, y0 + h2 * f - r, 0.03), B = F.P(u + 0.24, y0 + h2 * f + r, 0.03); K.bar(A, B, [0, 0.11, 0], [F.o[0] * 0.03, 0, F.o[1] * 0.03], [150, 124, 90]); } }); } }
    } else if (main && tijoloVisto(K)) band(ya, 0.42, 0.04, tijoloVisto(K), 'brick', 0.04); // (the foot of the wall in the brick the work took in the place of its stone)
    else if (!frameAll && (st === 'grego' || st === 'romano' || st === 'classico')) band(ya, 0.42, 0.04, base[1], po > 1 && (stuff(K.b).base === 'marble' || stuff(K.b).base === 'ashlar') ? stuff(K.b).base : 'stone', 0.04);
    else if (st === 'egipcio') band(ya, po > 1 ? 0.36 : 0.24, 0.05, po > 1 ? base[1] || '#cdb98f' : dim(wc, 0.8), po > 1 ? 'sandstone' : 'mud', 0.05);
    else if (st === 'asteca') { band(ya, 0.5, 0.03, muro(P.trim2 || '#2fae8f'), 'stucco', 0.03); if (po > 1) band(ya + 0.5, 0.08, 0.025, muro(P.trim || '#b33a2a'), 'stucco', 0.025); }
    // (the bands of the storeys over the first)
    for (const l of [...new Set(ws.map(w => w.lv))].map(v => ctx.byLv.get(v)).filter(l => l && l !== ctx.l0 && l.y > ya + 0.5)) {
      const yj = l.y - (l.slab || 0);
      if (st === 'grego' || st === 'romano') band(yj - 0.06, 0.16, 0.05, dim(wc, 0.86), outStuff(K, S, null).pat, 0.05);
      else if (st === 'asteca') band(yj - 0.04, 0.24, 0.05, muro(P.trim || '#b33a2a'), 'stucco', 0.05);
      else band(yj - 0.06, 0.24, 0.07, st === 'nordico' ? nordWood(K).dark : tr, 'beam', 0.07);
    }
    // (the cornice under the eaves of a pitched roof)
    if (main && !ctx.flat) {
      if (po < 2 && st !== 'nordico' && st !== 'classico') band(yb - 0.13, 0.13, 0.05, st === 'egipcio' ? dim(wc, 0.88) : tr, st === 'egipcio' ? 'mud' : 'beam', 0.05); // (of the poorest, the plate the rafters stand on, and no cornice cut of stone)
      else if (st === 'romano' || st === 'grego') { const cs = base[2]; const cp = st === 'grego' ? 'marble' : 'ashlar'; band(yb - 0.24, 0.13, 0.06, cs, cp, 0.06); band(yb - 0.11, 0.11, 0.14, dim(cs, 0.95), cp, 0.14); }
      else if (st !== 'nordico') band(yb - 0.2, 0.2, 0.06, st === 'egipcio' ? muro(P.trim || '#b8452f') : tr, st === 'egipcio' ? 'stucco' : 'beam', 0.06);
    }
    // (the half-timber: posts at the ends and by each opening, the sill and the plate of each storey, a brace in each wide panel)
    for (const [b0, b1, sf] of stuffBands(K, ctx, ws, ya, yb)) {
      if (!sf.frame) continue; const wt = mixc(tr, [74, 52, 36], 0.25); const t = 0.15, pr = 0.035; const inB = ops.filter(q => q.y1 > b0 + 0.05 && q.y0 < b1 - 0.05);
      const post = (u, y0, y1) => { const c = F.P(u, y0, pr / 2); K.box(c[0], c[1], c[2], F.ax ? t : pr, y1 - y0, F.ax ? pr : t, wt); };
      const rail = (y0, hy) => { for (const r of cutRect([F.u0, y0, F.u1, y0 + hy], inB.map(q => [q.u0 - 0.02, q.y0, q.u1 + 0.02, q.y1]))) { const c = F.P((r[0] + r[2]) / 2, r[1], pr / 2); K.box(c[0], c[1], c[2], F.ax ? r[2] - r[0] : pr, r[3] - r[1], F.ax ? pr : r[2] - r[0], wt); } };
      K.as('beam', () => {
        rail(b0 + 0.02, t); rail(b1 - 0.14, 0.12);
        const posts = [F.u0 + t / 2, F.u1 - t / 2]; for (const q of inB) posts.push(q.u0 - t / 2 - 0.02, q.u1 + t / 2 + 0.02); posts.sort((a, b) => a - b);
        for (const u of posts) post(u, b0 + 0.02, b1 - 0.02);
        for (let k = 0; k + 1 < posts.length; k++) { const a = posts[k] + t / 2, c = posts[k + 1] - t / 2; if (c - a < 1.0 || inB.some(q => q.u0 < c && q.u1 > a)) continue;
          const A = F.P(a + 0.06, b0 + 0.18, pr / 2), B = F.P(c - 0.06, b1 - 0.16, pr / 2); const du = c - a - 0.12, dy = b1 - b0 - 0.34, l = Math.hypot(du, dy);
          K.bar(A, B, [F.ax ? -dy / l * t : 0, du / l * t, F.ax ? 0 : -dy / l * t], [F.o[0] * pr, 0, F.o[1] * pr], wt); }
      });
    }
  }
  // the posts of a raised floor: from the ground to the floor's underside at its corners and along its sides, the boards
  // under it
  function stilts(K, ctx, R) {
    K.footed = true; const y = ctx.foot; const wd = K.st === 'nordico' ? nordWood(K).dark : [106, 80, 56];
    K.as('plankH', () => flatQ(K, R, y, dim(wd, 0.8), -1));
    K.as('beam', () => { for (const sd of ['N', 'S', 'E', 'W']) { const F = rside(R, sd); const len = F.u1 - F.u0; const n = Math.max(1, Math.round(len / 1.5));
      for (let k = 0; k <= n; k++) { if ((sd === 'E' || sd === 'W') && (k === 0 || k === n)) continue; const c = F.P(F.u0 + 0.12 + (len - 0.24) * k / n, 0, -0.12); const gy = K.gy(c[0], c[2]) - 0.25; K.box(c[0], gy, c[2], 0.2, y - gy, 0.2, wd); } } });
  }
  // an annex against a side of the shell: which side, its own sides out, and its lean-to — from its walls' top at the far
  // side up to the house's wall, under the windows over it
  function leanOf(ctx, a) {
    const R = ctx.S.shell.r, r = a.r; let on = null;
    if (Math.abs(r[2] - R[0]) < 0.03) on = 'W'; else if (Math.abs(r[0] - R[2]) < 0.03) on = 'E'; else if (Math.abs(r[3] - R[1]) < 0.03) on = 'N'; else if (Math.abs(r[1] - R[3]) < 0.03) on = 'S';
    if (!on) return null; const opp = { W: 'E', E: 'W', N: 'S', S: 'N' }; const ax = on === 'N' || on === 'S';
    const depth = ax ? r[3] - r[1] : r[2] - r[0]; const Fh = rside(R, on);
    // (the house's windows over the annex: the lean-to stays under them)
    let lim = ctx.eave; for (const h of ctx.S.holes) { const w = ctx.S.byId.get(h.wall); if (!w || !wallOn(w, Fh)) continue; const l = ctx.byLv.get(w.lv); if (l && l.y + (h.sill || 0) > a.h + 0.1) lim = Math.min(lim, l.y + (h.sill || 0) - 0.12); }
    const hi = Math.max(a.h + 0.15, Math.min(a.h + depth * 0.5, lim, ctx.eave - 0.05));
    return { a, on, free: ['N', 'E', 'S', 'W'].filter(sd => sd !== opp[on]), u0: ax ? r[0] : r[1], u1: ax ? r[2] : r[3], hi, depth, Fh };
  }
  function leanRoof(K, ctx, ln) {
    const P = K.P, a = ln.a, Fh = ln.Fh; const nord = K.st === 'nordico'; const st = stuff(K.b);
    // (the peoples of the flat roofs lay reeds on their lean-tos; the others their own tiles, straw, turf)
    const pat = nord ? 'turf' : a.roof === 'palha' || st.tile === 'thatch' || st.tile === 'mud' ? 'thatch' : st.tile; const col = nord ? turfTone(K).grass : pat === 'thatch' ? ((P.thatch && P.thatch[0]) || '#c8a85a') : (P.roof && P.roof[0]) || '#b85a3c';
    const ov = 0.3, T = pat === 'thatch' ? 0.25 : 0.12; const yAt = n => ln.hi + (a.h - ln.hi) * (n / ln.depth);
    const u0 = ln.u0 - ov, u1 = ln.u1 + ov, n1 = ln.depth + ov; const Q = (u, n, dy) => Fh.P(u, yAt(n) + dy, n);
    const up = [0, 1, 0]; const und = dim('#6a5038', 0.78);
    K.as(pat, () => { K.quad(Q(u0, 0, T), Q(u1, 0, T), Q(u1, n1, T), Q(u0, n1, T), col, up);
      K.quad(Q(u0, n1, 0), Q(u1, n1, 0), Q(u1, n1, T), Q(u0, n1, T), dim(col, 0.7), Fh.out);
      for (const [u, s] of [[u0, -1], [u1, 1]]) K.quad(Q(u, 0, 0), Q(u, n1, 0), Q(u, n1, T), Q(u, 0, T), dim(col, 0.75), alongV(Fh, s)); });
    K.as('plankH', () => K.quad(Q(u0, 0, 0), Q(u1, 0, 0), Q(u1, n1, 0), Q(u0, n1, 0), und, DOWN));
    // (its cheeks: the wall's stuff closing the slope over the annex's end walls)
    const sf = outStuff(K, ctx.S, ctx.S.walls.find(w => w.lv === (a.lv || 0) && w.outer && !wallOn(w, rside(ctx.S.shell.r, ln.on))) || null);
    K.as(sf.pat, () => { for (const [u, s] of [[ln.u0, -1], [ln.u1, 1]]) K.tri(Fh.P(u, a.h, 0), Fh.P(u, a.h, ln.depth), Fh.P(u, ln.hi, 0), sf.col, alongV(Fh, s)); });
  }
  // the court's sides, plain, from its floor to the roof's underside over them (their openings are the inside's), and its
  // floor — a hair under the inside's
  // (o: from y0 — the court's floor — up to top(x, z) — the roof's underside, else —; none on the sides open — courtOpen —; no
  // floor of its own where floor is false)
  function courtSides(K, ctx, c, o) {
    o = o || {}; const S = ctx.S; const st = outStuff(K, S, null); const yT = o.top || ((x, z) => roofUnder(ctx, x, z)); const y0 = o.y0 || 0; const ni = o.inset || 0;
    for (const sd of ['N', 'E', 'S', 'W']) {
      if (o.open && o.open[sd]) continue;
      const F = rside(c, sd); const inF = { ax: F.ax, o: [-F.o[0], -F.o[1]], out: [-F.o[0], 0, -F.o[1]], P: (u, y, n) => F.P(u, y, -n) }; const n = Math.max(1, Math.ceil((F.u1 - F.u0) / 0.5));
      K.as(st.pat, () => { for (let k = 0; k < n; k++) { const a = F.u0 + (F.u1 - F.u0) * k / n, b2 = F.u0 + (F.u1 - F.u0) * (k + 1) / n; const pa = F.P(a, 0, 0), pb = F.P(b2, 0, 0);
        K.quad(inF.P(a, y0, ni), inF.P(b2, y0, ni), inF.P(b2, yT(pb[0], pb[2]), ni), inF.P(a, yT(pa[0], pa[2]), ni), st.col, inF.out); } });
    }
    if (o.floor !== false) K.as(K.st === 'grego' || K.st === 'romano' ? 'slab' : 'soil', () => flatQ(K, c, y0 + 0.004, K.st === 'grego' || K.st === 'romano' ? [170, 158, 140] : [140, 118, 90], 1));
  }
  // (the sides of a shell its court comes out to — the palace of six's court, open to its front: no wall across it there —, each
  // with the court's run along it)
  function courtOpen(R, c) {
    const out = {}; const m = 0.06;
    if (Math.abs(c[1] - R[1]) < m) out.N = [c[0], c[2]]; if (Math.abs(c[3] - R[3]) < m) out.S = [c[0], c[2]];
    if (Math.abs(c[0] - R[0]) < m) out.W = [c[1], c[3]]; if (Math.abs(c[2] - R[2]) < m) out.E = [c[1], c[3]];
    return out;
  }
  // (what of a palace's form its shell draws, or is laid otherwise — shellHouse: its wings are the shell's walls, the windows and
  // the doors on their outer faces the plan's; the windows on the court's faces painted; the bands round each wing only on the
  // outer faces and the court's; the cornices' undersides only out of the wings — over the rooms the ceiling is the inside's —;
  // the pavings a finger over the podium), in the form's frame
  // (a temple's pieces inside its cella as elements of its form, in its frame — the papyrus columns, a round one, the posts of
  // a hall of staves —, once a risk: Build3D.interior draws them)
  const innerMemo = new WeakMap();
  function innerEls(R) {
    let out = innerMemo.get(R); if (out) return out; out = [];
    for (const p of R.pieces || []) { if (!p.inner) continue; const c = [(p.r[0] + p.r[2]) / 2, (p.r[1] + p.r[3]) / 2], rr = p.rc || Math.min(p.r[2] - p.r[0], p.r[3] - p.r[1]) / 2;
      if (p.k === 'papiro' || p.k === 'coluna') out.push({ k: 'colunata', pts: [c], r: rr, y0: R.Hp, y1: R.Hp + p.h, cor: ['col0', 'col1'], papiro: p.k === 'papiro' ? { h: 1.0, r: 0.9, cor: 'acc2' } : undefined });
      else if (p.k === 'esteio') out.push({ k: 'coluna', c, r: rr, lados: 8, y0: R.Hp, y1: R.Hp + p.h, cor: ['wr'], mat: 'beam' });
      else out.push({ k: 'bloco', r: p.r, y0: R.Hp, y1: R.Hp + p.h, cor: ['wl', 'wr', 'top'], mat: 'parede' });
    }
    innerMemo.set(R, out); return out;
  }
  B3.innerEls = innerEls; // (for the proofs)
  const riskSkips = new WeakMap();
  function riskSkip(F) {
    let f = riskSkips.get(F); if (f) return f;
    const R = riskOf(F); const B = R.B, C = R.C; const near = (x, a) => Math.abs(x - a) < 0.05;
    const wings = F.els.filter(e => e.ala).map(e => e.r);
    const outer = q => { const at = q.em !== undefined ? q.em : q.v; return q.na === 'frente' ? near(at, B[3]) : q.na === 'fundo' ? near(at, B[1]) : q.na === 'direita' ? near(at, B[2]) : q.na === 'esquerda' ? near(at, B[0]) : false; };
    // (a temple's: its cella's block the shell's walls, and the doors on them the shell's — the Greek's portal, at the back of its
    // porch, the form's painted till the inside is drawn; the pylon's gate the form's, as the leaf the inside turns —; the pavings
    // a finger over the platform; the undersides of what lies on the cella — the entablature over the columns, the Egyptian's
    // cornice — only out of its closed part: over the porch the ceiling, over the nave the inside's; the hof's tower down into
    // its roof's slopes, standing on them — the form's foot, a metre under the ridge, stood clear of them at its sides)
    if (templeOf(F)) {
      const top = R.Hp + R.Hw, over = q => q.r[0] <= B[0] + 0.01 && q.r[1] <= B[1] + 0.01 && q.r[2] >= B[2] - 0.01 && q.r[3] >= B[3] - 0.01;
      const closed = R.GR && R.vF !== undefined ? [B[0], B[1], B[2], R.vF + R.t / 2] : B; const roof = F.els.find(e => e.k === 'telhado');
      f = q => {
        if (cellaEl(R, q)) return true;
        if (q.k === 'porta') return !q.portao && outer(q);
        // (the windows the form paints on the shell's walls — the great baths', forma-termas.js; the grand library's,
        // forma-saber.js —: the shell's own, with the plan's openings; those over the eaves — a clerestory's — the form's)
        if (q.k === 'janelas') return outer(q) && q.y0 < top - 0.01;
        if (q.piso) return Object.assign({}, q, { y1: q.y0 + 0.004 });
        if (q.k === 'bloco' && over(q) && ((R.Hc && Math.abs(q.y0 - (R.Hp + R.Hc)) < 0.01) || Math.abs(q.y0 - top) < 0.01)) return Object.assign({}, q, { sob: [closed] });
        if (q.k === 'bloco' && roof && q.y0 > top + 0.5 && q.r[0] >= B[0] && q.r[2] <= B[2] && q.r[1] >= B[1] && q.r[3] <= B[3]) {
          const a = roof.ao === 'u' ? 1 : 0; const half = (roof.r[a + 2] - roof.r[a]) / 2 + (roof.ov || 0), s = (q.r[a + 2] - q.r[a]) / 2;
          return Object.assign({}, q, { y0: Math.min(q.y0, roof.y1 - (roof.y1 - roof.y0) * s / half - 0.05), sob: [q.r] }); }
        return false;
      };
      riskSkips.set(F, f); return f;
    }
    // (a wing's sides that face out — on the block's outline — or onto the court — on its outline, within it —: [a, b, out])
    const faces = r => { const out = []; const add = (a, b2, n) => { if (Math.hypot(b2[0] - a[0], b2[1] - a[1]) > 0.05) out.push([a, b2, n]); };
      const span = (lo, hi, c0, c1) => [Math.max(lo, c0), Math.min(hi, c1)];
      if (near(r[0], B[0])) add([r[0], r[1]], [r[0], r[3]], [-1, 0]); else if (near(r[0], C[2])) { const [a, b2] = span(r[1], r[3], C[1], C[3]); if (b2 > a) add([r[0], a], [r[0], b2], [-1, 0]); }
      if (near(r[2], B[2])) add([r[2], r[1]], [r[2], r[3]], [1, 0]); else if (near(r[2], C[0])) { const [a, b2] = span(r[1], r[3], C[1], C[3]); if (b2 > a) add([r[2], a], [r[2], b2], [1, 0]); }
      if (near(r[1], B[1])) add([r[0], r[1]], [r[2], r[1]], [0, -1]); else if (near(r[1], C[3])) { const [a, b2] = span(r[0], r[2], C[0], C[2]); if (b2 > a) add([a, r[1]], [b2, r[1]], [0, -1]); }
      if (near(r[3], B[3])) add([r[0], r[3]], [r[2], r[3]], [0, 1]); else if (near(r[3], C[1])) { const [a, b2] = span(r[0], r[2], C[0], C[2]); if (b2 > a) add([a, r[3]], [b2, r[3]], [0, 1]); }
      return out; };
    f = q => {
      if (q.ala) return true;
      if (q.lanterna) return false; // (the lantern on the ridge, whole: D-1245)
      if (q.k === 'porta' && q.portao) return false; // (the gate it paints shut — the court's front's, the court of honour's —: its own, where the inside's leaf turns: B3.cuts, T-461)
      if (q.k === 'janelas' || q.k === 'porta') return outer(q) ? true : q.k === 'janelas' ? Object.assign({}, q, { tinta: '#2a3440' }) : false;
      if (q.piso) return Object.assign({}, q, { y1: q.y0 + 0.004 });
      if (q.k === 'faixa') return Object.assign({}, q, { lados: faces(q.r) });
      if (q.k === 'bloco' && Math.abs(q.y0 - R.eave) < 0.01 && wings.some(w => q.r[0] <= w[0] && q.r[1] <= w[1] && q.r[2] >= w[2] && q.r[3] >= w[3])) return Object.assign({}, q, { sob: wings, topCut: R.lanterna && inRect(q.r, (R.lanterna.r[0] + R.lanterna.r[2]) / 2, (R.lanterna.r[1] + R.lanterna.r[3]) / 2) ? R.lanterna.r : undefined }); // (the cornice's top open under the lantern)
      return false;
    };
    riskSkips.set(F, f); return f;
  }
  // (the roof over a point of the shell — Interiors' roofY in the lot's frame: from the eaves at the walls to the ridge, the
  // hip's ends, the overhang beyond the walls going on down; flat: the eaves)
  function roofUnder(ctx, x, z) {
    const sh = ctx.S.shell, R = sh.r, Rf = sh.roof || {}; const rise = Rf.h || 0; if (ctx.flat || !rise) return ctx.eave;
    const ax = Rf.along !== 'z'; const um = ax ? (R[0] + R[2]) / 2 : (R[1] + R[3]) / 2, vm = ax ? (R[1] + R[3]) / 2 : (R[0] + R[2]) / 2, hu = ax ? (R[2] - R[0]) / 2 : (R[3] - R[1]) / 2, hv = ax ? (R[3] - R[1]) / 2 : (R[2] - R[0]) / 2;
    const u = ax ? x : z, v = ax ? z : x; const across = Math.abs(v - vm) / hv; const end = Rf.kind === 'quatro-aguas' ? (Math.abs(u - um) - (hu - hv)) / hv : -1;
    return ctx.eave + rise * (1 - Math.max(across, end));
  }
  // a pitched roof open over a court: its slopes as the shell has them (roofUnder), a field of points round the court — tiles,
  // turf, straw by the people —, its edges at the eaves and at the court, the boards under the eaves; the sides' tops under it
  function courtRoof(K, ctx, rk) {
    const S = ctx.S, sh = S.shell, R = sh.r, c = sh.court, P = K.P; const ov = 0.42; const st = stuff(K.b);
    const pat = rk === 'turf' ? 'turf' : rk === 'thatch' ? 'thatch' : st.tile === 'mud' ? 'tile' : st.tile; const T = rk === 'thatch' ? 0.4 : rk === 'turf' ? 0.26 : 0.16;
    const col = rk === 'thatch' ? ((P.thatch && P.thatch[0]) || '#c8a85a') : rk === 'turf' ? turfTone(K).grass : (P.roof && P.roof[0]) || '#b85a3c';
    const E = [R[0] - ov, R[1] - ov, R[2] + ov, R[3] + ov]; const H = (x, z) => roofUnder(ctx, x, z) + 0.002;
    // (the grid's lines: every 0.5 m, and the court's edges and the walls' — so no cell straddles them)
    const lines = (a0, a1, extra) => { const s = new Set(); const n = Math.ceil((a1 - a0) / 0.5); for (let k = 0; k <= n; k++) s.add(+(a0 + (a1 - a0) * k / n).toFixed(4)); for (const e of extra) if (e > a0 && e < a1) s.add(+e.toFixed(4)); return [...s].sort((a, b) => a - b); };
    const xs = lines(E[0], E[2], [c[0], c[2], R[0], R[2], (R[0] + R[2]) / 2]), zs = lines(E[1], E[3], [c[1], c[3], R[1], R[3], (R[1] + R[3]) / 2]);
    const lo = dim(col, 0.62); const und = dim('#6a5038', 0.78);
    K.as(pat, () => { for (let j = 0; j + 1 < zs.length; j++) for (let i = 0; i + 1 < xs.length; i++) {
      const x0 = xs[i], x1 = xs[i + 1], z0 = zs[j], z1 = zs[j + 1]; const mx = (x0 + x1) / 2, mz = (z0 + z1) / 2; if (inRect(c, mx, mz)) continue;
      const A = [x0, H(x0, z0) + T, z0], B = [x1, H(x1, z0) + T, z0], C2 = [x1, H(x1, z1) + T, z1], D = [x0, H(x0, z1) + T, z1]; K.quad(A, B, C2, D, col, UP); } });
    // (the eaves' edges, the court's edges: the thickness of the roof)
    const edge = (p0, p1, out) => K.quad([p0[0], H(p0[0], p0[1]), p0[1]], [p1[0], H(p1[0], p1[1]), p1[1]], [p1[0], H(p1[0], p1[1]) + T, p1[1]], [p0[0], H(p0[0], p0[1]) + T, p0[1]], lo, out);
    K.as(pat, () => { for (const [ys, fix, out, ax] of [[xs, E[1], [0, 0, -1], 1], [xs, E[3], [0, 0, 1], 1], [zs, E[0], [-1, 0, 0], 0], [zs, E[2], [1, 0, 0], 0]]) for (let k = 0; k + 1 < ys.length; k++) edge(ax ? [ys[k], fix] : [fix, ys[k]], ax ? [ys[k + 1], fix] : [fix, ys[k + 1]], out);
      for (const [ys, fix, out, ax, lim] of [[xs, c[1], [0, 0, 1], 1, [c[0], c[2]]], [xs, c[3], [0, 0, -1], 1, [c[0], c[2]]], [zs, c[0], [1, 0, 0], 0, [c[1], c[3]]], [zs, c[2], [-1, 0, 0], 0, [c[1], c[3]]]])
        for (let k = 0; k + 1 < ys.length; k++) { if (ys[k] < lim[0] - 1e-4 || ys[k + 1] > lim[1] + 1e-4) continue; edge(ax ? [ys[k], fix] : [fix, ys[k]], ax ? [ys[k + 1], fix] : [fix, ys[k + 1]], out); } });
    // (the boards under the eaves, outside the walls)
    K.as('plankH', () => { for (const r of cutRect(E, [R])) for (const q of [r]) { const A = [q[0], H(q[0], q[1]), q[1]], B = [q[2], H(q[2], q[1]), q[1]], C2 = [q[2], H(q[2], q[3]), q[3]], D = [q[0], H(q[0], q[3]), q[3]]; K.quad(A, B, C2, D, und, DOWN); } });
    // (the sides' tops over the eaves, up to the roof's underside: the gables, a hip's none)
    const st2 = outStuff(K, S, null);
    for (const sd of ['N', 'E', 'S', 'W']) { const F = rside(R, sd); const n = Math.max(1, Math.ceil((F.u1 - F.u0) / 0.25));
      K.as(st2.pat, () => { for (let k = 0; k < n; k++) { const a = F.u0 + (F.u1 - F.u0) * k / n, b2 = F.u0 + (F.u1 - F.u0) * (k + 1) / n; const pa = F.P(a, 0, 0), pb = F.P(b2, 0, 0);
        const ya = H(pa[0], pa[2]) - 0.002, yb = H(pb[0], pb[2]) - 0.002; if (Math.max(ya, yb) < ctx.eave + 0.005) continue; K.quad(F.P(a, ctx.eave, 0), F.P(b2, ctx.eave, 0), F.P(b2, Math.max(ctx.eave, yb), 0), F.P(a, Math.max(ctx.eave, ya), 0), st2.col, F.out); } }); }
    return ctx.eave + ((sh.roof && sh.roof.h) || 0) + T;
  }
  // a flat roof from the shell: the slab's top (a terrace's floor) and its edges — never its underside: the ceiling under it
  // is the inside's —, open over a court; on a terrace the shell's parapet whole with its coping, the room on it with its
  // door and its roof of reed; else the people's own parapet, the Egyptian's cornice, the Aztec's merlons (roofOf)
  // (a form's flat roof over a shell raised on its body — the god's: the walls' top, its parapet on it —: the lid at the
  // eaves over the walls' foot R, a finger over their tops and 3 cm out — over the bands the form wraps round them 2 cm out,
  // whose backs showed as a sliver at the far edges: the Egyptian palace's, 0.55 % of it —; the parapet, the bands, the cornice
  // are the form's)
  function formLid(K, R, y) { const sp = stuff(K.b).tile === 'mud' ? 'mud' : 'slab'; const m = 0.03; K.as(sp, () => flatQ(K, [R[0] - m, R[1] - m, R[2] + m, R[3] + m], y + 0.02, K.P.top || K.P.wl || '#e8dcc0', 1)); return y + 0.02; }
  function flatTop(g, gw, K, ctx, x, z, sx, sz) {
    const S = ctx.S, sh = S.shell, P = K.P, st = stuff(K.b); const tl = S.levels.find(l => l.kind === 'terraco'); const yb = ctx.eave, yt = tl ? tl.y : yb + 0.25;
    const R = sh.r, m = 0.06; const RR = [R[0] - m, R[1] - m, R[2] + m, R[3] + m]; const c = sh.court; const sp = st.tile === 'mud' ? 'mud' : 'slab'; const sc = P.top || P.wl || '#e8dcc0';
    K.as(sp, () => { for (const r of c ? cutRect(RR, [c]) : [RR]) flatQ(K, r, yt, sc, 1);
      const ed = dim(sc, 0.86); for (const sd of ['N', 'E', 'S', 'W']) { const F = rside(RR, sd); K.quad(F.P(F.u0, yb, 0), F.P(F.u1, yb, 0), F.P(F.u1, yt, 0), F.P(F.u0, yt, 0), ed, F.out); }
      // (the slab's band round the walls' tops, under it: what the slab stands out over)
      for (const sd of ['N', 'E', 'S', 'W']) { const F = rside(RR, sd), Fi = rside(R, sd); K.quad(F.P(F.u0, yb, 0), F.P(F.u1, yb, 0), Fi.P(Fi.u1, yb, 0), Fi.P(Fi.u0, yb, 0), dim(sc, 0.7), DOWN); }
      if (c) for (const sd of ['N', 'E', 'S', 'W']) { const F = rside(c, sd); const o = [-F.o[0], 0, -F.o[1]]; K.quad(F.P(F.u0, yb, 0), F.P(F.u1, yb, 0), F.P(F.u1, yt, 0), F.P(F.u0, yt, 0), ed, o); } });
    if (!tl) { const t = roofOf(K, x, z, sx, sz, yb, 'flat', null, undefined, 0, true); deckInto(K, ctx, yt); return Math.max(t, deckTop(K, ctx, yt)); }
    // the terrace: the shell's parapet and the room on it
    const top = roofOf(K, x, z, sx, sz, yb, 'flat', null, undefined, 0, 'terrace'); deckInto(K, ctx, yt);
    for (const w of S.walls) {
      if (w.lv !== tl.lv) continue; const sf = outStuff(K, S, w);
      if (w.kind === 'parapeito') { const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]); if (L < 0.02) continue; const ry = Math.atan2(-(w.b[1] - w.a[1]) / L, (w.b[0] - w.a[0]) / L); const cx = (w.a[0] + w.b[0]) / 2, cz = (w.a[1] + w.b[1]) / 2; const hh = w.h || 0.9;
        K.as(sf.pat, () => K.box(cx, tl.y, cz, L + w.t, hh - 0.05, w.t, sf.col, ry)); K.as(sp, () => K.box(cx, tl.y + hh - 0.05, cz, L + w.t + 0.04, 0.05, w.t + 0.06, (P.par && P.par[1]) || dim(sf.col, 0.9), ry)); continue; }
      inWall(K, S, w, tl);
      for (const h of S.holes) { if (h.wall !== w.id || h.kind !== 'porta') continue; const d = doorOf(S, h); const rm = sh.roof && sh.roof.room; const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; const nx = -(w.b[1] - w.a[1]) / L, nz = (w.b[0] - w.a[0]) / L;
        const sg = rm && rm.r ? ((rm.r[0] + rm.r[2]) / 2 - (w.a[0] + w.b[0]) / 2) * nx + ((rm.r[1] + rm.r[3]) / 2 - (w.a[1] + w.b[1]) / 2) * nz >= 0 ? 1 : -1 : 1;
        const ps = leafPose(w, d, tl, S.rooms ? roomSide(S, w, d, { o: [0, 0] }) : sg); const cy = Math.cos(ps.yaw), sy = Math.sin(ps.yaw);
        for (const [px, py, pz, ssx, ssy, ssz, col, pat] of leafParts(d.w, d.h, pinta(K, (P && P.door) || '#5a3b25'), ferragemOf(K.b))) K.as(pat, () => K.box(ps.hx + px * cy + pz * sy, ps.y + py, ps.hz - px * sy + pz * cy, ssx, ssy, ssz, col, ps.yaw)); }
    }
    const rm = sh.roof && sh.roof.room; if (rm && rm.r) K.as('thatch', () => K.box((rm.r[0] + rm.r[2]) / 2, tl.y + rm.h, (rm.r[1] + rm.r[3]) / 2, rm.r[2] - rm.r[0] + 0.2, 0.14, rm.r[3] - rm.r[1] + 0.2, ISTRAW));
    return Math.max(top, rm && rm.r ? tl.y + rm.h + 0.14 : 0, tl.y + 0.9, deckTop(K, ctx, yt));
  }
  // a home's pieces on its flat roof, where the god paints them (Forma.deck: L-267) — the Egyptian's awning of cloth on its
  // four poles and its wind-catcher with the mouth to the front, the Aztec's pots of flowers along the front — on the roof's
  // top at y
  const DECKED = { hut: 1, house: 1, sobrado: 1, insula: 1 };
  const roofDeck = (K, ctx) => { const S = ctx.S, sh = S.shell; return DECKED[K.b.type] && S.entrance && G.Forma ? G.Forma.deck(sh.r, S.entrance.side, K.w, K.st, G.Forma.lived(S)) : null; };
  const deckTop = (K, ctx, y) => { const dk = roofDeck(K, ctx); let t = 0; if (dk) for (const it of dk.items) t = Math.max(t, y + (it.h || 0.6)); return t; };
  function deckInto(K, ctx, y) {
    const dk = roofDeck(K, ctx); if (!dk) return; const fr = dk.front, ac = dk.across;
    for (const it of dk.items) {
      if (it.k === 'toldo') {
        const pts = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, f]) => [it.x + ac[0] * a * it.w / 2 + fr[0] * f * it.d / 2, it.z + ac[1] * a * it.w / 2 + fr[1] * f * it.d / 2, f > 0 ? it.h1 : it.h]);
        K.as('beam', () => { for (const q of pts) K.log([q[0], y, q[1]], [q[0], y + q[2], q[1]], 0.03, '#7a5a3a'); });
        const Q = pts.map(q => [q[0], y + q[2], q[1]]); K.as('canvas', () => { K.quad(Q[0], Q[1], Q[2], Q[3], '#e8e0c8', UP); K.quad(Q[0], Q[1], Q[2], Q[3], '#d8d0b8', DOWN); });
      } else if (it.k === 'torre') {
        const sf = outStuff(K, ctx.S, null); K.as(sf.pat, () => K.box(it.x, y, it.z, it.w, it.h, it.w, sf.col));
        // (its mouth: the top of its front face, dark)
        const hw = it.w / 2 - 0.06, f = it.w / 2 + 0.01; const C = [it.x + fr[0] * f, it.z + fr[1] * f]; const A = (a, yy) => [C[0] + ac[0] * a, yy, C[1] + ac[1] * a];
        K.quad(A(-hw, y + it.h - it.boca), A(hw, y + it.h - it.boca), A(hw, y + it.h - 0.06), A(-hw, y + it.h - 0.06), '#3a2a1c', [fr[0], 0, fr[1]]);
      } else { K.as('mud', () => K.cyl(it.x, y, it.z, 0.14, 0.24, '#a8603a')); K.sph(it.x, y + 0.36, it.z, it.r, it.cor); }
    }
  }
  // the smoke of the house, by a rule of its shell alone — where its fire is, only the inside knows (each try of the plan puts it
  // its own way): the north's smoke hole on the ridge; a chimney on the ridge a third along it (which end, the house's id)
  // over the houses of the peoples who build them and over the trades that keep a fire; out of the straw where the roof is
  // straw; on a flat roof a short stack near a corner (Build3D.chim: where FX3D's smoke comes out)
  const CHIM = { house: 1, sobrado: 1, insula: 1, quarteirao: 1, hut: 1, forja: 2, olaria: 2, taverna: 2, workshop: 2, ourives: 2, acougue: 1, tecelagem: 1 };
  function smokeOf(K, ctx, top) {
    const S = ctx.S, P = K.P, sh = S.shell, R = sh.r, t = K.b.type; void top;
    if (K.st === 'nordico' && K.roof && !sh.court) { smokeHole(K, K.cls || 1); return; }
    const k = CHIM[t]; if (!k || (k === 1 && !(K.st === 'classico' || K.st === 'romano' || K.st === 'grego' || ctx.flat))) return;
    const e = K.hv(27) < 0.5 ? -1 : 1; const az = sh.roof && sh.roof.along === 'z'; let fx, fz;
    if (ctx.flat) { fx = e < 0 ? R[0] + 0.55 : R[2] - 0.55; fz = K.hv(28) < 0.5 ? R[1] + 0.55 : R[3] - 0.55; }
    else if (az) { fx = (R[0] + R[2]) / 2; fz = (R[1] + R[3]) / 2 + e * (R[3] - R[1]) * 0.28; } else { fx = (R[0] + R[2]) / 2 + e * (R[2] - R[0]) * 0.28; fz = (R[1] + R[3]) / 2; }
    if (sh.court && inRect(sh.court, fx, fz, -0.5)) return;
    // (on a flat roof the smoke's hole only: the terrace is the plan's floor, nothing stands on it but what the plan says;
    // out of straw, the smoke through it)
    const tl = S.levels.find(l => l.kind === 'terraco'); if (ctx.flat) { B3.chim.set(K.b.id, [K.x0 + fx, K.y0 + (tl ? tl.y : ctx.eave + 0.25) + 0.1, K.z0 + fz]); return; }
    const yr = roofUnder(ctx, fx, fz) + 0.16; if (ctx.rk === 'thatch') { B3.chim.set(K.b.id, [K.x0 + fx, K.y0 + yr + 0.1, K.z0 + fz]); return; }
    // (the stack: its sides from the tiles up — never down into the roof's room —, its cap)
    const hw = 0.25, hTop = Math.max(...[[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, c]) => roofUnder(ctx, fx + a * hw, fz + c * hw))) + 0.16 + 0.75; const col = (P.base && P.base[1]) || '#6f6a60';
    K.as('stone', () => { for (const [a0, c0, a1, c1, out] of [[-1, 1, 1, 1, [0, 0, 1]], [1, 1, 1, -1, [1, 0, 0]], [1, -1, -1, -1, [0, 0, -1]], [-1, -1, -1, 1, [-1, 0, 0]]]) {
      const x0 = fx + a0 * hw, z0 = fz + c0 * hw, x1 = fx + a1 * hw, z1 = fz + c1 * hw; K.quad([x0, roofUnder(ctx, x0, z0) + 0.14, z0], [x1, roofUnder(ctx, x1, z1) + 0.14, z1], [x1, hTop, z1], [x0, hTop, z0], col, out); }
      flatQ(K, [fx - hw, fz - hw, fx + hw, fz + hw], hTop, dim(col, 0.6), 1); K.box(fx, hTop, fz, 0.64, 0.1, 0.64, (P.base && P.base[0]) || '#8a8478'); });
    B3.chim.set(K.b.id, [K.x0 + fx, K.y0 + hTop + 0.15, K.z0 + fz]);
  }
  // a round hut from its shell: the ring of its wall from its foot to the eaves, open where the straight piece with the door
  // stands — that piece's face with its openings —, the ring of stones under it, the cone of straw from the shell's eaves up
  // as steep as the shell says, its underside, the knot on top
  function shellRound(g, gw, K, S) {
    const sh = S.shell, P = K.P; const cx = sh.cx, cz = sh.cz, r = sh.r, eave = sh.eave, rise = (sh.roof && sh.roof.h) || 2.4; const N2 = 22;
    const byLv = new Map(S.levels.map(l => [l.lv, l])); const l0 = S.levels.slice().sort((a, b) => a.y - b.y).find(l => l.kind !== 'porao') || S.levels[0];
    const ctx = { S, byLv, l0, foot: 0, eave, rk: 'thatch', flat: false, raised: false, k: 0, gw };
    K.footed = true; const base = P.base || ['#8a8478', '#6f6a60', '#a09a8e']; const st = outStuff(K, S, null);
    const RP = roundPiece(S), seg = RP && RP.seg;
    const ang = p => Math.atan2(p[1] - cz, p[0] - cx); const on = (a, rr, y) => [cx + Math.cos(a) * rr, y, cz + Math.sin(a) * rr];
    let a0 = 0, sw = TAU, F = null;
    if (seg) { const { mx, mz } = RP;
      F = RP.F; const A = F.P(F.u0, 0, 0), B = F.P(F.u1, 0, 0); const aA = ang([A[0], A[2]]), aB = ang([B[0], B[2]]); const md = v => ((v % TAU) + TAU) % TAU; const e = ang([mx, mz]);
      // (round the long way: from one end of the piece to the other, not through the piece's own side)
      const d = md(aA - aB); sw = md(e - aB) < d ? d - TAU : d; a0 = aB;
      K.as(st.pat, () => { for (const [p, a] of [[B, aB], [A, aA]]) { const q = on(a, r, 0); K.quad([p[0], 0, p[2]], [q[0], 0, q[2]], [q[0], eave, q[2]], [p[0], eave, p[2]], st.col, [p[0] - cx, 0, p[2] - cz]); } }); }
    K.as('stone', () => { for (let k = 0; k < N2; k++) { const p = on(TAU * k / N2, r + 0.04, 0), q = on(TAU * (k + 1) / N2, r + 0.04, 0); const lo = K.lo - K.y0 - 0.2; const am = TAU * (k + 0.5) / N2;
      K.quad([p[0], lo, p[2]], [q[0], lo, q[2]], [q[0], 0, q[2]], [p[0], 0, p[2]], dim(base[1], 0.78), [Math.cos(am), 0, Math.sin(am)]);
      K.quad([p[0], 0, p[2]], [q[0], 0, q[2]], on(TAU * (k + 1) / N2, r, 0), on(TAU * k / N2, r, 0), dim(base[1], 0.86), UP); } });
    // (the wall: a smooth ring, darker where the rain splashes at its foot)
    { const pts = []; for (let j = 0; j <= 1; j++) for (let i = 0; i <= N2; i++) { const a = a0 + sw * i / N2; pts.push(on(a, r, j ? eave : 0)); }
      const am = a0 + sw * (N2 >> 1) / N2; K.as(typeof st.pat === 'number' ? redondo(st.pat) : rodaPat(PAT[st.pat] || 0, r), () => K.sheet(pts, N2, 1, (X, Y) => { const f = 0.78 + 0.22 * G.clamp((Y - K.y0) / 0.7, 0, 1); return qc([st.col[0] * f, st.col[1] * f, st.col[2] * f]); }, [Math.cos(am), 0, Math.sin(am)])); }
    if (seg && F) sideFace(g, gw, K, ctx, F, 0, Math.min(eave, l0.y + (seg.h || eave)), [], false);
    // (the straw: a cone from a hand past the wall at the eaves up to the top, its edge thick, its underside, the knot)
    const th = rgbOf((P.thatch && P.thatch[0]) || '#c8a85a'), th2 = rgbOf((P.thatch && P.thatch[1]) || '#a3843f'); const R0 = r + 0.45, T = 0.35;
    const yAt = d => eave + rise * (1 - d / r) + T; const seed = K.b.id & 1023;
    const thCol = (X, Y, Z, nx, ny, nz) => palhaTom(K, X, Z, G.clamp((Y - K.y0 - eave) / Math.max(0.5, rise), 0, 1), nz || 0, seed);
    const cone = []; const rows = 4; for (let j = 0; j <= rows; j++) for (let i = 0; i <= N2; i++) { const a = TAU * i / N2, f = j / rows; const d = R0 * (1 - f); cone.push(on(a, d + (f > 0 && f < 1 ? 0.04 : 0), yAt(d))); }
    K.as(rodaPat(PAT.thatch, R0), () => { K.sheet(cone, N2, rows, thCol, [0, 1, 0]); const ring = []; for (let j = 0; j <= 1; j++) for (let i = 0; i <= N2; i++) ring.push(on(TAU * i / N2, R0 + 0.02, yAt(R0) - (j ? 0 : T)));
      K.sheet(ring, N2, 1, (X, Y, Z) => mixc(thCol(X, Y, Z), [70, 56, 36], 0.25), [-1, 0, 0]); });
    { const und = []; for (let j = 0; j <= 1; j++) for (let i = 0; i <= N2; i++) und.push(on(TAU * i / N2, j ? r : R0, j ? eave : yAt(R0) - T)); K.as(rodaPat(PAT.thatch, R0), () => K.sheet(und, N2, 1, dim(th2, 0.6), [0, -1, 0])); }
    K.as('thatch', () => { K.cyl(cx, yAt(0) - 0.3, cz, 0.16, 0.32, dim(th2, 0.85)); K.cone(cx, yAt(0) - 0.02, cz, 0.15, 0.32, dim(th2, 0.75)); });
    const e = S.entrance; const side = (e && e.side) || doorSide(K.b); const od = SIDEO[side] || [0, 1];
    K.body = { x: cx, z: cz, sx: r * 2, sz: r * 2, door: e ? { side, o: od, a: od[1] ? e.x - cx : e.z - cz, w: (e.w || 0.9) + 0.5 } : null, shell: true };
    B3.chim.set(K.b.id, [K.x0 + cx, K.y0 + yAt(0.3) + 0.1, K.z0 + cz]);
    return yAt(0);
  }
  // the cut: what of the outside gives way where the inside is drawn (boxes in the world's metres, [x0, y0, z0, x1, y1, z1]) —
  // each door's and arch's own opening through its wall (its shut leaf with it, and a hand into the room where the leaf's
  // battens are), the court and its sides
  B3.cuts = function (b, S) {
    S = S || B3.shellOf(b); if (!S) return [];
    const L = TL(), X0 = b.x * L, Z0 = b.y * L, Y0 = G.Space.plinth(b).y0; const out = [];
    // (a ground open to the sky with a closed part: only that part's pieces give way — the outside's copy of each closed room's,
    // from a hair over its floor to a hand over the tallest, a hair in from its walls —; its walls, its doorways and its roof are
    // the form's, D-131)
    const CP = S.shell.kind === 'aberta' && S.p ? closedPart(S.p, b) : null;
    if (CP) { const Fm = formOf(b);
      for (const m of CP.rooms) { const l = S.levels.find(q => q.lv === m.lv); const its = S.p.items.filter(it => it.lv === m.lv && !(it.form && Fm) && CP.at(m.lv, (it.r[0] + it.r[2]) / 2, (it.r[1] + it.r[3]) / 2) === m); if (!l || !its.length) continue;
        const top = Math.max(...its.map(it => (it.y || 0) + it.h)) + 0.12;
        out.push([X0 + m.r[0] + 0.005, Y0 + l.y + 0.008, Z0 + m.r[1] + 0.005, X0 + m.r[2] - 0.005, Y0 + l.y + top, Z0 + m.r[3] - 0.005]); }
      return out; }
    const RF = riskForm(b); // (a palace, a temple by its risk: the form's walls — its court's front, the court of honour's, the precinct's, the columns — the outside does not draw)
    // (but a gate the form paints shut — a 'porta' with portao: the pylon's, a palisade's, a palace's court's —: the inside's leaf
    // turns there; in the lot's metres, its middle and its width — a door of the plan is its own within its half width, a wall's
    // thickness off its face: T-461)
    const gside = RF ? formSide(b, S) : null; const gates = RF ? RF.els.filter(e => e.k === 'porta' && e.portao && e.v !== undefined).map(e => { const q = G.Forma.toLot(gside, RF.L, e.u, e.v); return [q[0], q[1], e.w]; }) : [];
    const sides = dressedSides(b, S);
    for (const h of S.holes) {
      const w = S.byId.get(h.wall); const l = w && S.levels.find(q => q.lv === w.lv); if (!w || !l) continue;
      const ax = w.b[0] - w.a[0], az = w.b[1] - w.a[1]; const Lw = Math.hypot(ax, az) || 1; const tx = ax / Lw, tz = az / Lw; const along = Math.abs(tx) > 0.5;
      const cx = w.a[0] + tx * h.at, cz = w.a[1] + tz * h.at;
      // (a window: only the dark of the room the outside shows in it from afar, at the wall's middle — its reveals and its dress
      // stay: the opening is open, the room and the street seen through it, D-704)
      if (h.kind === 'janela') { if (RF && formWall(b, S, w)) continue; const hw = h.w / 2 + 0.004, th = PANE - 0.002, y0 = l.y + (h.sill || 0) - 0.004, y1 = l.y + (h.sill || 0) + h.h + 0.004;
        out.push(along ? [X0 + cx - hw, Y0 + y0, Z0 + cz - th, X0 + cx + hw, Y0 + y1, Z0 + cz + th] : [X0 + cx - th, Y0 + y0, Z0 + cz - hw, X0 + cx + th, Y0 + y1, Z0 + cz + hw]); continue; }
      const fw = RF && formWall(b, S, w); if (fw && (h.kind === 'vao' || !gates.some(([gx, gz, gw]) => Math.hypot(cx - gx, cz - gz) < gw / 2 + w.t))) continue;
      // (the painted gate's from a hair over the paving: the form's floor and platform stay)
      const half = h.w / 2 + 0.012, th = w.t / 2 + 0.07; const y0 = l.y + (h.sill || 0) + (fw ? 0.01 : -0.02), y1 = l.y + (h.sill || 0) + h.h + 0.012;
      // (a hand before each face — the battens of the shut leaf, on its room's side —; but out of a face the outside dresses,
      // where the leaf is not, only past the face: the lintel standing out of it over the door keeps its underside — before the
      // door, under it, the eye met the lintel's top through it, its back: interior3d 5, T-450)
      let lo = th, hi = th; const F = !fw && sides.find(f => wallOn(w, f));
      if (F) { const o = along ? F.o[1] : F.o[0]; const n = along ? tx : -tz; // (the wall's left normal across it, as roomSide's)
        if (h.kind === 'vao' || roomSide(S, w, doorOf(S, h), F) * n * o < 0) { if (o > 0) hi = w.t / 2 + 0.002; else lo = w.t / 2 + 0.002; } }
      out.push(along ? [X0 + cx - half, Y0 + y0, Z0 + cz - lo, X0 + cx + half, Y0 + y1, Z0 + cz + hi] : [X0 + cx - lo, Y0 + y0, Z0 + cz - half, X0 + cx + hi, Y0 + y1, Z0 + cz + half]);
    }
    const c = S.shell.court;
    // (a palace's court: only its sides' faces — the outside's, a hand thick, the god's windows painted on them —: what stands in
    // the court, and its front, the form's, stays)
    if (c && RF) { const y0 = Y0 + Math.min(...S.levels.map(l => l.y)) + 0.008, y1 = Y0 + S.shell.eave + 0.05; const op = courtOpen(S.shell.r, c), a = 0.05, d = 0.03;
      if (!op.N) out.push([X0 + c[0] - a, y0, Z0 + c[1] - a, X0 + c[2] + a, y1, Z0 + c[1] + d]); if (!op.S) out.push([X0 + c[0] - a, y0, Z0 + c[3] - d, X0 + c[2] + a, y1, Z0 + c[3] + a]);
      if (!op.W) out.push([X0 + c[0] - a, y0, Z0 + c[1] - a, X0 + c[0] + d, y1, Z0 + c[3] + a]); if (!op.E) out.push([X0 + c[2] - d, y0, Z0 + c[1] - a, X0 + c[2] + a, y1, Z0 + c[3] + a]); }
    else if (c) out.push([X0 + c[0] - 0.003, Y0 + 0.008, Z0 + c[1] - 0.003, X0 + c[2] + 0.003, Y0 + S.shell.eave + 12, Z0 + c[3] + 0.003]);
    // (a Greek temple's porch: its back — the cella's front wall, the form's portal painted on it —, a hand thick, under its
    // ceiling: the inside's wall there, its portal and its leaf; the antae's inner faces stay, a hair inside the inside's own)
    const PR = RF && templeOf(RF) ? pronaosOf(RF, formSide(b, S)) : null;
    if (PR) { const r = PR.r, op = courtOpen(S.shell.r, r), a = 0.05, d = 0.03, e = 0.003; const y0 = Y0 + Math.min(...S.levels.map(l => l.y)) + 0.008, y1 = Y0 + PR.y1 - 0.005;
      if (op.S) out.push([X0 + r[0] - e, y0, Z0 + r[1] - a, X0 + r[2] + e, y1, Z0 + r[1] + d]); else if (op.N) out.push([X0 + r[0] - e, y0, Z0 + r[3] - d, X0 + r[2] + e, y1, Z0 + r[3] + a]);
      else if (op.E) out.push([X0 + r[0] - a, y0, Z0 + r[1] - e, X0 + r[0] + d, y1, Z0 + r[3] + e]); else if (op.W) out.push([X0 + r[2] - d, y0, Z0 + r[1] - e, X0 + r[2] + a, y1, Z0 + r[3] + e]); }
    // (a temple's: the top of what lies on its cella at the eaves — the entablature's, under the roof —, over its closed part within
    // its walls: the inside's ceiling is over it there, and from the nave the eye met that top first, its back)
    if (RF && templeOf(RF)) { const R = riskOf(RF), B = R.B, t = R.t, top = R.Hp + R.Hw, side = formSide(b, S); const cl = R.GR && R.vF !== undefined ? [B[0], B[1], B[2], R.vF + t / 2] : B;
      const p = G.Forma.toLot(side, RF.L, cl[0] + t, cl[1] + t), q = G.Forma.toLot(side, RF.L, cl[2] - t, cl[3] - t);
      out.push([X0 + Math.min(p[0], q[0]), Y0 + top - 0.03, Z0 + Math.min(p[1], q[1]), X0 + Math.max(p[0], q[0]), Y0 + top + 0.03, Z0 + Math.max(p[1], q[1])]); }
    // (a terrace's slab over the hole of a stair that comes up to it: the outside draws the slab whole — the building seen from
    // without is shut —, and with the inside drawn it closed the hole over the inside's own floor, where the lid lifts as the
    // body goes through: the stair of the quarteirão#26981 of the generation-15 megalopolis came up under it, L-616)
    const tl = S.p && S.p.ok && S.p.stairs && S.levels.find(l => l.kind === 'terraco');
    if (tl) for (const s of S.p.stairs) if (s.lv1 === tl.lv && s.hole) out.push([X0 + s.hole[0], Y0 + tl.y - 0.05, Z0 + s.hole[1], X0 + s.hole[2], Y0 + tl.y + 0.008, Z0 + s.hole[3]]);
    // (the pieces of a yard, the outside's while the inside is not drawn: the inside's own, with what they keep, once it is)
    if (S.shell.yard) { const l = S.levels.find(q => q.lv === (S.shell.yard.lv || 0)); const y = l ? l.y : 0;
      for (const it of S.yard || []) out.push([X0 + it.r[0] - 0.012, Y0 + y - 0.02, Z0 + it.r[1] - 0.012, X0 + it.r[2] + 0.012, Y0 + y + it.h + 0.12, Z0 + it.r[3] + 0.012]); }
    return out;
  };
  // (for the proofs: the outside of a building drawn from a plan given — or its own shell —: its solid, its panes, the shell
  // read, its cuts)
  B3.outside = function (b, plan, o) {
    o = o || {}; const In = G.Interiors; const S = plan ? (In.shellOfPlan ? outOfShell(In.shellOfPlan(plan), plan) : outOfPlan(plan)) : B3.shellOf(b); if (!S) return null;
    const g = R3.Geo(), gw = R3.Geo(), gp = R3.Geo(); const K = kit(g, b, gp, undefined, o.fine); shellHouse(g, gw, K, S); baseOf(K);
    return { solid: g, glass: gw, S, cuts: B3.cuts(b, S), at: [K.x0, K.y0, K.z0], body: K.body };
  };
  // ------------------------------ the inside drawn round the body ------------------------------
  // The buildings with a plan made nearest the body — the one it is in, the ones by whose doors it stands: three at most —
  // have their inside drawn in the scene (Build3D.interior), its doors' leaves turning as the world has its doors, the lids
  // over the stairs' holes lifting while the body goes up through them, the fires of the hearths while someone is home; the
  // outside's own door openings and court put aside where the inside is (the cut: the solid material drops what stands in
  // those boxes). The people the world has inside stand where Interiors.placeOf puts them (People3D asks openPlace). Only
  // seen: nothing here writes the world nor makes a plan (Space.plan asks for one; the frame's pump makes it)
  const OPEN_R = 8, CLOSE_R = 12, OPEN_MAX = 3, CUT_MAX = CUT_N;
  let opened = new Map(); const CUTU = { a: { value: [] }, b: { value: [] }, n: { value: 0 }, lo: { value: null }, hi: { value: null } };
  const EYEU = B3.eyeU = { a: { value: [] }, b: { value: [] }, n: { value: 0 }, f: { value: EYE_N }, p: { value: 0 } }; let eyeWant = null;
  const KEEPU = B3.keepU = { a: { value: [] }, b: { value: [] }, n: { value: 0 } }; // (the pieces the body uses: never in the weave — M3FADE)
  // the eye's box (the front P4's: G.Cam3D.cutBox() — [x0, y0, z0, x1, y1, z1] in the world, or null): the town's solid and the inside's
  // give way in it, the next frame and every frame until it is given again (D-708)
  B3.eyeBox = box => { eyeWant = box && box.length === 6 && box.every(Number.isFinite) ? box.slice() : null; };
  // (the ground over a sunken floor or a cellar of an inside drawn: given way — the realm's ground shader reads these)
  const SUNKU = B3.sunkU = { a: { value: [] }, b: { value: [] }, n: { value: 0 } };
  G.worldHooks.push(() => { B3.insideClear(); });
  B3.cutU = CUTU; B3.flames = [];
  B3.isOpen = id => opened.has(id);
  B3.insideGroups = () => [...opened.values()].map(o => o.grp).filter(g => g.parent); // (the insides drawn: the flames' lights' pictures of the shadows take only them, D-707)
  // (for the tests: what is drawn open — its leaves' and lids' turns, its cuts)
  B3.opened = () => [...opened.values()].map(o => ({ id: o.b.id, leaves: o.leaves.map(l => +l.cur.toFixed(2)), portas: o.leaves.map(l => l.f.id), lids: o.lids.map(l => +l.cur.toFixed(2)), cuts: o.cuts.length, people: o.people || 0, open: o.open ? [...o.open] : [], src: (o.src || []).length }));
  // is a point of the world under the roof of an inside drawn — the drops of the rain and the flakes stop at a roof (FX3D asks; L-2490): in
  // the room its shell shuts, under its eaves, never over its court open to the sky; of a ground open to the sky, only in its closed rooms.
  // The insides open are three at most: a handful of comparisons a drop
  let dryMemo = [];
  B3.dryBoxes = function () {
    const L = TL(); dryMemo.length = 0;
    for (const o of opened.values()) {
      const c = o.out.cut, p = o.p, X0 = o.b.x * L, Z0 = o.b.y * L; if (!c) continue; const CP = closedPart(p, o.b);
      if (CP) { for (const m of CP.rooms) { const l = p.levels.find(q => q.lv === m.lv); if (l) dryMemo.push({ r: [X0 + m.r[0], Z0 + m.r[1], X0 + m.r[2], Z0 + m.r[3]], y: G.Space.plinth(o.b).y0 + l.y + l.h, ct: null, c: null }); } continue; }
      const k = p.shell.court; const ct = k && !courtCovered(p, k) ? [X0 + k[0], Z0 + k[1], X0 + k[2], Z0 + k[3]] : null;
      if (c.round) dryMemo.push({ r: [c.at[0] - c.r, c.at[1] - c.r, c.at[0] + c.r, c.at[1] + c.r], y: c.y[1], ct, c: [c.at[0], c.at[1], c.r * c.r] });
      else dryMemo.push({ r: [c.at[0], c.at[2], c.at[3], c.at[5]], y: c.at[4], ct, c: null });
      // (a hall open to its rafters: dry up to its ridge, D-1221)
      for (const q of p.abertos || []) { const m = p.rooms[q.room]; const l = m && p.levels.find(e => e.lv === m.lv); if (l) dryMemo.push({ r: [X0 + m.r[0], Z0 + m.r[1], X0 + m.r[2], Z0 + m.r[3]], y: G.Space.plinth(o.b).y0 + G.Interiors.wingUnder(q, (q.r[0] + q.r[2]) / 2, (q.r[1] + q.r[3]) / 2), ct: null, c: null }); }
      // (the shaft of a lantern: dry up to its cap, D-1245)
      for (const q of (p.lanternas || []).concat(G.Luz3D ? G.Luz3D.fumeiro(p) : [])) dryMemo.push({ r: [X0 + q.r[0], Z0 + q.r[1], X0 + q.r[2], Z0 + q.r[3]], y: G.Space.plinth(o.b).y0 + q.yc, ct: null, c: null });
    }
    return dryMemo;
  };
  B3.dryAt = function (bx, X, Y, Z) {
    for (const q of bx) { if (Y > q.y || X < q.r[0] || X > q.r[2] || Z < q.r[1] || Z > q.r[3]) continue;
      if (q.c && (X - q.c[0]) * (X - q.c[0]) + (Z - q.c[1]) * (Z - q.c[1]) > q.c[2]) continue;
      if (q.ct && X > q.ct[0] && X < q.ct[2] && Z > q.ct[1] && Z < q.ct[3]) continue; return true; }
    return false;
  };
  B3.insideClear = function () { for (const o of opened.values()) dropOpen(o); opened = new Map(); if (G.Casca3D) { G.Casca3D.lumes([], []); lumeQuem = 0; } obras.clear(); CUTU.n.value = 0; SUNKU.n.value = 0; EYEU.n.value = 0; KEEPU.n.value = 0; B3.flames.length = 0; placeMemo.clear(); if (G.Fachada3D && !(R3 && R3.on)) G.Fachada3D.clear(); }; // (the noble fronts with the near pictures: gone with the god's view)
  // ------------------------------ the work on the insides, a few milliseconds of it a frame (D-1071) ------------------------------
  // (a shell, a furniture: each a work in steps — a generator —, kept by its building until it is done: a palace's shell and furniture in one
  // go each held a frame for a twentieth of a second and more, on a good machine)
  B3.FATIA = 4;
  const obras = new Map(); // ('c' | 'm' + the building → { b, p, o (the inside open, of a furniture), g })
  // (work on it for ms: → its end, { value }, or null while it goes on. One that breaks is gone, and begun again: tryRun counts it, a frame at a time)
  function trabalha(k, comeca, ms) {
    const j = obras.get(k) || comeca(); obras.delete(k); const t0 = performance.now();
    for (;;) { const q = j.g.next(); if (q.done) return q; if (!(performance.now() - t0 < ms)) { obras.set(k, j); return null; } }
  }
  B3.emObra = () => obras.size > 0 || [...opened.values()].some(o => o.itemsDue || (G.Dentro3D && G.Dentro3D.emObra && G.Dentro3D.emObra(o))); // (is there work on an inside still to do: for who waits to look — a photo, a proof)
  // (what the fires of a house did to it, in the world's metres — G.Casca3D.lumes —: the soot over each hearth of its plan, burning now or not, up to what closes its room; and the earth worn from the street's door to the one its people cook at, along the way they walk — In.pathIn)
  B3.lumeDe = function (b, p) {
    const CA = G.Casca3D, In = G.Interiors, sh = p.shell, fogos = [], vias = []; if (!CA || !sh || sh.kind === 'aberta') return { fogos, vias }; const L = TL(), X0 = b.x * L, Z0 = b.y * L, Y0 = G.Space.plinth(b).y0, w = b.built ? wornBy(b) : null, anos = w ? Math.min(1, 0.64 + 0.12 * w.ageLv) : 0.8; // (by its years: a first winter already smokes a wall, a house of many is black over its fire)
    for (const it of p.items) { const F = CA.FUMO[it.kind], m = p.rooms[it.room], l = p.levels.find(q => q.lv === it.lv); if (!F || !m || m.open || !l) continue; const cima = p.levels.some(q => q.lv === it.lv + 1 && (q.kind === 'andar' || q.kind === 'terraco')) || !sh.roof || sh.roof.kind === 'plano';
      fogos.push([X0 + it.x, Y0 + l.y + (it.y || 0) + F[2], Z0 + it.z, Y0 + (cima ? l.y + l.h + 0.04 : sh.eave + sh.roof.h + 0.1), F[0] * anos, F[1], X0 + m.r[0], Z0 + m.r[1], X0 + m.r[2], Z0 + m.r[3]]); // (and the room it is in: the smoke goes through no wall, L-2948b)
      if (vias.length || it.lv !== (p.entryLv || 0)) continue; const s = (it.spots || [])[0], w = s && In.pathIn(b, { b, lv: it.lv, x: s.x, z: s.z, y: 0, ry: 0, use: '', item: null, it: null, q: -1 });
      if (w) for (let i = 1; i < w.pts.length; i++) { const u = w.pts[i - 1], v = w.pts[i]; if (u[2] === it.lv && v[2] === it.lv) vias.push([X0 + u[0], Z0 + u[1], X0 + v[0], Z0 + v[1]]); } }
    return { fogos, vias };
  };
  let lumeQuem = 0, lumeMuitos = false, lumeN = 0; // (whose they are now: said again when another inside opens or one closes — or, with more of them than the shader takes, as the body goes)
  function lumesAgora(X, Z) {
    let h = 1; for (const o of opened.values()) if (o.lume) h = (h * 31 + (o.lume.n || (o.lume.n = ++lumeN))) % 1000003; if (h === lumeQuem && !lumeMuitos) return; lumeQuem = h; const F = [], V = []; for (const o of opened.values()) { if (!o.lume) continue; F.push(...o.lume.fogos); V.push(...o.lume.vias); }
    const d = q => Math.hypot(q[0] - X, q[2] - Z), e = q => Math.hypot((q[0] + q[2]) / 2 - X, (q[1] + q[3]) / 2 - Z); if (F.length > G.Casca3D.LUMES) F.sort((a, c) => d(a) - d(c)); if (V.length > G.Casca3D.VIAS) V.sort((a, c) => e(a) - e(c)); lumeMuitos = F.length > G.Casca3D.LUMES || V.length > G.Casca3D.VIAS; G.Casca3D.lumes(F, V);
  }
  // (the smoke's mouth of an inside, a frame: with the eye under it — in the room, at its door, or past a wall it cut to see the body in it — the hole is a hole: the town's copy of the roof gives way there, the shaft and its
  // cap stand, and the sky's light comes down through the smoke, cold over the orange of the flame. From the street, the roof the street has)
  function sobABoca(o, inB, boxes) {
    const B = o.boca, cam = R3.camera(); if (!cam) { B.m.visible = B.raio.visible = false; return; } // (no eye, no hole: the proofs that open a house with no screen — T-2776)
    const e = cam.position, ky = R3.scene().scale.y || 1, c = o.out.box, m = 1, sob = e.y / ky < B.y && ((inB && inB.id === o.b.id) || (e.x > c[0] - m && e.x < c[3] + m && e.z > c[2] - m && e.z < c[5] + m)); B.m.visible = sob; if (!sob) { B.raio.visible = false; return; }
    for (const q of B.cuts) boxes.push(q); const sk = R3.skyU, q = B.q[0], x = (q.r[0] + q.r[2]) / 2, z = (q.r[1] + q.r[3]) / 2, f = (o.src || []).find(s => s.fire && Math.hypot(s.x - x, s.z - z) < 1.3), t = R3.U.time.value; const a = sk ? sk.hor.value : null, b = sk ? sk.top.value : null, k = B3.RAIO;
    const fl = f && f.y - q.base < 1 ? f.forca * (0.85 + 0.15 * Math.sin(t * 7.3) * Math.sin(t * 3.1)) : 0; B.raio.diz(e, a ? [(a.r * 0.35 + b.r * 0.65) * k, (a.g * 0.35 + b.g * 0.65) * k, (a.b * 0.35 + b.b * 0.65) * k] : [0, 0, 0], [0.9 * fl * B3.BRASA, 0.42 * fl * B3.BRASA, 0.14 * fl * B3.BRASA], f ? 1 : 0, t);
  }
  B3.RAIO = 0.8; B3.BRASA = 0.07; // (how much of the sky, and of the flame, the smoke of a house throws to the eye, a metre of it)
  B3.insideTick = function (rdt, focus) {
    if (!THREE || !focus || !R3.scene || !R3.mats().inner || !G.Space.plan) return;
    const S = G.S, L = TL(); const v0 = G.Possess && G.Possess.body && G.Possess.body();
    const X = focus.X, Z = focus.Z; const dRect = b => Math.hypot(Math.max(b.x * L - X, 0, X - (b.x + b.w) * L), Math.max(b.y * L - Z, 0, Z - (b.y + b.h) * L));
    // (the candidates: the building the body is in, first; those whose lot is within reach — a plan asked for, the made ones)
    const want = []; const seen = new Set(); const inB = v0 && v0.inside ? S.buildings.get(v0.inside) : null;
    // (an open shell — a fair — has nothing to open: its outside shows its pieces, and its people where the plan puts them; a ruin
    // is drawn as a ruin, the old way, its plan's rubble not over it)
    const opens = (b, p) => !!p && b.type !== 'ruin' && !(p.shell && p.shell.kind === 'aberta' && !closedPart(p, b)); // (but its closed part: the theater's skene, D-131)
    if (inB) { seen.add(inB.id); const p = inB.type === 'ruin' ? null : G.Space.plan(inB); if (opens(inB, p)) want.push([-1, inB, p]); }
    const tx = Math.floor(X / L), ty = Math.floor(Z / L), r = Math.ceil(OPEN_R / L) + 1;
    for (let y = ty - r; y <= ty + r; y++) for (let x = tx - r; x <= tx + r; x++) {
      if (!W.inb(x, y)) continue; const id = S.occ[y * N + x]; if (!id || seen.has(id)) continue; seen.add(id);
      const b = S.buildings.get(id); if (!b || b.type === 'ruin' || dRect(b) > OPEN_R) continue; const p = G.Space.plan(b); if (opens(b, p)) want.push([dRect(b), b, p]);
    }
    want.sort((a, c) => a[0] - c[0]); const keep = new Set(want.slice(0, OPEN_MAX).map(w => w[1].id));
    // (those gone far, gone, or with another plan now: given back; those whose keeping pieces hold another share now — a second of
    // the world apart —: drawn again)
    for (const [id, o] of opened) { const b = S.buildings.get(id); const p = b && G.Space.planMade(b);
      // (its furniture made again alone — D-708 — when what its keeping pieces hold has changed, or what it is made of — the people's
      // metal, its loom, the house's wealth: Movel3D.look —, or the body came in: the furniture wanted at the near level, D-712)
      if (b && o.items && !obras.has('m' + id) && S.clock - o.fillT >= 1) { o.fillT = S.clock; if (B3.fillSig(b) !== o.fill || (!!o.look && G.Movel3D.look(b).sig !== o.look) || furnLod(b) !== o.lod) o.itemsDue = true; }
      if (!b || p !== o.p || (!keep.has(id) && (dRect(b) > CLOSE_R || opened.size > OPEN_MAX))) { dropOpen(o); opened.delete(id); } }
    // (one piece of work a frame, at most — a shell, or a furniture —, and a few milliseconds of it: B3.FATIA; the one the body is in first. What
    // is begun and nobody wants any more — a building left behind, another plan, a furniture whose stores changed meanwhile — is let go: D-1071)
    let made = false; const ms = B3.FATIA * ((G.Realm && G.Realm.folga) || 1), aqui = want.slice(0, OPEN_MAX);
    for (const [k, j] of obras) if (j.o ? opened.get(j.b.id) !== j.o || j.o.itemsDue : !keep.has(j.b.id) || S.buildings.get(j.b.id) !== j.b || G.Space.planMade(j.b) !== j.p) obras.delete(k);
    // (under a roof that is not drawn yet — the body put there at once, by a load, by the tour —, its shell whole in this frame: a frame lost
    // is less than a house seen from inside its own walls)
    for (const [d, b, p] of aqui) if (!opened.has(b.id) && opened.size < OPEN_MAX) { const q = trabalha('c' + b.id, () => ({ b, p, g: makeOpen(b, p) }), d < 0 ? Infinity : ms); if (q && q.value) opened.set(b.id, q.value); made = true; break; }
    if (!made) for (const [d, b] of aqui) { const o = opened.get(b.id), k = 'm' + b.id; if (!o || !(o.itemsDue || obras.has(k))) continue;
      trabalha(k, () => { o.itemsDue = false; return { b, p: o.p, o, g: makeItems(o) }; }, d < 0 && !o.items ? ms * 3 : ms); made = true; break; }
    // (the noble rooms over it — the halls of power, G.Sala3D: the people's art from its pack —, one building's a frame)
    if (!made && G.Sala3D) for (const [, b] of want.slice(0, OPEN_MAX)) { const o = opened.get(b.id); if (o && G.Sala3D.due(o)) { G.Sala3D.make(o); break; } }
    B3.flames.length = 0; const boxes = []; let ns = 0; moving = false;
    // (the eye's own cut first — the fourth wall, D-655, D-730: what of the building the body is in stands between the eye and the
    // room, G.Cam3D.cutBoxes, and the contract's B3.eyeBox —: the town's material and the inside's give way in them (M3CUT, M3EYE),
    // so the wall between two rooms gives way too; never the ones left out)
    const eyes = [];
    if (G.Modes && G.Modes.inc && G.Modes.inc() && G.Cam3D && G.Cam3D.cutBoxes) for (const c of G.Cam3D.cutBoxes()) if (eyes.length < EYE_N) eyes.push(c);
    if (eyeWant && eyes.length < EYE_N) eyes.push(eyeWant); eyes.sort((a, c) => (a.casca || 0) - (c.casca || 0)); // (a noble wall's last: L-2635)
    eyes.forEach((c, k) => { boxes.push(c); EYEU.a.value[k].set(c[0], c[1], c[2]); EYEU.b.value[k].set(c[3], c[4], c[5]); }); EYEU.n.value = eyes.length; EYEU.p.value = eyes.reduce((n, c, k) => n | (c.parede ? 1 << k : 0), 0); olho = eyes; const cs = eyes.findIndex(c => c.casca); EYEU.f.value = cs < 0 ? EYE_N : cs;
    { const ks = G.Modes && G.Modes.inc && G.Modes.inc() && G.Cam3D && G.Cam3D.keepBoxes ? G.Cam3D.keepBoxes() : []; let n = 0; // (the pieces the body uses: whole in the weave)
      for (const c of ks) { if (n >= KEEP_N) break; KEEPU.a.value[n].set(c[0], c[1], c[2]); KEEPU.b.value[n].set(c[3], c[4], c[5]); n++; } KEEPU.n.value = n; }
    for (const o of opened.values()) if (o.boca) sobABoca(o, inB, boxes); if (G.Casca3D) lumesAgora(X, Z);
    // (the one the body is in first: its cut is never the one left out)
    for (const o of [...opened.values()].sort((a, c) => (c.b.id === (inB && inB.id)) - (a.b.id === (inB && inB.id)))) { stepOpen(o, rdt, focus); if (G.Dentro3D && G.Dentro3D.step) G.Dentro3D.step(o); if (G.Sala3D) G.Sala3D.step(o, rdt); for (const c of B3.cutsNear(o.cuts, CUT_MAX - boxes.length, focus)) boxes.push(c);
      for (const c of o.sunk) if (ns < 4) { SUNKU.a.value[ns].set(c[0], c[1], c[2]); SUNKU.b.value[ns].set(c[3], c[4], c[5]); ns++; } }
    setCut(boxes); SUNKU.n.value = ns;
    if (G.Fachada3D) G.Fachada3D.tick(rdt, focus, made); // (the noble fronts near the eye: a slice of their work in a frame the insides made nothing in)
    if (G.Sala3D && G.Sala3D.chama) G.Sala3D.chama(rdt, focus); // (and the art of the houses of this street, before a door of them opens)
    // (the light of the insides open: baked from their plans, the one the body is in first — G.Luz3D)
    if (G.Luz3D && G.Luz3D.frame) { const list = [...opened.values()].sort((a, c) => (c.b.id === (inB && inB.id)) - (a.b.id === (inB && inB.id)) || dRect(a.b) - dRect(c.b));
      const pre = want.filter(w => !opened.has(w[1].id) && G.Space.planMade(w[1])).map(w => ({ b: w[1], p: w[2], open: null }));
      G.Luz3D.frame(list.map(o => ({ b: o.b, p: o.p, open: o.open })), { shadows: !!R3.Q().shadows, lit: G.FX3D && G.FX3D.litIn, pre }); }
  };
  // (how full each keeping piece of a building is, as the world says — Interiors.state —, and its signature by the ninth: what is
  // shown on its shelves, in its bays and bins; drawn again when a ninth changes, and only then)
  B3.fillOf = function (b) { const In = G.Interiors; const st = In && In.state ? In.state(b) : null; const out = {}; if (st) for (const id in st.items) if (Number.isFinite(st.items[id].fill)) out[id] = st.items[id].fill; const D = G.Dentro3D, P = D && D.partes ? D.partes(b) : null; if (P) Object.assign(out, P);
    const p = In && b.ip ? In.plan(b) : null; if (p && p.items && p.items.some(i => i.noite)) for (const e of In.esteiras(b)) out[e.it.id] = e.deitados.length || e.ocupada ? 1 : 0; return out; }; // (a northern bench's board, drawn up to it while somebody sleeps there: L-2929e; and the mats of the night, five a house open at noon: L-2962)
  const fillSig = f => Object.keys(f).sort().map(id => id + ':' + Math.round(f[id] * 9)).join(',');
  B3.fillSig = b => fillSig(B3.fillOf(b));
  function* makeOpen(b, p) {
    // (the shell this frame — the floors, the walls, the stairs, the roof, the leaves —, the furniture in another: makeItems, D-708)
    // (the shell in the inside's material — cut by the eye, M3EYE —; the furniture and the decoration in their own, never cut — o.MI:
    // the makeItems', the Dentro3D's —, L-1872)
    const q = R3.Q(); const MI = q.shine && R3.mats().innerHi ? R3.mats().innerHi : R3.mats().inner; const MF = q.shine && R3.mats().innerFHi ? R3.mats().innerFHi : R3.mats().innerF || MI;
    const out = yield* B3.interiorG(p, b, { fine: q.detail ? undefined : false, part: 'shell', guardas: true }); if (!out) return null;
    const grp = new THREE.Group(); grp.matrixAutoUpdate = false; const geos = [];
    // (its meshes cast the shadows of the flames' lights inside — on the insides' own layer, G.Luz3D.LAYER, which only those lights'
    // pictures read — and the sun's through its windows: D-707)
    const LY = G.Luz3D ? G.Luz3D.LAYER : 6; const shade = m => { m.castShadow = true; m.layers.enable(LY); };
    const add = g => { if (!g || g.empty) return; const geo = g.build(true); geos.push(geo); const m = new THREE.Mesh(geo, MI); m.receiveShadow = true; shade(m); m.matrixAutoUpdate = false; grp.add(m); return m; };
    for (const k in out.lv) { yield; add(out.lv[k]); } yield; add(out.roof); yield; const boca = out.boca && !out.boca.empty ? { m: add(out.boca), q: G.Luz3D.fumeiro(p), raio: null } : null; const guardas = out.guarda.map(f => ({ id: f.id, m: add(f.g) })).filter(q => q.m);
    const piece = (f, order) => { const geo = f.g.build(true); geos.push(geo); const m = new THREE.Mesh(geo, MI); m.receiveShadow = true; shade(m); m.rotation.order = order || 'XYZ'; m.position.set(f.at[0], f.at[1], f.at[2]); m.rotation.y = f.yaw; grp.add(m); return m; };
    const leaves = [], lids = [];
    for (const f of out.leaf) { leaves.push({ f, m: piece(f), cur: 0, was: undefined }); yield; }
    for (const f of out.hatch) { lids.push({ f, m: piece(f, 'YXZ'), cur: 0 }); yield; }
    const cuts = B3.cuts(b, B3.shellOf(b)); yield; const lume = B3.lumeDe(b, p); yield;
    R3.scene().add(grp); // (whole: in, in this step)
    // (the floors under the street — a sunken one, a cellar: the ground over them given way, from their floor to the plinth's top)
    const L = TL(), X0 = b.x * L, Z0 = b.y * L, Y0 = G.Space.plinth(b).y0; const sunk = [];
    if (boca) { const q = boca.q[0]; boca.m.castShadow = boca.m.visible = false; boca.raio = G.Casca3D.raio(THREE, q); boca.raio.position.set(X0 + (q.r[0] + q.r[2]) / 2, Y0 + q.base + 0.02, Z0 + (q.r[1] + q.r[3]) / 2); grp.add(boca.raio); boca.y = Y0 + q.y; boca.cuts = boca.q.map(k => [X0 + k.r[0], Y0 + k.y - 0.1, Z0 + k.r[1], X0 + k.r[2], Y0 + k.yc + 0.6, Z0 + k.r[3]]); }
    for (const l of p.levels) if (l.y < -0.05 && l.area) sunk.push([X0 + l.area[0] + 0.02, Y0 + l.y - 0.1, Z0 + l.area[1] + 0.02, X0 + l.area[2] - 0.02, Y0 - 0.01, Z0 + l.area[3] - 0.02]);
    return { b, p, out, grp, geos, boca, leaves, lids, guardas, cuts, sunk, homeT: -1, home: false, fill: null, fillT: G.S.clock, items: null, itemsDue: true, MI: MF, MS: MI, shade, lod: -1, look: null, lume };
  }
  // the furniture of an inside open — in a frame of its own after its shell, and made again alone when what its keeping pieces hold,
  // what it is made of or the level it is wanted at changes (the old one drawn until the new one is in: D-708, D-712)
  // (in steps too; asked for again while it is made — itemsDue, false as it begins —, it begins again: insideTick)
  function* makeItems(o) {
    const q = R3.Q(); const fill = B3.fillOf(o.b); const lod = furnLod(o.b);
    const out = yield* B3.interiorG(o.p, o.b, { fine: q.detail ? undefined : false, fill, part: 'items', sem: G.Sala3D ? it => G.Sala3D.owns(o, it) : null }); if (!out) { if (G.Sala3D) G.Sala3D.entra(o); return; }
    const grp = new THREE.Group(); grp.matrixAutoUpdate = false; const geos = [], meshes = [];
    for (const k in out.lv) { const g = out.lv[k]; if (!g || g.empty) continue; const geo = g.build(true); geos.push(geo); const m = new THREE.Mesh(geo, o.MI); m.receiveShadow = true; o.shade(m); m.matrixAutoUpdate = false; grp.add(m); yield; }
    // (the furniture modelled: one instanced mesh a model's part and pattern, every piece of that model one instance of it, its
    // colour the instance's — D-712. The building the body is in, or at its door, at the near level; the others, the middle one)
    const MT = new THREE.Matrix4(), CL = new THREE.Color();
    for (const G0 of instGroups(out, lod)) { const geo = G.Movel3D.partGeo(G0.name, G0.pt, G0.pat); if (!geo) continue;
      const m = new THREE.InstancedMesh(geo, o.MI, G0.list.length); m.name = 'movel:' + G0.name + '/' + G0.pt; m.receiveShadow = true; o.shade(m); m.matrixAutoUpdate = false;
      G0.list.forEach(([e, col], k) => { MT.fromArray(e); m.setMatrixAt(k, MT); const L = R3.lin(col); m.setColorAt(k, CL.setRGB(L[0], L[1], L[2])); });
      m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; m.computeBoundingSphere(); grp.add(m); meshes.push(m); yield; }
    if (G.Dentro3D && G.Dentro3D.prepara) { yield* G.Dentro3D.prepara(o); yield; } // (the places of what the building shows, and in a palace the meshes of each room of it, found in steps of their own)
    // (whole: from here to the end in one step — the old furniture out as the new one goes in)
    if (G.Dentro3D && G.Dentro3D.draw) G.Dentro3D.draw(o, grp, meshes); // (what the building shows, with its cause: its own meshes among these — P5, D-740)
    if (o.items) { o.grp.remove(o.items.grp); for (const g of o.items.geos) g.dispose(); for (const m of o.items.meshes) m.dispose(); }
    o.grp.add(grp); o.items = { grp, geos, meshes, item: out.item }; o.fill = fillSig(fill); o.fillT = G.S.clock; o.look = out.look; o.lod = lod;
    if (G.Sala3D) G.Sala3D.entra(o); // (a noble room just made whole: in, in the frame its pieces left the furniture — D-1201)
  }
  // (the instanced meshes an inside's furniture makes: one a model's part and pattern — at a level —, each with its pieces' frames and
  // colours: the draw calls the furniture costs. For the proofs too)
  function instGroups(out, lod) {
    const groups = new Map();
    for (const q of out.inst) for (const [pt, col, pat] of q.parts) { const name = lod ? q.lod1 : q.name; const key = name + '/' + pt + '/' + pat;
      let G0 = groups.get(key); if (!G0) groups.set(key, G0 = { name, pt, pat, list: [] }); G0.list.push([q.m, col]); }
    return [...groups.values()];
  }
  B3.instGroups = instGroups;
  // (the level the furniture of an inside is drawn at: near where the qualities carry detail and the body is in it or by its door;
  // the middle level otherwise — the other insides open round it, the lean qualities)
  function furnLod(b) {
    const q = R3.Q(); if (!q.detail) return 1; const v0 = G.Possess && G.Possess.body && G.Possess.body(); if (!v0) return 0;
    if (v0.inside === b.id) return 0; const L = TL(); const X = v0.x * L, Z = v0.y * L;
    return Math.hypot(Math.max(b.x * L - X, 0, X - (b.x + b.w) * L), Math.max(b.y * L - Z, 0, Z - (b.y + b.h) * L)) < 3 ? 0 : 1;
  }
  // (the furniture's shapes are shared — Movel3D.partGeo —, never thrown away; each instanced mesh's own frames and colours are)
  function dropOpen(o) { if (G.Sala3D) G.Sala3D.drop(o); if (o.boca) o.boca.raio.larga(); if (o.grp.parent) o.grp.parent.remove(o.grp); for (const g of o.geos) g.dispose(); if (o.items) { for (const g of o.items.geos) g.dispose(); for (const m of o.items.meshes) m.dispose(); } }
  let moving = false; // (a leaf of a door turning this frame: the flames' pictures of the shadows made again — FX3D)
  B3.leavesMoving = () => moving;
  // (an open leaf hangs on its jamb: where the eye's cut takes the wall there, the leaf goes with it — cut alone it was half a plank standing in
  // the air, L-2635 —; a shut one is in the wall and gives way with it, point by point)
  // (does a thing at this place hang on a wall that gave way to the eye? — the flame of a lamp on it is not drawn, its light stays: FX3D)
  B3.vaiComParede = (X, Y, Z, L) => (L || olho).some(c => c.parede && X > c[0] - PENDE[0] && Y > c[1] + PENDE[1] && Z > c[2] - PENDE[0] && X < c[3] + PENDE[0] && Y < c[4] + 0.3 && Z < c[5] + PENDE[0]); // (L: other boxes than the frame's, for a proof)
  let olho = []; B3.semBatente = (l, X, Y, Z) => Math.abs(l.cur) > 0.15 && olho.some(c => X > c[0] && Y + 1 > c[1] && Z > c[2] && X < c[3] && Y + 1 < c[4] && Z < c[5]);
  function stepOpen(o, rdt, focus) {
    const In = G.Interiors, b = o.b; const k = 1 - Math.exp(-7 * rdt);
    // (the leaves: open as the world has its doors; a creak and a knock as one turns, as loud as it is near — and the doors standing
    // open, for the light: the sky comes in through them, G.Luz3D)
    // (an inner one opens for who passes too, as the world has them at it or as the eye sees them, and shuts behind them: the light is not
    // baked again for that breath of a door — only for one that stands open; the eye sees through it while it is ajar, o.vao)
    o.open = new Set(); o.vao = new Set(); const passa = G.People3D && G.People3D.nasPortas ? G.People3D.nasPortas(b) : null;
    for (const l of o.leaves) {
      const st = In.doorState(b, l.f.id), inner = !o.p.doors[l.f.id].outer; const open = !!st && (st.state === 'aberta' || (inner && !!passa && passa.has(l.f.id) && st.state !== 'arrombada')); const w = open ? l.f.swing * (l.f.abre || ABRE) : 0; if ((open && !(inner && (st.by === 'passagem' || st.state !== 'aberta'))) || (st && st.state === 'arrombada')) o.open.add(l.f.id); // (a door broken in lets the light through as an open one does)
      if (l.was !== undefined && open !== l.was && G.Audio && G.Audio.porta) G.Audio.porta(b, l.f.id, open ? 'abre' : 'fecha'); // (heard where the leaf is, in the echo of the ear's room: L-2352)
      l.was = open; const c0 = l.cur; l.cur += (w - l.cur) * k; l.m.rotation.y = l.f.yaw + l.cur; if (Math.abs(l.cur - c0) > 1e-3) moving = true;
      if (o.open.has(l.f.id) || Math.abs(l.cur) > 0.01) o.vao.add(l.f.id); // (what it lets the eye see, till it is quite shut)
      l.fora = !!(st && st.state === 'arrombada'); l.m.visible = !l.fora && !l.nobre && !B3.semBatente(l, l.f.at[0], l.f.at[1], l.f.at[2]); // (a door broken in: its leaf lies fallen inside — G.Dentro3D, T7 D-882 —, the doorway empty; a noble leaf on its hinges — Sala3D, D-1283: turned with this one)
    }
    // (a lid lifts while the body goes through its hole: the flight it climbs on the stair the lid closes)
    const fl = G.Avatar && G.Avatar.flight ? G.Avatar.flight() : null;
    for (const l of o.lids) { const up = fl && fl.b === b.id && fl.s === l.f.id ? 1.35 : 0; l.cur += (up - l.cur) * k; l.m.rotation.x = -l.cur; }
    // (the flames inside: the ones the light of the inside has, with its cause — the fires while the world has them burning,
    // G.Atmos.fire: the family asleep, the hearth is out —, the lamps with someone awake, G.Atmos.lit —; read once a second of
    // the world, as the light reads them: G.Luz3D.sources. Each flame says the building it burns in, so its light stays in
    // there: FX3D)
    if (o.homeT !== G.S.clock) { o.homeT = G.S.clock; let n = 0; for (const v of G.S.villagers.values()) if (v.inside === b.id) n++; o.people = n;
      o.src = G.Luz3D ? G.Luz3D.sources(b, o.p) : []; }
    const L = TL(), X0 = b.x * L, Z0 = b.y * L, Y0 = o.out.at[1];
    for (const s of o.src || []) B3.flames.push(chamaDe(o, s, X0, Y0, Z0));
  }
  // (a source's flame. A torch in the hand of a noble lamp burns at its head, not over the middle of its foot: L-2578)
  function chamaDe(o, s, X0, Y0, Z0) { const b = o.b, bo = s.fire && !s.leito ? bocaDe(o, s) : null; if (bo) return [bo.chamas[0][0], bo.chamas[0][1], bo.chamas[0][2], 0.45 + s.forca * 0.45, b.id, 'i' + b.id + ':' + s.id, null, bo]; const B = bicosDe(o, s), w = B && s.kind === 'braseira' ? B[0] : null;
    return [w ? w[0] : X0 + s.x, w ? w[1] - 0.02 : Y0 + s.y - (s.fire ? 0.3 : 0.06), w ? w[2] : Z0 + s.z, s.fire ? 0.45 + s.forca * 0.45 : s.kind === 'vela' ? 0.12 : s.kind === 'lamparina' ? 0.15 : 0.32, b.id, 'i' + b.id + ':' + s.id, B]; // (a candle's flame and a lamp's, their own size — not a torch's: L-1882)
  }
  // (where a fire burns in the piece it burns in, in the world — G.Luz3D.boca: its bed of coals, the foot of each tongue, its light —, or null: L-2349g. Found once a reading of the lights)
  function bocaDe(o, s) {
    const g = G.Movel3D ? G.Movel3D.gen() : 0; if (s.boca !== undefined && s.gen === g && s.daSala === o.sala) return s.boca; s.boca = null; s.gen = g; s.daSala = o.sala; const it = o.p.items.find(q => q.id === s.id); if (!it || !G.Luz3D.boca) return null;
    const MV = G.Movel3D, look = MV && MV.look(o.b), mv = look ? MV.pick(it.kind, look.civ, it.w, it.d, it.h, look.rico >= 2 ? 'rico' : '') : null, nb = brasaNobre(o, it), q = G.Luz3D.boca(it, mv ? mv.name : '', nb || (mv ? MV.anchorsOf(mv) : null)); if (!q) return null;
    const L = TL(), l = o.p.levels.find(e => e.lv === it.lv) || { y: 0 }, c = Math.cos(it.ry || 0), t = Math.sin(it.ry || 0), X = o.b.x * L + it.x, Y = o.out.at[1] + l.y + (it.y || 0) + FLOOR_UP, Z = o.b.y * L + it.z; const P = a => [X + a[0] * c + a[2] * t, Y + a[1], Z - a[0] * t + a[2] * c];
    return (s.boca = { id: +String(it.id).split(':').pop() || 1, leito: P(q.leito), w: q.leito[3], d: q.leito[4], r: q.r || 0, ry: it.ry || 0, sobe: q.sobe || 0, chamas: q.chamas.map(a => [...P(a), a[3]]), luz: P(q.luz), forca: q.forca || 1, largo: q.largo ? Object.assign({ w: q.leito[3], d: q.leito[4], r: q.r || 0, ry: it.ry || 0 }, q.largo) : null });
  }
  // (the embers of a hearth its people's own model draws — Sala3D —, as that model has them, in the piece's frame; null, the furniture's: the painted hearth of Greece has its ash a hand higher than the plain one, and the fire burnt under it — L-2959d)
  function brasaNobre(o, it) { const Sa = G.Sala3D, q = Sa && Sa.posta && Sa.owns(o, it) ? Sa.posta(o.b, it) : null; return q ? G.Nobre3D.brasa(Sa.povoDe(o.b), q.nome, q.k) : null; }
  // (the wicks of a stand of the plan, in the world: the noble model's (Sala3D), the furniture's own (its model's anchor chama), or none told —
  // the flame at the middle of its top —; found once a reading of the lights: D-1303)
  B3.bicosDe = bicosDe; function bicosDe(o, s) {
    const g = G.Movel3D ? G.Movel3D.gen() : 0; if (s.bicos !== undefined && s.daSala === o.sala && s.gen === g) return s.bicos; s.bicos = null; s.daSala = o.sala; s.gen = g; // (found again when the noble room comes in or a pack does: with the clock still — a menu, a photo — the reading lasts, L-2557)
    if (s.kind !== 'lamparina' && s.kind !== 'vela' && s.kind !== 'braseira') return null; const it = o.p.items.find(q => q.id === s.id); if (!it) return null;
    if (G.Sala3D && G.Sala3D.owns(o, it)) return (s.bicos = G.Sala3D.bicos ? G.Sala3D.bicos(o, it.id) : null); if (s.kind === 'braseira') return null;
    const MV = G.Movel3D, look = MV && MV.look(o.b); if (!look) return null; const L = TL(), l = o.p.levels.find(q => q.lv === it.lv) || { y: 0 }, c = Math.cos(it.ry || 0), t = Math.sin(it.ry || 0); const X = o.b.x * L + it.x, Y = o.out.at[1] + l.y + (it.y || 0) + FLOOR_UP, Z = o.b.y * L + it.z;
    const B = MV.anchors(it.kind, look.civ, it.w, it.d, it.h, look.rico >= 2 ? 'rico' : '').filter(a => a.k === 'chama').map(a => [X + a.x * c + a.z * t, Y + a.y, Z - a.x * t + a.z * c]); return (s.bicos = B.length ? B : null);
  }
  // the openings of the inside the eye is in (D-708), for the town cut by them: [[4 corners [X, Y, Z] round the opening], …] in the
  // world — every window and open way of its outer walls, every door of them standing open, the court open over it —, with its building (.b);
  // or null (the eye in no inside drawn: the town is the town). Only seen
  // (a porch, all columns and air — a temple's portico, its peristyle, its yard; a market's open hall —, is the open air: the door that gives on it
  // shows the town past the columns, and who stands in it is out of doors. Not the court inside a shell, which has its own opening, over it — L-2682)
  // (a gallery upstairs is a loft, under the roof; the temple's, at the ground, goes round it outside. A gate's passage has its way out and no walls of its own)
  const AR = { portico: 1, pronaos: 1, peristilo: 1, plataforma: 1, passagem: 1 }, soAr = (m, olho) => !!(m.open || AR[m.fn] || (!olho && m.fn === 'galeria' && !(m.lv || 0)));
  const aoAr = (p, lv, x, z, olho) => { const em = m => (m.lv || 0) === lv && x > m.r[0] - 0.05 && x < m.r[2] + 0.05 && z > m.r[1] - 0.05 && z < m.r[3] + 0.05, ct = p.shell.court; if (ct && x > ct[0] && x < ct[2] && z > ct[1] && z < ct[3]) return false;
    return p.rooms.some(m => soAr(m, olho) && em(m)) && !p.rooms.some(m => !soAr(m, false) && em(m)); };
  // the openings of a plan to the open air, in its lot's frame and from its floor: [{ door (the leaf that closes it, or -1), q: [4 corners], alto (how high what is seen through it stands) }, …]
  // (a wall that is air — columns, arches, a rail, a fence, a bare edge — is one from end to end, up to its storey's top: from the Roman court the town's trees
  // are seen between the columns, not only by the way through them)
  const VAZADO = { colunata: 1, arcada: 1, cerca: 1, borda: 1, parapeito: 1, 'guarda-corpo': 1 };
  B3.aberturas = function (p) {
    const out = [], K = G.Interiors.CELL, g = p.grid, cellAt = (lv, x, z) => { const lg = g && g.lv[lv]; const i = Math.floor(x / g.cs), j = Math.floor(z / g.cs); return !lg || i < 0 || j < 0 || i >= g.n || j >= g.n ? K.OUT : lg[j * g.n + i]; };
    const deFora = (w, x, z, tx, tz) => { const o = w.t / 2 + 0.2, fora = (x, z) => cellAt(w.lv || 0, x, z) === K.OUT || aoAr(p, w.lv || 0, x, z); return fora(x - tz * o, z + tx * o) !== fora(x + tz * o, z - tx * o); }; // (the open air on one side of it, a room on the other)
    const vao = (w, tx, tz, at, a, y0, y1, door) => { const cx = w.a[0] + tx * at, cz = w.a[1] + tz * at; out.push({ door, q: [[cx - tx * a, y0, cz - tz * a], [cx + tx * a, y0, cz + tz * a], [cx + tx * a, y1, cz + tz * a], [cx - tx * a, y1, cz - tz * a]] }); };
    p.walls.forEach((w, i) => { const l = p.levels.find(q => q.lv === (w.lv || 0)), len = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]); if (!l || !len) return; const tx = (w.b[0] - w.a[0]) / len, tz = (w.b[1] - w.a[1]) / len;
      if (VAZADO[w.kind]) { let sim = false; for (let k = 0.3; k < len && !sim; k += 0.6) sim = deFora(w, w.a[0] + tx * k, w.a[1] + tz * k, tx, tz); if (sim) vao(w, tx, tz, len / 2, len / 2 + w.t, l.y, l.y + Math.max(w.h || 0, l.h || 0) + 0.1, -1); return; }
      for (const h of p.holes) if (h.wall === i && deFora(w, w.a[0] + tx * h.at, w.a[1] + tz * h.at, tx, tz)) vao(w, tx, tz, h.at, h.w / 2 + 0.05, l.y + (h.sill || 0), l.y + (h.sill || 0) + h.h, h.door >= 0 && p.doors[h.door] && p.doors[h.door].kind !== 'vao' && p.doors[h.door].kind !== 'grade' ? h.door : -1); });
    const ceu = (r, y, alto) => out.push({ door: -1, alto, q: [[r[0], y, r[1]], [r[2], y, r[1]], [r[2], y, r[3]], [r[0], y, r[3]]] });
    if (p.shell.court) ceu(p.shell.court, p.shell.eave);
    // (the opening of a lantern, D-1245: what is seen up through it is its own shaft and cap, on the roof of this very building, and the sky)
    for (const l of (p.lanternas || []).concat(G.Luz3D ? G.Luz3D.fumeiro(p) : [])) ceu(l.r, l.y, l.yc + 3); // (and the smoke's mouth of a house)
    // (the hatch of a stair onto a terrace: the open air over it)
    for (const st of p.stairs || []) { const l = st.hole && p.levels.find(q => q.lv === st.lv1); if (l && aoAr(p, l.lv, (st.hole[0] + st.hole[2]) / 2, (st.hole[1] + st.hole[3]) / 2)) ceu(st.hole, l.y); }
    return out;
  };
  B3.portals = function (X, Y, Z) {
    for (const o of opened.values()) {
      const c = o.out && o.out.cut; if (!c) continue;
      const inn = c.round ? Math.hypot(X - c.at[0], Z - c.at[1]) < c.r && Y > c.y[0] && Y < c.y[1] : X > c.at[0] && Y > c.at[1] && Z > c.at[2] && X < c.at[3] && Y < c.at[4] && Z < c.at[5];
      if (!inn) continue; const l0 = o.p.levels.reduce((q, l) => (o.out.at[1] + l.y < Y && (!q || l.y > q.y) ? l : q), null); if (l0 && aoAr(o.p, l0.lv || 0, X - o.b.x * TL(), Z - o.b.y * TL(), true)) return null;
      // (and a cut of the camera's that takes a piece of an outer wall — the body going out at its door, a round hut — opens the town where no plan has an opening)
      const m = 0.07; if (G.Cam3D && G.Cam3D.cutBoxes && G.Cam3D.cutBoxes().some(q => (c.round ? Math.hypot(Math.max(Math.abs(q[0] - c.at[0]), Math.abs(q[3] - c.at[0])), Math.max(Math.abs(q[2] - c.at[1]), Math.abs(q[5] - c.at[1]))) > c.r + m : q[0] < c.at[0] - m || q[2] < c.at[2] - m || q[3] > c.at[3] + m || q[5] > c.at[5] + m))) return null;
      if (!o.portalSet) { const L = TL(), X0 = o.b.x * L, Z0 = o.b.y * L, Y0 = o.out.at[1]; o.portalSet = B3.aberturas(o.p).map(a => { const q = a.q.map(c => [X0 + c[0], Y0 + c[1], Z0 + c[2]]); if (a.alto) q.alto = Y0 + a.alto; return { door: a.door, q }; }); }
      const P = o.portalSet.filter(q => q.door < 0 || (o.vao && o.vao.has(q.door))).map(q => q.q); P.b = o.b; return P;
    }
    return null;
  };
  // (more cuts than the shader has room for — a block of three storeys, a window a room —: the ones nearest the eye's place go in, in their
  // order; the list's last, the court's own, was the one left out, and the town's painted wall stood over every door on it, L-2287)
  B3.cutsNear = function (cuts, n, f) {
    if (cuts.length <= n) return cuts; if (n <= 0) return [];
    const d = c => { const x = Math.max(c[0] - f.X, 0, f.X - c[3]), z = Math.max(c[2] - f.Z, 0, f.Z - c[5]), y = Number.isFinite(f.Y) ? Math.max(c[1] - f.Y - 1, 0, f.Y - c[4]) : 0; return x * x + y * y + z * z; };
    const L = cuts.map((c, k) => [d(c), k]).sort((a, c) => a[0] - c[0] || a[1] - c[1]).slice(0, n).map(q => q[1]).sort((a, c) => a - c); return L.map(k => cuts[k]);
  };
  // the rooms of a plan and the ways the eye has from one to another (D-1207), in its lot's frame and from its floor: [{ a, b — their places in p.rooms, -1
  // the open air —, door (the leaf that closes it, or -1), q: [4 corners], or null where nothing parts them, n: the way from a to b through it }, …]: every hole
  // of a wall between two, at each height of it; what is left open over a low wall; a wall that is air; a stair's hatch; a line between two rooms with no wall on it. Pure
  B3.ligas = function (p) {
    const out = [], K = G.Interiors.CELL, g = p.grid, nv = new Map(p.levels.map(l => [l.lv, l])), R = p.rooms.map(m => { const l = nv.get(m.lv || 0) || { y: 0, h: 3 }; return { r: m.r, y0: l.y, y1: m.open ? 1e3 : l.y + l.h, ar: !!m.open }; });
    for (const a of p.abertos || []) if (R[a.room]) R[a.room].y1 = Math.max(R[a.room].y1, a.y0 + a.h);
    const naGrade = (lv, x, z) => { const lg = g && g.lv[lv], i = Math.floor(x / g.cs), j = Math.floor(z / g.cs); return !lg || i < 0 || j < 0 || i >= g.n || j >= g.n ? K.OUT : lg[j * g.n + i]; }, andar = y => { let q = 0; for (const l of p.levels) if (l.y <= y + 0.01 && l.lv > q) q = l.lv; return q; };
    // (what is at a point: of the rooms over whose floor it is and under whose ceiling, the highest; over the void of a loft, the hall under it; else the open air)
    const em = (x, y, z) => { let k = -1, sob = -1; R.forEach((q, i) => { if (x < q.r[0] - 0.06 || x > q.r[2] + 0.06 || z < q.r[1] - 0.06 || z > q.r[3] + 0.06 || y < q.y0 - 0.25) return; if (sob < 0 || q.y0 > R[sob].y0) sob = i; if (y < q.y1 + 0.25 && (k < 0 || q.y0 > R[k].y0)) k = i; }); return k >= 0 || sob < 0 || naGrade(andar(y), x, z) !== K.VOID ? k : sob; };
    const par = (P, door, q, n) => { for (const s of P) { const [a, b] = s.split(',').map(Number); out.push({ a, b, door, q, n }); } }; // (P: 'a,b', a on the side n comes from)
    p.walls.forEach((w, i) => { const l = nv.get(w.lv || 0), len = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]); if (!l || !len) return; const tx = (w.b[0] - w.a[0]) / len, tz = (w.b[1] - w.a[1]) / len, o = w.t / 2 + 0.12, topo = l.y + Math.max(w.h || 0, l.h || 0) + 0.1;
      const lados = (us, ys) => { const P = new Set(); for (const u of us) for (const y of ys) { const x = w.a[0] + tx * u, z = w.a[1] + tz * u, a = em(x - tz * o, y, z + tx * o), b = em(x + tz * o, y, z - tx * o); if (a !== b) P.add(a + ',' + b); } return P; }, nw = [tz, 0, -tx];
      const quad = (u0, u1, y0, y1) => { const x0 = w.a[0] + tx * u0, z0 = w.a[1] + tz * u0, x1 = w.a[0] + tx * u1, z1 = w.a[1] + tz * u1; return [[x0, y0, z0], [x1, y0, z1], [x1, y1, z1], [x0, y1, z0]]; }; const us = []; for (let u = 0.25; u < len; u += 0.5) us.push(u); if (!us.length) us.push(len / 2);
      if (VAZADO[w.kind]) { par(lados(us, [l.y + 0.3, l.y + (w.h || 1) * 0.5, l.y + (w.h || 1) + 0.3, topo - 0.4]), -1, quad(-w.t, len + w.t, l.y - 0.1, topo), nw); return; }
      if (w.h < l.h - 0.25) par(lados(us, [l.y + w.h + 0.2, l.y + l.h - 0.1]), -1, quad(0, len, l.y + w.h, l.y + l.h + 0.1), nw);
      for (const h of p.holes) if (h.wall === i) { const y0 = l.y + (h.sill || 0), d = h.door >= 0 && p.doors[h.door], m = Math.max(0, h.w / 2 - 0.1); par(lados([h.at - m, h.at, h.at + m], [y0 + 0.15, y0 + h.h / 2, y0 + h.h - 0.15]), d && d.kind !== 'vao' && d.kind !== 'grade' ? h.door : -1, quad(h.at - h.w / 2 - 0.05, h.at + h.w / 2 + 0.05, y0 - 0.05, y0 + h.h + 0.05), nw); } });
    for (const st of p.stairs || []) { const l = st.hole && nv.get(st.lv1), r = st.hole; if (!l) continue; const P = new Set(), cx = (r[0] + r[2]) / 2, cz = (r[1] + r[3]) / 2, a = em(cx, l.y - 0.6, cz); for (const x of [r[0] - 0.2, cx, r[2] + 0.2]) for (const z of [r[1] - 0.2, cz, r[3] + 0.2]) { const b = em(x, l.y + 0.6, z); if (a !== b) P.add(a + ',' + b); } par(P, -1, [[r[0], l.y, r[1]], [r[2], l.y, r[1]], [r[2], l.y, r[3]], [r[0], l.y, r[3]]], [0, 1, 0]); }
    // (a side of a room, or the line where two meet, x = c or z = c from a0 to a1 over a floor at y: the stretches of it where no wall stands)
    const nus = (ex, c, a0, a1, y) => { let L = [[a0, a1]]; const k = ex ? 0 : 1; for (const w of p.walls) { const l = nv.get(w.lv || 0); if (!l || VAZADO[w.kind] || Math.abs(w.a[k] - c) > 0.3 || Math.abs(w.b[k] - c) > 0.3 || l.y > y + 0.4 || l.y + w.h < y + 1.8) continue; const p0 = Math.min(w.a[1 - k], w.b[1 - k]) - w.t / 2, p1 = Math.max(w.a[1 - k], w.b[1 - k]) + w.t / 2; L = L.flatMap(q => (p1 <= q[0] || p0 >= q[1] ? [q] : [[q[0], p0], [p1, q[1]]])).filter(q => q[1] - q[0] > 0.12); } return L; };
    const pano = (ex, c, p0, p1, y0, y1) => (ex ? [[c, y0, p0], [c, y0, p1], [c, y1, p1], [c, y1, p0]] : [[p0, y0, c], [p1, y0, c], [p1, y1, c], [p0, y1, c]]), nu = (ex, s) => (ex ? [s, 0, 0] : [0, 0, s]);
    // (a stair's well that goes on up over the storey it reaches, seen from the side: from the well's own height, through a window of its box, into the rooms round its head — L-2329b)
    for (const st of p.stairs || []) { const l = st.hole && nv.get(st.lv1), r = st.hole; if (!l) continue; const a = em((r[0] + r[2]) / 2, l.y - 0.6, (r[1] + r[3]) / 2); if (a < 0 || R[a].y1 < l.y + 1) continue; for (const ex of [true, false]) for (const s of [-1, 1]) { const u = ex ? 0 : 1, v = 1 - u, c = r[s < 0 ? u : u + 2];
      for (const [p0, p1] of nus(ex, c, r[v], r[v + 2], l.y)) { const m = (p0 + p1) / 2, b = em(ex ? c + s * 0.3 : m, l.y + 1, ex ? m : c + s * 0.3); if (b >= 0 && b !== a) out.push({ a, b, door: -1, q: pano(ex, c, p0, p1, l.y, Math.min(R[a].y1, R[b].y1)), n: nu(ex, s) }); } } }
    // (two rooms that meet: one within the other, or edge to edge where no wall stands; and a side of one that no wall closes — a porch's: the open air)
    for (let i = 0; i < R.length; i++) { const A = R[i]; if (A.ar) out.push({ a: -1, b: i, door: -1, q: null });
      for (let j = i + 1; j < R.length; j++) { const B = R[j]; if (A.y0 > B.y1 - 0.3 || B.y0 > A.y1 - 0.3) continue; const ox = Math.min(A.r[2], B.r[2]) - Math.max(A.r[0], B.r[0]), oz = Math.min(A.r[3], B.r[3]) - Math.max(A.r[1], B.r[1]); if (ox < -0.12 || oz < -0.12) continue;
        if (ox > 0.12 && oz > 0.12) { if (Math.abs(A.y0 - B.y0) < 0.3) out.push({ a: i, b: j, door: -1, q: null }); continue; } const ex = ox < oz, u = ex ? 0 : 1, v = 1 - u, c = (Math.min(A.r[u + 2], B.r[u + 2]) + Math.max(A.r[u], B.r[u])) / 2, y0 = Math.max(A.y0, B.y0), y1 = Math.min(A.y1, B.y1, y0 + 30);
        for (const [p0, p1] of nus(ex, c, Math.max(A.r[v], B.r[v]), Math.min(A.r[v + 2], B.r[v + 2]), y0)) out.push({ a: i, b: j, door: -1, q: pano(ex, c, p0, p1, y0, y1), n: nu(ex, Math.sign(B.r[u] + B.r[u + 2] - A.r[u] - A.r[u + 2])) }); }
      if (!A.ar && !(p.shell && p.shell.kind === 'round')) for (const ex of [true, false]) for (const s of [-1, 1]) { const u = ex ? 0 : 1, v = 1 - u, c = A.r[s < 0 ? u : u + 2]; for (const [p0, p1] of nus(ex, c, A.r[v], A.r[v + 2], A.y0)) { let ar = false; for (let q = p0 + 0.1; q < p1 && !ar; q += 0.4) for (const y of [A.y0 + 0.4, A.y0 + 1.6, A.y1 - 0.3]) if (em(ex ? c + s * 0.5 : q, y, ex ? q : c + s * 0.5) < 0) { ar = true; break; } if (ar) out.push({ a: i, b: -1, door: -1, q: pano(ex, c, p0, p1, A.y0, A.y1), n: nu(ex, s) }); } } }
    return out;
  };
  // which rooms of an open inside the eye sees anything of (D-1207): from the ones it stands in — or the open air — through their open ways, each no more of
  // the picture than the one before lets it, and only from the side the eye is on (a sight goes straight: from the hall, over the court, never back in at a window): { vistos: the places of the rooms in p.rooms, luz: those and the ones an open way joins to them }; null: any.
  // E, the eye, in the world; VP, the picture's sixteen numbers (projection × view). Only seen
  const TODA = [-1, -1, 1, 1];
  B3.comodos = function (o, E, VP) {
    const at = o.out && o.out.at, p = o.p; if (!at || !p || !p.rooms || !p.walls) return null; const L = TL(), X0 = o.b.x * L, Z0 = o.b.y * L, Y0 = at[1];
    let Q = o.ligaSet; if (!Q || Q.p !== p) { const por = new Map(), nv = new Map(p.levels.map(l => [l.lv, l])); for (const l of B3.ligas(p)) { const c0 = l.q && l.q[0], q = { a: l.a, b: l.b, door: l.door, n: l.n, d: c0 && l.n ? l.n[0] * (X0 + c0[0]) + l.n[1] * (Y0 + c0[1]) + l.n[2] * (Z0 + c0[2]) : 0, q: l.q && l.q.map(c => [X0 + c[0], Y0 + c[1], Z0 + c[2]]) }; for (const k of [l.a, l.b]) { if (!por.has(k)) por.set(k, []); por.get(k).push(q); } }
      const alto = new Map((p.abertos || []).map(a => [a.room, a.y0 + a.h])); Q = o.ligaSet = { p, por, R: p.rooms.map((m, i) => { const l = nv.get(m.lv || 0) || { y: 0, h: 3 }; return [X0 + m.r[0], Y0 + l.y, Z0 + m.r[1], X0 + m.r[2], Y0 + (m.open ? 1e3 : Math.max(l.y + l.h, alto.get(i) || 0)), Z0 + m.r[3]]; }) }; }
    // (half a metre round the eye: in a doorway it is in both rooms. And where the camera has taken a wall away — cam3d's cut —, in all that the cut touches)
    const perto = (q, e) => { const out = []; Q.R.forEach((r, i) => { if (q[0] < r[3] + e && q[3] > r[0] - e && q[1] < r[4] + e && q[4] > r[1] - e && q[2] < r[5] + e && q[5] > r[2] - e) out.push(i); }); return out; };
    const ini = new Set(perto([E.x, E.y, E.z, E.x, E.y, E.z], 0.5)); if (!ini.size) ini.add(-1); for (const c of (G.Cam3D && G.Cam3D.cutBoxes && G.Cam3D.cutBoxes()) || []) { const T = perto(c, 0.1); if (T.length) { ini.add(-1); for (const k of T) ini.add(k); } }
    const tela = (q, r) => { let x0 = 9, y0 = 9, x1 = -9, y1 = -9, tras = 0; for (const c of q) { const w = VP[3] * c[0] + VP[7] * c[1] + VP[11] * c[2] + VP[15]; if (w < 0.1) { tras++; continue; } const x = (VP[0] * c[0] + VP[4] * c[1] + VP[8] * c[2] + VP[12]) / w, y = (VP[1] * c[0] + VP[5] * c[1] + VP[9] * c[2] + VP[13]) / w; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
      if (tras === q.length) return null; if (tras) return r; const v = [Math.max(r[0], x0 - 0.01), Math.max(r[1], y0 - 0.01), Math.min(r[2], x1 + 0.01), Math.min(r[3], y1 + 0.01)]; return v[2] > v[0] && v[3] > v[1] ? v : null; };
    const lado = (l, k) => (l.n[0] * E.x + l.n[1] * E.y + l.n[2] * E.z - l.d) * (l.a === k ? 1 : -1); // (how far past the way the eye stands already, going out of k by it)
    const passa = l => l.door < 0 || !!(o.vao && o.vao.has(l.door)); const V = new Map(), fila = []; const poe = (k, r) => { const q = V.get(k); if (!q) { V.set(k, r.slice()); fila.push(k); return; } if (r[0] >= q[0] - 1e-4 && r[1] >= q[1] - 1e-4 && r[2] <= q[2] + 1e-4 && r[3] <= q[3] + 1e-4) return; for (const i of [0, 1]) { q[i] = Math.min(q[i], r[i]); q[i + 2] = Math.max(q[i + 2], r[i + 2]); } if (!fila.includes(k)) fila.push(k); };
    for (const k of ini) poe(k, TODA); let n = 0; while (fila.length) { if (++n > 400) return null; const k = fila.shift(), r = V.get(k); for (const l of Q.por.get(k) || []) { if (!passa(l) || (l.q && lado(l, k) > 0.35)) continue; const v = l.q ? tela(l.q, r) : r; if (v) poe(l.a === k ? l.b : l.a, v); } }
    V.delete(-1); const luz = new Set(V.keys()), F = [...luz]; while (F.length) { const k = F.pop(); for (const l of Q.por.get(k) || []) if (passa(l)) { const m = l.a === k ? l.b : l.a; if (m >= 0 && !luz.has(m)) { luz.add(m); F.push(m); } } } return { vistos: new Set(V.keys()), luz };
  };
  // (the boxes of the cut, to the solid material: the box round them all first — most of the town is outside it)
  function setCut(boxes) {
    const n = Math.min(boxes.length, CUT_MAX); CUTU.n.value = n; if (!n) return;
    const lo = CUTU.lo.value, hi = CUTU.hi.value; lo.set(1e9, 1e9, 1e9); hi.set(-1e9, -1e9, -1e9);
    for (let k = 0; k < n; k++) { const c = boxes[k]; CUTU.a.value[k].set(c[0], c[1], c[2]); CUTU.b.value[k].set(c[3], c[4], c[5]); lo.min(CUTU.a.value[k]); hi.max(CUTU.b.value[k]); }
  }
  // where someone the world has inside a building drawn open stands, sits, lies or works: Interiors.placeOf, in the world's
  // metres — { X, Y, Z, yaw, st } — or null (not open: not drawn); the same for a step of the world. The state drawn is the
  // place's own when it says one (q.st: the rule of the house or of the work that gave the place — sleep, sit, eat, cook,
  // pray…), made a state the people's drawing has (Anim3D.resolve, P4); a place without one, the old one of its pose (one
  // sitting on the floor stands: never on a chair that is not there). And what the walk to it reads (D-750): the place as the
  // plan gives it (q, its storey lv, the plan p, the building b), the floor of the plinth (fy: a storey's floor is fy + its y)
  // and the place's key (k: another key, another place — the walk from the one to the other)
  const placeMemo = new Map(); let placeT = -1;
  const POSE_ST = { deitado: 'sleep', sentado: 'sit', trabalhando: 'interact' };
  const stOf = q => { const res = G.Anim3D && G.Anim3D.resolve; return q.st ? (res ? res(q.st) : q.st) : POSE_ST[q.pose] || 'idle'; };
  B3.openPlace = function (v) {
    if (!v || !(v.inside > 0)) return null; let o = opened.get(v.inside);
    // (an open shell — a fair —, its plan made: the same, without opening it)
    if (!o) { const b = G.S.buildings.get(v.inside); const S = b && B3.shellOf(b); if (!S || S.shell.kind !== 'aberta' || !S.p || !S.p.ok) return null; o = { b, p: S.p }; }
    if (placeT !== G.S.clock) { placeMemo.clear(); placeT = G.S.clock; }
    let pl = placeMemo.get(v.id); if (pl !== undefined) return pl; pl = null;
    const q = G.Interiors.placeOf(v);
    if (q && q.b === o.b) { const l = o.p.levels.find(x => x.lv === q.lv); const L = TL(); const y0 = G.Space.plinth(o.b).y0;
      pl = { X: o.b.x * L + q.x, Z: o.b.y * L + q.z, Y: y0 + (l ? l.y : 0) + (q.y || 0) + FLOOR_UP, yaw: Math.PI / 2 - (q.ry || 0), st: stOf(q),
        q, lv: q.lv, p: o.p, b: o.b, fy: y0 + FLOOR_UP, k: q.item ? q.item + ':' + q.q + ':' + q.lv : q.lv + ':' + q.x + ':' + q.z }; }
    placeMemo.set(v.id, pl); return pl;
  };
  // (the steps before a door that come down into the street stand out of the lot by rights, on the street's ground — lower
  // than the lot's on a slope, up to a few metres into it: Space.doorFlight —: the building's box leaves them out, the same in
  // every proof that measures it — Build3D.check, and Build3D.bounds for the e1 of the incarnation and the hunt —, L-310)
  const onStepOf = K => (X, Z) => !!K.steps && K.steps.some(r => X >= r[0] - 0.02 && X <= r[1] + 0.02 && Z >= r[2] - 0.02 && Z <= r[3] + 0.02);
  B3.bounds = function (b) {
    const g = R3.Geo(), gw = R3.Geo(); const K = kit(g, b); draw(g, gw, K, false);
    const P = g.p; const onStep = onStepOf(K); const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (let k = 0; k < P.length; k += 3) { if (onStep(P[k], P[k + 2])) continue; for (let a = 0; a < 3; a++) { lo[a] = Math.min(lo[a], P[k + a]); hi[a] = Math.max(hi[a], P[k + a]); } }
    if (lo[0] > hi[0]) return null;
    return { lo, hi, floor: K.y0, ground: [K.lo, K.hi] };
  };
  // (what a building costs to draw: its triangles — the solid body, the panes, the swaying grass — with what lies about it)
  B3.cost = function (b) {
    const g = R3.Geo(), gw = R3.Geo(), gp = R3.Geo(); const K = kit(g, b, gp); draw(g, gw, K, true);
    return { solid: g.p.length / 9, glass: gw.p.length / 9, plants: gp.p.length / 9 };
  };
  // the drawing's own proof (for the tests): every building near the body (or the ones given) drawn again — no number that
  // is not a number, nothing far out of its lot, nothing deep in the ground, a floor on its ground; and what lies about
  // them (Props3D.check). Gives back the list of what is wrong
  // (how much of the lying surfaces of a drawing — the faces turned up: a step, a plank, a slab — the ground as it is drawn
  // comes through: part of the face over the ground, part under it, in square metres; the faces all under it are hidden)
  function cutByGround(P, Nn) {
    const L = TL(); let area = 0, at = null, worst = 0;
    for (let k = 0; k + 8 < P.length; k += 9) {
      if (Nn[k + 1] < 0.85 || Nn[k + 4] < 0.85 || Nn[k + 7] < 0.85) continue;
      let lo = 1e9, hi = -1e9; const cx = (P[k] + P[k + 3] + P[k + 6]) / 3, cy = (P[k + 1] + P[k + 4] + P[k + 7]) / 3, cz = (P[k + 2] + P[k + 5] + P[k + 8]) / 3;
      for (const [X, Y, Z] of [[P[k], P[k + 1], P[k + 2]], [P[k + 3], P[k + 4], P[k + 5]], [P[k + 6], P[k + 7], P[k + 8]], [cx, cy, cz]]) { const d = Y - drawnAt(X / L, Z / L); if (d < lo) lo = d; if (d > hi) hi = d; }
      if (lo < -0.015 && hi > 0.005) { const ux = P[k + 3] - P[k], uz = P[k + 5] - P[k + 2], vx = P[k + 6] - P[k], vz = P[k + 8] - P[k + 2]; const a = Math.abs(ux * vz - uz * vx) / 2; area += a; if (-lo > worst) { worst = -lo; at = [+(cx / L).toFixed(1), +(cz / L).toFixed(1)]; } }
    }
    return { area, at, worst };
  }
  B3.check = function (list) {
    const S = G.S; const out = []; const L = TL(); if (!SH) return out; // (only once the 3D is made)
    if (!list) { const f = G.Possess && G.Possess.body && G.Possess.body(); const cx = f ? f.x : N / 2, cy = f ? f.y : N / 2; list = [...S.buildings.values()].filter(b => G.dist(b.x + b.w / 2, b.y + b.h / 2, cx, cy) < 14); }
    for (const b of list) {
      const g = R3.Geo(), gw = R3.Geo(), gp = R3.Geo(); const K = kit(g, b, gp); draw(g, gw, K, false);
      const P = g.p; let bad = 0, lo = 1e9, x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
      for (const arr of [P, g.n, gw.p, gp.p]) for (let k = 0; k < arr.length; k++) if (!Number.isFinite(arr[k])) bad++;
      // (the steps before a door that come down into the street — onStepOf —: not counted in how far it goes, nor in how low;
      // each tread stands on the ground under it, a hand into it — Space.doorFlight —, and its top over it: the cut by the
      // ground below says so)
      const onStep = onStepOf(K);
      for (let k = 0; k < P.length; k += 3) { if (onStep(P[k], P[k + 2])) continue; lo = Math.min(lo, P[k + 1]); x0 = Math.min(x0, P[k]); x1 = Math.max(x1, P[k]); z0 = Math.min(z0, P[k + 2]); z1 = Math.max(z1, P[k + 2]); }
      const tag = `${b.type}#${b.id}`;
      if (bad) out.push(`${tag}: ${bad} números que não são números`);
      const over = Math.max(b.x * L - x0, x1 - (b.x + b.w) * L, b.y * L - z0, z1 - (b.y + b.h) * L);
      // (a building drawn from its form keeps to its lot as the god's picture does: 0.3 m at most — a dragon's head, an eave;
      // the others, the old 1.6 m — L-261: the Great Pyramid's cone went 2 m out of its lot unseen)
      const outLim = b.built && B3.byForm(b) ? 0.3 : 1.6; // (a form's own limit where the building is drawn by it)
      if (b.type !== 'doca' && P.length && over > outLim) out.push(`${tag}: ${over.toFixed(2)} m fora do lote`);
      if (P.length && lo < K.lo - 1.2 && b.type !== 'doca') out.push(`${tag}: enterrado ${(K.lo - lo).toFixed(2)} m`); // (a quay's posts go down into the sea)
      if (P.length && lo > K.hi + 0.35) out.push(`${tag}: flutua ${(lo - K.hi).toFixed(2)} m`);
      if (K.y0 < K.lo - 0.05) out.push(`${tag}: piso abaixo do chão`);
      const cut = cutByGround(P, g.n); if (cut.area > 0.2) out.push(`${tag}: ${cut.area.toFixed(2)} m² de superfície deitada cortada pelo chão (até ${(cut.worst * 100).toFixed(0)} cm), perto de ${cut.at}`);
    }
    // (the walks of planks of the chunks of these buildings, drawn again for the proof alone: none cut by the ground)
    const C = 16, seen = new Set(); for (const b of list) { const cx = Math.floor(b.x / C), cy = Math.floor(b.y / C); const key = cx + ',' + cy; if (seen.has(key)) continue; seen.add(key);
      const g = R3.Geo(); walksInto(g, cx * C, cy * C, C, false); if (!g.p.length) continue; const cut = cutByGround(g.p, g.n);
      if (cut.area > 0.2) out.push(`passarelas do pedaço ${key}: ${cut.area.toFixed(2)} m² cortados pelo chão (até ${(cut.worst * 100).toFixed(0)} cm), perto de ${cut.at}`); }
    if (G.Props3D && G.Props3D.check) for (const p of G.Props3D.check(list)) out.push(p);
    return out;
  };
  // (for Props3D's proof: the building drawn again, with what lies about it, at full detail; its body's box and its door)
  B3.made = () => !!SH; // (the builders started: Build3D.init)
  B3.propsOf = function (b) { const g = R3.Geo(), gw = R3.Geo(), gp = R3.Geo(); const K = kit(g, b, gp, undefined, true); draw(g, gw, K, true); return K.body || null; };
  // (for the tests: the patterns a building's body is drawn with — {pattern code: points} — and the ones its people's
  // walls and roofs should have)
  B3.patsOf = function (b) {
    const g = R3.Geo(), gw = R3.Geo(); const K = kit(g, b); draw(g, gw, K, false);
    const out = {}; for (const c of g.q || []) { const q = B3.patOf(c); out[q] = (out[q] || 0) + 1; } const st = stuff(b); /* (the pattern itself: a slope of straw or turf carries its lie in the code, and its people's roof was not found in it) */ const P = palOf(b);
    // (a building drawn from its shell has the walls and the roof its shell says — the stuff its people build that type of,
    // the kind of roof they give it: the hut of the south of wattle and daub under straw, as the drawing has it — T-151)
    const sh = (B3.shellOf(b) || {}).shell; const kind = sh ? ROOFK[sh.roof && sh.roof.kind] || P.kind : P.kind;
    const roof = kind === 'flat' ? (st.tile === 'mud' ? 'mud' : 'slab') : kind === 'turf' || (!sh && styleOf(b) === 'nordico') ? 'turf' : kind === 'thatch' ? 'thatch' : st.tile;
    // (the half-timber of the classical lands is timber standing out of plaster now: its wall is the plaster between)
    const wall = sh ? OUTPAT[sh.mat] || 'plaster' : styleOf(b) === 'nordico' ? 'plankV' : st.wall === 'frame' ? 'plaster' : st.wall;
    return { pats: out, wall: PAT[wall], roof: PAT[roof] };
  };
  // what stands on a tile, and how high (for the camera, so it does not go through roofs): the top its near picture really
  // reaches, once drawn; the type's height before that
  B3.heightAt = function (i) {
    const S = G.S; const b = S.occ[i] && S.buildings.get(S.occ[i]);
    if (b && b.blocks) { const t = B3.tops.get(b.id); return t === undefined ? heightOf(b) : Math.max(1, t - W.maxH(i % N, (i / N) | 0, 1, 1) * HM()); }
    const w = S.wall[i]; return w === 1 || w === 2 || w === 4 ? 6 : 0;
  };
  // is a point (metres) in the stones of a wall or a gate, give or take m? (no wall here: false)
  B3.wallSolid = function (X, Y, Z, m) {
    const x = Math.floor(X / TL()), y = Math.floor(Z / TL()); if (!W.inb(x, y)) return false; const bs = wallBoxes(x, y); if (!bs) return false;
    for (const q of bs) if (Math.abs(X - q[0]) < q[3] / 2 + m && Math.abs(Z - q[2]) < q[5] / 2 + m && Y > q[1] - m && Y < q[1] + q[4] + m) return true;
    return false;
  };
})(window.G);
