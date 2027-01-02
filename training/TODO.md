# To try at the next retraining

Found by assessment, not yet built. Each needs the trees taught again.

- **The whole song as clues: tried (round 19), better by its rule, not merged** (`training/tried/songwide/`,
  branch `note-hint`). Each note gets its song's place on 81 axes found from the data. Classical themes +2.04
  (+0.67 to +3.60), the other four kinds level. To do before it could ship: the practice parts (the Hub's songs
  among them), files from no collection in the pool, and the library building the picture.
- **A note against the sure melody: tried in the trees (round 21), better by its rule, not merged**
  (`training/tried/sure/`, branch `note-hint`; the add-on trial is `training/tried/lstom/techniques/`, T3). Five
  clues beside the chances around, second trees only. Pop piano +1.12 (+0.62 to +1.63), hymns −0.37 (−0.72 to
  −0.04), the rest level; the Hub's songs level, ensembles of songs −1.0. To ship it the library needs the five
  clues between its two passes.
- **A player described over the whole song**, as the part picker does: against the best other player, not the
  others' mean, and its share of the top-sounding notes. From reading `partsys.py`; not measured.
- **More labelled songs by self-labelling.** As SheetSage2 did for its melody labels (arXiv 2610.05336, appendix
  B.2): the model labels unlabelled MIDI files, and a file is kept only where its melody matches one track closely
  (theirs: onset F1 of 0.7 or more). The risk is a model teaching itself its own mistakes: a strict rule and test
  songs kept apart. Their own melody labels are not published (the public MIDI AutoLabel Dataset has chords and keys
  only, as read on 31 December 2026), so the labels would be ours to make. Not measured.
  Tried for pop piano (`training/tried/selflabel/`): the POP909 model labelling Pop1K7's 1,747 covers is sure of
  90% of the notes in 5 of them only (73% at the median), so nothing was learned from them. Self-labelling needs
  a labeller that knows the music, or a second witness as SheetSage2's track match; pop piano has neither.
  A second witness found for Chinese pop: POP909's melody picks the singer's part out of a band file of the same
  song without doubt (11 of 13 Lakh files of the same title: one part shares 42% to 94% of the melody's runs, no
  other more than 8%). Only 11 such files are open; larger collections are behind logins.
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
- **For the next retraining's pool: PDMX's piano scores with the words under the melody** (`training/tried/words/`,
  branch `note-hint`; `build.py` makes them). 548 scores, 337,813 notes, labelled by their words (the highest note
  where several start at a word). A model taught on them alone is level with 1.3.0 on known tunes, classical
  themes and hymns in one part (+0.6, +1.0, −0.4 on the test works) and 3.5 under it on pop; as a hint it gives
  classical themes +1.6 and pop −1.25. Added to the pool by 1.3.0's recipe (round 18): classical themes +1.35
  (+0.49 to +2.45), pop piano −1.23 (−1.86 to −0.61), the rest level; not better by the rule, not merged. More of the same: sung scores with the singer's staff put
  into the piano's (about 1,300 here already); self-labelling (above).
