#!/bin/bash
# foto.sh uscita colonne f1 f2 ... : disegna in piccolo i fotogrammi e li mette in un foglio
S=/tmp/claude-0/s/212487285059/scratchpad; P=/home/user/blender-env/bin/python; O=$1; C=$2; shift 2; F=("$@"); rm -f $S/u????.*; export LA=${LA:-360} CAMP=4 FILI=1
for p in 0 1 2 3; do A=(); for i in ${!F[@]}; do [ $((i%4)) = $p ] && A+=(${F[$i]}); done; [ ${#A[@]} -gt 0 ] && $P uno.py ${A[@]} 2>&1 | grep -iE "error" & done; wait
R=$(( (${#F[@]}+C-1)/C )); ffmpeg -y -loglevel error -pattern_type glob -i "$S/u????.png" -vf "scale=250:-1,tile=${C}x$R:padding=3" -frames:v 1 $S/$O.png
