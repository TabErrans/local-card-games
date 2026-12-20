# Local history and training

**English** · [Español](history-transfer.es.md)

**Menu → Export history** creates a local JSON file. On Android, you can save a
copy using the system file picker or open the Share chooser. Nothing is sent
until you choose a destination, and you can cancel. On desktop, you can save
a copy to a folder of your choice.

The current source exports `local-cards-history` version 2 with English fields.
The published 0.4.0 APK exports version 1; imports accept both versions. Both preserve seeds, moves, deck,
variant, rules version, result and opponent model identity. Statistics count
only completed matches in the retained history, with draws counted separately.
They are not lifetime totals if records have been deleted or the storage limit
has stopped new matches from being saved.

From `code/`, using the installation's Python:

```sh
python -m games.shithead.transfer import /path/to/history.json
python -m games.shithead.transfer stats
```

Import accepts both version 1 (historical Spanish fields) and version 2. Match
identities remain stable across both formats. It validates and replays matches
before writing them, avoids duplicates
and respects the history limit. It does not change model weights or start
training. The existing training filter still applies: importing a match against
an unknown model does not automatically make it eligible. Selecting matches
against the best model also requires its identity and local model lineage
to be known.

Exports are independent copies. They are not deleted with the history and do
not count towards its storage limit. They can contain your decisions and
results; share only the copies you intend to give to others.

## Export and contribute, step by step

![Export history](images/history-export-en.png)

Actual desktop export dialog, shown with example data (12 matches). On Android, an additional **Share…** button opens the system share chooser.

1. Finish your match and open **Menu → Export history**.
2. Check the match count shown in **Training history**.
3. Choose **Save a copy…** and select a folder. Android also offers **Share…**;
   select your own destination to transfer the file to your PC.
4. Review the JSON before sharing. Keep the original export for import; do not
   edit match fields because integrity checks validate their identifiers.
5. Optionally ZIP the JSON and attach it to a new
   [Training history contribution issue](https://github.com/TabErrans/local-card-games/issues/new).
   State that you permit its use for project training and evaluation. Do not
   include unrelated files. There is no automatic upload or automatic inclusion
   of contributed histories in training.

The exporter selects game records, not account credentials or model weight files.
It includes timestamps, seeds, initial cards, action records, outcomes and opponent
weight identifiers. These can link matches together; your GitHub account also
identifies a public contribution. “No account required to play” does not mean
“anonymous public upload”. Importing histories does not bypass eligibility checks.
