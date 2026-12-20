# Local history and training

**English** · [Español](history-transfer.es.md)

**Menu → Export history** creates a local JSON file. On Android, you can save a
copy using the system file picker or open the Share chooser. Nothing is sent
until you choose a destination, and you can cancel. On desktop, you can save
a copy to a folder of your choice.

The `local-cards-history` format, version 1, preserves seeds, moves, deck,
variant, rules version, result and opponent model identity. Statistics count
only completed matches in the retained history, with draws counted separately.
They are not lifetime totals if records have been deleted or the storage limit
has stopped new matches from being saved.

From `code/`, using the installation's Python:

```sh
python -m games.shithead.transfer import /path/to/history.json
python -m games.shithead.transfer stats
```

Import validates and replays matches before writing them, avoids duplicates
and respects the history limit. It does not change model weights or start
training. The existing training filter still applies: importing a match against
an unknown model does not automatically make it eligible. Selecting matches
against the best model also requires its identity and local model lineage
to be known.

Exports are independent copies. They are not deleted with the history and do
not count towards its storage limit. They can contain your decisions and
results; share only the copies you intend to give to others.
