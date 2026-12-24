'use strict';
// ============================================================
//  A capa (T.Capa): as seis tabuletas de pé em meia-lua, uma de cada povo,
//  atrás do altar. Levantam-se uma a uma conforme a pintura de cada uma
//  chega, respiram, a luz corre no ouro delas; quem toca numa a vê saltar.
//   poe() (de pé; chamar de novo não faz nada) · tira() (deitam-se e somem) · preparada (Promise da primeira de pé)
// ============================================================
(function (T) {
  const K = T.Capa = { viva: false }; const SEIS = ['classico.tiamat', 'grego.medusa', 'romano.jupiter', 'asteca.quetzalcoatl', 'egipcio.anubis', 'nordico.jormungandr'];
  K.ids = SEIS; const ORDEM = [2, 3, 1, 4, 0, 5];              // as do meio primeiro
  let l = [], larga = null, vez = 0;
  // onde fica cada uma nesta tela: em pé, juntas e um pouco umas sobre as outras; no largo, com folga
  const lugar = i => {
    const pe = T.Cena.rel < 1, k = i - 2.5, s = pe ? .70 : .86, x = k * (pe ? .55 : .93), f = Math.abs(k) / 2.5;
    return { s, x, z: (pe ? -1.62 : -1.75) + f * f * (pe ? .62 : .95), ry: -k * (pe ? .115 : .15), y: .7 * s * Math.cos(.13) + .02 };
  };
  const quadro = (dt, t) => {
    for (const o of l) {
      const a = lugar(o.i), g = o.t.obj, r = T.Cena.pouco ? 0 : 1, de = o.de, q = 1 - de; g.scale.setScalar(a.s); const onda = Math.max(0, Math.sin(t * .75 - o.i * .42)); o.t.brilho(o.chama * .55 + Math.pow(onda, 14) * .30 * r);
      const salto = o.salto > 0 ? Math.sin((1 - o.salto) * Math.PI) : 0; o.salto = Math.max(0, o.salto - dt * 1.15); o.chama *= Math.exp(-dt * 2.2);
      // deitada, a base fica onde ela vai estar de pé: gira em volta da beira de baixo
      const rx = -.13 - q * 1.40, h = .7 * a.s; g.position.set(a.x, .04 + Math.cos(rx) * h + salto * .42, a.z + Math.sin(rx) * h + .1);
      g.rotation.set(rx + Math.sin(t * .6 + o.i) * .018 * r, a.ry + Math.sin(t * .47 + o.i * 1.7) * .085 * r + (o.gira ? (1 - o.salto) * Math.PI * 2 : 0), 0, 'YXZ'); if (o.salto <= 0) o.gira = 0;
    }
  };
  K.poe = () => {
    if (K.viva || !T.Cena.renderer || !T.Tabuleta) return K.preparada; K.viva = true; const eu = ++vez; larga = T.Cena.cadaQuadro(quadro); let ok; K.preparada = new Promise(r => { ok = r; });
    (async () => {
      let k = 0; for (const i of ORDEM) {
        if (eu !== vez) return; const t = T.Tabuleta.nova(SEIS[i], { soFrente: 1 }); t.obj.visible = false; const o = { i, t, de: 0, salto: 0, chama: 0, gira: 0 };
        try { await Promise.race([t.pronta, T.espera(9000)]); } catch (e) { T.erro('capa', e); } if (eu !== vez) { t.solta(); return; }
        l.push(o); T.Cena.cena.add(t.obj); quadro(0, T.Cena.t); t.obj.visible = true;
        const sobe = T.Cena.anima(T.Cena.pouco ? .3 : .85, q => { o.de = q; }, 'passa'); if (!k++) ok(); T.tenta('capa.som', () => T.Som.toca('pousa', { povo: t.povo, vol: .35, de: (i - 2.5) / 3 })); await Promise.race([sobe, T.espera(170)]);
      } ok();
    })().catch(e => { T.erro('capa', e); ok(); });
    return K.preparada;
  };
  K.tira = () => {
    if (!K.viva) return; K.viva = false; vez++; const minhas = l, d = larga; larga = null; const de = minhas.map(o => o.de);
    T.Cena.anima(.32, q => { minhas.forEach((o, i) => { o.de = de[i] * (1 - q); }); }, 'entra').then(() => { for (const o of minhas) o.t.solta(); if (d) d(); if (l === minhas) l = []; });
  };
  // o dedo na capa: a tabuleta salta, dá a volta e faz o barulho do seu poder
  K.toca = (x, y) => {
    if (!K.viva) return false; const o = T.Cena.pega(x, y, l.map(q => q.t)); const q = o && l.find(p => p.t === o); if (!q || q.salto > 0) return !!q;
    q.salto = 1; q.gira = 1; q.chama = 1; T.Cena.agita(2); const c = T.CARTAS[SEIS[q.i]]; T.tenta('capa.som', () => { T.Som.toca('pega', { povo: c.povo, vol: .7 }); T.Som.toca(c.p, { povo: c.povo, vol: .5, em: .25 }); }); return true;
  };
  T.ouve('tela', n => { if (n === 'titulo') K.poe(); else if (n) K.tira(); });
})(window.T = window.T || {});
