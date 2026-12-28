'use strict';
// Feito por arte/capa/corta.py: não se edita à mão. O que a abertura (js/abertura.js) sabe das suas fotografias (capa/larga, capa/alta: <povo>-dia.webp,
// <povo>-noite.webp): o tamanho de cada conjunto; de cada povo a hora das duas, os pés e o assento do trono, as cores da sala à noite (da abóbada ao
// chão) e as chamas — [x, y, raio, b braseiro | c candelabro | l lareira] —, tudo na fração da fotografia (x da largura, y da altura; o raio, da altura).
window.G = window.G || {}; // (it runs before all the others)
G.CAPA = {"larga":[1920, 1080],"alta":[608, 1080],"povos":{
  "grego": {"dia":7,"noite":21.6,"trono":[0.5,0.6635],"cor":["#3b291d","#5a3826","#543122","#633924","#745336","#4e341f","#57351e"],"fogo":[[0.4249,0.5427,0.0115,"c"],[0.576,0.5427,0.0115,"c"],[0.1873,0.6155,0.0602,"b"],[0.8127,0.6155,0.0602,"b"]]},
  "egipcio": {"dia":5,"noite":21.6,"trono":[0.5,0.6635],"cor":["#1f1613","#221a18","#4d3722","#443825","#5f4326","#68492e","#563d29"],"fogo":[[0.1873,0.6155,0.0602,"b"],[0.8127,0.6155,0.0602,"b"]]},
  "romano": {"dia":10,"noite":21.5,"trono":[0.5,0.6635],"cor":["#382318","#301a13","#513827","#593c25","#523928","#553a27","#563c29"],"fogo":[[0.3986,0.5798,0.0116,"c"],[0.6023,0.5798,0.0116,"c"],[0.1873,0.6155,0.0602,"b"],[0.8127,0.6155,0.0602,"b"]]},
  "asteca": {"dia":10,"noite":21.5,"trono":[0.5,0.6635],"cor":["#412a1a","#513722","#3b2718","#532f1d","#5d3b22","#704720","#633c1b"],"fogo":[[0.4249,0.5427,0.0115,"c"],[0.576,0.5427,0.0115,"c"],[0.1873,0.6155,0.0602,"b"],[0.8127,0.6155,0.0602,"b"]]},
  "nordico": {"dia":16,"noite":21.5,"trono":[0.5,0.622],"cor":["#6a3b1b","#88491a","#60341c","#63381e","#7a4624","#7c512c","#5d3e26"],"fogo":[[0.4247,0.503,0.0115,"c"],[0.5753,0.503,0.0115,"c"],[0.19,0.575,0.0597,"b"],[0.81,0.575,0.0597,"b"],[0.5,0.7613,0.1206,"l"]]},
  "classico": {"dia":10,"noite":21.5,"trono":[0.5,0.6635],"cor":["#3c221c","#5c412e","#785032","#724c2b","#8b6039","#a97042","#7e5037"],"fogo":[[0.425,0.5427,0.0115,"c"],[0.5759,0.5427,0.0115,"c"],[0.1873,0.6155,0.0602,"b"],[0.8127,0.6155,0.0602,"b"],[0.5,0.8063,0.1556,"l"]]}
}};
