# A model for each cluster of files. Fixed on 1 January 2027 before anything was scored

**The idea.** A model taught on one kind is far better at that kind ([alike](../alike/README.md)), and a file is
best handed whole to the model of its kind; a detector between two models still sent 7% of other files the wrong
way. Here nobody names the kinds: the labelled files are clustered by what their notes look like, each cluster gets
its own model, and a new file goes to the model of the nearest cluster. A file that looks like pop piano but is not
then falls to a model that learned from all the files that look like it.

**The files.** Every labelled practice record 1.3.0's trees learned from (`d*.pkl`, kinds starting with `dev` left
out; these are excerpts with their 412 clues), and the 848 POP909 learning songs in one part. From each record 120
judged notes drawn at random, from each POP909 song 400.

**The clusters.** k-means, 6 clusters, on nine numbers of a file, each scaled to mean 0 and spread 1: the number of
players (its logarithm), the largest player's share of the notes, notes a beat, notes sounding at a note's start,
the pitch range (5th to 95th percentile), the median pitch, the share of notes under middle C, the share of starts
with more than one note, the median length. No loudness, no fine timing. A cluster of fewer than 300 files gets no
model of its own: its files go to the general model.

**The models**, all by the same learner as in `alike` (histogram boosting, 300 trees, rate 0.05, 31 leaves, 200
notes a leaf), first trees on the clues and second trees on the chances around (first chances from trees that did
not see the song):
- **G**, the general model: all the drawn notes, at most 1.2 million, drawn evenly;
- **C1 … C6**: the drawn notes of each cluster's files.

**The test, once**, on songs none of this learned from: the reviewers' 450 one-part songs by kind, and the 99 Lakh
test songs of several parts. Each file's line from G, and from the model of its nearest cluster. 1.3.0 beside them.

**What is said if**
- clusters over G in some kind with an interval above 0, and no kind under G by more than 0.5: clustering helps;
- clusters under G somewhere by more than 0.5: it does not solve the wrong hand-over, it moves it.
G against 1.3.0 is told too, but they differ in learner and in the pop songs added, so it shows little alone.

**Said beforehand.** The practice records are excerpts, many made by program; the test songs are whole files. The
clues kept with the records are those 1.3.0 learned from (a few columns differ a little from the library's in some
records). Six is a guess; one number of clusters is tried, not many.
