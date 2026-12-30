#!/bin/bash
# foglio.sh larghezza frazioni scene.. : anteprime in parallelo
cd /home/user/megalodonte-mosasauro; w=$1; fr=$2; shift 2; O=/tmp/claude-0/s/212487285059/scratchpad/lt; rm -rf $O; mkdir -p $O; n=0; g=("" ""); for s in "$@"; do g[$((n%2))]+="$s,"; n=$((n+1)); done
for x in "${g[@]}"; do [ -n "$x" ] && /home/user/blender-env/bin/python scene.py $x $w $O $fr 2>&1 | grep -E "rror|line" & done; wait
c=$(echo $fr | tr , '\n' | wc -l); i=0; for s in "$@"; do for f in $O/${s}_*.png; do cp $f $O/z$(printf %03d $i).png; i=$((i+1)); done; done; ffmpeg -y -loglevel error -i $O/z%03d.png -vf "tile=${COL:-$((c*2))}x$(( (i+${COL:-$((c*2))}-1)/${COL:-$((c*2))} )):padding=3" -frames:v 1 $O/foglio.png
