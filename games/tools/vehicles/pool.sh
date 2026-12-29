#!/bin/bash
# pool.sh — 탈것 만들기 일꾼(한 번에 하나). art/vehicles/cache/q/ 의 차례표 <순서>_<id>[@칠 크기] 를 하나씩 집어 모양·빛 가림 → 칠하기 → GLB → 게임용 줄이기를 짧은 네 걸음(걸음마다 셈 2~6초, 메모리 400MB 아래)으로 한다.
# 블렌더를 쓰지 않는다(vlite.py, ao.c). 차례표가 비고 q.end 파일이 있으면 끝난다.
main(){
  G=/work/games; cd $G/tools/vehicles; C=$G/art/vehicles/cache; mkdir -p $C/q $C/qrun; local f i r s; export LITE=1 DRY=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
  while :; do
    f=$(ls $C/q | sort | head -1); if [ -z "$f" ]; then [ -e $C/q.end ] && break; sleep 3; continue; fi
    mv "$C/q/$f" "$C/qrun/$f" 2>/dev/null || continue; i=${f#*_}; r=; case $i in *@*) r="--res=${i#*@}"; i=${i%@*};; esac; s=$SECONDS
    if /opt/art/bin/python -I -W ignore dry.py $i geo aoc > $C/$i.paint.log 2>&1 && /opt/art/bin/python -I -W ignore dry.py $i paint $r >> $C/$i.paint.log 2>&1 && /opt/art/bin/python -I -W ignore dry.py $i glb >> $C/$i.paint.log 2>&1; then node optimize.mjs $i 2>&1 | cut -c1-240; else echo "실패 $i"; tail -3 $C/$i.paint.log; fi; date +"   %H:%M:%S ($((SECONDS-s))초)"
  done
}
main "$@"; exit
