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
| Maestro | 78 → 32 → 1 | Estratega weights fine-tuned on 91 human matches |


The engine supplies legal actions. The network scores each action using the
player's own hand and observable information, including hand sizes, pile, deck
count and phase. It does not see the opponent's hidden card identities.
The largest score wins; scores are **not probabilities**. Brisca has a separate
NumPy network predicting net points in the next trick, not this Shithead policy.

## What do 52 → 32 → 1 and 78 → 32 → 1 mean?

Each **candidate legal action** gets its own input vector. The 32 hidden units
combine those numbers through `tanh` (each hidden output lies between −1 and 1).
The final **1** means one output number, not a score out of one. Its linear output
is unbounded and is compared with the scores of the other legal actions.

## What each model sees

Base's 52 inputs are grouped below, using **one-based positions**:

| Positions | Information |
| --- | --- |
| 1–8 | Own and opponent hand counts, face-up counts and remaining hidden-card counts; stock count and pile size |
| 9–10 | Effective pile rank and number of matching printed ranks at the top of the pile |
| 11–13 | Whether the current phase uses hand, face-up or face-down cards |
| 14–15 | Whether the candidate picks up the pile or reveals a hidden card |
| 16–20 | Candidate rank, number of cards, whether its rank is 2 or 10, and whether it burns the pile |
| 21–24 | Own hand's count of special cards (2/3/10), average rank, and each player's total remaining cards |
| 25–51 | Setup-action flag, then two 13-rank counts describing the proposed face-up cards and retained hand; zero outside setup |
| 52 | Whether automatic four-of-a-kind removal from the hand is enabled |

Counts and ranks are scaled by fixed constants in
[Base's input encoder](../games/shithead/network.py); they are not probabilities.
The setup rank buckets use Ace, 2, …, King, and counts are divided by three.

**Estratega keeps all 52 inputs and adds 26:**

| Positions | Extra information |
| --- | --- |
| 53–65 | Counts of each rank in the currently playable known cards: hand, or face-up cards when the hand is empty |
| 66–78 | Counts of each rank retained after the candidate action |

These two histograms use **2, 3, 4, …, King, Ace**, with each count divided by four.
For example, with two threes, the current three bucket is `0.5`. Playing one
leaves `0.25`; playing both leaves `0`. This gives Estratega an explicit description
of what it keeps when splitting a group, which Base lacks during normal play.
During setup it considers the proposed retained hand; for pickup it includes the
known pile. This is measured **before unknown draws, hidden-card reveals and
automatic four-card removals**, not a prediction of the entire next turn.
It neither reveals the opponent's hidden identities nor supplies a full memory
of previously played cards. See the [78-input encoder](../games/shithead/network_inventory.py).

## Maestro v1

Maestro starts directly from [Estratega v1](../games/shithead/models/estratega_v1.npz).
It keeps the 78 inputs, 32 hidden tanh units and linear output. Replaying 71
Adaptive and 20 Easy games against a human provided 7,725 examples from both
players. Training used Adam for 12 epochs with a learning rate of 0.0003 and
batches of 512. The trained checkpoint with the lowest mean squared error
on the validation set became [Maestro v1](../games/shithead/models/maestro_v1.npz).

In the [head-to-head test](maestro.md), Maestro won 706 games and Estratega
won 490. Repetition claims produced 803 draws and one game hit the turn limit.
This result measures the strength of this checkpoint against Estratega.

Hard keeps Maestro frozen. Adaptive, the default mode, starts from those same
weights and saves updates separately. After each eligible match, it accepts
changed weights if validation error is at most 3% above the last accepted
checkpoint’s error.

## Fixed opponents and Adaptive

- **Easy · Base** uses the original 52 inputs.
- **Medium · Estratega** uses the fixed 78-input reference weights.
- **Hard · Maestro** uses [Estratega trained on 91 games](maestro.md).
- **Adaptive** starts from Maestro and updates the same 78-input architecture
  using local matches. Hard games stay outside this training set.

After an eligible completed human match against Adaptive, the game automatically
saves it and queues local retraining. No manual training button is required.
Only matches against the selected lineage enter this learning scope; both players'
moves supply examples. A new eligible match triggers training on **all accumulated
eligible saved matches**, not only the latest one. Previously processed matches
do not trigger another run by themselves. One training job runs at a time. Accepted weights apply to
a later match, never halfway through the current one. On Android, pending saved
matches resume processing on next launch if the app process was stopped.
A full history allowance prevents saving further matches and therefore learning
from those unsaved matches.

“Best weight version” refers to the lineage selected by the comparison below. Adaptive
does **not** run a tournament after every human match: its automatic acceptance
check uses validation error. More retraining can improve play, but is not a
promise that every accepted checkpoint wins more often.

Training reconstructs completed games, assigns discounted outcome targets and
minimizes mean squared error (MSE) using Adam. The selected objective is win +1,
loss −1, verified blocked-game draw −0.1, with discount 0.97 and no intermediate
card-count bonus. Historical experiments also tested progress-based rewards.

## Why select this objective?

The recorded experiment compared draw rewards 0, −0.1, −0.2 and −0.5 using the
same 10,000 simulated games, 1,000 validation games and 20 training epochs.
It selected −0.1 by total screening wins against Base and the previous weight version,
then tested on fresh seeds with paired seats:

| Matchup | Wins | Losses | Draws | Total |
| --- | ---: | ---: | ---: | ---: |
| Selected candidate vs Base | 683 | 265 | 52 | 1,000 |
| Selected candidate vs previous weight version | 651 | 276 | 73 | 1,000 |
| Previous model vs Base | 543 | 315 | 142 | 1,000 |

See the [aggregate report](model-selection.json) and
[experiment implementation](../tools/experiment_draw_rewards.py).
These are historical results for that candidate, not an unbeaten-model claim
or a fresh benchmark of every later adaptive update.

New and upgraded installations use a separate Maestro selector. Previous
checkpoints and histories remain on disk. Accepted Maestro updates persist
across launches.

Updates run for 12 epochs, choose the trained checkpoint with the lowest
validation MSE, and activate it only if weights changed and MSE is no more than
3% above the previous weight version's. **This is a tolerance check, not proof of more
wins.** A new head-to-head benchmark is needed to call an updated weight version stronger.
Weights stay fixed during a match. See [training](../games/shithead/training.py),
[inputs](../games/shithead/network_inventory.py) and
[update acceptance](../games/shithead/learning.py).

The 3% threshold compares candidate validation MSE with the **last accepted**
Adaptive weights, not the last attempted training run, an individual match or
win rate. Acceptance requires changed weights and `MSE_new <= 1.03 * MSE_active`.
Rejected weights do not become active; eligible matches remain available for
later retraining. The architecture stays Estratega throughout this process.

## Architecture name and future PC experiments

Estratega is a **multilayer perceptron (MLP)**: a feed-forward network with
78 inputs, one 32-unit tanh hidden layer and one linear output per legal action.
Base is also an MLP, with 52 inputs. The current learning procedure regresses
scores toward discounted game outcomes using MSE and Adam, implemented in NumPy.
DQN, PPO and DQfD name learning algorithms, not network architectures; an MLP can
be used inside them. This project currently implements none of those algorithms.

Future **PC-only experiments**, not committed mobile changes, could compare a
wider MLP or two hidden layers using the same features, histories and evaluation.
Testing DQN or a demonstration-based method would change the learning procedure
as well, so those should be separate controlled experiments. A future dashboard
and match-group cross-validation could help inspect results. The current mobile
architecture and training behavior remain unchanged.

## Reading for future PC experiments

These are related reading and possible future directions, not methods currently
implemented or evidence that our human-game retraining improves Shithead play.

Research context: [Singh's Briscola thesis](https://thesis.unipd.it/handle/20.500.12608/45650)
studies DQN/PPO for two-player card selection against random and rule-based
opponents. Its abstract establishes the setup; we have not verified the full
results. [Deep Q-learning from Demonstrations (Hester et al., 2018)](https://arxiv.org/abs/1704.03732)
studies learning from human demonstrations in Atari, not cards. The first relates
to the game setting; the second to using human experience. Neither establishes
our Shithead hypothesis, and our NumPy training is not an implementation of DQN,
PPO or DQfD.

Another architecture to consider only if turn-by-turn memory proves useful is
[LSTM (Hochreiter and Schmidhuber, 1997)](https://pubmed.ncbi.nlm.nih.gov/9377276/),
a recurrent network designed to retain information across sequences. Testing it
would require a sequence-based input and training pipeline, using only observable
history. It is not necessarily better than our MLP and is not planned for the
current mobile version. Start with controlled comparisons of wider/deeper MLPs;
DQN/PPO/DQfD would instead change the learning algorithm.
