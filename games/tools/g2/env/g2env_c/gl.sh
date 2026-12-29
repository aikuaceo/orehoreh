#!/bin/bash
# 브라우저 없이 내 초안을 실제 엔진으로 그린다(g2env_b 의 gl.mjs 를 빌림, test/calc 줄): gl.sh <이름> <JOBS.json> → art/g2env_c/gl/<이름>/<tag>_<n>.png, 기록 <이름>.log
#   DRAFT=<초안 폴더> 를 주면 그 초안으로. 시점은 {n, home:1, fov|lens, look, yaw, pitch, js}. lens = 조준경 렌즈 안의 시야각(실제 게임과 같은 그림)
G=/work/games; N=$1; O=$G/art/g2env_c/gl/$N; mkdir -p $O; cd $G
CALC_WAIT=${CW:-3400} test/calc nice -n 5 node --no-warnings --max-old-space-size=1400 --import ./tools/g2/env/g2env_c/draft_hook.mjs tools/g2/env/g2env_b/gl.mjs $2 $O > $G/art/g2env_c/gl/$N.log 2>&1; r=$?
for p in $O/*.png; do [ -f "$p" ] && nice -n 10 /opt/art/bin/python -I -c "import sys; from PIL import Image; Image.open(sys.argv[1]).convert('RGB').save(sys.argv[1][:-3]+'jpg',quality=90)" "$p" && rm -f "$p"; done; echo "나감 $r $(date -u +%T)" >> $G/art/g2env_c/gl/$N.log
