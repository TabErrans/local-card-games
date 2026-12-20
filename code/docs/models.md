# Models and selection

**English** · [Español](models.es.md)

The game uses **NumPy**, not Keras, TensorFlow or PyTorch. The project implements
the forward pass, backpropagation and Adam updates directly. This keeps the local
runtime small and the calculations inspectable. Godot renders the interface;
Python runs the rules and models, embedded inside the APK on Android.

| Shithead model | Architecture | Role |
| --- | --- | --- |
| Base | 52 inputs → 32 tanh units → 1 linear score | Preserved baseline |
| Estratega | 78 → 32 → 1 | Adds rank counts before and after a candidate move |
| Adaptive | 78 → 32 → 1 | Continues training from the selected model lineage |

The engine supplies legal actions. The network scores each action using the
player's own hand and observable information, including hand sizes, pile, deck
count and phase. It does not see the opponent's hidden card identities.
The largest score wins; scores are **not probabilities**. Brisca has a separate
NumPy network predicting net points in the next trick, not this Shithead policy.

Training reconstructs completed games, assigns discounted outcome targets and
minimizes mean squared error (MSE) using Adam. The selected objective is win +1,
loss −1, verified blocked-game draw −0.1, with discount 0.97 and no intermediate
card-count bonus. Historical experiments also tested progress-based rewards.

## Why select this objective?

The recorded experiment compared draw rewards 0, −0.1, −0.2 and −0.5 using the
same 10,000 simulated games, 1,000 validation games and 20 training epochs.
It selected −0.1 by total screening wins against Base and the previous model,
then tested on fresh seeds with paired seats:

| Matchup | Wins | Losses | Draws | Total |
| --- | ---: | ---: | ---: | ---: |
| Selected candidate vs Base | 683 | 265 | 52 | 1,000 |
| Selected candidate vs previous model | 651 | 276 | 73 | 1,000 |
| Previous model vs Base | 543 | 315 | 142 | 1,000 |

See the [aggregate report](model-selection.json) and
[experiment implementation](../tools/experiment_draw_rewards.py).
These are historical results for that candidate, not an unbeaten-model claim
or a fresh benchmark of every later adaptive update.

New installations start from `taberrans_v1.npz`, a frozen descendant of that
selected lineage after human-game updates. Existing installations retain their
own active weights. Local retraining uses eligible matches against the selected
lineage and keeps older matches archived. Both players' moves in each eligible
match produce training examples.

Updates run for 12 epochs, choose the trained checkpoint with the lowest
validation MSE, and activate it only if weights changed and MSE is no more than
3% above the previous model's. **This is a tolerance check, not proof of more
wins.** A new head-to-head benchmark is needed to call an updated model stronger.
Weights stay fixed during a match. See [training](../games/shithead/training.py),
[inputs](../games/shithead/network_inventory.py) and
[update acceptance](../games/shithead/learning.py).
