#!/bin/bash
# heavy 자리 하나를 얻어 그 안에서 파이썬 소리 도구를 통째로 돌린다(다시 굽는 횟수만큼 줄을 서지 않는다)
#   slot.sh bake_music.py -n5     slot.sh measure.py music
H="$(cd "$(dirname "$0")" && pwd)"
HEAVY_WAIT=${HEAVY_WAIT:-3000} IN_HEAVY=1 exec "$H/../../test/heavy" /opt/art/bin/python -I "$H/$1" "${@:2}"
