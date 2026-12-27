# The "part above" check: written 27 December 2026, before any file was gathered or any model run

What it is for: to learn how often melodyline 1.3.0 loses the melody when another part sits on or above it, on real
scores for four or more players. 1.3.0 is scored once, unchanged. Nothing is tuned on these pieces.

Sources and key: as the short simple pieces (scratchpad/simple/PROTOCOL.txt), with the same code: PDMX scores found
by title; a tune's melody is a single-line score of it that is believed (its opening written by hand fits, or a second
single-line score agrees); it is matched onto each piece by match.py (fit 0.88 or more, 20 melody notes or more, the
key covers 60% of the notes or more, 15% of judged notes are not melody). No part names are used for the key.

What differs from the short simple pieces:
- players: 4 to 12 parts in PDMX's table (those pieces had 3 at most, so no file here was in that set);
- length: 8 to 300 bars, 60 to 12,000 notes;
- at most 3 versions a tune, drawn with seed 20261227; copies (85% of notes shared, any key) left out.

Left out, as there: tunes like learned material (the 142 found there), files in any training or test list, the titles
of both exams and of the Hub's songs. Also "Holy, Holy, Holy" (looked at). The reviewers' hymn trial has 19 tunes whose
names are not known here: they cannot be left out, and this is said in the report.

Each piece described from its key alone, at the melody notes:
- top: the share that are the highest note sounding at their start;
- doubled: the share where another player starts the same pitch class at the same time.
Groups: "a part above" (top under 0.7); else "doubled" (doubled 0.5 or more); else "on top, alone" (top 0.9 or more and
doubled under 0.3); else "mixed".

The measure: the short simple pieces' (onset in eighths of a quarter note, pitch class; notes not judged left out).
Reported: mean F1 by group for 1.3.0 and for the highest note, pieces under 50%, and for pieces under 50% which
player 1.3.0 followed. The question it answers: is "a part above" or "doubled" clearly worse than "on top, alone"?

Added after listing the candidate titles, before any file was read or any model run: title-found tunes naming modern
copyrighted songs are removed by hand (Fly Me to the Moon, Moon River, The Christmas Song), as in the short simple pieces.

Changed after the first scoring, and why: the short simple pieces' measure drops picked notes that are not judged. A
note that doubles the melody in another player is not judged, so a model that follows the doubling scored nothing.
The two exams' rule (final.judge) is used instead: a picked note at a melody note's time and pitch class is a hit
whoever plays it. Both tables are kept (scores.pkl: first measure; scores2.pkl: the exams' rule).
