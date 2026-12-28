# Round 17: more carried versions of the same songs (tried, not kept)

Round 14 with 666 Lakh versions of 542 songs added (`data/build17.py`): files whose melody was carried by matching from
the best-told file of the same song, which round 14 had left out. Rules: [RULES.md](RULES.md), written first. Everything
else as round 14 (`round17.sh`); the two-player, vocal and orchestral trees of 1.3.0 unchanged.

In round 14, 662 of the 18,519 versions learned from (3.6%) have a carried melody: the 489 real files, the 149 other
versions, and 24 of the 6,862 Lakh versions (3,452 are told by words, 3,386 by a part's name).

| Set | Files | 1.3.0 | Round 17 |
|---|---:|---:|---:|
| Practice sets (`practice.py`, at most 120 versions a kind) | 814 | 91.0 | 90.9 (change -0.12, 95% range -0.67 to +0.43) |
| First set, 1 player | 13 | 96.5 | 96.1 |
| First set, 2 players | 9 | 98.4 | 93.2 |
| First set, 3 or 4 players | 9 | 91.2 | 91.1 |
| First set, 5 or more players | 44 | 86.6 | 86.2 |
| First set, all | 75 | 90.3 | 89.4 |
| Band songs | 121 | 94.0 | 94.5 |
| Second set, 1 player | 16 | 89.6 | 90.0 |
| Second set, 2 players | 9 | 92.8 | 92.6 |
| Second set, 3 or 4 players | 14 | 94.7 | 93.4 |
| Second set, 5 or more players | 43 | 86.4 | 87.8 |
| Second set, all | 82 | 89.2 | 89.7 |

No practice kind gains beyond chance; `duo` (-0.13) and `pair` (-0.37) lose a little beyond it. Not kept: the rule asked
for a gain and no loss. More versions of songs already learned from add little.

The second pass was fitted with a workaround: scikit-learn 1.9.1 cannot bin a column whose sample holds no value, so such
a column was given no thresholds, as earlier versions do. `practice.py` stands in for `exam3.py`, which needs music21.
