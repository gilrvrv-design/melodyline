"""Train the duet models from the original splits. Pickle files must be trusted."""

import csv, pickle, sys
from pathlib import Path

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as Boost
from melodyline.context import chances_around
from melodyline.duets import _features, _summary, _context, _texture, _continuity
from melodyline.trees import Trees

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "fit"))
from keep_trees import arrays


def cases(file, stage):
    with (here / file).open() as fp:
        return [r["case"] for r in csv.DictReader(fp) if r["stage"] == stage]


def read(source, name):
    with (source / (name + ".pkl")).open("rb") as fp:
        return pickle.load(fp)


def fit(source, archive, destination):
    with np.load(archive) as z:
        result = {key: z[key] for key in z}

    def keep(name, model):
        result.update({name + "." + key: a for key, a in arrays(model).items()})

    def weighted(name, net, rows, short_weight):
        xx, yy, ww = [], [], []
        for case, x, y in rows:
            w = {"syn": 0.25, "short": short_weight}.get(case.split("_")[1], 1.0)
            xx.append(x)
            yy.append(y)
            ww.append(np.full(len(y), w / np.sqrt(len(y))))
        X = np.vstack(xx)
        Y = np.concatenate(yy)
        W = np.concatenate(ww)
        net.fit(X, Y, sample_weight=W / W.mean())
        keep(name, net)
        print(name, len(xx), X.shape, flush=True)

    def independent():
        for case in cases("splits.csv", "model"):
            n, x, y = read(source, case)
            yield case, _features(n, x[:, 4:]), y

    direct = Boost(
        max_iter=110,
        max_leaf_nodes=15,
        min_samples_leaf=45,
        l2_regularization=3,
        learning_rate=0.065,
        random_state=2026,
        early_stopping=False,
    )
    weighted("model", direct, independent(), 0.25)

    direct = Trees.kept(result, "model")
    earlier = Trees.kept(result, "second")
    rows = []
    textures = []
    labels = []
    for case in cases("stages.csv", "train"):
        n, x, y = read(source, case)
        p, q, u, v = x[:, :4].T
        local = direct.chance(_features(n, x[:, 4:]))
        cross = earlier.chance(chances_around(n, p.astype(float)))
        summary = _summary(n, p, q, u, v, cross, local)
        rows.append((case, _continuity(n, np.column_stack([summary, _context(n)])), y))
        textures.append(_texture(n))
        labels.append("_short_" in case)
    for name, weight in [("light", 0.2), ("balanced", 0.7)]:
        net = Boost(
            max_iter=115,
            learning_rate=0.073,
            max_leaf_nodes=13,
            min_samples_leaf=55,
            l2_regularization=4,
            max_features=0.65,
            early_stopping=False,
            random_state=2027,
        )
        weighted(name, net, rows, weight)
    gate = Boost(
        max_iter=70,
        learning_rate=0.085,
        max_leaf_nodes=6,
        min_samples_leaf=22,
        l2_regularization=3,
        early_stopping=False,
        random_state=33,
    )
    gate.fit(np.array(textures), labels)
    keep("gate", gate)
    np.savez_compressed(destination, **result)


if __name__ == "__main__":
    fit(*map(Path, sys.argv[1:]))
