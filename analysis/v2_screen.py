"""Baseline v2 screening: many EO and AI layouts, fast, approximate (J2 secular, no drag). NOT GMAT: finalists are confirmed in GMAT.
Latency follows the team's GMAT scoring (wps_latency_d600.pl): from the observation, wait for the first minute any AI satellite has a usable link
(<= 1500 km, line of sight clear of the Earth by 100 km), add the 10 min allowance, then wait for the next ground pass of the best linked AI satellite.
Run: py v2_screen.py validate    (compare with GMAT)   |   py v2_screen.py study
"""
import datetime as dt
import math
import os
import sys
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trail as T

jd0 = T.jd_of(dt.datetime(2028, 1, 1))
L = 17 + 16 / 60
SIM, OBSW = 10 * 86400, 7 * 86400
t5 = np.arange(0, SIM + 1, 5.0)
t30 = np.arange(0, SIM + 1, 30.0)
t60 = np.arange(0, SIM + 1, 60.0)
SSO_INC = {500: 97.401, 600: 97.787, 750: 98.393, 800: 98.602}
STN = {"QC": (14.650, 121.064), "ILOILO": (10.720, 122.562), "DAVAO": (7.070, 125.610), "SVALBARD": (78.2306, 15.3894),
       "TROLL": (-72.0, 2.53), "INUVIK": (68.4, -133.5), "DONGARA": (-29.05, 115.35)}
PH3 = ["QC", "ILOILO", "DAVAO"]


def make_eo(spec):
    return [T.Sat(500, SSO_INC[500], T.raan_for_ltan(jd0, ltan), ma) for ltan, ma in spec]


def inc_for(alt):
    if alt in SSO_INC:
        return SSO_INC[alt]
    a = T.RE + alt
    n = math.sqrt(T.MU / a ** 3)
    k = T.J2 * (T.RE / (a * (1 - 0.001 ** 2))) ** 2
    odot = math.radians(360 / 365.2421897) / 86400
    return math.degrees(math.acos(-odot / (1.5 * n * k)))


def make_ai(spec):
    return [T.Sat(alt, inc_for(alt), T.raan_for_ltan(jd0, ltan), ma) for alt, ltan, ma in spec]


_cache = {}


def eo_geometry(eo_spec, elev):
    key = ("eo", tuple(eo_spec), elev)
    if key in _cache:
        return _cache[key]
    eo = make_eo(eo_spec)
    obs, ivs = [], []
    for k, s in enumerate(eo):
        re = T.ecef_of(s.eci(t5), t5, jd0)
        for la, lo in T.TARGETS.values():
            m = T.elev_deg(re, T.geo(la, lo)) >= elev
            for a, b in T.intervals(m, t5):
                if a > 0 and b < SIM and b <= OBSW:
                    obs.append((b, k))
                    ivs.append((a, b))
    obs.sort()
    ivs.sort()
    u = []
    for a, b in ivs:
        if u and a <= u[-1][1] + 600:
            u[-1][1] = max(u[-1][1], b)
        else:
            u.append([a, b])
    gaps = [u[i + 1][0] - u[i][1] for i in range(len(u) - 1)]
    eci = [s.eci(t60) for s in eo]
    _cache[key] = dict(obs=obs, visits=len(u), maxgap=max(gaps) / 3600 if gaps else float("nan"), meangap=float(np.mean(gaps)) / 3600 if gaps else float("nan"), eci=eci)
    return _cache[key]


def ai_geometry(ai_spec, eo_spec, elev):
    ai = make_ai(ai_spec)
    g = eo_geometry(eo_spec, elev)
    ai_eci = [s.eci(t60) for s in ai]
    links = [[T.isl_mask(g["eci"][k], ai_eci[a])[0] for a in range(len(ai))] for k in range(len(g["eci"]))]
    stn = []
    for s in ai:
        re = T.ecef_of(s.eci(t30), t30, jd0)
        stn.append({n: T.elev_deg(re, T.geo(*STN[n])) >= 10.0 for n in STN})
    return dict(g=g, links=links, stn=stn, n_ai=len(ai))


def nextpass(p, t):
    for a, b in p:
        if a <= t <= b:
            return 0.0
        if a > t:
            return a - t
    return None


def latency(geo, stations, allow=600.0):
    passes = []
    for a in range(geo["n_ai"]):
        m = np.zeros(len(t30), bool)
        for n in stations:
            m |= geo["stn"][a][n]
        passes.append(T.intervals(m, t30))
    any_link = [np.any([geo["links"][k][a] for a in range(geo["n_ai"])], axis=0) for k in range(len(geo["links"]))]
    out = []
    for to, k in geo["g"]["obs"]:
        i0 = int(math.ceil(to / 60.0))
        nz = np.flatnonzero(any_link[k][i0:])
        if not len(nz):
            out.append(float("nan"))
            continue
        j = i0 + int(nz[0])
        t1 = t60[j]
        best = None
        for a in range(geo["n_ai"]):
            if geo["links"][k][a][j]:
                w = nextpass(passes[a], t1 + allow)
                if w is not None and (best is None or w + allow < best):
                    best = w + allow
        out.append(t1 - to + best if best is not None else float("nan"))
    return np.array(out) / 3600.0


def summary(lat):
    ok = lat[np.isfinite(lat)]
    n = len(lat)
    return dict(n=n, mean=float(ok.mean()) if len(ok) else float("nan"), worst=float(ok.max()) if len(ok) else float("nan"),
                w6=100.0 * float((ok <= 6).sum()) / n if n else 0.0, w3=100.0 * float((ok <= 3).sum()) / n if n else 0.0,
                w30=100.0 * float((ok <= 0.5).sum()) / n if n else 0.0)


def meets(s):
    return s["worst"] <= 6 and s["mean"] <= 3 and s["w6"] >= 99.99


EO3 = [(L, 0), (L, 120), (L, 240)]
SV = PH3 + ["SVALBARD"]
SVT = PH3 + ["SVALBARD", "TROLL"]


def validate():
    print("Validation against GMAT (3 EO, 45 deg, PhilSA + Svalbard, 10 min allowance). GMAT: ring6 2.42/4.50/100%, ACE 4.50/9.12/70.5%, hub 15.73/28.61/20.5%, trailing3 2.49/6.01/97.7%, ring6 PhilSA only 10.70/12.07")
    cases = {"ring6": [(750, L, 60 * k) for k in range(6)], "ring3 (120 deg)": [(750, L, 0), (750, L, 120), (750, L, 240)], "hub": [(750, L, 0)],
             "trailing3": [(500, L, 354), (500, L, 114), (500, L, 234)]}
    for name, ai in cases.items():
        geo = ai_geometry(ai, EO3, 45)
        s = summary(latency(geo, SV))
        print(f"  {name:18s} obs {s['n']:3d} mean {s['mean']:5.2f} worst {s['worst']:5.2f} within6h {s['w6']:5.1f}%")
    geo = ai_geometry(cases["ring6"], EO3, 45)
    s = summary(latency(geo, PH3))
    print(f"  {'ring6 PhilSA only':18s} obs {s['n']:3d} mean {s['mean']:5.2f} worst {s['worst']:5.2f} within6h {s['w6']:5.1f}%")


def study():
    elev = 55
    EO = {
        "E3 one plane": EO3,
        "E6 one plane, even": [(L, 60 * k) for k in range(6)],
        "E6 two planes 17:16+10:30": [(L, 0), (L, 120), (L, 240), (10.5, 60), (10.5, 180), (10.5, 300)],
        "E6 three close pairs": [(L, 0), (L, 12), (L, 120), (L, 132), (L, 240), (L, 252)],
    }

    def ai_layouts(eo_name):
        lay = {"hub (1 AI, 750 km)": lambda off: [(750, L, off)],
               "ring6 (v1, 750 km)": lambda off: [(750, L, off + 60 * k) for k in range(6)],
               "ring3 (3 AI, 750 km)": lambda off: [(750, L, off + 120 * k) for k in range(3)]}
        if eo_name == "E3 one plane":
            lay["trailing3 (3 AI beside EO, 500 km)"] = lambda off: [(500, L, 354), (500, L, 114), (500, L, 234)]
        if eo_name == "E3 one plane" or eo_name == "E6 one plane, even":
            pass
        if eo_name == "E6 three close pairs":
            lay["pair3 (1 AI between each EO pair, 500 km)"] = lambda off: [(500, L, 6), (500, L, 126), (500, L, 246)]
        if eo_name == "E6 two planes 17:16+10:30":
            lay["split 2+1 (750 km, two planes)"] = lambda off: [(750, L, off), (750, L, off + 180), (750, 10.5, off + 60)]
            lay["split 3+3 (6 AI, two planes)"] = lambda off: [(750, L, off + 120 * k) for k in range(3)] + [(750, 10.5, off + 60 + 120 * k) for k in range(3)]
        return lay

    print(f"\nScreening at access angle {elev} deg, 10 min allowance. 'offsets' = AI phase shifts against the EOs {{0,30,60,90}} deg (worst offset shown for mean and worst case).")
    hdr = f"{'EO layout':28s} {'AI layout':44s} {'stations':14s} {'obs':>4s} {'long gap':>8s} {'mean h':>7s} {'worst h':>8s} {'w/in 6h':>8s} {'meets':>6s}"
    print(hdr)
    for eo_name, eo_spec in EO.items():
        g = eo_geometry(eo_spec, elev)
        for ai_name, fn in ai_layouts(eo_name).items():
            fixed = "trailing" in ai_name or "pair3" in ai_name
            offs = [0] if fixed else [0, 30, 60, 90]
            geos = [ai_geometry(fn(o), eo_spec, elev) for o in offs]
            for st_name, st in (("PH3+SVAL", SV), ("PH3+SVAL+TROLL", SVT)):
                ss = [summary(latency(geo, st)) for geo in geos]
                worst = max(ss, key=lambda s: (s["worst"] if np.isfinite(s["worst"]) else 99))
                print(f"{eo_name:28s} {ai_name:44s} {st_name:14s} {g['obs'].__len__():4d} {g['maxgap']:8.2f} {worst['mean']:7.2f} {worst['worst']:8.2f} {worst['w6']:7.1f}% {'YES' if all(meets(s) for s in ss) else 'no':>6s}")


if __name__ == "__main__":
    {"validate": validate, "study": study, "extra": lambda: None, "planes3": lambda: None, "serve_any": lambda: None}[sys.argv[1] if len(sys.argv) > 1 else "validate"]()


def extra():
    elev = 55
    cfgs = [
        ("E3 + trailing3 (3 AI)", EO3, [(500, L, 354), (500, L, 114), (500, L, 234)]),
        ("E6 pairs + pair3 (3 AI)", [(L, 0), (L, 12), (L, 120), (L, 132), (L, 240), (L, 252)], [(500, L, 6), (500, L, 126), (500, L, 246)]),
        ("E6 even + 6 trailing AI", [(L, 60 * k) for k in range(6)], [(500, L, 60 * k - 6) for k in range(6)]),
        ("E6 two planes + 6 trailing AI", [(L, 0), (L, 120), (L, 240), (10.5, 60), (10.5, 180), (10.5, 300)],
         [(500, L, 354), (500, L, 114), (500, L, 234), (500, 10.5, 54), (500, 10.5, 174), (500, 10.5, 294)]),
    ]
    sets = {"PH3+SVAL": SV, "PH3+SVAL+TROLL": SVT, "PH3+SVAL+INUVIK": SV + ["INUVIK"], "PH3+SVAL+DONGARA": SV + ["DONGARA"],
            "PH3+SVAL+TROLL+INUVIK": SVT + ["INUVIK"], "PH3+TROLL+INUVIK (no Svalbard)": PH3 + ["TROLL", "INUVIK"], "PH3+TROLL": PH3 + ["TROLL"]}
    print(f"\nExtra screening at {elev} deg, 10 min allowance")
    print(f"{'configuration':32s} {'stations':34s} {'obs':>4s} {'long gap':>8s} {'mean h':>7s} {'worst h':>8s} {'w/in 6h':>8s} {'w/in 30m':>9s} {'meets':>6s}")
    for name, eo_spec, ai_spec in cfgs:
        geo = ai_geometry(ai_spec, eo_spec, elev)
        g = geo["g"]
        for sn, st in sets.items():
            s = summary(latency(geo, st))
            print(f"{name:32s} {sn:34s} {len(g['obs']):4d} {g['maxgap']:8.2f} {s['mean']:7.2f} {s['worst']:8.2f} {s['w6']:7.1f}% {s['w30']:8.1f}% {'YES' if meets(s) else 'no':>6s}")


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "extra":
    extra()


def planes3():
    """3 AI between 3 EO pairs, with the pairs split across two planes: search the pair phasing and the second plane's local time."""
    elev = 55
    rows = []
    for ltan2 in (6.0, 9.0, 10.5, 12.0, 13.5, 15.0, 19.5, 21.0, 22.5):
        for m1 in (0, 60, 120):
            for m2 in (0, 45, 90, 135, 180, 225, 270, 315):
                eo = [(L, m1), (L, m1 + 12), (L, m1 + 180), (L, m1 + 192), (ltan2, m2), (ltan2, m2 + 12)]
                g = eo_geometry(eo, elev)
                rows.append((g["maxgap"], -len(g["obs"]), ltan2, m1, m2, len(g["obs"]), g["meangap"]))
    rows.sort()
    print("\nBest two-plane layouts for 3 pairs (2 pairs in the 17:16 plane 180 deg apart + 1 pair in a second plane), by longest gap at 55 deg:")
    print(f"{'rank':>4s} {'LTAN2':>6s} {'m1':>4s} {'m2':>4s} {'obs':>4s} {'long gap h':>10s} {'mean gap h':>10s}")
    for i, r in enumerate(rows[:8], 1):
        print(f"{i:4d} {r[2]:6.1f} {r[3]:4d} {r[4]:4d} {r[5]:4d} {r[0]:10.2f} {r[6]:10.2f}")
    best = rows[0]
    _, _, ltan2, m1, m2, _, _ = best
    eo = [(L, m1), (L, m1 + 12), (L, m1 + 180), (L, m1 + 192), (ltan2, m2), (ltan2, m2 + 12)]
    ai = [(500, L, m1 + 6), (500, L, m1 + 186), (500, ltan2, m2 + 6)]
    geo = ai_geometry(ai, eo, elev)
    print(f"\nBest layout: EO pairs at (17:16: {m1}, {m1 + 180}; {ltan2}: {m2}), 3 AI at 500 km between the pairs. Delivery:")
    for sn, st in (("PH3+SVAL", SV), ("PH3+SVAL+TROLL", SVT), ("PH3+SVAL+DONGARA", SV + ["DONGARA"]), ("PH3+SVAL+TROLL+DONGARA", SVT + ["DONGARA"])):
        s = summary(latency(geo, st))
        print(f"  {sn:26s} obs {s['n']:3d} mean {s['mean']:5.2f} worst {s['worst']:5.2f} within6h {s['w6']:5.1f}% within30m {s['w30']:5.1f}% meets {'YES' if meets(s) else 'no'}")


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "planes3":
    planes3()


def serve_any():
    """Keep 'serve any partner' (AI not tied to an EO): 3 AI in a ring, what can help? 3 EO one plane, 55 deg, PH3+SVAL+TROLL."""
    elev = 55
    print("\nServe-any-partner options (3 EO, one plane, 55 deg, PH3+SVAL+TROLL, 10 min allowance). Worst of AI phase offsets 0/30/60/90.")
    print(f"{'option':54s} {'mean h':>7s} {'worst h':>8s} {'w/in 6h':>8s} {'meets':>6s}")

    def run(label, ai_fn, rng=1500.0, stations=SVT):
        T.ISL_RNG = rng
        ss = []
        for off in (0, 30, 60, 90):
            geo = ai_geometry(ai_fn(off), EO3, elev)
            ss.append(summary(latency(geo, stations)))
        w = max(ss, key=lambda x: x["worst"])
        print(f"{label:54s} {w['mean']:7.2f} {w['worst']:8.2f} {w['w6']:7.1f}% {'YES' if all(meets(x) for x in ss) else 'no':>6s}")
        T.ISL_RNG = 1500.0

    ring = lambda n, alt: (lambda off: [(alt, L, off + 360.0 / n * k) for k in range(n)])
    print("-- number of AI satellites (750 km ring, 1500 km link)")
    for n in (3, 4, 5, 6):
        run(f"{n} AI, 750 km, 1500 km link", ring(n, 750))
    print("-- 3 AI, 750 km ring, longer laser link")
    for r in (1500, 2500, 3500, 5000):
        run(f"3 AI, 750 km, {r} km link", ring(3, 750), rng=float(r))
    print("-- 3 AI ring, other altitudes (1500 km link)")
    for alt in (600, 750, 900, 1000, 1200):
        run(f"3 AI, {alt} km, 1500 km link", ring(3, alt))
    print("-- 3 AI, 750 km, with Svalbard only / with the longest link and all stations")
    run("3 AI, 750 km, 1500 km link, PH3+SVAL only", ring(3, 750), stations=SV)
    run("3 AI, 750 km, 5000 km link, PH3+SVAL+TROLL+DONGARA", ring(3, 750), rng=5000.0, stations=SVT + ["DONGARA"])


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "serve_any":
    serve_any()
