'use strict';
// ============================================================
//  Nobre3D: the noble things of the 3D — sculpted, carved and
//  gilded outside the game (arte/nobre, in Python: clay, relief,
//  bake, paint) and brought in a pack a people (js/nobre-<povo>.js,
//  never by index.html), drawn with a material that takes the
//  light as the real thing does: marble, gold leaf, ivory, bronze,
//  painted wood (a physical material: colour, relief, roughness,
//  metal), in the light of the room itself — the volume of the
//  Luz3D, the sun and its shadows, the flames —, the gold and the
//  polished floor reflecting the hall they stand in.
//  The contract of the showcase: planos/vitrine.md (D-1190 on).
//   · the packs: N.receive(povo, dados) — a pack's own file calls
//     it —, N.want(povo) asks for a people's, N.ready, N.gen;
//   · the shapes: N.modelo, N.geo(povo, nome, lod);
//   · the material of a set of pictures: N.mat(povo, set, o);
//   · where a strip, a tile, a mural lies in its set: N.trim,
//     N.tile, N.mural;
//   · what the people has to make them of: N.materia(b).
//  Only seen: nothing here touches the world nor draws on any
//  chance.
// ============================================================
(function (G) {
  const N = G.Nobre3D = {};
  let THREE = null, R3 = null;
  // the qualities: nobre — 0 the inside as before (the shell and its boxes), 1 the noble things with small pictures and the still
  // environment, 2 their pictures at half and the room's own reflection, 3 whole
  if (G.Realm && G.Realm.qualAdd) G.Realm.qualAdd('nobre', { baixa: 0, media: 1, alta: 2, ultra: 3 });
  N.POVOS = ['romano', 'grego', 'egipcio', 'asteca', 'nordico', 'classico'];
  N.on = () => !!(THREE && (R3.Q().nobre | 0) > 0);
  N.nivel = () => (R3 ? R3.Q().nobre | 0 : 0);

  // ------------------------------ the packs ------------------------------
  // (povo → { v, tex, modelos, trims, tiles, murais, mais: [more files of it] }; its files by a script tag, one at a time, as the Movel3D's —
  // the game opens from the disk: never a fetch)
  const packs = new Map(), files = new Map(), queue = []; let GEN = 0, busy = null;
  N.gen = () => GEN;
  const KEYS = ['tex', 'modelos', 'trims', 'tiles', 'murais'];
  N.receive = function (povo, d) {
    let P = packs.get(povo); if (!P) packs.set(povo, P = { v: d.v, tex: {}, modelos: {}, trims: {}, tiles: {}, murais: {}, mais: [] });
    for (const k of KEYS) if (d[k]) Object.assign(P[k], d[k]);
    for (const f of d.mais || []) if (!P.mais.includes(f)) { P.mais.push(f); ask(povo, f); }
    GEN++;
  };
  const now = () => (typeof performance !== 'undefined' && performance.now ? performance.now() : 0);
  N.RETRY = 30000;
  function ask(povo, f) { const t = files.get(f); if (t !== undefined && (t.ok || t.busy || now() - t.t < N.RETRY)) return; files.set(f, { povo, busy: 1, ok: 0, t: now() }); queue.push(f); pump(); }
  function pump() {
    while (!busy && queue.length) { const f = queue.shift(); busy = f;
      const script = (G.Movel3D && G.Movel3D.script) || ((x, done) => done(false));
      script('js/' + f, ran => { busy = null; const q = files.get(f); q.busy = 0; q.ok = ran ? 1 : 0; q.t = now(); if (!ran) { G.modErr = G.modErr || {}; G.modErr.Nobre = (G.modErr.Nobre || 0) + 1; console.error('[Nobre]', f, 'não abriu'); } GEN++; pump(); }); }
  }
  // (is there a pack made for this people? the list says which — a people without one is drawn as before, nothing asked for)
  N.FEITOS = []; // (each people whose pack exists: the recipe's own file adds it — G.Nobre3D.FEITOS.push('grego'))
  N.want = function (povo) { if (!N.FEITOS.includes(povo)) return false; ask(povo, 'nobre-' + povo + '.js'); return N.ready(povo); };
  // (every file of the people in, and its pictures decoded: until then the inside is drawn as before)
  N.ready = function (povo) { const P = packs.get(povo); if (!P) return false; for (const [, q] of files) if (q.povo === povo && !q.ok) return false; let all = true; for (const s in P.tex) if (!texOf(povo, s)) all = false; return all; };
  N.pack = povo => packs.get(povo) || null;

  // ------------------------------ the pictures ------------------------------
  // (a set: a — its colour, sRGB —, n — its relief, OpenGL's way —, o — AO, roughness, metal in R, G, B, the metal 0 or 255. A metal of a warm
  // colour is the precious one: gold where the people has gold, bronze where only bronze, ochre paint where neither, N.materia; iron stays)
  const TEX = new Map(); const dec = new Map();
  const maxSide = () => [0, 512, 1024, 4096][N.nivel()] || 512;
  function texOf(povo, set) {
    const key = povo + ':' + set + ':' + N.nivel(); const t = TEX.get(key); if (t) return t.ok ? t : null; if (!THREE) return null;
    const P = packs.get(povo), D = P && P.tex[set]; if (!D) return null;
    const o = { ok: false, a: null, n: null, o: null, left: 0, w: D.w, h: D.h }; TEX.set(key, o);
    for (const k of ['a', 'n', 'o']) { if (!D[k]) continue; o.left++;
      const im = new Image(); im.onload = () => { const M = maxSide(), f = Math.min(1, M / Math.max(im.width, im.height)); let src = im;
        if (f < 1) { const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(im.width * f)); c.height = Math.max(1, Math.round(im.height * f)); const x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(im, 0, 0, c.width, c.height); src = c; }
        const T = new THREE.Texture(src); T.wrapS = T.wrapT = THREE.RepeatWrapping; T.anisotropy = R3.Q().aniso || 1; T.generateMipmaps = true; T.minFilter = THREE.LinearMipmapLinearFilter; if (k === 'a') T.colorSpace = THREE.SRGBColorSpace; T.needsUpdate = true;
        o[k] = T; if (--o.left === 0) { o.ok = true; GEN++; } };
      im.onerror = () => { G.modErr = G.modErr || {}; G.modErr.Nobre = (G.modErr.Nobre || 0) + 1; console.error('[Nobre]', povo, set, k, 'não decodifica'); }; im.src = D[k]; }
    if (!o.left) o.ok = true;
    return o.ok ? o : null;
  }
  N.tex = texOf;
  const at = (povo, kind, nome) => { const P = packs.get(povo); const d = P && P[kind][nome]; return d || null; };
  N.trim = (povo, nome) => at(povo, 'trims', nome); // { set, v: [v0, v1], h: metres, len: metres of a repeat }
  N.tile = (povo, nome) => at(povo, 'tiles', nome); // { set, m: [w, h] metres of a repeat }
  N.mural = (povo, nome) => at(povo, 'murais', nome); // { set, uv: [u0, v0, u1, v1], m: [w, h] }
  N.modelo = (povo, nome) => at(povo, 'modelos', nome); // { set, lod: [...], box, anc }

  // ------------------------------ the shapes ------------------------------
  // (a level of a model: p — Int16 over its box —, n — octahedral bytes —, t — Uint16 over [0, 1], or over ub —, i — Uint16, or Uint32 with
  // i32 —, base64; shared: never dispose)
  const GEOS = new Map();
  function arr(b64, Kind) { const s = atob(b64); const u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return new Kind(u.buffer, 0, u.byteLength / Kind.BYTES_PER_ELEMENT); }
  N.geo = function (povo, nome, lod) {
    const M = N.modelo(povo, nome); if (!M || !THREE) return null; const k = Math.min(lod | 0, M.lod.length - 1); const key = povo + '/' + nome + '@' + k; let g = GEOS.get(key); if (g) return g;
    const d = M.lod[k], b = d.box || M.box; const q = arr(d.p, Uint16Array), P = new Float32Array(q.length); for (let i = 0; i < q.length; i++) { const a = i % 3; P[i] = b[a] + q[i] * (b[a + 3] - b[a]) / 65535; }
    const o = arr(d.n, Int8Array), Q = new Float32Array(o.length / 2 * 3); for (let i = 0, j = 0; i < o.length; i += 2, j += 3) { let x = o[i] / 127, y = o[i + 1] / 127; const z = 1 - Math.abs(x) - Math.abs(y); if (z < 0) { const ax = Math.abs(x), ay = Math.abs(y); x = (1 - ay) * (x >= 0 ? 1 : -1); y = (1 - ax) * (y >= 0 ? 1 : -1); } const l = Math.hypot(x, y, z) || 1; Q[j] = x / l; Q[j + 1] = y / l; Q[j + 2] = z / l; }
    const t = arr(d.t, Uint16Array), ub = d.ub || [0, 0, 1, 1], U = new Float32Array(t.length); for (let i = 0; i < t.length; i++) { const a = i % 2; U[i] = ub[a] + t[i] * (ub[a + 2] - ub[a]) / 65535; }
    g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(Q, 3)); g.setAttribute('uv', new THREE.BufferAttribute(U, 2));
    g.setIndex(new THREE.BufferAttribute(arr(d.i, d.i32 ? Uint32Array : Uint16Array), 1)); g.computeBoundingBox(); g.computeBoundingSphere(); GEOS.set(key, g); return g;
  };

  // ------------------------------ what the people has ------------------------------
  // (pure: the materials of what is drawn — D-440 — by what the people has had: G.Origem.matOK / had)
  N.materia = function (b) {
    const f = b && b.set ? G.Fac && G.Fac.ofSet && G.Fac.ofSet(b.set) : null; const fid = f ? f.id : null; const O = G.Origem; const has = m => !!(O && fid !== null && O.matOK && O.matOK(fid, m));
    const ouro = has('ouro'), bronze = has('bronze'); return { ouro, bronze, ferro: has('ferro'), la: has('la'), couro: has('couro'), precioso: ouro ? 'ouro' : bronze ? 'bronze' : 'tinta', sig: (ouro ? 1 : 0) + (bronze ? 2 : 0) };
  };

  // ------------------------------ the material ------------------------------
  // (one a set of pictures and a way of being cut: o = { corte: 'olho' | 'trama' | '', precioso: 'ouro' | 'bronze' | 'tinta', dupla })
  const MATS = new Map(); let ENV = null;
  function envOf() { // (the still environment: a dim hall, its bright windows, its pale floor, two fires — until the room's own reflection)
    if (ENV) return ENV; const es = new THREE.Scene(); const box = (w, h, d, x, y, z, c, k) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide, toneMapped: false, fog: false })); m.position.set(x, y, z); es.add(m); };
    box(14, 9, 10, 0, 4.5, 0, 0x6a5a48, 0.22); box(14, 0.1, 10, 0, 0.05, 0, 0xb8aa94, 0.35);
    for (let k = -2; k <= 2; k++) { box(1.1, 3.8, 0.1, k * 2.8, 6, -4.9, 0xdfeaff, 7); box(1.1, 3.8, 0.1, k * 2.8, 6, 4.9, 0xfff0d8, 5); } for (const s of [-1, 1]) box(0.5, 0.6, 0.5, s * 5, 1.8, 2.5, 0xff9a40, 16);
    const pg = new THREE.PMREMGenerator(R3.renderer()); ENV = pg.fromScene(es, 0.02, 0.1, 40).texture; pg.dispose(); return ENV;
  }
  N.mat = function (povo, set, o) {
    o = o || {}; const T = texOf(povo, set); if (!T) return null; const key = [povo, set, N.nivel(), o.corte || '', o.precioso || '', o.dupla ? 2 : 1].join('|'); let m = MATS.get(key); if (m) return m;
    m = new THREE.MeshStandardMaterial({ map: T.a, normalMap: T.n, aoMap: T.o, roughnessMap: T.o, metalnessMap: T.o, roughness: 1, metalness: 1, envMap: envOf(), envMapIntensity: 0.8, side: o.dupla ? THREE.DoubleSide : THREE.FrontSide });
    m.name = 'nobre:' + key; MATS.set(key, m); return m;
  };
  N.init = function (three, realm) { THREE = three; R3 = realm; };
  // (the quality changed: the pictures of the other sizes and their materials given back, everything drawn again)
  N.quality = function () { for (const m of MATS.values()) m.dispose(); MATS.clear(); for (const t of TEX.values()) for (const k of ['a', 'n', 'o']) if (t[k]) t[k].dispose(); TEX.clear(); dec.clear(); GEN++; };
})(window.G);
