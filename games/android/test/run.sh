#!/bin/bash
# 앱의 겉을 전화기 없이 켜 보는 시험: 다 만든 앱 파일의 그림표와 게임 파일을 그대로 쓴다. run.sh <일하는 폴더(pom.xml·cp.txt 가 있는 곳)> <앱.apk> <robolectric 의 안드로이드 부품 폴더>
set -e; A=$(cd "$(dirname "$0")/.." && pwd); P=$1; APK=$2; D=$3; rm -rf $P/src/main/java; mkdir -p $P/src/main $P/src/test/java/com/orehoreh/keepers $P/src/test/resources/com/android/tools
cp -r $A/java $P/src/main/java; cp $A/test/StartTest.java $P/src/test/java/com/orehoreh/keepers/
printf 'android_resource_apk=%s\nandroid_merged_manifest=%s\nandroid_custom_package=com.orehoreh.keepers.test\n' "$APK" "$A/AndroidManifest.xml" > $P/src/test/resources/com/android/tools/test_config.properties
printf 'sdk=%s\n' "${SDK:-36}" > $P/src/test/resources/robolectric.properties
CP=$(tr ":" "\n" < $P/cp.txt | grep "\.jar$" | tr "\n" ":")$(ls $P/../ax/*.jar | tr "\n" ":"); FW=$(ls $P/../../dl/android-all-*.jar | head -1); rm -rf $P/out; mkdir -p $P/out; javac -nowarn -encoding UTF-8 -d $P/out -cp "$CP:$FW" $(find $P/src/main/java -name '*.java') $P/src/test/java/com/orehoreh/keepers/StartTest.java
java -Xmx1500m -Dfile.encoding=UTF-8 -Dstdout.encoding=UTF-8 -Dstderr.encoding=UTF-8 -Drobolectric.offline=true -Drobolectric.dependency.dir=$D --add-opens java.base/java.lang=ALL-UNNAMED --add-opens java.base/java.lang.reflect=ALL-UNNAMED --add-opens java.base/java.io=ALL-UNNAMED --add-opens java.base/java.net=ALL-UNNAMED --add-opens java.base/java.util=ALL-UNNAMED -cp "$P/out:$P/src/test/resources:$CP:$FW" org.junit.runner.JUnitCore com.orehoreh.keepers.StartTest
