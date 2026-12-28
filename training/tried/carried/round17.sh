#!/bin/bash
# Round 17: round 14 with the carried Lakh versions (d17_*.pkl) added; see tried/carried/RULES.md.
# Run from $MELODYLINE_WORK/sh, where the d*.pkl files are. A step that is done is passed
# over, so that it can be run again after it was stopped. About 3 hours on 4 cores, 15 GB.
T="$(cd "$(dirname "$0")/../.." && pwd)"   # training/
P=${PYTHON:-python}; D="d.pkl d2.pkl d5.pkl d6.pkl d8.pkl d9_*.pkl d10_*.pkl d14_*.pkl d17_*.pkl"
CAPS=lied=300,orch=300,pdmx=200,band=400,duo=250,pair=250,few=400,many=300,lakh=100,ens=150,flat=150,cho=400,real=700
# the clues of every note learned from, on disk: m_r17.pkl.rows.npy (about 11 GB), .y.npy, .songs
[ -f m_r17.pkl.rows.npy ] || OMP_NUM_THREADS=4 $P $T/fit/fit11.py rows m_r17.pkl $CAPS $D >> round17.log 2>&1 || { echo ROWSFAIL; tail -3 round17.log; exit 1; }
# two half models, the first pass, the second pass; the first kinds of music and the real versions weigh 4
for s in halves first second; do
  [ -f m_r17.pkl.$s ] && continue; [ $s = second ] && [ -f m_r17.pkl ] && continue
  OMP_NUM_THREADS=4 $P $T/fit/fit13.py $s m_r17.pkl m_r17.pkl 4 $D >> round17.log 2>&1 || { echo FITFAIL $s; tail -5 round17.log; exit 1; }
done
export OMP_NUM_THREADS=1
$P $T/fit/keep_trees.py m_r17.pkl r17.npz   # the trees as melodyline reads them
printf '%s\n' hub piano ten band pop | xargs -P 3 -I{} sh -c "$P $T/practice/exam3.py {} m_new.pkl m_r17.pkl > exam17.{}.log 2>&1"
cut -c1-90 round17.log; cat exam17.*.log | grep -vi warn | cut -c1-60
