#!/bin/bash
# 이름표 한 장소(30초·400MB 안에서만): names1.sh <장소>
cd /work/games; F=art/g2env/log/nmx_$1.txt
timeout 29 node --max-old-space-size=300 tools/g2/env/g2env_f/names.mjs $1 > $F 2>&1 & P=$!; M=0
while kill -0 $P 2>/dev/null; do for q in $(pgrep -f "names.mjs $1"); do r=$(awk '/VmHWM/{print $2}' /proc/$q/status 2>/dev/null); [ "${r:-0}" -gt $M ] && M=$r; [ "${r:-0}" -gt 409600 ] && { echo "400MB 를 넘어 멈춤"; kill $q; }; done; sleep .25; done; wait $P; c=$?; echo "$1 끝=$c 메모리 $((M/1024)) MB ${SECONDS}초"; [ $c = 0 ] && cp $F art/g2env/log/nm_$1.txt
