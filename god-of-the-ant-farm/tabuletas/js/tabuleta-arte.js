'use strict';
// ============================================================
//  tabuleta-arte: de onde vêm as figuras de uma tabuleta (arte/, CONTRATO §5),
//  o que se vê enquanto uma falta (o selo do povo em relevo, a moldura lisa),
//  as letras e a folha escrita (o nome, o poder, as chamas), e a conta de
//  quem usa cada imagem: a placa só guarda as que estão na mesa.
// ============================================================
(function (T) {
  const Tb = T.Tabuleta, Ar = Tb.Arte = {}, raiz = () => T.RAIZ || '';
  const COR = {
    romano: { campo: '#5e1420', claro: '#efe6d6', metal: '#d8b05a', tabua: '#cfc4b2', asp: .46, lado: '#c9bda9' }, grego: { campo: '#1b1310', claro: '#d8743a', metal: '#dcb45c', tabua: '#a9552c', asp: .5,
      lado: '#a45329' },
    egipcio: { campo: '#1a3a78', claro: '#ecd8a2', metal: '#e2b44c', tabua: '#c9a266', asp: .58, lado: '#b98f56' }, nordico: { campo: '#4a1a14', claro: '#d1a56a', metal: '#c8ccd4', tabua: '#6b4526', asp: .66,
      lado: '#5d3b20' },
    asteca: { campo: '#8a2519', claro: '#f0dfba', metal: '#dba943', tabua: '#c8b591', asp: .74, lado: '#b09c7a' }, classico: { campo: '#1b4680', claro: '#f0dcb8', metal: '#dba63e', tabua: '#a8683f', asp: .64,
      lado: '#98593a' },
    formigas: { campo: '#3a2210', claro: '#f0a840', metal: '#e8a13c', tabua: '#5a3b20', asp: .3, lado: '#6e4a28' },
  };
  Ar.COR = COR; Tb.cor = p => COR[p] || COR.romano;
  Tb.RARO = { comum: '#8d7c66', incomum: '#c07a45', rara: '#d5dae2', lendaria: '#f3bd55', unica: '#ffc95e' };

  // ------------------------------ carregar, repartir, devolver ------------------------------
  const guarda = new Map(); let hora = 0;                     // chave → { img: Promise, tex, usos, h }
  const pedeImg = url => T.figura(url).then(src => new Promise((ok, no) => { const i = new Image(); i.decoding = 'async'; i.onload = () => { (i.decode ? i.decode().catch(() => { }) : Promise.resolve()).then(() => ok(i)); };
    i.onerror = () => no(new Error('não veio: ' + url)); i.src = src; }));
  Ar.pedeImg = pedeImg;
  function menor(img, f) { const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(img.width * f)); c.height = Math.max(1, Math.round(img.height * f)); const g = c.getContext('2d');
    g.imageSmoothingQuality = 'high'; g.drawImage(img, 0, 0, c.width, c.height); return c; }
  // a altura e as máscaras são lisas: metade do tamanho não se nota e poupa a placa; no aparelho fraco, tudo pela metade
  Ar.textura = function (img, srgb, o, k) {
    const q = T.Cena && T.Cena.renderer ? T.Cena.qualidade : 2, lisa = /-z\.jpg|-m\.png/.test(k || '') || (q < 2 && /^versos.*-r/.test(k || '')), f = img.width < 500 ? 1 : q === 0 ? .5 : lisa ? .5 : 1;
      const t = new THREE.Texture(f < 1 ? menor(img, f) : img); if (/-z\.jpg/.test(k || '')) t.format = THREE.RedFormat; if (srgb) t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 4; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; Object.assign(t, o || {}); t.needsUpdate = true; return t;
  };
  // pega(chave, faz, srgb): faz() → Promise da figura. A mesma figura é uma textura só, contada; devolvida por todos, sai da placa (com um pouco de paciência)
  Ar.pega = async function (k, faz, srgb, o) {
    let g = guarda.get(k); if (!g) { g = { usos: 0, tex: null, img: null }; g.img = Promise.resolve().then(faz); guarda.set(k, g); g.img.catch(() => guarda.delete(k)); }
    g.usos++; g.h = ++hora; const img = await g.img; if (!g.tex) { g.tex = Ar.textura(img, srgb, o, k); g.tex.name = k; } return g.tex;
  };
  Ar.larga = function (k) { const g = guarda.get(k); if (!g || g.usos <= 0) return; g.usos--; g.h = ++hora; varre(); };
  function varre(tudo) { const l = [...guarda.values()].filter(g => g.usos <= 0 && g.tex); l.sort((a, b) => a.h - b.h);
    const cheio = () => Ar.peso() + (T.Cena && T.Cena.Lugar && T.Cena.Lugar.peso ? T.Cena.Lugar.peso() : 0) > 112; while (l.length && (tudo || l.length > 12 || cheio())) { const g = l.shift(); g.tex.dispose();
      g.tex = null; } const s = [...guarda.entries()].filter(e => e[1].usos <= 0 && !e[1].tex); s.sort((a, b) => a[1].h - b[1].h); while (s.length > 90) guarda.delete(s.shift()[0]); }
  Ar.varre = varre; Ar.conta = () => [...guarda.values()].filter(g => g.tex).length;
  const pesa = t => t && t.image ? t.image.width * t.image.height * (t.format === THREE.RedFormat ? 1 : 4) * 1.33 / 1048576 : 0; Ar.pesa = pesa;
    Ar.peso = () => [...guarda.values()].reduce((a, g) => a + pesa(g.tex), 0) + [...(Tb.vivas || [])].reduce((a, t) => a + (t.u.uTemTex.value ? pesa(t.u.uTex.value) : 0), 0);

  // ------------------------------ uma figura talhada aqui mesmo ------------------------------
  // a altura (cinza) vira declive; o ouro, onde a terceira folha é branca
  function talha(w, h, cor, alt, ouro, forca) {
    const c = document.createElement('canvas'), r = document.createElement('canvas'), a = document.createElement('canvas'), m = document.createElement('canvas');
      for (const q of [c, r, a, m]) { q.width = w; q.height = h; }
    const gc = c.getContext('2d'), ga = a.getContext('2d', { willReadFrequently: true }), gm = m.getContext('2d', { willReadFrequently: true }), gr = r.getContext('2d'); ga.fillStyle = gm.fillStyle = '#000';
      ga.fillRect(0, 0, w, h); gm.fillRect(0, 0, w, h); alt(ga); if (ouro) ouro(gm); cor(gc);
    const A = ga.getImageData(0, 0, w, h).data, M = gm.getImageData(0, 0, w, h).data, D = gr.createImageData(w, h), d = D.data,
      H = (x, y) => A[((y < 0 ? 0 : y >= h ? h - 1 : y) * w + (x < 0 ? 0 : x >= w ? w - 1 : x)) * 4], f = forca || .012;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const nx = (H(x - 1, y) - H(x + 1, y)) * f, ny = (H(x, y + 1) - H(x, y - 1)) * f, l = 1 / Math.hypot(nx, ny, 1), i = (y * w + x) * 4;
      d[i] = 128 + nx * l * 127; d[i + 1] = 128 + ny * l * 127; d[i + 2] = M[i]; d[i + 3] = 255; } gr.putImageData(D, 0, 0); return { c, r, a };
  }
  function grao(g, w, h, cor, n, k) { const A = new T.Acaso(w * 7 + n); g.fillStyle = cor; for (let i = 0; i < n; i++) { g.globalAlpha = k * A.um(); const s = 1 + A.um() * A.um() * 26; g.beginPath();
    g.ellipse(A.um() * w, A.um() * h, s * 1.7, s * .6, A.um() * 3, 0, 7); g.fill(); } g.globalAlpha = 1; }
  const caixa = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
  const feitas = {}; const uma = (k, f) => feitas[k] || (feitas[k] = f());
  // o selo do povo sobre o campo dele: o que se vê enquanto a pintura não está pronta
  const pintura = (povo, tipo) => uma('p' + povo + tipo, () => {
    const q = Tb.cor(povo), w = 480, h = 540, s = 330, x = (w - s) / 2, y = 116, anel = (g, l, e) => { for (const [r, k] of [[212, 5], [196, 2]]) { g.lineWidth = k * l; g.beginPath();
      g.arc(w / 2, y + s / 2, r, 0, 7); g.stroke(); } if (e) for (let i = 0; i < 24; i++) { const a = i / 24 * 6.2832; g.beginPath(); g.arc(w / 2 + Math.cos(a) * 224, y + s / 2 + Math.sin(a) * 224, 3.4, 0, 7);
        g.fill(); } };
    return talha(w, h, g => { const d = g.createRadialGradient(w / 2, h * .42, 20, w / 2, h * .5, h * .72); d.addColorStop(0, T.Tabuleta.mistura(q.campo, '#ffffff', .16)); d.addColorStop(.55, q.campo);
      d.addColorStop(1, Tb.mistura(q.campo, '#000000', .55)); g.fillStyle = d; g.fillRect(0, 0, w, h); grao(g, w, h, '#000', 160, .10); grao(g, w, h, q.claro, 60, .05); g.strokeStyle = g.fillStyle = q.metal;
        anel(g, 1, 1); Tb.risca(g, 'selo-' + povo, x, y, s, q.claro); if (tipo) { g.globalAlpha = .8; Tb.risca(g, tipo, w / 2 - 22, h - 62, 44, q.metal); g.globalAlpha = 1; } },
      g => { g.fillStyle = '#3a3a3a'; g.fillRect(0, 0, w, h); g.filter = 'blur(5px)'; Tb.risca(g, 'selo-' + povo, x, y, s, '#8a8a8a'); g.filter = 'blur(1.6px)'; g.strokeStyle = g.fillStyle = '#9a9a9a';
        anel(g, 1.2, 1); g.globalAlpha = .7; Tb.risca(g, 'selo-' + povo, x, y, s, '#e8e8e8'); g.globalAlpha = 1; g.filter = 'none'; }, g => { g.strokeStyle = g.fillStyle = '#fff'; anel(g, 1, 1);
          if (tipo) Tb.risca(g, tipo, w / 2 - 22, h - 62, 44, '#fff'); }, .016);
  });
  const JX = 60, JY = 60, JW = 880, JH = 990;
  const moldura = povo => uma('m' + povo, () => {
    const q = Tb.cor(povo), k = .5, w = 500, h = 700, E = (g, f) => { g.save(); g.scale(k, k); f(g); g.restore(); };
    const trilho = g => { for (const [d, l] of [[12, 5], [44, 6]]) { g.lineWidth = l; caixa(g, d, d, 1000 - 2 * d, 1400 - 2 * d, 60 - d * .8); g.stroke(); } };
    const contas = g => { for (let i = 0; i < 30; i++) for (const x of [28, 972]) { g.beginPath(); g.ellipse(x, 250 + i * 27.4, 5, 9, 0, 0, 7); g.fill(); } for (let i = 0; i < 21;
      i++) { for (const y of [28]) { g.beginPath(); g.ellipse(262 + i * 27.4, y, 9, 5, 0, 0, 7); g.fill(); } } };
    const placas = g => { caixa(g, 62, 1062, 876, 116, 16); g.fill(); caixa(g, 62, 1194, 876, 138, 16); g.fill(); };
    const t = talha(w, h, g => E(g, () => { g.fillStyle = q.tabua; g.fillRect(0, 0, 1000, 1400); grao(g, 1000, 1400, '#000', 380, .10); grao(g, 1000, 1400, '#fff', 200, .08);
      g.fillStyle = Tb.mistura(q.claro, '#ffffff', .1); placas(g); g.fillStyle = 'rgba(30,16,8,.72)'; caixa(g, 62, 1194, 876, 138, 16); g.fill(); g.strokeStyle = g.fillStyle = q.metal; trilho(g); contas(g);
        g.lineWidth = 7; caixa(g, 62, 1062, 876, 116, 16); g.stroke(); caixa(g, 62, 1194, 876, 138, 16); g.stroke(); g.lineWidth = 9; caixa(g, JX - 6, JY - 6, JW + 12, JH + 12, 14); g.stroke(); }),
      g => E(g, () => { g.fillStyle = '#707070'; g.fillRect(0, 0, 1000, 1400); g.filter = 'blur(2px)'; g.fillStyle = '#5a5a5a'; placas(g); g.strokeStyle = g.fillStyle = '#c8c8c8'; trilho(g); contas(g);
        g.lineWidth = 12; g.strokeStyle = '#e0e0e0'; caixa(g, JX - 6, JY - 6, JW + 12, JH + 12, 14); g.stroke(); g.filter = 'none'; }), g => E(g, () => { g.strokeStyle = g.fillStyle = '#fff'; trilho(g); contas(g);
          g.lineWidth = 7; caixa(g, 62, 1062, 876, 116, 16); g.stroke(); caixa(g, 62, 1194, 876, 138, 16); g.stroke(); g.lineWidth = 9; caixa(g, JX - 6, JY - 6, JW + 12, JH + 12, 14); g.stroke(); }), .014);
    const m = document.createElement('canvas'); m.width = w; m.height = h; const g = m.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, w, h); g.globalCompositeOperation = 'lighter';
      E(g, () => { g.fillStyle = '#f00'; caixa(g, JX, JY, JW, JH, 10); g.fill(); g.fillStyle = '#0f0'; contas(g); g.strokeStyle = '#0c0'; g.lineWidth = 7; caixa(g, 34, 34, 932, 1332, 34); g.stroke(); g.save();
        caixa(g, JX, JY, JW, JH, 10); g.clip(); g.filter = 'blur(10px)'; g.strokeStyle = '#00c'; g.lineWidth = 34; g.strokeRect(JX - 4, JY - 2, JW + 14, JH + 16); g.restore(); }); t.m = m; return t;
  });
  const verso = povo => uma('v' + povo, () => {
    const q = Tb.cor(povo), k = .5, w = 500, h = 700, E = (g, f) => { g.save(); g.scale(k, k); f(g); g.restore(); };
    const quadro = (g, e) => { for (const [d, l] of [[34, 12], [66, 5], [92, 5]]) { g.lineWidth = l * e; caixa(g, d, d, 1000 - 2 * d, 1400 - 2 * d, 50 - d * .3); g.stroke();
      } for (const r of [360, 330]) { g.lineWidth = 6 * e; g.beginPath(); g.arc(500, 700, r, 0, 7); g.stroke(); } for (const [x, y] of [[178, 178], [822, 178], [178, 1222], [822, 1222]]) { g.beginPath();
        g.arc(x, y, 34, 0, 7); g.lineWidth = 6 * e; g.stroke(); g.beginPath(); g.arc(x, y, 13, 0, 7); g.fill(); } };
    return talha(w, h, g => E(g, () => { g.fillStyle = q.campo; g.fillRect(0, 0, 1000, 1400); grao(g, 1000, 1400, '#000', 420, .14); grao(g, 1000, 1400, q.claro, 120, .05); g.fillStyle = g.strokeStyle = q.metal;
      quadro(g, 1); Tb.risca(g, 'selo-' + povo, 230, 430, 540, q.metal); }), g => E(g, () => { g.fillStyle = '#404040'; g.fillRect(0, 0, 1000, 1400); g.filter = 'blur(2px)'; g.fillStyle = g.strokeStyle = '#b0b0b0';
        quadro(g, 1.1); Tb.risca(g, 'selo-' + povo, 230, 430, 540, '#d0d0d0'); g.filter = 'none'; }), g => E(g, () => { g.fillStyle = g.strokeStyle = '#fff'; quadro(g, 1);
          Tb.risca(g, 'selo-' + povo, 230, 430, 540, '#fff'); }), .014);
  });
  const medalha = povo => uma('d' + povo, () => {
    const q = Tb.cor(povo), n = 192, c = n / 2, disco = (g, r) => { g.beginPath(); g.arc(c, c, r, 0, 7); g.fill(); }, dentes = g => { for (let i = 0; i < 32; i++) { const a = i / 32 * 6.2832; g.beginPath();
      g.arc(c + Math.cos(a) * 78, c + Math.sin(a) * 78, 3.6, 0, 7); g.fill(); } };
    const t = talha(n, n, g => { g.clearRect(0, 0, n, n); g.fillStyle = q.metal; disco(g, 89); g.fillStyle = Tb.mistura(q.metal, '#000000', .35); disco(g, 71); g.fillStyle = Tb.mistura(q.campo, '#000000', .35);
      disco(g, 66); g.fillStyle = Tb.mistura(q.metal, '#ffffff', .2); dentes(g); }, g => { g.filter = 'blur(1.4px)'; g.fillStyle = '#808080'; disco(g, 88); g.fillStyle = '#e0e0e0'; disco(g, 84);
        g.fillStyle = '#909090'; disco(g, 71); g.fillStyle = '#606060'; disco(g, 66); g.fillStyle = '#fff'; dentes(g); g.filter = 'none'; }, g => { g.fillStyle = '#fff'; disco(g, 90); g.fillStyle = '#000';
          disco(g, 66); }, .02); return t;
  });
  Tb.mistura = (a, b, k) => '#' + new THREE.Color(a).convertLinearToSRGB().lerp(new THREE.Color(b).convertLinearToSRGB(), k).convertSRGBToLinear().getHexString();

  // ------------------------------ o que cada tabuleta pede ------------------------------
  const tem = (o, k) => T.ARTE && T.ARTE[o] && T.ARTE[o][k];
  Ar.temPintura = id => !!tem('cartas', id);
  Ar.exemplo = null;                                          // (a bancada pode dizer: { 'asteca.quetzalcoatl': 'cartas/exemplo/quetzalcoatl' })
  function deArte(o, k, base, partes, reserva) {              // → [[chave, faz, srgb], …]
    const v = tem(o, k); return partes.map(([suf, srgb, r]) => { const f = base + suf; return v && !(suf === '-z.jpg' && v < 2) ? [f, () => pedeImg('arte/' + f), srgb] : [f + '~', () => reserva()[r], srgb]; });
  }
  Ar.daCarta = id => { const C = T.carta(id), b = 'cartas/' + id.replace('.', '/'), e = Ar.exemplo && Ar.exemplo[id];
    if (e) return [['.webp', true], ['-r.jpg', false], ['-z.jpg', false]].map(([s, g]) => [e + s, () => pedeImg('arte/' + e + s), g]);
      return deArte('cartas', id, b, [['.webp', true, 'c'], ['-r.jpg', false, 'r'], ['-z.jpg', false, 'a']], () => pintura(C.povo, C.tipo)); };
  Ar.daMoldura = p => deArte('molduras', p, 'molduras/' + p, [['.webp', true, 'c'], ['-r.jpg', false, 'r'], ['-m.png', false, 'm']], () => moldura(p));
  Ar.doVerso = p => deArte('versos', p, 'versos/' + p, [['.webp', true, 'c'], ['-r.jpg', false, 'r']], () => verso(p));
  Ar.daMedalha = p => deArte('medalhas', p, 'medalhas/' + p, [['.webp', true, 'c'], ['-r.jpg', false, 'r']], () => medalha(p));
  // só traz as figuras para a memória do aparelho (a placa recebe quando a tabuleta nasce)
  Ar.adianta = l => Promise.all(l.map(([k, faz]) => { let g = guarda.get(k); if (!g) { g = { usos: 0, tex: null, h: ++hora }; g.img = Promise.resolve().then(faz); guarda.set(k, g);
    g.img.catch(() => guarda.delete(k)); } return g.img.catch(e => { T.erro('arte', e); }); }));

  // ------------------------------ as letras ------------------------------
  const LETRA = Ar.LETRA = {
    romano: { f: 'TabRomano', u: ['fontes/cinzel.woff2'], p: '800', caps: 1, k: .86, risco: 0 }, grego: { f: 'TabGrego', u: ['arte/mesa/letras/caesar-dressing.woff2'], p: '400', caps: 1, k: 1.02, risco: .006 },
      egipcio: { f: 'TabEgipcio', u: ['arte/mesa/letras/marcellus-sc.woff2'], p: '400', k: .98, risco: .030 },
    nordico: { f: 'TabNordico', u: ['arte/mesa/letras/metamorphous.woff2'], p: '400', k: .86, risco: .030 }, asteca: { f: 'TabNumeros', u: ['arte/mesa/letras/numeros.woff2'], p: '700', k: .96, risco: 0 },
      classico: { f: 'TabClassico', u: ['arte/mesa/letras/amarante.woff2'], p: '400', k: 1.0, risco: .014 },
    formigas: { f: 'TabFormigas', u: ['arte/mesa/letras/akaya-kanadaka.woff2'], p: '400', k: 1.02, risco: .02 }, numeros: { f: 'TabNumeros', u: ['arte/mesa/letras/numeros.woff2'], p: '700', k: 1, risco: 0 },
  };
  const RESTO = ", 'Cinzel', Georgia, 'Times New Roman', serif", vindas = {};
  Ar.letras = function (povo) {
    const l = LETRA[povo] || LETRA.romano; if (vindas[l.f]) return vindas[l.f]; if (typeof FontFace === 'undefined') return Promise.resolve();
    const url = raiz() + l.u[0], veste = b => new FontFace(l.f, b, { weight: l.f === 'TabRomano' ? '400 900' : l.p }).load().then(f => { document.fonts.add(f); });
    return (vindas[l.f] = fetch(url).then(r => { if (!r.ok) throw 0; return r.arrayBuffer(); }).then(veste).then(() => { Ar.prontas.add(l.f); }).catch(() => { }));
  };
  Ar.prontas = new Set();
  const letra = (povo, px) => { const l = LETRA[povo] || LETRA.romano; return `${l.p} ${(px * l.k).toFixed(1)}px ${l.f}${RESTO}`; };
  Ar.letra = letra;
  // quantos pontos de claro tem um pedaço de figura (para a tinta da letra contrastar com a placa que o povo pintou)
  function claro(img, x, y, w, h) { try { const c = document.createElement('canvas'); c.width = 24; c.height = 8; const g = c.getContext('2d', { willReadFrequently: true });
    g.drawImage(img, x * img.width, y * img.height, w * img.width, h * img.height, 0, 0, 24, 8); const d = g.getImageData(0, 0, 24, 8).data; let s = 0;
      for (let i = 0; i < d.length; i += 4) s += d[i] * .3 + d[i + 1] * .59 + d[i + 2] * .11; return s / (d.length / 4) / 255; } catch (e) { return .7; } }
  Ar.claro = claro;
  Ar.palavra = C => { const P = T.Regra && T.Regra.PODERES && T.Regra.PODERES[C.p];
    if (!C.p) return { s: C.tipo, t: { deus: 'Deus', criatura: 'Criatura', heroi: 'Herói', pressagio: 'Presságio', reliquia: 'Relíquia' }[C.tipo] || '' };
      const nome = P ? P.palavra : C.p[0].toUpperCase() + C.p.slice(1); return { s: C.p, t: nome, n: (P ? P.num : 1) && C.n ? C.n : 0 }; };

  // a folha: 1024 × 512. Em cima (0 a 340) a faixa de baixo da tabuleta, x 60…940 e y 1048…1340; embaixo, à esquerda, o sinal do tipo.
  Ar.FOLHA = { x: 60, y: 1048, w: 880, h: 292, px: 1024, py: 340 };
  const PLACA = { nome: { x: .5, y: 1118, w: 800, h: 92 }, poder: { y: 1263, h: 96 } };
  Ar.folha = async function (id, povo) {
    const C = T.carta(id); await Promise.all([Ar.letras(povo), Ar.letras('numeros')]); const mol = await guardaImg(Ar.daMoldura(povo)[0]);
    const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d'), K = 1024 / 880, X = x => (x - 60) * K, Y = y => (y - 1048) * K, l = LETRA[povo] || LETRA.romano,
      q = Tb.cor(povo);
    const tinta = (x, y, w, h) => claro(mol, x / 1000, y / 1400, w / 1000, h / 1400) > .42 ? { a: '#24130a', b: 'rgba(255,240,210,.55)' } : { a: '#ffe9bd', b: 'rgba(12,5,2,.85)' };
    const escreve = (s, x, y, px, max, al, t, pov) => { g.textAlign = al; g.textBaseline = 'alphabetic'; let p = px; g.font = letra(pov || povo, p); const w = g.measureText(s).width;
      if (w > max) { p *= Math.max(.80, max / w); g.font = letra(pov || povo, p); } g.lineJoin = 'round'; const r = (LETRA[pov || povo] || l).risco; g.strokeStyle = t.b; g.lineWidth = p * (.07 + r * 2);
        g.strokeText(s, x, y + p * .02, max); g.fillStyle = g.strokeStyle = t.a; if (r) { g.lineWidth = p * r * 2; g.strokeText(s, x, y, max); } g.fillText(s, x, y, max); return Math.min(max, g.measureText(s).width); };
    const t1 = tinta(120, 1080, 760, 74), nome = l.caps ? C.nome.toUpperCase() : C.nome; escreve(nome, X(500), Y(1118) + 38, 118, 850 * K, 'center', t1);
    const t2 = tinta(150, 1220, 600, 80), P = Ar.palavra(C), ch = C.ac ? C.ac.c : 0, lado = 104, base = Y(1263), fim = ch ? 940 - 24 - ch * 58 : 916, L = (fim - 78) * K; g.font = letra(povo, 100);
      let wt = g.measureText(P.t).width, wn = 0; const nn = P.n ? String(P.n) : ''; if (nn) { g.font = letra('numeros', 112); wn = g.measureText(nn).width + 22; }
    const cabe = Math.min(1, (L - lado - 22 - wn) / wt), tot = lado + 22 + wt * cabe + wn; let x = ch ? X(84) : X(500) - tot / 2;
    Tb.risca(g, P.s, x + 2, base - lado / 2 + 3, lado, t2.b); Tb.risca(g, P.s, x, base - lado / 2, lado, C.p ? (t2.a === '#24130a' ? '#7a2410' : '#ffc860') : t2.a); x += lado + 22;
      x += escreve(P.t, x, base + 33, 100, wt * cabe + 1, 'left', t2); if (nn) escreve(nn, x + 20, base + 39, 112, 200, 'left', { a: t2.a === '#24130a' ? '#7a2410' : '#ffc860', b: t2.b }, 'numeros');
    for (let i = 0; i < ch; i++) { const s = 82, xx = X(928 - (ch - i) * 58) - 8; Tb.risca(g, 'chama', xx + 2, base - s / 2 + 3, s, 'rgba(20,6,0,.8)'); Tb.risca(g, 'chama', xx, base - s / 2, s, '#ff8a24'); }
    Tb.risca(g, C.tipo, 14, 352, 132, '#fff2d0');
    // o molde da mão: o sinal com o número [160..], a palavra [400..] e uma chama [900..], grandes e claros sobre a placa escura
    const m = c.mao = { w1: 136, w2: 0, ch }, mt = { a: '#ffe9bd', b: 'rgba(12,5,2,.9)' }; Tb.risca(g, P.s, 162, 360, 132, C.p ? '#ffc860' : mt.a); if (nn) m.w1 = 142 + escreve(nn, 300, 476, 138, 92, 'left', mt, 'numeros');
    g.font = letra(povo, 112); m.w2 = Math.min(480, g.measureText(P.t).width + 8); escreve(P.t, 404, 462, 112, 476, 'left', mt); Tb.risca(g, 'chama', 896, 364, 124, '#ff8a24'); return c;
  };
  const guardaImg = async ([k, faz]) => { const g = guarda.get(k); if (g) return g.img; await Ar.adianta([[k, faz]]); return guarda.get(k).img; };
  Ar.guardaImg = guardaImg;
  // o número da força: vermelho, o traço; verde, a beira escura em volta
  const nums = {};
  Ar.numero = function (n) {
    const k = String(n); if (nums[k]) return nums[k]; const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, 128, 128);
      g.textAlign = 'center'; g.lineJoin = 'round'; g.globalCompositeOperation = 'lighter';
    const px = k.length > 1 ? 82 : 104; g.font = `700 ${px}px TabNumeros${RESTO}`; const m = g.measureText(k), y = 64 + (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2; g.strokeStyle = '#0f0';
      g.lineWidth = 13; g.strokeText(k, 64, y, 112); g.fillStyle = '#f00'; g.fillText(k, 64, y, 112); const t = new THREE.CanvasTexture(c); t.anisotropy = 4; return (nums[k] = t);
  };
  T.ouve('letras', () => { for (const k in nums) { nums[k].dispose(); delete nums[k]; } });
})(window.T = window.T || {});
