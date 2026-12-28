# One player, second round (stopped at the choice, nothing kept)

[The rules](RULES.md) were written first. The scripts are the first round's with three changes: more kinds of music in
their plain versions (`prep.py`), every kind weighing alike, and twelve numbers describing the whole piece (`piece.py`).

Learned from: 749 POP909 songs, 249 folk tunes, 82 classical piano pieces, 82 solos over a piano, 62 art songs, 44 CMU
songs, 25 sung scores and 6 rags, 350 notes of each. Held back to choose by: 156 pieces.

## On the pieces held back (F1 of the melody's notes, percent)

| Kind | Pieces | 1.3.0 | New trees alone | Weight 0.75 | Weight 0.6 | Weight 0.5 |
|---|---:|---:|---:|---:|---:|---:|
| Classical piano | 13 | 92.4 | 83.4 | 90.8 | 91.8 | 91.8 |
| CMU songs | 7 | 70.2 | 76.2 | 75.8 | 76.1 | 75.2 |
| Solos over a piano | 11 | 60.5 | 65.6 | 64.2 | 62.6 | 61.3 |
| Folk tunes | 51 | 87.1 | 90.1 | 90.4 | 90.2 | 89.9 |
| Art songs | 5 | 51.9 | 58.2 | 57.8 | 56.6 | 56.7 |
| Sung scores | 8 | 65.6 | 72.4 | 70.4 | 69.9 | 69.1 |
| POP909 | 60 | 64.1 | 72.8 | 71.9 | 70.6 | 69.5 |
| Rags | 1 | 100 | 100 | 100 | 100 | 100 |

Every kind gains but classical piano, which loses 0.5 to 9.0 points at every weight. The rule allowed half a point; the
nearest weight, 0.6, loses 0.54. So no weight qualified, the round stopped there, and the tests were not run.

What it shows: weighing the kinds alike and describing the whole piece did not make the new trees tell a piano piece
from a song's arrangement. With thirteen classical pieces held back, half a point is also less than one piece's change.
