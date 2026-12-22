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
//     Sa.make(o), Sa.step(o), Sa.drop(o).
//  What is solid, lit or used is the plan's — its columns, its
//  dais, its throne, its braziers —: a recipe only gives it its
//  face. Only seen: nothing here touches the world nor draws on
//  any chance; a choice is by the building's id (G.hash).
// ============================================================
(function (G) {
  const Sa = G.Sala3D = {};
  const RECEITAS = new Map();
  // a people's recipe: { <fn of the room>: (S, K) => void, ... } — trono, conselho, banquete, audiencia, vestibulo, portico, patio, aposento,
  // escritorio, tesouro, guarda... and fora: the building's outside (its faces, its portal, its gables). A room with no recipe is as before
  Sa.estilo = function (povo, rec) { RECEITAS.set(povo, Object.assign(RECEITAS.get(povo) || {}, rec)); if (G.Nobre3D && !G.Nobre3D.FEITOS.includes(povo)) G.Nobre3D.FEITOS.push(povo); };
  Sa.receita = (povo, fn) => { const R = RECEITAS.get(povo); return (R && R[fn]) || null; };
  Sa.povoDe = b => b.style || (b.ip && b.ip.c) || 'classico';

  // ------------------------------ S: the room, in its own frame ------------------------------
  // (metres; the origin the middle of the room's floor; +z toward the street — the canonical front: a throne stands at the back, z = −D/2, and
  // looks to +z —, +x to the right of who looks from the back wall to the front... of the one who sits: S.W across, S.D deep, S.H up to the
  // ceiling. yaw and o: the frame in the world: world = o + Ry(yaw) · p)
  //   S.lados.fundo | frente | esq | dir — the four faces of the room, each { len, o: [x, z] its middle, u: [ux, uz] along it, left to right for
  //     who looks at it, n: [nx, nz] into the room, h, vaos: [{ tipo: 'porta' | 'janela' | 'vao', u0, u1, y0, y1, rua }] its openings in its own
  //     metres (u from its middle), aberto: true where there is no wall };
  //   S.itens: the plan's pieces in the room { id, kind, x, y, z, ry, w, d, h, it }; S.colunas: the ones that are columns;
  //   S.povo, S.tipo (the building's type), S.fn, S.id, S.rico (0..2), S.tem(m) — has the people this material (D-440) —, S.precioso: 'ouro' |
  //     'bronze' | 'tinta'; S.dado(k): a number of [0, 1) by the building's id and k (never a chance)
  const FRENTE = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] };
  Sa.sala = function (b, p, m) {
    const l = p.levels.find(q => q.lv === m.lv); const ez = FRENTE[p.side] || FRENTE.S, ex = [ez[1], -ez[0]]; const r = m.r; const cx = (r[0] + r[2]) / 2, cz = (r[1] + r[3]) / 2;
    const W = Math.abs((r[2] - r[0]) * ex[0] + (r[3] - r[1]) * ex[1]), D = Math.abs((r[2] - r[0]) * ez[0] + (r[3] - r[1]) * ez[1]);
    const loc = (x, z) => [(x - cx) * ex[0] + (z - cz) * ex[1], (x - cx) * ez[0] + (z - cz) * ez[1]];
    const yaw = Math.atan2(ez[0], ez[1]); const H = l.h;
    const lados = {
      fundo: { len: W, o: [0, -D / 2], u: [1, 0], n: [0, 1] }, frente: { len: W, o: [0, D / 2], u: [-1, 0], n: [0, -1] },
      esq: { len: D, o: [-W / 2, 0], u: [0, -1], n: [1, 0] }, dir: { len: D, o: [W / 2, 0], u: [0, 1], n: [-1, 0] } };
    for (const k in lados) { const F = lados[k]; F.lado = k; F.h = H; F.vaos = []; let cover = 0;
      for (const w of p.walls) { if (w.lv !== m.lv) continue; const A = loc(w.a[0], w.a[1]), B = loc(w.b[0], w.b[1]); const off = q => (q[0] - F.o[0]) * F.n[0] + (q[1] - F.o[1]) * F.n[1], al = q => (q[0] - F.o[0]) * F.u[0] + (q[1] - F.o[1]) * F.u[1];
        if (Math.abs(off(A) + w.t / 2) > 0.12 || Math.abs(off(B) + w.t / 2) > 0.12) continue; const u0 = Math.max(-F.len / 2, Math.min(al(A), al(B))), u1 = Math.min(F.len / 2, Math.max(al(A), al(B))); if (u1 - u0 < 0.05) continue; cover += u1 - u0;
        const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1;
        for (const h of p.holes) { if (h.wall !== w.id) continue; const q = loc(w.a[0] + (w.b[0] - w.a[0]) * h.at / L, w.a[1] + (w.b[1] - w.a[1]) * h.at / L); const u = al(q); if (u + h.w / 2 < -F.len / 2 + 0.02 || u - h.w / 2 > F.len / 2 - 0.02) continue;
          F.vaos.push({ tipo: h.kind === 'janela' ? 'janela' : h.kind === 'vao' ? 'vao' : 'porta', u0: u - h.w / 2, u1: u + h.w / 2, y0: h.sill || 0, y1: (h.sill || 0) + h.h, rua: !!w.outer, porta: h.door }); } }
      F.vaos.sort((a, c) => a.u0 - c.u0); F.aberto = cover < F.len * 0.5; }
    const itens = p.items.filter(it => it.room === m.id && it.lv === m.lv).map(it => { const q = loc(it.x, it.z); return { id: it.id, kind: it.kind, x: q[0], y: it.y || 0, z: q[1], ry: (it.ry || 0) - yaw, w: it.w, d: it.d, h: it.h, it }; });
    const mt = G.Nobre3D ? G.Nobre3D.materia(b) : { precioso: 'tinta' }; const lk = G.Movel3D && G.Movel3D.look ? G.Movel3D.look(b) : { rico: 0 };
    const T = G.Space.TILE;
    return { b, p, m, id: b.id, povo: Sa.povoDe(b), tipo: b.type, fn: m.fn, lv: m.lv, W, D, H, area: r, aberta: !!m.open, lados, itens, colunas: itens.filter(q => q.kind === 'coluna'), rico: lk.rico | 0, precioso: mt.precioso, tem: k => !!mt[k],
      dado: k => (G.hash(b.id, k, 77) % 10007) / 10007, yaw, o: [b.x * T + cx, G.Space.plinth(b).y0 + l.y, b.y * T + cz] };
  };
  // (what the drawing of a building's rooms depends on: made again when it changes)
  Sa.sigOf = b => { const mt = G.Nobre3D.materia(b); return Sa.povoDe(b) + '|' + mt.sig + '|' + (G.Movel3D && G.Movel3D.look ? G.Movel3D.look(b).rico | 0 : 0) + '|' + G.Nobre3D.gen() + '|' + G.Nobre3D.nivel(); };

  // ------------------------------ the life of an open inside (build3d.js) ------------------------------
  // (o: the record of makeOpen — b, p, grp, shade. Until the people's pack is in, or on the leanest quality, or with no recipe: nothing, the
  // inside as before)
  const nobre = b => !!(G.Nobre3D && G.Nobre3D.on() && RECEITAS.has(Sa.povoDe(b)));
  Sa.rooms = (b, p) => p.rooms.filter(m => Sa.receita(Sa.povoDe(b), m.fn));
  Sa.due = function (o) { if (!nobre(o.b) || !Sa.rooms(o.b, o.p).length || !G.Nobre3D.want(Sa.povoDe(o.b))) return false; return !o.sala || o.sala.sig !== Sa.sigOf(o.b); };
  // (does the noble room draw this piece of the plan — then the boxes and the models of the furniture leave it out: Sa.toma in its recipe's K)
  Sa.owns = (o, it) => !!(o && o.sala && o.sala.toma.has(it.id));
  Sa.make = function (o) { /* V2: the kit K, the rooms' recipes run, their meshes in o.sala.grp */ };
  Sa.step = function (o) { /* V2: what moves with the frame — the shafts of the sun, the cloths, the level of the models */ };
  Sa.drop = function (o) { if (!o.sala) return; const s = o.sala; o.sala = null; if (s.grp && s.grp.parent) s.grp.parent.remove(s.grp); for (const g of s.geos || []) g.dispose(); for (const m of s.inst || []) m.dispose(); };
})(window.G);
