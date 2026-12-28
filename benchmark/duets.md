# Two players: the checks made for 1.3.0

The first and second note models in 1.1.0 and 1.2.1 are identical. The carrier
returns its input unchanged for two players. Enabling it and bypassing it gave
the same answer for every combination below. All counts have zero extras
except where indicated. The last column scores bars 1–8 of the full piece.

| First pass | Second pass | Twinkle 14 | 28 | 56 | Ode excerpt | Ode full |
|---|---|---:|---:|---:|---:|---:|
| Melodyline | Melodyline | 10 | 16 | 29 | 30 | 29 |
| Melodyline | Duet | 14 | 21 | 55 | 30 | 30 |
| Duet | Melodyline | 14 | 28 | 56 | 30 | 29 |
| Duet | Duet | 14 | 26 | 53 | 30 + 1 extra | 30 |
| 1.3.0 | combined | 14 | 28 | 56 | 30 | 30 |

The earlier first pass recovers the repeated low line. The second pass
determines whether the eighth-note D survives when the full song provides context.
The two-player supplement uses both estimates and learns from other tunes.
The line search stayed the same. [Training details](../training/duets/README.md).

Each row is mean file F1 in percent. The first four rows and the 262-case
subset belong to the 494-case row. Do not average these rows together.

| Material | Cases | Duet bundled | 1.2.1 | 1.3.0 |
|---|---:|---:|---:|---:|
| Hub | 11 | 95.32 | 94.79 | 95.48 |
| Solo and piano, fixed lead | 100 | 91.26 | 99.36 | 99.41 |
| Same source scores, passing lead | 100 | 92.21 | 97.67 | 97.94 |
| Karaoke pairs, passing lead | 62 | 92.94 | 94.31 | 94.76 |
| Previous three groups combined | 262 | 92.02 | 97.52 | 97.75 |
| All active two-player practice cases | 494 | 92.21 | 95.31 | 95.48 |
| Earlier audit | 168 | 91.06 | 93.94 | 93.07 |
| OpenScore Lieder | 147 | 92.30 | 97.98 | 97.80 |
| Generated Irish arrangements | 214 | 99.80 | 99.61 | 99.62 |
| Extra passing arrangements after freeze | 70 | 90.43 | 90.36 | 91.56 |

Duet used its bundled trees at `86d6a474a48221b389bad05c36e020bdf8f3a133`.
The Hub improved on three songs relative to Duet, declined on Für Elise and tied
on seven. Excluding both requested tunes, the remaining nine averaged 94.65%
against Duet’s 94.56%. On the full eleven, the mean difference was +0.15 points
with an approximate 95% paired bootstrap interval of −0.98 to +1.17.
The Hub reference is approximate. Such a small set cannot establish superiority.

The 262-case subset improved on 70, declined on 21 and tied on 171 against 1.2.1.
Resampling the 162 source groups together gives a 95% interval of +0.12 to +0.37
points for the change. The [full two-player comparison](duets.csv) uses 494 active pairs. The earlier count of 495 includes one shared keyboard layout with a single
nonempty player. Keeping it yields 92.22%, 95.31% and 95.48%, respectively.
We also reran the full 694-case reconstruction including the non-duet layouts.
The precise older 713-song list was unavailable.

The 168-case audit includes 141 simulated compact arrangements, 23 solo and
piano examples and four pop excerpts. Compact arrangements scored 92.33% against
93.42% for 1.2.1. The Lieder check used the vocal staff as a proxy. Its small decline
against 1.2.1 is also real in this sample. Irish examples were arranged by program
from the music21 O’Neill collection. In the final 70 cases a program reassigned the
vocal line and accompaniment of additional PDMX scores every two, four or eight
bars. Only sources from the unused end of the archive were considered.
Against Duet the gain was +1.13 points with a 95% interval of −0.11 to +2.44.

Practice scores use onset and pitch class on the original eight-slots-per-beat
grid, retaining each set’s original scoring mask. Audit and additional examples
use 24 slots per beat and count every returned note key. Confidence intervals use
10,000 paired resamples. The 72-case sensitivity check measured the size of the
symmetric difference divided by the combined size of both predicted note sets.
Swapping the part labels changed 0.006% on average and a five-semitone
transposition changed 0.38%. For 1.2.1 these were 0% and 0.20%. No invariance is
guaranteed. These tests assess the selection of notes, independently of F1.

We inspected benchmark results during development, discarded candidates that
regressed and screened the actual training excerpts for shared melody fragments.
The final refit excluded six training and two development excerpts. Its settings
were fixed before repeating the measurements. The 70 extra cases were set up
after the final fit. Related source music may exist in older training collections.

Back to [the benchmark](../BENCHMARK.md).
