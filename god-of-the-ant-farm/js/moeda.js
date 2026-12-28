'use strict';
// ============================================================
//  Moeda: the money of a people as it is seen and said — its
//  name, its figure and how a sum is written —, one door for
//  every screen (the coins in sight, the bag, the diary, the
//  tables of the Tabuletas and of the cup). Pure: it reads which
//  people is asked for and answers; nothing here is of the world.
//
//  HOW TO ASK (x is a people's number, a person, a building, or
//  the name of a civilization):
//    G.Moeda.de(x)        → { chave, civ, fac, nome, plural, curto, curtos, g, troca, forma, cores }
//                           (troca: 1 — that people knows no coin: it barters)
//    G.Moeda.quanto(n, x) → «12,4 dracmas»     G.Moeda.num(n)   → «12,4»
//    G.Moeda.sinal(n, x)  → «+0,4 dracmas»     G.Moeda.sinal(n) → «−0,1»
//    G.Moeda.fig(x, px)   → the figure, as HTML of px pixels (an <img> of an SVG: sharp at any size)
//    G.Moeda.src(x[, px]) → the same, as an address (for CSS, for an <image>); px: how big it will be seen (up to 32, the die of the small)
//    G.Moeda.imagem(x[, px]) → the same, as a picture for a canvas — null until it is ready
//                           (from 25 to 64 px fig, src and imagem give the struck relief of js/cunho-vivo.js once it is ready, and the page's own
//                           figures take it then; the piece one turns in the fingers is G.CunhoVivo.palco)
//    G.Moeda.grande(x)    → the money of the great value (the Roman's gold, the Aztec's mantle) of a people that has struck it, or null:
//                           fig, src and imagem take what it answers
//
//  HOW A NEW MONEY COMES (the front of the coins of each people,
//  a mint, a realm that strikes its own):
//    G.Moeda.TIPOS[civ] is the money of a civilization: its form
//    (disco, anel, barra, grao: how it turns), its colours and
//    desenha(M) → the inside of an SVG of 100 × 100;
//    G.Moeda.regra(f => null | { chave, ... }) says what a realm's
//    own money changes over its civilization's — the name, the
//    colours, the drawing with the face of who governs now —, from
//    the realm alone (f, a people of the world). The key (chave)
//    says everything the figure depends on: another ruler, another
//    key, another figure. The last rule that answers holds.
// ============================================================
(function (G) {
  const Mo = G.Moeda = {};

  // ============================== the drawing ==============================
  // every figure is lit from the upper left, as the rest of the screens' small things. A motif in relief is one path drawn by
  // the light over its own height (the filter «rel»): the same path gives the lit edge, the shade and the body
  // (the shade is a deep tone of the metal, never black — a fifth of its colour stays in the darkest fold: judged in the game's own browser,
  // where the relief is steeper than in the picture-maker it was first drawn by: L-2416b)
  const rel = (id, h, z, luz) => `<filter id="${id}" x="-8%" y="-8%" width="116%" height="116%" color-interpolation-filters="sRGB"><feGaussianBlur in="SourceAlpha" stdDeviation="${h}" result="a"/><feDiffuseLighting in="a" surfaceScale="${(z * 0.85).toFixed(2)}" diffuseConstant="1.25" lighting-color="#fff" result="d"><feDistantLight azimuth="228" elevation="50"/></feDiffuseLighting><feSpecularLighting in="a" surfaceScale="${(z * 0.85).toFixed(2)}" specularConstant="${luz || 0.8}" specularExponent="18" lighting-color="#fff" result="s"><feDistantLight azimuth="228" elevation="52"/></feSpecularLighting><feComposite in="SourceGraphic" in2="d" operator="arithmetic" k1=".8" k2=".19" k3="0" k4="0" result="c"/><feComposite in="c" in2="s" operator="arithmetic" k1="0" k2="1" k3="0.9" k4="0" result="e"/><feComposite in="e" in2="SourceAlpha" operator="in"/></filter>`;
  // (the shadow a coin throws where it lies)
  const chao = '<filter id="ch" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2.2"/></filter>';
  const grad = (id, a, b, c, d) => `<radialGradient id="${id}" cx="34%" cy="28%" r="82%"><stop offset="0" stop-color="${a}"/><stop offset=".38" stop-color="${b}"/><stop offset=".78" stop-color="${c}"/><stop offset="1" stop-color="${d}"/></radialGradient>`;
  // (a struck coin: the edge's thickness under it, the flan — never a perfect round: a hand's work —, the field a little sunk)
  function flan(c, d, o) {
    o = o || {};
    return `<defs>${rel('r', o.h || 1.1, o.z || 5, o.luz)}${chao}${grad('f', c[0], c[1], c[2], c[3])}<linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${c[0]}"/><stop offset=".5" stop-color="${c[2]}"/><stop offset="1" stop-color="${c[4]}"/></linearGradient></defs>`
      + `<path d="${d}" transform="translate(2.6 5)" fill="#000" opacity=".42" filter="url(#ch)"/><path d="${d}" transform="translate(.9 3)" fill="${c[4]}"/><path d="${d}" fill="url(#b)"/><path d="${d}" transform="translate(50 50) scale(.93) translate(-50 -50)" fill="url(#f)"/>`;
  }
  const RODA = 'M50 6C64 5 77 10 85 20C94 30 96 42 94 54C92 68 85 80 74 87C62 94 46 96 33 91C20 86 10 75 7 62C4 47 7 31 17 20C26 11 37 6 50 6Z';
  // (the beads round the field)
  const contas = (n, r, q, x, y) => { let s = ''; for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2; s += `<circle cx="${(x + Math.cos(a) * r).toFixed(1)}" cy="${(y + Math.sin(a) * r).toFixed(1)}" r="${q}"/>`; } return s; };
  // (a laurel: two branches from the foot, their leaves in pairs)
  function louro(r, n, L, W) {
    let s = '';
    for (const lado of [-1, 1]) for (let i = 0; i < n; i++) {
      const a = Math.PI / 2 + lado * (0.2 + i / (n - 1) * 2.42); const x = 50 + Math.cos(a) * r, y = 50 + Math.sin(a) * r; const t = a * 180 / Math.PI + lado * 90;
      for (const q of [-1, 1]) s += `<path d="M0 0C${L * 0.3} ${-W} ${L * 0.8} ${-W} ${L} 0C${L * 0.8} ${W} ${L * 0.3} ${W} 0 0Z" transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${(t + q * 27).toFixed(1)})"/>`;
    }
    return s;
  }

  Mo.arte = { rel, chao, grad, flan, RODA, contas, louro }; // (the engraver's tools, for a die of its own: js/cunho.js)

  // ============================== the money of each civilization ==============================
  // nome, plural: as it is said in full; curto, curtos: where there is no room. g: «um dracma», «uma peça». forma: how it turns
  // when the coins change (a round one spins, a bean and a bar tumble). cores: the metal from the light to the shade (also the
  // edge the tables draw under a coin lying down)
  const T = Mo.TIPOS = {
    // (the drachma: thick silver, the little owl standing with the olive sprig and the moon, in the punch's sunk square)
    grego: { curto: 'dracma', curtos: 'dracmas', g: 'm', forma: 'disco', cores: ['#ffffff', '#dfe3e6', '#a9b0b6', '#737b84', '#474e57'],
      desenha: M => flan(M.cores, 'M49 5C65 3 80 11 88 23C96 35 97 50 92 64C86 80 72 93 55 95C40 97 24 91 14 78C5 66 3 49 8 35C14 19 31 7 49 5Z', { z: 4.5, h: 1.4, luz: 0.5 })
        + `<path d="M19 18L82 15L85 81L17 84Z" fill="${M.cores[4]}" opacity=".55"/><path d="M22 21L81 18L83 80L20 82.500Z" fill="${M.cores[2]}"/><path d="M22 21L81 18L83 80L20 82.500Z" fill="url(#f)" opacity=".45"/>`
        + `<g fill="${M.cores[1]}" filter="url(#r)"><path d="M55 22C67 22 73 30 72 39C78 48 78 62 69 72L74 79L60 77C49 77 41 70 39 59C37 50 38 45 40 39C38 29 45 22 55 22Z"/><path d="M47 76L45 84M58 77L58 84" stroke="${M.cores[1]}" stroke-width="4.500" stroke-linecap="round"/><path d="M29 27C24 33 25 41 31 45C28 39 28 33 33 28Z"/><path d="M27 72C27 62 29 56 34 50" stroke="${M.cores[1]}" stroke-width="2.200" fill="none"/><ellipse cx="26.500" cy="58" rx="3" ry="6" transform="rotate(-24 26.500 58)"/><ellipse cx="34" cy="62" rx="3" ry="6" transform="rotate(28 34 62)"/></g>`
        + `<g fill="${M.cores[4]}"><circle cx="49" cy="35" r="6.600"/><circle cx="63.500" cy="35" r="6.600"/></g><g fill="none" stroke="${M.cores[0]}" stroke-width="1.700"><circle cx="49" cy="35" r="6.600"/><circle cx="63.500" cy="35" r="6.600"/></g><g fill="${M.cores[0]}"><circle cx="47.300" cy="33.300" r="2"/><circle cx="61.800" cy="33.300" r="2"/></g><path d="M56.300 37L59.400 45L56.300 49L53.200 45Z" fill="${M.cores[0]}" stroke="${M.cores[4]}" stroke-width=".8"/>`
        + `<g fill="none" stroke="${M.cores[3]}" stroke-width="1.700" stroke-linecap="round"><path d="M45 54q2.500 3 5 0M53 54q2.500 3 5 0M61 54q2.500 3 5 0M48 61q2.500 3 5 0M56 61q2.500 3 5 0M52 68q2.500 3 5 0"/><path d="M69 47C70 57 68 66 63 73" stroke-width="1.300"/></g>` },
    // (the denarius: thinner, the beaded edge, the eagle within the laurel)
    romano: { curto: 'denário', curtos: 'denários', g: 'm', forma: 'disco', cores: ['#ffffff', '#e6e4dd', '#b4b0a5', '#7f7a6e', '#504b42'],
      desenha: M => flan(['#fbfaf6', '#d3d0c6', '#9c978a', '#6b665a', M.cores[4]], RODA, { h: 1, z: 4, luz: 0.6 })
        + `<g fill="${M.cores[1]}" filter="url(#r)">${louro(37.500, 9, 12.500, 3.500)}`
        + '<g transform="translate(50 50) scale(1.22) translate(-50 -50.500)"><path d="M50 31C53.500 29 57.500 30.500 58.500 33.500L63 36L58 37.500C58 40.500 57 42 56 43.500C62.500 42 69 35 71 28C75 41 69 53.500 58.500 58L61 69L50 65L39 69L41.500 58C31 53.500 25 41 29 28C31 35 37.500 42 44 43.500C45.500 37 46.500 33 50 31Z"/></g></g>'
        + `<g fill="none" stroke="${M.cores[4]}" stroke-width="1.500" stroke-linecap="round" opacity=".7" transform="translate(50 50) scale(1.22) translate(-50 -50.500)"><path d="M32 37C36 45 40 49 45 50M35.500 47C38.500 51.500 41.500 53.500 45 54.500M68 37C64 45 60 49 55 50M64.500 47C61.500 51.500 58.500 53.500 55 54.500M50 48V61M46 50V59M54 50V59"/></g><circle cx="54.500" cy="29" r="1.300" fill="${M.cores[4]}"/>` },
    // (the copper of Egypt goes by weight — the deben —: a ring beaten round and left open, its two ends flattened)
    egipcio: { curto: 'deben', curtos: 'debens', g: 'm', forma: 'anel', cores: ['#ffe2c0', '#eb9a62', '#b85f31', '#7c371b', '#47190b'],
      desenha: M => { const A = 'M61 15C80 19 92 34 91 52C90 74 73 91 51 91C28 91 10 74 9 52C8 34 19 19 37 15L43 34C33 37 28 44 28.500 53C29 64 39 72.500 51 72.500C62.500 72.500 71.500 64 71.500 53C71.500 44 66 37 57 34Z';
        return `<defs>${rel('r', 4.2, 9, 0.7)}${chao}${grad('f', M.cores[0], M.cores[1], M.cores[2], M.cores[3])}</defs><path d="${A}" transform="translate(3 5.500)" fill="#000" opacity=".45" filter="url(#ch)"/><path d="${A}" transform="translate(.8 2.800)" fill="${M.cores[4]}"/><path d="${A}" fill="url(#f)" filter="url(#r)"/>`
          + `<g fill="none" stroke="${M.cores[4]}" stroke-width="1.500" stroke-linecap="round" opacity=".6"><path d="M15 45L25 47M14 58L25 57M19 72L29 65M31 83L37 73M49 88V77M67 83L62 73M80 72L72 65M86 58L76 57M85 45L75 47"/></g><g fill="none" stroke="${M.cores[0]}" stroke-width="1.300" stroke-linecap="round" opacity=".75"><path d="M15 47.200L25 49.200M14 60L25 59M20 73.500L30 66.700M32.300 84L38.300 74M50.700 88V77M68.300 82.300L63.300 72.300"/></g>`
          + `<path d="M17.500 45C19 36 24 29 31 25" stroke="${M.cores[0]}" stroke-width="3" stroke-linecap="round" fill="none" opacity=".8"/><path d="M61 15L57 34L62.500 36L66.500 17Z" fill="${M.cores[0]}" opacity=".55"/><path d="M37 15L43 34L38.500 36L32 17.500Z" fill="${M.cores[4]}" opacity=".35"/>`; } },
    // (hacked silver: a bar with the nicks of those who tried the metal, and a piece cut of a coin come from far away — with half the face of
    // a king nobody here knew: planos/moeda.md)
    nordico: { curto: 'peça', curtos: 'peças', g: 'f', forma: 'barra', cores: ['#ffffff', '#dbe4ec', '#9caab7', '#647382', '#3a4754'],
      desenha: M => { const C = 'M33 30C35 15 49 4 65 5C83 6 96 20 95 38C95 52 88 62 77 68Z', B = 'M5 70L58 40L71 48L74 61L21 93L7 84Z';
        const rei = G.Cunho ? `<g clip-path="url(#ct)"><g transform="translate(66 39) scale(.6) translate(-50 -50)">${G.Cunho.rosto(G.Cunho.BASE, ['#ffffff', '#dbe4ec', '#9caab7', '#647382', '#3a4754'], { fita: 'faixa', leve: 1 })}</g></g>` : '';
        return `<defs><clipPath id="ct"><path d="${C}"/></clipPath>${rel('r', 1.3, 6)}${chao}${grad('f', M.cores[0], M.cores[1], M.cores[2], M.cores[3])}<linearGradient id="b" x1=".2" y1="0" x2=".8" y2="1"><stop offset="0" stop-color="${M.cores[0]}"/><stop offset=".5" stop-color="${M.cores[1]}"/><stop offset="1" stop-color="${M.cores[2]}"/></linearGradient></defs>`
          + `<g fill="#000" opacity=".42" filter="url(#ch)" transform="translate(3 5.500)"><path d="${C}"/><path d="${B}"/></g><path d="${C}" transform="translate(.8 2.600)" fill="${M.cores[4]}"/><path d="${C}" fill="url(#f)"/><g filter="url(#r)" clip-path="url(#ct)"><circle cx="65" cy="35" r="27" fill="none" stroke="${M.cores[1]}" stroke-width="3" stroke-linecap="round" stroke-dasharray="0 5.655"/></g>${rei}`
          + `<path d="${B}" transform="translate(.8 3.400)" fill="${M.cores[4]}"/><path d="M58 40L71 48L18 79L5 70Z" fill="url(#b)"/><path d="M71 48L74 61L21 93L18 79Z" fill="${M.cores[2]}"/><path d="M5 70L18 79L21 93L7 84Z" fill="${M.cores[3]}"/>`
          + `<path d="M5 70L58 40L71 48" fill="none" stroke="${M.cores[0]}" stroke-width="1.600" stroke-linejoin="round"/><path d="M18 79L71 48M18 79L21 93" fill="none" stroke="${M.cores[0]}" stroke-width="1.300" opacity=".85"/>`
          + `<g stroke="${M.cores[4]}" stroke-width="2.800" stroke-linecap="round"><path d="M20 63L32 70.500M29.500 57.500L41.500 65M46 48L58 55.500"/></g><g stroke="${M.cores[0]}" stroke-width="1.100" stroke-linecap="round" opacity=".9"><path d="M22.300 62L34.300 69.500M31.800 56.500L43.800 64M48.300 47L60.300 54.500"/></g>`; } },
    // (the cacao bean, counted one by one)
    asteca: { curto: 'grão', curtos: 'grãos', g: 'm', forma: 'grao', cores: ['#f0bb8c', '#b8713f', '#7d4220', '#4d2410', '#261006'],
      desenha: M => { const B = 'M71 9C86 15 92 33 86 52C79 74 60 91 40 91C22 91 11 78 13 60C15 40 29 21 47 12C55 8 63 6 71 9Z';
        return `<defs>${rel('r', 5, 17, 0.55)}${chao}${grad('f', M.cores[0], M.cores[1], M.cores[2], M.cores[3])}</defs><path d="${B}" transform="translate(3.500 5.500)" fill="#000" opacity=".45" filter="url(#ch)"/><path d="${B}" transform="translate(.6 2)" fill="${M.cores[4]}"/><path d="${B}" fill="url(#f)" filter="url(#r)"/>`
          + `<g fill="none" stroke-linecap="round"><g stroke="${M.cores[4]}" stroke-width="2.400" opacity=".62"><path d="M74 13C76 34 58 66 27 83"/><path d="M63 12C58 34 41 57 17 68"/><path d="M84 27C82 48 66 73 44 87"/></g><g stroke="${M.cores[0]}" stroke-width="1.500" opacity=".5"><path d="M71 14C73 34 55 64 25 80"/><path d="M60 13C55 34 39 55 17 65"/><path d="M81 27C79 47 63 71 42 85"/></g></g>`
          + `<ellipse cx="39" cy="33" rx="13" ry="5" transform="rotate(-47 39 33)" fill="#fff" opacity=".42"/><path d="M71 9C75 8 78 10 79 14C76 16 72 15 71 9Z" fill="${M.cores[0]}" opacity=".8"/>`; } },
    // (the first cities: the silver weighed — a coil of thick wire, cut to the weight — lying on the scribe's tablet, with the wedges of
    // the sum noted in the clay)
    classico: { curto: 'siclo', curtos: 'siclos', g: 'm', forma: 'barra', cores: ['#ffffff', '#e4e6e6', '#a6adb2', '#6c757c', '#3b434a'],
      desenha: M => { const T0 = 'M30 7C45 4 72 7 87 11C92 26 93 58 88 80C73 86 45 85 29 81C24 60 24 27 30 7Z', A = 'M12 60C12 45 27 36 43 38C58 40 68 51 65 65C62 78 47 85 33 82C22 79 17 70 22 61C27 53 41 52 47 59C51 65 45 71 39 69';
        const q = (x, y, g) => `<path d="M-2.700 -2.600L2.700 -2.600L.5 .6L.3 7L-.5 .6Z" transform="translate(${x} ${y}) rotate(${g})"/>`; let cu = ''; for (const [x, y, g] of [[38, 17, 0], [45, 17, 0], [53, 19, -90], [66, 17, 0], [73, 18, 0], [80, 19, -40], [38, 31, -90], [50, 30, 0], [57, 30, 0], [64, 31, -45], [74, 31, 0], [80, 32, 0], [71, 45, 0], [79, 46, -90], [73, 59, 0], [80, 60, 0], [72, 72, -90]]) cu += q(x, y, g);
        const f = (w, col, d) => `<path d="${A}" ${d || ''} fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="butt" stroke-linejoin="round"/>`;
        return `<defs>${rel('r', 2.6, 8, 0.75)}${rel('t', 1.6, 4, 0.15)}${chao}${grad('f', '#e9bd8e', '#cf976a', '#a86f45', '#7c4c2b')}</defs><path d="${T0}" transform="translate(2.800 5)" fill="#000" opacity=".42" filter="url(#ch)"/><path d="${T0}" transform="translate(.6 3)" fill="#5b351c"/><path d="${T0}" fill="url(#f)" filter="url(#t)"/><path d="M33 24.500H87M32 38.500H89M68 53H90M68 66.500H89" stroke="#7a4a2a" stroke-width=".9" opacity=".7"/><g fill="#5d351b">${cu}</g><g fill="none" stroke="#f3cfa6" stroke-width=".5" opacity=".6" transform="translate(.7 .7)"></g>`
          + f(12.500, '#000', 'transform="translate(2.400 4.500)" opacity=".45" filter="url(#ch)"') + f(12, M.cores[4], 'transform="translate(.5 1.700)"') + `<g filter="url(#r)">${f(11, M.cores[1])}</g>`
          + `<g stroke="${M.cores[4]}" stroke-width="1.500" stroke-linecap="round" opacity=".6"><path d="M30 34.500L32 44M54 38L50.500 47M69 58L59.500 59.500M53 84.500L49.500 75"/></g>`; } },
  };

  // ------------------------------ whose money ------------------------------
  const regras = Mo.regras = []; Mo.regra = f => { regras.push(f); return Mo; };
  const facOf = x => { if (typeof x === 'number') return G.Fac && G.Fac.get(x); if (!x || typeof x !== 'object') return null; if (x.civ && x.stock) return x; if (x.type && x.set !== undefined && x.w !== undefined) return G.Fac.get(G.Village.facOfSet(x.set)); return G.Fac && G.Fac.get(G.Fac.idOfV(x)); };
  const NOMES = civ => (G.Falas && G.Falas.MONEY && G.Falas.MONEY[civ]) || null; // (the name in full is the people's speech: act-falas.js, and only here is it read)
  Mo.de = function (x) {
    const f = facOf(x); const civ = typeof x === 'string' ? x : f ? f.civ : 'classico'; const c = T[civ] ? civ : 'classico'; const t = T[c], nm = t.nome ? [t.nome, t.plural || t.nome + 's'] : NOMES(c) || [t.curto, t.curtos]; // (the money's own name first, if it says one)
    const M = { chave: c, civ: c, fac: f ? f.id : 0, nome: nm[0], plural: nm[1], curto: t.curto, curtos: t.curtos, g: t.g, forma: t.forma, cores: t.cores, desenha: t.desenha, troca: f && G.Eco && G.Eco.coinage && !G.Eco.coinage(f.id) ? 1 : 0 };
    if (f) for (const r of regras) { const o = r(f, M); if (o) Object.assign(M, o); }
    return M;
  };

  // a mantle of cotton folded in five, seen from the corner: its woven border comes back in every fold, and the cord of maguey fibre presses
  // it soft where it goes over (it was four flat boards with a gift's ribbon, their right edge burnt black by the relief: L-2416c)
  function manta([luz, pano, meia, som, fundo]) {
    const R = '#a5331f', V = '#23776b', H = 5.3, d1 = x => +x.toFixed(1), p = (x, y) => d1(x) + ' ' + d1(y); // (the red of the cochineal, the blue-green of their dyers; how thick a fold is)
    // (one fold, from the lit face round the near corner to the shaded one; used five times)
    const vai = (y, a, b) => `M${p(a, 40 + y)}Q16.5 ${d1(43.5 + y)} 26 ${d1(50.5 + y)}Q33 ${d1(52.6 + y)} 40 ${d1(57.4 + y)}Q45 ${d1(61.2 + y)} 50.5 ${d1(57 + y)}Q60 ${d1(50.4 + y)} 69.6 ${d1(47.4 + y)}Q82 ${d1(38.4 + y)} ${p(b, 33 + y)}`;
    const faixa = (a, b, cor) => [t => [7 + 38 * t, 39.7 + 20 * t], t => [94 - 49 * t, 32.5 + 27 * t]].map(F => { const [x, y] = F(a), [z, w] = F(b); return `<path d="M${p(x, y)}L${p(z, w)}v${H - 0.2}L${p(x, y + H - 0.2)}Z" fill="${cor}"/>`; }).join('');
    const dobra = `<g id="d"><path d="${vai(0, 7, 94)}C97.4 34 97.4 37.6 94 38.3Q82 43.7 69.6 52.7Q60 55.7 50.5 62.3Q45 66.5 40 62.7Q33 57.9 26 55.8Q16.5 48.8 7 45.3C3.4 44.6 3.4 41 7 40Z" fill="url(#q)"/>${faixa(0.1, 0.2, R)}${faixa(0.24, 0.28, V)}<g fill="none"><path d="${vai(H - 0.7, 6, 95)}" stroke="${fundo}" stroke-width="1.5" opacity=".42"/><path d="${vai(1, 6.4, 95)}" stroke="#fff" stroke-width=".9" opacity=".55"/></g></g>`;
    // (its upper face, drawn flat, a hundred by a hundred, and laid on the four corners: the two borders with their stepped frets, the weave)
    const topo = 'M10 38.4Q21 31.6 32 28.2Q43 21 53 17.2Q56 15.6 59.5 17.2Q67 19.8 74.6 24.8Q84 27.2 93 32.2Q96.5 34 93 35.4Q82 39.4 69.6 48.4Q60 51.4 50 58.4Q45 61.4 40.5 58.6Q33 53.6 26 51.5Q16.5 44.5 9 42Q5 40 10 38.4Z';
    let gregas = '', trama = '', pilha = ''; for (let i = 0; i < 9; i++) gregas += `M${3 + i * 11} 7.5v-7h3v-4h3v-4h3v11h-3v4Z`; for (let i = 0; i < 24; i++) trama += `M0 ${30 + i * 1.75}H100`; for (let i = 4; i >= 0; i--) pilha += `<use href="#d" y="${d1(i * H)}"/>`;
    // (the cord, twisted; its two ends, a little frayed)
    const corda = pts => { const d = 'M' + pts.map(q => p(q[0], q[1])).join('L'); let t = ''; for (let i = 1; i < pts.length; i++) { const [a, b] = [pts[i - 1], pts[i]], L = Math.hypot(b[0] - a[0], b[1] - a[1]), c = (b[0] - a[0]) / L, e = (b[1] - a[1]) / L, u = 1.8 * c - 3 * e, w = 1.8 * e + 3 * c; for (let k = 1.4; k < L; k += 2.6) t += `M${p(a[0] + c * k - u / 2, a[1] + e * k - w / 2)}l${p(u, w)}`; } return `<path d="${d}" stroke="#5d421c" stroke-width="5"/><path d="${d}" stroke="#d9b777" stroke-width="3.5"/><path d="${t}" stroke="#8a6530" stroke-width=".9"/>`; };
    const ponta = (d, f) => `<path d="${d}" stroke="#5d421c" stroke-width="3.9"/><path d="${d}" stroke="#d9b777" stroke-width="2.5"/><path d="${f}" stroke="#d9b777" stroke-width=".7"/>`, pe = 5 * H - 1;
    return `<defs>${chao}<linearGradient id="q" gradientUnits="userSpaceOnUse" x1="5" y1="0" x2="96" y2="0"><stop offset="0" stop-color="${luz}"/><stop offset=".38" stop-color="${pano}"/><stop offset=".48" stop-color="${meia}"/><stop offset="1" stop-color="#b19b74"/></linearGradient><linearGradient id="k" x1="0" y1="0" x2="1" y2=".7"><stop offset="0" stop-color="#fffef9"/><stop offset="1" stop-color="#eadcc1"/></linearGradient><clipPath id="tp"><path d="${topo}"/></clipPath>${dobra}<g id="ba"><path d="M-4 -12H104V12H-4Z" fill="${R}"/><path d="M-4 -17H104v3H-4ZM-4 14H104v3H-4Z" fill="${V}"/><path d="${gregas}" fill="${luz}"/></g></defs>`
      + `<path d="M6 62L45 86L95 60L97 64C84 80 60 92 45 92C32 92 10 78 4 68Z" fill="#000" opacity=".45" filter="url(#ch)"/>${pilha}<path d="${topo}" fill="url(#k)"/>`
      + `<g clip-path="url(#tp)"><g transform="matrix(.49 -.24 .38 .2 7 40)"><use href="#ba" transform="translate(0 82) scale(1 .72)"/><use href="#ba" transform="translate(0 16) scale(1 .72)"/><path d="${trama}" stroke="${som}" stroke-width=".7" opacity=".22"/></g><path d="M26 51L74 26.5M32 29L69 47" opacity=".3" stroke="${fundo}" stroke-width="8" fill="none" filter="url(#ch)"/></g><path d="${topo}" fill="none" stroke="#fff" stroke-width=".8" opacity=".7"/>`
      + `<g fill="none" stroke-linejoin="round">${corda([[74.3, 25.2], [26, 50], [26, 50 + pe]])}${corda([[32.6, 28.4], [69.6, 46.4], [69.6, 46.4 + pe]])}<g stroke-linecap="round">${ponta('M50 38C47 33.5 44 32 40.5 32.6', 'M39.5 32L36.9 32.3M39.5 33L37 33.9M39.8 33.7L37.8 35.2')}${ponta('M51 38C54 41.3 57 41.8 60.5 40.4', 'M61.4 39.2L63.6 37.9M61.7 40.1L64.1 39.5M61.5 41L63.5 41.1')}</g></g>`
      + '<path d="M45.6 38.2C46.2 34.6 51.5 33.4 54.6 35.6C57 37.6 55.4 41.4 51.6 42C48 42.5 45.2 41 45.6 38.2Z" fill="#d9b777" stroke="#5d421c" stroke-width="1.2"/><path d="M47.3 39.8C49 36.8 51.6 35.6 54.2 36.3M49.6 41C51 38.9 53 38 55 38.4" fill="none" stroke="#8a6530" stroke-width=".9"/>';
  }

  // the money of the great value of a people that has struck it (the Roman's gold, the Aztec's mantles: G.Dinheiro) → { nome, plural, vale:
  // how many of the common coin a piece is — a batch of it in the table of the money: a second number here would make coins of nothing —, desenha } — or null
  const GRANDE = {
    // (the áureo: the same die, in gold)
    romano: { cores: ['#fff6cf', '#f4d06a', '#c08a24', '#855610', '#4d2f06'], desenha: (M, m) => { const v = m.rei && G.S.villagers.get(m.rei), t = v && G.Cunho.traco(v); return t ? G.Cunho.moeda(t, G.Cunho.COM_ROSTO.romano, M.cores, v.id) : T.romano.desenha(Object.assign({}, T.romano, M)); },
      miudo: (M, m) => { const v = m.rei && G.S.villagers.get(m.rei), t = v && G.Cunho.traco(v); return t ? G.Cunho.miudo(t, G.Cunho.COM_ROSTO.romano, M.cores) : ''; } },
    // (the quachtli: the mantle of cotton, folded and tied)
    asteca: { cores: ['#fffaf0', '#efe3cd', '#cdb996', '#94805e', '#4d3f2a'], desenha: M => manta(M.cores) },
  };
  Mo.grande = function (x) {
    const f = facOf(x), D = G.Dinheiro; const q = f && D && D.do(f).grande, g = f && GRANDE[f.civ]; if (!q || !g || !f.din || !f.din.n[q.k]) return null; const m = Mo.de(f);
    return { chave: 'grande:' + m.chave, civ: f.civ, fac: f.id, rei: m.rei, nome: q.nome[0], plural: q.nome[1], vale: q.lote * q.por, feito: f.din.n[q.k], forma: f.civ === 'asteca' ? 'barra' : 'disco', cores: g.cores, desenha: () => g.desenha(g, m), miudo: g.miudo && m.rei ? () => g.miudo(g, m) : undefined };
  };

  // ------------------------------ a sum, written ------------------------------
  // (the comma, at most two places and no empty ones; the thousands apart; the minus as long as the plus)
  Mo.num = function (n) { const a = Math.round(Math.abs(+n || 0) * 100) / 100; const p = String(a).split('.'); return p[0].replace(/\B(?=(\d{3})+(?!\d))/g, '\u00a0') + (p[1] ? ',' + p[1] : ''); };
  const um = n => Math.abs(Math.round(Math.abs(n) * 100) / 100 - 1) < 0.005;
  Mo.nome = (n, x) => { const M = Mo.de(x); return um(n) ? M.nome : M.plural; };
  Mo.curto = (n, x) => { const M = Mo.de(x); return um(n) ? M.curto : M.curtos; };
  Mo.quanto = (n, x) => Mo.num(n) + ' ' + Mo.nome(n, x);
  Mo.sinal = (n, x) => (Math.abs(n) < 0.005 ? '' : n < 0 ? '\u2212' : '+') + Mo.num(n) + (x === undefined ? '' : ' ' + Mo.nome(n, x));

  // ------------------------------ the figure ------------------------------
  // (made once for each key; an <img> of its own document: the colours and the lights of one never touch another's)
  const SRC = new Map(), IMG = new Map();
  // (px: how big it will be seen — of a coin with a die of its own for the size of a letter, that one up to MIUDO px: L-2418)
  Mo.MIUDO = 32; const eMiudo = (M, px) => px > 0 && px <= Mo.MIUDO && !!M.miudo;
  Mo.svg = function (x, px) { const M = x && x.desenha && x.chave ? x : Mo.de(x); return `<svg xmlns="http://www.w3.org/2000/svg" width="192" height="192" viewBox="0 0 100 100">${(eMiudo(M, px) ? M.miudo : M.desenha)(M).replace(/(\.\d*?[1-9])0+(?=\D)/g, '$1').replace(/\.0+(?=\D)/g, '')}</svg>`; }; // (the noughts at the end of a number are only weight)
  // (x may be a money itself: what Mo.de or Mo.grande answered)
  Mo.src = function (x, px) { const M = x && x.desenha && x.chave ? x : Mo.de(x), k = (eMiudo(M, px) ? 'miudo:' : '') + M.chave; let s = (G.CunhoVivo && G.CunhoVivo.figura(M, px)) || SRC.get(k); if (!s) { s = 'data:image/svg+xml,' + encodeURIComponent(Mo.svg(M, px)).replace(/'/g, '%27').replace(/\(/g, '%28').replace(/\)/g, '%29'); if (SRC.size > 40) SRC.clear(); SRC.set(k, s); } return s; };
  Mo.fig = function (x, px, cls) { const M = x && x.desenha && x.chave ? x : Mo.de(x); return `<img class="mo-fig${cls ? ' ' + cls : ''}" data-forma="${M.forma}" data-k="${M.chave}" src="${Mo.src(M, px)}" width="${px}" height="${px}" alt="" draggable="false" decoding="sync">`; };
  // (the figure drawn once into its own picture: a canvas that drew the SVG itself would trace every curve and every shade again, coin by
  // coin and frame by frame — a pot of forty made the cup skip its count)
  Mo.imagem = function (x, px) {
    const M = x && x.desenha && x.chave ? x : Mo.de(x), r = G.CunhoVivo && G.CunhoVivo.imagem(M, px); if (r) return r; const s = Mo.src(M, px); let e = IMG.get(s); if (!e) { e = { i: new Image(), c: null }; e.i.src = s; if (IMG.size > 40) IMG.clear(); IMG.set(s, e); }
    if (!e.c && e.i.complete === true && e.i.naturalWidth > 0) { e.c = document.createElement('canvas'); e.c.width = e.c.height = 160; e.c.getContext('2d').drawImage(e.i, 0, 0, 160, 160); }
    return e.c;
  };
})(window.G);
