# One player playing everything (an experiment, not merged)

Trees for a file whose notes all belong to one player (`src/melodyline/stream.py`,
`stream.npz`), and `find_melody(..., with_lead=True)`, which adds the lead instrument's
notes where nobody sings. The scripts are kept as they were run.

## What was learned from

1,234 pieces, every note given to one player: 749 POP909 songs (the singer's line, the
lead instrument's and the piano's), 169 art songs, 163 solos over a piano, 103 classical
piano pieces, 44 CMU songs and 6 rags, 350 notes of each. 153 more were kept aside to
choose by. POP909's 100 sealed songs (`training/data/base.py`) were never read.

1. `prep.py`: what the first and second trees read and say of each note.
2. `halves.py`, `prep2.py`: two half models, each saying the chances of the other half's
   pieces, read again in the music around each note.
3. `fit2.py`: the second trees. `blend.py`: the weight beside the earlier trees (0.6),
   chosen on the pieces kept aside so that classical piano does not fall.

## What it gave (F1 per note, percent)

| Check | Before | After |
|---|---|---|
| POP909, 100 sealed songs, melody = the singer's line | 61.3 | 70.5 |
| the same, melody = the singer's or the lead instrument's, `with_lead` | 74.5 | 79.7 |
| Mozart sonatas, 38 movements (Simonetta et al. 2019) | 93.9 | 93.2 |
| Solo and accompaniment, 173 pieces (the same paper's validation set) | 60.1 | 62.8 |
| The two exams' one-player versions, 29 | 92.70 | 91.97 |

Published on POP909 (other test songs of the same set): ByteDance's LStoM 77.4 (files
as they are) and 81.6, MidiBERT 77.2 and 93.0, for the singer's line; Simonetta et al.'s
network 89.1 and MidiBERT 98.7 for the singer's or the lead's. `pop.py` and `run.py`
score these sets; `load.py` reads the paper's pickles without running their code.
`ones.py` scores the exams' one-player versions.

Per-piece scores of each run are in `results/` (`*_new` = with the one-stream trees).

## Beside 1.3.0 and Duet's first model (one-player files, F1 percent)

| Set | Files | Duet's first model | 1.3.0 | These trees |
|---|---:|---:|---:|---:|
| The two exams' one-player versions | 29 | 92.4 | 92.7 | 92.0 |
| Short simple pieces, one player | 19 | 97.5 | 97.5 | 96.9 |
| Mozart sonatas | 38 | 93.2 | 93.9 | 93.2 |
| POP909, the singer's line | 100 | 60.2 | 61.3 | 70.5 |

With two players or more the answer is 1.3.0's, note for note (checked on the 206
two-player short pieces). Duet's twenty melody checks pass. `ones_duet.py` scores Duet's
first model on the exams' one-player versions; `results/*_duet.json` hold its scores.
