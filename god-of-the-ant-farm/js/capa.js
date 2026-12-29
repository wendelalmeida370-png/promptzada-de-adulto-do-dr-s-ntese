'use strict';
// Feito por arte/capa/corta.py: não se edita à mão. O que a abertura (js/abertura.js) sabe das suas fotografias (capa/larga, capa/alta: <povo>-dia.webp,
// <povo>-noite.webp): o tamanho de cada conjunto; de cada povo a hora das duas, os pés e o assento do trono, as cores da sala à noite (da abóbada ao
// chão) e as chamas — [x, y, raio, b braseiro | c candelabro | l lareira] —, tudo na fração da fotografia (x da largura, y da altura; o raio, da altura).
window.G = window.G || {}; // (it runs before all the others)
G.CAPA = {"larga":[1920, 1080],"alta":[810, 1440],"povos":{
  "grego": {"dia":7,"noite":21.6,"trono":[0.5,0.6635],"cor":["#3b291d","#5a3826","#543122","#633924","#745336","#4e341f","#57351e"],"fogo":[[0.4249,0.5427,0.0115,"c"],[0.576,0.5427,0.0115,"c"],[0.1873,0.6155,0.0602,"b"],[0.8127,0.6155,0.0602,"b"]]},
  "egipcio": {"dia":5,"noite":21.6,"trono":[0.5,0.6635],"cor":["#1f1613","#221a18","#4d3722","#443825","#5f4326","#68492e","#563d29"],"fogo":[[0.1873,0.6155,0.0602,"b"],[0.8127,0.6155,0.0602,"b"]]},
  "romano": {"dia":3.1,"noite":21.6,"trono":[0.5,0.6635],"cor":["#392316","#311911","#513825","#5b3d23","#563a27","#573b25","#573c26"],"fogo":[[0.3986,0.5798,0.0116,"c"],[0.6023,0.5798,0.0116,"c"],[0.1873,0.6155,0.0602,"b"],[0.8127,0.6155,0.0602,"b"]]},
  "asteca": {"dia":5,"noite":21.6,"trono":[0.5,0.6635],"cor":["#4e311e","#5a3c23","#3a2618","#4f2c1b","#5e3b21","#724820","#693f1b"],"fogo":[[0.4249,0.5427,0.0115,"c"],[0.576,0.5427,0.0115,"c"],[0.1873,0.6155,0.0602,"b"],[0.8127,0.6155,0.0602,"b"]]},
  "nordico": {"dia":16,"noite":21.6,"trono":[0.5,0.622],"cor":["#753f18","#8b4a18","#60331a","#63371c","#69391e","#734c2a","#523420"],"fogo":[[0.4247,0.503,0.0115,"c"],[0.5753,0.503,0.0115,"c"],[0.19,0.575,0.0597,"b"],[0.81,0.575,0.0597,"b"],[0.5,0.7613,0.1206,"l"]]},
  "classico": {"dia":2,"noite":21.6,"trono":[0.5,0.6635],"cor":["#42231b","#5f422c","#724c30","#6b4829","#855c37","#a46c3e","#7e5036"],"fogo":[[0.425,0.5427,0.0115,"c"],[0.5759,0.5427,0.0115,"c"],[0.1873,0.6155,0.0602,"b"],[0.8127,0.6155,0.0602,"b"],[0.5,0.8063,0.1556,"l"]]}
}};
