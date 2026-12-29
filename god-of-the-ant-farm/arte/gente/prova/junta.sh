#!/bin/bash
# junta.sh ESTUDIO MESA SAIDA "PEDIDO" — uma fotografia com todas as matérias: os pacotes que houver na MESA (uma pasta, ou várias separadas por «:», a de trás por cima da da frente) e as partes desta pasta.
#   (um pacote são só dados: a ordem deles não conta. As partes, sim: a pele-malha antes da pele, e quem escreve a vida antes do olho e dos fios. A ordem está no prova.json («partes»); uma parte nova nesta pasta entra sozinha, no fim. O pedido é o do foto.js)
E=$1; S=$3; T=$4; A=$(cd "$(dirname "$0")" && pwd); P=(); N=$(node -p "require('$A/prova.json').partes.join(' ')") || exit 1
IFS=: read -ra MS <<< "$2"; for m in "${MS[@]}"; do for f in "$m"/*.js; do [ -f "$f" ] && P+=("$f"); done; done
for n in $N; do [ -f "$A/$n.js" ] && P+=("$A/$n.js"); done
for f in "$A"/*.js; do case " palco luz foto barro $N " in *" $(basename "$f" .js) "*) continue;; esac; grep -q 'GP\.parte(' "$f" && P+=("$f"); done
exec node "$A/foto.js" "$E" "$S" "$T" "${P[@]}"
