// fontes-inv: as regras do verificador para as fontes do que arde e a luz que se compra (I-2, a frente Y; D-1180 a D-1185) — carregado
// depois do qa/qa.js (QA.more), juntado a ele pelo qa/junta-inv.js. Lê o livro-razão, os barris e as árvores direto. O sistema «fontes»:
//   · o sebo e o chifre do boi nascem só do abate, no açougue; o copal, só da casca sangrada, nas mãos de quem é de um povo que o
//     sangra; o óleo escumado, só nas mãos, no máximo o de uma escuma; o da salga, só numa salga (S2);
//   · o que uma taverna queima de noite é o que o seu povo acende (G.Atmos.LUZ): nenhuma cera na do lago, nenhum copal na do norte (S2);
//   · o barril de um cais guarda uma conta finita, de zero ao que ele leva, e só o cais tem barril (S2);
//   · a luz acesa numa taverna, e o fogo da lareira dela, são do que está na prateleira dela, não do armazém do povo (S3; L-2427, L-2428);
//   · a árvore sangrada: um dia que já foi (S2); e a esquecida, mais velha do que o descanso dela, fora do livro na sangria seguinte (S4).
(function () {
  if (!window.QA || !QA.more) return;
  const SO = { sebo: { abate: 'b' }, chifre_boi: { abate: 'b' }, copal: { resina: 'v' } }, VOLTA = { desfeito: 1, teste: 1, prova: 1, resgate: 1 };
  const NOITE = { vela: 'velas', lamparina: 'oleos', ocote: 'ocote', 'resina-queimada': 'resinas' }; let seenN = 0, seenS = null;
  QA.more.push(function (add, s) {
    const Fo = G.Fontes, At = G.Atmos, D = G.Depot; if (!Fo || !At || !At.LUZ) return;
    for (const b of s.buildings.values()) if (b.figado !== undefined) { if (b.type !== 'doca') add('fontes', 2, `${b.type} #${b.id} com um barril de fígados`); else if (!(Number.isFinite(b.figado) && b.figado >= 0 && b.figado <= Fo.BARRIL + 1e-6)) add('fontes', 2, `o barril do cais #${b.id} com ${b.figado}`); }
    if (At.within && At.fire) { At.flush(); for (const b of s.buildings.values()) { if (b.type !== 'taverna' || !b.built) continue; const n = k => D.get('b:' + b.id, k), l = At.within(b).luz;
      if (l && l.acesa) for (const [q, k] of [['a lamparina', l.oleo], ['a vela', l.velaDe], ['a tocha', l.tocha ? 'wood' : null], ['o braseiro', l.braseira ? 'wood' : null]]) if (k && !(n(k) > 0)) add('fontes', 3, `a taverna #${b.id} com ${q} acesa e nada de ${k} na prateleira`);
      if (At.fire(b) && !(n('wood') > 0)) add('fontes', 3, `a taverna #${b.id} com a lareira acesa sem lenha`); } }
    for (const id in s.sangria || {}) { const d = s.sangria[id]; if (!Number.isFinite(d) || d > s.day) add('fontes', 2, `a árvore #${id} sangrada no dia ${d}`); }
    if (seenS !== s) { seenS = s; seenN = s.ledgerN || 0; } const L = D.ledger(), from = seenN; seenN = s.ledgerN || 0;
    const civ = ref => { const id = +String(ref).slice(2); const o = ref[0] === 'v' ? s.villagers.get(id) : s.buildings.get(id); const st = o && s.settlements.get(o.set), f = st && s.factions.get(st.fac); return f ? { f, o } : null; };
    for (const e of L) { if (e[0] <= from) continue; const k = e[5], code = e[8], to = String(e[4]);
      if (e[3] === '@mundo') {
        if (SO[k] && !VOLTA[code]) { if (SO[k][code] !== to[0]) { add('fontes', 2, `${k} feito do nada (código «${code}», para ${to})`); continue; }
          const w = civ(to); if (k === 'copal' && w && !Fo.resinaDe(w.f)) add('fontes', 2, `copal sangrado por um povo que não o queima (${w.f.civ})`); if (code === 'abate' && w && w.o.type !== 'acougue') add('fontes', 2, `${k} do abate num ${w.o.type}`); }
        if (k === 'oleo' && code === 'escuma' && (to[0] !== 'v' || e[6] > Fo.ESCUMA + 1e-6)) add('fontes', 2, `${e[6]} de óleo escumado para ${to}`);
        if (k === 'oleo' && code === 'salga') { const w = civ(to); if (to[0] !== 'b' || (w && w.o.type !== 'salga')) add('fontes', 2, `óleo da salga em ${to}`); } }
      else if (e[4] === '@uso' && NOITE[code] && String(e[3])[0] === 'b') { const w = civ(e[3]); if (!w || w.o.type !== 'taverna') continue; const P = At.LUZ[w.o.style || w.f.civ] || At.LUZ.classico, n = NOITE[code];
        const pode = n === 'ocote' ? !!P.tocha && k === 'wood' : n === 'oleos' ? !!P.k && P.oleos.includes(k) : n === 'velas' ? !!P.vela && [P.velas, P.velasRico].some(l => l && l.includes(k)) : (P.resinas || []).includes(k);
        if (!pode && e[1] > Math.floor(s.day - 1)) add('fontes', 2, `a taverna #${w.o.id} (${w.o.style || w.f.civ}) queimou ${k} («${code}»), que o seu povo não acende`); }
    }
  });
})();
