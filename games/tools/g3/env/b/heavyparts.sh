#!/bin/bash
# 무대마다 무게와 무거운 부품을 한 줄씩 적는다: heavyparts.sh <나올 파일> 'id|{"변형"}' …   (test/calc 를 앞에 붙여 부른다)
G=$(cd "$(dirname "$0")/../../../.." && pwd); O="$1"; shift; : > "$O"; for a in "$@"; do echo "## $a" >> "$O"; nice -n 10 node --max-old-space-size=900 "$G/tools/g3/env/dry.mjs" "${a%%|*}" "${a#*|}" --parts 2>&1 | cut -c1-1800 >> "$O"; done; echo "끝" >> "$O"
