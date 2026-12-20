# Local Card Games

[![Linux · Windows · Android](https://github.com/TabErrans/local-card-games/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/TabErrans/local-card-games/actions/workflows/ci.yml)
[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue)](LICENSE)

**English** · [Español](README.es.md)

[Download Android APK](https://github.com/TabErrans/local-card-games/releases/tag/v0.4.0) · [Build an APK](code/android/README.md)

![Playing cards connected to a neural network](code/docs/images/cards-neural-cover.png)

Play **Shithead** against a local AI, with no account or connection needed during games.
French and Spanish decks are available, with an English or Spanish interface.

**Experimental games:** Brisca is an agent-playground prototype for future
development, not the main supported game. It includes a rules engine, a random-agent
replay and a separate neural-player prototype. The replay is not a match between
two neural networks.

<details>
<summary>In-game screenshot</summary>

<img src="code/docs/images/mobile-game.png" alt="Shithead in portrait mode" width="300">

</details>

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
[Updating](code/docs/updates.md) ·
[History export](code/docs/history-transfer.md) ·
[Third-party credits](code/interface/CREDITS.md).

## Local neural players

The networks use **Python and NumPy**, with training and inference implemented
in the project—not Keras, TensorFlow or a remote AI service. Shithead's Base
network has **52 → 32 → 1** units; Estratega and Adaptive use **78 → 32 → 1**,
including the cards retained after each possible move. Each legal move receives
a score, and the highest score is played.

The selected training objective rewards wins and mildly penalizes draws.
Its candidate won **683 of 1,000 games against Base** in the recorded comparison.
Adaptive continues learning from eligible human matches, but each update is
checked by prediction error, not a new tournament: newer does not guarantee
stronger. [Models, training and selection evidence](code/docs/models.md).

## License

Copyright © 2026 Brian Herreño. Original project code is licensed under
[GNU GPL v3.0](LICENSE) (`GPL-3.0-only`). Third-party code and artwork retain
their respective licenses; see [NOTICE](NOTICE).
