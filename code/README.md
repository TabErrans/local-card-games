# Local Card Games · source

**English** · [Español](README.es.md)

For installation, use the [project README](../README.md): double-click **Play**
on Linux or **Play.cmd** on Windows. The [Android guide](android/README.md)
explains APK installation and building. Games and learning run locally.

```text
decks/       Shared card/deck definitions
engine/      Shared shuffle, process bridge and historical data compatibility
games/
  brisca/    Brisca rules, neural network, training and data
  shithead/  Shithead rules, neural networks, training and data
interface/   Godot scenes, controls, translations, images and card framework
docs/        Guides and development notes
```

Run from this directory after installing Python, NumPy and Godot:

```sh
godot --path interface
python3 -m games.brisca.demo
OPENBLAS_NUM_THREADS=1 python3 -m unittest discover
```

**Shithead is the supported playable game.** Brisca remains an experimental
agent playground for future development; its replay uses random agents and its
neural-player prototype is separate.

The shared deck API has English names and values:

```python
from decks.deck import Card, deck

french = deck("french", shuffle=True, seed=42)
spanish = deck("spanish", include_eights_and_nines=True)
print(french[0].suit, french[0].value)
```

Each game defines its own card points, rank and rules. Shithead includes the
French 52-card deck and Spanish 40/48-card decks. The initial swap phase is part
of training. Base, Estratega and Maestro are fixed opponents. Adaptive starts from Maestro and
learns from eligible completed human matches. Weights never change mid-match.
See [model inputs and selection](docs/models.md).

Implementation identifiers, comments and new JSON fields use English. Spanish
UI text lives in translation resources. Legacy field aliases, historical test
fixtures, stable model IDs and existing filenames are retained where needed to
read older installations; [compatibility details](docs/english-code.md).
