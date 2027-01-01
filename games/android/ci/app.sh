#!/bin/bash
# GitHub 의 컴퓨터(리눅스)에서 게임 하나만 담은 시험 앱을 만든다. .github/workflows/android.yml 이 부른다.
#   app.sh <g1|g2|g3> <나올 앱.apk> <일하는 폴더>
# 부품은 모두 공개된 곳에서 받고, 받은 것의 지문(sha256)이 적어 둔 것과 다르면 멈춘다.
# 서명 열쇠는 그 자리에서 만들어 한 번만 쓴다. 나누어 드리는 시험 앱의 열쇠는 저장소에도 GitHub 에도 없다. 그래서 여기서 만든 앱은 켜 보기만 하고 어디에도 올리지 않는다.
set -euo pipefail
g="$1"; out="$2"; W="$3"; G=$(cd "$(dirname "$0")/../.." && pwd); P="$W/parts"; mkdir -p "$P/dl" "$P/bin" "$W/pack"
get() { local f; f="$P/dl/$(basename "$2")"; [ -s "$f" ] || curl -fsSL --retry 5 --retry-delay 3 -o "$f" "$2"; echo "$1  $f" | sha256sum -c -; }
M=https://dl.google.com/dl/android/maven2/com/android/tools
get 1b6a1ae2e088c7821256c71e1e5df7b0d0b1e4ed397bede779bfe116754895ac "$M/r8/9.6.3/r8-9.6.3.jar"
get 7ae2e5980c77d853e3513074ee7c822bbdcdcde1668889d17faa7fe8bc8aa821 "$M/build/apksig/9.5.3/apksig-9.5.3.jar"
get fa1014cb1431622d292ef55ba870e75882ea19987bec541698b912f446a2d08f "$M/build/aapt2/9.5.3-16666295/aapt2-9.5.3-16666295-linux.jar"
get ead18e465e8a4c2b93a59d7d7a68c1830f3cd8f1b6bcdfd96f45d658ba979ce3 https://repo1.maven.org/maven2/org/robolectric/android-all/16-robolectric-13921718-2/android-all-16-robolectric-13921718-2.jar
unzip -q -o "$P/dl/aapt2-9.5.3-16666295-linux.jar" aapt2 -d "$P/bin"; chmod +x "$P/bin/aapt2"
# 코드를 합치는 도구(bun, 2안과 3안만 쓴다): 나누어 드리는 앱을 묶은 것과 같은 판이어야 같은 코드가 나온다
if [ "$g" != g1 ] && { [ "$(bun --version 2> /dev/null)" != 1.4.5 ] || [ -n "${CI:-}" ]; }; then get 0c72edca57b0cbf0a07a242daf0ea8ea96711827f042b80a1c383ce1cc51c771 https://registry.npmjs.org/@oven/bun-linux-x64/-/bun-linux-x64-1.4.5.tgz; tar xzf "$P/dl/bun-linux-x64-1.4.5.tgz" -C "$P" package/bin/bun; export PATH="$P/package/bin:$PATH"; fi
[ -s "$W/once.p12" ] || keytool -genkeypair -keystore "$W/once.p12" -storetype PKCS12 -storepass keepers-test -keypass keepers-test -alias test -keyalg RSA -keysize 2048 -validity 30 -dname "CN=Keepers CI" 2> /dev/null

# 묶기: 나누어 드리는 앱과 같은 차례로 묶는다
cd "$G"; log="$W/pack.log"
case "$g" in
  g1) node tools/assemble.mjs g1 "$W/pack/g1" > "$log" 2>&1 || { tail -n 40 "$log"; exit 1; } ;;
  g2) { node tools/assemble.mjs g2 "$W/pack/g2a" && node tools/bundle_js.mjs "$W/pack/g2a" "$W/pack/g2" --drop js/ui/mock.js,js/world/places/_show.js --join js/ui/,shared/campaign.js --late js/ui/bench.js; } > "$log" 2>&1 || { tail -n 40 "$log"; exit 1; } ;;
  g3) { node tools/assemble.mjs g3 "$W/pack/g3a" && node tools/bundle_js.mjs "$W/pack/g3a" "$W/pack/g3"; } > "$log" 2>&1 || { tail -n 40 "$log"; exit 1; } ;;
  *) echo "모르는 게임: $g"; exit 1 ;;
esac
tail -n 3 "$log" | cut -c1-300; if ! grep -q '실패 0건' "$log" || grep -n '실패 [1-9]' "$log"; then echo "묶기가 깨끗이 끝나지 않음"; tail -n 40 "$log"; exit 1; fi
node android/build.mjs "$out" --only "$g" "--$g" "$W/pack/$g" --parts "$P" --key "$W/once.p12" --code 5 --name "시험 5"
python3 -I android/tools/check_apk.py "$out"

# 담긴 것의 지문: 나누어 드린 앱과 같은지 견줄 수 있게 적는다(결 그림 _n.webp 는 그림 도구의 판이 달라 조금 다를 수 있다)
echo "::group::앱 속 파일의 지문"
python3 -I - "$out" <<'PY'
import hashlib, sys, zipfile
z = zipfile.ZipFile(sys.argv[1]); L = sorted(n for n in z.namelist() if n.startswith('assets/')); h = {n: hashlib.sha256(z.read(n)).hexdigest() for n in L}
for n in L: print(h[n][:16], n)
code = hashlib.sha256('\n'.join(f'{h[n]} {n}' for n in L if not n.endswith('_n.webp') and n != 'assets/same.txt').encode()).hexdigest()
print('::endgroup::'); print('파일', len(L), '| 결 그림을 뺀 나머지의 지문', code)
PY
