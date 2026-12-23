// bolsa-inv: as regras do verificador para a bolsa do corpo (os interiores 3, frente B — D-1160 a D-1169) — carregado depois do
// qa/qa.js (QA.more); o qa/junta-inv.js o junta. Só lê:
//   · o número que a tela diz é o do livro: a conta da memória do corpo de agora, no pote de agora, é a do G.Depot (S2), e nenhuma moeda do
//     corpo mudou por fora do livro (S3);
//   · a memória só existe depois de um corpo vivido, tem a forma dela e não cresce: quatro corpos, sessenta linhas cada um (S3);
//   · as linhas encadeiam: o que ficou depois de uma é o de antes mais o que ela diz, a não ser onde a casa mudou (S3); e a conta do dia é a
//     soma das linhas do dia (S3);
//   · todo movimento tem as suas palavras (S4).
(function () {
  if (!window.QA || !QA.more) return;
  let furos = 0;
  QA.more.push(function (add, s) {
    const Bo = G.Bolsa; if (!Bo) return; const B = s.bolsa; if ((Bo.furos || 0) > furos) add('bolsa', 3, `as moedas do corpo mudaram por fora do livro (${Bo.furos - furos} vez(es))`); furos = Bo.furos || 0;
    if (!B) return; const a = s.avatar; const fin = Number.isFinite;
    if (!Array.isArray(B) || !B.length || B.length > Bo.CORPOS) { add('bolsa', 3, `a memória do dinheiro com ${B && B.length} corpos`); return; }
    if (new Set(B.map(r => r.id)).size !== B.length) add('bolsa', 3, 'o mesmo corpo duas vezes na memória do dinheiro');
    for (const r of B) {
      const nm = `a memória do dinheiro de #${r.id}`; const L = r.L || [];
      if (!Array.isArray(r.L) || L.length > Bo.MAX || !fin(r.n) || !/^[hp]:\d+$/.test(r.ref)) { add('bolsa', 3, `${nm} fora de forma (${L.length} linhas, ${r.ref}, ${r.n})`); continue; }
      const v = a && a.id === r.id && r.t0 === a.t0 ? s.villagers.get(r.id) : null;
      if (v && G.Eco.coinRef(v) === r.ref && Math.abs(r.n - G.Depot.get(r.ref, 'moedas')) > 0.01) add('bolsa', 2, `${nm} diz ${r.n} em ${r.ref}, e o livro tem ${G.Depot.get(r.ref, 'moedas')}`);
      for (let i = 0; i < L.length; i++) { const x = L[i];
        if (!fin(x.n) || !fin(x.s) || !fin(x.d) || !(x.h >= 0 && x.h <= 1) || !(x.k >= 1)) { add('bolsa', 3, `${nm}: uma linha sem número (${JSON.stringify(x).slice(0, 90)})`); break; }
        if (i && x.c[0] !== '@' && Math.abs(L[i - 1].s + x.n - x.s) > 0.02) { add('bolsa', 3, `${nm}: ${L[i - 1].s} e ${x.n} dão ${x.s} («${x.c}», dia ${x.d})`); break; }
        if (!Bo.temCausa(x.c)) add('bolsa', 4, `${nm}: o movimento «${x.c}» não tem as suas palavras (G.Bolsa.causa)`); }
      const D = r.D; if (D && L.length < Bo.MAX) { let g = 0; for (const x of L) if (x.d === D.d && x.c[0] !== '@') g += x.n; if (Math.abs(g - (D.g - D.p)) > 0.02) add('bolsa', 3, `${nm}: o dia ${D.d} soma ${(D.g - D.p).toFixed(2)}, e as linhas ${g.toFixed(2)}`); }
    }
  });
})();
