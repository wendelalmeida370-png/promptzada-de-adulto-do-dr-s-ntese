'use strict';
// ============================================================
//  Fachada3D: the noble outside of a palace — near the eye, the
//  people's own art (its porch, its columns, its pediment, its
//  flight of steps, its doors, its statues: the recipe `fora` of
//  js/sala-<povo>.js, with the pieces of its pack, G.Nobre3D) in
//  the place of the plain pieces the town's chunk draws; from
//  afar, the chunk's. A temple too (the recipe `templo`: D-1286).
//  The contract: planos/vitrine.md §7 (D-1230 on).
//   · F = Fa.fora(b): the building's outside told to a recipe,
//     in its own frame, as S tells a room (js/sala3d.js);
//   · fora(F, K): K the Sala3D's kit over F.lados, and two doors
//     more — K.toma(x) takes a piece of the plain drawing away
//     (whatever of F has an id), K.folha(nome, q) is a model that
//     is gone while the inside is drawn (it turns its own leaves), K.fecha(p, ry, w, h) the people's leaves shut in an opening, as the inside hangs them,
//     K.fogo(p, q) the rim of a bowl that burns by the door at night;
//   · Fa.tick(rdt, focus): the ones near the eye made, a slice of
//     work a frame, the ones gone far given back (build3d.js asks);
//   · Fa.skip / Fa.nua / Fa.codigo / Fa.desenhou: the town's chunk
//     leaves out what a recipe takes, and says when it has.
//  The change is made in the frame the chunk is drawn again without
//  the pieces taken (or whole again): never both, never neither.
//  What is solid stays the form's and the plan's: a recipe only
//  gives it its face. Only seen: nothing here touches the world nor
//  draws on any chance.
// ============================================================
(function (G) {
  const Fa = G.Fachada3D = {}; const Sa = G.Sala3D;
  Fa.off = false; // (the studio's: every palace as the town draws it)
  Fa.PERTO = 60; Fa.LONGE = 68; Fa.MAX = 2; // (metres from the lot to the eye: made within, given back beyond; how many at once)
  Fa.NIVEL = [26, 32]; // (the finest front within the first, the second level beyond the other)
  Fa.FATIA = 3; Fa.OLHA = 0.4; // (ms of work a frame; seconds between two looks round)
  const r3 = v => Math.round(v * 1000) / 1000;

  // ------------------------------ F: the outside, in the building's own frame ------------------------------
  // (metres; the origin the middle of the lot on the ground the building stands on, +z toward the street, +x to the right of who looks at
  // the front; world = o + Ry(yaw) · p. What a recipe reads:
  //   F.lados: { name: { len, o, u, n, h, y, vaos, viz, cantos } } — a flat face each, u left to right for who looks at it, n out, y its foot,
  //     cantos −1 a corner that comes out, 1 one that goes in —: 'fundo', 'esq', 'dir', 'frente' (or 'frente-esq', 'frente-dir' either side of a
  //     court open to the street), the court's own: 'patio-fundo', 'patio-esq', 'patio-dir', 'patio-frente'; the podium's: 'podio-fundo' ...;
  //     F.corpo, F.patio, F.podio: their names, in order round; F.volta: the walls' all (what goes all round, asked for once with them);
  //   a vao: { tipo: 'janela' | 'porta' | 'vao', u0, u1, y0, y1 (from the face's foot), rua, id }; visto: the plain drawing shows it — a court's
  //     door of a side wing it does not: the wall is whole there till the inside is drawn —, pintada: only painted on the wall, K.toma(v) takes it;
  //   F.colunas [{ id, x, y, z, r, h }]; F.degraus [{ id, x0, x1, z0, z1, y }], F.escada { x0, x1, z0, z1, h, ids }; F.portais [{ id, x, y, z, w, h, n }];
  //   F.telhados [{ id, ala, ao: 'x' | 'z', x0, x1, z0, z1, y0, y1, ov, quatro }], F.empenas [{ n, c, y, w, h, de }] their gables, F.frontao the one
  //     over the columns; F.cornijas, F.entablamentos (over the columns), F.parapeitos, F.torres, F.mastros, F.itens (what stands in the courts: the fountain, the trees, the statues, the fires);
  //   F.roupa: the plain dress of the walls (the windows' frames and sills, the plinth's band, the bands painted round), F.els: every piece of the form { id, k, x0 … };
  //   F.longe: the second level (the front from afar), F.b, F.povo, F.tipo, F.id, F.W, F.D, F.alto, F.tem, F.precioso, F.rico, F.dado: as S's; F.ferido: how hurt it is, 0 whole to 3 a ruin nearly —
  //     the soot over everything is laid by itself, a recipe only adds what it wishes: D-1235 —. Pure)
  const DIRV = { frente: [0, 1], fundo: [0, -1], direita: [1, 0], esquerda: [-1, 0] };
  const caixa = (e, cx) => { // (an element's box in the frame: its rect, its circle, its points)
    let r = null, y0 = e.y0, y1 = e.y1; const q = e.rc || e.e || e.r;
    if (Array.isArray(e.r)) r = e.r; else if (e.c) { const d = typeof q === 'number' ? q : 0.3; r = [e.c[0] - d, e.c[1] - d, e.c[0] + d, e.c[1] + d]; if (e.k === 'bola') { y0 = e.c[2] - (e.ry || e.r); y1 = e.c[2] + (e.ry || e.r); } }
    else if (e.p && typeof e.p[0] === 'number') { const d = typeof e.r === 'number' ? e.r : (e.w || e.s || 0.4) / 2; r = [e.p[0] - d, e.p[1] - d, e.p[0] + d, e.p[1] + d]; y0 = e.p[2]; y1 = e.p[2] + (e.h || 1); }
    else if (e.pts) { const d = e.r || 0; r = [Math.min(...e.pts.map(p => p[0])) - d, Math.min(...e.pts.map(p => p[1])) - d, Math.max(...e.pts.map(p => p[0])) + d, Math.max(...e.pts.map(p => p[1])) + d]; }
    else if (e.a && e.b) { const d = e.r || 0; r = [Math.min(e.a[0], e.b[0]) - d, Math.min(e.a[1], e.b[1]) - d, Math.max(e.a[0], e.b[0]) + d, Math.max(e.a[1], e.b[1]) + d]; y0 = Math.min(e.a[2], e.b[2]); y1 = Math.max(e.a[2], e.b[2]); }
    else if (e.na) { const u = e.u !== undefined ? [e.u - (e.w || (e.r || 0) * 2) / 2, e.u + (e.w || (e.r || 0) * 2) / 2] : [e.de, e.ate], v = e.v !== undefined ? e.v : e.em; r = DIRV[e.na][1] ? [u[0], v, u[1], v] : [v, u[0], v, u[1]]; if (e.y !== undefined) { y0 = e.y - (e.r || 0); y1 = e.y + (e.r || 0); } }
    return r ? { x0: r3(r[0] - cx), z0: r3(r[1] - cx), x1: r3(r[2] - cx), z1: r3(r[3] - cx), y0: r3(y0 || 0), y1: r3(y1 === undefined ? y0 || 0 : y1) } : { x0: 0, x1: 0, z0: 0, z1: 0, y0: 0, y1: 0 };
  };
  // the faces of a union of rects, out: for each side of each what no other covers, the ones in a line joined
  function contorno(rs) {
    const out = [], E = 0.03; const dentro = (x, z, k) => rs.some((r, i) => i !== k && x > r[0] - E && x < r[2] + E && z > r[1] - E && z < r[3] + E);
    rs.forEach((r, k) => { for (const n of [[0, -1], [0, 1], [-1, 0], [1, 0]]) { const ax = n[1] !== 0, line = ax ? r[n[1] < 0 ? 1 : 3] : r[n[0] < 0 ? 0 : 2], a = ax ? r[0] : r[1], b = ax ? r[2] : r[3];
      const cs = [a, b]; for (const q of rs) for (const v of ax ? [q[0], q[2]] : [q[1], q[3]]) if (v > a + E && v < b - E) cs.push(v); cs.sort((p, q) => p - q);
      for (let i = 0; i + 1 < cs.length; i++) { const m = (cs[i] + cs[i + 1]) / 2, l = line + (ax ? n[1] : n[0]) * 0.1; if (cs[i + 1] - cs[i] < E || dentro(ax ? m : l, ax ? l : m, k)) continue;
        const j = out.find(f => f.n[0] === n[0] && f.n[1] === n[1] && Math.abs(f.line - line) < E && (Math.abs(f.b - cs[i]) < E || Math.abs(f.a - cs[i + 1]) < E)); if (j) { j.a = Math.min(j.a, cs[i]); j.b = Math.max(j.b, cs[i + 1]); } else out.push({ n, line, a: cs[i], b: cs[i + 1] }); } } });
    return out;
  }
  // (its corners told: who stands at each end of it, and whether the corner comes out)
  function liga(L, nomes) {
    const ponta = (F, s) => [F.o[0] + F.u[0] * F.len / 2 * s, F.o[1] + F.u[1] * F.len / 2 * s];
    for (const k of nomes) { const F = L[k]; F.viz = [null, null]; F.cantos = [0, 0]; for (const s of [0, 1]) { const P = ponta(F, s ? 1 : -1);
      for (const j of nomes) { if (j === k) continue; const V = L[j], Q = ponta(V, s ? -1 : 1); if (Math.hypot(P[0] - Q[0], P[1] - Q[1]) > 0.06 || Math.abs(V.n[0] * F.n[0] + V.n[1] * F.n[1]) > 0.5) continue; const w = [V.o[0] - P[0], V.o[1] - P[1]]; F.viz[s] = j; F.cantos[s] = w[0] * F.n[0] + w[1] * F.n[1] > 0 ? 1 : -1; } } }
  }
  const face = (f, cx, y, h) => { const ax = f.n[1] !== 0, m = (f.a + f.b) / 2 - cx, l = f.line - cx; return { len: r3(f.b - f.a), o: ax ? [r3(m), r3(l)] : [r3(l), r3(m)], u: [f.n[1], -f.n[0]], n: f.n.slice(), y, h, vaos: [], aberto: false }; };
  // the risk of a building whose outside is told — a palace's, a temple's, the grand library's, the great baths' (D-1286) —, or null
  // (another building: none), and the recipe that dresses it: `fora` the palace, `templo`, `saber`, `banhos`
  const riscoDe = F => { const e = F && F.els && F.els[0]; return (e && (e.palacio || e.risco)) || null; };
  const NOME = { temple: 'templo', biblioteca: 'saber' }; const fnDe = (b, F) => (F.els[0].palacio ? 'fora' : NOME[b.type] || 'banhos');
  Fa.fn = b => { const F = G.Forma && G.Forma.has(b.type, Sa.povoDe(b), b.w) ? G.Forma.of(b.type, Sa.povoDe(b), b.w) : null; return riscoDe(F) ? fnDe(b, F) : null; };
  // (its form: the risk's; the Aztec's pyramid is a form with a body — D-093 —, its risk told all the same)
  const formaDe = b => { const B3 = G.Build3D, f = B3 && B3.riskForm(b); if (f || !B3 || !b.ip || !/^forma\./.test(b.ip.f || '') || !G.Forma) return f || null; const F = G.Forma.of(b.type, Sa.povoDe(b), b.w); return F && F.body && riscoDe(F) ? F : null; };
  // the pieces of the form, by what they are (the flight's steps, the columns, the doors, the roofs, the flags, the battered towers)
  function pecas(F, R, c) {
    const Hp = R.Hp;
    for (const q of F.els) { const e = q.e;
      if (e.degrau) F.degraus.push({ id: q.id, x0: q.x0, x1: q.x1, z0: q.z0, z1: q.z1, y: q.y1 });
      else if (e.k === 'colunata') e.pts.forEach((p, j) => F.colunas.push({ id: q.id + '.' + j, kind: 'coluna', x: r3(p[0] - c), y: q.y0, z: r3(p[1] - c), ry: 0, r: e.r, w: e.r * 2, d: e.r * 2, h: r3(q.y1 - q.y0), it: {} }));
      else if (e.k === 'porta') F.portais.push({ id: q.id, x: (q.x0 + q.x1) / 2, y: q.y0, z: q.z0, w: e.w, h: r3(q.y1 - q.y0), n: DIRV[e.na], rua: !!e.portao });
      else if (e.k === 'telhado') { const a = (R.alas || []).find(s => s.r.every((v, i) => Math.abs(v - e.r[i]) < 0.3)); /* (a Norse side wing's roof starts a hand further out than its wing: D-1221) */ const t = { id: q.id, ala: a ? a.lado : null, ao: e.ao === 'u' ? 'x' : 'z', x0: q.x0, x1: q.x1, z0: q.z0, z1: q.z1, y0: q.y0, y1: q.y1, ov: e.ov || 0, quatro: !!e.quatro }; if (a) F.telhados.push(t); else F.frontao = t; }
      else if (e.k === 'bandeira') F.mastros.push(Object.assign({ h: e.h }, q));
      else if (e.k === 'talude') F.torres.push(q); }
    if (F.degraus.length) F.escada = { x0: Math.min(...F.degraus.map(d => d.x0)), x1: Math.max(...F.degraus.map(d => d.x1)), z0: Math.min(...F.degraus.map(d => d.z0)), z1: Math.max(...F.degraus.map(d => d.z1)), h: Hp, ids: F.degraus.map(d => d.id) };
  }
  // (how hurt, in the steps the town's chunk is drawn again by; and its soot as the art's light takes it: the plain drawing's factor is on
  // the colour as the eye reads it, the noble one's on the light itself)
  Fa.ferido = b => { const h = b.maxHp ? G.clamp(b.hp / b.maxHp, 0, 1) : 1; return h >= 0.6 ? 0 : 3 - Math.floor(h * 4); };
  Fa.tom = b => Math.pow(G.Build3D.fuligem(b), 2.2);
  Fa.tem = b => !!(b && b.built && b.type !== 'ruin' && G.Forma && G.Forma.has(b.type, Sa.povoDe(b), b.w) && riscoDe(G.Forma.of(b.type, Sa.povoDe(b), b.w)));
  // (what every F has: the building, its people and its means, the frame, the form's pieces one by one)
  function molde(b, form, R, fn) {
    const B3 = G.Build3D, povo = Sa.povoDe(b), L = form.L, c = L / 2, side = B3.formSide(b, B3.shellOf(b)), ez = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[side] || [0, 1], T = G.Space.TILE; const Hp = R.Hp;
    const mt = G.Nobre3D ? G.Nobre3D.materia(b) : { precioso: 'tinta' }, lk = G.Movel3D && G.Movel3D.look ? G.Movel3D.look(b) : { rico: 0 };
    const F = { b, povo, tipo: b.type, fn, id: b.id, L, W: L, D: L, H: r3(R.eave - Hp), alto: 0, side, form, risco: R, itens: [], lados: {}, corpo: [], patio: [], podio: [], colunas: [], degraus: [], portais: [], telhados: [], empenas: [], cornijas: [], torres: [], mastros: [], entablamentos: [], parapeitos: [], frontao: null, escada: null,
      roupa: { id: 'roupa' }, els: [], rico: lk.rico | 0, precioso: mt.precioso, tem: k => !!mt[k], dado: k => (G.hash(b.id, k, 77) % 10007) / 10007, yaw: Math.atan2(ez[0], ez[1]), ferido: Fa.ferido(b), o: [(b.x + b.w / 2) * T, G.Space.plinth(b).y0, (b.y + b.h / 2) * T] };
    form.els.forEach((e, i) => { const q = Object.assign({ id: 'f' + i, k: e.k, ala: e.ala || null, e }, caixa(e, c)); if (q.y1 > F.alto && e.k !== 'bandeira') F.alto = q.y1; F.els.push(q); });
    return F;
  }
  Fa.fora = function (b) {
    const form = formaDe(b), R = riscoDe(form); if (!R) return null; if (!form.els[0].palacio) return civil(b, form, R);
    const F = molde(b, form, R, 'fora'), c = form.L / 2, Hp = R.Hp;
    // ---- the faces: the wings' round about and onto the court, the podium's
    const C = R.C, B = R.B, perto = (x, a) => Math.abs(x - a) < 0.05; const wings = F.els.filter(q => q.ala).map(q => q.e.r);
    const nome = f => { const [x, z] = f.n, v = f.line; if (z < 0 && perto(v, B[1])) return 'fundo'; if (x < 0 && perto(v, B[0])) return 'esq'; if (x > 0 && perto(v, B[2])) return 'dir'; if (z > 0 && perto(v, B[3])) return f.a < c - 0.5 && f.b > c + 0.5 ? 'frente' : f.b <= c ? 'frente-esq' : 'frente-dir';
      return z > 0 ? 'patio-fundo' : z < 0 ? 'patio-frente' : x > 0 ? 'patio-esq' : 'patio-dir'; };
    for (const f of contorno(wings)) { let k = nome(f); for (let i = 2; F.lados[k]; i++) k = nome(f) + '-' + i; const V = F.lados[k] = face(f, c, Hp, F.H); V.lado = k; (k.startsWith('patio') ? F.patio : F.corpo).push(k); }
    liga(F.lados, [...F.corpo, ...F.patio]);
    { const p = R.podium, q = contorno([p]); for (const f of q) { const k = 'podio-' + (f.n[1] < 0 ? 'fundo' : f.n[1] > 0 ? 'frente' : f.n[0] < 0 ? 'esq' : 'dir'); const V = F.lados[k] = face(f, c, 0, Hp); V.lado = k; F.podio.push(k); } liga(F.lados, F.podio); }
    // (in order round, left to right for who walks about it: each the next one's neighbour)
    const ordena = a => { const out = [], fica = new Set(a); for (const k0 of a) { let k = k0; while (fica.has(k)) { fica.delete(k); out.push(k); k = F.lados[k].viz[1]; } } return out; }; F.corpo = ordena(F.corpo); F.patio = ordena(F.patio); F.podio = ordena(F.podio);
    F.volta = [...F.corpo, ...F.patio]; // (a line that goes all round is asked for once with these: its corners are mitred only between the faces of one call)
    // ---- the openings: the risk's own — the plan's —, each on the face it is cut in
    const pint = q => q.k === 'janelas' || q.k === 'porta';
    for (const w of R.walls) for (const o of w.ops || []) { const along = Math.abs(w.a[1] - w.b[1]) < 1e-6; const p = [o.p[0] - c, o.p[1] - c];
      for (const k of [...F.corpo, ...F.patio]) { const V = F.lados[k]; if ((V.n[1] !== 0) !== along) continue; const d = (V.o[0] - p[0]) * V.n[0] + (V.o[1] - p[1]) * V.n[1]; if (d < 0 || Math.abs(d - w.t / 2) > 0.12) continue; const u = (p[0] - V.o[0]) * V.u[0] + (p[1] - V.o[1]) * V.u[1]; if (Math.abs(u) > V.len / 2) continue;
        const y0 = (w.lv ? R.H0 : 0) + (o.sill || 0), v = { tipo: o.k === 'janela' ? 'janela' : o.k === 'vao' ? 'vao' : 'porta', u0: r3(u - o.w / 2), u1: r3(u + o.w / 2), y0: r3(y0), y1: r3(y0 + o.h), rua: !!o.rua, lv: w.lv || 0, visto: !!w.outer, pintada: false, id: null, fundo: o.k === 'janela' ? w.t / 2 : 0.1 };
        const e = F.els.find(q => pint(q) && DIRV[q.e.na][0] === V.n[0] && DIRV[q.e.na][1] === V.n[1] && Math.abs((q.x0 + q.x1) / 2 - (V.o[0] + V.u[0] * u)) < 0.12 && Math.abs((q.z0 + q.z1) / 2 - (V.o[1] + V.u[1] * u)) < 0.12 && Math.abs(q.y0 - Hp - y0) < 0.05); if (e && !w.outer) { v.id = e.id; v.visto = v.pintada = true; }
        V.vaos.push(v); break; } }
    for (const k in F.lados) F.lados[k].vaos.sort((a, q) => a.u0 - q.u0 || a.y0 - q.y0);
    pecas(F, R, c);
    for (const t of [...F.telhados, F.frontao]) { if (!t || t.quatro) continue; const x = t.ao === 'x'; for (const s of [-1, 1]) F.empenas.push({ de: t.id, n: x ? [s, 0] : [0, s], c: x ? [s > 0 ? t.x1 : t.x0, (t.z0 + t.z1) / 2] : [(t.x0 + t.x1) / 2, s > 0 ? t.z1 : t.z0], y: t.y0, w: r3(x ? t.z1 - t.z0 : t.x1 - t.x0), h: r3(t.y1 - t.y0), frontao: t === F.frontao }); }
    F.cornijas = F.els.filter(q => q.k === 'bloco' && perto(q.y0, R.eave) && wings.some(w => q.x0 + c <= w[0] && q.z0 + c <= w[1] && q.x1 + c >= w[2] && q.z1 + c >= w[3]));
    // (what lies on the columns, and the balustrades between them; the crests, the shields and the rest are in F.els)
    F.entablamentos = F.els.filter(q => q.k === 'bloco' && F.colunas.some(k => perto(q.y0, k.y + k.h) && k.x > q.x0 && k.x < q.x1 && k.z > q.z0 - 0.6 && k.z < q.z1 + 0.6)); F.parapeitos = F.els.filter(q => q.k === 'bloco' && !q.ala && !q.e.piso && !q.e.degrau && perto(q.y0, Hp) && q.y1 - q.y0 < 1.3 && Math.min(q.x1 - q.x0, q.z1 - q.z0) < 0.45 && Math.max(q.x1 - q.x0, q.z1 - q.z0) > 0.8);
    // (the bands painted round the wings and the podium go with the walls' dress)
    F.roupa.ids = ['roupa', ...F.els.filter(q => q.k === 'faixa' && [...wings, R.podium].some(w => q.e.r && w.every((v, i) => Math.abs(v - q.e.r[i]) < 0.12))).map(q => q.id)];
    // (what stands in the courts, by its pieces: the ones of the form on the same spot)
    const dono = r => F.els.filter(q => !q.ala && !q.e.degrau && !q.e.piso && !q.e.palacio && q.k !== 'faixa' && q.x0 + c > r[0] - 0.4 && q.x1 + c < r[2] + 0.4 && q.z0 + c > r[1] - 0.4 && q.z1 + c < r[3] + 0.4 && q.x1 - q.x0 < r[2] - r[0] + 0.9).map(q => q.id);
    const poe = (kind, r, h) => { if (kind !== 'torre') F.itens.push({ id: 'i' + F.itens.length, ids: dono(r), kind, x: r3((r[0] + r[2]) / 2 - c), y: Hp, z: r3((r[1] + r[3]) / 2 - c), ry: 0, w: r3(r[2] - r[0]), d: r3(r[3] - r[1]), h, it: {} }); };
    if (R.fonte) { const q = R.fonte; poe('fonte', [q.c[0] - q.r, q.c[1] - q.r, q.c[0] + q.r, q.c[1] + q.r], r3(q.y1 - Hp)); } for (const p of R.pieces || []) if (!p.inner) poe(p.k, p.r, p.h);
    F.quintal = { x0: r3(C[0] - c), x1: r3(C[2] - c), z0: r3(C[1] - c), z1: r3(C[3] - c), y: Hp }; F.honra = R.yard ? { x0: r3(R.yard[0] - c), x1: r3(R.yard[2] - c), z0: r3(R.yard[1] - c), z1: r3(R.yard[3] - c), y: Hp } : null;
    return F;
  };

  // ------------------------------ F of a temple, a library, the baths (D-1286) ------------------------------
  // (one block on its platform — the cella —, its columns, its roof, the precinct round it. The same names as a palace's where the thing is
  // the same — F.podio, F.colunas, F.degraus, F.escada, F.portais, F.telhados, F.frontao (the roof along the way in), F.empenas (its two
  // gables), F.entablamentos, F.parapeitos, F.torres, F.mastros, F.itens, F.quintal, F.roupa, F.els —, and its own:
  //   F.lados: 'cela-fundo', 'cela-esq', 'cela-dir', 'cela-frente' (the wall of the portal: the Greek's at the back of its porch, whose sides
  //     are 'anta-esq' and 'anta-dir', looking at each other), F.corpo their names round; the podium's 'podio-…'; the Egyptian court's walls,
  //     'muro-esq', 'muro-dir', 'muro-frente' out, 'patio-esq', 'patio-dir', 'patio-frente' in (F.muro, F.patio); the Aztec pyramid's,
  //     'nivel1-frente' …, F.niveis [{ y0, y1, s: half its side, lados }] from the foot up, F.podio the topmost's;
  //   a column's `papel`: 'peristilo', 'anta', 'portico', 'parede' (engaged on the cella), 'estaca' (the gallery's staves), 'patio';
  //   F.cela, F.estilobata { x0, x1, z0, z1, y }: the cella, what the columns stand round; F.arq the height of the columns' tops, F.cimo the
  //     walls'; F.cerca { ids } the Norse palisade, F.saia the gallery's skirt roof [{ id, p }], F.torre { ids, x, z, s, y0, y1, y2 } the tower
  //     and its spire, F.dragoes, F.crista the Aztec's crest, F.disco the gilded round. Pure)
  function civil(b, form, R) {
    const F = molde(b, form, R, fnDe(b, form)), c = form.L / 2, Hp = R.Hp, B = R.B, perto = (x, a) => Math.abs(x - a) < 0.05; const cx = r => ({ x0: r3(r[0] - c), x1: r3(r[2] - c), z0: r3(r[1] - c), z1: r3(r[3] - c) });
    const Hw = R.Hw, dir = f => (f.n[1] < 0 ? 'fundo' : f.n[1] > 0 ? 'frente' : f.n[0] < 0 ? 'esq' : 'dir'); const poe = (k, f, y, h) => { const V = F.lados[k] = face(f, c, y, h); V.lado = k; return k; };
    F.cela = Object.assign(cx(B), { y: Hp }); F.estilobata = Object.assign(cx(R.T || B), { y: Hp }); F.arq = r3(R.Hc || Hw); F.cimo = r3(Hw); F.muro = []; F.niveis = []; F.saia = []; F.dragoes = []; F.cerca = null; F.torre = null; F.crista = null; F.disco = null;
    // ---- the faces
    const gr = R.GR && R.vF !== undefined, t = R.t; for (const f of contorno([B])) { if (gr && f.n[1] > 0) { f.line = R.vF + t / 2; f.a = B[0] + t; f.b = B[2] - t; } F.corpo.push(poe('cela-' + dir(f), f, Hp, Hw)); }
    if (gr) { liga(F.lados, F.corpo.filter(k => k !== 'cela-frente')); const Q = F.lados['cela-frente']; Q.viz = ['anta-esq', 'anta-dir']; Q.cantos = [1, 1];
      F.antas = [poe('anta-esq', { n: [1, 0], line: B[0] + t, a: R.vF + t / 2, b: B[3] }, Hp, Hw), poe('anta-dir', { n: [-1, 0], line: B[2] - t, a: R.vF + t / 2, b: B[3] }, Hp, Hw)]; Object.assign(F.lados['anta-esq'], { viz: [null, 'cela-frente'], cantos: [0, 1] }); Object.assign(F.lados['anta-dir'], { viz: ['cela-frente', null], cantos: [1, 0] }); }
    else liga(F.lados, F.corpo);
    if (R.AZ) { const N = form.els.find(e => e.k === 'escalonada').niveis; N.forEach(([s, y0, y1], i) => { const nm = contorno([[c - s, c - s, c + s, c + s]]).map(f => poe('nivel' + (i + 1) + '-' + dir(f), f, y0, r3(y1 - y0))); liga(F.lados, nm); F.niveis.push({ y0, y1, s: r3(s), lados: nm }); F.podio = nm; }); }
    else { F.podio = contorno([R.podium]).map(f => poe('podio-' + dir(f), f, 0, Hp)); liga(F.lados, F.podio); }
    if (R.EG && R.yard) { const Y = R.yard, w = 0.3; F.muro = [poe('muro-esq', { n: [-1, 0], line: Y[0], a: Y[1], b: Y[3] }, Hp, R.Hy), poe('muro-frente', { n: [0, 1], line: Y[3], a: Y[0], b: Y[2] }, Hp, R.Hy), poe('muro-dir', { n: [1, 0], line: Y[2], a: Y[1], b: Y[3] }, Hp, R.Hy)]; liga(F.lados, F.muro);
      F.patio = [poe('patio-esq', { n: [1, 0], line: Y[0] + w, a: Y[1], b: Y[3] - w }, Hp, R.Hy), poe('patio-frente', { n: [0, -1], line: Y[3] - w, a: Y[0] + w, b: Y[2] - w }, Hp, R.Hy), poe('patio-dir', { n: [-1, 0], line: Y[2] - w, a: Y[1], b: Y[3] - w }, Hp, R.Hy)]; liga(F.lados, F.patio); }
    F.volta = F.corpo.slice();
    // ---- the openings: the plan's
    for (const w of R.walls) for (const o of w.ops || []) { const along = Math.abs(w.a[1] - w.b[1]) < 1e-6, p = [o.p[0] - c, o.p[1] - c];
      for (const k of [...F.corpo, ...F.muro, ...F.patio]) { const V = F.lados[k]; if ((V.n[1] !== 0) !== along) continue; const d = (V.o[0] - p[0]) * V.n[0] + (V.o[1] - p[1]) * V.n[1]; if (d < 0 || Math.abs(d - w.t / 2) > 0.12) continue; const u = (p[0] - V.o[0]) * V.u[0] + (p[1] - V.o[1]) * V.u[1]; if (Math.abs(u) > V.len / 2) continue;
        V.vaos.push({ tipo: o.k === 'janela' ? 'janela' : o.k === 'vao' ? 'vao' : 'porta', u0: r3(u - o.w / 2), u1: r3(u + o.w / 2), y0: r3(o.sill || 0), y1: r3((o.sill || 0) + o.h), rua: !!o.rua, lv: 0, visto: true, pintada: false, id: null, fundo: o.k === 'janela' ? (w.t || 0.3) / 2 : 0.1 }); } }
    for (const k in F.lados) F.lados[k].vaos.sort((a, q) => a.u0 - q.u0 || a.y0 - q.y0);
    // ---- the pieces, by what they are, and the temple's own
    pecas(F, R, c); if (!F.escada && R.treads.length) { const q = F.els.find(e => e.k === 'escada'), T = R.treads.map(r => cx(r.r)); F.escada = { x0: T[0].x0, x1: T[0].x1, z0: r3(R.stair[1] - c), z1: r3(R.stair[3] - c), h: Hp, ids: q ? [q.id] : [] }; F.degraus = R.treads.map((r, i) => Object.assign({ id: null, y: r.y }, T[i])); }
    const LINHA = l => (l.ante ? 'anta' : l.peri ? 'peristilo' : l.porch ? 'portico' : l.stave ? 'estaca' : 'patio'); const cols = F.els.filter(q => q.k === 'colunata'); for (const k of F.colunas) { const i = cols.findIndex(q => k.id.startsWith(q.id + '.')); k.papel = i < R.cols.length ? LINHA(R.cols[i]) : perto(k.x + c, B[0]) || perto(k.x + c, B[2]) ? 'parede' : R.annexes.some(a => a.fn === 'portico') ? 'portico' : 'patio'; }
    if (F.frontao) F.telhados.push(F.frontao); for (const q of F.telhados) { if (q.quatro) continue; const x = q.ao === 'x'; for (const s of [-1, 1]) F.empenas.push({ de: q.id, n: x ? [s, 0] : [0, s], c: x ? [s > 0 ? q.x1 : q.x0, (q.z0 + q.z1) / 2] : [(q.x0 + q.x1) / 2, s > 0 ? q.z1 : q.z0], y: q.y0, w: r3(x ? q.z1 - q.z0 : q.x1 - q.x0), h: r3(q.y1 - q.y0), frontao: !x && s > 0 }); }
    const top = Hp + Hw; F.entablamentos = F.els.filter(q => q.k === 'bloco' && R.Hc && perto(q.y0, Hp + R.Hc)); F.cornijas = F.els.filter(q => q.k === 'bloco' && perto(q.y0, top) && !q.e.crista && q.x1 - q.x0 > 3);
    F.parapeitos = F.els.filter(q => q.k === 'bloco' && !q.e.piso && !q.e.degrau && perto(q.y0, Hp) && q.y1 - q.y0 < 1.3 && Math.min(q.x1 - q.x0, q.z1 - q.z0) < 0.45 && Math.max(q.x1 - q.x0, q.z1 - q.z0) > 0.8);
    for (const q of F.els) { const e = q.e; if (e.k === 'dragao') F.dragoes.push({ id: q.id, x: r3(e.p[0] - c), y: e.p[2], z: r3(e.p[1] - c), dir: e.dir }); else if (e.k === 'disco') F.disco = { id: q.id, x: r3(e.u - c), y: e.y, z: r3(e.v - c), r: e.r }; else if (e.crista) F.crista = q; else if (e.k === 'pano' && e.mat === 'shingle') F.saia.push({ id: q.id, p: e.p.map(p => [r3(p[0] - c), p[2], r3(p[1] - c)]) }); }
    if (R.NO) { const cerca = F.els.filter(q => q.k === 'tora' || (q.k === 'piramide' && q.e.fino) || (q.k === 'pano' && q.e.mat !== 'shingle')); F.cerca = { ids: cerca.map(q => q.id) }; const p = F.els.find(q => q.k === 'piramide' && !q.e.fino), q = p && F.els.find(e => e.k === 'bloco' && perto(e.y1, p.y0)); if (q) F.torre = { ids: [q.id, p.id], x: r3((q.x0 + q.x1) / 2), z: r3((q.z0 + q.z1) / 2), s: r3((q.x1 - q.x0) / 2), y0: q.y0, y1: q.y1, y2: p.y1 }; }
    F.roupa.ids = ['roupa', ...F.els.filter(q => q.k === 'faixa').map(q => q.id)]; // (the bands painted round the platform, the walls and what lies on the columns)
    // ---- what stands in the precinct: the altars, the trees, the statues, the stones
    const dono = r => F.els.filter(q => !q.e.degrau && !q.e.piso && !q.e.risco && q.k !== 'faixa' && q.x0 + c > r[0] - 0.4 && q.x1 + c < r[2] + 0.4 && q.z0 + c > r[1] - 0.4 && q.z1 + c < r[3] + 0.4 && q.x1 - q.x0 < r[2] - r[0] + 0.9).map(q => q.id);
    const item = (kind, r, h) => F.itens.push({ id: 'i' + F.itens.length, ids: dono(r), kind, x: r3((r[0] + r[2]) / 2 - c), y: Hp, z: r3((r[1] + r[3]) / 2 - c), ry: 0, w: r3(r[2] - r[0]), d: r3(r[3] - r[1]), h, it: {} });
    for (const p of R.pieces || []) if (!p.inner && p.k !== 'torre' && p.k !== 'coluna' && p.k !== 'papiro') item(p.k, p.r, p.h); for (const f of R.fires || []) item('altar', f.pe, f.h);
    F.quintal = R.yard ? Object.assign(cx(R.yard), { y: Hp }) : null; F.honra = null;
    return F;
  }

  // ------------------------------ the recipe run ------------------------------
  // (two works: what is always there, and the leaves — gone while the inside, which turns its own, is drawn)
  // (the second level: the recipe asked again with F.longe — it may leave the small things out, and must take the same pieces —, and the
  // kit's sections thinner by themselves: what a section loses is less than Fa.FINO from its line, a lathe has fewer sides)
  Fa.FINO = 0.03;
  const afina = (p, tol) => { const fica = (a, b) => { let k = -1, m = tol; const dx = p[b][0] - p[a][0], dy = p[b][1] - p[a][1], l = Math.hypot(dx, dy); for (let i = a + 1; i < b; i++) { const x = p[i][0] - p[a][0], y = p[i][1] - p[a][1], d = l > 1e-6 ? Math.abs(x * dy - y * dx) / l : Math.hypot(x, y); if (d > m) { m = d; k = i; } } return k < 0 ? [p[b]] : fica(a, k).concat(fica(k, b)); }; return p.length < 3 ? p : [p[0], ...fica(0, p.length - 1)]; };
  function longe(K, povo) {
    const linha = K.linha, moldura = K.moldura, torno = K.torno, varre = K.varre;
    K.linha = (nome, q) => { q = q || {}; const T = q.perfil && G.Nobre3D.trim(povo, nome); if (!T) return linha(nome, q); return linha(nome, Object.assign({}, q, { perfil: afina(typeof q.perfil === 'string' ? Sa.perfil(q.perfil, q.h || T.h, q.sai || 0.1) : q.perfil, Fa.FINO) })); };
    K.torno = (p, q) => torno(afina(p, Fa.FINO), Object.assign({}, q, { n: Math.max(8, Math.round(((q && q.n) || 28) * 0.4)) })); K.varre = (p, c, q) => varre(afina(p, Fa.FINO), c, q);
    K.moldura = (f, v, q) => { q = q || {}; if (q.perfil) return moldura(f, v, Object.assign({}, q, { perfil: afina(q.perfil, Fa.FINO) })); const T = G.Nobre3D.trim(povo, q.trim || 'batente'), w = q.w || (T ? T.h : 0.2), sai = q.sai === undefined ? 0.07 : q.sai; return moldura(f, v, Object.assign({}, q, { perfil: [[0, -0.006, 0.004], [sai, 0, 0.02], [sai, w, 0.99], [0, w, 1]] })); };
  }
  // (o.F: the outside already told)
  Fa.comeca = function (b, o) {
    o = Object.assign({ tom: Fa.tom(b) }, o); const fn = Fa.fn(b), rec = fn && Sa.receita(Sa.povoDe(b), fn), F = rec && (o.F || Fa.fora(b)); if (!F) return null;
    const a = Sa.obra(F.povo, F, o), f = Sa.obra(F.povo, F, o); const K = a.K; K.toma = it => { if (it) for (const id of Array.isArray(it) ? it.flatMap(q => q.ids || [q.id]) : it.ids || [it.id]) if (id) a.toma.add(id); return true; };
    K.folha = (nome, q) => f.K.modelo(nome, q); K.fecha = (p, ry, w, h, q) => f.K.fecha(p, ry, w, h, q); K.folhas = f.K;
    // (a fire that stands outside, in a bowl the recipe drew — p: the middle of its rim; r: the bowl's radius; alto: how high it burns —: Fa.arde says when)
    a.fogos = []; K.fogo = (p, q) => { q = q || {}; a.fogos.push({ p: [p[0], p[1], p[2]], r: q.r || 0.3, alto: q.alto || 0.8 }); return true; };
    // (a facing goes on to its neighbour's round a corner that comes out, its own end closing it: the kit's were made for a room, whose corners all go in)
    const parede = K.parede; K.parede = (l, q) => { q = q || {}; const V = typeof l === 'string' ? F.lados[l] : l, sai = q.sai === undefined ? 0.02 : q.sai; if (!V || q.trim || sai < 0.006) return parede(l, q); if (q.u1 !== undefined || V.cantos[1] !== -1 || !V.viz[1]) return parede(l, q); return parede(l, Object.assign({}, q, { u1: V.len / 2 + sai, quina: true })); };
    F.longe = (o.lod | 0) > 0; if (F.longe) { longe(K, F.povo); longe(f.K, F.povo); } rec(F, K); return { F, obras: [a, f], toma: a.toma };
  };
  // (what the chunk leaves out: the form's pieces by their place in its list, a colonnade's columns one by one; the walls' dress)
  function tira(F, toma) {
    if (!toma.size) return { chave: '', els: null, nua: false }; const m = new Map(); F.form.els.forEach((e, i) => { if (toma.has('f' + i)) m.set(e, true); else if (e.k === 'colunata') { const fica = e.pts.filter((p, j) => !toma.has('f' + i + '.' + j)); if (fica.length < e.pts.length) m.set(e, fica.length ? Object.assign({}, e, { pts: fica }) : true); } });
    const chave = [...toma].filter(k => k === 'roupa' || k[0] === 'f').sort().join(','); return { chave, els: m, nua: toma.has('roupa') };
  }

  // ------------------------------ what the town's chunk asks (build3d.js) ------------------------------
  // (pede: the building → what its chunk is to leave out; feito: what the picture there is now leaves out)
  let pede = new Map(), feito = new Map(), vez = 0;
  // (in the chunk's signature: another thing to leave out, the chunk drawn again; 0 with nothing, the signature as before. vez: after all was
  // given back no picture is known, and the same pieces taken again must draw it anew)
  Fa.codigo = b => { const q = pede.get(b.id); if (!q || !q.chave) return 0; if (!q.cod) { let h = 7 + vez; for (let i = 0; i < q.chave.length; i++) h = (h * 31 + q.chave.charCodeAt(i)) | 0; q.cod = h || 1; } return q.cod; };
  Fa.nua = b => { const q = pede.get(b.id); return !!(q && q.nua); }; // (the walls without their plain dress)
  // (the form's own rule of what the shell draws, and what the recipe takes over it: one function for the same two, so the kept form stays)
  Fa.skip = function (b, form, base) { const q = pede.get(b.id); if (!q || !q.els || q.form !== form) return base; if (q.base !== base) { q.base = base; q.f = e => { const t = q.els.get(e); return t === true ? true : t || base(e); }; q.f.chave = q.chave; } return q.f; };
  // (the chunk drawn: the front made for that picture goes in, and the one it was made without goes out — in this same call)
  Fa.desenhou = function (b) { const q = pede.get(b.id), k = q ? q.chave : ''; feito.set(b.id, k); const o = VIDA.get(b.id); if (o) encaixa(o); };

  // ------------------------------ the life ------------------------------
  const VIDA = new Map(); // (building's id → { b, atual, novo, sai, erro })
  let passo = 0, perto = []; const TR = () => (G.Realm && G.Realm.three && G.Realm.three()) || null;
  const larga = s => { if (!s) return; for (const ob of s.obras) ob.larga(); };
  const nobre = b => !Fa.off && !!(G.Nobre3D && G.Nobre3D.on() && Sa && Fa.tem(b) && Sa.receita(Sa.povoDe(b), Fa.fn(b)));
  Fa.veste = nobre; // (is a building's outside its people's art: its doors' leaves too — Sala3D)
  const mostra = (s, k) => { if (s) for (const ob of s.obras) if (ob.grp) ob.grp.visible = k; };
  // (what the picture of the chunk agrees with goes in; the old one out)
  function encaixa(o) {
    const k = feito.get(o.b.id);
    if (o.novo && o.novo.inteira && k === o.novo.tira.chave) { larga(o.atual); o.atual = o.novo; o.novo = null; for (const ob of o.atual.obras) if (ob.grp) G.Realm.scene().add(ob.grp); mostra(o.atual, true); vivo(o); }
    if (o.sai && k === '') fora(o);
  }
  function fora(o) { larga(o.atual); larga(o.novo); VIDA.delete(o.b.id); pede.delete(o.b.id); }
  // (a slice of the new one: its outside told, the recipe asked, then its work. One that is whole and waits for its chunk is never here —
  // deve —: what the chunk leaves out was told by it, and thrown away it would leave a hole where the plain pieces were; it goes in, and is
  // made again then: L-2541)
  function faz(o) {
    const sig = sigDe(o); let bom = false;
    if (o.novo && o.novo.sig !== sig) { larga(o.novo); o.novo = null; if (o.erro === sig || (o.atual && o.atual.sig === sig)) return; }
    G.tryRun('Fachada3D', () => {
      if (!o.novo) { const F = Fa.fora(o.b); bom = true; if (F) o.novo = { sig, F, obras: [], inteira: false }; else o.erro = sig; return; }
      if (!o.novo.obras.length) { const s = Fa.comeca(o.b, { F: o.novo.F, sombra: (m, cast) => { m.castShadow = cast; m.receiveShadow = true; }, lod: o.nivel }); bom = true; if (s) o.novo = Object.assign(s, { sig, inteira: false }); else { o.novo = null; o.erro = sig; } return; }
      const s = o.novo, ms = Fa.FATIA * ((G.Realm && G.Realm.folga) || 1); if (!s.obras[0].anda(ms) || !s.obras[1].anda(ms)) { bom = true; return; }
      s.tira = tira(s.F, s.toma); s.tira.form = s.F.form; s.inteira = true; mostra(s, false); pede.set(o.b.id, s.tira); bom = true; });
    if (!bom) { larga(o.novo); o.novo = null; o.erro = sig; } // (counted by tryRun; the front as it was, not tried again until something changes)
    else if (o.novo && o.novo.inteira) { if (!o.novo.tira.chave && !feito.has(o.b.id)) feito.set(o.b.id, ''); encaixa(o); }
  }
  const sigDe = o => Sa.sigOf(o.b) + '|' + G.Build3D.formSide(o.b, G.Build3D.shellOf(o.b)) + '|' + o.b.w + '|' + o.nivel + '|' + Fa.ferido(o.b);
  const deve = o => { const sig = sigDe(o); if (o.novo && o.novo.inteira) return false; if (o.erro === sig) return false; if (o.novo) return true; return !o.atual || o.atual.sig !== sig; };
  function vivo(o) { const s = o.atual; if (!s) return; if (s.obras[1].grp) s.obras[1].grp.visible = !(G.Build3D.isOpen(o.b.id) && Sa.penduradas(o.b.id)); } // (shut until the inside's own hang on their hinges)
  // ------------------------------ the fires by the door ------------------------------
  // (a bowl the recipe stood by the flight burns as the hall's brazier of state does — the wood the people has, G.Atmos.luzPeca — in the dark
  // hours, with someone awake in the palace to feed it, G.Atmos.lit: D-1285. Fa.flames: the ones burning now, in the world, for FX3D)
  Fa.flames = []; Fa.ESCURO = 0.22;
  Fa.arde = b => { const A = G.Atmos; return !!(A && G.Render && G.Render.nightness() > Fa.ESCURO && (A.lit(b) || A.guarda(b)) && A.luzPeca(b, 'braseiro-estado')); };
  function fogos() {
    Fa.flames.length = 0; for (const o of VIDA.values()) { const s = o.atual, L = s ? s.obras[0].fogos : null; if (!L || !L.length || !Fa.arde(o.b)) continue; const F = s.F, c = Math.cos(F.yaw), n = Math.sin(F.yaw);
      L.forEach((q, i) => Fa.flames.push({ key: 'e' + o.b.id + ':' + i, seed: o.b.id * 7 + i, x: F.o[0] + q.p[0] * c + q.p[2] * n, y: F.o[1] + q.p[1], z: F.o[2] - q.p[0] * n + q.p[2] * c, lt: { r: q.r, w: q.r * 2, d: q.r * 2, ry: 0, n: 10, alto: q.alto } })); }
  }
  // (has the building's chunk its near picture: without one its far figure stands there, the building whole in it — a front beside it would be
  // the same palace twice. While it has one a front left behind waits for it, however late it is drawn — by the world's clock it went after
  // four seconds, and a chunk slower than that was left with holes: L-2542)
  const QUADRA = 16; const temQuadra = b => !G.Realm.nearAt || G.Realm.nearAt(Math.floor(b.x / QUADRA), Math.floor(b.y / QUADRA));
  Fa.tick = function (rdt, focus, cheio) {
    Fa.flames.length = 0; const R3 = G.Realm; if (!TR() || !focus || !Sa || !G.Nobre3D || (!VIDA.size && (Fa.off || !G.Nobre3D.on()))) return;
    const S = G.S, T = G.Space.TILE, cam = R3.camera && R3.camera(); const X = cam ? cam.position.x : focus.X, Z = cam ? cam.position.z : focus.Z; const dist = b => Math.hypot(Math.max(b.x * T - X, 0, X - (b.x + b.w) * T), Math.max(b.y * T - Z, 0, Z - (b.y + b.h) * T));
    passo -= rdt || 0; if (passo <= 0) { passo = Fa.OLHA; perto = []; for (const b of S.buildings.values()) { if (b.w < 4 || !b.built) continue; const d = dist(b); if (d < (VIDA.has(b.id) && !VIDA.get(b.id).sai ? Fa.LONGE : Fa.PERTO) && nobre(b)) perto.push([d - (VIDA.has(b.id) ? 6 : 0), b]); }
      perto.sort((p, q) => p[0] - q[0] || p[1].id - q[1].id); perto = perto.slice(0, Fa.MAX).map(q => q[1]); }
    perto = perto.filter(b => b.built && S.buildings.get(b.id) === b);
    // (the ones left behind: the chunk whole first, and then gone — at once where there is no near picture to wait for)
    for (const o of [...VIDA.values()]) { const b = S.buildings.get(o.b.id); if (b !== o.b || !b.built) { fora(o); feito.delete(o.b.id); continue; }
      const quadra = temQuadra(b); if (perto.includes(b) && nobre(b) && quadra) { if (o.sai) { o.sai = 0; if (o.atual) pede.set(b.id, o.atual.tira); } continue; }
      if (!o.sai) { o.sai = 1; larga(o.novo); o.novo = null; pede.delete(b.id); } if (!quadra) feito.delete(b.id); if (!quadra || !o.atual || feito.get(b.id) === '') fora(o); }
    let feitoJa = !!cheio;
    for (const b of perto) { if (!nobre(b) || !temQuadra(b)) continue; let o = VIDA.get(b.id); const pronto = G.Nobre3D.want(Sa.povoDe(b)); if (!o) { if (!pronto) continue; VIDA.set(b.id, o = { b, atual: null, novo: null, sai: 0, erro: null, nivel: 1 }); }
      const d = dist(b); if (d < Fa.NIVEL[0]) o.nivel = 0; else if (d > Fa.NIVEL[1]) o.nivel = 1;
      if (pronto && !feitoJa && deve(o)) { faz(o); feitoJa = true; } vivo(o); if (o.atual) for (const ob of o.atual.obras) ob.quadro(rdt || 0, o.nivel === 0); }
    fogos();
  };
  // (from inside a room, the front of another building only where one of its openings lets the eye see that lot: L-2682)
  if (G.Realm && G.Realm.fora) G.Realm.fora(() => { const L = [], T = G.Space.TILE, m = 4; for (const o of VIDA.values()) if (o.atual && !G.Realm.naCasa(o.b) && !G.Realm.vista(o.b.x * T - m, -200, o.b.y * T - m, (o.b.x + o.b.w) * T + m, 900, (o.b.y + o.b.h) * T + m)) for (const ob of o.atual.obras) if (ob.grp) L.push(ob.grp); return L; });
  // (all of it given back at once: another world, the god's view, the insides thrown away — the chunks are drawn again whole by their signature)
  Fa.clear = function () { for (const o of [...VIDA.values()]) fora(o); VIDA.clear(); Fa.flames.length = 0; pede = new Map(); feito = new Map(); vez++; passo = 0; perto = []; };
  // (is a front being made, or waiting for its chunk — for who waits to look: the studio, the proofs)
  Fa.busy = () => { for (const b of perto) if (nobre(b) && temQuadra(b)) { const o = VIDA.get(b.id); if (!o) return true; if (o.novo || deve(o)) return true; } for (const o of VIDA.values()) if (o.sai) return true; return false; };
  // (is this building's front whole and in its place — or has it none to make —: for who waits behind the dark, the tour)
  Fa.pronta = b => { if (!TR() || !nobre(b)) return true; const o = VIDA.get(b.id); if (!o) return false; return o.erro === sigDe(o) || (!!o.atual && !o.novo && !o.sai && !deve(o)); };
  Fa.info = () => [...VIDA.values()].map(o => ({ id: o.b.id, povo: Sa.povoDe(o.b), nivel: o.nivel, mostra: !!o.atual, falta_fazer: o.novo ? o.novo.obras.reduce((a, q) => a + q.fila.length, 0) + (o.novo.inteira ? 0 : 1) : 0, espera: !!(o.novo && o.novo.inteira), erro: o.erro, sai: o.sai, chave: o.atual ? o.atual.tira.chave : null, tri: o.atual ? Math.round(o.atual.obras.reduce((a, q) => a + q.custo.tri, 0)) : 0, chamadas: o.atual ? o.atual.obras.reduce((a, q) => a + q.custo.chamadas, 0) : 0, falta: o.atual ? [...o.atual.obras[0].falta, ...o.atual.obras[1].falta] : [], fatia: o.atual ? Math.max(...o.atual.obras.map(q => q.fatia)) : 0 }));
  G.worldHooks.push(() => Fa.clear());
})(window.G);
