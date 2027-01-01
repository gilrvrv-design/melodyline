# A note against the melody the model is sure of: the rules, fixed before anything is scored

Fixed on 2 January 2027. As an add-on to 1.3.0 these clues gave pop piano in one part +2.8 and no loss elsewhere
(`../lstom/techniques`, T3). Here they are taught with the trees.

**The clues** (`sure.py`, T3's five, unchanged): from the first trees' chances, the sure melody is the notes at
0.5 or more (the top tenth if fewer than 8). Each note gets its pitch against the sure melody's median over the
song and within four bars, its length against the sure melody's median, the sure melody's share at its pitch
class, and at its pitch and place in the bar.

**The round** ("round 21"): round 14 with the five clues beside the 70 chances around, for the second trees. The
first trees do not see them, so they are round 14's own (the control of `../songwide` gave them byte for byte);
only the second trees are taught, by round 14's recipe, on the same songs and notes. In teaching, the sure melody
comes from the half model that did not see the song, as the chances around do. The path, the carrier's and the
duets' trees are the shipped ones.

**Scored once, against 1.3.0 as shipped** (`score21.py`): the 450 one-part songs by kind and the 99 Lakh songs;
F1 per file, paired bootstrap intervals, 10,000 draws, seed 0. And the practice parts (`exam3.py`) against
round 14.

**What counts.** "Better" if it is over 1.3.0 in at least one of the five kinds with the interval above 0 and
under it in none by more than 0.5. A practice part lower by more than 1 point is named; if the mean of the Hub's
songs is lower by more than 1, it is not better for the Hub, whatever the test says. Nothing is merged or shipped
without the owner's word.

**Said beforehand.** The add-on trial chose these clues on these same test songs, so a gain on pop piano here is
in part a second look at songs that had a say. There the sure melody came from 1.3.0's last chance and the model
on top learned from like songs; here it comes from the first chance and the pool is 1.3.0's. One run, one
setting.
