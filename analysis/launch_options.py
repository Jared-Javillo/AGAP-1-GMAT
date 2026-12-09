"""Launch options study (SDD 11.2.4 and 12.3): delta-v, propellant and wet mass against the rideshare drop altitude.
A rideshare to sun-synchronous orbit (SSO) drops satellites at the SSO inclination of the drop altitude (97.40 deg at 500 km, 98.39 deg at 750 km),
so reaching the 750 km SSO needs an altitude raise AND a plane change. The two are done as one two-burn transfer with the plane change split
between the burns to minimise the total (the first burn at the drop altitude, the second at 750 km).
Other budget items are those of the SDD: phasing 6 m/s, disposal 123 m/s, 10% margin; Isp 220 s; dry mass plus margin 63.1 kg; tank sized for 120 kg.
Run: py launch_options.py     Writes results_launch_options.txt next to this file."""
import math
from pathlib import Path
MU = 398600.4418; RE = 6378.14; J2 = 1.08263e-3; G0 = 9.80665
RATE = 2 * math.pi / (365.2422 * 86400)
TARGET = 750.0
def inc_sso(h):
    a = RE + h; n = math.sqrt(MU / a ** 3)
    return math.degrees(math.acos(-RATE / (1.5 * J2 * n * (RE / a) ** 2)))
def burn(v_a, v_b, ang):
    return math.sqrt(v_a ** 2 + v_b ** 2 - 2 * v_a * v_b * math.cos(ang))
def transfer(h1, h2=TARGET):
    r1, r2 = RE + h1, RE + h2
    v1, v2 = math.sqrt(MU / r1), math.sqrt(MU / r2)
    vt1 = math.sqrt(2 * MU * r2 / (r1 * (r1 + r2))); vt2 = math.sqrt(2 * MU * r1 / (r2 * (r1 + r2)))
    di = math.radians(inc_sso(h2) - inc_sso(h1))
    raise_only = (burn(v1, vt1, 0) + burn(v2, vt2, 0)) * 1000
    plane_only = 2 * v2 * math.sin(di / 2) * 1000
    best = min(((burn(v1, vt1, a) + burn(v2, vt2, di - a)) * 1000, a) for a in [di * k / 2000 for k in range(2001)])
    return raise_only, plane_only, best[0], math.degrees(best[1])
PHASING, DISPOSAL, MARGIN, ISP, DRY = 6.0, 123.0, 0.10, 220.0, 63.1
VE = ISP * G0
lines = ["Launch options: delta-v, propellant and mass against the rideshare drop altitude (SDD 12.3). Target orbit 750 km sun-synchronous.",
         "Raise and plane change are one combined two-burn transfer; the sum of the separate burns is shown for comparison. Isp 220 s, dry mass with margin 63.1 kg, disposal 123 m/s, phasing 6 m/s, 10% margin.", "",
         f"{'drop km':>8s} {'SSO inc':>8s} {'raise':>7s} {'plane':>7s} {'sum':>7s} {'combined':>9s} {'budget':>7s} {'prop nominal':>13s} {'prop, 120 kg tank':>18s} {'wet nominal':>12s}"]
rows = []
for h in (500, 525, 550, 575, 600, 650, 700, 750):
    r, p, c, a = transfer(h)
    total = (c + PHASING + DISPOSAL) * (1 + MARGIN)
    pn = DRY * (math.exp(total / VE) - 1); pt = 120 * (1 - math.exp(-total / VE))
    rows.append((h, total)); lines.append(f"{h:8d} {inc_sso(h):8.2f} {r:7.1f} {p:7.1f} {r + p:7.1f} {c:9.1f} {total:7.0f} {pn:11.1f} kg {pt:15.1f} kg {DRY + pn:10.1f} kg")
lines += ["", "For reference, the SDD budget of 290 m/s counts the raise from 500 km (135 m/s) with no plane change:",
          f"  raise 135 + phasing 6 + disposal 123 = 264, with 10% margin 290 m/s; propellant {DRY * (math.exp(290 / VE) - 1):.1f} kg nominal, {120 * (1 - math.exp(-290 / VE)):.1f} kg for the 120 kg tank."]
Path(__file__).with_name("results_launch_options.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
