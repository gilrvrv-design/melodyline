"""Twelve numbers that describe a whole piece given as one player's notes (start, dur, pitch, velocity)."""
import numpy as np
N_PIECE = 12
def piece(stream):
    S = np.asarray(stream, float); on = np.round(S[:, 0] * 8).astype(int); u, inv, cnt = np.unique(on, return_inverse=True, return_counts=True)
    top = np.full(len(u), -1.0); np.maximum.at(top, inv, S[:, 2]); low = np.full(len(u), 999.0); np.minimum.at(low, inv, S[:, 2])
    span = max(S[:, 0].max() - S[:, 0].min(), 1.0); step = np.abs(np.diff(top)); d = S[:, 1]
    return np.array([len(S) / span, len(u) / span, cnt.mean(), (cnt > 1).mean(), (cnt > 2).mean(), np.percentile(S[:, 2], 95) - np.percentile(S[:, 2], 5),
                     np.median(S[:, 2]), np.median(top), (top - low).mean(), (step <= 2).mean() if len(step) else 0., np.std(np.log2(np.maximum(d, 1 / 32))), np.median(d)], np.float32)
