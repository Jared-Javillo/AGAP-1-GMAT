"""How often can N EO satellites image the three WPS points? Approximate model (J2 secular, no drag), NOT GMAT.
Validated first against the GMAT three-partner counts (44 observations at 45 deg, 34 at 55 deg, 25 at 60 deg in 7 days).
Run: py eo_count_coverage.py
"""
import datetime as dt
import sys
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import trail as T

jd0 = T.jd_of(dt.datetime(2028, 1, 1))
raan_main = T.raan_for_ltan(jd0)                      # LTAN 17:16
t = np.arange(0, 7 * 86400 + 1, 10.0)


def eo_set(spec):
    """spec: list of (LTAN hours, mean anomaly deg)"""
    return [T.Sat(500, 97.40, T.raan_for_ltan(jd0, ltan), ma) for ltan, ma in spec]


def access(sats, elev):
    obs = 0
    ivs = []
    for s in sats:
        re = T.ecef_of(s.eci(t), t, jd0)
        for la, lo in T.TARGETS.values():
            m = T.elev_deg(re, T.geo(la, lo)) >= elev
            for a, b in T.intervals(m, t):
                if a > 0 and b < t[-1]:
                    ivs.append((a, b))
                    obs += 1
    ivs.sort()
    u = []
    for a, b in ivs:
        if u and a <= u[-1][1] + 600:           # accesses within 10 min are one visit
            u[-1][1] = max(u[-1][1], b)
        else:
            u.append([a, b])
    gaps = [u[i + 1][0] - u[i][1] for i in range(len(u) - 1)]
    return obs, len(u), (max(gaps) / 3600 if gaps else float("nan")), (np.mean(gaps) / 3600 if gaps else float("nan"))


L = 17 + 16 / 60
sets = {
    "3 EO, one plane (baseline)": [(L, 0), (L, 120), (L, 240)],
    "4 EO, one plane (90 deg)": [(L, 0), (L, 90), (L, 180), (L, 270)],
    "6 EO, one plane (60 deg)": [(L, 60 * k) for k in range(6)],
    "9 EO, one plane (40 deg)": [(L, 40 * k) for k in range(9)],
    "3+3 EO, two planes (LTAN 17:16 and 10:30)": [(L, 0), (L, 120), (L, 240), (10.5, 60), (10.5, 180), (10.5, 300)],
    "3+3 EO, two planes (LTAN 17:16 and 13:30)": [(L, 0), (L, 120), (L, 240), (13.5, 60), (13.5, 180), (13.5, 300)],
    "3+3 EO, two planes (LTAN 17:16 and 22:30)": [(L, 0), (L, 120), (L, 240), (22.5, 60), (22.5, 180), (22.5, 300)],
}
for elev in (45, 55, 60):
    print(f"\n=== access angle {elev} deg (7 days) ===")
    print(f"{'set':46s} {'observations':>12s} {'visits':>7s} {'longest gap h':>14s} {'mean gap h':>11s}")
    for name, spec in sets.items():
        o, v, g, mg = access(eo_set(spec), elev)
        print(f"{name:46s} {o:12d} {v:7d} {g:14.2f} {mg:11.2f}")
