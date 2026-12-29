# A track's name as a hint, second round: kept (on the branch `name-hint`)

[The rules](RULES.md) were written first, after Duet's feedback on 1.4.0. What came of each part:

## 1. Learning the name rule: no better than the list, so the list stays

`parts.py`: the 2,151 Lakh files told by their words have 19,533 parts, 2,251 of which sing. `fit.py`: a logistic model
of a name's words and four facts of its track, learned from 1,405 files' parts and shown on 647 others.

| Rule | Files with a named part, of 647 | The named part sings |
|---|---:|---:|
| Learned, T = 0.5 | 159 | 96.9% |
| T = 0.6 | 142 | 96.5% |
| T = 0.7 | 139 | 97.1% |
| T = 0.8 | 135 | 97.8% |
| T = 0.9 | 7 | 85.7% |
| The first round's list of words | 155 | 97.4% |

No T reached the 98% the rules asked for, so the learned rule is not used. It learned the list's own words: melody,
melodie, vocal, chant, voix, lead, vocals, lyrics, melodia, voice, canto, voz for; bass, guitar, piano, strings against
(`names_learned.json`). The names that were wrong are plain ones ("melody", "Vocal", "Solo Vox", "Melodie 4"): tracks
named as the melody that the words do not follow. No reading of a name tells those.

The three facts of the format were kept with the list (`melodyline.names`): the first track's name is the song's title;
a track of several channels names none of them; a name that is exactly one of General MIDI's 128 instruments is that
instrument. In these files they change one named part of 477, a wrong one ("Synth voice").

## 2. The music checks the name: S = 0.2

On the files with a named part that are not test songs (475, scored in the first round; the name rule having learned
nothing, the learning files were used with the choosing ones, which the rules did not foresee):

| | Files | 1.3.0 | No check | S = 0.2 | S = 0.3 | S = 0.5 |
|---|---:|---:|---:|---:|---:|---:|
| All | 475 | 96.2 | 98.1 | 97.6 | 97.4 | 96.9 |
| The name is the singer's | 465 | 96.9 | 99.0 | 98.4 | 98.1 | 97.6 |
| The name is not | 10 | 63.4 | 55.5 | 62.1 | 62.1 | 62.1 |
| Share of files where the hint is used | | | 100% | 97% | 96% | 91% |

Without a check the wrong names lose 7.9 points, more than the 3 the rules allow; of the others S = 0.2 has the highest
mean. The price: where the melody found without the hint misses the named part entirely, the hint is not used, and
those are files it would have helped most. Ten wrong names are few to choose by.

## 3. Two players

Not one of the scored files has two players, and in 1.4.0 the lean was lost in the two-player trees. `lead` is now
ignored with fewer than three players, and the documentation says so.

## 4. In the library

`melodyline.names.named_player` (the rule), `find_led` (the check; says whether the hint was `used` and the `share`),
`led_of_midi` and `melody_of_midi(midi, names=True)` (a file's names read and used). Fixed on the way: 1.4.0 counted
`lead` among the players that have notes, so a player without notes before it moved it.

## The test, once (`test.py`)

| | Files | 1.3.0 | With the names | Change (95% interval) | Files changed |
|---|---:|---:|---:|---|---:|
| Test songs, all | 99 | 96.78 | 97.04 | +0.26 (+0.01 to +0.72) | |
| Test songs with a named part (all 21 names right, all used) | 21 | 97.48 | 98.70 | +1.22 (+0.08 to +3.35) | |
| Test songs without | 78 | 96.60 | 96.60 | 0 | 0 |
| Benchmark, first set | 75 | 90.30 | 90.30 | 0 | 0 |
| Benchmark, second set | 82 | 89.15 | 89.16 | +0.00 | 1 |
| Benchmark, band songs told by words | 51 | 97.20 | 97.21 | +0.00 | 1 |
| Benchmark, band songs told by a name (the answer is the name: no evidence) | 70 | 91.68 | 93.64 | +1.96 | 10 |

The test songs gain and no group is lower, so it is kept. The gain is smaller than the first round's (the band songs
told by words had 98.1 without the check): the check withholds the hint where it would have changed most.

## A correction, found on checking

S was first chosen on the 470 files the first round's `score.py` called not kept out. Its `held` was wrong (a pattern
with doubled backslashes: file names with a version number went to the wrong side): of its 26 "songs kept out of
training" 8 are, and 13 of the 21 test songs here were among the 470. `fit.py`'s `group` is right (it agrees with the
training data's own keys for all 1,846 files that have one). The table above is the 475 files that are truly not test
songs; S = 0.2 is chosen on them as before. The test is not touched by the choice: in all 21 test songs with a named
part the share is over 0.5, so every S here, and no check at all, gives the same 98.70.

## Checked afterwards, and what the name rule misses

A review of the code found the finder and the file reading sound (without a hint, 250 random pieces answer as on
`main`), and one fault in the rule: a name was compared with the instruments' names by its letters alone, so "Lead
Voice" was taken for "Lead 6 (voice)". Now the whole name is compared. No part of the 2,151 files is read differently
for it, and on the 99 test songs `led_of_midi` names the same parts as `test.py`, so the numbers above hold.

Left as measured, each a melody's name not recognised and never another's trusted:

- a digit or underscore joined to the word ("Vocals_1", "Melody1"), an accent ("Mélodie"), and "voix";
- names the words against catch by chance ("Bob Vocals" by "b v", "Charming melody" by "harm");
- a file whose first track holds the notes, a one-track file among them: the first track's name is read as the title;
- drums on the named track are not counted as a second part of it.

## A look ahead, not a result: a second judge for the names the check blocks

The check blocks 15 of the 473 scored files that are not test songs: 10 right names, 5 wrong. A track judge from
elsewhere ([midi-melody-identification](https://github.com/lucainiaoge/midi-melody-identification), MIT, learned from
about 50 files labelled by ear, not from names) ranks the named part first or second among its file's parts in all 10
right ones and in none of the 5 wrong ones. Using the hint where the check passes or the judge ranks the part so would
give 98.21 on these files (the check alone 97.63, no check 98.07) with the wrong names at 62.1 as now. The rule was
read off these 15 files, so it shows only that a judge of the track can tell what the share cannot; one of our own,
learned from the files told by their words, would have to be chosen and tested on files not seen here.
