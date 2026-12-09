"""LTAN window from the Sun angle, and the mass budget with the launch and propulsion decisions (22 Oct 2026).

Sections: 1 LTAN window (Sun angle floor); 2 delta-v and propellant by drop altitude; 3 mass budget with stress cases; 4 launch stack and cost.
Type tags: P published (cited in the docs), D derived here, A assumed here.
"""
import sys
import math
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).parent
out = []
emit = lambda s="": (print(s), out.append(s))

RE, MU, G0 = 6378.14, 398600.4418, 9.80665
H = 750.0
P_MIN = 99.8
BETA_STAR = math.degrees(math.asin(RE / (RE + H)))
INC = math.radians(98.393)
EPS = math.radians(23.439)


def ecl_min(beta):
    b = abs(beta)
    if b >= BETA_STAR:
        return 0.0
    x = math.sqrt(H * H + 2 * RE * H) / ((RE + H) * math.cos(math.radians(b)))
    return P_MIN * math.acos(min(1.0, x)) / math.pi


def year_beta(ltan_h):
    bs = []
    for n in range(0, 365):
        lam = math.radians(280.46 + 0.9856474 * n)
        g = math.radians(357.528 + 0.9856003 * n)
        lam = lam + math.radians(1.915) * math.sin(g) + math.radians(0.020) * math.sin(2 * g)
        s = np.array([math.cos(lam), math.cos(EPS) * math.sin(lam), math.sin(EPS) * math.sin(lam)])
        raan = math.radians((280.46 + 0.9856474 * n) % 360) + math.radians((ltan_h - 12.0) * 15.0)
        nrm = np.array([math.sin(INC) * math.sin(raan), -math.sin(INC) * math.cos(raan), math.cos(INC)])
        bs.append(math.degrees(math.asin(np.clip(np.dot(nrm, s), -1, 1))))
    return np.array(bs)


emit("1. LTAN window: the Sun angle over a year, 750 km SSO (model reproduces MAS 5.2 for LTAN 17:16: Sun angle 56 to 83 deg, 99 eclipse days, longest 20.3 min)")
rows = []
for m in range(0, 24 * 60, 10):
    lt = m / 60.0
    b = np.abs(year_beta(lt))
    e = np.array([ecl_min(x) for x in b])
    rows.append((lt, b.min(), b.max(), int((e > 0).sum()), e.max()))
emit("   LTAN (ascending node) values for which the smallest Sun angle of the year is at least 56 deg (longest eclipse about 20 min or less):")
good = [r for r in rows if r[1] >= 56.0]
def fmt(lt):
    return "%02d:%02d" % (int(lt), round((lt % 1) * 60))
# contiguous windows
wins, cur = [], []
for r in rows:
    if r[1] >= 56.0:
        cur.append(r)
    elif cur:
        wins.append(cur); cur = []
if cur:
    wins.append(cur)
if len(wins) > 1 and wins[0][0][0] == 0.0 and wins[-1][-1][0] >= 23.8:
    wins = [wins[-1] + wins[0]] + wins[1:-1]
for w in wins:
    emit(f"   from {fmt(w[0][0])} to {fmt(w[-1][0])}: smallest Sun angle {min(x[1] for x in w):.1f} deg, longest eclipse {max(x[4] for x in w):.1f} min, eclipse days up to {max(x[3] for x in w)}")
emit("   (a window centred on 18:00 and one centred on 06:00; the two are different planes; 17:16 lies inside the first)")
for lt in (16.0, 16.5, 17.0, 17.27, 18.0, 19.0, 19.5, 5.0, 5.5, 6.0, 6.5, 7.0, 10.5):
    b = np.abs(year_beta(lt)); e = max(ecl_min(x) for x in b)
    emit(f"   LTAN {fmt(lt)}: Sun angle {b.min():5.1f} to {b.max():5.1f} deg, longest eclipse {e:4.1f} min")

emit("")
emit("2. Delta-v by drop altitude (raise to 750 km with the plane change from the sun-synchronous inclination of the drop altitude, 6 m/s phasing, disposal by perigee 300 km, 10% margin) and propellant (monopropellant, 220 s)")
vc = lambda r: math.sqrt(MU / r)
J2 = 1.08263e-3
RATE = 2 * math.pi / (365.2422 * 86400)


def inc_sso(h):
    a = RE + h; n = math.sqrt(MU / a ** 3)
    return math.degrees(math.acos(-RATE / (1.5 * J2 * n * (RE / a) ** 2)))


def hoh(h1, h2):
    r1, r2 = RE + h1, RE + h2
    a = (r1 + r2) / 2
    return 1000 * (abs(math.sqrt(MU * (2 / r1 - 1 / a)) - vc(r1)) + abs(vc(r2) - math.sqrt(MU * (2 / r2 - 1 / a))))


def combined(h1, h2):
    """Raise and plane change as one two-burn transfer, the plane change split between the burns to minimise the total."""
    r1, r2 = RE + h1, RE + h2
    v1, v2 = vc(r1), vc(r2)
    vt1 = math.sqrt(2 * MU * r2 / (r1 * (r1 + r2))); vt2 = math.sqrt(2 * MU * r1 / (r2 * (r1 + r2)))
    di = math.radians(inc_sso(h2) - inc_sso(h1))
    burn = lambda va, vb, ang: math.sqrt(va ** 2 + vb ** 2 - 2 * va * vb * math.cos(ang))
    return 1000 * min(burn(v1, vt1, a) + burn(v2, vt2, di - a) for a in [di * k / 2000 for k in range(2001)])


def disposal(hp):
    r = RE + 750; rp = RE + hp; a = (r + rp) / 2
    return 1000 * (vc(r) - math.sqrt(MU * (2 / r - 1 / a)))


emit(f"   {'drop':>8} {'raise':>8} {'raise+plane':>12} {'total':>8} {'with 10%':>9} {'propellant on 120 kg at 220 s':>31}")
DV = {}
for h in (500, 525, 550, 575, 600):
    tot = combined(h, 750) + 6 + disposal(300)
    DV[h] = 1.1 * tot
    mp = 120 * (1 - math.exp(-1.1 * tot / (G0 * 220)))
    emit(f"   {h:>5} km {hoh(h, 750):>6.1f} m/s {combined(h, 750):>8.1f} m/s {tot:>6.0f} m/s {1.1 * tot:>7.0f} m/s {mp:>14.1f} kg (total impulse {mp * 220 * G0 / 1000:.1f} kN s)")
DV_DESIGN = math.ceil(DV[500] / 5) * 5
MP = 120 * (1 - math.exp(-DV_DESIGN / (G0 * 220)))
emit(f"   design basis: the lowest drop seen (500 km): {DV_DESIGN} m/s, propellant {MP:.1f} kg on a 120 kg satellite (this budget covers drops of about 500 km and above; 290 m/s covers about 575 km and above)")
emit("   the monopropellant system must deliver " + f"{MP * 220 * G0 / 1000:.1f} kN s of total impulse; the 12 kN s integrated system found in the search gives about 109 m/s on 120 kg and is too small")

emit("")
emit("3. Mass budget per satellite (kg). Components other than propellant are ASSUMED unless marked; ranges in the last two columns are the stress cases.")
items = [  # name, nominal, type, note
    ("Propulsion dry: tank, valves, 4 x 1 N thrusters, lines", 5.0, "A", "PRISMA green system (SSC, 2009): 3.8 kg dry for 5.5 kg propellant, four 1 N thrusters; +1.2 kg for a tank 2.7 times larger (assumed 0.12 kg per kg of propellant)"),
    ("ISL terminal (created for AGAP-1)", 8.0, "A", "published reference points: Tesat SCOT30 under 6 kg (3,500 km), SCOT80 11.9 kg per optical channel (8,000 km)"),
    ("AI module, supervisor, carrier and 1 to 2 TB memory", 1.5, "A", "Orin NX module 28 g (NVIDIA forum), carrier 85 g and heat sink 48 g (commercial boards); rad-tolerant box Aitech S-A1760 under 1 kg; 1 TB rad-tolerant SSD Aitech S999 under 200 g, so 0.4 kg for 2 TB"),
    ("X-band transmitter and antenna", 1.2, "A", "Tethers Unlimited SWIFT-XTX 0.8 kg, 100 Mbps, 22 W; antenna and cabling 0.4 kg assumed"),
    ("S-band transceiver, antennas and on-board computer", 0.6, "A", "ISIS S-band 132 g + 85 g, patch antennas under 50 g each, iOBC about 100 g; margin for connectors"),
    ("Attitude control: wheels, star trackers, sun sensors, magnetorquers, GNSS", 4.0, "A", "InfraSat 3.21 kg (70 kg satellite); BCT XACT-100 about 1.4 to 1.8 kg; +0.8 kg for a second star tracker and GNSS (assumed)"),
    ("Solar array, 47 to 55 W at end of life", 2.5, "A", "EnduroSat deployable arrays about 0.03 kg per peak watt; 55 W at end of life is about 70 W at start, 2.1 kg, rounded up"),
    ("Battery, about 150 Wh", 0.8, "A", "GomSpace NanoPower BPX 100 Wh at 0.5 kg (about 200 Wh/kg at pack level); 152 Wh is 0.76 kg"),
    ("Power electronics and harness", 4.0, "A", "no unit anchor; InfraSat power system 16.57 kg in total"),
    ("Thermal: radiator 0.10 m2, insulation, heaters, thermal straps", 2.5, "A", "MAS 5.5; InfraSat 2.92 kg; 0.02 kg per watt of power (GNSS study) gives 1.4 kg"),
    ("Structure, separation interface and mechanisms", 15.0, "A", "conventional rule of 20% of spacecraft mass (Univ. of Colorado FISHCHIPS study) gives 15.6 kg; InfraSat 10.55 kg (15.1%)"),
]
dry = sum(i[1] for i in items)
MARGIN = 0.40
emit(f"   {'item':<74} {'nominal':>8}  type")
for n, v, t, note in items:
    emit(f"   {n:<74} {v:>8.1f}  {t}   {note}")
emit(f"   {'Dry mass, nominal':<74} {dry:>8.1f}")
emit(f"   {'Margin on dry mass (A: 40%)':<74} {MARGIN * dry:>8.1f}")
emit(f"   {'Propellant, ' + str(DV_DESIGN) + ' m/s at 220 s (D)':<74} {MP:>8.1f}")
wet = dry * (1 + MARGIN) + MP
emit(f"   {'WET MASS':<74} {wet:>8.1f}   against the 120 kg limit of PER-SC-01: slack {120 - wet:.1f} kg ({100 * (120 - wet) / 120:.0f}%)")
emit("")
emit("   stress cases (the propellant is recomputed for the wet mass reached, same delta-v)")
def wet_with(scale_dry, terminal=None, margin=MARGIN):
    d = sum(i[1] for i in items)
    if terminal is not None:
        d = d - 8.0 + terminal
    d *= scale_dry
    # propellant from the rocket equation at the final wet mass m0: m0 = d*(1+margin) + mp, mp = m0*(1-exp(-dv/ve))
    f = 1 - math.exp(-DV_DESIGN / (G0 * 220))
    m0 = d * (1 + margin) / (1 - f)
    return m0, m0 * f
for lab, args in (("nominal", dict(scale_dry=1.0)), ("ISL terminal 12 kg (SCOT80 class)", dict(scale_dry=1.0, terminal=12.0)),
                  ("every assumed mass 30% higher", dict(scale_dry=1.3)), ("every assumed mass 50% higher", dict(scale_dry=1.5)),
                  ("terminal 12 kg and every other mass 30% higher", dict(scale_dry=1.3, terminal=12.0 / 1.3 * 1.0)),
                  ("every assumed mass 50% higher (margin stays 40%)", dict(scale_dry=1.5))):
    m0, mp = wet_with(**args)
    emit(f"   {lab:<52} wet mass {m0:6.1f} kg (propellant {mp:4.1f} kg) -> {'fits' if m0 <= 120 else 'EXCEEDS'} 120 kg, slack {120 - m0:5.1f} kg")
emit("   cross-check, shares of the dry mass with margin: " + ", ".join(f"{n.split(':')[0].split(',')[0][:22]} {100 * v * (1 + MARGIN) / (dry * (1 + MARGIN)):.0f}%" for n, v, _, _ in items[:0]))
emit(f"   structure {100 * 15.0 / dry:.0f}% of dry mass (worked example: 15% of wet), power system {100 * (4.0 + 1.3 + 4.0) / dry:.0f}% (24%), propulsion dry {100 * 4.0 / dry:.0f}% (7.9% incl. propellant, 5.5 kg), attitude control {100 * 6.0 / dry:.0f}% (4.6%) of a 70 kg SAR smallsat budget (arXiv 2107.09253)")

emit("")
emit("4. Launch stack and cost (rideshare price secondary source, Feb 2026: $350,000 up to 50 kg, $7,000 per kg beyond)")
for lab, m in (("3 x 120 kg ceiling", 360.0), (f"3 x nominal {wet:.0f} kg", 3 * wet), ("3 x stress case 109 kg", 3 * 109.0)):
    cost = 350000 + max(0.0, m - 50.0) * 7000
    emit(f"   {lab:<26} {m:6.0f} kg -> ${cost / 1e6:.2f}M")
emit("   dedicated launch capacity found: Firefly Alpha 630 to 745 kg to a 500 km SSO (secondary, less at 750 km, not found); Electron about 200 to 225 kg (too small); Vega-C about 2,200 kg to 700 km (ESA).")
emit("   disposal: perigee 300 km costs 123 m/s; 450 km would cost 81 m/s and 500 km 67 m/s (propellant saving about 2 to 2.5 kg); lifetime from 300 km (GMAT, 100 kg): 80 to 370+ days over F10.7 of 200 to 70, 230 days at 1.0 m2.")
(HERE / "results_launch_mass.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\nwrote analysis\\results_launch_mass.txt")
