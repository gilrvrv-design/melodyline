# To try at the next retraining

Found by assessment, not yet built. Each needs the trees taught again.

- **Song-wide clues.** A note against the melody the model is already sure of over the whole song (its pitch and
  length against the sure melody's, song-wide and within four bars; the sure melody's share at this pitch class and
  at this pitch and place in the bar). As an add-on to 1.3.0 they gave +2.8 on pop piano in one part (+1.7 to +3.9,
  61 songs) and no loss elsewhere; with several parts nothing moved. Branch `note-hint`,
  `training/tried/lstom/techniques/`.
- **A player described over the whole song**, as the part picker does: against the best other player, not the
  others' mean, and its share of the top-sounding notes. From reading `partsys.py`; not measured.
- **More labelled songs by self-labelling.** As SheetSage2 did for its melody labels (arXiv 2610.05336, appendix
  B.2): the model labels unlabelled MIDI files, and a file is kept only where its melody matches one track closely
  (theirs: onset F1 of 0.7 or more). The risk is a model teaching itself its own mistakes: a strict rule and test
  songs kept apart. Their own melody labels are not published (the public MIDI AutoLabel Dataset has chords and keys
  only, as read on 31 December 2026), so the labels would be ours to make. Not measured.
- **A switch for which melody is meant.** The training sources do not agree (the singer's line, the singer with the
  lead instrument, a right hand's top line). SheetSage2 gives its model a hint of the source's convention in
  training and sets it at use. Here: a clue of the convention on every training note, chosen by the caller. Not
  measured.

# To try without a retraining

- **The pop cluster's model beside 1.3.0: checked, not worth building as it is.** Clusters found from the data put
  POP909 in one part in a cluster of its own (`training/tried/clusters/`, branch `note-hint`), and sending that
  cluster's files to its model gave pop piano +12.3 on POP909 test songs (seen after the test). But of 2,155 piano
  pieces from two other collections, none falls in that cluster: it is the collection, not the kind. What is left
  to try: pop piano with a known melody from another source (none is published; covers could be matched to band
  files of the same songs), to see whether a model taught on POP909 finds its melody better than 1.3.0.
- **Grouping the songs, a model for each group: three ways tried, none helps off POP909** (`training/tried/clusters/`,
  `works/`, `splits/`, branch `note-hint`): by looks, by score, and by splits kept only if confirmed. What decided
  each time was whether the pool holds labelled music like the file. Not worth another way of grouping before the
  pool holds such music; the song's picture as clues to one model (first entry above) is the untried route.
- **Labelled piano music in one part of other kinds** (classical above all): what every way of grouping lacked.
  Ways to get it without marking by hand: (1) piano scores with the words under the melody: PDMX's table lists
  254,077 scores, 5,990 of one piano part with words (duplicates removed), of which 758 have words under 10 to 60%
  of their notes (551 of 200 notes or more; the others are a melody alone, 1,711, or a few words, 3,487). Not yet
  opened: whether a word can be tied to its note or only to its moment. (2) sung scores with the singer's staff
  put into the piano's (about 1,300 here already). (3) self-labelling, in the to-do above.
