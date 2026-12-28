# Classical themes: the rules

Written before any system was scored on this set, except where a note says otherwise.

1. **Themes.** The [Musical Theme Dataset](https://www.audiolabs-erlangen.de/resources/MIR/MTD) (Zalkow, Balke, Arifi-Müller and Müller, TISMIR 3(1), 2020; CC BY 4.0), after the printed dictionary of Barlow and Morgenstern. At least 14 notes, and at least one run of ten steps with five different steps in it: 1,613 themes.
2. **Left out.** Every theme with 20% or more (and at least two) of its patterns of seven steps in one training melody, or in one melody of an earlier test set. 802 themes were left.
3. **Files.** All of `lmd_full`. A file is a candidate if the top line of some part holds ten steps in a row of a theme. It is confirmed if, with the theme laid on that place at the file's own speed, at least 86% of its notes are found (pitch class, onset within 0.13 of a quarter note). Files have 150 to 12,000 notes. 865 files were confirmed.
4. **Draw.** Files with the same notes count once. At most five files a theme, drawn with the seed 20261228. Files of the random songs and the hymns are left out. 516 files were taken.
5. **Score.** Only the places where a theme was found are judged, from its first note to its last, about a tenth of a file on average (measured on 40 files). F1 of onset and pitch class, as for the known tunes: a doubling in another octave or part costs nothing. The mean is over files.
6. **Intervals.** 95%, 10,000 draws over works. A file belongs to the work of its first theme, which gives 225 works; counting every theme found, there are 234.
7. **Systems.** melodyline 1.3.0, the part picker (retrained copy, four variants), our version of Jiang and Dannenberg (2019), the highest note, and the two networks. Each was scored once, except LStoM: see below.
8. **Main comparison.** Files with three or more players, melodyline against the best other. One and two players are reported too, whatever comes out.

## What to keep in mind

- **The search favours part pickers.** Ten steps of the theme must lie in a row in one part.
- A theme of the dictionary can be an accompanying figure or lie in an inner voice, as in a fugue. Nobody checked the places by ear.
- The networks were added after the other systems had been scored. The variants shown were fixed before that, as the best on the 278 files.
- **LStoM was scored twice.** The first port dropped unlikely notes in the `mono` variants, where the benchmark's keeps the likeliest note at every onset. This showed on the random songs and POP909, whose scores were already recorded. After the correction the new sets were scored again. The first scores with one note at a time were 23.9 (themes), 40.3 (CMU), 18.2 (orchestra) and 15.9 (symphonies).
- Like the other independent sets, please keep these files out of training and tuning.
