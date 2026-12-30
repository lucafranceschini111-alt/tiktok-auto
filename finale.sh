set -e
P=/home/user/blender-env/bin/python; N=$($P -c "import monta;print(monta.NF)"); echo $N; I=(); for i in ${PARTI:-0 1 2 3}; do $P monta.py $((N*i/4)) $((N*(i+1)/4)) m$i.mp4 & I+=($!); done; for p in ${I[@]}; do wait $p || { echo PARTE FALLITA; exit 1; }; done
printf "file m%d.mp4\n" 0 1 2 3 > l.txt; ffmpeg -y -loglevel error -f concat -safe 0 -i l.txt -i audio.wav -c:v copy -c:a aac -b:a 192k -movflags +faststart chi-vince-megalodonte-mosasauro.mp4
n=$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 chi-vince-megalodonte-mosasauro.mp4); [ "$n" = "$N" ] || { echo "FOTOGRAMMI $n INVECE DI $N"; exit 1; }
echo FATTO $n; ls -la chi-vince-megalodonte-mosasauro.mp4
