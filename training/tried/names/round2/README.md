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

On the files with a named part that are not test songs (470, scored in the first round; the name rule having learned
nothing, the learning files were used with the choosing ones, which the rules did not foresee):

| | Files | 1.3.0 | No check | S = 0.2 | S = 0.3 | S = 0.5 |
|---|---:|---:|---:|---:|---:|---:|
| All | 470 | 96.3 | 98.1 | 97.8 | 97.6 | 97.0 |
| The name is the singer's | 460 | 97.1 | 99.0 | 98.6 | 98.3 | 97.8 |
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
