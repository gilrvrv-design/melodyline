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

- **The pop cluster's model beside 1.3.0.** Clusters found from the data put pop piano in one part in a cluster of
  its own (`training/tried/clusters/`, branch `note-hint`). A file the clustering puts there gets that cluster's
  model, every other file gets 1.3.0. Seen after the test on the same songs, so a lead and not a result: pop piano
  +12.3 (+8.8 to +15.6, 61 songs), classical themes −0.55 (two files of 216), nothing else changed. Before it is
  built: a test fixed beforehand on songs not seen, and pop piano in one part from another source than POP909, since
  the cluster is 100% that collection and may have learned its ways.
- **Labelled piano music in one part of other kinds** (classical above all). The clustering sends such files to a
  cluster whose labelled files are bands flattened by program, and its model is 12 points under 1.3.0 on classical
  themes: a cluster is only as good as the labelled songs in it.
