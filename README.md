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
network has **52 → 32 → 1** units; Estratega uses **78 → 32 → 1** in both fixed and Adaptive learning modes,
including the cards retained after each possible move. Each legal move receives
a score, and the highest score is played.

The selected training objective rewards wins and mildly penalizes draws.
Its candidate won **683 of 1,000 games against Base** in the recorded comparison.
Adaptive continues learning from eligible human matches, but each update is
checked by prediction error, not a new tournament: newer does not guarantee
stronger. [Models, training and selection evidence](code/docs/models.md).

<details>
<summary>Export your history</summary>

![Export history](code/docs/images/history-export-en.png)

Desktop dialog with example data. Android also offers **Share…**.

</details>

## Learning experiment and contributing games

**Hypothesis:** does continuing to train Estratega on accumulated human matches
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
Android). Review the file, then open a [GitHub issue](https://github.com/TabErrans/local-card-games/issues/new)
titled “Training history contribution” and attach the JSON in a ZIP, stating that
you permit its use for this project's training and evaluation. Sharing is optional
and manual. Files include moves, results, timestamps and weight identifiers;
a public GitHub contribution is linked to your account, so we do not promise
complete anonymity. [Export steps and data details](code/docs/history-transfer.md).

Research context: [Singh's Briscola thesis](https://thesis.unipd.it/handle/20.500.12608/45650)
studies DQN/PPO for two-player card selection against random and rule-based
opponents. Its abstract establishes the setup; we have not verified the full
results. [Deep Q-learning from Demonstrations (Hester et al., 2018)](https://arxiv.org/abs/1704.03732)
studies learning from human demonstrations in Atari, not cards. The first relates
to the game setting; the second to using human experience. Neither establishes
our Shithead hypothesis, and our NumPy training is not an implementation of DQN,
PPO or DQfD.

## License

Copyright © 2026 Brian Herreño. Original project code is licensed under
[GNU GPL v3.0](LICENSE) (`GPL-3.0-only`). Third-party code and artwork retain
their respective licenses; see [NOTICE](NOTICE).
