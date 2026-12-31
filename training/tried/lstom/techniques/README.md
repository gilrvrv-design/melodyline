# Do LStoM's techniques add to melodyline?

**Assessed, not built.** The rules were fixed first: [RULES.md](RULES.md). A small model reads melodyline's two
chances and its 412 clues and gives the chance again (the control); each technique is the control plus its clues.
`prep.py` prepares the songs, `fit.py` learns on one half of the works and scores the other, both ways, `show.py`
prints the tables. Mean F1 %, then the change against the control with its 95% interval.

## One part (the reviewers' 450 songs)

| | Classical themes 216 | Hymns 130 | Known tunes 43 | Pop piano 61 |
|---|---|---|---|---|
| melodyline alone | 79.36 | 78.74 | 86.80 | 62.19 |
| control | 79.25 | 79.76 | 86.57 | 64.70 |
| placebo | +0.00 | +0.00 | +0.00 | +0.00 |
| T1 the key | −0.29 (−0.92 to +0.26) | −0.25 (−0.88 to +0.30) | −0.10 (−0.70 to +0.46) | +0.48 (−0.51 to +1.45) |
| T2 their six features | −0.26 (−0.99 to +0.39) | +0.54 (−0.92 to +2.43) | +0.11 (−0.42 to +0.61) | **+0.86 (+0.30 to +1.44)** |
| T3 song-wide | +0.16 (−0.60 to +0.89) | +0.17 (−1.12 to +1.67) | +0.07 (−0.66 to +0.78) | **+2.78 (+1.65 to +3.91)** |
| T5 all three | −0.22 (−1.34 to +0.79) | +1.01 (−0.35 to +2.85) | +0.50 (−0.29 to +1.49) | **+2.95 (+1.68 to +4.29)** |
| T4 focal weights | −42.53 | −72.02 | −72.34 | −50.50 |

## Several parts (the 99 Lakh test songs)

melodyline alone 94.23, control 92.46, placebo −0.00. T1 +0.09 (−0.02 to +0.22), T2 +0.02 (−0.02 to +0.10), T3 −0.01
(−0.29 to +0.23), T5 +0.08 (−0.10 to +0.29), T4 −1.52 (−2.56 to −0.56).

## What it shows

- **Song-wide clues (T3) add something** by the rule: +2.8 on pop piano in one part, no kind lower. These are not
  LStoM's features but what its reading-on suggested: a note against the melody melodyline is sure of over the whole
  song. On the other kinds and on bands there is no sign of a gain.
- **Their six features (T2) add a little** on pop (+0.9) and nothing elsewhere.
- **The key (T1) adds nothing** that can be told from zero, anywhere.
- **Learning from like songs** gives pop +2.5 and hymns +1.0 without any technique (control against alone): the
  larger part of LStoM's lead on pop is its songs, as the second network of [the hint's test](../README.md) said.
- With several parts nothing moves: the 412 clues and the carrier already say what these clues say.

## Limits

- **T4 was not a fair test.** Weights fixed from melodyline's chance are not a focal loss: they throw the new
  chance off its scale, and the line with it. Nothing follows for the focal loss itself.
- **The placebo measured nothing**: the trees never split on the noise, so both fits are the same. The intervals
  (songs drawn again) are the only gauge of chance here.
- **With several parts the control is worse than melodyline alone** (92.46 against 94.23): fifty songs are too few
  for a model of 414 columns, so that half of the assessment is weak.
- 61 pop songs, all POP909; both sets were scored before. A small model on top is not trees taught with the clues
  from the start: the gain there could be larger or none.
