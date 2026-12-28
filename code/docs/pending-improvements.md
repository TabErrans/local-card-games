# Pending improvements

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

## 0.4.0 · Completed improvements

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

### 0.4.0 verification

Automated tests passed for the game engine, import and export, menu behavior
and the card reveal animation. Touch controls and the Android share chooser
still need testing on a physical Pixel 7.
