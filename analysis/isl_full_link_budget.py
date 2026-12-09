"""Full optical ISL link budget for AGAP-1 at the live baseline: geometry terms from GMAT, loss terms from the CubeISL paper and stated allowances.

Inputs: output\\S1E61POS_o0_Pos.txt (position and velocity of all nine satellites each minute, EarthMJ2000Eq, 10 days from 1 Jan 2028)
        S1E61_o0_* (the baseline reports; ranges and usable flags used to validate this script's geometry)
A budget for a terminal that is not built is an allocation: every term is listed with a value, its type (published, derived, assumed) and its source.
"""
import sys
import math
from pathlib import Path
from datetime import datetime
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from isl_range_sweep import load, nextpass, NAI, NEO, ALLOW, OUT   # reuse the validated loader and pass parser

C = 299792458.0
LAM = 1.55e-6
H = 6.62607e-34
RE, LIMB = 6378.14, 6478.14
RMAX = 5000.0
out = []
emit = lambda s="": (print(s), out.append(s))

# ---------------------------------------------------------------- geometry from GMAT
raw = np.loadtxt(OUT / "S1E61POS_o0_Pos.txt", skiprows=1)
days = raw[:, 0]
N = len(days)
st = raw[:, 1:].reshape(N, 9, 6)
pos, vel = st[:, :, :3], st[:, :, 3:]
ai, eo = pos[:, :3, :], pos[:, 3:, :]
vai, veo = vel[:, :3, :], vel[:, 3:, :]
# pair arrays: shape (N, NAI, NEO, 3)
rv = eo[:, None, :, :] - ai[:, :, None, :]
rng = np.linalg.norm(rv, axis=3)
u = rv / rng[..., None]                                  # unit vector AI -> EO
vrel = veo[:, None, :, :] - vai[:, :, None, :]
vr = np.sum(vrel * u, axis=3)
vt = np.sqrt(np.maximum(np.sum(vrel ** 2, axis=3) - vr ** 2, 0))
# line-of-sight clearance, as in the GMAT script (closest approach to the Earth's centre along the segment)
rA = np.linalg.norm(ai, axis=2)[:, :, None]
rB = np.linalg.norm(eo, axis=2)[:, None, :]
tpar = -np.sum(ai[:, :, None, :] * rv, axis=3) / rng
dmin = np.where(tpar <= 0, rA, np.where(tpar >= rng, rB, np.sqrt(np.abs(rA ** 2 - tpar ** 2))))
usable = (dmin > LIMB) & (rng <= RMAX)

case = load("S1E61_o0")
use_g, rng_g = case["use"], case["rng"]
n = min(N, len(rng_g))
emit("FULL ISL LINK BUDGET: geometry validation against the baseline GMAT reports (S1E61_o0)")
emit(f"   samples {n}; largest range difference {np.abs(rng[:n] - rng_g[:n]).max():.3f} km; usable-flag mismatches {int((usable[:n] != use_g[:n]).sum())} of {usable[:n].size}")
assert np.abs(rng[:n] - rng_g[:n]).max() < 1.0 and (usable[:n] != use_g[:n]).sum() < 5, "geometry does not match GMAT"

# ---------------------------------------------------------------- sun direction (low-precision, about 0.01 deg), EarthMJ2000Eq
jd0 = (datetime(2028, 1, 1) - datetime(2000, 1, 1, 12)).total_seconds() / 86400.0
nd = jd0 + days
L = np.radians((280.460 + 0.9856474 * nd) % 360)
g = np.radians((357.528 + 0.9856003 * nd) % 360)
lam = L + np.radians(1.915) * np.sin(g) + np.radians(0.020) * np.sin(2 * g)
eps = np.radians(23.439 - 0.0000004 * nd)
sun = np.stack([np.cos(lam), np.cos(eps) * np.sin(lam), np.sin(eps) * np.sin(lam)], axis=1)   # unit vectors, N x 3

T7 = 7 * 1440
us = usable[:T7]
sel = np.nonzero(us)                                      # (t, ai, eo) of every usable link-minute in the first 7 days
uu = u[:T7][sel]
sn = sun[:T7][sel[0]]
ang_ai = np.degrees(np.arccos(np.clip(np.sum(uu * sn, axis=1), -1, 1)))   # sun angle from the AI receiver's line of sight (toward the EO satellite)
ang_eo = 180.0 - ang_ai                                    # and from the EO receiver's line of sight (toward the AI satellite)
emit("")
emit("A. Sun near the line of sight (usable link-minutes, first 7 days, three AGAP-1 and six EO satellites)")
emit(f"   usable link-minutes {len(ang_ai)}")
for lim in (0.5, 1, 2, 5, 10):
    emit(f"   sun within {lim:>4} deg of the line of sight: AGAP-1 receiving {100 * np.mean(ang_ai < lim):5.2f}% | EO receiving {100 * np.mean(ang_eo < lim):5.2f}%")
emit(f"   smallest sun angle: AGAP-1 receiving {ang_ai.min():.2f} deg, EO receiving {ang_eo.min():.2f} deg")

# ---------------------------------------------------------------- the links the scorer actually uses
def first_links(R=RMAX):
    t = case["t"][:N]
    use = (usable & (rng <= R))
    anyuse = use.any(axis=1)
    res = []
    for k in range(NEO):
        for to in case["obs"][k]:
            i = max(int(to / 60) - 1, 0)
            while i < N and t[i] < to:
                i += 1
            idx = np.nonzero(anyuse[i:, k])[0]
            if len(idx) == 0:
                continue
            j = i + idx[0]
            best, bn = None, None
            for nn in range(NAI):
                if not use[j, nn, k]:
                    continue
                w = nextpass(case["P"][nn], t[j] + ALLOW)
                if w is None:
                    continue
                if best is None or w + ALLOW < best:
                    best, bn = w + ALLOW, nn
            if bn is None:
                continue
            c = 0
            while j + c < N and use[j + c, bn, k]:
                c += 1
            res.append((j, bn, k, c))
    return res


fl = first_links()
emit("")
emit(f"B. The {len(fl)} links the baseline actually uses (first usable link after each observation, chosen AGAP-1 satellite)")
sun_used = []
for j, nn, k, c in fl:
    a = np.degrees(np.arccos(np.clip(np.dot(u[j, nn, k], sun[j]), -1, 1)))
    sun_used.append(a)
sun_used = np.array(sun_used)
emit(f"   sun angle at the start of the transfer, AGAP-1 receiving: min {sun_used.min():.1f} deg, 5th percentile {np.percentile(sun_used, 5):.1f}, median {np.median(sun_used):.1f}; within 5 deg: {int((sun_used < 5).sum())} of {len(sun_used)}; within 10 deg: {int((sun_used < 10).sum())}")
emit(f"   (EO receiving, for the return link, is 180 minus these angles)")

# ---------------------------------------------------------------- point-ahead, Doppler, limb separation, geometry over usable links
vt_u, vr_u, rg_u = vt[:T7][sel], vr[:T7][sel], rng[:T7][sel]
alpha = vt_u * 1e3 / C * 1e6                              # point-ahead angle in microradians (vt in km/s)
emit("")
emit("C. Dynamics and geometry of usable links (first 7 days)")
emit(f"   range: median {np.median(rg_u):.0f} km, 95th percentile {np.percentile(rg_u, 95):.0f} km, longest {rg_u.max():.0f} km; one-way light time at 5000 km {5000e3 / C * 1e3:.1f} ms")
emit(f"   relative transverse speed: median {np.median(vt_u):.2f} km/s, 95th percentile {np.percentile(vt_u, 95):.2f}, maximum {vt_u.max():.2f}")
emit(f"   point-ahead angle (transverse speed / c): median {np.median(alpha):.0f} urad, 95th percentile {np.percentile(alpha, 95):.0f}, maximum {alpha.max():.0f}")
emit(f"   relative radial speed: up to {np.abs(vr_u).max():.2f} km/s; Doppler shift up to {np.abs(vr_u).max() * 1e3 / LAM / 1e9:.1f} GHz ({LAM ** 2 * np.abs(vr_u).max() * 1e3 / LAM / C * 1e9:.3f} nm at 1550 nm; the published terminal types differ by 16 nm)")
ai_pos = ai[:T7][sel[0], sel[1], :]
nad = -ai_pos / np.linalg.norm(ai_pos, axis=1)[:, None]                            # AGAP-1 looking at the EO satellite: angle to the Earth's limb
eta = np.degrees(np.arccos(np.clip(np.sum(uu * nad, axis=1), -1, 1)))
rho = np.degrees(np.arcsin(RE / np.linalg.norm(ai_pos, axis=1)))
sep = eta - rho
emit(f"   angular separation between the line of sight and the Earth's surface limb, seen from the AGAP-1 satellite: minimum {sep.min():.1f} deg, 5th percentile {np.percentile(sep, 5):.1f}, median {np.median(sep):.1f} (100 km limb clearance enforced)")
eo_pos = eo[:T7][sel[0], sel[2], :]
nad_e = -eo_pos / np.linalg.norm(eo_pos, axis=1)[:, None]
eta_e = np.degrees(np.arccos(np.clip(np.sum((-uu) * nad_e, axis=1), -1, 1)))
sep_e = eta_e - np.degrees(np.arcsin(RE / np.linalg.norm(eo_pos, axis=1)))
emit(f"   seen from the EO satellite: minimum {sep_e.min():.1f} deg, 5th percentile {np.percentile(sep_e, 5):.1f}, median {np.median(sep_e):.1f}")
emit(f"   a negative separation means the target sits in front of the Earth's disk: the AGAP-1 receiver sees the EO satellite against the Earth for {100 * np.mean(sep < 0):.0f}% of usable link-minutes (the EO receiver, looking up at the AGAP-1 satellite, for {100 * np.mean(sep_e < 0):.0f}%)")
used_against_earth = 0
for j, nn, k, c in fl:
    p = ai[j, nn]
    eta_j = math.degrees(math.acos(max(-1, min(1, float(np.dot(u[j, nn, k], -p / np.linalg.norm(p)))))))
    if eta_j - math.degrees(math.asin(RE / np.linalg.norm(p))) < 0:
        used_against_earth += 1
emit(f"   for the {len(fl)} links the baseline uses: {used_against_earth} have the EO satellite against the Earth's disk at the start of the transfer, so the receiver field of view must keep Earth light out (background not in the margin)")

# ---------------------------------------------------------------- loss terms and the full budget
def dbm(w):
    return 10 * math.log10(w * 1000)


def fspl(r_km):
    return 20 * math.log10(4 * math.pi * r_km * 1e3 / LAM)


PH_E = H * C / LAM
S_REQ = dbm(1000 * 100e6 * PH_E)
emit("")
emit("D. Full budget at 5000 km and 100 Mbps: reference terminal (CubeISL as published) against what the AGAP-1 terminal must provide")
emit("   type: P published (Nonay et al. 2024), D derived here, A assumed here")
lines = [  # item, value dB (signed contribution to received power), type, note
    ("Free-space loss, 5000 km, 1550 nm", -fspl(5000), "D", "20 log10(4 pi R / lambda); checked against the paper's 143 km figure"),
    ("Transmit optical loss", -0.3, "P", "Table 2"),
    ("Receive optical loss", -1.5, "P", "Table 2"),
    ("Pointing loss, static and jitter", -2.0, "P", "Table 2 for the paper's own beam; a narrower beam tightens the pointing needed (section F)"),
    ("Point-ahead residual", -0.5, "A", f"{np.max(alpha):.0f} urad point-ahead must be applied (section F); 0.5 dB for the residual"),
    ("Extinction-ratio and receiver implementation loss", -1.0, "A", "the paper gives no figure"),
    ("Radiation and thermal degradation over the mission", -1.0, "A", "amplifier output and receiver aging; the paper: +25% power after 23 krad(Si)"),
    ("Detector split for tracking (data path)", 0.0, "A", "the paper's tracking path loses 5.2 dB; not stated for the data path, so shown as a sensitivity"),
]
loss_total = sum(v for _, v, _, _ in lines)
emit(f"   {'term':<52} {'dB':>8}  type  note")
for name, v, tp, note in lines:
    emit(f"   {name:<52} {v:>8.1f}  {tp}     {note}")
emit(f"   {'Total of the terms above':<52} {loss_total:>8.1f}")
MARGIN = 3.0
need_gain = S_REQ + MARGIN - loss_total               # required (Pt dBm + Gt + Gr)
emit(f"   Receiver requirement: 1000 photons per bit at 100 Mbps = {S_REQ:.1f} dBm (paper p. 595, P); design margin {MARGIN:.1f} dB (A)")
emit(f"   REQUIRED  Pt(dBm) + Gt(dB) + Gr(dB) >= {need_gain:.1f}")
ref = dbm(1.3) + 88.2 + 92.2
emit(f"   REFERENCE terminal: 31.1 + 88.2 + 92.2 = {ref:.1f}")
UP = need_gain - ref
emit(f"   UPLIFT the AGAP-1 terminal must provide: {UP:.1f} dB, a factor of {10 ** (UP / 10):.0f} in transmit power x transmit aperture area x receive aperture area")
emit(f"   with the 5.2 dB detector split on the data path: {UP + 5.2:.1f} dB")
emit("")
emit("E. Sensitivity of the uplift (dB) to the assumptions")
base = UP
for lab, d in (("design margin 3 dB to 6 dB", +3), ("design margin 3 dB to 0 dB", -3), ("no point-ahead residual allowance", -0.5), ("no radiation/thermal allowance", -1.0),
               ("receiver 500 photons per bit", -3.0), ("receiver 250 photons per bit", -6.0), ("receiver 100 photons per bit", -10.0), ("range 4000 km instead of 5000", 20 * math.log10(4 / 5)),
               ("rate 50 Mbps", -3.0), ("rate 25 Mbps", -6.0)):
    emit(f"   {lab:<40} {base + d:>6.1f} dB   ({d:+.1f})")
emit("")
emit("F. What the beam implies for pointing (derived from the paper's gain scaling: 88.2 dB at 14 mm, so the 1/e2 half-angle is 110 urad x 14 mm / D)")
emit(f"   {'transmit aperture':>18} {'beam half-angle':>16} {'error for 2 dB':>15} {'point-ahead / half-angle':>25} {'FoU 1 deg / half-angle':>23} {'fine-pointing reduction':>24}")
for D in (14, 30, 45, 60, 100):
    th = 110.0 * 14.0 / D
    emit(f"   {D:>15} mm {th:>13.0f} urad {0.48 * th:>12.0f} urad {np.max(alpha) / th:>23.1f}x {17453 / th:>21.0f}x {1745 / (0.48 * th):>22.0f}x")
emit(f"   The pointing loss is 8.686 (error / half-angle)^2 dB. Spacecraft body pointing is 0.1 deg (3 sigma) = 1745 urad, so the terminal's own fine pointing must remove that error by the factor in the last column, and the {np.max(alpha):.0f} urad point-ahead must be compensated (uncompensated it would cost 8.686 x (43 / half-angle)^2 dB, for example {8.686 * (43 / 34) ** 2:.0f} dB at 45 mm).")
emit("")
emit("G. Not in this budget")
emit("   Acquisition and tracking time; coding gain and the bit-error target; electrical power of the terminal; background from the Earth, and sun outage handling (section A and B give the occurrence).")
(HERE / "isl_full_link_budget_results.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\nwrote analysis\\isl_full_link_budget_results.txt")
