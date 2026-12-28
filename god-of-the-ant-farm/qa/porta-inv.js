// porta-inv: as regras do verificador para o mundo pela porta (os interiores 3, a frente Q — D-1040 a D-1046; js/villagers.js «the world
// through the door», js/portas.js) — carregado depois do qa/qa.js (QA.more); o líder o junta (qa/junta-inv.js). Só lê:
//   · quem está dentro de um prédio está num prédio que existe e está de pé (S1), e o mundo o guarda no ponto da porta dele (S3; não o
//     corpo do deus, que tem os seus pés, nem o bebê no colo);
//   · a caminhada de dentro é de quem está naquele prédio, tem começo e fim, e não passa da mais longa (S2);
//   · quem sai chega à rua: ninguém começou mais de cinco saídas do mesmo prédio, uma atrás da outra, sem lá ter chegado (S2, G.Vg.saidas — L-2548, L-2549);
//   · quem está num vão de dentro o acha aberto — a porta de dentro abre para quem passa, D-1041 (S2);
//   · o preso na cadeia está sobre a palha de uma cela, sozinho nela enquanto há celas (S3), e a caminho da cadeia vai pela rua, nunca
//     dentro dela sem ter chegado à porta (S2);
//   · ninguém entrou nem saiu sem a caminhada e sem um porquê dito e conhecido (S2, G.Vg.saltos / G.Vg.PORQUE — D-1044);
//   · nenhuma regra de porta foi recusada: um nome, uma regra, e só os quatro estados (S2, G.Portas.regraErr).
(function () {
  if (!window.QA || !QA.more) return;
  const seenAt = new Map(); let seenS = null;
  // (wrong for more than a look: what a step of the world is in the middle of — a door moved, a building done — is put right in the next)
  const late = (k, s) => { if (seenS !== s) { seenAt.clear(); seenS = s; } if (seenAt.size > 400) seenAt.clear(); const e = seenAt.get(k); if (!e || s.clock < e[0] || s.clock - e[1] > 10) { seenAt.set(k, [s.clock, s.clock]); return false; } e[1] = s.clock; return s.clock - e[0] > 1; };
  const rule = function (add, s) {
    const P = G.Portas, In = G.Interiors, Vg = G.Vg; if (!P || !In || !Vg || !Vg.wayIn) return;
    const palha = new Map();
    for (const v of s.villagers.values()) {
      if (!(v.inside > 0)) continue; const nm = `${v.name} #${v.id}`, b = s.buildings.get(v.inside); const corpo = !!(s.avatar && s.avatar.id === v.id);
      if (!b || !(b.built || G.Village.livable(b))) { // (a house the town raises further over the family stands: L-371)
        add('porta', 1, `${nm}: dentro do prédio #${v.inside}, que ${b ? 'não está de pé' : 'não existe'}`); continue; }
      if (!corpo && !v.carried && v.age >= 2) { const d = Vg.door(b); if (Math.hypot(v.x - d[0], v.y - d[1]) > 1.6 && late('p' + v.id, s)) add('porta', 3, `${nm}: dentro de ${b.type}#${b.id} e o mundo o guarda a ${(Math.hypot(v.x - d[0], v.y - d[1]) * 4).toFixed(1)} m da porta`); }
      { const n = Vg.saidas(v); if (n > 5) add('porta', 2, `${nm}: ${n} saídas de ${b.type}#${b.id} começadas uma atrás da outra, sem chegar à rua (L-2548, L-2549)`); }
      const w = Vg.wayIn(v);
      if (w) {
        if (!(w.s >= 0) || !(w.pace > 0) || w.until - s.clock > w.s + 0.11) add('porta', 2, `${nm}: uma caminhada dentro de ${b.type}#${b.id} sem começo ou sem fim (${w.s} s, faltam ${(w.until - s.clock).toFixed(1)})`);
        const c = P.caminho(v); if (c) for (const q of c.portas) if (Math.abs(q.t - s.clock) * w.pace < 0.5) { const st = In.doorState(b, q.id); if (!st || (st.state !== 'aberta' && st.state !== 'arrombada')) add('porta', 2, `${nm}: no vão da porta ${q.id} de ${b.type}#${b.id}, e ela está ${st ? st.state : 'sem estado'} (D-1041)`); }
      }
      if (v.jail && v.inside === v.jail && !corpo && b.ip && !Vg.onWay(v)) {
        const c = P.cela(v); const livre = (In.cells(b) || []).length >= In.insideOf(b.id).filter(o => o.jail === b.id).length;
        if (!c && livre && late('c' + v.id, s)) add('porta', 3, `${nm}: preso na cadeia #${b.id} fora de uma cela (D-1042)`);
        if (c) { if (palha.has(b.id + ':' + c.sala)) add('porta', 3, `${nm}: na cela de ${palha.get(b.id + ':' + c.sala)}, na cadeia #${b.id}`); palha.set(b.id + ':' + c.sala, nm); }
      }
      if (v.jail === v.inside && v.task && v.task.type === 'levado') add('porta', 2, `${nm}: ainda na corda do guarda e já dentro da cadeia (D-1042)`);
    }
    for (const o of Vg.saltos().L) if (!Vg.PORQUE[o.why]) { const q = s.villagers.get(o.id), b = s.buildings.get(o.b); add('porta', 2, `${q ? q.name + ' #' + q.id : '#' + o.id}: ${o.out ? 'sumiu de dentro de' : 'apareceu dentro de'} ${b ? b.type + '#' + b.id : 'um prédio que já não existe'} sem a caminhada, «${o.why}» (D-1044)`); }
    for (const n of P.regraErr) add('porta', 2, `a regra de porta «${n}» foi recusada (um nome, uma regra, um dos quatro estados)`);
  };
  QA.more.push(rule);
})();
