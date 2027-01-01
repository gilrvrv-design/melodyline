#!/bin/bash
# Round 18: round 14 with the scores labelled by their words (training/tried/words), from the data files to the practice scores.
# Run from $MELODYLINE_WORK/sh, where the d*.pkl files are. A step that is done is passed
# over, so that it can be run again after it was stopped. About 3 hours on 4 cores, 15 GB.
T="$(cd "$(dirname "$0")/../.." && pwd)"   # training/
P=${PYTHON:-python}; D="d.pkl d2.pkl d5.pkl d6.pkl d8.pkl d9_*.pkl d10_*.pkl d14_*.pkl d18.pkl"
CAPS=lied=300,orch=300,pdmx=200,band=400,duo=250,pair=250,few=400,many=300,lakh=100,ens=150,flat=150,cho=400,real=700,words=400
# the clues of every note learned from, on disk: m_r18.pkl.rows.npy (about 11 GB), .y.npy, .songs
[ -f m_r18.pkl.rows.npy ] || OMP_NUM_THREADS=4 $P $T/fit/fit11.py rows m_r18.pkl $CAPS $D >> round18.log 2>&1 || { echo ROWSFAIL; tail -3 round18.log; exit 1; }
# two half models, the first pass, the second pass; the first kinds of music and the real versions weigh 4
for s in halves first second; do
  [ -f m_r18.pkl.$s ] && continue; [ $s = second ] && [ -f m_r18.pkl ] && continue
  OMP_NUM_THREADS=4 $P $T/fit/fit13.py $s m_r18.pkl m_r18.pkl 4 $D >> round18.log 2>&1 || { echo FITFAIL $s; tail -5 round18.log; exit 1; }
done
export OMP_NUM_THREADS=1
$P $T/fit/keep_trees.py m_r18.pkl r18.npz   # the trees as melodyline reads them
printf '%s\n' hub piano ten band pop | xargs -P 3 -I{} sh -c "$P $T/practice/exam3.py {} m_r14.pkl m_r18.pkl > exam18.{}.log 2>&1"
cut -c1-90 round18.log; cat exam18.*.log | grep -vi warn | cut -c1-60
