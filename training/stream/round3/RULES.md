# One player, third round: rules, 28 December 2026, before anything was built

The second round's trees (../round2) gained on every kind held back but classical piano. This round keeps those trees
and changes only how much they are trusted, piece by piece.

1. **A gate.** For each training piece, the second round has the earlier trees' chances and the chances of the half
   model that did not learn from it. The gate learns, from the twelve numbers describing the piece and six summing up
   the two sets of chances (their means and spreads, how far apart they are, how many notes the earlier trees are sure
   of), whether the new chances fit that piece's melody better (lower log loss). Kinds weigh alike. Small trees
   (100, depth 3, at least 10 pieces a leaf), fixed here.
2. **The weight** of the new trees in a piece is A times the gate's chance that they fit better.
3. **More classical pieces to choose by.** The classical pieces and rags that the second round left out because they
   have no plain version (as one player's notes their "shared" version is the piece as written), and the classical
   pieces and rags set aside as "dev" in the training data, join the 13 held back. None was learned from.
4. **Choosing.** A in 0.6, 0.75, 1: the one with the highest mean over the kinds held back, among those where no kind
   is more than half a point below 1.3.0. The second round's fixed weights are shown beside them on the larger set,
   but cannot be chosen: that round is over. If no A qualifies, the round stops there.
5. **Tests**, once, with what was chosen, as in the second round's rules; kept only if none is lower than 1.3.0 by
   more than chance.
