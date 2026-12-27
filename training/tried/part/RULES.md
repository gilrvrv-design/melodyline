# The part's chance in the carrier step: fixed on 27 December 2026 before anything was scored

- The part picker: partsys.py as received, its `bar` model, trained on melodyline's practice files (two or more
  players, no `dev` kinds). Its chance for a part in a bar is added, as log odds times one weight W, to the evidence
  from which the carrier step picks a player per bar. Nothing else changes: the lift, the cost of a change, the path.
- W is chosen from 0, 0.25, 0.5, 1, 1.5, 2, 3 on the practice sets (never learned from by any tree), songs whose id's
  checksum is even ("choosing half"). The other half ("checking half") is scored once with the W chosen.
- Only versions with three or more players are touched (the carrier step does not run with fewer).
- Success, on the checking half: a gain of a point or more on songs with a singer (exam6 bands, exam9 Lakh), and no
  loss beyond half a point on any of: many parts without a singer and chorales (exam10), art songs and orchestra
  (exam3, exam5), other versions (exam8).
- Then, once: the 278 benchmark files. Nothing is set after looking at them.
- Not used: the "Holy, Holy, Holy" files (looked at), the reviewers' 300 random songs (theirs to score).
W chosen on the choosing half: 1 (the best mean over its 297 versions)
