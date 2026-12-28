# Contributing to Local Card Games

English and Spanish are welcome. Use [Discussions](https://github.com/TabErrans/local-card-games/discussions)
for questions about rules, strategy or the learning experiment.

## Report a problem

[File a gameplay or installation bug](https://github.com/TabErrans/local-card-games/issues/new?template=bug.yml)
with your platform, game version, expected result and the smallest sequence of actions
that shows the problem. For a disputed turn, include the deck, rules, pile and last moves.
[Suggest a feature](https://github.com/TabErrans/local-card-games/issues/new?template=feature.yml)
by describing the player experience you want to improve.

Report suspected vulnerabilities [privately](SECURITY.md). Keep passwords, signing keys,
local saves and personal histories out of issues and code changes.
For an optional training contribution, first [review what an export contains](code/docs/history-transfer.md)
and [how public sharing works](PRIVACY.md).

## Change the game

1. Fork the repository, create a branch from the latest main and keep the change focused.
2. Follow the surrounding Python or GDScript style. Update both interface languages for player-facing changes.
3. Include tests for new behavior and a regression test for bug fixes. Use synthetic fixtures with fixed seeds.
4. Open a pull request against main. Describe what changed, how to reproduce it and which checks you ran.
   For visual changes include a screenshot or short recording without personal data.
5. Check the CI results. Ask another maintainer to review sensitive changes such as
   installer, signing, history import or workflow updates. Independent review is encouraged and optional.

Use the [installation guide](code/docs/install.md) for setup. From a clean checkout with
Python and NumPy installed, run the engine tests from the repository root.

```sh
cd code
python3 -m unittest discover
```

For UI work, use the [desktop and Android test guide](code/docs/ci.md).
Check touch gestures on a portrait screen and verify that existing matches still load.
Use the separate debug app for Android tests. You do not need the official signing key.

## Licensing

Only submit work you can share under the [project license](LICENSE).
Include source, author and license details for third-party assets and check the
[existing credits](code/interface/CREDITS.md). Keep generated build outputs out of commits.
