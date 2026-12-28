# Short simple pieces

The sets of [the benchmark](../BENCHMARK.md) are full-length files, mostly for bands and many parts. A model that led
on all of them failed five of twenty simple checks in the Duet application (a bass
note before a line alone, a tune answered low, Ode to Joy passed to a second player),
so a set of short pieces was built afterwards and scored once.

It holds 225 pieces of 157 tunes for one or two players: 209 written scores from PDMX
and 16 MIDI files from bitmidi.com, at most 64 bars and 600 notes each (a typical
piece has 18 bars), nothing made, arranged or cut by program. The melody is a
single-line score of the tune, believed where a hand-written opening or a second
single-line score agrees, and matched onto each piece as in the first sets (fit 0.88
or more; 16 very short pieces by laying the whole line over them, fit 0.95 or more).
Of 544 tunes with a believed melody, 142 were left out as like material some model
learned from: the 17,892 practice and exam songs, the folk tunes behind the folk
practice, the sung lines of the vocal scores behind 1.3.0's duet trees, the Hub's
songs. The list and the rules were fixed before any model ran. The score is the
practice sets': pitch class at an onset, eight positions a beat.

| | Pieces | Duet's bundled model | 1.2.2 | 1.3.0 | Highest note |
|---|---:|---:|---:|---:|---:|
| All | 225 | 91.5 | 91.4 | 91.8 | 91.1 |
| 1 player | 19 | 97.5 | 97.5 | 97.5 | 94.9 |
| 2 players | 206 | 90.9 | 90.8 | 91.3 | 90.8 |
| Melody on top | 210 | 93.4 | 92.6 | 93.5 | 93.4 |
| Melody below the other part | 11 | 68.2 | 76.9 | 67.6 | 49.4 |
| Melody passes between players | 4 | 55.3 | 64.5 | 70.7 | 86.3 |
| Pieces under 80% | 225 | 22 | 22 | 23 | 25 |

No pair of models differs beyond chance: 1.3.0 against Duet's +0.3 points (95% range
by resampling tunes: −1.2 to +1.9), against 1.2.2 +0.5 (−0.4 to +1.5). Each fails on
different pieces. On Duet's twenty checks its bundled model and 1.3.0 pass all, 1.2.2
fifteen.

What it cannot show: with the melody on top in 210 pieces, the two harder rows are
rough. Most well-known children's songs were among the learned material and are
absent; the set is 111 dance tunes with a bass, 81 hymns and carols and 33 folk,
children's and national songs. Hymn versions often share one setting. Of 24 keys read
by eye all were the right tune and six had one to three notes wrong. The tunes are
split in two halves (120 and 105 pieces) for later work; both were scored here, once.
The pieces are not in the repository.

Back to [the benchmark](../BENCHMARK.md).
