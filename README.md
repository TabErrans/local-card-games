# Local Card Games

**English** · [Español](README.es.md) · Play **Shithead** against an AI that learns on your device. Choose a French or Spanish deck.

## Download and play · 0.5.2.1

<p align="center">
  <a href="https://github.com/TabErrans/local-card-games/releases/download/v0.5.2.1/Cartas-locales-0.5.2.1.apk"><img src="code/docs/images/play-android.svg" width="32%" alt="Android APK"></a>
  <a href="https://github.com/TabErrans/local-card-games/releases/download/v0.5.2.1/LocalCards-0.5.2.1-Windows-x64.zip"><img src="code/docs/images/play-windows.svg" width="32%" alt="Windows ZIP"></a>
  <a href="https://github.com/TabErrans/local-card-games/releases/download/v0.5.2.1/LocalCards-0.5.2.1-Linux-x64.zip"><img src="code/docs/images/play-linux.svg" width="32%" alt="Linux ZIP"></a>
</p>
<p align="center">
  <img src="code/docs/images/deal-en.gif" width="32%" alt="Shuffle and deal">
  <img src="code/docs/images/play-features-en.svg" width="32%" alt="Free to play · No ads · No account · No tracking · Play offline">
  <img src="code/docs/images/play-en.gif" width="32%" alt="Swipe to play two fives">
</p>

[![Linux · Windows · Android](https://github.com/TabErrans/local-card-games/actions/workflows/ci.yml/badge.svg?branch=main&event=push)](https://github.com/TabErrans/local-card-games/actions/workflows/ci.yml)
[![CodeQL](https://github.com/TabErrans/local-card-games/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/TabErrans/local-card-games/actions/workflows/codeql.yml)
[![Dependabot Updates](https://github.com/TabErrans/local-card-games/actions/workflows/dynamic/dependabot/dependabot-updates/badge.svg?branch=main)](https://github.com/TabErrans/local-card-games/actions/workflows/dynamic/dependabot/dependabot-updates)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/TabErrans/local-card-games/badge)](https://scorecard.dev/viewer/?uri=github.com/TabErrans/local-card-games)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18932/badge)](https://www.bestpractices.dev/en/projects/18932/passing)
[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue)](LICENSE)
[![VirusTotal Android 0/63](https://img.shields.io/badge/VirusTotal_Android-0%2F63-brightgreen)](https://www.virustotal.com/gui/file/c42e928b4fa10f4e8e1db0751cae9b34c46426ed2c80c979a4085360846480a8) [![VirusTotal Windows 0/62](https://img.shields.io/badge/VirusTotal_Windows-0%2F62-brightgreen)](https://www.virustotal.com/gui/file/dd08740b05f35cadc27344c072e80e13689bac1f161fe2c026eccb9992cb61c4) [![VirusTotal Linux 0/65](https://img.shields.io/badge/VirusTotal_Linux-0%2F65-brightgreen)](https://www.virustotal.com/gui/file/be17b6926689aef04b0c493aa4607e1314935182150ba71377b99c7f38754077)

[AI progress](code/docs/dashboard.md) · [Discussions](https://github.com/TabErrans/local-card-games/discussions) · [Report a bug](https://github.com/TabErrans/local-card-games/issues/new?template=bug.yml) · [Suggest a feature](https://github.com/TabErrans/local-card-games/issues/new?template=feature.yml) · [Privacy](PRIVACY.md) · [Verify the APK](SECURITY.md#verify-the-official-android-app)

## Privacy and installation

The Android APK requests no internet permission. Your games are saved on your
device, and the Adaptive AI learns there too. You decide whether to export
and share your match history.

The official APK is digitally signed. You can [verify the signature](SECURITY.md#verify-the-official-android-app),
[check the VirusTotal scan](https://www.virustotal.com/gui/file/c42e928b4fa10f4e8e1db0751cae9b34c46426ed2c80c979a4085360846480a8) or read the [privacy policy](PRIVACY.md).

### Install on Android 7.0 or later (ARM64)

1. Tap **Android** above and open **Cartas-locales-0.5.2.1.apk** from **Downloads**.
2. Because the APK comes from GitHub, Android may ask for permission to install it.
   If prompted, tap **Settings**, temporarily enable **Allow from this source**
   for the browser or file manager you used, then go back. On Android 7, the setting is called
   **Unknown sources**. Keep Play Protect on.
3. Tap **Install** or **Update**. If you already play, keep the existing app installed
   to preserve your games and what the AI has learned.
4. If you enabled that permission, turn it off again in **Settings**. Open **Cartas locales** and choose your language.

### Windows and Linux (x64)

Extract the entire ZIP and open the `LocalCards`
folder. Double-click **Play.cmd** on Windows or **Play** on Linux. Choose your
language and select **Install**. Use the same launcher to play next time.
You need Python 3.11 or newer and internet access to install missing dependencies.
If Linux blocks the launcher, run `chmod +x Play && ./Play` in that folder.

[All downloads and checksums](https://github.com/TabErrans/local-card-games/releases/tag/v0.5.2.1) · [Update without losing games](code/docs/updates.md) · [Build an APK](code/android/README.md)

**Experimental games:** Brisca is an agent-playground prototype for future
development, not the main supported game. It includes a rules engine, a random-agent
replay and a separate neural-player prototype. The replay is not a match between
two neural networks.

<details>
<summary>In-game screenshot</summary>

<img src="code/docs/images/mobile-game.png" alt="Shithead in portrait mode" width="300">

</details>

## What’s new in 0.5.2.1

Watch the deck shuffle and deal. During setup, drag a hand card onto a face-up
card to swap them. Swipe up to play one card or select a matching group and
swipe one of the selected cards. The table shows who picked up or cleared
the pile and who plays next. Find your version at the bottom of the Shithead menu.

The AI comes trained. Games are saved locally with a configurable storage limit.
Use **Menu** to view your stats or export your history; you decide whether and
where to share the file.

Source code lives in `code/`. [Installation and CI](code/docs/ci.md) ·
[Updating](code/docs/updates.md) ·
[History export](code/docs/history-transfer.md) ·
[Third-party credits](code/interface/CREDITS.md).

## Local neural players

**Shithead difficulties** · Easy uses Base, Medium uses Estratega and Hard uses
Maestro. **Adaptive is the default** and starts learning locally from Maestro.

### From Estratega to Maestro with 91 human matches

We trained Estratega on **91 games against a human player** (71 Adaptive and
20 Easy). Both players’ moves provided 7,725 training examples. Maestro uses
the same network architecture as Estratega with the resulting weights.

On 1,000 fresh deals played twice with seats swapped, **Maestro won 216 more
games than Estratega**. Maestro won 59.03% of the 1,196 games with a winner
and 35.30% of all games.

![Maestro won 706 games and Estratega won 490. There were 803 draws and one unfinished game.](code/docs/images/maestro-en.svg)

With one point per win and half a point per draw, Maestro earned **55.40%**
of the points in 1,999 finished games. This test used the French deck,
classic rules and transparent threes. Later Adaptive updates are evaluated
by prediction error and may perform differently.

[Models and training](code/docs/models.md#maestro-v1) · [Full results and reproducible benchmark](code/docs/maestro.md)

<details>
<summary>Export your history</summary>

![Export history](code/docs/images/history-export-en.png)

Desktop dialog with example data. Android also offers **Share…**.

</details>

## Learning experiment and contributing games

**Hypothesis:** does continuing to train the simple Estratega MLP on accumulated human matches
improve its Shithead play compared with its frozen starting weights? Improvement
is an open question, not a promised feature. Adaptive updates weights of the same
78 → 32 → 1 model; match histories are its training data.

Mobile learning stays lightweight: all accumulated eligible matches remain in
training. Updated weights are accepted only if they change and validation MSE is
no more than 3% above the last accepted weights. Otherwise those accepted weights
remain active. This does **not** guarantee the best historical win rate, and a
rejected update does not identify a bad match or automatically exclude matches.

With enough histories (for example 500–1,000 matches), we plan separate PC
experiments: grouped cross-validation by complete match, repeated training from
the same starting weights, and evaluation on held-out deals against fixed rivals
with alternating seats. Histories from multiple volunteers would broaden the
experience. Analyses can compare training with and without particular match
groups, retaining records and tagging exclusions rather than deleting them.
These are planned research tools, not extra work performed by the mobile app.

Want to contribute? Use **Menu → Export history → Save a copy…** (or **Share…** on
Android). Review the file, then open a [GitHub issue](https://github.com/TabErrans/local-card-games/issues/new?template=history.yml)
titled “Training history contribution” and attach the JSON in a ZIP, stating that
you permit its use for this project's training and evaluation. Sharing is optional
and manual. Files include moves, results, timestamps and weight identifiers;
a public GitHub contribution is linked to your account, so we do not promise
complete anonymity. [Export steps and data details](code/docs/history-transfer.md).

The current experiment uses only the simple Estratega MLP. [Reading and possible future PC experiments](code/docs/models.md#reading-for-future-pc-experiments) are separate from the implemented game.

## License

Copyright © 2026 Brian Herreño. Original project code is licensed under
[GNU GPL v3.0](LICENSE) (`GPL-3.0-only`). Third-party code and artwork retain
their respective licenses; see [NOTICE](NOTICE).
