'use strict';
// ============================================================
//  Dentro3D: what a building shows inside, only seen (the interiors
//  2.0, D-651; the front P5 — planos/interiores-2-contrato.md, D-740
//  to D-749). The rule above all (the owner, 23/11/2026): every thing
//  shown has its cause, never a draw — what the building has, said by
//  G.Atmos.within (the drink of its book in the jars on its shelves,
//  the food of its store hung from the pegs and the beams and laid on
//  its counter, the cup and the plate of who sits at its tables, the
//  pot on the fire that cooks, the cloth of a people that weaves, the
//  lamp lit by someone awake in the dark, the marks of its years).
//  Each thing rests on its piece — on the tops, the shelves, the
//  ledges the furniture's model says (G.Movel3D anchors) —, hangs from
//  a peg in a wall clear of windows and doors or from the joists of a
//  floor above, lies on the floor beside a piece against a wall —
//  never in the way of anyone (the corridor, the doors, the stairs,
//  the places where one stands to use a piece: the plan's), never in
//  a piece, never out of the lot. Where and which of the true ways is
//  the building's id (G.hash), never a chance.
//   · D.plan(b, p): the things and their causes, in the lot's frame
//     (pure: the plan and the world in, the list out; kept a building
//     while the cause is the same — its signature, D.sig);
//   · D.fontes(b): the lamps and the candles lit among them (G.Luz3D
//     bakes their light into the inside's: P1);
//   · D.draw(o, grp, meshes): the things of an inside open, a mesh a
//     thing's part (instances), into the furniture's group; D.step(o)
//     draws them again only when their cause changes;
//   · D.builder(uso, fn), D.oficio(oficio, fn): what each use and each
//     trade puts inside, a wave's in a file of its own, with the kit of
//     the ways of putting things (D.KIT) — the interiors 3, F7 (D-1010;
//     the manual: planos/interiores-3-decoracao.md).
//  Nothing here touches the world, nor draws on any chance.
// ============================================================
(function (G) {
  const D = G.Dentro3D = {};
  const TAU = Math.PI * 2, HALF = Math.PI / 2, EPS = 1e-6;
  const FLOOR_UP = 0.012; // (the floor a hair over the plinth's top — Build3D's: what stands on it stands on that)
  // (a thing's model: the dishes and the drinks by their own names — 'comida-<prato>', 'bebida-<bebida>', D-748 —, the rest 'deco-<coisa>')
  const NAME = k => (k.startsWith('comida-') || k.startsWith('bebida-') ? k : 'deco-' + k);
  // ---- the models of the things, in packs by family (the front X: F8, D-1020, D-1022): the index — js/decomesh.js, G.DECO.of — says
  // which pack holds each; a thing whose pack is not in yet is not there (the inside drawn without it), its pack asked for by the
  // loader of the furniture's (G.Movel3D.pacote), and when it comes the look's signature tells and the inside is drawn again
  // (and a thing that is another library's (D-1102): 'nb:<povo>/<modelo>', a small thing of a noble pack; 'it:<tipo.material>', a thing of the
  // catalogue of the hands — a spear, a shield —, in the shape the people carry it: G.ItemArt)
  const FORA = new Map(); let foraG = -1;
  function deFora(k) {
    const N = G.Nobre3D, IA = G.ItemArt; const g = N && N.gen ? N.gen() : 0; if (g !== foraG) { foraG = g; for (const q of [...FORA.keys()]) if (q[0] === 'n') FORA.delete(q); } let m = FORA.get(k); if (m) return m;
    if (k[0] === 'n') { const [povo, nome] = k.slice(3).split('/'); const M = N && N.modelo ? N.modelo(povo, nome) : null; if (!M) return null; const B = M.box; m = { kind: k, w: B[3] - B[0], h: B[4] - B[1], d: B[5] - B[2], o: [-(B[0] + B[3]) / 2, -B[1], -(B[2] + B[5]) / 2], anc: [], nobre: [povo, nome] }; }
    else { const vira = k.endsWith('^'), ik = vira ? k.slice(3, -1) : k.slice(3), q = IA && IA.info ? IA.info(ik) : null; if (!q) return null; m = { kind: k, w: q.hi[0] - q.lo[0], h: q.hi[1] - q.lo[1], d: q.hi[2] - q.lo[2], o: [-(q.lo[0] + q.hi[0]) / 2, -q.lo[1], -(q.lo[2] + q.hi[2]) / 2], anc: [], item: ik }; if (vira) { m.vira = m.d > m.w * 1.5 ? 1 : 2; m.o = [m.o[0] * (m.vira === 1 ? 1 : -1), q.hi[1], m.o[2] * (m.vira === 1 ? -1 : 1)]; } // (^: head down, turned about the wall's normal)
      if (k[1] === 's') m.sombra = m.d > m.w * 1.5 ? 1 : 2; }
    FORA.set(k, m); return m;
  }
  const deOutra = k => k[2] === ':' && (k[0] === 'n' || k[0] === 'i');
  const MESH = k => { const m = G.MESH3D ? G.MESH3D[NAME(k)] : null; if (m || !G.DECO || !G.DECO.of || !G.Movel3D || !G.Movel3D.pacote) return m || null;
    G.Movel3D.pacote('deco', G.DECO.of[k]); return null; };
  const COISA = k => (deOutra(k) ? deFora(k) : MESH(k)); // (any thing's measure, whatever library it is of)
  D.has = k => !!COISA(k);
  D.medida = COISA; // (a thing's size and anchors, whatever library it is of: for the proofs, for a builder)
  // ask for a pack of the things — a family of the index —: true when it is in; and is it in
  D.want = fam => !!(G.Movel3D && G.Movel3D.pacote && G.Movel3D.pacote('deco', fam));
  D.ready = fam => !!(G.Movel3D && G.Movel3D.ready && G.Movel3D.ready('deco', fam));
  // (the early ones — every inside's: cedo in the index — a few seconds after the page opens)
  if (typeof setTimeout === 'function') setTimeout(() => { if (G.Movel3D && G.Movel3D.early) G.Movel3D.early('deco'); }, 2500);
  // (a number of the building, the same at every look: which of the true ways)
  const hv = (b, k) => G.hash(Math.imul((b.id | 0) + 101, 7919) + (k | 0) * 131 + 17);
  const r3 = x => Math.round(x * 1000) / 1000;

  // ------------------------------ the plan's frame ------------------------------
  // (a piece's frame to the lot's: a across its front, n out of it — as Build3D lays it)
  const frame = it => { const c = Math.cos(it.ry || 0), s = Math.sin(it.ry || 0); return (a, n) => [it.x + a * c + n * s, it.z - a * s + n * c]; };
  const lvOf = (p, lv) => p.levels.find(q => q.lv === lv) || null;
  const cellAt = (p, lv, x, z) => { const g = p.grid; const lg = g && g.lv[lv]; if (!lg) return 0; const i = Math.floor(x / g.cs), j = Math.floor(z / g.cs); return i < 0 || j < 0 || i >= g.n || j >= g.n ? 0 : lg[j * g.n + i]; };
  const inR = (r, x, z, m) => x > r[0] - (m || 0) && x < r[2] + (m || 0) && z > r[1] - (m || 0) && z < r[3] + (m || 0);
  const ovR = (a, c, m) => a[0] < c[2] + (m || 0) && c[0] < a[2] + (m || 0) && a[1] < c[3] + (m || 0) && c[1] < a[3] + (m || 0);
  // the rectangles a storey keeps clear (the lot's frame): the doors' ways in, the stairs and their feet and tops, the corridor the
  // plan grows from the door (the aisle's strips, D-721), its zones — the plan's own keepClear (P3), turned to the lot — and where one
  // stands to use each piece (its spots off the piece: half a metre square)
  const clears = new WeakMap();
  D.clear = function (p, lv) {
    let m = clears.get(p); if (!m) clears.set(p, m = new Map()); let out = m.get(lv); if (out) return out; out = [];
    const In = G.Interiors, P0 = p._P, s = p.side, L = p.lot ? p.lot.w : 0;
    const loc = r => { const a = In.toLoc(s, L, r[0], r[1]), c = In.toLoc(s, L, r[2], r[3]); return [Math.min(a[0], c[0]), Math.min(a[1], c[1]), Math.max(a[0], c[0]), Math.max(a[1], c[1])]; };
    if (p.zones) for (const z of p.zones) { if (z.lv === lv) out.push(z.r.slice()); }
    if (P0 && P0.keepClear) for (const r of P0.keepClear(lv)) out.push(loc(r));
    else for (const st of p.stairs) { if (st.lv0 === lv || st.lv1 === lv) out.push(st.r.slice()); }
    for (const it of p.items) if (it.lv === lv) for (const sp of it.spots || []) if (!sp.on) out.push([sp.x - 0.28, sp.z - 0.28, sp.x + 0.28, sp.z + 0.28]);
    m.set(lv, out); return out;
  };
  // the rectangles of the pieces of a storey (an L in its parts)
  const rectsOf = it => (it.parts && it.parts.length ? it.parts : [it.r]);
  // is a rectangle of floor free for a thing that stands on it: all of it over the storey's floor, clear of every piece and of what
  // the storey keeps clear
  // (the pieces' rectangles of each storey listed once a plan, and asked before the cells: thousands of places are tried — D-1072)
  const PECAS = new WeakMap();
  const pecasDe = (p, lv) => { let m = PECAS.get(p); if (!m) PECAS.set(p, m = new Map()); let out = m.get(lv); if (!out) { out = []; for (const it of p.items) if (it.lv === lv) for (const q of rectsOf(it)) out.push(q); m.set(lv, out); } return out; };
  function floorFree(p, lv, r) {
    const C = G.Interiors.CELL; const A = pecasDe(p, lv), B = D.clear(p, lv);
    for (let k = 0; k < A.length; k++) if (ovR(A[k], r, 0.02)) return false;
    for (let k = 0; k < B.length; k++) if (ovR(B[k], r, -0.01)) return false;
    for (let z = r[1] + 0.04; z < r[3]; z += 0.12) for (let x = r[0] + 0.04; x < r[2]; x += 0.12) { if (cellAt(p, lv, x, z) !== C.FLOOR) return false; }
    return cellAt(p, lv, r[2] - 0.04, r[3] - 0.04) === C.FLOOR;
  }
  // (how high a piece stands over its foot, drawn as it is: its model's top, or its rectangle's height)
  // (each piece's asked once for a look — the look of one drawing, made for it —, and the runs of its walls below: every thing put on a
  // wall asked them of every piece of the storey again, a tenth of a second in a palace, D-1072)
  const VISTO = new WeakMap(); const visto = look => { let m = VISTO.get(look); if (!m) VISTO.set(look, m = { pick: new Map(), runs: new Map() }); return m; };
  const pickOf = (it, look) => { if (!look || !G.Movel3D || !G.MESH3D) return null; const m = visto(look).pick; let q = m.get(it); if (q === undefined) m.set(it, q = G.Movel3D.pick(it.kind, look.civ, it.w, it.d, it.h, look.rico >= 2 ? 'rico' : '')); return q; };
  const topOf = (it, look) => { const mv = pickOf(it, look); return mv ? G.Movel3D.top(mv) : it.h; };

  // ------------------------------ the walls: where a thing may hang ------------------------------
  // the runs of a storey's walls a thing may be put on between y0 and y1 over the floor: for each face of a wall into a room (both
  // faces of a wall between two), the stretches clear of its openings — a window only where it is between those heights, a door
  // always — and of every piece standing against it taller than y0, and of the stairs along it: [{ x, z (the face at its start),
  // tx, tz (along it), nx, nz (into the room), s0, s1 (the stretch, along it), wall }]
  function runs(p, lv, y0, y1, look, parte) {
    if (!look) return runsOf(p, lv, y0, y1, look, parte); const m = visto(look).runs, k = `${lv}|${y0}|${y1}${parte ? '|parte' : ''}`; let q = m.get(k); if (!q || q.p !== p) m.set(k, q = { p, R: runsOf(p, lv, y0, y1, look, parte) }); return q.R; // (read, never changed)
  }
  function runsOf(p, lv, y0, y1, look, parte) {
    const C = G.Interiors.CELL; const out = []; const l = lvOf(p, lv); if (!l) return out;
    // (what is before a wall, a span off its face. A cell is a quarter metre: before a wall whose face falls early in its own, a span off is the wall's cell still, and the whole
    // wall was taken for one with no room to it, nothing ever hung there — in a small house, three walls of four. In a house with a picture, D-1493, it is asked half a cell
    // farther then; the others wait for whoever dresses them again: L-2904m)
    const diante = (x, z, nx, nz) => { const c = cellAt(p, lv, x, z); return c === C.WALL && p.quadro ? cellAt(p, lv, x + nx * 0.15, z + nz * 0.15) : c; };
    for (const w of p.walls) {
      if (w.lv !== lv || w.kind === 'colunata' || w.kind === 'ruina' || (w.h || 0) < y1 + 0.05) continue;
      const len = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]); if (len < 0.6) continue; const tx = (w.b[0] - w.a[0]) / len, tz = (w.b[1] - w.a[1]) / len;
      for (const sg of [1, -1]) {
        const nx = -tz * sg, nz = tx * sg; const mx = (w.a[0] + w.b[0]) / 2 + nx * (w.t / 2 + 0.15), mz = (w.a[1] + w.b[1]) / 2 + nz * (w.t / 2 + 0.15);
        const c = diante(mx, mz, nx, nz); if (c !== C.FLOOR && c !== C.SOLID && c !== C.LOW) continue;
        const fx = w.a[0] + nx * w.t / 2, fz = w.a[1] + nz * w.t / 2; const cut = [];
        for (const h of p.holes) { if (h.wall !== w.id) continue; const hy0 = h.sill || 0, hy1 = hy0 + h.h; if (h.door < 0 && (hy1 < y0 - 0.05 || hy0 > y1 + 0.05)) continue; cut.push([h.at - h.w / 2 - 0.14, h.at + h.w / 2 + 0.14]); }
        const near = (r, gap) => { // (a rectangle against this face: its stretch along it)
          const cs = [[r[0], r[1]], [r[2], r[1]], [r[2], r[3]], [r[0], r[3]]].map(q => [(q[0] - fx) * tx + (q[1] - fz) * tz, (q[0] - fx) * nx + (q[1] - fz) * nz]);
          const dn = Math.min(...cs.map(q => q[1])); if (dn > gap || Math.max(...cs.map(q => q[1])) < -0.05) return null;
          return [Math.min(...cs.map(q => q[0])), Math.max(...cs.map(q => q[0]))];
        };
        for (const it of p.items) if (it.lv === lv && (it.fire || (it.y || 0) + topOf(it, look) > y0 - 0.05)) for (const r of rectsOf(it)) { const q = near(r, it.fire ? 0.6 : 0.35); if (q) cut.push([q[0] - (it.fire ? 0.25 : 0.08), q[1] + (it.fire ? 0.25 : 0.08)]); }
        for (const st of p.stairs) if (st.lv0 === lv || st.lv1 === lv) { const q = near(st.r, 0.4); if (q) cut.push([q[0] - 0.15, q[1] + 0.15]); }
        // (the face's own ends: the corners of the room, where another wall stands)
        let free = [[w.t / 2 + 0.12, len - w.t / 2 - 0.12]];
        for (const [a, c2] of cut) { const nf = []; for (const [s0, s1] of free) { if (c2 <= s0 || a >= s1) { nf.push([s0, s1]); continue; } if (a > s0) nf.push([s0, a]); if (c2 < s1) nf.push([c2, s1]); } free = nf; }
        for (const [s0, s1] of free) if (s1 - s0 > 0.2) {
          // (the face over the storey's floor all along: no wall standing in front of it — the corner of another room)
          // (parte: and a long face is not lost whole for one bad point in it: its good stretches, for who asks for them — the lamps of a long portico, which had half its length dark: L-2349p)
          const poe = (a, c) => out.push({ x: fx, z: fz, tx, tz, nx, nz, s0: a, s1: c, wall: w.id, outer: !!w.outer }); let ok = true, a0 = s0; for (let s = s0; s <= s1 && (ok || parte); s += 0.25) { const c2 = diante(fx + tx * s + nx * 0.14, fz + tz * s + nz * 0.14, nx, nz); if (c2 === C.WALL || c2 === C.OUT || c2 === C.VOID) { ok = false; if (parte && s - 0.25 - a0 > 0.6) poe(a0, s - 0.25); a0 = s + 0.25; } }
          if (ok) poe(s0, s1); else if (parte && s1 - a0 > 0.6) poe(a0, s1);
        }
      }
    }
    return out;
  }
  // (the height of what is over a point of a storey: the floor of a storey above that covers it, or the roof's eaves — for what
  // hangs from the joists; Infinity where nothing is near enough to hang from)
  function ceilAt(p, l, x, z) {
    let y = p.shell && Number.isFinite(p.shell.eave) ? p.shell.eave : Infinity;
    for (const q of p.levels) { if (q.y <= l.y + 0.5) continue; const A = q.areas || [q.area]; if (A.some(r => r && inR(r, x, z, -0.05))) y = Math.min(y, q.y); }
    return y;
  }

  // ------------------------------ the things, placed ------------------------------
  // a thing: { k (its model: deco-<k>), x, y, z (the lot's frame: y over the plinth's top), ry, s: [sx, sy, sz], lv, on (what it rests
  // on: 'tampo', 'prateleira', 'chao', 'parede', 'teto', 'canto'), it (the piece's id, when on one), key (its place, the same at every
  // look), why (its cause), c: { part: [r, g, b] } (the colours that are the thing's own: the dish, the drink, what fills a basket) }
  function Ctx(b, p, W, look, near) {
    const out = []; const ctx = { b, p, W, look, near, out, used: new Map(), wall: [] };
    // (the walls' things never one over the other: what hangs on a peg, the marks, the lamps on their shelves, the hanging cloth —
    // a stretch of a face between two heights each, at its point of the face)
    // (in a house whose picture the door shows, the wall one faces is the picture's, whole — its people's piece, their own wall, the trade's sign —: a banner went over the middle of what was left of it, a torch in the middle
    // of that: what a house is decorated with hangs on its other walls — plan.quadro.fundo, L-2929f)
    const F0 = ctx.p.quadro && ctx.p.quadro.fundo, y00 = F0 ? lvOf(ctx.p, ctx.p.quadro.lv).y : 0, doQuadro = ctx.doQuadro = (x, z, y0, y1) => !!F0 && inR(F0.r, x, z, 0.1) && y0 < y00 + F0.y1 && y1 > y00 + F0.y;
    ctx.wallFree = (x, z, w, y0, y1) => !doQuadro(x, z, y0, y1) && !ctx.wall.some(q => Math.hypot(q.x - x, q.z - z) < (q.w + w) / 2 + 0.05 && q.y0 < y1 + 0.03 && y0 < q.y1 + 0.03);
    ctx.wallTake = (x, z, w, y0, y1) => { ctx.wall.push({ x, z, w, y0, y1 }); };
    // (a thing at a point of a piece's frame, facing as the piece does, ry more)
    ctx.put = function (k, x, y, z, ry, o) { const m = COISA(k); if (!m) return null; const t = Object.assign({ k, x: r3(x), y: r3(y), z: r3(z), ry: r3(ry || 0), s: [1, 1, 1], lv: 0, on: 'chao', it: null, key: '', why: '', c: null }, o || {}); out.push(t); return t; };
    return ctx;
  }
  // (a row of things along a surface of a piece — a shelf, a top —, from one end, each with its gap; what does not fit is given back)
  // (small things of one kind — the cups — in two rows where the surface is deep enough for them: the back row, then the front one a
  // half step along, each turned a little its own way by the id; the place taken along a shelf is kept for the next row of things)
  function pack(ctx, it, a, list, o) {
    const fr = frame(it); const left = []; const x0 = a.x - a.w / 2 + 0.03 + (o && o.from || 0) + (ctx.used.get(a) || 0); const end = a.x + a.w / 2 - 0.02; const room = o && Number.isFinite(o.room) ? o.room : 9;
    const cur = [x0, x0]; let row = 0;
    for (const q of list) {
      const m = COISA(q.k); if (!m) continue; const w = m.w * (q.sc || 1), dd = m.d * (q.sc || 1), h = m.h * (q.sc || 1);
      const two = q.two && dd * 2 + 0.03 <= a.d; const r = two ? row : 0; const at = two && r === 1 && cur[1] === x0 ? x0 + w * 0.5 : cur[r];
      if (h > room || dd > a.d + 0.06 || at + w > end) { left.push(q); continue; }
      const ac = at + w / 2; const nOff = q.n !== undefined ? q.n : two ? (r ? 1 : -1) * (a.d / 2 - dd / 2 - 0.01) : 0; const P = fr(ac, a.z + nOff);
      const ry = q.ry !== undefined ? q.ry : q.two ? (hv(ctx.b, 300 + ctx.out.length) - 0.5) * 2.6 : 0;
      ctx.put(q.k, P[0], a.y, P[1], (it.ry || 0) + ry, { lv: it.lv, on: a.k, it: it.id, key: `${it.id}/${a.k}${a.i}/${q.key || q.k}`, why: q.why, c: q.c || null, s: q.sc ? [q.sc, q.sc, q.sc] : [1, 1, 1], ...(q.o || null) });
      cur[r] = at + w + (q.gap !== undefined ? q.gap : 0.025); if (!two) cur[1] = Math.max(cur[1], cur[0]); else row = 1 - row;
    }
    if (o && o.track) ctx.used.set(a, Math.max(cur[0], cur[1]) - (x0 - (ctx.used.get(a) || 0)));
    return left;
  }
  // the surfaces of a building's pieces where things may rest — the anchors of each piece's model (its tops, its shelves, its ledges),
  // the top of a table drawn without one —, in the lot's frame and its storey: [{ it, k, i, x (a), y, z (n), w, d, yAbs, room (the
  // height clear over it) }]
  const TABLES = { mesa: 1, 'mesa-redonda': 1, 'mesa-taverna': 1, 'mesa-casa': 1, 'mesa-baixa': 1, 'mesa-terreiro': 1, bancada: 1, 'mesa-leitura': 1, 'mesa-escriba': 1, 'mesa-conselho': 1, 'esteira-comer': 1, arca: 1,
    'mesa-gabinete': 1, 'mesa-mapa': 1, 'mesa-banquete': 1, 'mesinha-banquete': 1, 'mesa-cavalete': 1, cofre: 1, 'arca-ferro': 1 }; // (the palace's: D-1101)
  const TAMPA = { arca: 1, cofre: 1, 'arca-ferro': 1 }; // (the chests: a noble one says where its lid is flat — apoio —, or is domed, or carved, and nothing stands on it: L-2342)
  // the shelves of the palace's pieces Build3D draws by its boxes (its makeItems: the heights are theirs) — [y over the foot, the middle a, the width]
  // of each —, and how deep in the piece things stand on them
  const PLANAS = {
    'estante-tesouro': it => [0.17, 0.61, 1.05, 1.49].map(y => [y, 0, it.w - 0.16]),
    'estante-arquivo': it => { const out = [], c = (it.w - 0.12) / 3; for (let y = 0.13; y < it.h - 0.25; y += 0.32) for (const k of [-1, 0, 1]) out.push([y, k * c, c - 0.05]); return out; },
    'aparador-tacas': it => [[0.42, 0, it.w - 0.16], [it.h, 0, it.w - 0.08]],
    'parede-tacas': it => { const out = []; for (let y = 0.28; y < it.h - 0.15; y += 0.3) for (const k of [-1, 1]) out.push([y, k * it.w / 4, it.w / 2 - 0.1]); return out; },
    despensa: it => [0.07, 0.63, 1.15].map(y => [y, 0, it.w - 0.14]),
    oratorio: it => [[0.8, 0, it.w - 0.2]],
  };
  // the tops and the niches of a piece drawn by a noble room, from its model's own anchors (apoioN: a top; nichoN: the floor of a niche, its height
  // in it), where the room has put it (G.Sala3D.posta): a dressed piece stands some centimetres off the plan's box (D-1101). How high each board is, the drawn shape says, not the anchor
  // (N.tabuas, T-2249); one that falls to the front is a 'ladeira', told apart (surfaces().ladeiras): nothing is laid straight on it — cai, how much it falls; pe, where a set made to its
  // slope has its own origin: under the board's middle at the height its maker says, on the piece's own middle; giro, esc: the piece's turn and stretch against the plan's —
  function nobres(b, it) {
    const S = b && G.Sala3D && G.Sala3D.posta ? G.Sala3D : null, Q = !S ? [] : it.kind.startsWith('parede-') ? S.postas(b, it) : [G.Sala3D.posta(b, it)]; let out = null; // (a wall may be several pieces, side by side)
    for (const q of Q) { const M = q && G.Nobre3D.modelo(S.povoDe(b), q.nome); if (M) nobre(b, it, q, M, out = out || []); } return out;
  }
  function nobre(b, it, q, M, out) {
    const c = Math.cos(q.ry), s = Math.sin(q.ry), C = Math.cos(it.ry || 0), Z = Math.sin(it.ry || 0);
    const vira = Math.abs(Math.sin(q.ry - (it.ry || 0))) > 0.7; const A = M.anc || {}, T = (G.Nobre3D.tabuas && G.Nobre3D.tabuas(G.Sala3D.povoDe(b), q.nome)) || {}; const n0 = k => +/\d+$/.exec(k)[0];
    const onde = (ax, az) => { const x = q.p[0] + ax * c + az * s - it.x, z = q.p[2] - ax * s + az * c - it.z; return [x * C - z * Z, x * Z + z * C]; };
    // (a maker may name one board twice — its top, and the niche over it —: the niche alone, that tells its height too; told twice, two hands lay their things in one place)
    const nichos = Object.keys(A).filter(z => /^nicho\d+$/.test(z)).map(z => A[z]), eNicho = a => nichos.some(n => Math.abs(a[1] - n[1]) < 0.04 && Math.abs(a[0] - n[0]) < (a[3] + n[3]) / 2 - 0.02 && Math.abs(a[2] - n[2]) < (a[4] + n[5]) / 2 - 0.02);
    for (const k of Object.keys(A).filter(z => /^(apoio|nicho)\d+$/.test(z) && !(z[0] === 'a' && eNicho(A[z]))).sort((a, z) => (a[0] < z[0] ? -1 : a[0] > z[0] ? 1 : n0(a) - n0(z)))) {
      const a = A[k], nicho = k[0] === 'n', r = T[k] || { y: a[1], cai: 0, w: a[3] }, P = onde(a[0] * q.k[0], a[2] * q.k[2]), w = r.w * q.k[0], d = (nicho ? a[5] : a[4]) * q.k[2];
      const u = { it, k: nicho ? 'prateleira' : 'tampo', i: out.length, x: P[0], y: q.p[1] + r.y * q.k[1], z: P[1], w: vira ? d : w, d: vira ? w : d, lv: it.lv, alto: nicho ? (a[4] - Math.max(0, r.y - a[1])) * q.k[1] : 0, nobre: 1 }; if (r.w < a[3] - 0.004) u.boca = a[3] * q.k[0]; // (boca: the mouth of a hole wider than its level bottom)
      if (r.cai) { const O = onde(a[0] * q.k[0], 0); Object.assign(u, { k: 'ladeira', cai: r.cai * q.k[1] / q.k[2], w, d, alto: a[4] * q.k[1], pe: [O[0], q.p[1] + a[1] * q.k[1], O[1]], giro: q.ry - (it.ry || 0), esc: q.k }); } out.push(u); }
    // (a whole row that no niche of its maker's tells: its bays, as they are drawn)
    for (const k of Object.keys(A).filter(z => /^fila\d+$/.test(z)).sort((a, z) => n0(a) - n0(z))) { const a = A[k];
      for (const v of (T[k] || {}).vaos || []) { const P = onde(v.x * q.k[0], a[2] * q.k[2]), w = v.w * q.k[0], d = a[4] * q.k[2]; out.push({ it, k: 'prateleira', i: out.length, x: P[0], y: q.p[1] + v.y * q.k[1], z: P[1], w: vira ? d : w, d: vira ? w : d, lv: it.lv, alto: v.alto * q.k[1], nobre: 1 }); } }
    if (!out.length && TABLES[it.kind] && !TAMPA[it.kind]) { const B = M.box; out.push({ it, k: 'tampo', i: 0, x: 0, y: q.p[1] + B[4] * q.k[1], z: 0, w: it.w - 0.12, d: it.d - 0.12, lv: it.lv, alto: 0, nobre: 1 }); }
  }
  // (the council's table drawn by the noble hall is its people's own model, a finger taller than the plan's piece: what stands on it, on its top)
  const topoNobre = (look, kind) => { const M = kind === 'mesa-conselho' && look && G.Nobre3D && G.Nobre3D.modelo ? G.Nobre3D.modelo(look.civ, kind) : null; return M && M.box ? M.box[4] : 0; };
  // (the pieces Build3D draws by its boxes whose top is not the whole piece: the table among its benches, the mat on the floor)
  const FURN_TOP = { 'mesa-casa': 1, 'esteira-comer': 1, 'banco-comer': 1 };
  // (the top of a piece Build3D draws by its boxes — its table part —: the boxes put no clay of their own on it any more, L-1880)
  function furnTop(it, foot) {
    const { w, d, h } = it;
    if (it.kind === 'mesa-casa') { const two = w >= 1.05, tw = two ? w - 0.72 : w - 0.4, ta = two ? 0 : -0.2;
      return { it, k: 'tampo', i: 0, x: ta, y: foot + h, z: 0, w: tw - 0.06, d: d - 0.12, lv: it.lv }; }
    if (it.kind === 'esteira-comer') return { it, k: 'tampo', i: 0, x: 0, y: foot + 0.025, z: 0, w: w - 0.06, d: d - 0.06, lv: it.lv };
    return null;
  }
  // (things laid about a top, each at the free point nearest its own spot along it — clear of what is on it already and of the
  // pots Build3D puts on its own pieces)
  // (deita: a thing kept standing in its library — a knife of the hands' catalogue — laid on its side, its long way along the table)
  const deitada = m => ({ w: m.h, d: m.d, h: m.w }), DEITA = m => [0, -1, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, -m.h / 2, m.w / 2, 0, 1];
  function scatter(ctx, s, list, why0) {
    const fr = frame(s.it); const done = [];
    const taken = ctx.out.filter(t => t.it === s.it.id && t.on === s.k).map(t => { const m0 = COISA(t.k), m = m0 && t.deita ? deitada(m0) : m0; const c = Math.cos(s.it.ry || 0), sn = Math.sin(s.it.ry || 0); const dx = t.x - s.it.x, dz = t.z - s.it.z; return [dx * c - dz * sn, dx * sn + dz * c, m ? Math.max(m.w, m.d) / 2 * t.s[0] : 0.08]; });
    list.forEach((q, i) => {
      const m0 = COISA(q.k); if (!m0) return; const m = q.deita ? deitada(m0) : m0; const sc = q.sc || 1; if (m.h * sc > s.room) return; const rad = Math.max(m.w, m.d) / 2 * sc * 0.82;
      const ta = q.at ? s.x + q.at[0] : s.x - s.w / 2 + (i + 0.5) * s.w / list.length, tn = q.at ? s.z + q.at[1] : s.z + (i % 2 ? -1 : 1) * s.d * 0.12;
      let best = null, bd = 1e9;
      for (let a = s.x - s.w / 2 + rad; a <= s.x + s.w / 2 - rad + EPS; a += 0.03) for (let n = s.z - s.d / 2 + rad; n <= s.z + s.d / 2 - rad + EPS; n += 0.03) {
        const dd = Math.abs(a - ta) + Math.abs(n - tn) * 0.6; if (dd >= bd) continue;
        if ((s.avoid || []).some(v => Math.hypot(v[0] - a, v[1] - n) < v[2] + rad + 0.01)) continue;
        if (taken.some(v => Math.hypot(v[0] - a, v[1] - n) < v[2] * 0.82 + rad + 0.012)) continue;
        bd = dd; best = [a, n]; }
      if (!best) return; taken.push([best[0], best[1], rad / 0.82]);
      const P = fr(best[0], best[1]); const t = ctx.put(q.k, P[0], s.y, P[1], (s.it.ry || 0) + (q.ry !== undefined ? q.ry : (hv(ctx.b, 200 + i + (s.it.k | 0) * 7) - 0.5) * 2), Object.assign({ lv: s.lv, on: s.k, it: s.it.id, key: `${s.it.id}/${s.k}${s.i}/${q.key || q.k}`, why: q.why || why0, c: q.c || null, s: [sc, sc, sc] }, q.deita ? { deita: 1, pre: DEITA(m0) } : null, q.o || {}));
      if (t) done.push(t);
    });
    return done;
  }
  function surfaces(p, look) {
    const out = [], lad = []; const b0 = look && look.id ? G.S.buildings.get(look.id) : null; const vest = b0 && G.Sala3D && G.Sala3D.vestida && G.Sala3D.vestida(b0.id) ? b0 : null;
    for (const it of p.items) {
      const l = lvOf(p, it.lv); if (!l) continue; const foot = l.y + (it.y || 0) + FLOOR_UP; const nb = vest && it.kind !== 'mesa-conselho' && nobres(vest, it); if (nb) { for (const s of nb) (s.cai ? lad : out).push(s); continue; } const mv = pickOf(it, look);
      const anc = mv ? G.Movel3D.anchorsOf(mv) : [];
      const tops = anc.filter(a => a.k === 'tampo' || a.k === 'prateleira'); let i = 0;
      for (const a of tops) out.push({ it, k: a.k, i: i++, x: a.x, y: foot + a.y, z: a.z, w: a.w, d: a.d, lv: it.lv });
      if (!tops.length && TABLES[it.kind] && !FURN_TOP[it.kind]) out.push({ it, k: 'tampo', i: 0, x: 0, y: foot + (mv ? G.Movel3D.top(mv) : topoNobre(look, it.kind) || it.h), z: 0, w: it.w - 0.12, d: it.d - 0.12, lv: it.lv });
      else if (!tops.length && !mv && PLANAS[it.kind]) for (const [y, a, w] of PLANAS[it.kind](it)) out.push({ it, k: 'prateleira', i: i++, x: a, y: foot + y, z: 0.01, w, d: it.d - 0.07, lv: it.lv });
      else if (!tops.length && !mv && FURN_TOP[it.kind]) { const f = furnTop(it, foot); if (f) out.push(f); }
    }
    // (the height clear over each: to the next surface over it on the same piece, or to what is over the room there)
    const todas = lad.length ? out.concat(lad) : out; for (const s of todas) { const l = lvOf(p, s.lv); const P = frame(s.it)(s.x, s.z); let top = Math.min(ceilAt(p, l, P[0], P[1]), l.y + Math.max(l.h, 2.2));
      for (const q of todas) if (q.it === s.it && q !== s && q.y > s.y + 0.05 && Math.abs(q.x - s.x) < (q.w + s.w) / 2 && Math.abs(q.z - s.z) < (q.d + s.d) / 2) top = Math.min(top, q.y - (q.cai || 0) * q.d / 2 - 0.03);
      s.room = s.alto ? Math.min(s.alto, top - s.y) : top - s.y; }
    out.ladeiras = lad; return out;
  }

  // (for the checker: the surfaces of a building's pieces, as the things are put on them)
  D.surfacesOf = (b, p) => surfaces(p, G.Movel3D && G.Movel3D.look ? G.Movel3D.look(b) : null);

  // ------------------------------ what each thing is, by its cause ------------------------------
  // (the cups of a people: the potter's mug, the Greek's and the Roman's two-handled cup, the bowl-cup of the Nile and of the lake —
  // of turned wood where the people has never had the potter's ware)
  const CUP = { classico: 'caneca', romano: 'taca', grego: 'taca', egipcio: 'copo', nordico: 'caneca', asteca: 'copo' };
  const cupOf = W => (W.barro ? CUP[W.civ] || 'caneca' : 'caneca-madeira');
  // (the vessel a drink stands in: its own where the people has the potter's ware — the amphora, the jar, the pot, the gourd —, the
  // jug of staves where it has not; the gourd is a gourd: no potter needed)
  const VESSEL = { vinho: 'anforeta', cerveja: 'jarra', mel: 'pote', pulque: 'cabaca', azeite: 'anforeta', oleo: 'anforeta' };
  const vesselOf = (W, k) => { const v = k === 'cerveja' && W.civ === 'egipcio' ? 'jarra-alta' : VESSEL[k] || 'jarra'; return v === 'cabaca' || W.barro ? v : 'jarro-madeira'; };
  // (the colour of each drink in a cup and in an open jar)
  const DRINK = { vinho: [92, 24, 34], cerveja: [150, 96, 34], mel: [176, 124, 44], pulque: [222, 214, 190], azeite: [150, 130, 40], oleo: [120, 100, 40], sebo: [226, 216, 186] };
  // (the dish each part of the food makes, and its colour: what was served on a plate, in a bowl)
  const DISH = { trigo: ['prato', [168, 112, 60]], cevada: ['tigela', [150, 112, 62]], sorgo: ['tigela', [188, 150, 102]], arroz: ['tigela', [232, 226, 206]], milho: ['tortilhas', null],
    peixe: ['prato-peixe', null], marisco: ['prato', [204, 124, 92]], carne: ['prato', [126, 60, 38]], leite: ['tigela', [236, 232, 218]], ovos: ['prato', [232, 202, 124]],
    horta: ['tigela', [112, 120, 54]], fruta: ['tigela', [176, 58, 44]], mel: ['tigela', [200, 140, 40]], azeite: ['prato', [168, 112, 60]], provisao: ['prato', [150, 110, 70]], '?': ['tigela', [150, 110, 70]] };
  // (what fills a basket: the fruit of each people, the eggs, the shellfish)
  const FRUIT = { grego: [96, 52, 86], romano: [176, 54, 44], classico: [176, 54, 44], egipcio: [120, 70, 40], nordico: [170, 40, 40], asteca: [214, 150, 40] };
  // (the tablets of a game of cards, by what the people makes them of — their face and their edge: the papyrus, the amate bark, the
  // wood, the wax in its frame, the clay; T7, D-884)
  const CARTA = { papiro: [[226, 210, 162], [196, 176, 128]], amate: [[168, 128, 86], [128, 92, 60]], madeira: [[206, 172, 122], [150, 112, 72]], cera: [[86, 68, 46], [150, 112, 72]], barro: [[204, 140, 96], [176, 102, 66]] };
  // (what hangs, by the part of the food it shows: the garden's braid and herbs, the ham, the fish dried, the maize)
  const HANG = { horta: ['alho', 'ervas'], carne: ['presunto'], peixe: ['peixe-seco'], marisco: [], milho: ['milho'] };

  // ------------------------------ the plan of a building's things ------------------------------
  const memo = new Map(); G.worldHooks.push(() => memo.clear()); D.esquece = () => memo.clear(); // (for the proofs: laid anew)
  // the signature of what a building shows: the cause (G.Atmos.within), the plan, what its pieces are made of, and where each one
  // with a cup or a plate sits (the share-out of the places, In.placeOf: derived from the world)
  // (in a seat, which of its lamps burn is told apart from where its things lie: somebody going from one room to the next puts one lamp out and lights another, and nothing is laid again — L-2349h)
  const sigLuz = (b, W) => { if (!W.poder) return ''; const q = G.Atmos.salas ? G.Atmos.salas(b) : null; return `#z${W.luz ? W.luz.acesa : '-'}${W.conselho ? 'c' : ''}${W.festa ? W.festa.acesa : ''}:${q ? [...q].sort((a, z) => a - z).join('.') : '*'}`; };
  D.sig = (b, p) => sigBase(b, p) + sigLuz(b, G.Atmos.within(b));
  function sigBase(b, p) {
    const W = G.Atmos.within(b); const look = G.Movel3D && G.Movel3D.look ? G.Movel3D.look(b) : null; let s = W.sig; if (W.poder) { s = s.replace('|conselho:1', ''); if (W.luz) { const k = W.luz.comb.join('') + W.luz.mat; s = s.replace(k + W.luz.acesa, k); } if (W.festa) s = s.replace(`:${W.festa.acesa}|`, ':|'); } s += '#' + (p ? p.sig : '') + '#' + (look ? look.sig : ''); const nt = topoNobre(look, 'mesa-conselho'); if (nt && G.Atmos.usoOf(b) === 'palacio') s += '#n' + nt; if (W.poder && G.Sala3D && G.Sala3D.vestida && G.Sala3D.vestida(b.id)) s += '#v' + G.Sala3D.vez(b.id); // (and the rooms dressed, whose pieces the things stand on: D-1101)
    for (const q of W.mesa) { const v = G.S.villagers.get(q.id); const pl = v && G.Interiors.placeOf ? G.Interiors.placeOf(v) : null; s += '#' + q.id + (pl ? `@${pl.x},${pl.z}` : ''); }
    if (G.DentroCasa) s += G.DentroCasa.sig(b, p); // (the sign of the trade that lives there: D-1550)
    return G.CasaAssina ? s + G.CasaAssina.sig(b, p) : s; // (what the family writes on its own wood: D-1545)
  }
  // (each lamp of a seat lit or out by who is up in its room: t.lit, what the builder says there is to burn; dia: burnt by day too, in a hall its windows leave dim)
  function acende(L, b, p, W) {
    const q = G.Atmos.salas ? G.Atmos.salas(b) : null, on = !!(W.luz && W.luz.acesa); return L.map(t => { if (t.lit === undefined) return t; const m = q ? p.rooms[comodoDe(p, t)] : null, ha = !q || !m || q.has(m.id), lit = ha && (t.festa ? !!(W.festa && W.festa.acesa) : on || !!(t.dia && W.conselho)) ? 1 : 0;
      return Object.assign({}, t, { lit, why: String(t.why).replace(/; (acesa|apagada): [^;]*$/, '') + (lit ? `; acesa: alguém acordado nesta sala${on || t.festa ? ', no escuro' : ', de dia também'}` : ha ? '; apagada: de dia as janelas bastam' : '; apagada: ninguém acordado nesta sala') }); });
  }
  // the things of a building and its lights: { sig, list, fontes } — kept while the signature is the same
  D.plan = function (b, p, near) {
    if (!b || !p || !p.items || !p.levels || !p.levels.length || !G.Atmos || !G.Atmos.within) return { sig: '', list: [], fontes: [] };
    const longe = near === false ? '#far' : '', sig = D.sig(b, p) + longe;
    const m = memo.get(b.id); if (m && m.sig === sig && m.p === p) return m; return deUma(planeja(b, p, near));
  };
  const deUma = g => { for (;;) { const q = g.next(); if (q.done) return q.value; } };
  // (the same, a room a step — what a use lays by its rooms, fn.aos: D.builder —, of the world as it was when it began; who asks meanwhile has what was laid last. What is lit, as the world is at its end: L-2349l)
  function* planeja(b, p, near) {
    const longe = near === false ? '#far' : '', b0 = sigBase(b, p), base = b0 + longe, m = memo.get(b.id); let posto = m && m.p === p && m.base === base ? m.posto : null;
    if (!posto) { const look = G.Movel3D && G.Movel3D.look ? G.Movel3D.look(b) : null, ctx = Ctx(b, p, G.Atmos.within(b), look, near !== false); yield* build(ctx); posto = ctx.out; }
    const W = G.Atmos.within(b), list = W.poder ? acende(posto, b, p, W) : posto, out = { sig: b0 + sigLuz(b, W) + longe, base, p, posto, list, fontes: lightsOf({ out: list, p }) };
    memo.set(b.id, out); if (memo.size > 64) memo.delete(memo.keys().next().value);
    return out;
  }
  // ------------------------------ the decoration by use (F7, the interiors 3 — D-1010): the builders ------------------------------
  // What each use puts inside — the tavern's drink on its shelves and what is served at its tables, the house's table, pantry and
  // chest — is its builder's: G.Dentro3D.builder(uso, fn), fn(ctx, K), registered by whoever makes the use's decoration, in a file of
  // its own if it likes (the manual: planos/interiores-3-decoracao.md). ctx is the building's: ctx.b, ctx.p (its plan), ctx.W (its
  // within: every cause), ctx.look (its furniture's look), ctx.near (the body near: every thing; far, only the lamps and the cloth),
  // ctx.S (the surfaces of its pieces), ctx.put, ctx.wallFree, ctx.wallTake; K the kit of the ways of putting things (D.KIT, below).
  // The use of a building is its plan's (G.Atmos.usoOf); one with no builder of its own where a household lives (the seat of who
  // rules) is built as a house. After the builder, the layers every building has: the cloth, the lamps, the cobwebs
  // (→ the door that puts back the builder there was: for the proofs that try one)
  const BUILD = new Map();
  D.builder = function (uso, fn) { if (!uso || typeof fn !== 'function') return () => { }; const was = BUILD.get(uso); BUILD.set(uso, fn); memo.clear();
    return () => { if (BUILD.get(uso) !== fn) return; if (was) BUILD.set(uso, was); else BUILD.delete(uso); memo.clear(); }; };
  D.builderOf = b => (b ? BUILD.get(G.Atmos && G.Atmos.usoOf ? G.Atmos.usoOf(b) : b.type) || (G.Village.bedsOf(b) > 0 ? BUILD.get('casa') || null : null) : null);
  // what a trade shows at its post, wherever it works (the within's W.oficios, G.Atmos.oficioRule): G.Dentro3D.oficio(oficio, fn),
  // fn(ctx, K, q) puts the things of one entry — after the use's builder (→ the door that puts back the one there was)
  const OFDRAW = new Map();
  D.oficio = function (oficio, fn) { if (!oficio || typeof fn !== 'function') return () => { }; const was = OFDRAW.get(oficio); OFDRAW.set(oficio, fn); memo.clear();
    return () => { if (OFDRAW.get(oficio) !== fn) return; if (was) OFDRAW.set(oficio, was); else OFDRAW.delete(oficio); memo.clear(); }; };
  function* build(ctx) {
    const { b, p } = ctx; ctx.S = surfaces(p, ctx.look); saida(ctx);
    const aos = D.builderOf(b) && D.builderOf(b).aos; if (aos) yield* aos(ctx, KIT); else { const fn = D.builderOf(b); if (fn) fn(ctx, KIT); }
    for (const q of ctx.W.oficios || NOFS) { const f2 = OFDRAW.get(q.oficio); if (f2) f2(ctx, KIT, q); }
    if (aos) yield; cloth(ctx); lamps(ctx); bulas(ctx); webs(ctx);
  }
  const NOFS = Object.freeze([]);

  // ---- the tavern: its drink, its cups, its food, who sits at its tables, its fire, its years
  function tavern(ctx) {
    const { b, p, W, S } = ctx; const hall = S.filter(s => s.lv === (p.entryLv || 0));
    // (the shelves behind the bar: the rack's, the counter's own under its top, the steps of the masonry counter)
    const bar = hall.filter(s => s.k === 'prateleira' && (s.it.kind === 'prateleira-bar' || s.it.kind === 'balcao' || s.it.kind === 'balcao-alvenaria'));
    const order = pref => bar.slice().sort((a, c) => Math.abs(a.y - pref) - Math.abs(c.y - pref) || a.it.k - c.it.k || a.i - c.i);
    const shelve = (list, pref) => { let left = list; for (const s of order(pref)) { if (!left.length) break; left = pack(ctx, s.it, s, left, { room: s.room - 0.02, track: 1 }); } return left; };
    // the drink: a vessel each whole unit of it in the book; the people's own first
    const own = ((G.Tavern && G.Tavern.DRINK && G.Tavern.DRINK[W.civ]) || {}).k;
    const drinks = W.bebida.slice().sort((a, c) => (c.k === own) - (a.k === own));
    const vessels = []; for (const q of drinks) for (let i = 0; i < q.n; i++) vessels.push({ k: vesselOf(W, q.k), key: q.k + i, why: `${q.why}: uma ${q.vaso} cheia`, c: { liquido: DRINK[q.k] }, ry: (hv(b, 30 + vessels.length) - 0.5) * 0.9 });
    // the open one, being poured, on the counter: the drink on offer (G.Taverna.drinkOn), or a broken unit of one
    const offer = (G.Taverna && G.Taverna.drinkOn ? G.Taverna.drinkOn(b) : null) || (drinks.find(q => q.aberta) || {}).k || null;
    const counter = hall.find(s => s.k === 'tampo' && (s.it.kind === 'balcao' || s.it.kind === 'balcao-alvenaria'));
    // the cups: as many as the seats, less those at the tables (and in the hands that drink)
    const seats = p.items.filter(it => (it.spots || []).some(q => q.on && (q.use === 'sentar' || q.use === 'comer'))).length;
    const atTable = W.mesa.filter(q => q.cup).length; const cups = Math.max(0, Math.min(14, seats) - atTable - (offer ? 2 : 0));
    const cup = cupOf(W); const cupWhy = `as canecas da taverna (${seats} lugares; ${atTable} nas mesas): ${W.why.louca}`;
    // the food of the store: the loaves of the bread grains, the baskets of the fruit, the eggs and the shellfish
    const food = new Map(W.comida.map(q => [q.k, q]));
    const bread = W.comida.filter(q => q.pao).reduce((n, q) => n + q.n, 0); const loaves = Math.min(4, Math.ceil(bread / 2));
    const baskets = []; for (const k of ['fruta', 'ovos', 'marisco']) { const q = food.get(k); if (q) for (let i = 0; i < Math.min(2, Math.ceil(q.n / 3)); i++) baskets.push({ k: 'cesto', key: k + i, why: q.why, c: { conteudo: k === 'fruta' ? FRUIT[W.civ] || FRUIT.classico : k === 'ovos' ? [236, 226, 200] : [196, 132, 104] } }); }
    // (on the counter, the open jar and two cups beside it; a loaf of the day's bread)
    if (counter) {
      const L = []; if (offer) { L.push({ k: vesselOf(W, offer), key: 'aberta', why: `${offer} à venda agora (G.Taverna.drinkOn)`, c: { liquido: DRINK[offer] } }); for (let i = 0; i < 2; i++) L.push({ k: cup, key: 'c' + i, why: cupWhy, c: { liquido: DRINK[offer] }, gap: 0.04 }); }
      if (loaves) L.push({ k: 'pao', key: 'pao', why: `pão: ${W.comida.filter(q => q.pao).map(q => q.k).join(' e ')} na comida da taverna`, gap: 0.05 });
      const from = counter.w > 1 ? hv(b, 3) * Math.max(0, counter.w - 1.0) : 0;
      pack(ctx, counter.it, counter, L, { room: counter.room, from });
    }
    // (the shelves: the drink at the eyes' height, the cups over it, the bread and the baskets under)
    shelve(vessels, 1.1); shelve(Array.from({ length: cups }, (_, i) => ({ k: cup, key: 'cup' + i, why: cupWhy, c: { liquido: [42, 30, 24] }, gap: 0.02, two: 1 })), 1.6);
    const under = Array.from({ length: Math.max(0, loaves - 1) }, (_, i) => ({ k: 'pao', key: 'pao' + i, why: 'o pão da taverna' })).concat(baskets);
    const leftFood = shelve(under, 0.2);
    // (who sits at the tables: the cup of who has drunk, the plate of who eats; a light at a table with people at it, at night)
    tables(ctx);
    // the fire: the pot over it while it cooks; the cakes on the comal, the loaves at the oven's mouth; the firewood by it
    hearth(ctx, food, true);
    // the grain the vat brews and the kitchen boils: sacks by the vat
    const grain = W.comida.filter(q => q.k === 'trigo' || q.k === 'cevada' || q.k === 'sorgo' || q.k === 'arroz' || q.k === 'milho').reduce((n, q) => n + q.n, 0);
    const vat = p.items.find(it => it.kind === 'cuba') || p.items.find(it => it.kind === 'barril' || it.kind === 'pipas' || it.kind === 'anforeira');
    if (grain >= 1 && vat) near(ctx, vat, Array.from({ length: Math.min(3, Math.ceil(grain / 3)) }, (_, i) => ({ k: 'saco', key: 'saco' + i, why: `o grão da comida da taverna (${W.comida.filter(q => ['trigo', 'cevada', 'sorgo', 'arroz', 'milho'].includes(q.k)).map(q => q.k).join(', ')}): o da cuba e o da cozinha`, sk: W.weave ? 'pano' : 'couro' })));
    if (leftFood.length && vat) near(ctx, vat, leftFood.filter(q => q.k === 'cesto'));
    // what hangs: the garden's, the meat, the fish dried, the maize — on pegs in the walls by the fire and the bar, else from the joists
    hangFood(ctx, food);
    // the feast of the day: its decorations on the walls and the tables, its platter (T7, D-880)
    festa(ctx);
    // the marks of charcoal of the customers of years, on the walls by the tables
    marks(ctx);
    // what a brawl left on the floor; the door barred or broken in; the games at the tables; who fainted; the words at the door
    spilt(ctx); door(ctx); games(ctx); fainted(ctx); slate(ctx);
  }
  // ---- the feast (W.festa, D-880, D-881): each decoration by what it is made of — the garlands, the bunting and the drapes high on
  // the walls of the hall over the heads, the people's standard on a wall clear down to the floor, the petals and the feast's candles
  // on the tables —, and the feast's platter of the people on the largest table, its parts what the recipe spent
  const FESTA_AT = { guirlanda: [1.9, 2.28], fita: [2.02, 2.34], pano: [1.76, 2.28], estandarte: [0.86, 2.2] };
  function festa(ctx) {
    const { b, p, W, S } = ctx; const F = W.festa; if (!F) return;
    const lv = p.entryLv || 0; const l = lvOf(p, lv); if (!l) return;
    const tops = S.filter(s => s.k === 'tampo' && s.lv === lv && TABLES[s.it.kind] && s.it.kind !== 'arca' && s.it.kind !== 'mesa-leitura' && s.it.kind !== 'mesa-escriba');
    // (on the walls: each its band of heights, the free stretches of the hall's walls, the nearest to the tables first — and as far from
    // the others of the feast as the walls allow; never over a thing already on the wall)
    const tabs = p.items.filter(it => it.lv === lv && TABLES[it.kind]); const placed = [];
    F.enfeites.forEach((e, i) => {
      const band = FESTA_AT[e.k]; if (!band) return; const m = COISA(e.modelo); if (!m) return;
      const y0 = l.y + band[0], y1 = l.y + band[1]; const cand = [];
      for (const r of runs(p, lv, band[0], band[1], ctx.look)) { if (r.s1 - r.s0 < m.w + 0.1) continue;
        for (let s = r.s0 + m.w / 2 + 0.05; s <= r.s1 - m.w / 2 - 0.05 + EPS; s += 0.25) { const x = r.x + r.tx * s, z = r.z + r.tz * s; if (ceilAt(p, l, x, z) < y1 + 0.05) continue;
          cand.push({ r, x, z, d: tabs.length ? Math.min(...tabs.map(t => Math.hypot(t.x - x, t.z - z))) : 0, h: hv(b, Math.round(x * 31 + z * 17) + i) }); } }
      cand.sort((a, c) => (placed.length ? Math.min(...placed.map(q => Math.hypot(q.x - c.x, q.z - c.z))) - Math.min(...placed.map(q => Math.hypot(q.x - a.x, q.z - a.z))) : 0) || a.d - c.d || a.h - c.h);
      const at = cand.find(q => ctx.wallFree(q.x, q.z, m.w, y0, y1)); if (!at) return;
      ctx.wallTake(at.x, at.z, m.w, y0, y1); placed.push(at); const out = m.d / 2 + 0.002;
      ctx.put(e.modelo, at.x + at.r.nx * out, y0, at.z + at.r.nz * out, Math.atan2(at.r.nx, at.r.nz), { lv, on: 'parede', key: `festa/${e.modelo}/${i}`, why: e.why, festa: 1 });
    });
    // (on the tables: the petals in the middle of each, the feast's candles — two to a table, lit in the dark with someone awake)
    const pet = F.enfeites.find(e => e.k === 'petalas'), vel = F.enfeites.find(e => e.k === 'vela');
    for (const s of tops.slice(0, 8)) {
      const L = []; if (pet && COISA('petalas') && s.w > 0.4 && s.d > 0.3) L.push({ k: 'petalas', key: 'petalas', why: pet.why, at: [0, 0], ry: hv(b, 700 + (s.it.k | 0)) * TAU, o: { festa: 1 } });
      if (vel && COISA('vela')) for (const sd of [-1, 1]) L.push({ k: 'vela', key: 'vela-festa' + sd, why: vel.why, at: [sd * (s.w / 2 - 0.12), sd * (s.d / 2 - 0.1)], o: { festa: 1, lit: F.acesa ? 1 : 0, lmat: W.luz ? W.luz.mat : W.barro ? 'barro' : 'pedra', vs: 0 } });
      if (L.length) scatter(ctx, s, L);
    }
    // (the platter: on the largest table, its middle)
    const pk = F.prato ? 'comida-festa-' + F.prato.civ : null;
    if (pk && COISA(pk)) { const big = tops.slice().sort((a, c) => c.w * c.d - a.w * a.d)[0];
      if (big) scatter(ctx, big, [{ k: pk, key: 'prato-festa', why: F.prato.why, at: [0, 0], ry: hv(b, 720) * 0.6, o: { de: F.prato.de, festa: 1 } }]); }
  }
  // ---- the door (W.porta, D-882): locked — the wooden bar across it in its brackets, on its inner face —; broken in — its leaf fallen
  // flat inside, where the blows threw it, and the splinters at the threshold (the leaf in the doorway is not drawn: Build3D) — till mended
  function doorAt(p) {
    const e = p.entrance; if (!e) return null; const h = p.holes.find(q => q.door === e.door); const w = h && p.walls.find(q => q.id === h.wall); if (!w) return null;
    const len = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; const tx = (w.b[0] - w.a[0]) / len, tz = (w.b[1] - w.a[1]) / len; const cx = w.a[0] + tx * h.at, cz = w.a[1] + tz * h.at;
    const C = G.Interiors.CELL; let nx = -tz, nz = tx; const lv = w.lv | 0;
    if (cellAt(p, lv, cx + nx * (w.t / 2 + 0.35), cz + nz * (w.t / 2 + 0.35)) !== C.FLOOR) { nx = -nx; nz = -nz; } // (the inside: the room's floor)
    return { cx, cz, nx, nz, t: w.t, w: h.w, h: h.h, lv };
  }
  function door(ctx) {
    const { b, p, W } = ctx; const P = W.porta; if (!P) return; const d = doorAt(p); const l = d && lvOf(p, d.lv); if (!l) return;
    const ry = Math.atan2(d.nx, d.nz);
    if (P.estado === 'trancada') { const m = COISA('tranca'); if (!m) return; const sx = Math.max(1, (d.w + 0.35) / 1.3); const o = d.t / 2 + m.d / 2 + 0.002;
      ctx.wallTake(d.cx + d.nx * o, d.cz + d.nz * o, m.w * sx, l.y + 0.9, l.y + 0.9 + m.h);
      ctx.put('tranca', d.cx + d.nx * o, l.y + 0.9, d.cz + d.nz * o, ry, { lv: d.lv, on: 'parede', key: 'porta/tranca', why: P.why, s: [sx, 1, 1] }); return; }
    if (P.estado === 'arrombada') {
      const m = COISA('porta-caida'); if (m) { const sx = G.clamp(d.w / 0.95, 0.7, 1.6); const n = d.t / 2 + m.d / 2 + 0.06; const a = (hv(b, 730) - 0.5) * 0.3;
        ctx.put('porta-caida', d.cx + d.nx * n, l.y + FLOOR_UP, d.cz + d.nz * n, ry + a, { lv: d.lv, on: 'chao', solto: 1, key: 'porta/caida', why: P.why, s: [sx, 1, 1] }); }
      if (COISA('lascas')) ctx.put('lascas', d.cx + d.nx * (d.t / 2 + 0.24), l.y + FLOOR_UP + 0.001, d.cz + d.nz * (d.t / 2 + 0.24), ry + hv(b, 731) * TAU, { lv: d.lv, on: 'chao', solto: 1, key: 'porta/lascas', why: P.why });
    }
  }
  // ---- the games at the tables (W.jogos, D-884): the dice in the middle of the table, each turned up on the face the world threw
  // (the throw is the world's: G.JogoDados), their cup by them; the tablets of the game of cards thrown and the hands fanned, the deck
  const FACE_UP = { 1: null, 6: [1, 0, 0, Math.PI], 2: [0, 0, 1, Math.PI / 2], 5: [0, 0, 1, -Math.PI / 2], 3: [1, 0, 0, -Math.PI / 2], 4: [1, 0, 0, Math.PI / 2] };
  function faceUp(f, s) {
    // (a turn about the die's middle, s over its foot: the face f up — column-major, put after the die's own place)
    const r = FACE_UP[f]; if (!r) return null; const [x, y, z, a] = r; const c = Math.cos(a), sn = Math.sin(a), k = 1 - c;
    const R = [c + x * x * k, y * x * k + z * sn, z * x * k - y * sn, 0, x * y * k - z * sn, c + y * y * k, z * y * k + x * sn, 0, x * z * k + y * sn, y * z * k - x * sn, c + z * z * k, 0, 0, 0, 0, 1];
    // (T(0, s, 0) · R · T(0, -s, 0))
    R[12] = -(R[4] * s); R[13] = s - R[5] * s; R[14] = -(R[6] * s); return R;
  }
  function games(ctx) {
    const { b, W, S } = ctx; if (!W.jogos.length) return;
    for (const j of W.jogos) {
      const s = S.find(q => q.k === 'tampo' && q.it.id === j.it); if (!s) continue; const fr = frame(s.it);
      const put = (k, a, n, ry, o, key) => { const P = fr(s.x + a, s.z + n); return ctx.put(k, P[0], s.y, P[1], (s.it.ry || 0) + ry, Object.assign({ lv: s.lv, on: 'tampo', it: s.it.id, key: `${s.it.id}/jogo/${key}`, why: j.why }, o)); };
      const both = j.dados && j.cartas;
      if (j.dados && COISA('dado')) {
        const dm = COISA('dado'); const ox = both ? -0.12 : 0;
        j.dados.faces.forEach((f, i) => { const a = ox + ((i % 3) - 1) * 0.034 + (hv(b, 740 + i) - 0.5) * 0.012, n = (Math.floor(i / 3) - 0.5) * 0.034 + (hv(b, 750 + i) - 0.5) * 0.012;
          put('dado', a, n, hv(b, 760 + i) * TAU, { pre: faceUp(f, dm.h / 2), dmat: j.dados.mat, face: f }, 'dado' + i); });
        if (j.dados.copo && COISA('copo-dados')) put('copo-dados', ox + 0.11, -0.05, 0, { dmat: j.dados.mat }, 'copo');
      }
      if (j.cartas && COISA('cartas')) {
        const ox = both ? 0.1 : 0; put('cartas', ox, 0, hv(b, 770) * 0.8 - 0.4, { cmat: j.cartas.mat }, 'cartas');
        if (j.cartas.monte && COISA('monte')) put('monte', ox + Math.min(0.2, s.w / 2 - 0.08), Math.min(0.08, s.d / 2 - 0.07), hv(b, 771) * 0.5, { cmat: j.cartas.mat }, 'monte');
      }
    }
  }
  // ---- who fainted (W.caidos, D-885): the cup fallen from the hand beside them and the drink run on the floor round it
  function fainted(ctx) {
    const { b, p, W } = ctx; if (!W.caidos.length) return; const C = G.Interiors.CELL;
    W.caidos.forEach((q, i) => {
      const l = lvOf(p, q.lv); if (!l) return; let at = null;
      for (let k = 0; k < 8 && !at; k++) { const a = hv(b, 780 + i) * TAU + k * TAU / 8; const x = q.x + Math.cos(a) * 0.45, z = q.z + Math.sin(a) * 0.45; if (x > 0 && z > 0 && x < p.lot.w && z < p.lot.w && cellAt(p, q.lv, x, z) === C.FLOOR) at = [x, z, a]; }
      if (!at) return;
      ctx.put('caneca-caida', at[0], l.y + FLOOR_UP, at[1], at[2], { lv: q.lv, on: 'chao', solto: 1, key: `caido/${q.id}/caneca`, why: q.why });
      if (COISA('poca')) ctx.put('poca', at[0] + Math.cos(at[2]) * 0.12, l.y + FLOOR_UP + 0.0004, at[1] + Math.sin(at[2]) * 0.12, at[2], { lv: q.lv, on: 'chao', solto: 1, key: `caido/${q.id}/poca`, why: q.why, c: { liquido: DRINK[q.bebida] || DRINK.cerveja }, s: [0.42, 1, 0.42] });
    });
  }
  // ---- what lies on the floor after a brawl (W.chao, D-749): the shards where the mug broke, the spill where the drink ran — at the
  // world's own point, on a floor of its storey (never where a wall or a piece stands), until someone cleans it
  function spilt(ctx) {
    const { b, p, W } = ctx; if (!ctx.near || !W.chao.length) return; const C = G.Interiors.CELL;
    W.chao.forEach((q, i) => {
      const l = lvOf(p, q.lv); const m = COISA(q.k); if (!l || !m || cellAt(p, q.lv, q.x, q.z) !== C.FLOOR) return;
      const sc = q.k === 'poca' ? q.n : 1;
      ctx.put(q.k, q.x, l.y + FLOOR_UP + 0.0005 * (i % 4), q.z, hv(b, 500 + i) * TAU, { lv: q.lv, on: 'chao', solto: 1, key: `chao/${q.k}/${r3(q.x)},${r3(q.z)}`, why: q.why, c: q.bebida ? { liquido: DRINK[q.bebida] || DRINK.cerveja } : null, s: [sc, 1, sc] });
    });
  }
  // ---- the words at the door (W.lousa, D-749): the slate, the board or the painted plaque on the front wall by the door — under the
  // inn's sign (Build3D.innSignSide), else on the other side of the door where a window is under it —, its top a hand under the sign's
  // board, at the eyes of one in the street; its words what the kitchen and the shelf have today (the menu's own reading, in within)
  const SIDEO = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] };
  function slate(ctx) {
    const { b, W } = ctx; const L = W.lousa; const m = L && COISA(L.k); if (!m) return; const sign = G.Build3D && G.Build3D.innSignSide ? G.Build3D.innSignSide(b) : 1;
    const q = naFrente(ctx, m, 1.72 - m.h, 1.72, (c, w) => [c + sign * (w / 2 + 0.6), c - sign * (w / 2 + 0.39 + m.w / 2)], 0.08)[0]; if (!q) return;
    ctx.put(L.k, q.x, q.y, q.z, q.ry, { lv: q.lv, on: 'fora', key: 'porta/' + L.k, why: L.why, lousa: { prato: L.prato, bebidas: L.bebidas } });
  }
  // (on the street's side of the front wall, by the door: a thing of the model m, from y0 to y1 over the threshold's storey, at each of the places asked — onde(where the middle of the door is, how wide its hole), along the
  // wall — that holds it clear of the windows, their frames (margem) and the corners. → [{ x, y, z, ry, lv }]. The wall of a round house turns with its place)
  function naFrente(ctx, m, y0, y1, onde, margem) {
    const { b, p } = ctx, B3 = G.Build3D; if (!B3 || !B3.shellOf || !B3.formSide) return []; const S0 = B3.shellOf(b), sh = S0 && S0.shell, e = S0 && S0.entrance; if (!sh || !e || !sh.r) return [];
    const od = SIDEO[B3.formSide(b, S0)]; if (!od) return []; const ax = od[1] !== 0, lv = e.lv | 0, dA = ax ? e.x : e.z, vao = e.w || 1;
    if (sh.kind === 'round') return onde(0, vao).map(a => { const g = Math.atan2(od[0], od[1]) + (ax ? od[1] : -od[0]) * a / sh.r, R = sh.r + m.d / 2 + 0.004; return { x: sh.cx + Math.sin(g) * R, y: y0, z: sh.cz + Math.cos(g) * R, ry: g, lv }; });
    const R = sh.r, face = ax ? (od[1] > 0 ? R[3] : R[1]) : (od[0] > 0 ? R[2] : R[0]); const lo = ax ? R[0] : R[1], hi = ax ? R[2] : R[3];
    // (the openings of the front wall: its walls on that face, their holes along it)
    const holes = [];
    for (const w of p.walls) { if (w.lv !== lv) continue; const A = ax ? w.a[1] : w.a[0], B = ax ? w.b[1] : w.b[0]; if (Math.abs(A - face) > w.t + 0.08 || Math.abs(B - face) > w.t + 0.08) continue;
      const a0 = ax ? w.a[0] : w.a[1], a1 = ax ? w.b[0] : w.b[1]; const len = Math.abs(a1 - a0); if (len < 0.1) continue; const l = lvOf(p, w.lv); const ly = l ? l.y : 0;
      for (const h of p.holes) if (h.wall === w.id) { const c = a0 + Math.sign(a1 - a0) * h.at, g = typeof margem === 'function' ? margem(h) : margem; holes.push([c - h.w / 2 - g, c + h.w / 2 + g, ly + (h.sill || 0), ly + (h.sill || 0) + h.h]); } }
    const n = face + (ax ? od[1] : od[0]) * (m.d / 2 + 0.004);
    return onde(dA, vao).filter(a => a - m.w / 2 > lo + 0.15 && a + m.w / 2 < hi - 0.15 && !holes.some(h => a + m.w / 2 > h[0] && a - m.w / 2 < h[1] && y1 > h[2] && y0 < h[3])).map(a => ({ x: ax ? a : n, y: y0, z: ax ? n : a, ry: Math.atan2(od[0], od[1]), lv }));
  }

  // (the dish a part of the food makes — the plate of the day where the world no longer says what the plate held —, and the cup a
  // drink is served in: the people's — the Greek's and the Roman's skyphos of wine, the beaker of the Nile and of the lake, the gourd
  // of pulque, the horn of mead where the people has had the hides of its slaughter, the mug —, of clay or of turned wood by its ware)
  const dishOf = part => { const k = 'comida-' + (part && part !== '?' ? part : 'provisao'); return COISA(k) ? k : 'comida-provisao'; };
  const CLASSIC = { grego: 1, romano: 1, classico: 1 }, BEAKER = { egipcio: 1, asteca: 1 };
  const vesselName = (W, k) => (k === 'vinho' ? (CLASSIC[W.civ] ? 'bebida-vinho' : 'bebida-vinho-copo') : k === 'pulque' ? 'bebida-pulque'
    : k === 'mel' ? (W.couro ? 'bebida-mel' : 'bebida-mel-caneca') : BEAKER[W.civ] ? 'bebida-cerveja-copo' : 'bebida-cerveja');
  // ---- the tables: what was served each who sits at one, by their place (In.placeOf) — the plate as much of it as is eaten, steaming
  // while hot; the empty plate and cup of the round done —, what the guests left on them once up, the knucklebones of a game, and
  // the rings of the years of doses on the boards
  function tables(ctx) {
    const { b, p, W, S } = ctx; const tops = S.filter(s => s.k === 'tampo' && TABLES[s.it.kind] && s.it.kind !== 'arca');
    const byTable = new Map();
    const onto = (x, z, lv) => { let best = null, bd = 1.1; for (const s of tops) { if (s.lv !== lv) continue; const r = s.it.r; const d = Math.hypot(Math.max(r[0] - x, 0, x - r[2]), Math.max(r[1] - z, 0, z - r[3])); if (d < bd) { bd = d; best = s; } } return best; };
    const add = (s, e) => { let L = byTable.get(s); if (!L) byTable.set(s, L = []); L.push(e); };
    for (const q of W.mesa) {
      const v = G.S.villagers.get(q.id); const pl = v && G.Interiors.placeOf ? G.Interiors.placeOf(v) : null; if (!pl || !Number.isFinite(pl.x)) continue;
      const s = onto(pl.x, pl.z, pl.lv); if (s) add(s, { q, x: pl.x, z: pl.z, key: q.id });
    }
    for (const q of W.sujo) { const s = onto(q.x, q.z, q.lv); if (s) add(s, { q, x: q.x, z: q.z, key: `s${r3(q.x)},${r3(q.z)}` }); }
    ctx.tableGuests = byTable;
    for (const [s, guests] of byTable) {
      const it = s.it; const c = Math.cos(it.ry || 0), sn = Math.sin(it.ry || 0); const taken = []; let game = null;
      for (const { q, x, z, key } of guests) {
        // (the guest's point in the table's frame, brought onto its top a hand in from the edge)
        const dx = x - it.x, dz = z - it.z; let a = dx * c - dz * sn, n = dx * sn + dz * c;
        const ha = s.w / 2 - 0.11, hn = s.d / 2 - 0.11; const out = Math.max(Math.abs(a) / Math.max(ha, 0.01), Math.abs(n) / Math.max(hn, 0.01));
        if (out > 1) { a /= out; n /= out; } else { if (Math.abs(a) / ha > Math.abs(n) / hn) a = Math.sign(a || 1) * ha; else n = Math.sign(n || 1) * hn; }
        const toward = Math.atan2(-a, -n); // (facing the table's middle)
        const put = (k, a2, n2, o, why, kk) => {
          const m = COISA(k); const rr = m ? Math.max(m.w, m.d) * 0.5 : 0.08;
          for (const t of taken) if (Math.hypot(t[0] - a2, t[1] - n2) < t[2] + rr * 0.8) { a2 += (t[2] + rr * 0.8) * Math.sign(a2 - t[0] || 1); }
          a2 = G.clamp(a2, -ha, ha); n2 = G.clamp(n2, -hn, hn); taken.push([a2, n2, rr * 0.8]);
          const P = frame(it)(a2 + s.x, n2 + s.z); return ctx.put(k, P[0], s.y, P[1], (it.ry || 0) + toward, Object.assign({ lv: it.lv, on: 'tampo', it: it.id, key: `${it.id}/mesa/${key}/${kk}`, why }, o));
        };
        // (the plate before them, the cup to one side of it)
        if (q.prato) put(dishOf(q.prato), a * 0.8, n * 0.8, { st: q.st !== undefined ? q.st : q.ps, quente: q.quente || 0, t0: q.t0 || 0 }, q.why, 'prato');
        if (q.cup) { const side = hv(b, q.id || 7) < 0.5 ? -1 : 1; const ta = Math.abs(n) >= Math.abs(a) ? 1 : 0; put(vesselName(W, q.cup), a + (ta ? side * 0.19 : 0), n + (ta ? 0 : side * 0.19), { st: q.st !== undefined ? q.st : q.cs }, q.why, 'caneca'); }
        if (q.jogo && !game) game = q;
      }
      // (the knucklebones in the middle of a table where a game is being played)
      if (game && COISA('ossos')) { const P = frame(it)(s.x, s.z); ctx.put('ossos', P[0], s.y, P[1], (it.ry || 0) + hv(b, 90 + (it.k | 0)) * TAU, { lv: it.lv, on: 'tampo', it: it.id, key: `${it.id}/ossos`, why: `os ossinhos do jogo na mesa: ${game.why}` }); }
    }
    // the rings of beer the years of doses left on the boards (W.manchas): on the tables and the counter, a few on each, where the
    // cups stand — each at its own point of the top and turned its own way (the building's id)
    if (W.manchas && ctx.near) {
      const boards = S.filter(s => s.k === 'tampo' && (TABLES[s.it.kind] || s.it.kind === 'balcao') && s.it.kind !== 'arca' && s.it.kind !== 'esteira-comer' && s.it.kind !== 'mesa-leitura' && s.it.kind !== 'mesa-escriba').sort((a2, c2) => a2.it.k - c2.it.k);
      const kinds = ['mancha-a', 'mancha-b', 'mancha-c', 'mancha-d'];
      for (let i = 0; i < W.manchas && boards.length; i++) {
        const s = boards[i % boards.length]; const k = kinds[Math.floor(hv(b, 400 + i) * kinds.length) % kinds.length]; const m = COISA(k); if (!m) continue;
        const rad = Math.hypot(m.w, m.d) / 2; if (rad * 2 + 0.04 > Math.min(s.w, s.d)) continue; const hw = s.w / 2 - rad - 0.02, hd = s.d / 2 - rad - 0.02;
        const P = frame(s.it)(s.x + (hv(b, 420 + i) * 2 - 1) * hw, s.z + (hv(b, 440 + i) * 2 - 1) * hd);
        ctx.put(k, P[0], s.y + 0.0004 * (i % 3), P[1], (s.it.ry || 0) + hv(b, 460 + i) * TAU, { lv: s.lv, on: s.k, it: s.it.id, key: `${s.it.id}/mancha/${i}`, why: W.why.manchas });
      }
    }
  }
  // ---- the fire: the pot while it cooks; the cakes, the loaves; the firewood beside it
  function hearth(ctx, food, wood, so) { // (so: only the fires it says — the kitchen's, in a house with a fire in its hall)
    const { b, p, W, S } = ctx;
    for (const it of p.items) {
      if (!it.fire || (so && !so(it))) continue; const tops = S.filter(s => s.it === it && s.k === 'tampo');
      if (W.cozinha && tops.length) {
        const s = tops[0]; const milho = food && food.get('milho'); const bread = W.comida.some(q => q.pao);
        if (it.kind === 'fogao-comal' && milho) pack(ctx, it, s, [{ k: 'tortilhas', key: 'comal', why: `o milho da comida, no comal (${W.cozinha.why})` }], { room: s.room, from: Math.max(0, (s.w - 0.18) / 2) });
        else if (it.kind === 'forno-barro' && bread) pack(ctx, it, s, [{ k: 'pao', key: 'forno0', why: `o pão saindo do forno (${W.cozinha.why})` }, { k: 'pao', key: 'forno1', why: 'o pão saindo do forno' }], { room: s.room, from: 0.12 });
        else if (W.cozinha.mat && s.w >= 0.25 && s.d >= 0.2) {
          const big = it.kind === 'fogo-comprido' && W.metal && COISA('caldeirao') && s.room > 0.85; const k = big ? 'caldeirao' : 'panela';
          const P = frame(it)(s.x, s.z); ctx.put(k, P[0], s.y, P[1], (it.ry || 0) + (hv(b, 7) - 0.5), { lv: it.lv, on: 'tampo', it: it.id, key: `${it.id}/fogo/${k}`, why: `${W.cozinha.why} (a panela de ${W.cozinha.mat})`, pmat: W.cozinha.mat });
        }
      }
      if (wood && W.lenha && ctx.near) near(ctx, it, [{ k: 'lenha', key: 'lenha', why: `a lenha do fogo: ${W.lenha.why}`, o: { st: 4 - W.lenha.q } }]); // (the pile as much of it as is left: D-749)
    }
  }
  // ---- what stands on the floor beside a piece against a wall: flush with the wall, to one side of it (which first, the id), clear
  // of the pieces, the corridor, the doors, the stairs and where one stands
  // (cabe: the rectangle it must stay in, where the caller says one — a room of a house of many: a bag of the treasury never by the bed of the next room)
  const dentroR = (r, R) => !R || (r[0] >= R[0] - 0.02 && r[1] >= R[1] - 0.02 && r[2] <= R[2] + 0.02 && r[3] <= R[3] + 0.02);
  function beside(ctx, it, list, cabe) {
    const { b, p } = ctx; if (!list.length) return []; const left = [];
    const l = lvOf(p, it.lv); if (!l) return list; const fr = frame(it); const c = Math.cos(it.ry || 0), s = Math.sin(it.ry || 0);
    let side = hv(b, 50 + (it.k | 0)) < 0.5 ? -1 : 1; let cursor = { '-1': it.w / 2 + 0.05, 1: it.w / 2 + 0.05 };
    for (const q of list) {
      const m = COISA(q.k); if (!m) continue; let done = false;
      // (to one side, then the other; a hand further along each time — up to most of a metre from the piece — where the first is taken)
      for (let step = 0; step < 8 && !done; step++) for (const sd of [side, -side]) {
        const a = sd * (cursor[sd] + step * 0.1 + m.w / 2); const n = -it.d / 2 + m.d / 2 + 0.02; const P = fr(a, n);
        const hw = Math.abs(m.w / 2 * c) + Math.abs(m.d / 2 * s), hd = Math.abs(m.w / 2 * s) + Math.abs(m.d / 2 * c);
        const r = [P[0] - hw, P[1] - hd, P[0] + hw, P[1] + hd];
        if (!dentroR(r, cabe) || !floorFree(p, it.lv, r) || ctx.out.some(t => t.on === 'chao' && t.lv === it.lv && ovR(r, t.r || [t.x, t.z, t.x, t.z], 0.02))) continue;
        const t = ctx.put(q.k, P[0], l.y + FLOOR_UP, P[1], (it.ry || 0) + (q.ry || 0), Object.assign({ lv: it.lv, on: 'chao', it: null, key: `${it.id}/ao-lado/${q.key}`, why: q.why, c: q.c || null, sk: q.sk }, q.o || {}));
        if (t) t.r = r.map(r3); cursor[sd] += step * 0.1 + m.w + 0.04; side = sd; done = true; break;
      }
      if (!done) left.push(q);
    }
    return left;
  }
  // (beside the piece, or else against a wall near it)
  const near = (ctx, it, list, cabe) => byWall(ctx, it, beside(ctx, it, list, cabe), cabe);
  // ---- what stands on the floor against a wall near a piece, where nothing stands beside the piece itself: along the walls of its
  // storey, flush with a face clear of pieces, the nearest to the piece first — clear of the corridor, the doors, the stairs, where one
  // stands
  function byWall(ctx, it, list, cabe) {
    const { p } = ctx; if (!list.length) return []; const l = lvOf(p, it.lv); if (!l) return list;
    const R = runs(p, it.lv, 0.0, 0.5, ctx.look); const left = [];
    for (const q of list) {
      const m = COISA(q.k); if (!m) continue; let best = null, bd = 1e9;
      for (const r of R) for (let s = r.s0 + m.w / 2 + 0.03; s <= r.s1 - m.w / 2 - 0.03 + EPS; s += 0.1) {
        const x = r.x + r.tx * s + r.nx * (m.d / 2 + 0.02), z = r.z + r.tz * s + r.nz * (m.d / 2 + 0.02); const d = Math.hypot(x - it.x, z - it.z); if (d >= bd || d > 4) continue;
        const ry = Math.atan2(r.nx, r.nz); const c = Math.abs(Math.cos(ry)), sn = Math.abs(Math.sin(ry)); const hw = m.w / 2 * c + m.d / 2 * sn, hd = m.w / 2 * sn + m.d / 2 * c;
        const rr = [x - hw, z - hd, x + hw, z + hd]; if (!dentroR(rr, cabe) || !floorFree(p, it.lv, rr) || ctx.out.some(t => t.on === 'chao' && t.lv === it.lv && t.r && ovR(rr, t.r, 0.02))) continue;
        bd = d; best = { x, z, ry, rr };
      }
      if (!best) { left.push(q); continue; }
      const t = ctx.put(q.k, best.x, l.y + FLOOR_UP, best.z, best.ry + (q.ry || 0), Object.assign({ lv: it.lv, on: 'chao', key: `${it.id}/parede/${q.key}`, why: q.why, c: q.c || null, sk: q.sk }, q.o || {}));
      if (t) t.r = best.rr.map(r3);
    }
    return left;
  }
  // ---- what hangs: from pegs in a wall near the fire and the bar, else from the joists of a floor above them
  function hangFood(ctx, food) {
    const { b, p, W } = ctx; if (!ctx.near) return;
    const items = [];
    for (const k in HANG) { const q = food.get(k); if (!q) continue; const n = Math.min(3, Math.ceil(q.n / (k === 'horta' ? 1 : 1.5)));
      for (let i = 0; i < n; i++) { const kk = HANG[k][i % HANG[k].length]; if (kk) items.push({ k: kk, key: k + i, why: q.why }); } }
    for (const q of W.bens) if (q.como === 'presunto' || q.como === 'peixe-seco') for (let i = 0; i < Math.min(2, q.n); i++) items.push({ k: q.como, key: q.k + i, why: q.why });
    if (!items.length) return;
    // (near the fire and the bar first: the smoke cures what hangs over it)
    const lv = p.entryLv || 0;
    pendura(ctx, items, p.items.filter(it => it.lv === lv && (it.fire || it.kind === 'prateleira-bar' || it.kind === 'balcao' || it.kind === 'fogao' || it.kind === 'despensa')), { lv });
  }
  // ---- what hangs from a peg in a wall near some pieces (perto: within o.raio of the nearest — 4.5 m —, the nearest first), else —
  // o.teto, the default — from the joists of a floor above them: items [{ k, key, why, o }] on storey o.lv (the hall's), each with its peg,
  // clear of the openings and of what stands taller there; → what found no place. Two calls never take one place: the wall has an owner
  // (ctx.wallFree), a joist taken is kept (ctx.teto); o.tag names the keys of a call of its own (the tools of a trade on a wall: F7)
  function pendura(ctx, items, perto, o) {
    const { b, p } = ctx; o = o || {}; if (!items.length) return items;
    const lv = o.lv !== undefined ? o.lv : p.entryLv || 0; const l = lvOf(p, lv); if (!l) return items;
    const hot = perto || []; const raio = o.raio || 4.5; const tag = o.tag ? o.tag + '/' : ''; const used = ctx.teto || (ctx.teto = new Set());
    const dHot = (x, z) => hot.length ? Math.min(...hot.map(it => Math.hypot(x - it.x, z - it.z))) : 0;
    // the joists: points a hand from a wall under a floor above, low enough to reach, high over the heads and the pieces
    const spots = [];
    if (o.teto !== false) for (const r of runs(p, lv, 1.95, 2.0, ctx.look)) for (let s = r.s0 + 0.2; s <= r.s1 - 0.15; s += 0.42) {
      const x = r.x + r.tx * s + r.nx * 0.32, z = r.z + r.tz * s + r.nz * 0.32; const cy = ceilAt(p, l, x, z) - 0.05; if (!(cy - l.y >= 2.45 && cy - l.y <= 3.6)) continue;
      if (spots.some(q => Math.hypot(q.x - x, q.z - z) < 0.36)) continue; spots.push({ x, z, y: cy, kind: 'teto', ry: Math.atan2(r.nx, r.nz), d: dHot(x, z), at: `${r3(x)},${r3(z)}` });
    }
    // the pegs in a wall: 1.9 m up, clear of the openings and of what stands taller there
    const pegs = []; for (const r of runs(p, lv, 1.3, 1.95, ctx.look)) for (let s = r.s0 + 0.18; s <= r.s1 - 0.18; s += 0.38) { const x = r.x + r.tx * s, z = r.z + r.tz * s; const d = dHot(x, z); if (d < raio) pegs.push({ x, z, y: l.y + 1.92, kind: 'parede', r, ry: Math.atan2(r.nx, r.nz), d }); }
    // (the pegs first — what hangs there is seen against its wall, whatever the eye cuts away of a ceiling —, then the joists)
    const pool = pegs.sort((a, c) => a.d - c.d).concat(spots.sort((a, c) => a.d - c.d));
    let k = 0;
    for (let i = 0; i < items.length; i++) {
      const q = items[i]; const m = COISA(q.k); if (!m) continue; let at = null;
      while (k < pool.length && !at) { const s = pool[k++]; if (s.kind === 'teto' && (s.y - m.h - l.y < 1.95 || used.has(s.at))) continue; if (s.kind === 'parede' && !ctx.wallFree(s.x, s.z, Math.max(m.w, 0.12), s.y - m.h, s.y + 0.03)) continue; at = s; }
      if (at && at.kind === 'parede') ctx.wallTake(at.x, at.z, Math.max(m.w, 0.12), at.y - m.h, at.y + 0.03);
      if (!at) return items.slice(i);
      if (at.kind === 'teto') { used.add(at.at); ctx.put(q.k, at.x, at.y - m.h, at.z, at.ry + (hv(b, 60 + k) - 0.5) * 0.8, Object.assign({ lv, on: 'teto', key: `${tag}teto/${at.at}`, why: `${q.why} — pendurado nas vigas do soalho de cima` }, q.o || {})); }
      else {
        const out = Math.max(0.06, m.d / 2 + 0.012); const x = at.x + at.r.nx * out, z = at.z + at.r.nz * out;
        ctx.put('cavilha', at.x + at.r.nx * 0.04, at.y - 0.015, at.z + at.r.nz * 0.04, at.ry, { lv, on: 'parede', key: `${tag}cavilha/${r3(at.x)},${r3(at.z)}`, why: 'a cavilha de onde pende' });
        ctx.put(q.k, x, at.y - m.h - 0.004, z, at.ry, Object.assign({ lv, on: 'parede', key: `${tag}pende/${r3(at.x)},${r3(at.z)}`, why: `${q.why} — pendurado na parede` }, q.o || {}));
      }
    }
    return [];
  }
  // ---- the marks of charcoal: on the walls by the tables, at the height of one sitting and drinking
  function marks(ctx) {
    const { p, W } = ctx; if (!W.rabiscos || !ctx.near) return; const lv = p.entryLv || 0;
    riscos(ctx, W.rabiscos, { lv, perto: p.items.filter(it => it.lv === lv && TABLES[it.kind]), why: W.why.rabiscos });
  }
  // ---- the marks of the years on the walls (F7: the tavern's charcoal of its rounds; a wave's — the days of who is held in a cell, the
  // tallies of a barracks — by a count of the world its use's rule says, never a number of its own): n marks on the walls of storey o.lv,
  // the nearest to the pieces o.perto first, each in the band of heights o.y0 … o.y1 (a mark's foot from o.y0 + its share of o.dy), of the
  // models o.kinds, keyed o.tag/i, with the cause o.why; which model, which height, which order between as near — the building's id
  function riscos(ctx, n, o) {
    const { b, p } = ctx; o = o || {}; const lv = o.lv !== undefined ? o.lv : p.entryLv || 0; const l = lvOf(p, lv); if (!l || !(n > 0)) return 0;
    const near0 = o.perto || []; const kinds = o.kinds || ['rabisco-a', 'rabisco-b', 'rabisco-c', 'rabisco-d']; const tag = o.tag || 'rabisco';
    const y0 = o.y0 !== undefined ? o.y0 : 1.0, dy = o.dy !== undefined ? o.dy : 0.38;
    const R = runs(p, lv, o.r0 !== undefined ? o.r0 : 0.95, o.r1 !== undefined ? o.r1 : 1.6, ctx.look).filter(r => r.s1 - r.s0 > 0.4);
    const slots = []; for (const r of R) for (let s = r.s0 + 0.2; s <= r.s1 - 0.2; s += 0.34) { const x = r.x + r.tx * s, z = r.z + r.tz * s; slots.push({ r, s, x, z, d: near0.length ? Math.min(...near0.map(t => Math.hypot(x - t.x, z - t.z))) : 0 }); }
    slots.sort((a, c) => a.d - c.d || hv(b, Math.round(a.s * 100)) - hv(b, Math.round(c.s * 100)));
    let i = 0;
    for (let j = 0; i < n && j < slots.length; j++) {
      const s = slots[j]; const k = kinds[Math.floor(hv(b, 70 + i) * kinds.length)]; const m = COISA(k); if (!m) continue;
      const y = l.y + y0 + hv(b, 80 + i) * dy; const out = m.d / 2 + 0.002; if (!ctx.wallFree(s.x, s.z, m.w, y, y + m.h)) continue; ctx.wallTake(s.x, s.z, m.w, y, y + m.h); i++;
      ctx.put(k, s.x + s.r.nx * out, y, s.z + s.r.nz * out, Math.atan2(s.r.nx, s.r.nz), { lv, on: 'parede', key: `${tag}/${i}`, why: o.why || '' });
    }
    return i;
  }

  // ---- the house: the family's table, the food of the pantry, its goods, the cloth of a people that weaves
  const CORE = ['mesa-casa', 'mesa', 'mesa-parede', 'mesa-baixa', 'esteira-comer', 'mesa-terreiro', 'bancada'];
  function house(ctx) {
    if (G.DentroCasa) { G.DentroCasa.pendura(ctx, KIT); if (G.DentroCasa.poeRolos) G.DentroCasa.poeRolos(ctx, KIT); } // (on the wall by the wide side: what they live on; in the corner: the mats of the night, rolled)
    const { b, p, W, S } = ctx; const food = new Map(W.comida.map(q => [q.k, q]));
    // (the table the family eats at: the plan's core — D-196 —, a free top of it. The bowls first, one for each who eats there; the bread and the dish among them only once the supper is
    // cooked: a table was laid at three in the morning, L-2902)
    let table = null; for (const k of CORE) { table = S.find(s => s.k === 'tampo' && s.it.kind === k); if (table) break; }
    const dishK = ['arroz', 'fruta', 'ovos', 'horta', 'leite', 'cevada', 'sorgo', 'carne', 'peixe'].find(k => food.has(k)), DC = G.DentroCasa, MESAS = DC && DC.mesas ? DC.mesas(b, p) : [];
    if (MESAS.length) DC.poeMesas(ctx, KIT, MESAS, (dishK && DISH[dishK][1]) || [172, 132, 80]);
    if (table && ctx.near && MESAS.some(m => m.cheia)) {
      const L = [];
      const bread = W.comida.filter(q => q.pao); if (bread.length) L.push({ k: 'pao', key: 'pao', why: `pão: ${bread.map(q => q.k).join(' e ')} na despensa (G.Origem)` });
      const milho = food.get('milho'); if (milho) L.push({ k: 'tortilhas', key: 'tortilhas', why: milho.why });
      if (dishK) { const dsh = DISH[dishK]; L.push({ k: dsh[0], key: 'prato', why: `${food.get(dishK).why}: a comida da casa`, c: dsh[1] ? { comida: dsh[1] } : null }); }
      const cheese = W.bens.find(q => q.k === 'queijo'); if (cheese) L.push({ k: 'queijo', key: 'queijo', why: cheese.why });
      scatter(ctx, table, L);
    }
    // (the chest: the blankets folded on it, where the people weaves or the house has cloth)
    const chest = S.find(s => s.k === 'tampo' && s.it.kind === 'arca'); const tec = W.bens.find(q => q.k === 'tecido');
    if (chest && (tec || W.weave) && ctx.near) pack(ctx, chest.it, chest, [{ k: 'pano-dobrado', key: 'pano', why: tec ? tec.why : W.why.pano, sc: Math.min(1, (chest.w - 0.06) / 0.42) }], { room: chest.room, from: Math.max(0, (chest.w - 0.44) / 2) });
    // (the pots of the house's ware, the jars of its wine and oil and honey: by the fire on the floor)
    const fire = p.items.find(it => it.fire) || p.items.find(it => it.kind === 'arca' || it.kind === 'jarros');
    if (fire && ctx.near) {
      const L = [];
      for (const q of W.bens) { if (q.como === 'potes') for (let i = 0; i < Math.min(2, q.n); i++) L.push({ k: W.barro ? 'pote' : 'jarro-madeira', key: 'pote' + i, why: q.why, c: { liquido: [40, 30, 24] } });
        else if (q.como === 'anforeta' || q.como === 'pote') L.push({ k: W.barro ? q.como : 'jarro-madeira', key: q.k, why: q.why, c: { liquido: DRINK[q.k] || [40, 30, 24] } }); }
      const grain = W.comida.filter(q => ['trigo', 'cevada', 'sorgo', 'arroz', 'milho'].includes(q.k)).reduce((n, q) => n + q.n, 0);
      if (grain >= 1) L.push({ k: 'saco', key: 'saco', why: `o grão da despensa (${grain.toFixed(1)})`, sk: W.weave ? 'pano' : 'couro' });
      if (W.lenha && fire.fire && !p.items.some(it => it.kind === 'lenha')) L.unshift({ k: 'lenha', key: 'lenha', why: `a lenha do fogo: ${W.lenha.why}`, o: { st: 4 - W.lenha.q } });
      near(ctx, fire, L);
    }
    hearth(ctx, food, false); hangFood(ctx, food); if (MESAS.length) DC.canto(ctx, KIT, MESAS);
    if (DC && DC.poeCriancas) { DC.poeCriancas(ctx, KIT, MESAS); DC.poePorta(ctx, KIT); DC.poeCobertas(ctx, KIT); } // (the toys on the floor, the baby's bands by the fire; and what the door tells the street)
  }

  // ---- the light of each people (W.luz, G.Atmos.LUZ — D-1012): its own lamp on the tables with people at them in a tavern and on its
  // counter, on the family's table, on a bench of work — the lucerna of clay (of bronze in the rich house of Rome), the open saucer of the
  // Nile, the soapstone of the north, the stone lamp on its tall foot of the dawn of the cities —, or a candle where the people lights
  // candles; the tavern's hall lit on its walls, a lamp on its little shelf or the ocote of the lake in its holder; the ocote on the wall by
  // where a household of the lake sits, the brazier of clay on the floor by it, the lantern of horn hung by the door. Lit with someone awake
  // inside in the dark (W.luz.acesa), out otherwise; nothing where there is nothing to burn — and nothing a people never lit itself with
  // (the lamp a thing of a room is lit by, for whoever puts one where they work — KIT.luzDe: the kind, its words, what is left of it, its oil, its light; and `parede`, the same of the one on the walls)
  function luzDe(ctx) {
    const { b, W } = ctx; const L = W.luz, A = G.Atmos; if (!L) return { kind: null };
    // (the lamp of the people's — none for the lake's —, or its candle: one or the other, by the building's id, where it has both. A tavern
    // burns both by the ledger, and shows both: the candle on its tables, the lamp on its walls, L-2425)
    const both = b.type === 'taverna' && !!L.k && !!L.oleo && !!L.cera && !!COISA(L.k) && !!COISA('vela');
    const kind = both ? 'vela' : L.k && L.oleo && (!L.cera || hv(b, 11) < 0.6) ? L.k : L.cera ? 'vela' : null;
    const what = k => (k === 'vela' ? A.LUZ_NOME.vela : `${A.LUZ_NOME[k] || k} ${A.MAT_NOME[L.mat] || ''}`.trim());
    // (as much of the candle as the night has left — its stage, cera0 whole … cera3 a stub —, the oil left in the lamp: D-749; the light of
    // the flame by what burns in it — G.Luz3D.LAMPS: the olive's, the seal's, the oil with salt —; the oil seen in an open lamp)
    const de = k => ({ kind: k, why: k ? `${what(k)}: ${L.why}` : '', burn: k === 'vela' ? { vs: Math.min(3, Math.floor((1 - L.vela) * 4 + 1e-6)) } : { oil: L.azeite },
      oilC: k && k !== 'vela' ? { liquido: DRINK[L.oleo] || DRINK.azeite } : null, luzK: k === 'vela' ? 'vela' : L.luz });
    return Object.assign({ what, parede: de(both ? L.k : kind) }, de(kind));
  }
  // the charms of the children who grew up in a Roman house, each by its cord on a nail of the altar, from its two upper corners inward (G.CasaAssina.bulas says whose: L-2959t)
  function bulas(ctx) {
    const { b, p, W } = ctx, As = G.CasaAssina, m = COISA('bula'); if (!m || !As || !As.bulas || W.civ !== 'romano') return; const it = p.items.find(q => q.kind === 'quadro-larario' || q.kind === 'edicula'), l = it && lvOf(p, it.lv); if (!l) return;
    const s = Math.sin(it.ry || 0), c = Math.cos(it.ry || 0), z = (it.kind === 'edicula' ? it.d + 0.014 : 0.036) - it.d / 2; // (before the niche's posts; before the painted sheet)
    As.bulas(b).forEach((id, k) => { const u = (k % 2 ? 1 : -1) * (it.w / 2 - 0.05 - 0.09 * (k >> 1)), v = G.person ? G.person(id) : G.S.villagers.get(id);
      ctx.put('bula', it.x + u * c + z * s, l.y + (it.y || 0) + it.h - 0.05 - 0.04 * (k >> 1) - m.h, it.z - u * s + z * c, it.ry || 0, { lv: it.lv, on: 'parede', key: 'bula/' + id, why: `a bula que ${(v && v.name) || 'uma criança da casa'} usou até crescer, no larário da casa em que cresceu` }); });
  }
  // the lantern of horn hung by the door, inside: the one to go out with at night — on a peg of the wall a few steps from the door. It is the door's own: it takes its peg
  // before the strings of the kitchen do, and the houses whose plans leave the wall beside the door to the window and the stair give it up to three steps and a half (L-2961)
  function saida(ctx) {
    const { p, W } = ctx, L = W.luz; if (!L || !L.lanterna || !ctx.near || !COISA('lanterna')) return; const d = doorAt(p); if (!d || d.lv !== (p.entryLv || 0)) return;
    pendura(ctx, [{ k: 'lanterna', key: 'lanterna', why: `${L.lanterna.why} — ${L.why}`, o: { lit: L.acesa ? 1 : 0, lmat: L.mat === 'bronze' ? 'bronze' : W.metal || 'madeira', luz: 'lanterna' } }], [{ x: d.cx + d.nx * 0.6, z: d.cz + d.nz * 0.6 }], { lv: d.lv, teto: false, raio: 3.4, tag: 'porta' });
  }
  function lamps(ctx) {
    const { b, p, W, S } = ctx; const L = W.luz; if (!L) return; const A = G.Atmos;
    const { kind, what, why, burn, oilC, luzK, parede: M } = luzDe(ctx), kw = M.kind;
    const lit = L.acesa ? 1 : 0;
    // (a seat's rooms have each its own light, laid with what is on its tables: js/dentro-poder3d.js)
    if (kind && COISA(kind) && !W.poder) {
      const spots = [];
      if (b.type === 'taverna') {
        if (ctx.tableGuests) for (const [s] of ctx.tableGuests) spots.push(s);
        const counter = S.find(s => s.k === 'tampo' && (s.it.kind === 'balcao' || s.it.kind === 'balcao-alvenaria')); if (counter) spots.push(counter);
      } else {
        let t = null; for (const k of CORE) { t = S.find(s => s.k === 'tampo' && s.it.kind === k); if (t) break; }
        if (t) spots.push(t);
      }
      // (the free point of each top nearest its middle: the lamp among the cups, never in one)
      // (on a counter, at one end of it — the keeper works the middle —; on a table, among the cups)
      let put = 0;
      for (const s of spots.slice(0, 8)) { const bar = s.it.kind === 'balcao' || s.it.kind === 'balcao-alvenaria'; const end = hv(b, 13) < 0.5 ? -1 : 1;
        put += scatter(ctx, s, [{ k: kind, key: 'luz', why, ry: (hv(b, 12 + s.it.k) - 0.5) * 2.4, at: bar ? [end * (s.w / 2 - 0.1), 0] : null, c: oilC, o: Object.assign({ lit, lmat: L.mat, luz: luzK }, burn) }]).length; }
      // (a household with no top to set it on — the eating bench of Rome, of Greece, of the north; a table full — the lamp on its little shelf
      // on the wall by where the family eats, else by its fire: the light the within says burns has its place, D-1012)
      const lv0 = p.entryLv || 0; const l0 = lvOf(p, lv0);
      if (b.type !== 'taverna' && !put && l0 && COISA('suporte')) {
        const by0 = p.items.find(it => it.lv === lv0 && (it.kind === 'banco-comer' || CORE.includes(it.kind))) || p.items.find(it => it.lv === lv0 && it.fire);
        const sm = COISA('suporte'), lm = COISA(kind); const al = by0 ? soTabua(ctx, lv0, by0, 1.45, sm.h + lm.h) : null, q = al && al.q;
        // (no wall left but the one of the street door, behind who comes in — it gives way to whoever looks in from the doorway: the flame hung in mid-air, its
        // little shelf a weave of dots. Then the lamp stands in the hollow of the wall, on its lip, the flame toward the room; or at an end of the chest, L-2699g)
        if (q && (deCostas(p, q) || al.perto) && pousada(ctx, lv0, kind, lm, { why, lit, c: oilC, o: Object.assign({ lit, lmat: L.mat, luz: luzK }, burn) })) { /* it has its place */ }
        // (under a loft the shelf comes down: no flame burns a hand under the boards — L-2699h)
        else if (q && !al.perto) { const ry = Math.atan2(q.r.nx, q.r.nz); const y = l0.y + al.y; const o = sm.d / 2 + 0.002; ctx.wallTake(q.x, q.z, 0.22, y - 0.03, y + sm.h + lm.h);
          ctx.put('suporte', q.x + q.r.nx * o, y, q.z + q.r.nz * o, ry, { lv: lv0, on: 'parede', key: 'parede-luz/0', why: `o suporte de ${what(kind)} junto de onde a família come: ${L.why}` });
          ctx.put(kind, q.x + q.r.nx * (o + 0.012), y + sm.h, q.z + q.r.nz * (o + 0.012), ry, Object.assign({ lv: lv0, on: 'parede', key: `parede-luz/0/${kind}`, why, lit, lmat: L.mat, luz: luzK, c: oilC }, burn)); }
        // (the round hut: no straight wall to hang a shelf on; no place on the walls but under the boards — the lamp on the floor by the hearth)
        else { const fire = p.items.find(it => it.lv === lv0 && it.fire); if (fire) near(ctx, fire, [{ k: kind, key: 'luz-chao', why: `${what(kind)} no chão junto do fogo: ${L.why}`, c: oilC, o: Object.assign({ lit, lmat: L.mat, luz: luzK }, burn) }]); }
      }
    }
    if (kind && COISA(kind)) council(ctx, { k: kind, luz: luzK, why, c: oilC, mat: L.mat, burn }); else if (L.braseira && COISA('braseira')) council(ctx, { k: 'braseira', luz: 'braseira', why: `${L.braseira.why} — ${L.why}`, c: null, mat: 'barro', burn: null });
    const lv = p.entryLv || 0; const l = lvOf(p, lv); if (!l) return;
    const pine = L.tocha && COISA(L.tocha.k) && !W.poder ? L.tocha : null; // (a seat's rooms hang each its own)
    // (the lights on the walls of a tavern's hall — the light of a room people sit in at night —: one for every eighteen square metres of it,
    // four at most, a hand over the heads of who sits, clear of the windows, the doors and what stands against the wall; the first by the
    // tables, the others as far from each other as the walls allow: the people's lamp on its little shelf, or the ocote of the lake)
    if (b.type === 'taverna') {
      const wallK = pine ? pine.k : kw && COISA(kw) && COISA('suporte') ? kw : null;
      const hall = wallK ? p.rooms.filter(m => m.lv === lv && !m.open && !m.circ).sort((a, c) => (c.r[2] - c.r[0]) * (c.r[3] - c.r[1]) - (a.r[2] - a.r[0]) * (a.r[3] - a.r[1]))[0] : null;
      if (hall) {
        const area = (hall.r[2] - hall.r[0]) * (hall.r[3] - hall.r[1]); const n = G.clamp(Math.round(area / 18), 1, 4);
        const tabs = p.items.filter(it => it.lv === lv && TABLES[it.kind]);
        if (pine) { const m = COISA(pine.k); const got = wallSpots(ctx, lv, n, q => inR(hall.r, q.x, q.z, 0.4), tabs, OCOTE_Y, m.h);
          got.forEach((q, i) => onWall(ctx, pine.k, q, lv, l.y + OCOTE_Y, { key: `parede-luz/${i}/${pine.k}`, why: `${A.LUZ_NOME.ocote} do salão (${area.toFixed(0)} m²): ${pine.why} — ${L.why}`, lit, lmat: L.mat, luz: 'tocha' })); }
        else { const sm = COISA('suporte'); const lm = COISA(kw); const got = wallSpots(ctx, lv, n, q => inR(hall.r, q.x, q.z, 0.4), tabs, 1.45, sm.h + lm.h);
          got.forEach((q, i) => {
            const ry = Math.atan2(q.r.nx, q.r.nz); const y = l.y + 1.45; const o = sm.d / 2 + 0.002; ctx.wallTake(q.x, q.z, 0.22, y - 0.03, y + sm.h + lm.h);
            ctx.put('suporte', q.x + q.r.nx * o, y, q.z + q.r.nz * o, ry, { lv, on: 'parede', key: `parede-luz/${i}`, why: `o suporte de uma lamparina do salão (${area.toFixed(0)} m²): ${L.why}` });
            ctx.put(kw, q.x + q.r.nx * (o + 0.012), y + sm.h, q.z + q.r.nz * (o + 0.012), ry, Object.assign({ lv, on: 'parede', key: `parede-luz/${i}/${kw}`, why: M.why, lit, lmat: L.mat, luz: M.luzK, c: M.oilC }, M.burn));
          }); }
      }
    }
    // (where a household sits — its table, its eating bench, else its fire; a tavern's guests, at its tables: the ocote of the lake on the
    // wall by it, the brazier of clay on the floor by it)
    let core = null; for (const k of b.type === 'taverna' ? Object.keys(TABLES) : CORE.concat('banco-comer')) { core = p.items.find(it => it.lv === lv && it.kind === k); if (core) break; }
    const by = core || p.items.find(it => it.lv === lv && it.fire) || null;
    if (pine && by && b.type !== 'taverna') { const m = COISA(pine.k); const q = umaLuz(ctx, lv, by, OCOTE_Y, m.h, m.w / 2 + 0.02);
      if (q) onWall(ctx, pine.k, q, lv, l.y + OCOTE_Y, { key: `${pine.k}/${by.id}`, why: `${pine.why} — ${L.why}`, lit, lmat: L.mat, luz: 'tocha' });
      // (a small house whose walls are nearly all taken: the holder, a palm wide, in the first stretch it fits; else the splinters burn in a dish of clay on the floor by the fire. The light the within says burns came
      // from nowhere: L-2959r)
      else if (ctx.near && COISA('braseira')) near(ctx, by, [{ k: 'braseira', key: 'luz-chao', why: `as lascas de ocote numa braseira no chão, que as paredes estão tomadas: ${pine.why} — ${L.why}`, o: { lit, lmat: 'barro', luz: 'braseira' } }]); }
    if (L.braseira && by && ctx.near && COISA('braseira')) near(ctx, by, [{ k: 'braseira', key: 'braseira', why: `${L.braseira.why} — ${L.why}`, o: { lit, lmat: 'barro', luz: 'braseira' } }]);
  }
  // the council's table (D-1309): a light at each corner of the sheet of the realm, its flame toward the map — the people's lamp, or its candle; on the
  // lake, which lights no lamp, a brazier of clay with its embers. Lit in the dark with someone awake, as every lamp; and in a hall its windows
  // leave dim (G.Luz3D.clara, by its plan) at noon too, while somebody is awake in the palace (W.conselho) — as the stands at its walls burn
  const SOMBRIA = 0.25;
  function council(ctx, q) {
    const { p, W, S } = ctx; const s = S.find(z => z.k === 'tampo' && z.it.kind === 'mesa-conselho'); if (!s) return; const it = s.it, mo = COISA(q.k), r = Math.max(mo.w, mo.d) / 2;
    const m = p.rooms.find(z => z.id === it.room); const dim = !!m && !!G.Luz3D && !!G.Luz3D.clara && G.Luz3D.clara(p, m) < SOMBRIA; const lit = W.luz.acesa || (dim && W.conselho) ? 1 : 0;
    const why = `${q.why.replace(/; (acesa|apagada): [^;]*$/, '')}; à mesa do conselho${dim ? ', numa sala que as janelas deixam sombria' : ''}; ${lit ? `acesa: alguém acordado no palácio${W.luz.acesa ? ', no escuro' : ', de dia também'}` : `apagada: ${W.conselho ? 'de dia as janelas bastam' : 'ninguém acordado no palácio'}`}`;
    const F = G.Mapa3D && G.Mapa3D.mede ? G.Mapa3D.mede(it) : { w: it.w * 0.45 }; const a = Math.min(it.w / 2 - r - 0.06, F.w / 2 + r + 0.08), n = Math.min(it.d / 2 - r - 0.06, (F.d || it.d * 0.6) / 2 - 0.05); if (!(a > r)) return;
    for (const sd of [-1, 1]) for (const [j, na] of (n > r + 0.03 ? [-n, n] : [0]).entries()) { const P = frame(it)(sd * a, na); ctx.put(q.k, P[0], s.y, P[1], (it.ry || 0) - sd * Math.PI / 2, Object.assign({ lv: it.lv, on: 'tampo', it: it.id, key: `${it.id}/conselho/${(sd < 0 ? 0 : 1) + 2 * j}`, why, lit, dia: dim ? 1 : 0, lmat: q.mat, luz: q.luz, c: q.c, conselho: 1 }, q.burn || {})); }
  }
  const OCOTE_Y = 1.3; // (the holder of the ocote on the wall: its foot over the floor — the flame a little over the heads)
  // (the one light of a household on a wall, by where it eats or by its fire. In a house whose picture the door shows — plan.quadro, D-1493 — it hangs where that
  // picture has it: not on the wall of the door, behind who comes in, nor within a forearm of the trade's sign, while any other wall takes it. The only light of
  // the night was behind the door in 34 of 114 houses of the lake: L-2904i)
  function umaLuz(ctx, lv, by, y0, h, folga) { // (folga: half the wall the holder itself takes, for a house with no more than that free)
    const p = ctx.p, Q = p.quadro; let q = null;
    if (Q) { const n = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[p.side || 'S'], s = p.items.find(it => it.id === Q.sinal), e = 0.4;
      q = wallSpots(ctx, lv, 1, c => c.r.nx * n[0] + c.r.nz * n[1] > -0.5 && !(s && c.x > s.r[0] - e && c.x < s.r[2] + e && c.z > s.r[1] - e && c.z < s.r[3] + e), [by], y0, h)[0]; }
    return q || wallSpots(ctx, lv, 1, () => true, [by], y0, h)[0] || ringSpots(ctx, lv, 1, [by], y0, h)[0] || (folga ? wallSpots(ctx, lv, 1, () => true, [by], y0, h, undefined, folga)[0] : null);
  }
  // (umaLuz, and how high its shelf hangs: at y0 — and under a floor, as much lower as leaves the flame, h over the shelf, CHAMA_LIVRE below that floor's
  // boards, as far as the wall is free there; no room for it under the shelf: another place on the walls, at the lower height — L-2699h)
  const CHAMA_LIVRE = 0.45, CHAMA_PERTO = 0.3, TABUADO = 0.2;
  function soTabua(ctx, lv, by, y0, h) {
    const q = umaLuz(ctx, lv, by, y0, h), l = lvOf(ctx.p, lv); if (!q) return null; const teto = c => ceilAt(ctx.p, l, c.x + c.r.nx * 0.12, c.z + c.r.nz * 0.12) - l.y - h, y1 = Math.max(1, teto(q) - CHAMA_LIVRE); if (y1 >= y0) return { q, y: y0 };
    let y = y1; while (y < y0 && !ctx.wallFree(q.x, q.z, 0.22, l.y + y - 0.03, l.y + y + h)) y += 0.05; y = r3(Math.min(y, y0)); if (teto(q) - y >= CHAMA_PERTO) return { q, y };
    const r = umaLuz(ctx, lv, by, y1, h); return r && teto(r) - y1 >= CHAMA_PERTO ? { q: r, y: r3(y1) } : { q, y, perto: 1 };
  }
  // (is a point of a wall on the one of the street door, looking away from who comes in?)
  const deCostas = (p, q) => { const n = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[p.side || 'S']; return q.r.nx * n[0] + q.r.nz * n[1] < -0.5; };
  // (a household's lamp off the walls: in an empty hollow of them — its flame a finger inside the room, for its light —, else at an end of the chest)
  function pousada(ctx, lv, k, m, o) {
    const s = ctx.S.find(z => z.k === 'prateleira' && z.it.kind === 'nicho' && z.lv === lv && !ctx.out.some(t => t.it === z.it.id));
    if (s) { const P = frame(s.it)(0, s.it.d / 2 - m.d / 2 + 0.035); return !!ctx.put(k, P[0], s.y, P[1], s.it.ry || 0, Object.assign({ lv, on: 'prateleira', it: s.it.id, key: `${s.it.id}/luz`, why: o.why, c: o.c, adiante: 0.2 }, o.o)); }
    const a = ctx.S.find(z => z.k === 'tampo' && z.it.kind === 'arca' && z.lv === lv);
    return !!a && scatter(ctx, a, [{ k, key: 'luz', why: o.why, ry: 0, at: [(hv(ctx.b, 15) < 0.5 ? -1 : 1) * (a.w / 2 - 0.1), 0], c: o.c, o: o.o }]).length > 0;
  }
  // (n points on the walls of a storey for a light — a hand over the heads, clear of what is on the wall between y0 and y0 + h —: the first
  // nearest the pieces near (the tables, the place of the family), the others as far from each other as the walls allow; inside: which count —
  // of { x, z, r: the stretch of wall it is on, whose nx, nz look into the room })
  function wallSpots(ctx, lv, n, inside, near0, y0, h, parte, folga = 0.22) {
    const { b, p } = ctx; const l = lvOf(p, lv); const cand = [];
    for (const r of runs(p, lv, 1.3, 1.85, ctx.look, parte)) for (let s = r.s0 + 0.15; s <= r.s1 - 0.15 + EPS; s += 0.25) { const x = r.x + r.tx * s, z = r.z + r.tz * s; if (!inside({ x, z, r })) continue; cand.push({ r, x, z, d: near0.length ? Math.min(...near0.map(t => Math.hypot(t.x - x, t.z - z))) : 0 }); }
    const got = []; cand.sort((a, c) => a.d - c.d || hv(b, Math.round(a.x * 40 + a.z * 7)) - hv(b, Math.round(c.x * 40 + c.z * 7)));
    for (let i = cand.length - 1; i >= 0; i--) if (!ctx.wallFree(cand[i].x, cand[i].z, folga, l.y + y0 - 0.03, l.y + y0 + h)) cand.splice(i, 1);
    while (got.length < n && cand.length) { let best = null, bs = -1; for (const q of cand) { const s = got.length ? Math.min(...got.map(g => Math.hypot(g.x - q.x, g.z - q.z))) : 1e9 - q.d; if (got.length && s < 2.4) continue; if (s > bs) { bs = s; best = q; } } if (!best) break; got.push(best); }
    return got;
  }
  // (every point of a storey's walls a thing may be put at, a quarter of a metre apart, inside what the test says, the ones nearest the pieces given
  // first: each { r: its run, s: along it, x, z } — for who hangs things of their own sizes, in one room)
  function wallPoints(ctx, lv, inside, near0) {
    const { b, p } = ctx; const cand = []; for (const r of runs(p, lv, 1.0, 1.95, ctx.look)) for (let s = r.s0 + 0.08; s <= r.s1 - 0.08 + EPS; s += 0.25) { const x = r.x + r.tx * s, z = r.z + r.tz * s; if (inside({ x: x + r.nx * 0.12, z: z + r.nz * 0.12 })) cand.push({ r, s, s0: r.s0, s1: r.s1, x, z, d: near0 && near0.length ? Math.min(...near0.map(it => Math.hypot(it.x - x, it.z - z))) : 0 }); }
    return cand.sort((a, c) => a.d - c.d || hv(b, Math.round(a.x * 40 + a.z * 7)) - hv(b, Math.round(c.x * 40 + c.z * 7)));
  }
  // (the same on the ring wall of a round hut — its inner face, which the plan keeps as its shell, not as a wall of its own (L-2254):
  // a point every quarter of a metre round it, clear of its openings, of the pieces against it between y0 and y0 + h — the shelf, the
  // rail of the baskets — and of a fire, over the floor of its room, the wall there free; the face's turn over the width of a light,
  // a few millimetres, is the wall's)
  function ringSpots(ctx, lv, n, near0, y0, h) {
    const { b, p } = ctx; const sh = p.shell; const l = lvOf(p, lv); if (!sh || sh.kind !== 'round' || !l || !(n > 0)) return [];
    const C = G.Interiors.CELL; const R = sh.r - sh.t; if (!(R > 0.6)) return [];
    const holes = []; for (const q of p.holes) { const w = p.walls.find(x => x.id === q.wall); if (!w || w.lv !== lv) continue; const hy0 = q.sill || 0; if (q.door < 0 && (hy0 + q.h < y0 - 0.05 || hy0 > y0 + h + 0.05)) continue;
      const len = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; holes.push([w.a[0] + (w.b[0] - w.a[0]) / len * q.at, w.a[1] + (w.b[1] - w.a[1]) / len * q.at, q.w / 2 + 0.3]); }
    const tall = p.items.filter(it => it.lv === lv && (it.fire || ((it.y || 0) + topOf(it, ctx.look) > y0 - 0.05 && (it.y || 0) < y0 + h + 0.05)));
    const cand = []; const n0 = Math.max(8, Math.floor(TAU * R / 0.25));
    for (let i = 0; i < n0; i++) { const a = i * TAU / n0; const c = Math.cos(a), s = Math.sin(a); const x = sh.cx + c * R, z = sh.cz + s * R; const ix = x - c * 0.14, iz = z - s * 0.14;
      if (holes.some(q => Math.hypot(q[0] - x, q[1] - z) < q[2])) continue;
      if (tall.some(it => rectsOf(it).some(r => inR(r, ix, iz, it.fire ? 0.6 : 0.15)))) continue;
      const cl = cellAt(p, lv, ix, iz); if (cl === C.WALL || cl === C.OUT || cl === C.VOID) continue;
      if (!ctx.wallFree(x, z, 0.22, l.y + y0 - 0.03, l.y + y0 + h)) continue;
      cand.push({ r: { nx: -c, nz: -s, tx: -s, tz: c }, x, z, d: near0.length ? Math.round(Math.min(...near0.map(t => Math.hypot(t.x - x, t.z - z))) * 100) / 100 : 0, i }); } // (to the centimetre: the fire in the middle of the hut is as near to every point, the id says which)
    cand.sort((a, c) => a.d - c.d || hv(b, 900 + a.i) - hv(b, 900 + c.i));
    const got = []; while (got.length < n && cand.length) { let best = null, bs = -1; for (const q of cand) { const s = got.length ? Math.min(...got.map(g => Math.hypot(g.x - q.x, g.z - q.z))) : 1e9 - q.d; if (got.length && s < 2.4) continue; if (s > bs) { bs = s; best = q; } } if (!best) break; got.push(best); }
    return got;
  }
  // (a thing that stands out of a wall on its own — the ocote's holder —: its back on the wall's face at the point, its foot at y)
  function onWall(ctx, k, q, lv, y, o) {
    const m = COISA(k); if (!m) return null; const ry = Math.atan2(q.r.nx, q.r.nz); const out = m.d / 2 + 0.002; ctx.wallTake(q.x, q.z, Math.max(0.22, m.w), y - 0.03, y + m.h);
    return ctx.put(k, q.x + q.r.nx * out, y, q.z + q.r.nz * out, ry, Object.assign({ lv, on: 'parede' }, o));
  }
  // ---- the cloth: the hanging on the wall behind the musician, the rug on his stage (a people that weaves; a house rich now); the
  // rug — or the pelt — of a rich house on its floor
  function cloth(ctx) {
    const { b, p, W, S } = ctx; const C = W.pano; if (!C) return; const molde = k => (D.pano ? D.pano(k, W, C) : null); // (molde: the shape its people's loom gives it — casa-panos.js, D-1547)
    // (a seat of power's cloth is where its people live — the family's room, the bedroom, the hall of audience —, never over the dressed walls of
    // the throne's hall nor on a kitchen's floor: D-1104. A room the noble art dresses has its own cloths: a workshop's hanging went through the painted mat
    // of the Nile's family)
    const veste = G.Sala3D && G.Sala3D.rooms ? G.Sala3D.rooms(b, p) : NONE_, sala = W.poder ? ['familia', 'aposento', 'audiencia'].map(fn => p.rooms.find(m => m.fn === fn)).find(m => m && !veste.includes(m)) : null; if (W.poder && !sala) return;
    const lv = sala ? sala.lv : p.entryLv || 0; const l = lvOf(p, lv); if (!l) return;
    const stage = p.items.find(it => it.kind === 'estrado-musico');
    if (C.tapecaria && COISA('tapecaria')) {
      const R = runs(p, lv, 0.62, 1.98, ctx.look).filter(r => r.s1 - r.s0 >= 0.95 && !ctx.doQuadro(r.x + r.tx * (r.s0 + r.s1) / 2, r.z + r.tz * (r.s0 + r.s1) / 2, l.y + 0.62, l.y + 1.98) && (!sala || inR(sala.r, r.x + r.tx * (r.s0 + r.s1) / 2 + r.nx * 0.12, r.z + r.tz * (r.s0 + r.s1) / 2 + r.nz * 0.12, 0))); const at = stage ? [stage.x, stage.z] : null;
      const score = r => { const s = (r.s0 + r.s1) / 2; const x = r.x + r.tx * s, z = r.z + r.tz * s; return at ? Math.hypot(x - at[0], z - at[1]) : -(r.s1 - r.s0); };
      const r = R.sort((a, c) => score(a) - score(c))[0];
      if (r) { const w = Math.min(1.25, r.s1 - r.s0 - 0.1); let s = (r.s0 + r.s1) / 2; if (at) s = G.clamp((at[0] - r.x) * r.tx + (at[1] - r.z) * r.tz, r.s0 + w / 2, r.s1 - w / 2);
        const m = COISA('tapecaria'); const fx = r.x + r.tx * s, fz = r.z + r.tz * s; const x = fx + r.nx * (m.d / 2 + 0.004), z = fz + r.nz * (m.d / 2 + 0.004);
        if (ctx.wallFree(fx, fz, w, l.y + 0.64, l.y + 0.64 + m.h)) { ctx.wallTake(fx, fz, w, l.y + 0.64, l.y + 0.64 + m.h); ctx.put('tapecaria', x, l.y + 0.64, z, Math.atan2(r.nx, r.nz), { lv, on: 'parede', key: 'tapecaria', why: C.why, s: [w / m.w, 1, 1], pcor: C.cor, molde: molde('tapecaria') }); } }
    }
    if (stage && W.weave && COISA('tapete')) { const top = S.find(s => s.it === stage && s.k === 'tampo'); const P = [stage.x, stage.z]; const y = top ? top.y : lvOf(p, stage.lv).y + (stage.y || 0) + FLOOR_UP + stage.h;
      ctx.put('tapete', P[0], y, P[1], stage.ry || 0, { lv: stage.lv, on: 'tampo', it: stage.id, key: 'tapete-estrado', why: `o tapete do músico: ${C.why}`, s: [(stage.w - 0.16) / 1.6, 1, (stage.d - 0.16) / 1.0], pcor: C.cor, molde: D.pano ? D.pano('tapete', W, { pele: 0 }) : null }); }
    // (a house's floor: where the family sits by the fire — the largest clear patch of the room with the fire, nearest its middle)
    if (C.tapete && b.type !== 'taverna' && ctx.near) {
      const fire = sala ? p.items.find(it => it.room === sala.id) : p.items.find(it => it.fire) || p.items[0]; if (!fire) return; const room = p.rooms.find(m => m.id === fire.room) || p.rooms[0]; if (!room) return;
      const r = room.r; const cx = (r[0] + r[2]) / 2, cz = (r[1] + r[3]) / 2; let best = null, bd = 1e9;
      for (const sc of [1, 0.8, 0.65]) for (const turn of [0, 1]) { const w = (turn ? 1.0 : 1.6) * sc, d = (turn ? 1.6 : 1.0) * sc;
        for (let z = r[1] + d / 2 + 0.05; z <= r[3] - d / 2 - 0.05; z += 0.125) for (let x = r[0] + w / 2 + 0.05; x <= r[2] - w / 2 - 0.05; x += 0.125) {
          const lim = bd - (1 - sc) * 2; if (lim < 1e6 && (x - cx) * (x - cx) + (z - cz) * (z - cz) > lim * lim + 1e-6) continue; // (farther from the middle than one that goes: not asked — a palace's hall has forty thousand places, D-1072)
          const dd = Math.hypot(x - cx, z - cz) + (1 - sc) * 2; if (dd >= bd) continue;
          const q = [x - w / 2, z - d / 2, x + w / 2, z + d / 2]; if (p.items.some(it => it.lv === fire.lv && (it.fire ? ovR(q, it.r, 0.5) : rectsOf(it).some(rr => ovR(q, rr, 0.02))))) continue;
          if (p.stairs.some(st => (st.lv0 === fire.lv || st.lv1 === fire.lv) && ovR(q, st.r, 0.1))) continue;
          const C2 = G.Interiors.CELL; let ok = true; for (const [px, pz] of [[q[0] + 0.05, q[1] + 0.05], [q[2] - 0.05, q[1] + 0.05], [q[2] - 0.05, q[3] - 0.05], [q[0] + 0.05, q[3] - 0.05], [x, z]]) if (cellAt(p, fire.lv, px, pz) !== C2.FLOOR && cellAt(p, fire.lv, px, pz) !== C2.DOOR) ok = false; if (!ok) continue;
          bd = dd; best = { x, z, sc, turn }; }
        if (best) break; }
      if (best) ctx.put('tapete', best.x, lvOf(p, fire.lv).y + FLOOR_UP + 0.001, best.z, best.turn ? HALF : 0, { lv: fire.lv, on: 'chao', key: 'tapete', why: C.why, s: [best.sc, 1, best.sc], pcor: C.cor, pele: C.pele, molde: molde('tapete') });
    }
  }
  // ---- the cobwebs: in the top corners of the room where the fire is, of a building old and uncared for
  function webs(ctx) {
    const { b, p, W } = ctx; if (!W.teia || !ctx.near || !COISA('teia')) return;
    const lv = p.entryLv || 0; const l = lvOf(p, lv); const room = p.rooms.filter(m => m.lv === lv && !m.open && !m.circ).sort((a, c) => (c.r[2] - c.r[0]) * (c.r[3] - c.r[1]) - (a.r[2] - a.r[0]) * (a.r[3] - a.r[1]))[0]; if (!room || !l) return;
    const r = room.r; const cs = [[r[0], r[1], 0], [r[2], r[1], -HALF], [r[2], r[3], Math.PI], [r[0], r[3], HALF]]; const m = COISA('teia');
    const order = cs.map((c, i) => [c, hv(b, 100 + i)]).sort((a, c) => a[1] - c[1]);
    for (let i = 0; i < Math.min(W.teia.n, 4); i++) {
      const [c] = order[i]; const y = ceilAt(p, l, c[0] + (c[0] === r[0] ? 0.2 : -0.2), c[1] + (c[1] === r[1] ? 0.2 : -0.2)) - 0.01; if (!(y - l.y < 3.6 && y - l.y > 2.2)) continue;
      const cc = Math.cos(c[2]), sn = Math.sin(c[2]); const ox = m.w / 2, oz = m.d / 2; const x = c[0] + ox * cc + oz * sn, z = c[1] - ox * sn + oz * cc;
      ctx.put('teia', x, y - m.h, z, c[2], { lv, on: 'canto', key: `teia/${i}`, why: W.teia.why });
    }
  }

  // ------------------------------ the kit of the builders (F7) ------------------------------
  // the ways of putting things a builder has (each thing with its cause in `why`, never a draw: the place, the side, the turn by the
  // building's id — K.hv): K.pack (a row along a shelf or a top), K.scatter (about a top, each at the free point nearest its own),
  // K.beside / K.near / K.byWall (on the floor beside a piece, or against a wall near it), K.pendura (from the pegs of a wall near some
  // pieces, else the joists: the tools of a trade, what is cured), K.hangFood (the food of the store, by the fire and the bar), K.riscos (the
  // marks of the years on the walls, by a count of the world: the tavern's charcoal, the days of the cell), K.wallSpots / K.ringSpots /
  // K.onWall (the points on the walls for a light over the heads — on the ring of a round hut too —, and a thing out of a wall at one: the
  // ocote of the lake), K.runs
  // (the free stretches of a storey's walls between two heights), K.ceilAt, K.floorFree, the plan's frame and cells; the cups, the
  // vessels and the dishes of each people (K.cupOf, K.vesselOf, K.vesselName, K.dishOf); and the builders of the tavern and of the house
  // (K.taverna, K.casa), for a use that is one of them and more (the palace: a house of who rules)
  // (the pegs of a rack, by the model that draws it: where each is, in the piece's frame; y in the building's)
  const ganchos = (ctx, it) => { const mv = pickOf(it, ctx.look), l = lvOf(ctx.p, it.lv); if (!mv || !l) return []; const y0 = l.y + (it.y || 0) + FLOOR_UP; return G.Movel3D.anchorsOf(mv).filter(a => a.k === 'gancho').map(a => ({ x: a.x, y: y0 + a.y, z: a.z, w: a.w })); };
  const KIT = D.KIT = Object.freeze({ ganchos, pack, scatter, deitada, DEITA, beside, near, byWall, pendura, hangFood, hearth, riscos, wallSpots, wallPoints, ringSpots, onWall, naFrente, runs, ceilAt, floorFree, surfaces, frame, lvOf, cellAt, inR, ovR, rectsOf, topOf,
    hv, r3, has: D.has, TABLES, CORE, FLOOR_UP, TAU, HALF, cupOf, vesselOf, vesselName, dishOf, DRINK, DISH, FRUIT, taverna: tavern, casa: house, luzDe });
  D.builder('taverna', tavern);
  D.builder('casa', house);

  // ------------------------------ the lights ------------------------------
  // the lamps and candles lit, at the flame of each (its model's anchor), in the lot's frame: [{ x, y, z, cor, forca, raio, tremor, chama,
  // kind (the flame drawn: a candle's, a lamp's, a torch's, a brazier's), luz, modelo, why, id }] — the light of each the G.Luz3D.LAMPS's by
  // what burns in it (the thing's luz, D-1012), and G.Luz3D bakes them with the others (P1)
  function lightsOf(ctx) {
    const out = []; const LM = (G.Luz3D && G.Luz3D.LAMPS) || {};
    for (const t of ctx.out) {
      if (!t.lit) continue; const m = COISA(t.k); const ak = t.vs ? 'chama' + t.vs : 'chama'; const a = m && ((m.anc || []).find(q => q.k === ak) || (m.anc || []).find(q => q.k === 'chama')); if (!a) continue;
      const lk = t.luz || (t.k === 'vela' ? 'vela' : 'lamparina'); const lm = LM[lk] || LM.lamparina; if (!lm) continue;
      const c = Math.cos(t.ry), s = Math.sin(t.ry); const sx = t.s[0], sy = t.s[1], sz = t.s[2];
      const x = t.x + a.x * sx * c + a.z * sz * s, z = t.z - a.x * sx * s + a.z * sz * c, y = t.y + a.y * sy;
      // (a lamp low on oil burns low: its light by what is left in it — D-749)
      const oil = !lm.oleo || !Number.isFinite(t.oil) ? 1 : 0.45 + 0.55 * G.clamp(t.oil * 2.5, 0, 1);
      out.push({ x: r3(x), y: r3(y + 0.06), z: r3(z), cor: lm.cor, forca: r3(lm.forca * oil), raio: r3(lm.raio * (0.7 + 0.3 * oil)), tremor: lm.oleo && oil < 0.8 ? Math.max(0.09, lm.tremor) : lm.tremor,
        chama: lm.chama || 0, kind: lm.kind || lk, luz: lk, modelo: t.k, why: t.why, id: 'd:' + t.key });
      // (a flame in a hollow of the wall: its real light stands before it, a hand and a half into the room, where the white hollow throws it — on the wall's own plane the rim of the hollow cut it in black pieces, L-2699g)
      if (t.adiante) Object.assign(out[out.length - 1], { fora: [r3(s * t.adiante), r3(c * t.adiante)], alto: 0.1 });
      // (under a floor the real light stays below its boards and joists: inside them it lit only what is straight under it, by the edges of the shadow's own cube — L-2699h)
      else { const l = lvOf(ctx.p, t.lv), v = l ? ceilAt(ctx.p, l, x, z) - TABUADO - y - 0.06 : 1; if (v < 0.45) out[out.length - 1].alto = r3(Math.max(0.05, v - 0.1)); }
    }
    return out;
  }
  // the lights a building's decoration has lit now — from the plan as the world has it now (G.Space.planMade: never one made for the
  // asking); G.Luz3D.sources asks it of every inside it bakes
  D.fontes = function (b) {
    const p = b && G.Space && G.Space.planMade ? G.Space.planMade(b) : null; if (!p) return []; const near = nearOf(b), m = VIVAS.has(b.id) ? memo.get(b.id) : null;
    // (the light asks every frame: of a seat that is stepped and whose things have moved, the lamps where they were laid last, lit or out as the world is now, till D.step has laid it again a room a step — else the whole house was laid in the light's frame)
    if (m && m.p === p && m.base !== sigBase(b, p) + (near ? '' : '#far')) { const W = G.Atmos.within(b); if (W.poder) return lightsOf({ out: acende(m.posto, b, p, W), p }); }
    return D.plan(b, p, near).fontes;
  };
  const VIVAS = new Set(); G.worldHooks.push(() => VIVAS.clear()); // (the seats drawn and stepped)

  // ------------------------------ the drawing ------------------------------
  // (what each part of a thing is painted in: the building's people, what it has, the thing's own colours — [r, g, b] 0–255 and the
  // pattern of the stack — or null: a part not drawn)
  const PAT = () => (G.Build3D && G.Build3D.PAT) || {};
  // (a part of a wave's own things, its paint said by the wave: D.pinta(part, fn), fn(t, W, look) → [[r, g, b], pattern] — D-1102)
  const PINTA = new Map(); D.pinta = (part, fn) => { PINTA.set(part, fn); };
  function paintOf(part, t, W, look) {
    const civ = W.civ, MV = G.Movel3D; const wood = (MV && MV.WOOD && (MV.WOOD[civ] || MV.WOOD.classico)) || [[122, 88, 58], [88, 62, 42]]; const clay = (MV && MV.CLAY && (MV.CLAY[civ] || MV.CLAY.classico)) || [176, 102, 66];
    if (t.molde && D.panoTinta) { const q = D.panoTinta(part, t, W, look); if (q) return q; }
    const tintas = () => (MV && MV.tintas ? MV.tintas(look && look.civ ? look : { civ, rico: W.rico || 0 }) : null) || ['#7a2a1e']; // (what this house paints with, by its purse: L-2959g)
    const own = t.c && t.c[part]; const tone = 0.92 + G.hash(Math.imul(t.key.length + 7, 131) + t.x * 977 + t.z * 31) * 0.14;
    const mul = (c, f) => [c[0] * f, c[1] * f, c[2] * f];
    // (the cloth: the people's own thread, its weave and as deep a dye as it takes — Movel3D)
    const LK = look && look.fibra ? look : { civ, fibra: 'la' }; const fio = () => (MV && MV.fio ? MV.fio(LK) : [206, 192, 164]), trama = () => (MV && MV.trama ? MV.trama(LK) : 'wool'), tinto = (c, twice) => (MV && MV.tinto ? MV.tinto(LK, c, twice) : c);
    // (the stuff of a lamp, of a pot: the iron, the bronze, the stone — the soapstone of the north, grey-green (D-1012) —, else the people's clay)
    const metal = m => (m === 'ferro' ? [[62, 60, 58], 'iron'] : m === 'bronze' ? [[150, 108, 56], 'bronze'] : m === 'pedra' ? [[150, 146, 138], 'stone'] : m === 'pedra-sabao' ? [[112, 118, 104], 'stone'] : [mul(clay, 0.9), 'barro']);
    switch (part) {
      case 'louca': return W.barro ? [mul(clay, tone), 'barro'] : [mul(wood[0], tone * 1.05), 'madeira'];
      case 'barro': return [mul(clay, tone), W.rico >= 2 && (civ === 'grego' || civ === 'romano') ? 'vidrado' : 'barro'];
      case 'tampa': return [civ === 'egipcio' ? [150, 120, 84] : [120, 92, 66], 'mud'];
      case 'madeira': return [mul(wood[0], tone), 'madeira'];
      case 'madeira2': return [mul(wood[1], tone), 'madeira2'];
      case 'pano': { if (t.pele) return [[130, 96, 66], 'fur']; if (!W.weave) return [[150, 116, 82], 'fur']; const c = t.pcor ? G.hex2rgb(t.pcor) : null; return t.k === 'tapete' || t.k === 'tapecaria' ? [c ? tinto(mul(c, 1.25)) : fio(), 'tapete'] : [mul(fio(), 0.97), trama()]; }
      case 'pano2': { if (t.pele) return [[96, 70, 48], 'fur']; if (!W.weave) return [[128, 96, 66], 'fur']; const L = (MV && MV.PAINT && (MV.PAINT[civ] || MV.PAINT.classico)) || ['#8a4a2a']; const c = t.pcor ? G.hex2rgb(t.pcor) : G.hex2rgb(L[Math.floor(G.hash(((look && look.id) | 0) * 13 + 5) * L.length) % L.length]); return [tinto(mul(c, 0.9), true), trama()]; }
      case 'corda': return [[150, 118, 74], 'rope'];
      case 'palha': return [civ === 'egipcio' ? [182, 160, 104] : [190, 160, 100], 'wicker'];
      case 'saco': return t.sk === 'couro' ? [[120, 84, 52], 'leather'] : [[168, 140, 100], 'canvas'];
      case 'comida': return [own || [168, 112, 60], 0];
      case 'conteudo': return [own || [176, 54, 44], 0];
      case 'liquido': return [own || [42, 30, 24], 0];
      case 'pao': return [t.k === 'tortilhas' ? [218, 186, 116] : [178, 118, 58], 0];
      case 'carne': return [[142, 62, 44], 0];
      case 'peixe': return [[156, 134, 102], 0];
      case 'alho': return [[228, 220, 202], 0];
      case 'erva': return [[86, 112, 50], 0];
      case 'milho': return [[218, 162, 42], 0];
      case 'cabaca': return [[176, 140, 80], 0];
      case 'queijo': return [[224, 186, 98], 0];
      case 'lampada': { const q = metal(t.lmat); return [q[0], q[1]]; }
      case 'castical': return t.lmat === 'pedra' || t.lmat === 'pedra-sabao' || t.lmat === 'madeira' ? [mul(wood[1], 1), 'madeira2'] : metal(t.lmat);
      // (the panes of horn of a lantern — the light through them warmer and brighter while the candle burns —; the embers of a brazier and of
      // the tips of a torch, red while they burn, grey ash out: D-1012)
      case 'chifre': return [t.lit ? [236, 194, 120] : [168, 132, 82], 0];
      case 'brasa': return [t.lit ? [255, 112, 34] : [62, 56, 52], 0];
      case 'cera': return [[234, 220, 182], 0];
      case 'panela': { const q = metal(t.pmat || (W.metal || 'barro')); return [mul(q[0], 0.8), q[1]]; }
      // (the head of a tool that hangs on a trade's rack: the people's metal, else its stone; the hooks of who has none, of wood — D-1550. The wool of a skein and of a shield's face: dyed as deep as its people can)
      case 'metal': return t.pmat === 'madeira' ? [mul(wood[1], tone), 'madeira2'] : metal(t.pmat || W.metal || 'pedra');
      case 'tinto': { if (!W.weave) return [[150, 116, 82], 'fur']; const L = tintas(); return [tinto(mul(G.hex2rgb(L[Math.floor(G.hash(t.key.length * 31 + (((look && look.id) | 0) * 13)) * L.length) % L.length]), 1.05), true), trama()]; }
      case 'ferro': return W.metal ? metal(W.metal) : [[138, 112, 74], 'wicker']; // (the hoops of a jug of staves: withies where there is no metal)
      case 'carvao': return [[30, 28, 26], 0];
      case 'teia': return [[196, 196, 190], 0];
      // (what is served, the marks of the night — D-748, D-749: the dish's own colours are in its points, the part painted white)
      case 'resto': case 'osso': case 'giz': case 'nv': case 'flor': case 'pinta': return [[255, 255, 255], 0];
      // (the fourth wave's — T7: a die of bone or of wood, the cup of turned wood or of leather, the tablets of the game of cards — their
      // backs in the people's colour, their faces and edges the stuff they are made of)
      case 'dado': return t.dmat === 'madeira' ? [mul(wood[0], 1.25), 'madeira'] : [[232, 220, 194], 0];
      case 'copo': return W.couro ? [[108, 72, 44], 'leather'] : [mul(wood[1], 1.1), 'madeira2'];
      case 'verso': { const L = (MV && MV.PAINT && (MV.PAINT[civ] || MV.PAINT.classico)) || ['#7a2a1e']; return [G.hex2rgb(L[0]), 0]; }
      case 'face': return [CARTA[t.cmat] ? CARTA[t.cmat][0] : CARTA.madeira[0], 0];
      case 'borda': return [CARTA[t.cmat] ? CARTA[t.cmat][1] : CARTA.madeira[1], t.cmat === 'barro' ? 'barro' : t.cmat === 'madeira' || t.cmat === 'cera' ? 'madeira' : 0];
      case 'mancha': return [mul(wood[0], 0.8), 'madeira']; // (a ring the wood drank: darker, never a drawn line)
      case 'ardosia': return [[56, 60, 62], 'slab'];
      case 'tinta': return [own || G.hex2rgb(tintas()[0]), 0];
      case 'tinta2': return [own || G.hex2rgb(tintas()[1] || '#c9a24a'), 0];
    }
    const pq = PINTA.get(part); if (pq) return pq(t, W, look);
    if (part.startsWith('x-')) return [[255, 255, 255], 0];
    if (STG.test(part)) {
      const s = STG.exec(part)[1]; if (s === 'cera') return [[234, 220, 182], 0];
      if (s === 'f') return [FRUIT[civ] || FRUIT.classico, 0];
      return [[255, 255, 255], 0];
    }
    return null; // (a part with no paint of its own is not drawn — never painted as wood by default: qa/dentro.js d8 asks each one)
  }
  // (for the proofs: whether a part of the vocabulary has its paint — the steam and the words are drawn apart)
  D.paintable = pt => pt === 'vapor' || pt === 'escrita' || !!paintOf(pt, { k: '', key: '', x: 0, z: 0, c: null }, { civ: 'classico', barro: true, weave: true, rico: 1, metal: 'ferro' }, null);
  // (near: the inside the body is in, or at its door, with the qualities that carry detail — every thing; the others open round it,
  // only the lamps and the cloth)
  function nearOf(b) {
    const R = G.Realm; const q = R && R.Q ? R.Q() : null; if (q && !q.detail) return false;
    const v0 = G.Possess && G.Possess.body ? G.Possess.body() : null; if (!v0) return true;
    if (v0.inside === b.id) return true; const L = G.Space.TILE; const X = v0.x * L, Z = v0.y * L;
    return Math.hypot(Math.max(b.x * L - X, 0, X - (b.x + b.w) * L), Math.max(b.y * L - Z, 0, Z - (b.y + b.h) * L)) < 3;
  }
  D.near = nearOf;
  // (which parts of a thing show now — D-748: bN a bite, there while fewer than N quarters are eaten; fN the same, the fruit; nN a
  // level, only at stage N; rN a remains, once N quarters are gone; e0 / e1 a beer's head, fresh and settled, at the full level;
  // ceraN the candle, as much of it as the night has left; nv the level that goes down — one surface, set at the stage's height and
  // width by the model's niv (levelAt). The steam and the words are drawn apart, by their own light)
  const STG = /^([bfnre]|cera)(\d)$/;
  function shows(pt, t) {
    if (pt === 'vapor' || pt === 'escrita') return false; if (pt === 'nv') return (t.st | 0) < 4;
    if (pt.startsWith('x-')) return !t.de || t.de.includes(pt); // (a part of the feast's platter: there where the recipe spent it, T7)
    const m = STG.exec(pt); if (!m) return true; const n = +m[2], s = t.st | 0;
    switch (m[1]) { case 'b': case 'f': return s < n; case 'n': return s === n; case 'r': return s >= n; case 'e': return s === 0 && (n === 0) === !!t.fresco; default: return n === (t.vs | 0); }
  }
  D.shows = shows;
  // (the level of a broth at a stage: its model's own drop and narrowing about its axis — a matrix in the model's frame, column-major —,
  // and that matrix after the thing's: e × level)
  D.levelAt = function (name, st) {
    const d = G.MESH3D && G.MESH3D[name]; const nv = d && d.niv; const k = nv && nv.k[Math.min(3, st | 0)]; if (!k) return null;
    const c = nv.c, sc = k[1]; return [sc, 0, 0, 0, 0, 1, 0, 0, 0, 0, sc, 0, c[0] - sc * c[0], k[0], c[1] - sc * c[1], 1];
  };
  const mul4 = (a, b) => { const o = new Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + j] * b[i * 4 + k]; o[i * 4 + j] = s; } return o; };
  // the instanced meshes of a plan's things: one a thing's model, part and pattern — [{ name, pt, pat, list: [[matrix 16, colour]] }],
  // and, apart, the steam of the hot plates (.steam: [{ name, e, t0 }]) and the boards at the door with their words (.words)
  function groupsOf(pl, b, at, lod) {
    const W = G.Atmos.within(b); const look = G.Movel3D && G.Movel3D.look ? G.Movel3D.look(b) : null; const R3 = G.Realm; const P = PAT();
    const groups = new Map(); const X0 = at[0], Y0 = at[1], Z0 = at[2]; const steam = [], words = [];
    const fora = [];
    for (const t of pl.list) {
      if (deOutra(t.k)) { const M = COISA(t.k); if (!M) continue; const m = R3.mat(X0 + t.x, Y0 + t.y, Z0 + t.z, t.ry, t.s[0], t.s[1], t.s[2]); let e = Array.from(m.elements); if (t.pre) e = mul4(e, t.pre); e = mul4(e, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, M.o[0], M.o[1], M.o[2], 1]); let g = fora.find(q => q.k === t.k); if (!g) fora.push(g = { k: t.k, M, list: [] }); g.list.push(e); continue; }
      const base = NAME(t.molde || t.k); const name = base + (lod && G.MESH3D[base + '@1'] ? '@1' : ''); const parts = G.Mesh3D ? G.Mesh3D.parts(base) : [];
      const m = R3.mat(X0 + t.x, Y0 + t.y, Z0 + t.z, t.ry, t.s[0], t.s[1], t.s[2]); const e0 = Array.from(m.elements); const e = t.pre ? mul4(e0, t.pre) : e0; // (a die on its face: T7)
      for (const pt of parts) { if (!shows(pt, t)) continue; const pp = paintOf(pt, t, W, look); if (!pp) continue; const pat = P[pp[1]] || 0; const key = name + '/' + pt + '/' + pat;
        const lv = pt === 'nv' ? D.levelAt(base, t.st) : null;
        let g = groups.get(key); if (!g) groups.set(key, g = { name, pt, pat, list: [] }); g.list.push([lv ? mul4(e, lv) : e, pp[0]]); }
      if (t.quente && parts.includes('vapor')) steam.push({ name, e, t0: t.t0 || 0 });
      if (t.lousa && parts.includes('escrita')) words.push({ name, e, t });
    }
    const out = [...groups.values()]; out.steam = steam; out.words = words; out.fora = fora; return out;
  }
  D.groupsOf = groupsOf; // (for the proofs)
  // ---- the steam (D-748): a hot plate's wisps — lit by nothing, added to what is behind them, as bright as the plate is hot (the
  // time since it came from the fire, of At.COOL), their noise rising. One material for all, its noise made once (the hash, no chance)
  let STEAM = null;
  function steamMat(THREE) {
    if (STEAM) return STEAM;
    const N = 64, data = new Uint8Array(N * N * 4); const cell = (i, j, f, s) => G.hash(((i % f) + f) % f + (((j % f) + f) % f) * 97 + s * 7919);
    const noise = (x, y, f, s) => { const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j; const a = u * u * (3 - 2 * u), c = v * v * (3 - 2 * v);
      return (cell(i, j, f, s) * (1 - a) + cell(i + 1, j, f, s) * a) * (1 - c) + (cell(i, j + 1, f, s) * (1 - a) + cell(i + 1, j + 1, f, s) * a) * c; };
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
      // (wisps: the noise's tops only, faded to nothing at the ribbon's two edges — the texture's sides —, the fade up it in the points)
      const v = noise(i / N * 4, j / N * 4, 4, 1) * 0.6 + noise(i / N * 8, j / N * 8, 8, 2) * 0.4; const x = Math.round(255 * G.clamp((v - 0.42) * 2.4, 0, 1) * Math.pow(Math.sin(Math.PI * (i + 0.5) / N), 1.2));
      const k = (j * N + i) * 4; data[k] = data[k + 1] = data[k + 2] = x; data[k + 3] = 255;
    }
    const tex = new THREE.DataTexture(data, N, N, THREE.RGBAFormat); tex.wrapS = THREE.ClampToEdgeWrapping; tex.wrapT = THREE.RepeatWrapping; tex.magFilter = tex.minFilter = THREE.LinearFilter; tex.needsUpdate = true;
    STEAM = new THREE.MeshBasicMaterial({ map: tex, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
    return STEAM;
  }
  const STEAM_K = 0.14; // (how bright the steam of a plate just served is: a breath over it, never a glow — the bloom of the 3D adds to it)
  const heatOf = t0 => { const h = 1 - (G.S.clock - t0) / ((G.Atmos && G.Atmos.COOL) || 6); return h > 0 ? STEAM_K * Math.pow(Math.min(1, h), 0.7) : 0; };
  // ---- the words at the door (D-749): what the board says, in the tavern's words — the dish of the day by the part of the food it is
  // made of, what it pours —, from the cause within says (the menu's reading); and their picture: chalk on the slate and the board
  // (the strokes worn, the old words rubbed out under them), paint on the plaque. Kept a few, by what they say
  const LABEL = { peixe: 'Peixe do dia', marisco: 'Mariscos', carne: 'Carne na brasa', arroz: 'Arroz', trigo: 'Pão e caldo', cevada: 'Caldo de cevada', milho: 'Tortilhas',
    sorgo: 'Mingau de sorgo', horta: 'Sopa da horta', ovos: 'Ovos cozidos', leite: 'Coalhada', fruta: 'Frutas', mel: 'Pão com mel', azeite: 'Pão com azeite', provisao: 'Prato do dia', '?': 'Prato do dia' };
  const POUR = { cerveja: 'Cerveja', vinho: 'Vinho', mel: 'Hidromel', pulque: 'Pulque' };
  D.words = L => { if (!L) return []; const out = ['Hoje']; out.push(L.prato ? LABEL[L.prato.de] || L.prato.nome : 'Sem comida');
    const d = (L.bebidas || []).map(k => POUR[k] || k); if (d.length) out.push(d.join(' · ')); if (!L.prato && !d.length) out.splice(1, 1, 'Volte amanhã'); return out; };
  const wordTex = new Map();
  function wordsOf(THREE, b, w) {
    const lines = D.words(w.t.lousa); const key = b.id + '|' + w.t.k + '|' + lines.join('|'); let got = wordTex.get(key); if (got) return got;
    const doc = typeof document !== 'undefined' ? document : null; if (!doc || !doc.createElement) return null;
    const geo = G.Movel3D.partGeo(w.name, 'escrita', 0); if (!geo) return null; if (!geo.boundingBox) geo.computeBoundingBox(); const bb = geo.boundingBox;
    const gw = bb.max.x - bb.min.x, gh = bb.max.y - bb.min.y; const S = 640 / Math.max(gw, gh); const cw = Math.round(gw * S), ch = Math.round(gh * S);
    const cv = doc.createElement('canvas'); cv.width = cw; cv.height = ch; const g = cv.getContext && cv.getContext('2d'); if (!g) return null;
    const paint = w.t.k === 'placa'; const hb = k => G.hash(Math.imul((b.id | 0) + 7, 131) + k * 977);
    const fit = (txt, px, font) => { let s = px; g.font = font(s); while (s > 10 && g.measureText(txt).width > cw * 0.86) { s -= 2; g.font = font(s); } return s; };
    g.textAlign = 'center'; g.textBaseline = 'middle';
    if (!paint) {
      // (the slate rubbed and written again: the ghost of other days' words under the chalk, blurred by the cloth — the house's own
      // dishes of other days, by its id —, then today's)
      const ghost = Object.values(LABEL); g.save(); if ('filter' in g) g.filter = 'blur(7px)'; g.fillStyle = 'rgba(226,224,216,0.05)';
      for (let i = 0; i < 4; i++) { g.font = `italic 600 ${Math.round(ch * (0.09 + 0.05 * hb(i + 40)))}px Nunito, cursive`; g.fillText(ghost[Math.floor(hb(i + 50) * ghost.length) % ghost.length], cw * (0.3 + 0.4 * hb(i + 60)), ch * (0.15 + 0.7 * hb(i + 70))); }
      g.restore();
      const ys = lines.length === 3 ? [0.2, 0.5, 0.79] : [0.25, 0.6]; const sz = [0.12, 0.17, 0.1];
      lines.forEach((txt, i) => { const font = s => `italic ${i === 1 ? 700 : 600} ${s}px Nunito, 'Segoe Print', 'Comic Sans MS', cursive`; fit(txt, Math.round(ch * sz[Math.min(i, 2)]), font);
        g.save(); g.translate(cw / 2, ch * ys[i]); g.rotate((hb(30 + i) - 0.5) * 0.06); g.fillStyle = 'rgba(240,238,228,0.93)'; g.fillText(txt, 0, 0);
        if (i === 0) { const tw = g.measureText(txt).width; g.fillRect(-tw / 2, ch * 0.06, tw, Math.max(2, ch * 0.008)); } g.restore(); });
      // (the chalk's grain: the strokes broken where the slate shows through)
      g.globalCompositeOperation = 'destination-out'; g.fillStyle = 'rgba(0,0,0,0.75)';
      for (let i = 0; i < 2600; i++) { const x = hb(100 + i) * cw, y = hb(5000 + i) * ch, r = 0.6 + hb(9000 + i) * 1.4; g.fillRect(x, y, r, r); }
      g.globalCompositeOperation = 'source-over';
    } else {
      // (the plaque's letters painted: the people's gold on its colour, a dark edge to each)
      const ys = lines.length === 3 ? [0.19, 0.5, 0.8] : [0.26, 0.64]; const sz = [0.13, 0.2, 0.12];
      lines.forEach((txt, i) => { const font = s => `${i === 1 ? 700 : 600} ${s}px Georgia, 'Times New Roman', serif`; fit(txt, Math.round(ch * sz[Math.min(i, 2)]), font);
        g.lineWidth = Math.max(2, ch * 0.012); g.strokeStyle = 'rgba(30,18,10,0.75)'; g.strokeText(txt, cw / 2, ch * ys[i]); g.fillStyle = i === 1 ? '#f2dca0' : '#e8d6aa'; g.fillText(txt, cw / 2, ch * ys[i]); });
    }
    const tex = new THREE.CanvasTexture(cv); if (THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const mat = new THREE.MeshLambertMaterial({ map: tex, transparent: true, depthWrite: false });
    got = { tex, mat }; wordTex.set(key, got);
    // (a few kept; the oldest given back)
    while (wordTex.size > 6) { const k0 = wordTex.keys().next().value; const o0 = wordTex.get(k0); wordTex.delete(k0); o0.tex.dispose(); o0.mat.dispose(); }
    return got;
  }
  G.worldHooks.push(() => { for (const o of wordTex.values()) { o.tex.dispose(); o.mat.dispose(); } wordTex.clear(); });
  // ---- the things of another library (D-1102): a small thing of a noble pack in its own noble stuff, when its pictures are in; a thing of the hands'
  // catalogue in the inside's own material — its metal and its wood by the pattern of each point —, so it takes the light of the room, and gives
  // way before the eye, as every thing there. Their shapes are shared: never disposed here
  const ITGEO = new Map(), LIMPA = [0.73, 0.645, 0.479], LIMPO = 1.45; // (cal: the wall's own paint, G.Build3D.paredeDe, that much clearer there; a wall with none, plain lime)
  const calDe = (o, M) => (M.sombra && o && o.p && G.Build3D && G.Build3D.paredeDe ? G.Build3D.paredeDe(o.b, o.p, (o.p.quadro && o.p.quadro.lv) || 0, ondeDe(o)[1]) : null);
  // (so: the place a tool leaves on the wall — 'is:<tipo.material>', the same shape pressed flat, the clean lime of the wall under it, D-1551; 1: it lies along its own depth)
  function itemGeo(THREE, key, lod, so, cal, vira) {
    const id = key + '/' + lod + (so ? 's' + (cal ? cal.pat : 0) : '') + (vira ? '^' : ''); let g = ITGEO.get(id); if (g) return g; const s = G.ItemArt.geo(key, lod); if (!s) return null; const n = s.attributes.position.count; g = new THREE.BufferGeometry();
    for (const k of ['position', 'normal', 'color']) g.setAttribute(k, s.attributes[k]); g.setIndex(s.index); const P = PAT(), sh = s.attributes.shine; const aP = new Float32Array(n), uv = new Float32Array(n * 2); const me = /ferro$/.test(key) ? P.iron : P.bronze || P.iron;
    for (let i = 0; i < n; i++) { aP[i] = sh.getX(i) > 0.5 ? me || 0 : 0; uv[i * 2] = s.attributes.position.getX(i); uv[i * 2 + 1] = s.attributes.position.getY(i); }
    g.setAttribute('aP', new THREE.BufferAttribute(aP, 1)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    if (so) { const clara = cal ? new THREE.Color().setRGB(cal.cor[0] / 255, cal.cor[1] / 255, cal.cor[2] / 255, THREE.SRGBColorSpace).toArray().map(x => x * LIMPO) : LIMPA, c = new Float32Array(n * 3), N = new Float32Array(n * 3); for (let i = 0; i < n; i++) { c.set(clara, i * 3); N[i * 3] = so === 1 ? -1 : 0; N[i * 3 + 2] = so === 1 ? 0 : 1; } aP.fill(cal ? cal.pat : 0); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); }
    if (vira) for (const k of ['position', 'normal']) { if (k === 'normal' && so) continue; const A = g.attributes[k], a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { a[i * 3] = A.getX(i) * (vira === 1 ? 1 : -1); a[i * 3 + 1] = -A.getY(i); a[i * 3 + 2] = A.getZ(i) * (vira === 1 ? -1 : 1); } g.setAttribute(k, new THREE.BufferAttribute(a, 3)); }
    g.computeBoundingSphere(); ITGEO.set(id, g); return g;
  }
  function malhaFora(THREE, o, q, lod) {
    const geo = q.M.item ? itemGeo(THREE, q.M.item, lod + (q.list.length > 6 ? 1 : 0), q.M.sombra, calDe(o, q.M), q.M.vira) : null, mat = o.MI; // (a few arms in their finest shape; the many of a barracks one step down)
    if (!geo || !mat) return null; // (a small thing of a noble pack is drawn with the doubles: gemeosDe)
    const m = new THREE.InstancedMesh(geo, mat, q.list.length); m.name = 'dentro:' + q.k; m.matrixAutoUpdate = false; m.receiveShadow = true; m.castShadow = false; const MT = new THREE.Matrix4(), CL = new THREE.Color(1, 1, 1);
    q.list.forEach((e, k) => { MT.fromArray(e); m.setMatrixAt(k, MT); m.setColorAt(k, CL); }); m.instanceMatrix.needsUpdate = true; m.computeBoundingSphere(); if (o.shade) o.shade(m); return m;
  }
  // (a sheet of a soft stuff that lies on a board — a hide for a desk —, made here by code, no pack: k the thing's name, w and d how broad and how deep, lados how many sides its edge has, parte the part it
  // is painted by: flat, its edge as the knife went round it, a corner that has begun to curl)
  D.folha = function (k, w, d, lados, parte) {
    const nome = 'deco-' + k; if (!G.MESH3D || G.MESH3D[nome] || typeof btoa !== 'function') return; const N = lados, pos = [], nor = [], uv = [], idx = [], aro = i => { const a = i / N * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), q = Math.pow(Math.pow(Math.abs(c), 7) + Math.pow(Math.abs(s), 7), -1 / 7), k = 1 - 0.018 * G.hash(i * 7 + 3); return [c * q * k * w / 2, s * q * k * d / 2]; };
    const sobe = (x, z) => 0.0022 + 0.012 * Math.pow(Math.max(0, x / w + z / d - 0.62) / 0.38, 2), ponto = (x, y, z, n) => { pos.push(x, y, z); nor.push(...n); uv.push(x + w / 2, z + d / 2); return pos.length / 3 - 1; };
    const centro = ponto(0, sobe(0, 0), 0, [0, 127, 0]), A = [], B = [], C = []; for (let i = 0; i < N; i++) { const [x, z] = aro(i), l = Math.hypot(x, z); A.push(ponto(x * 0.6, sobe(x * 0.6, z * 0.6), z * 0.6, [0, 127, 0])); B.push(ponto(x, sobe(x, z), z, [0, 127, 0])); C.push(ponto(x * 1.004, 0, z * 1.004, [Math.round(127 * x / l), 0, Math.round(127 * z / l)])); }
    for (let i = 0; i < N; i++) { const j = (i + 1) % N; idx.push(centro, A[j], A[i], A[i], A[j], B[i], B[i], A[j], B[j], B[i], B[j], C[i], C[i], B[j], C[j]); }
    const b64 = t => { const u = new Uint8Array(t.buffer); let s = ''; for (let i = 0; i < u.length; i++) s += String.fromCharCode(u[i]); return btoa(s); }, box = [9, 9, 9, -9, -9, -9]; pos.forEach((v, i) => { box[i % 3] = Math.min(box[i % 3], v); box[i % 3 + 3] = Math.max(box[i % 3 + 3], v); });
    G.MESH3D[nome] = { n: pos.length / 3, t: idx.length / 3, box, pos: b64(new Float32Array(pos)), nor: b64(new Int8Array(nor)), uv: b64(new Float32Array(uv)), col: b64(new Uint8Array(pos.length).fill(255)), idx: b64(new Uint16Array(idx)), i32: false, parts: [[parte, 0, idx.length]], w, d, h: box[4], lod: 0, anc: [], kind: k, pousa: 'mesa', tecido: 1 }; // (tecido: made here, in no file of the library: the budget's proof, d8, measures it apart)
  };
  // (a thing woven here, by our own hand, of sheets: faz(m) lays them — m.pano: a grid of points f(u, v) → [x, y, z], both its faces, its normals its own; m.fita: a strip along a line, so wide —; → its mesh as a pack would bring it)
  D.tece = function (k, faz) {
    const nome = 'deco-' + k; if (!G.MESH3D || G.MESH3D[nome] || typeof btoa !== 'function') return; const pos = [], nor = [], uv = [], luz = [], por = new Map(); // (luz: the light each point gives itself — a fourth number of f, 0 to 1, the bottom of a fold —; without it a house drew every woven thing black: its material is lit by its points' colours, L-2959b)
    const pano = (parte, nu, nv, f, lados) => { // (lados: 2, both faces — a cloth —; 1, the one its corner turns to)
      const I = por.get(parte) || por.set(parte, []).get(parte), P = []; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) P.push(f(i / nu, j / nv)); const at = (i, j) => P[Math.max(0, Math.min(nv, j)) * (nu + 1) + Math.max(0, Math.min(nu, i))];
      for (const s of lados === 1 ? [1] : [1, -1]) { const b = pos.length / 3; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const a = at(i + 1, j), c = at(i - 1, j), d = at(i, j + 1), e = at(i, j - 1), U = [0, 1, 2].map(q => a[q] - c[q]), V = [0, 1, 2].map(q => e[q] - d[q]), n = [U[1] * V[2] - U[2] * V[1], U[2] * V[0] - U[0] * V[2], U[0] * V[1] - U[1] * V[0]], l = Math.hypot(...n) || 1, p = at(i, j), g = Math.round(255 * Math.pow(p[3] === undefined ? 1 : Math.max(0, Math.min(1, p[3])), 1 / 2.2)); pos.push(p[0], p[1], p[2]); luz.push(g, g, g); nor.push(...n.map(q => Math.round(127 * s * q / l))); if (Math.abs(n[1] / l) > 0.8) uv.push(p[0], p[2]); else uv.push(p[0] + p[2], p[1]); } // (its threads along its own sides, in metres: a cloth laid flat has them by the floor's two)
        for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const q = b + j * (nu + 1) + i, r = q + nu + 1; if (s > 0) I.push(q, r, q + 1, q + 1, r, r + 1); else I.push(q, q + 1, r, q + 1, r + 1, r); } }
    };
    const fita = (parte, L, w, n) => pano(parte, 1, L.length - 1, (u, v) => { const j = Math.round(v * (L.length - 1)), a = L[Math.max(0, j - 1)], c = L[Math.min(L.length - 1, j + 1)], d = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], N = n || [0, 0, 1], t = [d[1] * N[2] - d[2] * N[1], d[2] * N[0] - d[0] * N[2], d[0] * N[1] - d[1] * N[0]], l = Math.hypot(...t) || 1, e = (typeof w === 'function' ? w(v) : w) * (u - 0.5) / l; return [0, 1, 2].map(q => L[j][q] - t[q] * e); });
    const vara = (parte, a, b, r, lados) => pano(parte, lados || 7, 1, (u, v) => { const d = [0, 1, 2].map(q => b[q] - a[q]), l = Math.hypot(...d), e = d.map(q => q / l), x = Math.abs(e[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0], s = [e[1] * x[2] - e[2] * x[1], e[2] * x[0] - e[0] * x[2], e[0] * x[1] - e[1] * x[0]], m = Math.hypot(...s), S = s.map(q => q / m), T = [e[1] * S[2] - e[2] * S[1], e[2] * S[0] - e[0] * S[2], e[0] * S[1] - e[1] * S[0]], g = -u * Math.PI * 2, R = typeof r === 'function' ? r(v) : r; return [0, 1, 2].map(q => a[q] + d[q] * v + (S[q] * Math.cos(g) + T[q] * Math.sin(g)) * R); }, 1);
    faz({ pano, fita, vara }); const idx = [], parts = []; for (const [p, I] of por) { parts.push([p, idx.length, I.length]); for (const q of I) idx.push(q); }
    const b64 = t => { const u = new Uint8Array(t.buffer); let s = ''; for (let i = 0; i < u.length; i++) s += String.fromCharCode(u[i]); return btoa(s); }, box = [9, 9, 9, -9, -9, -9]; pos.forEach((v, i) => { box[i % 3] = Math.min(box[i % 3], v); box[i % 3 + 3] = Math.max(box[i % 3 + 3], v); });
    G.MESH3D[nome] = { n: pos.length / 3, t: idx.length / 3, box, pos: b64(new Float32Array(pos)), nor: b64(new Int8Array(nor)), uv: b64(new Float32Array(uv)), col: b64(new Uint8Array(luz)), idx: b64(new Uint16Array(idx)), i32: false, parts, w: box[3] - box[0], d: box[5] - box[2], h: box[4], lod: 0, anc: [], kind: k, pousa: 'parede', tecido: 1 };
  };
  // ---- the doubles (D-1107): a thing of a house of power has, beside the workshop's model, its double in the noble pack of the goods — the same
  // thing in the same box, sculpted and painted (js/nobre-bens*.js, arte/nobre/povos/bens.py). The workshop's says where it lies, and is what the plan,
  // the signature and a light quality know; where the noble material is drawn and the pack is in, one sees the double. D.gemeo(k, L, g): L, its shapes —
  // [modelo, tinta], tinta the part of the workshop's whose paint the world gives it, or fn(t, W, look) → the linear colour laid over the picture's (false: this
  // shape is left out), or null, the picture's own; a third, [x, y, z, how big], where it sits in the thing —, g the group of the pack it comes in. Drawn one mesh a room and a set of pictures, the colours in its points
  const GEMEO = new Map(), NEUTRO = D.NEUTRO = 0.72; // (NEUTRO: the linear grey the pack's own cloths and clays are painted round — what a colour of the world's is laid over)
  // (sede: the double of a thing every house has — a basket, a sack —: seen only in a seat of power, whose rooms the pack is loaded for)
  D.gemeo = (k, L, g, sede) => { GEMEO.set(k, { L, g: g || '', sede: !!sede }); }; D.gemeos = GEMEO; const gemeoDe = (o, k) => { const q = GEMEO.get(k); return q && (!q.sede || umaPorSala(o)) ? q : null; };
  const estaoGemeos = gs => { const N = G.Nobre3D; return N && N.bens && N.on() && gs.length ? N.nivel() + ':' + gs.map(g => ((g[0] === '=' ? N.ready(g.slice(1), 'corte') : N.bens(g)) ? '1' : '0')).join('') : ''; }; // (which of the pack's groups can be drawn now: asked for, and said to be in use)
  // (what a room's doubles may weigh together, near: past it far shapes come in, a thing at a time — those of the boards farthest from the eye's height first, of a kind that has
  // another there with its near one; then whatever is left. Only a treasury with every good at its most and two moneys in it gets there: T-2248)
  const TETO = D.TETO = 25000; D.alivia = (L, teto = TETO) => { // (L: [{ k, n, m, y, leve }], a kind, its triangles near and far, its height over the floor, small and one of many → which take the far one)
    const out = new Set(); let tot = L.reduce((s, q) => s + q.n, 0); if (tot <= teto) return out; const ha = new Map(); for (const q of L) ha.set(q.k, (ha.get(q.k) || 0) + 1); const fila = L.map((q, i) => i).sort((a, c) => (L[c].leve | 0) - (L[a].leve | 0) || Math.abs(L[c].y - 1.35) - Math.abs(L[a].y - 1.35) || c - a);
    for (const outra of [1, 0]) for (const i of fila) { if (tot <= teto) return out; const q = L[i]; if (out.has(i) || q.n - q.m < 150 || (outra && ha.get(q.k) < 2)) continue; out.add(i); ha.set(q.k, ha.get(q.k) - 1); tot -= q.n - q.m; }
    return out; };
  const comodoDe = (p, t) => p.rooms.findIndex(m => (m.lv || 0) === (t.lv || 0) && t.x >= m.r[0] - 0.01 && t.x <= m.r[2] + 0.01 && t.z >= m.r[1] - 0.01 && t.z <= m.r[3] + 0.01);
  // (and with them the small things of a people's own noble pack, 'nb:' — they are of the same stuff; one mesh a room and a set of pictures: with a sheet in it — a banner, a leaf —
  // the whole mesh is drawn on both faces, one call and not two, T-2245)
  function* gemeosDe(THREE, o, list, at, lod, velhas) { // (velhas: the meshes there were, by their room's mark: the same is kept)
    const N = G.Nobre3D, gs = new Set(); for (const t of list) { const q = gemeoDe(o, t.k); if (q) gs.add(q.g); else if (t.k.startsWith('nb:')) gs.add('=' + t.k.slice(3, t.k.indexOf('/'))); } // (=povo: the people's own pack, that its dressed rooms ask for)
    const L0 = [...gs].sort(), sig = estaoGemeos(L0), tem = new Set(sig ? L0.filter(g => g[0] !== '=' && N.bens(g)) : []);
    const W = G.Atmos.within(o.b), look = G.Movel3D && G.Movel3D.look ? G.Movel3D.look(o.b) : null, R3 = G.Realm; let prec = null; const resto = [], itens = [], por = new Map();
    for (const t of list) { let L = null, off = null; const q = gemeoDe(o, t.k);
      if (q && tem.has(q.g)) L = q.L.map(([m, c, em]) => ({ povo: 'bens', nome: m, M: N.modelo('bens', m), geo: N.geo('bens', m, lod), c, em }));
      else if (t.k.startsWith('nb:') && N) { const F = COISA(t.k); if (!F) continue; const [povo, nome] = F.nobre; off = F.o; L = [{ povo, nome, M: N.modelo(povo, nome), geo: N.geo(povo, nome, lod), c: null }]; if (!prec) prec = N.materia(o.b).precioso; }
      if (!L || !L.every(x => x.M && x.geo && N.tex(x.povo, x.M.set))) { if (!off) resto.push(t); continue; }
      const m = R3.mat(at[0] + t.x, at[1] + t.y, at[2] + t.z, t.ry, t.s[0], t.s[1], t.s[2]); let e = Array.from(m.elements); if (t.pre) e = mul4(e, t.pre); if (off) e = mul4(e, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, off[0], off[1], off[2], 1]); const room = comodoDe(o.p, t);
      const S = []; for (const x of L) { let c = null; const em = typeof x.em === 'function' ? x.em(t, W) : x.em; if (typeof x.c === 'function') { c = x.c(t, W, look); if (c === false) continue; } else if (x.c) { const pp = paintOf(x.c, t, W, look); c = pp ? R3.lin(pp[0]).map(v => v / NEUTRO) : null; } S.push({ x, geo: x.geo, e: em ? mul4(e, [em[3], 0, 0, 0, 0, em[3], 0, 0, 0, 0, em[3], 0, em[0], em[1], em[2], 1]) : e, c: c || [1, 1, 1] }); }
      if (S.length) itens.push({ t, room, S }); }
    if (!lod) { const salas = new Map(), nt = (q, k) => q.S.reduce((n, { x }) => n + x.M.lod[Math.min(k, x.M.lod.length - 1)].nt, 0); for (const q of itens) { const l = salas.get(q.room); if (l) l.push(q); else salas.set(q.room, [q]); }
      for (const l of salas.values()) for (const i of D.alivia(l.map(q => { const v = lvOf(o.p, q.t.lv || 0); return { k: q.t.k, n: nt(q, 0), m: nt(q, 1), y: q.t.y - (v ? v.y : 0), leve: q.t.leve }; }))) for (const z of l[i].S) z.geo = N.geo(z.x.povo, z.x.nome, 1); }
    for (const { room, S } of itens) for (const { x, geo, e, c } of S) { const id = room + '|' + x.povo + '|' + x.M.set; let g = por.get(id); if (!g) por.set(id, g = { room, povo: x.povo, set: x.M.set, dupla: false, L: [] }); if (x.M.duplo) g.dupla = true; g.L.push({ geo, e, c }); }
    const malhas = []; for (const g of por.values()) { const mat = N.mat(g.povo, g.set, { corte: 'trama', precioso: g.povo === 'bens' ? 'ouro' : prec, dupla: g.dupla, vcor: true }); if (!mat) continue; const mk = `n${g.room}|${g.povo}|${g.set}|${lod}|${marcaDe(g.L)}`, v = velhas && velhas.get(mk); if (v && v.material === mat) { malhas.push(v); continue; } const O = g.L[0].e.slice(12, 15).map(v => Math.round(v)), geo = yield* funde(THREE, g.L, O); const m = new THREE.Mesh(geo, mat); NOVAS++; m.userData.marca = mk;
      m.name = 'dentro:nobre/' + g.povo + '/' + g.set + '/' + g.room; m.matrixAutoUpdate = false; m.matrix.makeTranslation(O[0], O[1], O[2]); m.receiveShadow = true; m.castShadow = true; m.dispose = () => geo.dispose(); m.userData.room = g.room; if (o.shade) o.shade(m); malhas.push(m); }
    return { list: resto, malhas, gs: L0, sig };
  }
  // (the mark of a room's things: their shapes, places and colours, in one number — FNV over them)
  const NUM = new WeakMap(); let nGeo = 0, NOVAS = 0; const marcaDe = L => { let h = 2166136261; const poe = v => { h = Math.imul(h ^ (v & 65535), 16777619); h = Math.imul(h ^ ((v >> 16) & 65535), 16777619); }; for (const q of L) { let n = NUM.get(q.geo); if (!n) NUM.set(q.geo, n = ++nGeo); poe(n); if (q.pat) poe(q.pat); for (const v of q.e) poe(Math.round(v * 4096)); for (const v of q.c) poe(Math.round(v * 1024)); } return L.length + ':' + (h >>> 0).toString(36); };
  // ---- the houses of many rooms — the seats of power (D-1108): all the workshop's and the hands' catalogue's things of one room are one mesh, their patterns and
  // colours in its points. (The instances are for a hall of thirty cups alike, not for twelve rooms of three things each: a palace asked a hundred and more
  // draws.) A room costs a call, is left out where the eye sees nothing of it (D.oculta), and is made again only when that room changes
  const usoDe = b => (G.Atmos && G.Atmos.usoOf ? G.Atmos.usoOf(b) : b.type); const COMODOS = new Set(); D.porComodo = uso => { COMODOS.add(uso); return D; }; const umaPorSala = o => COMODOS.has(usoDe(o.b));
  // (the pieces on which a use's decoration sets down itself what they keep: Build3D draws them bare, without the pots and the rolls of its own boxes — L-2340)
  const ARRUMADAS = new Map(); D.arruma = (uso, ...kinds) => { ARRUMADAS.set(uso, new Set([...(ARRUMADAS.get(uso) || []), ...kinds])); return D; }; D.arrumada = (b, it) => { const S = ARRUMADAS.get(usoDe(b)); return !!S && S.has(it.kind); };
  // (and how full a piece of the use's is drawn where what it keeps is the house's, not the building's own store — the rack of amphorae —: fn(b) → its share by the piece's id; B3.fillOf asks, and draws it again when it changes)
  const PARTES = new Map(); D.parte = (uso, fn) => { PARTES.set(uso, fn); return D; }; D.partes = b => { const fn = PARTES.get(usoDe(b)); return fn ? fn(b) : null; };
  function* salasDe(THREE, o, list, at, lod, velhas) { // (by slices, as the doubles below: the arms of a guards' room are twenty thousand triangles made one)
    const por = new Map(); for (const t of list) { const k = comodoDe(o.p, t); let L = por.get(k); if (!L) por.set(k, L = []); L.push(t); } const malhas = [], steam = [], words = [];
    for (const [room, ts] of por) { const GR = groupsOf({ list: ts }, o.b, at, lod); for (const q of GR.steam) steam.push(q); for (const q of GR.words) words.push(q); const L = [];
      for (const g of GR) { const geo = G.Movel3D.partGeo(g.name, g.pt, g.pat); if (geo) for (const [e, col] of g.list) L.push({ geo, e, c: G.Realm.lin(col), pat: g.pat }); }
      for (const q of GR.fora) { const geo = q.M.item ? itemGeo(THREE, q.M.item, lod, q.M.sombra, calDe(o, q.M), q.M.vira) : null; if (geo) for (const e of q.list) L.push({ geo, e, c: [1, 1, 1] }); }
      if (!L.length) continue; const mk = `c${room}|${lod}|${marcaDe(L)}`, v = velhas && velhas.get(mk); if (v && v.material === o.MI) { malhas.push(v); continue; }
      const O = L[0].e.slice(12, 15).map(z => Math.round(z)), geo = yield* funde(THREE, L, O, 1), m = new THREE.Mesh(geo, o.MI); NOVAS++; m.name = 'dentro:sala/' + room; m.matrixAutoUpdate = false; m.matrix.makeTranslation(O[0], O[1], O[2]); m.receiveShadow = true; m.dispose = () => geo.dispose(); m.userData.room = room; m.userData.marca = mk; if (o.shade) o.shade(m); malhas.push(m); }
    return { malhas, steam, words };
  }
  // (many things of one set made one: each moved to its place — from a corner near it, so the numbers stay small —, its colour in its points)
  function* funde(THREE, L, O, casa) { // (casa: the workshop's own shapes — a colour in each point already, and the pattern's number)
    let nv = 0, ni = 0; for (const q of L) { nv += q.geo.attributes.position.count; ni += q.geo.index.count; } const P = new Float32Array(nv * 3), Q = new Float32Array(nv * 3), U = new Float32Array(nv * 2), C = new Float32Array(nv * 3), aP = casa ? new Float32Array(nv) : null, I = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni); let v = 0, i = 0, feitos = 0;
    for (const { geo, e, c } of L) { const p = geo.attributes.position.array, n = geo.attributes.normal.array, k = geo.attributes.position.count, id = geo.index.array, cv = casa && geo.attributes.color ? geo.attributes.color.array : null, uv = geo.attributes.uv; if (aP) aP.set(geo.attributes.aP.array, v);
      for (let a = 0; a < k; a++) { const x = p[a * 3], y = p[a * 3 + 1], z = p[a * 3 + 2], o = (v + a) * 3; for (let r = 0; r < 3; r++) { P[o + r] = e[r] * x + e[4 + r] * y + e[8 + r] * z + e[12 + r] - O[r]; C[o + r] = cv ? c[r] * cv[a * 3 + r] : c[r]; }
        const nx = n[a * 3], ny = n[a * 3 + 1], nz = n[a * 3 + 2]; let X = e[0] * nx + e[4] * ny + e[8] * nz, Y = e[1] * nx + e[5] * ny + e[9] * nz, Z = e[2] * nx + e[6] * ny + e[10] * nz; const l = Math.hypot(X, Y, Z) || 1; Q[o] = X / l; Q[o + 1] = Y / l; Q[o + 2] = Z / l; }
      if (uv) U.set(uv.array, v * 2); for (let a = 0; a < id.length; a++) I[i + a] = id[a] + v; v += k; i += id.length; feitos += k; if (feitos > 5000) { feitos = 0; yield; } }
    const g = new THREE.BufferGeometry(); for (const [nome, A, w] of [['position', P, 3], ['normal', Q, 3], ['uv', U, 2], ['color', C, 3]]) g.setAttribute(nome, new THREE.BufferAttribute(A, w)); if (aP) g.setAttribute('aP', new THREE.BufferAttribute(aP, 1)); g.setIndex(new THREE.BufferAttribute(I, 1)); g.computeBoundingBox(); g.computeBoundingSphere(); return g;
  }
  const NONE_ = Object.freeze([]); const DRAWN = new WeakMap(); // (an inside open → what of it is drawn: its group, its meshes, its signature)
  // draw the things of an inside open (o: Build3D's record of it — its building, its plan, its material, its shade) into the group
  // of its furniture; their meshes added to the furniture's, so they go when the furniture goes
  // (found ahead, a step each: the places of its things, kept by their signature — D.plan —, and in a seat of power the meshes of each of its rooms: a
  // palace has twelve rooms of things, and made in the step that puts them in they were a frame lost at the door — the works go by slices, rule 560)
  const PRONTAS = new WeakMap(); const daCasa = (o, list) => (G.Sala3D && G.Sala3D.tira && (o.sala || o.salaN) ? list.filter(t => !G.Sala3D.tira(o, t)) : list); // (a noble room has its own pavement and its own walls: the house's rug and hanging are left out of it — D-1202; its lamps stay)
  const ondeDe = o => (o.out && o.out.at ? o.out.at : [o.b.x * G.Space.TILE, G.Space.plinth(o.b).y0, o.b.y * G.Space.TILE]);
  // (what lies flat on a floor or hangs flat on a wall — a cloth, a thread away from what it would shade — takes the shadows and throws none: its own came back on it as black specks, L-2959b)
  const RENTE = /^deco-tap(ete|ecaria)/;
  D.prepara = function* (o, velho) { // (velho: what is drawn of it now, whose rooms that stay the same go over — D.step —; → its plan and the meshes of its rooms, or null for a house drawn whole)
    if (!o || !o.b || !o.p) return null; const near = nearOf(o.b), pl = yield* planeja(o.b, o.p, near); const THREE = (G.Realm && G.Realm.three && G.Realm.three()) || window.THREE; if (!THREE || !G.Movel3D || !G.Movel3D.partGeo || !umaPorSala(o)) return null;
    const por = new Map(), at = ondeDe(o), lod = near ? 0 : 1, P = new Map(), tem = (velho && velho.porMarca) || P, V = { get: k => P.get(k) || tem.get(k) }, R = { pl, near, por: P, malhas: [], steam: [], words: [], gs: new Set(), feito: false }, guarda = L => { for (const m of L) { R.malhas.push(m); if (tem.get(m.userData.marca) !== m) P.set(m.userData.marca, m); } }; for (const t of daCasa(o, pl.list)) { const k = comodoDe(o.p, t); let L = por.get(k); if (!L) por.set(k, L = []); L.push(t); } if (!velho) PRONTAS.set(o, R);
    for (const L of por.values()) { yield; const GM = yield* gemeosDe(THREE, o, L, at, lod, V); guarda(GM.malhas); for (const g of GM.gs) R.gs.add(g); if (GM.list.length) { yield; const q = yield* salasDe(THREE, o, GM.list, at, lod, V); guarda(q.malhas); R.steam.push(...q.steam); R.words.push(...q.words); } }
    R.feito = true; return R;
  };
  D.draw = function (o, grp, meshes, velho, feito) { // (velho: what was drawn of it till now — D.step —: the rooms that are the same go over; feito: what D.prepara made for this)
    if (!o || !o.b || !o.p || !grp || !G.MESH3D || !G.Mesh3D || !G.Movel3D || !G.Movel3D.partGeo) return;
    const THREE = (G.Realm && G.Realm.three && G.Realm.three()) || window.THREE; if (!THREE) return;
    // (a seat, by its rooms: made ahead, or made now; what was made ahead for another plan of it, thrown away)
    const novas0 = NOVAS; let R = feito || PRONTAS.get(o) || null; PRONTAS.delete(o); if (R && (!R.feito || R.pl.p !== o.p)) { for (const m of R.por.values()) m.dispose(); R = null; } if (!R && umaPorSala(o)) R = deUma(D.prepara(o, velho)); PRONTAS.delete(o);
    const near = R ? R.near : nearOf(o.b); const pl = R ? R.pl : D.plan(o.b, o.p, near); const at = ondeDe(o);
    const dg = new THREE.Group(); dg.matrixAutoUpdate = false; dg.name = 'dentro'; const mine = [], steam = [], words = [];
    const MT = new THREE.Matrix4(), CL = new THREE.Color(); let GM, GR = [];
    if (R) { const gs = [...R.gs].sort(); GM = { malhas: R.malhas, gs, sig: estaoGemeos(gs) }; GR.fora = []; GR.steam = R.steam; GR.words = R.words; } else { GM = deUma(gemeosDe(THREE, o, daCasa(o, pl.list), at, near ? 0 : 1, velho && velho.porMarca)); GR = groupsOf(GM.list === pl.list ? pl : Object.assign({}, pl, { list: GM.list }), o.b, at, near ? 0 : 1); }
    for (const m of GM.malhas) { dg.add(m); mine.push(m); }
    for (const g of GR) {
      const geo = G.Movel3D.partGeo(g.name, g.pt, g.pat); if (!geo) continue;
      const m = new THREE.InstancedMesh(geo, o.MI, g.list.length); m.name = 'dentro:' + g.name + '/' + g.pt; m.receiveShadow = true; if (o.shade) o.shade(m); if (RENTE.test(g.name)) m.castShadow = false; m.matrixAutoUpdate = false;
      g.list.forEach(([e, col], k) => { MT.fromArray(e); m.setMatrixAt(k, MT); const L = G.Realm.lin(col); m.setColorAt(k, CL.setRGB(L[0], L[1], L[2])); });
      m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; m.computeBoundingSphere(); dg.add(m); mine.push(m);
    }
    for (const q of GR.fora) { const m = malhaFora(THREE, o, q, near ? 0 : 1); if (m) { dg.add(m); mine.push(m); } }
    // (the steam: one mesh a model, an instance a plate, its brightness each frame — D.step)
    const byName = new Map(); for (const s of GR.steam) { let L = byName.get(s.name); if (!L) byName.set(s.name, L = []); L.push(s); }
    for (const [name, L] of byName) { const geo = G.Movel3D.partGeo(name, 'vapor', 0); if (!geo) continue;
      const m = new THREE.InstancedMesh(geo, steamMat(THREE), L.length); m.name = 'dentro:vapor/' + name; m.matrixAutoUpdate = false; m.renderOrder = 3; m.frustumCulled = false;
      L.forEach((s, k) => { MT.fromArray(s.e); m.setMatrixAt(k, MT); const h = heatOf(s.t0); m.setColorAt(k, CL.setRGB(h, h, h)); });
      m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; dg.add(m); mine.push(m); steam.push({ m, t0: L.map(s => s.t0) }); }
    // (the words on a board: its own picture, a mesh of its own)
    for (const w of GR.words) { const tw = wordsOf(THREE, o.b, w); const geo = G.Movel3D.partGeo(w.name, 'escrita', 0); if (!tw || !geo) continue;
      const m = new THREE.Mesh(geo, tw.mat); m.name = 'dentro:escrita/' + w.name; m.matrixAutoUpdate = false; m.matrix.fromArray(w.e); m.renderOrder = 2; dg.add(m); words.push(m); }
    // (the hands on the white wall and the children's heights on the door post: painted by js/casa-assina.js, a sheet each — D-1545)
    if (G.CasaAssina) for (const m of G.CasaAssina.malhas(o, at)) { dg.add(m); words.push(m); }
    grp.add(dg); if (meshes) for (const m of mine) meshes.push(m);
    DRAWN.set(o, { grp: dg, parent: grp, meshes: mine, list: meshes || null, sig: pl.sig, gs: GM.gs, gsig: GM.sig, gemeos: GM.malhas, porMarca: new Map(GM.malhas.map(m => [m.userData.marca, m])), near, t: G.S.clock, tv: vida(), n: pl.list.length, novas: NOVAS - novas0, steam, words });
  };
  // each frame, the steam of the hot plates of an inside open rising and fading as they cool; once a second of the world — or of the noble packs'
  // own clock (N.vida), for the world may be stopped: the hall is dressed meanwhile, and a pack nobody asks for during a minute of it is given back,
  // its things left black (T-2244) —, the things drawn again — only them — when their cause has changed (the signature), or the body came near or went
  // (the level of what is drawn)
  const vida = () => (G.Nobre3D && G.Nobre3D.vida ? G.Nobre3D.vida() : 0);
  D.step = function (o) {
    const d = o && DRAWN.get(o); if (!d) return;
    if (d.steam.length && STEAM) {
      const now = (typeof performance !== 'undefined' ? performance.now() : 0) / 1000; STEAM.map.offset.set(Math.sin(now * 0.6) * 0.05, -((now * 0.11) % 1));
      const THREE = (G.Realm && G.Realm.three && G.Realm.three()) || window.THREE; const CL = d.CL || (d.CL = new THREE.Color());
      for (const s of d.steam) { s.t0.forEach((t0, k) => { const h = heatOf(t0); s.m.setColorAt(k, CL.setRGB(h, h, h)); }); if (s.m.instanceColor) s.m.instanceColor.needsUpdate = true; }
    }
    if (!o.items || d.parent !== o.items.grp) { d.obra = null; return; } const sala = umaPorSala(o); if (sala) VIVAS.add(o.b.id);
    if (d.obra) { if (G.Fila.tem(FILA(o))) return; d.obra = null; } // (being laid again: below; or dropped by the queue, and asked for anew)
    const tv = vida(); if (Math.abs(G.S.clock - d.t) < 1 && Math.abs(tv - d.tv) < 1000) return; d.t = G.S.clock; d.tv = tv;
    const near = nearOf(o.b); if (d.sig === D.sig(o.b, o.p) + (near ? '' : '#far') && d.near === near && d.gsig === estaoGemeos(d.gs)) return; // (or the doubles have come)
    // (a palace is laid and made again a room a step, by the queue of what is made in slices — js/fila3d.js, guard 852 —, and what stands in it goes on standing till the new is whole: a guard who came in was the whole
    // house laid again in one frame, 12 ms of it and up to 112 — L-2349l)
    if (!sala) { troca(o, d, null); return; } const gen = D.prepara(o, d), onde = ondeDe(o); d.obra = gen; const vale = () => d.obra === gen && DRAWN.get(o) === d && !!o.items && d.parent === o.items.grp;
    if (!G.Fila.pede(FILA(o), { prio: 'natureza', perto: () => (vale() ? onde : null), passo: () => { if (!vale()) return true; const q = gen.next(); if (!q.done) return false; d.obra = null; troca(o, d, q.value); return true; } })) d.obra = null;
  };
  const FILA = o => 'dentro:' + o.b.id;
  function troca(o, d, feito) { // (the new in, the old out, in one frame; what is the same in both, left where it is)
    if (d.list) for (const m of d.meshes) { const i = d.list.indexOf(m); if (i >= 0) d.list.splice(i, 1); } D.draw(o, d.parent, d.list, d, feito); const n = DRAWN.get(o), fica = new Set(n && n !== d ? n.meshes : NONE_);
    d.parent.remove(d.grp); for (const m of d.meshes) if (!fica.has(m)) m.dispose();
  }
  D.emObra = o => { const d = o && DRAWN.get(o); return !!(d && d.obra); };
  // (those of the rooms the eye sees nothing of, for who hides the noble rooms themselves: Sala3D.oculta — q, what Build3D.comodos says)
  D.oculta = (o, q, out) => { const d = o && DRAWN.get(o); if (d) for (const m of d.gemeos) { const k = m.userData.room; if (k < 0 || q.vistos.has(k)) continue; m.userData.semSol = !q.luz.has(k); out.push(m); } };
  // (for the proofs: what is drawn of an inside open — its things and its signature, its steam and its boards)
  D.drawn = o => { const d = o && DRAWN.get(o); return d ? { sig: d.sig, n: d.n, near: d.near, meshes: d.meshes.length, gemeos: d.gemeos.filter(m => m.name.startsWith('dentro:nobre/')).map(m => m.name.slice(13)).sort(), salas: d.gemeos.filter(m => m.name.startsWith('dentro:sala/')).length, gsig: d.gsig, novas: d.novas, steam: d.steam.reduce((n, s) => n + s.t0.length, 0), heat: d.steam.length ? d.steam.map(s => s.t0.map(heatOf)) : [], words: d.words.length } : null; };
  // what a person holds of a tavern's now, as the 3D draws it in the hands (the front P6: the cup the keeper carries, the cup a guest
  // drinks from, the plate the body holds) — { name (the model: 'comida-<prato>', 'bebida-<bebida>'), parts (those that show now),
  // paint(part) → [rgb 0–255, pattern], level(part) → the matrix of the part in the model's frame (the broth's level that goes down:
  // put after the thing's own), st, fresco, quente, t0, why }; null when it holds nothing of a tavern's. Only reads
  D.served = function (v) {
    const s = G.Atmos && G.Atmos.serving ? G.Atmos.serving(v) : null; if (!s) return null; const b = G.S.buildings.get(s.b); if (!b) return null;
    const W = G.Atmos.within(b); const look = G.Movel3D && G.Movel3D.look ? G.Movel3D.look(b) : null;
    const name = s.k === 'food' ? dishOf(s.prato) : vesselName(W, s.k); const t = { k: name, key: 'mao/' + v.id, x: 0, z: 0, st: s.st, fresco: s.fresco, c: null };
    const parts = (MESH(name) && G.Mesh3D ? G.Mesh3D.parts(name) : []).filter(pt => shows(pt, t)); // (by the loader: its pack asked for, L-2262)
    return { name, parts, paint: pt => { const pp = paintOf(pt, t, W, look); return pp ? [pp[0], (PAT()[pp[1]] || 0)] : null; }, level: pt => (pt === 'nv' ? D.levelAt(name, s.st) : null), st: s.st, fresco: s.fresco, quente: s.quente, t0: s.t0, why: s.why };
  };
  // the keeper's cloth over his shoulder, for the drawing of the body (the front P6): { name, parts, paint(part), why } for the keeper of
  // a tavern whose people weaves, at his counter now (G.Atmos.within's ombro); null otherwise. Only reads
  D.ombro = function (v) {
    const b = v && v.job ? G.S.buildings.get(v.job) : null; if (!b || b.type !== 'taverna' || !G.Atmos || !G.Atmos.within) return null;
    const W = G.Atmos.within(b); if (!W.ombro || W.ombro.id !== v.id) return null; const look = G.Movel3D && G.Movel3D.look ? G.Movel3D.look(b) : null;
    const name = NAME('pano-ombro'); const t = { k: 'pano-ombro', key: 'ombro/' + v.id, x: 0, z: 0, c: null };
    return { name, parts: MESH('pano-ombro') && G.Mesh3D ? G.Mesh3D.parts(name) : [], paint: pt => { const pp = paintOf(pt, t, W, look); return pp ? [pp[0], (PAT()[pp[1]] || 0)] : null; }, why: W.ombro.why };
  };
})(window.G = window.G || {});
