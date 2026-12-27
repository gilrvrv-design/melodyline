# Random Lakh benchmark: rules, fixed on 27 December 2026 before any system was scored on it

Source: `lmd_full.tar.gz` (md5 2536ce3fd2cede53ddaa264f731859ab). Target size: 300 songs.

1. All files are put in a random order: sorted by md5, then shuffled with Python's `random.Random(20261227)`.
2. They are taken in that order. A file is accepted if all of these hold:
   - Its lyrics or exactly one track name show which part sings (Melodyline's own rules, `prepb.one`, unchanged). This also asks for 3 or more parts, 150 to 12,000 notes, 60 or more sung notes, and no other part moving along with the singer.
   - The melody has at least 20 different 8-interval patterns, so that it can be recognised.
   - The melody is unlike every training melody and every melody of the earlier test sets: at most 20% shared 8-interval patterns and at most 30% shared 5-interval patterns with repeated notes joined.
   - It is unlike every song already accepted (20% rule).
3. Drawing stops at 300 songs. Nothing is replaced after scoring.
4. Every system is scored once with the band rule of Melodyline's benchmark (`final.band`): bars in which the singer sings, onset to 1/8 beat, pitch class.
5. Main comparison: mean F1 over files; 95% bootstrap interval over songs (10,000 resamples). Results by number of parts and by kind of label (lyrics, name) are reported too.
6. Systems: Melodyline 1.3.0, highest note, the CNN in its 4 versions, LStoM in its 4 retrained versions (each on files as they are and tidied).

Known limits: labels are automatic; the rule for lyrics and names is the one that labelled Melodyline's training files; songs it used only as practice tests are not all in the archive and cannot all be excluded.
