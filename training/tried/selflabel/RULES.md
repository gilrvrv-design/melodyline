# Pop piano labelled by a model, then learned from: the rules, fixed before anything is scored

Fixed on 1 January 2027. What 1.3.0 lacks for pop piano in one part is labelled music of that kind; none is
published beside POP909. Pop1K7 (1,747 pop piano covers transcribed from recordings, no melody marked) is such
music without labels. Here a model labels it.

**The labeller**: the trees taught on POP909 in one part alone in the cluster trial (`../clusters`, the model of
the pop cluster: 735 pieces, none of them a test song), with the library's path and carrier.

**A piece is kept** if it has 200 notes or more, the labeller is sure of 90% of them or more (a chance at most
0.2 or at least 0.8), its melody has 30 notes or more, and its melody does not share half of its runs of 8 notes
(as intervals, so in any key) with the true melody of a pop test song. A kept piece's notes: the labeller's
melody 1, the others 0, and the notes it is not sure of −1 (not learned from). If fewer than 200 pieces are
kept, the trial ends there.

**The round** ("round 20"): round 14 as `training/fit/round14.sh` runs it, with one more data file (`d20.py`):
the kept pieces as the kind `self`, at most 400 notes each, weighing 4 with the first kinds, as the scores with
words did in round 18. Nothing else changes.

**Scored once, against 1.3.0 as shipped** (`../words/score18.py`): the 450 one-part songs by kind and the 99 Lakh
songs; F1 per file, paired bootstrap intervals, 10,000 draws, seed 0. Beside it the practice parts (`exam3.py`),
against round 14 and against round 14 taught again here (the control), which tells what the teaching again
itself changes.

**What counts.** "Better" if it is over 1.3.0 in at least one of the five kinds with the interval above 0 and
under it in none by more than 0.5. Whatever comes out, nothing is merged or shipped without the owner's word.

**Said beforehand.** The pop test songs are POP909's, and the labeller learned from POP909: a gain on them says
the labels carry POP909's habit on, not that pop piano from elsewhere is found better; no labelled pop piano from
elsewhere exists to tell. A model's labels hold its mistakes. The pieces are transcriptions of recordings under
copyright: they stay on this machine and are not in the repository. One run, one setting.
