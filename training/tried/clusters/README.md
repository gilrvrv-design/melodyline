# A model for each cluster of files

**Tried; the hand-over is right, the models are not good enough to replace 1.3.0.** The rules were fixed first:
[RULES.md](RULES.md). `pool.py` draws the notes, `fit.py` finds the clusters, teaches the models and tests,
`shape.py` holds the readers.

## The clusters, found from the data

19,367 files (the 18,519 practice records 1.3.0 learned from, 848 POP909 songs in one part). Each pictured by the
mean, spread and missing share of all 412 clues; 92 principal axes hold 90% of the variance; the lowest BIC is at
**11 clusters**.

| Cluster | Files | Mostly |
|---|---|---|
| 6 | 736 | POP909 in one part (100%) |
| 8 | 559 | other files of one part: bands flattened by program (385), POP909 (108), piano pieces (54) |
| 7 | 2,006 | two players: duos, art songs, pop, piano in two hands |
| 0, 4, 9 | 6,408 | three to four players: ensembles made by program, folk, art songs, Lakh |
| 1 | 2,386 | ensembles made by program, five players |
| 2, 5, 10 | 7,073 | Lakh bands, six to eight players |
| 3 | 199 | chorales (97%); too few for a model of its own |

**How far they follow the collection**: Cramér's V between cluster and collection 0.50 (cluster and number of
players: 0.44). Two clusters are one collection (6: POP909 100%; 3: chorales 97%), three are mostly Lakh (74–81%),
four are mixed (no collection over half). Lakh is spread over five clusters and POP909 is split by form (one part
to 6, its forms of several parts to 7, 0 and 9), so most clusters cut across collections; cluster 6 is a collection
and a kind at once, and nothing here can tell which it learned.

## The test, once (F1 %, mean per kind)

| | Pop piano 61 | Known tunes 43 | Classical themes 216 | Hymns 130 | Bands, several parts 99 |
|---|---|---|---|---|---|
| 1.3.0 | 62.19 | 86.80 | 79.36 | 78.74 | 94.23 |
| G, the general model taught here | 70.82 | 83.71 | 64.74 | 75.20 | 93.63 |
| the clusters' models | 75.56 | 84.52 | 67.07 | 73.59 | 94.51 |
| clusters against G | **+4.73 (+2.26 to +6.73)** | +0.81 (−1.38 to +3.17) | +2.33 (−1.08 to +5.87) | −1.60 (−3.72 to +0.42) | +0.87 (−0.17 to +2.31) |
| clusters against 1.3.0 | +13.37 (+9.94 to +16.58) | −2.28 (−4.76 to −0.23) | −12.28 (−15.74 to −9.08) | −5.14 (−7.43 to −3.05) | +0.28 (−2.13 to +2.59) |

By the rule: clusters are over G on pop, and under G by more than 0.5 on hymns (not told from zero), so "it moves
the wrong hand-over" stands in the letter. What happened is plainer in the parts:

- **The hand-over itself is right.** 52 of 61 pop songs go to the pop cluster and 2 of the 389 other one-part files
  do (the detector of [alike](../alike/README.md) sent 11 of 156). Clustering does solve that.
- **The other one-part files now go to cluster 8**, whose model learned from bands flattened by program: 80
  classical themes score 55.62 there (1.3.0: 79.77), 66 hymns 62.79 (72.00). The files are sent to the cluster
  that looks like them, but the labelled files of that cluster are not music like them. A cluster is only as good
  as the labelled songs in it.
- **G is not 1.3.0**: it is 3 to 15 points under it on the other one-part kinds. It was taught by another recipe
  (120 notes a record, no weights by kind) and a quarter of its notes are POP909 in one part. So nothing here is a
  model to use in 1.3.0's place.
- **With several parts nothing is gained or lost** (bands +0.28 against 1.3.0); one band cluster of 27 files is
  3.7 over G.

## Looked at afterwards, not a test: only the pop cluster's model, beside 1.3.0

A file the mixture puts in cluster 6 gets that cluster's model, every other file gets 1.3.0:

| | Pop piano | Known tunes | Classical themes | Hymns | Bands |
|---|---|---|---|---|---|
| change against 1.3.0 | +12.28 (+8.76 to +15.62) | 0 | −0.55 (two files) | 0 | 0 |

This was thought of after the test was seen, on the same songs, so it is a lead and not a result. It says the
clusters make the detector the earlier trial lacked.

## Limits

- All pop piano is POP909: cluster 6 may be the collection's ways (loudness 64, played-in timing are among the
  clues). Pop piano in one part from another source has to be tried before any of this is used.
- The practice records are excerpts, the test songs whole files; a file's picture is taken from 120 drawn judged
  notes in learning and from all notes at the test.
- One way of picturing a file and one clustering method were tried.

## The clusters again without loudness (`quiet.py`)

The clue that told cluster 6 most from the other one-part cluster was loudness: every POP909 note here was given
64 in preparing the files. So the clustering was run again without the 30 clues that change when every note is
given one loudness (found by trying it on twelve band records). No model was taught; only where files fall.

- Again 11 clusters (87 axes), much as before.
- **Pop piano still has a cluster of its own**: 728 of the 848 POP909 learning songs, with one other file in it;
  115 go to the other one-part cluster.
- **The test files fall as before**: 52 of 61 pop songs in the pop cluster, and 1 of the 389 other one-part files
  (before: 2); the others to the other one-part cluster (241) and two clusters of small groups.

So the cluster does not rest on the loudness. It is still one collection: what else of POP909's making is in the
clues (its played-in timing, its three-layer arrangements) cannot be taken out this way, and only pop piano from
another source can tell.

## Pop piano from elsewhere: where it falls (`land.py`)

Two collections of piano pieces written down from recordings by program, read as one part with their own
loudness; no truth is needed to see which cluster the mixture gives them.

| | Files | In the pop cluster | In the other one-part cluster | In clusters of small groups |
|---|---|---|---|---|
| Pop1K7, pop piano covers | 1,747 | **0** | 1,695 | 52 |
| Pianist8, eight pianists | 408 | **0** | 253 | 155 |

The same without the loudness clues: 0 of 1,747 and 0 of 408. **The pop cluster is POP909, not pop piano**: not
one pop piano piece from another source falls in it. So "the pop cluster's model beside 1.3.0" would leave such
pieces with 1.3.0, and the gain on the pop test songs is a gain on POP909. Whether a model taught on POP909 finds
the melody of other pop piano better than 1.3.0 needs pieces with a known melody; none are published (Pop1K7 has
no titles; about twenty Pianist8 pieces are songs that Lakh has with a melody track, and could be matched).

**Matching covers to band files, a first try.** 21 titled Pianist8 pieces (Clayderman, Hancock) were paired by
title with 91 Lakh files of the same songs. 48 of the band files have no one track named as the melody; of the
rest, the matcher of `training/sources/match.py` (made for versions that keep the beat) placed the melody in one
cover, with half of its notes not known. The covers are played freely and have no beat grid, so this needs a
matcher that follows the playing; not built.
