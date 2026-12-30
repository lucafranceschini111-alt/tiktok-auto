#!/bin/bash
# guarda.sh cartella larghezza  scena:fraz,fraz ... (max 4, uno per processo)
cd /home/user/megalodonte-mosasauro; O=/tmp/claude-0/s/212487285059/scratchpad/$1; w=$2; shift 2; rm -rf $O; mkdir -p $O; k=0
for x in "$@"; do mkdir $O/$k; timeout 100 /home/user/blender-env/bin/python scene.py ${x%%:*} $w $O/$k ${x##*:} 2 2>&1 | grep -E "rror|line [0-9]" & k=$((k+1)); done; wait
i=0; for j in $(seq 0 $((k-1))); do for f in $(ls $O/$j/*.png | sort); do cp $f $O/z$(printf %03d $i).png; i=$((i+1)); done; done; c=${COL:-12}; ffmpeg -y -loglevel error -i $O/z%03d.png -vf "tile=${c}x$(((i+c-1)/c)):padding=3" -frames:v 1 $O/f.png; echo $i
