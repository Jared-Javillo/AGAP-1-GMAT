"""How much of the West Philippine Sea region do the three PhilSA partners see, from GMAT states?

Input: output/SNAP_States.txt, 7 days, one row per 60 s (AGAP1_Baseline_Snapshot.script).
A partner 'sees' a ground cell when it is at least ELEV degrees above that cell's horizon (the study's SAR access criterion is 45 deg).
Two regions are measured: the whole sea region and a tight box around the three monitoring points. The region boxes are my own
rough rectangles, not an official boundary of the Philippines' exclusive economic zone.
Outputs: analysis/gmat_results_area_coverage.txt and figures/agap1_wps_coverage_gmat.png
Run: py wps_area_coverage.py
"""
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STATES = os.path.join(os.environ.get("GMAT_OUTPUT", os.path.join(ROOT, "output")), "SNAP_States.txt")
RE = 6371.0
PTS = {"Scarborough Shoal": (15.18, 117.76), "Pag-asa Is.": (11.05, 114.28), "Ayungin Shoal": (9.73, 115.87)}
REGIONS = {"sea region (7-21N, 109-121E)": (7, 21, 109, 121), "box around the 3 points (8-17N, 112-120E)": (8, 17, 112, 120)}
STEP = 0.25

rows = []
with open(STATES, encoding="utf-8") as fh:
    for line in fh:
        if "ElapsedSecs" in line:
            continue
        p = line.split()
        if p:
            rows.append([float(x) for x in p])
d = np.array(rows)
d = d[np.argsort(d[:, 0])]
_, keep = np.unique(np.round(d[:, 0] / 5.0), return_index=True)
d = d[np.sort(keep)]
t = d[:, 0]
dt = float(np.median(np.diff(t)))
part = {}
for i, n in enumerate(["EO_1", "EO_2", "EO_3"]):
    c = 1 + 5 * (6 + i)
    r = np.linalg.norm(d[:, c:c + 3], axis=1)
    part[n] = (np.radians(d[:, c + 3]), np.radians(d[:, c + 4]), r - RE)
print("samples", len(t), "step %.0f s" % dt, "span %.2f days" % (t[-1] / 86400))

lat_c = np.arange(7 + STEP / 2, 21, STEP)
lon_c = np.arange(109 + STEP / 2, 121, STEP)
LA, LO = np.meshgrid(np.radians(lat_c), np.radians(lon_c), indexing="ij")
cells = LA.size
wt = np.cos(LA).ravel()
la_f, lo_f = LA.ravel(), LO.ravel()


def seen_masks(elev_deg):
    """returns per-day boolean (day, cell) for the union of partners, and passes-per-cell over the week (rising edges per partner)."""
    ndays = int(t[-1] // 86400)
    day_seen = np.zeros((ndays, cells), bool)
    passes = np.zeros(cells, int)
    for n, (sla, slo, h) in part.items():
        prev = np.zeros(cells, bool)
        for s in range(0, len(t), 1000):
            e = slice(s, min(len(t), s + 1000))
            cl = np.sin(la_f[None, :]) * np.sin(sla[e, None]) + np.cos(la_f[None, :]) * np.cos(sla[e, None]) * np.cos(lo_f[None, :] - slo[e, None])
            lam = np.arccos(np.clip(cl, -1, 1))
            ratio = RE / (RE + h[e, None])
            el = np.degrees(np.arctan2(np.cos(lam) - ratio, np.sin(lam)))
            m = el >= elev_deg
            edges = np.diff(np.vstack([prev[None, :], m]).astype(np.int8), axis=0) == 1
            passes += edges.sum(0)
            prev = m[-1]
            day = (t[e] // 86400).astype(int)
            for dd in np.unique(day):
                if dd < ndays:
                    day_seen[dd] |= m[day == dd].any(0)
    return day_seen, passes


out_lines = []
store = {}
for elev in (45, 30):
    day_seen, passes = seen_masks(elev)
    store[elev] = (day_seen, passes)
    out_lines.append(f"\n=== partner must be {elev} deg or more above the cell ===")
    for name, (la0, la1, lo0, lo1) in REGIONS.items():
        inb = (np.degrees(la_f) >= la0) & (np.degrees(la_f) <= la1) & (np.degrees(lo_f) >= lo0) & (np.degrees(lo_f) <= lo1)
        w = wt[inb]
        per_day = [100 * (day_seen[k][inb] * w).sum() / w.sum() for k in range(day_seen.shape[0])]
        week = 100 * (day_seen.any(0)[inb] * w).sum() / w.sum()
        never = 100 - week
        mean_passes = (passes[inb] * w).sum() / w.sum() / 7
        out_lines.append(f"{name}: share of the area seen at least once in a day: mean {np.mean(per_day):.1f}% (range {min(per_day):.1f} to {max(per_day):.1f}%); "
                         f"in the whole week {week:.1f}% ({never:.1f}% never seen); average passes per cell per day {mean_passes:.2f}")
text = "\n".join(out_lines)
print(text)
with open(os.path.join(HERE, "gmat_results_area_coverage.txt"), "w", encoding="utf-8") as fh:
    fh.write("GMAT R2026a states (AGAP1_Baseline_Snapshot.script, 7 days, 60 s), partner elevation criterion applied to every cell of a 0.25 deg grid.\n"
             "Regions are rough rectangles of mine, not an official boundary.\n" + text + "\n")

# figure: 1 day vs 7 days at 45 deg, plus the 30 deg week
fig = plt.figure(figsize=(16, 5.6), dpi=130)
proj = ccrs.PlateCarree()
titles = [("45 deg, first day", 45, "day1"), ("45 deg, whole week", 45, "week"), ("30 deg, whole week", 30, "week")]
for k, (ttl, elev, mode) in enumerate(titles):
    ax = fig.add_axes([0.04 + k * 0.325, 0.12, 0.30, 0.74], projection=proj)
    ax.set_extent([107, 123, 5, 23], crs=proj)
    day_seen, passes = store[elev]
    field = day_seen[0] if mode == "day1" else day_seen.any(0)
    if mode == "week":
        field = passes.astype(float)
    arr = field.reshape(LA.shape).astype(float)
    arr = np.ma.masked_where(arr == 0, arr)
    mesh = ax.pcolormesh(lon_c, lat_c, arr, cmap="YlOrRd", shading="auto", transform=proj, alpha=0.8,
                         vmin=0, vmax=(arr.max() if mode == "week" else 1))
    if mode == "week":
        cb = fig.colorbar(mesh, ax=ax, orientation="horizontal", pad=0.08, fraction=0.045)
        cb.set_label("passes over the week (a pass = a partner rising above the criterion)", fontsize=8)
    ax.add_feature(cfeature.LAND.with_scale("50m"), facecolor="#efe9dc", edgecolor="none", zorder=2, alpha=0.9)
    ax.add_feature(cfeature.COASTLINE.with_scale("50m"), lw=0.5, color="#6b6b6b", zorder=3)
    gl = ax.gridlines(draw_labels=True, lw=0.3, color="#aaaaaa", alpha=0.6)
    gl.top_labels = False
    gl.right_labels = False
    for nm, (la, lo) in PTS.items():
        ax.plot(lo, la, "*", ms=11, color="#c0152f", mec="white", transform=proj, zorder=8)
    for nm, (la0, la1, lo0, lo1) in REGIONS.items():
        ax.plot([lo0, lo1, lo1, lo0, lo0], [la0, la0, la1, la1, la0], color="#1f4e9c", lw=1.0, ls="--", transform=proj, zorder=7)
    ax.set_title(ttl + (" (colour = number of passes)" if mode == "week" else " (orange = seen at least once)"), fontsize=9.5)
fig.suptitle("What the three partners can see of the West Philippine Sea (GMAT states; dashed boxes = the two regions measured; stars = the 3 monitoring points)", fontsize=11.5, y=0.98)
out = os.path.join(ROOT, "figures", "agap1_wps_coverage_gmat.png")
fig.savefig(out)
print("saved", out)
