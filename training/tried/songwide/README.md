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

- These test songs were scored in several trials, and the idea comes from the cluster trial, which saw them.
- A picture that tells the collection lets the model learn each collection's habit of labelling. A file from no
  collection in the pool (as a user's upload) is the case not tested here.
- A model of this kind needs the library to build the picture and pass it on (the scale and the axes would ship
  beside the trees); nothing of that is written. Not merged, not shipped.
- The run: the first trees' table did not fit in memory with the 81 columns added, nor twice on the disk, so it
  is made inside the rows' own file (`fit19.in_place`; same rows, same numbers).

## The practice parts, run afterwards

`exam3.py` now tells such a model each song's place (`wide.told`). Round 14 (1.3.0), then round 19; for the record
round 18 (`../words`) is the middle number.

| Part | songs | round 14 | round 18 | round 19 |
|---|---|---|---|---|
| the Hub's songs (mean of 11) | 11 | 95.3 | 93.5 | **93.0** |
| band | 55 | 94.8 | 94.6 | 94.6 |
| pop: plain, bar, note | 50 | 99.2, 98.8, 96.8 | 99.2, 98.8, 96.7 | 99.2, 98.8, 96.5 |
| piano: rag one, shared, fills | 6 | 98.4, 98.6, 98.6 | 98.5, 98.4, 98.5 | 98.5, 98.6, 98.7 |
| piano: classical one, shared, fills | 30 | 94.0, 96.1, 95.9 | 94.6, 96.0, 95.7 | 94.0, 96.9, 96.0 |
| chorales | 40 | 100 | 100 | 100 |
| ensembles: rag | 6 | 96.0 | 95.1 | **97.9** |
| ensembles: classical | 30 | 84.7 | 85.8 | **87.3** |
| ensembles: songs | 100 | 92.9 | 92.8 | 93.6 |
| ensembles: orchestra | 42 | 88.5 | 87.7 | 89.4 |
| bands with parts put flat | 55 | 64.3 | 64.1 | **61.9** |

Lower by more than 1 point: **the Hub's songs** (five of eleven: fur-elise 83.7 / 76.9, ode-to-joy 96.7 / 89.4,
rain 100 / 94.2, brahms-lullaby 89.7 / 86.8, the-entertainer 83.4 / 81.0; none higher) and **flat bands**
(−2.4; 15 songs better, 36 worse). Higher by more than 1: ensembles of rags (+1.9) and classical pieces (+2.6).

**The control.** Round 14 taught again here, unchanged, gives 1.3.0's trees byte for byte (`cmp` with
`trees.npz`'s source) and the same score on every one of the Hub's songs. So the teaching again changes nothing:
the Hub's songs fall because of what each round added, in round 18 (the scores with words) and in round 19 (the
song's place) alike, on the same five songs. They are short two-hand pieces that 1.3.0 gets nearly right, and
either change to what the trees learn moves them.

**So, with the practice parts counted:** round 19 gains on classical themes (+2.0) and ensembles (+1 to +2.6),
and loses on the Hub's own songs (−2.3 in the mean, five of eleven) and flat bands (−2.4). Better by the test's
rule; not better for the Hub as it stands.
