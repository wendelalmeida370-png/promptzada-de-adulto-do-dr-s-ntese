'use strict';
// ============================================================
//  mapa-classico: a planta de uma cidade desenhada à maneira de as primeiras cidades (planos/mapa.md §4.2).
//  Um desenho por função, no quadro do lote; a caneta, o quadro e os desenhos comuns — o que
//  falta aqui — são do js/mapa-planta.js. Só dos dados: não lê o mundo, não sorteia (c.H).
// ============================================================
(function (G) {
  const Mp = G.Mapa3D; if (!Mp || !Mp.mao) return;
  Mp.mao('classico', { tintas: {} });
})(window.G);
