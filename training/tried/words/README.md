# Piano scores with the words under the melody

**Tried. 548 scores labelled by their words teach a model as good as 1.3.0 on one-part music that is not pop; by
the rule it does not pass, because it is worse on pop.** The rules were fixed first: [RULES.md](RULES.md).
`build.py` labels the scores, `fit.py` teaches and scores.

## The scores

PDMX's table lists 254,077 scores; 9,430 are one piano part with words, 5,990 with duplicates removed; 758 have
words under 10 to 60% of their notes (the others are a melody alone or hold a few words). A word is kept with its
moment, not its note: at 40% of the words' moments one note starts, and it is then the highest note sounding
97.8% of the time.

Kept: **548** (209 too short or with too few melody notes; 1 shared its notes with a test song), 337,813 notes.
Hymns and sacred songs, classical songs, folk, some sixty rock and pop songs; half carry no kind.

| Labelling | Scores | Melody | Not melody | Not known |
|---|---|---|---|---|
| E: only where one note starts at a word | 260 | 34,724 | 35,199 | 267,890 |
| T: the highest note where several start | 548 | 89,962 | 150,453 | 97,398 |

## Choosing, on the choosing works (F1 %, the model's own line)

| | Known tunes | Classical themes | Hymns | mean | Pop piano |
|---|---|---|---|---|---|
| 1.3.0 | 88.44 | 75.22 | 77.65 | | 61.55 |
| WE | 51.18 | 51.98 | 21.37 | 41.51 | 26.67 |
| **WT** | 89.08 | 76.58 | 78.26 | **81.31** | 58.94 |
| WT+P (with POP909's 848) | 85.77 | 59.36 | 75.31 | 73.48 | 74.08 |

WT is chosen. WE fails: it never sees a melody note with a chord under it.

## The test, once, on the test works: WT against 1.3.0

| | Known tunes 18 | Classical themes 102 | Hymns 36 | Pop piano 37 |
|---|---|---|---|---|
| 1.3.0 | 84.53 | 83.98 | 81.57 | 62.60 |
| WT in its place | 85.10 | 84.94 | 81.13 | 59.14 |
| change | +0.57 (−0.16 to +1.61) | +0.96 (−1.03 to +3.20) | −0.44 (−1.81 to +0.97) | **−3.46 (−4.76 to −2.16)** |
| WT as a checked hint to 1.3.0 | 84.75 | 85.59 | 81.79 | 61.35 |
| change | +0.22 (−0.09 to +0.69) | **+1.61 (+0.25 to +3.23)** | +0.22 (−0.51 to +1.00) | **−1.25 (−2.05 to −0.39)** |

By the rule neither way helps: each is under 1.3.0 on pop by more than 0.5. The hint is over 1.3.0 on classical
themes with the interval above zero, and the check let it through on every song (it agrees with 1.3.0's line
everywhere), so the check does not hold it back on pop.

For the record, not chosen: WT+P as a hint gives pop +5.41, classical themes +0.51, hymns +0.38, known tunes −0.08
on the test works.

## What it says

- **548 scores labelled by a rule do what 18,519 records do**, on the three kinds they resemble: a model taught on
  them alone is level with 1.3.0 there (+0.6, +1.0, −0.4, none told from zero). In the grouping trials a general
  model taught on the pool was 3 to 15 points under 1.3.0 on these kinds. Music like the file counts for more than
  the amount.
- **The labels are good enough to learn from**, although T is the highest-note rule at chords: the truth of the
  test is the reviewers', not ours.
- **Each kind wants its own music**: WT loses on pop as A848 (POP909 alone) lost on everything else, and the two
  together (WT+P) lose most on classical themes.
- So the scores belong **in the next retraining's pool**, with 1.3.0's own recipe and its other records, not in a
  model or a hint of their own (`training/TODO.md`).

## Limits

- The test works are 18, 102 and 36 songs; the gain of the hint on classical themes is one interval among eight.
- Labelling T marks the highest note at a word's chord; where the melody is inside the chord the label is wrong,
  and how often is not measured (where one note starts it is the highest 97.8% of the time).
- The scores are songs, not instrumental piano music; no score of the test's own collections is among them as far
  as shared notes show (one was dropped).
- These test works have been scored in several trials.

## The retraining with the scores in the pool (round 18)

Rules: [RETRAIN_RULES.md](RETRAIN_RULES.md). Round 14's recipe with `d18.pkl` (548 scores, kind `words`, at most
400 notes each, weight 4): 19,067 records, 3,424,782 rows. Scored once by `score18.py` (melodyline's own line with
the shipped trees and with round 18's; the carrier's trees are the shipped ones for both).

| Kind | songs | 1.3.0 | round 18 | difference (95%) |
|---|---|---|---|---|
| classical themes | 216 | 79.36 | 80.71 | **+1.35** (+0.49 to +2.45) |
| hymns | 130 | 78.74 | 78.93 | +0.19 (−0.30 to +0.67) |
| known tunes | 43 | 86.80 | 86.90 | +0.10 (−0.25 to +0.41) |
| pop piano | 61 | 62.19 | 60.96 | **−1.23** (−1.86 to −0.61) |
| bands (several parts) | 99 | 94.23 | 93.99 | −0.25 (−0.82 to +0.17) |

**Not "better" by the rule**: classical themes gain, and pop piano is under by more than 0.5.

Practice parts, round 14 then round 18: band 94.8 / 94.6; pop 99.2 / 99.2, 98.8 / 98.8, 96.8 / 96.7; piano within
0.6 either way; chorales 100 / 100; ensembles: rag 96.0 / 95.1, classical 84.7 / 85.8 (+1.1), songs 92.9 / 92.8,
orchestra 88.5 / 87.7, flat bands 64.3 / 64.1. Lower by more than 1 point: three of the Hub's seven songs
(ode-to-joy 96.7 / 90.2, rain 100 / 97.0, the-entertainer 83.4 / 80.8; mean of the seven 95.3 / 93.5).

What it says: the scores move one model towards the music they resemble (classical themes) and away from pop
piano, as the models of their own did, only less. One model does not hold both; the gain is real and small, and
it is paid for elsewhere. Not merged, not shipped.

A note on the run: the first attempt stopped at the second trees, because this machine's scikit-learn had become
1.9.1 and 1.3.0 was taught with 1.10.0 (1.9.1 refuses a column that is always missing). The whole teaching was
run again with 1.10.0; nothing of the first attempt was scored.
