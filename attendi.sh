#!/bin/bash
# attendi.sh id-giro numero : aspetta e scarica i pezzi in pezziN/
cd /home/user/megalodonte-mosasauro; R=lucafranceschini111-alt/tiktok-auto; until [ "$(gh api repos/$R/actions/runs/$1 -q .status)" = completed ]; do sleep 20; done
gh api "repos/$R/actions/runs/$1/jobs?per_page=100" -q '.jobs[]|[.name,.conclusion,.started_at,.completed_at]|@tsv'
D=/tmp/claude-0/s/212487285059/scratchpad/pz$2; rm -rf $D; git clone -q --depth 1 -b duello-pezzi-$2 https://github.com/$R.git $D && mkdir -p /home/user/megalodonte-mosasauro/pezzi$2 && cp $D/pezzi/* /home/user/megalodonte-mosasauro/pezzi$2/; ls /home/user/megalodonte-mosasauro/pezzi$2 | wc -l; du -sh /home/user/megalodonte-mosasauro/pezzi$2
