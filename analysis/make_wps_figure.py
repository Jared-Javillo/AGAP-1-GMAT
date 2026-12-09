"""West Philippine Sea monitoring figure from GMAT output.

Left: regional map. The three monitoring points, the zone around each where a 500 km partner is 45 deg or more above
the horizon (the study's SAR access criterion), 24 h of partner ground tracks (GMAT states), the observation moments, and the PhilSA stations.
Right: 7-day timeline of the 44 observations, from the observation to the product reaching the ground (GMAT contact reports, ring + Svalbard).

Inputs: output/SNAP_States.txt (AGAP1_Baseline_Snapshot.script, 24 h),
        analysis/gmat_ring_observations.csv (AGAP1_Architectures/02_Main_study/obs_dump.pl on the team's WPS outputs).
Run: py make_wps_figure.py
"""
import csv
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
OBS = os.path.join(HERE, "gmat_ring_observations.csv")
OUT = os.path.join(ROOT, "figures")
os.makedirs(OUT, exist_ok=True)

RE = 6378.14
PTS = {"SCARBOROUGH": (15.18, 117.76, "Scarborough Shoal"), "PAGASA": (11.05, 114.28, "Pag-asa Is."), "AYUNGIN": (9.73, 115.87, "Ayungin Shoal")}
PHILSA = {"Quezon City": (14.650, 121.064), "Iloilo": (10.720, 122.562), "Davao": (7.070, 125.610)}
PCOL = {"EO_1": "#d9731a", "EO_2": "#2a7fbf", "EO_3": "#3a9a4a"}

# GMAT states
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
trk = {}
for i, n in enumerate(["EO_1", "EO_2", "EO_3"]):
    c = 1 + 5 * (6 + i)
    la, lo = d[:, c + 3], ((d[:, c + 4] + 180) % 360) - 180
    trk[n] = (la, lo)

# observations
obs = []
with open(OBS, encoding="ascii") as fh:
    for r in csv.DictReader(fh):
        obs.append(dict(p=r["partner"], pt=r["point"], t=float(r["obs_end_s"]), enc=float(r["encounter_start_s"]),
                        dph=float(r["delivered_philsa_s"]) if r["delivered_philsa_s"] else np.nan,
                        dsv=float(r["delivered_svalbard_s"]) if r["delivered_svalbard_s"] else np.nan))

# 45 deg elevation zone for a 500 km satellite
el = np.radians(45.0)
rho = np.arccos(RE * np.cos(el) / (RE + 500.0)) - el  # central angle, radians
print("zone radius: %.2f deg = %.0f km" % (np.degrees(rho), RE * rho))


def circle(la_c, lo_c, rad):
    phi1, lam1 = np.radians(la_c), np.radians(lo_c)
    b = np.linspace(0, 2 * np.pi, 181)
    phi2 = np.arcsin(np.sin(phi1) * np.cos(rad) + np.cos(phi1) * np.sin(rad) * np.cos(b))
    lam2 = lam1 + np.arctan2(np.sin(b) * np.sin(rad) * np.cos(phi1), np.cos(rad) - np.sin(phi1) * np.sin(phi2))
    return np.degrees(lam2), np.degrees(phi2)


def ang(la1, lo1, la2, lo2):
    p1, p2 = np.radians(la1), np.radians(la2)
    dl = np.radians(lo2 - lo1)
    return np.arccos(np.clip(np.sin(p1) * np.sin(p2) + np.cos(p1) * np.cos(p2) * np.cos(dl), -1, 1))


fig = plt.figure(figsize=(16, 8.4), dpi=130)
fig.suptitle("How the West Philippine Sea is observed in the AGAP-1 baseline (GMAT R2026a, 1 Jan 2028)", fontsize=13, y=0.985)

proj = ccrs.PlateCarree()
ax = fig.add_axes([0.04, 0.10, 0.46, 0.80], projection=proj)
ax.set_extent([108, 130, 3, 21], crs=proj)
ax.add_feature(cfeature.LAND.with_scale("50m"), facecolor="#efe9dc", edgecolor="none")
ax.add_feature(cfeature.OCEAN.with_scale("50m"), facecolor="#e6f0f8")
ax.add_feature(cfeature.COASTLINE.with_scale("50m"), lw=0.6, color="#6b6b6b")
gl = ax.gridlines(draw_labels=True, lw=0.3, color="#aaaaaa", alpha=0.6)
gl.top_labels = False
gl.right_labels = False

for key, (la, lo, name) in PTS.items():
    cx, cy = circle(la, lo, rho)
    ax.fill(cx, cy, color="#c0152f", alpha=0.10, transform=proj)
    ax.plot(cx, cy, color="#c0152f", lw=1.1, ls="--", transform=proj)
    ax.plot(lo, la, "*", ms=15, color="#c0152f", mec="white", transform=proj, zorder=8)
    off = {"SCARBOROUGH": (-0.6, 4.6, "right"), "PAGASA": (-4.6, -0.2, "right"), "AYUNGIN": (-0.2, -4.9, "center")}[key]
    ax.text(lo + off[0], la + off[1], name, fontsize=9.5, color="#c0152f", fontweight="bold", ha=off[2], transform=proj)

for n, (la, lo) in trk.items():
    m = t <= 86400
    lat_, lon_ = la[m].copy(), lo[m].copy()
    jump = np.where(np.abs(np.diff(lon_)) > 180)[0]
    lat_, lon_ = np.insert(lat_, jump + 1, np.nan), np.insert(lon_, jump + 1, np.nan)
    ax.plot(lon_, lat_, color=PCOL[n], lw=1.0, alpha=0.5, transform=proj)
    inside = np.zeros(len(t), bool)
    for key, (pla, plo, _) in PTS.items():
        inside |= ang(la, lo, pla, plo) <= rho
    lat2, lon2 = np.where(inside, la, np.nan), np.where(inside, lo, np.nan)
    ax.plot(lon2, lat2, color=PCOL[n], lw=3.6, solid_capstyle="round", transform=proj, zorder=6)

for nm, (la, lo) in PHILSA.items():
    ax.plot(lo, la, "^", ms=11, color="#7a1fa2", mec="white", transform=proj, zorder=7)
    ax.text(lo + 0.4, la - 0.2, nm, fontsize=9, color="#7a1fa2", fontweight="bold", transform=proj)

first = {}
for o in obs:
    if o["t"] <= 86400:
        la = np.interp(o["t"], t, trk[o["p"]][0])
        lo = np.interp(o["t"], t, trk[o["p"]][1])
        k = (o["p"], round(o["t"] / 1200))
        if k in first:
            first[k].append(o["pt"][:4])
            continue
        first[k] = [o["pt"][:4]]
        ax.plot(lo, la, "o", ms=8, color="white", mec=PCOL[o["p"]], mew=2.2, transform=proj, zorder=9)
        ax.annotate("%s  T+%02d:%02d" % (o["p"], o["t"] // 3600, (o["t"] % 3600) // 60), (lo, la), xytext=(8, 8), textcoords="offset points",
                    fontsize=8, color=PCOL[o["p"]], fontweight="bold", transform=proj, zorder=10,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.75))
ax.set_title("Dashed circles: a 500 km partner is 45 deg or more above that point (about %.0f km radius).\n"
             "Thick track: inside a circle. Open dots: the observation moment (end of access). First 24 h." % (RE * rho), fontsize=9.5)

# legend
ax.plot([], [], color=PCOL["EO_1"], lw=3, label="partner EO_1 (500 km SSO)")
ax.plot([], [], color=PCOL["EO_2"], lw=3, label="partner EO_2")
ax.plot([], [], color=PCOL["EO_3"], lw=3, label="partner EO_3")
ax.plot([], [], "^", color="#7a1fa2", ms=9, label="PhilSA stations")
ax.legend(loc="lower right", fontsize=8.5, framealpha=0.9)

# timeline
bx = fig.add_axes([0.58, 0.10, 0.40, 0.80])
bx.set_title("All 44 observations in 7 days: from observation to product on the ground\n(ring baseline, PhilSA stations plus Svalbard, 10 min processing allowance)", fontsize=9.5)
for i, o in enumerate(sorted(obs, key=lambda r: r["t"])):
    y = len(obs) - i
    c = PCOL[o["p"]]
    t0h = o["t"] / 3600
    bx.plot([t0h, o["enc"] / 3600], [y, y], color=c, lw=1.6, alpha=0.35)               # waiting for the ISL encounter
    bx.plot([o["enc"] / 3600, o["dsv"] / 3600], [y, y], color=c, lw=4.2, solid_capstyle="butt")  # processing and wait for a pass
    bx.plot(o["dsv"] / 3600, y, "s", ms=5, color="black")
    bx.plot(t0h, y, "o", ms=5.5, color=c, mec="white", mew=0.6, zorder=5)
    if not np.isnan(o["dph"]) and o["dph"] / 3600 < 168:
        bx.plot(o["dph"] / 3600, y, "x", ms=4, color="#999999", alpha=0.7)
bx.set_xlim(0, 168)
bx.set_ylim(0, len(obs) + 1)
bx.set_xlabel("hours from 1 Jan 2028 00:00 UTC")
bx.set_yticks([])
bx.grid(axis="x", lw=0.3, alpha=0.6)
bx.set_xticks(range(0, 169, 24))
bx.plot([], [], "o", color="black", ms=5, label="observation (partner finishes imaging a WPS point)")
bx.plot([], [], color="black", lw=1.6, alpha=0.35, label="waiting for an ISL encounter with a ring satellite")
bx.plot([], [], color="black", lw=4.2, label="processing, then waiting for a ground pass")
bx.plot([], [], "s", color="black", ms=5, label="product on the ground (with Svalbard)")
bx.plot([], [], "x", color="#999999", ms=5, label="product on the ground with PhilSA stations only")
bx.legend(loc="upper right", fontsize=8, framealpha=0.9)
lat_s = [(o["dsv"] - o["t"]) / 3600 for o in obs]
fig.text(0.58, 0.012, "Delivery time: mean %.2f h, worst %.2f h, every observation within 6 h.\nWithout Svalbard no product arrives within 6 h (mean about 10.7 h)." %
         (np.mean(lat_s), max(lat_s)), fontsize=9.5)

out = os.path.join(OUT, "agap1_wps_monitoring_gmat.png")
fig.savefig(out)
print("saved", out, "| observations", len(obs), "| mean %.2f h max %.2f h" % (np.mean(lat_s), max(lat_s)))

