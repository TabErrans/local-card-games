# Maestro v1 vs Estratega

**Maestro won 706 games and Estratega won 490** in a fresh 2,000-game test.
Maestro won 59.03% of decisive games. Draws were common, so the full results
matter when interpreting that percentage.

| Test | Maestro wins | Estratega wins | Draws | Turn limit | Total |
|---|---:|---:|---:|---:|---:|
| Initial comparison | 736 | 470 | 0 | 794 | 2,000 |
| Fresh deals with repetition claims | 706 | 490 | 803 | 1 | 2,000 |

In the second test, Maestro won 35.30% of all games and Estratega won 24.50%.
Awarding one point for a win and half a point for a draw gives Maestro **55.40%**
of the available points in the 1,999 finished games. Of 1,000 paired deals,
Maestro had more wins on 379, Estratega on 222, and 399 were even.

## What changed in version 0.5.0

| Difficulty | Starting weights | Learns locally |
|---|---|---|
| Easy | Base | No |
| Medium | Estratega | No |
| Hard | Maestro | No |
| Adaptive (default) | Maestro | Yes |

Maestro keeps Estratega's 78 → 32 → 1 architecture. Adaptive starts from
Maestro on both new and upgraded installations. It updates a separate checkpoint
using eligible Adaptive games. Hard always uses the same fixed weights.
After each eligible match, Adaptive retrains on all eligible games in this line.
New weights must change and have validation mean squared error no greater than
1.03 times that of the last accepted weights. Otherwise the previous weights
remain active. This threshold measures prediction error, not win rate.

Earlier checkpoints and histories stay on disk. Existing games retain their
opponent, so a saved Hard game against Estratega resumes as Medium.

## Training and evaluation

Training started directly from [Estratega v1](../games/shithead/models/estratega_v1.npz).
Replaying 91 human matches (71 Adaptive and 20 Easy) yielded 7,725 examples
from both players. The [training code](../games/shithead/training.py) used Adam
for 12 epochs at a learning rate of 0.0003 with batches of 512, discount 0.97
and terminal rewards of +1, −1 and −0.1 for wins, losses and draws. The checkpoint
with the lowest validation error on the bundled terminal-reward validation set
became [Maestro v1](../games/shithead/models/maestro_v1.npz). The private match
export stays local.

Both tests used the French deck, classic rules, transparent threes and a
1,200-turn limit. Each deal was played twice with seats reversed. Neither test
used training deals. The initial test (seeds 72,310,000–72,310,999) left the
optional draw claim unused. The second test (81,500,000–81,500,999) claimed a
draw as soon as the same position appeared three times. The deals also changed,
so the difference between rows cannot be attributed solely to the draw rule.

To repeat the second test from the repository root with Python and NumPy, run

```sh
python3 code/tools/benchmark_maestro.py
```

The [benchmark](../tools/benchmark_maestro.py) prints outcomes from Maestro's
perspective and a histogram of wins minus losses per paired deal. It uses
the published weights and requires no personal history. These results cover
one opponent and one ruleset. Performance against people, other decks and
future Adaptive checkpoints remains unmeasured.
