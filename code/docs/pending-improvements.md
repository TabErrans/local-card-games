# Pending improvements and release history

## How to use this list

Record small improvements here while testing the game. Group them into an update
once enough changes have accumulated and the user decides to prepare a release.
Adding an item to this list does not trigger implementation or an APK build.

## 0.5.3 · Code quality and testing

- [ ] Enable `-Wall -Wextra` when compiling the Linux launcher with GCC in
  `code/tools/package.py`. Review the warnings and fix the issues they reveal.
- [ ] Add a Python linter to continuous integration (CI) and document how to run
  it locally. Fix warnings or explain any exceptions.
- [ ] Expand Python tests for `decks`, `engine` and `games`. Aim to raise statement
  coverage from 65.7% to 85% and branch coverage from 56.4% to 80%.
- [ ] Measure coverage automatically in CI and publish a GitHub badge that
  identifies which code the measurement covers.

## Completed on main since 0.5.2.1

These changes affect the repository and build process. The published 0.5.2.1
downloads have not changed.

- [x] Add a VirusTotal workflow and link the detection counts to reports for
  the Android, Windows and Linux downloads.
- [x] Enable CodeQL, Dependabot, OpenSSF Scorecard and protection against
  deleting or force-pushing to main.
- [x] Pin CI actions and Python packages by hash. Update the Android build
  to Gradle 9.6.1 and Android Gradle Plugin 9.5.3.
- [x] Keep passwords for newly generated Android signing keys out of local
  properties files. Document how to verify the official APK certificate.
- [x] Add English gameplay GIFs, the AI progress dashboard, GitHub Discussions,
  issue forms and contributor, privacy and security guides.

## Release history

When publishing a release, move its completed items here, link the release
and keep any remaining checks open.

### [0.5.2.1](https://github.com/TabErrans/local-card-games/releases/tag/v0.5.2.1) · 28 December 2026

- [x] Let players swipe face-down cards. Keep each card hidden until the player
  commits the move and allow a drag back to cancel.
- [x] Hide the bottom action button during play to make room for larger mobile
  cards and pile messages. Keep the controls for setup and starting another game.

### [0.5.2](https://github.com/TabErrans/local-card-games/tree/v0.5.2) · 28 December 2026 · Superseded by 0.5.2.1

- [x] Animate the shuffle and deal face-down cards, face-up cards and hands
  in sequence before moving the draw pile into place.
- [x] Support dragging to swap cards during setup and swiping to play a card
  or a selected group.
- [x] Show the player’s last move, what happened to the pile and who plays next.
- [x] Allow scrolling from menu options, enlarge the Developer close button
  and separate move scores and decisions into readable rows.
- [x] Provide direct downloads for Android, Windows and Linux, including
  desktop launchers that guide players through installation.

### [0.5.1](https://github.com/TabErrans/local-card-games/releases/tag/v0.5.1) · 28 December 2026

- [x] Correct Spanish suit labels for French and Spanish decks in tooltips and
  the Developer view.
- [x] Explain when the AI clears the pile and takes another turn.
- [x] Display the installed version at the bottom of the game menu.

### [0.5](https://github.com/TabErrans/local-card-games/releases/tag/v0.5) · 28 December 2026

- [x] Train Maestro from Estratega using 91 human matches and publish a
  [2,000-game comparison](maestro.md) with seats reversed on each deal.
- [x] Assign Base to Easy, Estratega to Medium and Maestro to Hard.
- [x] Make Adaptive the default. Start from Maestro and learn locally after
  eligible matches, keeping the 3% validation error tolerance.
- [x] Translate the implementation into English while preserving existing saves.

### [0.4.0](https://github.com/TabErrans/local-card-games/releases/tag/v0.4.0) · 20 December 2026

- [x] **Show the AI’s face-down card before it picks up the pile.**
  - When the AI revealed a card it could not play, it picked up the pile too
    quickly for the player to see the card.
  - Show the revealed card face up on the table long enough for the player to
    recognize it. Then show the AI picking up the pile, including that card,
    as in a physical game.
  - Keep the existing rules and resolve the move automatically. Block new moves
    during the pause and avoid recording duplicate actions in the match history
    or training data.
  - The pause lasts 1.6 seconds and can be adjusted after testing on a phone.
  - Verify that the player can identify an unplayable card during the face-down
    phase before it moves into the AI’s hand with the pile.

- [x] **Close the menu by tapping outside it or pressing Menu again.**
  - A click or tap outside the open panel should close it.
  - The Menu button should toggle the panel open and closed.
  - Closing the menu must never select or play a card underneath it. Test both
    ways of closing the menu on desktop and mobile.

- [x] **Make the mobile menu easier to read and tap.**
  - Increase the font size, button height and touch target size.
  - Space options far enough apart to prevent accidental taps with larger fingers.
  - Keep the menu scrollable so every option is accessible without shrinking
    the text. Check the layout on a Pixel 7 in portrait mode.

- [x] **Show player statistics.**
  - Show wins and losses from the local match history.
  - Count draws and stalemates separately from losses.
  - Exclude unfinished games from final results.
  - Explain when the figures cover only retained history, so players know
    that totals may be incomplete if the game stopped saving matches.

- [x] **Export match history for sharing and training (“Share to train”).**
  - Create a local file of saved matches that players can transfer to a PC
    to prepare training data.
  - Preserve seeds, moves, rules, variants, deck, result and the exact opponent
    model identifier. Include a file format version.
  - Let players save the file or open the Android share chooser. They can
    select a destination or cancel.
  - Keep exports local unless the player chooses to share them. Do not add
    automatic uploads, remote services or an API to the game. Exporting must
    preserve match history and must not start training.
  - Document the format and verify that a PC can read and replay exported
    matches while preserving the original model and rules identifiers.
  - On import, prevent duplicates and apply the existing training filter.
    Sharing a match does not automatically make it eligible for training.

#### 0.4.0 verification

Automated tests passed for the game engine, import and export, menu behavior
and the card reveal animation. Touch controls and the Android share chooser
still need testing on a physical Pixel 7.
