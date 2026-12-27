# A part above the melody: three ideas tried, none kept

The weakness is in [BENCHMARK.md](../../../BENCHMARK.md#where-a-part-sits-above-the-melody). The rules
([RULES.md](RULES.md)) were written first. Everything here was scored on development music only: 40 written scores
from PDMX for four to twelve players, of 20 tunes that are like learned material (so never test music), keyed and
grouped as the 42-score check was. The benchmark and the 42 scores were not scored. Nothing in melodyline changed.

Mean F1 (%) on the 40 development scores, with the exams' rule:

| Where the melody sits | Scores | 1.3.0 | Three heights | Doubling players left out | Line trees, W=1 | Line trees (parts moving together), W=0.5 | the same, W=1 | the same, W=2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A part above it | 9 | 74.7 | 75.0 | 74.7 | 71.4 | 74.7 | 77.5 | 77.8 |
| Doubled | 6 | 94.9 | 94.8 | 80.8 | 93.0 | 94.9 | 94.9 | 94.0 |
| Mixed | 13 | 93.8 | 93.7 | 93.8 | 93.5 | 93.8 | 93.1 | 92.0 |
| On top, alone | 12 | 98.7 | 95.9 | 98.7 | 95.9 | 98.7 | 97.8 | 95.4 |

1. **The chances read at three heights and averaged** (`lib.picks(heights=(-12, 0, 12))`): no gain where a part is
   above, a loss where the melody is on top.
2. **A player whose notes others all play is left out** (`drop=True`): where the melody itself is the doubled part it
   is the one left out.
3. **How much a part's line sounds like a melody** (`line.py`): trees over each part's own line in a window of five
   bars (steps, leaps, repeats, rhythm, phrases played again; never its height), added as evidence where the player of
   each bar is picked. Taught from all practice versions it lowers every group. Taught only from the 1,433 versions
   whose parts move together (`line2.py`) it gains 2.8 points where a part is above at W=1 and loses 0.7 and 0.9 in two
   other groups; at W=0.5 it changes nothing. The rule asked for no group to lose more than half a point.

Why (`diag.py`): how often each source names, in a bar, the part that holds the melody.

| Where the melody sits | Bars | Line trees (all versions) | Line trees (parts moving together) | 1.3.0's note evidence | Highest part |
|---|---:|---:|---:|---:|---:|
| A part above it | 250 | 54.8 | 60.8 | 52.8 | 42.8 |
| Doubled | 222 | 57.2 | 64.4 | 86.5 | 84.7 |
| Mixed | 323 | 59.8 | 53.9 | 90.1 | 87.9 |
| On top, alone | 252 | 55.2 | 48.8 | 98.0 | 98.0 |

In music whose parts move together, the shape of a line says little about which part has the melody: every part is
written to be sung. Where a part is above the melody the line trees are right in six bars of ten and 1.3.0 in five;
elsewhere 1.3.0 is right in nine and the line trees in five or six, so adding them costs more than it gives, and
nothing in the notes says which case a piece is.

The scripts are a record, as they were run, with the paths of the machine they ran on.
