# Piano scores with the words under the melody: the rules, fixed before anything is scored

Fixed on 1 January 2027. Three ways of grouping the songs came to one thing: the pool lacks labelled piano music in
one part other than POP909. Here such music is labelled by itself: in a piano arrangement of a song the words are
written under the melody.

**The scores**: PDMX's scores of one piano part with words, duplicates removed by PDMX's own list, with words under
10 to 60% of the notes: 758. A word is kept with its moment, not its note. Measured before these rules, on the
scores alone: at 40% of the words' moments one note starts, and that note is the highest note sounding 97.8% of the
time.

**The labels.** A note that starts at a word's moment: melody (1) if it is the only note starting then. Where
several start: in labelling **E** all are not known (−1); in labelling **T** the highest is melody and the others
are not (0). A note that starts while a note of a word's moment still sounds is not melody (0). Every other note
is not known (−1): stretches without words may carry the melody too. Grace notes are left out.

**Kept**: scores of 200 notes or more with 30 melody notes or more. **No test song**: a score that shares half or
more of its runs of eight pitches with a test song's is dropped, and the number is reported.

**The models**, each by the recipe of [alike](../alike/README.md) (`taught`): **WE** on the scores labelled E;
**WT** on the scores labelled T; **WT+P** on the scores labelled T and POP909's 848 learning songs.

**The songs scored**: the 450 one-part songs of the checked hint's pack, split by work as before. Known tunes,
classical themes and hymns are the kinds this is for; pop is reported beside them.

**Choosing**: on the choosing works, the model with the highest mean over the three kinds' means. **The test, once**
on the test works, the chosen model two ways:
1. in 1.3.0's place: F1 by melodyline's line against 1.3.0, each kind, paired bootstrap intervals (10,000 draws,
   seed 0);
2. as a checked hint to 1.3.0, at the one setting fixed in [the earlier trials](../alike/BOOST_RULES.md)
   (reading R1, strength 2, check 0.2), against 1.3.0 alone.

**What counts**: a way "helps" if it is over 1.3.0 in at least one of the three kinds with the interval above 0
and under it in no kind, pop included, by more than 0.5.

**Said beforehand.** Labelling T is the highest-note rule where several notes start; it is used for learning only,
and the test songs' truth is the reviewers'. The scores are songs (hymns, classical songs, folk, a few pop), not
instrumental piano music, and about 550 of them is small beside 1.3.0's 18,519 records. The test works have been
scored in several trials; only the model is chosen here, on the choosing works.
