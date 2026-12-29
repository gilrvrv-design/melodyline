# A track's name as a hint (`find_melody(..., lead=)`): kept, then changed in [the second round](round2/README.md)

Rules: [RULES.md](RULES.md), written first. Nothing is learned here; the trees are 1.3.0's.

**Is a name right?** Lakh files whose words tell the singer (`agree.py`): 2,151; no track named as the melody or the
voice 1,486; several 167; exactly one 498, and it is the singer's part in 488 (98.0%).

**The hint on those files** (`score.py`; 496 scored; F1 against the words, in the bars where the singer sings):

| | Files | 1.3.0 | Boost W=1 | W=2 | W=4 | Only the named part's notes (W=30) | Checked name, 30% | 50% | 70% | The named part's top line |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All | 496 | 96.2 | 97.3 | 97.8 | 98.1 | 98.0 | 97.8 | 97.1 | 96.7 | 97.9 |
| The name is the singer | 486 | 96.9 | 98.1 | 98.7 | 99.0 | 99.1 | 98.6 | 97.9 | 97.3 | 99.5 |
| The name is not the singer | 10 | 63.4 | 62.1 | 57.4 | 55.5 | 41.2 | 61.9 | 61.9 | 63.4 | 20.3 |
| Songs kept out of training | 26 | 94.0 | 94.7 | 96.1 | 98.3 | 98.9 | 95.8 | 95.8 | 94.1 | 99.3 |

**Corrected in [the second round](round2/README.md):** `score.py`'s `held` is wrong, and only 8 of these 26 songs were kept
out of training. The 21 that were have 97.5 with 1.3.0 and 98.7 with W=4.

The boost adds W to the log odds of the named part's notes after the second trees. The checked name runs 1.3.0 and, where
that share or more of its line lies in the named part, answers with the named part's top line. Most of these songs were
learned from, so 1.3.0's score on them flatters it.

W: the rule chose by the 26 songs kept out of training, which gives W=30 (98.9) over W=4 (98.3), a difference of no
weight on 26 songs; W=4 was taken, being better on all 496 and far better where the name is wrong. This departs from the
rule as written.

**The benchmark, once** (`bench.py`, W=4 and the checked name at 30%):

| Group | Files | With such a name | 1.3.0 | Boost | Checked name |
|---|---:|---:|---:|---:|---:|
| First set of well-known pieces | 75 | 5 | 90.3 | 90.3 | 90.1 |
| Second set | 82 | 10 | 89.2 | 89.2 | 89.1 |
| Band songs told by words | 51 | 8 | 97.2 | 98.1 | 97.2 |
| Band songs told by a part's name (the answer is the name: not evidence) | 70 | 70 | 91.7 | 95.0 | 93.5 |

With the boost no well-known piece changes its score; among the band songs told by words one is better and two a little
worse. The checked name lowers three well-known pieces, where the melody leaves the named part. A file without such a
name gets 1.3.0's answer.

Limits: files with words are often carefully made, so names elsewhere may be right less often; ten files with a wrong
name is few; only 15 of the 157 well-known pieces have such a name.
