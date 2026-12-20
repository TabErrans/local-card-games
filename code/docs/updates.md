# Updating without losing your games

**English** · [Español](updates.es.md)

**Android:** open the newer distribution APK and choose Update. Keep the existing
app installed: uninstalling or clearing its storage removes local data.
The new APK must have the same application ID and signing certificate, with a
higher version code. The local 0.3.0 and 0.4.0 distribution APKs have been checked:
both use `org.localcards.play` and the same certificate, with version codes 3 and 4.

The **CI app** has a separate ID and cannot update the regular app. Android CI
uses a lower-version test build, saves synthetic history, custom model weights,
settings and a current game, then performs `adb install -r` with the newer build.
It checks that those files survive and that bundled Python code is refreshed.
This verifies the update mechanism; the lower-version CI fixture is built from
current sources, not the historical ARM64 0.3.0 release. Testing that exact
distribution APK upgrade on a real phone remains a separate check.

**Windows/Linux:** close the game and extract the new package into the same
`LocalCards` folder, replacing program files. Keep `code/.runtime`, personal
game data and learned model folders. The distribution ZIP excludes personal
history and learned checkpoints. Open **Play** / **Play.cmd** again; changed
Godot resources are reimported automatically. Extracting to a new folder creates
a separate engine/data installation rather than migrating the old one.

Desktop CI tests replacement in the same folder and a second installer run,
checking that synthetic history, custom weights, the active model, storage
settings, exports, language and saved game remain unchanged.

There is no background auto-updater. Updates are installed manually; the game
does not download new versions during play. Compatibility with every future
rules/data-format change is not assumed by these tests.
