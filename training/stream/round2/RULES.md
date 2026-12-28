# One player, second round: rules, 28 December 2026, before anything was built

Aim: trees for a file whose notes all belong to one player that are better on pop piano and no worse on any other kind
of one-player music than 1.3.0. The first round (../README.md) gained on pop piano and lost a little elsewhere.

What changes from the first round:
1. More kinds, and the plain versions only (nothing thinned, passed or made a second voice by program): POP909 as
   before; classical piano and rags (`cla`, `rag`), CMU, art songs (`lied`), sung scores (`pdmx`), solos over a piano
   (`duo`), folk tunes with a made accompaniment (`folk`); at most 300 songs a kind.
2. Every kind weighs alike (POP909 no longer twice).
3. Twelve numbers that describe the whole piece, from its notes alone (how many notes sound together, how wide and how
   high it lies, how often the melody could be the top note's, how even its lengths and loudness are), are read by the
   new trees beside what they read before, so that they can tell an arrangement of a song from a piano piece.

Kept as before: POP909's 100 sealed songs are never read; a seventh of the other kinds' songs and POP909's 60 "seen"
songs are held back to choose by; two stages, the second reading the chances of half models.

Choosing: the weight of the new trees beside the earlier ones (0.5, 0.6, 0.75, 1) is the one with the highest mean
over the kinds held back, among those where no kind is more than half a point below 1.3.0. If none qualifies, the
round stops there.

Tests, once, with what was chosen. They were all scored before, for the first round, so they are a second look and not
fresh: POP909's 100 sealed songs, the Mozart sonatas (38), the solo-and-accompaniment set (173), the benchmark's
one-player files (29), the short simple pieces for one player (19). Two players or more must get 1.3.0's answer, note
for note. The classical themes with one player cannot be scored here (the full Lakh archive is not on this machine).

Kept only if no test is lower than 1.3.0 by more than chance.
