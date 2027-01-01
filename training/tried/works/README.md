# Groups made by what works

**Tried; worse than one general model and worse than clusters by looks.** The rules were fixed first:
[RULES.md](RULES.md). `groups.py` makes the groups and their detector; the models and the test are the clusters
trial's `fit.py`.

## Making the groups

| Round | Files that moved | Mean loss in the file's own group | Under its best group |
|---|---|---|---|
| 0 | 49% | 0.194 | 0.169 |
| 1 | 29% | 0.166 | 0.148 |
| 2 | 26% | 0.159 | 0.141 |
| 3 | 26% | 0.158 | 0.136 |
| 4 | 27% | 0.160 | 0.135 |
| 5 | 29% | 0.159 | 0.133 |

- **The groups never settled**: after six rounds 29% of the files still moved, and the loss in a file's own group
  stopped falling after round 2. Which model scores a file best is mostly chance in the file's 120 drawn notes.
- **The groups are not kinds of music**: each of the four (4,380, 8,720, 3,578 and 2,689 files) holds Lakh bands,
  ensembles made by program and the rest. One thing held: 772 of the 848 POP909 files in one part are in one group.
- **The detector cannot tell them**: right for 49.5% of the files it did not see (always naming the largest group
  would be right for 45%).

## The test, once (F1 %, mean per kind)

| | Pop piano 61 | Known tunes 43 | Classical themes 216 | Hymns 130 | Bands, several parts 99 |
|---|---|---|---|---|---|
| 1.3.0 | 62.19 | 86.80 | 79.36 | 78.74 | 94.23 |
| G, the general model | 70.82 | 83.71 | 64.74 | 75.20 | 93.63 |
| clusters by looks | 75.56 | 84.52 | 67.07 | 73.59 | 94.51 |
| groups by what works | 74.47 | 81.88 | 57.99 | 68.28 | 91.72 |
| groups against G | +3.64 (+1.49 to +5.33) | −1.83 (−4.25 to +0.27) | **−6.75 (−10.63 to −2.82)** | **−6.92 (−9.52 to −4.45)** | −1.91 (−5.36 to +1.28) |
| groups against clusters by looks | −1.09 (−2.43 to +0.03) | −2.64 (−5.49 to −0.27) | −9.09 (−12.97 to −5.14) | −5.31 (−7.96 to −2.74) | −2.78 (−6.96 to +1.02) |

By the rule the groups do not help: over G on pop only (the POP909 group again), under it on classical themes and
hymns with the intervals below zero. 185 of the 346 classical themes and hymns were sent to the group that holds
POP909.

## What it says

A group has to be both worth having (its model scores its files better) and recognisable (a new file can be sent
to it). Groups by looks are recognisable and not aimed at the score; groups by score alone are neither stable nor
recognisable. What is left untried is the two together: groups a detector can name, chosen among such groups by
the score (a tree of splits on a file's picture, each split kept only if the models on its two sides beat one
model on files not seen), or the song's picture given to one model as clues (`training/TODO.md`).

## Limits

- One start (four groups), one measure of "works" (log loss of the first trees on 120 drawn notes a file); a
  steadier measure, whole files or the line's F1, was not tried.
- G is under 1.3.0 off pop, as in the clusters trial; the test songs have been used by several trials.
