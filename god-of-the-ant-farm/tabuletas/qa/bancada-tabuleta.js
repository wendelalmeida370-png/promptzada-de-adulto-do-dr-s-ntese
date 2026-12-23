'use strict';
// a bancada: ?ver=mesa&povo=romano · ver=raras · ver=quebra (as provas chamam B.* à mão)
(function (T) {
  const p = new URLSearchParams(location.search), B = window.B = {};
  const DE = { romano: ['jupiter', 'marte', 'minerva', 'romulo', 'legionario', 'netuno', 'lupa'] };
  B.pronta = (async () => {
    await T.Cena.abre(document.getElementById('c')); if (p.get('prova') != null) T.Cena.manual = true;
    await (B[p.get('ver') || 'mesa'] || B.mesa)(p.get('povo') || 'romano'); T.Cena.manual || T.Cena.liga();
  })();
  B.mesa = async povo => {
    const ids = T.CARTAS_IDS.filter(i => i.startsWith(povo + '.')), M = T.Cena.marcas(); await T.Cena.lugar(povo); await T.Cena.camara('mesa', 0); B.mao = [];
    const q = (DE[povo] || []).map(k => povo + '.' + k).concat(ids).slice(0, 7);
    for (let i = 0; i < 5; i++) { const t = T.Tabuleta.nova(q[i]), a = (i - 2) * .13; t.obj.position.set((i - 2) * .62, M.mao.y - Math.abs(i - 2) * .05, M.mao.z + i * .02); t.obj.rotation.set(-.95, 0, -a, 'XYZ'); t.obj.scale.setScalar(.85); T.Cena.cena.add(t.obj); B.mao.push(t); }
    B.a = T.Tabuleta.nova(q[5]); B.b = T.Tabuleta.nova(q[6]); for (const [t, m] of [[B.a, M.minha], [B.b, M.dela]]) { t.obj.position.copy(m); t.obj.position.y += .045; t.obj.rotation.x = -Math.PI / 2; T.Cena.cena.add(t.obj); }
  };
})(window.T);
