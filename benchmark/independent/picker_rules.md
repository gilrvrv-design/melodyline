# Baseline that sees the parts: fixed on 27 December 2026 before it was scored on any test file
* Data: Melodyline's own training versions with two or more parts. Learner: scikit-learn HistGradientBoostingClassifier, 300 trees, other settings default.
* `track`: features of each part over the whole song; the likeliest part is the melody for the whole song (after Rizo et al. 2006).
* `bar`: the same features also over a window of five bars; the likeliest part in each bar, with a cost for changing part, by dynamic programming (after Jiang and Dannenberg 2019).
* The cost is chosen on the 10% of training songs held back, from 0, 1, 2, 4, 8, 16.
* Output: every note of the chosen part, or (`_top`) only its highest note at each onset. Files with one part: the highest note.
* All four variants are reported. No features from names, instruments or the order of the parts.
* `merged`: Melodyline 1.3.0 itself with all notes given to one part.
