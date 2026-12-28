# Orchestral excerpts

These are human-annotated movements from [Hauptstimme and OpenScore
Orchestra](https://github.com/MarkGotham/Hauptstimme/tree/8f67785). The 21 movements
were excluded from fitting the additional trees by work. Each window is passed to
`find_melody` on its own. The two rows cover the same movements.

| Measures | Movements | 1.1.0 | 1.2.0 | 1.2.1 | Improved | Unchanged | Declined |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1–40 | 21 | 76.70% | 77.92% | 79.78% | 8 | 8 | 5 |
| 41–80 | 21 | 64.30% | 70.47% | 71.47% | 12 | 7 | 2 |

In the 1.3.0 rerun, all 42 scores matched 1.2.1. The original note probabilities
were cached and the carrier, orchestral decision and line search were rerun.

The last three columns compare 1.2.1 with 1.1.0. Against 1.2.0, 1.2.1 improved
eight excerpts, left 31 unchanged and lowered three.

Each movement has equal weight. Each excerpt uses pitch class at a rounded onset
on a grid of 24 positions per normalized beat. Multiple instruments doubling the
same note count once. The score ignores octave and instrument identity. Uniform
velocity removes expressive dynamics. The [training script](../training/fit/orchestra.py)
filters for alignment and applies the same criteria to both versions.
See [all 42 scores](orchestra.csv) and [reproduction steps](../training/README.md#orchestral-trees-in-120).

The opening scores were inspected during development. The later excerpts were
scored after the selection rule was fixed. They offer a check on different passages
in familiar works. By 1.2.1 these 21 movements had been examined many times, in an
analysis of where the errors come from, so its change was chosen on the 69 training
movements alone (measures 41–80: 69.05% to 71.16%) and then confirmed on other music.

## A second collection

The [MCTL Symphony Dataset](https://github.com/kyuchia/mctl-symphony-dataset) marks
each instrument's role over time in whole symphonies. Ten movements were set aside
before 1.2.1's change was tried and scored once: Mozart's Symphony No. 41 (four),
Dvořák's No. 9 (four) and Tchaikovsky's No. 6 (the second and fourth). Every window
of 40 measures is scored as above, a note counting as melody where its instrument's
role contains "mel".

| Movements | 1.2.0 | 1.2.1 | Improved | Unchanged | Declined |
|---:|---:|---:|---:|---:|---:|
| 10 | 78.79% | 79.62% | 6 | 4 | 0 |

The mean gain is 0.83 points (95% range by resampling movements: 0.23 to 1.59).
Several instruments are often marked at once, which lowers recall for every version.
Whether the first trees met these symphonies in another form during training was not
checked. The reader written for this collection is not in the repository. These results cannot establish performance on other orchestras.

With three players or more, 1.3.0 runs the code of 1.2.2, which gave 1.2.1's answer in
every one of these windows when scored with the same reader. A separate
reconstruction of that reader, made for 1.3.0 without it, used 91 windows and gave
64.98% for 1.2.0 and 66.13% for 1.2.1 and 1.3.0 alike.

Back to [the benchmark](../BENCHMARK.md).
