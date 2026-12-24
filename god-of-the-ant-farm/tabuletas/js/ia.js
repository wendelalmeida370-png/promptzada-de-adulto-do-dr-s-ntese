'use strict';
// ============================================================
//  O cérebro (T.IA): quem joga do outro lado. Lê só a vista (T.Regra.vista): nunca a mão que não vê, nem o monte.
//  Imagina algumas mãos que o outro pode ter, faz a tabela do que cada jogada dá contra cada resposta (com a própria regra), pesa o que
//  esta oferenda vale agora contra o que se guarda para depois, e mistura as escolhas, para não ser lido.
//  forca: 1 perdoa · 2 joga bem · 3 é campeão (0: o instinto, dez vezes mais rápido, para medir aos milhares). jeito: { ousado, avaro, blefe, paciente }, de 0 a 1.
// ============================================================
(function (T) {
  const R = T.Regra, C = T.CARTAS, IA = T.IA = {};

  // ------------------------------ quanto vale uma tabuleta guardada ------------------------------
  // em pontos de força: a dela mais o que o poder costuma render (medido no qa/equilibrio.js)
  const VAL = {
    forca: n => n, golpe: n => n * 0.95, raio: () => 2.6, queda: n => 4.5 - n * 0.6, troca: () => 4.6, balanca: n => n - 1.4, avesso: n => n * 0.45, furia: n => n * 0.45, virada: n => n * 0.45,
      legiao: n => n * 1.3, bando: n => n * 0.6, alto: n => n * 0.75,
    cacada: n => n * 2.6, matador: n => n * 0.3, desafia: n => n * 0.4, sacrificio: () => 1.6, roda: () => 4, egide: () => 1.4, vento: () => 0.8, vinho: () => 0.6, noite: () => 1.6, usurpa: () => 2,
      firme: () => 0.6, pesagem: n => n * 0.7, juiz: () => 0.8,
    muralha: n => n * 0.4, renasce: n => 1.4 + n * 0.7, compra: n => n * 0.6, fio: () => 1.1, guia: n => n * 0.17, provoca: n => n * 0.95 + 0.6, furto: () => 1.3, devora: () => 0.9,
      presagio: n => n * 0.75, estandarte: n => n * 1.4, maldicao: n => n * 0.75,
    visao: () => 1.3, chama: n => n * 0.75, graca: () => 1.2, mare: () => 1.2, oferenda: n => n * 0.8, mordida: n => n * 0.6, escudo: () => 1.8, martelo: n => n + 1.8, eco: () => 6, aberta: () => 1.5,
      primeira: () => 2, enxame: n => n * 0.8, mao: () => 2,
  };
  IA.VAL = VAL;
  const val = (p, n) => (VAL[p] ? VAL[p](n) : 0);
  const peso = {}, brilho = {};                                        // o da tabuleta; o que a chama soma
  IA.pesa = () => {
    for (const id in C) { const c = C[id]; let b = 0; if (c.ac) for (const [p, n] of R._acesa[id]) b += val(p, n); brilho[id] = b; peso[id] = c.f + val(c.p, c.n) + b * 0.22 / Math.max(1, c.ac ? c.ac.c : 1); }
  };
  IA.pesa();
  IA.peso = id => peso[id] || 0;

  // ------------------------------ quanto vale a posição ------------------------------
  // a chance de ganhar a partida, de 0 a 1, vista do lado eu: a glória de agora e o que cada mão ainda promete às oferendas que faltam
  const MEDIA = 5.6, K = 0.085, ESC = new Float64Array(24);
  const MIL = { romano: 1.5, grego: 0.9, egipcio: 0.9, nordico: 1.2, asteca: 1, classico: 0.9 };      // o milagre ainda por gastar
  const promete = (l, r, cam, extra, g) => {                           // g: o gosto de quem pensa (guarda, chama)
    const falta = R.RODADAS - r; if (falta <= 0) return 0; let n = 0;
    for (const id of l.mao) ESC[n++] = peso[id] + (l.mais[id] || 0); for (let k = 0; k < falta; k++) ESC[n++] = MEDIA;
    for (let i = 1; i < n; i++) { const x = ESC[i]; let j = i - 1; while (j >= 0 && ESC[j] < x) { ESC[j + 1] = ESC[j]; j--; } ESC[j + 1] = x; }
    let t = 0; for (let k = 0; k < falta; k++) t += (cam[6 - k].v + (k === falta - 1 ? extra : 0)) * ESC[k] * K * g.guarda;        // (as melhores para as maiores)
    const v1 = cam[r].v + extra; t += ((l.prox[0] || 0) - l.mal) * v1 * K + (falta > 1 ? (l.prox[1] || 0) * cam[r + 1].v * K : 0);
    t += Math.min(l.chamas, falta * 2) * 0.3 * g.chama; if (l.graca) t += 0.4; if (l.seco) t -= 0.35 * (l.chamas > 0 ? 1 : 0.2); if (l.ve) t += 0.22 * v1; if (l.veMao) t += 0.12 * v1;
      if (l.aberta) t -= 0.12 * falta; if (!l.usou) t += MIL[l.mil] || 0.9;
    for (const id of l.mao) { const cs = R.conjuntosDe(id); for (let q = 0; q < cs.length; q++) { const c = cs[q]; if (l.conj.includes(c.k)) continue; let j = 0;
      for (const x of c.ids) if (l.jog.includes(x)) j++; if (j === 2) t += 1.2; else if (j === 1 && falta > 1) t += 0.2; } }
    return t;
  };
  const ganhou = d => (d > 0 ? 1 : d < 0 ? 0 : 0.5);
  const chance = (s, eu, r, g) => {
    const a = s.lados[eu], b = s.lados[1 - eu]; let extra = 0; for (const o of s.altar) extra += o.v; let d = a.gloria - b.gloria;
    if (r >= R.RODADAS) { if (s.casa === 'pesagem') d += a.chamas > b.chamas ? 1 : a.chamas < b.chamas ? -1 : 0;
      return (ganhou(d + extra) + ganhou(d - extra)) / 2; }                     // (empatou na última: o altar sai na sorte do monte)
    d += promete(a, r, s.caminho, extra, g) - promete(b, r, s.caminho, extra, NEUTRO); let v = 0; for (let k = r; k < R.RODADAS; k++) { const x = s.caminho[k].v + (k === r ? extra : 0); v += x * x; }
    return 1 / (1 + Math.exp(-1.9 * d / Math.sqrt(v)));
  };
  const NEUTRO = { guarda: 1, chama: 1 };
  const gosto = (j, forca) => { const k = forca === 3 ? 0.6 : 1;
    return { guarda: 1 + k * (0.35 * (j.paciente || 0) - 0.4 * (j.ousado || 0) + 0.1 * (j.avaro || 0)), chama: 1 + k * (1.6 * (j.avaro || 0) - 0.6 * (j.ousado || 0)) }; };

  // ------------------------------ o que o outro pode ter ------------------------------
  const POVO = {}; for (const id in C) (POVO[C[id].povo] = POVO[C[id].povo] || []).push(id);
  const acasoDe = (o, v) => { const a = o && o.acaso; if (a && a.um) return a; if (typeof a === 'function') return { um: a }; let h = 7; for (const id of v.eu.mao) h = T.mistura(h, T.semente(id));
    return new T.Acaso(T.mistura(h, v.r * 97 + v.lado)); };
  const imagina = (v, ac) => {                                         // uma mão possível do outro
    const o = v.outro; if (o.mao) return o.mao.slice(); const mao = o.sabida.slice(); if (o.escolha && !mao.includes(o.escolha.id)) mao.push(o.escolha.id);
    const usadas = new Set(o.jog); for (const id of mao) usadas.add(id); const l = POVO[o.povo] || POVO.romano; let guarda = 0;
    while (mao.length < o.maoN && guarda++ < 200) { const id = l[Math.floor(ac.um() * l.length)];
      if (usadas.has(id) || (C[id].exp && ac.um() > 0.3) || (C[id].rar === 'unica' && C[id].exp > 1)) continue; usadas.add(id); mao.push(id); }
    return mao;
  };
  // um estado inteiro, como o cérebro o imagina (o monte: uns quaisquer, só para as compras terem o que trazer)
  const MONTE = {}; for (const p in POVO) { const l = POVO[p].filter(id => C[id].rar === 'comum' || C[id].rar === 'incomum').sort((a, b) => peso[a] - peso[b]), m = l.length >> 1;
    MONTE[p] = [l[m], l[Math.max(0, m - 1)], l[Math.min(l.length - 1, m + 1)], l[m]]; }
  const monta = (v, mao) => {
    const lado = (x, m, topo) => ({ povo: x.povo, mil: x.mil, baralho: [], ouro: x.ouro || {}, monte: x.monteN ? (topo ? [topo] : []).concat(MONTE[x.povo] || MONTE.romano).slice(0, x.monteN) : [],
      mao: m.slice(), sub: x.sub, jog: x.jog, sabida: [], conj: x.conj, gloria: x.gloria, chamas: x.chamas,
      ven: x.ven, perdeu: x.perdeu, prox: x.prox, mal: x.mal, graca: x.graca, seco: x.seco, ve: x.ve, veMao: false, aberta: x.aberta, mais: x.mais, usou: x.usou });
    const eu = lado(v.eu, v.eu.mao, v.eu.topo), ele = lado(v.outro, mao);
    const vals = [1, 1, 2, 2, 3, 3, 4]; return { r: v.r, casa: v.casa, caminho: v.caminho.map((c, i) => ({ k: c.k || 'cesta', v: c.v || vals[i] })), altar: v.altar, dono: v.dono, sem: v.sem,
      lados: v.lado === 0 ? [eu, ele] : [ele, eu] };
  };
  const pode = (s, i, id) => { const l = s.lados[i], a = C[id].ac; return a && !s.sem.chama && !l.seco && s.altar[s.altar.length - 1].k !== 'mascara' && R.custo(s, i, id) <= l.chamas; };
  const jogadas = (s, i, so) => {
    const l = s.lados[i], r = []; const ids = so ? [so] : l.mao.filter((x, k) => l.mao.indexOf(x) === k);
    for (const id of ids) {
      const p = C[id].p, alvos = p === 'mao' ? ['dobro', 'volta'] : [p === 'primeira' ? emprestado(l.mao, id) : null];
      for (const alvo of alvos) { r.push({ id, acesa: false, milagre: false, alvo }); if (pode(s, i, id)) r.push({ id, acesa: true, milagre: false, alvo }); }
    }
    return r;
  };
  const emprestado = (mao, eu) => { let m = null, v = -1; for (const id of mao) { if (id === eu || !C[id].p || C[id].p === 'primeira') continue; const x = val(C[id].p, C[id].n);
    if (x > v) { v = x; m = id; } } return m; };

  // ------------------------------ a tabela e a mistura ------------------------------
  let copia = null; const par = [null, null];
  const conta = (s, i, minha, dela, g) => { copia = R._leve(s, copia); par[i] = minha; par[1 - i] = dela; R._resolve(copia, par, null); return chance(copia, i, s.r, g); };
  // (no primeiro mundo vão todas; nos outros, só as que não perdem de outra em tudo: a conta fica na metade)
  const perdeDe = (t, a, b, m) => { for (let k = 0; k < m; k++) if (t[a][k] > t[b][k] - 0.012) return false; return true; };
  const tabela = (v, o, ac, maos) => {
    const i = v.lado, g = gosto(o.jeito, o.forca), mundos = []; mundos.g = g;
    for (let h = 0; h < maos; h++) {
      const s = monta(v, imagina(v, ac)); let minhas = mundos.minhas || jogadas(s, i); let dela = jogadas(s, 1 - i, v.outro.escolha && v.outro.escolha.id);
      if (!o.forca && dela.length > 5) { const q = []; for (let k = 0; k < 5; k++) q.push(dela.splice(Math.floor(ac.um() * dela.length), 1)[0]); dela = q; }      // (o instinto olha só cinco respostas)
      let t = minhas.map(a => dela.map(b => conta(s, i, a, b, g)));
      if (!h) { const fica = minhas.map((_, a) => !minhas.some((_, b) => a !== b && perdeDe(t, a, b, dela.length))); minhas = minhas.filter((_, a) => fica[a]); t = t.filter((_, a) => fica[a]); mundos.minhas = minhas; }
      mundos.push({ s, dela, t }); if (v.outro.mao) break;              // (de mão aberta, só há um mundo)
    }
    return mundos;
  };
  // os dois aprendem jogando um contra o outro na tabela (o arrependimento de cada escolha): a mistura de cada um, em poucas voltas
  const W = new Float64Array(32);
  const mistura = (M, voltas) => {
    const n = M.minhas.length, rx = new Float64Array(n), sx = new Float64Array(n), x = new Float64Array(n), ry = M.map(m => new Float64Array(m.dela.length)),
      y = M.map(m => new Float64Array(m.dela.length)), u = new Float64Array(n);
    const pega = (r, p) => { let t = 0; for (let k = 0; k < r.length; k++) t += r[k] > 0 ? r[k] : 0; for (let k = 0; k < r.length; k++) p[k] = t > 0 ? (r[k] > 0 ? r[k] / t : 0) : 1 / r.length; };
    let valor = 0;
    for (let q = 0; q < voltas; q++) {
      pega(rx, x); u.fill(0);
      for (let h = 0; h < M.length; h++) {
        const t = M[h].t, p = y[h], r = ry[h], m = p.length, w = W; pega(r, p); let media = 0; for (let b = 0; b < m; b++) w[b] = 0;
        for (let a = 0; a < n; a++) for (let b = 0; b < m; b++) { u[a] += t[a][b] * p[b] / M.length; w[b] += t[a][b] * x[a]; }
        for (let b = 0; b < m; b++) media += w[b] * p[b]; for (let b = 0; b < m; b++) r[b] = Math.max(0, r[b] + media - w[b]);
      }
      let media = 0; for (let a = 0; a < n; a++) media += u[a] * x[a]; for (let a = 0; a < n; a++) { rx[a] = Math.max(0, rx[a] + u[a] - media); sx[a] += x[a] * (q + 1); }
      valor += media * (q + 1);
    }
    const tot = voltas * (voltas + 1) / 2; for (let a = 0; a < n; a++) sx[a] /= tot; return { p: sx, u, valor: valor / tot };
  };
  const sorteia = (p, ac) => { let t = 0; for (const x of p) t += x; let r = ac.um() * t; for (let k = 0; k < p.length; k++) { r -= p[k]; if (r <= 0) return k; } return p.length - 1; };
  const quer = o => { o = o || {}; const f = [0, 1, 3].includes(o.forca) ? o.forca : 2; return { forca: f, jeito: o.jeito || {}, acaso: o.acaso }; };
  const MAOS = { 0: 1, 1: 2, 2: 4, 3: 6 };

  // ------------------------------ as portas ------------------------------
  // a escolha da rodada → { id, acesa, milagre, alvo }
  IA.escolhe = (v, o) => {
    o = quer(o); const ac = acasoDe(o, v), brando = o.jeito.brando || 0;
    // (brando: joga uma qualquer, sem pensar, tantas vezes em cem: é a gentileza dos primeiros rivais, e de quem já ganhou de você demais)
    if (brando && ac.um() < brando) return { id: ac.de(v.eu.mao), acesa: false };
    const M = tabela(v, o, ac, MAOS[o.forca]), J = M.minhas, n = J.length; let p;
    if (o.forca < 2) {                                                 // (o que perdoa: acha que o outro joga qualquer uma, e às vezes se distrai)
      const u = J.map((_, a) => { let t = 0; for (const m of M) { let q = 0; for (const x of m.t[a]) q += x; t += q / m.t[a].length; } return t / M.length; }); const mx = Math.max(...u);
      p = u.map((x, k) => (o.forca && x < mx - 0.22 ? 0 : Math.exp((x - mx) / (o.forca ? 0.14 : 0.03)) * (J[k].acesa && o.forca ? 0.6 : 1)));     // (distraído, sim; bobo, não)
    } else {
      const m = mistura(M, o.forca === 3 ? 150 : 70), mx = Math.max(...m.u), solta = (o.forca === 3 ? 0 : 0.35) + 0.22 * (o.jeito.blefe || 0);
      p = Array.from(m.p, (x, k) => (x < 0.03 ? 0 : x) * (1 - solta) + solta * Math.exp((m.u[k] - mx) / (0.05 + 0.05 * (o.jeito.blefe || 0))) / n);
    }
    const e = Object.assign({}, J[sorteia(p, ac)]); const L = v.eu, mil = R.MILAGRES[L.mil];
    // o milagre em segredo: vale agora mais do que vale guardado?
    if (!L.usou && !v.sem.milagre && mil.quando === 'junto' && (L.mil !== 'asteca' || L.mao.length > 1)) {
      let com = 0, sem = 0, q = 0; const f = Object.assign({}, e, { milagre: true }); if (L.mil === 'asteca' && !e.alvo) f.alvo = L.mao.filter(x => x !== e.id).sort((a, b) => peso[a] - peso[b])[0] || null;
      for (const m of M) for (const b of m.dela) { com += conta(m.s, v.lado, f, b, M.g); sem += conta(m.s, v.lado, e, b, M.g); q++; }
      if ((com - sem) / q > (o.forca === 1 ? 0.03 : 0.004) - 0.03 * (o.jeito.ousado || 0) + 0.03 * (o.jeito.paciente || 0) * (v.r < 6 ? 1 : 0)) return f;
    }
    return e;
  };
  // o milagre de antes da escolha → null ou { alvo } (a mesa chama R.milagre com ele, no começo da rodada)
  IA.antes = (v, o) => {
    o = quer(o); const L = v.eu, mil = R.MILAGRES[L.mil]; if (L.usou || v.sem.milagre || mil.quando !== 'antes' || L.escolheu) return null; const ac = acasoDe(o, v), fim = v.r >= R.RODADAS;
    if (L.mil === 'egipcio') {
      if (!L.sub.length || L.mao.length >= R.MAO_CHEIA) return null; const m = L.sub.slice().sort((a, b) => peso[b] - peso[a])[0], melhor = Math.max(...L.mao.map(x => peso[x]));
      return peso[m] > (fim ? melhor - 0.5 : v.r >= 5 ? 7.4 : 9) || (v.r >= 6 && peso[m] > 6.5) ? { alvo: m } : null;
    }
    if (L.mil === 'grego') {
      if (L.ve || v.outro.ve) return null; if (v.vale < 3 && !fim) return null; const M = tabela(v, o, ac, MAOS[o.forca]), m = mistura(M, 50); let sabendo = 0, q = 0;
      for (const w of M) for (let b = 0; b < w.dela.length; b++) { let mx = 0; for (let a = 0; a < w.t.length; a++) if (w.t[a][b] > mx) mx = w.t[a][b]; sabendo += mx; q++; }
      return sabendo / q - m.valor > (fim ? 0 : 0.17 - 0.02 * v.r) ? { alvo: null } : null;
    }
    if (L.mil === 'classico') {
      if (fim || (v.caminho[v.r].v <= v.caminho[v.r - 1].v && v.r < 5)) return null;      // (só quando a próxima vale mais, ou perto do fim)
      const n = o.forca ? 3 : 1, a = tabela(v, o, ac, n), x = mistura(a, 40).valor, w = JSON.parse(JSON.stringify(v)), i = v.r - 1, t = w.caminho[i]; w.caminho[i] = w.caminho[i + 1]; w.caminho[i + 1] = t;
      w.altar[w.altar.length - 1] = { k: w.caminho[i].k || 'cesta', v: w.caminho[i].v }; w.eu.usou = true; const y = mistura(tabela(w, o, ac, n), 40).valor;
        return y - x > (v.r >= 6 ? 0.005 : 0.03) ? { alvo: null } : null;
    }
    return null;
  };
  // a troca do começo → as que não quer (até duas)
  IA.troca = (v, o) => { o = quer(o); return v.eu.mao.slice().sort((a, b) => peso[a] - peso[b]).filter(id => peso[id] < (o.forca === 1 ? 3 : 4.4)).slice(0, 2); };
  // a chance que o cérebro se dá, de 0 a 1, antes de escolher
  IA.chance = (v, o) => { o = quer(o); if (!v.eu.mao.length) return 0.5; const ac = acasoDe(o, v); return mistura(tabela(v, Object.assign({}, o, { jeito: {} }), ac, 3), 40).valor; };
  IA.dobra = (v, o) => {
    o = quer(o); if (v.sem.dobra || v.r < 3 || v.eu.dobrou || v.pede || v.eu.escolheu || v.fase !== 'escolha') return false; const ac = acasoDe(o, v), c = IA.chance(v, o), j = o.jeito;
    const de = 0.66 - 0.08 * (j.ousado || 0) + 0.06 * (j.paciente || 0) + (o.forca === 1 ? 0.06 : 0); if (c > de && c < 0.92) return ac.um() < 0.5 + 0.3 * (j.ousado || 0);
    return c < 0.45 && c > 0.15 && ac.um() < 0.16 * (j.blefe || 0);                                // (o blefe: dobra quem devia ter medo)
  };
  IA.aceita = (v, o) => { o = quer(o); if (v.r < 5) return true; const j = o.jeito, atras = v.outro.gloria - v.eu.gloria, perto = v.vale + (v.caminho[v.r] ? v.caminho[v.r].v : 0); if (atras < perto) return true;
    return IA.chance(v, o) > 0.1 - 0.05 * (j.ousado || 0) + 0.02 * (j.avaro || 0) - 0.02 * (j.blefe || 0); };

  // «monta para mim»: o melhor baralho do molde com o que se tem (ids: a coleção; povo: de quem é o milagre)
  IA.monta = (ids, povo) => {
    const M = R.MOLDE, q = { unica: 0, lendaria: 0, rara: 0, incomum: 0 }, r = []; let fora = 0; const nota = id => peso[id] + (C[id].povo === povo ? 0.8 : 0);
    const l = [...new Set(ids)].filter(id => C[id]).sort((a, b) => nota(b) - nota(a));
    const tenta = teto => { for (const id of l) { if (r.length >= teto || r.includes(id)) continue; const c = C[id], v = c.povo !== povo; if (v && fora >= M.viajantes) continue;
      if (c.rar !== 'comum' && q[c.rar] >= M[c.rar]) continue; if (c.rar !== 'comum') q[c.rar]++; if (v) fora++; r.push(id); } };
    tenta(M.total); return r;
  };
})(typeof window !== 'undefined' ? (window.T = window.T || {}) : (globalThis.T = globalThis.T || {}));
