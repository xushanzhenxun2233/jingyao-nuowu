#!/bin/bash
# 轻羽清理 一键构建脚本
set -e
cd /c/android-build/CleanerApp
BT=/c/android-build/sdk/build-tools/34.0.0
AJ=/c/android-build/sdk/platforms/android-34/android.jar
J=/c/android-build/jdk/bin
rm -rf obj dexout gen compiled.zip unsigned.apk aligned.apk qingyu-cleaner.apk
mkdir -p obj dexout
"$BT/aapt2.exe" compile --dir res -o compiled.zip
"$BT/aapt2.exe" link -o unsigned.apk -I "$AJ" --manifest AndroidManifest.xml compiled.zip --java gen --min-sdk-version 28 --target-sdk-version 34 --version-code 3 --version-name 2.1
"$J/javac.exe" -encoding UTF-8 -source 8 -target 8 -bootclasspath "$AJ" -d obj src/com/wb/qingyu/MainActivity.java gen/com/wb/qingyu/R.java
cmd //c "set JAVA_HOME=C:\\android-build\\jdk&& C:\\android-build\\sdk\\build-tools\\34.0.0\\d8.bat --release --lib C:\\android-build\\sdk\\platforms\\android-34\\android.jar --min-api 28 --output dexout obj\\com\\wb\\qingyu\\*.class"
python -c "
import zipfile
z=zipfile.ZipFile('unsigned.apk','a',zipfile.ZIP_DEFLATED)
z.write('dexout/classes.dex','classes.dex')
z.close()
"
"$BT/zipalign.exe" -f 4 unsigned.apk aligned.apk
cmd //c "set JAVA_HOME=C:\\android-build\\jdk&& C:\\android-build\\sdk\\build-tools\\34.0.0\\apksigner.bat sign --ks C:\\android-build\\qingyu.keystore --ks-pass pass:android --key-pass pass:android --out qingyu-cleaner.apk aligned.apk"
ls -la qingyu-cleaner.apk
