#!/bin/bash
# junta.sh ESTUDIO MESA SAIDA "PEDIDO" — uma fotografia com as seis matérias: os pacotes da MESA, as partes desta pasta, na ordem que elas pedem.
#   (quem escreve a vida registra-se antes do olho e dos fios; a pele-malha antes da pele. O pedido é o do foto.js)
E=$1; M=$2; S=$3; T=$4; A=$(cd "$(dirname "$0")" && pwd)
exec node "$A/foto.js" "$E" "$S" "$T" $M/pele-pai.js $M/pele-filha.js $M/formas-pai.js $M/formas-filha.js $A/pele-malha.js $M/pele-fig-pai.js $M/pele-fig-filha.js $M/pele-poro.js $A/pele.js \
  $A/vida.js $M/fios-album.js $M/fios-pai.js $M/fios-filha.js $A/fios.js $M/pano-pai.js $M/pano-filha.js $A/pano.js $M/olho-pai.js $M/olho-filha.js $A/olho.js
