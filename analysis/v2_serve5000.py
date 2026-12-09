"""Serve-any-partner configuration: 3 AI in a 750 km ring, 5000 km laser link. Which EO layout and which ground stations?
Approximate model (validated against GMAT elsewhere); finalists are confirmed in GMAT. Run: py v2_serve5000.py
"""
import sys
import numpy as np

import os
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v2_screen as S
import trail as T

L = S.L
elev = 55
EO = {
    "E3 one plane": S.EO3,
    "E6 one plane, even": [(L, 60 * k) for k in range(6)],
    "E6 two planes 17:16+10:30": [(L, 0), (L, 120), (L, 240), (10.5, 60), (10.5, 180), (10.5, 300)],
}
SETS = {
    "PH3+SVAL": S.SV,
    "PH3+SVAL+TROLL": S.SVT,
    "PH3+SVAL+INUVIK": S.SV + ["INUVIK"],
    "PH3+SVAL+DONGARA": S.SV + ["DONGARA"],
    "PH3+SVAL+TROLL+INUVIK": S.SVT + ["INUVIK"],
    "PH3+TROLL+INUVIK (no SVAL)": S.PH3 + ["TROLL", "INUVIK"],
    "PH3+INUVIK": S.PH3 + ["INUVIK"],
}
T.ISL_RNG = 5000.0
OFFS = (0, 40, 80)
print(f"3 AI at 750 km (120 deg apart), laser link 5000 km, access {elev} deg, 10 min allowance; worst over AI phase offsets {OFFS}")
print(f"{'EO layout':28s} {'stations':30s} {'obs':>4s} {'long gap':>8s} {'mean h':>7s} {'worst h':>8s} {'w/in 6h':>8s} {'w/in 30m':>9s} {'meets':>6s}")
for en, eo in EO.items():
    g = S.eo_geometry(eo, elev)
    geos = [S.ai_geometry([(750, L, o + 120 * k) for k in range(3)], eo, elev) for o in OFFS]
    for sn, st in SETS.items():
        ss = [S.summary(S.latency(geo, st)) for geo in geos]
        w = max(ss, key=lambda x: x["worst"])
        print(f"{en:28s} {sn:30s} {len(g['obs']):4d} {g['maxgap']:8.2f} {max(x['mean'] for x in ss):7.2f} {w['worst']:8.2f} {min(x['w6'] for x in ss):7.1f}% {min(x['w30'] for x in ss):8.1f}% {'YES' if all(S.meets(x) for x in ss) else 'no':>6s}")

print("\nSensitivity to the processing allowance (E6 two planes, 3 AI, 5000 km), worst over phase offsets:")
eo = EO["E6 two planes 17:16+10:30"]
geos = [S.ai_geometry([(750, L, o + 120 * k) for k in range(3)], eo, elev) for o in OFFS]
print(f"{'stations':30s} " + " ".join(f"{a:>4d}min mean/worst" for a in (5, 10, 20, 30)))
for sn in ("PH3+SVAL", "PH3+SVAL+TROLL", "PH3+SVAL+INUVIK", "PH3+SVAL+TROLL+INUVIK"):
    row = []
    for a in (300, 600, 1200, 1800):
        ss = [S.summary(S.latency(geo, SETS[sn], allow=a)) for geo in geos]
        row.append(f"{max(x['mean'] for x in ss):5.2f}/{max(x['worst'] for x in ss):5.2f} h")
    print(f"{sn:30s} " + " ".join(f"{r:>16s}" for r in row))
