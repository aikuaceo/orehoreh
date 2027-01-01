#!/bin/bash
# 안드로이드 시험기(에뮬레이터)를 접는 전화기 모양으로 만들어 켠다. GitHub 의 컴퓨터(리눅스, KVM)에서 쓴다.
#   phone.sh <메모리 MB> <기록을 둘 폴더> [그래픽 방식: swiftshader | swangle | lavapipe | host]
# 화면의 크기는 갤럭시 폴드와 비슷하게 잡는다: 펴면 752×835, 접으면 360×835(dp). 그래픽 칩이 없어 셈틀이 그리므로(한 장에 1초가 넘기도 한다) 화소만 줄인다(1dp 에 1화소).
set -u
MEM="$1"; LOG="$2"; GPU="${3:-swiftshader}"; mkdir -p "$LOG"; SDK="${ANDROID_HOME:-/usr/local/lib/android/sdk}"; B="$SDK/cmdline-tools/latest/bin"; export PATH="$SDK/platform-tools:$SDK/emulator:$B:$PATH" ANDROID_AVD_HOME="$HOME/.android/avd"; mkdir -p "$ANDROID_AVD_HOME"      # 만드는 도구(avdmanager)와 켜는 도구(emulator)가 같은 폴더를 보게
echo "$SDK/platform-tools" >> "${GITHUB_PATH:-/dev/null}"
echo "machine: $(nproc) cores, $(free -m | awk '/^Mem/ {print $2}') MB, disk free $(df -BG --output=avail / | tail -1 | tr -d ' ')"
# 빌린 컴퓨터를 이 시험에 맞춘다: KVM 을 쓸 수 있게 하고, 쓰지 않는 큰 도구를 지워 시험기의 자리를 만든다
echo 'KERNEL=="kvm", GROUP="kvm", MODE="0666", OPTIONS+="static_node=kvm"' | sudo tee /etc/udev/rules.d/99-kvm4all.rules > /dev/null; sudo udevadm control --reload-rules; sudo udevadm trigger --name-match=kvm; ls -la /dev/kvm
[ -n "${CI:-}" ] && sudo rm -rf "$SDK/ndk" /opt/ghc /usr/share/dotnet
sdk() { yes 2> /dev/null | sdkmanager --install "$@" >> "$LOG/sdk.log" 2>&1; }      # 물음에 모두 '예'라고 답한다. 잘됐는지는 sdkmanager 의 대답만 본다(yes 는 늘 끊겨서 끝난다)
sdk emulator platform-tools || { tail -n 20 "$LOG/sdk.log" | cut -c1-200; exit 1; }
img=""; for v in 36 35 34; do i="system-images;android-$v;google_apis;x86_64"; if sdk "$i"; then img="$i"; break; fi; echo "$i 는 받지 못함"; done
[ -n "$img" ] || { tail -n 30 "$LOG/sdk.log" | cut -c1-200; exit 1; }
echo "system image: $img"; emulator -version 2> /dev/null | head -n 1; emulator -accel-check 2>&1 | tail -n 2
dev=$(avdmanager list device -c 2> /dev/null | grep -F -x -m1 '7.6in Foldable' || avdmanager list device -c 2> /dev/null | grep -i -m1 fold); echo "device: $dev"
echo no | avdmanager create avd --force -n oreh -k "$img" -d "$dev" > "$LOG/avd.log" 2>&1 || { cat "$LOG/avd.log"; exit 1; }
ini="$ANDROID_AVD_HOME/oreh.avd/config.ini"; [ -s "$ini" ] || { echo "시험기의 설정이 없음"; ls -la "$ANDROID_AVD_HOME"; exit 1; }
python3 -I - "$ini" "$MEM" <<'PY'
import sys
p, mem = sys.argv[1:3]; d = dict(l.rstrip('\n').split('=', 1) for l in open(p, encoding='utf-8') if '=' in l); d = {k.strip(): v.strip() for k, v in d.items()}
W, H, C = 752, 836, 360
d.update({'hw.lcd.width': W, 'hw.lcd.height': H, 'hw.lcd.density': 160, 'hw.initialOrientation': 'portrait', 'hw.ramSize': mem, 'hw.cpu.ncore': 4, 'hw.keyboard': 'yes', 'hw.gpu.enabled': 'yes', 'hw.gpu.mode': 'auto',
  'disk.dataPartition.size': '6G', 'vm.heapSize': 512, 'showDeviceFrame': 'no', 'skin.name': f'{W}x{H}', 'skin.path': '_no_skin',
  'hw.displayRegion.0.1.xOffset': 0, 'hw.displayRegion.0.1.yOffset': 0, 'hw.displayRegion.0.1.width': C, 'hw.displayRegion.0.1.height': H, 'hw.sensor.hinge.areas': f'{W // 2}-0-1-{H}'})
for k, v in {'hw.sensor.hinge': 'yes', 'hw.sensor.hinge.count': 1, 'hw.sensor.hinge.type': 1, 'hw.sensor.hinge.sub_type': 1, 'hw.sensor.hinge.ranges': '0-180', 'hw.sensor.hinge.defaults': 180, 'hw.sensor.hinge.fold_to_displayRegion.0.1_at_posture': 1,
  'hw.sensor.posture_list': '1, 2, 3', 'hw.sensor.hinge_angles_posture_definitions': '0-30, 30-150, 150-180'}.items(): d.setdefault(k, v)
open(p, 'w', encoding='utf-8').write(''.join(f'{k}={v}\n' for k, v in sorted(d.items()))); print('\n'.join(f'  {k}={v}' for k, v in sorted(d.items()) if k.split('.')[0] in ('hw', 'vm', 'skin', 'disk')))
PY
# host 는 리눅스의 그래픽 부품(메사 llvmpipe, 이것도 셈틀로 그린다)을 쓴다. 그것은 창이 있어야 열리므로 보이지 않는 창(Xvfb)을 하나 띄운다
[ "$GPU" = host ] && { sudo apt-get install -y -qq xvfb libgl1-mesa-dri libegl1 libgles2 libglx-mesa0 > /dev/null 2>&1; nohup Xvfb :7 -screen 0 1280x1024x24 > /dev/null 2>&1 & export DISPLAY=:7 LIBGL_ALWAYS_SOFTWARE=1; sleep 2; }
echo "graphics: $GPU"
nohup bash -c '"$@"; echo "emulator ended with $? at $(date -u +%T)"' run emulator -avd oreh -no-window -gpu "$GPU" -no-snapshot -no-audio -no-boot-anim -camera-back none -camera-front none -memory "$MEM" -cores 4 > "$LOG/emulator.log" 2>&1 &
t=$SECONDS; sleep 10; until [ "$(timeout 20 adb shell getprop sys.boot_completed 2> /dev/null | tr -d '\r')" = 1 ]; do
  if [ $((SECONDS - t)) -gt 700 ] || ! pgrep -f qemu-system > /dev/null; then echo "시험기가 켜지지 않음 ($((SECONDS - t))초)"; tail -n 60 "$LOG/emulator.log"; exit 1; fi; sleep 3; done
echo "booted in $((SECONDS - t)) s"; adb root; sleep 3; timeout 60 adb wait-for-device
set_() { adb shell settings put "$@"; }
set_ global hide_error_dialogs 1; set_ global verifier_verify_adb_installs 0; set_ secure immersive_mode_confirmations confirmed; set_ system screen_off_timeout 1800000; adb shell input keyevent 82; adb shell wm dismiss-keyguard
# 앞 카메라의 구멍까지 흉내 낸다(앱을 깔기 전에: 켜진 뒤에 바꾸면 창이 새로 만들어진다). corner 는 오른쪽 위 48dp. hole 은 dp 가 아니라 화소(136)로 적혀 있어 이 화면에서는 너무 크다
adb shell cmd overlay enable com.android.internal.display.cutout.emulation.corner 2>&1 | head -n 2
echo "android $(adb shell getprop ro.build.version.release | tr -d '\r') (sdk $(adb shell getprop ro.build.version.sdk | tr -d '\r'), $(adb shell getprop ro.build.type | tr -d '\r'))"
[ "$(adb shell id -u | tr -d '\r')" = 0 ] && adb shell wm size | grep -q 752x836 && adb shell wm density | grep -q -w 160 || { echo "시험기가 뜻한 모양이 아니거나 뿌리 권한이 없음"; adb shell wm size; adb shell wm density; adb shell id; exit 1; }
adb shell wm size; adb shell wm density; adb shell cmd device_state print-states 2>&1 | head -n 8; adb shell dumpsys webviewupdate | grep -m1 -i "current webview package"; adb shell dumpsys SurfaceFlinger | grep -A4 -m1 'RE GLES' | cut -c1-240; adb shell cat /proc/meminfo | head -n 3
