'use strict';
// (primeira versão: só as portas; os modelos chegam a seguir)
(function (T) {
  const O = T.Oferendas = {};
  O.CHAVES = ['anfora', 'pao', 'lamparina', 'flauta', 'cesta', 'espelho', 'touro', 'elmo', 'mascara', 'lira', 'colar', 'taca', 'manto', 'barco', 'arca', 'coroa', 'fogo', 'trono'];
  O.nova = chave => { const g = new THREE.Group(); const m = new THREE.Mesh(new THREE.SphereGeometry(.2, 16, 12), new THREE.MeshStandardMaterial({ color: 0xc89b4a, roughness: .5 })); m.position.y = .2; m.castShadow = true; g.add(m); g.name = 'oferenda:' + chave; return g; };
  O.icone = (chave, lado) => { const c = document.createElement('canvas'); c.width = c.height = lado || 96; const x = c.getContext('2d'); x.fillStyle = '#c89b4a'; x.arc(c.width / 2, c.height / 2, c.width * .34, 0, 7); x.fill(); return c; };
})(window.T = window.T || {});
