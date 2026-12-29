# A track's name, third round: a judge of the named part

**Tried, not kept.** It meets its rules, but changes 3 of 495 really named files, one of them much for the worse.

The rules were fixed first: [RULES.md](RULES.md). The second round's check blocks a wrong name and a right name whose
part the model missed alike. Here the hint is used if the check passes **or** the named part itself looks like the
melody's (`melodyline.part.part_chance`, 0.3 or more).

## The judge

A logistic model of seven clues of a part, all from what the library already computes: the mean log odds the second
trees give its notes, whether it ranks first, or first or second, among the players by mean chance, its pitch above
the file's, how many of its notes sound together, the share of bars it plays in, its share of the notes. Learned by
`choose.py` from the parts of the 1,398 learning files (2,143 Lakh files told by their words, split by song with
round 2's `group`; `ask.py` asks the questions).

## Choosing, on the 646 choosing files

F1 in the bars where the singer sings, %. No hint: 97.16.

| Rule | Right name | Hard wrong name |
|---|---|---|
| always trust | 98.88 | 92.68 |
| the check alone (round 2) | 98.11 | 96.03 |
| check or A, rank 1 | 98.27 | 95.95 |
| check or A, rank 1–2 | 98.60 | 92.81 (over the limit) |
| check or A, rank 1–3 | 98.75 | 92.69 (over the limit) |
| **check or B, 0.3** | **98.40** | 95.49 |
| check or B, 0.5 | 98.26 | 95.67 |
| check or B, 0.7 | 98.23 | 95.87 |

By the rule (hard wrong names within 3 points of no hint, then the highest right names): B at 0.3.

## The test, once, on the 99 test songs

| | No hint | Always | Check alone | Check or B 0.3 |
|---|---|---|---|---|
| Right name | 96.78 | 98.62 | 98.09 | 98.62 |
| Hard wrong name | 96.78 | 92.11 | 95.48 | 94.48 |
| Any wrong name | | | 96.43 | 96.43 |

Right names: +0.53 against the check (0 to +1.33; 2 files better, none worse). Hard wrong names: −2.31 against no
hint (−4.32 to −0.74), −1.01 against the check (4 files changed). Both conditions of the rules hold.

The second round's test again, with the library as it now is (round 2 in brackets): test songs by their real names
97.04 (97.04), with a named part 98.70 (98.70), without 96.60 (96.60); first set 90.30 (90.30); second set 89.16
(89.16); band songs told by words 98.24 (97.21, 2 files); band songs told by a name 93.66 (93.64). None is lower.

## The files with a really named part (`real.py`)

495 files the library finds a named part in (486 right names, 9 wrong), no hint 96.21:

| | Files | No hint | Check alone | Check or judge | Always |
|---|---|---|---|---|---|
| The name is the singer's | 486 | 96.89 | 98.42 | 98.66 | 98.99 |
| The name is not | 9 | 59.37 | 57.92 | 51.13 | 51.13 |
| All | 495 | 96.21 | 97.68 | 97.79 | 98.11 |

The judge changes three files against the check alone: two right names are now used (482 of 486, the check 476 —
four of the judge's six leave the answer as it was), and one wrong name is now used that the check blocked (share
0.18, the answer falls from 100 to 39). Of the four wrong names the check blocks, the judge accepts that one.

## What it shows

- The rules are met, yet the judge is **not kept**: the library is as the second round left it (the check alone).
  `part.py` here is the judge as it was in the library (`src/melodyline/part.py`, with `PART = 0.3` in `finder.py`,
  commit 93af47c); `real.py` and the test again ran with it there.
- The gain is small and rests on few files: 2 of 99 test songs, 3 of 495 really named files (+0.11 over all of them).
- On real wrong names it does no better than trusting every name; nine files show little, but the look ahead in
  round 2 (a judge from elsewhere accepting none of five) is not matched by this judge.
- The cost is one more learned thing to keep (eight numbers in `part.py`).

Most of these files were used to learn the trees, so only the test songs show the judge on new songs.
