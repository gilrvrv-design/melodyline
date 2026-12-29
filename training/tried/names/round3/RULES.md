# A track's name, third round: a judge of the named part. Fixed on 29 December 2026 before anything was scored

**Why.** The second round's check (a fifth of the melody found without the hint is the named part's) cannot tell a
wrong name from a right name whose part the model missed: it blocks both. In the 15 files it blocks, a judge of the
track from elsewhere told the 10 right names from the 5 wrong ones (round2/README.md, "a look ahead"). Those 15 files
have been looked at; nothing is chosen on them.

**The question, asked of many files.** The 2,151 Lakh files told by their words say which parts sing. For a file with
three players or more, any part can be put to the finder as the one said to lead:
- *a right name*: the singing part of most notes;
- *a wrong name, hard*: of the parts that do not sing, the one whose notes the model gives the highest mean chance;
- *a wrong name, any*: one other part that does not sing, drawn by the file's name.
No music is made or changed; only the question "is this part the melody's?" is asked of real parts. Real wrong names
are not drawn at random (they are often a doubling or a second voice), so the hard case is the one to go by.

**The judge.** Two candidates, both from what the library already computes (numpy only, no model from elsewhere):
- A: the part's rank among the file's players by the mean chance the second trees give its notes; accepted at rank R
  or better, R of 1, 2, 3.
- B: a logistic model of the part (that mean chance and rank, its pitch against the file's, how many of its notes
  sound together, the share of bars it plays in, its share of the notes), learned from the learning files' parts
  (`fit.py`'s `group`, by song); accepted at chance T or more, T of 0.3, 0.5, 0.7.

**The rule.** The hint is used if the second round's check passes or the judge accepts the part.

**Choosing**, on the choosing files only: among the settings whose hard wrong names lose no more than 3 points against
no hint, the one with the highest mean on the right names. If none does better there than the check alone, the round
stops and nothing is kept.

**The test, once**, on the 99 test songs (no tree learned from them): right names must score higher than with the
check alone, and hard wrong names must lose no more than 3 points against no hint. Then the second round's test again
(test songs by their real names, the benchmark's sets), which must not be lower anywhere. The 496 files with a real
named part are reported with their 10 wrong names, for what ten files show.

**Said beforehand.** The trees learned from most learning and choosing songs, so the chance they give is surer there
than on new music; only the test songs show the judge on new songs. A learned judge B is one more thing to keep.
