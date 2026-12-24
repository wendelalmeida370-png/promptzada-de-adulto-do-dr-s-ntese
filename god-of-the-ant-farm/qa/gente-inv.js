// gente-inv: as regras do verificador para a fundação dos corpos novos (G-G1, D-1410 a D-1419) — carregado depois do qa/qa.js (QA.more). Só lê o que o desenho guarda
// (no jogo sem o 3D aberto não há nada a olhar, e nada se diz):
//   · ninguém nem nada passa dos lugares da escada: em cada nível, no máximo os da qualidade (S3); a chave é 'velha' ou 'nova' (S2)
//   · as imagens de gente e de bicho na placa não passam do teto da qualidade de agora (G.Niveis.TETO: 90 MB na Média, 200 na Alta, 450 na Ultra; S3); um pacote aberto é do esqueleto de agora (S2)
//   · a fila não guarda um trabalho que ninguém acaba: cinco minutos à espera de vez é um trabalho esquecido, do mundo ou da página (S3)
(function () {
  if (!window.QA || !QA.more) return;
  QA.more.push(function (add) {
    const Nv = G.Niveis, Gt = G.Gente3D, Bl = G.Blocos3D, Fl = G.Fila; if (!Nv || !Gt) return;
    if (Gt.nova !== 'velha' && Gt.nova !== 'nova') add('gente nova', 2, `a chave do corpo é «${Gt.nova}»`);
    if (Gt.nova === 'nova') { const q = Nv.ESCADA.quantos[(G.Realm && G.Realm.q) || 'media']; Nv.conta().forEach((n, i) => { if (q && n > q[i]) add('gente nova', 3, `${n} pessoas no nível ${Nv.NOMES[i]}, os lugares são ${q[i]}`); }); }
    const P = Gt.pacotes ? Gt.pacotes() : {}; for (const k in P) if (P[k].st === 'pronto' && !(P[k].malhas > 0)) add('gente nova', 2, `o pacote ${k} está pronto e não tem malha`);
    if (Bl && Bl.check) for (const m of Bl.check()) add('gente nova', 3, m);
    if (Fl && Fl.velhos) for (const k of Fl.velhos(300)) add('a fila', 3, `«${k}» espera há mais de cinco minutos`);
  });
})();
