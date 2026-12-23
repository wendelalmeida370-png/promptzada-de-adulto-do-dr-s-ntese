// dinheiro-inv: as regras do verificador para o dinheiro de cada povo (os interiores 3, frente W — D-1170 a D-1179) — carregado depois do
// qa/qa.js (QA.more); o qa/junta-inv.js o junta. Só lê:
//   · a moeda nasce do seu material: em cada povo, as moedas feitas por «cunhagem», «pesagem» ou «contagem» são as do material que ele gastou
//     pela mesma causa, na conta da tabela dele (G.Dinheiro.POVO), e a causa é a da maneira dele (S2);
//   · quem tem dinheiro conhece a moeda, e a marca (f.din) tem a forma dela: o dia, a causa, as moedas de cada material que é dele (S3);
//   · quem não tem a marca não conta como povo de moeda (S2);
//   · a jazida de prata existe em todo mundo, no seco, e dá prata (S3).
(function () {
  if (!window.QA || !QA.more) return;
  let F = new Map(); G.worldHooks && G.worldHooks.push(() => { F = new Map(); });
  const FAZ = { cunhagem: 'cunha', pesagem: 'pesa', contagem: 'conta' };
  if (G.Depot && G.Depot.onMove) G.Depot.onMove.push(e => {
    const m = FAZ[e[8]]; if (!m || (e[3][0] !== 'f' && e[4][0] !== 'f')) return; const feito = e[5] === 'moedas' && e[3] === '@mundo'; const id = +(feito ? e[4] : e[3]).slice(2); const f = G.Fac.get(id); if (!f || !G.Dinheiro) return;
    const P = G.Dinheiro.do(f); let c = F.get(id); if (!c) F.set(id, c = { deu: 0, fez: 0, mau: '' });
    if (feito) c.fez += e[6]; else { const q = e[5] === P.k ? P : P.grande && e[5] === P.grande.k ? P.grande : null; if (!q) c.mau = `gastou ${e[5]}`; else c.deu += e[6] * q.por; }
    if (m !== P.modo) c.mau = `fez dinheiro por «${e[8]}»`;
  });
  QA.more.push(function (add, s) {
    const Di = G.Dinheiro; if (!Di) return; const fin = Number.isFinite;
    for (const [id, c] of F) { const f = s.factions.get(id); const nm = f ? f.name : '#' + id; if (Math.abs(c.deu - c.fez) > 0.01) add('dinheiro', 2, `${nm} fez ${c.fez} moedas de material que dá ${c.deu}`); if (c.mau) add('dinheiro', 2, `${nm} (${f && f.civ}) ${c.mau} no seu dinheiro`); }
    for (const f of s.factions.values()) {
      const P = Di.do(f), d = f.din;
      if (d) {
        if (!fin(d.d) || typeof d.de !== 'string' || !d.n || typeof d.n !== 'object') { add('dinheiro', 3, `a marca do dinheiro de ${f.name} fora de forma (${JSON.stringify(d).slice(0, 80)})`); continue; }
        if (f.alive !== false && !G.Civ.has(f.id, 'moeda')) add('dinheiro', 3, `${f.name} tem dinheiro sem conhecer a moeda`);
        for (const k in d.n) if (!(d.n[k] >= 0) || (k !== P.k && !(P.grande && P.grande.k === k))) add('dinheiro', 3, `${f.name} (${f.civ}) fez ${d.n[k]} moedas de ${k}`);
      } else if (G.Eco.coinage(f.id)) add('dinheiro', 2, `${f.name} conta como povo de moeda sem nunca ter tido o seu dinheiro`);
    }
    if (s.ores && s.oresV >= 3) { const P = s.ores.filter(o => o.kind === 'prata'); for (const o of P) if (s.type[o.y * G.N + o.x] < G.T.SAND) add('dinheiro', 3, `a jazida de prata #${o.id} está na água`); }
  });
})();
