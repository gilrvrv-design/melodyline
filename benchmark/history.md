# The benchmark from 1.1.0 to 1.3.0

How each release was scored on the 278 files of [the benchmark](../BENCHMARK.md), and what changed.

We scored 1.1.0 (`15946c9`), 1.2.0 (`facf4cf`) and 1.2.1 on the same 278 files in
[versions.csv](versions.csv). The reference melodies were rebuilt with
[the exam scripts](../training/README.md#exams) using the archived files in
[melodyline-songs](https://github.com/gilrvrv-design/melodyline-songs/tree/b05fe67a5da957e9cdc20b485748d4397c4feb66/files).
The first exam used `pieces.known`, the second used `src.piece`, and the band songs
used the singer parts identified by `prepb.one`. The table shows mean file F1,
rounded only after averaging.

| Group | Files | 1.1.0 | 1.2.0 | 1.2.1 | 1.3.0 | Highest note |
|---|---:|---:|---:|---:|---:|---:|
| 1 player | 29 | 92.71% | 92.71% | 92.71% | 92.71% | 91.04% |
| 2 players | 18 | 95.40% | 95.40% | 95.40% | 95.62% | 87.73% |
| 3 or 4 players | 23 | 93.33% | 93.33% | 93.33% | 93.33% | 67.69% |
| 5 or more players | 87 | 86.22% | 86.41% | 86.51% | 86.51% | 56.68% |
| Band songs | 121 | 94.01% | 94.01% | 93.97% | 94.01% | 52.53% |

In 1.2.0, three files improved, one declined and 274 kept the same score. From
1.2.0 to 1.2.1, one file improved (an 18-part "In the Hall of the Mountain King",
66.6% to 75.8%), one band song of 15 parts declined (99.6% to 94.6%) and 276 kept
the same score. The generated 12-part example is a separate development test.

For 1.3.0 we used the same 278 files from the
[archived songs](https://github.com/gilrvrv-design/melodyline-songs/tree/460d84dd613408f28a65d46611ace730ade316b2/files)
with the original reference labels, scoring windows and per-file mean. The 1.2.1
group scores reproduced to the displayed precision. Six files improved, one declined
and 271 kept the same score. The overall mean changed from 91.54% to 91.58%.
`versions.csv` holds the 1.3.0 scores.

In the group of 87, the first trees alone scored 76.52%. The second pass brought
that to 83.87%, and adding the original carrier raised it to 86.22%. The carrier
helped 36 files, hurt 10 and left 41 scores unchanged. We kept it and added a
separate set of trees for pieces where the likely lead changes often.

The extra trees run when at least 12 parts play, at least half the notes share an
onset and pitch class with another note, and fewer than 10% of onset slots have a
second-pass probability above 0.8. Their log odds get 75% of the weight and the
original carrier's result gets 25%. Eight of the 278 files meet these criteria.
In 1.2.0 the lead also had to change enough that no part led more than two thirds
of the occupied bars. Six files met all four conditions. In 1.3.0, if one part exceeds
that share, the model checks the arrangement and the lead separately. If both
classifiers favor a band with a singer, the original carrier remains in use.
This changed one band file compared with 1.2.1. The other seven eligible files
kept orchestral scoring. The band improvement is a regression check on a known
case. It does not establish that the change generalizes to other bands.

## 1.4.0

1.4.0 adds `lead`, the player said to have the melody ([a track's name as a hint](../training/tried/names/README.md)).
The trees are those of 1.3.0, and without `lead` every answer is 1.3.0's, so the scores
on these pages, given for 1.3.0, hold for 1.4.0.

## 1.5.0

1.5.0 reads a file's track names itself and checks the hint against the music
([second round](../training/tried/names/round2/README.md), [a third](../training/tried/names/round3/README.md) was tried and not kept); with two players `lead` is ignored. The trees
are those of 1.3.0, and without names every answer is 1.3.0's.

Back to [the benchmark](../BENCHMARK.md).
