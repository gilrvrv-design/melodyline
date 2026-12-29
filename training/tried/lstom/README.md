# Another model's marks as a hint, note by note

**Tried; passes its test; not in the library.** The rules were fixed first: [RULES.md](RULES.md). In a file of one
part, melodyline leans towards the notes LStoM (trained again on POP909 by the paper's reviewers) calls melody, where
the melody found without the hint already agrees with it. `ask.py` scores every song under every setting, `choose.py`
chooses and tests. The songs and the network's chances are the reviewers' and are not kept here.

F1 per note over the judged notes, %, the mean per kind. Split by work.

## Choosing (24 pop, 25 known tunes, 114 classical themes, 94 hymns)

| | Pop piano | Known tunes | Classical themes | Hymns |
|---|---|---|---|---|
| melodyline alone | 61.55 | 88.44 | 75.22 | 77.65 |
| R1 (chance above 0.5), strength 2, no check | 67.12 | 88.40 | 75.45 | 77.65 |
| **R1, strength 2, check 0.2** | **66.53** | 88.44 | 75.23 | 77.70 |
| R1, strength 4, check 0.2 | 67.86 | 88.28 | 75.23 | 77.70 |
| R2 (likeliest at each start), strength 2, check 0.2 | 64.48 | 88.05 | 78.32 | 76.92 |
| R3 (its log odds), strength 0.5, check 0.2 | 71.85 | 78.21 | 57.84 | 73.67 |

Of the 18 settings four lose nothing outside pop; of them R1 at strength 2 with the check at 0.2 is highest on pop.
Adding the network's log odds themselves (R3) is best on pop and ruinous elsewhere: outside pop it calls almost
nothing melody.

## The test, once (37 pop, 18 known tunes, 102 classical themes, 36 hymns)

| | Pop piano | Known tunes | Classical themes | Hymns |
|---|---|---|---|---|
| melodyline alone | 62.60 | 84.53 | 83.98 | 81.57 |
| LStoM alone, chance above 0.5 | 73.65 | 19.69 | 14.77 | 2.60 |
| LStoM alone, likeliest at each start | 52.74 | 44.44 | 62.25 | 8.79 |
| always leaning | 67.90 | 84.41 | 83.99 | 81.56 |
| **leaning where the check passes** | **67.66** | 84.50 | 84.01 | 81.71 |

Against melodyline alone: pop +5.06 (+3.60 to +6.68; 32 files better, 3 worse; hint used in 36 of 37); known tunes
−0.03 (hint used in 4 of 18); classical themes +0.03 (8 of 102); hymns +0.14 (2 of 36). Both conditions hold.

## What it shows

- The checked hint adds five points on pop piano and leaves the other kinds as they were.
- On pop it is still 6 points under LStoM alone (73.65): leaning recovers under half of what the network knows.
- The check does little here (always leaning: 67.90 and no loss): outside pop this network marks so few notes that
  leaning has nothing to lean on. The safety is the network's silence more than the check.
- Outside pop the network alone is of no use (3 to 62), so it cannot replace melodyline; nor can one tell from a file
  which of the two to trust, other than by such a check.

## The second network (the same, trained on the files 1.3.0's trees learned from)

Chosen by the same rule: R1, strength 4, check 0.2. Test: pop 65.66 (+3.06, +1.15 to +5.46), known tunes 84.52
(−0.01), classical themes 84.28 (+0.29, −1.37 to +1.90; 22 better, 25 worse), hymns 81.08 (−0.49, −1.31 to +0.20).
Alone it scores 64.45, 83.07, 75.89, 68.44: under melodyline everywhere but pop. A smaller gain and no better
elsewhere.

## Limits

- 37 test songs of pop, all POP909; the other kinds were scored before with 1.3.0, and their labels were made by
  program. One pop song (a choosing work) was seen while the script was tried.
- Using it needs LStoM itself (PyTorch) and a trained network, whose training songs are under copyright. That is an
  add-on beside the library, not part of it.
- Only files of one part are concerned. A recording comes to Duet as its melody alone, and is not helped.
