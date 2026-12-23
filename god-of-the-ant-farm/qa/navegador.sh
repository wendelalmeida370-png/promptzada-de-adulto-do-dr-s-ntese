#!/bin/bash
# navegador.sh comando... — roda um teste que abre o navegador (o 3D por software usa 1–2 núcleos) só quando há vaga:
# no máximo VAGAS (2) navegadores ao mesmo tempo na máquina, para que várias pessoas/agentes testando juntos não a afoguem.
# Ex.: bash qa/navegador.sh node qa/encarna.js /tmp/fotos
# Por ordem de chegada (T-2533): cada um tira a sua senha, e o mais antigo da fila entra na primeira vaga que abre; os outros só numa vaga
# que ficou livre duas olhadas seguidas (a que o mais antigo não quis: outra árvore, outro VAGAS). Antes entrava quem acordasse na hora certa.
# (e com paciência para a página abrir, na máquina cheia: T-2537)
export NODE_OPTIONS="${NODE_OPTIONS:+$NODE_OPTIONS }--require $(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/navegador-espera.js"
VAGAS=${VAGAS:-2}; TRAVA=/tmp/gotaf-navegador; F=$TRAVA-fila; mkdir -p "$F"
exec 8>"$F/.conta.lock"; flock 8; n=$(( $(cat "$F/.conta" 2>/dev/null || echo 0) + 1 )); echo "$n" > "$F/.conta"; flock -u 8; exec 8>&-
T="$F/$(printf %09d "$n").$$"; : > "$T"; trap 'rm -f "$T"' EXIT; declare -A LIVRE
while true; do
  antes=0; for t in "$F"/[0-9]*; do [ "$t" = "$T" ] && break; if kill -0 "${t##*.}" 2>/dev/null; then antes=$((antes + 1)); else rm -f "$t"; fi; done
  for i in $(seq 1 "$VAGAS"); do
    exec 9>"$TRAVA-$i.lock"
    if flock -n 9; then
      if [ "$antes" -eq 0 ] || [ "${LIVRE[$i]:-0}" -ge 1 ]; then rm -f "$T"; "$@"; s=$?; flock -u 9; exit $s; fi
      LIVRE[$i]=1; flock -u 9
    else LIVRE[$i]=0; fi
  done
  sleep 6
done
