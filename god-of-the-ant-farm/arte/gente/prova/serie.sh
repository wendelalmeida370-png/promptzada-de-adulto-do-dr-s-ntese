#!/bin/bash
# serie.sh ESTUDIO MESA SAIDA [PARTE…] — as fotografias da junção, todas, por um comando só: os pacotes da MESA (uma pasta, ou várias com «:»), as partes desta pasta, num estúdio aberto.
#   PARTE: salao rua (os dois lugares: cada um sozinho e o par, a 0,95, 1,3, 2,4, 3,4 e 12 m, e o par por trás) volta (oito lados de cada lugar) provas (três lugares em que ninguém afinou nada) hoje (com a gente de hoje ao lado)
#          rosto contra olhos cabelo pisca sorriso (a matéria, no cinza) retrato (os grandes) filme custo. Sem nenhuma, todas, nesta ordem. O registro de cada pedido fica em SAIDA/<tag>.txt.
E=$1; M=$2; S=$3; shift 3; A=$(cd "$(dirname "$0")" && pwd); PY=${PY:-python3}; mkdir -p "$S"; mau=0
# (a request waits its turn for a browser on the machine, sometimes half an hour: each part goes whole, in one; with JUNTO=1 all the parts asked for go in one)
L=; foto() { L="$L${L:+ // }$2 tag=$1"; }; vai() { [ -n "$JUNTO" ] && [ -z "$1" ] && return; [ -z "$L" ] || bash "$A/junta.sh" "$E" "$M" "$S" "$L" || mau=1; L=; }
R="w=700 h=900 vida=olha:camera"; tem() { [ -z "$P" ] && return 0; case " $P " in *" $1 "*) return 0;; esac; return 1; }; P="$*"
# (a studio just opened gives the first grey picture black: one small photograph of the street first wakes it)
foto acorda "fundo=rua hora=15.5 cams=par@0,3 w=200 h=160 folha=0"
# THE TWO PLACES. The hall by night: before the west brazier of the nave, a pace from it, the fire on her side; behind the two the red of the south wall, between the bronze door and a column in the shade; the throne behind who looks.
# The street in the afternoon: at the west end of the palace's front, where the sun comes over the end of the town wall; behind them that wall, in the shade, darker than any face; the palace, its lion and its frieze out of the picture.
# In both the pair stands as the hands put it (palco.js, LUGAR), half turned from its light, and who looks stands on the other side of the noses, always on the same line: in the hall 26 degrees off the pair's own way (16 off hers, 36 off his), in the street 35 (44 and 26)
SALAO="fundo=salao hora=21.5 lugar=-2.15,0.4 gira=202"; RUA="fundo=rua hora=14 lugar=-8,20.5 gira=5"; O="vida=pai.olha:outro+filha.olha:camera"
# lugar NOME "PEDIDO" GRAU_DELA GRAU_DELE GRAU_DO_PAR LONGE(m, graus, alto de quem olha de mais longe) — the whole series of a place. (Twelve metres do not fit in the hall: from the farthest it lets one stand, as large as they would be from twelve)
lugar() { local n=$1 d=$2 f=$3 h=$4 p=$5 longe=$6; foto $n-rosto "$d cams=filha@$f,0.95,30,-0.02;pai@$h,0.95,30,-0.02 $R"; foto $n-busto "$d cams=filha@$f,1.3,36,-0.10;pai@$h,1.3,36,-0.10 $R"; foto $n-par "$d cams=par@$p,1.3,43.5,-0.05,0.0 w=860 h=1100 $O"
  foto $n-24 "$d cams=par@$p,2.4,47,-0.76;filha@$f,2.4,47,-0.76;pai@$h,2.4,47,-0.76 w=700 h=900 $O"; foto $n-34 "$d cams=par@$p,3.4,33.5,-0.76;filha@$f,3.4,33.5,-0.76;pai@$h,3.4,33.5,-0.76 w=700 h=900 $O"
  foto $n-longe "$d cams=par@$p,$longe;filha@$f,$longe;pai@$h,$longe w=900 h=560 $O"; foto $n-costas "$d cams=par@$((p + 180)),2.4,47,-0.76 w=700 h=900 $O"; }
if tem salao; then lugar salao "$SALAO" -16 -36 -26 5.0,24,-0.72; vai; fi
if tem rua; then lugar rua "$RUA" 44 26 35 12,10.2,-0.70; vai; fi
if tem volta; then V() { for a in 0 45 90 135 180 225 270 315; do printf '%spar@%s,%s' "$q" $a $1; q=';'; done; }; foto volta-salao "$SALAO cams=$(V 2.0,54,-0.76) w=380 h=520 $O"; foto volta-rua "$RUA cams=$(V 2.4,47,-0.76) w=380 h=520 $O"; vai; fi
# WHERE NOBODY TUNED ANYTHING: the long fire on the floor of a northern hall; a Roman house by its brazier; a square of the Greeks at noon and in the hour of gold. If a face falls apart in one of them, the rule of luz.js is wrong, not the place
if tem provas; then C="filha@-29,0.95,30,-0.02;pai@-29,0.95,30,-0.02;par@-20,1.3,43.5,-0.05,0.0"; D="filha@30,0.95,30,-0.02;pai@30,0.95,30,-0.02;par@25,1.3,43.5,-0.05,0.0;par@25,3.4,33.5,-0.76"
  foto prova-norte "povo=nordico fundo=salao hora=21.5 lugar=1.6,1.6 gira=200 cams=$C w=560 h=700 vida=olha:camera"; foto prova-casa "id=2164 sala=lar fundo=salao hora=21.5 lugar=0,0 cams=$C w=560 h=700 vida=olha:camera"
  foto prova-praca "povo=grego tipo=praca fundo=rua hora=8.64 cams=$D w=560 h=700 vida=olha:camera"; foto prova-ouro "povo=grego tipo=praca fundo=rua hora=16 cams=$D w=560 h=700 vida=olha:camera"; vai; fi
if tem hoje; then foto hoje34 "$RUA hoje=1 cams=par@35,3.4,18.8,-0.145 w=1680 h=700 $O"; foto hoje12 "$RUA hoje=1 cams=par@35,12,6.8,0.02 w=1400 h=400 $O"
  foto nivel1 "$RUA nivel=1 hoje=1 cams=par@35,4,16,-0.12 w=1400 h=600 $O"; foto nivel2 "$RUA nivel=2 hoje=1 cams=par@35,12,6.8,0.02 w=1400 h=400 $O"; vai; fi
if tem rosto; then for h in 3 9.5 15.5; do foto rosto-cinza-$h "fundo=cinza hora=$h cams=pai@32,0.95;filha@-32,0.95 $R"; done; vai; fi
if tem contra; then for q in pai filha; do foto contra-$q "fundo=cinza hora=9.5 gira=180 quem=$q cams=$q@-90,0.95,25,0.03;$q@90,0.95,25,0.03 w=640 h=720 vida=olha:frente"; done; vai; fi
if tem olhos; then foto olhos "fundo=cinza hora=9.5 cams=pai@12,0.35;filha@-12,0.35 w=900 h=560 vida=olha:camera"; foto olhos-salao "$SALAO cams=pai@-12,0.35;filha@-12,0.35 w=900 h=560 vida=olha:camera"; vai; fi
if tem cabelo; then foto cabelo "$RUA cams=filha@180,0.8;filha@150,0.6,30,-0.05;filha@-94,0.5;pai@20,0.7,30,0.08,0.95;pai@180,0.8 w=640 h=720 vida=olha:frente"; vai; fi
if tem pisca; then foto pisca "fundo=cinza hora=9.5 cams=filha@-15,0.35|pisca:0.5;filha@-15,0.35|pisca:1;pai@15,0.35|pisca:0.5;pai@15,0.35|pisca:1 w=700 h=480"; vai; fi
if tem sorriso; then foto sorriso "fundo=cinza hora=9.5 cams=pai@25,0.7|olha:camera+sorriso:0.4;filha@-25,0.7|olha:camera+sorriso:0.4 w=640 h=760"; vai; fi
if tem retrato; then for q in filha,-16,44 pai,-36,26; do IFS=, read -r n f r <<< "$q"; foto retrato-$n "$SALAO cams=$n@$f,0.95,30,-0.02 ss=2 w=1000 h=1280 vida=olha:camera"; foto retrato-$n-rua "$RUA cams=$n@$r,0.95,30,-0.02 ss=2 w=1000 h=1280 vida=olha:camera"; done
  foto retrato-par "$SALAO cams=par@-26,1.3,43.5,-0.05,0.0 ss=2 w=1000 h=1280 $O"; foto retrato-par-rua "$RUA cams=par@35,1.3,43.5,-0.05,0.0 ss=2 w=1000 h=1280 $O"; vai; fi
# (the film: seconds 4 to 14 of the scene, twelve pictures a second, forty to a request, and the pictures put in order: the pair by the fire, come alive)
if tem filme; then for k in 0 1 2; do c=$($PY -c "print(';'.join('par@-26,1.3,43.5,-0.05,0.0,%.4f' % (4 + ($k * 40 + i) / 12) for i in range(40)))"); foto filme$k "$SALAO cams=$c w=560 h=716 folha=0"; done; vai; fi
if tem custo; then foto custo "$RUA cams=par@35,2.4 w=1000 h=800 mede=1 vida=olha:outro"; vai; fi
vai ja
if tem filme; then $PY - "$S" <<'PYF' || mau=1
import sys, os, glob, re, subprocess, shutil
S = sys.argv[1]; L = sorted((f for f in glob.glob(S + '/filme[012]-*.png')), key=lambda f: float(re.search(r'_([\d.]+)\.png$', f)[1])); D = S + '/quadros'; os.makedirs(D, exist_ok=True)
for i, f in enumerate(L): shutil.move(f, '%s/%04d.png' % (D, i))
subprocess.run([shutil.which('ffmpeg') or __import__('imageio_ffmpeg').get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-framerate', '12', '-i', D + '/%04d.png', '-pix_fmt', 'yuv420p', '-crf', '18', S + '/vida.mp4'], check=True); print(len(L), 'quadros')
PYF
fi
if tem custo; then cat "$S/custo.txt"; fi
exit $mau
