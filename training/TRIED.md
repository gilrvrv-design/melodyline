# What was tried

What was learned while making the model, with the numbers, so that nobody tries the same
thing again without a new idea. Scores are F1 over the melody's notes, in percent. "The
first model" is melodyline 1.0 (`m_new.pkl`); "round 14" is the model in the repository,
without the carrier step unless said.

## The bias, and what fixed it

The first model learned from pop songs, folk tunes and piano pieces, all for one or two
players. Where it did meet many parts, they were a band with a singer. So it took "many
parts" to mean "a singer": on Bach's chorales it found 43.5% of the melody, and on music
without a singer spread over several players 78 to 91%.

| Round | What changed | Karaoke bands | Chorales | Many parts, no singer | Pop on piano | The Hub's duets |
|---|---|---|---|---|---|---|
| First model | | 84.6 | 43.5 | 78.5–91.0 | 95.6–98.8 | 96.0 |
| 10 | Music made by program where the number of parts and the kind of music no longer go together (`ens`, `flat`, `cho`), and the Lakh songs | 94.5 | 99.9 | 88.8–96.2 | 95.1–98.9 | 91.9 |
| 13 | More trees (900 of 63 leaves, then 500 of 31); the first kinds of music count 4 times | 93.9 | 99.9 | 91–97 | 97.4–99.2 | 94.5 |
| 14 | 446 real files from the web with a known melody matched onto them (`real`), counting 4 times | 94.8 | 100 | 84.7–96.0 | 96.8–99.2 | 95.3 |

Round 10 alone made the new kinds right and what the first model was good at worse (the
Hub's duets, pop shared by bar): the made music outnumbered the rest. More trees and the
weights of round 13 gave most of it back.

Real files helped most where it was weakest. On the first exam, versions with five
players or more: 75.8 (first model), 75.3 (round 13), 83.4 (round 14), 86.4 with the
carrier step.

## Tried and dropped

### Round 15: short pieces

Round 14 fails four of melodyline's short checks: in a piece of a few bars it takes the
bass for the melody. Round 15 added about 9,000 excerpts of 2 to 6 bars cut from the
practice songs (`tried/build15.py`, `fit15.py`).

- The four checks still fail.
- The Hub's duets fall from 94.8 to 93.1 (first model 95.3).
- Fresh versions of four Hub songs: 97.6 against 97.3; karaoke bands 94.1 against 94.8.

### Round 16: the melody handed over, a player left alone

The guess was that a player who has played alone is then taken for the melody. Round 16
added excerpts of 6 to 16 bars where two players change places for a bar or a few, and
one is left alone for a bar or two (`tried/build16.py`, `fit16.py`).

- The four checks still fail; the Hub's duets fall to 92.5.

**The cause is another one.** In the failing checks every model's chances are low, at
most about 0.5: these pieces are unlike anything learned from. What tips round 14 is one
clue, how much a line's note lengths differ (`dur.std()` in `clues._about`). In real music
for many players the accompaniment is even and the melody is not, so the clue is a good
one. In a piece of three bars a single long bass note makes the bass "uneven". More
excerpts do not change that; a clue that knows how short the piece is might.

### Three specialists and a gate

A model for bands, a model for ensembles without a singer, the first model for keyboard
music, and a gate that reads 52 numbers of the whole piece and weighs them, round 14
always in the blend (`tried/specialists/`).

| Practice set | First model | Round 14 | Mixture |
|---|---|---|---|
| Karaoke bands | 84.6 | 94.8 | 94.8 |
| Lakh bands | 86.9 | 94.9 | 95.7 |
| Many parts made by program: classical / art song / orchestra | 85.5 / 82.4 / 78.5 | 84.7 / 92.9 / 88.5 | 89.5 / 94.9 / 89.2 |
| Duos: passed / plain | 93.8 / 96.1 | 97.7 / 99.7 | 95.4 / 97.2 |
| Fresh versions of four Hub songs | 95.9 | 97.3 | 96.7 |

- The gate names the right kind for 96% of unseen songs, but for only 58% of real
  ensembles without drums, which look like bands to it.
- The first model as the keyboard specialist pulls two-player music down by 1 to 5.
- The gains are on music made by program, the kind the ensemble specialist learned from.
- Twice the size (3.05 MB) and up to twice the time. Not worth it.

### A judge that picks between the models' lines

Every model's line for a song, and a separate model that sees only the lines and the
piece and says which is more right, window by window (`tried/judge/`).

- A perfect picker between the first model, round 14 and round 14 with the carrier step
  would gain 2 to 8 points on many parts made by program and 2.6 on other versions of
  known songs, and under 1 elsewhere.
- The real judge gains 1 to 4 on the made music (classical 89.1, orchestra 91.4, art
  songs 94.3) and nothing on unseen real files (86.7 → 86.2).
- It learned from the same songs as round 14 and shares its bias: on the short checks it
  prefers the bass too.
- Set to switch easily it picks the first model on the Für Elise duet (89.2 against 83.7)
  but then loses on pop (0.2 to 0.3), classical piano (0.5) and rags (4.6).
- Scoring each line by itself, instead of comparing two, was worse than round 14 alone.

### A flat cost for changing instrument

A cost in the path (`melodyline/path.py`) each time the line moves to another player:
0 / 0.4 / 1 / 2.5 gave 94.8 / 94.6 / 93.5 / 92.7 on the Hub's duets and 97.3 / 97.3 /
97.3 / 98.0 on the fresh versions. No clear gain, and the duets, where the melody does
change hands, lose. The carrier step, which works bar by bar and only with three players
or more, replaced it: up to 2 points on the practice sets with many players, then 2 to 5
on the exams' versions with three players or more.

### All notes as one player, and the surer of two runs

Running the model a second time with every note given to one player, and keeping the
line with more evidence (`practice/examd.py`).

| Practice set | As it is | One player | The surer of the two |
|---|---|---|---|
| Karaoke bands | 95.1 | 64.8 | 95.1 |
| Other versions of known songs | 91.4 | 57.1 | 91.4 |
| Many parts: art song / orchestra | 93.0 / 88.6 | 57.6 / 68.0 | 91.6 / 86.8 |
| Duos, melody passed | 97.7 | 86.7 | 97.5 |

Who plays what is the strongest clue there is; without it the model is far worse, and
picking between the two runs never beats the plain run.

## Things to know

- **The Hub's duets are a rough test.** Eleven songs, and an answer key made by matching
  each duet to the song's melody by note name and time, which marks some bass notes as
  melody. On the Für Elise duet the first model takes 9 wrong notes and misses 29, round
  14 takes 14 and misses 35, of 120: both are wrong in the same bars. A difference of half
  a point there is noise. Fresh versions of the same songs, with a clean answer, are the
  better test: 95.9 against 97.3.
- **The exams are no longer blind.** The first set and the band songs were scored four
  times and the second set three times. A new exam is needed before the next claim.
- **`now` in the practice scripts means the trees in the repository**, which since
  melodyline 1.1 are round 14's, run with the carrier step.

## What is still weak

- **Five players or more without a singer**: about 86% on the exams, and some pieces far
  less (two Swan Lake versions, a Vivaldi Spring that fell from 99 to 66). More real
  orchestral files with a known melody are the most likely help; music made by program
  has given what it can.
- **A melody handed over inside a bar**, most of all with three players or more, where the
  carrier step takes one player for the whole bar.
- **Pieces of a few bars**: the four checks marked as expected failures in
  `tests/test_finder.py`.
- **The melody as a second voice** under another line: 67 to 74% for art songs and
  orchestra, whatever the round.
- **One player.** The answer there is mostly the top line, and the model is close to the
  highest note: 89.6 against 91.7 on the second exam.

## Two rules for duets (left out of 1.2.0)

Offered with the orchestral trees: before the second pass, raise the chances of a single
line moving above block chords, and of an accented note inside the other player's rest.
On 262 practice duets (duos and pairs, melody passed or not) and ten of the Hub's eleven
duets they changed nothing; the one score that moved was the Ode to Joy duet they were
written around (96.7 to 97.6). Rules fitted to one song were left out. A duet change is
better judged on real written duets the model never saw: PDMX holds 33,455 scores of two
parts, of which a solo instrument with piano marks its own melody.

## Carrier trees (left out of 1.2.1)

In the 21 held-out orchestral movements, four errors in five fall in bars where the
wrong player is taken to carry the melody. Trees were trained to name the carrier of a
bar by comparing its players (71 clues, every 40-bar window of the 69 training
movements). Scored by work, each work by trees that never saw it, they named the right
player in 76% of bars against 67%, but the melody gained little: on ten symphony
movements set aside beforehand, 0.37 points, with a range that includes zero (−0.50 to
+1.32). Outside large orchestral scores they hurt (program-made ensembles −4 to −5
points). The melody below a higher part just after a hand-over stayed near 40% with
every clue tried.

What held up instead was dropping one condition on the orchestral trees of 1.2.0 (no
one part leading more than two thirds of the bars): +2.2 points across the training
movements, +0.83 on the ten set aside with none of them lower. That is 1.2.1.

## Trees for two players (left out of 1.2.2, taken in 1.3.0)

Offered as a 1.3.0: five more sets of trees for pieces of exactly two players, trained
on generated short exchanges, solo and piano scores, pop and karaoke pairs, and mixed
with Duet's earlier trees by a classifier of how much a piece resembles the short
exchanges. On 351 two-player practice pieces they gained 0.14 points (94.78 to 94.92; 80
up, 39 down) and on the Hub's eleven duets 0.69, both sets they were developed on. Their
own later checks were mixed: +1.2 on 70 new arrangements, −0.9 on an earlier set of
168, −0.2 on art songs, −1.1 on compact pieces. On that evidence they were left out
of 1.2.2.

The practice sets were the wrong evidence. Put into the Duet application, 1.2.2 failed
five of its twenty checks on short simple pieces, which no set here held; with these
trees all twenty pass. On 225 short written pieces gathered afterwards
([BENCHMARK.md](../BENCHMARK.md#short-simple-pieces)) the three models are level. So
1.3.0 takes them: what they add is not a higher average but the short pieces the
earlier trees got right, kept. Their gain on unseen two-player music is still not
shown.
