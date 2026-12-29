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
//     it —, N.want(povo) asks for a people's (true once all of it can
//     be drawn), N.ready, N.gen; who holds a noble material without an
//     open hall — the façade — says so every few seconds, N.uso(povo);
//   · the shapes: N.modelo, N.geo(povo, nome, lod);
//   · the material of a set of pictures: N.mat(povo, set, o); N.malha
//     gives a mesh the shadows and the layer of the insides;
//   · where a strip, a tile, a mural lies in its set: N.trim,
//     N.tile, N.mural;
//   · what the people has to make them of: N.materia(b);
//   · the reflection: N.sonda(o, caixa) each frame a noble hall is
//     open — the Alta and the Ultra photograph the hall round the eye,
//     a face of a cube a frame, and its noble things reflect it (D-1191).
//   · who leaves the 3D says so: N.sai (the R3.stop) — a minute
//     later the card has its memory back, N.clear, the packs kept.
//  Each frame: N.frame, from the G.Luz3D.frame (the light of the
//  insides open, before the picture is drawn).
//  Only seen: nothing here touches the world nor draws on any
//  chance.
// ============================================================
(function (G) {
  const N = G.Nobre3D = {};
  let THREE = null, R3 = null;
  // the qualities: nobre — 0 the inside as before (the shell and its boxes), 1 the noble things with small pictures and the still
  // reflection, 2 their pictures at half and the hall's own reflection, 3 whole
  if (G.Realm && G.Realm.qualAdd) G.Realm.qualAdd('nobre', { baixa: 0, media: 1, alta: 2, ultra: 3 });
  N.POVOS = ['romano', 'grego', 'egipcio', 'asteca', 'nordico', 'classico'];
  N.on = () => !!(THREE && (R3.Q().nobre | 0) > 0);
  N.nivel = () => (R3 ? R3.Q().nobre | 0 : 0);
  const now = () => (typeof performance !== 'undefined' && performance.now ? performance.now() : 0);
  // (the clock of what is drawn: a frame counts half a second at most — a page hidden for a minute with a hall open is not a minute with no hall,
  // L-2502; the 3D left whole counts by the browser's, N.sai)
  let VIDA = 0, vidaT = -1; const andou = t => { if (vidaT >= 0) VIDA += Math.max(0, Math.min(500, t - vidaT)); vidaT = t; };
  const falha = (...a) => { G.modErr = G.modErr || {}; G.modErr.Nobre = (G.modErr.Nobre || 0) + 1; console.error('[Nobre]', ...a); };

  // ------------------------------ the packs ------------------------------
  // (povo → { v, tex, modelos, trims, tiles, murais, mais: [more files of it] }; its files by a script tag, one at a time, as the Movel3D's —
  // the game opens from the disk: never a fetch.
  // A people's things come in groups (D-1206): the first, with no name — the halls, the fronts, the temples —, that every dressed building asks for,
  // and others that only some rooms draw — 'corte', the lived palace's: the banquet, the treasury, the study —, in the files js/nobre-<povo>-<g>.js,
  // each saying its g: asked for while one of those rooms is open, N.want(povo, g), and given back apart. By their names they are one people's all
  // the same: a recipe finds a group's shape as any other.
  // Some groups come ALONE (SO, D-1540): the house's, the tavern's. A poor street has no palace: its lararium, its carved posts weigh a megabyte, and the first group,
  // of the halls, fourteen. A group that comes alone has in it all it is drawn with (pacote.py refuses one that borrows a picture), brings nothing of the halls when it is
  // asked for, does not go when they are given back, and their being here says nothing of it)
  N.SO = new Set(['casa', 'taverna']);
  const packs = new Map(), files = new Map(), queue = []; let GEN = 0, busy = null; const gens = new Map(); const tag = (povo, g) => (g ? povo + '/' + g : povo);
  // (what a drawing made of the noble things depends on: with no people, a number that changes when any people's pack becomes ready, is
  // read again or the quality changes; with one, that people's own — with a group, that group's, and the first group's is not moved by it)
  N.gen = (povo, g) => (povo ? (gens.get(tag(povo, g)) || 0) + QGEN * 1000 : GEN);
  let QGEN = 0; const bump = c => { GEN++; if (c) gens.set(c, (gens.get(c) || 0) + 1); };
  const KEYS = ['tex', 'modelos', 'trims', 'tiles', 'murais'];
  N.receive = function (povo, d) {
    const g = d.g || ''; let P = packs.get(povo); if (!P) packs.set(povo, P = { v: d.v, tex: {}, modelos: {}, trims: {}, tiles: {}, murais: {}, mais: [], grupos: {}, de: {}, dm: {}, veio: new Set() }); // (grupos: each group's more files; de, dm: the group of a set, of a shape, that is not the first's; veio: the groups that came)
    P.veio.add(g); if (g && !!d.so !== N.SO.has(g)) falha(tag(povo, g), d.so ? 'diz que vem sozinho, e o jogo o pede com o dos salões' : 'devia dizer que vem sozinho (so)', '— pacote.py SO, N.SO'); // (the two lists are one: D-1540)
    if (g) { P.grupos[g] = P.grupos[g] || []; for (const s in d.tex || {}) P.de[s] = g; for (const m in d.modelos || {}) P.dm[m] = g; } const mais = g ? P.grupos[g] : P.mais;
    // (a set or a shape that comes again — the studio reads a pack made anew — takes the old one's place, on the card too)
    let again = false; for (const s in d.tex || {}) if (P.tex[s]) { again = true; larga(povo, s); } for (const m in d.modelos || {}) if (P.modelos[m]) { again = true; largaGeo(povo, m); }
    for (const k of KEYS) if (d[k]) Object.assign(P[k], d[k]);
    for (const f of d.mais || []) if (!mais.includes(f)) { mais.push(f); ask(povo, f, g); }
    PRONTO.delete(tag(povo, g)); if (again) bump(tag(povo, g));
  };
  N.RETRY = 30000;
  function ask(povo, f, g) { const t = files.get(f); if (t !== undefined && (t.ok || t.busy || now() - t.t < N.RETRY)) return; files.set(f, { povo, g: g || '', busy: 1, ok: 0, t: now(), dito: t && t.dito }); if (g && N.SO.has(g)) queue.unshift(f); else queue.push(f); pump(); } // (a house's own one goes before the halls': L-2959e)
  function pump() {
    while (!busy && queue.length) { const f = queue.shift(); busy = f;
      const script = (G.Movel3D && G.Movel3D.script) || ((x, done) => done(false));
      script('js/' + f, ran => { busy = null; const q = files.get(f); q.busy = 0; q.ok = ran && packs.has(q.povo) ? 1 : 0; q.t = now(); if (!q.ok && !q.dito) { q.dito = 1; falha(f, ran ? 'não trouxe o pacote' : 'não abriu', '— o salão fica como antes'); } pump(); }); }
  }
  // (is there a pack made for this people? the list says which — a people without one is drawn as before, nothing asked for)
  N.FEITOS = []; // (each people whose pack exists, and each group of one — 'grego', 'grego/corte' —: the recipe's own file adds them, Sa.estilo)
  N.want = function (povo, g) { // (each of its files that did not come is asked for again: L-2503. A group is drawn with the first one's things too, which come before it — one that comes alone, with its own)
    const c = tag(povo, g); if (!N.FEITOS.includes(c)) return false; const base = !g || N.SO.has(g) || N.want(povo); uso.set(c, VIDA); ask(povo, 'nobre-' + povo + (g ? '-' + g : '') + '.js', g);
    const P = packs.get(povo); for (const f of (P && (g ? P.grupos[g] : P.mais)) || []) ask(povo, f, g); return N.ready(povo, g) && base; };
  // (the goods a house of power shows — coin, cloth, writings —: one pack for every people, 'bens', each money in a group of its own (D-1107); asked for by who
  // lays them, js/dentro3d.js, by this door alone, only where the noble material is drawn. True when what is asked can be drawn)
  N.bens = g => !!(N.on() && N.want('bens', g || undefined));
  // (how a people's art stands, for who waits for it behind a title: 'sem' — none made, or none drawn at this quality: nothing to wait for —,
  // 'pronta', 'vindo' — on its way —, 'falhou' — a file of it did not come. Asking asks for it, as N.want. With g, a group's)
  N.estado = function (povo, g) { if (!N.on() || !N.FEITOS.includes(tag(povo, g))) return 'sem'; if (N.want(povo, g)) return 'pronta'; for (const [, q] of files) if (q.povo === povo && q.g === (g || '') && !q.ok && q.dito) return 'falhou'; return 'vindo'; };
  // (a hand that asks anew — a second touch on a throne whose hall did not come, js/passeio.js Pa.chama —: what failed is forgotten, and the next question is a first
  // one. The net back, the throne stayed shut half a minute and more: nothing was asked for within N.RETRY, and what was on its way still counted as failed — L-2319r)
  N.torna = function (povo) { for (const [f, q] of files) if (q.povo === povo && !q.ok) { if (q.busy) q.dito = 0; else files.delete(f); } };
  // (every file of the people in, its pictures on the card at the size of the quality, the material's shader made: nothing left that would
  // stop a frame. Until then the inside is drawn as before)
  const PRONTO = new Map(); // (povo, or povo/group → the quality it is ready at)
  N.ready = function (povo, g) {
    g = g || ''; const c = tag(povo, g), P = packs.get(povo); if (!P || !N.on() || !P.veio.has(g)) return false; if (PRONTO.get(c) === N.nivel()) return true;
    for (const [, q] of files) if (q.povo === povo && q.g === g && !q.ok) return false;
    let all = true, one = null; for (const s in P.tex) { if ((P.de[s] || '') !== g) continue; if (!texOf(povo, s)) all = false; else one = s; }
    if (!all || (one && !aquece(povo, one))) return false;
    PRONTO.set(c, N.nivel()); bump(c); return true;
  };
  N.pack = povo => packs.get(povo) || null;
  // (who draws with a people's things says it is using them: given back when no one has for a minute — N.SOLTA)
  const uso = new Map(); N.SOLTA = 60000; N.uso = (povo, g) => { uso.set(tag(povo, g), VIDA); }; N.vida = () => VIDA; // (its clock, for who must ask again before that minute, the world stopped or not: G.Dentro3D.step)

  // ------------------------------ the pictures ------------------------------
  // (a set: a — its colour, sRGB —, n — its relief, OpenGL's way —, o — AO, roughness, metal in R, G, B, the metal 0 or 255 — or the
  // metal in o's alpha, 128 none, 255 metal: D-1214. A metal of a warm
  // colour is the precious one: gold where the people has gold, bronze where only bronze, ochre paint where neither, N.materia; iron stays.
  // On the card they are two, not three: the colour with the metal in its fourth channel, the relief's two with the AO and the roughness —
  // a third of the memory less, two of the sixteen pictures a shader may read less (D-1192). Decoded and scaled off the main thread where the
  // browser can; one step of the card's work a frame: an upload, or the joining of a set's three)
  const TEX = new Map(); let abertos = 0;
  N.BEIRA = 16; // (how far an edge of the gold is followed each way, in points: BEIRA)
  N.LADO = [0, 512, 1024, 2048]; // (the longest side by the quality; a set of the first rank — heroi: the throne, the floor's emblem — one step more)
  N.lado = (D, nivel) => { const cap = N.LADO[nivel === undefined ? N.nivel() : nivel] || 512; return Math.min(Math.max(D.w, D.h), D.heroi ? cap * 2 : cap); };
  const chave = (povo, set) => povo + ':' + set + ':' + N.nivel();
  function texOf(povo, set) {
    if (!THREE) return null; const key = chave(povo, set); const t = TEX.get(key); if (t) return t.st === 'pronto' ? t : null;
    const P = packs.get(povo), D = P && P.tex[set]; if (!D) return null;
    const L = N.lado(D), f = L / Math.max(D.w, D.h); TEX.set(key, { povo, set, nivel: N.nivel(), D, st: 'fila', w: Math.max(1, Math.round(D.w * f)), h: Math.max(1, Math.round(D.h * f)), src: {}, a: null, n: null }); return null;
  }
  N.tex = texOf; // ({ a: colour and metal, n: relief, AO and roughness, w, h }, or null until it is on the card)
  // (the letters of the pictures turned into bytes a slice a frame, never a whole set in one: four million of them stopped a frame, L-2504)
  N.LETRAS = 1 << 19; const ABRE = []; const crus = b => { if (Uint8Array.fromBase64) return Uint8Array.fromBase64(b); const s = atob(b); const u = new Uint8Array(s.length); for (let k = 0; k < s.length; k++) u[k] = s.charCodeAt(k); return u; };
  function bytes(uri, done, fail, antes) { const j = { uri, i: uri.indexOf(',') + 1, parts: [], done, fail, antes }; let k = ABRE.length; if (antes) while (k > 0 && !ABRE[k - 1].antes) k--; ABRE.splice(k, 0, j); }
  // (what goes to the card next: the one picture of a group that comes alone — a house's own piece, D-1540 — before the halls' that are on their way. The first door of
  // a people, opened while the forty pictures of a palace went by, showed the plain furniture in its place for as long as they took — L-2959e)
  const sozinho = t => { const P = packs.get(t.povo); return !!P && N.SO.has(P.de[t.set] || ''); };
  const vez = st => { let o = null; for (const t of TEX.values()) if (t.st === st) { if (sozinho(t)) return t; if (!o) o = t; } return o; };
  function passoAbre() { let resta = N.LETRAS; while (resta > 3 && ABRE.length) { const j = ABRE[0], n = Math.min(resta, j.uri.length - j.i) & ~3 || j.uri.length - j.i; let bom = true;
    try { if (n > 0) j.parts.push(crus(j.uri.substr(j.i, n))); } catch (e) { bom = false; } j.i += n; resta -= Math.max(n, 4); if (!bom) { ABRE.shift(); j.fail(); } else if (j.i >= j.uri.length) { ABRE.shift(); j.done(new Blob(j.parts, { type: j.uri.slice(5, j.uri.indexOf(';')) })); } } }
  // (a picture decoded, turned the way the card wants it — its foot first — and scaled: done(ImageBitmap | canvas))
  function decode(uri, w, h, done, fail, antes) {
    const velho = () => { const im = new Image(); im.onload = () => { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.translate(0, h); x.scale(1, -1); x.drawImage(im, 0, 0, w, h); done(c); }; im.onerror = fail; im.src = uri; };
    if (typeof createImageBitmap !== 'function' || N.semBitmap) return velho();
    bytes(uri, blob => { createImageBitmap(blob, { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none', resizeWidth: w, resizeHeight: h, resizeQuality: 'high' }).then(done, () => { N.semBitmap = true; velho(); }); }, fail, antes); // (a browser without these options: the way every one has)
  }
  const solta = im => { if (im && im.close) im.close(); };
  function passoTex() { // (one step a frame)
    for (let t; abertos < 2 && (t = vez('fila'));) { t.st = 'abre'; abertos++; let left = 0; const antes = sozinho(t);
      const fim = () => { if (--left > 0) return; abertos--; if (t.st === 'abre') t.st = 'sobe'; else for (const k in t.src) solta(t.src[k]); };
      for (const k of ['a', 'n', 'o']) if (t.D[k]) left++; if (!left) { left = 1; fim(); continue; }
      for (const k of ['a', 'n', 'o']) if (t.D[k]) decode(t.D[k], t.w, t.h, im => { t.src[k] = im; fim(); }, () => { if (t.st !== 'fora') { t.st = 'erro'; falha(t.povo, t.set, k, 'não decodifica'); } fim(); }, antes); }
    passoAbre();
    const ren = R3.renderer(); if (!ren) return;
    for (let t = vez('sobe'); t;) { t.tx = t.tx || {};
      for (const k of ['a', 'n', 'o']) { if (!t.src[k] || t.tx[k]) continue;
        const T = new THREE.Texture(t.src[k]); T.flipY = false; T.generateMipmaps = false; T.minFilter = T.magFilter = THREE.LinearFilter; T.premultiplyAlpha = false; if (k === 'a') T.colorSpace = THREE.SRGBColorSpace; T.needsUpdate = true;
        ren.initTexture(T); solta(t.src[k]); T.image = { width: t.w, height: t.h }; T.source.data = T.image; t.tx[k] = T; return; }
      junta(ren, t); return; }
  }
  // the joining: the set's three pictures drawn into its two, with their smaller sizes made by the card
  let QUAD = null;
  const TRI = () => { if (QUAD) return QUAD; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); const m = new THREE.Mesh(g); m.frustumCulled = false; const s = new THREE.Scene(); s.add(m); s.matrixWorldAutoUpdate = false; return (QUAD = { s, m, cam: new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1) }); };
  const passe = (frag, uniforms) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, uniforms, vertexShader: 'in vec3 position; void main() { gl_Position = vec4(position.xy, 0.0, 1.0); }', fragmentShader: 'precision highp float; precision highp int; precision highp samplerCube;\nout vec4 cor;\n' + frag, depthTest: false, depthWrite: false, blending: THREE.NoBlending, toneMapped: false });
  // (a pass over a picture of our own, everything of the renderer left as it was)
  function pinta(ren, mat, rt, face) {
    const q = TRI(); q.m.material = mat; const o = ren.getRenderTarget(), ac = ren.autoClear; ren.autoClear = false;
    try { quieto(ren, () => { ren.setRenderTarget(rt, face || 0); ren.render(q.s, q.cam); }); } finally { ren.setRenderTarget(o); ren.autoClear = ac; }
  }
  // (a picture is kept in squares of eight and of sixteen points, and in a flat or a polish each square is a hair off its neighbour: a stone like
  // a mirror showed them, the glint of a lamp cut in little stairs — L-2638. Where a set is polished, once, as it goes to the card: every point
  // takes the mean of those round it that are nearly as it is — an edge of the carving is not —, a slope under a degree on what is no metal is
  // flat, and what is left goes to its eight bits with a grain, not in terraces. uTem.w: the squares' side here)
  const LISA = `
	if (uTem.z > 0.5 && o.g < 0.34) {
		ivec2 z = textureSize(tO, 0); vec3 s = vec3(0.0); float cn = 0.0, cr = 0.0;
		for (int k = 0; k < 16; k++) {
			float a = float(k) * 2.39996, l = sqrt((float(k) + 0.5) / 16.0) * uTem.w; ivec2 q = p + ivec2(round(vec2(cos(a), sin(a)) * l)); q = (q % z + z) % z;
			vec2 m = uTem.y > 0.5 ? texelFetch(tN, q, 0).xy * 2.0 - 1.0 : vec2(0.0); float r = texelFetch(tO, q, 0).g, dn = distance(m, n.xy) / 0.04, dr = (r - o.g) / 0.04; float wn = exp(-dn * dn), wr = exp(-dr * dr);
			s.xy += m * wn; cn += wn; s.z += r * wr; cr += wr; }
		if (cn > 0.001) n.xy = s.xy / cn; if (cr > 0.001) o.g = s.z / cr + dado(gl_FragCoord.xy) / 255.0;
		if (o.b < 0.5) n.xy *= smoothstep(0.014, 0.05, length(n.xy)); if (dot(n.xy, n.xy) > 1e-7) n.xy += vec2(dado(gl_FragCoord.xy + 7.0), dado(gl_FragCoord.yx + 31.0)) / 127.5;
	}
`;
  // (a pass asked of the card can be lost on its way there: the last sets of a people came out black for good — the wool and the furs of the north
  // —, on a card short of memory, and no word of it: L-2534. So the card is told to do it at once, the two pictures are read back at their middle,
  // nobody stopping for it, and what they were made of is kept until something is seen in both: a relief is never nought, nor — NADA — the metal
  // beside a colour. A card that will not be read is believed)
  N.VEZES = 4; const NADA = '0.004';
  // (a point is gold or paint, never half (T-2412): so an edge of the gold is a stair, and from a step away it was seen as one — L-2638b. As the set
  // goes to the card, once: a point on such an edge follows it both ways to the ends of its step, sees where the line goes there, and gives its
  // other side the share the true line leaves it — of the colour, of the relief, of the polish and of the metal alike. perda: that share. A set the
  // browser made smaller is soft already, and an edge that runs straight along the points stays as it is)
  const BEIRA = `
float ouro(ivec2 p) { ivec2 z = textureSize(tO, 0); vec4 q = texelFetch(tO, (p % z + z) % z, 0); return min(q.b, clamp(q.a * 2.008 - 1.008, 0.0, 1.0)); }
float perda(ivec2 p) {
	if (uTem.z < 0.5 || uTem.w < 16.9) return 0.0;
	bool v = ouro(p) > 0.5; float L = 0.0; int so = 0;
	for (int i = 0; i < 4; i++) {
		ivec2 D = i == 0 ? ivec2(1, 0) : i == 1 ? ivec2(-1, 0) : i == 2 ? ivec2(0, 1) : ivec2(0, -1), T = D.yx;
		if ((ouro(p + D) > 0.5) == v) continue;
		so++; vec2 k = vec2(${N.BEIRA + 1}.0), e = vec2(0.0);
		for (int l = 0; l < 2; l++) for (int j = 1; j <= ${N.BEIRA}; j++) {
			ivec2 q = p + (l == 0 ? -T : T) * j; bool a = (ouro(q) > 0.5) == v, b = (ouro(q + D) > 0.5) == v;
			if (a && !b) continue;
			k[l] = float(j); e[l] = !a && !b ? 1.0 : a && b ? -1.0 : 0.0; break; }
		float n = k.x + k.y - 1.0, t = (k.x - 0.5) / n;
		if (e.x * e.y < 0.0) L += max(0.0, 0.5 * e.x * (1.0 - 2.0 * t));
		else if (e.x * e.y > 0.0) { // (a boss: rounded, its size kept — a bar of three points or less is a bar)
			bool lado = e.x > 0.0, fina = false; ivec2 o = lado ? p : p + D, V = lado ? -D : D; for (int j = 1; j < 4; j++) if ((ouro(o + V * j) > 0.5) != (lado ? v : !v)) fina = true;
			if (!fina) L += max(0.0, e.x * (0.5 * abs(1.0 - 2.0 * t) - 0.18)); }
		else L += max(0.0, 0.5 * e.x * max(0.0, 1.0 - 2.0 * t) + 0.5 * e.y * max(0.0, 2.0 * t - 1.0));
	}
	return so == 4 ? 0.5 : min(L, 1.0); // (a point alone is dust: half of what is round it)
}
vec4 outro(sampler2D tX, ivec2 p) {
	bool v = ouro(p) > 0.5; ivec2 z = textureSize(tX, 0); vec4 s = vec4(0.0); float c = 0.0;
	for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { ivec2 q = p + ivec2(x, y); if ((ouro(q) > 0.5) == v) continue; float w = x == 0 || y == 0 ? 1.0 : 0.5; s += w * texelFetch(tX, (q % z + z) % z, 0); c += w; }
	return c > 0.0 ? s / c : texelFetch(tX, p, 0);
}
`;
  // (and the colour's own squares: in a flat ground each square of the picture is a hair off its neighbour, and a blue lit by a lamp showed them from two
  // steps. Every point takes the mean of eight round it that are nearly as it is — five numbers in two hundred and fifty-five: a vein of the marble, a thread
  // of the cloth is not —, and what is left goes to its eight bits with a grain. L-2638b)
  const MACIA = `
float dado(vec2 q) { return fract(52.9829189 * fract(dot(q, vec2(0.06711056, 0.00583715)))) - 0.5; }
vec3 macia(ivec2 p, vec3 c) {
	ivec2 z = textureSize(tA, 0); vec3 r = sqrt(c), s = r; float w = 1.0, g = dado(gl_FragCoord.xy + 3.0) * 6.2832;
	for (int k = 0; k < 8; k++) {
		float a = float(k) * 2.39996 + g, l = sqrt((float(k) + 0.5) / 8.0) * uTem.w * 0.76; ivec2 q = p + ivec2(round(vec2(cos(a), sin(a)) * l));
		vec3 o = sqrt(texelFetch(tA, (q % z + z) % z, 0).rgb) - r; float m = exp(-dot(o, o) * 2600.0); s += (r + o) * m; w += m; }
	s = max(s / w + (dado(gl_FragCoord.xy) + dado(gl_FragCoord.yx + 31.0)) / 255.0, 0.0); return s * s;
}
`;
  function confere(ren, t, done) {
    const gl = ren.getContext ? ren.getContext() : null; if (gl) gl.flush(); if (!gl || !ren.readRenderTargetPixelsAsync) return done(true);
    const le = async rt => { const w = Math.min(16, rt.width), h = Math.min(16, rt.height), q = new Uint8Array(4 * w * h); const lida = ren.readRenderTargetPixelsAsync(rt, (rt.width - w) >> 1, (rt.height - h) >> 1, w, h, q); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); await lida; return q.some(x => x > 0); }; // (the buffer left as it was, or whoever reads a picture meanwhile writes into ours)
    Promise.all([le(t.ra), le(t.rn)]).then(v => done(v[0] && v[1]), () => done(true));
  }
  let JUNTA = null;
  function junta(ren, t) {
    if (!JUNTA) { const pars = 'uniform sampler2D tA; uniform sampler2D tN; uniform sampler2D tO; uniform vec4 uTem;\n' + BEIRA + MACIA; const u = { tA: { value: null }, tN: { value: null }, tO: { value: null }, uTem: { value: new THREE.Vector4() } };
      JUNTA = { u, a: passe(pars + 'void main() { ivec2 p = ivec2(gl_FragCoord.xy); vec3 c = uTem.x > 0.5 ? macia(p, texelFetch(tA, p, 0).rgb) : vec3(0.8); float m = uTem.z > 0.5 ? ouro(p) : 0.0, L = perda(p); if (L > 0.0) { if (uTem.x > 0.5) c = mix(c, outro(tA, p).rgb, L); m = mix(m, 1.0 - m, L); } cor = vec4(c, max(m, ' + NADA + ')); }', u),
        n: passe(pars + 'void main() { ivec2 p = ivec2(gl_FragCoord.xy); vec3 n = uTem.y > 0.5 ? normalize(texelFetch(tN, p, 0).xyz * 2.0 - 1.0) : vec3(0.0, 0.0, 1.0); vec3 o = uTem.z > 0.5 ? texelFetch(tO, p, 0).rgb : vec3(1.0, 0.7, 0.0);' + LISA + ' float L = perda(p); if (L > 0.0) { if (uTem.y > 0.5) n.xy = mix(n.xy, outro(tN, p).xy * 2.0 - 1.0, L); o.rg = mix(o.rg, outro(tO, p).rg, L); } cor = vec4(n.xy * 0.5 + 0.5, o.rg); }', u) }; }
    const X = t.tx; JUNTA.u.tA.value = X.a || null; JUNTA.u.tN.value = X.n || null; JUNTA.u.tO.value = X.o || null; JUNTA.u.uTem.value.set(X.a ? 1 : 0, X.n ? 1 : 0, X.o ? 1 : 0, 17 * t.w / t.D.w);
    const alvo = srgb => new THREE.WebGLRenderTarget(t.w, t.h, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: Math.max(4, R3.Q().aniso || 1), colorSpace: srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace });
    t.ra = t.ra || alvo(true); t.rn = t.rn || alvo(false); if (!t.metade) { pinta(ren, JUNTA.a, t.ra); t.metade = 1; return; } pinta(ren, JUNTA.n, t.rn); t.metade = 0; /* one of the two a frame */ t.vezes = (t.vezes | 0) + 1; t.st = 'confere';
    confere(ren, t, bom => { if (t.st !== 'confere') return; if (!bom && t.vezes < N.VEZES) { t.st = 'sobe'; return; } if (!bom) falha(t.povo, t.set, 'sai vazia da placa — o salão fica como antes'); // (given back meanwhile; joined again)
      for (const k in X) X[k].dispose(); t.tx = null; t.src = {}; t.a = t.ra.texture; t.n = t.rn.texture; t.st = bom ? 'pronto' : 'erro'; });
  }
  // (a picture painted here — the map of the realm on the council's table: mapa3d.js, D-1301 —, worn as a pack's set is. q: a, a canvas of its
  // colours; ouro, the colour in it that is gold leaf — the metal the people has wears it, as every gold of a pack: precioso —; relevo, how deep
  // its lines lie, dark is low; liso, its roughness. → { mat(o), larga() }, or null while there is no card)
  const PINTADOS = new Set(); let RISCO = null;
  N.pintado = function (q) {
    const ren = R3 && R3.renderer && R3.renderer(); if (!THREE || !ren || !q || !q.a) return null; const w = q.a.width, h = q.a.height;
    if (!RISCO) { const pars = 'uniform sampler2D tA; uniform vec3 uOu; uniform vec4 uK;\nfloat ouro(vec3 c) { return uK.w * (1.0 - smoothstep(0.045, 0.085, distance(sqrt(c), uOu))); }\nfloat alt(ivec2 p) { return dot(sqrt(texelFetch(tA, clamp(p, ivec2(0), textureSize(tA, 0) - 1), 0).rgb), vec3(0.3, 0.59, 0.11)); }\n'; const u = { tA: { value: null }, uOu: { value: new THREE.Vector3() }, uK: { value: new THREE.Vector4() } };
      RISCO = { u, a: passe(pars + 'void main() { ivec2 p = ivec2(gl_FragCoord.xy); vec3 c = texelFetch(tA, p, 0).rgb; cor = vec4(c, max(ouro(c), ' + NADA + ')); }', u), n: passe(pars + 'void main() { ivec2 p = ivec2(gl_FragCoord.xy); float l = alt(p - ivec2(1, 0)), r = alt(p + ivec2(1, 0)), b = alt(p - ivec2(0, 1)), t = alt(p + ivec2(0, 1)), m = alt(p); vec3 n = normalize(vec3((l - r) * uK.x, (b - t) * uK.x, 1.0)); float ao = clamp(1.0 - uK.x * 0.35 * max(0.0, (l + r + b + t) * 0.25 - m), 0.45, 1.0); cor = vec4(n.xy * 0.5 + 0.5, ao, mix(uK.y, 0.3, ouro(texelFetch(tA, p, 0).rgb))); }', u) }; }
    const X = new THREE.CanvasTexture(q.a); X.colorSpace = THREE.SRGBColorSpace; X.generateMipmaps = false; X.minFilter = X.magFilter = THREE.LinearFilter; const u = RISCO.u, c = new THREE.Color(q.ouro || '#000');
    const risca = () => { u.tA.value = X; u.uOu.value.set(Math.sqrt(c.r), Math.sqrt(c.g), Math.sqrt(c.b)); u.uK.value.set((q.relevo || 0) * w / 1024, q.liso === undefined ? 0.7 : q.liso, 0, q.ouro ? 1 : 0); pinta(ren, RISCO.a, t.ra); pinta(ren, RISCO.n, t.rn); u.tA.value = null;
      confere(ren, t, bom => { if (!bom && PINTADOS.has(t) && ++t.vezes < N.VEZES) return risca(); if (!bom && PINTADOS.has(t)) falha('a folha pintada sai vazia da placa'); X.dispose(); }); }; // (as a set's: L-2534)
    const alvo = srgb => new THREE.WebGLRenderTarget(w, h, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, anisotropy: Math.max(4, R3.Q().aniso || 1), colorSpace: srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace }); const t = { ra: alvo(true), rn: alvo(false), w, h, ms: [], vezes: 0 }; t.a = t.ra.texture; t.n = t.rn.texture; PINTADOS.add(t); risca();
    return { w, h, mat(o) { const m = faz(t, o || {}); m.name = 'nobre:pintado'; t.ms.push(m); return m; }, larga() { t.ra.dispose(); t.rn.dispose(); for (const m of t.ms) m.dispose(); PINTADOS.delete(t); } };
  };
  // (the bytes the pictures hold on the card, their smaller sizes counted — for the measures and the proof)
  N.pesa = () => { let s = 0; for (const t of TEX.values()) if (t.st === 'pronto') s += t.w * t.h * 8 * 4 / 3; for (const t of PINTADOS) s += t.w * t.h * 8 * 4 / 3; return Math.round(s); };
  function largaT(key, t) { if (t.st === 'abre' || t.st === 'confere') t.st = 'fora'; for (const k in t.src || {}) if (t.st !== 'fora') solta(t.src[k]); if (t.tx) for (const k in t.tx) t.tx[k].dispose(); if (t.ra) t.ra.dispose(); if (t.rn) t.rn.dispose(); TEX.delete(key); }
  function larga(povo, set) { for (const [k, t] of [...TEX]) if (t.povo === povo && (!set || t.set === set)) largaT(k, t); for (const [k, m] of [...MATS]) if (m.userData.povo === povo && (!set || m.userData.set === set)) { m.dispose(); MATS.delete(k); } }
  function largaGeo(povo, nome) { for (const [k, g] of [...GEOS]) if (k.startsWith(povo + '/' + (nome ? nome + '@' : ''))) { g.dispose(); GEOS.delete(k); } }
  // (a people nobody draws any more: its pictures, its materials and its shapes given back; the pack itself stays, to be opened again. With g, only a group's. A group
  // that comes alone has a minute of its own: the palace left behind and given back, the house of the same people one stands in keeps its things — D-1540 —; with tudo, all of it)
  N.devolve = function (povo, g, tudo) {
    const P = packs.get(povo); if (!g) { const fica = c => !tudo && N.SO.has(c); if (P && Object.keys(P.grupos).some(fica)) { for (const s in P.tex) if (!fica(P.de[s])) larga(povo, s); for (const m in P.modelos) if (!fica(P.dm[m])) largaGeo(povo, m); } else { larga(povo); largaGeo(povo); }
      for (const M of [PRONTO, uso]) for (const c of [...M.keys()]) if (c === povo || (c.startsWith(povo + '/') && !fica(c.slice(povo.length + 1)))) M.delete(c); return; }
    if (P) { for (const s in P.de) if (P.de[s] === g) larga(povo, s); for (const m in P.dm) if (P.dm[m] === g) largaGeo(povo, m); } PRONTO.delete(tag(povo, g)); uso.delete(tag(povo, g));
  };
  const at = (povo, kind, nome) => { const P = packs.get(povo); const d = P && P[kind][nome]; return d || null; };
  N.trim = (povo, nome) => at(povo, 'trims', nome); // { set, v: [v0, v1], h: metres, len: metres of a repeat }
  N.tile = (povo, nome) => at(povo, 'tiles', nome); // { set, m: [w, h] metres of a repeat }
  N.mural = (povo, nome) => at(povo, 'murais', nome); // { set, uv: [u0, v0, u1, v1], m: [w, h] }
  N.modelo = (povo, nome) => at(povo, 'modelos', nome); // { set, lod: [...], box, anc }
  // (the embers of a model that has a fire, said as the furniture's anchors are — G.Movel3D.anchorsOf —, in the piece's frame, grown as it was set (k); null, it has none: L-2959d)
  N.brasa = (povo, nome, k) => { const M = N.modelo(povo, nome), f = M && M.anc && M.anc.fogo; if (!f) return null; k = k || [1, 1, 1]; return [{ k: 'fogo', x: f[0] * k[0], y: f[1] * k[1], z: f[2] * k[2], w: f[3] * k[0], d: f[4] * k[2] }]; };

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

  // ------------------------------ where a thing stands on a piece ------------------------------
  // (a piece's boards as they are DRAWN. Its anchors — apoioN, nichoN — say where each one is and how wide; how high is asked of the near shape itself, once a model: a maker may have told
  // the middle of a hole for its floor, or the lip of a shelf that falls to the front, and what was laid by the word alone hung in the hole's middle, or lay buried in the board (T-2249).
  // → { anchor: { y: the board's height at its middle; cai: how much it falls towards the front, metres in one, 0 where it is level; w: its level width — less than the mouth at the
  // bottom of a round hole, of a well } }. A board nothing is drawn under — a mattress that is a model of its own — keeps its maker's word.
  // A whole row, filaN [x, y, z, width, depth], that no niche tells is read by its bays: vaos, [{ x: the middle of one, w, y, alto: how high is free over it }], between the posts and the plates that stand in it)
  const TABUAS = new WeakMap(), mediana = L => L.sort((a, z) => a - z)[L.length >> 1];
  N.tabuas = function (povo, nome) {
    const M = N.modelo(povo, nome); if (!M || !M.lod) return null; let R = TABUAS.get(M); if (R) return R; TABUAS.set(M, R = {}); const A = M.anc || {}, nichos = Object.keys(A).filter(k => /^nicho\d+$/.test(k)).map(k => A[k]), onde = Object.keys(A).filter(k => /^(apoio|nicho)\d+$/.test(k) || (/^fila\d+$/.test(k) && !nichos.some(n => Math.abs(n[1] - A[k][1]) < 0.04 && Math.abs(n[0] - A[k][0]) < A[k][3] / 2))); if (!onde.length) return R;
    const d = M.lod[0], b = d.box || M.box, q = arr(d.p, Uint16Array), I = arr(d.i, d.i32 ? Uint32Array : Uint16Array), P = new Float32Array(q.length); for (let i = 0; i < q.length; i++) { const e = i % 3; P[i] = b[e] + q[i] * (b[e + 3] - b[e]) / 65535; }
    // (the faces that look up, alone: each with its box and the turn of its corners)
    const V = []; for (let t = 0; t < I.length; t += 3) { const i = I[t] * 3, j = I[t + 1] * 3, l = I[t + 2] * 3, x = P[i], y = P[i + 1], z = P[i + 2], X = P[j], Y = P[j + 1], Z = P[j + 2], u = P[l], v = P[l + 1], w = P[l + 2], n = (Z - z) * (u - x) - (X - x) * (w - z);
      if (n > 1e-9 && n > 0.35 * Math.hypot((Y - y) * (w - z) - (Z - z) * (v - y), n, (X - x) * (v - y) - (Y - y) * (u - x))) V.push([x, y, z, X, Y, Z, u, v, w, Math.min(x, X, u), Math.max(x, X, u), Math.min(z, Z, w), Math.max(z, Z, w), Math.min(y, Y, v), Math.max(y, Y, v), -1 / n]); }
    // (the bays of a row, a centimetre at a time: what stands on the board within a hand's height parts them; the lowest thing over one, the edge that hangs before it too — not the columns before its ends —, is its height)
    const vaos = (a, y0) => { const n = Math.round(a[3] * 100), x0 = a[0] - a[3] / 2, z0 = a[2] - a[4] / 2 + 0.03, z1 = a[2] + a[4] / 2 - 0.03, cheio = new Uint8Array(n), teto = new Float32Array(n).fill(9), L = [];
      for (let t = 0; t < I.length; t += 3) { const i = I[t] * 3, j = I[t + 1] * 3, l = I[t + 2] * 3, z = Math.min(P[i + 2], P[j + 2], P[l + 2]); if (z > z1 + 0.07 || Math.max(P[i + 2], P[j + 2], P[l + 2]) < z0 || Math.max(P[i + 1], P[j + 1], P[l + 1]) < y0 + 0.02) continue;
        const e = Math.max(0, Math.floor((Math.min(P[i], P[j], P[l]) - x0) * 100)), f = Math.min(n - 1, Math.floor((Math.max(P[i], P[j], P[l]) - x0) * 100)), y = Math.min(P[i + 1], P[j + 1], P[l + 1]); for (let c = e; c <= f; c++) if (y >= y0 + 0.09) teto[c] = Math.min(teto[c], y); else if (z < z1) cheio[c] = 1; }
      for (let c = 0, d = 0; c <= n; c++) if (c === n || cheio[c]) { if (c - d >= 12) L.push({ x: x0 + (c + d) / 200, w: (c - d) / 100, teto: Math.min(...teto.subarray(d + 4, c - 4)) }); d = c + 1; } return L; };
    for (const k of onde) {
      const a = A[k], nicho = k[0] === 'n', w = a[3], n = nicho ? a[5] : a[4], lo = a[1] - (nicho ? a[4] * 0.9 : 0.1), hi = a[1] + (nicho ? a[4] * 0.6 : 0.05), T = V.filter(t => t[10] > a[0] - w / 2 && t[9] < a[0] + w / 2 && t[12] > a[2] - n / 2 && t[11] < a[2] + n / 2 && t[14] >= lo && t[13] <= hi);
      const queda = (x, z) => { let y = null; for (const t of T) { if (x < t[9] || x > t[10] || z < t[11] || z > t[12]) continue; const g = ((t[5] - t[8]) * (x - t[6]) + (t[6] - t[3]) * (z - t[8])) * t[15], h = ((t[8] - t[2]) * (x - t[6]) + (t[0] - t[6]) * (z - t[8])) * t[15]; if (g < -1e-4 || h < -1e-4 || g + h > 1.0001) continue; const v = g * t[1] + h * t[4] + (1 - g - h) * t[7]; if (v >= lo && v <= hi && (y === null || v > y)) y = v; } return y; };
      const coluna = (x, m) => { const L = []; for (let i = -m; i <= m; i++) { const z = i * n * 0.105, y = queda(a[0] + x, a[2] + z); if (y !== null) L.push([z, y]); } return L; };
      // (a row of heights from the back to the front, as a level or a falling line, and how many of them are on it)
      const linha = L => { const S = []; for (let i = 0; i < L.length; i++) for (let j = 0; j < i; j++) S.push((L[i][1] - L[j][1]) / (L[i][0] - L[j][0])); let s = mediana(S); if (Math.abs(s) < 0.06) s = 0; const y = mediana(L.map(v => v[1] - s * v[0])); return { y, s, n: L.filter(v => Math.abs(v[1] - s * v[0] - y) < 0.006).length }; };
      const r = R[k] = { y: a[1], cai: 0, w }; if (k[0] === 'f') { const em = x => { const L = coluna(x, 4), c = L.length > 4 ? linha(L) : null; return c && c.n > 4 && !c.s ? c.y : null; }, H = [-7, -5, -3, -1, 1, 3, 5, 7].map(e => em(e * w / 16)).filter(y => y !== null); r.vaos = []; if (!H.length) continue; r.y = mediana(H);
        for (const v of vaos(a, r.y)) { const y = em(v.x - a[0]); if (y !== null && Math.abs(y - r.y) < 0.02) r.vaos.push({ x: v.x, w: v.w, y, alto: v.teto < 9 ? v.teto - y : 0 }); } continue; }
      const C = [0, -0.12, 0.12, -0.25, 0.25].map(e => coluna(e * w, 4)).filter(L => L.length > 4).map(linha).filter(c => c.n > 4);
      if (C.length > 2) { r.cai = -mediana(C.map(c => c.s)); r.y = mediana(C.map(c => c.y)); } else { const L = coluna(0, 2), c = L.length > 2 ? linha(L) : null; if (!c || c.n < 3 || c.s) continue; r.y = c.y; } // (a well: the ring at its bottom)
      if (!nicho || r.cai) continue; for (let j = 1; j <= 8; j++) if ([-1, 1].some(e => { const L = coluna(e * j * w / 16.4, 2); return L.length < 3 || Math.abs(mediana(L.map(v => v[1])) - r.y) > 0.005; })) { r.w = (j - 1) * w / 8; break; }
      if (r.w < w - 0.004) { const L = coluna(0, 2); if (L.length > 2) r.y = mediana(L.map(v => v[1])); } // (a hollow: its lowest line)
    }
    return R;
  };

  // ------------------------------ what the people has ------------------------------
  // (pure: the materials of what is drawn — D-440 — by what the people has had: G.Origem.matOK; the two metals of an art by the art and the
  // metal both, G.Origem.forged, L-2501. precioso, what its warm metals are: 'ouro' as painted, gold and bronze; 'dourado' — gold had, never
  // bronze: what is painted as bronze is gilded (D-1194) —; 'bronze'; 'tinta', ochre paint. sig: all of it, for who holds a room made of it)
  N.materia = function (b) {
    const f = b && b.set ? G.Fac && G.Fac.ofSet && G.Fac.ofSet(b.set) : null; const fid = f ? f.id : null; const O = G.Origem, sim = !!O && fid !== null; const has = m => sim && !!O.matOK(fid, m), arte = m => sim && !!O.forged(fid, m);
    const ouro = has('ouro'), bronze = arte('bronze'), ferro = arte('ferro'), la = has('la'), couro = has('couro'), pano = sim && !!(O.pano && O.pano(fid)); // (pano: some cloth, of whatever fibre its looms weave)
    return { ouro, bronze, ferro, la, couro, pano, precioso: ouro ? (bronze ? 'ouro' : 'dourado') : bronze ? 'bronze' : 'tinta', sig: (ouro ? 1 : 0) + (bronze ? 2 : 0) + (ferro ? 4 : 0) + (la ? 8 : 0) + (couro ? 16 : 0) + (pano ? 32 : 0) };
  };

  // ------------------------------ the still reflection ------------------------------
  // (what a polished thing reflects where no hall has been photographed: written as numbers, not as colours — R a hall by day, its tall
  // windows, its columns and its coffers; G the same by the light of its fires, low and to the sides; B the open air, a bright sky over a
  // darker ground —, each with a mean of 1, so the material gives it the strength and the hue of the light that is really at the point,
  // D-1190. Made once, small; the card spreads it for the rough ones)
  function dia(x, y, z) { // (the way of a direction from the middle of a hall 14 by 9 by 10: what it meets)
    const lx = 7, hz = 5, y0 = -1.7, y1 = 7.3; const tx = x ? (x > 0 ? lx : -lx) / x : 1e9, tz = z ? (z > 0 ? hz : -hz) / z : 1e9, ty = y ? (y > 0 ? y1 : y0) / y : 1e9; const t = Math.min(tx, ty, tz); const X = x * t, Y = y * t, Z = z * t;
    const f = v => v - Math.floor(v); let r, g;
    if (t === ty && y < 0) { const c = (Math.floor(X / 1.6) + Math.floor(Z / 1.6)) & 1; r = 0.95 - 0.28 * c; g = 0.75 - 0.2 * c; const m = f((X + 7) / 2.8); if (m > 0.25 && m < 0.75 && Z < 2.4 && Z > -0.8) r += 2.2; } // (the floor, the light of the windows on it)
    else if (t === ty) { const a = f((X + 7) / 2), b = f((Z + 5) / 2); const beam = a < 0.24 || b < 0.24; r = beam ? 0.34 : 0.12; g = beam ? 0.2 : 0.07; } // (the coffers)
    else { const s = t === tx ? Z : X, S0 = t === tx ? 5 : 7, h = (Y - y0) / 9; const a = f((s + S0) / 2.8); const col = a < 0.2; r = col ? 0.85 : 0.42 - 0.16 * h; g = col ? 0.75 - 0.5 * h : 0.55 - 0.42 * h;
      if (!col && a > 0.38 && a < 0.82 && h > 0.44 && h < 0.86 && t !== tx) r = z < 0 ? 11 : 8; if (h < 0.1) { r *= 0.55; g *= 0.6; } if (h > 0.9) { r *= 1.5; g *= 0.8; }
      if (t === tx) { const d = Math.hypot(Math.abs(s) - 2.6, (h - 0.24) * 9); g += 26 * Math.exp(-d * d * 5) + 1.4 * Math.exp(-d * d * 0.35); } }
    const b = y > 0 ? 1.15 + 0.7 * Math.pow(1 - y, 3) : 0.55 * (0.7 + 0.3 * Math.exp(y * 6)); return [r, g, b];
  }
  const FACE = [(s, t) => [1, -t, -s], (s, t) => [-1, -t, s], (s, t) => [s, 1, t], (s, t) => [s, -1, -t], (s, t) => [s, -t, 1], (s, t) => [-s, -t, -1]];
  N.parado = function (n) { // (its six faces, n by n, floats — pure: the proof reads it)
    const F = [], m = [0, 0, 0]; let w = 0;
    for (let k = 0; k < 6; k++) { const a = new Float32Array(n * n * 4); F.push(a);
      for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const s = 2 * (i + 0.5) / n - 1, t = 2 * (j + 0.5) / n - 1; const d = FACE[k](s, t); const l = Math.hypot(d[0], d[1], d[2]); const c = dia(d[0] / l, d[1] / l, d[2] / l); const da = 1 / (l * l * l); w += da; const o = (j * n + i) * 4; for (let q = 0; q < 3; q++) { a[o + q] = c[q]; m[q] += c[q] * da; } a[o + 3] = 1; } }
    for (const a of F) for (let o = 0; o < a.length; o += 4) for (let q = 0; q < 3; q++) a[o + q] *= w / m[q]; return F;
  };
  N.LADO_SONDA = [0, 128, 128, 256]; // (the side of a face of the reflection by the quality: the still one is made as large, one reading for both)
  const ladoS = () => N.LADO_SONDA[N.nivel()] || 128;
  let STILL = null, PG = null, stillN = 0; const cuboRT = n => new THREE.WebGLCubeRenderTarget(n, { type: THREE.HalfFloatType, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
  // (a cube copied face by face, each point the one it looks at; what is no number — L-2483 — reflects nothing)
  const copia = (tx, n) => passe('uniform samplerCube t; uniform float uN; uniform int uF;\nvoid main() { vec2 q = gl_FragCoord.xy / uN * 2.0 - 1.0; vec3 d = uF == 0 ? vec3(1.0, -q.y, -q.x) : uF == 1 ? vec3(-1.0, -q.y, q.x) : uF == 2 ? vec3(q.x, 1.0, q.y) : uF == 3 ? vec3(q.x, -1.0, -q.y) : uF == 4 ? vec3(q.x, -q.y, 1.0) : vec3(-q.x, -q.y, -1.0); vec3 c = texture(t, d).rgb; cor = vec4(any(isnan(c)) || any(isinf(c)) ? vec3(0.0) : c, 1.0); }', { t: { value: tx }, uN: { value: n }, uF: { value: 0 } });
  function parado() {
    const ren = R3.renderer(), n = ladoS(); if (STILL && stillN === n) return STILL; if (STILL) STILL.dispose(); stillN = n;
    const tx = new THREE.CubeTexture(N.parado(64).map(a => { const t = new THREE.DataTexture(a, 64, 64, THREE.RGBAFormat, THREE.FloatType); return t; })); tx.format = THREE.RGBAFormat; tx.type = THREE.FloatType; tx.minFilter = tx.magFilter = THREE.NearestFilter; tx.generateMipmaps = false; tx.flipY = false; tx.needsUpdate = true;
    const rt = cuboRT(n), m = copia(tx, n); for (let k = 0; k < 6; k++) { m.uniforms.uF.value = k; pinta(ren, m, rt, k); }
    PG = PG || new THREE.PMREMGenerator(ren); STILL = quieto(ren, () => PG.fromCubemap(rt.texture)); rt.dispose(); tx.dispose(); m.dispose(); return STILL;
  }
  // (the renderer's own state round a work of ours: the pictures of the shadows left alone)
  function quieto(ren, fn) { const S = ren.shadowMap, a = S.autoUpdate, n = S.needsUpdate; S.autoUpdate = false; S.needsUpdate = false; try { return fn(); } finally { S.autoUpdate = a; S.needsUpdate = n; } }

  // ------------------------------ the material ------------------------------
  // (one a set of pictures and a way of being: o = { corte: 'olho' | 'trama' | '', precioso: 'ouro' | 'dourado' | 'bronze' | 'tinta', dupla — both faces —,
  // cor — a hue over its picture —, brilho — its polish, 1 as painted, 2 twice as smooth —, vcor — the shape brings colours of its vertices }.
  // three's physical material with its reading changed: the light is the room's, the reflection is only its shine)
  // nbS the still reflection; nbA, nbB the hall photographed, the older and the newer; nbK: (how much of the newer, A on, B on, how strong
  // the reflections: a dial); nbBr (its polish, its precious metal) and, for each, the hall's box in the world and the point it was taken from
  const V3 = () => ({ value: { x: 0, y: 0, z: 0 } }); const UN = { nbS: { value: null }, nbA: { value: null }, nbB: { value: null }, nbK: { value: { x: 0, y: 0, z: 0, w: 1 } }, nbAl: V3(), nbAh: V3(), nbAp: V3(), nbBl: V3(), nbBh: V3(), nbBp: V3() };
  N.UN = UN;
  // (nbVe: is a light — or the thing reflected — coming at a cosine c to the face seen past the folds round it? The contact shade says how wide
  // the opening is: a deep fold sees only what is in front of it, never what grazes it. Without this the chin of a marble lion with a lamp behind
  // it had a line of fire under it, L-2507. An open floor sees down to its own horizon)
  const PARS = `uniform sampler2D nbS; uniform sampler2D nbA; uniform sampler2D nbB; uniform vec4 nbK; uniform vec3 nbAl; uniform vec3 nbAh; uniform vec3 nbAp; uniform vec3 nbBl; uniform vec3 nbBh; uniform vec3 nbBp; uniform vec2 nbBr;
varying vec3 vPP;
float nbAOg = 1.0;
float nbVe( float c, float r ) { float v = 0.85 * sqrt( max( 1.0 - 1.03 * nbAOg, 0.0 ) ); float w = 0.10 + 0.5 * r; return smoothstep( v - w, v + w * min( 1.0, 3.0 * v ), c ); }
`;
  // (a direction seen from a point of the hall, as the photograph has it: where it meets the hall's box, from where it was taken)
  const ENVF = `
#define ENVMAP_TYPE_CUBE_UV
#include <cube_uv_reflection_fragment>
float nbDentro( vec3 p, vec3 lo, vec3 hi ) { vec3 q = min( p - lo, hi - p ); return smoothstep( -0.45, 0.05, min( q.x, min( q.y, q.z ) ) ); }
vec3 nbCaixa( vec3 p, vec3 d, vec3 lo, vec3 hi, vec3 c ) {
	p = clamp( p, lo + 0.05, hi - 0.05 ); vec3 e = vec3( abs( d.x ) < 1e-4 ? 1e-4 : d.x, abs( d.y ) < 1e-4 ? 1e-4 : d.y, abs( d.z ) < 1e-4 ? 1e-4 : d.z );
	vec3 m = max( ( hi - p ) / e, ( lo - p ) / e ); return p + d * min( m.x, min( m.y, m.z ) ) - c;
}
`;
  const VERT = `#include <worldpos_vertex>
	#ifdef USE_INSTANCING
	vPP = ( modelMatrix * instanceMatrix * vec4( transformed, 1.0 ) ).xyz;
	#else
	vPP = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;
	#endif`;
  // (the two pictures read once: the metal rides in the colour's fourth channel, the AO and the roughness in the relief's)
  const MAPA = `vec4 nbC = texture2D( map, vMapUv ); vec4 nbN = texture2D( normalMap, vNormalMapUv ); diffuseColor.rgb *= nbC.rgb;
	float nbAO = nbN.b; nbAOg = nbAO;`;
  // (the warm metals by what the people has; and gold is laid in leaves a palm wide: each a hair smoother or duller than its neighbour)
  const METAL = `float metalnessFactor = smoothstep( 0.35, 0.65, nbC.a );
	float nbQ = metalnessFactor * smoothstep( 1.25, 1.6, nbC.r / max( nbC.b, 0.004 ) );
	if ( nbBr.y > 2.5 ) {
	diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 1.0, 0.70, 0.29 ) * pow( clamp( nbC.r * 1.6, 0.02, 1.0 ), 0.6 ), nbQ * ( 1.0 - smoothstep( 0.6, 0.85, nbC.r ) ) );
	}
	if ( nbBr.y > 0.5 && nbBr.y < 1.5 ) {
	diffuseColor.rgb = mix( diffuseColor.rgb, diffuseColor.rgb * vec3( 0.68, 0.61, 0.78 ), nbQ * smoothstep( 0.45, 0.8, nbC.r ) ); roughnessFactor = mix( roughnessFactor, min( roughnessFactor + 0.05, 1.0 ), nbQ );
	} else if ( nbBr.y > 1.5 && nbBr.y < 2.5 ) {
	diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.50, 0.255, 0.06 ) * ( 0.45 + 0.75 * nbC.g ), nbQ ); roughnessFactor = mix( roughnessFactor, 0.72, nbQ ); metalnessFactor *= 1.0 - nbQ;
	} else {
	vec3 nbL = floor( vPP * 11.0 + 0.5 * sin( vPP.yzx * 3.0 ) ); float nbH = fract( sin( dot( nbL, vec3( 12.9898, 78.233, 37.719 ) ) ) * 43758.5453 );
	roughnessFactor *= 1.0 + ( nbH - 0.5 ) * 0.3 * nbQ;
	}
	roughnessFactor = clamp( roughnessFactor / nbBr.x, 0.06, 1.0 );`;
  const RELEVO = `vec3 mapN; mapN.xy = nbN.rg * 2.0 - 1.0; mapN.z = sqrt( max( 1.0 - dot( mapN.xy, mapN.xy ), 0.0 ) ); mapN.xy *= normalScale; normal = normalize( tbn * mapN );`;
  // (a relief finer than a pixel is roughness: without it the carved gold sparkles as the eye moves)
  const LISO = `#include <lights_physical_fragment>
	{ vec3 du = dFdx( normal ), dv = dFdy( normal ); float a = material.roughness * material.roughness; a = sqrt( min( a * a + min( 0.5 * ( dot( du, du ) + dot( dv, dv ) ), 0.18 ), 1.0 ) ); material.roughness = sqrt( a ); }`;
  // (the reflection, after all the light of the point is known: the sky's share of the room and its fire's each give the still hall their own;
  // where the hall has been photographed, the photograph. The fire baked in the room's volume has its own glint: a wide soft lobe from where
  // it burns)
  const LUZ = `vec3 nbI0 = irradiance;
#include <lights_fragment_maps>
	vec3 nbFogo = max( irradiance - nbI0, 0.0 );
	{
		vec3 nbR = reflect( - geometryViewDir, geometryNormal ); float nbHz = saturate( 1.0 + 1.2 * dot( nbR, nonPerturbedNormal ) ); nbHz *= nbHz; nbR = normalize( mix( nbR, geometryNormal, material.roughness * material.roughness ) );
		vec3 nbW = normalize( ( vec4( nbR, 0.0 ) * viewMatrix ).xyz );
		vec3 nbP = textureCubeUV( nbS, nbW, material.roughness ).rgb;
		vec3 nbFora = nbI0 * nbP.b * ( nbW.y > 0.0 ? vec3( 0.94, 1.0, 1.1 ) : vec3( 1.06, 1.0, 0.88 ) );
		vec3 nbT = mix( nbFora, nbI0 * nbP.r * mix( vec3( 1.1, 1.0, 0.84 ), vec3( 1.0 ), smoothstep( 1.0, 4.0, nbP.r ) ), gxIn ) + nbFogo * mix( 1.0, nbP.g, gxIn );
		nbT *= RECIPROCAL_PI;
		// (a rough thing keeps some of the still hall in the photograph's place: no one tells where a blurred window comes from, and gold turned
		// to a blind wall would be yellow plaster — the painter gives it its window; a polished floor has the photograph alone)
		float nbFt = 1.0 - 0.45 * smoothstep( 0.14, 0.32, material.roughness );
		vec4 nbG = vec4( 0.0 );
		if ( nbK.y > 0.5 && nbK.x < 0.999 ) { float w = nbDentro( vPP, nbAl, nbAh ) * nbFt * ( 1.0 - nbK.x ); if ( w > 0.0 ) nbG += vec4( textureCubeUV( nbA, nbCaixa( vPP, nbW, nbAl, nbAh, nbAp ), material.roughness ).rgb, 1.0 ) * w; }
		if ( nbK.z > 0.5 ) { float w = nbDentro( vPP, nbBl, nbBh ) * nbK.x * nbFt; if ( w > 0.0 ) nbG += vec4( textureCubeUV( nbB, nbCaixa( vPP, nbW, nbBl, nbBh, nbBp ), material.roughness ).rgb, 1.0 ) * w; }
		nbT = nbT * ( 1.0 - nbG.a ) + nbG.rgb;
		// (under a blue light true gold is pewter, and no eye believes it: it knows the gold and takes the blue away — most of it, on the gold alone)
		nbT = mix( nbT, dot( nbT, vec3( 0.2126, 0.7152, 0.0722 ) ) * vec3( 1.16, 1.0, 0.78 ), 0.7 * nbQ * metalnessFactor * smoothstep( 0.9, 1.7, nbT.b / max( nbT.r, 1e-4 ) ) );
		radiance += nbT * nbHz * nbK.w;
		#ifndef GX_NOVOL
		if ( gxIn > 0.004 && gxVD.a > 0.02 ) {
			vec4 nbF = gxVS < 0.5 ? gxVolF[ 0 ] : gxVS < 1.5 ? gxVolF[ 1 ] : gxVolF[ 2 ]; vec3 nbD = gxVD.xyz * 2.0 - 1.0; float nbDl = length( nbD );
			if ( nbDl > 0.05 ) { nbD = normalize( ( viewMatrix * vec4( nbD, 0.0 ) ).xyz ); float r0 = material.roughness; material.roughness = clamp( sqrt( r0 * r0 + 0.10 + 0.25 * ( 1.0 - gxVD.a ) ), 0.0, 1.0 );
				reflectedLight.directSpecular += nbF.rgb * nbF.w * gxV.g * gxV.g * gxVD.a * gxIn * saturate( dot( geometryNormal, nbD ) ) * nbVe( dot( geometryNormal, nbD ), r0 ) * BRDF_GGX( nbD, geometryViewDir, geometryNormal, material ) * nbK.w; material.roughness = r0; }
		}
		#endif
	}`;
  // (the contact shade: on the light of the room with the colour of the thing in it — light thrown back in a fold of gold is gold —, on the
  // reflection by how much of its lobe the fold hides, and, less, on the glint of a flame, which a deep fold does not see either)
  const SOMBRA = `{
		float nbNV = saturate( dot( geometryNormal, geometryViewDir ) ); vec3 al = mix( material.diffuseColor, material.specularColor, metalnessFactor );
		vec3 nbM = max( vec3( nbAO ), ( ( nbAO * ( 2.0404 * al - 0.3324 ) + ( - 4.7951 * al + 0.6417 ) ) * nbAO + ( 2.7552 * al + 0.6903 ) ) * nbAO );
		reflectedLight.indirectDiffuse *= nbM; reflectedLight.directDiffuse *= mix( 1.0, nbAO, 0.35 );
		float nbO = saturate( pow( nbNV + nbAO, exp2( - 16.0 * material.roughness - 1.0 ) ) - 1.0 + nbAO ); vec3 nbE = mix( vec3( nbO ), nbM * nbO / max( nbAO, 0.02 ), 0.35 );
		reflectedLight.indirectSpecular *= min( nbE, vec3( 1.0 ) ) * nbVe( nbNV, material.roughness ); reflectedLight.directSpecular = min( reflectedLight.directSpecular * mix( 1.0, nbAO, 0.5 ), vec3( 12.0 ) );
	}`;
  // the patches: [the program — v, f; p and l: the chunks of the physical light and of its loops, written whole into f —, the place, what goes there] — each must find its place, or it is said out loud and counted (Nobre)
  N.remendos = function (corte) {
    const E = G.Build3D && G.Build3D.eyeGLSL && corte ? G.Build3D.eyeGLSL() : null;
    return [
      ['v', '#include <common>', '#include <common>\nvarying vec3 vPP;'],
      ['v', '#include <worldpos_vertex>', VERT],
      ['f', '#include <common>', '#include <common>\n' + PARS + (E ? E.pars : '')],
      ['f', '#include <cube_uv_reflection_fragment>', ENVF],
      ['f', '#include <clipping_planes_fragment>', (E ? E.frag : '') + '#include <clipping_planes_fragment>'],
      ['f', '#include <map_fragment>', MAPA],
      ['f', '#include <roughnessmap_fragment>', 'float roughnessFactor = roughness * nbN.a;'],
      ['f', '#include <metalnessmap_fragment>', METAL],
      ['f', '#include <normal_fragment_maps>', RELEVO],
      ['f', '#include <lights_physical_fragment>', LISO],
      ['f', '#include <lights_fragment_maps>', LUZ],
      ['f', '#include <aomap_fragment>', SOMBRA],
      // (the diffuse light falls off as the game's own does — ceu3d.js, the painter's: the people and the furniture beside it are lit so —; the
      // shine, as the true one; and what the reflection loses between the grains of a rough metal it gets back from the reflection itself)
      ['p', 'reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', 'float nbNl = dot( geometryNormal, directLight.direction ); reflectedLight.directDiffuse += ( smoothstep( -0.06, 0.4, nbNl ) * 0.8 + saturate( nbNl ) * 0.2 ) * directLight.color * BRDF_Lambert( material.diffuseColor );'],
      // (and a flame is no point: it is a finger wide a step or two away, and its glint on the smoothest stone is as broad — a point's was a crumb of white, L-2638)
      ['p', 'reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );', 'PhysicalMaterial nbPm = material; nbPm.roughness = max( material.roughness, 0.18 ); reflectedLight.directSpecular += irradiance * nbVe( dotNL, material.roughness ) * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, nbPm );'],
      ['p', 'reflectedLight.indirectSpecular += multiScattering * cosineWeightedIrradiance;', 'reflectedLight.indirectSpecular += multiScattering * radiance;'],
      // (the sun through a seam of the roof no wider than a grain of its picture of the shadows: pale crumbs on a polished floor — L-2500. A sun
      // worth its light comes in by more than a grain)
      ['f', '#include <shadowmap_pars_fragment>', '#include <shadowmap_pars_fragment>\n#ifdef USE_SHADOWMAP\nfloat nbSol( sampler2D m, vec2 s, float i, float b, float r, vec4 c ) { return smoothstep( 0.25, 1.0, getShadow( m, s, i, b, r, c ) ); }\n#endif'],
      ['l', 'getShadow( directionalShadowMap[ i ]', 'nbSol( directionalShadowMap[ i ]'],
    ];
  };
  N.CHAO_P = '#include <lights_physical_pars_fragment>'; N.CHAO_L = '#include <lights_fragment_begin>';
  // (written into a program — { vertexShader, fragmentShader }: three's own when the material is compiled, the library's in the proof; how many
  // found no place)
  N.remenda = function (sh, corte) {
    let bad = 0; const nao = a => { bad++; falha('o pedaço do three.js mudou — material nobre incompleto:', a.slice(0, 70)); };
    let P = THREE.ShaderChunk.lights_physical_pars_fragment, L = THREE.ShaderChunk.lights_fragment_begin;
    for (const [q, a, b] of N.remendos(corte)) { const s = q === 'v' ? sh.vertexShader : q === 'f' ? sh.fragmentShader : q === 'l' ? L : P; if (s.indexOf(a) < 0) { nao(a); continue; } const r = s.replace(a, () => b); if (q === 'v') sh.vertexShader = r; else if (q === 'f') sh.fragmentShader = r; else if (q === 'l') L = r; else P = r; }
    if (sh.fragmentShader.indexOf(N.CHAO_P) < 0) nao(N.CHAO_P); else sh.fragmentShader = sh.fragmentShader.replace(N.CHAO_P, () => P);
    if (sh.fragmentShader.indexOf(N.CHAO_L) < 0) nao(N.CHAO_L); else sh.fragmentShader = sh.fragmentShader.replace(N.CHAO_L, () => L); return bad;
  };
  const MATS = new Map(); const PREC = { ouro: 0, bronze: 1, tinta: 2, dourado: 3 };
  function faz(T, o) {
    const corte = o.corte || ''; const m = new THREE.MeshStandardMaterial({ map: T.a, normalMap: T.n, roughness: 1, metalness: 1, side: o.dupla ? THREE.DoubleSide : THREE.FrontSide, vertexColors: !!o.vcor }); if (o.cor !== undefined && o.cor !== null) m.color.set(o.cor);
    m.defines = Object.assign({ STANDARD: '', NOBRE: '', CUBEUV_TEXEL_WIDTH: (1 / (3 * Math.max(ladoS(), 112))).toFixed(10), CUBEUV_TEXEL_HEIGHT: (1 / (4 * ladoS())).toFixed(10), CUBEUV_MAX_MIP: Math.log2(ladoS()).toFixed(1) }, corte === 'olho' ? { M3EYE: '' } : corte === 'trama' ? { M3FADE: '' } : null);
    const br = { value: { x: o.brilho > 0 ? +o.brilho : 1, y: PREC[o.precioso] || 0 } }; UN.nbS.value = parado().texture;
    m.onBeforeCompile = sh => { Object.assign(sh.uniforms, UN, { nbBr: br }, corte && G.Build3D && G.Build3D.eyeGLSL ? G.Build3D.eyeGLSL().u : null); N.remenda(sh, corte); };
    m.customProgramCacheKey = () => 'nobre:' + corte; return m;
  }
  N.mat = function (povo, set, o) {
    o = o || {}; const T = texOf(povo, set); if (!T) return null; const key = [povo, set, N.nivel(), o.corte || '', o.precioso || 'ouro', o.dupla ? 2 : 1, o.vcor ? 'v' : '', o.cor === undefined || o.cor === null ? '' : new THREE.Color(o.cor).getHexString(), o.brilho > 0 ? +o.brilho : 1].join('|'); let m = MATS.get(key); if (m) return m;
    m = faz(T, o); m.name = 'nobre:' + key; m.userData.povo = povo; m.userData.set = set; m.userData.nivel = N.nivel(); MATS.set(key, m); return m;
  };
  // (a mesh of the insides: it throws and takes the shadows of the sun and of the flames, and stands on their layer)
  N.malha = function (m) { m.castShadow = m.receiveShadow = true; m.layers.enable(G.Luz3D ? G.Luz3D.LAYER : 6); return m; };
  // (the programs made before the first noble thing is drawn, off the main thread where the card's driver can. Kept: thrown away with their materials they would be made again)
  const AQ = new Map();
  function aquece(povo, set) {
    const ren = R3.renderer(), sc = R3.scene && R3.scene(), cam = R3.camera && R3.camera(); if (!ren || !ren.compileAsync || !sc || !cam) return true; const k = String(N.nivel()); const q = AQ.get(k); if (q) return q.ok;
    const T = texOf(povo, set); if (!T) return false; const e = { ok: false }; AQ.set(k, e);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(9), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(9), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(6), 2)); g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(9), 3));
    const grp = new THREE.Group(), ms = []; for (const [o, inst] of [[{ corte: 'olho', vcor: 1 }, 0], [{ corte: 'olho' }, 0], [{ corte: 'olho' }, 1], [{ corte: 'trama' }, 1], [{ corte: 'trama', vcor: 1 }, 0]]) { const m = faz(T, o); ms.push(m); const h = inst ? new THREE.InstancedMesh(g, m, 1) : new THREE.Mesh(g, m); h.receiveShadow = true; grp.add(h); }
    const rt = ren.getRenderTarget(); if (G.Post3D && G.Post3D.on) ren.setRenderTarget(QUADRO || (QUADRO = new THREE.WebGLRenderTarget(1, 1))); // (as the frame is drawn: into the post-processing's picture, or straight to the screen)
    e.ms = ms; const fim = () => { e.ok = true; g.dispose(); for (const h of grp.children) if (h.isInstancedMesh) h.dispose(); }; 
    let pr = null; try { if (ren.extensions.has('KHR_parallel_shader_compile')) pr = ren.compileAsync(grp, cam, sc); else ren.compile(grp, cam, sc); } finally { ren.setRenderTarget(rt); } if (pr) pr.then(fim, () => { falha('o material nobre não compila'); fim(); }); else fim(); return e.ok;
  }
  let QUADRO = null;

  // ------------------------------ the hall's own reflection ------------------------------
  // (D-1191: on the Alta and the Ultra the hall the eye is in is photographed from its middle — six faces, one a frame, only what stands on
  // the insides' layer, with its light, and the sky's light in the windows —, spread for the rough things, and laid over the one before little by
  // little. Taken again when its light changes: the volume baked anew, a real light on another flame, the hour a step on, the weather. The
  // people are not in it. N.sonda(o, caixa), each frame a noble hall is drawn: o the record of the open inside, caixa the hall's box — the S of
  // the Sala3D, or { min: [x, y, z], max: [x, y, z] } in the world)
  const SD = { ped: new Map(), cubo: null, cam: null, alvo: [null, null], velho: null, novo: null, job: null, k: 1, t: 0, ms: 0, feitas: 0, calls: 0, on: true }; N.SONDA = SD;
  SD.FADE = 0.7; SD.PASSO = 96; // (seconds from one to the next; the steps of a day)
  function caixaDe(c) {
    const ky = R3.scene().scale.y; let lo, hi; if (c.min) { lo = c.min; hi = c.max; } else { const q = Math.abs(Math.cos(c.yaw)) > 0.7, w = (q ? c.W : c.D) / 2, d = (q ? c.D : c.W) / 2; lo = [c.o[0] - w, c.o[1], c.o[2] - d]; hi = [c.o[0] + w, c.o[1] + c.H, c.o[2] + d]; }
    return { lo: [lo[0], lo[1] * ky, lo[2]], hi: [hi[0], hi[1] * ky, hi[2]], p: [(lo[0] + hi[0]) / 2, (lo[1] + Math.min(2.4, (hi[1] - lo[1]) * 0.45)) * ky, (lo[2] + hi[2]) / 2] };
  }
  N.sonda = function (o, caixa) { if (!THREE || !N.on() || !o || !o.b || !caixa) return; const c = caixaDe(caixa); const q = { o, c, k: [o.b.id, ...c.lo, ...c.hi].map(v => Math.round(v * 10)).join(','), t: VIDA }; // (k: which hall — a palace has more than one, L-2505)
    salao.set(o.b.id, q); if (N.nivel() > 1) SD.ped.set(o.b.id, q); };
  // (the night's eye in a hall: the grade of the night takes the colours out of all that is dim — ceu3d.js, gxGrade: the moonlit land goes
  // blue-grey —, and takes the gold out of a hall lit by its lamps, where the eye does see colours. How much of it is left for the eye where it
  // is: all in the open and in a hall with no flame, a third where the flames burn — and in any room, by the flames' light there: a bedchamber
  // by its candle has its colours —; eased by the clock of what is seen)
  const salao = new Map(); let nite = 1, niteT = 0;
  // (behind the shoulders, in a room, the eye stands past the wall it cuts — out of the hall it looks into, whose gold went grey, L-2319l: the
  // head of the body it stands behind is asked too, and the better lit of the two places tells)
  function olhos() {
    const e = R3.camera().position, B = G.Avatar && G.Avatar.pos ? G.Avatar.pos() : null; if (!B) return [e]; const c = { x: B.X, y: (B.Y + 1.6) * R3.scene().scale.y, z: B.Z };
    return Math.hypot(e.x - c.x, e.y - c.y, e.z - c.z) > 6 ? [e] : [e, c];
  }
  N.noite = function () {
    const t = now(), E = R3 ? olhos() : []; let want = 1; if (G.Luz3D && G.Luz3D.at) for (const e of E) { const q = G.Luz3D.at(e.x, e.y, e.z); if (q && q.dentro > 0.5) want = Math.min(want, 1 - 0.67 * G.smooth(0.004, 0.03, q.fogo)); }
    if (R3 && salao.size) { for (const [id, q] of [...salao]) { if (VIDA - q.t > 1000) { salao.delete(id); continue; }
      if (!E.some(e => e.x >= q.c.lo[0] && e.x <= q.c.hi[0] && e.y >= q.c.lo[1] && e.y <= q.c.hi[1] && e.z >= q.c.lo[2] && e.z <= q.c.hi[2])) continue; const v = G.Luz3D && G.Luz3D.state ? G.Luz3D.state(id) : null; let f = 0;
      // (the flames of the hall itself, not the kitchen's behind the wall)
      if (v && v.src) { const b = q.o.b, TL = G.Space.TILE; for (const s of v.src) { const x = b.x * TL + s.x, z = b.y * TL + s.z; if (x > q.c.lo[0] && x < q.c.hi[0] && z > q.c.lo[2] && z < q.c.hi[2]) f += s.forca; } } want = Math.min(want, 1 - 0.67 * G.smooth(0.05, 0.8, f)); } }
    const dt = Math.min(0.5, (t - niteT) / 1000); niteT = t; nite += (want - nite) * (1 - Math.exp(-dt * 3)); return nite;
  };
  function assina(q) { // (what the hall's light depends on)
    const S = G.S, id = q.o.b.id; const v = G.Luz3D && G.Luz3D.state ? G.Luz3D.state(id) : null; const w = S.weather || {}; const L = G.FX3D && G.FX3D.lampsIn ? G.FX3D.lampsIn().filter(l => l.bid === id && l.i > 0.3).length : 0;
    return [v ? v.sig : '', Math.round(S.time * SD.PASSO), Math.round((w.rain || 0) * 4), L, q.o.sala ? q.o.sala.sig : '', q.o.grp ? q.o.grp.children.length : 0].join('~');
  }
  const dist = (c, e) => Math.hypot(...[0, 1, 2].map(k => Math.max(0, c.lo[k] - e[k], e[k] - c.hi[k])));
  const poe = (u, a) => { u.value.x = a[0]; u.value.y = a[1]; u.value.z = a[2]; };
  function uniformes() {
    const A = SD.velho, B = SD.novo; UN.nbA.value = A ? SD.alvo[A.i].texture : null; UN.nbB.value = B ? SD.alvo[B.i].texture : null; if (A) { poe(UN.nbAl, A.c.lo); poe(UN.nbAh, A.c.hi); poe(UN.nbAp, A.c.p); } if (B) { poe(UN.nbBl, B.c.lo); poe(UN.nbBh, B.c.hi); poe(UN.nbBp, B.c.p); }
    const K = UN.nbK.value; K.x = SD.k; K.y = A ? 1 : 0; K.z = B ? 1 : 0;
  }
  // (is the photograph of a hall in and of its light now — for the photos and the proofs)
  N.sondaPronta = id => !!(SD.novo && SD.ped.get(id) && SD.novo.k === SD.ped.get(id).k && SD.k >= 1 && !SD.job && SD.novo.sig === assina(SD.ped.get(id)));
  function largaSonda() { for (const r of SD.alvo) if (r) r.dispose(); if (SD.cubo) SD.cubo.dispose(); if (LIMPO) { LIMPO.rt.dispose(); LIMPO.m.dispose(); LIMPO = null; } SD.alvo = [null, null]; SD.cubo = SD.cam = SD.velho = SD.novo = SD.job = null; SD.k = 1; uniformes(); }
  // (the sky as the room knows it: the light its windows let in, the Luz3D's own strength of it, G.Luz3D.SKY_GAIN — the sky painted for the eye
  // is as bright as its own walls, and gold without a window brighter than the wall is yellow plaster —; the ground below, dimmer)
  let CEU = null; const LCEU = 31;
  function ceuDaSala(p) {
    if (!CEU) { CEU = new THREE.Mesh(new THREE.SphereGeometry(900, 24, 12), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, toneMapped: false, uniforms: { cima: { value: new THREE.Color() }, chao: { value: new THREE.Color() } }, vertexShader: 'varying vec3 vd; void main() { vd = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
        fragmentShader: 'varying vec3 vd; uniform vec3 cima; uniform vec3 chao; void main() { float h = normalize(vd).y; gl_FragColor = vec4(mix(chao, cima * (1.25 - 0.45 * max(h, 0.0)), smoothstep(-0.06, 0.04, h)), 1.0); }' })); CEU.layers.set(LCEU); CEU.frustumCulled = false; }
    const H = R3.hemi, k = (G.Luz3D ? G.Luz3D.SKY_GAIN : 4) / Math.PI * SD.JANELA; if (H) { const U = CEU.material.uniforms; U.cima.value.copy(H.color).multiplyScalar(H.intensity * k); U.chao.value.copy(H.groundColor).multiplyScalar(H.intensity * k * 0.6); } CEU.position.set(p[0], p[1] / R3.scene().scale.y, p[2]); return CEU;
  }
  SD.JANELA = 1.5;
  function face(ren, j) { // (one face: the scene as it stands, seen by the insides' layer)
    const LY = G.Luz3D ? G.Luz3D.LAYER : 6, sc = R3.scene(); for (const l of sc.children) if (l.isLight && l.layers.isEnabled(0)) l.layers.enable(LY); // (the same lights as the eye's: another count would make every material again)
    if (!SD.cubo) { SD.cubo = cuboRT(ladoS()); SD.cam = new THREE.CubeCamera(0.1, 1600, SD.cubo); SD.cam.layers.set(LY); SD.cam.layers.enable(LCEU); SD.cam.coordinateSystem = ren.coordinateSystem; SD.cam.updateCoordinateSystem(); }
    SD.cam.position.set(...j.q.c.p); SD.cam.updateMatrixWorld(true); const cam = SD.cam.children[j.face];
    const eye = G.Build3D && G.Build3D.eyeGLSL ? G.Build3D.eyeGLSL().u.uEyeN : null, n0 = eye ? eye.value : 0, mw = sc.matrixWorldAutoUpdate, rt = ren.getRenderTarget(); if (eye) eye.value = 0; sc.matrixWorldAutoUpdate = false; // (the hall whole: the walls cut for the eye are there)
    const ceu = ceuDaSala(j.q.c.p); sc.add(ceu); ceu.updateMatrixWorld(true);
    try { quieto(ren, () => { ren.setRenderTarget(SD.cubo, j.face); ren.clear(); ren.render(sc, cam); SD.calls = ren.info.render.calls; }); } finally { sc.remove(ceu); ren.setRenderTarget(rt); sc.matrixWorldAutoUpdate = mw; if (eye) eye.value = n0; }
  }
  // (the photograph cleaned before it is spread: a point of the hall with no number — a surface folded on itself, that looks nowhere — is one black
  // point in the picture, but spread for the rough things it put the whole hall out, every wall and every piece: the study of the Aztec palace by
  // day, L-2483. The bad point is still to be found and mended — qa/visual/pontas.js, sala.js —; the hall no longer goes dark with it)
  let LIMPO = null;
  function limpa(ren) { const n = SD.cubo.width; if (LIMPO && LIMPO.n !== n) { LIMPO.rt.dispose(); LIMPO.m.dispose(); LIMPO = null; } LIMPO = LIMPO || { n, rt: cuboRT(n), m: copia(SD.cubo.texture, n) }; LIMPO.m.uniforms.t.value = SD.cubo.texture; for (let k = 0; k < 6; k++) { LIMPO.m.uniforms.uF.value = k; pinta(ren, LIMPO.m, LIMPO.rt, k); } return LIMPO.rt.texture; }
  function passoSonda(t) {
    const dt = Math.min(0.25, (t - SD.t) / 1000); SD.t = t; for (const [id, q] of [...SD.ped]) if (VIDA - q.t > 1500) SD.ped.delete(id);
    if (SD.k < 1) { SD.k = Math.min(1, SD.k + dt / SD.FADE); uniformes(); }
    if (N.nivel() < 2 || !SD.on || !SD.ped.size) { SD.job = null; if (SD.cubo && (N.nivel() < 2 || VIDA - SD.uso > 10000)) largaSonda(); return; } SD.uso = VIDA;
    const ren = R3.renderer(), e = R3.camera().position; const E = [e.x, e.y, e.z];
    if (!SD.job) { if (SD.k < 1) return; let q = null, d0 = 1e9; for (const p of SD.ped.values()) { const d = dist(p.c, E) - (SD.novo && SD.novo.k === p.k ? 0.4 : 0); if (d < d0) { d0 = d; q = p; } }
      const sig = assina(q); if (SD.novo && SD.novo.k === q.k && SD.novo.sig === sig) return; SD.job = { q, sig, face: 0 }; }
    const j = SD.job, t0 = now(); const agora = SD.ped.get(j.q.o.b.id); if (!agora || agora.k !== j.q.k) { SD.job = null; return; } // (the eye went on to another hall: begun again there)
    if (j.face < 6) { face(ren, j); j.face++; } else { const i = SD.novo ? 1 - SD.novo.i : 0; PG = PG || new THREE.PMREMGenerator(ren); const foto = limpa(ren); SD.alvo[i] = quieto(ren, () => PG.fromCubemap(foto, SD.alvo[i])); SD.velho = SD.novo; SD.novo = { id: j.q.o.b.id, k: j.q.k, sig: j.sig, c: j.q.c, i }; SD.k = 0; SD.job = null; SD.feitas++; uniformes(); }
    SD.ms = now() - t0;
  }
  // (for the measures)
  N.info = () => ({ nivel: N.nivel(), MB: +(N.pesa() / 1048576).toFixed(1), figuras: TEX.size, materiais: MATS.size, formas: GEOS.size, sonda: { lado: SD.cubo ? SD.cubo.width : 0, feitas: SD.feitas, face_ms: +SD.ms.toFixed(1), chamadas: SD.calls, k: SD.k } });

  // ------------------------------ the frame ------------------------------
  N.frame = function () {
    if (!THREE) return; vigia(); const t = now(); andou(t); if (adeus) { clearTimeout(adeus); adeus = 0; } passoTex(); passoSonda(t);
    // (nobody has drawn with a people's things for a minute: given back. And what is left of another quality, once this one's are ready and
    // the rooms made anew with them)
    for (const [c, at0] of [...uso]) if (VIDA - at0 > N.SOLTA) N.devolve(...c.split('/'));
    if (velhoT && t > velhoT && [...uso.keys()].every(p => !N.on() || PRONTO.get(p) === N.nivel())) { velhoT = 0; const nv = N.nivel(); for (const [k, q] of [...TEX]) if (q.nivel !== nv) largaT(k, q); for (const [k, m] of [...MATS]) if (m.userData.nivel !== nv) { m.dispose(); MATS.delete(k); } }
  };
  // (the card can be taken from the page and given back — memory short, the computer waking from sleep: three.js sends its own pictures again,
  // but a set of ours is two drawn on the card, whose picture is no longer in the page: empty, every hall was black from there on. Given back
  // whole, as at the 3D's end: asked for again, the halls dress anew. L-2582)
  let TELA = null; function vigia() { const r = R3.renderer(), c = r && r.domElement; if (!c || c === TELA) return; TELA = c; c.addEventListener('webglcontextrestored', () => { if (TELA === c) N.clear(); }); }
  let velhoT = 0;
  // (the 3D left — the god's view again, realm3d.js R3.stop: no frame will come to count the minute, so the browser's clock does; back in a
  // body before it, all is still there. L-2506)
  let adeus = 0; N.sai = function () { if (THREE && !adeus) adeus = setTimeout(N.clear, N.SOLTA); };
  // (all of it given back, the packs kept: to be opened again)
  N.clear = function () { adeus = 0; for (const p of packs.keys()) N.devolve(p, '', true); largaSonda(); SD.ped.clear(); salao.clear(); if (STILL) { STILL.dispose(); STILL = null; UN.nbS.value = null; } if (PG) { PG.dispose(); PG = null; } bump(); };
  N.init = function (three, realm) { THREE = three; R3 = realm; };
  // (the quality changed: every picture and every material asked for again at its size; the ones in use stay until the new are in)
  N.quality = function () { if (!THREE) return; velhoT = now() + 5000; if (SD.cubo && SD.cubo.width !== ladoS()) largaSonda(); PRONTO.clear(); QGEN++; bump(); };
})(window.G);
