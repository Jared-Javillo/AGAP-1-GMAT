"""Delivery of the live baseline against the AGAP-1 ring's LTAN (launch-plan study, 22 Oct 2026).
Same scoring as isl_range_sweep.py (validated against v2_latency.pl); 5000 km link, 61 deg access, Svalbard + Troll, 10 min allowance, first 7 days.
Runs: S1E61_o0/o40/o80 (LTAN 17:16, the baseline) and S1E61LT1800_o0/o40/o80, S1E61LT0600_o0, S1E61LT1030_o0 (this study)."""
import sys
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from isl_range_sweep import load, score, stat_line, cov02

CASES = [("17:16 (baseline)", ["S1E61_o0", "S1E61_o40", "S1E61_o80"]),
         ("18:00", ["S1E61LT1800_o0", "S1E61LT1800_o20", "S1E61LT1800_o80"]),   # o40 fails in GMAT's contact step (deterministic), o20 substituted
         ("06:00", ["S1E61LT0600_o0"]),
         ("10:30", ["S1E61LT1030_o0"])]
lines = []
emit = lambda s="": (print(s), lines.append(s))
emit("DELIVERY AGAINST THE AGAP-1 LTAN (three AGAP-1 satellites at 750 km, 120 deg apart; six EO satellites in two planes at LTAN 17:16 and 10:30; 5000 km link)")
emit("")
for label, tags in CASES:
    allT, nobs_all, un = [], 0, 0
    for tag in tags:
        case = load(tag)
        nobs, T, rem, rj, fw, u = score(case, 5000)
        emit(f"   LTAN {label:<17} {tag:<16} " + stat_line(nobs, T) + f" | unserved {u}")
        allT.append(T); nobs_all += nobs; un += u
    if len(tags) > 1:
        T = np.concatenate(allT)
        emit(f"   LTAN {label:<17} {'pooled':<16} " + stat_line(nobs_all, T) + f" | unserved {un}")
    emit("")
(HERE / "gmat_results_ltan.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("wrote analysis\\gmat_results_ltan.txt")
