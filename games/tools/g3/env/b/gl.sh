#!/bin/bash
# 그림 줄 없이 진짜 셰이더로 그려 보기(g3env_c 의 gl_dump + gl_draw): gl.sh <묶음> <이름…>  → art/g3env_b/gl/<묶음>/*.png 와 <묶음>.jpg. 셈 줄(test/calc)에 선다
G=$(cd "$(dirname "$0")/../../../.." && pwd); cd "$G"; D="art/g3env_b/gl/$1"; mkdir -p "$D"; shift; for n in "$@"; do CALC_WAIT=${CALC_WAIT:-1500} test/calc node --no-warnings --max-old-space-size=1100 tools/g3/env/g3env_c/gl_dump.mjs art/g3env_b/v.json "$D" "$n" >> "$D.log" 2>&1; LIBGL_ALWAYS_SOFTWARE=1 nice -n 10 /opt/art/bin/python -I tools/g3/env/g3env_c/gl_draw.py "$D" "$n" >> "$D.log" 2>&1; done
nice -n 10 /opt/art/bin/python -I tools/g3/env/b/sheet.py "$D" "$D.jpg" 2 840 "$@" >> "$D.log" 2>&1; echo "끝" >> "$D.log"
