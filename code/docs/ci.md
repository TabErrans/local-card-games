# Installation and CI

**English** · [Español](ci.es.md)

Build desktop ZIPs from `code/` with `python tools/package.py --platform linux`
or `--platform windows`. Building the Linux launcher requires a C compiler;
installing it does not. Both packages require Python 3.11+ on the target machine.
Linux also needs the `venv` module. Godot and NumPy do not need to be installed
in advance. The Godot download is checked against its official release checksum.

GitHub Actions runs these checks:

- **Native Linux and Windows:** extract the ZIP into a temporary folder whose
  path contains spaces, run the installer, test the engine and scenes, and start
  the same launcher used by double-clicking, in headless mode. This does not
  replace manual testing of the graphical interface.
- **Android:** build ARM64 and x86_64 APKs, install on a KVM emulator, open the
  game with embedded Python/NumPy, capture a screenshot, and reopen the app.
  The emulator uses two CPU cores, 2.5 GiB of RAM and a 6 GiB userdata partition
  on GitHub's runner, not the developer's computer. The job removes the unused
  .NET installation from that disposable runner to make space for the system image.
  Rendering uses the emulator's ANGLE/SwiftShader (`swangle`) backend. The test
  rejects Godot errors and blank or obscured screenshots, checking for the felt
  table and visible cards. The check uses ImageIO from the JDK.
  [Android rendering options](https://developer.android.com/studio/run/emulator-acceleration).

Jobs have time limits and retain packages and logs for seven days. Private
repository runs may consume the owner's Actions allowance. This project does
not configure billing or enable additional spending.

The CI APK is named **Cartas locales · CI** and has a separate application ID.
It installs alongside the regular app rather than updating it. Distribution
APKs must keep the original private signing key to update the app and preserve
its data. That key is never included in Git or CI.

Check the actual CI results before publishing a release. Having a workflow
file alone does not mean the tests have passed.

To verify a ZIP locally: `python tools/ci_desktop.py dist/PACKAGE.zip`.
The repository excludes personal matches, exports, signing keys and installed
runtimes. It includes a frozen initial model; reinstalling does not replace
an existing installation's active model.

## Static analysis before a major release

Before publishing a major release, check the [CodeQL run](https://github.com/TabErrans/local-card-games/actions/workflows/codeql.yml)
for the exact commit you plan to tag. Confirm that all four analyses completed,
review alerts and extraction warnings, and resolve or document outstanding
findings before publishing. If the code changes, check the new commit again.

CodeQL runs on pushes to main, pull requests targeting main and a weekly schedule.
You can also start a scan manually. The workflow scans Python, C and GitHub
Actions without compiling them. For Java it traces the Gradle Wrapper compiling
the Android phone debug variant and javac compiling the screenshot checker.
This step does not use a release signing key. CodeQL does not cover GDScript.
