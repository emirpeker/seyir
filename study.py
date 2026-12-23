"""Read paper tables and derive the D4 confusion matrix directly from test rows."""
import csv
import json
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent / "data"
GALLERY = [9829, 14507, 12021, 1166, 3291, 10090, 221, 15969, 7615, 5733, 5,
           9999, 34, 9904, 12526, 8776, 9927, 1083, 10129, 14479, 1492, 10012]


def study():
    with (DATA / "models.csv").open(encoding="utf-8") as file:
        models = list(csv.DictReader(file))
    path = DATA / "test_tahminleri.csv"
    rows = np.loadtxt(path, delimiter=",", dtype=int, skiprows=1)
    matrix = np.zeros((10, 10), dtype=int)
    np.add.at(matrix, (rows[:, 1], rows[:, 2]), 1)
    hits = np.diag(matrix)
    taken = matrix.sum(axis=1)
    assigned = matrix.sum(axis=0)
    f1 = 2 * hits / (taken + assigned)
    if len(rows) != 2661 or len(set(rows[:, 0])) != 2661 or hits.sum() != 2338:
        raise ValueError("D4 test verisi eksik veya tutarsız.")
    return {
        "models": models, "matrix": matrix.tolist(), "rows": rows.tolist(),
        "classes": [{"n": int(taken[i]), "f1": float(f1[i]),
                     "precision": float(hits[i] / assigned[i]), "recall": float(hits[i] / taken[i])}
                    for i in range(10)],
        "curves": json.loads((DATA / "curves.json").read_text()),
    }
