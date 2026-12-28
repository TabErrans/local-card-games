# Local Card Games · Android

**English** · [Español](README.es.md)

## Download and install

Download **Cartas-locales-0.5.2.1.apk** from the [release page](https://github.com/TabErrans/local-card-games/releases/tag/v0.5.2.1).
The release APK can be downloaded directly; building from source is optional.

1. Transfer the APK to your phone and open it.
2. If Android asks, allow installation from the application opening the file.
3. Open **Cartas locales**, choose English or Spanish, and play.

The phone package supports Android 7.0 or later on ARM64, including Pixel 7.
It bundles Godot, Python, NumPy, decks and a trained model. No separate runtime,
Google Play account or game server is needed. The installed app has no Internet permission.

For an update, install the new APK over the existing app. Keep the same signing
identity; uninstalling or clearing app data can remove your games and learned models.
CI/debug APKs use a separate application ID and do not update the normal game.

Shithead supports portrait mode, a horizontally scrolling hand, and a tappable pile.
Use Menu for statistics, history export, language and layout. History starts at
Low (10 MB); Medium is 100 MB and High is 500 MB. At the limit, new matches stop
being recorded; old matches are retained. This is a history limit, not a limit on
all app files or model checkpoints. Training runs locally while the app process
is alive; saved pending matches resume processing on the next launch.

## Build your own APK

The commands below run from the repository's `code/` directory. They use a POSIX
shell (Linux/macOS); on Windows, set the equivalent environment variables in
PowerShell and use the full Python and Godot executable paths.

Install these build tools first:

| Tool | Version |
| --- | --- |
| JDK | 21 |
| Gradle | 9.6.1 via the included wrapper |
| Python | 3.13 |
| Godot editor | 4.5.1 |
| Android SDK | Command-line tools, platform 36, build-tools 36.0.0, platform-tools |

Gradle pins Android Gradle Plugin 9.5.3, Chaquopy 17.2.0 and Godot's Android
library 4.5.1. Android NumPy 1.26.2 is installed by Chaquopy automatically.
The first build needs Internet to download dependencies; playing does not.
No Android emulator is required to build the phone APK.

Set `JAVA_HOME` to your JDK directory and `ANDROID_HOME` to your SDK directory.
Add the JDK `bin` and SDK `cmdline-tools/latest/bin` directories
to PATH. Then install SDK components and accept their licenses:

```sh
sdkmanager 'platform-tools' 'platforms;android-36' 'build-tools;36.0.0'
sdkmanager --licenses
export CARDS_BUILD_PYTHON="$(command -v python3.13)"
python3.13 android/prepare.py /absolute/path/to/godot
```

`prepare.py` packages the game and its trained weights without copying desktop
match histories. A clean checkout uses the bundled seed model. A local checkout
with an active learned model packages those weights instead.

### Test build

```sh
./android/gradlew -p android assemblePhoneDebug
```

Output: `android/app/build/outputs/apk/phone/debug/app-phone-debug.apk`.
Copy it to your phone and open it. This installs **Cartas locales · CI** alongside
the distribution app and uses Android's local debug signing identity.

### Signed distribution build

For an existing distribution, restore its private `android/.signing/` directory
before building. For your own new distribution, the following script creates a
local signing identity once; it reuses an existing one:

For a new key, generate a unique password of at least 16 characters in a password
manager. Keep it separate from the keystore. Supply it as `CARDS_SIGN_PASSWORD`
for both commands and for future release builds. In Bash, use
`read -rs -p 'Signing password: ' CARDS_SIGN_PASSWORD` followed by
`export CARDS_SIGN_PASSWORD`. Run `unset CARDS_SIGN_PASSWORD` after building.
Existing local signing.properties files still work when the variable is unset.

```sh
python3.13 android/create_signing_key.py
./android/gradlew -p android assemblePhoneRelease
```

Output: `android/app/build/outputs/apk/phone/release/app-phone-release.apk`.
Keep a private backup of `android/.signing/` to sign future updates. It is excluded
from Git and must not be uploaded with source or release assets. An APK signed
with your own new key cannot update an app signed with the project's release key.
The script finds `keytool` through PATH or `JAVA_HOME`.

For an x86_64 emulator build, use `assembleEmulatorDebug`; this is not the ARM64
phone package. Automated boot and update checks are described in
[Installation and CI](../docs/ci.md) and [Updating](../docs/updates.md).

## Validate the local runtime

With NumPy installed in your desktop Python environment:

```sh
OPENBLAS_NUM_THREADS=1 python3.13 -m unittest discover -s games/shithead -t .
OPENBLAS_NUM_THREADS=1 python3.13 android/test_runtime.py
godot --headless --path interface --script tests/test_shithead.gd --quit-after 600
```

Runtime tests use temporary folders: they play and save a match, train locally,
and check that restart and source updates preserve personal data.

Artwork credits and third-party licenses are bundled in the APK.
See [Godot Android embedding](https://docs.godotengine.org/en/stable/tutorials/platform/android/embedding_in_android_projects.html)
and [Chaquopy](https://chaquo.com/chaquopy/doc/current/android.html) for upstream documentation.
