# Local Card Games

**English** · [Español](README.es.md)

Play against a local AI, with no account or connection needed during games.
Includes Shithead, Brisca, French and Spanish decks, and English and Spanish UI.

<img src="code/docs/images/mobile-game.png" alt="Shithead in portrait mode" width="300">

## Open and play

Download and extract your platform's package into its own folder:

- **Linux:** double-click **Play**.
- **Windows:** double-click **Play.cmd**.
- **Android:** install the APK and open **Cartas locales**.

On desktop, you need Python 3.11 or newer. The first launch lets you choose a
language and install missing dependencies: Godot and NumPy. Installation needs
Internet; playing afterwards does not. The APK includes its dependencies.

The AI comes trained. Games are saved locally with a configurable storage limit.
Use **Menu** to view your stats or export your history; you decide whether and
where to share the file.

Source code lives in `code/`. [Installation and CI](code/docs/ci.md) ·
[History export](code/docs/history-transfer.md) ·
[Third-party credits](code/interface/CREDITS.md).

## License

Copyright © 2026 Brian Herreño. Original project code is licensed under
[GNU GPL v3.0](LICENSE) (`GPL-3.0-only`). Third-party code and artwork retain
their respective licenses; see [NOTICE](NOTICE).
