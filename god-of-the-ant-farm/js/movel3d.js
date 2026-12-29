'use strict';
// ============================================================
//  Movel3D: the furniture modelled outside the game (the interiors
//  2.0, D-650; the front P2 — planos/interiores-2-contrato.md,
//  D-710 to D-719): the pieces of the plan's catalogue (int-moveis.js)
//  as Blender shapes, written by arte/blender/moveis.py into
//  js/movelmesh*.js — an index and its packs, a file a family of
//  interior, loaded when a piece of it is drawn (the interiors 3,
//  the front X: D-1020 to D-1022) —, for each kind, people and size,
//  read back through G.Mesh3D. Where there is no model — or its pack
//  is not in yet —, has() says false and the 3D draws the piece as
//  it did before (Build3D's FURN).
//  A model fits the plan's piece: the nearest of its kind for the
//  piece's people (or the people whose model it borrows:
//  G.MOVEIS.alias), turned a quarter when the piece lies the other
//  way, stretched only a little to its rectangle — never out of it
//  (the body bumps the rectangle, not the mesh).
//  What each part is made of is the people's: its woods, its paint,
//  its stone and plaster, its cloth (woven only where the people
//  weaves; skins where it does not), its leather and its fired clay
//  only where it has had them, and its fittings of iron where it has
//  iron, of bronze where only bronze, of withies where it has
//  neither (D-440: nada vem do nada — G.Origem.matOK); the rich
//  house's piece its own (the inlaid table, the round table of
//  stone). Only seen: nothing here touches the world, nor draws on
//  any chance; a piece's look is chosen by its kind, its people, its
//  size and its id (G.hash), never by a draw.
// ============================================================
(function (G) {
  const V = G.Movel3D = {};
  const TAU = Math.PI * 2;
  // (how far a model may be stretched to its piece: a bench a fifth shorter, a table a little wider — no more, or it is not the piece)
  V.FIT = [0.78, 1.28];
  // the parts a model is made of, in the order the file keeps them (arte/blender/moveis_pecas.py)
  V.PARTS = ['madeira', 'madeira2', 'pintura', 'ferro', 'bronze', 'pano', 'pano2', 'couro', 'palha', 'barro', 'pedra', 'reboco', 'liquido', 'brasa', 'corda'];

  // ------------------------------ the packs: the libraries in files by family, loaded when needed (F8 — D-1020, D-1022) ------------------------------
  // Two libraries, each an index the page loads — js/movelmesh.js (G.MOVEIS: the furniture, with its base: the models the shell and the
  // street draw at first sight, there already) and js/decomesh.js (G.DECO: the decoration) — saying which pack holds each kind (of): a
  // family of interior's file (packs: js/movelmesh-<família>.js, js/decomesh-<família>.js; arte/blender/pacotes.py says the families),
  // never loaded by index.html. A pack is asked for when a piece of its family is drawn (pick here, the decoration's MESH in the
  // dentro3d.js) or by anyone who knows it will be (want); its file by a script tag, in the background, one at a time (the game opens
  // from the disk: a fetch would be refused) — the early ones (every inside's: cedo in the index) a few seconds after the page opens,
  // the ones of a kind of building (tipos in the index) as a world that has one opens (forWorld, D-1025).
  // Until a pack comes its pieces are drawn as before — the boxes of the FURN, the inside without those things —; when it comes, the
  // look of every building says so (V.gen, in its signature) and the insides open are drawn again by themselves. A file that does not
  // come is a failure where every module's is (G.modErr), asked again only a while later. Only seen: nothing of the world read or written
  const LIBS = { movel: () => G.MOVEIS, deco: () => G.DECO };
  const inn = () => (G.PACOTES = G.PACOTES || {}); // (lib:família → its models in: each pack's own file writes it, as it runs)
  V.RETRY = 30000; // (a pack whose file did not come is asked again no sooner than this, in ms of the page)
  const now = () => (typeof performance !== 'undefined' && performance.now ? performance.now() : 0);
  let GEN = 0, busy = null; const asked = new Map(), queue = [];
  V.gen = () => GEN; // (how many packs came: the look's signature carries it, so what is drawn of an inside is made again when one comes)
  // the family a kind's models are in, by the library's index (lib: 'movel' | 'deco'); null for a kind with no model
  V.familyOf = (lib, kind) => { const P = LIBS[lib] && LIBS[lib](); return (P && P.of && P.of[kind]) || null; };
  // is a pack in (the base always is: it came with the index)
  V.ready = (lib, fam) => !fam || fam === 'base' || !!inn()[lib + ':' + fam];
  // ask for a pack — lib 'movel' or 'deco', a family of its index —: true when it is in; else its file is asked for (once; again after
  // V.RETRY where it failed) and false until it comes
  V.pacote = function (lib, fam) {
    if (V.ready(lib, fam)) return true; const P = LIBS[lib] && LIBS[lib](); if (!P || !P.packs || !P.packs[fam]) return false;
    const k = lib + ':' + fam, t = asked.get(k); if (t !== undefined && (t === 0 || now() - t < V.RETRY)) return false;
    asked.set(k, 0); queue.push(k); pump(); return V.ready(lib, fam);
  };
  V.want = fam => V.pacote('movel', fam); // (the furniture's packs; the decoration's: G.Dentro3D.want)
  V.torna = () => { for (const [k, t] of asked) if (t > 0) asked.delete(k); }; // (a hand asks anew: what failed may be asked for at once — N.torna, nobre3d.js)
  // (a pack's own file, as it runs: its models are in — G.PACOTES says so —, and every look is another now)
  V.got = function (lib, fam) { asked.delete(lib + ':' + fam); GEN++; };
  // how a pack's file is brought in: a script tag in the page's head (done(ok) when it ran or failed) — never a fetch: the game opens
  // from the disk (qa/visual/guarda3d.js); the proofs in Node give their own
  V.script = function (file, done) {
    const doc = typeof document !== 'undefined' ? document : null; if (!doc || typeof doc.createElement !== 'function' || !doc.head) { done(false); return; }
    const s = doc.createElement('script'); s.async = true; s.src = file;
    s.onload = () => { s.remove(); done(true); }; s.onerror = () => { s.remove(); done(false); }; doc.head.appendChild(s);
  };
  // (one file at a time: the next asked once the last has run)
  function pump() {
    while (!busy && queue.length) {
      const k = queue.shift(); const [lib, fam] = k.split(':'); if (V.ready(lib, fam)) { asked.delete(k); continue; }
      const P = LIBS[lib](); const f = P && P.packs && P.packs[fam] && P.packs[fam].f; if (!f) { asked.delete(k); continue; }
      busy = k;
      V.script(f, ran => { busy = null; if (!V.ready(lib, fam)) fail(k, f, ran ? 'o arquivo não trouxe o pacote' : 'o arquivo não abriu'); pump(); });
    }
  }
  function fail(k, f, why) { asked.set(k, now() || 1); G.modErr = G.modErr || {}; G.modErr.Pacotes = (G.modErr.Pacotes || 0) + 1; console.error('[Pacotes]', k, why + ':', f); }
  // (for the proofs and the developer: each library's packs — in, asked, failed —, the queue, how many came)
  V.packs = () => { const out = { gen: GEN, busy, queue: queue.slice() };
    for (const lib in LIBS) { const P = LIBS[lib](); const o = out[lib] = {}; if (P && P.packs) for (const fam of Object.keys(P.packs)) { const t = asked.get(lib + ':' + fam); o[fam] = V.ready(lib, fam) ? 'in' : t === undefined ? '-' : t === 0 ? 'pedido' : 'falhou'; } }
    return out; };
  // (every pack of both libraries asked for — the photos before and after, a world opened for all of them; and the early ones a few
  // seconds after the page opens: every inside's, cedo in the index — the decoration's, its own loader asks: G.Dentro3D)
  V.wantAll = () => { let all = true; for (const lib in LIBS) { const P = LIBS[lib](); if (P && P.packs) for (const fam of Object.keys(P.packs)) all = V.pacote(lib, fam) && all; } return all; };
  V.early = lib => { const P = LIBS[lib] && LIBS[lib](); if (P && P.packs) for (const fam of Object.keys(P.packs)) if (P.packs[fam].cedo) V.pacote(lib, fam); };
  if (typeof setTimeout === 'function') setTimeout(() => V.early('movel'), 2500);
  // the packs a world will want (D-1025): a family that is not early says the types of building whose insides draw it (tipos in the
  // index, arte/blender/pacotes.py TIPOS); a world opened with one of them asks for it at once — before the body comes near one, so
  // the first it walks into is drawn by its models, never by the boxes. The world's buildings are read once it is in (the hook runs
  // before they are: its own turn after); nothing of it written. A building of a new type later is asked for when first drawn (pick).
  // Gives the families asked for, 'lib:família'
  V.forWorld = function () {
    const S = G.S; const out = []; if (!S || !S.buildings) return out; const types = new Set(); for (const b of S.buildings.values()) types.add(b.type);
    for (const lib in LIBS) { const P = LIBS[lib](); if (P && P.packs) for (const fam of Object.keys(P.packs).sort()) { const T = P.packs[fam].tipos; if (T && T.some(t => types.has(t))) { V.pacote(lib, fam); out.push(lib + ':' + fam); } } }
    return out;
  };
  if (G.worldHooks) G.worldHooks.push(() => { if (typeof setTimeout === 'function') setTimeout(V.forWorld, 0); });
  // what of the packs a building's yard waits for (D-1027): a piece of a yard is drawn into the street's own chunk, which is drawn again
  // only when its signature changes (Build3D.sig, a building's part by Build3D.shellSig) — a number that changes when the pack of one of
  // its pieces comes in: each piece whose family is not the base, in or not yet. With it in the shell's signature, a yard's pieces may
  // be in the pack of their building's family, as an inside's are, and the base keeps only the leaf of the door. Pure: the page's packs
  V.yardSig = function (yard) {
    let h = 0; if (yard) for (const it of yard) { const f = V.familyOf('movel', it.kind); if (f && f !== 'base') h = (Math.imul(h, 3) + (V.ready('movel', f) ? 2 : 1)) | 0; }
    return h;
  };

  // ------------------------------ the models of the file ------------------------------
  // (kind → the people's tag — 'romano', 'romano~rico' — → its models, by size; made once, from what the files hold — the index's
  // base and the packs in)
  // (made again when a pack comes, GEN: to list the thousand names of the file at every piece asked for was half of what a decoration cost — D-1072)
  let IDX = null, IDXG = -1, IDXM = null;
  function index() {
    const M = G.MESH3D || {}; if (IDX && IDXG === GEN && IDXM === M) return IDX;
    const names = Object.keys(M); IDX = {}; IDXG = GEN; IDXM = M;
    for (const name of names) {
      if (name.slice(0, 6) !== 'movel-' || name.slice(-2) === '@1') continue; const d = M[name]; if (!d || !d.kind) continue;
      const tag = d.civ + (d.var ? '~' + d.var : ''); const k = IDX[d.kind] || (IDX[d.kind] = {}); const l = k[tag] || (k[tag] = []);
      l.push({ name, lod1: M[name + '@1'] ? name + '@1' : name, kind: d.kind, w: d.w, d: d.d, h: d.h, anc: d.anc || [] });
    }
    return IDX;
  }
  V.kinds = () => Object.keys(index());
  // (the tag whose models a people uses for a kind: its own, or the one it borrows — and the rich house's, where there is one)
  function tagOf(kind, civ, vr) {
    const I = index()[kind]; if (!I) return null; const A = (G.MOVEIS && G.MOVEIS.alias && G.MOVEIS.alias[kind]) || {};
    if (vr) { const t = civ + '~' + vr; const o = A[t] || t; if (I[o]) return o; }
    const o = A[civ] || civ; return I[o] ? o : null;
  }
  // the model that fits a piece of the plan — { name, lod1, e, rot (a quarter turn: the model's width along the piece's depth),
  // sx, sy, sz (its stretch, in the model's own axes) } — or null. vr: the rich house's ('rico'), if its people has one
  V.pick = function (kind, civ, w, d, h, vr) {
    if (!V.pacote('movel', V.familyOf('movel', kind))) return null; // (its pack not in yet: asked for; the piece drawn as before till it comes)
    const t = tagOf(kind, civ, vr); if (!t) return null; const L = index()[kind][t]; let best = null, bs = 1e9;
    const lo = V.FIT[0], hi = V.FIT[1];
    for (const e of L) for (const rot of [0, 1]) {
      const sx = (rot ? d : w) / e.w, sz = (rot ? w : d) / e.d, sy = h > 0 ? h / e.h : 1;
      if (sx < lo || sx > hi || sz < lo || sz > hi || sy < lo || sy > hi) continue;
      const s = Math.abs(Math.log(sx)) + Math.abs(Math.log(sz)) + Math.abs(Math.log(sy)) + rot * 0.05;
      if (s < bs) { bs = s; best = { name: e.name, lod1: e.lod1, e, rot, sx, sy, sz }; }
    }
    return best;
  };
  // (how high a picked model stands over its foot, stretched as it is: the top of its box)
  V.top = p => { const d = G.MESH3D && G.MESH3D[p.name]; return d ? d.box[4] * p.sy : 0; };
  // is there a model for this kind of piece, for this people, at this size?
  V.has = (kind, civ, w, d, h) => !!V.pick(kind, civ, w, d, h);
  // the model's geometry (the whole of it: its parts are its groups), at a level of detail — or null
  V.geo = function (kind, civ, w, d, lod, h) { const p = V.pick(kind, civ, w, d, h); return p && G.Mesh3D ? G.Mesh3D.geo(lod ? p.lod1 : p.name) : null; };
  // where things may rest on the piece, in its own frame (a across, n out of its front, y up from its foot): [{ k: 'tampo' |
  // 'prateleira' | 'gancho' | 'nicho' | 'chamine', x, y, z, w, d }] — the model's own, turned and stretched as the piece is
  V.anchors = function (kind, civ, w, d, h, vr) {
    const p = V.pick(kind, civ, w, d, h, vr); return p ? V.anchorsOf(p) : [];
  };
  V.anchorsOf = p => p.e.anc.map(q => {
    const x = q.x * p.sx, z = q.z * p.sz, y = q.y * p.sy;
    return p.rot ? { k: q.k, x: z, y, z: -x, w: q.d * p.sz, d: q.w * p.sx } : { k: q.k, x, y, z, w: q.w * p.sx, d: q.d * p.sz };
  });

  // ------------------------------ what a building's pieces are made of ------------------------------
  const PAL = () => (G.Arch && G.Arch.PAL) || {};
  const rgb = c => (typeof c === 'string' ? G.hex2rgb(c) : c);
  // (a colour calmed: the palette's paint as a worn piece of furniture has it — less saturated, a little darker)
  const calm = (c, s, v) => { c = rgb(c); const l = c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11; return [0, 1, 2].map(k => G.clamp((l + (c[k] - l) * s) * v, 0, 255)); };
  const mul = (c, f) => [c[0] * f, c[1] * f, c[2] * f];
  // the woods of each people (the piece's, and its second: the darker rails and the inlay) — BIBLIA §2.2, wood 22–36°
  V.WOOD = { classico: [[122, 88, 58], [88, 62, 42]], romano: [[130, 86, 54], [84, 52, 34]], grego: [[150, 116, 78], [100, 74, 50]],
    egipcio: [[172, 130, 86], [64, 48, 36]], nordico: [[112, 84, 58], [72, 54, 38]], asteca: [[138, 96, 62], [94, 64, 42]] };
  // (the paint of each people: the Greek's blue, the Roman's red, the Egyptian's green and red, the Aztec's red and turquoise)
  V.PAINT = { classico: ['#8a4a2a'], romano: ['#8e2f2f', '#b0782a'], grego: ['#3f6fb0', '#b8452f'], egipcio: ['#2f8f8a', '#b8452f'], nordico: ['#a23c2a'], asteca: ['#b33a2a', '#2fae8f'] };
  // (and what a poor house paints with: the earth's red and yellow, the soot of its own lamp. A blue, a green are ground from the copper's stone — of a house with means, whose people has it — V.tintas: a building's paints; V.tinta: the one of a piece —: L-2959g)
  V.TERRA = { classico: ['#8a4a2a'], romano: ['#8a3f2c', '#a37430'], grego: ['#9a4a30', '#3c322a'], egipcio: ['#8c4028', '#a0783a'], nordico: ['#7e3a28'], asteca: ['#8e3c28', '#40322a'] };
  const fria = c => { c = rgb(c); return Math.max(c[1], c[2]) > c[0]; };
  V.tintas = look => { const E = V.TERRA[look.civ] || V.TERRA.classico; if (!(look.rico >= 1)) return E; const L = (V.PAINT[look.civ] || V.PAINT.classico).filter(c => look.cobre !== false || !fria(c)); return L.length ? L : E; };
  V.tinta = (look, k) => { const L = V.tintas(look), pode = look.rico >= 1; return calm(L[Math.floor(k * L.length) % L.length], pode ? 0.8 : 0.66, pode ? 0.9 : 0.94); }; // (a poor house's, worn half off)
  V.CLAY = { classico: [176, 102, 66], romano: [178, 96, 60], grego: [186, 108, 66], egipcio: [168, 112, 72], nordico: [150, 96, 66], asteca: [162, 86, 58] };
  V.CRU = [146, 122, 94]; // (mud dried in the sun: what a people without the potter's art has for its jars — every people's walls and hearths are of it, D-1498)
  V.DRINK = { classico: [70, 26, 26], romano: [64, 22, 26], grego: [60, 20, 28], egipcio: [104, 64, 26], nordico: [98, 60, 24], asteca: [206, 198, 176] };
  // (the patterns of the stack each part is drawn with — Build3D.PAT —, by what it turned out to be)
  const PATK = { madeira: 'jamb', madeira2: 'beam', pintura: 'painted', ferro: 'iron', bronze: 'iron', vime: 'wicker', pano: 'linen', la: 'wool', pele: 'fur',
    couro: 'leather', palha: 'esteira', /* (the plaited rush, its own picture: of the willow basket's, black between its stakes, a mat was a blind of gold — L-2959s) */ barro: 'mud', pedra: 'ashlar', marmore: 'marble', reboco: 'plaster', liquido: 0, brasa: 0 };
  const STONE = { egipcio: 'sandstone', asteca: 'tezontle', nordico: 'rock' };
  const RENDER = { egipcio: 'mud', asteca: 'stucco', grego: 'whitewash' };

  // how rich the house of a piece is now (D-660: the wealth that shows inside is today's): 0 poor, 1 middling, 2 rich — the one account of it,
  // the decoration's (G.Atmos.rich, D-741, D-1184): a dwelling by its own coins, a tavern by its keeper's, a seat rich, and a building
  // nobody's purse keeps, middling. It used to weigh the ground of those by the town's portrait of the day, which no save keeps: their
  // furniture was poor in a world just opened and changed as the portrait came back (L-2259). Only read
  V.rico = b => (G.Atmos && G.Atmos.rich ? G.Atmos.rich(b) : 1);
  // the look of a building's furniture: its people, what it has of each material, how rich it is, its id — read from the
  // world, never written; its signature (sig) says when what the inside shows has changed
  V.look = function (b) {
    const S = G.S; const st = b.style || ((G.Fac && G.Fac.ofSet ? G.Fac.ofSet(b.set) : null) || {}).civ || 'classico';
    const civ = V.WOOD[st] ? st : 'classico';
    const f = G.Fac && G.Fac.ofSet ? G.Fac.ofSet(b.set) : null; const fid = f ? f.id : 0; const arts = f && f.tech ? f.tech.known : null; const O = G.Origem;
    const ok = m => (O && O.matOK ? !!O.matOK(fid, m, arts) : true);
    const metal = ok('ferro') ? 'ferro' : ok('bronze') ? 'bronze' : null;
    const T = O && O.pano ? O.pano(fid) : null, weave = !!T, fibra = T ? T.fibra : null; // (the people's cloth, as its clothes and its sails are of it: none, and the pieces are of hides — D-1063)
    const r = V.rico(b), comum = !!(G.BDEF && G.BDEF[b.type] && G.BDEF[b.type].housing) && !b.elite;
    const out = { civ, metal, bronze: ok('bronze'), couro: ok('couro'), barro: ok('barro'), weave, fibra, rico: r, id: b.id | 0 };
    out.cobre = !comum || !O || !!O.had(fid, 'cobre') || out.bronze; // (the blue and the green of the paint: of the copper's stone, L-2959g)
    // (marble is of the palace, the temple, the merchant house: a common house that did well has its own stone, whatever its step — D-1226, D-1502)
    out.marmore = r >= 2 && !comum ? 1 : 0;
    // (and the packs come so far: one more in, and what is drawn of an inside is made again — its pieces by their models, D-1022)
    out.sig = [civ, metal || '-', out.bronze ? 1 : 0, out.couro ? 1 : 0, out.barro ? 1 : 0, fibra || '-', r, 'p' + GEN].join('|'); if (out.marmore) out.sig += '|m'; if (!out.cobre) out.sig += '|t';
    return out;
  };
  // (a number of the piece, the same at every look: its building and its own key — the wood's tone, the paint's choice)
  const hv = (look, k, n) => G.hash(look.id * 7919 + (k | 0) * 131 + n);
  // the cloth of a building's people, for whoever draws a thing of it — a sheet, a blanket, a rug, a hanging —: its thread undyed and its
  // weave's picture (fio), and a dye as deep as the thread takes it (tinto; twice: the figures of a rug, of thread dipped twice)
  const FIO = { la: [206, 192, 164], linho: [226, 217, 196], algodao: [240, 235, 222] };
  V.fio = look => (look.fibra === 'la' && look.civ === 'nordico' ? [170, 152, 126] : FIO[look.fibra] || FIO.la);
  V.trama = look => (look.fibra === 'linho' || look.fibra === 'algodao' ? 'linen' : 'wool');
  V.tinto = function (look, c, twice) { const F = G.Origem && G.Origem.FIBRA && G.Origem.FIBRA[look.fibra]; const k = Math.min(1, (F ? F.tinge : 1) * (twice ? 1.7 : 1)), u = V.fio(look); return u.map((x, i) => x + (c[i] - x) * k); };
  // what one part of a model is drawn as, for a building's look and a piece's key: { c: [r, g, b] (0–255, before the house's soot),
  // p: the pattern's name — or null where the part is not drawn at all (no part is, now: a piece is whole in what its people has, D-1498)
  V.paint = function (part, look, k) {
    const civ = look.civ, P = PAL()[civ] || {}; const W = V.WOOD[civ]; const tone = 0.9 + hv(look, k, 1) * 0.18;
    switch (part) {
      case 'madeira': return { c: mul(W[0], tone), p: PATK.madeira };
      case 'madeira2': return { c: mul(W[1], 0.94 + hv(look, k, 2) * 0.12), p: PATK.madeira2 };
      case 'pintura': return { c: V.tinta(look, hv(look, 0, 3)), p: PATK.pintura };
      case 'ferro': return look.metal === 'ferro' ? { c: [60, 58, 56], p: PATK.ferro } : look.metal === 'bronze' ? { c: [150, 108, 56], p: PATK.bronze } : { c: [138, 112, 74], p: PATK.vime };
      case 'bronze': return look.bronze ? { c: [158, 114, 58], p: PATK.bronze } : look.metal === 'ferro' ? { c: [62, 60, 58], p: PATK.ferro } : { c: mul(W[1], 1.05), p: PATK.madeira2 };
      case 'pano': return look.weave ? { c: look.rico >= 2 && civ !== 'nordico' ? V.tinto(look, calm((V.PAINT[civ] || ['#8a4a2a'])[0], 0.55, 1.35)) : V.fio(look), p: V.trama(look) }
        : { c: [150, 116, 82], p: PATK.pele };
      case 'pano2': return look.weave ? { c: look.rico >= 1 ? V.tinto(look, calm((V.PAINT[civ] || ['#8a4a2a'])[(look.id | 0) % (V.PAINT[civ] || [0]).length], 0.7, 0.95), true) : civ === 'nordico' ? [104, 96, 84] : mul(V.fio(look), 0.72), p: V.trama(look) }
        : { c: [128, 96, 66], p: PATK.pele };
      case 'couro': return look.couro ? { c: [118, 80, 50], p: PATK.couro } : { c: [170, 150, 108], p: PATK.palha };
      case 'palha': return { c: civ === 'egipcio' ? [172, 154, 112] : civ === 'asteca' ? [176, 156, 110] : [180, 160, 118], p: PATK.palha };
      // (never undrawn: the jar gone, its lid, its ring of straw and its drink hung in the air of every house of a young people — L-2908)
      case 'barro': return look.barro ? { c: V.CLAY[civ], p: PATK.barro } : { c: mul(V.CRU, tone), p: PATK.barro };
      case 'pedra': { const rich = look.marmore && (civ === 'romano' || civ === 'grego' || civ === 'classico'); return { c: rich ? [228, 222, 208] : rgb((P.base && P.base[2]) || '#a09a8e'), p: rich ? PATK.marmore : STONE[civ] || PATK.pedra }; }
      case 'reboco': return { c: calm(P.wr || '#d2c19e', 0.9, 0.97), p: RENDER[civ] || PATK.reboco };
      case 'corda': return { c: [126, 110, 86], p: 'rope' }; // (bast, tow, a withe's bark: grey and dull)
      case 'liquido': return { c: V.DRINK[civ], p: PATK.liquido };
      case 'brasa': return { c: [92, 86, 80], p: PATK.brasa }; // (coals gone out, under their ash: the live ones are drawn over them while something burns there, FX3D — painted live, every hearth of the world burnt at every hour)
    }
    return { c: W[0], p: PATK.madeira };
  };

  // ------------------------------ the shapes the 3D puts, a part at a time ------------------------------
  // (a part of a model as the inside's material reads it: the model's own points, normals, uv and the light it gives itself in
  // its colours — G.Mesh3D.part —, and the pattern every point of it is drawn with: aP. Made once a part and a pattern, shared)
  const partGeos = new Map();
  V.partGeo = function (name, part, pat) {
    const key = name + '/' + part + '/' + pat; let g = partGeos.get(key); if (g) return g;
    const M3 = G.Mesh3D; const base = M3 && M3.part(name, part); if (!base) return null;
    const THREE = (G.Realm && G.Realm.three && G.Realm.three()) || window.THREE;
    g = new THREE.BufferGeometry(); for (const k in base.attributes) g.setAttribute(k, base.attributes[k]); g.setIndex(base.index);
    const n = base.attributes.position.count; g.setAttribute('aP', new THREE.BufferAttribute(new Float32Array(n).fill(pat), 1));
    g.boundingSphere = base.boundingSphere; if (!g.boundingSphere) g.computeBoundingSphere();
    partGeos.set(key, g); return g;
  };
  V.parts = name => (G.Mesh3D ? G.Mesh3D.parts(name) : []);
  V.tris = name => { const d = G.MESH3D && G.MESH3D[name]; return d ? d.t : 0; };

  // ------------------------------ its own proof ------------------------------
  // every model of the file read back: its kind and size said, its parts of the vocabulary, inside its rectangle and on its
  // floor, its middle level a third of it or less, within its budget (V.BUDGET: the hero pieces more), its anchors within it; and
  // every people with a model of every kind the file has (its own or the one it borrows)
  // (the near level of a piece ≤ 1,500 triangles, a hero's ≤ 3,000; the middle one ≤ 45 % of it — or ≤ 260, a small piece's: D-715)
  V.BUDGET = { peca: 1500, heroi: 3000, meio: 0.45, meioMin: 260 };
  // (of a house, D-1542: the loom, the bed that is an altar)
  V.HERO = { 'balcao-alvenaria': 1, lareira: 1, 'fogo-comprido': 1, pipas: 1, cama: 1, 'cama-casal': 1, lar: 1, tear: 1, 'cama-altar': 1 };
  V.check = function () {
    const bad = []; const M = G.MESH3D || {}; const I = index();
    for (const kind in I) for (const tag in I[kind]) for (const e of I[kind][tag]) {
      const d = M[e.name], d1 = M[e.lod1]; if (!d) { bad.push(`${e.name}: sem dados`); continue; }
      for (const p of d.parts) if (V.PARTS.indexOf(p[0]) < 0) bad.push(`${e.name}: a parte ${p[0]} não é do vocabulário`);
      const b = d.box, t = 0.005;
      if (b[0] < -e.w / 2 - t || b[3] > e.w / 2 + t || b[2] < -e.d / 2 - t || b[5] > e.d / 2 + t) bad.push(`${e.name}: fora do seu retângulo (${b.map(v => v.toFixed(2)).join(' ')})`);
      if (b[1] < -t) bad.push(`${e.name}: abaixo do chão (${b[1].toFixed(3)} m)`);
      const lim = V.HERO[kind] ? V.BUDGET.heroi : V.BUDGET.peca; if (d.t > lim) bad.push(`${e.name}: ${d.t} triângulos (orçamento ${lim})`);
      if (e.lod1 === e.name) bad.push(`${e.name}: sem o nível do meio`);
      else if (d1 && d1.t > Math.max(d.t * V.BUDGET.meio, V.BUDGET.meioMin)) bad.push(`${e.name}: o nível do meio com ${d1.t} de ${d.t} triângulos (≤ ${Math.round(V.BUDGET.meio * 100)} %, ou ${V.BUDGET.meioMin})`);
      for (const a of e.anc) if (Math.abs(a.x) > e.w / 2 + t || Math.abs(a.z) > e.d / 2 + t || a.y < -t) bad.push(`${e.name}: a âncora ${a.k} fora da peça`);
    }
    const civs = Object.keys(V.WOOD);
    for (const kind in I) for (const c of civs) if (!tagOf(kind, c)) bad.push(`${kind}: o povo ${c} sem modelo`);
    return bad;
  };
  // (nothing of a world is kept here: the index and the shapes are the file's — the same for every world)
})(window.G = window.G || {});
