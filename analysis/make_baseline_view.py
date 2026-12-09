"""MRR figure: the current baseline from GMAT states (06_Baseline_v2\\positions_option_b.script, one orbit, inertial frame, 1 Jan 2028).
Three AGAP-1 satellites at 750 km in one plane, six EO satellites at 500 km in two planes. Two views to scale:
left, looking down the AGAP-1 orbit normal (the three 17:16 EO satellites share that plane); right, looking down the normal of the 10:30 EO plane.
Writes figures\\agap1_baseline_gmat.png."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATES = os.path.join(os.environ.get("GMAT_OUTPUT", os.path.join(ROOT, "output")), "SNAPB_States.txt")
OUT = os.path.join(ROOT, "figures")
RE = 6378.14
d = np.loadtxt(STATES, skiprows=1)
t = d[:, 0]; K = int(np.argmin(abs(t - 5400)))
names = ["AGAP1a", "AGAP1b", "AGAP1c", "EO_1", "EO_2", "EO_3", "EO_4", "EO_5", "EO_6"]
pos = {n: d[:, 1 + 3 * i:4 + 3 * i] for i, n in enumerate(names)}
BLUE, ORANGE, LIGHT = "#1f4e96", "#d9731a", "#e08c3a"
lab = {"AGAP1a": "A1", "AGAP1b": "A2", "AGAP1c": "A3"}


def normal(n):
    p = pos[n]; v = np.cross(p[0], p[30]); return v / np.linalg.norm(v)


nA, nB = normal("AGAP1a"), normal("EO_4")
planes = {n: np.degrees(np.arccos(np.clip(abs(np.dot(normal(n), nA)), -1, 1))) for n in names[3:]}
print("angle of each EO plane to the AGAP-1 plane (deg):", {k: round(v, 1) for k, v in planes.items()})
assert all(v < 3 for k, v in planes.items() if k in ("EO_1", "EO_2", "EO_3")) and all(v > 60 for k, v in planes.items() if k in ("EO_4", "EO_5", "EO_6"))


def view(ax, nrm, title, ref):
    e1 = pos[ref][0] - np.dot(pos[ref][0], nrm) * nrm; e1 /= np.linalg.norm(e1); e2 = np.cross(nrm, e1)
    pr = lambda P: np.c_[P @ e1, P @ e2]
    ax.add_patch(plt.Circle((0, 0), RE, color="#cfe0ee", ec="#5b7a99", lw=1))
    ax.text(0, 0, "Earth", ha="center", va="center", color="#456", fontsize=11)
    for n, c in (("AGAP1a", BLUE), ("EO_1", LIGHT), ("EO_4", LIGHT)):
        xy = pr(pos[n]); ax.plot(xy[:, 0], xy[:, 1], color=c, lw=1.3, alpha=0.95)
    for n in names:
        xy = pr(pos[n][K:K + 1])[0]; ai = n.startswith("AGAP")
        ax.scatter(*xy, s=95 if ai else 60, color=BLUE if ai else ORANGE, edgecolor="white", linewidth=0.9, zorder=5)
        r = np.hypot(*xy); k = 1 + (950 if ai else 700) / max(r, 1)
        ax.text(xy[0] * k, xy[1] * k, lab.get(n, n.replace("EO_", "E")), fontsize=9, fontweight="bold", color=BLUE if ai else "#b45a0c", ha="center", va="center")
    ax.set_xlim(-8600, 8600); ax.set_ylim(-8600, 8600); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title, fontsize=10.5)


fig, axs = plt.subplots(1, 2, figsize=(9.6, 5.2), dpi=200)
view(axs[0], nA, "AGAP-1 plane, looking down its normal\nA1 to A3 (750 km) and E1 to E3 (500 km, LTAN 17:16)", "AGAP1a")
view(axs[1], nB, "10:30 plane, looking down its normal\nE4 to E6 (500 km); the AGAP-1 ring is seen nearly edge-on", "EO_4")
fig.suptitle("AGAP-1 baseline from GMAT R2026a states (1 Jan 2028, snapshot at t = 5400 s, orbits to scale)", fontsize=12, y=0.98)
leg = [Line2D([0], [0], marker="o", color="w", markerfacecolor=BLUE, markersize=9, label="AGAP-1 A1 to A3: 750 km SSO, 120 deg apart"),
       Line2D([0], [0], marker="o", color="w", markerfacecolor=ORANGE, markersize=8, label="PhilSA EO E1 to E6: 500 km SSO, two planes")]
fig.legend(handles=leg, loc="lower center", ncol=2, frameon=False, fontsize=9.5)
fig.tight_layout(rect=(0, 0.05, 1, 0.95))
os.makedirs(OUT, exist_ok=True)
fig.savefig(os.path.join(OUT, "agap1_baseline_gmat.png"), facecolor="white")
print("wrote figures\\agap1_baseline_gmat.png | radii (km): AGAP1a", np.linalg.norm(pos["AGAP1a"][0]).round(1), "EO_1", np.linalg.norm(pos["EO_1"][0]).round(1))
