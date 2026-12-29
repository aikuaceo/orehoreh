#!/bin/bash
# v.sh <장소> <이름> [추가 query] : VIEWS 환경변수대로 찍고 montage 로 묶는다 → art/g2env_d/<이름>.jpg
G=/work/games; ID=$1; N=$2; Q=$3; cd $G; rm -f art/g2env_d/${N}_*.png
HEAVY_WAIT=${HEAVY_WAIT:-900} test/heavy node test/shot.mjs g2 --page env.html --query "id=$ID&still=1&ui=0$Q" --size ${SIZE:-390x844} --dpr ${DPR:-1} --out art/g2env_d/$N.png --time ${T:-200} --do tools/g2/env/g2env_d/shots.mjs --verbose 2>&1 | grep -v "GPU stall" | tail -${TL:-40}
L=$(ls -tr art/g2env_d/${N}_*.png 2>/dev/null); [ -n "$L" ] && montage $L -tile ${TILE:-4x} -geometry +4+4 -quality 88 art/g2env_d/$N.jpg && identify art/g2env_d/$N.jpg
