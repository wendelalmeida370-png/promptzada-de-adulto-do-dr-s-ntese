'use strict';
// ============================================================
//  O traço das telas (T.TelasArte): os selos dos povos, os sinais, os
//  rostos e a tabuleta pequena. Tudo desenhado aqui, em SVG ou num canvas;
//  o que as pinturas ainda não têm aparece com o selo do povo.
// ============================================================
(function (T) {
  const A = T.TelasArte = {};
  const svg = (vb, dentro, mais) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${vb}" aria-hidden="true" ${mais || ''}>${dentro}</svg>`;
  const pol = (n, r, a0, cx, cy) => Array.from({ length: n }, (_, i) => { const a = a0 + i * 2 * Math.PI / n; return [cx + r * Math.cos(a), cy + r * Math.sin(a)]; });
  const f1 = x => (+x).toFixed(1);

  // ------------------------------ os selos dos povos (100 × 100, na cor de quem os usa) ------------------------------
  const folha = (x, y, a, c, l) => `<path transform="translate(${f1(x)} ${f1(y)}) rotate(${f1(a)})" d="M0 0C${f1(c * .3)} ${f1(-l)} ${f1(c * .75)} ${f1(-l)} ${c} 0C${f1(c * .75)} ${f1(l)} ${f1(c * .3)} ${f1(l)} 0 0Z"/>`;
  const louro = () => {                                       // dois ramos que sobem de um laço, as folhas aos pares
    let s = '';
    for (const l of [-1, 1]) for (let i = 0; i < 8; i++) {
      const a = (100 - i * 20.5) * Math.PI / 180, x = 50 + l * 37 * Math.cos(a) * -1, y = 50 + 37 * Math.sin(a), t = l > 0 ? 180 - (190 - i * 20.5) : 190 - i * 20.5;
      s += folha(x, y, t + 180 + l * 24, 17 - i * .6, 4.6) + folha(x, y, t + 180 - l * 34, 14 - i * .6, 3.8);
    }
    return s + '<path d="M50 84 41 95 46 86 50 88 54 86 59 95Z"/>';
  };
  const SELOS = {
    louro: louro(), romano: louro() + '<path d="M34 68H66V63H61V41H66V36H34V41H39V63H34ZM44 41H47.6V63H44ZM52.4 41H56V63H52.4ZM32 33 50 22 68 33Z" fill-rule="evenodd"/>',
    grego: '<path fill-rule="evenodd" d="M36 8H64V14H60C60 22 62 26 68 31 78 39 80 47 78 56 75 70 64 78 58 84V88H66V94H34V88H42V84C36 78 25 70 22 56 20 47 22 39 32 31 38 26 40 22 40 14H36ZM27 ' +
      '44V56.5H73V44ZM30 53.5V47H42V53.5H38.5V50.4H33.5V53.5ZM45 53.5V47H57V53.5H53.5V50.4H48.5V53.5ZM60 53.5V47H70V53.5H66.5V50.4H63.5V53.5Z"/><path d="M37 20C22 16 16 28 26 38M63 20C78 16 84 28 74 ' +
        '38" fill="none" stroke="currentColor" stroke-width="4"/>',
    egipcio: '<path d="M6 42C24 24 70 22 95 40 84 36 78 38 72 42 60 56 34 58 18 46 14 44 10 43 6 42ZM21 42C34 50 56 49 66 40 52 31 34 32 21 42Z" fill-rule="evenodd"/><circle cx="45" cy="40" ' +
      'r="8.6"/><path d="M5 30C28 12 70 10 94 27 70 18 32 20 5 30ZM37 53 34 82 42 82C42 72 43 62 45 54ZM48 54C50 74 62 84 76 82 86 80 87 67 78 66 72 66 71 73 76 74 68 80 57 70 56 53Z"/>',
    // (um navio comprido de vela listrada: nenhum nó de três voltas, que hoje quer dizer outras coisas)
    nordico: '<path fill-rule="evenodd" d="M25 18C38 23 62 23 75 18 71 31 71 41 75 53 62 48 38 48 25 53 29 41 29 31 25 18ZM35 22.3C37.6 32 37.6 38 35 47.8L41.6 46.8C43.6 38 43.6 32 41.6 23.3Z' +
      'M58.4 23.3C56.4 32 56.4 38 58.4 46.8L65 47.8C62.4 38 62.4 32 65 22.3Z"/><path d="M48 9H52V64H48Z"/><path fill-rule="evenodd" d="M9 63H91C87 76 77 84 62 84H38C23 84 13 76 9 63ZM25.6 72.5A4.6 4.6 0 1 0 34.8 72.5 ' +
      '4.6 4.6 0 1 0 25.6 72.5ZM45.4 73.5A4.6 4.6 0 1 0 54.6 73.5 4.6 4.6 0 1 0 45.4 73.5ZM65.2 72.5A4.6 4.6 0 1 0 74.4 72.5 4.6 4.6 0 1 0 65.2 72.5Z"/><path d="M12 66C3 56 3 42 9 35 14 30 21 34 19 39 17.6 42 13.6 ' +
      '41 13.8 38M88 66C97 56 97 42 91 35 86 30 79 34 81 39 82.4 42 86.4 41 86.2 38" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round"/>',
    asteca: `<path fill-rule="evenodd" d="M50 21A29 29 0 1 0 50 79 29 29 0 1 0 50 21ZM50 28A22 22 0 1 1 50 72 22 22 0 1 1 50 28Z"/>${pol(8, 46, -Math.PI / 2, 50, 50).map(([x, y], i) => {
      const a = -Math.PI / 2 + i * Math.PI / 4; return `<path d="M${f1(x)} ${f1(y)}L${f1(50 + 32 * Math.cos(a - .24))} ${f1(50 + 32 * Math.sin(a - .24))}L${f1(50 + 32 * Math.cos(a + .24))} ${
      f1(50 + 32 * Math.sin(a + .24))}Z"/>`; }).join('')}<path d="M37 41H46V47H37ZM54 41H63V47H54ZM45 50H55L53 55H47ZM39 58H61V61C58 67 55 68 53.5 72H46.5C45 68 42 67 39 61Z"/>${pol(8, 41,
      -Math.PI / 2 + Math.PI / 8, 50, 50).map(([x, y]) => `<circle cx="${f1(x)}" cy="${f1(y)}" r="3.4"/>`).join('')}`,
    classico: `<path d="M8 90V76H20V63H31V51H40V41H60V51H69V63H80V76H92V90H57V60H43V90Z"/><path d="M46 90 47.5 63H52.5L54 90Z" opacity=".75"/><path d="${pol(16, 1, -Math.PI / 2, 0, 0).map(([x, y],
      i) => { const r = i % 2 ? 5.4 : 15; return (i ? 'L' : 'M') + f1(50 + x * r) + ' ' + f1(20 + y * r); }).join('')}Z"/>`,
    formigas: '<ellipse cx="50" cy="73" rx="15" ry="19"/><ellipse cx="50" cy="46" rx="9" ry="11"/><path d="M50 14C59 14 62 21 61 28 60 34 55 37 50 37 45 37 40 34 39 28 38 21 41 14 50 14Z"/><g ' +
      'fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><path d="M44 16 38 6 29 5M56 16 62 6 71 5M42 41 27 34 19 20M58 41 73 34 81 20M41 47 23 48 11 ' +
        '57M59 47 77 48 89 57M43 53 29 62 21 84M57 53 71 62 79 84"/></g>',
  };
  A.selo = (povo, mais) => svg('0 0 100 100', SELOS[povo] || SELOS.classico, 'fill="currentColor" ' + (mais || ''));
  A.CORES = { romano: '#a3302e', grego: '#c8622c', egipcio: '#1f7f8c', nordico: '#4a6f96', asteca: '#2f8f5b', classico: '#3b4fa3', formigas: '#c98a22' };
  A.cor = povo => (T.Tabuleta && T.Tabuleta.cor && typeof T.Tabuleta.cor(povo) === 'string' ? T.Tabuleta.cor(povo) : A.CORES[povo]) || '#7a4a22';

  // ------------------------------ os sinais (24 × 24, de traço) ------------------------------
  const I = {
    voltar: '<path d="M14.5 5 7.5 12l7 7M8 12h11"/>', fechar: '<path d="M6 6l12 12M18 6 6 18"/>', adiante: '<path d="M9.5 5l7 7-7 7M16 12H5"/>',
    ajustes: '<circle cx="12" cy="12" r="3.2"/><path d="M12 2.8v3M12 18.2v3M2.8 12h3M18.2 12h3M5.5 5.5l2.1 2.1M16.4 16.4l2.1 2.1M18.5 5.5l-2.1 2.1M7.6 16.4l-2.1 2.1"/><circle cx="12" cy="12" r="6.4"/>',
    tabuletas: '<path d="M4.2 6.6 11 4.8l3.6 13.4-6.8 1.8zM13 5.2l6.4 1.1-2.3 13.4-2.6-.4"/><path d="M7.7 9.5l3-.8M8.5 12.4l3-.8"/>',
      baralho: '<rect x="7.4" y="4" width="11" height="15" rx="1.4"/><path d="M5 6.6v13.8h10.6M10.6 8h4.6M10.6 11h4.6"/>',
    mapa: '<path d="M3.5 6.2 9 4l6 2.4 5.5-2.2v13.6L15 20l-6-2.4-5.5 2.2zM9 4v13.6M15 6.4V20"/>', mesa: '<path d="M3 10h18M5 10l1.2 9M19 10l-1.2 9M8 6.8c0-1.4 1.4-1.4 1.4-3M12.4 6.8c0-1.4 1.4-1.4 1.4-3"/>',
    musica: '<path d="M9 17.5V5.5l10-2v12"/><circle cx="6.6" cy="17.6" r="2.5"/><circle cx="16.6" cy="15.6" r="2.5"/>',
      som: '<path d="M4 9.4v5.2h3.6L13 19V5L7.6 9.4zM16 9c1.6 1.6 1.6 4.4 0 6M18.6 6.6c3 3 3 7.8 0 10.8"/>',
    lapis: '<path d="M5 19l1-4L16.4 4.6l3 3L9 18zM14 7l3 3"/>', mais: '<path d="M12 5v14M5 12h14"/>', menos: '<path d="M5 12h14"/>',
      cadeado: '<path d="M6.5 11h11v8.5h-11zM8.8 11V8.2a3.2 3.2 0 0 1 6.4 0V11M12 14.2v2.2"/>', certo: '<path d="M5 12.6l4.6 4.8L19 6.8"/>',
      lixo: '<path d="M5 7h14M9.5 7V4.6h5V7M7 7l.8 12.6h8.4L17 7M10.4 10.4v6M13.6 10.4v6"/>',
    varinha: '<path d="M4.6 19.4 14 10M16.4 3.4l.9 2.7 2.7.9-2.7.9-.9 2.7-.9-2.7-2.7-.9 2.7-.9zM7.6 4.4l.5 1.6 1.6.5-1.6.5-.5 1.6-.5-1.6-1.6-.5 1.6-.5zM18.6 13.4l.5 1.6 1.6.5-1.6.5-.5 1.6-.5-1.6-1.6-.5 1.6-.5z"/>',
    pano: '<path d="M4 6c5-2.4 11-2.4 16 0-.8 3 .4 5-.4 8.4-.6 2.4-2 4.6-3.4 4-1.4-.5-1.2 1.6-3 1.6s-1.8-2-3.4-1.4C7 19.8 5 17 4.4 14 3.8 11 4.8 8.8 4 6zM8 8c.8 3 .4 5.4 1 8M12.4 7.4c-.4 3 .6 6 0 ' +
      '9M16.4 8c-.8 2.6 0 5-.8 7.6"/>',
    taca: '<path d="M7 4h10v4.6c0 3.4-2 5.4-5 5.4s-5-2-5-5.4zM12 14v4M8.4 20h7.2M9.6 18h4.8M7 5.6H4.2c0 3.2 1 4.8 3.4 5M17 5.6h2.8c0 3.2-1 4.8-3.4 5"/>',
      pergunta: '<path d="M8.6 9c0-2.2 1.4-3.6 3.5-3.6s3.5 1.3 3.5 3.2c0 2.6-3.4 2.9-3.4 5.6"/><circle cx="12.2" cy="17.8" r=".7" fill="currentColor"/>',
    arca: '<path d="M3.6 11h16.8v8.4H3.6zM3.6 11C3.6 7 6 5 9 5h6c3 0 5.4 2 5.4 6M10.4 11v3.4h3.2V11M7 5.4V11M17 5.4V11"/>',
      po: '<path d="M4 18.6c2.4-1 3.4-5 8-5s5.6 4 8 5zM12 4l.8 2.4 2.4.8-2.4.8L12 10.4l-.8-2.4-2.4-.8 2.4-.8zM6.2 9.6l.4 1.2 1.2.4-1.2.4-.4 1.2-.4-1.2-1.2-.4 1.2-.4zM18 9l.4 1.2 1.2.4-1.2.4L18 ' +
        '12.2l-.4-1.2-1.2-.4 1.2-.4z"/>',
    vidro: '<path d="M5 3h14v18H5zM12.4 3 10 8.6l3.6 2.8L11 16l2 5M13.6 11.4 19 9M10 8.6 5 10M11 16l-6 2.4"/>', dado: '<path d="M12 3.4 20 8v8.4L12 21l-8-4.6V8zM4 8l8 4.4L20 8M12 12.4V21"/>',
      chama: '<path d="M12.2 2.8c1 4 5.6 6.6 5.6 11.6a5.8 5.8 0 0 1-11.6.2c0-3.2 2-4.2 2.5-6.9 1.4 1 1.8 2 1.9 3.1 1.600-2 2-4.800 1.600-8zM12.200 13c.4 1.800 2 2.400 2 4.200a2.200 2.200 0 0 1-4.400 0c0-1.600 1.500-2 2.400-4.200z"/>',
      raio: '<path d="M13.4 3 6 13.2h5L9.8 21 18 10.4h-5.4z"/>', calma: '<path d="M3 9c3-3 5 3 8 0s5 3 10 0M3 15c3-3 5 3 8 0s5 3 10 0"/>',
    estrela: '<path d="M12 3.4l2.6 5.6 6 .7-4.5 4.1 1.2 6L12 16.8l-5.3 3 1.2-6L3.4 9.7l6-.7z"/>',
      caneca: '<path d="M5 8h11v11.4H5zM16 10.4h3.4v6H16M5 8c-.6-3 2.4-3 3-4 1.4-1 3.4-1 4.4.4 2-.6 4 .8 3.6 3.6M8.6 11v5.4M12.4 11v5.4"/>',
  };
  A.icone = (n, mais) => svg('0 0 24 24', I[n] || I.pergunta, 'fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" ' + (mais || ''));

  // ------------------------------ as coisas que se ganham ------------------------------
  // a arca vista de frente: a madeira é a tábua pintada (arte/telas/tabua.webp), as cintas são do metal dela
  const METAL = { madeira: ['#8f8073', '#3b322b', '#e6d8c6', '#5f544a'], bronze: ['#c47c44', '#5a2e14', '#ffd9ae', '#8f5227'], ouro: ['#e9b84e', '#7a4c12', '#fff6cf', '#b98328'] };
  let nArca = 0;
  A.arca = (tipo, mais) => {
    const [m, e, c, m2] = METAL[tipo] || METAL.madeira, n = 'arca' + (++nArca), u = x => 'url(#' + n + x + ')';
    const rebite = (x, y, r) => `<circle cx="${x}" cy="${y + .8}" r="${r}" fill="#000" opacity=".55"/><circle cx="${x}" cy="${y}" r="${r}" fill="${u('r')}"/>`;
    const cinta = x => `<path d="M${x} 46h12v41h-12z" fill="${u('m')}"/><path d="M${x} 46v41M${x + 12} 46v41" stroke="${e}" stroke-width=".9"/>${[53, 66, 79].map(y => rebite(x + 6, y, 1.9)).join('')}`;
    const aba = x => `<path d="M${x} 41V${x < 60 ? 11.6 : 11.6}q6-1.6 12 0V41z" fill="${u('t')}"/><path d="M${x} 41V11.4M${x + 12} 41V11.4" stroke="${e}" stroke-width=".9"/>${[19,
      31].map(y => rebite(x + 6, y, 1.7)).join('')}`;
    const lado = 'M9 46h102v41H9z', cima = 'M6 41C6 20 17 9 33 9h54c16 0 27 11 27 32z', escudo = 'M48 38.5h24v17.5c0 6-6 9.6-12 12.5-6-2.9-12-6.5-12-12.5z';
    return svg('0 0 120 96', `<defs><clipPath id="${n}a"><path d="${lado}"/></clipPath><clipPath id="${n}b"><path d="${cima}"/></clipPath>
      <linearGradient id="${n}m"><stop offset="0" stop-color="${m2}"/><stop offset=".22" stop-color="${c}"/><stop offset=".45" stop-color="${m}"/><stop offset="1" stop-color="${e}"/></linearGradient>
      <linearGradient id="${n}t" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${e}"/><stop offset=".3" stop-color="${c}"/><stop offset=".55" stop-color="${
        m}"/><stop offset="1" stop-color="${m2}"/></linearGradient>
      <linearGradient id="${n}h" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${c}"/><stop offset=".3" stop-color="${m}"/><stop offset="1" stop-color="${e}"/></linearGradient>
      <radialGradient id="${n}r" cx=".35" cy=".3"><stop offset="0" stop-color="#fff"/><stop offset=".3" stop-color="${c}"/><stop offset="1" stop-color="${e}"/></radialGradient>
      <linearGradient id="${
        n}s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a0b03" stop-opacity=".75"/><stop offset=".25" stop-color="#ffb866" stop-opacity=".3"/><stop offset=".55" stop-color="#ffb866"
          stop-opacity=".04"/><stop offset="1" stop-color="#0c0401" stop-opacity=".85"/></linearGradient>
      <linearGradient id="${
        n}d" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#ffd987"/><stop offset=".3" stop-color="#d98a34" stop-opacity=".75"/><stop offset="1" stop-color="#4a2410" stop-opacity=".2"/></linearGradient>
      <radialGradient id="${
        n}o"><stop offset="0" stop-color="#fffdf0"/><stop offset=".6" stop-color="#ffe9a8"/><stop offset="1" stop-color="#ffb84a" stop-opacity="0"/></radialGradient><linearGradient id="${
        n}l"><stop offset="0" stop-color="#0c0401" stop-opacity=".75"/><stop offset=".14" stop-color="#0c0401" stop-opacity="0"/><stop offset=".84" stop-color="#0c0401"
          stop-opacity="0"/><stop offset="1" stop-color="#0c0401" stop-opacity=".8"/></linearGradient></defs>
      <ellipse cx="60" cy="88" rx="57" ry="6.5" fill="#000" opacity=".5"/><g class="forro"><path d="M6 44C6 22 15 6 33 6h54c18 0 27 16 27 38z" fill="#241006"/><path d="M6 44C6 22 15 6 33 6h54c18 0 27 16 27 38z" fill="${
        u('d')}"/>
        <path d="M11 32h98M17 18h86" stroke="#0c0401" stroke-width="1.1"/><path d="M26 44V7.4M34 44V6M86 44V6M94 44V7.4" stroke="${
          e}" stroke-width="1.6"/><path d="M6 44C6 22 15 6 33 6h54c18 0 27 16 27 38" fill="none" stroke="${
          e}" stroke-width="5.4"/><path d="M6 44C6 22 15 6 33 6h54c18 0 27 16 27 38" fill="none" stroke="${u('t')}" stroke-width="3.6"/>
        <ellipse cx="60" cy="46" rx="50" ry="7.5" fill="${u('o')}"/></g><g clip-path="${
          u('a')}"><image href="arte/telas/tabua.webp" x="4" y="40" width="112" height="112" preserveAspectRatio="none"/><path d="${lado}" fill="${u('s')}"/><path d="${lado}" fill="${u('l')}"/>
        <path d="M9 59.6h102M9 73.4h102" stroke="#120702" stroke-width="1.3"/><path d="M9 60.8h102M9 74.6h102" stroke="#ffcf94" stroke-width=".5" opacity=".35"/></g>${cinta(24)}${cinta(84)}
      <path d="M7 81.5h106V88H7z" fill="${u('h')}"/><path d="M7 88h106" stroke="${e}"/>${[14, 45, 75, 106].map(x => rebite(x, 84.7, 1.5)).join('')}
      <g class="tampa"><g clip-path="${u('b')}"><image href="arte/telas/tabua.webp" x="-6" y="-60" width="132" height="132" preserveAspectRatio="none"/><path d="${cima}" fill="${u('s')}"/><path d="${
        cima}" fill="${u('l')}"/><path d="M8 29q52-3 104 0M15 18q45-3 90 0" stroke="#120702" stroke-width="1.2" fill="none"/><path d="M8 30.2q52-3 104 0M15 19.2q45-3 90 0" stroke="#ffcf94"
          stroke-width=".5" opacity=".35" fill="none"/></g>
        ${aba(24)}${aba(84)}<path d="${cima}" fill="none" stroke="${e}" stroke-width="5"/><path d="${cima}" fill="none" stroke="${u('t')}" stroke-width="3.4"/><path d="M4.5 38h111v7.5h-111z" fill="${
          u('h')}"/><path d="M4.5 45.5h111" stroke="#0c0401" stroke-width="1.2"/>${[12, 42, 78, 108].map(x => rebite(x, 41.6, 1.6)).join('')}<path d="${
          escudo}" transform="translate(0 1.4)" fill="#000" opacity=".5"/><path d="${escudo}" fill="${u('h')}" stroke="${
          e}" stroke-width="1"/><path d="M50.4 41h19.2v14.6c0 4.4-4.6 7.4-9.6 9.8-5-2.4-9.6-5.4-9.6-9.8z" fill="none" stroke="${
          c}" stroke-width=".7" opacity=".8"/><circle cx="60" cy="48.6" r="3.7" fill="#120702"/><path d="M58.5 49.5h3l1.5 8h-6z" fill="#120702"/></g>`, mais);
  };
  // a caixa de um povo: a pilha das vinte amarrada com um cordão e o selo de cera
  A.caixa = povo => `<span class="caixa-povo" style="--cor:${A.cor(povo)}"><i></i><i></i><i></i><b>${A.selo(povo)}</b></span>`;
  A.louro = povo => `<span class="louro" style="--cor:${A.cor(povo)}">${A.selo('louro')}<b>${A.selo(povo)}</b></span>`;

  // ------------------------------ os rostos ------------------------------
  const temGente = c => !!(T.ARTE && T.ARTE.gente && T.ARTE.gente[c]);
  A.temRosto = (povo, k) => temGente(povo + '.' + k);
  // o de dentro do medalhão: a pintura ou, enquanto não há, o selo do povo
  A.cara = (povo, k) => `<span class="cara" style="--cor:${A.cor(povo)}">${k && temGente(povo + '.' + k) ? `<img alt="" src="arte/gente/${povo}/${k}.webp" draggable="false">` : A.selo(povo)}</span>`;
  A.medalhao = (povo, k, o) => { o = o || {}; return `<span class="medalhao ${o.classe || ''}" style="--t:${o.t || 84}px;${o.estilo || ''}">${A.cara(povo, k)}${o.mais || ''}</span>`; };

  // ------------------------------ a tabuleta pequena (Álbum, baralho, prêmios) ------------------------------
  // a de verdade vem do T.Tabuleta.face; sem ele (ou se ele quebrar), a daqui, no mesmo desenho do contrato §4
  const imgs = {};
  const imagem = src => imgs[src] || (imgs[src] = T.figura(src).then(s => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.onerror = () => r(null); i.src = s; }), () => null));
  const FILETE = { comum: '#8a6a48', incomum: '#c98650', rara: '#cfd6dc', lendaria: '#eebc4f', unica: '#ffcf6a' };
  A.FILETE = FILETE;
  const seloImg = (povo, cor) => imagem('data:image/svg+xml,' + encodeURIComponent(A.selo(povo, 'width="200" height="200"').replace(/currentColor/g, cor)));
  const daqui = async (id, w, o) => {
    const c = T.carta(id), cv = document.createElement('canvas'), k = w / 1000; cv.width = w; cv.height = Math.round(w * 1.4); const g = cv.getContext('2d'); g.scale(k, k);
    const cor = A.cor(c.povo), arte = T.ARTE && T.ARTE.cartas && T.ARTE.cartas[id] ? await imagem('arte/cartas/' + c.povo + '/' + c.k + '.webp') : null, rr = (x, y, a, b, r) => { g.beginPath();
      g.roundRect(x, y, a, b, r); };
    rr(0, 0, 1000, 1400, 60); let l = g.createLinearGradient(0, 0, 1000, 1400); l.addColorStop(0, '#5a3b24'); l.addColorStop(.5, '#3a2415'); l.addColorStop(1, '#23140b'); g.fillStyle = l; g.fill(); g.save(); g.clip();
    g.globalAlpha = .06; g.fillStyle = '#ffdca0'; for (let i = 0; i < 40; i++) g.fillRect(0, (i * 137) % 1400, 1000, 2 + i % 5); g.globalAlpha = 1; g.restore();
    rr(24, 24, 952, 1352, 44); g.lineWidth = 12; g.strokeStyle = o.ouro ? '#ffd873' : FILETE[c.rar]; g.stroke(); rr(46, 46, 908, 1308, 34); g.lineWidth = 3; g.globalAlpha = .6; g.stroke(); g.globalAlpha = 1;
    g.save(); rr(60, 60, 880, 990, 24); g.clip();
    if (arte) g.drawImage(arte, 60, 60, 880, 990); else {
      l = g.createRadialGradient(500, 480, 60, 500, 560, 760); l.addColorStop(0, cor); l.addColorStop(1, '#170b06'); g.fillStyle = l; g.fillRect(60, 60, 880, 990);
        const s = await seloImg(c.povo, '#ffe7b8'); if (s) { g.globalAlpha = .85; g.drawImage(s, 250, 300, 500, 500); g.globalAlpha = 1; }
    }
    if (o.ouro) { l = g.createLinearGradient(60, 60, 940, 1050); l.addColorStop(0, 'rgba(255,214,110,.38)'); l.addColorStop(.45, 'rgba(255,180,60,.05)'); l.addColorStop(.6, 'rgba(255,236,170,.34)');
      l.addColorStop(1, 'rgba(180,110,20,.3)'); g.globalCompositeOperation = 'overlay'; g.fillStyle = l; g.fillRect(60, 60, 880, 990); g.globalCompositeOperation = 'source-over'; }
    g.restore(); g.textAlign = 'center'; g.textBaseline = 'middle'; let t = 92; const L = "Cinzel, Georgia, serif"; do { g.font = '700 ' + t + 'px ' + L; t -= 4; } while (g.measureText(c.nome).width > 850 && t > 40);
    g.fillStyle = '#ffeecb'; g.shadowColor = '#000'; g.shadowBlur = 8; g.fillText(c.nome, 500, 1122); g.shadowBlur = 0;
    const pw = T.Regra && T.Regra.PODERES && T.Regra.PODERES[c.p]; if (c.p) { g.font = '600 74px Alegreya, Georgia, serif'; g.fillStyle = '#e4c48c';
      g.fillText((pw && pw.palavra || c.p[0].toUpperCase() + c.p.slice(1)) + (c.n ? ' ' + c.n : ''), 500, 1255); }
    g.beginPath(); g.arc(125, 135, 108, 0, 7); l = g.createRadialGradient(95, 95, 10, 125, 135, 110); l.addColorStop(0, '#ffe9b0'); l.addColorStop(.6, '#c08a38'); l.addColorStop(1, '#6b4315');
      g.fillStyle = l; g.fill(); g.lineWidth = 8; g.strokeStyle = '#2c1606'; g.stroke();
    g.font = '800 150px ' + L; g.fillStyle = '#2c1606'; g.fillText(String(c.f + (o.ouro ? 1 : 0)), 125, 144); return cv;
  };
  const guard = new Map();                                    // as últimas 90 caras já feitas, para o Álbum voltar na hora
  let emVoo = 0; const espera = [];
  const vez = () => emVoo < 3 ? (emVoo++, Promise.resolve()) : new Promise(r => espera.push(r)), sai = () => { const r = espera.shift(); if (r) r(); else emVoo--; };
  A.face = async (id, w, o) => {
    o = o || {}; const ch = id + '|' + w + '|' + (o.ouro ? 1 : 0) + (o.nitida ? 'n' : ''); let cv = guard.get(ch); if (cv) { guard.delete(ch); guard.set(ch, cv); return cv; }
    // a pequena já vem fotografada (arte/mini, feitas por oficina/minis.js): o Álbum abre na hora
    if (!o.ouro && !o.nitida && w <= 256 && T.ARTE && T.ARTE.mini && T.CARTAS[id]) { const im = await imagem('arte/mini/' + id.replace('.', '/') + '.webp');
      if (im) { cv = document.createElement('canvas'); cv.width = w; cv.height = Math.round(w * 1.4); const g = cv.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(im, 0, 0, cv.width, cv.height);
        guard.set(ch, cv); if (guard.size > 90) guard.delete(guard.keys().next().value); return cv; } }
    await vez();
    try {
      if (T.Tabuleta && T.Tabuleta.face) { try { cv = await T.Tabuleta.face(id, w, { ouro: !!o.ouro }); } catch (e) { T.erro('telas.face', e); } }
      if (!cv) cv = await daqui(id, w, o);
    } finally { sai(); }
    guard.set(ch, cv); if (guard.size > 90) guard.delete(guard.keys().next().value); return cv;
  };
  // o vulto de uma que falta: o próprio mito talhado raso na madeira escura do povo dele, lido do mapa de altura da pintura (sem as cores, sem o nome)
  A.talha = async (id, w) => {
    const ch = 'v|' + id + '|' + w; let cv = guard.get(ch); if (cv) { guard.delete(ch); guard.set(ch, cv); return cv; } await vez();
    try {
      const p = T.carta(id).povo, im = await imagem('arte/telas/vultos-' + p + '.webp'), n0 = Object.keys(T.CARTAS).filter(x => x.startsWith(p + '.')).indexOf(id); if (!im) return null; const h = Math.round(w * 1.4), g = (cv = Object.assign(document.createElement('canvas'), { width: w, height: h })).getContext('2d', { willReadFrequently: true });
      g.imageSmoothingQuality = 'high'; const ch0 = Math.round(w * 1.125), y0 = Math.round(h * .07); g.drawImage(im, n0 % 8 * 200, (n0 >> 3) * 225, 200, 225, 0, y0, w, ch0); const I = g.getImageData(0, 0, w, h), a = I.data, z = new Float32Array(w * h), n = parseInt(A.cor(T.carta(id).povo).slice(1), 16),
        C = [n >> 16 & 255, n >> 8 & 255, n & 255].map((v, i) => v * .62 + [120, 78, 42][i] * .38), k = w / 220 * 1;
      for (let i = 0; i < z.length; i++) z[i] = a[i * 4 + 3] ? a[i * 4] / 255 : 0;
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x, e = z[x ? i - 1 : i], d = z[x < w - 1 ? i + 1 : i], c = z[y ? i - w : i], b = z[y < h - 1 ? i + w : i],
        some = Math.min(1, Math.max(0, (y0 + ch0 - y) / (h * .16))) * Math.min(1, Math.max(0, (y - y0) / (h * .05)) + .0), luz = Math.max(0, .30 + ((d - e) * 2.4 + (b - c) * 3.2) * k) * (.30 + .70 * z[i]) * some, br = Math.max(0, luz - .62) * .8;
        for (let q = 0; q < 3; q++) a[i * 4 + q] = Math.min(255, [15, 8, 4][q] + C[q] * Math.min(1.1, luz) + [255, 214, 150][q] * br); a[i * 4 + 3] = 255; }
      g.putImageData(I, 0, 0); guard.set(ch, cv); if (guard.size > 90) guard.delete(guard.keys().next().value); return cv;
    } finally { sai(); }
  };
  A.esquece = () => guard.clear();
  // põe a cara num elemento quando ele aparece na tela (o Álbum tem 179: só as que se veem)
  const vista = typeof IntersectionObserver === 'undefined' ? null : new IntersectionObserver(l => { for (const e of l) if (e.isIntersecting) { vista.unobserve(e.target); pinta(e.target); } }, { rootMargin: '240px' });
  const pinta = el => { const d = el._face; if (!d) return; (d.o.vulto ? A.talha(d.id, d.w) : A.face(d.id, d.w, d.o)).then(cv => { if (!cv || el._face !== d) return; const c = document.createElement('canvas'); c.width = cv.width;
    c.height = cv.height; c.getContext('2d').drawImage(cv, 0, 0); const v = el.querySelector('canvas'); if (v) v.remove(); el.append(c); el.classList.add('pronta'); }).catch(e => T.erro('telas.pinta', e)); };
  A.poe = (el, id, larg, o) => { const w = Math.round(larg * Math.min(o && o.nitida ? 3 : 2, (typeof devicePixelRatio === 'number' && devicePixelRatio) || 1)); el._face = { id, w: Math.max(64, w), o: o || {} };
    if (vista && !(o && o.ja)) vista.observe(el); else pinta(el); };
  // <span class="tab-peq" data-face="id" data-ouro data-w="96"> dentro de um html: um passe só liga todas
  A.liga = raiz => { for (const el of raiz.querySelectorAll('[data-poder]')) ligaPoder(el); for (const el of raiz.querySelectorAll('[data-face]')) if (!el._face) A.poe(el, el.dataset.face,
    +el.dataset.w || 96, { ouro: el.dataset.ouro === '1', nitida: el.dataset.nitida === '1', vulto: el.dataset.vulto === '1' }); };
  A.peq = (id, w, o) => { o = o || {}; const c = T.carta(id); return `<span class="tab-peq r-${c ? c.rar : 'comum'} ${o.classe || ''}" data-face="${id}" data-w="${w}" data-ouro="${o.ouro ? 1 :
    0}"${o.nitida ? ' data-nitida="1"' : ''} style="--w:${w}px;--cor:${c ? A.cor(c.povo) : '#5a3a22'}">${c ? A.selo(c.povo) : ''}</span>`; };   // (o selo guarda o lugar até a figura chegar)
  // o sinal de um poder: o do T.Tabuleta (os mesmos da tábua); sem ele, uma centelha
  A.poder = p => `<i class="sinal" data-poder="${p}">${A.icone('raio')}</i>`;
  const ligaPoder = el => { if (el._p || !(T.Tabuleta && T.Tabuleta.icone)) return; el._p = 1; T.tenta('telas.poder', () => { const c = T.Tabuleta.icone(el.dataset.poder, 56,
    getComputedStyle(el).color); if (c && c.nodeType) el.replaceChildren(c); }); };
  // o verso (a arca, os montes)
  A.verso = povo => T.ARTE && T.ARTE.versos && T.ARTE.versos[povo] ? `<img alt="" draggable="false" src="arte/versos/${povo}.webp">` : `<span class="verso-daqui" style="--cor:${A.cor(povo)}">${A.selo(povo)}</span>`;
})(typeof window !== 'undefined' ? (window.T = window.T || {}) : (globalThis.T = globalThis.T || {}));
