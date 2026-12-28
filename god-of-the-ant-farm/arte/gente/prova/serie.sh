#!/bin/bash
# serie.sh ESTUDIO MESA SAIDA [PARTE…] — as fotografias da junção, todas, por um comando só: os pacotes da MESA, as partes desta pasta, num estúdio aberto.
#   PARTE: rosto contra par longe olhos cabelo pisca sorriso fogo retrato filme custo (sem nenhuma, todas, nesta ordem). O registro de cada pedido fica em SAIDA/<tag>.txt.
E=$1; M=$2; S=$3; shift 3; A=$(cd "$(dirname "$0")" && pwd); PY=${PY:-python3}; mkdir -p "$S"; mau=0
# (a request waits its turn for a browser on the machine, sometimes half an hour: each part goes whole, in one; with JUNTO=1 all the parts asked for go in one)
L=; foto() { L="$L${L:+ // }$2 tag=$1"; }; vai() { [ -n "$JUNTO" ] && [ -z "$1" ] && return; [ -z "$L" ] || bash "$A/junta.sh" "$E" "$M" "$S" "$L" || mau=1; L=; }
R="w=700 h=900 vida=olha:camera"; tem() { [ -z "$P" ] && return 0; case " $P " in *" $1 "*) return 0;; esac; return 1; }; P="$*"
# (a studio just opened gives the first grey picture black: one small photograph of the street first wakes it)
foto acorda "fundo=rua hora=15.5 cams=par@0,3 w=200 h=160 folha=0"
if tem rosto; then for h in 3 9.5 15.5; do foto rosto-cinza-$h "fundo=cinza hora=$h cams=pai@32,0.95;filha@-32,0.95 $R"; done; foto rosto-salao-pai "fundo=salao hora=21.5 gira=60 cams=pai@34,0.95 $R"; foto rosto-salao-filha "fundo=salao hora=21.5 gira=100 cams=filha@-30,0.95 $R"; foto rosto-rua "fundo=rua hora=15.5 cams=pai@32,0.95;filha@-32,0.95 $R"; vai; fi
if tem contra; then for q in pai filha; do foto contra-$q "fundo=cinza hora=9.5 gira=180 quem=$q cams=$q@-90,0.95,25,0.03;$q@90,0.95,25,0.03 w=640 h=720 vida=olha:frente"; done; vai; fi
# (the pair before the throne: near and wide, low and level, so that the throne stands whole between the two profiles and each has the calm wall behind it; the brazier twenty-five degrees off the lens and out of the picture, so that each face has its fire; and no frame goes under the cord, where the two still end. The frame stands: a wide one takes in the golden lion on the left of the throne, and it shouts. Who looks at the other turns the body too, or the iris goes into the corner of the eye)
D="fundo=salao hora=21.5 lugar=-2.30,-0.90 gira=-33.4"; T="cams=par@2,1.3,43.5,-0.114,-0.016"; O="encara=30 vida=olha:outro+vira:0.5"
if tem par; then foto par-salao "$D $T w=860 h=1100 $O"; foto par-rua "fundo=rua hora=14 cams=par@0,2.4,26,-0.10 w=1000 h=900 $O"; vai; fi
if tem longe; then foto longe "fundo=rua hora=14 hoje=1 cams=par@0,3.4,18.8,-0.145 w=1680 h=700 $O"; foto longe12 "fundo=rua hora=14 hoje=1 cams=par@0,12,6.8,0.02 w=1400 h=400 $O"
  foto nivel1 "fundo=rua hora=14 nivel=1 hoje=1 cams=par@0,4,16,-0.12 w=1400 h=600 $O"; foto nivel2 "fundo=rua hora=14 nivel=2 hoje=1 cams=par@0,12,6.8,0.02 w=1400 h=400 $O"; vai; fi
if tem olhos; then foto olhos "fundo=cinza hora=9.5 cams=pai@12,0.35;filha@-12,0.35 w=900 h=560 vida=olha:camera"; foto olhos-salao "fundo=salao hora=21.5 gira=80 cams=pai@12,0.35;filha@-12,0.35 w=900 h=560 vida=olha:camera"; vai; fi
if tem cabelo; then foto cabelo "fundo=rua hora=14 cams=filha@180,0.8;filha@150,0.6,30,-0.05;filha@-94,0.5;pai@20,0.7,30,0.08,0.95;pai@180,0.8 w=640 h=720 vida=olha:frente"; vai; fi
if tem pisca; then foto pisca "fundo=cinza hora=9.5 cams=filha@-15,0.35|pisca:0.5;filha@-15,0.35|pisca:1;pai@15,0.35|pisca:0.5;pai@15,0.35|pisca:1 w=700 h=480"; vai; fi
if tem sorriso; then foto sorriso "fundo=cinza hora=9.5 cams=pai@25,0.7|olha:camera+sorriso:0.4;filha@-25,0.7|olha:camera+sorriso:0.4 w=640 h=760"; vai; fi
if tem fogo; then foto fogo "fundo=salao hora=21.5 gira=82 encara=30 cams=par@-3,1.3,34,-0.02 w=1100 h=800 ss=2 vida=olha:outro+vira:0.55+pai.sorriso:0.2+filha.sorriso:0.3"; foto fogo-olha "fundo=salao hora=21.5 gira=82 encara=30 cams=par@-3,1.3,34,-0.03 ss=2 w=1280 h=1000 vida=pai.olha:outro+pai.vira:0.55+filha.olha:camera+filha.sorriso:0.2"; vai; fi
if tem retrato; then foto retrato-pai "fundo=salao hora=21.5 gira=60 cams=pai@34,0.95,30,-0.02 ss=2 w=1000 h=1280 vida=olha:camera"; foto retrato-filha "fundo=salao hora=21.5 gira=100 cams=filha@-30,0.95,30,-0.02 ss=2 w=1000 h=1280 vida=olha:camera"; foto retrato-par "$D $T ss=2 w=1000 h=1280 $O"; vai; fi
# (the film: seconds 4 to 14 of the scene, twelve pictures a second, forty to a request, and the pictures put in order: the pair before the throne, come alive)
if tem filme; then for k in 0 1 2; do c=$($PY -c "print(';'.join('${T#cams=},%.4f' % (4 + ($k * 40 + i) / 12) for i in range(40)))"); foto filme$k "$D encara=30 cams=$c w=560 h=716 folha=0"; done; vai; fi
if tem custo; then foto custo "fundo=rua hora=14 cams=par@0,2.4 w=1000 h=800 mede=1 vida=olha:outro"; vai; fi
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
