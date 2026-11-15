"""Regenerate the Consult_Time_sec column of S1 File (PMC12725735) from np.random.seed(42).

Paper: "Assessing community pharmacists' responses to pregnancy-related nausea and vomiting: A
national simulated patient study in Jordan", PLOS One 2025, e0339327.
https://doi.org/10.1371/journal.pone.0339327

The supplementary workbook (pone.0339327.s001.xlsx, sheet "Raw Data", transcribed in s1_file.csv)
has 380 rows, one per pharmacy visit. Its column Consult_Time_sec ("consultation duration",
seconds, spreadsheet cells Z2:Z381) is

    np.random.seed(42)
    np.random.normal(0, 1, 7500)                  # 7,500 draws that are not used here
    t = np.random.normal(95, 20, 380)             # the next 380 draws
    Consult_Time_sec = max(30, floor(t))          # whole seconds, held at a minimum of 30

Run:  python replay.py     (NumPy only; writes compare.csv; exits non-zero on any mismatch)
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# --- the generating recipe ---------------------------------------------------------------
SKIP = 7500          # normal draws taken before the column
MEAN, SD = 95, 20
MINIMUM = 30         # smallest value in the column; two draws fall below it
N = 380

np.random.seed(42)
np.random.normal(0, 1, SKIP)
draw = np.random.normal(MEAN, SD, N)              # exact output, before rounding

# --- compare with the published dataset --------------------------------------------------
rows = list(csv.DictReader(open(HERE / "s1_file.csv", encoding="utf-8")))
assert len(rows) == N

out, n_floor, n_held, bad = [], 0, 0, []
for i, r in enumerate(rows):
    pub, g = int(r["Consult_Time_sec"]), float(draw[i])
    if math.floor(g) >= MINIMUM:
        rule, expected = "floor", math.floor(g)
    else:
        rule, expected = f"held at minimum {MINIMUM} (draw below it)", MINIMUM
    ok = pub == expected
    n_floor += ok and rule == "floor"
    n_held += ok and rule != "floor"
    if not ok:
        bad.append(i + 2)
    d = pub - g
    out.append({"Row": r["Row"], "Consult_Time_sec_published": pub,
                "Consult_Time_sec_generated": repr(g),
                "Consult_Time_sec_diff": "0" if d == 0 else f"{d:.2e}",
                "rule": rule})

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

# equivalent forms of the same recipe
alt1 = np.maximum(MINIMUM, draw.astype(int))                                  # int() truncation
np.random.seed(42)
alt2 = np.maximum(MINIMUM, np.round(np.random.normal(MEAN - 0.5, SD, SKIP + N)[SKIP:]))   # round(normal(94.5, 20))
pub_all = np.array([int(r["Consult_Time_sec"]) for r in rows])
print(f"equivalent forms: int(draw) matches {int((alt1 == pub_all).sum())} of {N}; "
      f"round(normal(94.5, 20)) matches {int((alt2 == pub_all).sum())} of {N}")
print(f"Consult_Time_sec: {n_floor} cells equal floor(draw)")
print(f"Consult_Time_sec: {n_held} cells equal the minimum {MINIMUM} where the draw is below it")
if bad:
    print("not reproduced, sheet rows:", bad)
print(f"\n{n_floor + n_held} of {N} Consult_Time_sec cells reproduced "
      f"({n_floor} as floor(draw), {n_held} held at the minimum of {MINIMUM}).")
sys.exit(0 if not bad else 1)
