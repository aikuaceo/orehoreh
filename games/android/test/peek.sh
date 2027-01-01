#!/system/bin/sh
# 안드로이드 안에서 앱의 두 과정(앱 자신, 화면을 그리는 과정)이 쓰는 메모리를 잇달아 읽는다. 시험(phone.mjs --look probe)이 시험기에 넣어 돌린다.
#   peek.sh <앱 이름> <몇 번> <사이 초> <몇 번마다 무엇이 차지하는지 나누어 볼지>
# 한 줄: 번째 | 앱 모두/제 것/파일/함께 쓰는 것/밀어 둔 것 | 그리는 과정 (같은 차례) | 전화기에 남은 것 · 남은 밀어 둘 자리 (MB)
roll() { [ -n "$1" ] && awk '/^Pss:/{p=$2}/^Pss_Anon:/{a=$2}/^Pss_File:/{f=$2}/^Pss_Shmem:/{s=$2}/^Swap:/{w=$2}END{printf "%d/%d/%d/%d/%d",p/1024,a/1024,f/1024,s/1024,w/1024}' /proc/$1/smaps_rollup 2> /dev/null || echo 0; }
what() { [ -n "$1" ] && awk '/^[0-9a-f]+-[0-9a-f]+ /{n=$6;for(i=7;i<=NF;i++)n=n" "$i;if(n=="")n="(이름 없음)";gsub(/[0-9]+/,"#",n);next}/^Pss:/{r[n]+=$2}/^Swap:/{r[n]+=$2}END{for(k in r)if(r[k]>6000)printf "%d %s\n",r[k]/1024,k}' /proc/$1/smaps 2> /dev/null | sort -rn | head -n 9 | awk '{printf "%s%s",(NR>1?" · ":""),$0}'; }
n=0; while [ $n -lt "$2" ]; do n=$((n + 1)); a=$(pidof "$1"); d=$(dumpsys activity services "$1" | grep -o 'app=ProcessRecord{[^ ]* [0-9]*:[^ ]*sandboxed_process' | head -n 1 | sed 's/.* \([0-9]*\):.*/\1/')
  echo "$n | $(roll "$a") | $(roll "$d") | $(awk '/^MemAvailable|^SwapFree/{printf "%d ",$2/1024}' /proc/meminfo)"
  [ $((n % $4)) = 0 ] && { echo "   앱: $(what "$a")"; echo "   그리는 과정: $(what "$d")"; }
  sleep "$3"; done
