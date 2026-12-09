"""ISL range sweep for the live baseline (3 AGAP-1 at 750 km, 6 EO in two planes, 61 deg access, Svalbard + Troll, 10 min allowance).

Method: the propagation does not depend on the ISL range, and GMAT's EO_Access report stores the range of every AI x EO pair each minute
plus a usable flag computed for the run's maxIslRange. A smaller range is therefore the same data with usable = usable_in_run and range <= R.
The scoring below replicates gmat_scripts\\06_Baseline_v2\\v2_latency.pl line for line; validate() checks it
against the Perl output. Extra outputs the Perl scorer does not give: unserved observations, link-window lengths, COV-02 wait, ranges used.

usage: py isl_range_sweep.py            (validation, then sweep; writes gmat_results_isl_range.txt)
"""
import sys
import re
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
import os
OUT = Path(os.environ.get("GMAT_OUTPUT", Path(__file__).resolve().parents[1] / "output"))   # folder holding the GMAT report files
HERE = Path(__file__).parent
NAI, NEO, ALLOW = 3, 6, 600
STATIONS = {"GS_QC", "GS_ILOILO", "GS_DAVAO", "GS_SVALBARD", "GS_TROLL"}
RANGES = [1500, 2000, 2500, 3000, 3500, 4000, 4500, 5000]
PHASES = ["o0", "o40", "o80"]


def ts(d, hms):
    h, mi, s = hms.split(":")
    return (int(d) - 1) * 86400 + int(h) * 3600 + int(mi) * 60 + float(s)


PASS_RE = re.compile(r"^(\d\d) \w\w\w \d\d\d\d (\S+)\s+(\d\d) \w\w\w \d\d\d\d (\S+)")


def passes(file):
    obs, out = "", []
    for line in open(file, encoding="utf-8", errors="replace"):
        m = re.match(r"^Observer: (\S+)", line)
        if m:
            obs = m.group(1)
            continue
        m = PASS_RE.match(line)
        if m and obs in STATIONS:
            out.append((ts(m.group(1), m.group(2)), ts(m.group(3), m.group(4))))
    return sorted(out)


def nextpass(p, t):
    for a, b in p:
        if a <= t <= b:
            return 0.0
        if a > t:
            return a - t
    return None


def load(tag):
    M = NAI * NEO
    rows = []
    with open(OUT / f"{tag}_EO_Access.txt", encoding="utf-8", errors="replace") as f:
        next(f)
        for line in f:
            x = line.split()
            if len(x) > 1 + M + M:
                rows.append([float(v) for v in x[: 1 + 2 * M]])
    a = np.array(rows)
    t = a[:, 0] * 86400
    rng = a[:, 1:1 + M].reshape(-1, NAI, NEO)
    use = a[:, 1 + M:1 + 2 * M].reshape(-1, NAI, NEO) == 1
    obs = []
    for k in range(NEO):
        ob = []
        for line in open(OUT / f"{tag}_Observations_EO{k + 1}.txt", encoding="utf-8", errors="replace"):
            m = PASS_RE.match(line)
            if m:
                e = ts(m.group(3), m.group(4))
                if e < 7 * 86400:
                    ob.append(e)
        obs.append(ob)
    P = [passes(OUT / f"{tag}_Contacts_{chr(65 + n)}.txt") for n in range(NAI)]
    return dict(t=t, rng=rng, use=use, obs=obs, P=P)


def runs(flags):
    """lengths (in samples) of consecutive True runs"""
    out, c = [], 0
    for v in flags:
        if v:
            c += 1
        elif c:
            out.append(c)
            c = 0
    if c:
        out.append(c)
    return out


def score(case, R):
    t, rng, P = case["t"], case["rng"], case["P"]
    use = case["use"] & (rng <= R)
    anyuse = use.any(axis=1)          # per time, per EO: any AI linked
    N = len(t)
    nobs, T, rem, rngj, firstwait, unserved = 0, [], [], [], [], 0
    for k in range(NEO):
        for to in case["obs"][k]:
            nobs += 1
            i = max(int(to / 60) - 1, 0)
            while i < N and t[i] < to:
                i += 1
            idx = np.nonzero(anyuse[i:, k])[0]
            if len(idx) == 0:
                unserved += 1
                continue
            j = i + idx[0]
            t1 = t[j]
            best, bn = None, None
            for n in range(NAI):
                if not use[j, n, k]:
                    continue
                w = nextpass(P[n], t1 + ALLOW)
                if w is None:
                    continue
                w += ALLOW
                if best is None or w < best:
                    best, bn = w, n
            if best is None:
                unserved += 1
                continue
            T.append(t1 - to + best)
            firstwait.append(t1 - to)
            c = 0
            while j + c < N and use[j + c, bn, k]:
                c += 1
            rem.append(c * 60.0)
            rngj.append(rng[j, bn, k])
    return nobs, np.array(T), np.array(rem), np.array(rngj), np.array(firstwait), unserved


def stat_line(nobs, T):
    if len(T) == 0:
        return f"obs {nobs:3d} served   0"
    v = np.sort(T)
    f = lambda s: 100.0 * np.mean(v <= s)
    return (f"obs {nobs:3d} served {len(v):3d} | mean {v.mean() / 3600:5.2f} h max {v[-1] / 3600:5.2f} h | "
            f"<=30m {f(1800):5.1f}% <=1h {f(3600):5.1f}% <=3h {f(10800):5.1f}% <=6h {f(21600):5.1f}%")


def cov02(case, R):
    """mean wait (h) until any AI has a usable link to a given EO satellite, averaged over all times and EO satellites"""
    t = case["t"]
    anyuse = (case["use"] & (case["rng"] <= R)).any(axis=1)
    waits = []
    for k in range(NEO):
        a = anyuse[:, k]
        nxt = np.full(len(t), np.nan)
        last = np.nan
        for q in range(len(t) - 1, -1, -1):
            if a[q]:
                last = t[q]
            nxt[q] = last - t[q] if not np.isnan(last) else np.nan
        waits.append(nxt[: 7 * 1440])        # first 7 days, so the 10-day end does not truncate
    w = np.concatenate(waits)
    w = w[~np.isnan(w)]
    return w.mean() / 3600, np.percentile(w, 95) / 3600, w.max() / 3600


def validate(cases):
    import subprocess
    perl = r"C:\Program Files\Git\usr\bin\perl.exe"
    script = str(Path(__file__).resolve().parents[1] / "gmat_scripts" / "06_Baseline_v2" / "v2_latency.pl")
    ok = True
    print("VALIDATION against v2_latency.pl at 5000 km (Svalbard + Troll, 600 s)")
    for ph in PHASES:
        tag = f"S1E61_{ph}"
        p = subprocess.run([perl, script, str(OUT), tag, "3", "6", "600", "GS_QC,GS_ILOILO,GS_DAVAO,GS_SVALBARD,GS_TROLL"],
                           capture_output=True, text=True).stdout.strip()
        nobs, T, *_ = score(cases[tag], 5000)
        mine = stat_line(nobs, T)
        pm = re.search(r"obs\s+(\d+)\s+n=\s*(\d+) mean\s+([\d.]+) h med\s+[\d.]+ h max\s+([\d.]+) h", p)
        mm = re.search(r"obs\s+(\d+) served\s+(\d+) \| mean\s+([\d.]+) h max\s+([\d.]+) h", mine)
        same = pm and mm and pm.groups() == mm.groups()
        ok &= bool(same)
        print(f"  {tag:10} perl: obs {pm.group(1)} n={pm.group(2)} mean {pm.group(3)} max {pm.group(4)} | python: obs {mm.group(1)} n={mm.group(2)} mean {mm.group(3)} max {mm.group(4)} -> {'MATCH' if same else 'DIFFERENT'}")
    return ok


if __name__ == "__main__":
    cases = {f"S1E61_{ph}": load(f"S1E61_{ph}") for ph in PHASES}
    cases["S1E61LOS_o0"] = load("S1E61LOS_o0")
    if not validate(cases):
        sys.exit("validation failed, stopping")
    lines = []
    emit = lambda s="": (print(s), lines.append(s))
    emit("ISL range sweep, live baseline: 3 AI ring at 750 km, 6 EO in two planes, 61 deg access, Svalbard + Troll + PhilSA stations, 10 min allowance, first 7 days.")
    emit("Computed from the GMAT EO_Access reports (usable = in-run usable and range <= R); scoring replicates v2_latency.pl (validated above).")
    emit("")
    emit("A. Line-of-sight limit (GMAT run S1E61LOS_o0, link range unlimited): longest usable range and time share by range")
    c = cases["S1E61LOS_o0"]
    r = c["rng"][c["use"]]
    emit(f"   longest usable link {r.max():.0f} km; shares of usable link-minutes: " + ", ".join(
        f"{lo}-{hi} km {100 * np.mean((r > lo) & (r <= hi)):.1f}%" for lo, hi in [(0, 1500), (1500, 2500), (2500, 3500), (3500, 4500), (4500, 5000), (5000, 9000)]))
    emit("   (an unlimited-range link would use more than 5000 km for " + f"{100 * np.mean(r > 5000):.1f}% of usable link-minutes)")
    for tag in ["S1E61_o0", "S1E61LOS_o0"]:
        nobs, T, rem, rj, fw, un = score(cases[tag], 9000 if "LOS" in tag else 5000)
        emit(f"   {tag:12} " + stat_line(nobs, T))
    emit("")
    emit("B. Delivery versus ISL range (per ring phasing and all three together)")
    emit("   RSP-04: every observation within 6 h and mean <= 3 h.  RSP-05 goal: >= 10% within 30 min.  COV-02: mean wait to ISL range <= 1 h.")
    emit(f"   {'range':>6} {'phase':>5}  stats")
    summary = {}
    for R in RANGES:
        allT, allobs, allun = [], 0, 0
        for ph in PHASES:
            nobs, T, rem, rj, fw, un = score(cases[f"S1E61_{ph}"], R)
            emit(f"   {R:>6} {ph:>5}  " + stat_line(nobs, T) + f" | unserved {un}")
            allT.append(T); allobs += nobs; allun += un
        T = np.concatenate(allT)
        summary[R] = (allobs, allun, T)
        emit(f"   {R:>6} {'all':>5}  " + stat_line(allobs, T) + f" | unserved {allun}")
    emit("")
    emit("C. Summary against the requirements (three phasings pooled)")
    emit(f"   {'range':>6} {'served':>8} {'worst h':>8} {'mean h':>7} {'<=30m':>7} {'COV-02 mean wait h':>20} {'RSP-04':>7}")
    for R in RANGES:
        nobs, un, T = summary[R]
        w = [cov02(cases[f"S1E61_{ph}"], R)[0] for ph in PHASES]
        ok4 = (un == 0) and len(T) and T.max() <= 21600 and T.mean() <= 10800
        emit(f"   {R:>6} {len(T):>3}/{nobs:<4} {T.max() / 3600 if len(T) else float('nan'):8.2f} {T.mean() / 3600 if len(T) else float('nan'):7.2f} {100 * np.mean(T <= 1800) if len(T) else float('nan'):6.1f}% {np.mean(w):20.2f} {'meets' if ok4 else 'FAILS':>7}")
    emit("")
    emit("D. Link windows (first usable link of each served observation to the end of that window, chosen AI satellite) at 5000 km, three phasings pooled")
    rems, rjs = [], []
    for ph in PHASES:
        nobs, T, rem, rj, fw, un = score(cases[f"S1E61_{ph}"], 5000)
        rems.append(rem); rjs.append(rj)
    rem, rj = np.concatenate(rems), np.concatenate(rjs)
    emit(f"   n={len(rem)} windows: min {rem.min() / 60:.0f} min, 5th pct {np.percentile(rem, 5) / 60:.0f}, median {np.median(rem) / 60:.0f}, 95th pct {np.percentile(rem, 95) / 60:.0f}, max {rem.max() / 60:.0f} min")
    emit(f"   range at the first usable link: median {np.median(rj):.0f} km, 90th pct {np.percentile(rj, 90):.0f} km, max {rj.max():.0f} km")
    allw = []
    for ph in PHASES:
        cs = cases[f"S1E61_{ph}"]
        u = cs["use"] & (cs["rng"] <= 5000)
        for n in range(NAI):
            for k in range(NEO):
                allw += runs(u[:, n, k])
    allw = np.array(allw) * 1.0
    emit(f"   all link windows over 10 days (all pairs, three phasings): n={len(allw)}, median {np.median(allw):.0f} min, 5th pct {np.percentile(allw, 5):.0f} min, longest {allw.max():.0f} min")
    for V in (0.7, 1.3):
        emit(f"   rate that would just move {V} GB inside the shortest observed window ({rem.min() / 60:.0f} min): {8000 * V / rem.min():.1f} Mbps; inside the 5th-percentile window: {8000 * V / np.percentile(rem, 5):.1f} Mbps")
    emit("")
    emit("E. Rate needed by the 10 minute allowance (transfer + processing <= 600 s), no window limit")
    for tp, nm in ((3, "YOLOv8n 3 s"), (9, "YOLOv8s 9 s"), (78, "YOLOv8x 78 s"), (296, "ViT-L 296 s")):
        emit(f"   {nm:14} " + "  ".join(f"V={V} GB: {8000 * V / (600 - tp):6.1f} Mbps" for V in (0.7, 1.3)) + "   (no reserve)")
    def best_windows(case, R):
        """for every served observation: longest link window (minutes, from the first usable link) over the AI satellites linked at that moment"""
        t, rng = case["t"], case["rng"]
        use = case["use"] & (rng <= R)
        anyuse = use.any(axis=1)
        N, out = len(t), []
        for k in range(NEO):
            for to in case["obs"][k]:
                i = max(int(to / 60) - 1, 0)
                while i < N and t[i] < to:
                    i += 1
                idx = np.nonzero(anyuse[i:, k])[0]
                if len(idx) == 0:
                    continue
                j = i + idx[0]
                best = 0
                for n in range(NAI):
                    if use[j, n, k]:
                        c = 0
                        while j + c < N and use[j + c, n, k]:
                            c += 1
                        best = max(best, c)
                out.append(best)
        return np.array(out, dtype=float)

    emit("")
    emit("F. Can the scene be moved inside the first link window? (longest window among the AI satellites linked when the observation is first usable; three phasings pooled)")
    emit("   Share of served observations whose first window is long enough to carry the whole scene, by rate and scene size (range 5000 km):")
    bw = {R: np.concatenate([best_windows(cases[f"S1E61_{ph}"], R) for ph in PHASES]) for R in RANGES}
    for V in (0.7, 1.3):
        emit(f"   V = {V} GB: " + "   ".join(f"{rate} Mbps {100 * np.mean(bw[5000] * 60 >= 8000 * V / rate):5.1f}%" for rate in (10, 25, 50, 75, 100, 150)))
    emit("")
    emit("G. First-window length versus ISL range (minutes, longest linked AI satellite, three phasings pooled)")
    emit(f"   {'range':>6} {'min':>5} {'5th pct':>8} {'median':>7}   rate (Mbps) to move 1.3 GB inside the shortest / 5th-percentile window")
    for R in RANGES:
        w = bw[R]
        emit(f"   {R:>6} {w.min():5.0f} {np.percentile(w, 5):8.0f} {np.median(w):7.0f}   {8000 * 1.3 / (w.min() * 60):.0f} / {8000 * 1.3 / (np.percentile(w, 5) * 60):.0f}")
    emit("")
    emit("H. What the partner-side (EO) terminal sees at 5000 km, from the three phasings")
    wins_per_day, min_per_day = [], []
    for ph in PHASES:
        cs = cases[f"S1E61_{ph}"]
        a = (cs["use"] & (cs["rng"] <= 5000)).any(axis=1)[: 7 * 1440]
        for k in range(NEO):
            r_ = runs(a[:, k])
            wins_per_day.append(len(r_) / 7.0)
            min_per_day.append(a[:, k].sum() / 7.0)
    nobs_day = np.mean([len(o) / 7.0 for ph in PHASES for o in cases[f"S1E61_{ph}"]["obs"]])
    emit(f"   per EO satellite per day: {np.mean(wins_per_day):.1f} link windows, {np.mean(min_per_day):.0f} min of any usable link, {nobs_day:.1f} observations to send")
    emit(f"   time actually needed to move the scenes at 100 Mbps: {nobs_day * 8000 * 1.3 / 100 / 60:.1f} min a day for 1.3 GB scenes (acquisition and pointing time not included)")
    cl = cases["S1E61LOS_o0"]
    r1, r2 = 6878.14, 7128.14
    d = cl["rng"][cl["use"]]
    sin_eo = (r2 ** 2 - r1 ** 2 - d ** 2) / (2 * r1 * d)       # elevation of the AI satellite above the EO's local horizontal
    sin_ai = (r1 ** 2 - r2 ** 2 - d ** 2) / (2 * r2 * d)       # elevation of the EO satellite above the AI's local horizontal
    eo_el, ai_el = np.degrees(np.arcsin(np.clip(sin_eo, -1, 1))), np.degrees(np.arcsin(np.clip(sin_ai, -1, 1)))
    emit(f"   direction of the link relative to local horizontal (nominal circular orbits, usable link-minutes): EO sees the AI satellite from {eo_el.min():.1f} to {eo_el.max():.1f} deg (5th pct {np.percentile(eo_el, 5):.1f}); AI sees the EO satellite from {ai_el.min():.1f} to {ai_el.max():.1f} deg (5th pct {np.percentile(ai_el, 5):.1f})")
    emit(f"   at the 5000 km limit exactly: EO elevation {np.degrees(np.arcsin((r2 ** 2 - r1 ** 2 - 5000 ** 2) / (2 * r1 * 5000))):.1f} deg, AI elevation {np.degrees(np.arcsin((r1 ** 2 - r2 ** 2 - 5000 ** 2) / (2 * r2 * 5000))):.1f} deg; at 1500 km: EO {np.degrees(np.arcsin((r2 ** 2 - r1 ** 2 - 1500 ** 2) / (2 * r1 * 1500))):.1f} deg")
    emit("   extra loss versus 5000 km for a shorter range: " + ", ".join(f"{R} km {20 * np.log10(5000 / R):.1f} dB" for R in (3500, 4000, 4500)))
    (HERE / "gmat_results_isl_range.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\nwrote analysis\\gmat_results_isl_range.txt")
