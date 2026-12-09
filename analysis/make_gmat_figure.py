"""AGAP-1 baseline configuration figure drawn from GMAT states.

Input: output/SNAP_States.txt, written by gmat_scripts/AGAP1_Baseline_Snapshot.script
(ring A-F at 750 km, partners EO_1..EO_3 at 500 km, GMAT R2026a, JGM-2 21x21, drag, SRP, Sun and Moon).
Run: py make_gmat_figure.py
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
OUT = os.path.join(ROOT, "figures")
os.makedirs(OUT, exist_ok=True)

RE = 6378.14
GRAZE = 6478.14
PHILSA = {"Quezon City": (14.650, 121.064), "Iloilo": (10.720, 122.562), "Davao": (7.070, 125.610)}
SVALBARD = (78.2306, 15.3894)
TARGETS = {"Scarborough Shoal": (15.18, 117.76), "Pag-asa Is.": (11.05, 114.28), "Ayungin Shoal": (9.73, 115.87)}

rows = []
with open(STATES, encoding="utf-8") as fh:
    for line in fh:
        if "ElapsedSecs" in line:  # header lines are repeated where the Report command and the Add list both write
            continue
        parts = line.split()
        if parts:
            rows.append([float(x) for x in parts])
d = np.array(rows)
d = d[np.argsort(d[:, 0])]
_, keep = np.unique(np.round(d[:, 0] / 5.0), return_index=True)  # one row per 5 s bucket: drops the duplicate writes
d = d[np.sort(keep)]
t = d[:, 0]
names = ["A1", "A2", "A3", "A4", "A5", "A6", "P1", "P2", "P3"]
xyz, lat, lon = {}, {}, {}
for i, n in enumerate(names):
    c = 1 + 5 * i
    xyz[n] = d[:, c:c + 3]
    lat[n] = d[:, c + 3]
    lon[n] = d[:, c + 4]
lon = {k: ((v + 180) % 360) - 180 for k, v in lon.items()}

# snapshot: a partner passes closest to the middle of the three monitoring points
la0, lo0 = 12.0, 116.0
best = None
for p in ("P1", "P2", "P3"):
    dist = np.hypot(lat[p] - la0, (lon[p] - lo0) * np.cos(np.radians(la0)))
    i = int(np.argmin(dist))
    if best is None or dist[i] < best[0]:
        best = (dist[i], i, p)
i0 = best[1]


def usable_links(i):
    n = 0
    pairs = []
    for p in ("P1", "P2", "P3"):
        for a in names[:6]:
            ra, rb = xyz[p][i], xyz[a][i]
            L = np.linalg.norm(rb - ra)
            u = (rb - ra) / L
            tp = np.clip(-(ra @ u), 0, L)
            closest = np.linalg.norm(ra + u * tp)
            if L <= 1500 and closest >= GRAZE:
                pairs.append((p, a))
    return pairs


fig = plt.figure(figsize=(15, 8.2), dpi=130)
fig.suptitle("AGAP-1 baseline configuration, from GMAT R2026a states (snapshot at t = %d s from 1 Jan 2028 00:00 UTC)" % t[i0], fontsize=12.5, y=0.985)

# ---------- A: orbital plane ----------
ax = fig.add_axes([0.03, 0.08, 0.40, 0.82])
ax.set_aspect("equal")
h = np.cross(xyz["A1"][i0], xyz["A1"][i0 + 1] - xyz["A1"][i0])
nrm = h / np.linalg.norm(h)
e1 = xyz["A1"][i0] - (xyz["A1"][i0] @ nrm) * nrm
e1 /= np.linalg.norm(e1)
e2 = np.cross(nrm, e1)


def plane(r):
    return np.array([r @ e1, r @ e2])


r_ring = np.linalg.norm(xyz["A1"][i0])
r_par = np.linalg.norm(xyz["P1"][i0])
th = np.linspace(0, 2 * np.pi, 400)
for r, c in ((r_ring, "#1f4e9c"), (r_par, "#b8590e")):
    ax.plot(r * np.cos(th), r * np.sin(th), color=c, lw=1.0, alpha=0.55)
ax.add_patch(plt.Circle((0, 0), RE, color="#d6e4f0", ec="#5b7a99", lw=1))
ax.text(0, 0, "Earth", ha="center", va="center", fontsize=11, color="#35506b")
pos = {n: plane(xyz[n][i0]) for n in names}
for n in names[:6]:
    x, y = pos[n]
    ax.plot(x, y, "o", ms=11, color="#1f4e9c", mec="white", zorder=5)
    ax.text(x * 1.075, y * 1.075, n, ha="center", va="center", fontsize=9, color="#1f4e9c", fontweight="bold")
for n in names[6:]:
    x, y = pos[n]
    ax.plot(x, y, "s", ms=11, color="#d9731a", mec="white", zorder=5)
    ax.text(x * 0.9, y * 0.9, n, ha="center", va="center", fontsize=9, color="#b8590e", fontweight="bold")
links = usable_links(i0)
for p, a in links:
    ax.plot([pos[p][0], pos[a][0]], [pos[p][1], pos[a][1]], color="#2e9d4a", lw=2.2, zorder=4)
lim = r_ring + 1400
ax.set_xlim(-lim, lim)
ax.set_ylim(-lim, lim)
ax.axis("off")
ax.set_title("Orbital plane, looking down the orbit normal (to scale)", fontsize=10)
ax.plot([], [], "o", color="#1f4e9c", ms=9, label="AGAP-1 ring A1 to A6: 750 km SSO, 60 deg apart")
ax.plot([], [], "s", color="#d9731a", ms=9, label="PhilSA SAR partners P1 to P3: 500 km SSO, 120 deg apart")
ax.plot([], [], color="#2e9d4a", lw=2.2, label="usable optical ISL now (<= 1500 km, clear of Earth) [%d]" % len(links))
ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.07), fontsize=8.5, frameon=False)

# ---------- B: regional map ----------
proj = ccrs.PlateCarree()
bx = fig.add_axes([0.46, 0.42, 0.52, 0.50], projection=proj)
bx.set_extent([104, 134, -1, 26], crs=proj)
bx.add_feature(cfeature.LAND.with_scale("50m"), facecolor="#efe9dc", edgecolor="none")
bx.add_feature(cfeature.OCEAN.with_scale("50m"), facecolor="#e6f0f8")
bx.add_feature(cfeature.COASTLINE.with_scale("50m"), lw=0.5, color="#6b6b6b")
bx.add_feature(cfeature.BORDERS.with_scale("50m"), lw=0.3, color="#9a9a9a")
gl = bx.gridlines(draw_labels=True, lw=0.3, color="#aaaaaa", alpha=0.6)
gl.top_labels = False
gl.right_labels = False
step = float(np.median(np.diff(t)))
half = int(round(2700 / step))  # 45 min either side
sl = slice(max(0, i0 - half), min(len(t), i0 + half + 1))
for n in names:
    la, lo = lat[n][sl].copy(), lon[n][sl].copy()
    jump = np.where(np.abs(np.diff(lo)) > 180)[0]
    la, lo = np.insert(la, jump + 1, np.nan), np.insert(lo, jump + 1, np.nan)
    bx.plot(lo, la, color="#d9731a" if n[0] == "P" else "#1f4e9c", lw=0.9, alpha=0.55, transform=proj)
for n in names:
    x, y = lon[n][i0], lat[n][i0]
    if 104 <= x <= 134 and -1 <= y <= 26:
        if n[0] == "P":
            bx.plot(x, y, "s", ms=9, color="#d9731a", mec="white", transform=proj, zorder=6)
            bx.text(x + 0.5, y - 1.2, n, fontsize=8, color="#b8590e", fontweight="bold", transform=proj)
        else:
            bx.plot(x, y, "o", ms=9, color="#1f4e9c", mec="white", transform=proj, zorder=6)
            bx.text(x + 0.5, y + 0.5, n, fontsize=8, color="#1f4e9c", fontweight="bold", transform=proj)
for nm, (la, lo) in PHILSA.items():
    bx.plot(lo, la, "^", ms=11, color="#7a1fa2", mec="white", transform=proj, zorder=7)
    bx.text(lo + 0.6, la - 0.4, nm, fontsize=8.5, color="#7a1fa2", fontweight="bold", transform=proj)
for nm, (la, lo) in TARGETS.items():
    bx.plot(lo, la, "*", ms=13, color="#c0152f", mec="white", transform=proj, zorder=7)
    dy = -1.3 if nm.startswith("Ayungin") else 0.6
    bx.text(lo - 0.6, la + dy, nm, fontsize=8.5, color="#c0152f", ha="right", transform=proj)
bx.set_title("West Philippine Sea region: ground tracks +/- 45 min around the snapshot, satellites over the region", fontsize=9.5)

# ---------- C: key ----------
cx = fig.add_axes([0.46, 0.03, 0.30, 0.33])
cx.axis("off")
cx.plot([], [], "^", color="#7a1fa2", ms=10, label="PhilSA stations: Quezon City, Iloilo, Davao")
cx.plot([], [], "^", color="#7a1fa2", ms=10, mfc="none", label="Svalbard polar station (inset, right)")
cx.plot([], [], "*", color="#c0152f", ms=12, label="WPS monitoring points")
cx.plot([], [], "o", color="#1f4e9c", ms=8, label="AGAP-1 satellites A1 to A6 (blue tracks)")
cx.plot([], [], "s", color="#d9731a", ms=8, label="PhilSA partners P1 to P3 (orange tracks)")
cx.legend(loc="upper left", fontsize=8.5, frameon=False)
facts = "\n".join([
    "Data path: a partner images a WPS point, sends it over an",
    "optical ISL (100 Mbps, up to 1500 km) to an AGAP-1 satellite,",
    "which detects vessels on board (10 min allowance) and",
    "downlinks by X-band to a PhilSA station or Svalbard.",
    "Products then go to the MOC in Manila.",
    "GMAT result: every observation within 6 h, mean 2.42 h.",
    "Without Svalbard: 0% within 6 h (mean 10.7 h)."])
cx.text(0.0, 0.50, facts, fontsize=8.5, va="top", color="#222222", transform=cx.transAxes)

# ---------- D: Svalbard inset ----------
px = fig.add_axes([0.78, 0.02, 0.20, 0.27], projection=ccrs.NorthPolarStereo())
px.set_extent([-180, 180, 55, 90], crs=ccrs.PlateCarree())
px.add_feature(cfeature.LAND.with_scale("50m"), facecolor="#efe9dc", edgecolor="none")
px.add_feature(cfeature.OCEAN.with_scale("50m"), facecolor="#e6f0f8")
px.add_feature(cfeature.COASTLINE.with_scale("50m"), lw=0.4, color="#6b6b6b")
px.gridlines(lw=0.3, color="#aaaaaa", alpha=0.6)
la_s, lo_s = SVALBARD
rho = np.radians(18.2)
phi1, lam1 = np.radians(la_s), np.radians(lo_s)
brg = np.linspace(0, 2 * np.pi, 181)
phi2 = np.arcsin(np.sin(phi1) * np.cos(rho) + np.cos(phi1) * np.sin(rho) * np.cos(brg))
lam2 = lam1 + np.arctan2(np.sin(brg) * np.sin(rho) * np.cos(phi1), np.cos(rho) - np.sin(phi1) * np.sin(phi2))
px.plot(np.degrees(lam2), np.degrees(phi2), color="#7a1fa2", lw=1.4, ls="--", transform=proj)
px.fill(np.degrees(lam2), np.degrees(phi2), color="#7a1fa2", alpha=0.12, transform=proj)
px.plot(lo_s, la_s, "^", ms=10, mfc="none", mec="#7a1fa2", mew=2, transform=proj, zorder=7)
px.text(lo_s - 6, la_s - 3.5, "Svalbard", fontsize=8.5, color="#7a1fa2", transform=proj, fontweight="bold", ha="right")
px.set_title("Svalbard polar station\n(dashed: where a 750 km satellite is above 10 deg)", fontsize=8)

out = os.path.join(OUT, "agap1_configuration_gmat.png")
fig.savefig(out)
print("saved", out, "| snapshot row", i0, "t =", t[i0], "s | partner", best[2], "| usable ISL pairs", links)
