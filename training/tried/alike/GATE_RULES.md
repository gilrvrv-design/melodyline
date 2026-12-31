# A detector that hands a file to the pop-only model. Fixed on 31 December 2026 before anything was scored

**The question.** A848 is 15 points over 1.3.0 on pop piano in one part and 20 to 60 under it elsewhere; leaning takes
under half of the gain ([README](README.md)). Can a detector say, file by file, which of the two to trust, so that a
file gets A848's line or 1.3.0's line whole?

**Two detectors**, logistic models of a file, each used at a chance of 0.5 (nothing is chosen):
- **D1, which is better here:** learns "A848's line scores higher than 1.3.0's" from: how sure A848 is (mean of
  |2p − 1|), the share of notes it marks, its mean chance along its own line; the same two of 1.3.0; the share of
  1.3.0's line that A848 marks, and the F1 of the two lines against each other; and the descriptors of D2.
- **D2, what kind is it:** learns "is pop piano" from descriptors of the notes alone: notes a beat, notes sounding
  at a note's start, the pitch range (5th to 95th percentile), the median pitch, the share of notes under middle C,
  the share of starts with more than one note (starts to an eighth of a beat), the median length. No loudness and
  no fine timing: POP909 is played in, the other files mostly are not, and that would tell the collection, not the
  kind.

**Learning the detectors.** The 848 POP909 learning songs, each judged by a model taught on the other half of them
(so its chances there are as on new songs), and the reviewers' other one-part songs of the choosing works.

**The test, once**: the test works of all four kinds. A file goes to A848 if the detector says so, else to 1.3.0.
Beside it: 1.3.0 alone, A848 alone, and the better of the two file by file (what no detector can pass).

**Worth building if** pop is higher than 1.3.0 alone with an interval above 0 and no other kind is lower by more
than 0.5 points.

**Said beforehand.** All pop piano here is POP909: a detector may learn that collection's ways, and so may A848;
there is no pop piano from elsewhere to tell. The test works were scored before for other questions.
