// assina-inv: as regras do verificador para o que uma família assina na sua casa (js/casa-assina.js; os interiores 3, a onda B, a frente
// B5: D-1544, D-1545) — carregado depois do qa/qa.js (QA.more); o qa/junta-inv.js o junta. Só lê, umas poucas casas por volta, e só onde o
// desenho está (a página, ou o qa/visual/tres-node.js):
//   · as mãos da parede branca cabem na faixa dela, nenhuma por cima de outra, vinte e duas no máximo, cada uma de quem cresceu ou mora ali (S3);
//   · os riscos da porta: seis colunas no máximo, cada uma de quem a casa marcou, até os catorze anos, cada traço acima do de antes (S3);
//   · um busto é de um morto da família que mora ali, uma miniatura de quem nasceu na casa, uma taça de quem mora nela e está vivo (S3);
//   · nada disso é sorteado: a mesma pergunta, a mesma resposta (S3).
(function () {
  if (!window.QA || !QA.more) return;
  const POR = 5; let volta = 0; const j = o => JSON.stringify(o);
  QA.more.push(function (add, s) {
    const As = G.CasaAssina, L = G.Lar, Sa = G.Sala3D; if (!As || !L || !L.riscos || !Sa || !Sa.MORADAS) return;
    const T = []; for (const b of s.buildings.values()) if (b.built && b.riscos && Sa.MORADAS.has(b.type)) T.push(b); if (!T.length) return;
    for (let q = 0; q < Math.min(POR, T.length); q++) {
      const b = T[(volta++) % T.length], nm = `a assinatura da casa #${b.id}`, R = L.riscos(b), F = L.familias(b), mora = new Set(); for (const f of F) for (const id of f.gente) mora.add(id);
      const H = As.maos(b), W = As.FAIXA; if (H.length > 22) add('assina', 3, `${nm}: ${H.length} mãos`);
      H.forEach((o, i) => {
        if (!(o.x > o.t * 0.5 && o.x < W.w - o.t * 0.5 && o.y > o.t * 0.5 && o.y < W.h - o.t * 0.5) || !(o.k > 0 && o.k <= 1)) add('assina', 3, `${nm}: a mão de ${o.id} sai da faixa da parede`);
        if (!R[o.id] && !mora.has(o.id)) add('assina', 3, `${nm}: a mão de ${o.id}, que nem cresceu nem mora ali`);
        for (let k = 0; k < i; k++) if (Math.hypot(o.x - H[k].x, o.y - H[k].y) < (o.t + H[k].t) * 0.42) add('assina', 3, `${nm}: a mão de ${o.id} por cima da de ${H[k].id}`);
      });
      const C = As.colunas(b); if (C.length > As.COLUNAS) add('assina', 3, `${nm}: ${C.length} colunas de riscos`);
      for (const c of C) if (!R[c.id] || c.ate > As.ATE || c.alturas.length > As.ATE || c.alturas.some((y, i) => i && !(y > c.alturas[i - 1]))) add('assina', 3, `${nm}: os riscos de ${c.id} fora de forma (${c.alturas.length} traços, até os ${c.ate})`);
      const M = As.mortos(b), daCasa = id => { for (const m of mora) { const v = s.villagers.get(m); if (v && (v.father === id || v.mother === id || v.widow === id || (v.kids || []).includes(id))) return true; } return false; };
      for (const id of M) if (!s.dead.has(id) || !daCasa(id)) add('assina', 3, `${nm}: o busto de ${id}, que não é um morto da família`);
      const N = As.nascidos(b); if (N.length > 7) add('assina', 3, `${nm}: ${N.length} miniaturas`); for (const c of N) if (!R[c.id] || R[c.id][0] > R[c.id][2]) add('assina', 3, `${nm}: a miniatura de ${c.id}, que não nasceu ali`);
      const X = As.tacas(b); if (X.length > 8) add('assina', 3, `${nm}: ${X.length} taças`); for (const t of X) if (!mora.has(t.id) || !s.villagers.has(t.id)) add('assina', 3, `${nm}: a taça de ${t.id}, que não mora ali`);
      if (j([H, C, M, N, X]) !== j([As.maos(b), As.colunas(b), As.mortos(b), As.nascidos(b), As.tacas(b)])) add('assina', 3, `${nm}: a mesma pergunta, outra resposta`);
    }
  });
})();
