# Groups a detector can name, kept only if they score better: the rules, fixed before anything is scored

Fixed on 1 January 2027. [Clusters by looks](../clusters/README.md) can be recognised but are not aimed at the
score; [groups by score](../works/README.md) are neither stable nor recognisable. Here every group is a simple
rule on a file's picture, and a rule is kept only if it is shown to score better on files it did not see.

**The files**: the pool of the clusters trial, unchanged. By its song, a file is in the **confirming part** (one
song in five, by a hash of the song's name) or the learning part; the learning part keeps the pool's two halves.

**A split.** A node is a set of files (at first, all). Its candidates: each of the first six principal axes of the
files' pictures (the clusters trial's axes), cut at the node's median. For a candidate, first trees (100 rounds,
at most 300,000 notes each) are taught on each side and each half of the learning part, and on the whole node and
each half. A file's score is the mean log loss of its drawn notes under trees of the half that did not see it.
The candidate with the largest fall in mean loss, sides against whole node, over the learning part is chosen.

**Kept only if confirmed.** On the node's files of the confirming part (seen by none of these trees), each file is
scored by the whole node's trees and by its side's trees (the mean over the two halves' trees). The split is kept
if the mean fall in loss has a paired bootstrap interval (10,000 draws, seed 0) above zero. One candidate is
confirmed per node; if it fails, the node is a leaf.

**The tree**: at most three levels (eight leaves); a side of fewer than 1,500 files is not split off.

**If the first split is not kept**, the answer is that one general model is best; nothing more is run.

**Else the models and the test** are as in the clusters trial (`fit.py`): each leaf's first and second trees by
its recipe on all the leaf's files; G unchanged; a test file goes down the tree by its own picture; the 450
one-part songs and the 99 Lakh test songs, each kind for itself, F1 by melodyline's line, paired bootstrap
intervals of leaves − G, beside 1.3.0, the clusters by looks and the groups by score.

**What counts**: "it helps" if the leaves are over G in at least one kind with the interval above 0 and under G in
no kind by more than 0.5.

**Said beforehand.** The score that chooses and confirms splits is the first trees' loss on 120 drawn notes a
file, not the F1 of the line. The test songs have been scored in several trials; nothing here is chosen on them.
G is under 1.3.0 off pop. POP909 in one part is in the pool, so a leaf may be that collection.
