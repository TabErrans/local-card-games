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
# The device profile defaults to a large userdata partition. This smoke test
# only installs one game; cap it before the first boot on the hosted runner.
python - <<'PY'
import os
from pathlib import Path
config = Path(os.environ['ANDROID_AVD_HOME']) / 'cards-ci.avd/config.ini'
settings = dict(line.split('=', 1) for line in config.read_text().splitlines() if '=' in line)
settings.update({'disk.dataPartition.size': '2G', 'hw.sdCard': 'no', 'hw.ramSize': '2560'})
config.write_text(''.join(f'{key}={value}\n' for key, value in settings.items()))
print('Emulator userdata limited to 2 GiB; RAM 2560 MiB; two CPU cores.')
PY
df -h "$ANDROID_AVD_HOME"
"$ANDROID_HOME/emulator/emulator" -list-avds | tee reports/ci-android/avds.txt
grep -qx cards-ci reports/ci-android/avds.txt
adb start-server
"$ANDROID_HOME/emulator/emulator" -avd cards-ci -accel on -memory 2560 -cores 2 \
  -gpu swiftshader_indirect -no-window -no-audio -no-snapshot -no-boot-anim -no-metrics \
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
