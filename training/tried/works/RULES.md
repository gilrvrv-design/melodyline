# Groups made by what works: the rules, fixed before anything is scored

Fixed on 1 January 2027. [Clusters by looks](../clusters/README.md) sent files to the right model but were not
made to raise the score. Here the groups are made by the score itself.

**The files**: the pool of the clusters trial, unchanged (19,367 files, 2,542,338 drawn notes, each file in one of
two halves by its song).

**Making the groups.**
1. Start: four groups, from a mixture of four Gaussians on the files' pictures (the same pictures and axes as the
   clusters trial).
2. A round: for each group and each half, first trees (100 rounds of boosting, else the trial's settings) are
   taught on the group's files of that half. Every file is then scored by every group's trees **of the half that
   did not see it**: the mean log loss of its drawn notes. The file moves to the group that scores it best.
3. A group left with fewer than 300 files is closed and its files go to their next best group.
4. Rounds go on until fewer than 2% of the files move, at most six rounds.

If every file ends in one group, the answer is that one general model is best, and that is reported.

**The detector.** A classifier (gradient-boosted trees) from a file's picture on the principal axes to its group,
taught on the pool; its rate of right answers is measured on each half by the classifier taught on the other. A
new file goes to the group the detector names.

**The models**: for each group, first and second trees by the clusters trial's recipe (`fit.py`: 300 rounds,
second trees from chances given by the half that did not see the song). **G**, the general model, is the one
taught in the clusters trial, unchanged.

**The test, once**: the 450 one-part songs of the checked hint's pack and the 99 Lakh test songs of several parts,
whole files, each kind for itself. F1 per file by melodyline's own line, mean per kind, paired bootstrap intervals
(10,000 draws, seed 0) of groups − G. Beside them: 1.3.0 and the clusters by looks, from that trial.

**What counts.** "Groups by what works help" if they are over G in at least one kind with the interval above 0 and
under G in no kind by more than 0.5. They are "better than clusters by looks" only if the same holds against them.

**Said beforehand.** These test songs have been scored by G, by the clusters and by several other trials: nothing
here is chosen on them, and the numbers of this trial (four groups, 2%, six rounds, 300 files) are fixed above.
Known tunes, classical themes and hymns come from collections the pool holds none of; the pop test songs are
POP909, as 848 files of the pool are, so a gain there is a gain on that collection. G is weaker than 1.3.0
off pop; a gain over G is not a gain over 1.3.0. A file's picture is taken from its drawn notes in learning and
from all its notes at the test.
