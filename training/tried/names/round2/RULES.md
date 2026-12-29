# A track's name as a hint, second round: rules, 29 December 2026, before anything was built

The first round (../README.md) leaned towards a track named by a list of words. Trying it in Duet showed its limits
(Duet's feedback on 1.4.0): the list grows with every case found, a wrong name costs 8 points, the hint does nothing with
two players, and each caller has to write the name rule itself.

## What is built

1. **The name rule is learned, not listed.** From Lakh files whose words tell which part sings (2,151), every part's
   track name and whether it is the singer's. A logistic model reads the name's words (letters only, lower case) and
   four facts: the track has no name; the name is one of General MIDI's 128 instrument names; the track is the file's
   first (whose name is the song's title); the track holds more than one channel. A file weighs as one.
2. **Which part is named.** The part whose name the model gives the highest chance, if that chance is T or more, it
   has 60 notes or more, and three players or more play. T is the lowest of 0.5, 0.6, 0.7, 0.8, 0.9 at which the named
   part is the singer's in 98% of the choosing files or more (the first round's rule had 98.0%).
3. **The music checks the name.** The melody is found without the hint first. The hint is used only if a share S or more
   of that answer's notes lie in the named part. S is chosen from 0 (no check), 0.2, 0.3 and 0.5.
4. **Two players.** No file with two players and a known singer is at hand, so the hint is not given there; `lead`
   is ignored with two players and the documentation says so.
5. **In the library**: reading the names, the rule and the check, with tests, so that a caller writes none of it; and
   the result says whether a hint was used.

## Files

By song (artist and title): the songs of `exam9` (4%), as in the first round, are the test and are not read until the
end. Of the others, 70% teach the name model and 30% are for choosing (T, S), by the hash of the title.

## Choosing S

On the choosing files that have a named part: the S with the highest mean F1 among those where the files whose name is
not the singer's are within 3 points of the answer without a hint. If none is, the round stops.

## The test, once

The test songs; then the benchmark's first set, second set and band songs told by words, the hint read from each file's
names. Kept only if the test songs gain and no group is lower than 1.3.0 by more than chance. A file without a named
part must get 1.3.0's answer, note for note.

Not used anywhere: the reviewers' independent sets.
