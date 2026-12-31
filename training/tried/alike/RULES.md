# Does learning from one kind of music make melodyline better at that kind? Fixed on 31 December 2026 before anything was scored

**The assumption to check.** LStoM leads melodyline on pop piano in one part because it learned from such songs alone
([its techniques](../lstom/techniques/README.md)). Two things are in it, and they are told apart here:
more songs of the kind, and no songs of other kinds.

**The kind.** Pop piano in one part: POP909, the melody, bridge and piano tracks merged, loudness 64, the singer's
line the melody, as the reviewers' test songs are. Only this kind is scored; what becomes of other kinds is not asked.

**The models.** melodyline's own steps with its own clues, taught afresh: first trees on the 412 clues, second trees
on the chances around (the first chances for them from trees that did not see the song, two halves), the usual line.
The learner is scikit-learn's histogram boosting (300 trees, rate 0.05, 31 leaves, 200 notes a leaf), the same for
all, not the one 1.3.0 was made with, so each is compared with the others first and with 1.3.0 second.

| | Learns from |
|---|---|
| A100, A300, A848 | 100, 300 or all 848 POP909 songs that are not test songs |
| B300 | A300's songs and the reviewers' 389 one-part songs of other kinds (known tunes, classical themes, hymns) |

**The test, once**: the reviewers' 61 POP909 test songs (kept out of 1.3.0 and of LStoM), F1 per note. Beside the
models: melodyline 1.3.0, and LStoM trained on POP909, from the files sent.

**What is said if**
- A848 over 1.3.0, the interval above 0: learning from the kind helps at that kind.
- A100 < A300 < A848: it is the number of such songs.
- A300 over B300, the interval above 0: other kinds in the learning cost something; if not, they do not, and
  "more alike" means only "more of them".

**Said beforehand.** One kind, 61 songs, one learner. A300 and B300 differ in the number of notes learned from as
well as in their kinds.
