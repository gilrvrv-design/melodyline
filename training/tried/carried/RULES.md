# Round 17: the carried Lakh versions added. Rules, 28 December 2026, before the data was built

Question: does learning from more versions of the same songs, their melody carried by matching from the best-told
version (`sources/pairs.py`, told as `version`), make melodyline better?

- Data: round 14's files, unchanged, plus `d17_*.pkl`: for every Lakh song already learned from (in `d9_*.pkl`, so no
  exam song and none like one), its files told as `version` that round 14 left out, under `build9.told`'s own filters,
  at most three a song (the fewest players first), cut and varied as `build9.cutout` does. Same song id as the song's
  other versions, kind `lakh:band` or `lakh:few`, so the caps and weights of round 14 hold.
- Learning: `round14.sh` with the new files added and nothing else changed (same caps, weights, trees, seeds).
- The two-player, vocal and orchestral trees of 1.3.0 and the carrier step's numbers are kept as they are.
- Scoring: the practice sets first. The benchmark (278 files) and the short simple pieces once, with the trees as
  they come out; nothing is set after looking.
- Kept only if no benchmark group and no practice part is lower by more than chance (95% range of the change over
  pieces) and at least one is higher. Otherwise 1.3.0 stays and this is recorded as tried.
