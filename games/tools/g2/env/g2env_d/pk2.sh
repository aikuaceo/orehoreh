#!/bin/bash
# pk2.sh <이름> <장소1> '<변형>' '<시점들>' [<장소2> '<변형>' '<시점들>' …] : 여러 장소를 차례로 미리 보고 한 장으로 모은다(SZ=폭x높이)
G=/work/games; cd $G; N=$1; shift; mkdir -p art/g2env_d/pk; rm -f art/g2env_d/pk/${N}_*.png; i=0
while [ $# -gt 2 ]; do i=$((i+1)); CALC_WAIT=${CALC_WAIT:-2400} test/calc nice -n 10 node --max-old-space-size=1400 tools/g2/env/g2env_e/peek.mjs "$1" "$2" "$3" $G/art/g2env_d/pk/${N}_$i ${SZ:-320x692} 2>&1 | grep -v "^눈" | cut -c1-420; shift 3; done
montage $(ls -tr art/g2env_d/pk/${N}_*.png) -tile ${TILE:-5x} -geometry +4+4 -quality 88 art/g2env_d/$N.jpg; echo 끝
