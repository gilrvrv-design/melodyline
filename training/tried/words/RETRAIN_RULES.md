# Round 14 again with the scores labelled by their words: the rules, fixed before anything is scored

Fixed on 1 January 2027. [The trial](README.md) found the 548 scores good to learn from and not good as a model of
their own. Here they join the pool 1.3.0 learned from.

**The round** ("round 18"): round 14 as `training/fit/round14.sh` runs it, with one more data file, `d18.pkl`
(`d18.py`): the 548 scores in labelling T as the kind `words`, clues by the training's own `base.feats2`.
Decided here, not tried: at most **400** notes of a score are learned from (as for the piano pieces `rag` and
`cla`), and the kind counts **4 times**, with the first kinds and the real files (`fit12.OLD`). Nothing else
changes: the other files, caps, weights, trees, the path and the carrier step are round 14's.

**Scored once, against 1.3.0 as it is shipped** (melodyline's own line, F1 per file, mean per kind, paired
bootstrap intervals, 10,000 draws, seed 0):
1. the 450 one-part songs of the checked hint's pack: known tunes, classical themes, hymns, pop piano, each for
   itself, over all their works (no choosing is done here, so no half is set apart);
2. the 99 Lakh test songs of several parts.

Beside them, the practice parts round 14 printed (`exam3.py`: hub, piano, ten, band, pop), round 14 and round 18
side by side.

**What counts.** Round 18 is "better" if it is over 1.3.0 in at least one of the five kinds with the interval
above 0 and under it in none by more than 0.5. A practice part lower by more than 1 point is named. Whatever
comes out, nothing is merged or shipped without the owner's word.

**Said beforehand.** One run, one setting of cap and weight. The one-part songs were scored in several trials and
chose labelling T over E (on half their works): a gain on them is in part a gain on songs that had a say. The
benchmark's exams are not touched. The scores are songs, so instrumental piano music is still not in the pool.
