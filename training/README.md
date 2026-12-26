# Training melodyline

The scripts that gathered the songs, taught the model in `src/melodyline/trees.npz` and
measured it. They are research scripts, kept as they were run: dense, and checked by use,
not by tests. No song is here: every step that needs songs says where they come from.
[TRIED.md](TRIED.md) lists what was tried and did not work.

## What is needed

- Python 3.13 with numpy, scipy, scikit-learn 1.10, mido and music21. `fit/keep_trees.py`
  reads scikit-learn's own tree arrays, so another version may need a change there.
- 15 GB of memory, 4 cores and about 60 GB of disk for the prepared songs.
- `MELODYLINE_WORK`: a folder for the data, with the sub-folders named below. Each script
  is run from one of them, as the commands show.
- `DUET_REPO`: a checkout of [Duet](https://github.com/gilrvrv-design/duet), for the
  scripts that read the Hub's songs (`data/ours.py`).

`work.py` reads the two settings and lets the scripts find one another. In the commands
below `T` is this folder and `P` is `python`.

## The folders here

| Folder | What it holds |
|---|---|
| `data/` | The clues of a note (`core.py`, `stage2.py`, `base.py`) and the builders of the practice files, `build*.py` |
| `sources/` | Fetching songs from the web, telling who sings in them, and finding a known melody in another version (`match.py`) |
| `fit/` | Learning the trees (`fit11.py`, `fit13.py`), writing them for melodyline (`keep_trees.py`), and the whole of round 14 (`round14.sh`) |
| `practice/` | The practice sets: scored often, while a model is being made |
| `exams/` | The two exams of BENCHMARK.md: scored rarely |
| `checks/` | Checks for learning by heart |
| `tried/` | Rounds 15 and 16, the specialists and the judge: none is used |

## The data folder

Sub-folders of `MELODYLINE_WORK`, each with what a person has to put there first:

| Folder | Put there | From |
|---|---|---|
| `cmu/x/` | CMU's melody data set, unzipped | [CMU](https://www.cs.cmu.edu/~music/data/melody-identification/) (labels CC BY 4.0) |
| `blind/` | POP909, unpacked | [POP909](https://github.com/music-x-lab/POP909-Dataset) |
| `clas/m/` | Rags and classical piano pieces as `Composer__name.mid`, 274 files; never The Entertainer or Für Elise | [Mutopia Project](https://www.mutopiaproject.org) |
| `more/L/` | OpenScore Lieder, MuseScore files | [OpenScore Lieder](https://github.com/OpenScore/Lieder) |
| `more/H/` | OpenScore Orchestra with the melody marked ("Hauptstimme") | [Hauptstimme](https://github.com/MarkGotham/Hauptstimme) |
| `more/X/mxl/` | PDMX's MusicXML files; its table of pieces beside them | [PDMX](https://github.com/pnlong/PDMX) |
| `lakh/x/` | Lakh's `clean_midi` | [Lakh MIDI data set](https://colinraffel.com/projects/lmd/) |
| `lakh/g/` | The Genius subset of the Lyrics MIDI Dataset, 25,733 files | [Lyrics-MIDI-Dataset](https://huggingface.co/datasets/asigalov61/Lyrics-MIDI-Dataset) (CC BY-NC-SA) |
| `hubsongs/` | The Hub's songs, `examples/*.json` of Duet | Duet |
| `nb/`, `sh/`, `m101/`, `real/`, `final/`, `over/mini/`, `fresh/` | Nothing: the scripts fill them | |

The folk songs and the Bach chorales come with music21's corpus.

## The practice files

Every builder writes records of the same shape, pickled as a list:

```
(song id, kind, notes, y, bar, clues)
```

- `notes`: an array, a row a note: start, duration (in beats), pitch, velocity, player.
- `y`: 1 for a melody note, 0 for another, -1 where nobody said.
- `bar`: beats in a bar.
- `clues`: float32, 412 numbers a note (`base.feats2`), what the first trees read.
- `kind`: `pop:bar`, `ens:orch`, `real:many`, …; the part before the colon is what the
  caps and weights go by. A kind starting with `dev` is not learned from.

Every version of a song has the same song id, so that all of them fall in the same half
(`fit11.fold`) and in practice or exam together.

| File | Builder | Kinds, versions in round 14 | Where the melody is known from |
|---|---|---|---|
| `d.pkl` | `data/build.py` (after `folk.py`, `synth.py`) | `pop` 480, `cmu` 302, `folk` 700 | POP909's melody track and CMU's labels; a folk tune with an accompaniment made by program (`synth.py`). The melody is passed between two players by phrase, bar or note |
| `d2.pkl` | `data/build2.py` | `rag` 112, `cla` 487 | A piano piece's right hand's top line: a convention, not a musician's marking |
| `d5.pkl` | `data/build5.py` (after `songs.py`, `orch.py`, `pdmx.py`, `build3.py`, `build4.py`) | `lied` 858, `orch` 290, `pdmx` 474 | The singer's staff (Lieder, PDMX); the melody a musician marked (orchestra). The accompaniment thinned to one line, or the melody made a second voice |
| `d6.pkl` | `data/build6.py` (after `sources/get.py`, `get2.py`, `keep.py`) | `band` 621 | Karaoke files: the channel whose notes start with the syllables of the words |
| `d8.pkl` | `data/build8.py` (after `twos.py`, `sources/get3.py`, `check.py`) | `duo` 1182, `pair` 299, `many` 149 | A solo part over a piano (PDMX); a band cut down to the singer and one other; another version of a song whose melody is known, found by `match.py` |
| `d9_*.pkl` | `data/build9.py` (after `sources/lakh.py`, `scan2.py`, `pairs.py`) | `lakh` 6862 | The two big collections: the words, or a track named as the melody or the voice; where a song has several files, the best-told one's melody matched to the others |
| `d10_*.pkl` | `data/build10.py` | `ens` 4201, `flat` 814, `cho` 199 | Made by program from the files above: music without a singer spread over three to eight players (`ens`), bands with the singer squeezed onto one or two parts (`flat`), Bach's chorales (`cho`: the soprano) |
| `d14_*.pkl` | `sources/label.py` (after `getr.py`, `gets.py`, `lib.py`) | `real` 489 (446 files) | Real files from the web: a practice song's known melody matched onto each |

In all: 18,519 versions of 15,984 songs, 3,267,205 notes with an answer.

The builders also set songs apart as practice sets, never learned from: `exam3.pkl`
(art songs and orchestra, whole composers and works), `exam5.pkl`, `exam6.pkl` (karaoke
bands, whole artists), `exam8.pkl`, `exam9.pkl` (Lakh), `exam10.pkl` (many parts).

### Building them

In the order the files depend on each other; the web steps ask one request a second.

```
cd $MELODYLINE_WORK/nb
$P $T/data/folk.py; $P $T/data/synth.py ../cmu/x 1200 synth.pkl
cd ../sh
$P $T/data/build.py ../cmu/x                          # d.pkl
$P $T/data/build2.py ../cmu/x                         # d2.pkl
$P $T/data/orch.py                                    # orch.pkl
$P $T/data/pdmx.py <PDMX folder> <list.json> pdmx.pkl # sung part and accompaniment
$P $T/data/twos.py list <PDMX's table.csv> duo.json; $P $T/data/twos.py read <PDMX folder> duo.json duo.pkl
$P $T/data/build3.py; $P $T/data/build4.py; $P $T/data/build5.py   # d3, d4, then d5.pkl
cd ../m101
$P $T/sources/get.py; $P $T/sources/get2.py           # karaoke files: big/, big2/
$P -I $T/sources/keep.py big big.pkl; $P -I $T/sources/keep.py big2 big2.pkl; $P -I $T/sources/keep.py f nine.pkl
$P $T/sources/get3.py; $P $T/sources/check.py         # other versions: ver/
$P -I $T/sources/lakh.py ../lakh/x/clean_midi; $P -I $T/sources/scan2.py; $P -I $T/sources/pairs.py
cd ../sh
$P $T/data/build6.py; $P $T/data/build8.py; $P $T/data/build9.py; $P $T/data/build10.py
cd ../real
$P $T/sources/lib.py; $P $T/sources/getr.py <how many>; $P $T/sources/gets.py; $P -I $T/sources/label.py   # d14_*.pkl
```

Not rebuilt from these scripts alone:

- `m101/f/` holds nine popular songs chosen by hand as a practice set, and `m101/src.json`
  lists the songs whose other versions `get3.py` looks for, as (file, artist, words to
  search). Both were written by hand.
- `lied/pick.txt` lists the Lieder scores read, one path a line.
- `pdmx.py` and `twos.py` take a list of PDMX files chosen from PDMX's table: songs of one
  sung staff and an accompaniment, and pieces for a solo instrument and a piano.
- Where a step's arguments are in doubt, the script's first lines are the reference.

Files from the web are other people's: Python that reads them is run with `-I`, from a
folder that holds no script.

## Learning: round 14

```
cd $MELODYLINE_WORK/sh
PYTHON=$P bash $T/fit/round14.sh
```

It runs these steps, each a process so that memory is given back between them, and each
passed over when its file is there:

| Step | Command | Gives | Time |
|---|---|---|---|
| The clues of the notes learned from | `fit11.py rows m_r14.pkl <caps> d*.pkl` | `m_r14.pkl.rows.npy` (3,267,205 × 412, 11 GB), `.y.npy`, `.songs` | 1 to 2 minutes |
| Two half models | `fit13.py halves m_r14.pkl m_r14.pkl 4 d*.pkl` | `.halves`: each learns from one half of the songs, 1,300,000 notes, 640 trees of 48 leaves | 13 minutes each |
| The first pass | `fit13.py first …` | `.first`: 900 trees of 63 leaves on 1,600,000 notes | 24 minutes |
| The second pass | `fit13.py second …` | `m_r14.pkl`: 500 trees of 31 leaves | 28 minutes |
| The trees for melodyline | `keep_trees.py m_r14.pkl r14.npz` | `r14.npz`, to copy to `src/melodyline/trees.npz` | seconds |

How it learns:

- **Caps.** At most so many notes of a version are learned from, by kind (`<caps>` and
  `fit2.CAPS`): `pop` 250, `cmu` 200, `folk` 120, `rag` 400, `cla` 350, `lied` 300, `orch`
  300, `pdmx` 200, `band` 400, `duo` 250, `pair` 250, `few` 400, `many` 300, `lakh` 100,
  `ens` 150, `flat` 150, `cho` 400, `real` 700.
- **Weights.** The first kinds (`pop`, `cmu`, `folk`, `rag`, `cla`) and the real versions
  (`real`) count 4 times (`fit12.OLD`): the kinds made by program are many more.
- **The second pass learns from honest chances.** Each half model says the chances of the
  songs of the other half; the second pass reads those (`context` in melodyline), never
  chances a model gives for songs it learned from. It sees every version of the first
  kinds and 5,200 of the others.
- **The path** (`melodyline/path.py`) and the carrier step (`melodyline/carrier.py`) are
  not learned: their numbers were set on the practice sets.

The first model (`m_new.pkl`, melodyline 1.0) is `fit2.py` on `d.pkl` and `d2.pkl`.

## Practice sets

Scored as often as wanted while a model is made, from `$MELODYLINE_WORK/sh`:

```
$P $T/practice/exam3.py <part> m_new.pkl m_r14.pkl      # models side by side
$P $T/practice/examp.py <part> m_r14.pkl m_r14.pkl@3,1.5 # with the carrier step: change, lift
$P $T/practice/hubnpz.py; $P $T/practice/hubblend.py now r14.npz   # the Hub's duets
$P $T/practice/getfresh.py; $P $T/practice/fresh.py now r14.npz    # four Hub songs, versions from the web
$P $T/practice/toys.py now r14.npz                       # melodyline's short checks
```

| Part | What it is |
|---|---|
| `hub` | The Hub's eleven duets (a rough answer key: see TRIED.md) |
| `pop` | 50 unseen POP909 songs: plain, shared by bar, shared by note |
| `piano` | 36 unseen rags and classical pieces: one player, shared, with fills |
| `new`, `one`, `lied` | Unseen art songs and orchestral movements, whole and thinned |
| `band` | 55 karaoke band songs of unseen artists |
| `eight` | Duos, pairs and other versions of unseen songs |
| `lakh` | 300 unseen Lakh songs |
| `ten` | Many parts: chorales, pieces spread over three to eight players, squeezed bands |

`now` is the model in `src/melodyline/trees.npz`; a name ending `.npz` is a file of trees;
`a+b` blends two. `exam3.py` reads the pickled models and its own path; the others run
melodyline itself, with the carrier step. `examo.py` adds the score a perfect picker
between the models would have, and `examd.py` tries all notes as one player.

## Exams

The two sets of well-known pieces and the band songs of [BENCHMARK.md](../BENCHMARK.md).
They are scored rarely, and nothing is tuned on them: a number set after looking at an
exam makes the exam a practice set. To score them the files have to be fetched again
(`benchmark/versions.csv` names them); what the web gives may have changed.

```
cd $MELODYLINE_WORK/final
$P $T/exams/first/mut.py; $P $T/exams/first/getv.py; $P $T/exams/first/getm.py   # k/: known melodies; v/: versions
$P $T/exams/first/getb.py                              # b/: band songs
$P -I $T/exams/first/used.py; $P -I $T/exams/first/prepb.py   # used.pkl, bands.pkl
$P -I $T/exams/first/final.py now                      # the table; a line a file in final.log
cd ../over/mini
$P -I $T/exams/second/chk.py                           # ok.txt: the pieces no practice song is like
$P $T/exams/second/get.py; $P $T/exams/second/getmf.py; $P -I $T/exams/second/src.py   # v/, src.pkl
$P -I $T/exams/second/mini.py now
```

- `ok_all.txt`, which the second set's later steps read, is `ok.txt` as it was when the
  files were fetched.
- `pieces.py` and `mp.py` hold each piece's melody, written out by hand or named as a part
  of a Mutopia file, and the words to search for.
- `match.py` finds that melody in a version; a version where it is not found is left out.
- `used.py` keeps every practice and exam song's melody as runs of 8 steps, and `chk.py`
  and `prepb.py` leave out any exam song that shares runs with them.

## Checks for learning by heart

From `$MELODYLINE_WORK/sh`, `checks/gap2.py 0`, `1` and `2`, then `gapsum.py` from
`$MELODYLINE_WORK/over`, score round 14 on music it learned from and on unseen music of
the same kind (0.6 points apart on average). `checks/same.py` transposes, shuffles and
flattens the first exam's versions and counts the answers that change; it reads
`sh/r14.npz`.

## Before a new model ships

1. melodyline's own tests pass with the new trees in place (`pytest`). Four short checks
   are marked as expected failures; a model that passes them makes pytest fail on purpose,
   and the marks are then taken away.
2. Every practice part is at least as good as the model in the repository, or the loss is
   understood and written down.
3. Only then the two exams, once, with the result added to BENCHMARK.md whatever it is,
   and the count of times each set was used raised.

## What was run again from here

After the scripts were moved here they were run from this folder against the data they
were written with: `keep_trees.py` gives the trees in the repository byte for byte;
`exam3.py hub`, `examp.py band`, `hubblend.py`, `fresh.py`, `toys.py` and `hubnpz.py` give
the scores and the file they gave before; the builders, the trainers, `final.py` and
`label.py` were only imported. Fetching, building, learning and the exams were not run
again.

## Orchestral trees in 1.2.0

The additional trees in `src/melodyline/orchestra.npz` use a separate recipe.
They were built with Python 3.12, NumPy 2.3.5, scikit-learn 1.8.0 and lxml 6.1.1.
Only the build and scoring script needs lxml. Only training needs scikit-learn.

The data come from Mark Gotham and contributors' [Hauptstimme and OpenScore
Orchestra](https://github.com/MarkGotham/Hauptstimme/tree/8f67785), archived under
`files/more/H` in [melodyline-songs](https://github.com/gilrvrv-design/melodyline-songs/tree/b05fe67a5da957e9cdc20b485748d4397c4feb66/files/more/H).
The scores are CC0. The project credits the Beethoven X team, Nicolai Böhlefeld and
other annotators for the CC BY-SA annotations. No scores or annotations are bundled.

From the repository root with the songs checkout beside it, run the following.

```sh
export MELODYLINE_WORK="$PWD/../melodyline-songs/files"
export PYTHONPATH="$PWD/src"
export OMP_NUM_THREADS=3
scores="$MELODYLINE_WORK/more/H"
python training/fit/orchestra.py "$scores" --train rebuilt.npz
python training/fit/orchestra.py "$scores" > openings.csv
python training/fit/orchestra.py "$scores" --later > later.csv
```

Training writes to the path supplied. Evaluation always uses the installed source
selected by `PYTHONPATH`. For comparison, point that variable at the `src` folder of a
1.1.0 checkout and run the last two commands with different output names.

The script reads a score and its matching `_melody.mxl` for each movement. It uses
the same split by work as `data/build3.py`. The first 40 measures of 69 training
movements yielded 102,361 notes. A note is positive if it shares the annotated onset
and pitch class, including each instrument doubling that note. The model sees raw
note clues with NaNs for missing values, plus 41 clues about simultaneous notes,
octave doubling and each part's activity within half a bar and two bars on either
side. The first and second trees in `trees.npz` are unchanged.

For each window the script requires five active parts, 20 annotated onsets and at
least 90% of the reference notes present at the right pitch and time in the score.
It keeps the highest reference pitch at a shared onset. It reads concert pitch,
combines ties within a window, skips grace notes, sets all velocities to 80 and uses
the opening meter. It is a reader for these scores, with no general MusicXML API.
See [the benchmark](../BENCHMARK.md) for the scoring rule and limitations.

## The band check in 1.2.2

`src/melodyline/vocal.npz` holds two logistic regressions (`melodyline.vocal`): whether an
arrangement is a band's, and whether its leading line is sung. `fit/vocal.py <Hauptstimme
data> <karaoke notes .npz> <out.npz>` fits them from measures 41–80 of the 69 orchestral
training movements and the karaoke training songs, and prints how many of each it
recognises when scored by work and by song. It needs scikit-learn. The weights came
with a contributed build, whose notes say a rebuild gave the same arrays; the fit was
not run again here, and the karaoke file it reads is that build's repacking of `d6.pkl`.
