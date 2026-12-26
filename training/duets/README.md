# Two-player estimates and vocal protection in 1.3.0

## What is learned

The first two stages and the line search are unchanged. Two players have no carrier adjustment. The new estimate runs only for two nonempty parts that need a choice between notes.

1. A direct classifier reads 180 note, chord and part features. It learned from 189,376 notes in 1,416 examples, including 882 generated exercises, 194 solo and piano excerpts, 108 karaoke pairs and 232 POP909 excerpts.
2. Two context classifiers read 173 features. They compare the direct estimate, both generations of first and second trees and the earlier context trees applied to the current first pass. Features include timing, dynamics and activity of each player in both directions. They use 407,534 notes in 2,423 additional examples. The two fits weight short arrangements by 0.2 and 0.7. Both weight older synthetic exercises by 0.25. Each note also gets inverse square root weighting by example length.
3. A piece classifier estimates resemblance to short training examples from rhythm, duration, dynamics, chord activity and length. It mixes the two context estimates. In the longer estimate, the square of the proportion of single-note attacks counted by note weights the specialist. The rest goes to the original estimate with a possible increase supported by both the earlier context trees and the direct model. This preserves more of the previous model on polyphonic keyboard parts.

The second stage includes 1,252 generated short examples, 364 arrangements of vocal scores and 807 other examples. The generator varies key, meter, pitch range, dynamics, accompaniment style, entrances and which player leads. It uses random scale patterns. No melody or song name is checked during inference.

The large-ensemble check runs only when the existing orchestra conditions hold and one player leads more than two thirds of occupied bars. Two regularized logistic regressions assess the arrangement and the lead. Both must favor a band before the model keeps the regular carrier result. The arrangement classifier uses 69 orchestral and 478 karaoke excerpts. The line classifier uses 946 orchestral and 585 vocal parts. Five-fold checks grouped the orchestra by work and the karaoke data by song ID. In these checks 68 of 69 orchestral arrangements and 470 of 478 band arrangements were recognized. The corresponding figures for the line classifier were 854 of 946 and 548 of 585. These are classification counts, separate from melody F1.

## Splits and limits

- In `splits.csv`, only the model rows train the direct classifier. The cal rows form an older pool. Their use in this version is controlled by `stages.csv`. The audit rows are for measurement only. In `stages.csv` the stage column determines membership, including for historical case names that start with valid or fit.
- Candidate development used 705 examples before a final similarity audit. The last comparison ranked alternatives by change in F1 points, subtracting the square of a loss divided by ten. The generated short and synthetic groups together had 10% weight. The rest had 90%. This was a development criterion. All reported benchmark means use ordinary per-file F1.
- Training and development melodies were screened using six consecutive pitch intervals from the target themes. The later screen flagged three or more shared eight-interval fragments covering more than 20% of the smaller set. It checked the actual excerpts against reference melodies from MIDI, practice, audit and confirmation sets. It removed six training and two development excerpts. After removal, 703 development examples remained. The architecture and settings were fixed and the models refitted. The direct and context training rows and remaining development rows cleared the screen. Neither screen proves the absence of related arrangements.
- The retained Melodyline and Duet trees predate this work. Their complete training history was not independently audited. Some of their source collections also appear in later checks. The 278 files and Hub scores were examined repeatedly as regression checks. Multiple band classifiers were considered after an upstream decline. Only one published band file changed. Generalization to new bands remains uncertain.

## Rebuilding the arrays

The release was fit on Python 3.12 with NumPy 2.3.5 and scikit-learn 1.8.0. See the [training guide](../README.md) for data dependencies. Run from the repository root with MELODYLINE_WORK set to the extracted files directory of [melodyline-songs](https://github.com/gilrvrv-design/melodyline-songs/tree/460d84dd613408f28a65d46611ace730ade316b2/files). Place the sibling labelled directory inside MELODYLINE_WORK or link it there. Keep the original ZIP with the archive prefix for the vocal score paths in `sources.json`. The archive's labelled NPZ blocks must retain their order. The other sources include the 710 usable PDMX scores under more/X2, POP909, music21, the piano MIDI collection and the two artist-indexed m101 archives. Use only trusted local pickle files.

Set DUET_REPO to [Duet at 86d6a47](https://github.com/gilrvrv-design/duet/tree/86d6a474a48221b389bad05c36e020bdf8f3a133). Its trees are retained as one of the inputs. Set HAUPT to the data directory of [Hauptstimme at 8f67785](https://github.com/MarkGotham/Hauptstimme/tree/8f677853c45b74ca0afcd79677e5379c06c82354). The vocal protection models use the second 40 measures of the 69 training movements. No held-out work is required for fitting these weights.

```sh
export PYTHONPATH="$PWD/src:$PWD/training"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python training/duets/prepare.py ./duet-cache
python training/duets/additional.py ./duet-cache "$MELODYLINE_WORK" "$SONGS_ZIP"
python training/duets/fit.py ./duet-cache \
  "$DUET_REPO/src/duet/orchestrator/melody/trees.npz" ./duets.npz
python training/duets/vocal.py "$HAUPT" "$MELODYLINE_WORK/labelled/d6.npz" ./vocal.npz
python - <<'PY'
import numpy as np
for name in ("duets.npz", "vocal.npz"):
    with np.load(name) as new, np.load("src/melodyline/" + name) as prior:
        assert set(new) == set(prior)
        for k in prior:
            np.testing.assert_array_equal(new[k], prior[k])
PY
```

The release verification rebuilt the duet arrays from prepared examples and the vocal arrays from score data. All 56 arrays matched. The complete source-to-cache preparation was not repeated during this verification.
