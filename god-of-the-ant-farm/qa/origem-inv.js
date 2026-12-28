// origem-inv: as regras do verificador para a origem das coisas (a parte 20h; D-440, D-441 a D-447) — carregado depois do
// qa/qa.js (QA.more), juntado a ele pelo qa/junta-inv.js. Lê os campos do mundo direto (S.orig, o livro-razão, as mochilas, as
// casas, os armazéns): um erro do próprio G.Origem não fica escondido pelo código que ele confere. O sistema «origem»:
//   · cada divisão (S.orig.p) guarda partes conhecidas do seu bem (o cereal de cada campo, o peixe, a carne…; o bronze, o ferro, a
//     pedra das ferramentas e das armas), cada uma uma contagem finita acima de zero (S2);
//   · **a divisão de cada armazém soma a contagem**: o que as partes de um armazém de povo dizem é o que ele tem, sempre que a
//     contagem não mudou desde que as partes foram feitas (S1);
//   · **nenhuma coisa de um material que o povo nunca teve**: o bronze, o ferro, o couro, o ouro de uma coisa na mochila, na casa,
//     ou das ferramentas e armas de um armazém, entrou no povo (S.orig.had: o livro sabe) (S2); e o kit que se desenha também (S2);
//   · **o livro sabe de onde vem**: o minério, o cobre, o estanho, a prata e o ouro nascem só da mina (ou da veia de uma caverna) — nada
//     feito do nada com outro código —, ou voltam: o tesouro velho de uma caverna, o que um bando levou (nunca mais do que ele tinha) e
//     o ouro de uma chuva debaixo de uma obra (só onde choveu) (T-2550, T-2552); as ferramentas e as armas de metal nascem só da fornada da forja que gastou o seu metal (o
//     estanho da liga no bronze), ou voltam de uma coisa feita delas (S2);
//   · as armas e as ferramentas de origem desconhecida (que nada no mundo de agora faz) (S3);
//   · **as fibras e o pano** (I-2, a frente V; D-1060 a D-1064): o linho e o algodão nascem só da colheita (S2); o tecido, só da
//     fornada do tear que gastou a sua fibra, ou volta de uma coisa feita dele (S2); o pano de uma fibra num armazém é de um povo
//     que a teve (S2); o linhal está na beira da água doce e o algodoal no chão quente (S3); o que a roupa e a vela dizem do pano de
//     um povo é uma fibra de que ele teve o pano — nunca a de um campo verde nem a de um tear vazio (S2; L-2304) —, e cada
//     pessoa veste o do seu povo: a fibra do registro do dia, nenhuma onde o povo não tece (S3).
(function () {
  if (!window.QA || !QA.more) return;
  const fin = x => typeof x === 'number' && isFinite(x);
  const EPS = 1e-4;
  const ORE = { minerio: 1, cobre: 1, estanho: 1, prata: 1, ouro: 1 };
  const ORE_OK = { mina: 1, desfeito: 1, teste: 1 };
  // (the one find that is no mine's: what an old people left in a cave when the world was made — a green bronze sword, an idol of gold —,
  // each treasure once, on its own day, and no more than it holds: T-2550)
  const doCave = (k, n, day) => { const C = G.Caves, T = C && C.TREASURE; if (!T) return false;
    for (const cv of C.all()) for (const t of cv.treasures || []) { const d = t.found && T[t.kind]; if (d && d.good === k && Math.abs(t.found - day) < 1.01 && n <= d.n + EPS) return true; }
    return false; };
  // (and two that come back, T-2552: what a band of the caves took — 'resgate', no more than the bands hold, with the tombs they may open, and what the ledger shows them taking
  // since the last look —, and the gold of a rain found under a new wall — only where it fell: its rain still runs, or the chronicle told of it that day)
  const guardado = () => { const h = {}, put = (k, n) => { if (n > 0) h[k] = (h[k] || 0) + n; }; if (G.Caves) for (const cv of G.Caves.all()) { const b = cv.bandits; if (b) for (const k in b.loot) put(k, b.loot[k]); for (const t of cv.tombs || []) if (!t.robbed) { put('ouro', (t.gold || 0) - (t.jo || 0)); put('joias', t.jo || 0); } } return h; };
  const choveu = (s, day) => !!(s.gifts && s.gifts.rains.some(r => r.found > 0)) || (s.history || []).some(h => h.ic === 'gold' && Math.abs(day - h.d) < 1.01);
  const METAL_GOOD = { armas: 1, ferramentas: 1 };
  const FIELD = { linho: 1, algodao: 1 }, FIELD_OK = { colheita: 1, desfeito: 1, teste: 1 }, FIBRE = ['la', 'linho', 'algodao'], GROWS = { flax: 'linho', cotton: 'algodao' };
  let seenN = 0, seenS = null, seenH = {}; // (the ledger's count at the last look, and what the bands held then)
  QA.more.push(function (add, s) {
    const O = G.Origem, It = G.Itens; if (!O || !It) return;
    const o = s.orig; if (!o) return;
    const D = G.Depot;
    // (the parts: known, finite, above zero)
    for (const ref in o.p || {}) {
      const h = o.p[ref]; if (!h || typeof h !== 'object') { add('origem', 2, `${ref}: a divisão não é um objeto`); continue; }
      for (const k in h) {
        if (!O.KEPT[k]) { add('origem', 2, `${ref}: divisão de um bem que não se divide (${k})`); continue; }
        for (const t in h[k]) { const n = h[k][t]; if (!O.KEPT[k][t]) add('origem', 2, `${ref}: parte desconhecida «${t}» de ${k}`); else if (!fin(n) || n <= 0) add('origem', 2, `${ref}: ${k}.${t} = ${n}`); }
      }
    }
    // (each people's store: the parts add up to what it has — when the count has not changed since they were made)
    const T = o.t || {};
    for (const f of s.factions.values()) for (const k in O.KEPT) {
      const ref = 'f:' + f.id; const t = T[ref + '|' + k]; const now = f.stock[k] || 0;
      if (t === undefined || Math.abs(now - t) > 1e-6) continue;
      const p = (o.p[ref] && o.p[ref][k]) || {}; let sum = 0; for (const x in p) sum += p[x];
      if (Math.abs(sum - now) > 0.01) add('origem', 1, `${f.name}: a divisão de ${k} soma ${sum.toFixed(2)} e o armazém tem ${now.toFixed(2)}`);
    }
    // (no thing of a material the people never had: the bags, the houses, the stores' metal tools and weapons, the kit drawn)
    const had = (fid, m) => !!(o.had && o.had[fid] && o.had[fid][m]);
    const needs = m => m === 'bronze' || m === 'ferro' || m === 'couro' || m === 'ouro' || m === 'barro';
    const facOfSet = id => { const st = s.settlements.get(id); return st ? st.fac : 0; };
    for (const v of s.villagers.values()) {
      const fid = facOfSet(v.set); if (!fid) continue;
      const b = v.mochila;
      if (b && typeof b === 'object') for (const k in b) { if (!It.THINGS.has(k) || !(b[k] > EPS)) continue; const m = It.def(k).mat; if (needs(m) && !had(fid, m)) add('origem', 2, `${v.name} #${v.id}: ${k} na mochila, e o povo dele nunca teve ${m}`, v.id); }
      if (!G.Inv || v.age < 2) continue;
      const kit = G.Inv.kit(v); const arts = G.Inv.artsOf(v);
      for (const sl of G.Inv.SLOTS) { const k = kit[sl]; if (!k || !It.THINGS.has(k)) continue; const m = It.def(k).mat; if (!O.matOK(fid, m, arts)) add('origem', 2, `${v.name} #${v.id}: o kit desenha ${k} (${sl}), e o povo dele não tem ${m}`, v.id); }
    }
    for (const bd of s.buildings.values()) {
      const I = bd.inv; if (!I) continue; const fid = facOfSet(bd.set); if (!fid) continue;
      for (const k in I) { if (!It.THINGS.has(k) || !(I[k] > EPS)) continue; const m = It.def(k).mat; if (needs(m) && !had(fid, m)) add('origem', 2, `${bd.type} #${bd.id}: ${k} guardado, e o povo nunca teve ${m}`); }
    }
    for (const f of s.factions.values()) for (const k in METAL_GOOD) {
      const p = (o.p['f:' + f.id] && o.p['f:' + f.id][k]) || {};
      for (const m of ['bronze', 'ferro']) if (p[m] > EPS && !had(f.id, m)) add('origem', 2, `${f.name}: ${k} de ${m} no armazém, e o povo nunca teve ${m}`);
      if (p['?'] > 0.01) add('origem', 3, `${f.name}: ${p['?'].toFixed(1)} de ${k} de metal desconhecido`);
    }
    // (the cloth: of a fibre the people had woven; what its clothes are drawn of, a fibre it has or had; the fields of fibre on their ground)
    for (const bd of s.buildings.values()) { if (!(bd.built && bd.type === 'plantacao' && GROWS[bd.crop])) continue;
      if (bd.crop === 'cotton') { const bi = s.biome ? s.biome[(bd.y + 1) * G.N + bd.x + 1] : 4; if (s.day - (bd.born || 0) < 1 && bi !== 4 && bi !== 5 && bi !== 6) add('origem', 3, `algodoal #${bd.id} em ${bd.x},${bd.y} fundado em chão frio (bioma ${bi})`); continue; } // (as it is founded: the god may freeze the land under it afterwards)
      let near = false; for (let y = bd.y - 3; y < bd.y + 6 && !near; y++) for (let x = bd.x - 3; x < bd.x + 6; x++) if (G.W.inb(x, y) && s.type[y * G.N + x] === G.T.RIVER) { near = true; break; }
      if (!near) add('origem', 3, `linhal #${bd.id} em ${bd.x},${bd.y} longe da água doce`); }
    for (const f of s.factions.values()) {
      if (o.tear && o.tear[f.id] && !had(f.id, o.tear[f.id])) add('origem', 2, `${f.name}: o tear teceu ${o.tear[f.id]} por último, e o povo nunca o teve`);
      if (o.pano) { const p = (o.p['f:' + f.id] && o.p['f:' + f.id].tecido) || {}; for (const t of FIBRE) if (p[t] > EPS && !had(f.id, t)) add('origem', 2, `${f.name}: pano de ${t} no armazém, e o povo nunca o teve`); if (p['?'] > 0.01) add('origem', 3, `${f.name}: ${p['?'].toFixed(1)} de pano de fibra desconhecida`); }
      const w = f.eco && f.eco.last && f.eco.last.veste, t = w && w.fibra; if (!t || !O.pano || f.alive === false) continue;
      if (!FIBRE.includes(t)) add('origem', 2, `${f.name}: vestido de «${t}»`);
      else if (O.pano(f.id) && !had(f.id, t)) add('origem', 2, `${f.name}: vestido de ${t}, e nunca teve o pano dela`);
      if (w.vem !== undefined && (!FIBRE.includes(w.vem) || w.vem === t || !(w.dias >= 1 && w.dias < O.VESTE.dias))) add('origem', 3, `${f.name}: o pano que vem é «${w.vem}» há ${w.dias} dias, vestido de ${t}`);
    }
    if (G.Atmos && G.Atmos.dress) { let nd = 0; for (const v of s.villagers.values()) { if (nd > 2) break; const f = v.set ? s.factions.get(facOfSet(v.set)) : null; const w = f && f.eco && f.eco.last && f.eco.last.veste; if (!w || typeof w !== 'object') continue;
      const want = w.fibra === undefined ? 'la' : w.fibra, wv = (w.tear > 0 || w.pano >= 1) && !!want, D1 = G.Atmos.dress(v); if (D1.weave !== wv || D1.fibra !== (wv ? want : null)) { nd++; add('origem', 3, `${v.name} #${v.id}: vestido de ${D1.fibra || 'pano nenhum'}, e o pano do povo dele é ${wv ? want : 'nenhum'}`, v.id); } } }
    // (the ledger since the last look: the ores only from the mine; the metal tools and weapons only from the forge's batch that
    // used its metal, or back from a thing made of them)
    if (seenS !== s) { seenS = s; seenN = s.ledgerN || 0; seenH = guardado(); }
    const L = D.ledger(); const from = seenN; seenN = s.ledgerN || 0;
    const H = seenH, corte = L.length > 0 && L[0][0] > from + 1; seenH = guardado(); // (corte: lines already let go since the last look — what the bands took meanwhile cannot be counted)
    for (let i = 0; i < L.length; i++) {
      const e = L[i]; if (e[0] <= from) continue;
      if (e[4] === '@uso' && (e[8] === 'bandidos' || e[8] === 'tumulo')) H[e[5]] = (H[e[5]] || 0) + e[6];
      if (e[3] !== '@mundo') continue;
      const k = e[5], code = e[8];
      if (code === 'resgate') { if (!corte && (H[k] || 0) + 0.01 < e[6]) add('origem', 2, `${e[6]} de ${k} de volta de um bando que só tinha ${(H[k] || 0).toFixed(2)} (para ${e[4]})`); H[k] = (H[k] || 0) - e[6]; continue; }
      if (ORE[k] && !ORE_OK[code] && !(code === 'achado' && doCave(k, e[6], e[1])) && !(code === 'ouro-achado' && k === 'ouro' && choveu(s, e[1]))) add('origem', 2, `${k} feito do nada (código «${code}», para ${e[4]}): o minério só sai da mina`);
      if (FIELD[k] && !FIELD_OK[code]) add('origem', 2, `${k} feito do nada (código «${code}», para ${e[4]}): a fibra só nasce do campo`);
      if (k === 'tecido' && code !== 'desfeito' && code !== 'teste') {
        if (code === 'fornada') { const op = G.Act.get(e[7]); const R = op && G.Oficio ? G.Oficio.rx(op) : null; if (op && (!R || R.k !== k || !FIBRE.includes(R.mat) || !(op.data.usado > EPS))) add('origem', 2, `tecido de uma fornada que não gastou fibra (op ${op.id})`); else if (!op && !e[7]) add('origem', 2, `tecido de uma fornada sem operação (para ${e[4]})`); }
        else { let ok = false; for (let j = i - 1; j >= Math.max(0, i - 3) && !ok; j--) { const pr = L[j]; ok = pr[4] === '@uso' && pr[8] === code; } if (!ok) add('origem', 2, `tecido feito do nada (código «${code}», para ${e[4]})`); }
      }
      if (METAL_GOOD[k] && code !== 'desfeito' && code !== 'teste') {
        if (code === 'fornada') {
          // (an operation let go since — kept a day and a half — can no longer be asked: only one still kept is judged)
          const op = G.Act.get(e[7]); const d = op && op.data; const R = op && G.Oficio ? G.Oficio.rx(op) : null;
          if (op && (!R || R.k !== k)) add('origem', 2, `${k} de uma fornada que não é da forja (op ${e[7]})`);
          else if (op && R.mat && !(d.usado > EPS)) add('origem', 2, `${k} de ${R.mat} de uma fornada que não gastou o seu metal (op ${op.id})`);
          else if (op && R.mat === 'bronze' && !(d.liga > EPS)) add('origem', 2, `${k} de bronze de uma fornada sem o estanho da liga (op ${op.id})`);
          else if (!op && !e[7]) add('origem', 2, `${k} de uma fornada sem operação (para ${e[4]})`);
        } else {
          // (a thing back into a store: a line just before is the thing leaving the world, with the same cause)
          let ok = false; for (let j = i - 1; j >= Math.max(0, i - 3) && !ok; j--) { const pr = L[j]; ok = pr[4] === '@uso' && pr[8] === code && It.THINGS.has(pr[5]) && (It.feitoDe(pr[5]) || []).some(x => x.k === k); }
          if (!ok) add('origem', 2, `${k} de metal feito do nada (código «${code}», para ${e[4]})`);
        }
      }
    }
  });
})();
