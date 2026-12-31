# Does learning from one kind of music make melodyline better at that kind?

**Yes, for the kind tried.** The rules were fixed first: [RULES.md](RULES.md). melodyline's own steps and clues,
taught afresh on pop piano in one part (POP909) and scored once on the reviewers' 61 POP909 test songs. `prep.py`
prepares the learning songs, `fit.py` teaches and scores. F1 per note, %.

| | Learned from | Pop piano, 61 songs | Against 1.3.0 |
|---|---|---|---|
| melodyline 1.3.0 | every kind | 62.19 | |
| LStoM | 693 POP909 songs | 72.47 | |
| A100 | 100 POP909 songs | 73.73 | +11.54 (+8.12 to +14.53) |
| A300 | 300 | 76.48 | +14.29 (+11.33 to +17.28) |
| B300 | A300's songs and 389 one-part songs of other kinds | 75.07 | +12.88 (+10.22 to +15.54) |
| A848 | all 848 | **77.41** | +15.22 (+11.59 to +18.59), 59 songs better, 2 worse |

- **Learning from the kind helps at that kind:** +15 points, the interval far above 0.
- **It is mostly the number of such songs, and soon enough:** A300 over A100 +2.75 (+1.58 to +4.05); A848 over A300
  +0.93 (−0.12 to +1.83). A hundred songs give three quarters of the gain.
- **Other kinds in the learning cost a little:** A300 over B300 +1.41 (+0.57 to +2.25).
- **The method is not what held melodyline back:** A848 is 4.94 over LStoM (+1.48 to +8.15), and A100 is level with
  it on a seventh of the songs.

## The price, though not asked

The same models on the other one-part kinds (they were not taught them): known tunes 68.52 (1.3.0: 86.80), classical
themes 51.85 (79.36), hymns 54.19 (78.74), for A848. A model of one kind is of no use at another, so it cannot stand
in for 1.3.0: it would need a file's kind to be known, or a check such as [the hint's](../lstom/README.md).

## Limits

- One kind, 61 test songs, all POP909: songs of one collection, made alike by the same hands, so the gain may be
  partly the collection's ways and less with pop piano from elsewhere.
- The learner is scikit-learn's histogram boosting, not the one 1.3.0's trees were made with; the comparison among
  A100, A300, B300 and A848 is like for like, the one with 1.3.0 is not wholly.
- B300 learned from more notes than A300 as well as from other kinds.
- A848 was taught in a run of its own (memory), with `fit.py` as it is here; the other three with the same steps
  before the songs' clues were put in one array.
