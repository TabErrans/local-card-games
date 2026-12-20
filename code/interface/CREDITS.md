# Third-party credits and review

**English** · [Español](CREDITS.es.md)

- [Card Framework](https://github.com/chun92/card-framework), declared version
  1.4.0, by Hyunjoon Park. MIT license retained in
  [addons/card-framework/LICENSE](addons/card-framework/LICENSE).
  Vendored from the upstream main-branch ZIP. The game reuses Card,
  CardContainer, CardManager and their movement logic. No upstream installer
  or download script was executed.
- [Spanish playing cards](https://github.com/gjenkins20/spanish-playing-cards-svg):
  original artwork by Basquetteur (Wikimedia Commons), vector distribution by
  gjenkins20, licensed under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
  SVG files are unmodified. The upstream [README](assets/spanish/README.md)
  is retained.
- French deck: simple images generated locally for this prototype, with symbols
  and lettering rendered using DejaVu Sans. These are not Kenney assets.

A static review of the included framework scripts and scenes found no network
calls, downloads, process execution, native library loading or file writes.
JsonCardFactory reads local JSON and images from configured paths; this game
uses fixed paths within its project. The Spanish SVGs were inspected for scripts,
foreignObject elements, external images and external href references; none were
found. This was not a formal security audit or a guarantee of defect-free code.

The game uses bundled resources and does not contact GitHub during play.
The desktop installer may download missing dependencies during initial setup.
