# A track's name as a hint: rules, 28 December 2026, before anything was counted or scored

Question: when exactly one track of a MIDI file is named as the melody or the voice, should melodyline lean towards it?

- The name rule is the one that labelled training files (`sources/lakh.py`: `MEL`, `NOT`, exactly one such track with 60
  notes or more, two parts or more), unchanged.
- How often a name is right is counted where the answer does not come from a name: Lakh files whose words tell the
  singer and which also have one named track (`agree.py`). All such files count: nothing is learned from them here.
- The hint: `W` added to the log odds of the named part's notes before the player of each bar is picked and the line is
  found. `W` is chosen from 1, 2, 4 and "only the named part" on the words-told songs kept out of training (the songs of
  `exam9`), by mean F1 against the words.
- Then, once, with that `W`: the benchmark's band songs told by words (51) and its well-known pieces (157), the hint
  given wherever the file has such a name; the other benchmark files cannot change, having no such name or their answer
  being the name itself (70 band songs: reported, not counted as evidence).
- Kept only if no group is lower by more than chance and the words-told songs gain. A file without such a name must get
  the same answer as before, note for note.
