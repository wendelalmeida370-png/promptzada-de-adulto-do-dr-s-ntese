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
    const pe = T.Cena.rel < 1; if (!pe) { const k = i - 2.5, f = Math.abs(k) / 2.5; return { s: .76, x: k * .86, z: -1.35 + f * f * .85, ry: -k * .15, de: 1 }; }
    // no telefone, cinco de pé, a do meio à frente; a sexta espera deitada, e a roda anda: a da ponta se deita, a outra se levanta
    let p = (((i - giro) % 6) + 6) % 6, de = 1; if (p > 4) { de = p < 5 ? 5 - p : p - 5; if (p >= 5) p -= 6; } const k = p - 2, f = Math.min(1, Math.abs(k) / 2);
    return { s: .93 + .05 * Math.max(0, 1 - Math.abs(k)), x: k * .63, z: -1.36 - f * .34, ry: -k * .13, de };
  };
  let giro = 0, relogio = 0;
  const quadro = (dt, t) => {
    if (T.Cena.rel < 1 && !T.Cena.pouco && l.length === 6) { relogio += dt; const n = Math.floor(relogio / 4), u = Math.min(1, (relogio / 4 - n) * 4 / 1.1); giro = n ? n - 1 + u * u * (3 - 2 * u) : 0; }
    for (const o of l) {
      const a = lugar(o.i), g = o.t.obj, r = T.Cena.pouco ? 0 : 1, de = o.de * a.de, q = 1 - de; g.visible = de > .015; g.scale.setScalar(a.s); const onda = Math.max(0, Math.sin(t * .75 - o.i * .42));
        o.t.brilho(o.chama * .55 + Math.pow(onda, 14) * .30 * r);
      const salto = o.salto > 0 ? Math.sin((1 - o.salto) * Math.PI) : 0; o.salto = Math.max(0, o.salto - dt * 1.15); o.chama *= Math.exp(-dt * 2.2);
      // deitada, a base fica onde ela vai estar de pé: gira em volta da beira de baixo
      const rx = -.13 - q * 1.40, h = .7 * a.s; g.position.set(a.x, .04 + Math.cos(rx) * h + salto * .42, a.z + Math.sin(rx) * h + .1);
      g.rotation.set(rx + Math.sin(t * .6 + o.i) * .018 * r, a.ry + Math.sin(t * .47 + o.i * 1.7) * .085 * r + (o.gira ? (1 - o.salto) * Math.PI * 2 : 0), 0, 'YXZ'); if (o.salto <= 0) o.gira = 0;
    }
  };
  K.poe = () => {
    if (K.viva || !T.Cena.renderer || !T.Tabuleta) return K.preparada; K.viva = true; giro = relogio = 0; const eu = ++vez; larga = T.Cena.cadaQuadro(quadro); let ok; K.preparada = new Promise(r => { ok = r; });
    // cada uma se levanta quando a SUA pintura chega, nunca em branco; a primeira de pé dá a capa por pronta
    const levanta = async (i, k) => {
      const t = T.Tabuleta.nova(SEIS[i], { soFrente: 1 }), o = { i, t, de: 0, salto: 0, chama: 0, gira: 0 }; t.obj.visible = false;
      try { await t.pronta; } catch (e) { T.erro('capa', e); } if (k) await T.espera(k * 150); if (eu !== vez) { t.solta(); return; }
      l.push(o); T.Cena.cena.add(t.obj); quadro(0, T.Cena.t); T.Cena.anima(T.Cena.pouco ? .3 : .85, q => { o.de = q; }, 'passa').then(ok);
      T.tenta('capa.som', () => T.Som.toca('pousa', { povo: t.povo, vol: .35, de: (i - 2.5) / 3 }));
    };
    ORDEM.forEach((i, k) => levanta(i, k).catch(e => { T.erro('capa', e); ok(); }));
    return K.preparada;
  };
  K.tira = () => {
    if (!K.viva) return; K.viva = false; vez++; const minhas = l, d = larga; larga = null; const de = minhas.map(o => o.de);
    T.Cena.anima(.32, q => { minhas.forEach((o, i) => { o.de = de[i] * (1 - q); }); }, 'entra').then(() => { for (const o of minhas) o.t.solta(); if (d) d(); if (l === minhas) l = []; });
  };
  // o dedo na capa: a tabuleta salta, dá a volta e faz o barulho do seu poder
  K.toca = (x, y) => {
    if (!K.viva) return false; const o = T.Cena.pega(x, y, l.filter(q => q.t.obj.visible).map(q => q.t)); const q = o && l.find(p => p.t === o); if (!q || q.salto > 0) return !!q;
    q.salto = 1; q.gira = 1; q.chama = 1; T.Cena.agita(2); const c = T.CARTAS[SEIS[q.i]]; T.tenta('capa.som', () => { T.Som.toca('pega', { povo: c.povo, vol: .7 });
      T.Som.toca(c.p, { povo: c.povo, vol: .5, em: .25 }); }); return true;
  };
  T.ouve('tela', n => { if (n === 'titulo') K.poe(); else K.tira(); });
})(window.T = window.T || {});
