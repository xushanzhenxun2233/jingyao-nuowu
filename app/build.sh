#!/usr/bin/env bash
# 靖妖傩舞 Android 端一键构建脚本（无需 Gradle）
# 依赖：JDK 17、Android SDK（platforms;android-34 与 build-tools;34.0.0）
# 用法：
#   export JAVA_HOME=/path/to/jdk17
#   export ANDROID_SDK_ROOT=/path/to/android-sdk
#   bash app/build.sh
set -e
cd "$(dirname "$0")"

SDK="${ANDROID_SDK_ROOT:-$ANDROID_HOME}"
if [ -z "$SDK" ] || [ -z "$JAVA_HOME" ]; then
  echo "请先设置 JAVA_HOME 与 ANDROID_SDK_ROOT"; exit 1
fi

BT="$SDK/build-tools/34.0.0"
AJ="$SDK/platforms/android-34/android.jar"
JAVAC="$JAVA_HOME/bin/javac"
KEYTOOL="$JAVA_HOME/bin/keytool"

# Windows(MSYS/Git Bash) 下工具带 .bat/.exe 后缀
EXT=""
D8="$BT/d8"
APKSIGNER="$BT/apksigner"
ZIPALIGN="$BT/zipalign"
AAPT2="$BT/aapt2"
case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*)
    EXT=".exe"
    AAPT2="$BT/aapt2.exe"
    ZIPALIGN="$BT/zipalign.exe"
    D8="$BT/d8.bat"
    APKSIGNER="$BT/apksigner.bat"
    ;;
esac

OUT="build"
KS="build/qingyu.keystore"
rm -rf "$OUT"
mkdir -p "$OUT/obj" "$OUT/dex" "$OUT/gen"

"$AAPT2" compile --dir res -o "$OUT/res.zip"
"$AAPT2" link -o "$OUT/unsigned.apk" -I "$AJ" --manifest AndroidManifest.xml \
  "$OUT/res.zip" --java "$OUT/gen" --min-sdk-version 31 --target-sdk-version 34 \
  --version-code 2 --version-name 2.0

"$JAVAC" -encoding UTF-8 -source 8 -target 8 -bootclasspath "$AJ" -d "$OUT/obj" \
  src/com/wb/qingyu/MainActivity.java "$OUT/gen/com/wb/qingyu/R.java"

export JAVA_HOME
"$D8" --release --lib "$AJ" --min-api 31 --output "$OUT/dex" "$OUT"/obj/com/wb/qingyu/*.class

python - "$OUT" <<'PY'
import sys, zipfile, os
out = sys.argv[1]
z = zipfile.ZipFile(os.path.join(out, "unsigned.apk"), "a", zipfile.ZIP_DEFLATED)
z.write(os.path.join(out, "dex", "classes.dex"), "classes.dex")
z.close()
PY

"$ZIPALIGN" -f 4 "$OUT/unsigned.apk" "$OUT/aligned.apk"

if [ ! -f "$KS" ]; then
  "$KEYTOOL" -genkeypair -keystore "$KS" -alias qingyu -keyalg RSA -keysize 2048 \
    -validity 10000 -storepass android -keypass android \
    -dname "CN=JingYao,OU=WB,O=WB,L=CN,S=CN,C=CN"
fi

"$APKSIGNER" sign --ks "$KS" --ks-pass pass:android --key-pass pass:android \
  --out "$OUT/jingyao-nuowu.apk" "$OUT/aligned.apk"

ls -la "$OUT/jingyao-nuowu.apk"
