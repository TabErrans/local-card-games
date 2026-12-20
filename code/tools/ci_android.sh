#!/usr/bin/env bash
set -euo pipefail
export ANDROID_HOME="${ANDROID_HOME:-${ANDROID_SDK_ROOT:?Android SDK path is required}}"
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/cmdline-tools/latest/bin:$PATH"
# GitHub-hosted Linux only: require KVM, never fall back to slow software emulation.
test -e /dev/kvm
sudo chmod 666 /dev/kvm
mkdir -p reports/ci-android
sdkmanager 'emulator' 'platform-tools' 'system-images;android-35;default;x86_64' > reports/ci-android/sdk.log 2>&1
echo no | avdmanager create avd --name cards-ci --package 'system-images;android-35;default;x86_64' --device pixel_7
"$ANDROID_HOME/emulator/emulator" -avd cards-ci -accel on -memory 2048 -cores 2 \
  -gpu swiftshader_indirect -no-window -no-audio -no-snapshot -no-boot-anim \
  > reports/ci-android/emulator.log 2>&1 &
emulator_pid=$!
trap 'kill "$emulator_pid" 2>/dev/null || true' EXIT
timeout 90 adb wait-for-device
for attempt in $(seq 1 60); do
  if [ "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1 ]; then break; fi
  sleep 3
done
test "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1
adb shell input keyevent 82
adb shell wm size 720x1440
adb shell wm density 240
adb install android/app/build/outputs/apk/emulator/debug/app-emulator-debug.apk
adb logcat -c
adb shell am start -n org.localcards.play.ci/org.localcards.play.MainActivity --ez cards_ci_smoke true
for attempt in $(seq 1 40); do
  adb logcat -d > reports/ci-android/logcat.txt
  if grep -q CARDS_ANDROID_SMOKE_OK reports/ci-android/logcat.txt; then break; fi
  sleep 2
done
grep -q CARDS_ANDROID_SMOKE_OK reports/ci-android/logcat.txt
if grep -E 'SCRIPT ERROR:|FATAL EXCEPTION:' reports/ci-android/logcat.txt; then exit 1; fi
sleep 2
adb exec-out screencap -p > reports/ci-android/game.png
adb shell am force-stop org.localcards.play.ci
adb logcat -c
adb shell am start -n org.localcards.play.ci/org.localcards.play.MainActivity --ez cards_ci_smoke true
for attempt in $(seq 1 40); do
  adb logcat -d > reports/ci-android/restart-logcat.txt
  if grep -q CARDS_ANDROID_SMOKE_OK reports/ci-android/restart-logcat.txt; then break; fi
  sleep 2
done
grep -q CARDS_ANDROID_SMOKE_OK reports/ci-android/restart-logcat.txt
if grep -E 'SCRIPT ERROR:|FATAL EXCEPTION:' reports/ci-android/restart-logcat.txt; then exit 1; fi
adb shell am force-stop org.localcards.play.ci
echo 'Android install, embedded Python/NumPy, Godot scene and restart path validated.'
