'use strict';
// ============================================================
//  mesa-figuras: os desenhos pequenos da mesa (a chama, o louro da glória, o nó
//  da aposta, a coisa sagrada de cada povo), em traço, nítidos em todo tamanho.
// ============================================================
(function (T) {
  const M = T._M = T._M || {}; const F = M.fig = {};
  const svg = (vb, dentro, cls) => `<svg viewBox="${vb}" class="${cls || ''}" aria-hidden="true" focusable="false">${dentro}</svg>`;
  // as tintas de todas: uma vez só na página
  F.tintas = () => `<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<linearGradient id="mzOuro" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff0b8"/><stop offset=".38" stop-color="#e8bd5a"/><stop offset=".62" ` +
  `stop-color="#b9812c"/><stop offset="1" stop-color="#6f4513"/></linearGradient>
<linearGradient id="mzOuro2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f7dc92"/><stop offset=".5" stop-color="#c08a35"/><stop offset="1" stop-color="#7b4e18"/></linearGradient>
<linearGradient id="mzFogo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffdf7a"/><stop offset=".45" stop-color="#ff9a2b"/><stop offset="1" stop-color="#d43d10"/></linearGradient>
<radialGradient id="mzBrasa" cx=".5" cy=".75" r=".6"><stop offset="0" stop-color="#fffbe0"/><stop offset=".5" stop-color="#ffe07a"/><stop offset="1" stop-color="#ffb23a" stop-opacity="0"/></radialGradient>
<linearGradient id="mzPapel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6e6bf"/><stop offset="1" stop-color="#d2b077"/></linearGradient>
<linearGradient id="mzBarro" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e0a874"/><stop offset="1" stop-color="#8f5430"/></linearGradient>
<linearGradient id="mzCorda" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e8cf9a"/><stop offset="1" stop-color="#8d6a38"/></linearGradient>
<radialGradient id="mzMadeira" cx=".4" cy=".3" r=".9"><stop offset="0" stop-color="#6d4524"/><stop offset=".7" stop-color="#3a2212"/><stop offset="1" stop-color="#1e1109"/></radialGradient>
</defs></svg>`;
  F.chama = svg('0 0 24 30', '<path d="M12 1c1.5 5 7.6 8.200 8.600 15.200C21.600 23.500 17.500 29 12 29S2.400 23.700 3.300 17.200C3.900 13 6.600 11.700 7.100 7.600c2 1.200 ' +
    '3 3 3.100 5C12.300 9.800 12.900 5.600 12 1z" fill="url(#mzFogo)" stroke="#7a2408" stroke-width=".8"/><path d="M12.200 14c.6 3.300 4 4.800 3.700 8.900-.2 2.700-1.800 ' +
      '4.300-3.900 4.300s-3.900-1.700-3.800-4.200c.1-2.500 1.700-3.200 2.100-5.500.9.700 1.300 1.500 1.300 2.500.7-1.500.9-3.500.6-6z" fill="url(#mzBrasa)"/>', 'mz-f-chama');
  F.chamaVazia = svg('0 0 24 30', '<path d="M12 1c1.500 5 7.600 8.200 8.600 15.200C21.600 23.500 17.500 29 12 29S2.400 23.700 3.300 17.200C3.900 13 6.600 11.700 7.100 ' +
    '7.600c2 1.200 3 3 3.100 5C12.300 9.800 12.900 5.600 12 1z" fill="#160c06" fill-opacity=".55" stroke="#c9a063" stroke-opacity=".45" stroke-width="1.100"/>', 'mz-f-chama vazia');
  // o louro: dois ramos que se abrem em volta do número
  F.louro = (() => {
    let s = ''; for (const l of [-1, 1]) for (let i = 0; i < 9; i++) {
      const a = Math.PI / 2 + l * (.28 + i * .29), r = 40, x = 50 + Math.cos(a) * r, y = 51 + Math.sin(a) * r, g = a * 180 / Math.PI + l * 62; const t = 1 - i * .045;
      s += `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${g.toFixed(0)}) scale(${t.toFixed(2)})"><path d="M-1 0C3-6.500 11-7 16-1 10 3.800 3 4 -1 0z" ` +
        `fill="url(#mzOuro2)" stroke="#4d2f0c" stroke-width=".7"/><path d="M0 0C6-1.500 10-2 15-1" stroke="#6b4414" stroke-width=".7" fill="none"/></g>`; }
    return svg('0 0 100 100', '<circle cx="50" cy="50" r="34" fill="url(#mzMadeira)" stroke="url(#mzOuro)" stroke-width="2.500"/><circle cx="50" cy="50" r="30.500" ' +
      'fill="none" stroke="#e9c477" stroke-opacity=".28" stroke-width=".8"/>' + s, 'mz-f-louro');
  })();
  F.no = svg('0 0 64 84', '<g fill="none" stroke-linecap="round"><g stroke="#3b2510" stroke-width="10.500"><path d="M20 2c0 16 26 14 26 29 0 13-28 11-28 25 0 10 6 15 6 ' +
    '26"/><path d="M44 2c0 16-26 14-26 29 0 13 28 11 28 25 0 10-6 15-6 26"/></g><g stroke="url(#mzCorda)" stroke-width="7.800"><path d="M44 2c0 16-26 14-26 29 0 13 28 11 28 ' +
      '25 0 10-6 15-6 26"/><path d="M20 2c0 16 26 14 26 29 0 13-28 11-28 25 0 10 6 15 6 26"/></g><g stroke="#6f4f25" stroke-width="1.200" stroke-dasharray="1.500 4"><path ' +
        'd="M20 2c0 16 26 14 26 29 0 13-28 11-28 25 0 10 6 15 6 26"/><path d="M44 2c0 16-26 14-26 29 0 13 28 11 28 25 0 10-6 15-6 26"/></g></g><path d="M12 38c0-7 9-10 ' +
          '20-10s20 3 20 10-9 10-20 10-20-3-20-10z" fill="url(#mzOuro)" stroke="#4d2f0c" stroke-width="1.200"/><path d="M16 36c4-4 10-5 16-5s12 1 16 5" fill="none" ' +
            'stroke="#fff3c6" stroke-opacity=".7" stroke-width="1.200"/>', 'mz-f-no');
  F.menu = svg('0 0 24 24', '<path d="M4 6.500h16M4 12h16M4 17.500h16" stroke="currentColor" stroke-width="2.200" stroke-linecap="round" fill="none"/>');
  F.fecha = svg('0 0 24 24', '<path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2.400" stroke-linecap="round" fill="none"/>');
  F.selo = svg('0 0 24 24', '<path d="M12 2l2.700 5.900 6.400.7-4.800 4.300 1.400 6.300L12 16l-5.700 3.200 1.400-6.300L2.900 8.600l6.400-.7z" fill="currentColor"/>');
  F.coroa = svg('0 0 24 24', '<path d="M3 18l-1-11 6 4.500L12 4l4 7.500L22 7l-1 11z" fill="url(#mzOuro)" stroke="#4d2f0c" stroke-width="1"/>');
  F.pano = svg('0 0 40 40', '<path d="M6 34C5 20 9 7 20 6s15 13 14 28c-3-3-5 1-8-1s-4 2-7 1-4 0-6 1-4-2-7-1z" fill="#6d2430" stroke="#2b0c12" stroke-width="1.200"/><path ' +
    'd="M14 31c-1-9 0-15 4-21M25 31c1-8 0-15-2-20M31 30c0-6-1-10-3-14" stroke="#a5475a" stroke-width="1.300" fill="none" stroke-linecap="round"/>', 'mz-f-pano');
  F.ampulheta = svg('0 0 24 24', '<path d="M6 3h12M6 21h12M7 3c0 5 4 6 4 9s-4 4-4 9M17 3c0 5-4 6-4 9s4 4 4 9" stroke="currentColor" stroke-width="1.800" fill="none" stroke-linecap="round"/>');
  F.ligeiro = svg('0 0 24 24', '<path d="M4 5l8 7-8 7zM12 5l8 7-8 7z" fill="currentColor"/>');
  F.raposa = '';

  // ------------------------------ os milagres: a coisa sagrada de cada povo ------------------------------
  const raios = (n, r0, r1, cx, cy, w, cor) => {
    let s = ''; for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, d = w / 2; const p = (r, b) => `${(cx + Math.cos(a + b) * r).toFixed(1)} ` +
      `${(cy + Math.sin(a + b) * r).toFixed(1)}`; s += `<path d="M${p(r0, -d)}L${p(r1, 0)}L${p(r0, d)}z" fill="${cor}" stroke="#4d2f0c" stroke-width=".8"/>`; } return s; };
  F.milagre = {
    romano: svg('0 0 72 72', (() => { let s = '<path d="M20 60c-12-14-12-36 4-49M52 60c12-14 12-36-4-49" fill="none" stroke="#6b4414" stroke-width="2.400"/>';
          for (const l of [-1, 1]) for (let i = 0; i < 6; i++) { const y = 56 - i * 8.600, x = 36 + l * (17 + Math.sin(i / 5 * Math.PI) * 8.500 - i * 1.100);
            s += `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) scale(${l} 1) rotate(${-58 + i * 5})"><path d="M0 0c4-7 12-7 17-1-6 5-13 5-17 1z" ` +
              `fill="url(#mzOuro2)" stroke="#4d2f0c" stroke-width=".9"/></g><g transform="translate(${(x - l * 2).toFixed(1)} ${y.toFixed(1)}) scale(${-l} 1) ` +
                `rotate(${-70 + i * 6})"><path d="M0 0c3-5 9-5 12-1-4 4-9 4-12 1z" fill="url(#mzOuro)" stroke="#4d2f0c" stroke-width=".8"/></g>`;
                } return s + '<path d="M29 62c4 3 10 3 14 0l2 7-5-2-4 4-4-4-5 2z" fill="#a32c2c" stroke="#4a1010" stroke-width="1"/>'; })()),
    grego: svg('0 0 72 72', '<g stroke="#4d2f0c" stroke-width="1.200"><path d="M22 34L12 68M50 34l10 34M36 38v30" stroke="url(#mzOuro)" stroke-width="4"/><path d="M12 ' +
      '68h6M54 68h6M33 68h6" stroke-width="3" stroke="#8a5a20"/><path d="M12 28h48c0 11-9 17-24 17S12 39 12 28z" fill="url(#mzOuro)"/><ellipse cx="36" cy="28" rx="24" ' +
        'ry="5.500" fill="#3a1d0b"/><path d="M18 54h36" stroke="#b9812c" stroke-width="2.500"/></g><path d="M36 27c-9-6 5-9-2-17 8 3 7 7 6 9 3-1 4-4 3-7 6 6 3 13-7 15z" ' +
          'fill="#cfe0d8" fill-opacity=".85"/><path d="M23 34c4 3 9 4.500 13 4.500" stroke="#fff3c6" stroke-opacity=".6" fill="none" stroke-width="1.500"/>'),
    egipcio: svg('0 0 72 72', '<path d="M16 12h36c5 0 5 9 0 9H22v38h32c5 0 5 7 0 7H18c-6 0-7-4-7-8V20c0-5 2-8 5-8z" fill="url(#mzPapel)" stroke="#5a3c17" ' +
      'stroke-width="1.500"/><path d="M22 21h30v38H22z" fill="#ecd6a2" stroke="#5a3c17" stroke-width="1.200"/><path d="M52 12c-4 1-4 8 0 9M54 59c-4 1-4 6 0 7" ' +
        'stroke="#5a3c17" stroke-width="1.300" fill="none"/><path d="M27 32c5-6 15-6 20 0-5 5.500-15 5.500-20 0z" fill="#fbf3da" stroke="#1d3a6b" ' +
          'stroke-width="1.800"/><circle cx="37" cy="31.700" r="3.600" fill="#1d3a6b"/><path d="M36 37l-2 7M40 37c1 5 5 7 8 4" stroke="#1d3a6b" stroke-width="1.700" ' +
            'fill="none" stroke-linecap="round"/><path d="M27 50h20M27 54.500h13" stroke="#b5502a" stroke-width="1.800" stroke-linecap="round"/>'),
    nordico: svg('0 0 72 72', '<path d="M8 22c2 22 18 38 44 36 6 0 10-3 11-7-4 1-7 0-10-1C33 49 22 38 19 18z" fill="url(#mzPapel)" stroke="#4a3013" ' +
      'stroke-width="1.600"/><path d="M7 23c2-6 8-8 13-5" stroke="url(#mzOuro)" stroke-width="5.500" fill="none" stroke-linecap="round"/><path d="M17 41l10-8M34 53l5-11" ' +
        'stroke="url(#mzOuro)" stroke-width="5" stroke-linecap="round"/><path d="M17 41l10-8M34 53l5-11" stroke="#5a3a12" stroke-width=".9" stroke-dasharray="2 2"/><path ' +
          'd="M52 55c4 0 8-1 11-4" stroke="url(#mzOuro)" stroke-width="4.500" fill="none" stroke-linecap="round"/><path d="M22 34C28 12 46 12 49 45" fill="none" ' +
            'stroke="#7d2e22" stroke-width="2.200"/><path d="M41 14c6-5 12-6 18-4M44 21c6-3 12-3 17 0" stroke="#ffcf6b" stroke-width="2" stroke-linecap="round" fill="none" opacity=".8"/>'),
    asteca: svg('0 0 72 72', raios(8, 21, 34, 36, 36, .5, 'url(#mzOuro)') + raios(16, 20, 27, 36, 36, .16, '#1f8a86') +
      '<circle cx="36" cy="36" r="21" fill="#b03a24" stroke="#3d140b" stroke-width="1.500"/><circle cx="36" cy="36" r="16" fill="url(#mzOuro)" stroke="#3d140b" ' +
        'stroke-width="1.200"/><circle cx="36" cy="36" r="10" fill="#1f8a86" stroke="#3d140b" stroke-width="1.200"/><path d="M31 33.500h3M38 33.500h3" stroke="#fff3c6" ' +
          'stroke-width="2.400" stroke-linecap="round"/><path d="M31.500 39c2.500 2.400 6.500 2.400 9 0" stroke="#fff3c6" stroke-width="1.700" fill="none"/>'),
    classico: svg('0 0 72 72', '<g transform="rotate(-7 36 36)"><path d="M17 12c6-3 32-3 38 0 3 8 3 40 0 48-6 3-32 3-38 0-3-8-3-40 0-48z" fill="url(#mzBarro)" ' +
      'stroke="#4a2611" stroke-width="1.600"/>' + (() => { let s = ''; const c = (x, y, v) => v ? `<path d="M${x} ${y}l3.400 1.500-3.400 1.500zM${x + 2} ${y + 1.500}h5" ` +
        `fill="#4a2611" stroke="#4a2611" stroke-width="1"/>` : `<path d="M${x} ${y - 1}h3l-1.500 3.400zM${x + 1.500} ${y + 1}v5" fill="#4a2611" stroke="#4a2611" ` +
          `stroke-width="1"/>`; for (let l = 0; l < 5; l++) for (let i = 0; i < 4; i++) s += c(21.500 + i * 7.800, 18 + l * 8.300, (l * 3 + i) % 3); return s; })() +
            '<path d="M18 14c8-2 28-2 36 0" stroke="#f3cfa0" stroke-width="1.500" fill="none" opacity=".7"/></g><circle cx="56" cy="56" r="8" fill="#1d4d86" ' +
              'stroke="#c9a04a" stroke-width="2"/><path d="M56 51.500l1.300 3 3.200.3-2.400 2.100.7 3.100-2.800-1.600-2.800 1.600.7-3.100-2.400-2.100 3.200-.3z" fill="#ffe9a8"/>'),
  };
  F.milagre.formigas = svg('0 0 72 72', '<circle cx="36" cy="36" r="26" fill="url(#mzMadeira)" stroke="url(#mzOuro)" stroke-width="4"/><path d="M20 27c5-7 12-9 19-8" ' +
    'stroke="#fff" stroke-opacity=".5" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M27 46c4-3 6-10 9-10s5 7 9 10" stroke="#e9a13a" stroke-width="3" fill="none"/>');
})(window.T = window.T || {});
