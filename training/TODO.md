# To try at the next retraining

Found by assessment, not yet built. Each needs the trees taught again.

- **Song-wide clues.** A note against the melody the model is already sure of over the whole song (its pitch and
  length against the sure melody's, song-wide and within four bars; the sure melody's share at this pitch class and
  at this pitch and place in the bar). As an add-on to 1.3.0 they gave +2.8 on pop piano in one part (+1.7 to +3.9,
  61 songs) and no loss elsewhere; with several parts nothing moved. Branch `note-hint`,
  `training/tried/lstom/techniques/`.
- **A player described over the whole song**, as the part picker does: against the best other player, not the
  others' mean, and its share of the top-sounding notes. From reading `partsys.py`; not measured.
