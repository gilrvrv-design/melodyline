"""What a file's notes look like, for the clusters; and the songs as the scripts here read them."""
import numpy as np
from melodyline.notes import Notes

NAMES = ("players (log)", "largest player's share", "notes a beat", "sounding at a start", "pitch range", "median pitch", "under middle C", "starts of several notes", "median length")


def shape(start, dur, pitch, player):
    """The nine numbers of RULES.md."""
    end = start + dur; _, count = np.unique(np.round(start * 8) / 8, return_counts=True); step = max(1, len(start) // 400)
    sounding = np.array([((start <= t) & (end > t)).sum() for t in start[::step]])
    return [np.log(player.max() + 1), np.bincount(player.astype(int)).max() / len(start), len(start) / max(1.0, end.max() - start.min()), sounding.mean(),
            np.percentile(pitch, 95) - np.percentile(pitch, 5), np.median(pitch), (pitch < 60).mean(), (count > 1).mean(), np.median(dur)]


def notes_of(N, bar):
    """A record's notes (rows of start, length, pitch, loudness, player) as melodyline's, and each row's place among them."""
    P = int(N[:, 4].max()) + 1; rows = [np.flatnonzero(N[:, 4] == i) for i in range(P)]
    sig = (int(bar), 4) if bar == int(bar) else (int(round(bar * 2)), 8)
    n = Notes.of([[(r[0], r[1], int(r[2]), int(r[3])) for r in N[w]] for w in rows], sig)
    return n, np.array([rows[p][i] for p, i in n.source])
