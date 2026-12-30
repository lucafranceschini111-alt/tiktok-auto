#!/bin/bash
# uguali.sh larghezza scena frazioni.. : una scena, due processi
cd /home/user/megalodonte-mosasauro; w=$1; s=$2; shift 2; O=/tmp/claude-0/s/212487285059/scratchpad/lu; rm -rf $O; mkdir -p $O; a=(); b=(); i=0; for f in "$@"; do ((i%2)) && b+=($f) || a+=($f); i=$((i+1)); done
j() { local IFS=,; echo "$*"; }
/home/user/blender-env/bin/python scene.py $s $w $O $(j ${a[@]}) 2>&1 | grep -E "rror|line" & /home/user/blender-env/bin/python scene.py $s $w $O $(j ${b[@]}) 2>&1 | grep -E "rror|line" & wait
ffmpeg -y -loglevel error -pattern_type glob -i "$O/*.png" -vf "tile=$#x1:padding=3" -frames:v 1 $O/foglio.png
