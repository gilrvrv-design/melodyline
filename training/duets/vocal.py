"""Train the two independent checks used for a dominant lead in a large ensemble."""

import sys
from pathlib import Path
import numpy as np
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from melodyline.vocal import _line_features, _texture
from melodyline.notes import Notes
import work
import orchestra


def fragments(p):
    d = np.diff(p).astype(int)
    return {tuple(d[i : i + 6]) for i in range(len(d) - 5)}


def train(rows):
    features, label, ids = zip(*rows, strict=True)
    X, y = np.stack(features), np.array(label)
    estimator = make_pipeline(
        StandardScaler(), LogisticRegression(C=0.2, class_weight="balanced", random_state=0)
    )
    pred = np.zeros(len(y))
    for tr, va in StratifiedGroupKFold(5, shuffle=True, random_state=42).split(X, y, ids):
        estimator.fit(X[tr], y[tr])
        pred[va] = estimator.predict(X[va])
    print(
        len(set(ids)),
        len(X),
        [(int(sum(y == k)), int(sum((pred == k) & (y == k)))) for k in [0, 1]],
    )
    estimator.fit(X, y)
    scale, head = estimator
    weight = head.coef_[0] / scale.scale_
    return np.r_[head.intercept_[0] - weight @ scale.mean_, weight]


def main(haupt, archive, out):
    arr = []
    lines = []
    examples = sorted(orchestra.examples(haupt, False, 40), key=lambda row: row[0])
    assert len(examples) == 69
    for name, _, _, n, _ in examples:
        group = "dev_" + name.rsplit("_", 1)[0]
        arr.append((_texture(n), 0, group))
        for j in range(n.players):
            if (n.player == j).sum() >= 20:
                lines.append((_line_features(n, j), 0, group))
    # Exclusion only. Never compare a tune with this set during prediction.
    forbidden = fragments([55, 55, 62, 62, 64, 64, 62, 60, 60, 59, 59, 57, 57, 55]) | fragments(
        [4, 4, 5, 7, 7, 5, 4, 2, 0, 0, 2, 4, 4, 2, 2]
    )
    with np.load(archive) as z:
        N = z["notes"]
        labels = z["melody"]
        first = z["first"]
        ids = z["ids"]
        bar = z["bar"]
    for i, (a, b) in enumerate(zip(first[:-1], first[1:], strict=True)):
        t = N[a:b]
        truth = labels[a:b] == 1
        if fragments(t[truth, 2]) & forbidden:
            continue
        channels = np.unique(t[:, 4])
        n = Notes.of([t[t[:, 4] == k, :4].tolist() for k in channels], (bar[i], 4))
        if len(channels) >= 6:
            arr.append((_texture(n), 1, str(ids[i])))
        for j, k in enumerate(channels):
            if np.sum((t[:, 4] == k) & truth) >= 20:
                lines.append((_line_features(n, j), 1, str(ids[i])))
    np.savez_compressed(out, arrangement=train(arr), line=train(lines))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
