# Player privacy

Local Card Games runs matches and Adaptive training on your device. You can play
without creating an account. The game has no built-in analytics or automatic match uploads.
Desktop installation may contact download servers to obtain missing dependencies.

## What stays on your device

The game uses local settings, saved matches, statistics, match history and learned
model weights. History can include dates, deal seeds, card decisions, results, game
rules and model identifiers. Use the in-game storage limit to control retained history.
Model weights and previously exported copies are separate from the history.

## What you choose to share

**Menu → Export history** creates a copy. On Android you can choose a destination
or a sharing app. That destination controls its own copy. Review the file first.
A GitHub issue is public and linked to your account. Other people can download
attachments. You can report a gameplay problem without uploading a history.

Delete unwanted exported copies wherever you saved them. Clearing Android app
storage removes local progress. Back up anything you want to keep first.
On desktop, check the game data directory and any separate backups.

The project submits public release packages to VirusTotal, never your local
game history. GitHub hosts the source, discussions and reports under its own
[privacy statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement).

[Export details](code/docs/history-transfer.md) · [Report a privacy problem privately](https://github.com/TabErrans/local-card-games/security/advisories/new)
