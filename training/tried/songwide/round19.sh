#!/bin/bash
# Round 19: round 14 with each song's picture as further clues (RULES.md). Run from $MELODYLINE_WORK/sh, where the
# d*.pkl files are. A step that is done is passed over. About 2 hours on 4 cores, 15 GB; scikit-learn 1.10.0, as round 14.
H="$(cd "$(dirname "$0")" && pwd)"; T="$H/../.."   # training/
P=${PYTHON:-python}; D="d.pkl d2.pkl d5.pkl d6.pkl d8.pkl d9_*.pkl d10_*.pkl d14_*.pkl"
CAPS=lied=300,orch=300,pdmx=200,band=400,duo=250,pair=250,few=400,many=300,lakh=100,ens=150,flat=150,cho=400,real=700
[ -f m_r19.pkl.rows.npy ] || [ -f m_r19.pkl.first ] || OMP_NUM_THREADS=4 $P $T/fit/fit11.py rows m_r19.pkl $CAPS $D >> round19.log 2>&1 || { echo ROWSFAIL; tail -3 round19.log; exit 1; }
[ -f m_r19.pkl.wide.npy ] || OMP_NUM_THREADS=4 $P $H/wide.py m_r19.pkl $D >> round19.log 2>&1 || { echo WIDEFAIL; tail -3 round19.log; exit 1; }
for s in halves first second; do
  [ -f m_r19.pkl.$s ] && continue; [ $s = second ] && [ -f m_r19.pkl ] && continue
  OMP_NUM_THREADS=4 $P $H/fit19.py $s m_r19.pkl m_r19.pkl 4 $D >> round19.log 2>&1 || { echo FITFAIL $s; tail -5 round19.log; exit 1; }
done
$P $T/fit/keep_trees.py m_r19.pkl r19.npz   # the trees as melodyline reads them; the axes stay in m_r19.pkl.axes
cut -c1-90 round19.log
