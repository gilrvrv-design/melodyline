# Do LStoM's techniques add to melodyline? Fixed on 31 December 2026 before anything was scored

LStoM's code was read (the reviewers' port, `lstom.py`, MIT). What it has that melodyline may lack:

| | Technique | Here |
|---|---|---|
| T1 | The song's key: whether a note is in its scale | the key by Krumhansl's profiles over the whole song; in scale or not, the profile's weight of the note's pitch class, its degree, how sure the key is |
| T2 | Its six features as they are | pitch, length, distance to the sounding note below and above, place in the bar, in scale (their `feats`) |
| T3 | Memory beyond the phrase (its network reads on from note to note; it was trained on pieces of 50 notes) | where melodyline is sure over the whole song: the note's pitch and length against the sure melody's, song-wide and within four bars; the sure melody's share at this pitch class and at this pitch and place in the bar |
| T4 | Focal loss | weights of that shape, from melodyline's own chance: 0.75 or 0.25 times (1 − chance of the truth)² |
| T5 | T1, T2 and T3 together | |

More songs of the same kind (their 693 POP909 songs) is not a technique; the control shows what that alone gives.

**The measure.** Retraining all trees takes days and 60 GB. Instead a small model (gradient-boosted trees) reads
melodyline's two chances and all its 412 clues of a note and gives the chance again: the **control**. Each technique
is the control plus its clues (T4: the control with weights). The **placebo** is the control plus two columns of
noise: how much two fits differ for nothing. The new chance goes through the usual line. A technique adds something
only if it beats the control; that it beats melodyline alone shows only what learning from like songs gives.

**The songs**, none learned from by 1.3.0's trees:
- one part: the reviewers' 450 songs (pop piano, known tunes, classical themes, hymns), F1 over the judged notes;
- several parts: the 99 Lakh test songs told by their words, those of three players or more, F1 over the notes in
  the bars where the singer sings.
Two halves by work (SHA-1 of the work, or of the song's name); the model learns from one and is scored on the other,
both ways, so every song is scored by a model that did not see its work. One part and several parts apart.

**Said to add something** if in some kind the mean rises against the control with a 95% interval (songs drawn again)
above 0 and above the placebo's change, and no kind falls with an interval below 0.

**Said beforehand.** Both sets were scored before (the one-part songs for the hint, the test songs for the names);
nothing is chosen here, there are no settings to choose, and each technique is run once as written. This shows
whether the clues hold something the 412 do not; trees taught with them from the start might use them better or no
better. A no here is "no sign of it", not proof.
