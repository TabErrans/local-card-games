# English code and historical data

Implementation names and new record fields use English: `Card`, `deck`,
`Game`, `Network`, `kind`, `suit`, `value`, `seed`, `moves`, `french` and `spanish`.
The rules, deck ordering, numeric card IDs, feature ordering and pretrained
NumPy arrays are unchanged.

Historical Spanish keys and enum values are accepted at JSON read boundaries
through `engine/legacy_schema.py` and the matching Godot decoder. Original saved
files are not rewritten during normalization. Spanish strings in those aliases
and in historical regression fixtures are intentional, not untranslated logic.
Spanish interface messages are in `interface/i18n/es.json`; `en.json` also
translates messages found in historical replays.

Paths such as `activo.json`, `aprendizaje.json`, `shithead_actual.json`, preserved
Brisca weight filenames and `aprendido-*` checkpoint IDs remain stable. The
Godot application name also stays unchanged because it determines the user's
data directory. Changing these identifiers would disconnect existing progress.

History exports now use schema version 2 with English fields. Imports accept
versions 1 and 2, replay with each record's original rules and retain the same
match identity, preventing duplicate imports across the migration. Original
histories, model checkpoints and processed-history hashes remain intact.

`test_english_schema.py` replays six synthetic pre-refactor matches (526 choices),
checks selected feature vectors and scores, verifies historical export IDs and
imports, and tests reading older active-model metadata. It also checks that
Python and Godot use identical aliases. No personal matches are bundled.
