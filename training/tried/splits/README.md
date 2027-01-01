# Groups a detector can name, kept only if they score better

**Tried; the splits are confirmed on notes, and do not raise the melody's score off POP909.** The rules were
fixed first: [RULES.md](RULES.md). `tree.py` makes the tree; the models and the test are the clusters trial's
`fit.py`.

## The tree

Seven splits were tried, each on a fifth of the songs that no tree had seen; five were kept and two were not.

| Node | Files of the confirming part | Fall in loss, sides against the whole node | |
|---|---|---|---|
| all files | 3,862 | 0.0095 (0.0083 to 0.0107) | kept |
| its lower side | 1,910 | 0.0036 (0.0020 to 0.0052) | kept |
| its upper side | 1,952 | 0.0098 (0.0071 to 0.0123) | kept |
| lower, lower | 961 | −0.0018 (−0.0032 to −0.0004) | not kept |
| lower, upper | 949 | 0.0007 (−0.0015 to 0.0029) | not kept |
| upper, lower | 995 | 0.0136 (0.0110 to 0.0162) | kept |
| upper, upper | 957 | 0.0090 (0.0061 to 0.0119) | kept |

Six leaves: Lakh bands of about 8 players (4,842 files); bands and ensembles of about 6 (4,842); small groups of
3 to 4 (2,421); one or two players, with all 848 POP909 files in one part, flattened bands and piano pieces
(2,421); ensembles and chorales of about 4 (2,421); two players, duos and art songs (2,420).

## The test, once (F1 %, mean per kind)

| | Pop piano 61 | Known tunes 43 | Classical themes 216 | Hymns 130 | Bands, several parts 99 |
|---|---|---|---|---|---|
| 1.3.0 | 62.19 | 86.80 | 79.36 | 78.74 | 94.23 |
| G, the general model | 70.82 | 83.71 | 64.74 | 75.20 | 93.63 |
| clusters by looks | 75.56 | 84.52 | 67.07 | 73.59 | 94.51 |
| groups by score | 74.47 | 81.88 | 57.99 | 68.28 | 91.72 |
| the tree's leaves | 75.06 | 84.01 | 62.90 | 73.82 | 93.92 |
| leaves against G | **+4.23 (+2.99 to +5.40)** | +0.30 (−1.19 to +1.60) | −1.84 (−5.05 to +1.50) | −1.37 (−3.08 to +0.29) | +0.29 (−1.04 to +1.79) |

By the rule it does not help: over G on pop (POP909's leaf), under G by more than 0.5 on classical themes and
hymns, though neither is told from zero. It is far better than groups by score and no better than clusters by
looks.

## What it says

- **A fall in the notes' loss on files like the pool's did not become a better line on files unlike it.** Every
  split was confirmed on songs not seen, but songs of the pool's own collections. The test's one-part kinds come
  from collections the pool has none of, and 347 of their 389 files went to the leaf that holds POP909 and
  flattened bands: classical themes there 58.92 against G's 63.78.
- **Where a leaf holds music like the file, it helps much**: 30 classical themes went to the leaf of ensembles
  and chorales and scored 84.14 (G 67.67, 1.3.0 83.32).
- So across three ways of grouping the same thing decides: **whether the pool holds labelled music like the
  file**. The grouping cannot make up for music the pool lacks; for one-part piano music other than POP909 it
  lacks it.

## Limits

- The score that chose and confirmed splits is the first trees' loss on 120 drawn notes a file, not the line's F1.
- Only the first six axes at their medians were tried as splits.
- G is under 1.3.0 off pop; the test songs have been used by several trials.
