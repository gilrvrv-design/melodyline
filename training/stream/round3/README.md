# One player, third round (tested once; not kept)

[The rules](RULES.md) were written first. The second round's trees, trusted piece by piece: a gate (`gate.py`) reads
twelve numbers describing the piece and six on the two sets of chances, and gives the new trees' weight, at most 0.75.
`extra.py` adds 38 classical pieces and rags to choose by; `keep.py` writes `src/melodyline/stream.npz`, which this
branch now holds with `stream.py` to match.

The new trees fit the melody better in 95% of the POP909 training songs, 97% of the art songs, 68 to 80% of the folk
tunes, CMU songs, solos and sung scores, and 21% of the classical piano pieces.

## On the pieces held back (F1 of the melody's notes, percent)

| Kind | Pieces | 1.3.0 | A = 0.6 | A = 0.75 (chosen) | A = 1 |
|---|---:|---:|---:|---:|---:|
| Classical piano | 49 | 92.57 | 92.39 | 92.21 | 91.07 |
| CMU songs | 7 | 70.22 | 75.98 | 77.01 | 76.40 |
| Solos over a piano | 11 | 60.49 | 61.50 | 63.29 | 64.85 |
| Folk tunes | 51 | 87.10 | 89.74 | 90.07 | 90.14 |
| Art songs | 5 | 51.87 | 56.28 | 57.03 | 57.37 |
| Sung scores | 8 | 65.64 | 69.48 | 70.20 | 71.38 |
| POP909 | 60 | 64.14 | 69.70 | 71.18 | 72.79 |
| Rags | 3 | 99.26 | 99.33 | 99.33 | 99.33 |
| Mean of the kinds | | 73.91 | 76.80 | 77.54 | 77.92 |

A = 1 loses 1.5 on classical piano and could not be chosen; of the other two, 0.75 has the higher mean.

## The tests, once (mean F1 per piece, percent; the change with its 95% interval over pieces)

| Test | Pieces | 1.3.0 | First round | This round | Change from 1.3.0 |
|---|---:|---:|---:|---:|---|
| POP909, 100 sealed songs, the singer's line | 100 | 60.52 | 70.01 | 68.44 | +7.92 (6.72 to 9.25) |
| Solo and accompaniment | 173 | 60.11 | 62.81 | 63.80 | +3.70 (2.78 to 4.67) |
| Mozart sonatas | 38 | 93.90 | 93.17 | 93.53 | −0.37 (−0.91 to 0.12) |
| The benchmark's one-player files | 29 | 92.70 | 91.97 | 91.87 | −0.84 (−1.72 to −0.11) |

The benchmark's one-player files are lower beyond chance (7 files lower by a point or more, 1 higher), so by the rules
this is not kept. The short simple pieces for one player, 19: 97.50 before and 96.88 now (3 lower by a point or more,
1 higher). With two players or more the answer is 1.3.0's, note for note, in all 237 short simple pieces. The losses are well-known classical and
light-classical pieces arranged for piano (Habanera, the Bridal Chorus, the Largo of Dvořák's ninth, Maple Leaf Rag),
where the gate takes an arrangement of a piece for a song's.

Per-piece scores are in `results/`. All these tests were scored for the first round too, so they were a second look.
