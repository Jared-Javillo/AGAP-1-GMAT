"""Score the ground station study (runs GSS_o0, GSS_o40, GSS_o80 from make_gs_study.py) for many station sets.
Delivery uses v2_latency.pl (10 min allowance, first 7 days, 51 observations per phasing); the three phasings have equal observation
counts, so the pooled mean is the mean of the three means, the pooled worst case is the largest, and the shares are averaged.
Contact time is the union of contact intervals per AGAP-1 satellite over the first 7 days, averaged over the three satellites and phasings."""
import re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "gmat_scripts" / "06_Baseline_v2" / "v2_latency.pl"
import os
OUT = Path(os.environ.get("GMAT_OUTPUT", ROOT / "output"))   # folder holding the GMAT report files
PERL = os.environ.get("PERL", r"C:\Program Files\Git\usr\bin\perl.exe")
PH = ["GSS_o0", "GSS_o40", "GSS_o80"]
PH3 = ["QC", "ILOILO", "DAVAO"]
SETS = [
    ("PhilSA only", []), ("+ Svalbard", ["SVALBARD"]), ("+ Svalbard + Troll (baseline)", ["SVALBARD", "TROLL"]),
    ("+ Svalbard + Inuvik", ["SVALBARD", "INUVIK"]), ("+ Svalbard + Tromso", ["SVALBARD", "TROMSO"]),
    ("+ Svalbard + Kiruna", ["SVALBARD", "KIRUNA"]), ("+ Svalbard + Fairbanks", ["SVALBARD", "FAIRBANKS"]),
    ("+ Svalbard + Punta Arenas", ["SVALBARD", "PUNTA"]), ("+ Svalbard + Troll + Fairbanks", ["SVALBARD", "TROLL", "FAIRBANKS"]),
    ("+ Svalbard + Troll + Inuvik", ["SVALBARD", "TROLL", "INUVIK"]), ("+ Troll + Fairbanks", ["TROLL", "FAIRBANKS"]),
    ("+ Troll + Tromso", ["TROLL", "TROMSO"]), ("+ Troll + Kiruna", ["TROLL", "KIRUNA"]), ("+ Troll + Inuvik", ["TROLL", "INUVIK"]),
    ("+ Tromso", ["TROMSO"]), ("+ Kiruna", ["KIRUNA"]), ("+ Fairbanks", ["FAIRBANKS"]), ("+ Inuvik", ["INUVIK"]),
    ("+ Troll", ["TROLL"]), ("+ Punta Arenas", ["PUNTA"]),
]
pat = re.compile(r"mean\s+([\d.]+) h med\s+([\d.]+) h max\s+([\d.]+) h \| <=30m\s+([\d.]+)% <=1h\s+([\d.]+)% <=3h\s+([\d.]+)% <=6h\s+([\d.]+)%")
def score(tag, names):
    r = subprocess.run([PERL, str(SCRIPT), str(OUT), tag, "3", "6", "600", ",".join("GS_" + n for n in PH3 + names)], capture_output=True, text=True)
    m = pat.search(r.stdout)
    if not m: return None
    return [float(x) for x in m.groups()]
def ts(d, hms):
    h, mi, s = hms.split(":"); return (int(d) - 1) * 86400 + int(h) * 3600 + int(mi) * 60 + float(s)
def contacts(tag, sat):
    iv = {}; obs = None
    for l in (OUT / f"{tag}_Contacts_{sat}.txt").read_text(errors="replace").replace("\r", "").split("\n"):
        m = re.match(r"Observer: (\S+)", l)
        if m: obs = m.group(1)[3:]; iv.setdefault(obs, []); continue
        m = re.match(r"(\d\d) \w\w\w \d\d\d\d (\S+)\s+(\d\d) \w\w\w \d\d\d\d (\S+)", l)
        if m and obs:
            a, b = ts(m.group(1), m.group(2)), ts(m.group(3), m.group(4))
            if a < 7 * 86400: iv[obs].append((a, min(b, 7 * 86400)))
    return iv
def union(lists):
    s = sorted(x for l in lists for x in l); tot = 0; cur = None
    for a, b in s:
        if cur is None: cur = [a, b]
        elif a <= cur[1]: cur[1] = max(cur[1], b)
        else: tot += cur[1] - cur[0]; cur = [a, b]
    if cur: tot += cur[1] - cur[0]
    return tot
lines = ["Ground station study: live baseline (3 AGAP-1 at 750 km, 6 EO in two planes, 61 deg access, 5000 km link, 10 min allowance), first 7 days,",
         "three ring phasings pooled (153 observations). Stations are added to the three PhilSA stations (QC, Iloilo, Davao). Coordinates approximate; service availability not checked.", "",
         f"{'station set':36s} {'mean h':>7s} {'worst h':>8s} {'<=30m':>6s} {'<=1h':>6s} {'<=6h':>6s} | per-phasing mean h (o0, o40, o80)"]
rows = []
for name, extra in SETS:
    res = [score(t, extra) for t in PH]
    if any(r is None for r in res): lines.append(f"{name:36s} scoring failed"); continue
    mean = sum(r[0] for r in res) / 3; worst = max(r[2] for r in res)
    s30 = sum(r[3] for r in res) / 3; s1 = sum(r[4] for r in res) / 3; s6 = sum(r[6] for r in res) / 3
    rows.append((name, mean, worst, s30, s1, s6))
    lines.append(f"{name:36s} {mean:7.2f} {worst:8.2f} {s30:5.1f}% {s1:5.1f}% {s6:5.1f}% | {res[0][0]:.2f}, {res[1][0]:.2f}, {res[2][0]:.2f}")
    print(lines[-1], flush=True)
lines += ["", "Contact time per site, hours a day per AGAP-1 satellite (first 7 days, mean of 3 satellites and 3 phasings), and the union with the PhilSA stations", ""]
sites = ["QC", "ILOILO", "DAVAO", "SVALBARD", "TROLL", "INUVIK", "TROMSO", "KIRUNA", "FAIRBANKS", "PUNTA", "DONGARA"]
tot = {s: 0.0 for s in sites}; un = {nm: 0.0 for nm, _ in SETS}
for tag in PH:
    for sat in "ABC":
        iv = contacts(tag, sat)
        for s in sites: tot[s] += union([iv.get(s, [])]) / 3600 / 7 / 9
        for nm, extra in SETS: un[nm] += union([iv.get(s, []) for s in PH3 + extra]) / 3600 / 7 / 9
for s in sites: lines.append(f"  {s:10s} {tot[s]:5.2f} h/day")
lines += ["", "Distinct contact time of each station set, h/day per satellite", ""]
for nm, _ in SETS: lines.append(f"  {nm:36s} {un[nm]:5.2f} h/day")
Path(ROOT / "analysis" / "gmat_results_ground_station_study.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("written")
