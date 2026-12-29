'use strict';
// ============================================================
//  Body3D: the people's bodies as one continuous skin — the
//  meshes of js/bodymesh.js (made by arte/corpo.py) bent on the
//  graphics card by the bones People3D's rig computes (pelvis,
//  trunk, head, arms, hands, legs, feet: P3.rig, the same frames
//  P3.body always made). Every person drawn is one row of a
//  texture of numbers: their bones' matrices, then the colours
//  and the measures of their clothes and face (P3.look). One
//  draw call a mesh for the whole crowd: a mesh is told which
//  rows wear it (a hairstyle, a dress). The paint of the body —
//  the tunic, the sleeves, the trousers, the boots, the belt,
//  the brows, the lips, the eyes that look and blink — is made
//  in the shader from the point's place on the body as it was
//  modelled, so it stays where it belongs whatever the pose.
//  Only seen: nothing here is saved, nothing changes the world.
//  If it cannot start (no data, a shader refused), People3D
//  keeps drawing its old pieces.
// ============================================================
(function (G) {
  const B3 = G.Body3D = { ready: false, failed: null, rows: 0, calls: 0, lod: true }; // (lod: the far ones in the lighter meshes — off only to measure)
  let THREE = null, scene = null;
  const MAXR = 96; // (rows: People3D's MAX — the bodies drawn whole, the living and the dead)
  let D = null, NB = 0, PB = 0, TW = 0, buf = null, tex = null, mat = null, matL = null, depth = null, TU = null, JIDX = null;
  B3.rim = { value: 0.2 }; // (the edge light's strength: People3D sets it from the sky of the hour)
  // the skin in the light (D-1426, L-2813): how much the eye takes the colour of a warm light for the light and not for the skin (0 all of it
  // paints the skin, 1 none; a cool one has its own share, b3olho) · the blood near the surface · the sheen of the skin's own oil · how
  // much of the genes' chroma is painted: the picture's own curve and grade give the rest back (measured: qa/visual/gente-luz.js pele. At 0.45
  // and 0.72 the pale ones went a grey mauve in the shade and under the noon sun: L-2833)
  B3.pele = { value: { x: 0.6, y: 1, z: 1, w: 0.82 } };
  // (the eye's opening, for the skin's own shoulder: a pale face two steps from a hall's fire was a white hole — it stops at a bright skin)
  B3.expo = { get value() { const r = G.Realm && G.Realm.renderer && G.Realm.renderer(); return r ? r.toneMappingExposure : 1; } };
  // (the body the player lives in, in a weave of holes when the eye comes near its head — a stair, a loft, a gap: G.Cam3D.bodyFade,
  // D-736 —: its row, found by its look in B3.put, and how much of it goes. Only seen: the shadow keeps the whole body)
  B3.fadeRow = { value: -10 }; B3.fade = { value: 0 };
  const MESH = {}; // name → { mesh, geo, rows (Float32Array), n }
  // (22a, D-553: the face's bones, at the end of the list — the jaw, the upper and the lower lid of each eye — turned from the head)
  const FACE_BONES = ['jaw', 'lidUL', 'lidUR', 'lidLL', 'lidLR'];
  let FB = null, FOFF = null; const FR = [];
  let inv = null; // the bones' inverse bind matrices (the rig in its bind pose, inverted)
  const WT = 49, NW = 13, PT = (NW - 1) * 4; // (22a) the shape's weights: one a target of G.Feicao.ALVOS, four a texel, from 49; the last texel (PT) the paint of the genes
  const NP = WT + NW; // texels of params and colours a row (20), the cloth's state and the joints it is kept off (20), more of the face (1), the buttocks (2),
  // (22a) the face's bones as turned and the girth (43: the upper lid, the lower lid, the jaw, how wide the body is to its cloth), the face's
  // channels (44–48, G.Rosto's order), the shape's weights (49–61)
  B3.MAXR = MAXR;
  // (the joints a cape and a skirt are kept off, in the order of their texels from 22: the hips and the neck — the trunk's
  // axis —, the chest's side and front axes, then shoulder, elbow, wrist of each arm, hip, knee, ankle of each leg)
  const JOINTS = ['pel', 'head', null, null, 'shL', 'faL', 'hdL', 'shR', 'faR', 'hdR', 'thL', 'snL', 'ftL', 'thR', 'snR', 'ftR'];
  // (and, at 38 and 39, the shoulder caps' middles — the deltoids, which turn with the arms under a cloak's yoke; at 41 and
  // 42 the buttocks' middles, which a seat pushes back and out under a skirt — they go half as the thigh goes, as the skin)
  const CAP = [0.016, -0.05, 0], SEAT = [0.072, 0.873, -0.052];

  // ------------------------------ the data ------------------------------
  function bytes(s) { const b = atob(s); const u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
  function geometryOf(m) {
    const g = new THREE.InstancedBufferGeometry(); const n = m.n;
    const q = new Uint16Array(bytes(m.pos).buffer); const pos = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) pos[i * 3 + k] = m.lo[k] + q[i * 3 + k] * m.sc[k];
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(bytes(m.nor).buffer), 3, true));
    g.setAttribute('aBone', new THREE.BufferAttribute(bytes(m.bi), 4, false));
    g.setAttribute('aWt', new THREE.BufferAttribute(bytes(m.bw), 4, true));
    g.setAttribute('aZone', new THREE.BufferAttribute(bytes(m.zone), 1, false));
    g.setAttribute('aAO', new THREE.BufferAttribute(bytes(m.ao), 1, true));
    const zone = bytes(m.zone); const mo = new Float32Array(n * 2); for (let i = 0; i < n; i++) { mo[i * 2] = -1; mo[i * 2 + 1] = i; }
    g.setAttribute('aMorph', new THREE.BufferAttribute(mo, 2));
    const aperto = zone.includes(3) ? ['aHatA', 'aHatB', 'aHatC'].map(k => { const a = new THREE.BufferAttribute(new Uint8Array(n * 4), 4, true); g.setAttribute(k, a); return a; }) : null; // (of a hair: how much each hat presses each point, posto)
    const ib = bytes(m.idx); let idx = m.i32 ? new Uint32Array(ib.buffer) : new Uint16Array(ib.buffer);
    // (a triangle between a lid and its rim of lashes is the lid's: the card gives the whole of it the zone of its last corner, and one eye had a saw of
    // black teeth on the upper lid, the other on the lower — L-2818. The skin's triangles stay as they come: a few lie folded under their neighbours,
    // against their own normals, and turned about they left holes at the nose's bridge — L-2834)
    for (let t = 0; t < idx.length; t += 3) { const a = idx[t], b = idx[t + 1], c = idx[t + 2], z = zone[a]; if ((z !== 22 && z !== 28) || zone[c] !== 28) continue; if (z === 22) { idx[t] = b; idx[t + 1] = c; idx[t + 2] = a; } else if (zone[b] === 22) { idx[t] = c; idx[t + 1] = a; idx[t + 2] = b; } }
    if (zone.includes(23)) idx = costura(pos, zone, idx);
    if (zone.includes(26)) idx = aVista(pos, zone, idx);
    g.setIndex(new THREE.BufferAttribute(idx, 1));
    const rows = new Float32Array(MAXR); const ra = new THREE.InstancedBufferAttribute(rows, 1); ra.setUsage(THREE.DynamicDrawUsage);
    g.setAttribute('aRow', ra); g.instanceCount = 0;
    g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6);
    return { g, rows, ra, tris: idx.length / 3, pos, zone, mo, aperto };
  }
  // (each corner of the mouth was modelled on the middle of an edge of the cheek, a point of no triangle there: the edge stays straight while the
  // corner goes with the face — its shape, its speech —, and through the hair of a gap a tooth or the sky showed, a pale point by the mouth of
  // every child, L-2834. The triangle of that edge is cut in two at it: nothing can open)
  function costura(P, Z, I) {
    const L = lugares(P), E = new Map(), seg = t => (t % 3 === 2 ? t - 2 : t + 1), mais = [];
    for (let t = 0; t < I.length; t++) { if (Z[I[t]] !== 0) continue; const a = L.id[I[t]], b = L.id[I[seg(t)]], k = Math.min(a, b) * L.n + Math.max(a, b); if (a !== b) E.set(k, E.has(k) ? -1 : t); }
    const sos = [...E.values()].filter(t => t >= 0); // (the edges with a triangle on one side only)
    for (const t of sos) { const a = I[t], b = I[seg(t)], d = [0, 1, 2].map(k => P[b * 3 + k] - P[a * 3 + k]), l2 = d[0] * d[0] + d[1] * d[1] + d[2] * d[2];
      for (const u of sos) { const v = I[u], q = [0, 1, 2].map(k => P[v * 3 + k] - P[a * 3 + k]), s = (q[0] * d[0] + q[1] * d[1] + q[2] * d[2]) / l2; if (s < 0.02 || s > 0.98 || Math.hypot(q[0] - s * d[0], q[1] - s * d[1], q[2] - s * d[2]) > 1e-4) continue; mais.push(v, b, I[seg(seg(t))]); I[seg(t)] = v; break; } }
    const J = new I.constructor(I.length + mais.length); J.set(I); J.set(mais, I.length); return J;
  }

  // (the ball of each eye was modelled whole, all the way round: two triangles in three of it nobody ever sees, and its outline, edge on right behind the lids, came through them
  // in a row of pale specks, L-2835. Drawn is what the lids ever leave bare — wide with fright, sixty-five degrees from straight ahead at the corners, forty-nine up and down: r2 of qa/visual/rostos.js)
  function aVista(P, Z, I) {
    const B = {}; for (let i = 0; i < Z.length; i++) { if (Z[i] !== 26 && Z[i] !== 27) continue; const b = B[Z[i]] = B[Z[i]] || [9, -9, -9]; b[0] = Math.min(b[0], P[i * 3 + 1]); b[1] = Math.max(b[1], P[i * 3 + 1]); b[2] = Math.max(b[2], P[i * 3 + 2]); }
    const J = I.slice(); let n = 0;
    for (let t = 0; t < I.length; t += 3) { const b = B[Z[I[t + 2]]]; let frente = -1, alto = -1, baixo = 1;
      if (b) { const R = (b[1] - b[0]) / 2; for (let c = t; c < t + 3; c++) { const y = (P[I[c] * 3 + 1] - b[0]) / R - 1; frente = Math.max(frente, (P[I[c] * 3 + 2] - b[2]) / R + 1); alto = Math.max(alto, y); baixo = Math.min(baixo, y); } }
      if (b && (frente < 0.35 || baixo > 0.78 || alto < -0.78)) continue; J[n++] = I[t]; J[n++] = I[t + 1]; J[n++] = I[t + 2]; }
    return J.slice(0, n);
  }

  // ------------------------------ the shaders ------------------------------
  // (the skin: the point moved by its four bones, each a 3×4 matrix of three texels in its person's row)
  const SKIN = `
uniform highp sampler2D uBody; uniform highp sampler2D uMorph; uniform highp sampler2D uMorphH;
attribute vec4 aBone; attribute vec4 aWt; attribute float aRow; attribute float aZone; attribute float aAO; attribute vec2 aMorph; attribute vec4 aHatA; attribute vec4 aHatB; attribute vec4 aHatC;
ivec2 b3mi(int i) { return ivec2(i - (i / B3_MW) * B3_MW, i / B3_MW); }
// (what a shape does to the light, D-1426, L-2812: each target's turn of the normal rides in the half float its displacement left
// empty — two numbers on the plane across the point's own normal, as many steps each as a half has bits for, the size of the step in
// the target's header —, read with the displacement: no picture more, no reading more)
vec2 b3dn = vec2(0.0);
vec2 b3unp(float f) { uint u = packHalf2x16(vec2(f, 0.0)) & 0xFFFFu; int c = int(u & 0x7FFFu) - 1024 + ((u & 0x8000u) != 0u ? B3_NHALF : 0); int a = c / B3_NQ; return vec2(float(a), float(c - a * B3_NQ)) - float(B3_NQ / 2); }
vec3 b3morph(vec3 p, int k0, int k1) {
  if (aMorph.x < 0.0) return p;
  int row = int(aRow + 0.5), base = int(aMorph.x + 0.5); vec3 d = vec3(0.0);
  for (int t = k0 / 4; t * 4 < k1; t++) { // (the weights four at a reading)
    vec4 w4 = texelFetch(uBody, ivec2(PB + B3_WT + t, row), 0); if (dot(abs(w4), vec4(1.0)) < 0.002) continue;
    for (int j = 0; j < 4; j++) { int k = t * 4 + j; float w = w4[j];
      if (abs(w) < 0.002 || k < k0 || k >= k1) continue;
      vec4 h = texelFetch(uMorphH, b3mi(base + k), 0); // (the headers, whole numbers: full floats; the runs, half floats — D-642)
      float i = aMorph.y - h.y;
      if (h.x < 0.0 || i < -0.5 || i > h.z - 0.5) continue;
      vec4 q = texelFetch(uMorph, b3mi(int(h.x + i + 0.5)), 0); d += w * q.xyz;
#ifdef B3_LUZ
      if (h.w > 0.0) b3dn += (w * h.w) * b3unp(q.w);
#endif
    }
  }
  return p + d;
}
// (the hair under a hat, pressed toward the middle of the head by the number its point has for the hat its person wears — 1 the first of G.Chapeu3D's, 0 a bare head —, L-2836)
vec3 b3aperta(vec3 p) {
  if (abs(aZone - 3.0) > 0.5) return p;
  int h = int(texelFetch(uBody, ivec2(PB + 24, int(aRow + 0.5)), 0).w + 0.5) - 1; if (h < 0) return p;
  float b = h < 4 ? aHatA[h] : h < 8 ? aHatB[h - 4] : aHatC[h - 8]; vec3 d = p - B3_HATC;
  return p - d * (b * b * B3_HATK / max(length(d), 1e-4));
}
// (the normal of the shaped surface: the modelled one, turned on the plane across it — the same two axes the table was made with)
vec3 b3nor(vec3 n) { n = normalize(n);
#ifndef B3_LUZ
  return n;
#endif
  // (the lower lid is a shell of its own that looks at the ground: lit as the cheek it lies on, or it was a dark crescent under every eye — L-2823)
  if (position.y < B3_EYEY && (abs(aZone - 22.0) < 0.5 || abs(aZone - 28.0) < 0.5)) n = normalize(n + vec3(0.0, 0.55, 0.75));
  // (and the hollow of the eye is modelled for a statue's marble: in skin the light fills it from its edges — its normals turned half way to where the face looks, or a low fire
  // drew two black eyes on everyone, L-2823)
  else if (aZone < 0.5 && position.y > 1.655 && position.y < 1.75) { float o = smoothstep(0.046, 0.022, length(vec3(abs(position.x) - 0.037, (position.y - 1.699) * 0.85, position.z - 0.09))); n = normalize(mix(n, normalize(vec3(n.x * 0.7, n.y * 0.3, 0.8)), 0.6 * o)); }
   float s = n.z >= 0.0 ? 1.0 : -1.0, a = -1.0 / (s + n.z), b = n.x * n.y * a;
  return normalize(n + vec3(1.0 + s * n.x * n.x * a, s * b, -s * n.x) * b3dn.x + vec3(b, s + n.y * n.y * a, -n.y) * b3dn.y); }
vec3 b3U; // (the point's own up as its bones carry it — a skirt's panel lifted with the thighs: what hangs from it)
void b3skin(in vec3 p, in vec3 n, out vec3 P, out vec3 N) {
  int row = int(aRow + 0.5); vec4 r0 = vec4(0.0), r1 = vec4(0.0), r2 = vec4(0.0);
  // (under a cuirass the trunk goes with the chest, as the cuirass does: the hips' and the spine's share of a point from the
  // cuirass' lower edge up taken by the chest, eased in over the hand's breadth below it — texel 40.w, the edge's height in
  // the body as modelled; 0 with none. The body bends at the hips under it, never through it: D-351)
  float cuE = texelFetch(uBody, ivec2(PB + 40, row), 0).w; float cuK = cuE > 0.0 ? smoothstep(cuE - 0.13, cuE - 0.03, p.y) : 0.0;
  vec4 c0 = vec4(0.0), c1 = vec4(0.0), c2 = vec4(0.0); if (cuK > 0.0) { c0 = texelFetch(uBody, ivec2(B3_CHEST * 3, row), 0); c1 = texelFetch(uBody, ivec2(B3_CHEST * 3 + 1, row), 0); c2 = texelFetch(uBody, ivec2(B3_CHEST * 3 + 2, row), 0); }
  for (int i = 0; i < 4; i++) { float w = aWt[i]; if (w > 0.0) { int bi = int(aBone[i] + 0.5); int b = bi * 3;
    vec4 m0 = texelFetch(uBody, ivec2(b, row), 0), m1 = texelFetch(uBody, ivec2(b + 1, row), 0), m2 = texelFetch(uBody, ivec2(b + 2, row), 0);
    if (cuK > 0.0 && bi < B3_CHEST) { m0 = mix(m0, c0, cuK); m1 = mix(m1, c1, cuK); m2 = mix(m2, c2, cuK); }
    r0 += w * m0; r1 += w * m1; r2 += w * m2; } }
  vec4 q = vec4(p, 1.0); P = vec3(dot(r0, q), dot(r1, q), dot(r2, q)); 
  // (the normal turns with the bones, whatever they stretch: a child's short legs, a bent elbow — the blended frame's own cofactors, never
  // the frame itself, that leans a normal the wrong way where it squeezes: rule 863)
  N = vec3(dot(cross(r1.xyz, r2.xyz), n), dot(cross(r2.xyz, r0.xyz), n), dot(cross(r0.xyz, r1.xyz), n)); b3U = vec3(r0.y, r1.y, r2.y);
  // (and the thigh raised under it — sitting, crouching, the knee driven up — goes under its edge: a point of the leg or the
  // hips that the bend brings above the edge, inside the cuirass' foot, is kept just under it, eased out beyond the foot: D-351)
  int b0 = int(aBone[0] + 0.5);
  if (cuE > 0.0 && ((b0 < B3_CHEST && cuK < 1.0) || b0 == B3_THL || b0 == B3_THR || b0 == B3_HPL || b0 == B3_HPR)) {
    if (cuK <= 0.0 || b0 >= B3_CHEST) { c0 = texelFetch(uBody, ivec2(B3_CHEST * 3, row), 0); c1 = texelFetch(uBody, ivec2(B3_CHEST * 3 + 1, row), 0); c2 = texelFetch(uBody, ivec2(B3_CHEST * 3 + 2, row), 0); }
    vec3 d = P - vec3(c0.w, c1.w, c2.w); vec3 cq = (c0.xyz * d.x + c1.xyz * d.y + c2.xyz * d.z) / max(dot(c0.xyz, c0.xyz), 1e-6);
    float ez = cq.z > 0.0 ? 0.19 : 0.16; float e = length(vec2(cq.x / 0.225, cq.z / ez)); float top = cuE - 0.012;
    float ky = 1.0 - smoothstep(1.0, 1.3, e);
    if (ky > 0.0 && cq.y > top) { cq.y = mix(cq.y, min(cq.y, top), ky); vec4 c4 = vec4(cq, 1.0); P = vec3(dot(c0, c4), dot(c1, c4), dot(c2, c4)); }
  }
}
`;
  // the cloth's own motion and its collisions (a cape, a skirt), after the skin, in the world: its free part (from under the
  // yoke, from the hips) lags the hips' rise and fall at each step, ripples down its length as it goes through the air,
  // leans and flutters in the world's wind; then it is kept off the body — the trunk, the arms, the hands, the legs — and
  // above the ground. The row's texels 20 (the lag of the steps, the speed, its own clock, -) and 21 (the ground, the size,
  // on the ground?, -), then the joints (JOINTS) from 22
  const CLOTH = `
uniform float uTime; uniform vec3 uWind;
vec4 b3V(int k) { return texelFetch(uBody, ivec2(PB + k, int(aRow + 0.5)), 0); }
vec3 b3off(vec3 P, vec3 a, vec3 b, float r) {
  vec3 ab = b - a; float t = clamp(dot(P - a, ab) / max(dot(ab, ab), 1e-8), 0.0, 1.0); vec3 d = P - (a + ab * t); float l = length(d);
  return l < r && l > 1e-5 ? P + d * ((r - l) / l) : P;
}
// (kept off a limb toward the outside only: along u, away from the body — a heel kicked up behind a skirt pushes its cloth
// back, never through to the front of the shin, whichever side of it the point happens to be)
vec3 b3out(vec3 P, vec3 a, vec3 b, float r, vec3 u) {
  vec3 ab = b - a; float t = clamp(dot(P - a, ab) / max(dot(ab, ab), 1e-8), 0.0, 1.0); vec3 d = P - (a + ab * t); float l2 = dot(d, d);
  if (l2 >= r * r) return P; float du = dot(d, u); return P + u * (-du + sqrt(max(du * du - l2 + r * r, 0.0)));
}
vec3 b3cloth(vec3 P, vec3 p) {
  int z = int(aZone + 0.5); bool cape = z == 7 || z == 15 || z == 21; if (!cape && z != 5 && z != 6) return P; // (a cape, a toga, a blouse; a skirt)
  vec4 m = b3V(20), gs = b3V(21); float g43 = b3V(43).w > 0.0 ? b3V(43).w : 1.0, s = gs.y * g43; // (22a: the girth of the body under it)
  float sA = gs.y * (1.0 + (g43 - 1.0) * 0.35); // (the arms fatten less than the trunk: their push on a blouse's sides by it, L-1677)
  vec3 pel = b3V(22).xyz, nk = b3V(23).xyz, ex = b3V(24).xyz, ez = b3V(25).xyz;
  vec3 up = normalize(nk - pel); float L = dot(nk - pel, up);
  // (a skirt's panels turn about the line of the hips: a point blended between two of them keeps its distance from that
  // line — two frames far apart, blended, drew it in toward the hips: sitting, the cloth sank into the lap and the seat)
  if (!cape) { int row = int(aRow + 0.5); vec4 q0 = texelFetch(uBody, ivec2(0, row), 0), q1 = texelFetch(uBody, ivec2(1, row), 0), q2 = texelFetch(uBody, ivec2(2, row), 0);
    vec3 hc = vec3(q0.y, q1.y, q2.y) * B3_HIPY + vec3(q0.w, q1.w, q2.w), hx = normalize(vec3(q0.x, q1.x, q2.x)), hr = P - hc; float hp = dot(hr, hx); vec3 hq = hr - hx * hp;
    float hl = length(hq), hw = length(vec2(p.y - B3_HIPY, p.z)) * s; if (hl > 1e-4 && hl < hw) P = hc + hx * hp + hq * (hw / hl); }
  // (how free the point is: 0 where it is held — the yoke, the waist —, 1 at the hem)
  float w = z == 7 ? clamp((1.40 - p.y) / 0.85, 0.0, 1.0) : clamp((0.98 - p.y) / 0.85, 0.0, 1.0); w = w * w * (3.0 - 2.0 * w);
  float t = uTime + m.z, sp = min(m.y, 6.0);
  vec3 rd = P - pel - up * clamp(dot(P - pel, up), 0.0, L); rd = length(rd) > 1e-4 ? normalize(rd) : -ez;
  P += up * (m.x * w * (cape ? 1.0 : 0.5));
  P += rd * (sin(t * (4.2 + sp * 1.6) - p.y * 11.0 + p.x * 7.0) * (0.004 + 0.005 * sp) * w * (cape ? 1.0 : 0.35) * s);
  vec3 Wd = vec3(uWind.x, 0.0, uWind.y);
  P += Wd * ((cape ? 0.022 : 0.008) + 0.012 * uWind.z) * w * (0.75 + 0.25 * sin(t * (1.3 + uWind.z * 0.8) + p.y * 4.0 + p.x * 5.0)) * s;
  P += rd * (sin(t * (5.0 + uWind.z * 2.0) + p.x * 17.0 - p.y * 11.0) * 0.006 * uWind.z * w * (cape ? 1.0 : 0.4) * s);
  if (cape) {
    // (the arms: the shoulder caps, the upper arm from a little under the shoulder — the yoke is made for the shoulder as it
    // hangs —, the forearm, the hand)
    vec3 sL = b3V(26).xyz, eL = b3V(27).xyz, wL = b3V(28).xyz, sR = b3V(29).xyz, eR = b3V(30).xyz, wR = b3V(31).xyz;
    if (z != 21) { P = b3off(P, b3V(38).xyz, b3V(38).xyz, 0.078 * sA); P = b3off(P, b3V(39).xyz, b3V(39).xyz, 0.078 * sA); } // (a blouse has no yoke on them)
    P = b3off(P, mix(sL, eL, 0.15), eL, 0.072 * sA); P = b3off(P, eL, wL, 0.056 * sA); P = b3off(P, wL, wL + (wL - eL) * 0.62, 0.052 * sA);
    P = b3off(P, mix(sR, eR, 0.15), eR, 0.072 * sA); P = b3off(P, eR, wR, 0.056 * sA); P = b3off(P, wR, wR + (wR - eR) * 0.62, 0.052 * sA);
    // (then the trunk, last — nothing pushes the cloth into it: an elliptic cylinder round the hips-to-neck axis, a little
    // inside the cloth's place at rest; not the yoke, which lies on the shoulders as it was made)
    float h = dot(P - pel, up); vec3 q = P - pel - up * clamp(h, 0.0, L); float qx = dot(q, ex), qz = dot(q, ez);
    float u = clamp(h / L, 0.0, 1.0); float rx = mix(0.17, 0.2, u) * s, rz = mix(0.135, 0.122, u) * s;
    float kk = clamp((1.40 - p.y) / 0.1, 0.0, 1.0);
    vec2 qa = abs(vec2(qx / rx, qz / rz)); float k = pow(qa.x * qa.x * qa.x + qa.y * qa.y * qa.y, 1.0 / 3.0); // (a back fuller at its corners: the shoulder blades)
    if (k < 1.0 && k > 1e-4 && z != 21) P += (ex * qx + ez * qz) * ((1.0 / k - 1.0) * kk); // (a blouse goes with the trunk's bones)
    // (the legs, from a little under the hips)
    float lr = (z == 15 || z == 21 ? 1.0 : 1.0 - smoothstep(0.82, 0.97, p.y)) * s; // (a toga, a blouse are held by nothing at the waist: the thighs push them anywhere)
    P = b3off(P, b3V(32).xyz, b3V(33).xyz, 0.092 * lr); P = b3out(P, b3V(33).xyz, b3V(34).xyz, 0.07 * lr, rd);
    P = b3off(P, b3V(35).xyz, b3V(36).xyz, 0.092 * lr); P = b3out(P, b3V(36).xyz, b3V(37).xyz, 0.07 * lr, rd); // (the shins, outward only)
  } else {
    // (a skirt: its waist kept off the belly as the trunk bows over it, a little inside where it sits at rest; the thighs
    // from a tenth of their length — standing they never reach the waist, raised they carry the cloth over them)
    float fm = b3V(19).w; // (a woman: her hips, her buttocks and her thighs are fuller)
    // (below the knees a skirt the thighs have lifted hangs: past the fold at the knee's line of a panel raised toward the
    // level — sitting, crouching — it falls straight down from the fold, as cloth does; standing and walking nothing moves,
    // and lying down it rests on the legs)
    float hk = max(0.0, 0.38 - p.y);
    if (hk > 0.0) { float ul = length(b3U); P += (b3U - vec3(0.0, ul, 0.0)) * hk * (1.0 - smoothstep(0.55, 0.85, b3U.y / max(ul, 1e-5))) * smoothstep(0.45, 0.75, up.y); }
    // (the waist and the hips under it, down to the top of the thighs: a seat folds the cloth there, and it must not fold in;
    // and above the waist the trunk, fuller up to the chest: sitting on the ground the knees bring the cloth up against it)
    { float h = dot(P - pel, up); if (p.y > 0.45 && h > -0.25 * s) { vec3 q = P - pel - up * clamp(h, 0.0, L); float qx = dot(q, ex), qz = dot(q, ez); float g = smoothstep(0.05, 0.3, h / s);
      float k = length(vec2(qx / ((0.155 + 0.017 * fm + 0.02 * g) * s), qz / ((0.112 + 0.019 * fm + 0.025 * g) * s))); if (k < 1.0 && k > 1e-4) P += (ex * qx + ez * qz) * (1.0 / k - 1.0); } }
    // (standing, from a tenth of their length — they never reach the waist —; raised toward the belly, sitting or crouching,
    // from the hip itself and fuller — a woman's the more —: they carry the cloth over them)
    vec3 hL = b3V(32).xyz, kL = b3V(33).xyz, hR = b3V(35).xyz, kR = b3V(36).xyz;
    float uL = smoothstep(-0.8, -0.3, dot(normalize(kL - hL), up)), uR = smoothstep(-0.8, -0.3, dot(normalize(kR - hR), up));
    P = b3off(P, mix(hL, kL, 0.1 - 0.1 * uL), kL, mix(0.1 + 0.004 * fm, 0.105 + 0.012 * fm, uL) * s); P = b3out(P, kL, b3V(34).xyz, 0.068 * s, rd);
    P = b3off(P, mix(hR, kR, 0.1 - 0.1 * uR), kR, mix(0.1 + 0.004 * fm, 0.105 + 0.012 * fm, uR) * s); P = b3out(P, kR, b3V(37).xyz, 0.068 * s, rd); // (the shins, outward only)
    // (the buttocks: a seat pushes them back and out, and the cloth over them)
    P = b3off(P, b3V(41).xyz, b3V(41).xyz, (0.075 + 0.016 * fm) * s); P = b3off(P, b3V(42).xyz, b3V(42).xyz, (0.075 + 0.016 * fm) * s);
    // (and the forearms and the hands, where they rest on it: on the hips, tied behind the back)
    vec3 eL = b3V(27).xyz, wL = b3V(28).xyz, eR = b3V(30).xyz, wR = b3V(31).xyz;
    P = b3off(P, eL, wL, 0.05 * s); P = b3off(P, wL, wL + (wL - eL) * 0.62, 0.048 * s);
    P = b3off(P, eR, wR, 0.05 * s); P = b3off(P, wR, wR + (wR - eR) * 0.62, 0.048 * s);
  }
  if (gs.z > 0.5) P.y = max(P.y, gs.x + 0.012 * s);
  return P;
}
`;
  const VARY = 'varying vec3 vBind; varying vec3 vBindN; varying float vAO; flat varying int vRowI; flat varying int vZoneI;\n';
  // the paint of a body: from where the point is on the body as modelled (vBind) — the eyes from their own normal.
  // The row's texels after the bones: 0 face (shut, gaze x, gaze y, mouth open) · 1 mood (smile, brows up, brows in, blush)
  // · 2 cut (sleeve end down the arm, neckline, boot top, legs: 0 bare 1 trousers 2 wrapped) · 3 cut (belt height, belt
  // half-width, over: 0 none 1 the northern apron-dress 2 an apron 3 the skirt of its own colour, strap) · 4 skin · 5 cloth · 6 trim · 7 trousers ·
  // 8 boots · 9 belt · 10 hair · 11 iris · 12 lips · 13 over · 14 metal · 15 style (torso: 0 dressed 1 bare 2 bare with a
  // collar; trim motif; feet: 0 shoes 1 bare 2 sandals; stubble) · 16 hat · 17 cloak · 18 beads · 19 (hem trim, cloak trim, the collar: 0 cloth 1 fur 2 white fur, -) · 20, 21 and the joints: the cloth (CLOTH)
  const PAINT = `
vec4 b3T(int k) { return texelFetch(uBody, ivec2(PB + k, vRowI), 0); }
float b3aa(float d) { float w = fwidth(d) * 0.8 + 1e-5; return clamp(0.5 - d / w, 0.0, 1.0); }
// (cloth: a fine weave that fades before it can shimmer)
float b3weave(vec3 p) { float f = fwidth(p.y) + fwidth(p.x); float k = 1.0 - smoothstep(0.0008, 0.0025, f); return 1.0 + (sin(p.x * 1400.0 + p.z * 600.0) * sin(p.y * 1400.0)) * 0.035 * k; }
// (what a garment is made of — 1 wool, 2 linen or cotton, 3 leather —: its stuff from the materials' stack (Ground3D), the
// weave on the body as modelled, two planes blended by its normal; a fine weave of its own where the stack is not there.
// b3fk keeps what the body's paint was made of: under cloth the hollows of the skin — the navel — barely darken)
float b3fk = 0.0;
vec3 b3cl(vec3 c, float k, vec3 p) {
#ifndef B3_NOTEX
  if (uTexOn > 0.5 && k > 0.5) {
    float L = k < 1.5 ? M3_WOOL : k < 2.5 ? M3_LINEN : M3_LEATHER, S = k < 1.5 ? M3S_WOOL : k < 2.5 ? M3S_LINEN : M3S_LEATHER;
    vec3 n = abs(normalize(vBindN)); float w = n.z / max(n.z + n.x, 1e-3);
    vec3 f = m3col(m3raw(L, p.xy * S)) * w + m3col(m3raw(L, p.zy * S + 0.37)) * (1.0 - w);
    return c * mix(vec3(1.0), f, 0.85);
  }
#endif
  return c * b3weave(p);
}
// (a woven band: diamonds of a lighter thread along it — u along the band, v across, 0..1)
vec3 b3band(vec3 c, float u, float v, float motif) { if (motif < 0.5) return c; float d = abs(fract(u) - 0.5) * 2.0 + abs(v - 0.5) * 2.0; return mix(c, mix(c, vec3(0.95, 0.88, 0.62), 0.6), smoothstep(0.62, 0.52, d) * step(0.25, v) * step(v, 0.75) + 0.0); }
float b3gl = 0.0; // (the eyes' glint: how much of it is on this point; it gives back the light that comes there — the sun, the shade's sky, the moon — L-2822)
float b3hu = 0.0; // (of a person — the skin, and the hair with it —: takes a share only of the light's colour, b3olho)
float b3sk = 0.0; // (22a: a pixel of skin — the light goes a little into it and comes out warm at the edge of the shade)
float b3sw = 0.0; // (22a wave 2, D-641: the sweat on a pixel of skin — the face's channel: the heat, the effort, the fever)
vec3 b3eye(vec3 skin, bool lidded) {
  vec4 f = b3T(0), m = b3T(1), x = b3T(40); vec3 d = normalize(vBindN);
  float outer = d.x * (vZoneI == 1 || vZoneI == 26 ? 1.0 : -1.0); // (toward the eye's outer corner)
  vec3 g = normalize(vec3(f.y, f.z, 1.0)); float a = dot(d, g);
  float aw = fwidth(a) * 1.5 + 0.004;
  vec3 iris = b3T(11).rgb;
  // (the white, a little grey toward its corners and under the upper lid's shadow)
  vec3 c = mix(vec3(0.75, 0.68, 0.59), vec3(0.52, 0.44, 0.37), smoothstep(0.25, -0.55, d.y) * 0.6 + smoothstep(0.25, 0.75, abs(d.x)) * 0.6); // (never white: a white one stares — L-2815)
  // (the iris: a dark ring at its edge, brighter toward the middle and below, where the light comes through it; fine
  // streaks round the pupil, only when close enough to see them; the pupil)
  float ir = smoothstep(0.809 - aw, 0.809 + aw, a); // (stylised, D-558: 1.1× a real one — it reads at a distance, and the eye stays calm)
  vec3 ic = mix(iris * 0.3, iris * 1.3, smoothstep(0.809, 0.925, a)) * (1.0 + 0.25 * smoothstep(0.0, -0.5, dot(d - g * a, vec3(0.0, 1.0, 0.0))));
  float fib = 1.0 - smoothstep(0.0, 0.06, fwidth(a) * 30.0); ic *= 1.0 + 0.12 * fib * sin(atan(d.x - g.x, d.y - g.y) * 22.0);
  c = mix(c, ic, ir); c = mix(c, vec3(0.02, 0.016, 0.015), smoothstep(0.961 - aw, 0.961 + aw, a));
  // (the glint: one, small, at the pupil's edge — the sky in a wet eye. Two, and a big one that the lid cut into a half moon, stared — L-2822.
  // Where a pixel is wider than it, it spreads over the pixel and gives no more light than from near: or the eyes burn white across a street — L-2882)
  vec3 gf = fwidth(d); float gr = 0.0085 + dot(gf, gf) * 0.125, hl = dot(d, normalize(g + vec3(-0.15, 0.1, 0.0)));
  float gl = smoothstep(1.0 - 1.5 * gr, 1.0 - 0.5 * gr, hl) * 0.0085 / gr;
  // (the lids: the upper one comes down with the blink; it opens wide in fear and awe, lowers in a glare, droops at the
  // outer corner in grief; the lower one rises as the cheeks do in a smile; their edges a dark line of lashes)
  float up = 0.42 + 0.24 * x.y - 0.16 * m.z - 0.1 * x.z - 0.2 * x.x * max(0.0, outer + 0.2);
  up = mix(up, -0.8, f.x); float lo = -0.47 + f.x * 0.3 + 0.28 * x.z - 0.1 * x.y;
  float e = fwidth(d.y) + 0.01;
  float lid = max(smoothstep(up - e, up + e, d.y), smoothstep(lo + e, lo - e, d.y));
  float lash = smoothstep(up - 0.2 - e, up - 0.03, d.y) * (0.75 + 0.25 * smoothstep(-0.2, 0.6, outer));
  if (lidded) { vec4 fb = b3T(43); up = sin(B3_LIDU - fb.x); lid = 0.0; lash = 0.0; } // (the lids are of their own: only their shadow here, where the upper one is)
  float somb = 0.55 * smoothstep(up - 0.5, up - 0.03, d.y); c *= 1.0 - somb; // (the upper lid's shadow on the eye)
  vec3 lidc = skin * 0.84;
  c = mix(c, vec3(0.05, 0.035, 0.03), lash * (1.0 - lid) * 0.92);
  vec4 chC = b3T(B3_CH_CRY_T); float cry = clamp(chC[B3_CH_CRY_C], 0.0, 1.0); gl = min(1.0, gl * (1.0 + cry * 1.5) + cry * 0.15 * smoothstep(-0.2, -0.6, d.y)); // (22a: the wet eye — the tears in its lower rim)
  gl *= (1.0 - somb) * (1.0 - lash * 0.7); c = mix(c, vec3(1.0), gl * (1.0 - lid) * 0.65); b3gl = gl * (1.0 - lid);
  return mix(c, lidc * (1.0 - 0.25 * smoothstep(up + 0.25, up + e, d.y)), lid); // (the lid darker at its edge: its crease)
}
// the blood near the surface: the nose's tip, the ears, the knuckles, the knees and the elbows — redder and no darker, on every skin as much
// as its own colour lets it be seen
float b3g(float x) { return exp(-x * x); }
float b3inf() { return clamp(b3T(B3_WT + B3_INF_T)[B3_INF_C], 0.0, 1.0); } // (how much of a child this is: the shape's own weight)
// what a person is made of — the skin, the hair — painted with part of the chroma the genes gave (uPele.w), the more there is the more is
// left out, the brightness kept: the picture's own curve gives it back
vec3 b3hum(vec3 c) { float mx = max(c.r, max(c.g, c.b)), ch = (mx - min(c.r, min(c.g, c.b))) / max(mx, 1e-4), l = dot(c, vec3(0.2126, 0.7152, 0.0722)); return max(mix(vec3(l), c, mix(1.0, uPele.w, smoothstep(0.25, 0.7, ch) * smoothstep(0.015, 0.12, l))), 0.0); } // (a deep one keeps its warmth: cut, it went grey in the shade — L-2824)
vec3 b3sangue(vec3 c, float k) { vec3 w = c * vec3(1.14, 0.9, 0.95); float l = dot(c, vec3(0.3, 0.59, 0.11)); w *= l / max(dot(w, vec3(0.3, 0.59, 0.11)), 1e-4); return mix(c, w, clamp(k * uPele.y, 0.0, 1.0)); }
// the face: brows, lips, the mouth (open, smiling, laughing, shouting), the cheeks. Its moods: texel 1 (smile, brows up,
// anger, blush) and 40 (grief, eyes wide, eyes smiling, the jaw open)
vec3 b3face(vec3 p, vec3 skin) {
  vec3 c = skin; float inf = b3inf(); vec4 m = b3T(1), x = b3T(40); vec3 hair = b3hum(b3T(10).rgb); float ax = abs(p.x);
  if (p.z > 0.06) {
    // (the brows: an arc over each eye, thick at the inner end, darker than the skin whatever the hair — raised in fear and
    // awe, drawn in and down in anger, their inner ends up and the outer down in grief)
    float bx = ax + m.z * 0.0035;
    float u = clamp((bx - 0.016) / 0.054, 0.0, 1.0);
    float yc = 1.734 + 0.005 * sin(u * 3.1416) + u * 0.0015 + m.y * (0.008 + 0.004 * (1.0 - u)) - m.z * 0.009 * (1.0 - u) + x.x * (0.008 * (1.0 - u) - 0.004 * u);
    vec4 pp = b3T(B3_WT + ${NW - 1}); // (22a: the paint of the genes — the freckles, the brows' weight — at the shape's spare slots)
    // (22a: a shape, not stripes — full at the head, thinning to a point at the tail; up close, hairs: each strand of its own
    // slant, length and shade, slanting out and up as brows grow — a hash on the strand, the same every frame; far off, the shape)
    float th = mix(0.0062, 0.0016, smoothstep(0.35, 1.0, u)) * (0.75 + 0.5 * pp.y) * (1.0 - 0.45 * inf) * (0.8 + 0.2 * smoothstep(0.0, 0.12, u));
    float sy = (p.y - yc) / max(th, 1e-4), sx = bx + (p.y - yc) * mix(-0.4, 1.1, u); float sid = floor(sx / 0.0011);
    float h1 = fract(sin(sid * 12.9898) * 43758.5453), h2 = fract(sin(sid * 78.233) * 12543.123);
    float nr0 = 1.0 - smoothstep(0.0003, 0.0012, fwidth(p.x)), sf = abs(fract(sx / 0.0011) - 0.5) * 2.0;
    float edge = th * (1.0 + nr0 * (0.35 * h1 - 0.15)); // (the outline broken by the hairs that stick out)
    float br = b3aa(abs(p.y - yc) - edge) * smoothstep(0.012, 0.0165, bx) * smoothstep(0.075, 0.068 - 0.004 * h2 * nr0, bx);
    vec3 bc = mix(min(hair * 0.5, skin * 0.3), hair * 0.78, clamp(pp.w * 0.85, 0.0, 1.0)); // (grey with the hair, D-635)
    c = mix(c, bc, br * (0.95 - 0.5 * inf) * mix(1.0, (0.62 + 0.38 * h2) * (1.0 - 0.35 * sf * sf) * (1.0 - 0.25 * smoothstep(0.4, 1.0, abs(sy))), nr0));
    // (the lips and the mouth: the corners up in a smile, down in grief and anger; open as it talks, laughs, gasps — the
    // teeth showing in a laugh)
    float mx = ax / (0.0262 + 0.003 * max(m.x, 0.0));
    if (mx < 1.3 && p.y > 1.58 && p.y < 1.645) {
      float cy = 1.6145 + m.x * 0.006 * mx * mx; float open = b3T(0).w * 0.011 * max(0.0, 1.0 - mx * mx);
      // (22a: the lips with their volume and their colour — the upper one with its bow, the «M»: two peaks and the dip under the
      // nose; the lower one fuller, lit along its middle; a fine pale edge over the upper one, the shadow under the lower one, the
      // corners that read: a mouth's expression has to be seen from a few steps, the first sheet of five faces)
      float b1 = (mx - 0.3) / 0.16, b2 = mx / 0.12; float bow = 0.0017 * exp(-b1 * b1) - 0.0013 * exp(-b2 * b2);
      float up = 0.0072 * (1.0 - mx * mx * 0.8) + bow, dn = 0.0105 * (1.0 - mx * mx * 0.9);
      vec3 lips = b3T(12).rgb;
      float top = cy + up + open * 0.3, bot = cy - dn - open * 0.5, inl = b3aa(mx - 1.0);
      float lu = b3aa(p.y - top) * b3aa(cy + open * 0.5 - p.y), ld = b3aa((cy - open * 0.5) - p.y) * b3aa(p.y - bot);
      float hy = (p.y - (cy - dn * 0.45 - open * 0.5)) / (dn * 0.3); float hiL = exp(-hy * hy) * max(0.0, 1.0 - mx * mx);
      vec3 lc = mix(lips * 0.84, lips * (1.0 + 0.24 * hiL), step(p.y, cy));
      c = mix(c, lc, max(lu, ld) * inl * (0.93 - 0.35 * inf));
      c *= 1.0 + 0.07 * b3aa(abs(p.y - top - 0.0008) - 0.0006) * inl * (1.0 - mx * 0.5);
      float under = (1.0 - smoothstep(0.0, 0.0055, bot - p.y)) * step(p.y, bot) * max(0.0, 1.0 - mx * mx * 0.8); c *= 1.0 - 0.22 * under * (1.0 - 0.7 * inf);
      float k1 = (mx - 1.0) / 0.09, k2 = (p.y - cy) / 0.0022; c *= 1.0 - (0.35 - 0.22 * inf) * exp(-k1 * k1 - k2 * k2);
      float line = b3aa(abs(p.y - cy) - (0.0007 + open * 0.5)) * b3aa(mx - 1.04);
      vec3 inside = mix(vec3(0.1, 0.03, 0.03), vec3(0.86, 0.82, 0.74), b3aa(cy + open * 0.5 - 0.0028 - p.y) * step(0.004, open) * b3aa(mx - 0.75) * step(0.2, m.x));
      c = mix(c, mix(lips * 0.35, inside, step(0.001, open)), line * 0.9);
    }
    // (a blush on the cheeks — and the cheeks lifted in a smile catch the light)
    // (22a wave 2, L-1675: the flush is a warmth over the cheek, not a disc of red — the old tint made the cheek darker and redder
    // under a sharp round edge, a stain on a dark skin and rouge on a pale one: now wide and soft, the brightness kept, as much as
    // the skin shows it — the feeling's blush (the face's channel) and the cold's and the drink's come through the same warmth)
    float ch = length(vec2(ax - 0.052, (p.y - 1.652) * 1.25)) / 0.03; float lum0 = dot(c, vec3(0.3, 0.59, 0.11));
    vec3 warm = c * vec3(1.1, 0.93, 0.9); warm *= lum0 / max(dot(warm, vec3(0.3, 0.59, 0.11)), 1e-4);
    c = mix(c, warm, (1.0 - smoothstep(0.0, 1.0, ch)) * min(0.1 + m.w, 1.0) * (0.35 + 0.65 * smoothstep(0.12, 0.5, lum0)));
    float nz = length(vec2(ax / 0.016, (p.y - 1.662) / 0.02)); c = b3sangue(c, (1.0 - smoothstep(0.0, 1.15, nz)) * 0.6 * step(0.09, p.z)); // (the nose's tip)
    c *= 1.0 + 0.05 * x.z * (1.0 - smoothstep(0.2, 1.1, ch));
    // (22a, D-555: the years on the face — the lines of the forehead, the crow's feet at the eyes' outer corners, the fold from the
    // nose to the mouth —, as the shape's weights of the years have them; only where they can be seen, never shimmering far off)
    float yrs = clamp(pp.z, 0.0, 1.0);
    float fine = 1.0 - smoothstep(0.0006, 0.002, fwidth(p.y));
    // (22a wave 2, D-637: and broad and soft, for a few steps off where the fine lines are lost — the fold from the nose to the mouth,
    // the bags under the eyes, the shade of the jowls —; the old skin a little greyer)
    if (yrs > 0.01) {
      float nlb = abs((ax - 0.018) * 0.9 - (1.655 - p.y) * 0.45);
      float foldB = (1.0 - smoothstep(0.0, 0.0055, nlb)) * smoothstep(1.592, 1.602, p.y) * (1.0 - smoothstep(1.652, 1.66, p.y)) * smoothstep(0.012, 0.018, ax) * (1.0 - smoothstep(0.04, 0.046, ax));
      float bag = (1.0 - smoothstep(0.0, 1.0, length(vec2((ax - 0.037) / 0.016, (p.y - 1.683) / 0.006)))) * step(0.07, p.z);
      float jowl = 1.0 - smoothstep(0.0, 1.0, length(vec2((ax - 0.042) / 0.014, (p.y - 1.587) / 0.012)));
      c *= 1.0 - yrs * (foldB * 0.16 + bag * 0.13 + jowl * 0.1);
      c = mix(c, vec3(dot(c, vec3(0.3, 0.59, 0.11))), yrs * 0.12);
    }
    if (yrs > 0.01 && fine > 0.0) {
      float fh = smoothstep(1.742, 1.752, p.y) * smoothstep(1.8, 1.785, p.y) * smoothstep(0.045, 0.0, ax) * step(0.07, p.z);
      float lines = fh * smoothstep(0.55, 0.95, sin(p.y * 1250.0 + sin(p.x * 60.0) * 1.5));
      // (the crow's feet: three strokes from the eye's outer corner, out and bent down, gone at their ends — it was a star, L-2826)
      float crow = 0.0; for (int k = 0; k < 3; k++) { float kf = float(k) - 1.0; vec2 q = vec2(ax - 0.0655, p.y - 1.7015 - kf * 0.0032); float an = 0.12 + kf * 0.42; vec2 e = vec2(cos(an), sin(an)); float u = dot(q, e) / (0.0125 - 0.002 * abs(kf)), w = q.y * e.x - q.x * e.y + 0.0022 * u * u;
        crow = max(crow, smoothstep(0.0, 0.18, u) * smoothstep(1.0, 0.45, u) * (1.0 - smoothstep(0.0002, 0.0011, abs(w)))); }
      float nl = abs((ax - 0.018) * 0.9 - (1.655 - p.y) * 0.45) ; float fold = smoothstep(0.0025, 0.0, nl) * step(1.6, p.y) * step(p.y, 1.655) * step(0.016, ax) * step(ax, 0.04);
      c *= 1.0 - yrs * fine * (lines * 0.22 + crow * 0.2 + fold * 0.18);
    }
    // (the freckles: small spots over the nose and the cheeks, as many as the gene — a hash on the place, the same every frame)
    if (pp.x > 0.02 && fine > 0.0 && p.y > 1.63 && p.y < 1.71 && ax < 0.07) {
      // (two nets of cells, each turned its own way, each spot anywhere in its cell, of its own size and strength, half the cells empty: in one net they stood in rows, L-2826)
      float sp = 0.0; for (int k = 0; k < 2; k++) { float an = k == 0 ? 0.52 : -0.87, es = k == 0 ? 265.0 : 390.0; vec2 q = mat2(cos(an), sin(an), -sin(an), cos(an)) * p.xy * es + float(k) * 17.3; vec2 cell = floor(q); vec3 h = fract(sin(vec3(dot(cell, vec2(12.9898, 78.233)), dot(cell, vec2(39.346, 11.135)), dot(cell, vec2(73.156, 52.235)))) * 43758.5453);
        float ra = 0.09 + 0.13 * h.z * h.z; sp = max(sp, smoothstep(ra + 0.07, ra * 0.5, length(fract(q) - 0.24 - 0.52 * h.xy)) * step(1.0 - pp.x * 0.5, fract(h.x * 7.31 + h.y * 3.17)) * (0.4 + 0.6 * h.y)); }
      sp *= smoothstep(0.045, 0.012, length(vec2(ax - 0.03, (p.y - 1.668) * 1.3)));
      c = mix(c, c * vec3(0.78, 0.62, 0.5), sp * fine * 0.8);
    }
    // (beads of sweat on the brow, near only — the face's channel, D-641; the shine of the wet skin is the light's, below)
    vec4 chS2 = b3T(B3_CH_SWEAT_T); float swt = clamp(chS2[B3_CH_SWEAT_C], 0.0, 1.0);
    if (swt > 0.2 && fine > 0.0 && p.y > 1.725 && p.y < 1.79 && ax < 0.05 && p.z > 0.06) {
      vec2 q3 = vec2(p.x, p.y) * 260.0; vec2 c3 = floor(q3); float r3 = fract(sin(dot(c3, vec2(27.619, 57.583))) * 31337.17);
      float bead = (1.0 - smoothstep(0.12, 0.3, length(fract(q3) - vec2(0.5, 0.42)))) * step(1.0 - (swt - 0.2) * 0.35, r3);
      c = mix(c, c * 1.3 + vec3(0.05), bead * fine * 0.7);
    }
    // (the spots of the age: few and broader than freckles, from the sixties on, near only — D-637)
    if (yrs > 0.4 && fine > 0.0 && p.y > 1.62 && p.y < 1.79 && ax < 0.075) {
      vec2 q2 = mat2(0.85, 0.527, -0.527, 0.85) * p.xy * 118.0; vec2 c2 = floor(q2); vec3 r2 = fract(sin(vec3(dot(c2, vec2(39.346, 11.135)), dot(c2, vec2(12.9898, 78.233)), dot(c2, vec2(73.156, 52.235)))) * 24634.6345);
      float ra2 = 0.1 + 0.17 * r2.z * r2.z, sp2 = smoothstep(ra2 + 0.08, ra2 * 0.6, length((fract(q2) - 0.3 - 0.4 * r2.yz) * vec2(1.0, 1.25))) * step(0.86 - (yrs - 0.4) * 0.16, r2.x) * (0.5 + 0.5 * r2.y) * smoothstep(0.075, 0.06, ax); // (nor these in rows: L-2826)
      c = mix(c, c * vec3(0.8, 0.68, 0.55), sp2 * fine * 0.35);
    }
  }
  c = b3sangue(c, smoothstep(0.066, 0.078, ax) * smoothstep(1.625, 1.64, p.y) * smoothstep(1.73, 1.712, p.y) * smoothstep(0.03, 0.012, p.z) * smoothstep(-0.05, -0.03, p.z) * 0.45); // (the ears)
  return c;
}
// (22a) the face's own parts: the lids — the skin of the eye's, a little darker toward the rim and in the fold —, the rims of
// lashes (the upper one dark, the lower one softer), the dark of the mouth, the teeth, the tongue
vec3 b3face2(vec3 p, vec3 skin) {
  // (nobody's lower lid is a shadow, its rim a little rosy and no line: a dark ring under every eye made the whole people sick — L-2823;
  // the bags are of the years and of who is ill)
  float inf = b3inf(), mal = clamp(max(b3T(B3_WT + ${NW - 1}).z, b3T(B3_CH_PALE_T)[B3_CH_PALE_C]), 0.0, 1.0);
  if (vZoneI == 22) { b3sk = 1.0; return b3sangue(skin, 0.2) * (p.y > B3_EYEY ? mix(0.9, 0.96, inf) : mix(0.985, 0.88, mal)); }
  if (vZoneI == 28) { if (p.y > B3_EYEY) return vec3(0.05, 0.035, 0.03); b3sk = 1.0; return b3sangue(skin, 0.5) * mix(0.95, 0.8, mal); }
  if (vZoneI == 23) return vec3(0.17, 0.045, 0.05);
  if (vZoneI == 24) return vec3(0.86, 0.83, 0.76);
  if (vZoneI == 25) return vec3(0.6, 0.27, 0.27);
  return skin;
}
// the pieces worn over the body: hair in locks, a beard, a skirt with its hem's band (an apron over it, or the northern
// apron-dress), a cape with its band, a hat of wool, straw, iron, a hood, a scarf, a crown
// (a skirt's cloth: the dress's, or the apron-dress's over it — and an apron in front)
vec3 b3skirtc(vec3 p) {
  vec4 Bc = b3T(3); bool ov = (Bc.z > 0.5 && Bc.z < 1.5) || Bc.z > 2.5; vec3 c = b3cl(ov ? b3T(13).rgb : b3T(5).rgb, ov ? b3T(20).w : b3T(21).w, p);
  if (Bc.z > 1.5 && Bc.z < 2.5 && p.z > 0.0 && abs(p.x) < 0.14) c = b3cl(b3T(13).rgb, b3T(20).w, p.zyx); // (the apron in front)
  return c;
}
vec3 b3piece(vec3 p) {
  int z = vZoneI; float ang = atan(p.x, p.z + 0.015);
  if (z == 3 || z == 4) {
    b3hu = 1.0; vec3 h = b3hum(b3T(10).rgb); float st = sin(ang * (z == 3 ? 46.0 : 30.0) + p.y * 30.0 + sin(ang * 7.0) * 2.0) * 0.5 + 0.5;
    float k = 1.0 - smoothstep(0.0, 0.02, fwidth(ang) * 46.0);
    return h * mix(1.0, 0.8 + 0.32 * st, k) * (z == 4 ? 0.92 : 1.0);
  }
  if (z == 5 || z == 6) {
    vec3 c = b3skirtc(p);
    // (the hem's band follows the hem, which is never level — arte/corpo_roupa.py, skirt_hem)
    float sa = atan(p.x, p.z + 0.008); float hy = (z == 5 ? B3_HEMC : B3_HEML) + 0.011 * sin(sa * 3.0 + 1.0) + 0.006 * sin(sa * 7.0 + 0.4); float hb = (p.y - hy) / 0.03;
    if (b3T(19).x > 0.5 && hb < 1.0) c = b3band(b3T(6).rgb, ang * 9.0, clamp(hb, 0.0, 1.0), b3T(15).y);
    return c;
  }
  if (z == 7 || z == 11) {
    vec3 c = b3cl(b3T(17).rgb, 1.0, p);
    if (z == 7) {
      // (the hem's band follows the hem: higher at the sides than at the back)
      float th = atan(p.x, -(p.z + 0.035)); float hy = B3_HEMK + 0.035 * (th / 1.4) * (th / 1.4);
      if (b3T(19).y > 0.5 && p.y < hy + 0.04) c = b3band(b3T(6).rgb, th * 9.0, clamp((p.y - hy) / 0.04, 0.0, 1.0), b3T(15).y);
    }
    return c;
  }
  if (z == 14) {
    // the collar: a roll of fur on a northern cloak — locks of a lighter and a darker hair, white for a ruler — or of the
    // cloak's own cloth
    float fk = b3T(19).z; if (fk < 0.5) return b3cl(b3T(17).rgb, 1.0, p) * 0.94;
    vec3 fur = fk > 1.5 ? vec3(0.74, 0.7, 0.64) : vec3(0.3, 0.22, 0.15);
    float a = atan(p.x, -(p.z + 0.012)); float st = sin(a * 70.0 + sin(p.y * 160.0 + a * 9.0) * 2.0) * 0.5 + 0.5;
    float k = 1.0 - smoothstep(0.0, 0.03, fwidth(a) * 70.0);
    return fur * mix(1.0, 0.72 + 0.5 * st, k);
  }
  if (z == 8 || z == 13) { vec3 m = z == 13 ? b3T(14).rgb : b3T(16).rgb; float rv = step(0.5, fract(ang * 2.546)) * 0.0; return m * (0.92 + 0.12 * sin(ang * 4.0 + p.y * 30.0)) + rv; }
  if (z == 15) return b3cl(b3T(17).rgb, 1.0, p); // (the toga, the himation: the mantle's wool)
  if (z == 16) {
    // the nemes: stripes of gold and blue round the head and down the lappets
    float st = smoothstep(0.3, 0.7, abs(fract(p.y * 30.0) - 0.5) * 2.0); float k = 1.0 - smoothstep(0.0, 0.03, fwidth(p.y) * 30.0);
    return mix(mix(b3T(14).rgb, vec3(0.05, 0.1, 0.32), 0.5), mix(b3T(14).rgb * 1.08, vec3(0.04, 0.08, 0.3), st), k);
  }
  if (z == 17) { float st = sin(p.z * 260.0 + sin(p.y * 90.0) * 2.0) * 0.5 + 0.5; float k = 1.0 - smoothstep(0.0, 0.02, fwidth(p.z) * 260.0); return b3T(6).rgb * mix(1.0, 0.75 + 0.4 * st, k); } // (a crest of dyed horsehair, its strands)
  if (z == 18) {
    // the feathers of the jungle: quetzal green, bluer toward the tips, the barbs catching the light
    float r = length(p - vec3(0.0, 1.72, -0.01)); vec3 g = mix(vec3(0.03, 0.3, 0.15), vec3(0.02, 0.12, 0.22), smoothstep(0.22, 0.48, r));
    float st = sin(ang * 70.0 + r * 40.0) * 0.5 + 0.5; float k = 1.0 - smoothstep(0.0, 0.03, fwidth(ang) * 70.0); return g * mix(1.0, 0.8 + 0.4 * st, k);
  }
  if (z == 19) {
    // the loincloth: the cloth, its two ends with the people's band
    vec3 c = b3cl(b3T(5).rgb, 2.0, p); if (p.y < 0.65) c = b3band(b3T(6).rgb, p.x * 40.0, clamp((p.y - 0.6) / 0.05, 0.0, 1.0), 1.0); return c;
  }
  if (z == 20) { float lf = sin(ang * 44.0 + p.y * 180.0) * 0.5 + 0.5; return b3T(16).rgb * (0.82 + 0.3 * lf); } // (the laurel: green leaves — of gold for a ruler)
  if (z == 21) {
    // a blouse — a huipil, the overfold of a chiton: the tunic's cloth; its hem a woven band and, down its front, the middle
    // panel of a huipil with the people's motif (where the people have one)
    vec3 c = b3cl(b3T(5).rgb, b3T(21).w, p); vec4 St = b3T(15);
    float hb = (p.y - 0.84) / 0.035; if (hb < 1.0) c = b3band(b3T(6).rgb, atan(p.x, p.z + 0.008) * 9.0, clamp(hb, 0.0, 1.0), St.y);
    if (St.y > 0.5 && p.z > 0.0 && abs(p.x) < 0.045 && p.y > 0.88) c = b3band(b3T(6).rgb, p.y * 16.0, abs(p.x) / 0.045 * 0.5 + 0.5, 1.0);
    return c;
  }
  if (z == 10) { float w = step(0.5, fract(ang * 16.0 + p.y * 45.0)) * 0.5 + step(0.5, fract(ang * 16.0 - p.y * 45.0)) * 0.5; float k = 1.0 - smoothstep(0.0, 0.03, fwidth(ang) * 16.0); return b3T(16).rgb * mix(1.0, 0.82 + 0.3 * w, k); }
  return b3T(16).rgb * b3weave(p);
}
// (the modelled hollow of the eyes, half of it and less on a child — L-2823)
float b3orb() { return vBind.y < 1.55 ? 1.0 : (1.0 - 0.5 * b3inf()) * mix(0.35, 1.0, smoothstep(0.02, 0.038, length(vec3(abs(vBind.x) - 0.0371, vBind.y - 1.7, vBind.z - 0.092)))); }
vec3 b3paint() {
  vec3 p = vBind; vec3 skin = b3T(4).rgb; skin = b3hum(skin); skin *= mix(vec3(1.02, 0.99, 1.0), vec3(1.03, 0.965, 0.9), smoothstep(0.3, 0.7, dot(skin, vec3(0.2126, 0.7152, 0.0722)))); skin *= 1.0 + 0.5 * smoothstep(0.17, 0.04, dot(skin, vec3(0.2126, 0.7152, 0.0722))); // (the genes' own colour: what it was multiplied by, warm, made of every skin under the sun an orange — L-2813; a pale one with the blood that shows through it, L-2833)
  vec4 chP = b3T(B3_CH_PALE_T); float pale = chP[B3_CH_PALE_C]; skin = mix(skin, vec3(dot(skin, vec3(0.3, 0.59, 0.11))) * vec3(0.95, 0.97, 1.02), clamp(pale, 0.0, 1.0) * 0.45); // (22a: the colour gone in sickness and terror)
  if (vZoneI == 1 || vZoneI == 2) return b3eye(skin, false);
  if (vZoneI == 26 || vZoneI == 27) return b3eye(skin, true);
  if (vZoneI >= 22) return b3face2(p, skin);
  if (vZoneI >= 3) return b3piece(p);
  vec4 A = b3T(2), Bc = b3T(3), St = b3T(15);
  vec3 cloth = b3cl(b3T(5).rgb, b3T(21).w, p), trim = b3T(6).rgb;
  float sd = p.x < 0.0 ? -1.0 : 1.0;
  // the neckline: low in front, at the base of the neck behind
  // (the head and the neck: above the neckline, within the neck — the shoulders round it are the tunic's)
  float neckY = 1.486 - (0.03 + A.y) * smoothstep(0.0, 0.07, p.z); float rn = length(vec2(p.x, p.z + 0.008));
  if (p.y > 1.565 || (p.y > 1.53 && rn < 0.15) || (p.y > neckY && rn < 0.07 + A.y * 0.9)) // (under the chin too: the collar's band was painted there, on everyone — L-2817)
    { b3sk = 1.0; return b3face(p, skin); }
  // the arms, as modelled (open from the body by the bind's roll): how far down the arm, how far from its axis
  vec3 S = vec3(sd * B3_SHX, B3_SHY, 0.0); vec3 Dd = vec3(sd * B3_SR, -B3_CR, 0.0);
  vec3 ap = p - S; float t = dot(ap, Dd); float rad = length(ap - Dd * t);
  bool bare = St.x > 0.5;
  if (t > 0.03 && rad < 0.11) {
    if (t > B3_ARM || t > A.x || bare) { b3sk = 1.0; return b3sangue(skin, (0.22 * smoothstep(0.58, 0.74, t) + 0.18 * b3g((t - 0.672) / 0.022)) * mix(0.25, 1.0, smoothstep(-0.45, 0.2, sd * vBindN.x)) + 0.4 * b3g((t - 0.3) / 0.04) * step(ap.z, 0.0)); } // (the knuckles and the fingers' tips, the elbow; next to nothing on the palm, and no edge: they looked dipped in paint — L-2825)
    vec3 c = cloth; float tb = (A.x - t) / 0.022; b3fk = 1.0;
    if (tb < 1.0 && A.x < 0.58) c = b3band(trim, atan(ap.z, dot(ap, vec3(sd * B3_CR, B3_SR, 0.0))) * 1.9, tb, St.y);
    return c;
  }
  // the trunk: above the belt the tunic (or the bare chest), the belt, below it the trousers
  float bY = Bc.x, bH = Bc.y;
  if (p.y > 0.79) {
    vec3 c = cloth;
    if (bare) { c = skin; b3sk = 1.0; if (St.x > 1.5) { float cr = length(vec2(p.x, (p.y - 1.47) * 1.25)); if (p.z > 0.0 && cr < 0.135 && cr > 0.055) c = mix(trim, b3T(14).rgb, step(0.5, fract(cr * 38.0))); } }
    // (the neckline's band)
    float nb = max((neckY - p.y) / 0.016, (rn - 0.07 - A.y * 0.9) / 0.016); if (!bare && p.y > neckY - 0.016 && rn < 0.086 + A.y * 0.9 && nb < 1.0) c = b3band(trim, atan(p.x, p.z) * 4.0, clamp(nb, 0.0, 1.0), St.y);
    if (Bc.z > 0.5 && Bc.z < 1.5 && p.y < 1.385 && abs(p.x) < 0.2) {
      // the northern apron-dress: front and back panels from under the arms, straps over the shoulders, two oval brooches
      // at the top of the straps and a string of beads between them
      vec3 ov = b3cl(b3T(13).rgb, b3T(20).w, p);
      c = ov;
    }
    if (Bc.z > 0.5 && Bc.z < 1.5 && p.y > 1.3 && abs(abs(p.x) - 0.095) < 0.016) c = b3T(13).rgb * 0.9;
    if (Bc.z > 0.5 && Bc.z < 1.5 && p.z > 0.04) {
      float bro = length(vec2((abs(p.x) - 0.088) / 0.02, (p.y - 1.375) / 0.028));
      if (bro < 1.0) { vec3 mt = b3T(14).rgb; c = mix(mt * 0.55, mt * 1.15, smoothstep(1.0, 0.2, bro)) * (0.85 + 0.15 * step(0.5, fract(bro * 3.0))); }
      float by = 1.355 - 0.045 * (1.0 - (p.x / 0.088) * (p.x / 0.088));
      float bd = length(vec2((fract(p.x / 0.011) - 0.5) * 0.011, p.y - by));
      if (abs(p.x) < 0.075 && bd < 0.0042) { float k = floor(p.x / 0.011); vec3 bc = mod(k, 3.0) < 1.0 ? b3T(18).rgb : mod(k, 3.0) < 2.0 ? vec3(0.2, 0.35, 0.6) : vec3(0.85, 0.8, 0.7); c = bc * (0.8 + 0.4 * smoothstep(0.0042, 0.0, bd)); }
    }
    if (Bc.z > 1.5 && Bc.z < 2.5 && p.z > 0.0 && abs(p.x) < 0.13 && p.y < 1.33) c = b3cl(b3T(13).rgb, b3T(20).w, p.zyx); // (an apron)
    // (a strap across the chest, left shoulder to right hip, for the bag)
    if (Bc.w > 0.5) { float sdst = abs(dot(vec2(p.x - 0.12, p.y - 1.43), normalize(vec2(0.44, 0.27)))); if (sdst < 0.016) c = b3T(9).rgb * 0.92; }
    float bl = abs(p.y - bY) - bH;
    if (bl < 0.0) { c = b3cl(b3T(9).rgb, 3.0, p); if (p.z > 0.06 && abs(p.x) < 0.016 + 0.0 && abs(p.y - bY) < bH * 0.85) c = b3T(14).rgb; }
    if (p.y < bY - bH) c = St.w > 0.5 ? b3skirtc(p) : b3cl(b3T(7).rgb, 1.0, p);
    if (!bare || p.y < bY + bH) b3fk = 1.0;
    return c;
  }
  // the legs: under a skirt, its cloth down to a little above its hem (texel 15.w: 1 a short one, 2 a long one) — what the
  // cloth lets through shows as the cloth —; then trousers (wrapped below the knee in the north) down to the boots; the
  // feet: shoes, sandals or bare
  if (St.w > 0.5 && p.y > (St.w > 1.5 ? B3_HEML : B3_HEMC) + 0.03) { b3fk = 1.0; return b3skirtc(p); }
  vec3 c = A.w > 0.5 ? b3cl(b3T(7).rgb, 1.0, p) : b3sangue(skin, 0.6 * b3g((p.y - 0.49) / 0.035) * step(0.0, p.z)); b3fk = A.w > 0.5 ? 1.0 : 0.0; b3sk = 1.0 - b3fk;
  if (A.w > 1.5 && p.y < 0.43 && p.y > A.z) { float lx = p.x - sd * B3_HIPX; float ang = atan(p.z, lx); float w = fract(p.y * 34.0 + ang * 0.42); c = mix(trim * 0.85, trim * 1.1, step(0.5, w)) * (0.86 + 0.14 * smoothstep(0.0, 0.18, abs(w - 0.5))); }
  if (p.y < A.z) {
    vec3 bt = b3cl(b3T(8).rgb, 3.0, p); c = bt; b3fk = 1.0; b3sk = 0.0;
    if (A.z > 0.12 && A.z - p.y < 0.018) c = bt * 1.18; // (the boot's cuff)
  }
  if (p.y < 0.095) {
    if (St.z > 1.5) { c = skin; b3sk = 1.0; float sl = step(p.y, 0.012) + step(abs(p.y - 0.045), 0.006) + step(abs(p.y - 0.085), 0.006); c = mix(c, b3T(8).rgb, clamp(sl, 0.0, 1.0)); }
    else if (St.z > 0.5) { c = skin; b3sk = 1.0; }
    else { c = b3T(8).rgb; b3sk = 0.0; }
    if (p.y < 0.008 && St.z < 0.5) c *= 0.55; // (the sole)
  }
  return c;
}
`;
  // the shade of the houses, the trees and the others on a body, never its own (D-1427, L-2814): its picture of the sun has five to eight
  // centimetres a texel — a nose, a brim, a leg drew themselves on it in blocks —, so the point looked for in it is taken toward the sun
  // as far as the body could still be in its own way: its half breadth over the slant of the light, or what of it is higher than the
  // point. A house is metres thick that way: its shade is whole up to the wall
  B3.sombra = (meia, acima) => `#include <shadowmap_vertex>
          #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
          { mat4 gM = directionalShadowMatrix[ 0 ]; vec3 gz = vec3(gM[0].z, gM[1].z, gM[2].z); float gl = max(length(gz), 1e-6);
            vDirectionalShadowCoord[ 0 ].z -= gl * min((${meia}) / max(length(gz.xz) / gl, 0.3), max(${acima}, 0.0) / max(abs(gz.y) / gl, 0.2) + 0.15); }
          #endif`;
  // a colour of a person — the skin, the hair — as this material draws it, for whoever is drawn by another (the far crowd's simple heads were
  // still orange, L-2827): the shader's own b3hum and the skin's first lines, in linear numbers, into the THREE.Color given. Pure
  B3.corDe = function (hex, parte, out) {
    const c = (out || new THREE.Color()).set(hex); let r = c.r, g = c.g, b = c.b; const lum = () => r * 0.2126 + g * 0.7152 + b * 0.0722, sm = (a, z, x) => { const t = Math.min(1, Math.max(0, (x - a) / (z - a))); return t * t * (3 - 2 * t); };
    const mx = Math.max(r, g, b), ch = (mx - Math.min(r, g, b)) / Math.max(mx, 1e-4), l = lum(), k = 1 + (B3.pele.value.w - 1) * sm(0.25, 0.7, ch) * sm(0.015, 0.12, l); r = l + (r - l) * k; g = l + (g - l) * k; b = l + (b - l) * k;
    if (parte !== 'cabelo') { const t = sm(0.3, 0.7, lum()); r *= 1.02 + 0.01 * t; g *= 0.99 - 0.025 * t; b *= 1 - 0.1 * t; const q = 1 + 0.5 * (1 - sm(0.04, 0.17, lum())); r *= q; g *= q; b *= q; }
    return c.setRGB(Math.max(0, r), Math.max(0, g), Math.max(0, b));
  };
  function shaders() {
    const hem = D.hem || { saiaC: 0.5, saiaL: 0.12, cape: 0.55 };
    const fd = D.face || { lid: [0.6109, 0.6632, 1.117], eyes: [[0.037, 1.7036, 0.089]] };
    const Fe = G.Feicao, NTs = Fe && Fe.NT ? Fe.NT : 0, KB = Fe && Fe.KIND ? Fe.KIND.corpo : [0, 0];
    const RX = G.Rosto ? G.Rosto.IDX : { cry: 16, pale: 19 }; const chi = k => '#define B3_CH_' + k.toUpperCase() + '_T ' + (44 + (RX[k] >> 2)) + '\n#define B3_CH_' + k.toUpperCase() + '_C ' + (RX[k] & 3) + '\n';
    const MD = G.Esqueleto.HOJE.MED, f5 = (n, x) => '#define ' + n + ' ' + x.toFixed(5) + '\n'; // (the places of the joints as modelled: D-1461)
    const CH = G.Chapeu3D;
    const pb = '#define B3_HATC vec3(' + (CH ? CH.MEIO : [0, 1.69, 0]).map(x => x.toFixed(5)).join(', ') + ')\n' + f5('B3_HATK', CH ? CH.FUNDO : 0) + f5('B3_SHX', MD.ombroX) + f5('B3_SHY', MD.ombroY) + f5('B3_HIPX', MD.quadrilX) + f5('B3_HIPY', MD.quadrilY) + f5('B3_ARM', MD.bracoTodo - 0.005) + chi('cry') + chi('pale') + chi('sweat') + '#define PB ' + PB + '\n#define B3_WT ' + WT + '\n#define B3_MW ' + MW + '\n#define B3_NQ ' + NQ + '\n#define B3_NHALF ' + NHALF + '\n#define B3_NT ' + NTs + '\n#define B3_K0 ' + KB[0] + '\n#define B3_K1 ' + KB[1] + '\n#define B3_LIDU ' + fd.lid[0].toFixed(5) + '\n#define B3_EYEY ' + fd.eyes[0][1].toFixed(5) + '\n#define B3_INF_T ' + ((Fe && Fe.IDX ? Fe.IDX.infancia : 0) >> 2) + '\n#define B3_INF_C ' + ((Fe && Fe.IDX ? Fe.IDX.infancia : 0) & 3) + '\n#define B3_HEAD ' + B3.HEAD + '\n#define B3_CHEST ' + B3.CHEST + '\n#define B3_THL ' + D.bones.indexOf('thL') + '\n#define B3_THR ' + D.bones.indexOf('thR') + '\n#define B3_HPL ' + D.bones.indexOf('hpHL') + '\n#define B3_HPR ' + D.bones.indexOf('hpHR') + '\n#define B3_SR ' + Math.sin(MD.roll).toFixed(6) + '\n#define B3_CR ' + Math.cos(MD.roll).toFixed(6) + '\n#define B3_HEMC ' + hem.saiaC.toFixed(4) + '\n#define B3_HEML ' + hem.saiaL.toFixed(4) + '\n#define B3_HEMK ' + hem.cape.toFixed(4) + '\n';
    const TEX = !!(G.Ground3D && G.Ground3D.texGLSL && G.Ground3D.U3 && G.TEX3D && G.TEX3D.wool && G.TEX3D.linen && G.TEX3D.leather); // (the materials' stack, where the 3D has it)
    mat = new THREE.MeshLambertMaterial({ color: 0xffffff });
    // (from the second far level on — a face of a dozen pixels — the light of the modelled body is enough: nothing of the shapes' turn is read nor
    // counted there; the shade of the place stays: without it a crowd against a wall would shine in its shadow — L-2828)
    const acende = longe => sh => {
      sh.uniforms.uBody = B3.U; sh.uniforms.uMorph = B3.U2; sh.uniforms.uMorphH = B3.U3; sh.uniforms.uTime = TU.time; sh.uniforms.uWind = TU.wind; sh.uniforms.uRim = B3.rim;
      sh.uniforms.uFadeRow = B3.fadeRow; sh.uniforms.uFade = B3.fade; sh.uniforms.uPele = B3.pele; sh.uniforms.uExpo = B3.expo;
      if (TEX) Object.assign(sh.uniforms, G.Ground3D.U3());
      sh.vertexShader = pb + (longe ? '' : '#define B3_LUZ\n') + SKIN + CLOTH + VARY + sh.vertexShader
        .replace('#include <beginnormal_vertex>', `vec3 b3P, b3N; vec3 b3Q = b3aperta(b3morph(position, 0, B3_NT)); b3skin(b3Q, b3nor(normal), b3P, b3N);
          vec3 objectNormal = b3N;
          #ifdef USE_TANGENT
          vec3 objectTangent = vec3( tangent.xyz );
          #endif
          vBind = position; vBindN = normal; vAO = aAO; vRowI = int(aRow + 0.5); vZoneI = int(aZone + 0.5);`)
        .replace('#include <begin_vertex>', 'vec3 transformed = b3cloth(b3P, position);')
        .replace('#include <shadowmap_vertex>', B3.sombra('0.3', '1.78 - position.y'));
      // (22a, D-553: the skin's warm edge of the shade — narrow and faint: wider and at 0.2 it read as rouge on a pale cheek a few
      // steps off, the first photos; and less red: even at 0.08 the second sheet kept a blush on the pale cheeks)
      // (and of the light's colour the skin takes a share only — the eye knows a face by a fire for a face: under the sun, a hearth and
      // the moon it stays human, never an orange nor a blue, L-2813 —; its own oil shines, broad and without colour, more to be seen the
      // deeper the skin: what keeps a deep one alive, never grey)
      const LC = THREE.ShaderChunk.lights_lambert_pars_fragment, LA = 'vec3 irradiance = dotNL * directLight.color;', LB = 'reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );';
      if (LC.indexOf(LA) < 0 || LC.indexOf(LB) < 0) console.warn('3D: a luz do three.js mudou — a pele fica sem a sua');
      const LIGHT = `float b3fundo = 1.0; // (how much of the light's colour is let go: less on a deep skin and by a fire — there the whole room is orange, and a face without it is a mask of clay; L-2824)
// (and of a cool light — the open shade, the moon — more, for a little of the skin's own warmth: the blue of the sky made of a pale face a dead one, L-2833)
vec3 b3olho(vec3 c) { float mx = max(c.r, max(c.g, c.b)), ch = (mx - min(c.r, min(c.g, c.b))) / max(mx, 1e-5), frio = b3sk * smoothstep(0.0, 0.12, (c.b - c.r) / max(mx, 1e-5)); vec3 n = dot(c, vec3(0.2126, 0.7152, 0.0722)) * mix(vec3(1.0), vec3(1.08, 0.984, 0.888), b3sk);
  return mix(c, n, mix(uPele.x * max(b3sk, b3hu) * b3fundo * mix(1.0, 0.6, smoothstep(0.4, 0.75, ch)), 0.75, frio)); }
float b3abaq = 0.0; // (the brim of a hat over a face: what of the sun it takes away — T-2652)
float b3aba() {
#if NUM_DIR_LIGHTS > 0
  if (b3sk < 0.5 || vBind.y < 1.54 || b3T(B3_WT + ${NW - 2}).w < 0.5) return 0.0;
  vec3 L = inverseTransformDirection(directionalLights[0].direction, viewMatrix); vec3 l = L.x * b3T(B3_HEAD * 3).xyz + L.y * b3T(B3_HEAD * 3 + 1).xyz + L.z * b3T(B3_HEAD * 3 + 2).xyz; l = normalize(l); if (l.y < 0.05) return 0.0;
  float t = (1.745 - vBind.y) / l.y; if (t <= 0.0) return 0.0; vec2 q = vBind.xz + l.xz * t - vec2(0.0, -0.015); return smoothstep(0.215, 0.185, length(q)) * smoothstep(0.0, 0.012, 1.752 - vBind.y);
#else
  return 0.0;
#endif
}
` + LC.replace(LA, `float b3a = 1.0;
#if NUM_DIR_LIGHTS > 0
	if ( b3abaq > 0.0 && dot( directLight.direction, directionalLights[ 0 ].direction ) > 0.9999 ) b3a = 1.0 - 0.9 * b3abaq;
#endif
	// (the light goes into a skin and comes out a little farther on: its shade begins late and soft — under the brow, the nose, the lip there were hard dark patches, L-2823)
	float b3w0 = saturate( ( dot( geometryNormal, directLight.direction ) + 0.35 ) / 1.35 ); dotNL = mix( dotNL, b3w0 * sqrt( b3w0 ), b3sk ) * b3a; vec3 irradiance = dotNL * b3olho( directLight.color );
	float b3nl = dot( geometryNormal, directLight.direction );
	reflectedLight.directDiffuse += directLight.color * material.diffuseColor * vec3( 1.0, 0.68, 0.52 ) * ( b3a * b3sk * 0.05 * smoothstep( -0.35, 0.02, b3nl ) * ( 1.0 - smoothstep( 0.02, 0.35, b3nl ) ) );
	if ( b3sk > 0.0 ) { float b3hn = max( dot( geometryNormal, normalize( directLight.direction + geometryViewDir ) ), 0.0 );
		reflectedLight.directDiffuse += b3olho( directLight.color ) * ( dotNL * uPele.z * b3sk * ( 0.012 * pow( b3hn, 9.0 ) + 0.02 * pow( b3hn, 34.0 ) ) );
		if ( b3sw > 0.0 ) reflectedLight.directDiffuse += directLight.color * ( b3sw * 0.45 * pow( b3hn, 36.0 ) ); }`)
        .replace(LB, 'reflectedLight.indirectDiffuse += b3olho( irradiance ) * BRDF_Lambert( material.diffuseColor );');
      sh.fragmentShader = pb + '#define RIM (0.14 - 0.11 * b3sk)\n' + (TEX ? G.Ground3D.texGLSL() : '#define B3_NOTEX\n') + 'uniform highp sampler2D uBody; uniform float uRim; uniform float uFadeRow; uniform float uFade; uniform vec4 uPele; uniform float uExpo;\n' + VARY + PAINT + sh.fragmentShader.replace('#include <lights_lambert_pars_fragment>', LIGHT)
        // (the weave: a hole where the screen's noise is under the fade — the same pixels from frame to frame, no shimmer)
        .replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\n  if (uFade > 0.0 && float(vRowI) == uFadeRow && fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) < uFade * 0.85) discard;\n')
        // (the baked shade held on both sides: on a triangle seen edge on it is read from outside it, ten times one — a lone white point on a dark tunic, L-2881)
        .replace('#include <color_fragment>', '#include <color_fragment>\n  diffuseColor.rgb = b3paint(); diffuseColor.rgb *= mix(1.0, clamp(vAO, b3fk > 0.5 ? 0.8 : 0.6, 1.0), b3sk > 0.0 ? 0.28 * b3orb() : 0.75); // (less on the skin: the hollows of the modelled head, the same on every face)\n  vec4 b3chS = b3T(B3_CH_SWEAT_T); b3sw = b3sk * clamp(b3chS[B3_CH_SWEAT_C], 0.0, 1.0); diffuseColor.rgb *= 1.0 - 0.06 * b3sw; b3fundo = mix(0.35, 1.0, smoothstep(0.03, 0.2, dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722)))); b3abaq = b3aba();')
        // (a soft light on the edges, as the old figures had: the people read against the ground — as bright as the sky of
        // the hour: at night it does not glow)
        // (by a flame a pale face keeps its shape: no channel at the top, L-2824)
        .replace('#include <opaque_fragment>', 'outgoingLight += diffuseColor.rgb * pow(1.0 - abs(dot(normal, normalize(vViewPosition))), 3.0) * uRim * (1.0 - 0.8 * b3sk) + outgoingLight * (b3gl * 1.5);\n  if (b3sk > 0.0) { float b3L = max(dot(outgoingLight, vec3(0.2126, 0.7152, 0.0722)), 0.72 * max(outgoingLight.r, max(outgoingLight.g, outgoingLight.b))) * uExpo; if (b3L > 0.42) outgoingLight *= (0.42 + 0.4 * (1.0 - exp((0.42 - b3L) / 0.44))) / b3L; }\n#include <opaque_fragment>');
    };
    mat.onBeforeCompile = acende(false); mat.customProgramCacheKey = () => 'body3d-v23';
    matL = new THREE.MeshLambertMaterial({ color: 0xffffff }); matL.onBeforeCompile = acende(true); matL.customProgramCacheKey = () => 'body3d-longe-v23';
    depth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
    depth.onBeforeCompile = sh => {
      sh.uniforms.uBody = B3.U; sh.uniforms.uTime = TU.time; sh.uniforms.uWind = TU.wind;
      sh.uniforms.uMorph = B3.U2; sh.uniforms.uMorphH = B3.U3;
      // (22a: in the shadow's pass the face's relief is pressed flat — the nose, the brows, the lips and the eyes cast no shadow on
      // the face, whose blocks of the shadow map read as dark stains on the cheeks and the chin; the head still shades the world)
      sh.vertexShader = pb + SKIN + CLOTH + sh.vertexShader.replace('#include <begin_vertex>', 'vec3 b3q = b3aperta(b3morph(position, B3_K0, B3_K1)); if (position.y > 1.55 && position.z > 0.035 && (aZone < 2.5 || (aZone > 21.5 && aZone < 28.5))) b3q.z = 0.035 + (b3q.z - 0.035) * 0.25;\n  vec3 b3P, b3N; b3skin(b3q, vec3(0.0, 1.0, 0.0), b3P, b3N); vec3 transformed = b3cloth(b3P, position);');
    };
    depth.customProgramCacheKey = () => 'body3d-depth-v7';
  }

  // ------------------------------ starting ------------------------------
  B3.init = function (three, realm) {
    THREE = three; scene = realm.scene();
    try {
      D = G.BODYMESH; if (!D || !D.meshes || !D.meshes.corpoM) throw new Error('sem malhas (js/bodymesh.js)');
      NB = D.bones.length; PB = NB * 3; TW = PB + NP;
      TU = realm.U && realm.U.time && realm.U.wind ? realm.U : { time: { value: 0 }, wind: { value: new THREE.Vector3() } }; // (the view's clock and the world's wind)
      JIDX = JOINTS.map(n => (n ? D.bones.indexOf(n) : -1)); B3.CHEST = D.bones.indexOf('chest'); B3.HEAD = D.bones.indexOf('head');
      B3.HIPH = [D.bones.indexOf('hpHL'), D.bones.indexOf('hpHR')];
      FB = FACE_BONES.map(n => D.bones.indexOf(n)); if (FB.some(i => i < 0) || !D.face) FB = null; // (a mesh of before the face's bones: none)
      buf = new Float32Array(TW * MAXR * 4);
      tex = new THREE.DataTexture(buf, TW, MAXR, THREE.RGBAFormat, THREE.FloatType);
      tex.minFilter = tex.magFilter = THREE.NearestFilter; tex.generateMipmaps = false; tex.needsUpdate = true;
      B3.U = { value: tex }; B3.U2 = { value: null }; B3.U3 = { value: null };
      shaders();
      for (const name in D.meshes) {
        malha(name, geometryOf(D.meshes[name]), /_2$/.test(name) ? matL : mat);
      }
      // (each mesh in its levels of detail — name, name_1, name_2 —, the lightest it has standing in for the ones it lacks. The lightest short hair was thinned until two windows opened
      // in it, a third of the skull: who wears it keeps the one of a few steps off, L-2836)
      for (const name in MESH) if (!/_\d$/.test(name)) { const a = [name], l = [0]; for (let k = 1; k < 3; k++) { const ok = !!MESH[name + '_' + k] && !(k === 2 && name === 'curto'); a.push(ok ? name + '_' + k : a[k - 1]); l.push(ok ? k : l[k - 1]); } LVL[name] = a; LVN[name] = l; }
      if (G.Chapeu3D) for (const k in MESH) if (/^nemes/.test(k)) { G.Chapeu3D.pousa(peca(k)); MESH[k].geo.attributes.position.needsUpdate = true; }
      for (const k in MESH) if (/^trancas/.test(k)) assenta(MESH[k]);
      bind(); shapes();
      B3.ready = true; return true;
    } catch (e) { B3.failed = String((e && e.message) || e); B3.ready = false; return false; }
  };
  let camada = 0; // (the portrait's layer, once it was asked for: B3.layer)
  function malha(name, o, material) {
    const m = new THREE.Mesh(o.g, material); m.frustumCulled = false; m.castShadow = true; m.receiveShadow = true; m.customDepthMaterial = depth; m.matrixAutoUpdate = false; m.visible = false; if (camada) m.layers.enable(camada);
    scene.add(m); MESH[name] = { mesh: m, geo: o.g, rows: o.rows, ra: o.ra, n: 0, tris: o.tris, pos: o.pos, zone: o.zone, mo: o.mo, aperto: o.aperto, de: o.de || null };
  }
  // ------------------------------ the hat on the hair (js/chapeu3d.js; L-2836, D-1440) ------------------------------
  // What a hat and a hair worn together ask, made the first time somebody wears the two in this level and kept: which mesh is the hat's — a ring has one of its own for each
  // hair, a twin of the modelled one that moves as a ring does —, its place among the numbers of the hair's points (0: none), whether there is no hair at all, and the level the two
  // are drawn in: the lightest hair has too few points to lie under a ring — pressed there, its long faces cut through the skull —, so who wears one, and there are few, keeps
  // the hair of a few steps off. It takes some milliseconds: one near pair a frame, or two of a few steps off, or four of far away; until its turn comes, some frames, a pair is
  // drawn as it was modelled
  const POSTO = {}, ESPACO = {}; let novos = 0; const SEM = { malha: null, vaga: 0, raspa: false, nivel: -1 };
  const peca = name => { const M = MESH[name]; return { pos: M.pos, idx: M.geo.index.array, zone: M.zone, nor: M.geo.attributes.normal.array }; };
  const guardado = (o, k, f) => (o[k] === undefined ? (o[k] = f()) : o[k]);
  function posto(hat, hair, lv) {
    const a = POSTO[hat] || (POSTO[hat] = {}), b = a[hair || ''] || (a[hair || ''] = []); if (b[lv]) return b[lv];
    const C = G.Chapeu3D, A = C && C.ASSENTO[hat], nm = LVL[hat] ? LVL[hat][lv] : hat, feito = (malha, vaga, raspa) => ({ malha, vaga, raspa, nivel: lv }); if (!A || !MESH[nm]) return (b[lv] = feito(nm, 0, false));
    if (A.raspa) return (b[lv] = feito(nm, 0, true));
    const lc = A.anel && lv > 1 ? 1 : hair && LVN[hair] ? LVN[hair][lv] : lv; if (lc !== lv) { const r = posto(hat, hair, lc); if (b[lc]) b[lv] = r; return r; } // (and a hair with no lighter mesh keeps one number a hat in its points: the hat is of its level too)
    if (novos >= 4) return feito(nm, 0, false); novos += 4 >> lv;
    const cab = hair && LVL[hair] ? LVL[hair][lv] : null, corpo = LVL.corpoM[lv], pele = guardado(ESPACO, corpo, () => C.pele(peca(corpo))); let malhaDe = nm, R = null, sala;
    if (A.anel) {
      R = C.anel(hat, peca(corpo), cab ? peca(cab) : null, lv); const o = C.poe(hat, peca(nm), R, lv); malhaDe = nm + '~' + (hair || '') + (lv ? '~' + lv : ''); if (!MESH[malhaDe]) gemea(malhaDe, nm, o); sala = cab ? C.sala(o, pele) : null;
    } else sala = guardado(ESPACO, nm, () => C.sala(peca(nm), pele, A.junta, A.solto));
    const ap = cab && MESH[cab].aperto; if (ap) { const B = C.aperta(peca(cab), sala, A.junta ? null : pele, R, lv), t = ap[A.vaga >> 2], k = A.vaga & 3; for (let i = 0; i < B.length; i++) t.array[i * 4 + k] = B[i]; t.needsUpdate = true; }
    return (b[lv] = feito(malhaDe, ap ? A.vaga + 1 : 0, false));
  }
  // (a hat of its own for a hair: the points of o, each with the bones and the shade of the point of the modelled one it came from; and it moves with a face as its place round the ring does: B3._morph.aro)
  function gemea(name, src, o) {
    const S = MESH[src], at = S.geo.attributes, n = o.n, g = new THREE.InstancedBufferGeometry(), junta = (a, k) => { const q = new a.array.constructor(n * k); for (let i = 0; i < n; i++) for (let c = 0; c < k; c++) q[i * k + c] = a.array[o.de[i] * k + c]; return q; };
    const aro = B3._morph ? B3._morph.aro : -1, mo = new Float32Array(n * 2), nor = new Int8Array(n * 3); for (let i = 0; i < n; i++) { const l = Math.hypot(o.nor[i * 3], o.nor[i * 3 + 1], o.nor[i * 3 + 2]) || 1; for (let c = 0; c < 3; c++) nor[i * 3 + c] = Math.round(o.nor[i * 3 + c] / l * 127); }
    for (let i = 0; i < n; i++) { mo[i * 2] = aro; mo[i * 2 + 1] = o.sob[i]; }
    g.setAttribute('position', new THREE.BufferAttribute(o.pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3, true)); g.setAttribute('aBone', new THREE.BufferAttribute(junta(at.aBone, 4), 4, false)); g.setAttribute('aWt', new THREE.BufferAttribute(junta(at.aWt, 4), 4, true));
    g.setAttribute('aZone', new THREE.BufferAttribute(o.zone, 1, false)); g.setAttribute('aAO', new THREE.BufferAttribute(junta(at.aAO, 1), 1, true)); g.setAttribute('aMorph', new THREE.BufferAttribute(mo, 2)); g.setIndex(new THREE.BufferAttribute(o.idx, 1));
    const rows = new Float32Array(MAXR), ra = new THREE.InstancedBufferAttribute(rows, 1); ra.setUsage(THREE.DynamicDrawUsage); g.setAttribute('aRow', ra); g.instanceCount = 0; g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6);
    malha(name, { g, rows, ra, tris: o.idx.length / 3, pos: o.pos, zone: o.zone, mo, de: o.sob }, S.mesh.material);
  }
  // (for the proofs: what is drawn of a hat and a hair worn together, and where the hat presses a point of the hair to, as the shader does)
  B3.posto = (hat, hair, lv) => { novos = 0; return posto(hat, hair, lv | 0); };
  B3.apertado = function (name, vaga, P) { const M = MESH[name], o = []; if (!M || !M.aperto || !vaga) return P; const a = M.aperto[(vaga - 1) >> 2].array, k = (vaga - 1) & 3; for (let i = 0; i < P.length / 3; i++) { if (M.zone[i] !== 3) continue; G.Chapeu3D.pressa(P[i * 3], P[i * 3 + 1], P[i * 3 + 2], a[i * 4 + k], o); P[i * 3] = o[0]; P[i * 3 + 1] = o[1]; P[i * 3 + 2] = o[2]; } return P; };
  // the braids laid on the chest (L-2820): they were modelled over the slimmer body and lay buried in every other one, their tips out
  // through the tunic like two dark buttons. Each braid is moved forward, height by height, until its back rests on (a few millimetres into) the fuller of the two
  // chests — a rope hangs straight from one bulge to the next, it goes into no hollow —; what the shapes do to the skin they do to it after
  function assenta(M) {
    const P = M.pos, n = P.length / 3, Y0 = 1.2, DY = 0.02, NY = 16, tras = new Float32Array(NY).fill(1), XM = new Float32Array(NY), XN = new Float32Array(NY), peito = new Float32Array(NY).fill(-1);
    const na = i => P[i * 3 + 1] < 1.5 && P[i * 3 + 2] > -0.03 && Math.abs(P[i * 3]) > 0.04;
    for (let i = 0; i < n; i++) if (na(i)) { const c = Math.round((P[i * 3 + 1] - Y0) / DY); for (let k = Math.max(0, c - 1); k <= Math.min(NY - 1, c + 1); k++) { tras[k] = Math.min(tras[k], P[i * 3 + 2]); XM[k] += Math.abs(P[i * 3]); XN[k]++; } }
    for (const nm of ['corpoM', 'corpoF']) { const C = MESH[nm]; if (C) for (let i = 0; i < C.pos.length / 3; i++) { if (C.zone[i] !== 0) continue; const k = Math.round((C.pos[i * 3 + 1] - Y0) / DY); if (k >= 0 && k < NY && XN[k] && Math.abs(Math.abs(C.pos[i * 3]) - XM[k] / XN[k]) < 0.02) peito[k] = Math.max(peito[k], C.pos[i * 3 + 2]); } }
    const no = []; for (let k = 0; k < NY; k++) if (XN[k] && peito[k] > -1) no.push([k, peito[k]]); if (no.length < 2) return;
    const corda = k => { let m = -1; for (const a of no) { if (a[0] === k) m = Math.max(m, a[1]); if (a[0] < k) for (const b of no) if (b[0] > k) m = Math.max(m, a[1] + (b[1] - a[1]) * (k - a[0]) / (b[0] - a[0])); } return m; };
    const sai = new Float32Array(NY); for (let k = 0; k < NY; k++) sai[k] = XN[k] ? Math.max(0, corda(k) - 0.008 - tras[k]) : -1; for (let k = NY - 2; k >= 0; k--) if (sai[k] < 0) sai[k] = sai[k + 1]; for (let k = 1; k < NY; k++) if (sai[k] < 0) sai[k] = sai[k - 1]; // (past the ends: as at the end)
    for (let i = 0; i < n; i++) if (na(i)) { const q = Math.min(NY - 1.001, Math.max(0, (P[i * 3 + 1] - Y0) / DY)), k = Math.floor(q), f = Math.min(1, Math.max(0, (1.5 - P[i * 3 + 1]) / 0.05)); P[i * 3 + 2] += (sai[k] + (sai[k + 1] - sai[k]) * (q - k)) * f * f * (3 - 2 * f); }
    M.geo.attributes.position.needsUpdate = true;
  }
  // (where a mesh rests before any shape: what a proof reads in place of the file's own points)
  B3.pontos = name => (MESH[name] ? MESH[name].pos : null);
  B3.indice = name => (MESH[name] ? MESH[name].geo.index.array : null); // (and its triangles as drawn)
  // the bind: the rig in the pose the meshes were modelled in; its frames inverted turn a modelled point into one of the bone
  function bind() {
    const P3 = G.People3D, MD = G.Esqueleto.HOJE.MED; const pose = Object.assign(G.Anim3D.POSE0(), { elL: 0, elR: 0, knL: 0, knR: 0, shLr: MD.roll - 0.05, shRr: -(MD.roll - 0.05) });
    let R = P3.rig(0, 0, 0, Math.PI / 2, pose, { s: 1, bind: true });
    // (the face's bones in the bind: the head's frame moved to each one's hinge — the jaw's, each eye's centre)
    if (FB) { const h = new THREE.Vector3().setFromMatrixPosition(R[B3.HEAD]); FOFF = FACE_BONES.map(n => { const q = n === 'jaw' ? D.face.jaw : D.face.eyes[n.endsWith('L') ? 0 : 1]; return new THREE.Matrix4().makeTranslation(q[0] - h.x, q[1] - h.y, q[2] - h.z); });
      R = R.slice(); FB.forEach((b, k) => { R[b] = R[B3.HEAD].clone().multiply(FOFF[k]); }); } // (a copy: the rig's own frames untouched)
    inv = R.map(m => m.clone().invert());
    // (the rig and the meshes must agree on where every joint is: a mismatch is a mesh made for another rig)
    B3.bindErr = 0; const v = new THREE.Vector3();
    for (const k in D.bind) { const i = D.bones.indexOf(k); if (i < 0) continue; v.setFromMatrixPosition(R[i]); B3.bindErr = Math.max(B3.bindErr, Math.hypot(v.x - D.bind[k][0], v.y - D.bind[k][1], v.z - D.bind[k][2])); }
    if (B3.bindErr > 0.002) throw new Error('o rig e as malhas discordam (' + B3.bindErr.toFixed(4) + ' m)');
  }
  B3.bones = () => (D ? D.bones : null);

  // ------------------------------ the shapes (22a, D-554) ------------------------------
  // Each target of G.Feicao.ALVOS evaluated once on every point of every mesh: a mesh's header (one texel a target: where its run
  // of displacements starts, the first point it moves, how many) and the runs (one texel a point) in one table of numbers; each
  // point knows its mesh's header and its own index (aMorph). The eyes and their lids follow the targets that move them whole (at
  // the eye's centre) or make them bigger; the others leave the eyeballs as they are. Made at the start, never again
  const MW = 2048; let mtex = null; B3.MORPH = { texels: 0, bytes: 0, ms: 0 };
  const EYEZ = new Set([1, 2, 26, 27]), LIDZ = new Set([22, 28]);
  let PIV = null; // (each target's displacement at the face's hinges: the left eye's centre, the right one's, the jaw's)
  const Q3 = [0, 0, 0];
  // the turn of the normal a target makes (D-1426): of a surface moved by a field d, the normal goes to the cofactors of (I + ∇d) times it.
  // What is kept is the step on the plane across the modelled normal that takes it there, exact at weight one and near it on either
  // side, as two whole numbers in −NQ/2…NQ/2 of the target's largest: 247 × 247 of them fit the finite halves (no zero, no infinity: a
  // card gives them back as they were written)
  const NQ = 247, NHALF = 30504, HF = 1 / 2048; const DN = [0, 0, 0], JC = new Float64Array(9);
  function jac(Fe, k, x, y, z, J) { const q = Fe.at(k, x, y, z), a = q[0], b = q[1], c = q[2]; for (let e = 0; e < 3; e++) { const p = Fe.at(k, x + (e === 0 ? HF : 0), y + (e === 1 ? HF : 0), z + (e === 2 ? HF : 0)); let u = (p[0] - a) / HF, v = (p[1] - b) / HF, w = (p[2] - c) / HF;
    // (steeper than any flesh: the step fell over the edge of a field — taken from the other side, the gentler of the two; it left a bright speck by the jaw)
    if (Math.abs(u) + Math.abs(v) + Math.abs(w) > 0.8) { const r = Fe.at(k, x - (e === 0 ? HF : 0), y - (e === 1 ? HF : 0), z - (e === 2 ? HF : 0)), u1 = (a - r[0]) / HF, v1 = (b - r[1]) / HF, w1 = (c - r[2]) / HF; if (Math.abs(u1) + Math.abs(v1) + Math.abs(w1) < Math.abs(u) + Math.abs(v) + Math.abs(w)) { u = u1; v = v1; w = w1; } }
    J[e] = u; J[3 + e] = v; J[6 + e] = w; } }
  // (n turned by the field's gradient J → the step on the plane across n, in DN)
  function turn(J, n0, n1, n2, o) {
    const a = 1 + J[o], b = J[o + 1], c = J[o + 2], d = J[o + 3], e = 1 + J[o + 4], f = J[o + 5], g = J[o + 6], h = J[o + 7], i = 1 + J[o + 8];
    const m0 = (e * i - f * h) * n0 + (f * g - d * i) * n1 + (d * h - e * g) * n2, m1 = (c * h - b * i) * n0 + (a * i - c * g) * n1 + (b * g - a * h) * n2, m2 = (b * f - c * e) * n0 + (c * d - a * f) * n1 + (a * e - b * d) * n2;
    return passo(m0, m1, m2, n0, n1, n2);
  }
  function passo(m0, m1, m2, n0, n1, n2) {
    const q = m0 * n0 + m1 * n1 + m2 * n2, l = Math.hypot(m0, m1, m2); DN[0] = DN[1] = DN[2] = 0; if (l < 1e-9) return DN; const t0 = m0 - q * n0, t1 = m1 - q * n1, t2 = m2 - q * n2, t = Math.hypot(t0, t1, t2); if (t < 1e-9) return DN;
    const k = Math.min(q > 1e-6 ? t / q : 4, 4) / t; DN[0] = t0 * k; DN[1] = t1 * k; DN[2] = t2 * k; return DN; // (a stump's round end turns a normal all the way: kept at four, seventy-six degrees)
  }
  // on the skin itself the turn is the surface's own (L-2830): the smooth normal of each place of the shaped mesh against that of the modelled one. A field that bends inside
  // one triangle — the fold filled over a child's eye — has a gradient there that no triangle of the mesh follows, and the light went dark and bright in specks round the eyes
  function lugares(P) { const n = P.length / 3, mp = new Map(), id = new Int32Array(n); for (let i = 0; i < n; i++) { const k = `${Math.round(P[i * 3] * 2e4)},${Math.round(P[i * 3 + 1] * 2e4)},${Math.round(P[i * 3 + 2] * 2e4)}`; let q = mp.get(k); if (q === undefined) mp.set(k, q = mp.size); id[i] = q; } return { id, n: mp.size }; }
  // (a triangle the modeller folded under its neighbours, turned away from the very normals drawn at its corners, is not the surface anyone sees and has no say in it: the crumple on the
  // bridge of the nose and the one by the left corner of the mouth put a tab of light on every child's face, L-2880)
  function vistas(I, P, N) {
    const W = new Float32Array(I.length / 3);
    for (let t = 0; t < I.length; t += 3) {
      const a = I[t] * 3, b = I[t + 1] * 3, c = I[t + 2] * 3, e0 = P[b] - P[a], e1 = P[b + 1] - P[a + 1], e2 = P[b + 2] - P[a + 2], f0 = P[c] - P[a], f1 = P[c + 1] - P[a + 1], f2 = P[c + 2] - P[a + 2], x = e1 * f2 - e2 * f1, y = e2 * f0 - e0 * f2, z = e0 * f1 - e1 * f0;
      let s = 0; for (let k = t; k < t + 3; k++) { const i = I[k] * 3; s += (x * N[i] + y * N[i + 1] + z * N[i + 2]) / (Math.sqrt(N[i] * N[i] + N[i + 1] * N[i + 1] + N[i + 2] * N[i + 2]) || 1); }
      W[t / 3] = Math.min(1, Math.max(0, (s / 3 / (Math.sqrt(x * x + y * y + z * z) || 1) - 0.15) / 0.3));
    }
    return W;
  }
  function lisa(I, L, P, d) { // (d none: the modelled one, and each corner's share of it kept, for the triangles a target leaves alone)
    const N = new Float64Array(L.n * 3), C = d ? L.C : (L.C = new Float64Array(I.length * 3)), Q = d ? new Float32Array(P.length) : P; if (d) for (let i = 0; i < P.length; i++) Q[i] = P[i] + d[i];
    const parado = i => !d[i] && !d[i + 1] && !d[i + 2];
    for (let t = 0; t < I.length; t += 3) {
      const w = L.W[t / 3]; if (!(w > 0)) continue; const i0 = I[t] * 3, i1 = I[t + 1] * 3, i2 = I[t + 2] * 3, velho = d && parado(i0) && parado(i1) && parado(i2);
      for (let c = 0; c < 3; c++) {
        const o = (t + c) * 3, a = c === 0 ? i0 : c === 1 ? i1 : i2, q = L.id[I[t + c]] * 3; if (velho) { N[q] += C[o]; N[q + 1] += C[o + 1]; N[q + 2] += C[o + 2]; continue; }
        const b = c === 0 ? i1 : c === 1 ? i2 : i0, e = c === 0 ? i2 : c === 1 ? i0 : i1, e0 = Q[b] - Q[a], e1 = Q[b + 1] - Q[a + 1], e2 = Q[b + 2] - Q[a + 2], f0 = Q[e] - Q[a], f1 = Q[e + 1] - Q[a + 1], f2 = Q[e + 2] - Q[a + 2];
        const x = e1 * f2 - e2 * f1, y = e2 * f0 - e0 * f2, z = e0 * f1 - e1 * f0, l = Math.sqrt(x * x + y * y + z * z); if (l < 1e-14) continue;
        // (by the angle, as the modeller's own; but a sliver — thinner than a tenth of its length — counts for next to nothing: its flat corner, nearly half a turn, outweighed with a
        // direction worth nothing the whole cheek round it, a dark comma under a child's eye, L-2877)
        const ef = e0 * f0 + e1 * f1 + e2 * f2, ee = e0 * e0 + e1 * e1 + e2 * e2, ff = f0 * f0 + f1 * f1 + f2 * f2, fino = 10 * l / Math.max(ee, ff, ee + ff - 2 * ef), g = w * Math.atan2(l, ef) / l * (fino < 1 ? fino * fino : 1);
        N[q] += x * g; N[q + 1] += y * g; N[q + 2] += z * g; if (!d) { C[o] = x * g; C[o + 1] = y * g; C[o + 2] = z * g; }
      }
    }
    for (let i = 0; i < N.length; i += 3) { const l = Math.sqrt(N[i] * N[i] + N[i + 1] * N[i + 1] + N[i + 2] * N[i + 2]) || 1; N[i] /= l; N[i + 1] /= l; N[i + 2] /= l; } return N;
  }
  // (n turned as a turns to b, the shortest way → its step)
  function girada(A, B, o, n0, n1, n2) {
    const a0 = A[o], a1 = A[o + 1], a2 = A[o + 2], b0 = B[o], b1 = B[o + 1], b2 = B[o + 2], c = a0 * b0 + a1 * b1 + a2 * b2; if (c < -0.99) { DN[0] = DN[1] = DN[2] = 0; return DN; }
    const v0 = a1 * b2 - a2 * b1, v1 = a2 * b0 - a0 * b2, v2 = a0 * b1 - a1 * b0, k = (v0 * n0 + v1 * n1 + v2 * n2) / (1 + c); return passo(n0 * c + v1 * n2 - v2 * n1 + v0 * k, n1 * c + v2 * n0 - v0 * n2 + v1 * k, n2 * c + v0 * n1 - v1 * n0 + v2 * k, n0, n1, n2);
  }
  // (a child's face: n taken to its own surface's, b. What the modeller cut finer than the triangles — the furrows of a grown man under the eyes and by the mouth — turned with
  // the skin and stayed on every child as marks of weariness, L-2875. Not where the modelled normal is far from its surface, a lip or a lid that folds back on itself, nor where
  // the face hardly moves, at the edge of the target)
  function propria(A, B, o, n0, n1, n2, anda) {
    const c = A[o] * n0 + A[o + 1] * n1 + A[o + 2] * n2, s = Math.min(1, Math.max(0, (c - 0.8) / 0.12)) * Math.min(1, anda / 0.0006), g = girada(A, B, o, n0, n1, n2); if (!(s > 0)) return g;
    const g0 = g[0], g1 = g[1], g2 = g[2]; passo(B[o], B[o + 1], B[o + 2], n0, n1, n2); DN[0] = g0 + (DN[0] - g0) * s; DN[1] = g1 + (DN[1] - g1) * s; DN[2] = g2 + (DN[2] - g2) * s; return DN;
  }
  const axes = (n0, n1, n2, o) => { const s = n2 >= 0 ? 1 : -1, a = -1 / (s + n2), b = n0 * n1 * a; o[0] = 1 + s * n0 * n0 * a; o[1] = s * b; o[2] = -s * n0; o[3] = b; o[4] = s + n1 * n1 * a; o[5] = -n1; return o; }; // (the shader's own: b3nor)
  const bitsOf = c => (c < NHALF ? 0x0400 + c : 0x8400 + c - NHALF), codeOf = u => (u & 0x7fff) - 1024 + (u & 0x8000 ? NHALF : 0);
  function shapes() {
    const Fe = G.Feicao; if (!Fe || !Fe.ALVOS) return;
    const t0 = performance.now(), NT = Fe.NT; const hdr = [], runs = [], turns = [], rk = []; let off = 0;
    const eyes = D.face ? D.face.eyes : [[0.0371, 1.7036, 0.089], [-0.0371, 1.7036, 0.089]], jaw = D.face ? D.face.jaw : [0, 1.657, -0.004];
    const CH = G.Chapeu3D; let PELE = null; const AX = new Float64Array(6); const names = Object.keys(MESH); const HB = (names.length + (CH ? 1 : 0)) * NT; // (the headers first, then the runs)
    // (what is worn — the hair, a beard, a hat, the clothes — takes the shape of the body where it sits: each of its points moves as
    // the nearest point of the skin moves (the man's and the woman's near bodies), so a skirt goes out with a fat belly as far as the
    // belly goes, and a hat sits on a wider skull — the field at the cloth's own place fades sooner than the skin's. A stump is not
    // given to the clothes: a cloak by the forearm stays a cloak)
    const REF = []; for (const nm of ['corpoM', 'corpoF']) { const M = MESH[nm]; if (!M) continue; for (let i = 0; i < M.mo.length / 2; i++) if (M.zone[i] === 0) REF.push(M.pos[i * 3], M.pos[i * 3 + 1], M.pos[i * 3 + 2]); }
    // (the skin's points by cells of three centimetres in one plain table; the search goes out ring by ring, each cell looked at once —
    // it was two thirds of what opening the game cost here, every ring reading the ones inside it again)
    const RN = REF.length / 3, CS = 0.03, C0 = [1e9, 1e9, 1e9], CN = [-1e9, -1e9, -1e9]; for (let i = 0; i < RN * 3; i++) { const q = Math.floor(REF[i] / CS); if (q < C0[i % 3]) C0[i % 3] = q; if (q > CN[i % 3]) CN[i % 3] = q; }
    const NX = CN[0] - C0[0] + 1, NY = CN[1] - C0[1] + 1, NZ = CN[2] - C0[2] + 1, cell = new Array(RN ? NX * NY * NZ : 0);
    for (let i = 0; i < RN; i++) { const k = ((Math.floor(REF[i * 3] / CS) - C0[0]) * NY + Math.floor(REF[i * 3 + 1] / CS) - C0[1]) * NZ + Math.floor(REF[i * 3 + 2] / CS) - C0[2]; (cell[k] || (cell[k] = [])).push(i); }
    const nearest = (x, y, z) => { const cx = Math.floor(x / CS) - C0[0], cy = Math.floor(y / CS) - C0[1], cz = Math.floor(z / CS) - C0[2]; let best = -1, bd = 1e9;
      for (let r = 1, r0 = -1; r <= 12 && (best < 0 || bd > (r * CS) * (r * CS)); r0 = r, r += r < 3 ? 1 : 3) { for (let a = Math.max(-r, -cx); a <= r && cx + a < NX; a++) for (let b = Math.max(-r, -cy); b <= r && cy + b < NY; b++) { const dentro = Math.max(Math.abs(a), Math.abs(b)) <= r0; for (let c = Math.max(-r, -cz); c <= r && cz + c < NZ; c++) { if (dentro && c >= -r0 && c <= r0) { c = r0; continue; } const l = cell[((cx + a) * NY + cy + b) * NZ + cz + c]; if (!l) continue;
        for (const i of l) { const d = (REF[i * 3] - x) ** 2 + 9 * (REF[i * 3 + 1] - y) ** 2 + (REF[i * 3 + 2] - z) ** 2; if (d < bd) { bd = d; best = i; } } } } } // (the skin at the same height first: a loose blouse over the belly takes the belly's, not the bust's)
      return best; };
    const RF = new Map(); // (each target's displacement at the reference points, made once)
    const refD = k => { let d = RF.get(k); if (!d) { d = new Float32Array(RN * 3); for (let i = 0; i < RN; i++) { const q = Fe.at(k, REF[i * 3], REF[i * 3 + 1], REF[i * 3 + 2]); d[i * 3] = q[0]; d[i * 3 + 1] = q[1]; d[i * 3 + 2] = q[2]; } RF.set(k, d); } return d; };
    const RJ = new Map(); // (and its gradient there: the cloth turns as the skin under it does)
    const refJ = (k, r, D) => { let J = RJ.get(k); if (!J) RJ.set(k, J = { m: new Float32Array(RN * 9), ok: new Uint8Array(RN) }); if (!J.ok[r]) { J.ok[r] = 1; if (D[r * 3] || D[r * 3 + 1] || D[r * 3 + 2]) { jac(Fe, k, REF[r * 3], REF[r * 3 + 1], REF[r * 3 + 2], JC); J.m.set(JC, r * 9); } } return J.m; };
    for (const name of names) {
      const M = MESH[name], n = M.mo.length / 2, P = M.pos, Z = M.zone, NR = M.geo.attributes.normal.array; const base = hdr.length / 4;
      const worn = !/^corpo/.test(name) && RN > 0; let NI = null;
      // (the hair and the hat move together, as the head under them in their own direction does: each by its own nearest skin, a face with wide ears opened the hair and not the helmet over it, L-2836)
      const na = worn && CH && (CH.ASSENTO[name.replace(/_\d$/, '')] || Z.includes(3)) ? CH.naCabeca(PELE || (PELE = CH.pele(peca('corpoM')))) : null;
      if (worn) { NI = new Int32Array(n); for (let i = 0; i < n; i++) { const q = na ? na(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]) : null; NI[i] = q ? nearest(q[0], q[1], q[2]) : nearest(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]); } }
      let lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < n; i++) for (let a = 0; a < 3; a++) { const q = P[i * 3 + a]; if (q < lo[a]) lo[a] = q; if (q > hi[a]) hi[a] = q; }
      const I = M.geo.index.array, LG = worn ? null : lugares(P); if (LG) LG.W = vistas(I, P, NR); const A0 = worn ? null : lisa(I, LG, P, null);
      for (let k = 0; k < NT; k++) {
        const T = Fe.ALVOS[k], b = T.box;
        if ((worn && /^coto|^dobra$/.test(T.name)) || hi[0] < b[0][0] || hi[1] < b[0][1] || hi[2] < b[0][2] || lo[0] > b[1][0] || lo[1] > b[1][1] || lo[2] > b[1][2]) { hdr.push(-1, 0, 0, 0); continue; }
        const d = new Float32Array(n * 3), tn = new Float32Array(n * 2); let first = -1, last = -1, big = 0; const RD = worn ? refD(k) : null;
        const guarda = (i, g, n0, n1, n2) => { axes(n0, n1, n2, AX); const u = g[0] * AX[0] + g[1] * AX[1] + g[2] * AX[2], v = g[0] * AX[3] + g[1] * AX[4] + g[2] * AX[5]; tn[i * 2] = u; tn[i * 2 + 1] = v; big = Math.max(big, Math.abs(u), Math.abs(v)); };
        for (let i = 0; i < n; i++) {
          const z = Z[i], x = P[i * 3], y = P[i * 3 + 1], zz = P[i * 3 + 2]; let q;
          if (EYEZ.has(z) || LIDZ.has(z)) {
            // (the eye and its lids are one: they move whole, or grow, with the targets that move the eye — never bent by the others,
            // or a lid pushed into its globe lets the eye through it when it closes)
            if (T.eye === 'move') { const c = eyes[x >= 0 ? 0 : 1]; q = Fe.at(k, c[0], c[1], c[2]); if (T.olho) T.olho(q, x, y, zz); }
            else if (T.eye === 'scale') q = Fe.at(k, x, y, zz); else continue;
          } else if (worn) { const r = NI[i]; if (r < 0) continue; Q3[0] = RD[r * 3]; Q3[1] = RD[r * 3 + 1]; Q3[2] = RD[r * 3 + 2]; q = Q3; }
          else q = Fe.at(k, x, y, zz);
          if (Math.abs(q[0]) + Math.abs(q[1]) + Math.abs(q[2]) < 2e-5) continue;
          d[i * 3] = q[0]; d[i * 3 + 1] = q[1]; d[i * 3 + 2] = q[2]; if (first < 0) first = i; last = i;
          if (T.eye === 'move' && (EYEZ.has(z) || LIDZ.has(z))) continue; // (moved whole: turned by nothing)
          if (!worn && z === 0) continue; // (the skin: below, when all of it has moved)
          const l = Math.hypot(NR[i * 3], NR[i * 3 + 1], NR[i * 3 + 2]) || 1, n0 = NR[i * 3] / l, n1 = NR[i * 3 + 1] / l, n2 = NR[i * 3 + 2] / l; let g;
          if (worn) g = turn(refJ(k, NI[i], RD), n0, n1, n2, NI[i] * 9); else { jac(Fe, k, x, y, zz, JC); g = turn(JC, n0, n1, n2, 0); }
          guarda(i, g, n0, n1, n2);
        }
        if (first < 0) { hdr.push(-1, 0, 0, 0); continue; }
        if (!worn) { const A1 = lisa(I, LG, P, d); for (let i = first; i <= last; i++) { if (Z[i] !== 0 || !(d[i * 3] || d[i * 3 + 1] || d[i * 3 + 2])) continue; const l = Math.hypot(NR[i * 3], NR[i * 3 + 1], NR[i * 3 + 2]) || 1, n0 = NR[i * 3] / l, n1 = NR[i * 3 + 1] / l, n2 = NR[i * 3 + 2] / l; const o = LG.id[i] * 3; guarda(i, T.name === 'infancia' ? propria(A0, A1, o, n0, n1, n2, Math.hypot(d[i * 3], d[i * 3 + 1], d[i * 3 + 2])) : girada(A0, A1, o, n0, n1, n2), n0, n1, n2); } }
        const cnt = last - first + 1; const st = big / (NQ >> 1); hdr.push(off, first, cnt, st); runs.push(d.subarray(first * 3, (last + 1) * 3)); turns.push([tn.subarray(first * 2, (last + 1) * 2), st]); rk.push(T.kind !== 'corpo' ? 'rosto' : /^coto/.test(T.name) ? 'coto' : 'corpo'); off += cnt;
      }
      for (let i = 0; i < n; i++) M.mo[i * 2] = base; M.geo.attributes.aMorph.needsUpdate = true;
    }
    // (and what a ring round the head does — the crown, the laurel, the band of feathers —, for its twins, js/chapeu3d.js: the skin under it moves each place by some millimetres of its
    // own, and a crown is no soft wax: what the whole round does is taken together, raised, leaned, longer or wider, and never bent, L-2836)
    let aro = -1;
    if (CH) { aro = hdr.length / 4; const n = CH.AROS, NI = []; for (let j = 0; j < n; j++) { const q = CH.aoRedor(j); NI.push(nearest(q[0], q[1], q[2])); }
      for (let k = 0; k < NT; k++) { const T = Fe.ALVOS[k], d = new Float32Array(n * 3); let big = 0; if (RN && !/^coto|^dobra$/.test(T.name) && T.box[0][1] < 1.8 && T.box[1][1] > 1.74) { const RD = refD(k); for (let i = 0; i < n * 3; i++) big = Math.max(big, Math.abs(d[i] = RD[NI[(i / 3) | 0] * 3 + i % 3])); }
        if (big < 2e-5) { hdr.push(-1, 0, 0, 0); continue; } CH.firme(d); hdr.push(off, 0, n, 0); runs.push(d); turns.push([new Float32Array(n * 2), 0]); rk.push(T.kind !== 'corpo' ? 'rosto' : 'corpo'); off += n; } }
    // (22a wave 2, D-642: the runs in half floats — half the memory on the card; the headers, whole numbers past what a half keeps,
    // in a small table of full floats. The CPU's sum reads the very halves the card reads; err is what a half loses)
    const rows = Math.max(1, Math.ceil(off / MW)), hrows = Math.max(1, Math.ceil(HB / MW)), DU = THREE.DataUtils;
    const half = new Uint16Array(MW * rows * 4), buf = new Float32Array(MW * rows * 4), hbuf = new Float32Array(MW * hrows * 4); hbuf.set(hdr, 0);
    // (the nearest half — THREE's own cuts toward zero, a whole step lost —, and what a half loses by the kind of target: the face's —
    // the identity, the years, the features —, the body's, the stump's)
    const toHalf = x => { let h = DU.toHalfFloat(x); const h2 = h + 1; if ((h2 & 0x7fff) < 0x7c00 && Math.abs(DU.fromHalfFloat(h2) - x) < Math.abs(DU.fromHalfFloat(h) - x)) h = h2; return h; };
    let j = 0, err = 0; const errs = { rosto: 0, corpo: 0, coto: 0 };
    runs.forEach((r, q) => { for (let i = 0; i < r.length / 3; i++) { for (let a = 0; a < 3; a++) { const h16 = toHalf(r[i * 3 + a]); half[j + a] = h16; const b = DU.fromHalfFloat(h16); buf[j + a] = b; const e = Math.abs(b - r[i * 3 + a]); if (e > err) err = e; if (e > errs[rk[q]]) errs[rk[q]] = e; }
      const [tn, st] = turns[q], H = NQ >> 1, h16 = bitsOf(st > 0 ? (Math.round(tn[i * 2] / st) + H) * NQ + Math.round(tn[i * 2 + 1] / st) + H : H * NQ + H); half[j + 3] = h16; buf[j + 3] = DU.fromHalfFloat(h16); j += 4; } });
    const tx = (data, h, type) => { const t = new THREE.DataTexture(data, MW, h, THREE.RGBAFormat, type); t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true; return t; };
    mtex = tx(half, rows, THREE.HalfFloatType); const htex = tx(hbuf, hrows, THREE.FloatType);
    B3.U2.value = mtex; B3.U3.value = htex; B3._morph = { buf, half, hdr: Float32Array.from(hdr), names, NT, err, errs, aro };
    PIV = Fe.ALVOS.map((T, k) => [eyes[0], eyes[1], jaw].map(c => Array.from(Fe.at(k, c[0], c[1], c[2]))));
    B3.MORPH = { texels: off + HB, bytes: half.byteLength + hbuf.byteLength, full: (off + HB) * 16, ms: performance.now() - t0, err, errs };
  }
  // (for the tests and the verifier: the displacement of every point of a mesh for the weights w — the shader's own sum, on the CPU)
  B3.morphOf = function (name, w) {
    const Mo = B3._morph, M = MESH[name]; if (!Mo || !M) return null; const n = M.mo.length / 2, out = new Float32Array((M.de ? G.Chapeu3D.AROS : n) * 3), base = M.mo[0];
    for (let k = 0; k < Mo.NT; k++) { const wk = w[k]; if (!wk) continue; const h = (base + k) * 4; const o = Mo.hdr[h]; if (o < 0) continue; const f = Mo.hdr[h + 1], c = Mo.hdr[h + 2];
      for (let i = 0; i < c; i++) { const j = (o + i) * 4; out[(f + i) * 3] += wk * Mo.buf[j]; out[(f + i) * 3 + 1] += wk * Mo.buf[j + 1]; out[(f + i) * 3 + 2] += wk * Mo.buf[j + 2]; } }
    if (M.de) { const q = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) q[i] = out[M.de[(i / 3) | 0] * 3 + i % 3]; return q; } // (a twin's points: as their places round the ring)
    return out;
  };

  // (and the normal of every point of a mesh for the weights w, as the shader makes it)
  B3.normalOf = function (name, w) {
    const Mo = B3._morph, M = MESH[name]; if (!M) return null; const n = M.mo.length / 2, N = M.geo.attributes.normal.array, out = new Float32Array(n * 3), t = new Float32Array((M.de ? G.Chapeu3D.AROS : n) * 2), base = M.mo[0], AX = new Float64Array(6), H = NQ >> 1;
    if (Mo && w) for (let k = 0; k < Mo.NT; k++) { const wk = w[k]; if (!wk) continue; const h = (base + k) * 4, o = Mo.hdr[h], s = Mo.hdr[h + 3]; if (o < 0 || !(s > 0)) continue; const f = Mo.hdr[h + 1], c = Mo.hdr[h + 2];
      for (let i = 0; i < c; i++) { const q = codeOf(Mo.half[(o + i) * 4 + 3]), a = Math.floor(q / NQ); t[(f + i) * 2] += wk * s * (a - H); t[(f + i) * 2 + 1] += wk * s * (q - a * NQ - H); } }
    for (let i = 0; i < n; i++) { let a = N[i * 3], b = N[i * 3 + 1], c = N[i * 3 + 2]; const l = Math.hypot(a, b, c) || 1; a /= l; b /= l; c /= l; axes(a, b, c, AX); const j = M.de ? M.de[i] : i, u = t[j * 2], v = t[j * 2 + 1];
      a += AX[0] * u + AX[3] * v; b += AX[1] * u + AX[4] * v; c += AX[2] * u + AX[5] * v; const m = Math.hypot(a, b, c) || 1; out[i * 3] = a / m; out[i * 3 + 1] = b / m; out[i * 3 + 2] = c / m; }
    return out;
  };

  // ------------------------------ a frame ------------------------------
  const K = { m: null, c: null };
  B3.begin = function () { novos = 0; for (const k in MESH) MESH[k].n = 0; B3.rows = 0; B3.fadeRow.value = -10; B3.fade.value = 0; };
  // a person in row `row`: R the rig's frames (world), pose and look; which meshes they wear
  const AT = []; // (where each row's person stands, for the verifier: X, Y, Z, size)
  const WORN = []; // (what each row's person wears, for the verifier: their clothes, their skin)
  B3.put = function (row, R, pose, L, X, Y, Z) {
    if (!K.m) { K.m = new THREE.Matrix4(); K.c = new THREE.Color(); }
    AT[row] = [X, Y, Z, L.s || 1, R[0].elements[12], R[0].elements[13], R[0].elements[14]];
    { const av = G.People3D && G.People3D.avatar; const f = av && L === av.look && G.Cam3D && G.Cam3D.bodyFade ? G.Cam3D.bodyFade() : 0; if (f > 0) { B3.fadeRow.value = row; B3.fade.value = f; } }
    const o = row * TW * 4; WORN[row] = [L.out || DEF, L.skin];
    const fv = faceOf(pose, L); // (the face as the drawing turns it: the lids and the jaw, the channels)
    const fe = L.fe || null; weightsOf(fe, fv, !!(L.out && L.out.hatM === 'chapeu' && !L.bare));
    // (a few steps off the lips are not cut — the mouth is painted open there —: the jaw goes a third as far, the face does not stretch)
    if (B3.lod && (L.lod | 0) >= 1) fv.jawA *= 0.35;
    // (the face's bones turn about their hinges as the person's shape moved them — the eyes further apart, the jaw longer)
    if (FB) for (let k = 0; k < 5; k++) { const F = FR[k] || (FR[k] = new THREE.Matrix4()); const dq = pivOf(k);
      K.r = K.r || new THREE.Matrix4(); K.t = K.t || new THREE.Matrix4();
      F.copy(R[B3.HEAD]).multiply(FOFF[k]).multiply(K.t.makeTranslation(dq[0], dq[1], dq[2])).multiply(K.r.makeRotationX(k === 0 ? fv.jawA : k < 3 ? fv.upA : fv.loA)).multiply(K.t.makeTranslation(-dq[0], -dq[1], -dq[2])); }
    for (let b = 0; b < NB; b++) {
      const Rb = FB && b >= FB[0] ? FR[b - FB[0]] : R[b];
      const e = K.m.multiplyMatrices(Rb, inv[b]).elements; const j = o + b * 12;
      buf[j] = e[0]; buf[j + 1] = e[4]; buf[j + 2] = e[8]; buf[j + 3] = e[12];
      buf[j + 4] = e[1]; buf[j + 5] = e[5]; buf[j + 6] = e[9]; buf[j + 7] = e[13];
      buf[j + 8] = e[2]; buf[j + 9] = e[6]; buf[j + 10] = e[10]; buf[j + 11] = e[14];
    }
    const p = o + PB * 4;
    const f = L.face || {}, u = L.out || DEF;
    const set = (k, a, b, c, d) => { const j = p + k * 4; buf[j] = a; buf[j + 1] = b; buf[j + 2] = c; buf[j + 3] = d; };
    // (the face's paint from the channels — the animation's pose.face or today's face, the same words (D-556): the blink, the look,
    // the mouth, the smile, the brows, the eyes wide and narrowed, the blush)
    const RI = G.Rosto && G.Rosto.IDX, c = fv.ch;
    if (RI) { set(0, Math.min(1, Math.max(0, c[RI.blink])), c[RI.gazeX], c[RI.gazeY], c[RI.jaw]); set(1, c[RI.smile], c[RI.browUp], c[RI.browIn], (u.blush || 0) + c[RI.blush]); set(40, c[RI.browSad], c[RI.wide], c[RI.squint], L.cuir || 0); }
    else { set(0, f.closed || 0, f.gx || 0, f.gy || 0, f.mouth || 0); set(1, f.smile || 0, f.up || 0, f.angry || 0, (u.blush || 0) + (f.blush || 0)); set(40, f.sad || 0, f.wide || 0, f.squint || 0, L.cuir || 0); }
    set(2, u.sleeve, u.neck, u.bootTop, u.legs); set(3, u.beltY, u.beltH, u.overK, u.strap);
    set(43, fv.upA, fv.loA, fv.jawA, fe ? fe.girth : 1); for (let k = 0; k < 5; k++) set(44 + k, fv.ch[k * 4], fv.ch[k * 4 + 1], fv.ch[k * 4 + 2], fv.ch[k * 4 + 3]);
    for (let k = 0; k < NW; k++) set(WT + k, SW[k * 4], SW[k * 4 + 1], SW[k * 4 + 2], SW[k * 4 + 3]);
    col(p + 4 * 4, L.skin); lin(5, u.lin.cloth); lin(6, u.lin.trim); lin(7, u.lin.pants); lin(8, u.lin.boots); lin(9, u.lin.belt);
    col(p + 10 * 4, L.hair); lin(11, u.lin.iris); lin(12, u.lin.lips); lin(13, u.lin.over); lin(14, u.lin.metal);
    set(15, u.torso, u.motif, u.feetK, u.skirt === 'saiaL' ? 2 : u.skirt === 'saiaC' ? 1 : 0); lin(16, u.lin.hat); lin(17, u.lin.cloak); lin(18, u.lin.beads); set(19, u.hem, u.cloakTrim, u.fur || 0, L.fem ? 1 : 0);
    function lin(k, c) { const j = p + k * 4; buf[j] = c[0]; buf[j + 1] = c[1]; buf[j + 2] = c[2]; buf[j + 3] = 1; }
    // (the cloth: the lag of the steps, the speed, its own clock; the ground under it; the joints it is kept off)
    const gr = L.ground !== undefined && Number.isFinite(L.ground);
    set(20, pose.clothB || 0, pose.clothV || 0, ((L.id || 0) % 97) * 0.37, u.fabO || 1); set(21, gr ? L.ground : 0, L.s || 1, gr ? 1 : 0, u.fab || 1);
    for (let k = 0; k < JOINTS.length; k++) {
      const j = p + (22 + k) * 4;
      if (JIDX[k] >= 0) { const e = R[JIDX[k]].elements; buf[j] = e[12]; buf[j + 1] = e[13]; buf[j + 2] = e[14]; buf[j + 3] = 1; }
      else { const e = R[B3.CHEST].elements, o = k === 2 ? 0 : 8, l = Math.hypot(e[o], e[o + 1], e[o + 2]) || 1; buf[j] = e[o] / l; buf[j + 1] = e[o + 1] / l; buf[j + 2] = e[o + 2] / l; buf[j + 3] = 0; }
    }
    for (let k = 0; k < 2; k++) { const e = R[JIDX[4 + k * 3]].elements, j = p + (38 + k) * 4, x = (k ? -1 : 1) * CAP[0], y = CAP[1];
      buf[j] = e[0] * x + e[4] * y + e[12]; buf[j + 1] = e[1] * x + e[5] * y + e[13]; buf[j + 2] = e[2] * x + e[6] * y + e[14]; buf[j + 3] = 1; }
    for (let k = 0; k < 2; k++) { const b = B3.HIPH[k], e = K.m.multiplyMatrices(R[b], inv[b]).elements, j = p + (41 + k) * 4, x = (k ? -1 : 1) * SEAT[0], y = SEAT[1], z = SEAT[2];
      buf[j] = e[0] * x + e[4] * y + e[8] * z + e[12]; buf[j + 1] = e[1] * x + e[5] * y + e[9] * z + e[13]; buf[j + 2] = e[2] * x + e[6] * y + e[10] * z + e[14]; buf[j + 3] = 1; }
    // (what this person wears: the body, the hair, the beard, the skirt or the robe, the cloak, the hat — each in the level of
    // detail the eye's distance asks (People3D: 0 near, 1 a few steps off, 2 far))
    const lv = B3.lod ? Math.max(0, Math.min(2, L.lod | 0)) : 0;
    const bd = u.body && MESH[u.body] ? u.body : L.fem ? 'corpoF' : 'corpoM';
    AT[row][7] = useL(MESH[bd] ? bd : 'corpoM', lv, row);
    const ps = u.hatM ? posto(u.hatM, u.hairM, lv) : SEM; buf[p + 24 * 4 + 3] = ps.vaga; // (the hat's place among the numbers of the hair: texel 24.w)
    if (u.hairM && !ps.raspa) useL(u.hairM, ps.nivel < 0 ? lv : ps.nivel, row); if (u.beard) useL(u.beard, lv, row); if (u.skirt) useL(u.skirt, lv, row); if (u.cloakM) useL(u.cloakM, lv, row); if (u.hatM) use(ps.malha, row); if (u.topM) useL(u.topM, lv, row);
    if (row + 1 > B3.rows) B3.rows = row + 1;
  };
  // the face as the drawing turns it (22a, D-553, D-556): the channels of G.Rosto when the animation writes them (pose.face, 22c —
  // a Float32Array in G.Rosto's order), else the face of today (L.face: the blink, the mouth, the mood); the lids' and the jaw's
  // angles from them — the upper lid down to meet the lower in a blink, up in fear, down in a laugh and a glare; the lower lid up
  // in a laugh; the jaw open for the «a» of speech, the laugh, the shout
  const LID0 = 4; // (the upper lid at rest, in degrees below where it was modelled: over two millimetres of the iris, L-2815)
  const FV = { upA: 0, loA: 0, jawA: 0, ch: new Float32Array(20) }; const RAD = Math.PI / 180;
  function faceOf(pose, L) {
    const RI = G.Rosto && G.Rosto.IDX, ch = FV.ch, pf = pose && pose.face;
    if (RI && pf && pf.length >= G.Rosto.CH.length) { for (let k = 0; k < 20 && k < pf.length; k++) ch[k] = pf[k]; }
    else { const f = L.face || {}; ch.fill(0); if (RI) { ch[RI.blink] = f.closed || 0; ch[RI.gazeX] = f.gx || 0; ch[RI.gazeY] = f.gy || 0; ch[RI.jaw] = f.mouth || 0; ch[RI.smile] = f.smile || 0; ch[RI.browUp] = f.up || 0; ch[RI.browIn] = f.angry || 0; ch[RI.browSad] = f.sad || 0; ch[RI.wide] = f.wide || 0; ch[RI.squint] = f.squint || 0; ch[RI.blush] = f.blush || 0; } }
    if (!RI) { FV.upA = 0; FV.loA = 0; FV.jawA = 0; return FV; }
    const cl = (x, a, b) => (x < a ? a : x > b ? b : x);
    const bl = cl(ch[RI.blink], 0, 1), sq = cl(ch[RI.squint], 0, 1), wd = cl(ch[RI.wide], 0, 1), sd = cl(ch[RI.browSad], 0, 1), sm = cl(ch[RI.smile], -1, 1), pn = cl(ch[RI.pain], 0, 1);
    // (at rest the eye is calm — the upper lid over the top of the iris, a tenth or so of it, the lower one at its rim: the mesh's
    // own rest, rosto.py LID_REST_*; the white above and below it is the wide channel's, fear and awe, never the rest's: D-557)
    // (the upper lid that falls with the years — the old one's hooded eye, D-637; a little less since every lid rests lower, L-2815: he slept standing —, shut at a blink in the same place)
    const fe = L && L.fe, FX = G.Feicao && G.Feicao.IDX, dr = fe && fe.w && FX ? fe.w[FX.velho] * 3 + fe.w[FX.anciao] * 2.5 - fe.w[FX.infancia] * 9 : 0; // (and a child's, wide awake: L-2821)
    FV.loA = -cl(bl * 14 + sq * 12 + Math.max(0, sm) * 4 + pn * 8 - wd * 4, -10, 26) * RAD;
    FV.upA = cl((dr + LID0) * (1 - bl) * (1 - wd) + bl * 56 + sq * 13 + sd * 6 + pn * 14 - wd * 22, -30, 56) * RAD;
    FV.jawA = cl(ch[RI.jaw], 0, 1) * 24 * RAD;
    return FV;
  }
  // the shape's weights of a person for this frame: their own (G.Feicao: the genes, the years, the body) and the face's movements
  // from its channels — the smile (one corner more than the other), the frown, the brows, the sneer, the lips (D-556)
  const SW = new Float32Array(NW * 4), DQ = [0, 0, 0];
  function weightsOf(fe, fv, aba) {
    SW.fill(0); const Fe = G.Feicao; if (!Fe || !Fe.IDX) return; const X0 = Fe.IDX;
    if (fe && fe.w) for (let k = 0; k < fe.w.length && k < PT; k++) SW[k] = fe.w[k];
    if (fe && fe.paint) { SW[PT] = fe.paint[0]; SW[PT + 1] = fe.paint[1]; } else SW[PT + 1] = 0.5; // (the freckles, the brows' weight: the last texel)
    SW[PT + 2] = Math.min(1, SW[X0.maduro] * 0.35 + SW[X0.velho] * 0.8 + SW[X0.anciao] * 0.6); // (the lines of the years)
    SW[PT + 3] = fe ? fe.greyT || 0 : 0; // (the grey of the hair: the brows go with it, D-635)
    SW[PT - 1] = aba ? 1 : 0; // (a wide brim over the face)
    const RI = G.Rosto && G.Rosto.IDX; if (!RI) return; const ch = fv.ch, X = Fe.IDX;
    const smi = ch[RI.smile], side = ch[RI.smileSide], pn = ch[RI.pain];
    SW[X.sorrisoE] = Math.max(0, smi) * (1 - 0.6 * side); SW[X.sorrisoD] = Math.max(0, smi) * (1 + 0.6 * side); SW[X.tristeza] = Math.max(0, -smi);
    SW[X.sobeSobr] = ch[RI.browUp] * 0.9 + ch[RI.wide] * 0.3; SW[X.franze] = ch[RI.browIn] + pn * 0.6; SW[X.tristeSobr] = ch[RI.browSad];
    SW[X.nojo] = ch[RI.sneer]; SW[X.bico] = ch[RI.pucker]; SW[X.aperta] = ch[RI.press]; SW[X.estica] = ch[RI.stretch] + pn * 0.5;
  }
  // (where a face bone's hinge is for this person: the jaw's, an eye's — the targets' own displacement there, weighted)
  function pivOf(k) {
    DQ[0] = DQ[1] = DQ[2] = 0; if (!PIV) return DQ; const c = k === 0 ? 2 : k === 1 || k === 3 ? 0 : 1;
    for (let t = 0; t < PIV.length; t++) { const w = SW[t]; if (!w) continue; const q = PIV[t][c]; DQ[0] += w * q[0]; DQ[1] += w * q[1]; DQ[2] += w * q[2]; }
    return DQ;
  }
  // (who has no clothes of their own yet — the fallback's look: a plain tunic)
  const DEF = { sleeve: 0.585, neck: 0, bootTop: 0.11, legs: 1, beltY: 1.01, beltH: 0.017, overK: 0, strap: 0, torso: 0, motif: 0, feetK: 0, hem: 1, cloakTrim: 0, fur: 0, blush: 0,
    lin: { cloth: [0.4, 0.25, 0.12], trim: [0.4, 0.06, 0.04], pants: [0.07, 0.05, 0.04], boots: [0.1, 0.05, 0.03], belt: [0.05, 0.03, 0.02], iris: [0.07, 0.04, 0.02], lips: [0.5, 0.2, 0.18], over: [0.4, 0.25, 0.12], metal: [0.45, 0.25, 0.07], hat: [0.4, 0.25, 0.12], cloak: [0.2, 0.12, 0.06], beads: [0.6, 0.2, 0.03] } };
  function col(j, hex) { K.c.set(hex || '#888888'); buf[j] = K.c.r; buf[j + 1] = K.c.g; buf[j + 2] = K.c.b; buf[j + 3] = 1; }
  function use(name, row) { const M = MESH[name]; if (M && M.n < MAXR) M.rows[M.n++] = row; }
  const LVL = {}, LVN = {}; // (a mesh's name → its levels' meshes, and which level each one really is)
  function useL(name, lv, row) { const a = LVL[name]; if (!a) { use(name, row); return 0; } use(a[lv], row); return LVN[name][lv]; } // (the level used)
  B3.use = use; B3.levels = name => (LVL[name] ? LVL[name].slice() : null);
  B3.end = function () {
    let calls = 0, tris = 0;
    for (const k in MESH) { const M = MESH[k]; M.geo.instanceCount = M.n; M.mesh.visible = M.n > 0; if (M.n) { M.ra.needsUpdate = true; calls++; tris += M.n * M.tris; } }
    if (B3.rows) tex.needsUpdate = true;
    B3.calls = calls; B3.tris = tris;
  };
  B3.clear = function () { for (const k in MESH) { MESH[k].n = 0; MESH[k].geo.instanceCount = 0; MESH[k].mesh.visible = false; } B3.rows = 0; };
  // (for the verifier: every number of every row drawn is a number; every mesh's rows are rows that were written)
  B3.check = function () {
    const out = []; if (!B3.ready) return out;
    for (let r = 0; r < B3.rows; r++) { const o = r * TW * 4; for (let k = 0; k < TW * 4; k++) if (!Number.isFinite(buf[o + k])) { out.push(`corpo ${r}: número inválido nos ossos`); return out; } }
    for (const k in MESH) { const M = MESH[k]; for (let i = 0; i < M.n; i++) if (!(M.rows[i] >= 0 && M.rows[i] < B3.rows)) { out.push(`malha ${k}: linha ${M.rows[i]} não desenhada`); break; } }
    // (every row drawn has one body, and only one; nobody's hips far from where the world has them)
    const bodies = new Array(B3.rows).fill(0); for (const k in MESH) if (/^corpo/.test(k)) for (let i = 0; i < MESH[k].n; i++) bodies[MESH[k].rows[i]]++;
    for (let r = 0; r < B3.rows; r++) {
      if (bodies[r] !== 1) { out.push(`corpo ${r}: ${bodies[r]} corpos na mesma linha`); break; }
      const a = AT[r]; if (!a) continue; const dh = Math.hypot(a[4] - a[0], a[6] - a[2]), dv = a[5] - a[1];
      if (dh > 1.2 * a[3] || dv < -0.4 || dv > 1.4 * a[3]) { out.push(`corpo ${r}: a pelve a ${dh.toFixed(2)} m de onde a pessoa está (altura ${dv.toFixed(2)})`); break; }
    }
    // (nobody drawn naked: clothes on the trunk or on the hips — a tunic, a dress, an apron-dress; a skirt, a kilt, a
    // loincloth or trousers —, and not of the colour of their own skin)
    for (let r = 0; r < B3.rows; r++) { const w = WORN[r]; if (!w) continue; const why = B3.bare(w[0], w[1]); if (why) { out.push(`corpo ${r}: ${why} (${w[0].sig || 'sem roupa própria'})`); break; } }
    return out;
  };
  // what is bare of a person dressed in u with skin skin: '' if they are dressed, or what is missing
  B3.bare = function (u, skin) {
    if (!K.c) K.c = new THREE.Color();
    K.c.set(skin || '#888888'); const sk = lab(K.c.r, K.c.g, K.c.b);
    const far = c => { const q = lab(c[0], c[1], c[2]); return Math.hypot(q[0] - sk[0], q[1] - sk[1], q[2] - sk[2]) >= 10; }; // (a cloth the colour of the skin is no cloth)
    const trunk = ((u.torso === 0 || !!u.topM) && far(u.lin.cloth)) || (u.overK === 1 && far(u.lin.over));
    const skirtC = u.overK === 1 || u.overK === 3 ? u.lin.over : u.lin.cloth;
    const hips = (!!u.skirt && far(skirtC)) || (u.legs >= 1 && far(u.lin.pants));
    return !trunk && !hips ? 'sem roupa no tronco e nos quadris' : '';
  };
  function lab(r, g, b) { // (linear RGB → CIE L*a*b*, D65)
    const f = t => (t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116);
    const X = f((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.9505), Y = f(0.2126 * r + 0.7152 * g + 0.0722 * b), Z = f((0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.089);
    return [116 * Y - 16, 500 * (X - Y), 200 * (Y - Z)];
  }
  B3.meshes = () => Object.keys(MESH).map(k => ({ name: k, n: MESH[k].n, tris: MESH[k].tris }));
  B3.layer = n => { camada = n; for (const k in MESH) MESH[k].mesh.layers.enable(n); }; // (the god's panel's portrait sees the bodies on a layer of its own: Retrato3D, D-645)
  B3.at = row => AT[row]; // (for the verifier: where row's person stands [X, Y, Z, size, hips X, Y, Z, the body's level of detail])
  B3._buf = () => buf; B3._tw = () => TW; // (for the tests: the rows of numbers, read only)
  // (a shader the graphics card refused when it first drew — no error to catch at the start: People3D asks after drawing,
  // and goes back to its pieces)
  B3.broken = function (renderer) {
    if (!B3.ready || !renderer || !renderer.properties) return false;
    for (const m of [mat, matL, depth]) { const pr = renderer.properties.get(m); const prog = pr && pr.currentProgram; if (prog && prog.diagnostics && prog.diagnostics.runnable === false) return true; }
    return false;
  };
})(window.G);
