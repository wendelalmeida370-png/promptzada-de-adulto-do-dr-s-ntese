// postos-amostra: uma planta de amostra de cada tipo de prédio, em cada povo e em cada degrau, pelo registro que o jogo daria a um
// prédio novo — para as provas que medem todos os tipos (qa/postos.js, qa/padrao.js), sem mundo nenhum.
//   const A = require('./postos-amostra.js')(G);
//   A.POVOS, A.TIPOS, A.degraus(tipo) → [{ n, id, k }], A.vale(tipo, povo, n)
//   A.faz(tipo, povo, n, { id, s, o, w, q, e }) → { b, p, ms, fam }     a planta (p.ok diz se se armou)
//   A.cada(fn, { tipos, povos }) — fn(tipo, povo, degrau) de cada combinação que o jogo ergue
module.exports = function (G) {
  const In = G.Interiors, Es = G.Escala;
  const POVOS = ['romano', 'grego', 'egipcio', 'asteca', 'nordico', 'classico'];
  const TIPOS = Object.keys(In.TYPES);
  const degraus = t => { const out = []; for (const st of Es.steps(t) || []) if (!out.some(q => q.n === st.n)) out.push({ n: st.n, id: st.id, familia: st.familia, legado: st.legado, k: out.length }); return out.sort((a, b) => a.n - b.n).map((q, k) => Object.assign(q, { k })); };
  const vale = (t, c, n) => !!In.TYPES[t] && (In.sizeOk(t, c, n) || (G.Forma.has(t, c) && G.Forma.has(t, c, n)));
  let next = 51001; const cpu = () => { const u = process.cpuUsage(); return (u.user + u.system) / 1000; };
  function faz(t, c, n, x) {
    x = x || {}; const T = In.TYPES[t]; const st = degraus(t).find(q => q.n === n) || {};
    const b = { id: x.id || (next += 1017), type: t, x: 10, y: 10, w: n, h: n, built: 1, style: c, set: 0 };
    const rec = { v: In.REC_V, f: '', r: 0, t, u: T.use, s: x.s || 'S', o: x.o || 0, c, e: x.e === undefined ? 3 : x.e, k: 'ae', cl: c === 'egipcio' ? 'q' : 't', fl: 0, d: 1, w: x.w === undefined ? (st.familia ? 2 : 1) : x.w, pw: 0, n, h: [], m: 0, fx: [], dr: {}, hh: 0, nm: 0, vz: 0, ab: 0 };
    if (x.q !== undefined) rec.q = x.q;
    const ok = In.familiesFor(rec).ok; const L = T.prefer ? T.prefer(rec, ok) : ok; rec.f = (L && L[0]) || ok[0] || (T.fams || [])[0] || ''; b.ip = rec;
    const t0 = cpu(); const p = In.make(b, rec); return { b, p, ms: cpu() - t0, fam: rec.f, t, c, n };
  }
  const cada = (fn, w) => { for (const t of (w && w.tipos) || TIPOS) for (const g of degraus(t)) for (const c of (w && w.povos) || POVOS) if (vale(t, c, g.n)) fn(t, c, g); };
  return { POVOS, TIPOS, degraus, vale, faz, cada };
};
