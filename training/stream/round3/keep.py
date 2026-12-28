"""Writes the one-player trees and the gate as the arrays melodyline reads.
Usage: keep.py <halves.pkl> <second trees.pkl> <gate.pkl> <stream.npz>"""
import os, sys, pickle
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fit"))
from keep_trees import arrays
half, again, gate = (pickle.load(open(p, "rb")) for p in sys.argv[1:4])
models = {"sung": half["all", "sung"], "led": half["all", "both"], "sung_again": again["sung"], "led_again": again["both"], "gate": gate}
np.savez_compressed(sys.argv[4], **{f"{name}.{k}": v for name, m in models.items() for k, v in arrays(m).items()})
