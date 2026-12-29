#!/bin/bash
# 제 무대를 쓰는 서른여섯 전투를 그림 없이 끝까지 돌려, 새로 놓은 막힘 때문에 끝나지 않는 전투가 있는지 본다(g3d_d 의 sim.mjs 를 씀).
#   tools/g3/env/b/simall.sh <결과 폴더> [전투,전투,…]   한 줄에 하나씩, 한 묶음(셋)마다 test/calc 자리를 새로 받는다
cd "$(dirname "$0")/../../../.."; O=$1; mkdir -p "$O"; : > "$O/out.txt"
L=${2:-harry,geumseong,hangang,hyeongsan,angang,hill351,nakdong,strait,daejeon,jangsa,incheon,seoul,northward,kunuri,hungnam,retreat14,gimnyangjang,jipyeongri,munsan,seolmari,gapyeong,yongmunsan,bongdang,punchbowl,heartbreak,christmas,bulmo,sudo,jeogyeok,porkchop,yoke,nevada,betty,jukmiryeong,haman,armistice}
IFS=, read -ra A <<< "$L"
for ((i=0;i<${#A[@]};i+=3)); do G=$(IFS=,; echo "${A[*]:i:3}"); CALC_WAIT=1500 test/calc nice -n 10 node --no-warnings art/g3d_d/tool/sim.mjs "$G" --seed 1 --hand good >> "$O/out.txt" 2>&1; done; echo 끝 >> "$O/out.txt"
