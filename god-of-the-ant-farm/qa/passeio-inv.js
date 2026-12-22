// passeio-inv: a regra do verificador para o passeio pelos palácios (js/passeio.js, D-1241 a D-1243) — carregado depois do qa/qa.js
// (QA.more); o qa/junta-inv.js o junta. Só lê. O sistema «passeio»:
//   · a marca do mundo da vitrine (S.mod.vitrine) é 1 ou não existe (S3);
//   · num mundo da vitrine, todo palácio de pé tem de onde se ver o salão do trono: um chão onde os pés ficam, dentro dele (S3).
(function () {
  if (!window.QA || !QA.more) return;
  const rule = function (add, s) {
    const m = s.mod ? s.mod.vitrine : undefined; if (m !== undefined && m !== 1) add('passeio', 3, `a marca do mundo da vitrine é ${JSON.stringify(m)} (1 ou nada)`);
    if (m !== 1 || !G.Passeio || !G.Passeio.sedes) return;
    for (const b of G.Passeio.sedes()) { const at = G.Passeio.ponto(b, 'trono'); if (!at) add('passeio', 3, `o ${b.type} #${b.id} não tem de onde ver o salão do trono`, b.id); }
  };
  QA.more.push(rule); QA.passeio = rule;
})();
