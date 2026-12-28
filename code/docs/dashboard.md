# AI progress · Maestro v1

[Training results](#training-results) · [Head-to-head](#head-to-head) · [Next experiment](#next-experiment)

## Training results

| Starting model | Human games used | Training examples | Published model |
| --- | ---: | ---: | --- |
| Estratega | 91 | 7,725 | Maestro v1 |

71 games were played on Adaptive and 20 on Easy. Both sides supplied examples.
These are the games used in the published model. Private games on players’ devices
do not appear here. No new community dataset has been evaluated for this dashboard.

## Head-to-head

![Of 2,000 games, Maestro won 706, Estratega won 490, 803 were draws and one reached the turn limit.](images/maestro-en.svg)

| Measure | Maestro | Estratega |
| --- | ---: | ---: |
| Wins across 2,000 games | 706 | 490 |
| Win rate across all games | 35.30% | 24.50% |
| Share of 1,196 decisive games | 59.03% | 40.97% |
| Points from 1,999 finished games, half a point per draw | 55.40% | 44.60% |

**216 more wins for Maestro.** The models played 1,000 deals twice, alternating seats.
803 games ended in draws and one reached the turn limit. This comparison covers
classic French-deck play with transparent threes. It does not measure wins against people.

<details>
<summary>How to reproduce the comparison</summary>

Run `python3 code/tools/benchmark_maestro.py` from the repository root with NumPy installed.
The test uses the published weights and new deals. [Rules, seeds and method](maestro.md)

</details>

## Next experiment

| Milestone | Status |
| --- | --- |
| Train and compare Maestro with Estratega | Complete |
| Collect a broader sample for a 500–1,000 game experiment | Planned range, no live submission count |
| Compare the next candidate with Maestro on fresh paired deals | Awaiting evaluation |

This dashboard records published benchmarks. An issue attachment alone does not count
as a training game. Adaptive learns locally starting from Maestro and keeps an update
only if the weights change and validation error increases by at most 3%.
That threshold does not promise a higher win rate.

[Review the export instructions](history-transfer.md) · [Contribute reviewed games publicly](https://github.com/TabErrans/local-card-games/issues/new?template=history.yml) · [Discuss a benchmark](https://github.com/TabErrans/local-card-games/discussions)
