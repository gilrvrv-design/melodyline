# The whole song as clues to the one model: the rules, fixed before anything is scored

Fixed on 1 January 2027. The trials of grouping (`../clusters`, `../works`, `../splits`) and of more music
(`../words`) say one model does not serve every kind of music, and a model for each group does not help either.
Untried: the one model told what song a note is in, so that it may answer by kind itself.

**The song's picture**, nothing picked by hand, as in `../clusters`: of each clue over all the song's notes, the
mean, the spread and the share missing; standardised; its principal axes up to 90% of the variance, found on the
pool's songs (no labels are used). The records' clues and the library's differ in a few notes of a
song, not in whole clues (checked on 16 records, with no labels), so all 412 go in. Every note of a song gets the song's place on these axes as further clues.

**The round** ("round 19"): round 14 as `training/fit/round14.sh` runs it (1.3.0's pool, caps, weights, trees,
rows; the scores with words of round 18 are not in it), with the axes added to the clues of the first trees (412
and the axes) and to those of the second trees (the 70 chances around and the axes). The path and the carrier's
own trees are the shipped ones.

**Scored once, against 1.3.0 as it is shipped** (`score19.py`: the library's steps with the new trees; F1 per
file, mean per kind, paired bootstrap intervals, 10,000 draws, seed 0): the 450 one-part songs (known tunes,
classical themes, hymns, pop piano, each for itself) and the 99 Lakh test songs of several parts.

**What counts.** "Better" if it is over 1.3.0 in at least one of the five kinds with the interval above 0 and
under it in none by more than 0.5. Whatever comes out, nothing is merged or shipped without the owner's word.

**Said beforehand.** One run, one setting (90%, both passes). The practice parts (`exam3.py`) are not run: that
script gives a model the 412 clues only. These test songs were scored in several trials, and the idea comes from
the cluster trial, which saw them. A picture that tells the collection lets the model learn each collection's
habit of labelling; that is the aim, and also the risk for a file from no collection in the pool.
