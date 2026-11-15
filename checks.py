"""Consistency checks on S1 File (s1_file.csv) against the paper's own tables and text.
None of these needs a random-number generator. Run: python checks.py"""

import csv
import math
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "s1_file.csv", encoding="utf-8")))
col = lambda c, sel=None: np.array([float(r[c]) for r in rows if sel is None or sel(r)])
mild = lambda r: r["Scenario"] == "Mild NVP"
sev = lambda r: r["Scenario"] == "Severe NVP"
sold = lambda r: r["Sold_Medicine"] == "1"
sold_m = lambda r: sold(r) and mild(r)
sold_s = lambda r: sold(r) and sev(r)
q = lambda a: np.percentile(a, [25, 75])


def chi(c, sel=None, correction=False):
    rs_ = [r for r in rows if sel is None or sel(r)]
    t = np.array([[sum(1 for r in rs_ if r["Scenario"] == s and r[c] == v) for v in "01"]
                  for s in ("Mild NVP", "Severe NVP")])
    return stats.chi2_contingency(t, correction=correction)[1]


print("1. Consult_Time_sec")
t = col("Consult_Time_sec")
print(f"   n={len(t):.0f}, min={t.min():.0f}, max={t.max():.0f}, mean={t.mean():.2f}, sd={t.std(ddof=1):.2f}, "
      f"median={np.median(t):.0f}, IQR={q(t)[0]:.0f}-{q(t)[1]:.0f}")
tm, ts = col("Consult_Time_sec", mild), col("Consult_Time_sec", sev)
print(f"   Mild NVP rows (n={len(tm)}): mean {tm.mean():.1f}, median {np.median(tm):.1f}; "
      f"Severe NVP rows (n={len(ts)}): mean {ts.mean():.1f}, median {np.median(ts):.1f}; "
      f"Mann-Whitney p = {stats.mannwhitneyu(tm, ts).pvalue:.3f}")
print(f"   values equal to 30 (the minimum): {int((t == 30).sum())}; next smallest value: {int(np.sort(t)[2])}")

print("\n2. Table 3 'Average Dispensing Time (Median, IQR)' against the sheet (rows with Sold_Medicine = 1)")
a, b, allv = col("Consult_Time_sec", sold_m), col("Consult_Time_sec", sold_s), col("Consult_Time_sec", sold)
fmt = lambda v: f"{np.median(v):.2f} ({q(v)[0]:.2f}-{q(v)[1]:.2f})"
print(f"   paper : Scenario 1 105s (75-140s) | Scenario 2 80s (55-110s) | Overall 95s (65-130s) | p = 0.012")
print(f"   sheet : Scenario 1 {fmt(a)} (n={len(a)}) | Scenario 2 {fmt(b)} (n={len(b)}) | "
      f"Overall {fmt(allv)} (n={len(allv)}) | Mann-Whitney p = {stats.mannwhitneyu(a, b).pvalue:.3f}")

print("\n3. Counts in Tables 1 and 2 against the sheet (Scenario 1 / Scenario 2 / overall)")
T12 = [("Asked_PregnancyStatus", 150, 141, 291, "0.315"), ("Asked_Age", 141, 133, 274, "0.401"),
       ("Asked_Timing", 119, 96, 215, "0.045"), ("Asked_Duration", 125, 102, 227, "0.023"),
       ("Asked_Triggers", 52, 46, 98, "0.528"), ("Asked_AssocSymptoms", 50, 58, 108, "0.399"),
       ("Asked_Medications", 90, 75, 165, "0.144"), ("Asked_PreviousTreatments", 81, 60, 141, "0.048"),
       ("Asked_Allergies", 68, 60, 128, "0.431"), ("Sold_Medicine", 172, 82, 254, "<0.001"),
       ("Referred_Physician", 8, 108, 116, "<0.001"), ("NonPharma_Advice", 116, 35, 151, "<0.001")]
nmatch = 0
for c, p1, p2, po, pp in T12:
    s1, s2 = int(col(c, mild).sum()), int(col(c, sev).sum())
    nmatch += (s1, s2, s1 + s2) == (p1, p2, po)
    print(f"   {c:26s} paper {p1:3d}/{p2:3d}/{po:3d}  sheet {s1:3d}/{s2:3d}/{s1 + s2:3d}   "
          f"p printed {pp:>6s}; chi-square from the counts: {chi(c):.3f} (continuity-corrected {chi(c, None, True):.3f})")
print(f"   {nmatch} of {len(T12)} rows have all three counts equal to the sheet's")

print("\n4. Table 3 counts (rows with Sold_Medicine = 1) against the sheet")
T3 = [("Counsel_Adherence", 155, 66, 221), ("Counsel_Dose", 165, 77, 242), ("Counsel_Frequency", 147, 68, 215),
      ("Counsel_SideEffects", 52, 24, 76), ("Counsel_Precautions", 27, 12, 39)]
for c, p1, p2, po in T3:
    s1, s2 = int(col(c, sold_m).sum()), int(col(c, sold_s).sum())
    print(f"   {c:22s} paper {p1:3d}/{p2:3d}/{po:3d}  sheet {s1:3d}/{s2:3d}/{s1 + s2:3d}")
print("   Counsel_* equal to 1 in rows where no medicine was sold (Sold_Medicine = 0):")
for c, *_ in T3:
    print(f"   {c:22s} {int(col(c, lambda r: not sold(r)).sum())} of {int(sum(1 for r in rows if not sold(r)))}")

print("\n5. Table 4 (satisfaction ratings 1-5) against the sheet")
T4 = {"Sat_Overall": ([3, 9, 31, 98, 49], [11, 22, 48, 76, 33]),
      "Sat_Usefulness": ([5, 11, 35, 102, 37], [14, 25, 59, 65, 27]),
      "Sat_TimeWorth": ([6, 15, 40, 95, 34], [12, 28, 55, 71, 24]),
      "Sat_Insight_Meds": ([10, 28, 55, 75, 22], [31, 45, 71, 35, 8]),
      "Sat_Solution": ([7, 15, 33, 99, 36], [25, 48, 44, 51, 22]),
      "Sat_Insight_NVP": ([9, 20, 49, 88, 24], [22, 39, 65, 51, 13])}
for c, (p1, p2) in T4.items():
    s1 = [int((col(c, mild) == k).sum()) for k in range(1, 6)]
    s2 = [int((col(c, sev) == k).sum()) for k in range(1, 6)]
    print(f"   {c:17s} S1 paper {p1} sheet {s1} | S2 paper {p2} sheet {s2}")
    print(f"   {'':17s} paper (4+5) {p1[3] + p1[4]}/{p2[3] + p2[4]}  sheet (4+5) {s1[3] + s1[4]}/{s2[3] + s2[4]}; "
          f"paper (1+2+3) {sum(p1[:3])}/{sum(p2[:3])}  sheet (1+2+3) {sum(s1[:3])}/{sum(s2[:3])}; "
          f"sheet |n4-n5| = {abs(s1[3] - s1[4])}/{abs(s2[3] - s2[4])}, paper |n4-n5| = {abs(p1[3] - p1[4])}/{abs(p2[3] - p2[4])}")

print("\n6. Text percentages against the sheet")
n = len(rows)
print(f"   female: paper 65.8%, sheet {100 * sum(r['Gender'] == 'Female' for r in rows) / n:.1f}%")
print(f"   no maternal training: paper 81.6%, sheet {100 * sum(r['Maternal_Training'] == 'No' for r in rows) / n:.1f}%")
print(f"   independent pharmacies: paper 53.2%, sheet {100 * sum(r['Pharmacy_Type'] == 'Independent' for r in rows) / n:.1f}%")
print(f"   Sat_Overall large or very large: text 73.7%, Table 4 67.4%, sheet {100 * (col('Sat_Overall') >= 4).sum() / n:.1f}%")
print(f"   Sat_Usefulness large or very large: text 72.4%, Table 4 60.8%, sheet {100 * (col('Sat_Usefulness') >= 4).sum() / n:.1f}%")

print("\n7. Is any other column a linear image of the seed-42 normal stream? (sliding correlation, offsets 0-39,999)")
from scipy.signal import fftconvolve
z = np.random.RandomState(42).standard_normal(40000 + 380)
cs, cs2 = np.cumsum(np.r_[0, z]), np.cumsum(np.r_[0, z * z])
zm = (cs[380:] - cs[:-380]) / 380
zs = np.sqrt((cs2[380:] - cs2[:-380]) / 380 - zm ** 2)
best = {}
for c in rows[0]:
    if c == "Row":
        continue
    vals = [r[c] for r in rows]
    try:
        y = np.array([float(v) for v in vals])
    except ValueError:
        cats = sorted(set(vals))
        y = np.array([cats.index(v) for v in vals], dtype=float)
    if y.std() == 0:
        continue
    y = (y - y.mean()) / y.std()
    r = fftconvolve(z, y[::-1], mode="valid") / 380 / zs
    k = int(np.argmax(np.abs(r[:40000])))
    best[c] = (k, r[k])
others = {c: v for c, v in best.items() if c != "Consult_Time_sec"}
print(f"   Consult_Time_sec: best offset {best['Consult_Time_sec'][0]}, r = {best['Consult_Time_sec'][1]:.3f}")
print(f"   the other {len(others)} columns: largest |r| = {max(abs(v[1]) for v in others.values()):.3f}")

print("\n8. Table 5 (logistic regression)")
print("   The sheet has no 'appropriate practice' column, so Table 5 cannot be recomputed from it.")
