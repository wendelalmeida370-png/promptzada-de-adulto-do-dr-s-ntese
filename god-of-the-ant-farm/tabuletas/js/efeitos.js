'use strict';
// (primeira versão: só as portas, com os tempos certos; os desenhos chegam a seguir)
(function (T) {
  const E = T.Efeitos = {};
  E.toca = (nome, o) => ({ contato: T.espera(350), fim: T.espera(1000), nome });
  E.poe = (nome, objeto, o) => () => { };
  E.limpa = () => { };
  E.prepara = () => Promise.resolve();
})(window.T = window.T || {});
