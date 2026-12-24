'use strict';
// ============================================================
//  T.Oferendas: as dezoito coisas que descem no altar, feitas por código (sem arquivo de ninguém).
//   nova(chave) → THREE.Group (a origem no pé, até .55 de alto e .6 de largo; projeta sombra; a chama arde sozinha)
//   icone(chave, lado) → canvas (pintado uma vez do próprio modelo) · CHAVES · prepara() (faz a folha e as malhas antes)
//  Uma matéria só para todas: a cor, a aspereza e o metal vêm de cada ponto, e o que é lavrado ou pintado, de uma folha
//  de 1024 desenhada aqui (a cor e o relevo pelas mesmas linhas). Os modelos: js/oferendas-coisas.js.
// ============================================================
(function (T) {
  const O = T.Oferendas = {}, TAU = Math.PI * 2, V3 = THREE.Vector3;
  O.CHAVES = ['anfora', 'pao', 'lamparina', 'flauta', 'cesta', 'espelho', 'touro', 'elmo', 'mascara', 'lira', 'colar', 'taca', 'manto', 'barco', 'arca', 'coroa', 'fogo', 'trono'];
  O.MODELOS = {};
  const N = 1024;

  // ------------------------------ a folha: a cor e o relevo ------------------------------
  // cada pedaço é desenhado duas vezes pela mesma função: t(cor, altura) dá a tinta da vez (altura de 0 a 1, .5 a face)
  const FOLHA = {
    anfora: [0, 0, 1000, 230], manto: [0, 240, 512, 200], arca: [520, 240, 490, 200], espelho: [0, 450, 256, 256], madeira: [264, 450, 240, 256],
    pao: [512, 450, 256, 256], junco: [776, 450, 240, 256], trono: [0, 714, 300, 300], palha: [308, 714, 240, 300], lavra: [556, 714, 460, 140], pano: [556, 862, 210, 150], contas: [774, 862, 242, 150],
  };
  O.pedaco = (k, corte) => { const [x, y, w, h] = FOLHA[k], c = corte || [0, 0, 1, 1];
    return [(x + 2 + (w - 4) * c[0]) / N, 1 - (y + h - 2 - (h - 4) * c[1]) / N, (x + 2 + (w - 4) * c[2]) / N, 1 - (y + h - 2 - (h - 4) * c[3]) / N]; };
  const pintores = {
    // a festa da colheita em volta da ânfora: figuras escuras no barro, entre um meandro e um cordão de folhas
    anfora(x, t, w, h) {
      x.fillStyle = t('#c2622e', .5); x.fillRect(0, 0, w, h); const E = t('#1c120e', .56); x.strokeStyle = x.fillStyle = E;
      x.lineWidth = 5; for (const y of [5, 47, h - 47, h - 5]) { x.beginPath(); x.moveTo(0, y); x.lineTo(w, y); x.stroke(); }
      const n = 25, p = w / n; x.lineWidth = 5; x.lineJoin = 'miter'; x.beginPath(); for (let i = 0; i < n; i++) { const a = i * p; x.moveTo(a, 39); x.lineTo(a, 14); x.lineTo(a + p * .74, 14);
        x.lineTo(a + p * .74, 31); x.lineTo(a + p * .36, 31); x.lineTo(a + p * .36, 23); x.moveTo(a, 39); x.lineTo(a + p, 39); } x.stroke();
      x.lineWidth = 3; x.beginPath(); x.moveTo(0, h - 26); x.lineTo(w, h - 26); x.stroke();
        for (let i = 0; i < 50; i++) { const a = i * 20 + 8; for (const s of [-1, 1]) { x.beginPath(); x.ellipse(a, h - 26 + s * 9, 9, 4, s * .55, 0, TAU); x.fill(); } }
      const gente = (cx, i) => { x.save(); x.translate(cx, h - 52); const m = i % 2 ? -1 : 1; x.scale(m * .92, .92); x.lineCap = 'round'; x.lineJoin = 'round'; x.fillStyle = x.strokeStyle = E;
        x.beginPath(); x.arc(2, -112, 11, 0, TAU); x.fill(); x.beginPath(); x.moveTo(9, -116); x.lineTo(17, -110); x.lineTo(9, -106); x.fill();
        x.beginPath(); x.moveTo(-9, -98); x.quadraticCurveTo(-19, -60, -31, -12); x.quadraticCurveTo(-6, -4, 19, -14); x.quadraticCurveTo(14, -60, 11, -98); x.closePath(); x.fill();
          x.lineWidth = 7; x.beginPath(); x.moveTo(-14, -12); x.lineTo(-22, -2); x.lineTo(-12, -2); x.moveTo(8, -14); x.lineTo(14, -2); x.lineTo(24, -2); x.stroke();
        x.lineWidth = 7; x.beginPath(); if (i % 3 === 0) { x.moveTo(8, -92); x.lineTo(28, -80); x.lineTo(38, -104); x.moveTo(-6, -92); x.lineTo(-24, -84); x.lineTo(-30, -66);
          } else if (i % 3 === 1) { x.moveTo(8, -92); x.lineTo(24, -98); x.lineTo(40, -100); x.moveTo(-4, -92); x.lineTo(16, -90); x.lineTo(36, -92); } else { x.moveTo(8, -92); x.lineTo(24, -108);
          x.lineTo(22, -128); x.moveTo(-6, -92); x.lineTo(-20, -110); x.lineTo(-16, -130); } x.stroke();
        if (i % 3 === 0) { x.beginPath(); x.moveTo(30, -118); x.quadraticCurveTo(38, -98, 46, -118); x.fill(); } if (i % 3 === 1) { x.lineWidth = 4; x.beginPath(); x.moveTo(14, -108);
          x.lineTo(56, -92); x.stroke(); } if (i % 3 === 2) { x.beginPath(); x.ellipse(3, -134, 24, 8, 0, 0, TAU); x.fill();
          for (const q of [-12, 2, 15]) { x.beginPath(); x.arc(q, -142, 7, 0, TAU); x.fill(); } }
        x.strokeStyle = t('#c2622e', .48); x.lineWidth = 2; x.beginPath(); for (let k = -2; k < 3; k++) { x.moveTo(k * 3, -88); x.quadraticCurveTo(k * 6 - 4, -50, k * 10 - 5, -16);
          } x.moveTo(-12, -62); x.lineTo(12, -62); x.stroke(); x.restore(); };
      for (let i = 0; i < 8; i++) { gente(62 + i * 125, i); x.fillStyle = E; x.strokeStyle = E; const a = 124 + i * 125; x.lineWidth = 3; x.beginPath(); x.moveTo(a, h - 52);
        x.quadraticCurveTo(a + 9, h - 90, a - 3, h - 150); x.stroke();
        for (let k = 0; k < 7; k++) { x.beginPath(); x.ellipse(a + (k % 2 ? 9 : -5) + 2, h - 66 - k * 13, 8, 3.6, k % 2 ? -.6 : .6, 0, TAU); x.fill(); } }
    },
    // a púrpura bordada: a barra de ouro nas duas beiras, os sóis e os ramos no campo
    manto(x, t, w, h) {
      x.fillStyle = t('#5a0f3a', .45); x.fillRect(0, 0, w, h); for (let i = 0; i < 900; i++) { x.fillStyle = t(i % 2 ? 'rgba(255,120,190,.05)' : 'rgba(20,0,20,.1)', i % 2 ? .47 : .43);
        x.fillRect((i * 97) % w, (i * 53) % h, 1.5, 9); }
      const G = t('#e6b04a', .75), G2 = t('#fbe09a', .85); for (const y of [0, h - 46]) { x.fillStyle = t('#3b0826', .42); x.fillRect(0, y, w, 46); x.fillStyle = G; x.fillRect(0, y + 3, w, 4);
        x.fillRect(0, y + 39, w, 4); for (let i = 0; i < 16; i++) { const a = i * 32 + 16; x.strokeStyle = G; x.lineWidth = 3.5; x.beginPath(); x.arc(a, y + 23, 11, 0, TAU); x.stroke();
        x.fillStyle = G2; x.beginPath(); x.arc(a, y + 23, 4.5, 0, TAU); x.fill(); x.fillStyle = G; x.beginPath(); x.arc(a + 16, y + 23, 3, 0, TAU); x.fill(); } }
      for (let j = 0; j < 2; j++) for (let i = 0; i < 9; i++) { const a = i * 57 + (j ? 28 : 0) + 14, b = 74 + j * 50; x.save(); x.translate(a, b); x.fillStyle = G;
        for (let k = 0; k < 8; k++) { x.rotate(TAU / 8); x.beginPath(); x.ellipse(0, -10, 2.6, 6.5, 0, 0, TAU); x.fill(); } x.fillStyle = G2; x.beginPath(); x.arc(0, 0, 4, 0, TAU); x.fill();
        x.restore(); }
    },
    // a frente da arca: a árvore da vida entre dois cervos, entalhada no cedro
    arca(x, t, w, h) {
      veio(x, t, w, h, '#8a4a22', '#5e2c12'); const B = (a, b, c, d, cor, al) => { x.fillStyle = t(cor, al); x.fillRect(a, b, c, d); }; B(0, 0, w, 12, '#a8622e', .7);
        B(0, h - 12, w, 12, '#6e3a1a', .7); B(0, 0, 12, h, '#9a5628', .7); B(w - 12, 0, 12, h, '#6e3a1a', .7); x.fillStyle = t('#6a3417', .28); x.fillRect(20, 20, w - 40, h - 40);
      const C = t('#c98a4c', .82), S = t('#a5642f', .74); x.strokeStyle = C; x.lineCap = 'round'; x.lineWidth = 9; x.beginPath(); x.moveTo(w / 2, h - 24); x.lineTo(w / 2, 60); x.stroke();
        x.lineWidth = 5; for (let i = 0; i < 4; i++) for (const s of [-1, 1]) { const y = h - 60 - i * 26; x.beginPath(); x.moveTo(w / 2, y);
        x.quadraticCurveTo(w / 2 + s * 36, y - 4, w / 2 + s * (54 - i * 7), y - 24); x.stroke(); x.fillStyle = C;
        for (let k = 0; k < 3; k++) { x.beginPath(); x.ellipse(w / 2 + s * (28 + k * 12 - i * 3), y - 12 - k * 5, 9, 4.5, s * (-.9 + k * .3), 0, TAU); x.fill(); } } x.beginPath();
        x.arc(w / 2, 48, 12, 0, TAU); x.fill();
      for (const s of [-1, 1]) { x.save(); x.translate(w / 2 + s * 118, h - 26); x.scale(-s, 1); x.fillStyle = C; x.strokeStyle = C; x.beginPath(); x.moveTo(-54, -62);
        x.quadraticCurveTo(-50, -84, -20, -80); x.quadraticCurveTo(14, -78, 30, -84); x.quadraticCurveTo(46, -100, 50, -118); x.lineTo(74, -110); x.lineTo(70, -102); x.lineTo(58, -100);
        x.quadraticCurveTo(54, -70, 38, -56); x.quadraticCurveTo(0, -46, -36, -52); x.closePath(); x.fill(); x.lineWidth = 6; x.beginPath();
        for (const [a, b] of [[-46, -54], [-34, -40], [26, 20], [36, 44]]) { x.moveTo(a, -58); x.lineTo(b - 2, -28); x.lineTo(b, -2); } x.stroke(); x.lineWidth = 3.5; x.beginPath();
        x.moveTo(54, -117); x.quadraticCurveTo(42, -140, 58, -152); x.moveTo(47, -134); x.lineTo(34, -146); x.moveTo(58, -117); x.quadraticCurveTo(64, -138, 80, -146); x.stroke(); x.fillStyle = S;
        for (let k = 0; k < 5; k++) { x.beginPath(); x.arc(-36 + k * 13, -68 + (k % 2) * 6, 2.6, 0, TAU); x.fill(); } x.restore(); }
      for (let i = 0; i < 2; i++) { x.save(); x.translate(i ? w - 44 : 44, h / 2); x.fillStyle = C;
        for (let k = 0; k < 10; k++) { x.rotate(TAU / 10); x.beginPath(); x.ellipse(0, -11, 3.4, 8, 0, 0, TAU); x.fill(); } x.restore(); }
    },
    // as costas do espelho: a roseta gravada a buril
    espelho(x, t, w) { x.fillStyle = t('#d6a257', .5); x.fillRect(0, 0, w, w); x.translate(w / 2, w / 2); x.strokeStyle = t('#6e4316', .25); x.lineWidth = 2.4;
      for (const r of [122, 114, 78, 72, 22]) { x.beginPath(); x.arc(0, 0, r, 0, TAU); x.stroke(); } for (let i = 0; i < 24; i++) { x.save(); x.rotate(i * TAU / 24); x.beginPath();
      x.arc(0, 96, 9, 0, TAU); x.stroke(); x.beginPath(); x.arc(0, 96, 3, 0, TAU); x.stroke(); x.restore(); } for (let i = 0; i < 12; i++) { x.save(); x.rotate(i * TAU / 12); x.beginPath();
      x.moveTo(0, 22); x.quadraticCurveTo(15, 46, 0, 70); x.quadraticCurveTo(-15, 46, 0, 22); x.moveTo(0, 26); x.lineTo(0, 60); x.stroke(); x.restore(); } },
    madeira(x, t, w, h) { veio(x, t, w, h, '#ffffff', '#b98a66'); },
    pao(x, t, w, h) { x.fillStyle = t('#f0c080', .5); x.fillRect(0, 0, w, h);
      for (let i = 0; i < 1500; i++) { const a = (i * 7919 % 997) / 997 * w, b = (i * 6007 % 991) / 991 * h, r = 1 + (i % 7) * .9;
      x.fillStyle = t(['rgba(120,56,14,.16)', 'rgba(255,236,196,.2)', 'rgba(170,90,30,.16)'][i % 3], [.36, .66, .44][i % 3], .5); x.beginPath(); x.ellipse(a, b, r * 1.6, r, i, 0, TAU); x.fill(); } },
    junco(x, t, w, h) { x.fillStyle = t('#e6d3a2', .5); x.fillRect(0, 0, w, h);
      for (let i = 0; i < 16; i++) { const y = i * 16; x.fillStyle = t(i % 2 ? 'rgba(120,84,34,.35)' : 'rgba(255,248,214,.4)', i % 2 ? .3 : .7); x.fillRect(0, y, w, 9);
      x.fillStyle = t('rgba(70,44,14,.6)', .1); x.fillRect(0, y + 13, w, 3); } for (let i = 0; i < 6; i++) { x.fillStyle = t('#a5602a', .9); x.fillRect(i * 40 + 14, 0, 9, h);
      x.fillStyle = t('rgba(60,30,8,.5)', .2); x.fillRect(i * 40 + 23, 0, 2.5, h); } },
    // o espaldar do trono: um sol sobre um leão deitado, de ouro na púrpura
    trono(x, t, w, h) {
      x.fillStyle = t('#4a0d30', .4); x.fillRect(0, 0, w, h); const G = t('#e2ad48', .8), G2 = t('#fff0b8', .9); x.strokeStyle = G; x.lineWidth = 7; x.strokeRect(12, 12, w - 24, h - 24);
        x.lineWidth = 2.5; x.strokeRect(24, 24, w - 48, h - 48); x.fillStyle = G; x.save(); x.translate(w / 2, 112);
        for (let i = 0; i < 16; i++) { x.rotate(TAU / 16); x.beginPath(); x.moveTo(-6, -36); x.lineTo(0, i % 2 ? -76 : -60); x.lineTo(6, -36); x.fill(); } x.beginPath(); x.arc(0, 0, 30, 0, TAU);
        x.fill(); x.fillStyle = G2; x.beginPath(); x.arc(0, 0, 18, 0, TAU); x.fill(); x.restore();
      x.fillStyle = G; x.save(); x.translate(w / 2 - 8, h - 44); x.beginPath(); x.moveTo(-84, 0); x.quadraticCurveTo(-92, -36, -58, -40); x.quadraticCurveTo(-10, -46, 24, -48);
        x.quadraticCurveTo(28, -84, 58, -84); x.quadraticCurveTo(82, -82, 84, -64); x.lineTo(94, -56); x.lineTo(84, -46); x.quadraticCurveTo(70, -34, 62, -14); x.lineTo(100, -10); x.lineTo(100, 0);
        x.closePath(); x.fill(); x.strokeStyle = G; x.lineWidth = 6; x.lineCap = 'round'; x.beginPath(); x.moveTo(-84, -14); x.quadraticCurveTo(-112, -30, -96, -58); x.stroke();
        x.strokeStyle = t('#4a0d30', .5); x.lineWidth = 2.5; x.beginPath(); for (let i = 0; i < 5; i++) { x.moveTo(34 + i * 7, -74 + i * 2); x.quadraticCurveTo(28 + i * 8, -54, 34 + i * 6, -34);
        } x.moveTo(-60, -4); x.quadraticCurveTo(-34, -26, -56, -34); x.stroke(); x.restore();
    },
    palha(x, t, w, h) { x.fillStyle = t('#6a4420', .1); x.fillRect(0, 0, w, h); const a = 24, b = 20;
      for (let j = 0; j < h / b; j++) for (let i = -1; i < w / a; i++) { const c = (i + j) % 2, g = x.createLinearGradient(0, j * b, 0, j * b + b); g.addColorStop(0, t('#8a5c2c', .3));
      g.addColorStop(.45, t(c ? '#e6bd78' : '#d8a860', .85)); g.addColorStop(1, t('#7a4c20', .25));
      if (c) { x.fillStyle = g; x.beginPath(); x.ellipse(i * a + a / 2, j * b + b / 2, a * .92, b * .46, 0, 0, TAU); x.fill(); } else { x.fillStyle = t('#b0803f', .5);
      x.fillRect(i * a + a * .34, j * b, a * .32, b); } } },
    // o ouro lavrado: um cordão trançado entre fileiras de grãos
    lavra(x, t, w, h) { x.fillStyle = t('#ffffff', .5); x.fillRect(0, 0, w, h); const n = 10, p = w / n, D = t('#a8762c', .18), L = t('#ffffff', .85);
      for (const y of [14, h - 14]) for (let i = 0; i < 46; i++) { x.fillStyle = L; x.beginPath(); x.arc(i * 10 + 5, y, 4.2, 0, TAU); x.fill(); x.strokeStyle = D; x.lineWidth = 1.4; x.stroke();
      } x.fillStyle = D; x.fillRect(0, 25, w, 4); x.fillRect(0, h - 29, w, 4); for (const s of [0, Math.PI]) for (const [l, q] of [[19, D], [12, L]]) { x.strokeStyle = q; x.lineWidth = l;
      x.beginPath(); for (let i = 0; i <= 230; i++) { const a = i * 2, y = h / 2 + Math.sin(a / p * Math.PI + s) * 20; if (i) x.lineTo(a, y); else x.moveTo(a, y); } x.stroke(); } for (let i = 0;
      i < n; i++) { x.fillStyle = t('#fff6d0', .95); x.beginPath(); x.arc(i * p + p / 2, h / 2, 7, 0, TAU); x.fill(); } },
    // o colar largo: seis voltas de contas de faiança, e entre elas os fios de ouro
    contas(x, t, w, h) { x.fillStyle = t('#2a1608', .1); x.fillRect(0, 0, w, h); const V = ['#e2ac46', '#1f9a90', '#e2ac46', '#1d4a9c', '#c8462c', '#e2ac46', '#28a89c'], l = h / V.length;
      V.forEach((cor, j) => { const o = cor === '#e2ac46', n = o ? 20 : 14, p = w / n; for (let i = 0; i < n; i++) { const a = i * p + p / 2, b = j * l + l / 2;
        x.fillStyle = t(cor, .6); x.beginPath(); if (o) x.arc(a, b, p * .44, 0, TAU); else x.ellipse(a, b, p * .42, l * .47, 0, 0, TAU); x.fill();
        x.fillStyle = t('rgba(20,8,0,.35)', .35); x.beginPath(); x.ellipse(a + p * .14, b + l * .1, p * .24, l * .34, 0, 0, TAU); x.fill();
        x.fillStyle = t(o ? '#ffe9a8' : 'rgba(255,255,255,.75)', .95); x.beginPath(); x.ellipse(a - p * .1, b - l * .14, p * .13, l * .17, 0, 0, TAU); x.fill(); } }); },
    pano(x, t, w, h) { x.fillStyle = t('#ffffff', .5); x.fillRect(0, 0, w, h); for (let i = 0; i < w; i += 4) { x.fillStyle = t('rgba(110,90,80,.16)', .4); x.fillRect(i, 0, 1.6, h);
      } for (let i = 0; i < h; i += 4) { x.fillStyle = t('rgba(110,90,80,.13)', .42); x.fillRect(0, i, w, 1.6); } },
  };
  function veio(x, t, w, h, claro, escuro) { x.fillStyle = t(claro, .5); x.fillRect(0, 0, w, h); x.globalAlpha = .4;
    for (let i = 0; i < 46; i++) { const y = i / 46 * h + Math.sin(i * 5.1) * 3; x.strokeStyle = t(escuro, .38); x.lineWidth = .8 + (i * 7 % 5) * .55; x.beginPath();
    for (let k = 0; k <= 30; k++) { const a = k / 30 * w, b = y + Math.sin(k * .4 + i * .3) * 4
    + 12 * Math.exp(-Math.pow((a - w * .62) / 40, 2)) * Math.sign(y - h * .45 + .1) * Math.exp(-Math.abs(y - h * .45) / 40); if (k) x.lineTo(a, b); else x.moveTo(a, b); } x.stroke();
    } x.globalAlpha = 1; }
  let folha = null;
  function pintaFolha() {
    if (folha) return folha;
    const faz = relevo => {
      const c = document.createElement('canvas'); c.width = c.height = N; const x = c.getContext('2d'); x.fillStyle = relevo ? '#808080' : '#ffffff'; x.fillRect(0, 0, N, N);
      const t = (cor, a, al) => { if (!relevo) return cor; const v = Math.round((a == null ? .5 : a) * 255), m = /rgba\([^)]*,\s*([\d.]+)\)/.exec(cor);
        return m ? `rgba(${v},${v},${v},${Math.min(1, +m[1] * 1.6)})` : `rgb(${v},${v},${v})`; };
      for (const k in FOLHA) { const [a, b, w, h] = FOLHA[k]; x.save(); x.beginPath(); x.rect(a, b, w, h); x.clip(); x.translate(a, b); pintores[k](x, t, w, h); x.restore(); }
      const q = new THREE.CanvasTexture(c); q.colorSpace = relevo ? THREE.NoColorSpace : THREE.SRGBColorSpace; q.anisotropy = 4; return q;
    };
    return (folha = { cor: faz(false), relevo: faz(true) });
  }

  // ------------------------------ a matéria ------------------------------
  let mat = null;
  const materia = O.materia = () => {
    if (mat) return mat; const f = pintaFolha();
    mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 1, map: f.cor, bumpMap: f.relevo, bumpScale: 1.6, envMapIntensity: 1.15 }); mat.name = 'oferenda';
      mat.userData.fica = 1;
    mat.onBeforeCompile = s => {
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 aM;\nvarying vec2 vMat;').replace('#include <begin_vertex>',
        '#include <begin_vertex>\nvMat = aM;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vMat;').replace('#include <roughnessmap_fragment>',
        'float roughnessFactor = vMat.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vMat.y;')
        // um fio de luz na beira: a coisa se destaca do tampo escuro
        .replace('#include <emissivemap_fragment>',
          '#include <emissivemap_fragment>\n{ float fr = pow( 1. - clamp( dot( normalize( vNormal ), normalize( vViewPosition ) ), 0., 1. ), 3. );\n' +
          '  totalEmissiveRadiance += diffuseColor.rgb * vec3( 1., .74, .46 ) * fr * .28; }');
    };
    mat.customProgramCacheKey = () => 'oferenda-1'; return mat;
  };

  // ------------------------------ a chama das que ardem ------------------------------
  const SV = `
varying vec2 q;
uniform vec3 uL;
void main() {
  q = position.xy * 2.;
  vec4 c = modelViewMatrix * vec4(0., 0., 0., 1.);
  float s = length(modelMatrix[0].xyz);
  vec3 u = normalize((viewMatrix * vec4(0., 1., 0., 0.)).xyz * vec3(1., 1., .25) + vec3(0., .35, 0.));
  vec3 r = normalize(cross(u, normalize(-c.xyz)));
  c.xyz += (r * q.x * uL.x + u * (q.y * .5 + .5) * uL.y + normalize(-c.xyz) * uL.z) * s;
  gl_Position = projectionMatrix * c;
}
`;
  const SF = `
varying vec2 q;
uniform float uT;
uniform float uS;
uniform float uLin;
float ha(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }
float ru(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(ha(i), ha(i + vec2(1., 0.)), f.x), mix(ha(i + vec2(0., 1.)), ha(i + vec2(1., 1.)), f.x), f.y); }
void main() {
  float y = q.y * .5 + .5, t = uT;
  float n = ru(vec2(q.x * 1.6 + uS, y * 2.6 - t * 3.1)), m = ru(vec2(q.x * 3.4 - uS, y * 5. - t * 5.3));
  float x = q.x + ((n - .5) * 1.5 * y + (m - .5) * .5) * min(y * 2.2, 1.);
  float p = .6 * pow(max(1. - y, 0.), .75) * sqrt(smoothstep(-.03, .24, y)) * (.8 + .4 * n);
  float h = clamp(1. - abs(x) / max(p, .004), 0., 1.) * (1.15 - y * .7) * (.7 + .5 * m);
  float a = smoothstep(.03, .3, h) * smoothstep(0., .08, y);
  vec3 c = mix(vec3(1.5, .16, .015), vec3(2.6, .85, .12), smoothstep(.05, .4, h));
  c = mix(c, vec3(4.2, 2.7, 1.2), smoothstep(.45, 1., h));
  c = mix(c, vec3(.25, .4, 1.2), smoothstep(.16, .02, y) * .5);
  if (a < .004) discard;
  gl_FragColor = vec4(c, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  gl_FragColor = vec4(gl_FragColor.rgb * a, a * .25);
}
`;
  const placa = new THREE.PlaneGeometry(1, 1); let semente = 0;
  O.chama = (l, h, f) => {
    const m = new THREE.ShaderMaterial({ vertexShader: SV, fragmentShader: SF, uniforms: { uT: { value: 0 }, uS: { value: (semente += 7.3) % 91 }, uL: { value: new V3(l, h, f || 0) },
      uLin: { value: 0 } }, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
      blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor });
    const o = new THREE.Mesh(placa, m); o.frustumCulled = false; o.renderOrder = 1005;
      o.onBeforeRender = () => { m.uniforms.uT.value = (T.Efeitos.calmo ? .35 : 1) * (performance.now() / 1000 % 900); }; o.userData.chama = 1; return o;
  };

  // ------------------------------ as portas ------------------------------
  // o tanto de detalhe de cada um, para nenhum passar de 2 500 triângulos
  const FINO = { pao: 0.86, flauta: 0.86, cesta: 0.76, espelho: 0.9, touro: 0.78, elmo: 0.74, mascara: 0.46, lira: 0.88, colar: 0.9, taca: 0.7, manto: 0.86, barco: 0.74, arca: 0.9, coroa: 0.68,
    fogo: 0.7, trono: 0.62 };
  const geos = new Map();
  // cabe no altar: o pé em zero, até .55 de alto e .6 de largo
  const acerta = (F, ch) => {
    let y0 = 1e9, y1 = -1e9, x = 0; const P = F.P; for (let i = 0; i < P.length; i += 3) { y0 = Math.min(y0, P[i + 1]); y1 = Math.max(y1, P[i + 1]); x = Math.max(x, Math.abs(P[i])); }
    const k = Math.min(1, .55 / (y1 - y0), .3 / x); for (let i = 0; i < P.length; i += 3) { P[i] *= k; P[i + 1] = (P[i + 1] - y0) * k; P[i + 2] *= k; } for (const c of ch) { c[1] -= y0;
      for (let i = 0; i < 6; i++) c[i] *= k; }
  };
  O.geo = k => { let g = geos.get(k); if (!g) { const F = new T.Efeitos.Forma(); F.fino = FINO[k] || 1; const r = O.MODELOS[k](F) || {}; F.assenta(.55); acerta(F, r.chamas || []);
    g = { g: F.geo(), chamas: r.chamas || [], n: F.triangulos }; geos.set(k, g); } return g; };
  // o que o ouro reflete: uma sala só nossa, escura, com panos de luz (a da cena é escura demais para o metal)
  let refl = null; const luzes = R => {
    if (refl && refl.R === R) return refl.t; const q = new THREE.Scene(), g = new THREE.PlaneGeometry(1, 1), M = [];
      const b = (c, i, w, h, x, y, z) => { const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: THREE.DoubleSide })); m.scale.set(w, h, 1);
      m.position.set(x, y, z); m.lookAt(0, 0, 0); M.push(m); q.add(m); };
    q.background = new THREE.Color('#4a2f1c'); b('#ffe2b0', 11, 3.4, 3.4, -4, 4, 3.4); b('#ffc98a', 5, 1.6, 6, 4.6, 1.5, 2.6); b('#ffd9a8', 2.6, 6, 1.6, 0, 1.4, 5.5);
      b('#a8c4ff', 2.6, 5, 2.4, 1.5, 3, -5); b('#ff9a50', 3.5, 1.4, 4, -5, 1, -1.5); b('#a8682e', 1.5, 12, 12, 0, -3, 0); b('#1a0e08', 1, 2.2, 5, 1.6, 0, 5.2);
    const p = new THREE.PMREMGenerator(R), rt = p.fromScene(q, .015); p.dispose(); g.dispose(); M.forEach(m => m.material.dispose()); refl = { R, t: rt.texture }; const m = materia();
      m.envMap = rt.texture; m.needsUpdate = true; return rt.texture;
  };
  let msombra = null; const sombra = () => { if (msombra) return msombra; const c = document.createElement('canvas'); c.width = c.height = 128;
    const x = c.getContext('2d'), q = x.createRadialGradient(64, 64, 6, 64, 64, 64);
    q.addColorStop(0, 'rgba(22,8,2,.92)'); q.addColorStop(.45, 'rgba(22,8,2,.74)'); q.addColorStop(.75, 'rgba(22,8,2,.26)'); q.addColorStop(1, 'rgba(22,8,2,0)'); x.fillStyle = q; x.fillRect(0, 0, 128, 128);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; msombra = new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, toneMapped: false });
      msombra.userData.fica = 1; return msombra; };
  O.luzes = luzes;
  O.nova = chave => {
    if (T.Cena && T.Cena.renderer) T.tenta('oferenda.luzes', () => luzes(T.Cena.renderer)); const G = new THREE.Group(); G.name = 'oferenda:' + chave;
      const k = O.MODELOS[chave] ? chave : 'taca', d = O.geo(k), m = new THREE.Mesh(d.g, materia()); m.castShadow = m.receiveShadow = true; G.add(m);
    // a sombra larga do pé: sem ela o ouro se perde no disco aceso do altar
    const so = new THREE.Mesh(placa, sombra()); so.rotation.x = -Math.PI / 2; so.position.y = .012; so.scale.setScalar(1.16); so.renderOrder = 2; so.name = 'pe'; G.add(so);
    for (const [x, y, z, l, h, f] of d.chamas) { const c = O.chama(l, h, f); c.position.set(x, y, z); G.add(c); }
    G.userData.oferenda = chave; G.userData.solta = () => { G.traverse(q => { if (q.userData.chama) q.material.dispose(); }); }; return G;
  };
  O.prepara = async () => { pintaFolha(); for (const k of O.CHAVES) { O.geo(k); await new Promise(f => setTimeout(f, 0)); } };

  // o retrato: o modelo de três quartos, com a sua luz, numa folha à parte; e copiado para um canvas
  const feitos = new Map(); let est = null;
  function estudio(R) {
    if (est && est.R === R) return est; const s = new THREE.Scene(), cam = new THREE.PerspectiveCamera(22, 1, .1, 20), env = luzes(R);
    s.environment = env; s.environmentIntensity = 1; const k = new THREE.DirectionalLight('#ffdfb0', 3.4), f = new THREE.DirectionalLight('#9db8ff', .9),
      c = new THREE.DirectionalLight('#ff9a4a', 2.2); k.position.set(-2, 3.4, 3); f.position.set(3, 1, 2); c.position.set(2.4, 2, -3); s.add(k, f, c, new THREE.AmbientLight('#7a5a44', .5));
      return (est = { R, s, cam });
  }
  O.icone = (chave, lado) => {
    lado = Math.round(lado || 96); const id = chave + '|' + lado; let c = feitos.get(id);
    if (!c) {
      c = document.createElement('canvas'); c.width = c.height = lado; let R = T.Cena && T.Cena.renderer, minha = null;
        if (!R) { minha = R = new THREE.WebGLRenderer({ canvas: document.createElement('canvas'), antialias: false }); }
      const E = estudio(R), g = O.nova(chave), b = O.geo(O.MODELOS[chave] ? chave : 'taca').g.boundingBox,
        alto = Math.max(b.max.y, .3, ...O.geo(O.MODELOS[chave] ? chave : 'taca').chamas.map(q => q[1] + q[4] * .9)), meio = new V3((b.min.x + b.max.x) / 2, alto / 2, 0),
        raio = 1.02 * Math.max(alto / 2 + (b.max.z - b.min.z) * .17, (b.max.x - b.min.x) / 2 * .91 + (b.max.z - b.min.z) / 2 * .36) * 1.08; g.rotation.y = -.42; E.s.add(g);
        const pe = g.getObjectByName('pe'); if (pe) g.remove(pe);   // (a sombra do pé é da mesa: no retrato ela pintava o fundo de preto)

        E.cam.position.copy(meio).add(new V3(0, .34, 1).normalize().multiplyScalar(raio / Math.tan(11 * Math.PI / 180))); E.cam.lookAt(meio); E.cam.updateMatrixWorld(true);
      const W = lado * 2, A = new THREE.WebGLRenderTarget(W, W, { type: THREE.HalfFloatType, samples: 4 }), rt = R.getRenderTarget(), cc = new THREE.Color(), al = R.getClearAlpha(),
        sm = R.shadowMap.autoUpdate; R.getClearColor(cc); R.shadowMap.autoUpdate = false; R.setClearColor(0, 0); g.traverse(q => { if (q.isMesh) q.castShadow = false; });
      try {
        R.setRenderTarget(A); R.clear(); R.render(E.s, E.cam); const d = new Uint16Array(W * W * 4); R.readRenderTargetPixels(A, 0, 0, W, W, d);
          const x = c.getContext('2d'), im = x.createImageData(lado, lado), H = THREE.DataUtils.fromHalfFloat, tom = v => { v = Math.max(v, 0) * .92;
          v = (v * (2.51 * v + .03)) / (v * (2.43 * v + .59) + .14); v = Math.min(1, v); return 255 * (v < .0031308 ? v * 12.92 : 1.055 * Math.pow(v, 1 / 2.4) - .055); };
        for (let j = 0; j < lado; j++) for (let i = 0; i < lado; i++) { let r = 0, q = 0, z = 0, a = 0;
          for (const [u, v] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { const p = ((W - 1 - j * 2 - v) * W + i * 2 + u) * 4; r += H(d[p]); q += H(d[p + 1]); z += H(d[p + 2]); a += H(d[p + 3]); } r /= 4;
          q /= 4; z /= 4; a /= 4; const luz = Math.min(1, Math.max(r, q, z)), f = Math.min(1, Math.max(a, luz)), o = (j * lado + i) * 4; if (f < .004) continue; im.data[o] = tom(r / f);
          im.data[o + 1] = tom(q / f); im.data[o + 2] = tom(z / f); im.data[o + 3] = 255 * f; }
        x.putImageData(im, 0, 0);
      } finally { R.setRenderTarget(rt); R.setClearColor(cc, al); R.shadowMap.autoUpdate = sm; A.dispose(); E.s.remove(g); g.userData.solta(); if (minha) { minha.dispose(); est = refl = null; } }
      feitos.set(id, c);
    }
    const o = document.createElement('canvas'); o.width = o.height = lado; o.getContext('2d').drawImage(c, 0, 0); return o;
  };
})(window.T = window.T || {});
