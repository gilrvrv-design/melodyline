"""When a large piece is taken for a band with a singer."""

import numpy as np

from melodyline.notes import Notes
from melodyline.vocal import vocal_lead


def test_vocal_lead_requires_dominance_and_both_estimates(monkeypatch):
    high = [
        (float(i), 0.85, k, 82)
        for i, k in enumerate((67, 69, 71, 74, 71, 69, 67, 66, 62, 64, 66, 67))
    ]
    low = [(float(i), 2.85, k, 60) for i in range(0, 12, 3) for k in (43, 50)]
    notes = Notes.of([high, low], (3, 4))

    def votes(ensemble, lead):
        return np.r_[ensemble, np.zeros(16)], np.r_[lead, np.zeros(24)]

    for a, b in [(1, 1), (-1, 1), (1, -1), (-1, -1)]:
        monkeypatch.setattr("melodyline.vocal._weights", lambda a=a, b=b: votes(a, b))
        assert not vocal_lead(notes, np.array([0, 1, 0]))
        assert vocal_lead(notes, np.array([0, 1, 0, 0])) == (a > 0 and b > 0)
