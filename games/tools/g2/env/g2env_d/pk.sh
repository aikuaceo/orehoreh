#!/bin/bash
# pk.sh <장소> <이름> '<시점 JSON>' ['<변형 JSON>'] : 브라우저 없는 미리보기(g2env_e 의 peek.mjs)를 여러 시점으로 → art/g2env_d/<이름>.jpg
G=/work/games; cd $G; rm -f art/g2env_d/pk/$2_*.png; mkdir -p art/g2env_d/pk
CALC_WAIT=${CALC_WAIT:-2400} test/calc nice -n 10 node --max-old-space-size=1400 tools/g2/env/g2env_e/peek.mjs "$1" "${4:-{\}}" "$3" $G/art/g2env_d/pk/$2 2>&1 | tail -${TL:-6}
montage $(ls -tr art/g2env_d/pk/$2_*.png) -tile ${TILE:-4x} -geometry +4+4 -quality 88 art/g2env_d/$2.jpg
