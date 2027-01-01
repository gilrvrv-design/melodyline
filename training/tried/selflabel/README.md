# Pop piano labelled by a model: ended at the labelling

Rules: [RULES.md](RULES.md), fixed and pushed before the labelling.

**What happened.** The trees taught on POP909 alone labelled Pop1K7's 1,747 pop piano covers (`label.py`). A piece
was to be kept if the labeller was sure of 90% of its notes (a chance at most 0.2 or at least 0.8).
**5 pieces were kept, 1,742 were not sure enough.** The rules end the trial under 200 pieces: no round was
taught, nothing was scored.

On 61 of the pieces (every 29th), the labeller is sure of 73% of the notes at the median (quartiles 70% and 75%);
1.3.0 is sure of 68%.

## What it says

- A model taught on POP909 does not know its way in pop piano from elsewhere: it leaves a quarter of the notes
  open. This is the cluster trial's finding again from another side (none of these pieces fell in the POP909
  cluster): POP909's pieces are alike in how they are arranged, and other pop piano is arranged otherwise.
- Labels from such a labeller would be a model's guesses on music it does not know; learning from them was the
  risk named beforehand, and the rule kept it out.

## Not done, and why

- The 90% was set before the pieces were seen. Lowering it now, or learning from the sure notes of every piece,
  would be a rule made after the result; it could be a trial of its own, with the same doubt about the labels.
- The pieces are transcriptions of recordings under copyright: they are not in the repository.
