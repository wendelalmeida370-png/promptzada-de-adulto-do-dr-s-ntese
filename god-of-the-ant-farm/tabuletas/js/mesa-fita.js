'use strict';
// ============================================================
//  mesa-fita: o espetáculo. A fita da regra é a lista do que aconteceu; aqui cada
//  passo tem o seu jeito de ser contado, um de cada vez, com o porquê à vista.
//  Um toque apressa (M.apressa) mas nenhum passo se pula; o que não tem desenho
//  próprio cai no padrão e fica anotado em M.semDesenho.
// ============================================================
(function (T) {
  const M = T._M = T._M || {}; const esc = T.esc; const P = M.passos = {}; M.semDesenho = {};
  const nome = id => (T.CARTAS[id] || {}).nome || 'uma tabuleta'; const povoDe = id => (T.CARTAS[id] || {}).povo || 'romano';
  const quem = l => l === 0 ? 'você' : M.nomeOutro; const Quem = l => l === 0 ? 'Você' : M.nomeOutro;
  const V = (x, y, z) => new THREE.Vector3(x, y, z);

  M.som = (n, o) => T.tenta('mesa.som', () => T.Som && T.Som.toca && T.Som.toca(n, o));
  // toda figura passa por aqui: se a dela falhar, os tempos continuam
  M.efeito = (n, o) => { const r = T.tenta('mesa.efeito.' + n, () => T.Efeitos.toca(n, o || {})) || {};
    const s = p => Promise.resolve(p).catch(e => T.erro('mesa.efeito.' + n, e)); return { contato: s(r.contato), fim: s(r.fim) }; };
  const ate = (p, seg) => Promise.race([p, M.dorme(seg)]);    // nada espera para sempre por uma figura

  // ------------------------------ o ritmo ------------------------------
  // o toque durante o espetáculo: o passo de agora anda depressa; o seguinte volta ao ritmo
  M.poeTempo = () => { const v = M.vel(); M.velPosta = v; T.tenta('mesa.tempo', () => T.Cena.tempo(v)); };
  M.apressa = () => { if (!M.apressou && M.fase === 'mostra' && !M.roteiro) { M.apressou = 1; T.tenta('mesa.pressa', () => M.guardaJeito({ pressa: 1 })); } if (M.pressa > 1) { M.pressaFica = 1; return; } M.pressa = 3; M.poeTempo(); };
  M.acalma = () => { if (M.pressaFica) { M.pressaFica = 0; return; } if (M.pressa !== 1) { M.pressa = 1; M.poeTempo(); } };

  // conta a fita, um passo de cada vez
  M.conta = async fita => {
    const antes = M.rolo, i0 = M.passoN; M.rolo = fita; const vez = M.vez;
    for (let i = 0; i < fita.length; i++) {
      const p = fita[i]; M.passoN = i; M.acalma(); T.diz('mesa.passo', p); if (M.roteiro && M.roteiro.antes) await T.tenta('mesa.roteiro', () => M.roteiro.antes(p));
      const f = P[p.e]; if (!f) { M.semDesenho[p.e] = (M.semDesenho[p.e] || 0) + 1;
        const t = T.tenta('mesa.conta', () => T.Regra.conta && T.Regra.conta(p, ['Você', M.nomeOutro])); if (t) { M.frase(esc(t)); await M.dorme(1.1); } }
      else { try { await f(p, fita, i); } catch (e) { T.erro('mesa.fita.' + p.e, e); } }
      if (vez !== M.vez) return new Promise(() => { }); if (M.roteiro && M.roteiro.depois) await T.tenta('mesa.roteiro', () => M.roteiro.depois(p));
    }
    M.rolo = antes; M.passoN = i0; M.acalma();
  };
  const depois = (e, f) => { for (let i = M.passoN + 1; i < M.rolo.length; i++) { const p = M.rolo[i]; if (p.e === 'rodada' || p.e === 'fim') return null;
      if (p.e === e && (!f || f(p))) return p; } return null; };

  // ------------------------------ as cartas do outro, de costas em cima ------------------------------
  const lugarDela = (i, n) => { const L = M.L.leque, d = i - (n - 1) / 2, a = .11;
    return { tela: { x: L.x + d * Math.min(L.passo, L.passo * 5 / Math.max(5, n)), y: L.y - d * d * L.w * .035, w: L.w, rz: d * a, ry: Math.PI, prof: M.PROF + .5 - i * .012 } }; };
  M.arrumaDela = (o) => { const n = M.dela.length;
    M.dela.forEach((p, i) => { p.mola = 9; const a = lugarDela(i, n); if (p.vista) { a.tela.ry = 0; } p.vai(a, o && (o.seg || o.ja) ? { seg: o.seg || 0, ja: o.ja } : {}); }); };
  M.deCostas = povo => { const p = M.nova(null, { povo, costas: true }); p.id = null; return p; };
  const doMonte = lado => { const m = M.L.monte[lado]; return { tela: { x: m.x, y: m.y, w: lado ? M.L.leque.w : 44 * M.L.u, ry: Math.PI, prof: M.PROF + .2 } }; };

  // onde cada uma pousa no altar, de costas: a dele em cima e à esquerda, a sua embaixo e à direita
  M.noAltar = lado => { const a = M.altarV(), k = M.L.modo === 'pe' ? (lado ? .6 : .72) : 1.12, z = M.L.modo === 'pe' ? (lado ? .62 : .5) : .16;
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.PI / 2, Math.PI + (lado ? .10 : -.08), 0, 'YXZ'));
    q.premultiply(new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), lado ? .075 : -.075));   // (a beira de dentro descansa no prato do altar)
    return { mundo: { p: V(a.x + (lado ? -k : k), a.y + .085, a.z + (lado ? -z : z)), q, s: M.L.modo === 'pe' ? (lado ? .82 : .9) : 1 } }; };
  const noDuelo = (lado, o) => { const d = M.L.duelo[lado]; return { tela: Object.assign({ x: d.x, y: d.y, w: d.w, rx: -.04, ry: 0, rz: lado ? .035 : -.035, duelo: 1 }, o || {}) }; };
  const meio = () => ({ x: (M.L.duelo[0].x + M.L.duelo[1].x) / 2, y: (M.L.duelo[0].y + M.L.duelo[1].y) / 2 });
  const lugarFita = l => { const d = M.L.duelo[l]; return { x: d.x, y: d.y - d.w * .7 - 30 * M.L.u }; };

  // a força, algarismo por algarismo, na medalha e na placa
  M.poeForca = async (lado, de, para, por) => {
    const p = M.duelo[lado]; M.f[lado] = para; if (!p) return; const d = M.L.duelo[lado]; T.tenta('mesa.forca', () => p.t.forca(para, { de })); M.placaMuda(lado, para, para > de);
    M.salta((para > de ? '+' : '−') + Math.abs(para - de), d.x + d.w * .1, d.y, para > de ? '' : 'mau');
    M.som(para > de ? 'sobe' : 'desce', { de: lado ? -.3 : .3, nota: Math.min(9, para) });
  };

  // ------------------------------ os passos: o começo ------------------------------
  P.partida = async p => {
    M.caminho = p.caminho.map((o, i) => ({ chave: o.k || o.chave || o, vale: o.v || o.vale || 0, i })); M.rodada = 0; M.dizCaminho(); M.olho('mesa', 0); M.raiz.classList.add('aberta');
    M.som('comeca'); M.breve = !M.roteiro && M.lembra().dia === new Date().toDateString(); await M.grande(M.nomeOutro, M.lugarNome || '', 'alto', M.breve ? 1 : 1.5);   // (da segunda partida do dia em diante, a mesa se põe mais depressa)
    if (p.casa && T.Regra.CASAS[p.casa]) { const c = T.Regra.CASAS[p.casa]; M.tudoVisto = p.casa === 'primeira'; M.dizCaminho(); M.som('fita');
      await M.grande(c.nome, 'Regra da casa: ' + c.texto, 'alto', 2.6); }
    M.reage(M.revanche && M.falas && M.falas.volta ? 'volta' : 'comeco', 1);
  };
  P.mao = async p => {
    if (p.lado === 1) { for (let i = 0; i < p.ids.length; i++) { const q = M.deCostas(M.povoOutro); q.vai(doMonte(1), { ja: 1 }); M.dela.push(q); M.arrumaDela();
        q.vai(lugarDela(M.dela.length - 1, p.ids.length), { seg: .4 }); M.nMonte[1]--; M.som('compra', { vol: .35, de: -.2 }); await M.dorme(.07); } await M.dorme(.3); return; }
    for (const id of p.ids) M.compraUma(id); await T.tenta('mesa.prepara', () => T.Tabuleta.prepara(p.ids)); M.dizMontes(); await M.dorme(.75);
  };
  // uma tabuleta sai do seu monte e chega ao leque, virando a cara no caminho
  M.compraUma = (id, atraso) => {
    const o = { ouro: !!(M.voce.ouro || {})[id], povo: povoDe(id) }; const p = M.nova(id, o); p.vai(doMonte(0), { ja: 1 }); const m = M.poeNaMao(id, p, o.ouro);
    M.nMonte[0] = Math.max(0, M.nMonte[0] - 1); M.arruma(); const i = M.mao.length - 1; const alvo = p.alvo; p.vai(doMonte(0), { ja: 1 });
    M.dorme((atraso == null ? i * .11 : atraso) + .01).then(() => { M.som('compra', { de: .2 }); p.vai(alvo, { seg: .55, curva: M.curva.sai }); M.arruma(); }); M.dizMontes(); return m;
  };
  P.troca = async p => {
    if (p.lado === 1) { M.reage('troca', .6); for (const q of M.dela.slice(0, p.sai.length)) q.vai(doMonte(1), { seg: .35 }); await M.dorme(.45); M.arrumaDela({ seg: .4 });
      await M.dorme(.4); return; }
    for (const id of p.sai) { const m = M.naMao(id); if (!m) continue; m.p.vai(doMonte(0), { seg: .4 }).then(() => m.p.tira(0)); M.tiraDaMao(m); M.nMonte[0]++;
      M.som('larga'); } M.arruma(); await M.dorme(.4);
    p.entra.forEach((id, i) => M.compraUma(id, i * .16)); await T.tenta('mesa.prepara', () => T.Tabuleta.prepara(p.entra)); await M.dorme(.8);
  };

  // a oferenda desce, pousa e diz o seu jeito numa frase
  const poeOferenda = (chave, i) => { const g = T.tenta('mesa.oferenda', () => T.Oferendas.nova(chave)) || new THREE.Group(); const a = M.altarV();
    const topo = T.Cena.Lugar && T.Cena.Lugar.topo || 0; const fila = [[0, .1], [-.62, -.42], [.62, -.42], [0, -.72], [-.86, .1], [.86, .1]][i % 6];
    g.position.set(a.x + fila[0], a.y + topo, a.z + fila[1]); g.scale.setScalar(i ? .95 : 1.6);
    // a câmara olha muito de cima: a coisa se inclina para trás até se ver de frente (a coroa é uma coroa, não um botão)
    const d = T.Cena.camera.getWorldDirection(new THREE.Vector3()), cai = -Math.max(0, Math.asin(-d.y) - .36), dentro = new THREE.Group();
      for (const q of g.children.slice()) if (q.name !== 'pe') dentro.add(q); dentro.rotation.x = cai; g.add(dentro); T.Cena.cena.add(g); return { g, chave, y: g.position.y, base: g.scale.x }; };
  M.poeOferenda = poeOferenda;
  P.rodada = async p => {
    M.rodada = p.r; M.vale = p.vale; M.raiz.classList.remove('lutando'); if (M.baixa) { M.baixa = 0; M.arruma(); } M.frase('');
    const o = T.Regra.oferenda(p.oferenda) || { nome: p.oferenda, texto: '', v: 0 }; M.olho('mesa', .7); M.dizAltar(null); M.tensiona(); M.dizCaminho();
    const tudo = p.r === 7 ? ['Última rodada', M.placar()] : M.pontoDePartida() || (p.r === 1 && !M.breve ? ['Rodada 1', 'Sete oferendas. Quem tiver mais glória no fim, ganha.'] : null);
    if (tudo) { M.som(p.r === 7 ? 'ultima' : 'fita'); if (p.r === 7) M.efeito('ultima', { para: M.altarV() });
      await M.grande(tudo[0], tudo[1], 'alto' + (p.r === 7 ? ' perigo' : ''), p.r === 1 ? 1.9 : 1.6); }
    // as que ficaram dos empates se afastam para dar lugar
    M.of.forEach((x, i) => { const novo = [[-.62, -.42], [.62, -.42], [0, -.72], [-.86, .1], [.86, .1]][i % 5], a = M.altarV(), de = x.g.position.clone(), s0 = x.g.scale.x;
        M.anda(.4, k => { x.g.position.set(de.x + (a.x + novo[0] - de.x) * k, x.y, de.z + (a.z + novo[1] - de.z) * k); x.g.scale.setScalar(s0 + (.95 - s0) * k); }); });
    const x = poeOferenda(p.oferenda, 0); M.of.push(x); const y1 = x.y; x.g.position.y = y1 + 3.4; M.som('desce-oferenda', { ate: .55 });
    T.tenta('mesa.brasas', () => T.Cena.brasas(M.brasas = .35 + .12 * o.v));
    M.efeito('oferenda-desce', { para: V(x.g.position.x, y1, x.g.position.z), forca: o.v });
    await M.anda(.62, k => { x.g.position.y = y1 + 3.4 * (1 - k); x.g.rotation.y = (1 - k) * 2.6; }, M.curva.entra);
    M.som(T.tenta('mesa.som', () => T.Som.existe('oferenda-' + p.oferenda)) ? 'oferenda-' + p.oferenda : 'pousa'); T.Cena.treme(.18 + o.v * .06, .25);
    M.anda(.3, k => { const e = Math.sin(k * Math.PI); x.g.scale.set(x.base * (1 + e * .1), x.base * (1 - e * .16), x.base * (1 + e * .1)); }, M.curva.reta);
    const jeito = o.texto; M.dizAltar({ nome: o.nome, jeito: p.vale > (o.v || 0) ? jeito.replace(/\.$/, '') + '. E há mais no altar.' : jeito, vale: p.vale });
    await M.dorme(p.r === 1 && !M.breve ? 1.1 : .55);
  };
  // o placar da última: só promete o que o altar ainda pode dar. (uma rodada pode dobrar, e um poder dá alguma glória: por isso a folga antes do «já é sua»)
  M.FOLGA = v => v * 2 + 4;
  M.dizPlacar = (a, b, v, ele) => {
    const d = Math.abs(a - b), n = `${a} a ${b}`; if (!d) return `${n}: quem levar esta leva a mesa.`;
    if (a > b) return d > M.FOLGA(v) ? `${n}: já é sua. Esta é pela festa.` : d > v ? `${n} para você. Só uma virada enorme tira isso.` : d === v ? `${n} para você. Se perder esta, o destino desempata.` : `${n} para você, e a última vale ${v}. Segure firme.`;
    return d > M.FOLGA(v) ? `${b} a ${a}: ${ele} já ganhou. Esta é pela honra.` : d > v ? `${n}. Faltam ${d + 1} e a última vale ${v}: só dobrando a rodada.` : d === v ? `${n}. Leve esta e empata: o destino decide.` : `${n}. A última vale ${v}: leve, e a vitória é sua.`; };
  M.placar = () => M.dizPlacar(M.glorias[0], M.glorias[1], M.vale, M.nomeOutro);
  // quem ganha a partida se levar esta, contado o que ainda vem no caminho
  M.dizPonto = (a, b, v, resto, ele) => {
    const f = M.FOLGA(resto); if (a - b > M.FOLGA(v) + resto * 2) return ['Já é sua', `${a} a ${b}, e o que falta não alcança. O resto é pela festa.`, 1]; if (b - a > M.FOLGA(v) + resto * 2) return ['Fugiu', `${b} a ${a}: o que falta já não alcança. Jogue pela honra, ou entregue na pausa.`, 2];
    if (a + v > b + resto) return ['Ponto da partida', a + v > b + f ? 'Leve esta e a vitória é sua.' : 'Leve esta e só uma virada enorme a tira de você.', 1];
    if (b + v > a + resto) return ['Cuidado', b + v > a + f ? `Se ${ele} levar esta, acabou.` : `Se ${ele} levar esta, só dobrando uma rodada.`, 2]; return null; };
  M.pontoDePartida = () => { const r = M.rodada, resto = M.caminho.slice(r).reduce((s, o) => s + o.vale, 0); if (r < 4) return null; const q = M.dizPonto(M.glorias[0], M.glorias[1], M.vale, resto, M.nomeOutro); if (!q) return null;
    const k = 'avisou' + q[2] + q[0]; if (M.ditos[k]) return null; M.ditos[k] = 1; return q; };
  M.tensiona = () => { const [a, b] = M.glorias, r = M.rodada; const perto = 1 - Math.min(1, Math.abs(a - b) / 7);
    M.tensao = T.prende((r - 1) / 6 * .62 + perto * .22 + (r >= 7 ? .22 : 0), 0, 1); T.tenta('mesa.tensao', () => T.Som.tensao(M.tensao)); };

  P.compra = async p => {
    if (p.lado === 1) { const q = M.deCostas(M.povoOutro); q.vai(doMonte(1), { ja: 1 }); M.dela.push(q); M.nMonte[1]--; M.arrumaDela();
      q.vai(lugarDela(M.dela.length - 1, M.dela.length), { seg: .45 }); M.som('compra', { vol: .4, de: -.2 });
      if (p.por !== 'rodada') { if (!doPoder()) M.frase(`${esc(M.nomeOutro)} compra uma${porque(p.por)}`); await M.dorme(doPoder() ? .4 : .8); } else await M.dorme(.12); return; }
    if (p.por !== 'rodada') { M.efeito('compra', { de: M.pontoTela(M.L.monte[0].x, M.L.monte[0].y, 3), para: M.pontoTela(M.L.mao.x, M.L.mao.y, 3), povo: M.voce.povo });
      if (!doPoder()) M.frase(`Você compra uma${porque(p.por)}`, 'bom'); } M.compraUma(p.id, 0); T.tenta('mesa.prepara', () => T.Tabuleta.prepara([p.id], [])); await M.dorme(p.por === 'rodada' ? .4 : doPoder() ? .5 : .95);
  };
  // o que um poder acabou de dizer não se diz outra vez: uma chama, uma compra, vão juntas com a frase dele
  const doPoder = () => { const a = M.rolo && M.rolo[M.passoN - 1], b = M.rolo && M.rolo[M.passoN - 2]; return !!(a && (a.e === 'poder' || (['chama', 'compra'].includes(a.e) && b && b.e === 'poder'))); };
  const porque = por => { const t = por && por !== 'rodada' ? T.tenta('mesa.porque', () => T.Regra.porque ? T.Regra.porque(por) : por) : ''; return t ? ` <b>(${esc(t)})</b>` : ''; };
  P.naocompra = async p => { if (p.lado === 0) { M.frase(p.por === 'cheia' ? 'A sua mão está cheia: não cabe outra' : 'O seu monte acabou', 'mau'); await M.dorme(1); } };
  P.chama = async p => {
    M.chamas[p.lado] = p.para; const sobe = p.para > p.de; if (p.lado === 0 && p.por === 'acende') M.reserva = 0; M.dizFogos(p.lado, p.para, T.Regra.CHAMAS || 5, true);
    const b = M.L.braseiro;
    if (p.lado === 0) { M.som(sobe ? 'chama' : 'apaga', { nota: p.para });
      if (p.por !== 'acende') M.salta((sobe ? '+' : '−') + Math.abs(p.para - p.de), b.x, b.y - b.w * .6, 'fogo'); if (M.braseiro) M.braseiro.sopra(); }
    if (p.por === 'rodada' || p.por === 'acende') { await M.dorme(p.lado === 0 ? .22 : .08); return; }
    if (doPoder()) { await M.dorme(.45); return; } M.frase(`${esc(Quem(p.lado))} ${sobe ? 'ganha' : 'perde'} ${Math.abs(p.para - p.de) === 1 ? 'uma chama' : Math.abs(p.para - p.de) + ' chamas'}${porque(p.por)}`,
        (p.lado === 0) === sobe ? 'bom' : 'mau'); await M.dorme(.85);
  };

  // ------------------------------ a escolha ------------------------------
  P.escolheu = async p => {
    const vez = M.vez; let q; if (p.lado === 1) {
      const i = Math.floor(M.dela.length * (.2 + .6 * M.acaso.um())); q = M.dela.splice(Math.min(i, M.dela.length - 1), 1)[0] || M.deCostas(M.povoOutro); q.vista = 0; M.arrumaDela();
    } else { const m = M.jogada0; q = m.p; if (m.acesa && q.apagaFogo) { T.tenta('mesa.fogo', q.apagaFogo); q.apagaFogo = null; q.t.acende(0); } M.tiraDaMao(m); M.arruma(); M.dizPainel(); }
    M.duelo[p.lado] = q; q.mola = 12; M.som('desliza', { de: p.lado ? -.3 : .3, povo: q.t.povo });
    await q.vai(M.noAltar(p.lado), { seg: .52, arco: .5, curva: M.curva.vem }); if (vez !== M.vez) return; M.som('bate', { de: p.lado ? -.2 : .2, povo: q.t.povo }); T.Cena.treme(.14, .18);
  };
  P.mostra = async p => {
    if (p.por === 'roda') return M.rodaMonte(p); const q = M.duelo[p.lado]; if (!p.id) { M.frase(`${esc(M.nomeOutro)} olha a sua tabuleta por baixo da mesa`, 'mau');
      M.efeito('visao', { para: q && q.pose.p, povo: M.povoOutro }); M.reage('espia', .8); await M.dorme(1.5); return; }
    if (p.lado === 1 && q) { await T.tenta('mesa.prepara', () => T.Tabuleta.prepara([p.id], [])); q.t.olha(p.id); q.id = p.id;
      const e = M.efeito('visao', { para: q.pose.p.clone(), povo: M.voce.povo, tabuletas: [q.t] }); await ate(e.contato, .9); const a = M.noAltar(1), m = a.mundo;
      m.q.setFromEuler(new THREE.Euler(-Math.PI / 2 + .35, 0, 0)); m.p.y += .28; q.vai(a, { seg: .5, arco: .5 }); q.mostrada = 1; M.som('vira');
      M.frase(`Ela escolheu <b>${esc(nome(p.id))}</b>. O que você faz com isso?`.replace('Ela', esc(M.nomeOutro)), 'bom'); await M.dorme(1.5); M.revelada = p.id; M.dizPainel(); }
  };
  P.ve = async p => { if (p.o === 'mao' && p.lado === 0 && p.ids) { M.frase(`As tabuletas de ${esc(M.nomeOutro)} estão à vista`, 'bom');
      await T.tenta('mesa.prepara', () => T.Tabuleta.prepara(p.ids)); M.mostraDela(p.ids); await M.dorme(1.2); } else if (p.o === 'mao') {
        M.frase(`${esc(M.nomeOutro)} vê a sua mão nesta rodada`, 'mau'); await M.dorme(1.2); } else if (p.lado === 0) {
          M.frase(`Nesta rodada, ${esc(M.nomeOutro)} mostra primeiro`, 'bom'); await M.dorme(1.1); } else { M.frase(`Nesta rodada, você mostra primeiro`, 'mau'); await M.dorme(1.1); } };
  P.seveem = async () => { M.frase('Os dois queriam olhar primeiro: ninguém olha'); await M.dorme(1.2); };
  M.mostraDela = ids => { M.maoDela = ids.slice();
    ids.forEach((id, i) => { const p = M.dela[i]; if (!p) return; T.tenta('mesa.olha', () => p.t.olha(id)); p.id = id; p.vista = 1; }); M.arrumaDela(); M.raiz.classList.add('mao-aberta'); };
  M.escondeDela = () => { M.maoDela = null; M.raiz.classList.remove('mao-aberta'); for (const p of M.dela) p.vista = 0; M.arrumaDela(); };

  P.milagre = async p => {
    const m = T.Regra.MILAGRES[p.povo] || {}; if (p.lado === 0) { M.armado = null; M.usouMilagre = 1; M.dizMilagre(); } M.som('milagre', { povo: p.povo });
    const b = M.L.duelo[p.lado]; const de = p.lado === 0 ? M.pontoTela(M.L.monte[0].x - 60 * M.L.u, M.L.monte[0].y, 4) : M.pontoTela(M.L.leque.x, M.L.leque.y, 5);
    const e = M.efeito('milagre-' + p.povo, { de, para: M.altarV(), povo: p.povo, tabuletas: M.duelo.filter(Boolean).map(q => q.t) });
    M.grande(m.nome || 'Milagre', (p.lado === 0 ? 'O seu milagre' : M.nomeOutro + ' usa o milagre') + ': «' + (m.texto || '').replace(/^em segredo: /, '').replace(/\.$/, '') + '»',
      'baixo ' + (p.lado ? 'perigo' : ''), 2.1); if (p.lado === 1) M.reage('milagre', 1); await ate(e.contato, 1.6); await M.dorme(1.2);
    if (p.povo === 'classico' && p.alvo) { const velha = M.of.pop(); const nova = poeOferenda(p.alvo, 0); nova.g.scale.setScalar(.01);
      M.anda(.7, k => { if (velha) { velha.g.position.y = velha.y + k * 2.4; velha.g.scale.setScalar(Math.max(.01, velha.base * (1 - k)));
            } nova.g.scale.setScalar(Math.max(.01, nova.base * k)); nova.g.rotation.y = (1 - k) * 5;
            }).then(() => velha && velha.g.parent && velha.g.parent.remove(velha.g)); M.of.push(nova); const i = M.rodada - 1;
            [M.caminho[i], M.caminho[i + 1]] = [M.caminho[i + 1], M.caminho[i]]; M.caminho.forEach((c, k) => { c.i = k; }); M.dizCaminho(); await M.dorme(.8); }
  };

  // ------------------------------ o virar ------------------------------
  // a Roda: a de cima do monte sobe, se mostra entre as duas e volta para o monte
  M.rodaMonte = async p => {
    const l = p.lado, d = M.L.duelo[l], c = meio(), dizer = `Em cima ${l ? 'do monte de ' + esc(M.nomeOutro) : 'do seu monte'}: <b>${esc(nome(p.id))}</b>, força ${M.forcaReal(l, p.id)}`;
    await T.tenta('mesa.prepara', () => T.Tabuleta.prepara([p.id], [])); const q = M.nova(p.id, { ouro: !l && !!(M.voce.ouro || {})[p.id], verso: l ? M.povoOutro : M.voce.povo }); q.vai(doMonte(l), { ja: 1 });
    M.som('desliza', { de: l ? -.3 : .3 }); q.vai({ tela: { x: c.x, y: c.y + 8 * M.L.u, w: d.w * .72, ry: 0, rz: 0, prof: M.PROF + .1 } }, { seg: .6, arco: .1 }); await M.dorme(.42);
    M.som('vira'); M.frase(dizer, l ? 'mau' : 'bom'); await M.dorme(1.5); q.vai(doMonte(l), { seg: .4 }).then(() => q.tira(0)); await M.dorme(.3);
  };
  P.vira = async p => {
    M.som('rufar', { ate: 1.5 }); M.f = p.f.slice(); M.lutam = p.ids.slice(); M.dizAltar(null); M.convida(''); M.raiz.classList.add('lutando'); M.baixa = 1; M.arruma();
    M.frase(''); M.diz(''); T.tenta('mesa.prepara', () => T.Tabuleta.prepara(p.ids)); const espera = T.tenta('mesa.prepara', () => T.Tabuleta.prepara([p.ids[1]]));
    M.olho('duelo', 1); T.Cena.escurece(.35, .8); T.Cena.brasas(1); const [a, b] = M.duelo; if (b && !b.mostrada) T.tenta('mesa.olha', () => { b.t.olha(p.ids[1]); });
    if (b) b.id = p.ids[1]; await espera;
    // as duas sobem do altar, ainda de costas, e a luz escapa pela beirada
    [0, 1].forEach(l => { const q = M.duelo[l]; if (!q) return; const x = q.mostrada ? 0 : Math.PI;
        q.vai(noDuelo(l, { ry: x, w: M.L.duelo[l].w * .9, y: M.L.duelo[l].y + 8 * M.L.u }), { seg: .75, arco: .15 }); });
    const ef = M.efeito('virar', { de: a && a.t, para: b && b.t, tabuletas: M.duelo.filter(Boolean).map(q => q.t), forca: M.vale });
    M.anda(1.15, k => { for (const q of M.duelo) if (q) q.t.brilho(k * k * 1.1); }, M.curva.reta);
    M.duelo.forEach(q => { if (q) { const t0 = M.t;
          q.extra = c => { const k = Math.min(1, (M.t - t0) / 1.2);
            return { x: c.x + Math.sin(M.t * 57 + q.obj.id) * 1.6 * k * M.L.u, rz: c.rz + Math.sin(M.t * 49 + q.obj.id) * .012 * k }; }; } }); await M.dorme(1.2);
    // e viram juntas, com um golpe
    M.som('vira', { ate: .16 }); [0, 1].forEach(l => { const q = M.duelo[l]; if (!q) return; q.extra = null; const de = q.cur.ry; q.mola = 18; q.vai(noDuelo(l));
        if (de) M.anda(.3, k => { q.cur.ry = de * (1 - k); q.alvo.tela.ry = q.cur.ry; q.alvo.tela.w = M.L.duelo[l].w * (1 + .16 * Math.sin(k * Math.PI)); },
          M.curva.vem).then(() => { q.alvo.tela.ry = 0; q.alvo.tela.w = M.L.duelo[l].w; }); }); await M.dorme(.19);
    M.som('vira-bate', { vol: 1 }); T.Cena.treme(.5, .4); T.Cena.escurece(0, .5);
    M.anda(.8, k => { for (const q of M.duelo) if (q) q.t.brilho(1.1 * (1 - k)); }, M.curva.reta); await M.dorme(.15);
    [0, 1].forEach(l => { const q = M.duelo[l]; if (!q) return; T.tenta('mesa.forca', () => q.t.forca(p.f[l])); M.placa(l, p.f[l], nome(p.ids[l])); });
    for (const l of [0, 1]) if (p.acesas[l]) { const q = M.duelo[l]; M.som('acende', { de: l ? -.3 : .3 });
      M.efeito('acende', { para: q.t, de: q.t, povo: povoDe(p.ids[l]), tabuletas: [q.t] });
      q.apagaFogo = T.tenta('mesa.fogo', () => T.Efeitos.poe('chama', q.obj, { povo: povoDe(p.ids[l]), tabuleta: q.t })) || null; M.anda(.5, k => q.t.acende(k));
      const f = M.fita(`${M.fig.chama} Acesa`, lugarFita(l).x, lugarFita(l).y, '#b5500f'); M.dorme(1.4).then(f); }
    ate(ef.fim, 1); if (p.acesas[1]) M.reage('acendeu', .5); if (M.rodada === 2 && !M.roteiro && !M.lembra().pressa) M.diz('Com pressa? Toque na mesa.', 2.6);
    await M.dorme(p.acesas[0] || p.acesas[1] ? 1.05 : .7);
  };

  P.destino = async p => {
    M.som('destino', { povos: M.lutam.map(povoDe) }); T.Cena.escurece(.6, .5);
    const e = M.efeito('destino', { de: M.duelo[0] && M.duelo[0].t, para: M.duelo[1] && M.duelo[1].t, povos: M.lutam.map(povoDe), povo: povoDe(M.lutam[0]),
        tabuletas: M.duelo.filter(Boolean).map(q => q.t), nome: p.chave });
    T.diz('mesa.destino', p.chave); M.destinos.push(p.chave); await M.grande(p.nome, `${nome(M.lutam[0])} e ${nome(M.lutam[1])}`, 'destino baixo', 1.9);
    M.frase(esc(p.linha), 'destino'); T.Cena.escurece(0, .6); await ate(e.fim, .6); await M.dorme(1.9);
  };

  // ------------------------------ os poderes ------------------------------
  const nomePoder = (p, n) => { const x = T.Regra.PODERES[p]; return x ? x.palavra + (x.num && n ? ' ' + n : '') : p; };
  const iconeDe = {}; const icone = p => { const x = T.Regra.PODERES[p] || {}; const k = p;
    if (iconeDe[k] === undefined) { const c = T.tenta('mesa.icone', () => T.Tabuleta.icone(p, 64, '#ffe3a8'));
      try { iconeDe[k] = c && c.toDataURL ? `<img src="${c.toDataURL()}" alt="">` : ''; } catch (e) { iconeDe[k] = ''; } } return iconeDe[k]; };
  M.iconePoder = icone; M.nomePoder = nomePoder;
  const CONTRA = { golpe: 1, raio: 1, queda: 1, troca: 1, balanca: 1, egide: 1, vento: 1, vinho: 1, noite: 1, usurpa: 1, provoca: 1, furto: 1, devora: 1, maldicao: 1,
    visao: 1, martelo: 1, eco: 1, avesso: 1, escudo: 1, mao: 1 };
  // por que um poder não veio, em três palavras
  const NADA = { furia: l => l ? 'ganhou a anterior' : 'você não perdeu a anterior', virada: l => l ? 'não está atrás' : 'você não está atrás', legiao: () => 'nenhuma rodada vencida',
    bando: () => 'nenhum outro herói na mão', alto: () => 'a rodada vale pouco', cacada: () => 'o submundo está vazio', matador: () => 'a outra não é criatura',
      desafia: () => 'a outra não é deus',
    avesso: () => 'as duas são da mesma raridade', sacrificio: () => 'a mão está vazia', roda: () => 'o monte acabou', enxame: () => 'nenhuma formiga antes' };
  P.poder = async p => {
    const l = p.lado, eu = M.duelo[l], ela = M.duelo[1 - l], pd = T.Regra.PODERES[p.p] || {}, onde = lugarFita(l);
    const cor = p.acesa ? '#b5500f' : l ? '#8d2417' : '#8a5a18';
    const tiraFita = M.fita(`${p.acesa ? M.fig.chama : icone(p.p)}<span>${esc(nomePoder(p.p, p.n))}</span>`, onde.x, onde.y, cor); M.som('fita', { de: l ? -.3 : .3, vol: .6 });
    if (p.nada) { M.frase(`${esc(nomePoder(p.p))} de ${esc(p.nome)}: <b>hoje não</b>${NADA[p.p] ? ' (' + NADA[p.p](l) + ')' : ''}`); await M.dorme(1); tiraFita();
      return; } if (p.segura) {
      M.frase(`<b>${esc(p.nome)}</b> não se abala`); M.efeito('firme', { para: eu && eu.t, de: eu && eu.t, povo: povoDe(M.lutam[l]), tabuletas: [eu && eu.t] });
      await M.dorme(1.1); tiraFita(); return; }
    let faz = T.tenta('mesa.texto', () => (p.acesa && pd.aceso ? pd.aceso : pd.texto)(p.n || 0)) || '';
    if (p.p === 'mao') faz = p.alvo === 'volta' ? 'a outra volta para a mão, e a rodada empata.' : 'a rodada vale o dobro.';
    if (p.p === 'primeira' && p.alvo) faz = `usa o poder de ${nome(p.alvo)}.`;
    M.frase(`<b>${esc(p.nome)}:</b> ${esc(faz.replace(/\.$/, ''))}`);
    if (eu) { const c = eu.cur; eu.extra = a => ({ w: a.w * 1.07, prof: a.prof }); M.dorme(.8).then(() => { eu.extra = null; }); }
    if (p.lado === 1) M.reage('poder', .25); const e = M.efeito(p.p, {
        de: eu && eu.t, para: CONTRA[p.p] ? (ela && ela.t) : (eu && eu.t), forca: p.n || 1, povo: povoDe(M.lutam[l]),
          cor: T.tenta('mesa.cor', () => T.Tabuleta.cor(povoDe(M.lutam[l])).metal), tabuletas: [eu && eu.t, ela && ela.t], lado: l, acesa: p.acesa });
          M.som(p.p, { de: l ? -.3 : .3, povo: povoDe(M.lutam[l]) });
    await ate(e.contato, 1.6); const segue = M.fita0() && ['forca', 'apaga', 'valor', 'gloria', 'compra'].includes(M.fita0().e); if (!segue) await M.dorme(.75); M.dorme(.9).then(tiraFita);
  };
  M.fita0 = () => M.rolo && M.rolo[M.passoN + 1];
  P.forca = async p => { await M.poeForca(p.lado, p.de, p.para, T.tenta('mesa.porque', () => T.Regra.porque ? T.Regra.porque(p.por) : p.por));
    if (!T.Regra.PODERES[p.por]) M.frase(`${esc(p.nome || T.Regra.porque(p.por))}: <b>${esc(nome(M.lutam[p.lado]))}</b> vai de ${p.de} a ${p.para}`);
    await M.dorme(M.fita0() && M.fita0().e === 'forca' ? .5 : .8); };
  P.apaga = async p => { const q = M.duelo[p.lado];
    if (p.o === 'chama' && q) { if (q.apagaFogo) { T.tenta('mesa.fogo', q.apagaFogo); q.apagaFogo = null; } M.anda(.5, k => q.t.acende(1 - k)); } M.som('apaga');
    M.efeito('apaga', { para: q && q.t, de: q && q.t, tabuletas: [q && q.t], forca: 1 }); if (q) M.anda(.4, k => q.t.escurece && q.t.escurece(k * .35));
    const n = nome(M.lutam[p.lado]); M.frase(p.o === 'chama' ? `A chama de <b>${esc(n)}</b> se apaga` :
      `O poder de <b>${esc(n)}</b> não vale${p.nome ? ': ' + esc(p.nome) + ' o calou' : ''}${p.o !== 'chama' && q && q.apagaFogo ? '. A chama ainda vale' : ''}`); await M.dorme(1); };
  P.valor = async p => { M.vale = p.para; M.som('valor', { nota: p.para }); const c = meio(); M.salta('vale ' + p.para, c.x, c.y - 10 * M.L.u);
    M.efeito('valor', { para: M.altarV(), forca: p.para }); T.Cena.brasas(1); T.Cena.treme(.2, .3);
    M.frase(`${esc(p.nome || T.Regra.porque(p.por))}: ${p.depois ? 'no altar já há' : 'a rodada vale'} <b>${p.para}</b>`); const b = M.el.altar.querySelector('.vale');
    if (b) b.textContent = p.para; await M.dorme(1.1); };

  // ------------------------------ a batida ------------------------------
  P.duelo = async p => {
    const [a, b] = M.duelo, D = M.L.duelo, u = M.L.u, c = meio(), v = p.vence; const [fa, fb] = p.f; M.olho('batida', .5); M.fitas0(); T.Cena.escurece(.22, .3); await M.dorme(.35);
    // recuam, tomam força, e se encontram no meio (o recuo é o que a tela deixa: o número nunca sai dela; onde falta largura, sobem mais)
    const rec = Math.min(.30, Math.max(.05, D[1].x / D[1].w - .55)), sobe = (.30 - rec) * 70 * u;
    const vai = (q, l, k, giro) => { const d = D[l], x0 = d.x, s = l ? -1 : 1; q.mola = 40; const t = q.alvo.tela; t.x = x0 + s * k * d.w * rec;
      t.rz = (l ? .035 : -.035) + s * giro; t.y = d.y - k * sobe; };
    M.som('recua'); await M.anda(.34, k => { vai(a, 0, k, -k * .10); vai(b, 1, k, k * .10); }, M.curva.sai);
    M.som('batida', { ate: .13, forca: Math.max(fa, fb), povos: M.lutam.map(povoDe) });
    const perto = .52; await M.anda(.15, k => {
        [a, b].forEach((q, l) => { const d = D[l], s = l ? -1 : 1, x1 = c.x + s * d.w * perto, t = q.alvo.tela;
            q.cur.x = t.x = d.x + s * d.w * rec + (x1 - d.x - s * d.w * rec) * k; q.cur.y = t.y = d.y - sobe + (c.y - d.y + sobe) * k; q.cur.rz = t.rz = s * .14 * k; }); }, M.curva.entra);
    const pt = M.pontoTela(c.x, c.y, M.aoAltar() * .66 - .15); const dif = Math.min(7, Math.abs(fa - fb)); T.Cena.treme(.5 + dif * .08, .4);
    M.efeito('batida', { de: v >= 0 ? M.duelo[v].t : a.t, para: v >= 0 ? M.duelo[1 - v].t : b.t, ponto: pt, forca: Math.abs(fa - fb),
        povo: v >= 0 ? povoDe(M.lutam[v]) : '', tabuletas: [a.t, b.t], empate: v < 0 });
    // o contato se vê: oito centésimos parados, e a frase só quando a poeira baixa
    const fala = () => M.frase(M.sentenca(p), v < 0 ? '' : v === 0 ? 'bom' : 'mau'); await M.dorme(.08); if (v < 0) M.dorme(.3).then(fala);
    if (v < 0) { M.som('empate'); await M.anda(.55, k => {
          [a, b].forEach((q, l) => { const d = D[l], s = l ? -1 : 1, t = q.alvo.tela; t.x = d.x + s * d.w * .10 * Math.sin(k * Math.PI); t.y = d.y; t.rz = l ? .035 : -.035;
              q.mola = 14; }); }, M.curva.sai); M.reage('empate', .5); T.Cena.escurece(0, .4); await M.dorme(1.1); return; }
    const w = M.duelo[v], q = M.duelo[1 - v], salva = depois('volta', x => x.lado === 1 - v) || depois('rouba', x => x.id === M.lutam[1 - v]);
    M.el['placa' + v].classList.add('vence'); M.el['placa' + (1 - v)].classList.add('perde');
    const s = v ? -1 : 1, dq = D[1 - v], dw = D[v]; w.mola = 13; w.alvo.tela.x = dw.x - s * dw.w * .10; w.alvo.tela.y = dw.y; w.alvo.tela.rz = 0; q.mola = 10;
    q.alvo.tela.x = dq.x - s * dq.w * .16; q.alvo.tela.y = dq.y + 10 * u; q.alvo.tela.rz = s * .16; if (q.apagaFogo) { T.tenta('mesa.fogo', q.apagaFogo); q.apagaFogo = null; }
    // a que venceu assenta com um pulinho
    M.anda(.42, k => { w.alvo.tela.y = dw.y - Math.sin(k * Math.PI) * 15 * u; w.alvo.tela.w = dw.w * (1 + .05 * Math.sin(k * Math.PI)); }, M.curva.reta);
    await M.anda(.34, k => q.t.racha(k), M.curva.sai); fala(); M.som('racha', { povo: q.t.povo }); if (salva) { await M.dorme(.5); await M.anda(.4, k => q.t.racha(1 - k)); } else {
      await M.dorme(.22); M.som('quebra', { povo: q.t.povo }); q.quebrou = 1;
      const fim = T.tenta('mesa.quebra', () => q.t.quebra({ de: pt, forca: Math.min(1.4, .5 + Math.abs(fa - fb) * .09) })); await ate(Promise.resolve(fim), .8); M.placa(1 - v, null); }
    if (v === 1) M.reage('venceu', .55); else M.reage('perdeu', .6); T.Cena.escurece(0, .5); await M.dorme(.55);
  };
  M.fitas0 = () => { for (const f of [...M.el.fitas.children]) if (f.classList.contains('mz-fita')) { f.classList.add('vai'); setTimeout(() => f.remove(), 350); } };
  const artigo = n => /^(O|A|Os|As) /.test(n) ? n.charAt(0).toLowerCase() + n.slice(1) :
    (/(ânfora|lamparina|flauta|cesta|máscara|lira|taça|arca)/i.test(n.split(' ')[0]) ? 'a ' : 'o ') + n.charAt(0).toLowerCase() + n.slice(1);
  // o porquê, numa linha: os números primeiro, de quem é, e a exceção se houve
  M.sentenca = p => {
    const [a, b] = p.f, o = M.of.length ? T.Regra.oferenda(M.of[M.of.length - 1].chave) : null, n = o ? artigo(o.nome) : 'a oferenda',
      N = n.charAt(0).toUpperCase() + n.slice(1), fem = /^a /.test(n); const v = p.vence;
      const dest = M.rolo.slice(0, M.passoN).reverse().find(x => x.e === 'destino' || x.e === 'vira'); const porDestino = dest && dest.e === 'destino' && dest.vence != null;
    if (v < 0) return porDestino ? `<b>${esc(dest.nome)}</b>: ninguém leva. ${N} fica no altar` : a === b ? `<b>${a} a ${b}</b>: empate. ${N} fica no altar` :
      `<b>${a} contra ${b}</b>, mas ninguém leva: ${esc(n)} fica no altar`;
    const g = v === 0 ? a : b, q = v === 0 ? b : a, dele = v === 0 ? `${n} é ${fem ? 'sua' : 'seu'}` : `${M.nomeOutro} leva ${n}`;
    if (porDestino) return `<b>${esc(dest.nome)}</b>: ${esc(dele)}`;
    if (p.por === 'pesagem') return `<b>${g} contra ${q}</b>, mas a Pesagem prefere a mais leve (${esc(nome(M.lutam[v]))}): ${esc(dele)}`;
    if (p.por === 'juiz') return `<b>${g} a ${q}</b>, e no empate manda a Justiça de ${esc(nome(M.lutam[v]))}: ${esc(dele)}`;
    if (p.fraca && g < q) return `<b>${g} contra ${q}</b>. Hoje vence a mais fraca: ${esc(dele)}`;
    if (g === q) return `<b>${g} a ${q}</b>, e o empate é de ${esc(nome(M.lutam[v]))}: ${esc(dele)}`; return `<b>${g} contra ${q}</b>: ${esc(dele)}`;
  };

  P.leva = async p => {
    const alvo = M.el['gloria' + p.lado].getBoundingClientRect(), x1 = alvo.left - M.L.x0 + alvo.width / 2, y1 = alvo.top - M.L.y0 + alvo.height / 2;
    M.raiz.classList.add('contando'); T.tenta('mesa.brasas', () => T.Cena.brasas(M.brasas = .13)); M.som('voa', { de: p.lado ? -.2 : .2 }); const todas = M.of.splice(0); const fim = M.pontoTela(x1, y1, 3.2);
    const dc = { lado: p.lado, id: M.lutam[p.lado], of: p.oferendas[p.oferendas.length - 1], pontos: p.pontos }; M.decidiu = dc;
    M.maior = M.maior || []; if (!(M.maior[p.lado] && M.maior[p.lado].pontos > dc.pontos)) M.maior[p.lado] = dc;
    if (p.lado === 0) { const id = M.lutam[0]; M.venceramMinhas.push(id); if (!M.melhor || p.pontos > M.melhor.pontos) M.melhor = { id, pontos: p.pontos, f: M.f[0] }; }
    const e = M.efeito('gloria', { de: M.altarV().add(V(0, .4, 0)), para: fim, forca: p.pontos, povo: p.lado ? M.povoOutro : M.voce.povo, lado: p.lado, inicio: .64 + (todas.length - 1) * .12 });   // (cada moeda chega quando o seu ponto se conta)
    await Promise.all(todas.map((o, i) => { const de = o.g.position.clone(), s0 = o.g.scale.x;
          return M.dorme(i * .12).then(() => M.anda(.62, k => { o.g.position.lerpVectors(de, fim, k); o.g.position.y += Math.sin(k * Math.PI) * .55; o.g.rotation.y = k * 5;
                o.g.scale.setScalar(Math.max(.02, s0 * (1 - k * .82))); }, M.curva.vem)).then(() => { if (o.g.parent) o.g.parent.remove(o.g); }); }));
    for (const o of p.oferendas) M.ganhas[p.lado].push(o); M.dizGanhos(p.lado); const c = M.caminho;
    for (let i = 0; i < M.rodada; i++) if (c[i] && c[i].dono == null && p.oferendas.includes(c[i].chave)) c[i].dono = p.lado; M.dizCaminho();
    await M.contaGloria(p.lado, p.de != null ? p.de : p.gloria - p.pontos, p.gloria); M.raiz.classList.remove('contando'); await ate(e.fim, .1); await M.dorme(.35);
  };
  // a glória sobe um por um, cada um com a sua nota
  M.contaGloria = async (lado, de, para) => { const s = Math.sign(para - de);
    for (let g = de; g !== para;) { g += s; M.glorias[lado] = g; M.dizGloria(lado, g, true);
      M.som(s > 0 ? 'gloria' : 'menos', { nota: s > 0 ? g - de - 1 : 0, de: lado ? -.2 : .2 }); await M.dorme(.17); } M.glorias[lado] = para; M.dizGloria(lado, para); };
  P.empata = async p => { M.vale = p.vale != null ? p.vale : M.vale; const x = M.of[M.of.length - 1];
    if (x) M.anda(.5, k => { x.g.position.y = x.y + Math.abs(Math.sin(k * Math.PI * 2)) * .22 * (1 - k); }); M.som('pousa', { vol: .6 }); await M.dorme(.5); };
  P.volta = async p => {
    const l = p.lado; let q = M.duelo[l]; const daMesa = p.de !== 'submundo' && q; if (daMesa) { M.duelo[l] = null; M.placa(l, null); } M.som('volta');
    M.efeito(p.por === 'renasce' ? 'renasce' : p.por === 'milagre' ? 'guia' : 'volta', { para: q && q.t, de: q && q.t, povo: povoDe(p.id), tabuletas: [q && q.t] });
    M.frase(`<b>${esc(nome(p.id))}</b> volta para a mão${l ? ' de ' + esc(M.nomeOutro) : ''}${p.mais ? ` com +${p.mais}` : ''}${porque(p.por === 'milagre' ? '' : p.por)}`,
      l ? '' : 'bom'); await M.dorme(p.por === 'renasce' ? .8 : .3); if (!daMesa) { const i = M.sub[l].indexOf(p.id); if (i >= 0) M.sub[l].splice(i, 1); }
    if (l === 0) { if (!q || !daMesa) { q = M.nova(p.id, { ouro: !!(M.voce.ouro || {})[p.id] }); q.vai(noSub(0), { ja: 1 }); } if (q.apagaFogo) {
        T.tenta('mesa.fogo', q.apagaFogo); q.apagaFogo = null; } q.t.racha && q.t.racha(0);
      q.t.escurece && q.t.escurece(0); q.t.acende(0); q.mostrada = 0; T.tenta('mesa.forca', () => q.t.forca(M.forcaReal(0, p.id)));
      const m = M.poeNaMao(p.id, q, !!(M.voce.ouro || {})[p.id]); M.arruma(); const alvo = q.alvo; q.vai(alvo, { seg: .6, arco: .3 }); }
    else { if (daMesa) { q.t.racha && q.t.racha(0); } else { q = M.deCostas(M.povoOutro); q.vai(noSub(1), { ja: 1 }); } if (q.apagaFogo) {
        q.apagaFogo(); q.apagaFogo = null; } q.t.acende(0); q.mostrada = 0; M.dela.push(q); M.arrumaDela(); q.vai(lugarDela(M.dela.length - 1, M.dela.length), { seg: .6 });
        } M.dizMontes(); await M.dorme(.75);
  };
  M.forcaReal = (l, id) => { const f = M.s && T.Regra.forcaDe ? T.tenta('mesa.f', () => T.Regra.forcaDe(M.s, l, id)) : null; return f == null ? (T.CARTAS[id] || {}).f || 0 : f; };
  const noSub = l => { const m = M.L.monte[l]; return { tela: { x: m.x, y: l ? m.y : m.y - 62 * M.L.u, w: 40 * M.L.u, rx: -.5, prof: M.PROF + .2 } }; };
  P.cai = async p => {
    const l = p.lado, q = M.duelo[l]; M.duelo[l] = null; M.placa(l, null); M.sub[l].push(p.id); if (!q) return;
    if (q.apagaFogo) { T.tenta('mesa.fogo', q.apagaFogo); q.apagaFogo = null; } if (q.quebrou) { M.dorme(1.2).then(() => q.tira(0)); M.poeSub(l); M.dizMontes(); return; }
    M.anda(.3, k => q.t.acende(0)); M.som('cai', { vol: .5 }); q.vai(noSub(l), { seg: .5 }).then(() => { q.tira(0); M.poeSub(l); }); M.dizMontes(); await M.dorme(.28);
  };
  // a de cima do seu submundo, à vista
  M.poeSub = l => { if (l) return; const id = M.sub[0][M.sub[0].length - 1];
    if (M.topoSub) { if (M.topoSub.id === id) return; M.topoSub.tira(0); M.topoSub = null; } if (!id) return; const p = M.topoSub = M.nova(id, {});
    p.vai(noSub(0), { ja: 1 }); if (p.t.escurece) p.t.escurece(.3); };
  P.rouba = async p => {
    const l = p.lado; M.efeito('furto', { de: M.pontoTela(M.L.leque.x, M.L.leque.y, 4), para: M.pontoTela(M.L.mao.x, M.L.mao.y, 4), povo: povoDe(p.id) }); M.som('furto');
    M.frase(l === 0 ? `<b>${esc(nome(p.id))}</b> agora é sua` : `${esc(M.nomeOutro)} toma <b>${esc(nome(p.id))}</b> de você`, l === 0 ? 'bom' : 'mau');
    const iD = M.duelo.findIndex(q => q && q.id === p.id); let q = null; if (iD >= 0) { q = M.duelo[iD]; M.duelo[iD] = null; M.placa(iD, null); }
    if (l === 0) { if (!q) { q = M.dela.pop() || M.deCostas(povoDe(p.id)); q.t.olha(p.id); q.id = p.id; } q.t.racha && q.t.racha(0); q.t.acende(0);
      M.poeNaMao(p.id, q, false); M.arruma(); q.vai(q.alvo, { seg: .7 }); M.arrumaDela(); }
    else { const m = q ? null : M.naMao(p.id);
      if (m) { q = m.p; M.tiraDaMao(m); M.arruma(); } if (q) { M.dela.push(q); M.arrumaDela(); q.vai(lugarDela(M.dela.length - 1, M.dela.length), { seg: .7 }); } } await M.dorme(1.3);
  };
  P.naovolta = async p => { M.frase(`A sua mão já está cheia: <b>${esc(nome(p.id))}</b> fica no submundo`.replace('A sua mão', p.lado ? 'A mão de ' + esc(M.nomeOutro) : 'A sua mão')); await M.dorme(1.1); };
  P.perde = async p => {
    const l = p.lado; M.efeito(p.por === 'devora' ? 'devora' : 'sacrificio', {
        de: l ? M.pontoTela(M.L.leque.x, M.L.leque.y, 4) : M.pontoTela(M.L.mao.x, M.L.mao.y, 4), para: M.duelo[l] ? M.duelo[l].t : M.altarV(), povo: povoDe(p.id) });
        M.som(p.por === 'devora' ? 'devora' : 'sacrificio'); let q; if (l === 0) { const m = M.naMao(p.id); if (m) { q = m.p; M.tiraDaMao(m); M.arruma(); } } else {
          q = M.dela.pop(); if (q) { q.t.olha(p.id); q.id = p.id; M.arrumaDela(); } }
    M.frase(p.por === 'devora' ? `<b>${esc(nome(M.lutam[1 - l]))}</b> devora ${esc(nome(p.id))} ${l ? 'na mão de ' + esc(M.nomeOutro) : 'na sua mão'}` : `<b>${esc(nome(p.id))}</b> vai ao fogo`,
      l === 0 && p.por === 'devora' ? 'mau' : ''); M.sub[l].push(p.id);
      if (q) { const c = meio(); q.vai({ tela: { x: c.x, y: M.L.altar.y + 40 * M.L.u, w: M.L.carta, rz: .2, prof: 5 } }, { seg: .45 }).then(() => q.tira(.5));
        } M.poeSub(l); M.dizMontes(); await M.dorme(1.2);
  };
  P.conjunto = async p => { M.som('conjunto'); M.efeito('conjunto', { para: M.altarV(), povo: p.lado ? M.povoOutro : M.voce.povo, forca: p.pontos, nome: p.chave });
    T.diz('mesa.conjunto', p.chave); M.conjuntos.push(p.chave);
    M.frase(''); await M.grande(p.nome, `${p.linha || ''} ${p.lado ? M.nomeOutro + ' ganha' : 'Você ganha'} ${p.pontos} de glória.`, 'baixo ' + (p.lado ? 'perigo' : ''), 2.5); };
  P.gloria = async p => { const sobe = p.para > p.de;
    M.efeito('gloria', { de: M.altarV(), para: M.pontoTela(...M.lugarDe('gloria' + p.lado), 3.2), forca: Math.abs(p.para - p.de), povo: p.lado ? M.povoOutro : M.voce.povo,
        lado: p.lado, inicio: .5 }); if (p.por !== 'conjunto') M.frase(`${esc(Quem(p.lado))}: <b>${sobe ? '+' : '−'}${Math.abs(p.para - p.de)}</b> de glória${porque(p.por)}`,
          (p.lado === 0) === sobe ? 'bom' : 'mau'); await M.dorme(.45); await M.contaGloria(p.lado, p.de, p.para); await M.dorme(.7); };
  M.lugarDe = n => { const r = M.el[n].getBoundingClientRect(); return [r.left - M.L.x0 + r.width / 2, r.top - M.L.y0 + r.height / 2]; };

  // ------------------------------ o dobro e o fim ------------------------------
  P.dobra = async p => { const n = M.el.no; n.classList.add('puxa'); M.som('dobra'); T.Cena.treme(.6, .4); M.efeito('dobra', { para: M.altarV(), forca: p.vale });
    setTimeout(() => n.classList.remove('puxa'), 700); if (p.lado === 1) M.reage('dobra', 1);
    await M.grande(p.lado === 0 ? 'Você puxou o nó!' : M.nomeOutro + ' puxou o nó!', `O prêmio desta mesa passaria a ×${p.vale}.`, 'baixo perigo', 1.5); };
  P.responde = async p => { if (p.aceita) { M.som('aceita'); M.reage(p.lado === 1 ? 'aceita' : 'aceitaram', 1);
      M.frase(p.lado === 1 ? `${esc(M.nomeOutro)} aceita` : 'Você aceita'); await M.dorme(1); } else { M.som('recusa'); M.reage(p.lado === 1 ? 'recusa' : 'recusaram', 1);
      M.frase(p.lado === 1 ? `${esc(M.nomeOutro)} entrega as tabuletas` : 'Você entrega a partida', p.lado === 1 ? 'bom' : 'mau'); await M.dorme(1.6); } };
  P.aposta = async p => { M.aposta = p.vale; M.dizNo(); M.salta('×' + p.vale, ...M.lugarDe('no')); await M.dorme(.6); };
  P.desiste = async p => { M.frase(p.lado === 0 ? 'Você entrega a partida' : `${esc(M.nomeOutro)} entrega a partida`); await M.dorme(.8); };
  P.destinofinal = async p => {
    M.raiz.classList.add('lutando'); M.baixa = 1; M.arruma(); M.som('destinofinal'); M.olho('duelo', .8);
    const altar = p.por === 'altar'; M.frase('');
    // (ninguém levou a última, e quem ganhou já se sabe: conta-se numa linha, sem girar nada)
    if (altar && Math.abs(M.glorias[0] - M.glorias[1]) > M.vale) { M.lutam = p.ids.slice(); M.f = p.f.slice(); M.raiz.classList.remove('lutando'); M.frase(`Ninguém levou a última. Sai uma de cada monte: <b>${p.f[0]} a ${p.f[1]}</b>`); await M.dorme(1.6); return; }   // (o empate da última decide quem leva o altar; a glória igual, a partida)
    if (M.girou) await M.grande('Outra vez!', '', 'destino alto', .8); else await M.grande('A tabuleta do destino', (altar ? 'Ninguém levou a última.' : 'Glória igual.') + ' Sai a de cima de cada monte: a mais forte leva ' +
      (altar ? 'o que ficou no altar.' : 'a partida.'), 'destino alto', 2.6); M.girou = 1;
    await T.tenta('mesa.prepara', () => T.Tabuleta.prepara(p.ids)); M.f = p.f.slice(); M.lutam = p.ids.slice();
    for (const l of [1, 0]) { const q = M.nova(p.ids[l], { verso: l ? M.povoOutro : M.voce.povo }); q.vai(doMonte(l), { ja: 1 }); M.duelo[l] = q; q.vai(noDuelo(l, { ry: Math.PI }), { seg: .8, arco: .2 });
      M.som('desliza'); await M.dorme(.5); } M.som('rufar', { ate: 1.3 }); M.anda(1.3, k => M.duelo.forEach(q => q.t.brilho(k)), M.curva.reta); await M.dorme(1.35);
    for (const l of [0, 1]) { const q = M.duelo[l]; M.anda(.35, k => { q.cur.ry = q.alvo.tela.ry = Math.PI * (1 - k); q.t.brilho(1 - k); }); } M.som('vira');
    await M.dorme(.3); M.som('vira-bate'); T.Cena.treme(.6, .4); T.Cena.clarao('#e3c8ff', .12, .4); for (const l of [0, 1]) M.placa(l, p.f[l], nome(p.ids[l]));
    await M.dorme(1); const v = p.vence != null ? p.vence : p.f[0] === p.f[1] ? -1 : p.f[0] > p.f[1] ? 0 : 1;
    M.frase(v < 0 ? `<b>${p.f[0]} a ${p.f[1]}</b>: outra vez!` : `<b>${p.f[v]} contra ${p.f[1 - v]}</b>: ${v === 0 ? (altar ? 'o altar é seu' : 'a partida é sua') :
      (altar ? 'o altar é de ' : 'a partida é de ') + esc(M.nomeOutro)}`, v === 0 ? 'bom' : v === 1 ? 'mau' : ''); if (v >= 0) { const q = M.duelo[1 - v]; M.el['placa' + v].classList.add('vence'); M.som('batida');
      T.Cena.treme(.9, .5); await M.anda(.3, k => q.t.racha(k)); M.som('quebra'); T.tenta('mesa.quebra', () => q.t.quebra({ de: M.duelo[v].pose.p, forca: .8 }));
      q.quebrou = 1; } await M.dorme(1.3);
    for (const l of [0, 1]) { const q = M.duelo[l]; M.duelo[l] = null; M.placa(l, null); if (q) q.tira(.3); } await M.dorme(.3);
  };
  // por que acabou: os números, quem decidiu e o que levou («13 a 6: Medusa levou a coroa»)
  M.razao = (b, p) => {
    const g = p.gloria, v = p.vence, n = `${Math.max(...g)} a ${Math.min(...g)}`;
    if (p.por === 'recusa') return v === 0 ? `${M.nomeOutro} não quis o nó` : 'Você não quis o nó'; if (p.por === 'desiste') return v === 0 ? `${M.nomeOutro} entregou a partida` : 'Você entregou a partida';
    const e = b.desempate; if (p.por === 'destino' && e) return `${n}. No desempate, ${nome(e.ids[v])} ${e.f[v]} contra ${nome(e.ids[1 - v])} ${e.f[1 - v]}`;
    // (a última, se foi de quem ganhou; senão, a que mais lhe deu)
    const d = b.decidiu && b.decidiu.lado === v ? b.decidiu : b.maior[v]; return d && d.id && d.of ? `${n}: ${nome(d.id)} levou ${artigo(T.Regra.oferenda(d.of).nome)}` : n + ' de glória'; };
  M.porque = () => (M.acabouRegra || M.resultado()).porque;
  P.fim = async p => {
    M.acabou = p; M.fase = 'fora'; M.convida(''); M.frase(''); M.dizAltar(null); M.raiz.classList.remove('trocando'); M.raiz.classList.add('fim', 'lutando');
    T.tenta('mesa.tensao', () => T.Som.tensao(0));
    if (p.vence === 0 && M.contaVitoria) return M.contaVitoria(p, M.porque());   // (a vitória tem o seu próprio espetáculo: mesa-vitoria.js)
    M.olho('fim', 1.2); await M.dorme(.35); const v = p.vence === 0; T.tenta('mesa.musica', () => T.Som.musica(v ? 'vitoria' : 'derrota', .6));
    M.som(v ? 'vitoria' : 'derrota', { povo: v ? M.voce.povo : M.povoOutro }); M.reage(v ? 'perdeuPartida' : 'venceuPartida', 1);
    T.Cena.escurece(v ? .1 : .4, .8); const e = M.efeito(v ? 'vitoria' : 'derrota', { para: M.altarV(), povo: v ? M.voce.povo : M.povoOutro, forca: p.vale });
    await M.grande(v ? 'Vitória!' : 'Desta vez, não', M.porque(), v ? 'vitoria' : 'derrota', 0);
    if (v) { M.dorme(.4).then(() => T.Cena.treme(.4, .5)); } await Promise.race([Promise.all([e.fim, M.dorme(2.4)]), M.dorme(5)]); await M.dorme(.4);
  };

  // ------------------------------ o que ele diz ------------------------------
  // uma fala do outro, às vezes: as dele (falas do adversário) ou as de qualquer um. Nunca ofende
  M.FALAS = {
    comeco: ['Senta, senta. A mesa é sua.', 'Trouxe as boas ou as bonitas?', 'Sem pressa. A noite é comprida.'],
      pensa: ['Hum.', 'Deixa eu ver…', 'Esta… não. Esta.', 'E agora?'], poder: ['Olha só isto.', 'Gosto desta parte.'], acendeu: ['Um foguinho, para alegrar.'],
        troca: ['Estas duas, não.'], espia: ['Não vi nada. Quase nada.'],
    venceu: ['Essa é minha.', 'Obrigado, obrigado.', 'Bonita oferenda.'], perdeu: ['Bem jogado.', 'Ai, a minha preferida.', 'Eu mereci essa.', 'De onde saiu isso?'],
      empate: ['Ninguém? Ninguém.', 'Teimosia dos dois lados.'], milagre: ['Agora, um milagre.'], dobra: ['Vamos deixar isto interessante?', 'Dobro. Se tiver coragem.'],
        aceita: ['Aceito. Mostra.'], recusa: ['Hoje, não. Fico com o meu orgulho.'], aceitaram: ['Assim que eu gosto.'], recusaram: ['Sábia decisão. Pena.'],
    ultima: ['A última. Respira.'], demora: ['O vinho está esfriando…', 'Pode pensar. Eu espero.'], cutuca: ['Quê?', 'Estou aqui, estou aqui.', 'Joga, joga.'],
      venceuPartida: ['Boa partida. De novo?', 'Foi por pouco. Volta.'], perdeuPartida: ['Você joga bem. Mais uma?', 'Aprendi alguma coisa hoje.'],
  };
  const JEITO = { venceu: 'fala', perdeu: 'treme', perdeuPartida: 'treme', cutuca: 'treme' };
  M.reage = (oque, chance) => {
    const r = M.el.rosto; if (!r || M.roteiro && M.roteiro.mudo) return; const g = JEITO[oque] || 'fala'; if (M.acaso.um() > (chance == null ? .5 : chance)) return;
    r.classList.remove('fala', 'treme', 'pensa'); void r.offsetWidth; r.classList.add(g);
    let l = M.falas && (M.falas[oque] || (T.Mesa.APELIDOS[oque] || []).map(k => M.falas[k]).find(Boolean));
    if (typeof l === 'function') l = T.tenta('mesa.fala', () => l({ glorias: M.glorias, r: M.rodada })); if (typeof l === 'string') l = [l];
    if (!l || !l.length) l = M.FALAS[oque]; if (!l) return;
    const fica = l.filter(x => !M.ditas.includes(x)); const f = M.acaso.de(fica.length ? fica : l); M.ditas.push(f); if (M.ditas.length > 14) M.ditas.shift(); M.diz(f);
    M.som('murmurio', { vol: .5, de: -.3 });
  };
})(window.T = window.T || {});
