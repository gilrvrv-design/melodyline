# How melodyline was measured

Three sets of MIDI files gathered from the web, 278 files in all, each listed with its own
score in [benchmark/versions.csv](benchmark/versions.csv). The score is the mean F1 over
files, in percent. "Highest note" always takes the top note. The MIDI files are other
people's work and are not in this repository.

| Group | Files | melodyline 1.3.0 | Highest note |
|---|---:|---:|---:|
| Well-known pieces, 1 player | 29 | 92.71 | 91.04 |
| Well-known pieces, 2 players | 18 | 95.62 | 87.73 |
| Well-known pieces, 3 or 4 players | 23 | 93.33 | 67.69 |
| Well-known pieces, 5 or more players | 87 | 86.51 | 56.68 |
| Band songs | 121 | 94.01 | 52.53 |
| All | 278 | 91.58 | 61.38 |

## The three sets

| Set | Files scored | What it is |
|---|---|---|
| First set of well-known pieces | 75 versions of 19 pieces | Carols, folk songs, marches and classical pieces everyone knows |
| Second set of well-known pieces | 82 versions of 32 pieces | The same kind, other pieces |
| Band songs | 121 songs | Songs for a band with a singer |

The versions came from searches for each piece's name on bitmidi.com, midis101.com,
midiworld.com and mfiles.co.uk; the band songs from bitmidi.com.

## How the right answer was made

No person marked the melody in these files. It was found in two ways, both by program.

**Well-known pieces: one melody, matched to every version.** The melody of each piece is
known once: written out by hand from the score, or taken from one part of a Mutopia
Project file. A program then looks for that melody in each version found on the web: the
same notes in the same order, in any key, at any speed and octave, whoever plays them. The
notes it finds are the right answer for that version. Notes in bars where the melody was
not found count for nothing, neither right nor wrong.

**Band songs: the karaoke trick.** Many MIDI files of songs carry the words, each syllable
timed to a note. The part whose notes fall on the syllables is the singer's, and its notes
are the right answer (51 songs). Where a file has no words, a part named as the melody or
the voice is taken (70 songs).

## What was left out

- A search for a piece's name also brings other songs with a like name. A version where the
  known melody was not found, or fitted poorly, was left out: 702 of the 859 files found for
  the two sets of pieces, most of them other songs.
- A band song was left out if its melody was already among the songs learned from, if it
  was a second copy, or if a harmony part moved with the singer.
- Any song whose melody matched one of the 17,892 songs used in training, by a fingerprint
  of its melody's steps, was left out of all three sets.

Leaving out versions that could not be matched may favour the versions that are easier to
read. It was decided by the matching program alone, before any model was scored.

## The score

Each file gets an F1 score over its melody notes. Missed notes and extra notes both
lower the score. Each file has equal weight in the mean for its group. The same scoring
rule applies to the highest note at each onset.

For the well-known pieces, the scorer matches pitch classes within 0.13 quarter notes
of the reference onset. For the band songs, it compares pitch classes on a grid of eight
positions per beat in bars where the singer sings.

## Other checks

Each has its own page, with its table, its method and what it cannot show.

| Check | What it is | Result |
|---|---|---|
| [Other systems and independent sets](benchmark/independent/README.md) | 300 songs with a singer drawn at random from Lakh, 130 hymn files and the 278 files above; a part picker and two published networks | On the random songs 1.3.0 87.51, the part picker 89.91, the networks 50 to 53. On well-known pieces for three or more players 1.3.0 leads them all |
| [Classical themes](benchmark/independent/classical/README.md) | 516 Lakh files in which a theme of the Musical Theme Dataset was found; no words or names needed. Also the two networks on the CMU songs and the orchestral sets | 83.08, the part picker 83.54, the highest note 77.85. With one player 86.68, behind the highest note's 93.04 |
| [Orchestral excerpts](benchmark/orchestra.md) | 21 movements with a musician's melody marking, two excerpts each; ten symphony movements of a second collection | 79.78 (measures 1–40) and 71.47 (41–80), the part picker 66.65 and 58.09, the highest note 73.43 and 67.02; 79.62 on the second collection |
| [Short simple pieces](benchmark/simple.md) | 225 short written pieces for one or two players | 91.8, the highest note 91.1; 67.6 on the 11 pieces whose melody lies below the other part |
| [A part above the melody](benchmark/above.md) | 42 written scores for four to twelve players | 98.7 with the melody on top, 64.6 where a part sits above it |
| [Two players](benchmark/duets.md) | The checks made for 1.3.0's two-player trees, beside Duet's bundled model | 95.48 on 494 practice cases (1.2.1: 95.31) |
| [A track's name as a hint](training/tried/names/round2/README.md) | `melody_of_midi(midi, names=True)`: the one track a file names as the melody or the voice, used where the music bears it out | The name is the singer's part in 97.4% of 155 files told by their words that nothing was chosen on. On 99 test songs, the 21 with a named part have 98.70 against 97.48 and the others do not change; in nine files where the name is wrong, 51.1 against 59.4 ([third round](training/tried/names/round3/README.md): a judge of the named part beside the check). The benchmark's two sets do not change by more than 0.01 |
| [From 1.1.0 to 1.3.0](benchmark/history.md) | Every release on the 278 files, and what changed | 271 of 278 files kept their score in 1.3.0 |

## What the scores can and cannot show

- **The answers are a program's.** Where the matching program marks a wrong note, both the
  model and the baseline are judged against it. Where a song has both words and a track
  named as the melody, the two point to the same part in 95.7% of 671 songs.
- **With one player the model can be behind the highest note.** The 29 files above have
  92.71 against 91.04, but on 73 files of [classical themes](benchmark/independent/classical/README.md)
  it has 86.68 against 93.04, beyond chance.
- **With one player, the answer is partly a convention.** A piano version's melody is
  matched note by note, but where it is doubled or decorated the choice is the program's.
- **The sets were used more than once.** The first set and the band songs were scored four
  times and the second set three times while the model was chosen. The same files were used
  to refine when the orchestral trees run. A broader rule
  hurt band songs. All three sets were scored once more for 1.2.1, after its rule was
  fixed. The final figures may therefore be optimistic.
- **They are not a sample of all music.** The pieces are short, tonal and well known; long
  orchestral movements are few.
- **The files are stored separately.** Use the
  [archived songs](https://github.com/gilrvrv-design/melodyline-songs/tree/460d84dd613408f28a65d46611ace730ade316b2/files)
  with the [exam scripts](training/README.md#exams). A new web search can return different files.
- **Where it is weak.** A melody below a higher part in music whose parts move together
  ([a part above the melody](benchmark/above.md)), dense counterpoint, and pop piano
  arrangements given as one part ([other systems](benchmark/independent/README.md)).

## Earlier checks

- On music it learned from, the model scores 0.6 points more, on average over 32 kinds of
  music, than on unseen music of the same kind.
- Transposing a piece changes 3.5% of its answers, making every note equally loud 7.6%,
  shuffling the players 1.0%, playing it backwards 1.2%.
