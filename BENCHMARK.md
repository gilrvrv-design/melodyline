# How melodyline was measured

The README's scores come from three sets of MIDI files gathered from the web after the
model was trained. This page says what is in them, how the right answer for each file was
made, and what the scores can and cannot show. Every file scored is listed in
[benchmark/versions.csv](benchmark/versions.csv) with its own score. The MIDI files are
other people's work and are not in this repository.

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

F1 over the melody's notes: a note counts as found when the model's line has a note of the
same name at the same time. Missed notes and extra notes both lower it. A set's score is
taken over all its notes together. "Highest note" is the same score for the line of the top
note at every moment.

## What the scores can and cannot show

- **The answers are a program's.** Where the matching program marks a wrong note, both the
  model and the baseline are judged against it.
- **With one player, the answer is partly a convention.** A piano version's melody is
  matched note by note, but where it is doubled or decorated the choice is the program's.
- **The sets were used more than once.** The first set and the band songs were scored four
  times and the second set three times while the model was chosen. Its training never saw
  them, but the choice among candidate models did, so the figures are a little kind.
- **They are not a sample of all music.** The pieces are short, tonal and well known; long
  orchestral movements are few.
- **To score them again the files have to be fetched again.** The scripts that fetched,
  matched and scored them are in [training/exams/](training/README.md#exams), and the list
  of files is here; the files are not, and what the web gives may have changed.

## Other checks

- On music it learned from, the model scores 0.6 points more, on average over 32 kinds of
  music, than on unseen music of the same kind.
- Transposing a piece changes 3.5% of its answers, making every note equally loud 7.6%,
  shuffling the players 1.0%, playing it backwards 1.2%.
