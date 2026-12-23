'use strict';
// ============================================================
//  FILA3D: the one queue of what is made in slices (guard 852).
//  A mould of a face, a picture in blocks, a noise, a sheet painted
//  again: each used to take its own few milliseconds of every frame,
//  and ten of them at once were a frame lost. Whoever has work that
//  can wait gives it here, cut in steps; a frame gives them TWO
//  milliseconds, for all — the moulds near the eye first, then
//  nature's, then the packs; and among the like, what is near and in
//  sight first (planos/gente-e-bichos-contrato.md §4.9).
//    G.Fila.pede(nome, { prio, perto, passo })
//  passo(ms): works no longer than ms and answers true when it has
//  finished. A name is one work: asked again, the last one counts.
//  prio: 'molde' | 'natureza' | 'pacote' (or 0, 1, 2); perto: metres
//  from the eye, or a place [X, Y, Z] of the drawing, or a function
//  that answers one or the other.
//  Also: ms — the slice a work was promised where it cut itself
//  before it came here (the inside of a house, 4; a noble room, 3,5):
//  a frame gives the longest promise among those waiting, once, never
//  their sum —; pagina: true for what is the page's (a pack, a noise)
//  and outlives the world.
//  Only seen: the world is never made here.
// ============================================================
(function (G) {
  const Fl = G.Fila = {};
  const PRIO = Fl.PRIO = { molde: 0, natureza: 1, pacote: 2 };
  Fl.MS = 2; // (milliseconds a frame, for all; behind the dark of a passage, times Realm.folga — D-1306)
  const DIVIDA = 4; // (a step that could not stop in time is paid by the next frames, four of them at the most)
  const L = new Map(), HIST = new Map(); let ordem = 0, divida = 0; const agora = () => performance.now();
  Fl.usado = 0; Fl.pior = 0; // (what the last frame gave; the longest frame since the measures began)
  Fl.pede = function (nome, o) {
    if (!nome || !o || typeof o.passo !== 'function') return false; const e = L.get(nome); const p = typeof o.prio === 'string' ? PRIO[o.prio] : o.prio;
    L.set(nome, { nome, prio: p >= 0 ? p : 1, perto: o.perto, passo: o.passo, ms: o.ms || 0, pagina: !!o.pagina, n: e ? e.n : ordem++, t: e ? e.t : 0, d: 0 }); return true;
  };
  Fl.tira = nome => L.delete(nome); Fl.tem = nome => L.has(nome); Fl.espera = () => [...L.keys()];
  // how far a work is from the eye, in metres: behind it, out of the picture or shown by no opening of the room the eye is in, three times as far
  // and ten more
  const FORA = d => d * 3 + 10;
  function longe(e, cam) {
    let q = e.perto; if (typeof q === 'function') q = q(); if (q === undefined || q === null) return 50; if (typeof q === 'number') return q === q ? q : 50;
    if (!cam) return 50; const c = cam.position, x = q[0] - c.x, y = q[1] - c.y, z = q[2] - c.z, d = Math.hypot(x, y, z); if (d < 2) return d;
    const m = cam.matrixWorld.elements; const f = -(x * m[8] + y * m[9] + z * m[10]) / d; // (the cosine of the way to it with the way the eye looks)
    if (f < Math.cos(((cam.fov || 60) * Math.max(1, cam.aspect || 1) * 0.5 + 8) * Math.PI / 180)) return FORA(d);
    return G.Realm && G.Realm.vista && !G.Realm.vista(q[0] - 1, q[1] - 1, q[2] - 1, q[0] + 1, q[1] + 1, q[2] + 1) ? FORA(d) : d;
  }
  // a frame of it (Realm.frame calls it once): dt, the seconds since the last — who waits long comes nearer, two metres a second, so that
  // the far ones are never left for good
  Fl.quadro = function (folga, dt) {
    Fl.usado = 0; if (!L.size) { divida = 0; return 0; }
    const cam = G.Realm && G.Realm.camera ? G.Realm.camera() : null, T = []; let ms = Fl.MS;
    for (const e of L.values()) { e.t += dt > 0 ? Math.min(dt, 0.25) : 1 / 60; if (e.ms > ms) ms = e.ms; e.d = longe(e, cam) - e.t * 2; T.push(e); }
    const k = folga > 0 ? folga : 1; ms = ms * k; if (divida > 0) { divida -= ms; if (divida > 0) return 0; ms = -divida; divida = 0; }
    T.sort((a, b) => a.prio - b.prio || a.d - b.d || a.n - b.n);
    const t0 = agora(); let t = t0;
    for (const e of T) {
      const resta = ms - (t - t0); if (resta < 0.05 && t !== t0) break; if (L.get(e.nome) !== e) continue; // (taken out, or asked anew, by the one before it)
      let fim = false; try { fim = e.passo(e.ms ? Math.min(resta, e.ms * k) : Math.min(resta, Fl.MS * k)); } catch (err) { fim = true; falhou(e.nome, err); }
      const u = agora(), g = u - t; t = u; let h = HIST.get(e.nome); if (!h) HIST.set(e.nome, h = { ms: 0, passos: 0, pior: 0, prontos: 0 }); h.ms += g; h.passos++; if (g > h.pior) h.pior = g;
      if (fim === true) { h.prontos++; if (L.get(e.nome) === e) L.delete(e.nome); }
    }
    Fl.usado = t - t0; if (Fl.usado > Fl.pior) Fl.pior = Fl.usado; divida = Math.min(Fl.usado - ms, Fl.MS * k * DIVIDA); return Fl.usado;
  };
  // (a work that breaks is dropped and counted as a module's error is — never tried again sixty times a second)
  function falhou(nome, err) { const k = 'Fila ' + nome.split(':')[0]; G.modErr[k] = (G.modErr[k] || 0) + 1; console.error('[' + k + ']', err); }
  // what each work took: [[name, ms in all, steps, the longest], …], the dearest first
  Fl.medidas = () => [...HIST].map(([k, h]) => [k, +h.ms.toFixed(2), h.passos, +h.pior.toFixed(2)]).sort((a, b) => b[1] - a[1]);
  // (for the verifier: who waits for longer than so many seconds — a work nobody finishes is a forgotten one)
  Fl.velhos = s => [...L.values()].filter(e => e.t > s && !e.pagina).map(e => e.nome);
  Fl.zera = () => { HIST.clear(); Fl.pior = 0; };
  Fl.limpa = tudo => { for (const [k, e] of L) if (tudo || !e.pagina) L.delete(k); divida = 0; };
  if (G.worldHooks) G.worldHooks.push(() => Fl.limpa(false)); // (another world: what was the last one's is nobody's)
})(window.G);
