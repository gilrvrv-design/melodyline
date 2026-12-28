# Classical themes, the networks on more sets, and a check of the labels

Added on 28 December 2026, after the [independent sets](../README.md). Mean file F1 in percent.

## Classical themes

802 themes of the [Musical Theme Dataset](https://www.audiolabs-erlangen.de/resources/MIR/MTD)
were looked for in all of Lakh, and the places where one was found are scored: 516 files of
225 works. No words and no track names are needed. Themes like a training melody or an
earlier test melody were left out first. [The rules](classical_rules.md) were written before
scoring.

| Players | Files | melodyline 1.3.0 | Part picker by bar, all notes | Part picker by bar, top notes | Highest note | CNN | LStoM | Lead over the best other |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 73 | 86.68 | 92.78 | 92.78 | 93.04 | 88.19 | 86.95 | −6.36 (−12.33 to −0.60) |
| 2 | 143 | 85.91 | 80.43 | 86.40 | 81.74 | 83.93 | 74.31 | −0.49 (−3.16 to 2.18) |
| 3 or more | 300 | 80.86 | 77.58 | 79.93 | 72.30 | 74.67 | 63.39 | +0.93 (−1.49 to 3.40) |
| All | 516 | 83.08 | 80.52 | 83.54 | 77.85 | 79.15 | 69.75 | −0.46 (−2.46 to 1.55) |

With one player melodyline is behind the highest note, beyond chance. With two players or
more it is level with the part picker by bar and ahead of the rest. The search asks for ten
steps of a theme in a row in one part, which favours part pickers; about a tenth of each
file is judged; a theme can lie in an inner voice.

## The networks on the other sets

| Set | melodyline 1.3.0 | CNN `mozart_mono` | LStoM `released_pitch_mono` |
|---|---:|---:|---:|
| 22 CMU test songs | 95.11 | 50.09 | 51.34 |
| 21 orchestral movements, both excerpts | 75.63 | 69.17 | 57.36 |
| 10 symphony movements (MCTL) | 65.42 | 58.10 | 58.46 |

On the symphonies the CNN's other setting, `mozart`, has 68.50, 3.08 above melodyline
(melodyline between 6.07 behind and 1.89 ahead). The symphony figures come from a reader
rebuilt for this check, which gives melodyline 65.42 where
[the reader of the orchestral page](../../orchestra.md#a-second-collection) gave 79.62; that
page says so.

## Are the automatic labels right?

671 Lakh songs have both words and a track named as the melody. Both point to the same part
in 95.7% of them (94.0 to 97.2): "vocal" 96.8%, "melod" 96.4%, "voice" 90.3%, "words" 64.3%,
since such tracks often hold credits. With the stricter rule that labelled the training
files the figure is 98.0% of 498 files ([a track's name as a hint](../../../training/tried/names/README.md)).

## Files

| File | What it holds |
|---|---|
| `classical_scores.csv` | F1 of every system on each of the 516 files. The report first called it `classical_themes.csv` |
| [`classical/files.csv`, `classical/answers.json.gz`](https://github.com/gilrvrv-design/melodyline-songs/tree/05a592f1aea7a917ff0d393263fe01f4dce795cf/tests/classical) in melodyline-songs | The test set: MD5 sum, players, work and themes; and the judged places, for each file the theme and its onsets in quarter notes, pitch classes and whether each was found |
| `classical_rules.md` | How the set was made and scored, and its limits |
| `networks.csv` | The networks and melodyline on the CMU songs, the orchestral excerpts and the symphony windows |
| `label_check.csv` | 671 songs with words and a melody name: do both point to the same part? |
| `table.py` | Prints the figures and intervals (needs NumPy) |
| `scripts/score_classical.py` | Scores melodyline and the highest note again, from `main` and `lmd_full` |
| `scripts/cnn19.py`, `scripts/lstom.py` | The two network ports, with the licences of the code they follow |
| `scripts/as_run/` | The other scripts as they were run, as a record. They expect our folders and will not run elsewhere as they are |

No MIDI files and no trained weights are included.

## To repeat

```
python table.py
python scripts/score_classical.py <repository> <lmd_full folder> [first n files]
```

`score_classical.py` reads the answers as `classical_answers.json.gz` in this folder: copy
`classical/answers.json.gz` of melodyline-songs here under that name first.

Checked against `main` `e54c983`: melodyline's score is the same on all 516 files. The highest note differs on 3 files, probably where two notes tie for the top; its mean is the same (77.85).

- **CNN:** download the authors' repository and set `CNN_DIR` to its folder. Then `C.select(C.Net("mozart"), pitch, start, length)`, with notes in order of onset and times in quarters, returns (all likely notes, one at a time).
- **LStoM:** in the folder `LSTOM_DIR`, put POP909 as `pop/POP909/` and `split.pkl` of MidiBERT-Piano (branch `CP`) as `split/split.pkl`. Then run `lstom.py data` and `lstom.py train released` (23 minutes on a small graphics card). `lstom.py pop` compares with the recorded scores; it looks for `melodyline/benchmark/independent/pop909_scores.csv` in the folder above the script's.
