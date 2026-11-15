"""Does any other column of s1_file.csv come from np.random.seed(42) as a shuffle?

The sibling reproduction of a related paper by some of the same authors builds each categorical
column as np.random.shuffle of an array made from the counts in the paper's table. This script
tests that recipe for every column of the sheet except Row and Consult_Time_sec:

  * the array is the column's own counts, built category by category in every possible order
    (all orders for up to 4 categories; ascending and descending order for the 5-point columns);
  * it is shuffled with legacy np.random.shuffle, starting at any 32-bit word of the seed-42
    stream from word 0 to 100,000 (the consultation-time block itself sits at words 18,996-19,939);
  * scopes: all 380 rows, the 190 Mild NVP rows, the 190 Severe NVP rows.

The shuffle is re-implemented on the raw Mersenne Twister words (checked against NumPy below).
Output goes to screen/shuffle_search.txt.   Run: python search_shuffles.py   (about 10 minutes)
"""
import csv
import itertools
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "s1_file.csv", encoding="utf-8")))
LIMIT = 100000
bg = np.random.MT19937()
bg._legacy_seeding(42)
W = bg.random_raw(LIMIT + 5000).astype(np.int64)


def mask(i):
    m = i
    for s in (1, 2, 4, 8, 16):
        m |= m >> s
    return m


def shuffle_words(a, pos, steps=None):
    """np.random.shuffle on the raw words starting at word `pos`; returns the array."""
    a, n = list(a), len(a)
    for i in range(n - 1, n - 1 - (steps or n - 1), -1):
        m = mask(i)
        while True:
            v = int(W[pos]) & m
            pos += 1
            if v <= i:
                break
        a[i], a[v] = a[v], a[i]
    return a


# check against NumPy: skip 19,940 words, then shuffle 50 items
rs = np.random.RandomState(42)
rs.randint(0, 2**32, size=19940, dtype=np.uint32)
x = list(range(50))
rs.shuffle(x)
assert x == shuffle_words(range(50), 19940), "shuffle re-implementation differs from NumPy"

out = []
tested = hits = 0
columns = [c for c in rows[0] if c not in ("Row", "Consult_Time_sec")]
for c in columns:
    for scope, sl in (("all", slice(0, 380)), ("mild", slice(0, 190)), ("severe", slice(190, 380))):
        v = [r[c] for r in rows][sl]
        n, cats = len(v), sorted(set(v))
        if len(cats) == 1:
            continue
        counts = {k: v.count(k) for k in cats}
        perms = list(itertools.permutations(cats)) if len(cats) <= 4 else [tuple(cats), tuple(cats[::-1])]
        mm = mask(n - 1)
        acc = np.flatnonzero((W & mm) <= n - 1)           # words that end a rejection loop
        first = W[acc] & mm                                # j for the first swap, i = n-1
        for perm in perms:
            arr = [k for k in perm for _ in range(counts[k])]
            tested += 1
            for ci in np.flatnonzero(np.array(arr, dtype=object)[first] == v[-1]):
                lo = int(acc[ci - 1]) + 1 if ci > 0 else 0
                for s in range(lo, min(int(acc[ci]), LIMIT) + 1):
                    if shuffle_words(arr, s, 8)[n - 8:] == v[n - 8:] and shuffle_words(arr, s) == v:
                        hits += 1
                        out.append(f"HIT {c} {scope} order={perm} start word {s}")
out.append(f"{tested} (column, scope, build order) combinations tested at every start word 0-{LIMIT}; {hits} hits.")
(HERE / "screen").mkdir(exist_ok=True)
(HERE / "screen" / "shuffle_search.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out))
