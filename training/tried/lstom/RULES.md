# Another model's marks as a hint, note by note. Fixed on 30 December 2026 before anything was scored

**The question.** In a file of one part, does it help to lean towards the notes another model calls melody, the way
1.5.0 leans towards a named track: only where the melody found without the hint already agrees with it?

**The other model.** LStoM (Kosta, Lu, Medeot, Chanquion, ISMIR 2022; code MIT, no weights published), trained again
by the paper's reviewers on POP909. They sent its chance for every note of 450 one-part songs that neither it nor
melodyline 1.3.0 learned from: 61 POP909 piano songs, 43 known tunes, 216 classical themes, 130 hymns. The trees of
1.5.0 are those of 1.3.0, and its name hint is not used with one part, so nothing in 1.5.0 learned from them either.
A second network of theirs (the same network trained on the files 1.3.0's trees learned from) is scored by the same
rules, apart, as a second look.

**Scoring.** F1 per note over the judged notes (a note marked −1 is left out), per song, the mean per kind. Times in
beats of each song's time signature, loudness as sent.

**The split.** By `work`, never by file: within each kind, works whose SHA-1 has an even first byte are for choosing,
the others for the test.

**The hint.** The chances of melodyline's second trees, with log odds added to the notes the other model marks, then
the usual best line. Settings, all to be chosen once for every kind (a file does not say its kind):
- the reading of the marks: R1 chance above 0.5; R2 the likeliest note at each start; R3 no marks: its log odds
  themselves, times the strength;
- the strength: 2 or 4 (R3: 0.5 or 1);
- the check: none, or the hint is used only if a share S of the melody found without it is marked, S of 0.2 or 0.5
  (for R3 the marks of R2 serve the check).

**Choosing**, on the choosing works only: among the settings where no kind other than pop has a mean lower than
melodyline alone, the one with the highest pop mean. If none beats melodyline alone on pop, the round stops.

**The test, once**, on the test works: melodyline alone, the other model alone (both readings), always leaning (the
chosen reading and strength, no check), and the chosen setting. Worth building if the chosen setting is higher on pop
with an interval above 0 and no other kind is lower by more than 0.5 points. Files better and worse are counted.

**Said beforehand.** The three kinds other than pop have been scored before with 1.3.0, and the known tunes were used
while melodyline was made; their labels were made by program. Nothing here is a reason to add PyTorch to the library:
at best it says whether a separate add-on is worth making.
