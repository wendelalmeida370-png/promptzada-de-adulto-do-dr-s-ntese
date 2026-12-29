#!/bin/bash
# serie.sh ESTUDIO MESA SAIDA [PARTE…] — as fotografias da junção, todas, por um comando só: os pacotes da MESA (uma pasta, ou várias com «:»), as partes desta pasta, num estúdio aberto.
#   PARTE: salao rua (os dois lugares: cada um sozinho e o par, a 0,95, 1,3, 2,4, 3,4 e 12 m, e o par por trás) volta (oito lados de cada lugar) provas (seis lugares em que ninguém afinou nada) hoje (com a gente de hoje ao lado)
#          cinco (os cinco grandes, inteiros) rosto contra olhos cabelo pisca sorriso (a matéria, no cinza) retrato (os grandes) filme custo. Sem nenhuma, todas, nesta ordem. O registro de cada pedido fica em SAIDA/<tag>.txt.
E=$1; M=$2; S=$3; shift 3; A=$(cd "$(dirname "$0")" && pwd); PY=${PY:-python3}; mkdir -p "$S"; mau=0
# (a request waits its turn for a browser on the machine, sometimes half an hour: each part goes whole, in one; with JUNTO=1 all the parts asked for go in one)
# (MENOR=0.6 before the command: every picture six tenths as wide and as high, to look the whole series over)
menor() { [ -z "$MENOR" ] && { echo "$1"; return; }; awk -v k="$MENOR" '{ for (i = 1; i <= NF; i++) if ($i ~ /^[wh]=[0-9]+$/) $i = substr($i, 1, 2) int(k * substr($i, 3) / 2) * 2; print }' <<< "$1"; }
L=; foto() { L="$L${L:+ // }$(menor "$2") tag=$1"; }; vai() { [ -n "$JUNTO" ] && [ -z "$1" ] && return; [ -z "$L" ] || bash "$A/junta.sh" "$E" "$M" "$S" "$L" || mau=1; L=; }
R="w=700 h=900 vida=olha:camera"; tem() { [ -z "$P" ] && return 0; case " $P " in *" $1 "*) return 0;; esac; return 1; }; P="$*"
# (a studio just opened gives the first grey picture black: one small photograph of the street first wakes it)
foto acorda "fundo=rua hora=15.5 cams=par@0,3 w=200 h=160 folha=0"
# THE TWO PLACES. The hall by night: toward the door, two paces and a half from the west brazier, which is the key, on her side; behind the two the red of the south wall, between the bronze door and a column in the shade; the throne behind who looks.
# The street in the afternoon: at the west end of the palace's front, where the sun comes over the end of the town wall and lies on the stones they stand on; behind them that wall and its own shade, darker than any face; the palace, its lion and its frieze out of
# the picture.
# In both the pair stands as the hands put it (palco.js, LUGAR), half turned from its light, and who looks stands on the other side of the noses: 20 degrees off the pair's own way in the hall (30 from near, that his head leaves the frame of the door), 35 in the
# street; before one of them alone, where the wall behind is calm and the eyes need not go to their corners: 16 for her and 36 for him in the hall, 40 and 30 in the street. From two metres on, who looks has the eyes at the height of theirs (the fourth and the fifth numbers of a camera)
SALAO="fundo=salao hora=21.5 lugar=-1.7,1.6 gira=189"; RUA="fundo=rua hora=14 lugar=-6.2,22.8 gira=5"; O="vida=pai.olha:outro+filha.olha:camera"
# lugar NOME "PEDIDO" GRAU_DELA GRAU_DELE GRAU_DO_PAR GRAU_DO_PAR_DE_PERTO LONGE(m, lente, alvo, olho: a câmera de mais longe) — the whole series of a place. (Twelve metres do not fit in the hall: from the foot of the throne, the farthest it lets one stand)
lugar() { local n=$1 d=$2 f=$3 h=$4 p=$5 pp=$6 longe=$7; foto $n-rosto "$d cams=filha@$f,0.95,30,-0.02;pai@$h,0.95,30,-0.02 $R"; foto $n-busto "$d cams=filha@$f,1.3,36,-0.10;pai@$h,1.3,36,-0.10 $R"; foto $n-par "$d cams=par@$pp,1.3,43.5,-0.05,0.0 w=860 h=1100 $O"
  foto $n-24 "$d cams=par@$p,2.4,49,-0.74,0.26;filha@$f,2.4,49,-0.74,0.26;pai@$h,2.4,49,-0.74,0.26 w=700 h=900 $O"; foto $n-34 "$d cams=par@$p,3.4,34.5,-0.75,0.19;filha@$f,3.4,34.5,-0.75,0.19;pai@$h,3.4,34.5,-0.75,0.19 w=700 h=900 $O"
  foto $n-longe "$d cams=par@$p,$longe;filha@$p,$longe;pai@$h,$longe w=900 h=560 $O"; foto $n-costas "$d cams=par@$((p + 180)),2.4,49,-0.74,0.26 w=700 h=900 $O"; }
if tem salao; then lugar salao "$SALAO" -16 -36 -20 -30 4.6,25.5,-0.75,0.14; vai; fi
if tem rua; then lugar rua "$RUA" 40 30 35 35 12,10.2,-0.70,0.055; vai; fi
# (all round, the eight ways)
if tem volta; then V() { for a in 0 45 90 135 180 225 270 315; do printf '%spar@%s,%s' "$q" $a $1; q=';'; done; }
  foto volta-salao "$SALAO cams=$(V 2.0,56,-0.74,0.31) w=380 h=520 $O"; foto volta-rua "$RUA cams=$(V 2.4,49,-0.74,0.26) w=380 h=520 $O"; vai; fi
# WHERE NOBODY TUNED ANYTHING: the long fire on the floor of a northern hall; a Roman house by its one lamp; the square of the Romans at noon and in the hour of gold; the square of the Greeks at noon, in the shade of a house; the street by the moon.
# (Each place says where the two stand and whence they are seen, and nothing else.) If a face falls apart in one of them, the rule of luz.js is wrong, not the place
if tem provas; then T() { local n=$1 d=$2 a=$3 dist=$4; foto prova-$n "$d cams=filha@$a,0.95,30,-0.02;pai@$a,0.95,30,-0.02;par@$a,$dist w=560 h=700 vida=olha:camera"; }
  T norte "povo=nordico fundo=salao hora=21.5 lugar=2.2,1.4 gira=187" 30 2.4,47,-0.76; T casa "id=2164 sala=lar fundo=salao hora=21.5 lugar=0,0 gira=-34" -29 1.3,43.5,-0.05,0.0
  T dia "povo=romano tipo=praca fundo=rua hora=8.64 lugar=-3,-1 gira=310" -28 2.4,47,-0.76; T ouro "povo=romano tipo=praca fundo=rua hora=16 lugar=0,-5 gira=354" 28 2.4,47,-0.76
  T sombra "povo=grego tipo=praca fundo=rua hora=8.64" 30 1.3,43.5,-0.05,0.0; T lua "${RUA/hora=14/hora=22}" 30 1.3,43.5,-0.05,0.0; vai; fi
if tem hoje; then foto hoje34 "$RUA hoje=1 cams=par@35,3.4,18.8,-0.145 w=1680 h=700 $O"; foto hoje12 "$RUA hoje=1 cams=par@35,12,6.8,0.02 w=1400 h=400 $O"
  foto nivel1 "$RUA nivel=1 hoje=1 cams=par@35,4,16,-0.12 w=1400 h=600 $O"; foto nivel2 "$RUA nivel=2 hoje=1 cams=par@35,12,6.8,0.02 w=1400 h=400 $O"; vai; fi
# (the five that go on the wall: the two at the fire from near and whole, the two in the street beside the people of today, and each one's portrait)
if [[ " $P " == *" cinco "* ]]; then G="ss=2 w=1000 h=1280"; foto cinco-fogo-perto "$SALAO cams=par@-30,1.3,43.5,-0.05,0.0 $G $O"; foto cinco-fogo-inteiros "$SALAO cams=par@-20,3.4,34.5,-0.75,0.19 $G $O"; foto cinco-rua-hoje "$RUA hoje=1 cams=par@35,3.4,34.5,-0.75,0.19 ss=2 w=1800 h=1200 $O"
  foto cinco-ela "$SALAO cams=filha@-16,0.95,30,-0.02 $G vida=olha:camera"; foto cinco-ele "$SALAO cams=pai@-36,0.95,30,-0.02 $G vida=olha:camera"; vai; fi
if tem rosto; then for h in 3 9.5 15.5; do foto rosto-cinza-$h "fundo=cinza hora=$h cams=pai@32,0.95;filha@-32,0.95 $R"; done; vai; fi
if tem contra; then for q in pai filha; do foto contra-$q "fundo=cinza hora=9.5 gira=180 quem=$q cams=$q@-90,0.95,25,0.03;$q@90,0.95,25,0.03 w=640 h=720 vida=olha:frente"; done; vai; fi
if tem olhos; then foto olhos "fundo=cinza hora=9.5 cams=pai@12,0.35;filha@-12,0.35 w=900 h=560 vida=olha:camera"; foto olhos-salao "$SALAO cams=pai@-12,0.35;filha@-12,0.35 w=900 h=560 vida=olha:camera"; vai; fi
if tem cabelo; then foto cabelo "$RUA cams=filha@180,0.8;filha@150,0.6,30,-0.05;filha@-94,0.5;pai@20,0.7,30,0.08,0.95;pai@180,0.8 w=640 h=720 vida=olha:frente"; vai; fi
if tem pisca; then foto pisca "fundo=cinza hora=9.5 cams=filha@-15,0.35|pisca:0.5;filha@-15,0.35|pisca:1;pai@15,0.35|pisca:0.5;pai@15,0.35|pisca:1 w=700 h=480"; vai; fi
if tem sorriso; then foto sorriso "fundo=cinza hora=9.5 cams=pai@25,0.7|olha:camera+sorriso:0.4;filha@-25,0.7|olha:camera+sorriso:0.4 w=640 h=760"; vai; fi
if tem retrato; then for q in filha,-16,40 pai,-36,30; do IFS=, read -r n f r <<< "$q"; foto retrato-$n "$SALAO cams=$n@$f,0.95,30,-0.02 ss=2 w=1000 h=1280 vida=olha:camera"; foto retrato-$n-rua "$RUA cams=$n@$r,0.95,30,-0.02 ss=2 w=1000 h=1280 vida=olha:camera"; done
  foto retrato-par "$SALAO cams=par@-30,1.3,43.5,-0.05,0.0 ss=2 w=1000 h=1280 $O"; foto retrato-par-rua "$RUA cams=par@35,1.3,43.5,-0.05,0.0 ss=2 w=1000 h=1280 $O"; vai; fi
# (the film: seconds 4 to 14 of the scene, twelve pictures a second, forty to a request, and the pictures put in order: the pair by the fire, come alive)
if tem filme; then for k in 0 1 2; do c=$($PY -c "print(';'.join('par@-30,1.3,43.5,-0.05,0.0,%.4f' % (4 + ($k * 40 + i) / 12) for i in range(40)))"); foto filme$k "$SALAO cams=$c w=560 h=716 folha=0"; done; vai; fi
if tem custo; then for k in 0 1 2; do foto custo$k "$RUA cams=par@35,2.4,49,-0.74,0.26 w=1000 h=800 nivel=$k mede=1 $O"; done; foto custo-salao "$SALAO cams=par@-20,2.4,49,-0.74,0.26 w=1000 h=800 mede=1 $O"; vai; fi
vai ja
if tem filme; then $PY - "$S" <<'PYF' || mau=1
import sys, os, glob, re, subprocess, shutil
S = sys.argv[1]; L = sorted((f for f in glob.glob(S + '/filme[012]-*.png')), key=lambda f: float(re.search(r'_([\d.]+)\.png$', f)[1])); D = S + '/quadros'; os.makedirs(D, exist_ok=True)
for i, f in enumerate(L): shutil.move(f, '%s/%04d.png' % (D, i))
subprocess.run([shutil.which('ffmpeg') or __import__('imageio_ffmpeg').get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-framerate', '12', '-i', D + '/%04d.png', '-pix_fmt', 'yuv420p', '-crf', '18', S + '/vida.mp4'], check=True); print(len(L), 'quadros')
PYF
fi
if tem custo; then cat "$S"/custo*.txt; fi
exit $mau
