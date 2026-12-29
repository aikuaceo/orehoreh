#!/bin/bash
# 진짜 임무 화면을 여러 전투 차례로: realchain.sh <전투> …  (한 번에 하나씩만 줄을 선다)
D=$(cd "$(dirname "$0")" && pwd); for b in "$@"; do "$D/real.sh" "$b"; done
