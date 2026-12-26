"""Train the extra trees or score the held-out movements. See training/README.md."""

import argparse
import csv
import sys
import zipfile
from pathlib import Path

import numpy as np
from lxml import etree as ET

from melodyline import find_melody
from melodyline.clues import note_clues
from melodyline.notes import Notes

# Same split by work as data/build3.py.
HELD_OUT = (
    "Beach",
    "Schubert_D",
    "Haydn",
    "Boulanger",
    "Beethoven_Op.55",
    "Beethoven_Op.92",
    "Brahms_Op.98",
    "BWV.1049",
)
STEPS = dict(zip("CDEFGAB", (0, 2, 4, 5, 7, 9, 11), strict=True))
MEASURES = 40
GRID = 24


def read(f, skip):
    """Read the partwise MXL files in this corpus, in quarter notes at concert pitch."""
    with zipfile.ZipFile(f) as z:
        data = z.read(
            next(n for n in z.namelist() if n.endswith(("musicxml", ".xml")) and "META" not in n)
        )
    s = ET.fromstring(data, parser=ET.XMLParser(resolve_entities=False))
    ts = s.find("part/measure/attributes/time")
    sig = int(ts.findtext("beats")), int(ts.findtext("beat-type"))
    parts = []
    for part in s.findall("part"):
        div = 1
        transpose = 0
        tied = {}
        out = []
        start = 0
        for i, m in enumerate(part.findall("measure")[: skip + MEASURES]):
            if i == skip:
                # Start a new excerpt, retaining the current divisions and transposition.
                start, tied, out = 0, {}, []
            t = last = 0
            end = 0
            for item in m:
                if item.tag == "attributes":
                    div = float(item.findtext("divisions", div))
                    trans = item.find("transpose")
                    if trans is not None:
                        transpose = int(trans.findtext("chromatic", 0)) + 12 * int(
                            trans.findtext("octave-change", 0)
                        )
                elif item.tag in ("forward", "backup"):
                    t += (
                        float(item.findtext("duration"))
                        / div
                        * (1 if item.tag == "forward" else -1)
                    )
                elif item.tag == "note" and item.find("grace") is None:
                    d = float(item.findtext("duration", 0)) / div
                    if item.find("chord") is None:
                        last = t
                        t += d
                    pitch = item.find("pitch")
                    if pitch is None:
                        end = max(end, t)
                        continue
                    k = (
                        int(pitch.findtext("octave")) * 12
                        + 12
                        + STEPS[pitch.findtext("step")]
                        + int(float(pitch.findtext("alter", 0)))
                        + transpose
                    )
                    tie = [x.get("type") for x in item.findall("tie")]
                    v = (k, item.findtext("voice", "1"))
                    if "stop" in tie and v in tied:
                        n = tied.pop(v)
                        n[1] += d
                    else:
                        n = [round(start + last, 7), d, k, 80]
                        if d > 0:
                            out.append(n)
                    if "start" in tie:
                        tied[v] = n
                end = max(end, t)
            start += end
        if out and len(part.findall("measure")) > skip:
            parts.append(out)

    return parts, sig


def examples(folder, test, skip=0):
    paths = sorted(folder.rglob("*_melody.mxl"), key=lambda p: p.stem.removesuffix("_melody"))
    if not paths:
        raise ValueError(f"No melody annotations under {folder}")
    for path in paths:
        if any(token in str(path.relative_to(folder)) for token in HELD_OUT) != test:
            continue
        name = path.stem.removesuffix("_melody")
        parts, sig = read(path.with_name(name + ".mxl"), skip)
        melody, _ = read(path, skip)
        top = {}
        for part in melody:
            for t, _, k, _ in part:
                key = round(t * GRID)
                top[key] = max(top.get(key, 0), k)
        score = {(round(t * GRID), k) for part in parts for t, _, k, _ in part}
        shared = len(set(top.items()) & score)
        if len(parts) < 5 or len(top) < 20 or shared < 0.9 * len(top):
            print("Skipping", name, file=sys.stderr)
            continue
        unit = 4 / sig[1]
        players = [[(t / unit, d / unit, k, v) for t, d, k, v in part] for part in parts]
        notes = Notes.of(players, sig)
        scale = notes.bar / (sig[0] * unit)
        truth = {(round(t * scale), k % 12) for t, k in top.items()}
        yield name, players, sig, notes, truth


def keys(notes):
    return [(round(t * GRID), int(k) % 12) for t, k in zip(notes.start, notes.pitch, strict=True)]


def train(excerpts, output):
    from keep_trees import arrays
    from sklearn.ensemble import HistGradientBoostingClassifier

    from melodyline.orchestra import support

    x, y = [], []
    for _, _, _, notes, truth in excerpts:
        x.append(support(notes, note_clues(notes)))
        y.append(np.array([key in truth for key in keys(notes)]))
    print(len(x), "training excerpts,", sum(map(len, y)), "notes", file=sys.stderr, flush=True)
    model = HistGradientBoostingClassifier(
        max_iter=160,
        learning_rate=0.075,
        max_leaf_nodes=23,
        max_features=0.35,
        min_samples_leaf=50,
        l2_regularization=4,
        early_stopping=False,
        random_state=21,
    )
    model.fit(np.vstack(x), np.concatenate(y))
    np.savez_compressed(output, **{"section." + k: v for k, v in arrays(model).items()})


def evaluate(excerpts):
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["movement", "parts", "reference_onsets", "f1_pct"])
    for name, players, sig, notes, truth in excerpts:
        lookup = dict(zip(notes.source, keys(notes), strict=True))
        chosen = {lookup[pair] for pair in find_melody(players, sig)}
        score = 2 * len(chosen & truth) / (len(chosen) + len(truth))
        out.writerow([name, len(players), len(truth), f"{score * 100:.8f}"])
        sys.stdout.flush()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, help="Hauptstimme data directory")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--later", action="store_true", help="score measures 41–80")
    mode.add_argument(
        "--train", type=Path, metavar="OUTPUT.npz", help="fit trees instead of evaluating"
    )
    args = parser.parse_args()
    if args.train:
        train(examples(args.data, False), args.train)
    else:
        evaluate(examples(args.data, True, MEASURES if args.later else 0))
