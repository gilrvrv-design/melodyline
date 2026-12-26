"""Where the training scripts find their data, melodyline and each other.

MELODYLINE_WORK names the folder that holds the data, laid out as README.md says; each
script is run from one of its sub-folders. DUET_REPO names a checkout of Duet, for the
scripts that read the Hub's songs or its code. Importing this puts every folder of scripts
on the path, so that they find one another whatever folder they are in."""

import os
import sys

CODE = os.path.dirname(os.path.abspath(__file__))  # this folder
SRC = os.path.join(os.path.dirname(CODE), "src")  # melodyline itself
WORK = os.environ["MELODYLINE_WORK"].rstrip("/")
DUET = os.environ.get("DUET_REPO", "").rstrip("/")
FOLDERS = (
    "data",
    "sources",
    "fit",
    "practice",
    "exams/first",
    "exams/second",
    "checks",
    "tried",
    "tried/specialists",
    "tried/judge",
)

for folder in FOLDERS:
    if os.path.join(CODE, folder) not in sys.path:
        sys.path.append(os.path.join(CODE, folder))
