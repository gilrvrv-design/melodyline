"""A note against the melody the model is sure of (T3 of ../lstom/techniques/prep.py, unchanged)."""
import numpy as np

SURE, FEW, TOP, BARS = 0.5, 8, 0.9, 4


def against_sure(start, length, pitch, bar, chance):
    """Five clues a note, from every note's start and length in quarter notes, pitch, the bar's length and the chance of being melody:
    its pitch against the sure melody's median over the song and within BARS bars, its length against the sure melody's median (log),
    the sure melody's share at its pitch class, and at its pitch and place in the bar."""
    s, d, p = np.asarray(start, float), np.asarray(length, float), np.asarray(pitch).astype(int); sure = chance >= SURE
    if sure.sum() < FEW: sure = chance >= np.quantile(chance, TOP)
    b = (s // bar).astype(int); mp, md = np.median(p[sure]), np.median(d[sure]); sb, sp = b[sure], p[sure]
    near = np.array([np.median(x) if len(x := sp[np.abs(sb - k) <= BARS]) else mp for k in range(b.max() + 1)])
    place = np.round((s % bar) * 4).astype(int); share = np.bincount(p[sure] % 12, minlength=12) / sure.sum(); same = {}
    for k in zip(p[sure], place[sure]): same[k] = same.get(k, 0) + 1
    return np.stack([p - mp, p - near[b], np.log(np.maximum(d, 1e-3) / max(md, 1e-3)), share[p % 12], np.array([same.get(k, 0) for k in zip(p, place)]) / sure.sum()]).T.astype(np.float32)
