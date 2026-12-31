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
