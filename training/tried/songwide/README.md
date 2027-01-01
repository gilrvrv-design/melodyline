# The whole song as clues to the one model (round 19)

Rules: [RULES.md](RULES.md), fixed and pushed before anything was scored.

**What was done.** Round 14's recipe and pool (1.3.0's: 18,519 records, 3,267,205 rows), with one addition: every
note also gets its song's place on 81 axes. The axes are found from the data with no labels and nothing picked by
hand: of each of the 412 clues over a song's notes, the mean, the spread and the share missing, standardised, and
the principal axes that keep 90% of the variance (`wide.py`). They are added to the clues of the first trees and
of the second (`fit19.py`, `round19.sh`). Scored once by `score19.py`: the library's own steps with the new
trees; the carrier's and the duets' trees are the shipped ones.

| Kind | songs | 1.3.0 | round 19 | difference (95%) |
|---|---|---|---|---|
| classical themes | 216 | 79.36 | 81.40 | **+2.04** (+0.67 to +3.60) |
| hymns | 130 | 78.74 | 78.52 | −0.22 (−0.76 to +0.24) |
| known tunes | 43 | 86.80 | 86.44 | −0.36 (−0.99 to +0.22) |
| pop piano | 61 | 62.19 | 62.09 | −0.10 (−0.89 to +0.72) |
| bands (several parts) | 99 | 94.23 | 94.02 | −0.21 (−1.38 to +0.81) |

**"Better" by the rule**: classical themes are over 1.3.0 with the interval above 0, and no kind is under by more
than 0.5. It is the first of the retrainings tried on this branch that gains on one kind without a loss told from
zero on another (the scores with words, `../words`, gave classical +1.35 and cost pop 1.23).

## What it says, and what it does not

- Telling the one model what song a note is in helps where 1.3.0 mixed kinds up most, and costs nothing that can
  be measured elsewhere. Pop piano does not move: what it lacks is not told by the song's picture.
- The gain is one kind of five, +2 points; the other four are a little under, none told from zero.

## Limits

- The practice parts (`exam3.py`: the Hub's songs, piano, ensembles, bands, pop) were **not run**: that script
  gives a model the 412 clues only. Round 18 was lower on three of the Hub's seven songs while level on the test;
  the same could be so here and is not known.
- These test songs were scored in several trials, and the idea comes from the cluster trial, which saw them.
- A picture that tells the collection lets the model learn each collection's habit of labelling. A file from no
  collection in the pool (as a user's upload) is the case not tested here.
- A model of this kind needs the library to build the picture and pass it on (the scale and the axes would ship
  beside the trees); nothing of that is written. Not merged, not shipped.
- The run: the first trees' table did not fit in memory with the 81 columns added, nor twice on the disk, so it
  is made inside the rows' own file (`fit19.in_place`; same rows, same numbers).
