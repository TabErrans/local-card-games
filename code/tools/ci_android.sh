#!/usr/bin/env bash
set -euo pipefail
export ANDROID_HOME="${ANDROID_HOME:-${ANDROID_SDK_ROOT:?Android SDK path is required}}"
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/cmdline-tools/latest/bin:$PATH"
# Keep avdmanager and emulator on the same configuration paths across SDK versions.
# https://developer.android.com/tools/variables
export ANDROID_USER_HOME="${RUNNER_TEMP:-/tmp}/cards-android-user"
export ANDROID_EMULATOR_HOME="$ANDROID_USER_HOME"
export ANDROID_AVD_HOME="$ANDROID_USER_HOME/avd"
mkdir -p "$ANDROID_AVD_HOME"
# GitHub-hosted Linux only: require KVM, never fall back to slow software emulation.
test -e /dev/kvm
sudo chmod 666 /dev/kvm
mkdir -p reports/ci-android
sdkmanager 'emulator' 'platform-tools' 'system-images;android-35;default;x86_64' > reports/ci-android/sdk.log 2>&1
echo no | avdmanager create avd --name cards-ci --path "$ANDROID_AVD_HOME/cards-ci.avd" --package 'system-images;android-35;default;x86_64' --device pixel_7
# This system image requires a 6 GiB userdata image even if a smaller size is
# requested. The workflow frees unused runner software before starting it.
python - <<'PY'
import os
from pathlib import Path
config = Path(os.environ['ANDROID_AVD_HOME']) / 'cards-ci.avd/config.ini'
settings = dict(line.split('=', 1) for line in config.read_text().splitlines() if '=' in line)
settings.update({'disk.dataPartition.size': '6G', 'hw.sdCard': 'no', 'hw.ramSize': '2560',
                 'hw.lcd.width': '720', 'hw.lcd.height': '1440', 'hw.lcd.density': '240'})
config.write_text(''.join(f'{key}={value}\n' for key, value in settings.items()))
print('Emulator userdata 6 GiB; RAM 2560 MiB; two CPU cores.')
PY
df -h "$ANDROID_AVD_HOME"
"$ANDROID_HOME/emulator/emulator" -list-avds | tee reports/ci-android/avds.txt
grep -qx cards-ci reports/ci-android/avds.txt
adb start-server
"$ANDROID_HOME/emulator/emulator" -avd cards-ci -accel on -memory 2560 -cores 2 \
  -gpu swangle -no-window -no-audio -no-snapshot -no-boot-anim -no-metrics \
  > reports/ci-android/emulator.log 2>&1 &
emulator_pid=$!
trap 'kill "$emulator_pid" 2>/dev/null || true' EXIT
for attempt in $(seq 1 90); do
  if ! kill -0 "$emulator_pid" 2>/dev/null; then
    cat reports/ci-android/emulator.log
    exit 1
  fi
  if adb get-state 2>/dev/null | grep -qx device; then break; fi
  sleep 1
done
adb get-state | grep -qx device
for attempt in $(seq 1 60); do
  if [ "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1 ]; then break; fi
  sleep 3
done
test "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1
adb shell input keyevent 82
adb shell wm size 720x1440
adb shell wm density 240
# Test-device setup only: avoid first-run overlays and expensive animations.
adb shell settings put secure immersive_mode_confirmations confirmed
adb shell settings put global window_animation_scale 0
adb shell settings put global transition_animation_scale 0
adb shell settings put global animator_duration_scale 0
sleep 10
adb shell am force-stop com.android.launcher3
adb install android/generated/upgrade/previous-fixture.apk
adb shell dumpsys package org.localcards.play.ci > reports/ci-android/package-before.txt
grep -q 'versionCode=7 ' reports/ci-android/package-before.txt
adb logcat -c
adb shell am start -n org.localcards.play.ci/org.localcards.play.MainActivity --ez cards_ci_smoke true
for attempt in $(seq 1 40); do
  adb logcat -d > reports/ci-android/logcat.txt
  if grep -q CARDS_ANDROID_SMOKE_OK reports/ci-android/logcat.txt; then break; fi
  sleep 2
done
grep -q CARDS_ANDROID_SMOKE_OK reports/ci-android/logcat.txt
sleep 5
adb logcat -d > reports/ci-android/logcat.txt
adb exec-out screencap -p > reports/ci-android/game.png
if grep -E 'SCRIPT ERROR:|FATAL EXCEPTION:|E godot.*ERROR:' reports/ci-android/logcat.txt; then exit 1; fi
java -Djava.awt.headless=true tools/CheckAndroidFrame.java reports/ci-android/game.png
adb shell am force-stop org.localcards.play.ci
python tools/upgrade_fixture.py create "$RUNNER_TEMP/cards-upgrade-fixture" reports/ci-android/upgrade \
  --bundle android/app/src/main/python/engine.zip
python tools/upgrade_fixture.py android-seed "$RUNNER_TEMP/cards-upgrade-fixture" reports/ci-android/upgrade
adb install -r android/generated/upgrade/current.apk
adb shell dumpsys package org.localcards.play.ci > reports/ci-android/package-after.txt
grep -q 'versionCode=8 ' reports/ci-android/package-after.txt
adb logcat -c
adb shell am start -n org.localcards.play.ci/org.localcards.play.MainActivity --ez cards_ci_smoke true
for attempt in $(seq 1 40); do
  adb logcat -d > reports/ci-android/restart-logcat.txt
  if grep -q CARDS_ANDROID_SMOKE_OK reports/ci-android/restart-logcat.txt; then break; fi
  sleep 2
done
grep -q CARDS_ANDROID_SMOKE_OK reports/ci-android/restart-logcat.txt
sleep 5
adb logcat -d > reports/ci-android/restart-logcat.txt
adb exec-out screencap -p > reports/ci-android/restart-game.png
if grep -E 'SCRIPT ERROR:|FATAL EXCEPTION:|E godot.*ERROR:' reports/ci-android/restart-logcat.txt; then exit 1; fi
java -Djava.awt.headless=true tools/CheckAndroidFrame.java reports/ci-android/restart-game.png
adb shell am force-stop org.localcards.play.ci
python tools/upgrade_fixture.py android-verify "$RUNNER_TEMP/cards-upgrade-fixture" reports/ci-android/upgrade \
  | tee reports/ci-android/upgrade-result.txt
echo 'Android install, rendering and version 6-to-7 update with preserved user state validated.'
