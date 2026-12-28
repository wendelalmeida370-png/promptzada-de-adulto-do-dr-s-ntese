'use strict';
// ============================================================
//  Cunho: the die of a people that strikes its money with the
//  face of who rules (I-2 W, D-1175): the profile in relief, cut
//  from the ruler's own features — G.Feicao, the same the 3D
//  gives them: the nose, the brow, the chin, the jaw, the lips,
//  the hair and how it goes, the beard, the years —, as a cutter
//  of dies would: a big head, clean lines, the hair in locks.
//  Only seen: it reads the ruler and answers with a drawing.
//  Another ruler, another die; the same ruler, a new one every
//  five years of age (the coin of today: the pieces of before are
//  not kept apart). The signs round the edge are invented — no
//  letters, no name of any real person.
//
//    G.Cunho.traco(v)        → the numbers of the profile, from a person (null without a genome)
//    G.Cunho.rosto(t, c, o)  → the inside of an SVG: the head, 100 × 100 (t: a traco; c: the metal's five colours; o: { fita: 'louro' | 'faixa' })
//    G.Cunho.chave(t)        → all the drawing depends on, in a word
//    G.Cunho.miudo(t, P, c)  → the coin of 32 px and less: its own die, a bigger head in three flat tones, no signs, no pearls
//  A people that comes to strike coins: its line in COM_ROSTO.
// ============================================================
(function (G) {
  const Mo = G.Moeda; if (!Mo || !Mo.arte) return; const { rel, chao, grad, contas, RODA } = Mo.arte;
  const Cu = G.Cunho = {}; const r1 = x => Math.round(x * 10) / 10, cl = (x, a, b) => (x < a ? a : x > b ? b : x);
  Cu.COM_ROSTO = { romano: { fita: 'louro', forma: RODA, borda: 1 }, grego: { fita: 'faixa', forma: 'M49 5C65 3 80 11 88 23C96 35 97 50 92 64C86 80 72 93 55 95C40 97 24 91 14 78C5 66 3 49 8 35C14 19 31 7 49 5Z', borda: 0 } };

  // the numbers of a face: rounded to a tenth (the relief of a coin holds no more), the age by five years
  Cu.traco = function (v) {
    const fe = v && G.Feicao && G.Feicao.of(v); if (!fe) return null; const X = G.Feicao.IDX, w = n => cl(Math.round(fe.w[X[n]] * 5) / 5, -1.4, 1.4); const id = Math.floor((v.age || 30) / 5) * 5, fem = v.g === 'f';
    const hh = k => G.hash((v.id || 0) * 13 + k * 7919); // (the same dice the 3D reads for the beard: look3d.js outfitOf)
    let barba = 0; const civ = (G.Fac.ofV(v) || {}).civ;
    if (!fem && id >= 20 && hh(12) < (civ === 'grego' ? 0.5 : 0.22)) barba = fe.barba > 0.6 ? 3 : fe.barba > -0.4 ? 2 : 1; else if (!fem && id >= 20 && fe.barba > 1.4) barba = 2;
    const c = fe.calv + (id - 25) / 22;
    return { fem: fem ? 1 : 0, id, tex: fe.tex, calvo: fem || id < 25 ? 0 : c > 2.2 && id >= 40 ? 2 : c > 1 ? 1 : 0, barba, testa: w('testa'), arcada: w('arcada'), ponte: w('narizPonte'), nariz: w('narizLongo'), ponta: w('narizPonta'), labios: w('labios'), queixo: w('queixo'), mandibula: w('mandibula'), longo: w('rostoLongo'), cranio: w('cranio'), orelha: w('orelhas'), gordo: Math.round((fe.w[X.gordo] - fe.w[X.magro]) * 2) / 2 };
  };
  Cu.chave = t => (t ? Object.values(t).join(',') : '');
  const BASE = Cu.BASE = { fem: 0, id: 35, tex: 1, calvo: 0, barba: 0, testa: 0, arcada: 0.2, ponte: 0.4, nariz: 0.4, ponta: 0, labios: 0, queixo: 0.3, mandibula: 0.2, longo: 0, cranio: 0, orelha: 0, gordo: 0 };

  // two colours, mixed: the head is cut in a tone under the field's, or the light burns the cheek white and the face is gone
  const tom = (a, b, k) => '#' + [1, 3, 5].map(i => Math.round(parseInt(a.slice(i, i + 2), 16) * (1 - k) + parseInt(b.slice(i, i + 2), 16) * k).toString(16).padStart(2, '0')).join('');

  // a smooth line through points (Catmull-Rom); a point with a third number is a corner
  function linha(P, fecha) {
    const n = P.length, at = i => (fecha ? P[(i + n) % n] : P[cl(i, 0, n - 1)]); let s = `M${r1(P[0][0])} ${r1(P[0][1])}`;
    for (let i = 0; i < (fecha ? n : n - 1); i++) { const a = at(i), b = at(i + 1), p = a[2] ? a : at(i - 1), q = b[2] ? b : at(i + 2); const k = 1 / 6;
      s += `C${r1(a[0] + (b[0] - p[0]) * k)} ${r1(a[1] + (b[1] - p[1]) * k)} ${r1(b[0] - (q[0] - a[0]) * k)} ${r1(b[1] - (q[1] - a[1]) * k)} ${r1(b[0])} ${r1(b[1])}`; }
    return s + (fecha ? 'Z' : '');
  }
  // the locks of a head of hair: short curved strokes laid in rows along the skull, by the kind of the hair (straight, waved, curled, tight)
  // (one lock drawn once and set all over the head: a coin travels in every line of money of the page; leve: half of the locks, for a head
  // seen the size of a nail)
  function mechas(t, dentro, leve) {
    let s = t.tex >= 2 ? '' : `<defs><path id="mh" d="M-4.200 ${t.tex ? 1.5 : 0.600}C-1.500 ${t.tex ? -2.600 : -1.200} 1.500 ${t.tex ? 2.600 : -0.800} 4.200 ${t.tex ? -1.200 : 1.200}"/></defs>`; const n = t.tex >= 2 ? 9 : 8;
    for (let j = 0; j < 5; j++) for (let i = 0; i < n + 3; i++) {
      const a = Math.PI * (0.92 + i / (n + 1) * 1.02) + (j % 2) * 0.09, R = 29 - j * 5.6; const x = 43.500 + Math.cos(a) * R * 0.92, y = 41 + Math.sin(a) * R * 0.95; if (!dentro(x, y) || (leve && (i + j) % 2)) continue;
      const g = a * 180 / Math.PI + 90;
      s += t.tex >= 2 ? `<circle cx="${r1(x)}" cy="${r1(y)}" r="${t.tex === 3 ? 1.9 : 2.5}"/>` : `<use href="#mh" transform="translate(${r1(x)} ${r1(y)}) rotate(${Math.round(g)})"/>`;
    }
    return s;
  }

  // the head, looking to the right
  Cu.rosto = function (t, c, o) {
    o = o || {}; const L = y => y + (y - 41) * 0.055 * t.longo; const velho = cl((t.id - 45) / 30, 0, 1), jovem = t.id < 20 ? 1 : 0; const f = t.fem ? 0.6 : 1;
    const nx = 73 + t.nariz * 2.8 - jovem * 1.5, ny = L(52.500 + t.nariz * 1.300 - t.ponta * 1.600 + velho * 1.300), brow = 65.300 + t.arcada * 1.800 * f, jaw = 63.500 + t.mandibula * 2.2 + t.gordo * 1.2, qx = 67.300 + t.queixo * 2.600;
    const frente = [[58, 17.500], [62.300 + t.testa * 1.1, 24.500], [64.200 + t.testa * 1.6, 31.500], [brow, 37.200], [64 + t.ponte * 1.500, 41.300], [67.400 + t.ponte * 1.900 + t.nariz * 0.500, L(46.200)], [nx, ny], [nx - 1.700, L(54.800 + velho * 0.900)], [66.500, L(55.800), 1], [68.400 + t.labios * 1.1 - velho, L(59.400)], [65.300, L(61.300), 1], [67.800 + t.labios * 1.1 - velho, L(64)], [65.200, L(66.800)], [qx, L(71)], [qx - 3, L(75.600)], [59, L(76.500 + t.gordo * 1.5)]];
    const pescoco = [[55.500 + t.gordo, 82], [58, 89], [63, 93.500, 1], [50, 96.800], [35, 95.500], [25.500, 90, 1], [31.500, 82], [31.500 - t.gordo, 72], [27, 62]];
    const cr = 1 + t.cranio * 0.045; const nuca = [[20.500 / cr, 51], [19 / cr, 40], [22.500 / cr, 27], [31, 17], [44, 12.800 / cr]];
    const cabeca = linha(frente.concat(pescoco, nuca), true);
    // the hair: the line of it from the brow to before the ear, round behind and down to the nape
    const rec = t.calvo === 1 ? 9 : velho * 2.500; const kx = t.tex >= 2 ? 1.6 : 0.8; let cabelo, dentro;
    if (t.fem) { cabelo = linha([[62.500, 25], [59.500, 31], [54, 38], [47.500, 43.500], [41, 47], [37.500, 53], [33, 58.500], [26, 60], [18.500, 50], [17, 38], [21.500, 24.500], [31, 14.500], [45, 10.300], [57, 14.500]], true); dentro = (x, y) => y < 42 - (x - 46) * 0.9 && y < 52; }
    else if (t.calvo === 2) { cabelo = linha([[48, 37], [48.500, 44], [46.500, 50], [42, 45], [38.500, 53], [35.500, 63], [28.500, 66.500], [20.500, 53], [18.500, 42], [21, 34], [30, 32], [40, 33.500]], true); dentro = (x, y) => y > 33 && x < 46 && (x < 36 || y < 42); }
    else { cabelo = linha([[61.500 - rec, 23 - rec * 0.2], [58.500 - rec, 29.500], [55 - rec * 0.6, 32], [53, 37.500], [49.800, 41.500], [49, 48.500], [46.500, 51], [42.500, 44], [38.500, 53], [36, 63.500], [28.500, 67], [20.500 - kx, 53], [17.800 - kx, 40], [21 - kx, 26], [30.500, 15 - kx], [44.500, 10.800 - kx], [56 - rec, 14 - kx * 0.5]], true); dentro = (x, y) => (y < 31 || x < 51) && (y < 43 || x < 38) && x < 60 - rec; }
    // the beard: full, short or the moustache alone
    const by = L(75.500); const B = t.barba === 3 ? [[49.500, 47], [53, L(56)], [58.500, L(60.500)], [64, L(57.500)], [67.800, L(58.500)], [66.500, L(61.500)], [68, L(66)], [qx + 2.600, L(71)], [qx + 1.500, L(79)], [qx - 4.500, L(85.500)], [54, L(82.500)], [46.500, jaw + 11], [42.500, jaw + 2], [45.500, 54]]
      : t.barba === 2 ? [[49.500, 47], [52, L(58)], [58, L(63.500)], [63.500, L(64.500)], [65.800, L(66.500)], [qx + 0.900, L(71)], [qx - 2.400, by + 1.500], [57.500, by + 2.300], [48, jaw + 8.500], [44, jaw + 1], [46, 54]] : null;
    const barba = B && linha(B, true), bigode = t.barba ? linha([[67.200, L(55.900)], [69, L(58)], [67.200, L(60.800)], [63.500, L(61.600)], [60, L(64)], [57.300, L(67.600)], [56.600, L(65)], [58.500, L(60.200)], [62.500, L(56.800)]], true) : '';
    const pontas = [[66.800, 57, 66, 60.200], [64.800, 57.200, 63, 61], [62.600, 58, 60.400, 62.600], [60.600, 59.800, 58.300, 65]].map(q => `M${q[0]} ${r1(L(q[1]))}Q${r1((q[0] + q[2]) / 2 + 0.700)} ${r1(L((q[1] + q[3]) / 2 + 0.500))} ${q[2]} ${r1(L(q[3]))}`).join('');
    let fios = ''; if (barba) { const nn = t.barba === 3 ? 26 : 16; for (let i = 0; i < nn; i++) { const u = (i * 0.618) % 1, w = i / nn; const x = 47.500 + u * 19, y = L(t.barba === 3 ? 62 + w * 19 : 65.500 + w * 11) - (1 - u) * 6; if (x < 56 && y > jaw + 10 || y > L(80) && x > 65) continue; fios += t.tex >= 2 ? `<circle cx="${r1(x)}" cy="${r1(y)}" r="1.700"/>` : `<path d="M${r1(x)} ${r1(y)}c1.500 1 ${t.tex ? -0.500 : 1.800} 3 1.600 4.600"/>`; } }
    // the laurel or the band, from over the brow to the nape, and its two ribbons
    const px = i => { const u = i; const x = 59.500 - rec * 0.4 - u * 39.500, y = 28.500 - Math.sin(u * Math.PI) * 3.500 + u * 17; return [x, y]; };
    let fita = ''; const rib = '<path d="M20.500 45.500C16.500 52 18.500 58 13.500 65L17 66C21.500 59 20 53 23.500 48ZM22.500 46.500C21 55 24.500 61 21 71L24.500 71.500C28 62 25 55 26 48.500Z"/>';
    if (o.fita === 'louro') { for (let i = 0; i < 9; i++) { const [x, y] = px(i / 8.600), [x2, y2] = px(i / 8.600 - 0.05), a = Math.atan2(y2 - y, x2 - x) * 180 / Math.PI; for (const q of [-1, 1]) fita += `<path d="M-1 0C2 -3.300 7 -3 10.500 0C7 3 2 3.300 -1 0Z" transform="translate(${r1(x)} ${r1(y)}) rotate(${Math.round(a + q * 26)})"/>`; } fita += rib; }
    else if (o.fita === 'faixa') { const P = [], Q = []; for (let i = 0; i <= 6; i++) { const [x, y] = px(i / 6); P.push([x, y - 1.900]); Q.unshift([x, y + 1.900]); } fita = `<path d="${linha(P)}L${linha(Q).slice(1)}Z"/>${rib}`; }
    const Rf = o.leve ? 'Rm' : 'Rf', S = c[4], H = c[0], pele = tom(c[1], c[2], 0.5), pelo = tom(c[1], c[2], 0.35), ok = `fill="none" stroke-linecap="round" stroke-linejoin="round"`; const ey = 43.300;
    // (the small die: at the size of a letter the relief is noise — the outline, the hair, the band, the beard and an eye, flat and thick)
    if (o.miudo) {
      const T = `stroke="${S}" stroke-linejoin="round" stroke-linecap="round"`, escuro = tom(c[3], c[4], 0.45);
      const P = [0, 1, 2, 3, 4, 5].map(i => px(i / 5)), folha = (i, q) => { const [x, y] = px(i / 4.300), [x2, y2] = px(i / 4.300 - 0.05); return `<path d="M-4 0C2 -7.500 10 -7 15 0C10 7 2 7.500 -4 0Z" transform="translate(${r1(x)} ${r1(y)}) rotate(${Math.round(Math.atan2(y2 - y, x2 - x) * 180 / Math.PI + q)})"/>`; };
      const cinta = o.fita === 'louro' ? `<g fill="${H}" ${T} stroke-width="2">${[3, 2, 1, 0].map(i => folha(i * 1.15, i % 2 ? 26 : -24)).join('')}</g>` : o.fita ? `<path d="${linha(P)}" fill="none" ${T} stroke-width="9.500"/><path d="${linha(P)}" fill="none" stroke="${H}" stroke-width="5.500" stroke-linecap="round"/>` : '';
      return `<path d="${cabeca}" fill="${H}" ${T} stroke-width="7.500"/><path d="${cabeca}" fill="${H}"/>` + (t.fem ? `<path d="M27 47C37 46 39 57 34 64C28 71 16 70 13.500 61C12 53 18 48 27 47Z" fill="${escuro}" ${T} stroke-width="3"/>` : '')
        + (barba ? `<path d="${barba}" fill="${escuro}"/>` : bigode ? `<path d="${bigode}" fill="${escuro}"/>` : '') + `<path d="${cabelo}" fill="${escuro}"/>`
        + (t.barba > 1 ? '' : `<path d="M59 ${r1(L(80))}L46.500 ${r1(jaw + 6)}V56" fill="none" stroke="${c[2]}" stroke-width="5.500" stroke-linejoin="round" stroke-linecap="round"/>`) + `<path d="M55 ${ey - 2}L${brow - 2.500} ${ey - 3}" fill="none" ${T} stroke-width="4.500"/><path d="M59.500 ${ey - 1}V${ey + 2.500}" ${T} stroke-width="5.500"/>${t.barba > 1 ? '' : `<path d="M67 ${r1(L(61.500))}L61.500 ${r1(L(62.300))}" fill="none" ${T} stroke-width="2.600"/>`}` + cinta;
    }
    const rugas = (velho > 0.3 ? `<path d="M${brow - 7} 30.500q3.500 -.8 6 .4M${brow - 7.500} 33.800q3.500 -.8 6 .3M53.500 42l-3.500 -1.300M53.500 44.500l-3.800 .5M53.700 47l-3.200 2"/>` : '') + (velho > 0 || t.gordo > 0.4 ? `<path d="M64.500 ${r1(L(54.500))}C61.500 ${r1(L(57))} 60 ${r1(L(60))} 60 ${r1(L(63))}"/>` : '') + (t.id >= 35 ? '<path d="M44 80C44.500 85 43 89 40.500 92M52 80C51.500 84 52.500 88 54.500 91"/>' : '');
    return `<defs>${rel('Rg', 3.600, 11, 0.45)}${rel('Rm', 1.5, 6.500, 0.5)}${o.leve ? '' : rel('Rf', 0.7, 4, 0.5)}${chao}<filter id="so" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.700"/></filter></defs>`
      // (the shade the head throws on the field: what makes it stand up at the size of a letter)
      + `<path d="${cabeca}" transform="translate(1.600 2.200)" fill="${S}" opacity=".6" filter="url(#so)"/>`
      + (t.fem ? `<g fill="${pelo}" filter="url(#Rg)"><path d="M27 48C35 47 37 56 33.500 62.500C29 69 18.500 69 15.500 61C13.500 54 19 49 27 48Z"/></g>` : '')
      + `<path d="${cabeca}" fill="${pele}" filter="url(#Rg)"/>`
      // (the planes of the face: the cheek and the brow up, the socket and the side of the nose down)
      + `<g filter="url(#so)"><ellipse cx="57.500" cy="${r1(L(52))}" rx="5" ry="3.600" fill="${H}" opacity=".5"/><path d="M${brow - 5} 38L${brow - 1} 36L${brow} 39Z" fill="${H}" opacity=".7"/><ellipse cx="59.500" cy="${ey}" rx="4.400" ry="3" fill="${S}" opacity=".5"/><path d="M64 45L${r1(nx - 4.500)} ${r1(ny)}L63.500 ${r1(L(54))}Z" fill="${S}" opacity=".32"/><path d="M57 ${r1(L(77))}C52 ${r1(jaw + 11)} 46 ${r1(jaw + 6)} 44 ${r1(jaw)}L43 ${r1(jaw + 8)}L52 ${r1(L(83))}Z" fill="${S}" opacity=".5"/>${velho > 0.3 ? `<ellipse cx="54.500" cy="${r1(L(59))}" rx="2.800" ry="4.500" fill="${S}" opacity=".35"/>` : ''}</g>`
      + `<g ${ok} stroke="${S}" stroke-width="1" opacity=".62">${rugas}</g>`
      // (the eye, wide and plain as the old dies cut it; the brow; the nostril; the mouth)
      + `<path d="M55.600 ${ey + 0.300}C57.500 ${ey - 2.900} 61 ${ey - 3} 63 ${ey - 1.600}C62.600 ${ey + 0.600} 61.500 ${ey + 1.900} 60 ${ey + 2}C58 ${ey + 2} 56.500 ${ey + 1.300} 55.600 ${ey + 0.300}Z" fill="${H}" stroke="${S}" stroke-width="1.100" stroke-linejoin="round"/><circle cx="60.700" cy="${ey - 0.400}" r="1.200" fill="${S}"/>`
      + `<path d="M54.500 ${ey - 4}C57.500 ${r1(ey - 6.600 - t.arcada * 0.300)} 61.500 ${ey - 6.200} ${brow - 0.900} ${ey - 4.500}" ${ok} stroke="${S}" stroke-width="${t.fem ? 1.200 : 1.900}" opacity=".85"/><path d="M${r1(nx - 4.200)} ${r1(ny + 2.300)}C${r1(nx - 6.500)} ${r1(ny + 0.300)} ${r1(nx - 7.300)} ${r1(ny + 1.600)} ${r1(nx - 6.900)} ${r1(ny + 3)}" ${ok} stroke="${S}" stroke-width="1.200" opacity=".8"/><path d="M65.800 ${r1(L(61.300))}C63.800 ${r1(L(61.200))} 62.300 ${r1(L(61.500))} 61 ${r1(L(62.300 + velho))}" ${ok} stroke="${S}" stroke-width="1.300" opacity=".85"/>${t.barba > 1 ? '' : `<path d="M67.200 ${r1(L(58.400))}Q64.500 ${r1(L(58))} 62.300 ${r1(L(60.600))}Q64.800 ${r1(L(60.700))} 67.600 ${r1(L(60.300))}Z" fill="${H}" opacity=".32"/><path d="M66.800 ${r1(L(63))}Q64.500 ${r1(L(64.600))} 62.500 ${r1(L(63.200))}Q64.500 ${r1(L(62.500))} 66.800 ${r1(L(63))}Z" fill="${H}" opacity=".38"/><path d="M66 ${r1(L(66.700))}Q63.500 ${r1(L(67.600))} 61.500 ${r1(L(66.400))}" ${ok} stroke="${S}" stroke-width="1.200" opacity=".3"/>`}`
      + (barba ? `<path d="${barba}" fill="${pelo}" filter="url(#Rm)"/><g ${ok} stroke="${S}" stroke-width="1.100" opacity=".6">${fios}</g>` : '') + (bigode ? `<path d="${bigode}" fill="${pelo}" stroke="${S}" stroke-width=".6" stroke-opacity=".5" filter="url(#${Rf})"/><path d="${pontas}" ${ok} stroke="${S}" stroke-width=".8" opacity=".6"/>` : '')
      + `<path d="${cabelo}" fill="${pelo}" filter="url(#Rm)"/><g ${ok} stroke="${S}" stroke-width="1.500" opacity=".62"><g id="mc">${mechas(t, dentro, o.leve)}</g></g><g ${ok} stroke="${H}" stroke-width=".8" opacity=".75" transform="translate(-.7 -.9)"><use href="#mc"/></g>`
      + (t.fem ? '' : `<g ${ok} stroke="${S}" stroke-width="1.300" opacity=".55"><path d="M22 50c2.500 1.500 2.500 4 5 5.200M23.500 55.500c2 1 2.800 3 5 4M26 61c1.500 .8 2.300 2 4 2.600M28.500 50c1 2.500 3.500 3 4.200 5.500M30.500 57c.8 2 2.600 2.600 3 4.500M35 47.500c.3 2.500 2 3.200 2 5.200"/></g>`)
      + (t.fem ? `<g ${ok} stroke="${S}" stroke-width="1.300" opacity=".6"><path d="M18.500 57C22 53 29 52.500 33 56M17.500 61.500C22 58 29 58 33 60.500M20.500 65.500C24 63 28 63 31 64"/><path d="M59 26.500C54 27.500 47 33 42 41M56 20.500C48 22 40 29 35.500 40"/></g>` : '')
      + `<g transform="translate(44.500 47.500) scale(${r1(1 + t.orelha * 0.18)}) translate(-44.500 -47.500)"><path d="M43 41.500C47 40.500 49 44 48 48C47.400 51 46 54 43.800 54.300C42 54.300 42.300 51 41.600 48.500C41 45.500 41 42.300 43 41.500Z" fill="${pele}" stroke="${S}" stroke-width=".9" filter="url(#${Rf})"/><path d="M43.500 44C46 43.500 46.600 46 45.400 48.600" ${ok} stroke="${S}" stroke-width="1"/></g>${t.fem ? `<circle cx="44.300" cy="57.500" r="1.900" fill="${H}" stroke="${S}" stroke-width=".8"/>` : ''}`
      // (the laurel is struck of the coin's own metal, only a tone lighter: in the pure light of the edge it stood white upon the gold)
      + (fita ? `<g fill="${tom(c[0], c[1], 0.7)}" stroke="${S}" stroke-width=".6" stroke-opacity=".7" filter="url(#${Rf})">${fita}</g>` : '');
  };

  // the invented signs round the edge: a small alphabet of marks, dealt by the ruler's own number — nobody's letters
  // (each struck to be read by nobody, whichever way it is turned: a hook with its drop, a fork of three on a bar, a half moon with a stroke…)
  const SINAIS = {
    romano: ['M-1.500 2.600V-.6C-1.500 -3.200 1.900 -3.200 1.900 -.8M1.900 2.200V2.300', 'M0 2.700V-.2M-2.300 -2.600V-.2H2.300V-2.600M0 -2.600V-2.500', 'M-2.300 .3C-2.300 -3.200 2.300 -3.200 2.300 .3M0 -.6V2.700M-1.500 2.700H1.500', 'M-2.200 -2.600L2.200 -1.100L-2.200 1L2.200 2.600M-2 -.8V-.7', 'M-2.400 -2.400H.4V0H2.400M-2.400 2.400H.4M2.300 2.400V2.500', 'M0 -2.700L1.900 -.6L0 1.500L-1.900 -.6ZM-2.200 2.700H2.200', 'M-2.400 1.200C-1.200 -2.600 0 2.800 1.200 -.8M2.300 -2.600V2.600'],
    grego: ['M-2.300 -1.900C-2.300 2.900 2.300 2.900 2.300 -1.900M0 -2.500V-2.400M0 2V3', 'M-2.300 2.500V-1.300L0 .6L2.300 -1.300M2.300 2.300V2.400', 'M-2 -2.600C2.600 -2.600 2.600 1 -.6 .6M-.6 -.4V2.700M-2.200 2.700H.8', 'M-2.300 0H2.300M-1.200 -2.600V-1.700M1.200 -2.600V-1.700M0 1.700V2.700', 'M-2.300 -2.500L.4 0L-2.300 2.500M2 -2.500V2.500M.4 0H2', 'M0 -2.700V2.700M-2.200 -1.300C-1.200 .5 1.200 .5 2.200 -1.300M-2.200 1.500V1.600M2.200 1.500V1.600', 'M-2.300 2.600C-2.300 -1 2.300 -1 2.300 2.600M-1.700 -2.600H1.700'],
  }; Cu.SINAIS = SINAIS;
  function sinais(L, id, de, ate, n, R) { let s = ''; for (let i = 0; i < n; i++) { const a = (de + (ate - de) * i / (n - 1)) * Math.PI / 180, k = Math.floor(G.hash(id * 31 + i * 7 + 5) * L.length); s += `<path d="${L[k]}" transform="translate(${r1(50 + Math.cos(a) * R)} ${r1(49.500 + Math.sin(a) * R)}) rotate(${Math.round(a * 180 / Math.PI + 90)})"/>`; } return s; }

  // the coin: the flan, the edge, the head
  Cu.moeda = (t, P, c, id) => Mo.arte.flan(c, P.forma, { h: 1.1, z: 5, luz: 0.5 })
    + `<g fill="${c[1]}" filter="url(#r)">${P.borda ? contas(44, 41.200, 1.150, 50, 49.500) : ''}</g><g fill="none" stroke="${c[1]}" stroke-width="1.700" stroke-linecap="round" stroke-linejoin="round" filter="url(#r)">${sinais(P.sinais, id, P.borda ? 196 : 200, P.borda ? 118 : 128, P.borda ? 5 : 4, P.borda ? 35.500 : 38)}${sinais(P.sinais, id + 7, -38, 42, P.borda ? 7 : 6, P.borda ? 35.500 : 38)}</g>`
    + `<g transform="translate(47.500 51) scale(${P.borda ? 0.84 : 0.9}) translate(-44.500 -53)">${Cu.rosto(t, c, { fita: P.fita })}</g>`;
  // (the flan of the small one: the field darker than the face, the rim a ring)
  Cu.miudo = (t, P, c) => `<path d="${P.forma}" fill="${c[4]}"/><g transform="translate(50 49) scale(.93) translate(-50 -50)"><path d="${P.forma}" fill="${c[1]}"/><g transform="translate(50 50) scale(.87) translate(-50 -50)"><path d="${P.forma}" fill="${c[2]}"/></g></g>`
    + `<g transform="translate(48.500 49.500) scale(.9) translate(-45 -52)">${Cu.rosto(t, c, { fita: P.fita, miudo: 1 })}</g>`;
  for (const k in SINAIS) Cu.COM_ROSTO[k].sinais = SINAIS[k];
  const CORES = { romano: ['#fdfcf8', '#e2dfd5', '#a8a395', '#726c60', '#3f3a31'], grego: ['#ffffff', '#dfe3e6', '#a3abb2', '#6b747d', '#373e47'] };
  Mo.regra(function (f) {
    const P = Cu.COM_ROSTO[f.civ]; const v = P && G.Politics && G.Politics.ruler(f); const t = v && Cu.traco(v); if (!t) return null;
    const c = CORES[f.civ]; return { chave: `${f.civ}:${v.id}:${Cu.chave(t)}`, rei: v.id, cores: c, desenha: () => Cu.moeda(t, P, c, v.id), miudo: () => Cu.miudo(t, P, c) };
  });
})(window.G);
