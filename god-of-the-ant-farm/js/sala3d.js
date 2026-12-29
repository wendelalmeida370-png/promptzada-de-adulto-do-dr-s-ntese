'use strict';
// ============================================================
//  Sala3D: the noble rooms of the 3D — the architecture and the
//  art a people puts in the halls of its power, over the room the
//  plan gives: the wall's facing and its paintings, the friezes
//  and the cornices, the coffers, the pavement, the columns with
//  their capitals, the dais, the throne under its canopy, the
//  statues in their niches —, drawn from the pieces of the
//  people's pack (G.Nobre3D) by the people's own recipe
//  (js/sala-<povo>.js). The contract: planos/vitrine.md (D-1200 on).
//   · S = Sa.sala(b, plan, room): the room told to a recipe, in its
//     own frame (pure: the plan and the people in);
//   · K: the kit a recipe builds with;
//   · Sa.estilo(povo, { trono(S, K), conselho(S, K), ... });
//   · the life of an open inside (build3d.js asks): Sa.due(o),
//     Sa.make(o), Sa.entra(o), Sa.step(o), Sa.drop(o).
//  What is solid, lit or used is the plan's — its columns, its
//  dais, its throne, its braziers —: a recipe only gives it its
//  face. Only seen: nothing here touches the world nor draws on
//  any chance; a choice is by the building's id (G.hash).
// ============================================================
(function (G) {
  const Sa = G.Sala3D = {};
  const RECEITAS = new Map();
  Sa.MAIS = []; // (more of the kit, told by another file: js/sala-mais.js)
  Sa.DEPOIS = []; // (what the world lays in a dressed room, whatever its recipe — the map on the council's table, js/mapa3d.js —: f(S, K, ob))
  // a people's recipe: { <fn of the room>: (S, K) => void, ... } — trono, conselho, banquete, audiencia, vestibulo, portico, patio, aposento,
  // escritorio, tesouro, guarda... and fora: the building's outside (its faces, its portal, its gables). A room with no recipe is as before
  // (a recipe that draws with a group of the people's pack that only its rooms use says so — banquete.grupo = 'corte' —: D-1206)
  Sa.estilo = function (povo, rec) { RECEITAS.set(povo, Object.assign(RECEITAS.get(povo) || {}, rec)); const N = G.Nobre3D; if (N) for (const c of [povo, ...Object.values(rec).filter(f => f && f.grupo).map(f => povo + '/' + f.grupo)]) if (!N.FEITOS.includes(c)) N.FEITOS.push(c); };
  // (the family's rooms wore the chamber's recipe when they were all called so: they keep it till their people's artist gives each its own — D-1080)
  Sa.ATE = { familia: 'aposento', hospedes: 'aposento', filhos: 'aposento', jantar: 'aposento', gabinete: 'aposento' };
  Sa.receita = (povo, fn) => { const R = RECEITAS.get(povo); return (R && (R[fn] || R[Sa.ATE[fn]])) || null; };
  Sa.grupo = (povo, fn) => { const f = Sa.receita(povo, fn); return (f && f.grupo) || ''; };
  Sa.povoDe = b => b.style || (b.ip && b.ip.c) || 'classico';

  // ------------------------------ S: the room, in its own frame ------------------------------
  // (metres; the origin the middle of the room's floor; +z toward the street — the canonical front: a throne stands at the back, z = −D/2, and
  // looks to +z —, +x to the right of who looks from the back wall to the front... of the one who sits: S.W across, S.D deep, S.H up to the
  // ceiling. yaw and o: the frame in the world: world = o + Ry(yaw) · p)
  //   S.lados.fundo | frente | esq | dir — the four faces of the room, each { len, o: [x, z] its middle, u: [ux, uz] along it, left to right for
  //     who looks at it, n: [nx, nz] into the room, h, vaos: [{ tipo: 'porta' | 'janela' | 'vao', u0, u1, y0, y1, rua }] its openings in its own
  //     metres (u from its middle), aberto: true where there is no wall };
  //   S.itens: the plan's pieces in the room { id, kind, as (what it serves as: any throne's 'trono'), x, y, z, ry, w, d, h, it }; S.colunas: the ones that are columns;
  //   S.estrados: the dais as one walks on it, strip after strip from its front step to its top, the last [{ x0, z0, x1, z1, y }], y over the floor
  //     (none: []); S.H is the storey's ceiling: a hall open to its roof goes on up over it (S.telhado, js/sala-mais.js);
  //   S.povo, S.tipo (the building's type), S.fn, S.id, S.rico (0..2), S.tem(m) — has the people this material (D-440) —, S.precioso: 'ouro' |
  //     'dourado' (gold had, never bronze: what is painted bronze is gilded) | 'bronze' | 'tinta'; S.dado(k): a number of [0, 1) by the building's id and k (never a chance)
  const FRENTE = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] };
  Sa.BATENTE = 0.04;
  Sa.sala = function (b, p, m) {
    const l = p.levels.find(q => q.lv === m.lv); const ez = FRENTE[p.side] || FRENTE.S, ex = [ez[1], -ez[0]]; const r = m.r; const cx = (r[0] + r[2]) / 2, cz = (r[1] + r[3]) / 2;
    const W = Math.abs((r[2] - r[0]) * ex[0] + (r[3] - r[1]) * ex[1]), D = Math.abs((r[2] - r[0]) * ez[0] + (r[3] - r[1]) * ez[1]);
    const loc = (x, z) => [(x - cx) * ex[0] + (z - cz) * ex[1], (x - cx) * ez[0] + (z - cz) * ez[1]];
    const yaw = Math.atan2(ez[0], ez[1]);
    // (a room wholly under a higher storey ends at that storey's boards, not at the top of its own level: the great palace's banquet, beside a hall twice as high)
    let H = l.h; if (!m.open) for (const q of p.levels) if (q.y > l.y + 0.5 && q.area) for (const a of q.areas || [q.area]) if (a[0] < r[0] + 0.15 && a[1] < r[1] + 0.15 && a[2] > r[2] - 0.15 && a[3] > r[3] - 0.15) H = Math.min(H, q.y - (q.slab || 0) - l.y);
    const lados = {
      fundo: { len: W, o: [0, -D / 2], u: [1, 0], n: [0, 1] }, frente: { len: W, o: [0, D / 2], u: [-1, 0], n: [0, -1] },
      esq: { len: D, o: [-W / 2, 0], u: [0, -1], n: [1, 0] }, dir: { len: D, o: [W / 2, 0], u: [0, 1], n: [-1, 0] } };
    // (how deep an opening goes from this room: through its wall, a hair less. Where the room past it is dressed too each lines its own: to the leaf that closes it, which stands
    // Sa.BATENTE in from the face of the first of the two — build3d's leafPose —, as a stone frame changes at its rebate, and with the door shut neither shows the other's, which
    // is not drawn then (D-1207); to the middle of the wall where nothing closes it)
    const fundo = (w, h, L, F) => { const a = h.at / L, d = w.t / 2 + 0.2, x = w.a[0] + (w.b[0] - w.a[0]) * a - (ex[0] * F.n[0] + ez[0] * F.n[1]) * d, z = w.a[1] + (w.b[1] - w.a[1]) * a - (ex[1] * F.n[0] + ez[1] * F.n[1]) * d;
      const v = h.kind !== 'janela' && p.rooms.find(q => q !== m && (q.lv === m.lv || q.lv === w.lv) && x > q.r[0] && x < q.r[2] && z > q.r[1] && z < q.r[3]); if (!v || !Sa.receita(Sa.povoDe(b), v.fn)) return w.t - 0.004; const dr = p.doors.find(q => q.id === h.door); return !dr || dr.kind === 'vao' || dr.kind === 'grade' ? w.t / 2 : dr.rooms[0] === m.id ? Math.min(w.t / 2, Sa.BATENTE) : Math.max(w.t / 2, w.t - Sa.BATENTE); };
    // (a window as tall as two storeys, a room on each behind it — the palace's study and the chamber over it, D-1082 —: the upper room's starts a hand over its floor, the lower one's ends under its cornice,
    // so that the lining of each closes it short of the boards between them: L-2323)
    const corta = (h, dy, alto) => h.kind === 'janela' && (alto ? (h.sill || 0) + h.h - dy > H + 0.05 && !m.open : dy > 0 && (h.sill || 0) < dy - 0.05);
    for (const k in lados) { const F = lados[k]; F.lado = k; F.h = H; F.vaos = []; F.paredes = []; let cover = 0;
      for (const w of p.walls) {
        // (an upper room at the side of a hall twice as high ends at the hall's own wall, of the storey below: it rises past this floor; `dy`, this floor over its foot — L-2565)
        let dy = 0; if (w.lv !== m.lv) { const lw = p.levels.find(q => q.lv === w.lv); dy = lw ? l.y - lw.y : 0; if (!(dy > 0.5 && w.h - dy > H * 0.6)) continue; }
        const A = loc(w.a[0], w.a[1]), B = loc(w.b[0], w.b[1]); const off = q => (q[0] - F.o[0]) * F.n[0] + (q[1] - F.o[1]) * F.n[1], al = q => (q[0] - F.o[0]) * F.u[0] + (q[1] - F.o[1]) * F.u[1];
        if (Math.abs(off(A) + w.t / 2) > 0.12 || Math.abs(off(B) + w.t / 2) > 0.12) continue; const u0 = Math.max(-F.len / 2, Math.min(al(A), al(B))), u1 = Math.min(F.len / 2, Math.max(al(A), al(B))); if (u1 - u0 < 0.05) continue; cover += u1 - u0; if (!dy) F.paredes.push({ u0, u1, sola: w.outer ? w.t - 0.004 : w.t / 2 });
        const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1;
        for (const h of p.holes) { if (h.wall !== w.id || dy && ((h.sill || 0) + h.h < dy + 0.05 || (h.sill || 0) > dy + H - 0.05)) continue; const q = loc(w.a[0] + (w.b[0] - w.a[0]) * h.at / L, w.a[1] + (w.b[1] - w.a[1]) * h.at / L); const u = al(q); if (u + h.w / 2 < -F.len / 2 + 0.02 || u - h.w / 2 > F.len / 2 - 0.02) continue; if (Math.min(H, (h.sill || 0) + h.h - dy) - Math.max(0, (h.sill || 0) - dy) < 0.05) continue; // (a window wholly over this ceiling is the room above's)
          F.vaos.push({ tipo: h.kind === 'janela' ? 'janela' : h.kind === 'vao' ? 'vao' : 'porta', u0: u - h.w / 2, u1: u + h.w / 2, y0: Math.max(corta(h, dy, 0) ? 0.08 : 0, (h.sill || 0) - dy), y1: Math.min(corta(h, dy, 1) ? H - 0.45 : H, (h.sill || 0) + h.h - dy), rua: !!w.outer, porta: h.door, grade: h.kind === 'grade', fundo: fundo(w, h, L, F) }); } }
      F.vaos.sort((a, c) => a.u0 - c.u0); F.aberto = cover < F.len * 0.5; }
    const itens = p.items.filter(it => it.room === m.id && it.lv === m.lv).map(it => { const q = loc(it.x, it.z); const def = G.Interiors.ITEMS[it.kind]; return { id: it.id, kind: it.kind, as: (def && def.as) || it.kind, x: q[0], y: it.y || 0, z: q[1], ry: (it.ry || 0) - yaw, w: it.w, d: it.d, h: it.h, it }; });
    const mt = G.Nobre3D ? G.Nobre3D.materia(b) : { precioso: 'tinta' }; const lk = G.Movel3D && G.Movel3D.look ? G.Movel3D.look(b) : { rico: 0 };
    const estrados = (p.estrados || []).filter(q => q.lv === m.lv && q.r[0] > r[0] - 0.1 && q.r[2] < r[2] + 0.1 && q.r[1] > r[1] - 0.1 && q.r[3] < r[3] + 0.1).map(q => { const a = loc(q.r[0], q.r[1]), c = loc(q.r[2], q.r[3]); return { x0: Math.min(a[0], c[0]), z0: Math.min(a[1], c[1]), x1: Math.max(a[0], c[0]), z1: Math.max(a[1], c[1]), y: q.y }; }).sort((a, c) => a.y - c.y);
    const T = G.Space.TILE;
    return { b, p, m, id: b.id, povo: Sa.povoDe(b), tipo: b.type, fn: m.fn, lv: m.lv, W, D, H, area: r, aberta: !!m.open, lados, itens, estrados, colunas: itens.filter(q => q.kind === 'coluna'), rico: lk.rico | 0, precioso: mt.precioso, tem: k => !!mt[k],
      dado: k => (G.hash(b.id, k, 77) % 10007) / 10007, yaw, o: [b.x * T + cx, G.Space.plinth(b).y0 + l.y, b.y * T + cz] };
  };
  // (what the drawing of a building's rooms depends on: made again when it changes)
  Sa.sigOf = (b, so) => { const mt = G.Nobre3D.materia(b); return Sa.povoDe(b) + '|' + mt.sig + '|' + (G.Movel3D && G.Movel3D.look ? G.Movel3D.look(b).rico | 0 : 0) + '|' + (so ? '' : G.Nobre3D.gen(Sa.povoDe(b))) + '|' + G.Nobre3D.nivel(); }; // (so: a building the halls' group is nothing to — Sa.sozinha: not made again when it comes)

  // ------------------------------ K: the kit a recipe builds with ------------------------------
  // Everything a recipe asks is written down as work to do (ob.fila) and done after it has run, in slices of a frame: so a frame kept
  // (K.moldura) is known to the walls and the strips that run into it whatever the order the recipe asks in. All in the room's own frame
  // [m]; what is not a model is gathered in one mesh a (set of pictures, way of being cut), its vertex colour the shade of the corners, of
  // the cornices, of the feet of what stands on the floor. A name the pack does not have draws nothing and answers false (ob.falta); a stone and a band asked for the same face: the stone's, and it is told (ob.dobra, L-2596)
  const ANEL = ['fundo', 'dir', 'frente', 'esq']; // (the four sides left to right for who looks at them: a frieze runs on from one to the next)
  const VIZ = { fundo: ['esq', 'dir'], dir: ['fundo', 'frente'], frente: ['dir', 'esq'], esq: ['frente', 'fundo'] };
  const CHAO = 0.012; // (the floor drawn a hair over the storey's: Build3D's FLOOR_UP)
  const TR = () => (G.Realm && G.Realm.three && G.Realm.three()) || (typeof window !== 'undefined' && window.THREE) || null;
  const mix = (a, b, t) => a + (b - a) * t; const lim = (x, a, b) => Math.max(a, Math.min(b, x));
  // (a colour told '#rrggbb' or [r, g, b] of 0..1 linear: linear)
  const linCor = c => { if (!c) return null; if (Array.isArray(c)) return c; const n = parseInt(c.slice(1), 16); return [n >> 16, (n >> 8) & 255, n & 255].map(q => { q /= 255; return q <= 0.04045 ? q / 12.92 : Math.pow((q + 0.055) / 1.055, 2.4); }); };
  // (the cuts of a length: its ends, the places given, and none longer than the step)
  function cortes(a, b, passo, xs) {
    const q = [a, b]; for (const x of xs || []) if (x > a + 0.004 && x < b - 0.004) q.push(x); q.sort((x, y) => x - y);
    const out = [a]; for (let i = 1; i < q.length; i++) { const d = q[i] - out[out.length - 1]; if (d < 0.004) { if (i === q.length - 1) out[out.length - 1] = b; continue; } const n = Math.max(1, Math.ceil(d / passo - 1e-6)), p0 = out[out.length - 1]; for (let k = 1; k <= n; k++) out.push(k === n ? q[i] : p0 + d * k / n); }
    return out;
  }
  // (a slow unevenness of a wall, of the building's own: lighter and darker by a twentieth over a metre or two — no repeat jumps to the eye)
  const mancha = (id, x, y, z) => { const h = (i, j, k) => (G.hash(i * 73 + j * 1291 + 17, k * 31 + 5, id & 1023) % 1024) / 1024; const q = [x * 0.7 + 50, y * 0.7 + 50, z * 0.7 + 50], i = q.map(Math.floor), f = q.map((v, k) => { const t = v - i[k]; return t * t * (3 - 2 * t); }); let s = 0;
    for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) for (let c = 0; c < 2; c++) s += h(i[0] + a, i[1] + b, i[2] + c) * (a ? f[0] : 1 - f[0]) * (b ? f[1] : 1 - f[1]) * (c ? f[2] : 1 - f[2]); return 0.93 + 0.11 * s; };
  // a mesh in the making
  function Malha(set, corte, dupla) { this.set = set; this.corte = corte; this.dupla = dupla; this.P = []; this.N = []; this.U = []; this.C = []; this.I = []; this.sombra = false; this.w = null; }
  Malha.prototype = {
    v(p, n, u, v, c, cor) { const k = this.P.length / 3; this.P.push(p[0], p[1], p[2]); this.N.push(n[0], n[1], n[2]); this.U.push(u, v); if (cor) this.C.push(c * cor[0], c * cor[1], c * cor[2]); else this.C.push(c, c, c); return k; },
    tri(a, b, c) { const P = this.P, N = this.N; const A = a * 3, B = b * 3, D = c * 3; const ux = P[B] - P[A], uy = P[B + 1] - P[A + 1], uz = P[B + 2] - P[A + 2], vx = P[D] - P[A], vy = P[D + 1] - P[A + 1], vz = P[D + 2] - P[A + 2];
      const x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; if (x * x + y * y + z * z < 1e-14) return; const s = x * (N[A] + N[B] + N[D]) + y * (N[A + 1] + N[B + 1] + N[D + 1]) + z * (N[A + 2] + N[B + 2] + N[D + 2]); if (s >= 0) this.I.push(a, b, c); else this.I.push(a, c, b); },
    // (a grid of nu × nv points: f(i, j) → [p, n, u, v, shade]; tem(i, j): is there a cell there)
    grade(nu, nv, f, tem, cor) { const id = new Int32Array(nu * nv).fill(-1); const at = (i, j) => { const k = j * nu + i; if (id[k] < 0) { const q = f(i, j); id[k] = this.v(q[0], q[1], q[2], q[3], q[4], cor); } return id[k]; };
      for (let j = 0; j + 1 < nv; j++) for (let i = 0; i + 1 < nu; i++) { if (tem && !tem(i, j)) continue; const a = at(i, j), b = at(i + 1, j), c = at(i + 1, j + 1), d = at(i, j + 1); this.tri(a, b, c); this.tri(a, c, d); } },
  };
  // the section of a moulding: [[out, up, (where in the picture, 0 foot – 1 top)], ...] from its foot to its top. Without places given, the
  // picture runs along it by its length; a plain strip shows the whole picture on its face, its two edges the picture's own edge
  function secao(perfil, h, sai) {
    const q = perfil ? perfil.map(p => p.slice()) : [[0, 0, 0], [sai, 0, 0.004], [sai, h, 0.996], [0, h, 1]]; let comp = 0; const L = [0]; for (let i = 1; i < q.length; i++) { comp += Math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1]); L.push(comp); }
    const pin = q.some(p => p.length > 2); let face = comp; if (pin) { if (!perfil) face = h; else { const d = q.map((p, i) => [p[2], L[i]]).filter(p => p[0] !== undefined); const lo = d[0], hi = d[d.length - 1]; face = hi[0] - lo[0] > 0.01 ? (hi[1] - lo[1]) / (hi[0] - lo[0]) : comp; } }
    // (the segments, their normals [out, up]; two that meet at a gentle angle share theirs: a rounded moulding is round)
    const seg = []; for (let i = 0; i + 1 < q.length; i++) { const a = q[i][0] - q[i + 1][0], b = q[i + 1][1] - q[i][1], l = Math.hypot(a, b); if (l < 1e-5) continue; seg.push({ i, n: [b / l, a / l], na: null, nb: null }); }
    for (let k = 0; k < seg.length; k++) { const s = seg[k], p = seg[k - 1], r = seg[k + 1]; const j = (a, b) => { const c = a.n[0] * b.n[0] + a.n[1] * b.n[1]; if (c < 0.77) return a.n; const m = [a.n[0] + b.n[0], a.n[1] + b.n[1]], l = Math.hypot(m[0], m[1]); return [m[0] / l, m[1] / l]; }; s.na = p ? j(s, p) : s.n; s.nb = r ? j(s, r) : s.n; }
    const v = q.map((p, i) => (p[2] !== undefined ? p[2] : L[i] / comp)); let y0 = 1e9, y1 = -1e9, s1 = 0; for (const p of q) { y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); s1 = Math.max(s1, p[0]); }
    return { q, seg, v, face, y0, y1, s1 };
  }
  // the common sections, of height h coming out s: a cornice's (out as it goes up), a base's, a rounded band
  Sa.perfil = function (nome, h, s, s0) {
    const a = s0 || 0.015, out = []; const curva = (n, f) => { for (let i = 0; i <= n; i++) out.push(f(i / n)); };
    if (nome === 'cornija') { out.push([0, 0], [a, 0]); curva(5, t => [mix(a, s * 0.42, 1 - Math.cos(t * Math.PI / 2)), h * 0.3 * Math.sin(t * Math.PI / 2)]); out.push([s * 0.46, h * 0.3], [s * 0.86, h * 0.36], [s * 0.86, h * 0.66]); curva(6, t => [s * 0.86 + s * 0.14 * (t - Math.sin(t * Math.PI * 2) / 7), h * (0.66 + 0.26 * t)]); out.push([s, h], [0, h]); }
    else if (nome === 'gola') { out.push([0, 0], [a, 0]); curva(8, t => [a + (s - a) * (1 - Math.cos(t * Math.PI / 2)), h * 0.86 * Math.sin(t * Math.PI / 2)]); out.push([s, h * 0.86], [s, h], [0, h]); }
    else if (nome === 'rodape') { out.push([0, 0], [s, 0], [s, h * 0.72]); curva(5, t => [mix(s, s * 0.45, 1 - Math.cos(t * Math.PI / 2)), h * (0.72 + 0.24 * Math.sin(t * Math.PI / 2))]); out.push([s * 0.45, h], [0, h]); }
    else if (nome === 'toro') { out.push([0, 0]); curva(10, t => [a + (s - a) * Math.sin(t * Math.PI), h * (0.5 - 0.5 * Math.cos(t * Math.PI))]); out.push([0, h]); }
    else out.push([0, 0], [s, 0], [s, h], [0, h]);
    return out;
  };

  // one room's work: ob.K the kit, ob.anda(ms) a slice of the work (true when whole), ob.grp what is drawn (in the world), ob.larga() all
  // given back, ob.nivel(k) the models' level, ob.quadro(rdt, on) what moves; ob.custo { chamadas, tri }, ob.toma the plan's pieces it draws.
  // o: { mat(povo, set, opt) — the material (G.Nobre3D.mat) —, sombra(mesh, cast) — the insides' layer and shadow —, lod, tom — a shade over
  // all of it: the soot of a building hurt —}. The outside of a
  // building builds with it too (js/fachada3d.js): a side may say its neighbours (viz: [left, right] names or null) and its corners
  // (cantos: [left, right], 1 the corner of a room, −1 one that comes out, 0 none)
  Sa.obra = function (povo, S, o) {
    o = o || {}; const N = G.Nobre3D; const matOf = o.mat || N.mat; const ob = { povo, S, fila: [], falta: new Set(), dobra: new Set(), toma: new Set(), malhas: new Map(), inst: new Map(), feitos: [], geos: [], grp: null, custo: { chamadas: 0, tri: 0 }, pronto: false, erro: null, lod: o.lod | 0, panos: [], vivos: [], luz: [], bicos: new Map(), portas: new Map(), ms: 0, fatia: 0 }; // (vivos: what lives in the room after it is made — the map on the table —: { quadro(rdt, perto), larga() })
    const MOL = new Map(), SOM = {}, PEDRA = new Map(), FORRO = new Set(); let forrado = false; // (PEDRA: each side's facings of stone, as the recipe lays them; FORRO: the openings whose lining is told)
    const viz = (F, k) => { const n = F.viz ? F.viz[k] : (VIZ[F.lado] || [])[k]; const V = n && S.lados[n]; return V && !V.aberto ? V : null; }; const canto = (F, k) => (F.cantos ? F.cantos[k] : viz(F, k) ? 1 : 0);
    const lado = f => (typeof f === 'string' ? S.lados[f] : f); const pt = (F, u, y, s) => [F.o[0] + F.u[0] * u + F.n[0] * s, (F.y || 0) + y, F.o[1] + F.u[1] * u + F.n[1] * s];
    const nor = (F, a, y, s) => [F.u[0] * a + F.n[0] * s, y, F.u[1] * a + F.n[1] * s];
    // (nua: what is made in it throws no shade — K.torno's and K.varre's sombra: false)
    const malha = (set, corte, dupla, nua) => { const k = set + '|' + (corte || '') + (dupla ? '|2' : '') + (nua ? '|s' : ''); let M = ob.malhas.get(k); if (!M) ob.malhas.set(k, M = new Malha(set, corte || '', !!dupla)); return M; };
    const acha = (kind, nome) => { const t = nome && N[kind](povo, nome); if (!t && nome) ob.falta.add(kind + ':' + nome); return t || null; };
    const faz = f => { ob.fila.push(f); return true; };
    // (the paint of a run of picture: trim, tile or mural → { set, u(metres along), v(metres up, height of the whole) })
    const pinta = q => { let T; if (q.mural) { T = acha('mural', q.mural); return T && { set: T.set, mural: T }; } if (q.tile) { T = acha('tile', q.tile); return T && { set: T.set, tile: T }; } if (q.trim) { T = acha('trim', q.trim); return T && { set: T.set, trim: T }; } return null; };
    const uma = q => { if (q.trim && (q.tile || q.mural)) ob.dobra.add((q.tile || q.mural) + '+' + q.trim); return pinta(q); }; // (a solid of one picture; a vault and a lantern hold two by their own words)
    // (the openings a band between two heights meets on a side, each grown by its frame; and the runs left between them)
    const vaosEm = (F, y0, y1, folga) => F.vaos.map(v => { const m = MOL.get(v); const g = m ? Math.max(0, m.w - (folga || 0)) : 0; return { v, m, u0: v.u0 - g, u1: v.u1 + g, y0: v.y0 > 0.01 && !(m && m.pe === false) ? v.y0 - g : v.y0, y1: v.y1 + g }; }).filter(q => q.y1 > y0 + 0.003 && q.y0 < y1 - 0.003);
    // (how long a straight thing goes in one piece: a metre or so in a room, a dozen on a front, whole from afar — no thread of a triangle the length of
    // a hall, one end in sight and the other behind the eye: L-2537)
    const passoReto = () => (S.corpo ? (S.longe ? 1e9 : 14) : 1.2);
    const livres = (F, y0, y1, a, b) => { let out = [[a, b]]; for (const q of vaosEm(F, y0, y1, 0)) { const n = []; for (const [x0, x1] of out) { if (q.u1 <= x0 || q.u0 >= x1) { n.push([x0, x1]); continue; } if (q.u0 > x0 + 0.02) n.push([x0, q.u0]); if (q.u1 < x1 - 0.02) n.push([q.u1, x1]); } out = n; } return out; };
    // (the shade of a wall's face at a place — told by fewer cuts on a front's second level —: its corners, its foot, the ceiling, the cornices over it)
    const somb = (F, u, y, sai) => { let f = 1; const H = S.H; if (canto(F, 0) > 0) f *= 1 - 0.3 * Math.exp(-(u + F.len / 2) / 0.2); if (canto(F, 1) > 0) f *= 1 - 0.3 * Math.exp(-(F.len / 2 - u) / 0.2); f *= 1 - 0.32 * Math.exp(-y / 0.16); if (!S.corpo) f *= 1 - 0.3 * Math.exp(-Math.max(0, H - y) / 0.3); // (the ceiling's: out of doors there is none)
      for (const s of SOM[F.lado] || []) if (s.sai > sai + 0.02 && u > s.a - 0.05 && u < s.b + 0.05 && y <= s.y + 1e-4) { const t = (s.y - y) / (2.6 * (s.sai - sai)); if (t < 1) f *= 1 - 0.42 * (1 - t) * (1 - t); } return f; };
    // (the faces met round corners that come out, itself with them: facings that close such a corner are cut at the same heights, or a dot of
    // the sky shows through where one has a point and the other a straight edge — L-2543)
    const quina = F => { const out = [F]; for (const s of [0, 1]) for (let V = F; canto(V, s) < 0 && (V = viz(V, s)) && !out.includes(V);) out.push(V); return out; };
    // (their heights together: every opening's, and the shade's own where no other cut is a hand away)
    const daQuina = (L, y0, y1) => { const duro = [].concat(...L.map(Q => [].concat(...vaosEm(Q, y0, y1, 0.03).map(v => [v.y0, v.y1])))), fica = duro.concat(y0, y1); for (const y of [].concat(...L.map(Q => alturas(Q, y0, y1))).sort((p, q) => p - q)) if (!fica.some(q => Math.abs(q - y) < 0.12)) fica.push(y); return fica; };
    const alturas = (F, y0, y1) => { if (S.longe) return []; const q = [0.12, 0.35]; for (const s of SOM[F.lado] || []) q.push(s.y - 1e-3, s.y - 0.9 * s.sai, s.y - 2.4 * s.sai); return q.filter(y => y > y0 && y < y1); };
    const pertos = F => S.longe ? [] : [-F.len / 2 + 0.18, -F.len / 2 + 0.55, F.len / 2 - 0.55, F.len / 2 - 0.18];
    const peca = { // (the plan's solid pieces that stand on the floor: the shade round their feet)
      pes: (S.itens || []).filter(q => q.y < 0.05 && q.h > 0.1 && !q.it.niche).map(q => { const t = Math.abs(Math.sin(q.ry)) > 0.7; const w = (t ? q.d : q.w) / 2, d = (t ? q.w : q.d) / 2; return [q.x - w, q.z - d, q.x + w, q.z + d]; }) };
    const sombChao = (x, z) => { let f = 1; const dW = [x + S.W / 2, S.W / 2 - x, z + S.D / 2, S.D / 2 - z]; const L = [S.lados.esq, S.lados.dir, S.lados.fundo, S.lados.frente]; if (S.W) for (let k = 0; k < 4; k++) if (L[k] && !L[k].aberto) f *= 1 - 0.34 * Math.exp(-Math.max(0, dW[k]) / 0.2);
      for (const r of peca.pes) { const d = Math.hypot(Math.max(r[0] - x, 0, x - r[2]), Math.max(r[1] - z, 0, z - r[3])); if (d < 0.8) f *= 1 - 0.42 * Math.exp(-d / 0.14); } return f; };
    const K = ob.K = { S };

    // ---- the pieces of the pack (sombra: false — it throws none: a grille finer than a grain of the sun's picture of the shadows would shut its window)
    K.modelo = function (nome, q) { q = q || {}; if (!acha('modelo', nome)) return false; const p = q.p || [0, 0, 0], k = q.k === undefined ? [1, 1, 1] : Array.isArray(q.k) ? q.k : [q.k, q.k, q.k]; const c = Math.cos(q.ry || 0), s = Math.sin(q.ry || 0);
      const corte = q.corte === undefined ? 'trama' : q.corte; const key = nome + '|' + corte + '|' + (q.lod === undefined ? '' : q.lod) + (q.sombra === false ? '|s' : ''); let I = ob.inst.get(key); if (!I) ob.inst.set(key, I = { nome, corte, lod: q.lod, list: [], cor: false, sombra: q.sombra !== false });
      ob.feitos.push([nome, p, q.ry || 0, k]); const cor = linCor(q.cor); if (cor) I.cor = true; I.list.push({ m: [c * k[0], 0, -s * k[0], 0, 0, k[1], 0, 0, s * k[2], 0, c * k[2], 0, p[0], p[1], p[2], 1], cor: cor || [1, 1, 1] }); return true; };
    K.tem = (kind, nome) => !!N[kind](povo, nome); // (has the pack this — 'modelo' | 'trim' | 'tile' | 'mural': a recipe with a second way)
    K.toma = it => { if (it) ob.toma.add(it.id); return true; };
    // (the plan's piece with a model's face: as big as the model is, or — ajusta — as wide and as deep as the piece)
    K.item = function (it, nome, q) { if (!it) return false; q = q || {}; const M = acha('modelo', nome); if (!M) return false; const b = M.box; let k = q.k === undefined ? [1, 1, 1] : Array.isArray(q.k) ? q.k.slice() : [q.k, q.k, q.k]; if (q.ajusta) k = [it.w / (b[3] - b[0]), k[1], it.d / (b[5] - b[2])];
      const p = [it.x, it.y + (q.y === undefined ? CHAO : q.y), it.z], ry = it.ry + (q.ry || 0); K.modelo(nome, Object.assign({}, q, { p, ry, k }));
      // (where it burns: each wick of the model — its anchors bico1, bico2, … in the pack, or the ones the recipe says, q.bicos —, a flame on each: D-1303)
      const B = q.bicos || Object.keys(M.anc || {}).filter(a => /^bico/.test(a)).sort().map(a => M.anc[a]); if (B.length) { const c = Math.cos(ry), s = Math.sin(ry); ob.bicos.set(it.id, B.map(a => [p[0] + a[0] * k[0] * c + a[2] * k[2] * s, p[1] + a[1] * k[1], p[2] - a[0] * k[0] * s + a[2] * k[2] * c])); if (q.outra) ob.bicos.get(it.id).outra = q.outra; } // (outra: wicks of the same lamp hung apart from its stand, [[x, y, z], …] of the room — lit with it, their own glow and their own light: D-1095h)
      return K.toma(it); };
    // (a column to the ceiling, or to ate: its base and its capital as they are, its shaft drawn out between them)
    K.coluna = function (it, q) { q = Object.assign({ base: 'coluna-base', fuste: 'coluna-fuste', capitel: 'coluna-capitel' }, q || {}); const M = ['base', 'fuste', 'capitel'].map(k => (q[k] ? acha('modelo', q[k]) : null)); if (!M[1]) return false; const topo = (q.ate === undefined ? S.H : q.ate) - (q.abaco ? q.abaco.h : 0);
      const p0 = (it.y || 0) + CHAO, alt = m => (m ? m.box[4] - Math.min(0, m.box[1]) : 0); const hb = alt(M[0]), hc = alt(M[2]), hf = M[1].box[4] - M[1].box[1]; const o2 = { ry: (it.ry || 0) + (q.ry || 0), cor: q.cor, corte: q.corte };
      if (M[0]) K.modelo(q.base, Object.assign({}, o2, { p: [it.x, p0, it.z], k: q.kBase ? [q.kBase, 1, q.kBase] : 1 })); K.modelo(q.fuste, Object.assign({}, o2, { p: [it.x, p0 + hb - M[1].box[1] * (topo - hc - p0 - hb) / hf, it.z], k: [1, (topo - hc - p0 - hb) / hf, 1] })); if (M[2]) K.modelo(q.capitel, Object.assign({}, o2, { p: [it.x, topo - hc, it.z] }));
      if (q.abaco) { const a = q.abaco.w / 2; K.bloco([it.x - a, topo, it.z - a, it.x + a, topo + q.abaco.h, it.z + a], Object.assign({ faces: 'xXzZy' }, q.abaco)); } return it.id !== undefined ? K.toma(it) : true; };

    // ---- along the walls
    K.vaos = (f, tipo) => lado(f).vaos.filter(v => !tipo || v.tipo === tipo);
    // (a strip or a moulding: lados — which sides, all of them that are walls —, y its foot, perfil its section, sai, de..ate along the one side
    // [m from its middle], h the height the picture is drawn at, vaos: false — it runs over the openings —, fase, corte, cor;
    // sem — { side: [{ u0, u1, y0, y1 }, ...] }: stretches of a side it keeps out of, as out of an opening: an apse that breaks a cornice —;
    // mais — the names of more pictures of the same set and height, drawn one after the other: a procession that does not come round again)
    K.linha = function (nome, q) {
      q = q || {}; const T = acha('trim', nome); if (!T) return false; const TS = [T, ...(q.mais || []).map(m => acha('trim', m)).filter(t => t && t.set === T.set && t.len === T.len)], nt = TS.length; const h = q.h || T.h, E = secao(q.perfil && typeof q.perfil === 'string' ? Sa.perfil(q.perfil, h, q.sai || 0.1) : q.perfil, h, q.sai === undefined ? 0.03 : q.sai); const y = q.y || 0, Y0 = y + E.y0, Y1 = y + E.y1;
      const nomes = (q.lados || ANEL.filter(k => S.lados[k])).filter(k => !lado(k).aberto), lados = nomes.map(lado); const parcial = q.de !== undefined || q.ate !== undefined; const cor = linCor(q.cor), corte = q.corte === undefined ? 'olho' : q.corte;
      const len = T.len * E.face / T.h; const anel = !parcial && lados.length === 4 && nomes.every(k => ANEL.includes(k)) && lados.every(F => viz(F, 0) && viz(F, 1)); let L = 0; const s0 = new Map(); if (anel) for (const k of ANEL) { s0.set(S.lados[k], L); L += S.lados[k].len; }
      const n = anel ? Math.max(1, Math.round(L / len)) : 0, passoU = anel && Math.abs(L / n / len - 1) < 0.14 ? L / n : len; const meio = anel ? s0.get(S.lados.fundo) + S.lados.fundo.len / 2 : 0; const fase = q.fase || 0;
      const sm = E.q.reduce((a, p) => Math.max(a, p[0]), 0); for (const F of lados) if (sm >= 0.05) (SOM[F.lado] = SOM[F.lado] || []).push({ y: Y0, sai: sm, a: parcial ? (q.de === undefined ? -F.len / 2 : q.de) : -F.len / 2, b: parcial ? (q.ate === undefined ? F.len / 2 : q.ate) : F.len / 2 });
      for (const F of lados) faz(() => {
        const M = malha(T.set, corte); const a = q.de === undefined ? -F.len / 2 : Math.max(-F.len / 2, q.de), b = q.ate === undefined ? F.len / 2 : Math.min(F.len / 2, q.ate); const sem = q.sem && q.sem[F.lado]; const tr = q.vaos === false ? [[a, b]] : livres(sem ? Object.assign({}, F, { vaos: F.vaos.concat(sem) }) : F, Y0, Y1, a, b); if (!tr.length) return;
        const c0 = parcial ? (a + b) / 2 : 0; const U = u => (anel ? (s0.get(F) + F.len / 2 + u - meio) / passoU : (u - c0) / len) + fase;
        for (const [u0, u1] of tr) { const fim = k => { const c = k ? u1 : u0; if (Math.abs(Math.abs(c) - F.len / 2) > 1e-3) return null; const V = viz(F, k), cn = canto(F, k); if (!V || !cn || !nomes.includes(V.lado) || parcial) return 0; const e = k ? -V.len / 2 : V.len / 2; return q.vaos === false || livres(V, Y0, Y1, -V.len / 2, V.len / 2).some(r => Math.abs(r[k ? 0 : 1] - e) < 1e-3) ? cn : 0; };
          const f0 = fim(0), f1 = fim(1); const us0 = cortes(u0, u1, 1.0, pertos(F));
          // (with more than one picture, a cut where one ends and the next begins: each stretch between is drawn from its own)
          const grupos = []; if (nt < 2) grupos.push([us0, T]); else { const du = anel ? passoU : len, uDe = k => u0 + (k - U(u0)) * du; let us = [us0[0]], k = Math.floor(U(u0) + 1e-6); const qual = k => TS[((k % nt) + nt) % nt]; for (const u of us0.slice(1)) { while (uDe(k + 1) < u - 1e-6) { const c = uDe(++k); if (c - us[us.length - 1] > 1e-6) us.push(c); if (us.length > 1) grupos.push([us, qual(k - 1)]); us = [c]; } us.push(u); } if (us.length > 1) grupos.push([us, qual(k)]); }
          for (const [us, Tq] of grupos) { const nu = us.length, vs = Tq.v[1] - Tq.v[0];
          for (const g of E.seg) { const p0 = E.q[g.i], p1 = E.q[g.i + 1]; const baixo = g.n[1] < -0.35 ? 0.62 : 1;
            M.grade(nu, 2, (i, j) => { const p = j ? p1 : p0, nn = j ? g.nb : g.na; let u = us[i]; const lo = u0 + (f0 || 0) * p[0], hi = u1 - (f1 || 0) * p[0]; if (us[i] === u0) u = lo; else if (us[i] === u1) u = hi; else u = lim(u, Math.min(lo, hi), Math.max(lo, hi));
              const c = somb(F, lim(u, -F.len / 2, F.len / 2), y + p[1], sm) * baixo * (p[0] < 0.002 ? 0.8 : 1); return [pt(F, u, y + p[1], p[0]), nor(F, 0, nn[1], nn[0]), U(u), Tq.v[0] + vs * E.v[g.i + j], c]; }, null, cor); } }
          // (an end in the open — at an opening, at de or ate —: closed by its own section, the picture going on round it)
          for (const k of [0, 1]) { if ((k ? f1 : f0) !== null) continue; const u = k ? u1 : u0, sg = k ? 1 : -1; tampa(M, E, p => pt(F, u, y + p[1], p[0]), nor(F, sg, 0, 0), p => [U(u) + p[0] / len, 0], T, cor, 0.8); } } });
      return true; };
    // (the end of a moulding: its section, filled)
    function tampa(M, E, at, n, uv, T, cor, c) { const THREE = TR(); const poly = [], pv = []; E.q.forEach((p, i) => { if (poly.length && Math.hypot(poly[poly.length - 1][0] - p[0], poly[poly.length - 1][1] - p[1]) < 1e-5) return; poly.push(p); pv.push(E.v[i]); });
      if (poly[0][0] > 0.001) { poly.unshift([0, poly[0][1]]); pv.unshift(pv[0]); } const z = poly[poly.length - 1]; if (z[0] > 0.001) { poly.push([0, z[1]]); pv.push(pv[pv.length - 1]); } if (poly.length < 3) return;
      const f = THREE.ShapeUtils.triangulateShape(poly.map(p => new THREE.Vector2(p[0], p[1])), []); const id = poly.map((p, i) => M.v(at(p), n, uv(p)[0], T.v[0] + (T.v[1] - T.v[0]) * pv[i], c, cor)); for (const t of f) M.tri(id[t[0]], id[t[1]], id[t[2]]); }
    // (the facing of a side between two heights, cut round every opening; tile — its metres true, from de up, a whole number of them across
    // and up where a twelfth of stretch makes it so —, or mural — the picture over the rectangle, never stretched: what is over is cut; escala: its size told, 1 its own metres, for panels that go on one another's side;
    // inicio: where on the side a repeat of the tile begins, for one that goes on from a mural's edge; base: the height where its foot stands, for a stretch
    // that begins half way up the picture; junta: every side of it meets another stretch, flush: no edge turned back to the wall — lit from the side, it was seen
    // through the joint, a thread of light by night)
    K.parede = function (f, q) {
      q = q || {}; const F = lado(f); if (!F || F.aberto) return false; if (q.trim) return K.linha(q.trim, Object.assign({}, q, { lados: [F.lado], y: q.de || 0, h: q.ate !== undefined ? q.ate - (q.de || 0) : undefined, de: q.u0, ate: q.u1 })); const T = pinta(q); if (!T) return false;
      const y0 = q.de || 0, y1 = q.ate === undefined ? S.H : q.ate, a = q.u0 === undefined ? -F.len / 2 : q.u0, b = q.u1 === undefined ? F.len / 2 : q.u1, sai = q.sai === undefined ? 0.02 : q.sai; const cor = linCor(q.cor), corte = q.corte === undefined ? 'olho' : q.corte;
      if (sai >= 0.05) (SOM[F.lado] = SOM[F.lado] || []).push({ y: y0, sai, a, b }); if (T.tile) { if (!PEDRA.has(F)) PEDRA.set(F, []); PEDRA.get(F).push({ T, cor, y0, y1, a, b }); }
      return faz(() => { const M = malha(T.set, corte); const vs = vaosEm(F, y0, y1, 0.03).filter(v => v.u1 > a && v.u0 < b);
        const passo = S.longe ? 1.4 : 1.0, us = cortes(a, b, passo, pertos(F).concat(...vs.map(v => [v.u0, v.u1]))), volta = quina(F), ys = cortes(y0, y1, passo, volta.length > 1 ? daQuina(volta, y0, y1) : alturas(F, y0, y1).concat(...vs.map(v => [v.y0, v.y1])));
        let U, V; if (T.mural) { const m = T.mural, w = b - a, h = y1 - y0; const e = q.escala || Math.max(w / m.m[0], h / m.m[1]); const cu = Math.min(1, w / (m.m[0] * e)), cv = Math.min(1, h / (m.m[1] * e)), ax = q.ax === undefined ? 0.5 : q.ax, ay = q.ay === undefined ? 0.5 : q.ay; const du = m.uv[2] - m.uv[0], dv = m.uv[3] - m.uv[1]; U = u => m.uv[0] + du * ((1 - cu) * ax + cu * (u - a) / w); V = y => m.uv[1] + dv * ((1 - cv) * ay + cv * (y - y0) / h); }
        else { const m = T.tile.m, w = b - a, h = y1 - y0; const cabe = (L, p) => { const n = Math.max(1, Math.round(L / p)); return Math.abs(L / n / p - 1) < 0.085 ? L / n : p; }; const mu = cabe(w, m[0]), mv = cabe(h, m[1]); const c = (a + b) / 2; const imp = Math.round(w / mu) % 2 ? 0.5 : 0; U = q.inicio === undefined ? u => (u - c) / mu + imp : u => (u - q.inicio) / m[0]; V = q.base === undefined ? y => (y - y0) / mv : y => (y - q.base) / m[1]; }
        const sh = (u, y) => somb(F, u, y, sai) * mancha(S.id, F.o[0] + F.u[0] * u, y, F.o[1] + F.u[1] * u); const n = nor(F, 0, 0, 1);
        M.grade(us.length, ys.length, (i, j) => [pt(F, us[i], ys[j], sai), n, U(us[i]), V(ys[j]), sh(us[i], ys[j])], (i, j) => { const u = (us[i] + us[i + 1]) / 2, y = (ys[j] + ys[j + 1]) / 2; return !vs.some(v => u > v.u0 && u < v.u1 && y > v.y0 && y < v.y1); }, cor);
        // (its edges: back to the wall at its foot, its top and its free ends; through the wall's thickness at an opening with no frame of its own)
        const vira = (A, B, n2, dx, c, uv) => M.grade(2, 2, (i, j) => { const p = i ? B : A; return [j ? [p[0] + dx[0], p[1] + dx[1], p[2] + dx[2]] : p, n2, uv(i, j)[0], uv(i, j)[1], c]; }, null, cor); const tras = p => { const z = F.n; return [-z[0] * p, 0, -z[1] * p]; };
        // (cut where the face is: a lip two centimetres deep in one triangle the length of a hall, its far end in sight and its near one behind the
        // eye, is drawn with no depth of its own — a thread across whatever stands before it, from the room next door: L-2537)
        const corre = (y, up) => { if (y < 0.03 || y > S.H - 0.03 || sai < 0.006) return; const t = tras(sai); for (const [u0, u1] of livres(F, y - 0.005, y + 0.005, a, b)) { const uu = S.corpo ? cortes(u0, u1, passoReto()) : [u0].concat(us.filter(u => u > u0 + 0.004 && u < u1 - 0.004), u1);
          M.grade(uu.length, 2, (i, j) => { const p = pt(F, uu[i], y, sai); return [j ? [p[0] + t[0], p[1], p[2] + t[2]] : p, [0, up, 0], U(uu[i]), V(y) - (j ? up * 0.004 : 0), up > 0 ? 0.95 : 0.6]; }, null, cor); } }; if (!q.junta) { corre(y0, -1); corre(y1, 1); }
        for (const k of [0, 1]) { const u = k ? b : a; if (q.junta || (!(k && q.quina) && Math.abs(Math.abs(u) - F.len / 2) < 0.02) || sai < 0.006) continue; const t = tras(sai), n2 = nor(F, k ? 1 : -1, 0, 0); M.grade(ys.length, 2, (i, j) => { const p = pt(F, u, ys[i], sai); return [j ? [p[0] + t[0], p[1], p[2] + t[2]] : p, n2, U(u) - (j ? (k ? 0.004 : -0.004) : 0), V(ys[i]), 0.8]; }, i => { const y = (ys[i] + ys[i + 1]) / 2; return !vs.some(v => u > v.u0 && u < v.u1 && y > v.y0 && y < v.y1); }, cor); } // (a free end that meets an opening stops at it)
        for (const v of vs) { if (v.m) continue; const p = sai + (q.fundo === undefined ? Math.max(0.12, S.longe ? 0 : v.v.fundo || 0) : q.fundo), i0 = 0.005; const u0 = Math.max(a, v.u0), u1 = Math.min(b, v.u1), e0 = Math.max(y0, v.y0), e1 = Math.min(y1, v.y1);
          if (v.u0 > a) vira(pt(F, u0 + i0, e0, sai), pt(F, u0 + i0, e1, sai), nor(F, 1, 0, 0), tras(p), 0.82, (i, j) => [U(u0 + (j ? p : 0)), V(i ? e1 : e0)]); if (v.u1 < b) vira(pt(F, u1 - i0, e0, sai), pt(F, u1 - i0, e1, sai), nor(F, -1, 0, 0), tras(p), 0.82, (i, j) => [U(u1 - (j ? p : 0)), V(i ? e1 : e0)]);
          if (v.y1 < y1) vira(pt(F, u0, e1 - i0, sai), pt(F, u1, e1 - i0, sai), [0, -1, 0], tras(p), 0.62, (i, j) => [U(i ? u1 : u0), V(e1 - (j ? p : 0))]); if (v.y0 > y0) vira(pt(F, u0, e0 + i0, sai), pt(F, u1, e0 + i0, sai), [0, 1, 0], tras(p), 0.95, (i, j) => [U(i ? u1 : u0), V(e0 + (j ? p : 0))]); } }); };
    // (how wide the frame of an opening comes out: never past the corner nor over the next opening's; 0: no room for one. The frame is made with it, and who
    // stops a wall at a frame asks it too — counted with the width that was asked for, a hand of wall by a window near a corner had nothing on it: L-2691c. tres:
    // a sill lower than the frame is wide takes nothing from it, that frame has three sides: K.moldura's inteiras)
    K.larguraDe = function (f, vao, w0, tres) { const F = lado(f); let w = Math.min(w0, F.len / 2 - Math.abs(vao.u0) - 0.03, F.len / 2 - Math.abs(vao.u1) - 0.03, S.H - vao.y1 - 0.03); if (vao.y0 > 0.01 && !(tres && vao.y0 < w0 + 0.02)) w = Math.min(w, vao.y0 - 0.02);
      for (const v of F.vaos) if (v !== vao && v.y1 > vao.y0 - w0 && v.y0 < vao.y1 + w0) { const g = v.u0 >= vao.u1 ? v.u0 - vao.u1 : vao.u0 - v.u1; if (g >= 0) w = Math.min(w, g / 2 - 0.01); } return w < 0.04 ? 0 : w; };
    // (the frame of an opening — the picture runs up one jamb, over the lintel and down the other, its foot (v0) toward the opening —, wide w,
    // out sai, turned back into the opening; a window's goes all round. A second section across: perfil [[out, across, (v)], ...])
    K.moldura = function (f, vao, q) {
      const F = lado(f); if (!F || F.aberto) return false; if (Array.isArray(vao)) return vao.map(v => K.moldura(f, v, q)).every(Boolean); q = q || {}; const T = acha('trim', q.trim || 'batente'); if (!T || !vao) return false; const jan = vao.y0 > 0.01; const w0 = q.w || T.h;
      const w = K.larguraDe(F, vao, w0, !!q.inteiras);
      if (!w) return false; const sai = Math.max(q.sai === undefined ? 0.07 : q.sai, jan ? 0.065 : 0.046); MOL.set(vao, { w, sai, boca: q.perfil ? Math.max(0, q.perfil[0][0]) : sai * 0.78 }); const pr = q.fundo === undefined ? 0.1 : q.fundo; const cor = linCor(q.cor), corte = q.corte === undefined ? 'olho' : q.corte;
      // (whether the opening is lined is asked when the frame is made, as below: when the recipe tells it, first of all, no wall of the room has its stone yet — L-2691m)
      if (q.inteiras) { const pe = jan && vao.y0 >= w0 + 0.02; Object.assign(MOL.get(vao), { boca: 0, pe }); return faz(() => { const forro = temForro(F, vao); if (forro) MOL.get(vao).boca = sai - 0.004; deFiguras(malha(T.set, corte), F, vao, T, w, sai, q.inteiras, pe, forro, cor); }); }
      // (a section told from the wall's face out to a deep frame's mouth has no picture for that way — a hair of its edge was drawn out over a hand's breadth, in
      // streaks, down the outer half of every window of three peoples' fronts: where the opening is lined, its stone goes on to the frame's mouth — L-2637b)
      const pf = q.perfil, fio = !!pf && pf.length > 2 && pf[1][0] - pf[0][0] > 0.03 && Math.abs(pf[1][1] - pf[0][1]) < 0.02 && Math.abs(pf[1][2] - pf[0][2]) * T.h < 0.3 * (pf[1][0] - pf[0][0]);
      return faz(() => { const M = malha(T.set, corte); if (fio && temForro(F, vao)) { const l = [pf[1][0] - 0.004, pf[0][1], pf[0][2]]; q = Object.assign({}, q, { perfil: [l].concat(pf.slice(1)) }); MOL.get(vao).boca = Math.max(0, l[0]); } const q0 = q.perfil ? q.perfil.map(p => [p[0], p[1] * w / w0, p[2]]) : [...(temForro(F, vao) ? [] : [[-pr, -0.006, 0.004]]), [sai * 0.78, -0.006, 0.01], [sai * 0.78, w * 0.62, 0.62], [sai, w * 0.64, 0.64], [sai, w, 0.99], [0, w, 1]];
        // (the section's normals: out of the wall, across away from the opening)
        const seg = []; for (let i = 0; i + 1 < q0.length; i++) { const a = q0[i], b = q0[i + 1]; const ds = b[0] - a[0], da = b[1] - a[1], l = Math.hypot(ds, da); if (l > 1e-5) seg.push([a, b, da / l, -ds / l]); }
        const lh = vao.y1 - vao.y0, lw = vao.u1 - vao.u0; const len = T.len * w / T.h, vs = T.v[1] - T.v[0];
        // (each piece: from a corner to the next; its frame: along [u, y], across [u, y])
        const L = [[[vao.u0, vao.y0], [0, 1], [-1, 0], lh, 0, jan ? 1 : 0, 1], [[vao.u0, vao.y1], [1, 0], [0, 1], lw, lh, 1, 1], [[vao.u1, vao.y1], [0, -1], [1, 0], lh, lh + lw, 1, jan ? 1 : 0]]; if (jan) L.push([[vao.u1, vao.y0], [-1, 0], [0, -1], lw, 2 * lh + lw, 1, 1]);
        for (const [c, al, ac, l, s0, m0, m1] of L) { const ts = cortes(0, l, 1.0, [0.2, l - 0.2]); for (const [a, b, ns, na] of seg) M.grade(ts.length, 2, (i, j) => { const p = j ? b : a; let t = ts[i]; if (i === 0) t = -m0 * p[1]; else if (i === ts.length - 1) t = l + m1 * p[1]; const u = c[0] + al[0] * t + ac[0] * p[1], y = c[1] + al[1] * t + ac[1] * p[1];
          const n = nor(F, ac[0] * na, ac[1] * na, ns); return [pt(F, u, y, p[0]), n, (s0 + t) / len, T.v[0] + vs * p[2], (p[0] < 0 ? 0.62 : p[0] < 0.002 ? 0.75 : 1) * (y < 0.3 ? 0.75 + y * 0.8 : 1)]; }, null, cor); } }); };

    // (a frame of whole figures — K.moldura's inteiras: how many of them its picture holds along its length —: each side takes a whole number, as near their own size as they
    // come, and at every corner stands a square with one alone, a hair further out. Drawn mitred, the strip cut a rosette in two at the corners of every opening, and its one step
    // ran through the middle of all the others: here the steps are where the picture is plain, by its two threads (LISO, of its breadth). pe: a window's fourth side, at its sill: L-2691h.
    // Its edges, where it turns back to the wall and into the opening, are of one colour, the one it ends in: the picture's last line drawn out over them was a hand of streaks — L-2691m)
    const LISO = [0.112, 0.118];
    function deFiguras(M, F, vao, T, w, s, quantas, pe, forro, cor) {
      const e = w / T.h, p0 = T.len / quantas, vs = T.v[1] - T.v[0], [a0, a1] = LISO, y0 = pe ? vao.y0 : 0, lh = vao.y1 - y0, lw = vao.u1 - vao.u0; const luz = (p, y) => (p < 0.002 ? 0.75 : 1) * (y < 0.3 ? 0.75 + y * 0.8 : 1);
      const plana = (a, b) => (Math.abs(b[0] - a[0]) > 0.03 ? 0 : 1), normais = q => { const r = []; for (let i = 0; i + 1 < q.length; i++) { const a = q[i], b = q[i + 1], ds = b[0] - a[0], da = b[1] - a[1], l = Math.hypot(ds, da); if (l > 1e-5) r.push([a, b, da / l, -ds / l]); } return r; };
      const seg = normais([[forro ? s - 0.004 : 0, -0.006, 0.004], [s, 0, 0.02], [s, a0 * w, a0], [s - 0.018, a1 * w, a1], [s - 0.018, (1 - a1) * w, 1 - a1], [s, (1 - a0) * w, 1 - a0], [s, w, 0.99], [0, w, 1]]);
      const RUMO = [[[0, 1], [-1, 0]], [[1, 0], [0, 1]], [[0, -1], [1, 0]], [[-1, 0], [0, -1]]], L = [[[vao.u0, y0], lh], [[vao.u0, vao.y1], lw], [[vao.u1, vao.y1], lh]]; if (pe) L.push([[vao.u1, vao.y0], lw]);
      L.forEach(([c, l], k) => { const [al, ac] = RUMO[k], n = Math.max(1, Math.round(l / (p0 * e))), ts = cortes(0, l, 1.0); for (const [a, b, ns, na] of seg) M.grade(ts.length, 2, (i, j) => { const p = j ? b : a, u = c[0] + al[0] * ts[i] + ac[0] * p[1], y = c[1] + al[1] * ts[i] + ac[1] * p[1]; return [pt(F, u, y, p[0]), nor(F, ac[0] * na, ac[1] * na, ns), plana(a, b) * ts[i] / l * n * p0 / T.len, T.v[0] + vs * p[2], luz(p[0], y)]; }, null, cor); });
      const m = s + 0.006, r = w / 2, bl = normais([[m - 0.018, r - a1 * w, 1 - a1], [m, r - a0 * w, 1 - a0], [m, r, 0.99], [0, r, 1]]), g = r - a1 * w, d = p0 * 0.434; for (const [cu, cy] of [[vao.u0 - r, vao.y1 + r], [vao.u1 + r, vao.y1 + r]].concat(pe ? [[vao.u0 - r, vao.y0 - r], [vao.u1 + r, vao.y0 - r]] : [])) {
        for (const [al, ac] of RUMO) for (const [a, b, ns, na] of bl) M.grade(2, 2, (i, j) => { const p = j ? b : a, t = i ? p[1] : -p[1], u = cu + al[0] * t + ac[0] * p[1], y = cy + al[1] * t + ac[1] * p[1]; return [pt(F, u, y, p[0]), nor(F, ac[0] * na, ac[1] * na, ns), plana(a, b) * (p0 / 2 + t / e) / T.len, T.v[0] + vs * p[2], luz(p[0], y)]; }, null, cor);
        M.grade(2, 2, (i, j) => { const u = cu + (i ? g : -g), y = cy + (j ? g : -g); return [pt(F, u, y, m - 0.018), nor(F, 0, 0, 1), (p0 / 2 + (i ? d : -d)) / T.len, T.v[0] + vs * (j ? 1 - a1 : a1), luz(1, y)]; }, null, cor); }
    }
    // (the lining of an opening: its two sides, its head and its sill through the wall, in stone — a frame turned back into it drew the picture's
    // last row of points out over ten centimetres, and past it the shell's bare wall showed: L-2637. The stone: the one told, K.pedra's for the
    // whole room, or the facing of its own side. A hair inside the bare wall's; fundo: how deep; false: the recipe has its own there. Every
    // real opening the recipe says nothing of has one)
    const pedraEm = (F, v) => { if (ob.pedra) return ob.pedra; let q0 = null, w0 = 0.2; for (const q of PEDRA.get(F) || []) { const w = q.a < v.u1 && q.b > v.u0 && (q.a < v.u0 - 0.02 || q.b > v.u1 + 0.02) ? (Math.min(q.y1, v.y1) - Math.max(q.y0, v.y0)) / (v.y1 - v.y0) : 0; if (w > w0 + 0.01) { w0 = w; q0 = q; } }
      if (!q0) { w0 = 0; for (const L of PEDRA.values()) for (const q of L) { const w = (q.y1 - q.y0) * (q.b - q.a); if (w > w0) { w0 = w; q0 = q; } } } return q0; };
    const temForro = (F, v) => !S.longe && v.fundo > 0.03 && !v.pintada && F.vaos.includes(v) && !!pedraEm(F, v);
    K.pedra = function (q) { const T = pinta(q || {}); if (!T || !T.tile) return false; ob.pedra = { T, cor: linCor(q.cor) }; return true; };
    K.ombreira = function (f, vao, q) { const F = lado(f); if (!F || F.aberto || !vao) return false; if (Array.isArray(vao)) return vao.map(v => K.ombreira(f, v, q)).every(Boolean); FORRO.add(vao); if (q === false) return true; q = q || {}; const T0 = q.tile ? pinta({ tile: q.tile }) : null;
      return faz(() => { if (!temForro(F, vao) && !T0) return; const P = T0 ? { T: T0, cor: linCor(q.cor) } : pedraEm(F, vao), m = P.T.tile.m, M = malha(P.T.set, q.corte === undefined ? 'olho' : q.corte), g = MOL.get(vao), cor = P.cor, fora = !!S.corpo, porta = vao.y0 < 0.01; const d = q.fundo === undefined ? vao.fundo : q.fundo, e = 0.0055, s0 = g ? g.boca : 0.004;
        // (e: how far inside the bare wall's the stone stands, a hair less than the frame's own lip that hides its edge. At three millimetres one of
        // the four samples of a point let the lit wall behind by, a dotted white thread down every jamb seen at a slant. And each of the two rooms
        // lines its half of the wall: two edges that only meet leave a crack, so each half runs on two centimetres under the other's — L-2538)
        // (an opening to the street: the front lines its own half too, at half a millimetre of this one, and the two came through each other in a comb of
        // rows — L-2637c: from a hand in, four millimetres more; the last, at the street's face, goes under the front's as the tongue does)
        const lingua = ss => (fora ? ss : [-d - 0.02].concat(ss)), rua = !fora && !!vao.rua, ei = (i, s) => (!fora && i === 0 ? e * 0.5 : rua && s < -0.12 ? e + 0.004 : e);
        // (a façade has dozens, each a hand deep: one face a side)
        const ss = lingua(fora ? [-d, s0] : cortes(-d, s0, 0.4)), ys = fora ? [vao.y0, vao.y1] : cortes(vao.y0, vao.y1, 1.0, porta ? [0.12, 0.35, vao.y1 - 0.25] : [vao.y0 + 0.2, vao.y1 - 0.25]), us = fora ? [vao.u0, vao.u1] : cortes(vao.u0, vao.u1, 1.0); const luz = s => mix(0.94, 0.76, lim((s0 - s) / Math.max(0.2, d), 0, 1)), alto = y => (1 - 0.22 * Math.exp(-(vao.y1 - y) / 0.2)) * (porta ? 1 - 0.3 * Math.exp(-y / 0.16) : 1);
        for (const k of [0, 1]) { const n = nor(F, k ? -1 : 1, 0, 0); M.grade(ss.length, ys.length, (i, j) => [pt(F, k ? vao.u1 - ei(i, ss[i]) : vao.u0 + ei(i, ss[i]), ys[j], ss[i]), n, (k ? -ss[i] : ss[i]) / m[0] + 0.5 + k * 0.37, ys[j] / m[1], luz(ss[i]) * alto(ys[j])], null, cor); }
        M.grade(us.length, ss.length, (i, j) => [pt(F, us[i], vao.y1 - ei(j, ss[j]), ss[j]), [0, -1, 0], us[i] / m[0], ss[j] / m[1] + 0.5, luz(ss[j]) * 0.72], null, cor);
        // (the sill; at a door's foot the stone lies over the world's board, its edge down to the floor)
        const ps = porta ? (vao.rua ? 0.0335 : 0.0215) : vao.y0 + e, sb = porta ? 0.012 : s0, s2 = lingua(cortes(-d, sb, 0.4)); if (porta && (fora || vao.tipo === 'janela')) return; M.grade(us.length, s2.length, (i, j) => [pt(F, us[i], ps - e + ei(j, porta ? 0 : s2[j]), s2[j]), [0, 1, 0], us[i] / m[0], s2[j] / m[1], luz(s2[j]) * (porta ? 0.9 : 1.02)], null, cor);
        if (porta) M.grade(us.length, 2, (i, j) => [pt(F, us[i], j ? ps : 0, sb), nor(F, 0, 0, 1), us[i] / m[0], (sb + (j ? 0 : ps)) / m[1], j ? 0.85 : 0.6], null, cor); }); };
    const forra = () => { for (const F of Object.values(S.lados)) if (!F.aberto) for (const v of F.vaos) if (!FORRO.has(v) && temForro(F, v) && (MOL.has(v) || PEDRA.has(F))) K.ombreira(F, v); };

    // ---- the floor and the ceiling
    // (a level face over a rectangle [x0, z0, x1, z1] at y, seen from above (1) or from under it (−1), its shade by sh(x, z))
    function plano(M, T, r, y, dir, sh, q, cor, r0) { const w = r[2] - r[0], d = r[3] - r[1]; const xs = cortes(r[0], r[2], 0.8, dir > 0 ? [-S.W / 2 + 0.2, S.W / 2 - 0.2].concat(...peca.pes.map(p => [p[0] - 0.3, p[0], p[2], p[2] + 0.3])) : []), zs = cortes(r[1], r[3], 0.8, dir > 0 ? [-S.D / 2 + 0.2, S.D / 2 - 0.2].concat(...peca.pes.map(p => [p[1] - 0.3, p[1], p[3], p[3] + 0.3])) : []);
      const b = r0 || r, cx = (b[0] + b[2]) / 2, cz = (b[1] + b[3]) / 2; let U, V; if (T.mural) { const m = T.mural, e = Math.max(w / m.m[0], d / m.m[1]), cu = w / (m.m[0] * e), cv = d / (m.m[1] * e); U = x => mix(m.uv[0], m.uv[2], 0.5 + ((x - cx) / w) * cu); V = z => mix(m.uv[1], m.uv[3], 0.5 - ((z - cz) / d) * cv); }
      else { const m = T.tile.m, ax = q.fase ? q.fase[0] : 0, az = q.fase ? q.fase[1] : 0; U = x => (x - cx) / m[0] + ax; V = z => -(z - cz) / m[1] + az; }
      M.grade(xs.length, zs.length, (i, j) => [[xs[i], y, zs[j]], [0, dir, 0], U(xs[i]), V(zs[j]), sh(xs[i], zs[j])], null, cor); }
    const inteira = () => [-S.W / 2, -S.D / 2, S.W / 2, S.D / 2];
    const pisos = [], sombPiso = (x, z) => sombChao(x, z) * mancha(S.id, x, 0, z); K.piso = function (q) { q = q || {}; const T = pinta(q); if (!T || T.trim) return false; const cor = linCor(q.cor), r = q.r || inteira(), y = q.y === undefined ? CHAO + 0.004 : q.y; if (T.tile) pisos.push({ T, q, cor, r }); return faz(() => plano(malha(T.set, q.corte === undefined ? 'olho' : q.corte), T, r, y, 1, sombPiso, q, cor)); };
    // (under a wall the pavement at its foot runs on — to the middle of a partition, whose other half is the other room's, through an outer wall —, the
    // same stones; where a border lies along the wall, the nearest field's: nobody sees it till the wall goes from before the eye, Cam3D.cutBoxes, and
    // there the shell's bare floor lay between two pavements — L-2676. A hair under that cut, Cam3D.CUT_CHAO, and no more: what
    // the cut leaves of a face standing in the wall is a line of dots over it, three tenths of a millimetre high)
    const SOLA = 0.01845, sola = () => { if (S.corpo || S.longe || !pisos.length) return; for (const F of Object.values(S.lados)) if (!F.aberto && F.paredes) { const k = F.n[0] ? 0 : 1, j = 1 - k, s = -F.n[k], face = F.o[k], longe = P => Math.abs(P.r[s > 0 ? k + 2 : k] - face); const perto = pisos.reduce((a, P) => (longe(P) < longe(a) - 0.01 || longe(P) < longe(a) + 0.01 && P.r[j + 2] - P.r[j] > a.r[j + 2] - a.r[j] ? P : a));
      for (const w of F.paredes) { const a = F.o[j] + F.u[j] * w.u0, b = F.o[j] + F.u[j] * w.u1; let falta = [[Math.min(a, b), Math.max(a, b)]]; const tira = (P, x0, x1) => { if (x1 - x0 < 0.03) return; const r = [0, 0, 0, 0]; r[j] = x0; r[j + 2] = x1; r[k] = Math.min(face, face + s * w.sola); r[k + 2] = Math.max(face, face + s * w.sola); plano(malha(P.T.set, P.q.corte === undefined ? 'olho' : P.q.corte), P.T, r, SOLA, 1, sombPiso, P.q, P.cor, P.r); };
        for (const P of pisos) if (longe(P) < 0.03) { const x0 = P.r[j], x1 = P.r[j + 2]; for (const [m, n] of falta) tira(P, Math.max(m, x0), Math.min(n, x1)); falta = falta.flatMap(([m, n]) => [[m, Math.min(n, x0)], [Math.max(m, x1), n]].filter(q => q[1] - q[0] > 0.01)); }
        for (const [m, n] of falta) tira(perto, m, n); } } };
    // (the emblem of a floor: the whole mural, turned by ry, k times its size)
    K.medalhao = function (nome, q) { q = q || {}; const T = acha('mural', nome); if (!T) return false; const k = q.k || 1, w = T.m[0] * k / 2, d = T.m[1] * k / 2, c = Math.cos(q.ry || 0), s = Math.sin(q.ry || 0), y = q.y === undefined ? CHAO + 0.01 : q.y, cor = linCor(q.cor);
      return faz(() => { const M = malha(T.set, q.corte === undefined ? 'olho' : q.corte); const n = Math.max(2, Math.ceil(2 * w / 0.5)); M.grade(n + 1, n + 1, (i, j) => { const a = i / n, b = j / n, lx = (a * 2 - 1) * w, lz = (1 - b * 2) * d, x = (q.x || 0) + lx * c + lz * s, z = (q.z || 0) - lx * s + lz * c; return [[x, y, z], [0, 1, 0], mix(T.uv[0], T.uv[2], a), mix(T.uv[1], T.uv[3], b), sombChao(x, z)]; }, null, cor); }); };
    // (a border round a rectangle, in it — of a pavement (or, teto, of a ceiling) —: the strip w wide, its foot to the outside, mitred, a whole
    // number of its repeats a side)
    K.cercadura = function (nome, q) { const T = acha('trim', nome); if (!T || !q || !q.r) return false; const r = q.r, w = q.w || T.h, dir = q.teto ? -1 : 1, y = q.y === undefined ? (q.teto ? S.H - 0.03 : CHAO + 0.008) : q.y, cor = linCor(q.cor);
      return faz(() => { const M = malha(T.set, q.corte === undefined ? 'olho' : q.corte); const C = [[r[0], r[3]], [r[2], r[3]], [r[2], r[1]], [r[0], r[1]]]; const vs = T.v[1] - T.v[0], len0 = T.len * w / T.h;
        for (let k = 0; k < 4; k++) { const a = C[k], b = C[(k + 1) % 4], L = Math.hypot(b[0] - a[0], b[1] - a[1]), t = [(b[0] - a[0]) / L, (b[1] - a[1]) / L], n = [t[1], -t[0]]; const m = Math.max(1, Math.round(L / len0)), len = Math.abs(L / m / len0 - 1) < 0.13 ? L / m : len0; const ts = cortes(0, L, 0.8, [w, L - w]);
          M.grade(ts.length, 2, (i, j) => { const e = j ? w : 0; const s = lim(ts[i], e, L - e), x = a[0] + t[0] * s + n[0] * e, z = a[1] + t[1] * s + n[1] * e; return [[x, y, z], [0, dir, 0], (s - L / 2) / len, T.v[0] + vs * (j ? 0.996 : 0.004), dir > 0 ? sombChao(x, z) : 0.95]; }, null, cor); } }); };
    K.teto = function (q) { q = q || {}; const T = pinta(q); if (!T || T.trim) return false; const cor = linCor(q.cor); return faz(() => plano(malha(T.set, q.corte === undefined ? 'olho' : q.corte), T, q.r || inteira(), q.y === undefined ? S.H - 0.03 : q.y, -1, (x, z) => 1 - 0.3 * Math.exp(-Math.min(S.W / 2 - Math.abs(x), S.D / 2 - Math.abs(z)) / 0.3), q, cor)); };
    // (how many fit both ways: as square as the picture first, then as near its size)
    const quantos = (a, b) => { let best = null; for (let i = Math.max(1, Math.floor(a)); i <= Math.ceil(a) + 1; i++) for (let j = Math.max(1, Math.floor(b)); j <= Math.ceil(b) + 1; j++) { const x = a / i, y = b / j, c = Math.abs(Math.log(x / y)) * 2 + Math.abs(Math.log(x * y)) / 2; if (!best || c < best.c) best = { c, n: [i, j] }; } return best.n; };
    // (coffers: nu × nv of them over r — as many as the tile's own size asks —, their soffits fundo under the top (H − desce), stepping in and
    // up to the back; the tile is one coffer from beam's middle to beam's middle, laid flat on every level face: the picture stays whole; the
    // steps' sides a strip (trim) or the tile's own edge. quadro: the share of a coffer its half beam takes; modelo: one at the middle)
    K.caixoes = function (q) { q = q || {}; const T = acha('tile', q.tile || 'caixao'); if (!T) return false; const T2 = q.outra && K.tem('tile', q.outra) ? acha('tile', q.outra) : null; // (outra: a second picture, every other coffer)
      const r = q.r || inteira(), W = r[2] - r[0], D = r[3] - r[1]; const [nu, nv] = q.nu && q.nv ? [q.nu, q.nv] : quantos(W / T.m[0], D / T.m[1]), cw = W / nu, cd = D / nv; const topo = (q.y === undefined ? S.H - 0.03 : q.y) - (q.desce || 0), fu = q.fundo || 0.34, bq = q.quadro === undefined ? 0.13 : q.quadro, dg = q.degrau === undefined ? 0.05 : q.degrau, sb = c => 1 - (1 - c) * (q.sombra === undefined ? 1 : q.sombra); // (sombra: the share of the coffers' own dark that is laid on — a pale ceiling, lit from the floor, holds half of it)
     
      const R = q.trim ? acha('trim', q.trim) : null, cor = linCor(q.cor), corte = q.corte === undefined ? 'olho' : q.corte; ob.teto = Math.min(ob.teto === undefined ? 1e9 : ob.teto, topo - fu);
      const niv = [[0, bq, topo - fu], [bq, bq + dg, topo - fu * 0.5], [bq + dg, 0.5, topo]]; // (each level: its ring in shares of the coffer, its height)
      for (let j = 0; j < nv; j++) faz(() => { const n = [0, -1, 0];
        for (let i = 0; i < nu; i++) { const M = malha((T2 && (i + j) & 1 ? T2 : T).set, corte), MR = R ? malha(R.set, corte) : M; const uv = q.metro ? (a, b) => [(i + a) * cw / T.m[0], -(j + b) * cd / T.m[1]] : (a, b) => [a, 1 - b]; // (metro: the picture is of plain stone, not of a coffer — it goes on over them all in its own metres, L-2337)
          const x0 = r[0] + i * cw, z0 = r[1] + j * cd; const at = (a, b) => [x0 + a * cw, z0 + b * cd]; const borda = (x, z) => 1 - 0.28 * Math.exp(-Math.min(x - r[0], r[2] - x, z - r[1], r[3] - z) / 0.25);
          const anel = (a, b, y, ca, cb) => { const P = [[a, a], [1 - a, a], [1 - a, 1 - a], [a, 1 - a]], Q = [[b, b], [1 - b, b], [1 - b, 1 - b], [b, 1 - b]]; const id = (p, c) => { const [x, z] = at(p[0], p[1]); const t = uv(p[0], p[1]); return M.v([x, y, z], n, t[0], t[1], c * borda(x, z), cor); }; const A = P.map(p => id(p, ca)), B = Q.map(p => id(p, cb)); for (let k = 0; k < 4; k++) { const l = (k + 1) % 4; M.tri(A[k], A[l], B[l]); M.tri(A[k], B[l], B[k]); } };
          anel(niv[0][0], niv[0][1], niv[0][2], 1, 1); anel(niv[1][0], niv[1][1], niv[1][2], sb(0.72), sb(0.8));
          { const a = niv[2][0], y = niv[2][2]; M.grade(5, 5, (u, v) => { const p = a + (1 - 2 * a) * u / 4, s = a + (1 - 2 * a) * v / 4; const [x, z] = at(p, s); const e = Math.min(u, 4 - u, v, 4 - v); const t = uv(p, s); return [[x, y, z], n, t[0], t[1], sb([0.52, 0.8, 0.92][e])]; }, null, cor); }
          // (the steps' sides, turned to the coffer's middle)
          const lado2 = (a, y0, y1, c0, c1) => { const P = [[a, a], [1 - a, a], [1 - a, 1 - a], [a, 1 - a]]; for (let k = 0; k < 4; k++) { const p = P[k], s = P[(k + 1) % 4], A = at(p[0], p[1]), B = at(s[0], s[1]); const l = Math.hypot(B[0] - A[0], B[1] - A[1]), t = [(B[0] - A[0]) / l, (B[1] - A[1]) / l], nn = [-t[1], 0, t[0]];
            MR.grade(2, 2, (u, v) => { const X = u ? B : A, y = v ? y1 : y0; let uu, vv; if (R) { uu = (u ? 0.5 : -0.5) * l / (R.len * (y1 - y0) / R.h); vv = mix(R.v[0], R.v[1], v ? 0.99 : 0.01); } else { const e = v ? 0.035 : 0; const c = u ? s : p; uu = c[0] + (0.5 - c[0] > 0 ? e : -e); vv = 1 - (c[1] + (0.5 - c[1] > 0 ? e : -e)); } return [[X[0], y, X[1]], nn, uu, vv, v ? c1 : c0]; }, null, cor); } };
          lado2(niv[1][0], niv[0][2], niv[1][2], sb(0.95), sb(0.62)); lado2(niv[2][0], niv[1][2], niv[2][2], sb(0.85), sb(0.5)); } });
      if (q.modelo) for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) K.modelo(q.modelo, { p: [r[0] + (i + 0.5) * cw, topo, r[1] + (j + 0.5) * cd], corte, cor: q.corModelo }); return true; };
    // (beams: across the room along an axis, sec [wide, high], every passo metres — fitted, the pattern in the middle —, their top at y)
    K.vigas = function (q) { q = q || {}; const T = pinta(q); if (!T) return false; const x = (q.eixo || 'x') === 'x'; const r = q.r || inteira(), sec = q.sec || [0.24, 0.32], L = x ? r[3] - r[1] : r[2] - r[0], n = q.n || Math.max(1, Math.round(L / (q.passo || 1.6))), y1 = q.y === undefined ? S.H - 0.02 : q.y;
      for (let k = 0; k < n; k++) { const c = (x ? r[1] : r[0]) + L * (k + 0.5) / n; const b = x ? [r[0], y1 - sec[1], c - sec[0] / 2, r[2], y1, c + sec[0] / 2] : [c - sec[0] / 2, y1 - sec[1], r[1], c + sec[0] / 2, y1, r[3]]; K.bloco(b, { trim: q.trim, tile: q.tile, base: q.base, cor: q.cor, corte: q.corte === undefined ? 'olho' : q.corte, faces: x ? 'zZy' : 'xXy', teto: 1 }); } return true; };

    // ---- simple shapes
    // (a box [x0, y0, z0, x1, y1, z1]: its sides a strip as high as it, or a tile in metres, its top (topo) and its foot (base) another; faces:
    // which — x the one toward −x, X toward +x, y under, Y over —; ry turns it about its middle)
    K.bloco = function (b, q) { q = q || {}; const T = uma(q); if (!T) return false; const Tt = q.topo ? pinta(typeof q.topo === 'string' ? { tile: q.topo } : q.topo) : null, Tb = q.base ? pinta(typeof q.base === 'string' ? { tile: q.base } : q.base) : null; const cor = linCor(q.cor), corte = q.corte === undefined ? 'trama' : q.corte, faces = q.faces || 'xXzZY'; const c = Math.cos(q.ry || 0), s = Math.sin(q.ry || 0), mx = (b[0] + b[3]) / 2, mz = (b[2] + b[5]) / 2;
      const gira = p => (q.ry ? [mx + (p[0] - mx) * c + (p[2] - mz) * s, p[1], mz - (p[0] - mx) * s + (p[2] - mz) * c] : p), giran = n => (q.ry ? [n[0] * c + n[2] * s, n[1], -n[0] * s + n[2] * c] : n);
      return faz(() => { const h = b[4] - b[1]; const uvDe = (P, L, H) => (P.trim ? (a, y) => [(a - L / 2) / (P.trim.len * H / P.trim.h), mix(P.trim.v[0], P.trim.v[1], lim(y / H, 0.004, 0.996))] : P.mural ? (a, y) => [mix(P.mural.uv[0], P.mural.uv[2], a / L), mix(P.mural.uv[1], P.mural.uv[3], y / H)] : (a, y) => [(a - L / 2) / P.tile.m[0], y / P.tile.m[1]]);
        const face = (P, A, U, V, L, H, n, sh) => { const M = malha(P.set, corte); if (corte === 'trama') M.sombra = true; const uv = uvDe(P, L, H); const us = cortes(0, L, 1.0, [0.12, L - 0.12]), vs = cortes(0, H, 1.0, [0.08]); M.grade(us.length, vs.length, (i, j) => { const p = [A[0] + U[0] * us[i] + V[0] * vs[j], A[1] + U[1] * us[i] + V[1] * vs[j], A[2] + U[2] * us[i] + V[2] * vs[j]]; const t = uv(us[i], vs[j]); return [gira(p), giran(n), t[0], t[1], sh(p, vs[j])]; }, null, cor); };
        const W = b[3] - b[0], D = b[5] - b[2]; const pe = (p, y) => (q.teto ? 1 - 0.35 * Math.max(0, 1 - (h - y) / 0.2) : 1 - 0.35 * Math.exp(-y / 0.07));
        if (faces.includes('Z')) face(T, [b[0], b[1], b[5]], [1, 0, 0], [0, 1, 0], W, h, [0, 0, 1], pe); if (faces.includes('z')) face(T, [b[3], b[1], b[2]], [-1, 0, 0], [0, 1, 0], W, h, [0, 0, -1], pe);
        if (faces.includes('X')) face(T, [b[3], b[1], b[5]], [0, 0, -1], [0, 1, 0], D, h, [1, 0, 0], pe); if (faces.includes('x')) face(T, [b[0], b[1], b[2]], [0, 0, 1], [0, 1, 0], D, h, [-1, 0, 0], pe);
        const chao = p => 1 - 0.0 * p[0]; if (faces.includes('Y')) face(Tt || T, [b[0], b[4], b[5]], [1, 0, 0], [0, 0, -1], W, D, [0, 1, 0], chao); if (faces.includes('y')) { const lon = D > W; if (lon) face(Tb || T, [b[0], b[1], b[2]], [0, 0, 1], [1, 0, 0], D, W, [0, -1, 0], () => 0.8); else face(Tb || T, [b[0], b[1], b[2]], [1, 0, 0], [0, 0, 1], W, D, [0, -1, 0], () => 0.8); } }); };
    // (a round turned about its axis: perfil [[radius, up], ...] from the foot up, standing at p; n sides; the strip or the tile round it a whole
    // number of times; espelho: a tile far wider than the round goes half its way out and back, at its true size — a slender shaft of plain stone)
    K.torno = function (perfil, q) { q = q || {}; const T = uma(q); if (!T) return false; const p = q.p || [0, 0, 0], n = q.n || 28, cor = linCor(q.cor), corte = q.corte === undefined ? 'trama' : q.corte; const E = secao(perfil, 1, 0); const R = E.s1, circ = Math.PI * 2 * R;
      return faz(() => { const M = malha(T.set, corte, false, q.sombra === false); if (corte === 'trama' && q.sombra !== false) M.sombra = true; const comp = perfil.reduce((a, r, i) => a + (i ? Math.hypot(r[0] - perfil[i - 1][0], r[1] - perfil[i - 1][1]) : 0), 0); const len = T.trim ? T.trim.len * comp / T.trim.h : T.tile ? T.tile.m[0] : circ; const voltas = Math.max(1, Math.round(circ / len)); const V = t => (T.trim ? mix(T.trim.v[0], T.trim.v[1], lim(t, 0.004, 0.996)) : T.tile ? t * comp / T.tile.m[1] : mix(T.mural.uv[1], T.mural.uv[3], t)), U = a => (T.mural ? mix(T.mural.uv[0], T.mural.uv[2], a) : q.espelho ? (0.5 - Math.abs(a - 0.5)) * circ / len : a * voltas);
        for (const g of E.seg) M.grade(n + 1, 2, (i, j) => { const e = E.q[g.i + j], nn = j ? g.nb : g.na, a = i / n * Math.PI * 2, c = Math.sin(a), s = Math.cos(a); return [[p[0] + c * e[0], p[1] + e[1], p[2] + s * e[0]], [c * nn[0], nn[1], s * nn[0]], U(i / n), V(E.v[g.i + j]), (g.n[1] < -0.5 ? 0.6 : 1) * (1 - 0.35 * Math.exp(-Math.max(0, e[1] + p[1]) / 0.07))]; }, null, cor); }); };
    // (a section swept along a path of points [x, y, z]: perfil [[to the right, up], ...]; fechado: the path closes; the corners mitred)
    K.varre = function (perfil, caminho, q) { q = q || {}; const T = uma(q); if (!T) return false; const cor = linCor(q.cor), corte = q.corte === undefined ? 'trama' : q.corte; const ciclo = !!q.fechado, C = [], passo = passoReto(); caminho.forEach((a, i) => { C.push(a); const b = caminho[i + 1] || (ciclo ? caminho[0] : null), k = b ? Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) / passo - 1e-6) : 0; for (let j = 1; j < k; j++) C.push([0, 1, 2].map(e => mix(a[e], b[e], j / k))); }); const n = C.length;
      return faz(() => { const M = malha(T.set, corte, false, q.sombra === false); if (corte === 'trama' && q.sombra !== false) M.sombra = true; const E = secao(perfil, 1, 0); let comp = 0; for (let i = 1; i < perfil.length; i++) comp += Math.hypot(perfil[i][0] - perfil[i - 1][0], perfil[i][1] - perfil[i - 1][1]); const un = v => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; }, sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], cruz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
        const m = ciclo ? n + 1 : n; const fr = []; let d = 0; for (let i = 0; i < m; i++) { const k = i % n, a = ciclo || k > 0 ? C[(k + n - 1) % n] : null, b = ciclo || k < n - 1 ? C[(k + 1) % n] : null; const t0 = a ? un(sub(C[k], a)) : un(sub(b, C[k])), t1 = b ? un(sub(b, C[k])) : t0; const t = un([t0[0] + t1[0], t0[1] + t1[1], t0[2] + t1[2]]); const cs = Math.max(0.3, t[0] * t0[0] + t[1] * t0[1] + t[2] * t0[2]); const up = Math.abs(t[1]) > 0.95 ? [0, 0, 1] : [0, 1, 0]; const r = un(cruz(t, up)), u2 = cruz(r, t); if (i) d += Math.hypot(...sub(C[k], C[(i - 1) % n])); fr.push({ p: C[k], r, u: u2, e: 1 / cs, d }); }
        const len = T.trim ? T.trim.len * comp / T.trim.h : T.tile ? T.tile.m[0] : d; const V = t => (T.trim ? mix(T.trim.v[0], T.trim.v[1], lim(t, 0.004, 0.996)) : t * comp / (T.tile ? T.tile.m[1] : comp)); const N1 = ciclo ? Math.max(1, Math.round(d / len)) / d : 1 / len;
        for (const g of E.seg) for (let i = 0; i + 1 < m; i++) M.grade(2, 2, (a, j) => { const f = fr[i + a], e = E.q[g.i + j], nn = j ? g.nb : g.na; return [[0, 1, 2].map(k => f.p[k] + f.r[k] * e[0] * f.e + f.u[k] * e[1]), [0, 1, 2].map(k => f.r[k] * nn[0] + f.u[k] * nn[1]), f.d * N1, V(E.v[g.i + j]), 1]; }, null, cor); }); };
    // (a cloth hung by its top edge at y, w × h, its face to ry; it stirs a little, more at its foot)
    K.pano = function (q) { q = q || {}; const T = uma(q); if (!T) return false; const cor = linCor(q.cor), w = q.w || (T.mural ? T.mural.m[0] : 1), h = q.h || (T.mural ? T.mural.m[1] : 2), c = Math.cos(q.ry || 0), s = Math.sin(q.ry || 0), am = q.ondas === undefined ? 0.03 : q.ondas, dob = q.dobras === undefined ? 0.025 : q.dobras; const fz = S.dado(ob.panos.length + 40) * 6.28;
      ob.panos.push(1); return faz(() => { const M = malha(T.set, 'trama', true); M.pano = true; M.w = M.w || []; const nu = Math.max(6, Math.ceil(w / 0.14)), nv = Math.max(5, Math.ceil(h / 0.25)); const uv = T.mural ? T.mural.uv : T.trim ? [0, T.trim.v[0], w / T.trim.len, T.trim.v[1]] : [0, 0, w / T.tile.m[0], h / T.tile.m[1]];
        M.grade(nu + 1, nv + 1, (i, j) => { const a = i / nu, b = j / nv, lx = (a - 0.5) * w, f = Math.sin(lx / 0.24 + fz) * dob * (0.4 + 0.6 * (1 - b)), fx = Math.cos(lx / 0.24 + fz) * dob / 0.24 * (0.4 + 0.6 * (1 - b)); M.w.push(am * (1 - b) * (1 - b), lx * 1.7 + fz, s, c); const n = [-fx, 0, 1], l = Math.hypot(fx, 1); return [[(q.x || 0) + lx * c + f * s, (q.y || 0) - h * (1 - b), (q.z || 0) - lx * s + f * c], [(n[0] * c + n[2] * s) / l, 0, (-n[0] * s + n[2] * c) / l], mix(uv[0], uv[2], a), mix(uv[1], uv[3], b), 0.9 + 0.1 * f / dob]; }, null, cor); }); };
    // (the leaf of a door of the room, in the place of the planks' — D-1283 —: nome, a slab carved on both faces, in any frame: it is fitted to
    // the opening by its box. A wide opening has two of them, one on each jamb. The world turns them: Sa.entra hangs them, Sa.step. Every door
    // of a dressed building has the people's own with nothing asked (Sa.folhaDe, D-1289): a recipe calls K.porta for another at one of its
    // doors, K.portas({ folha, grande }) for others at all the room's, K.portas(false) for the planks to stay. In the place of a name, a hand that paints
    // one with the kit — f(K, w, h): its foot at y 0, x 0 to w, its thickness round z 0, the face on +z the one this room sees, the other its neighbour's: D-1095j)
    K.porta = function (v, nome, q) { if (!v || v.porta === undefined || v.porta === null || v.tipo !== 'porta' || v.grade || !(typeof nome === 'function' || acha('modelo', nome))) return false; const w = v.u1 - v.u0, F = Object.values(S.lados).find(f => f.vaos.includes(v)), c = Math.cos(S.yaw || 0), t = Math.sin(S.yaw || 0); ob.portas.set(v.porta, { nome, n: F ? [F.n[0] * c + F.n[1] * t, F.n[1] * c - F.n[0] * t] : null, duas: q && q.duas !== undefined ? !!q.duas : w > Sa.LARGA, w, h: v.y1 - v.y0 }); return true; };
    K.portas = function (q) { q = q === undefined ? {} : q; let n = 0; for (const F of Object.values(S.lados)) for (const v of F.vaos) { if (v.porta === undefined || v.porta === null || v.tipo !== 'porta' || ob.portas.has(v.porta)) continue; if (q === false) { ob.portas.set(v.porta, { tabua: true }); n++; continue; } const w = v.u1 - v.u0, f = Sa.folhaDe(povo, w), nm = (w > Sa.LARGA ? q.grande : q.folha) || (f && f.nome); if (nm && K.porta(v, nm)) n++; } return n > 0; };
    // (the same leaves shut in an opening of the outside — p: the middle of its sill, on the wall's face; ry: where it looks; w, h: the opening —,
    // as the inside hangs them when it opens: one goes and the other comes, and nobody sees it)
    K.fecha = function (p, ry, w, h, q) { q = q || {}; const f = Sa.folhaDe(povo, w); if (!f) return false; const D = acha('modelo', f.nome), B = D.box, n = f.duas ? 2 : 1, lw = (w - Sa.FOLGA * 2) / n, c = Math.cos(ry || 0), s = Math.sin(ry || 0), sx = lw / (B[3] - B[0]), sy = (h - Sa.FOLGA * 2) / (B[4] - B[1]), z = -B[2] + (q.sai === undefined ? 0.015 : q.sai);
      for (let k = 0; k < n; k++) { const x = (k - (n - 1) / 2) * lw - (B[0] + B[3]) / 2 * sx; K.modelo(f.nome, { p: [p[0] + x * c + z * s, p[1] + Sa.FOLGA - B[1] * sy, p[2] - x * s + z * c], ry: ry || 0, k: [sx, sy, 1], corte: q.corte || 'trama', lod: q.lod }); } return true; };
    // (the sun that comes in: through the windows of the sides told — all of them that have any)
    K.fachos = function (q) { q = q || {}; ob.fachos = { lados: q.lados || Object.keys(S.lados), k: q.k === undefined ? 1 : q.k }; return true; };

    // (the kit's other hands — js/sala-mais.js: the vaults, the arches, the slopes of an open roof, a piece at any tilt —: f(K, S, ob, tools))
    for (const f of Sa.MAIS) f(K, S, ob, { faz, malha, pinta, acha, secao, cortes, lim, mix, linCor, pt, nor, lado, SOM });

    // ------------------------------ the work ------------------------------
    // (after the recipe: its work in order, then each mesh made, then each model's instances; the pictures handed to the card one a slice)
    let passos = []; // (a big mesh is made in a few steps — its corners, its colours, its triangles, each of its pictures — so that no slice is long: D-1237)
    const tom = o.tom === undefined ? 1 : o.tom;
    let fase = 0, it = null, minst = null, mport = null; const THREE = TR(); const G0 = () => { if (!ob.grp) { const g = ob.grp = new THREE.Group(); g.name = 'sala'; g.matrixAutoUpdate = false; g.matrix.makeRotationY(S.yaw || 0); g.matrix.setPosition(S.o[0], S.o[1], S.o[2]); g.matrixWorldNeedsUpdate = true; } return ob.grp; }; ob.grupo = G0;
    const branca = g => { if (!g.attributes.color) { const n = g.attributes.position.count, c = new Uint8Array(n * 3).fill(255); g.setAttribute('color', new THREE.BufferAttribute(c, 3, true)); } return g; }; // (the contact shade is in the vertex's colour, and every noble mesh of a room reads it: a model has none — white)
    const pic = m => { const R = G.Realm && G.Realm.renderer && G.Realm.renderer(); if (R && R.initTexture) for (const k of ['map', 'normalMap', 'aoMap']) if (m[k]) passos.push(() => R.initTexture(m[k])); };
    const pe = m => { m.receiveShadow = true; if (o.sombra) o.sombra(m, m.castShadow); m.matrixAutoUpdate = false; G0().add(m); ob.custo.chamadas++; };
    function malhaPronta(M) { if (!M.I.length) return; const g = new THREE.BufferGeometry(), n = M.P.length / 3; const at = (k, a, w) => passos.push(() => g.setAttribute(k, new THREE.BufferAttribute(new Float32Array(a), w))); ob.geos.push(g); at('position', M.P, 3); at('normal', M.N, 3); at('uv', M.U, 2);
      passos.push(() => { let forte = false; for (let i = 0; i < M.C.length && !forte; i++) forte = M.C[i] * tom > 1.02; const c = forte ? new Float32Array(n * 3) : new Uint8Array(n * 3); for (let i = 0; i < c.length; i++) c[i] = forte ? M.C[i] * tom : Math.round(lim(M.C[i] * tom, 0, 1) * 255); g.setAttribute('color', new THREE.BufferAttribute(c, 3, !forte)); } // (a coat paler than its picture — a cor over 1 — is kept whole: in bytes it was cut at white)
        , () => { g.setIndex(new THREE.BufferAttribute(n > 65535 ? new Uint32Array(M.I) : new Uint16Array(M.I), 1)); g.computeBoundingSphere(); }, () => malhaPoe(M, g)); }
    function malhaPoe(M, g) { ob.custo.tri += M.I.length / 3;
      const mt = matOf(povo, M.set, { corte: M.corte, precioso: S.precioso, dupla: M.dupla, vcor: true }); if (!mt) { ob.falta.add('figuras:' + M.set); return; } pic(mt); const m = new THREE.Mesh(g, mt); m.name = 'sala:' + M.set + '/' + M.corte; m.castShadow = M.sombra || !!M.pano; pe(m);
      if (M.pano) { g.attributes.position.setUsage(THREE.DynamicDrawUsage); ob.panos.push({ g, base: new Float32Array(M.P), w: M.w }); } if (o.prova) (ob.dados = ob.dados || []).push(M); }
    function instPronta(I) { const g = N.geo(povo, I.nome, I.lod === undefined ? ob.lod : I.lod), D = N.modelo(povo, I.nome); if (!g) return; branca(g); const mt = matOf(povo, D.set, { corte: I.corte, precioso: S.precioso, dupla: !!D.duplo, vcor: true }); if (!mt) { ob.falta.add('figuras:' + D.set); return; } pic(mt);
      const m = new THREE.InstancedMesh(g, mt, I.list.length); const MT = new THREE.Matrix4(), CL = new THREE.Color(); I.list.forEach((q, k) => { MT.fromArray(q.m); m.setMatrixAt(k, MT); if (I.cor || tom !== 1) m.setColorAt(k, CL.setRGB(q.cor[0] * tom, q.cor[1] * tom, q.cor[2] * tom)); }); m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; m.computeBoundingSphere(); m.name = 'sala:' + I.nome; m.castShadow = I.sombra !== false; pe(m); I.m = m; ob.custo.tri += g.index.count / 3 * I.list.length; }
    // (a door's leaves, each on its own pivot — the hinge —, not hung yet: Sa.entra. A model told as one face — its box all on +z, as the
    // outside's leaves, laid on their wall — is a leaf's front: its back is its mirror, and between the two the leaf's own edge, as deep as the
    // face's rim, in the colour the picture has there)
    const costas = B => B[2] > -1e-3;
    function beirada(g, B) { const p = g.attributes.position, u = g.attributes.uv; let e = 0, k = 0; for (let i = 0; i < p.count; i++) if (p.getX(i) < B[0] + 2e-3 && p.getZ(i) > e) { e = p.getZ(i); k = i; } const q = new THREE.BoxGeometry(B[3] - B[0], B[4] - B[1], 2 * e, 1, 1, 1); q.translate((B[0] + B[3]) / 2, (B[1] + B[4]) / 2, 0); q.setIndex(new THREE.BufferAttribute(q.index.array.slice(0, 24), 1));
      const U = q.attributes.uv; for (let i = 0; i < U.count; i++) U.setXY(i, u.getX(k), u.getY(k)); q.clearGroups(); ob.geos.push(q); return branca(q); } // (a box's first four sides: +x, −x, +y, −y — the faces are the model's)
    // (a painted leaf: a small work of the kit's own, with no walls and no furniture)
    function pintada(P) { const lw = (P.w - Sa.FOLGA * 2) / (P.duas ? 2 : 1), lh = P.h - Sa.FOLGA * 2; P.box = [0, 0, -0.04, lw, lh, 0.04]; const L = []; for (let k = 0; k < (P.duas ? 2 : 1); k++) { const f = Sa.obra(povo, Object.assign({}, S, { lados: {}, itens: [], colunas: [], estrados: [], lanternas: null, yaw: 0, o: [0, 0, 0] }), o); P.nome(f.K, lw, lh, k); while (!f.anda(1e9)); const gz = new THREE.Group();
        for (const m of f.grp.children.slice()) { m.matrixAutoUpdate = true; m.castShadow = true; m.userData.vira = 1; gz.add(m); } ob.geos.push(...f.geos); for (const x of f.falta) ob.falta.add(x); ob.custo.chamadas += f.custo.chamadas; ob.custo.tri += f.custo.tri; L.push(gz); } P.folhas = L; }
    function portaPronta(P) { if (P.tabua) return; if (typeof P.nome === 'function') return pintada(P); const g = N.geo(povo, P.nome, ob.lod), D = N.modelo(povo, P.nome); if (!g) return; branca(g); const mt = matOf(povo, D.set, { corte: 'olho', precioso: S.precioso, dupla: !!D.duplo, vcor: true }); if (!mt) { ob.falta.add('figuras:' + D.set); return; } pic(mt); P.box = D.box; P.folhas = []; const face = costas(D.box), aro = face ? beirada(g, D.box) : null;
      const poe = (gz, geo, vira) => { const m = new THREE.Mesh(geo, mt); m.name = 'sala:' + P.nome + (geo === aro ? '/aro' : ''); m.castShadow = m.receiveShadow = true; m.userData.vira = vira; if (o.sombra) o.sombra(m, true); gz.add(m); ob.custo.chamadas++; ob.custo.tri += geo.index.count / 3; };
      for (let k = 0; k < (P.duas ? 2 : 1); k++) { const gz = new THREE.Group(); poe(gz, g, 1); if (face) { poe(gz, g, -1); poe(gz, aro, 1); } P.folhas.push(gz); } }
    ob.anda = function (ms) { if (ob.pronto) return true; const t0 = performance.now(); let q; do {
        if (fase === 0) { if (ob.fila.length) ob.fila.shift()(); else if (!forrado) { forrado = true; forra(); faz(sola); } else { fase = 1; ob.panos = []; it = [...ob.malhas.values()]; minst = [...ob.inst.values()]; mport = [...ob.portas.values()]; } }
        else if (passos.length) passos.shift()(); else if (it.length) malhaPronta(it.shift()); else if (minst.length) instPronta(minst.shift()); else if (mport.length) portaPronta(mport.shift()); else { G0(); ob.pronto = true; }
        q = performance.now() - t0; } while (!ob.pronto && q < ms); ob.ms += q; ob.fatia = Math.max(ob.fatia, q); return ob.pronto; };
    ob.nivel = function (k) { k = k | 0; if (k === ob.lod) return; ob.lod = k; for (const I of ob.inst.values()) if (I.m && I.lod === undefined) { const g = N.geo(povo, I.nome, k); if (g) { ob.custo.tri += (g.index.count - I.m.geometry.index.count) / 3 * I.list.length; I.m.geometry = branca(g); } } for (const P of ob.portas.values()) if (P.folhas && typeof P.nome === 'string') { const g = N.geo(povo, P.nome, k); if (g) for (const gz of P.folhas) for (const m of gz.children) if (!/aro$/.test(m.name)) { ob.custo.tri += (g.index.count - m.geometry.index.count) / 3; m.geometry = branca(g); } } };
    ob.quadro = function (rdt, perto) { if (perto && ob.panos.length) { const t = performance.now() / 1000; for (const p of ob.panos) { const A = p.g.attributes.position, a = A.array, w = p.w; for (let i = 0, j = 0, k = 0; i < a.length; i += 3, j += 4, k++) { const d = w[j] * (Math.sin(t * 0.9 + w[j + 1]) + 0.5 * Math.sin(t * 1.7 + w[j + 1] * 0.6)); a[i] = p.base[i] + w[j + 2] * d; a[i + 2] = p.base[i + 2] + w[j + 3] * d; } A.needsUpdate = true; } } if (ob.ar) ob.ar.quadro(rdt, perto); for (const v of ob.vivos) v.quadro(rdt, perto); };
    ob.larga = function () { if (ob.grp && ob.grp.parent) ob.grp.parent.remove(ob.grp); for (const g of ob.geos) g.dispose(); for (const I of ob.inst.values()) if (I.m) I.m.dispose(); if (ob.ar) ob.ar.larga(); for (const v of ob.vivos) v.larga(); ob.vivos = []; ob.geos = []; ob.fila = []; ob.grp = null; };
    return ob;
  };

  // ------------------------------ the sun one sees: the shafts and their dust ------------------------------
  // (a window the sun comes in at lights a slanting prism of the hall's air: on the qualities with a light in the air — Post3D's, that walks
  // the sun's own picture of the shadows — the hall only tells it how much dust it holds (Sa.ar); on the one without, each prism is drawn, its
  // light the length of it the eye looks through, where that same picture lets the sun (`chega`). The motes drift in the prisms on both, lit there
  // and nowhere else. Only with the sun over the horizon, on the window's
  // side, no roof of a neighbour before it: as strong as the sun is, nothing by night or under the rain.
  // The opening of a lantern in the roof (S.lanternas, D-1245) lies flat: its prism goes down from what the sun reaches of it under the cap,
  // twice as thick: the air over a hearth)
  const NV = 16, NG = 220; let ARM = null;
  // (what the sun reaches of a lantern's opening, at its lower rim, in rectangles: the points that see it — d, toward it — up the shaft
  // between its walls and out under the cap at one of its open sides; none when it is too low for the shaft. Pure)
  Sa.solNaLanterna = function (l, d) {
    if (!(d[1] > 0.02)) return []; const at = y => [d[0] * (y - l.y) / d[1], d[2] * (y - l.y) / d[1]]; const a = at(l.y1), c = at(l.yc), m = l.aba || 0;
    const r = [Math.max(l.x0, l.x0 - a[0]), Math.max(l.z0, l.z0 - a[1]), Math.min(l.x1, l.x1 - a[0]), Math.min(l.z1, l.z1 - a[1])]; if (r[2] - r[0] < 0.05 || r[3] - r[1] < 0.05) return [];
    const h = [l.x0 - m - c[0], l.z0 - m - c[1], l.x1 + m - c[0], l.z1 + m - c[1]]; return Sa.fora(r, [h]).filter(q => q[2] - q[0] > 0.04 && q[3] - q[1] > 0.04);
  };
  // (a rectangle [x0, z0, x1, z1] less the ones in hs: the pieces left)
  Sa.fora = function (r, hs) { let L = [r.slice()]; for (const h of hs) { const N = []; for (const q of L) { if (h[0] >= q[2] || h[2] <= q[0] || h[1] >= q[3] || h[3] <= q[1]) { N.push(q); continue; } const z0 = Math.max(q[1], h[1]), z1 = Math.min(q[3], h[3]);
    if (h[1] > q[1]) N.push([q[0], q[1], q[2], h[1]]); if (h[3] < q[3]) N.push([q[0], h[3], q[2], q[3]]); if (h[0] > q[0]) N.push([q[0], z0, h[0], z1]); if (h[2] < q[2]) N.push([h[2], z0, q[2], z1]); } L = N; } return L; };
  function solDe(S) { const R = G.Realm, sk = R && R.skyU, sun = R && R.sun; if (!sk || !sun) return null; const d = sk.sunDir.value; if (d.y < 0.03) return null; const w = G.S.weather || {}; const k = G.smooth(0.03, 0.14, d.y) * (1 - 0.92 * G.clamp(w.rain || 0, 0, 1)) * sun.intensity; if (k < 0.02) return null; const c = Math.cos(S.yaw), s = Math.sin(S.yaw);
    return { d: [d.x * c - d.z * s, d.y, d.x * s + d.z * c], w: [d.x, d.y, d.z], cor: [sun.color.r * k, sun.color.g * k, sun.color.b * k] }; }
  // (what stands over a place of the building itself, in the plan's own metres — above the room's floor —: nothing in a court or past its
  // walls, else its eave: the window over the roof of the low rooms sees the sky, the one onto a neighbouring room does not)
  function tetoEm(S, x, z) { const c = S.p.shell, r = c && c.r; if (!r || x < r[0] || x > r[2] || z < r[1] || z > r[3]) return 0; if (c.court && x > c.court[0] && x < c.court[2] && z > c.court[1] && z < c.court[3]) return 0; let h = 0, piso = 1e9; for (const l of S.p.levels) if (l.lv === S.lv) piso = l.y;
    for (const m of S.p.rooms) { const q = m.r; if (x < q[0] - 0.3 || x > q[2] + 0.3 || z < q[1] - 0.3 || z > q[3] + 0.3) continue; if (m.open) return 0; const l = S.p.levels.find(k => k.lv === m.lv); if (l) h = Math.max(h, l.y + l.h - piso); } return h || (c.eave || 0) - piso; }
  // (is there a roof between a window and the sun — this building's own, another's —, forty metres out)
  function tapado(S, p, d) { const T = G.Space.TILE, occ = G.S.occ; const h = Math.hypot(d[0], d[2]); if (h < 0.02 || !occ) return false; const c = Math.cos(S.yaw), s = Math.sin(S.yaw), X = S.o[0] + p[0] * c + p[2] * s, Z = S.o[2] - p[0] * s + p[2] * c, Y = S.o[1] + p[1]; const n = Math.round(Math.sqrt(occ.length)); let was = 0;
    for (let t = 0.9; t < 42; t += 0.7) { const wx = X + d[0] / h * t, wz = Z + d[2] / h * t; const x = Math.floor(wx / T), z = Math.floor(wz / T); if (x < 0 || z < 0 || x >= n || z >= n) return false; const id = occ[z * n + x]; if (!id || id === was) continue;
      if (id === S.id) { if (tetoEm(S, wx - S.b.x * T, wz - S.b.y * T) > p[1] + d[1] / h * t) return true; continue; }
      was = id; const b = G.S.buildings.get(id); const q = b && b.built && G.Build3D && G.Build3D.shellOf && G.Build3D.shellOf(b); if (!q) continue; let top = 0; for (const l of q.levels) top = Math.max(top, l.y + (l.h || 0)); if (G.Space.plinth(b).y0 + top > Y + d[1] / h * t) return true; } return false; }
  // (does the sun reach a place of the room: its own picture of the shadows says it, as it says it of the floor and of the light in the air of the finer
  // qualities — the carved front before the windows, a column, a roof the plan knows nothing of: a beam stood where the floor under it had no sun, L-2319i —;
  // no such picture, the whole prism. o: so many of that picture's points aside — a hand's breadth each at the Média —, that the edge of a shade is a grain, not a stair)
  const CHEGA = `uniform sampler2D uSom; uniform mat4 uSomM; uniform float uSomT;
#include <packing>
float chega(vec3 p, vec2 o) { if (uSomT < 0.5) return 1.0; vec4 s = uSomM * vec4(p, 1.0); s.xy += o / vec2(textureSize(uSom, 0)); if (s.x < 0.0 || s.y < 0.0 || s.x > 1.0 || s.y > 1.0 || s.z > 1.0) return 1.0; return step(s.z - 0.002, unpackRGBAToDepth(texture2D(uSom, s.xy))); }
`;
  function arMat(THREE) {
    if (ARM) return ARM; const Q = { uSom: { value: null }, uSomM: { value: new THREE.Matrix4() }, uSomT: { value: 0 } }; const U = Object.assign({ uD: { value: new THREE.Vector3(0, -1, 0) }, uSol: { value: new THREE.Vector3(0, 1, 0) }, uCol: { value: new THREE.Color(0) }, uE: { value: new THREE.Vector3() }, uB: { value: new THREE.Vector3(7, 9, 5) } }, Q);
    const facho = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, side: THREE.DoubleSide, uniforms: U,
      vertexShader: `attribute vec3 aO; attribute vec3 aU; attribute vec4 aS; uniform vec3 uD; varying vec3 vP; varying vec3 vO; varying vec3 vU; varying vec4 vS;
void main() { vec3 c = aO + aU * (position.x * aS.x) + (aS.w > 0.5 ? vec3(0.0, 0.0, 1.0) : vec3(0.0, 1.0, 0.0)) * (position.y * aS.y); float L = (c.y - 0.03) / max(0.02, -uD.y); vP = c + uD * (position.z * min(L, 24.0)); vO = aO; vU = aU; vS = aS; gl_Position = projectionMatrix * modelViewMatrix * vec4(vP, 1.0); }`,
      fragmentShader: `${CHEGA}uniform vec3 uD; uniform vec3 uSol; uniform vec3 uCol; uniform vec3 uE; uniform vec3 uB; varying vec3 vP; varying vec3 vO; varying vec3 vU; varying vec4 vS;
void corta(float a, float b, float lo, float hi, inout float t0, inout float t1) { if (abs(b) < 1e-5) { if (a < lo || a > hi) t1 = -1.0; return; } float x = (lo - a) / b, y = (hi - a) / b; t0 = max(t0, min(x, y)); t1 = min(t1, max(x, y)); }
void main() {
  bool deitada = vS.w > 0.5; vec3 n = deitada ? vec3(0.0, -1.0, 0.0) : vec3(-vU.z, 0.0, vU.x); float dn = max(1e-3, dot(uD, n)); vec3 r = normalize(vP - uE), q = uE - vO;
  float s0 = dot(q, n) / dn, s1 = dot(r, n) / dn; vec3 a0 = q - uD * s0, a1 = r - uD * s1; float ax = dot(a0, vU), bx = dot(a1, vU), ay = deitada ? a0.z : a0.y, by = deitada ? a1.z : a1.y;
  bool dentro = s0 > 0.0 && ax > 0.0 && ax < vS.x && ay > 0.0 && ay < vS.y; if (gl_FrontFacing == dentro) discard;
  float t0 = 0.0, t1 = 60.0; corta(ax, bx, 0.0, vS.x, t0, t1); corta(ay, by, 0.0, vS.y, t0, t1); corta(s0, s1, 0.0, 40.0, t0, t1); corta(uE.x, r.x, -uB.x, uB.x, t0, t1); corta(uE.y, r.y, 0.0, uB.y, t0, t1); corta(uE.z, r.z, -uB.z, uB.z, t0, t1);
  float l = t1 - t0; if (l <= 0.0) discard; float m = 0.0, w = 0.0;
  // (the prism's own form at eight fixed points of the ray; the sun's share of it, w, at sixteen, each point of the picture with its own start)
  float j = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
  for (int i = 0; i < 8; i++) { float t = t0 + l * (float(i) + 0.5) / 8.0; float x = ax + bx * t, y = ay + by * t, s = s0 + s1 * t; float p = 0.03 + s * 0.016, k = smoothstep(0.0, p, min(x, vS.x - x)) * smoothstep(0.0, p, min(y, vS.y - y)) * exp(-s * 0.05);
    vec2 o = vec2(fract(j * 7.0 + float(i) * 0.618), fract(j * 13.0 + float(i) * 0.382)) * 2.0 - 1.0; m += k; w += k * (chega(uE + r * (t + l * (j - 1.0) / 16.0), o) + chega(uE + r * (t + l * j / 16.0), -o)) * 0.5; }
  w /= max(m, 1e-4); m *= w * smoothstep(0.3, 0.65, w); // (a thread of sun is no light in the air: one point meets it and its neighbours do not, a scatter of dots)
  float c = dot(r, uSol), g = 0.5; float ph = (1.0 - g * g) / pow(1.0 + g * g - 2.0 * g * c, 1.5);
  gl_FragColor = vec4(uCol * (m * 0.125 * min(l, 3.5) * ph * vS.z), 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}` });
    const po = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, uniforms: Object.assign({ uCol: { value: new THREE.Color(0) }, uScale: { value: 500 } }, Q),
      vertexShader: `${CHEGA}attribute float aK; uniform float uScale; varying float vK; void main() { vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv; float px = uScale * 0.011 / max(0.3, -mv.z); vK = aK * min(1.0, px * px / 2.2) * (1.0 - smoothstep(7.0, 13.0, -mv.z)) * smoothstep(0.35, 0.8, -mv.z) * chega(position, vec2(0.0)); gl_PointSize = clamp(px, 1.5, 7.0); }`,
      fragmentShader: `uniform vec3 uCol; varying float vK; void main() { float d = length(gl_PointCoord - 0.5) * 2.0; gl_FragColor = vec4(uCol * vK * smoothstep(1.0, 0.1, d), 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}` });
    return (ARM = { facho, po, U });
  }
  function fazAr(ob, q) {
    const S = ob.S, THREE = TR(); const J = []; for (const k of q.lados) { const F = S.lados[k]; if (!F || F.aberto) continue; for (const v of F.vaos) if (v.tipo !== 'porta' && J.length < NV) { const m = (v.u0 + v.u1) / 2; J.push({ F, v, p: [F.o[0] + F.u[0] * m, v.y0 + (v.y1 - v.y0) * 0.7, F.o[1] + F.u[1] * m] }); } } const LT = q.lanterna === false ? [] : S.lanternas || []; if (!J.length && !LT.length) return null;
    const M = arMat(THREE), g = new THREE.InstancedBufferGeometry(); const cx = new THREE.BoxGeometry(1, 1, 1); cx.translate(0.5, 0.5, 0.5); g.setAttribute('position', cx.attributes.position); g.setIndex(cx.index); const O = new Float32Array(NV * 3), Uu = new Float32Array(NV * 3), Sz = new Float32Array(NV * 4);
    g.setAttribute('aO', new THREE.InstancedBufferAttribute(O, 3)); g.setAttribute('aU', new THREE.InstancedBufferAttribute(Uu, 3)); g.setAttribute('aS', new THREE.InstancedBufferAttribute(Sz, 4)); g.instanceCount = 0;
    const facho = new THREE.Mesh(g, M.facho); facho.frustumCulled = false; facho.renderOrder = 3; facho.matrixAutoUpdate = false; facho.name = 'sala:facho'; facho.visible = false;
    const gp = new THREE.BufferGeometry(), PP = new Float32Array(NG * 3), PK = new Float32Array(NG); gp.setAttribute('position', new THREE.BufferAttribute(PP, 3).setUsage(THREE.DynamicDrawUsage)); gp.setAttribute('aK', new THREE.BufferAttribute(PK, 1).setUsage(THREE.DynamicDrawUsage)); gp.setDrawRange(0, 0);
    const po = new THREE.Points(gp, M.po); po.frustumCulled = false; po.renderOrder = 4; po.matrixAutoUpdate = false; po.name = 'sala:poeira'; po.visible = false; ob.grp.add(facho); ob.grp.add(po);
    // (as they are drawn, the picture of the shadows and its matrix are this very frame's)
    facho.onBeforeRender = po.onBeforeRender = () => { const s = G.Realm.sun, m = s && s.castShadow && s.shadow.map, U = M.U; U.uSomT.value = m ? 1 : 0; U.uSom.value = m ? m.texture : null; if (m) U.uSomM.value.multiplyMatrices(s.shadow.matrix, ob.grp.matrixWorld); };
    const A = { on: 0, k: q.k, S }; let t0 = -9, vis = []; const h = (i, k) => (G.hash(S.id, i * 7 + k, 919) % 4096) / 4096;
    A.quadro = function (rdt, perto) {
      const R = G.Realm, Q = R.Q(); const now = R.U.time.value; const sol = perto ? solDe(S) : null; A.on = 0; if (!sol) { facho.visible = po.visible = false; vis = []; t0 = -9; return; } const d = [-sol.d[0], -sol.d[1], -sol.d[2]];
      if (Math.abs(now - t0) > 1.5) { t0 = now; vis = [];
        for (const l of LT) if (!tapado(S, [(l.x0 + l.x1) / 2, l.yc, (l.z0 + l.z1) / 2], sol.d)) for (const e of Sa.solNaLanterna(l, sol.d)) vis.push({ o: [e[0], l.y, e[1]], U: [1, 0, 0], V: [0, 0, 1], w: e[2] - e[0], h: e[3] - e[1], k: 2.2, flat: 1 });
        J.forEach(({ F, v, p }, j) => { const dn = d[0] * F.n[0] + d[2] * F.n[1]; if (dn < 0.06 || tapado(S, p, sol.d)) return;
          // (the wall's thickness takes its part: what passes its outer edge and its inner one)
          const t = 0.34 / dn, su = (d[0] * F.u[0] + d[2] * F.u[1]) * t, sy = d[1] * t; const u0 = Math.max(v.u0, v.u0 + su), u1 = Math.min(v.u1, v.u1 + su), y0 = Math.max(v.y0, v.y0 + sy), y1 = Math.min(v.y1, v.y1 + sy); if (u1 - u0 < 0.05 || y1 - y0 < 0.05) return; vis.push({ o: [F.o[0] + F.u[0] * u0, y0, F.o[1] + F.u[1] * u0], U: [F.u[0], 0, F.u[1]], V: [0, 1, 0], w: u1 - u0, h: y1 - y0, k: 1, flat: 0 }); }); if (vis.length > NV) vis.length = NV; }
      let n = 0; for (const v of vis) { for (let c = 0; c < 3; c++) { O[n * 3 + c] = v.o[c]; Uu[n * 3 + c] = v.U[c]; } Sz[n * 4] = v.w; Sz[n * 4 + 1] = v.h; Sz[n * 4 + 2] = v.k; Sz[n * 4 + 3] = v.flat; n++; }
      A.on = n; po.visible = n > 0; const desenha = n > 0 && !(Q.vlight | 0); facho.visible = desenha; if (!n) return;
      if (desenha) { g.instanceCount = n; g.attributes.aO.needsUpdate = g.attributes.aU.needsUpdate = g.attributes.aS.needsUpdate = true; const U = M.U; U.uD.value.set(d[0], d[1], d[2]); U.uSol.value.set(sol.d[0], sol.d[1], sol.d[2]); U.uCol.value.setRGB(sol.cor[0], sol.cor[1], sol.cor[2]).multiplyScalar(0.02 * A.k); U.uB.value.set(S.W / 2, LT.reduce((y, l) => Math.max(y, l.y), S.H), S.D / 2);
        const cp = R.camera().position, c = Math.cos(S.yaw), s = Math.sin(S.yaw), ky = R.scene().scale.y, X = cp.x - S.o[0], Z = cp.z - S.o[2]; U.uE.value.set(X * c - Z * s, cp.y / ky - S.o[1], X * s + Z * c); }
      const nP = (Q.detail ? NG : NG >> 1); for (let i = 0; i < nP; i++) { const v = vis[i % n], a = v.w * h(i, 1), e = v.h * h(i, 2), y = v.o[1] + v.V[1] * e; const L = Math.min(18, (y - 0.05) / -d[1]), s = L * ((h(i, 3) + now * 0.0035 * (0.5 + h(i, 4))) % 1); const w = now * (0.12 + 0.14 * h(i, 5)) + h(i, 6) * 6.28;
        PP[i * 3] = v.o[0] + v.U[0] * a + d[0] * s + Math.sin(w) * 0.09; PP[i * 3 + 1] = y + d[1] * s + Math.sin(w * 0.7 + 1) * 0.07; PP[i * 3 + 2] = v.o[2] + v.U[2] * a + v.V[2] * e + d[2] * s + Math.cos(w * 0.9) * 0.09; PK[i] = (0.35 + 0.65 * h(i, 7)) * (0.55 + 0.45 * Math.sin(now * (0.5 + h(i, 8)) + i)) * (Math.abs(PP[i * 3]) < S.W / 2 && Math.abs(PP[i * 3 + 2]) < S.D / 2 ? 1 : 0); }
      gp.setDrawRange(0, nP); gp.attributes.position.needsUpdate = gp.attributes.aK.needsUpdate = true; M.po.uniforms.uCol.value.setRGB(sol.cor[0], sol.cor[1], sol.cor[2]).multiplyScalar(0.3 * A.k); const cv = R.renderer().domElement; M.po.uniforms.uScale.value = cv.height * 0.5 * R.camera().projectionMatrix.elements[5];
    };
    A.larga = function () { cx.dispose(); g.dispose(); gp.dispose(); }; return A;
  }
  // (how much dust the air holds where the eye is — Post3D's light in the air asks —: null out of a noble hall with the sun in it)
  let AR = null; Sa.ar = (X, Y, Z) => (AR && X > AR[0] && X < AR[2] && Z > AR[1] && Z < AR[3] ? AR[4] : null);

  // ------------------------------ the life of an open inside (build3d.js) ------------------------------
  // (o: the record of makeOpen — b, p, grp, shade. Until the people's pack is in, or on the leanest quality, or with no recipe: nothing, the
  // inside as before. The new rooms are made in slices of a frame, out of sight (o.salaN); whole, the furniture is made again without the
  // pieces they draw, and in that same frame the one goes in and the other out (Sa.entra): the old inside is drawn until then)
  Sa.FATIA = 3.5; const fatia = () => Sa.FATIA * ((G.Realm && G.Realm.folga) || 1); // (milliseconds a frame; more behind the dark of a passage: Realm.folga)
  const nobre = b => !!(G.Nobre3D && G.Nobre3D.on() && RECEITAS.has(Sa.povoDe(b)));
  // (the houses of power and of worship, and no other: a room is named by what is done in it, and a store's hall is a 'nave' too, a tavern-keeper's
  // chamber an 'aposento', a Greek house's entrance a 'vestibulo' — they wore the palace's marble and its bronze doors, L-2626. A building a later
  // wave dresses says its type here)
  Sa.CASAS = new Set(['paco', 'palacio', 'grande_palacio', 'palacio_colossal', 'temple', 'biblioteca', 'banhos']);
  Sa.rooms = (b, p) => (Sa.CASAS.has(b.type) ? p.rooms.filter(m => Sa.receita(Sa.povoDe(b), m.fn)) : []);
  // (an ordinary home is not dressed — rule 734 stands: no palace's wall, floor nor door in it —: only the piece that is its people's own — the painted lararium, the carved posts, the
  // altar of the fire: planos/interiores-3-onda-b.md §5.2 — is seen in its noble stuff, where the plan has it, in the workshop's place and box. Its people's recipe `casa` says the kinds
  // (casa.pecas) and draws them, with the group that comes alone (casa.grupo: N.SO); until that is in, and at a light quality, the workshop's own model. Its doors, its light, its rugs
  // stay the house's — D-1541)
  Sa.MORADAS = new Set(['hut', 'house', 'sobrado', 'insula', 'quarteirao', 'barraco']);
  const casaDe = b => (Sa.MORADAS.has(b.type) ? Sa.receita(Sa.povoDe(b), 'casa') : null);
  Sa.pecas = (b, p) => { const f = casaDe(b), K = f && f.pecas; return K ? p.rooms.filter(m => p.items.some(it => it.room === m.id && it.lv === m.lv && K.has(it.kind))) : []; };
  // (the rooms of a building something noble is made in, and by whose recipe: one place says it)
  const comodos = (b, p) => { const L = Sa.rooms(b, p); return L.length ? L : Sa.pecas(b, p); };
  const receitaDe = (b, m) => (Sa.CASAS.has(b.type) ? Sa.receita(Sa.povoDe(b), m.fn) : casaDe(b));
  // (the art of this street's houses, asked for from the street: the first door of a people opened on its spare pieces, and the file only then set out — L-2959q. Every second and a half, the peoples of the
  // dwellings within thirty metres of the eye, the nearest first, two at most, and only a group that comes alone: a street never asks for a palace)
  Sa.RUA = 30; let olha = 0;
  Sa.chama = function (rdt, f) {
    olha -= rdt || 0; if (olha > 0 || !f || !G.S || !G.Nobre3D || !G.Nobre3D.on()) return; olha = 1.5; const T = G.Space.TILE, L = new Map();
    for (const b of G.S.buildings.values()) { if (!b.built || !Sa.MORADAS.has(b.type)) continue; const d = Math.hypot(Math.max(b.x * T - f.X, 0, f.X - (b.x + b.w) * T), Math.max(b.y * T - f.Z, 0, f.Z - (b.y + b.h) * T)); if (d > Sa.RUA) continue;
      const g = (casaDe(b) || {}).grupo, c = Sa.povoDe(b), k = c + '/' + g; if (g && G.Nobre3D.SO.has(g) && !(L.has(k) && L.get(k)[0] <= d)) L.set(k, [d, c, g]); }
    for (const [, c, g] of [...L.values()].sort((a, z) => a[0] - z[0] || (a[1] < z[1] ? -1 : 1)).slice(0, 2)) G.Nobre3D.want(c, g);
  };
  const grupoDe = (b, m) => { const f = receitaDe(b, m); return (f && f.grupo) || ''; };
  // (a building the people's art dresses: a noble room in it, or a front of its own)
  const temFrente = b => !!(G.Fachada3D && G.Fachada3D.veste && G.Fachada3D.veste(b));
  const vestida = (b, p) => nobre(b) && (comodos(b, p).length > 0 || temFrente(b));
  // (one all of whose noble things come in groups that come alone — a house, a tavern —: nothing of the halls is asked for it, their first group nor the great leaves that are of it — D-1540)
  Sa.sozinha = (b, p) => { const L = comodos(b, p); return L.length > 0 && !temFrente(b) && L.every(m => G.Nobre3D.SO.has(grupoDe(b, m))); };
  const devePortas = (o, sig) => !!(o.leaves && o.leaves.length) && o.folhasErro !== sig && !(o.folhas && o.folhas.sig === sig);
  // (a room whose recipe draws with a group of the pack waits for it, and no other room does: the halls are dressed first, and that one comes in
  // when its things have — D-1206. What each room is made of, the building's and its group's; and the set of the rooms that can be made now)
  const chegou = (b, m) => { const g = grupoDe(b, m); return !g || G.Nobre3D.want(Sa.povoDe(b), g); };
  // (a recipe may want a group only some nights — trono.quer(p, m) tells it: the hall's tables of the feast —: it does not wait for it, and is made again when it is in; the sign of what it draws then goes with it — D-1094)
  const quer = (b, p, m) => { const c = Sa.povoDe(b), f = receitaDe(b, m), q = f && f.quer ? f.quer(p, m, b) : null; return q ? '|' + q.sinal + (G.Nobre3D.want(c, q.grupo) ? G.Nobre3D.gen(c, q.grupo) : '') : ''; };
  const sigSala = (b, p, m, sig) => { const c = Sa.povoDe(b), g = grupoDe(b, m); return (g ? sig + '|' + g + G.Nobre3D.gen(c, g) : sig) + quer(b, p, m); };
  const sigSalas = (b, p, sig) => { const L = new Set(); for (const m of comodos(b, p)) if (chegou(b, m)) L.add(sigSala(b, p, m, '')); return [sig, ...L].join(''); };
  const deveSalas = (o, sig) => { const L = comodos(o.b, o.p); if (!L.length) return false; const q = sigSalas(o.b, o.p, sig); if (o.salaErro === q || !L.some(m => chegou(o.b, m))) return false; if (o.salaN && o.salaN.base === sig) return !o.salaN.inteira; return !o.sala || o.sala.sig !== q; }; // (a set begun goes to its end though a group comes meanwhile: the next takes its rooms over)
  Sa.due = function (o) { if (!vestida(o.b, o.p)) return false; const so = Sa.sozinha(o.b, o.p); if (!so && !G.Nobre3D.want(Sa.povoDe(o.b))) return false; const sig = Sa.sigOf(o.b, so); return (!so && devePortas(o, sig)) || deveSalas(o, sig); };
  // (does the noble room draw this piece of the plan — then the boxes and the models of the furniture leave it out: K.toma, K.item)
  Sa.owns = (o, it) => { const s = o && (o.salaN && o.salaN.inteira ? o.salaN : o.sala); return !!(s && s.toma.has(it.id)); };
  // (where the room whole now has the model of a piece of the plan — for what is laid on it, js/dentro3d.js (D-1101): the model of the piece's own
  // name — or one that begins with it — nearest its place, or so long that the place is within it: { nome, p (the lot's frame, y over the plinth), ry, k }, or null: not drawn by a room.
  // postas: all of a wall's piece, that may be made of several models side by side — it grows by modules with its hall —, the nearest first)
  const postas = (b, it, todas) => { const o = VIDA.get(b.id), s = o && (o.salaN && o.salaN.inteira ? o.salaN : o.sala), L = []; if (!s || !s.toma.has(it.id)) return L; const T = G.Space.TILE, y0 = G.Space.plinth(b).y0;
    for (const { S, feitos, toma } of s.obras) if (toma.has(it.id)) { const c = Math.cos(S.yaw), t = Math.sin(S.yaw); for (const [nome, p, r, k] of feitos) { if (!nome.startsWith(it.kind)) continue; const x = S.o[0] + p[0] * c + p[2] * t - b.x * T, z = S.o[2] - p[0] * t + p[2] * c - b.y * T, ry = r + S.yaw, d = Math.hypot(x - it.x, z - it.z), M = d < 0.6 || todas ? null : G.Nobre3D.modelo(S.povo, nome);
      const a = Math.cos(ry), e = Math.sin(ry), dx = it.x - x, dz = it.z - z; if (d < 0.6 || todas || (M && Math.abs(dx * a - dz * e) < Math.max(-M.box[0], M.box[3]) * k[0] && Math.abs(dx * e + dz * a) < 0.6)) L.push({ d, nome, p: [x, S.o[1] + p[1] - y0, z], ry, k }); } }
    return L.sort((a, z) => a.d - z.d); };
  Sa.posta = (b, it) => postas(b, it)[0] || null; Sa.postas = (b, it) => postas(b, it, true);
  // (the wicks of a piece a noble room draws, in the world: [[X, Y, Z], …] — or null: Build3D's flames, D-1303)
  Sa.bicos = (o, id) => { const s = o && o.sala; if (s) for (const { S, bicos } of s.obras) { const B = bicos.get(id); if (B) { const c = Math.cos(S.yaw), t = Math.sin(S.yaw); const f = p => [S.o[0] + p[0] * c + p[2] * t, S.o[1] + p[1], S.o[2] - p[0] * t + p[2] * c], r = B.map(f); if (B.outra) r.outra = B.outra.map(f); return r; } } return null; };
  // (a set let go: its works too, but the ones that live on in the next — fica — and the ones it only borrowed for when it would be in, s.herda)
  const larga = (s, fica) => { if (!s) return; for (const q of s.portas || []) q.l.nobre = false; s.portas = null; for (const ob of s.obras) if (!(fica && fica.has(ob)) && !(s.herda && s.herda.has(ob))) ob.larga(); if (s.grp && s.grp.parent) s.grp.parent.remove(s.grp); };
  // (a room's work begun: its recipe run — S told, K given —, nothing made yet)
  Sa.comeca = function (b, p, m, o) { const S = Sa.sala(b, p, m), ob = Sa.obra(S.povo, S, o); receitaDe(b, m)(S, ob.K, ob); if (Sa.CASAS.has(b.type)) for (const f of Sa.DEPOIS) f(S, ob.K, ob); return ob; };
  const VIDA = new Map(); // (the insides with noble rooms, by the building: for who waits to look)
  const tenta = f => { let ok = false; G.tryRun('Sala3D', () => { f(); ok = true; }); return ok; };
  Sa.make = function (o) {
    VIDA.set(o.b.id, o);
    const so = Sa.sozinha(o.b, o.p), sig = Sa.sigOf(o.b, so); let bom = false; const luz = { sombra: (q, cast) => { if (o.shade) o.shade(q); q.castShadow = cast; }, lod: Math.max(0, o.lod) };
    if (!so && devePortas(o, sig)) { G.tryRun('Sala3D', () => { fazPortas(o, sig, luz); bom = true; }); if (!bom) { larga(o.folhasN); o.folhasN = null; o.folhasErro = sig; } return; } // (the leaves first: they are light, and the first thing the eye meets)
    const qs = sigSalas(o.b, o.p, sig);
    G.tryRun('Sala3D', () => {
      if (!o.salaN || o.salaN.base !== sig) { larga(o.salaN); o.salaN = null; const s = { sig: qs, base: sig, obras: [], herda: new Set(), toma: new Set(), grp: new (TR().Group)(), inteira: false, k: 0 }; s.grp.name = 'salas'; s.grp.matrixAutoUpdate = false; o.salaN = s;
        // (a recipe that breaks leaves its own room as it was, and only it: one of them had undressed the whole palace — L-2608. A room that is drawn now and
        // is made of the same as then is not made again: it goes over to the new set as the set comes in — D-1206)
        for (const m of comodos(o.b, o.p)) if (chegou(o.b, m)) { const k = sigSala(o.b, o.p, m, sig), fn = receitaDe(o.b, m), v = o.sala && o.sala.obras.find(q => q.S.m === m && q.k === k && q.fn === fn); if (v) { s.obras.push(v); s.herda.add(v); } else tenta(() => { const ob = Sa.comeca(o.b, o.p, m, luz); ob.k = k; ob.fn = fn; s.obras.push(ob); }); } }
      const s = o.salaN; while (s.k < s.obras.length) { const ob = s.obras[s.k]; if (s.herda.has(ob)) { for (const id of ob.toma) s.toma.add(id); s.k++; continue; } let fim = false; if (!tenta(() => { fim = ob.anda(fatia()); })) { ob.larga(); s.obras.splice(s.k, 1); continue; } if (!fim) { bom = true; return; } for (const id of ob.toma) s.toma.add(id); if (ob.fachos) ob.ar = fazAr(ob, ob.fachos); s.grp.add(ob.grp); s.k++; if (s.k < s.obras.length) { bom = true; return; } }
      if (!s.obras.length) return; s.inteira = true; o.itemsDue = true; bom = true; });
    if (!bom) { larga(o.salaN); o.salaN = null; o.salaErro = qs; } // (counted by tryRun; the inside as before, not tried again until something changes)
  };
  // (the furniture has just been made without what the new rooms draw: the new ones in, the old ones out)
  Sa.entra = function (o) { const s = o.salaN; if (!s || !s.inteira) return; larga(o.sala, s.herda); for (const ob of s.herda) s.grp.add(ob.grp); s.herda.clear(); o.sala = s; o.salaN = null; pendura(o, s); arruma(o); guarda(o); o.grp.add(s.grp); };
  // (the rail round a stair's well: the house's, but where a room of the set built its own — K.guarda, D-1095g)
  const guarda = o => { for (const q of o.guardas || []) q.m.visible = !(o.sala && o.sala.obras.some(ob => ob.guardas && ob.guardas.has(q.id))); };
  // ------------------------------ the leaves of the doors (D-1283, D-1289) ------------------------------
  // (every door of a dressed building has its people's leaves, the doors of its rooms with no recipe too, from the first frames of its open
  // inside: a wide opening two of the great ones — the outside's —, any other one of the inner ones; a cell's grille stays as it is)
  Sa.LARGA = 1.5; // (metres)
  Sa.FOLGA = 0.004; // (the air left round a leaf: at a centimetre and a half the day showed all round every shut door, a bright thread — L-2560c)
  Sa.PORTAO = 3; // (wider than this, the people's `portao-folha` where they carved one: a gate's leaf is no taller than broad, and the great door's, stretched to it, had its suns drawn into eggs — L-2561)
  Sa.folhaDe = function (povo, w) { const N = G.Nobre3D, tem = k => (N.modelo(povo, k) ? k : null), duas = w > Sa.LARGA; const nome = duas ? (w > Sa.PORTAO && tem('portao-folha')) || tem('porta-folha') || tem('folha-dentro') : tem('folha-dentro') || tem('porta-folha'); return nome ? { nome, duas } : null; };
  // (a set of its own, one work with nothing but doors; whole, it is hung at once and the one before goes)
  function fazPortas(o, sig, luz) {
    if (!o.folhasN || o.folhasN.sig !== sig) { larga(o.folhasN); const povo = Sa.povoDe(o.b), S = { povo, lados: {}, itens: [], colunas: [], yaw: 0, o: [0, 0, 0], precioso: G.Nobre3D.materia(o.b).precioso }; const ob = Sa.obra(povo, S, luz), grp = new (TR().Group)(); grp.name = 'portas'; o.folhasN = { sig, obras: [ob], grp };
      for (const l of o.leaves) { const d = o.p.doors.find(q => q.id === l.f.id), f = d && d.kind !== 'grade' && Sa.folhaDe(povo, l.f.w); if (f) ob.portas.set(l.f.id, { nome: f.nome, duas: f.duas, w: l.f.w, h: l.f.h }); } }
    const s = o.folhasN; if (!s.obras[0].anda(fatia())) return; larga(o.folhas); o.folhas = s; o.folhasN = null; pendura(o, s); arruma(o); o.grp.add(s.grp);
  }
  // (are the leaves of an open inside hung — the front keeps its own, shut, until then: Fachada3D)
  Sa.penduradas = id => { const o = VIDA.get(id); return !!o && !!(o.folhas || o.folhasErro); };
  // (is a noble room of this building drawn now? — the flames of its lamps ask: js/fx3d.js)
  let VEZ = 0; Sa.vez = id => { const o = VIDA.get(id), s = o && (o.salaN && o.salaN.inteira ? o.salaN : o.sala); return s ? s.vez || (s.vez = ++VEZ) : 0; }; // (which set of rooms stands in it now: a number of its own a set)
  Sa.vestida = id => { const o = VIDA.get(id); return !!(o && o.sala && Sa.CASAS.has(o.b.type)); }; // (a home with a noble piece in it is not a noble room: its light and its walls are the house's)
  // (which leaf stands at each door: a room's own before the building's — the planks' where the room wants them —; the planks' out of sight, l.nobre)
  function arruma(o) { const dono = new Map(); for (const s of [o.folhas, o.sala]) for (const q of (s && s.portas) || []) dono.set(q.l, q); for (const l of o.leaves || []) { const q = dono.get(l); l.nobre = !!(q && q.folhas); if (l.nobre) l.m.visible = false; } for (const s of [o.folhas, o.sala]) for (const q of (s && s.portas) || []) q.vale = dono.get(q.l) === q; gira(o); }
  // (on the hinges of the doors build3d turns: the first jamb's as the planks' leaf stands, the second's from the other jamb, facing it. A door
  // between two rooms: the first's that told it)
  function pendura(o, s) { s.portas = []; for (const ob of s.obras) for (const [id, P] of ob.portas) { const l = (P.folhas || P.tabua) && (o.leaves || []).find(q => q.f.id === id); if (!l || s.portas.some(q => q.l === l)) continue; if (P.tabua) { s.portas.push({ l, folhas: null }); continue; } const f = l.f, B = P.box, lw = (f.w - Sa.FOLGA * 2) / P.folhas.length, sx = lw / (B[3] - B[0]), sy = (f.h - Sa.FOLGA * 2) / (B[4] - B[1]);
      P.folhas.forEach((gz, k) => { const z = gz.children.length > 1 ? 0 : -(B[2] + B[5]) / 2; const a = f.yaw + (k ? Math.PI : 0), avessa = typeof P.nome === 'function' && P.n && P.n[0] * Math.sin(a) + P.n[1] * Math.cos(a) < 0; /* (a painted leaf: its +z face to the room that told it) */ for (const m of gz.children) { m.scale.set(sx, sy, m.userData.vira); m.position.set(Sa.FOLGA - B[0] * sx, Sa.FOLGA - B[1] * sy, z); if (avessa) { m.rotation.y = Math.PI; m.position.x = Sa.FOLGA + B[3] * sx; } } gz.position.set(f.at[0] + (k ? Math.cos(f.yaw) * f.w : 0), f.at[1], f.at[2] - (k ? Math.sin(f.yaw) * f.w : 0)); s.grp.add(gz); }); s.portas.push({ l, folhas: P.folhas }); } }
  // (as the world has the door: build3d's own turn of it this frame; a door broken in has no leaf in its frame)
  const giraS = s => { for (const { l, folhas, vale } of (s && s.portas) || []) if (folhas) { folhas[0].rotation.y = l.f.yaw + l.cur; if (folhas[1]) folhas[1].rotation.y = l.f.yaw + Math.PI - l.cur; for (const gz of folhas) gz.visible = vale && !l.fora && !G.Build3D.semBatente(l, gz.position.x, gz.position.y, gz.position.z); } }, gira = o => { giraS(o.folhas); giraS(o.sala); };
  Sa.step = function (o, rdt) {
    if (!o.sala && !o.folhas) return; if (!nobre(o.b)) { Sa.drop(o); o.itemsDue = true; return; } gira(o); if (o.folhas) o.folhas.obras[0].nivel(o.lod === 0 ? 0 : 1);
    const s = o.sala; if (!s) return;
    const perto = o.lod === 0, v = G.Possess && G.Possess.body && G.Possess.body(); const aqui = !v || v.inside === o.b.id; if (aqui) AR = null;
    // (the hall the eye is in — or the nearest of them — is the one its gold and its marble reflect: Nobre3D's photograph of it. Lime, clay and wood in a home reflect nothing: none is taken there)
    if (perto && G.Nobre3D.sonda && Sa.CASAS.has(o.b.type)) { const e = G.Realm.camera().position; let q = null, d0 = 1e9; for (const { S } of s.obras) { const X = e.x - S.o[0], Z = e.z - S.o[2], c = Math.cos(S.yaw), t = Math.sin(S.yaw); const d = Math.hypot(Math.max(0, Math.abs(X * c - Z * t) - S.W / 2), Math.max(0, Math.abs(X * t + Z * c) - S.D / 2)); if (d < d0) { d0 = d; q = S; } } if (q) G.Nobre3D.sonda(o, q); }
    for (const ob of s.obras) { ob.nivel(perto ? 0 : 1); ob.quadro(rdt || 0, perto); if (aqui && ob.ar && ob.ar.on) { const r = ob.S.area, T = G.Space.TILE, X0 = o.b.x * T, Z0 = o.b.y * T; AR = [X0 + r[0] - 0.4, Z0 + r[1] - 0.4, X0 + r[2] + 0.4, Z0 + r[3] + 0.4, ob.ar.k]; } }
  };
  Sa.drop = function (o) { if (VIDA.get(o.b.id) === o) VIDA.delete(o.b.id); for (const k of ['sala', 'salaN', 'folhas', 'folhasN']) { larga(o[k]); o[k] = null; } guarda(o); for (const l of o.leaves || []) l.nobre = false; o.folhasErro = null; AR = null; };
  // (a building's noble rooms whole and drawn, or none to make: for who waits to look — the photos, a proof. Of the rooms that wait for a group of the
  // pack, only who says fn — a room's, or true, all of them — waits too, unless a file of it will not come)
  Sa.pronta = function (b, p, fn) { const R = nobre(b) ? comodos(b, p) : []; if (!R.length) return true; const so = Sa.sozinha(b, p), o = VIDA.get(b.id); if (!o || o.salaN) return so && !R.some(m => chegou(b, m)) && !fn; const sig = Sa.sigOf(b, so), povo = Sa.povoDe(b); if ((!so && devePortas(o, sig)) || deveSalas(o, sig)) return false;
    return !fn || !R.some(m => (fn === true || m.fn === fn) && !chegou(b, m) && G.Nobre3D.estado(povo, grupoDe(b, m)) === 'vindo'); };
  // (does the noble room drawn leave this thing of the inside out — a rug on its pavement, a hanging over its painted wall: Dentro3D asks)
  Sa.tira = function (o, t) { const s = o && (o.salaN && o.salaN.inteira ? o.salaN : o.sala); const estrado = t.key === 'tapete-estrado'; if (!s || !Sa.CASAS.has(o.b.type) || !((t.k === 'tapete' && t.on === 'chao') || t.k === 'tapecaria' || estrado)) return false; return s.obras.some(ob => { const m = ob.S.m, r = m.r; if (estrado && !(ob.fn && ob.fn.estradoNu)) return false; /* (a dais painted on its top shows it: fn.estradoNu, D-1095g) */ return (m.lv || 0) === (t.lv || 0) && t.x > r[0] - 0.1 && t.x < r[2] + 0.1 && t.z > r[1] - 0.1 && t.z < r[3] + 0.1; }); };
  // (the noble rooms the eye sees nothing of are not drawn: a lived palace has a dozen, and behind its doors each is a hall's worth of carving — D-1207)
  let _VP = null; const NENHUMA = []; Sa.ocultas = 0;
  Sa.oculta = function (cam) { Sa.ocultas = 0; if (!VIDA.size || !G.Build3D.comodos) return NENHUMA; let out = NENHUMA;
    for (const o of VIDA.values()) { const s = o.sala; if (!s || s.obras.length < 2) continue; if (!_VP) _VP = new (TR().Matrix4)(); cam.updateMatrixWorld(); _VP.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); const q = G.Build3D.comodos(o, cam.position, _VP.elements); if (!q) continue; if (out === NENHUMA) out = [];
      for (const ob of s.obras) { const k = ob.S.p.rooms.indexOf(ob.S.m); if (k < 0 || q.vistos.has(k) || !ob.grp) continue; ob.grp.userData.semSol = !q.luz.has(k); out.push(ob.grp); Sa.ocultas++; } if (G.Dentro3D && G.Dentro3D.oculta) G.Dentro3D.oculta(o, q, out); } return out; }; // (and what lies in them: D-1107)
  if (G.Realm && G.Realm.dentro) G.Realm.dentro(cam => Sa.oculta(cam));
  G.worldHooks.push(() => { AR = null; VIDA.clear(); });
})(window.G);
