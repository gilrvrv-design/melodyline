# A note against the melody the model is sure of, taught with the second trees (round 21)

Rules: [RULES.md](RULES.md), fixed and pushed before anything was scored.

**What was done.** Round 14's first trees as they are; the second trees taught again by round 14's recipe with
five more clues beside the 70 chances around (`sure.py`, `fit21.py`): each note against the melody the first
trees are sure of. Scored once by `score21.py`.

| Kind | songs | 1.3.0 | round 21 | difference (95%) |
|---|---|---|---|---|
| pop piano | 61 | 62.19 | 63.30 | **+1.12** (+0.62 to +1.63) |
| known tunes | 43 | 86.80 | 87.18 | +0.38 (−0.11 to +0.90) |
| classical themes | 216 | 79.36 | 79.36 | +0.01 (−0.78 to +0.71) |
| hymns | 130 | 78.74 | 78.36 | −0.37 (−0.72 to −0.04) |
| bands (several parts) | 99 | 94.23 | 94.41 | +0.18 (−0.13 to +0.52) |

**"Better" by the rule**: pop piano is over 1.3.0 with the interval above 0, and no kind is under by more than
0.5. Hymns are under by 0.37, and that is told from zero.

Practice parts, round 14 then round 21:

| Part | songs | round 14 | round 21 |
|---|---|---|---|
| the Hub's songs (mean of 11) | 11 | 95.3 | 95.3 |
| band | 55 | 94.8 | 94.8 |
| pop: plain, bar, note | 50 | 99.2, 98.8, 96.8 | 99.2, 98.7, 97.0 |
| piano: rag one, shared, fills | 6 | 98.4, 98.6, 98.6 | 98.8, 98.9, 98.8 |
| piano: classical one, shared, fills | 30 | 94.0, 96.1, 95.9 | **95.8**, **97.2**, 96.8 |
| chorales | 40 | 100 | 100 |
| ensembles: rag | 6 | 96.0 | **94.9** |
| ensembles: classical | 30 | 84.7 | 85.4 |
| ensembles: songs | 100 | 92.9 | 91.9 |
| ensembles: orchestra | 42 | 88.5 | 87.9 |
| bands with parts put flat | 55 | 64.3 | **66.1** |

Lower by more than 1 point: ensembles of rags (−1.1, six pieces); ensembles of songs are lower by 1.0 (12 better,
22 worse). Higher by more than 1: classical piano (+1.8, +1.1), flat bands (+1.8). The Hub's songs: level in the
mean (rain 100 / 97.0, the-entertainer 83.4 / 84.9, ode-to-joy 96.7 / 97.6, the others the same), so the rule's
word on the Hub is not against it.

## What it says

- The clues do in the trees what they did as an add-on, less: pop piano +1.1 (the add-on: +2.8, with a model
  taught on like songs). It is the first change on this branch that moves pop piano in one part up without a
  new collection.
- It is the first round that is better by the test and does not cost the Hub's own songs (round 18 and round 19
  both did).
- The price is small and real: hymns −0.4, ensembles of songs −1.0.

## Limits

- The add-on trial chose these clues on these same test songs; the pop gain is in part a second look.
- 61 pop songs, all POP909.
- The library does not compute these clues; five lines of `sure.py` between the two passes would. Not merged,
  not shipped.
