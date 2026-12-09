"""Power and thermal budget for one AGAP-1 satellite, with operations taken from the baseline GMAT run (S1E61_o0, S1E61POS_o0).

Sources: MAS 5.2 (loads, 55 W array, 100 Wh battery, 20 min eclipse, 30% depth of discharge), TLMR PER-PL-02 (AI module at most 25 W),
         data budget MAS 4.5, Tesat SCOT80 60-80 W, CubeISL paper (amplifier under 15 W for 1.3 W optical), thermal environment from the
         GSFC preferred practice 2301 (solar 1318 / 1367.5 / 1422 W/m2, albedo 0.25 / 0.30 / 0.35) and 237 +/- 21 W/m2 Earth emission scaled to orbit.
Type tags: P published or in the project docs, D derived here from GMAT or arithmetic, A assumed here.
"""
import sys
import math
from pathlib import Path
from datetime import datetime
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from isl_range_sweep import load, nextpass, PASS_RE, ts, NAI, NEO, ALLOW, OUT

out = []
emit = lambda s="": (print(s), out.append(s))
SIGMA = 5.670374e-8
RE = 6378.14
PERIOD_MIN = 99.8

# ============================================================ operations from GMAT
raw = np.loadtxt(OUT / "S1E61POS_o0_Pos.txt", skiprows=1)
days = raw[:, 0]
N = len(days)
st = raw[:, 1:].reshape(N, 9, 6)
pos, vel = st[:, :3, :3], st[:, :3, 3:]                         # the three AGAP-1 satellites only
jd = (datetime(2028, 1, 1) - datetime(2000, 1, 1, 12)).total_seconds() / 86400.0 + days
L = np.radians((280.460 + 0.9856474 * jd) % 360)
g = np.radians((357.528 + 0.9856003 * jd) % 360)
lam = L + np.radians(1.915) * np.sin(g) + np.radians(0.020) * np.sin(2 * g)
eps = np.radians(23.439 - 0.0000004 * jd)
sun = np.stack([np.cos(lam), np.cos(eps) * np.sin(lam), np.sin(eps) * np.sin(lam)], axis=1)

emit("POWER AND THERMAL BUDGET, one AGAP-1 satellite (750 km SSO, LTAN 17:16), operations from GMAT, 10 days from 1 Jan 2028")
emit("")
emit("1. Orbit environment from GMAT")
shadow = np.zeros((N, 3), dtype=bool)
beta = np.zeros((N, 3))
for a in range(3):
    r, v = pos[:, a, :], vel[:, a, :]
    rs = np.sum(r * sun, axis=1)
    perp = np.linalg.norm(r - rs[:, None] * sun, axis=1)
    shadow[:, a] = (rs < 0) & (perp < RE)
    h = np.cross(r, v)
    h /= np.linalg.norm(h, axis=1)[:, None]
    beta[:, a] = np.degrees(np.arcsin(np.clip(np.sum(h * sun, axis=1), -1, 1)))


def run_lengths(flags):
    out_, c = [], 0
    for x in flags:
        if x:
            c += 1
        elif c:
            out_.append(c); c = 0
    if c:
        out_.append(c)
    return out_


ecl = run_lengths(shadow[:, 0])
H_ORB = 750.0
BETA_STAR = math.degrees(math.asin(RE / (RE + H_ORB)))


def eclipse_min(beta_deg):
    if abs(beta_deg) >= BETA_STAR:
        return 0.0
    x = math.sqrt(H_ORB ** 2 + 2 * RE * H_ORB) / ((RE + H_ORB) * math.cos(math.radians(beta_deg)))
    return PERIOD_MIN * math.acos(min(1.0, x)) / math.pi


emit(f"   Sun angle to the orbit plane (beta): {abs(beta).min():.1f} to {abs(beta).max():.1f} deg over the 10 days (MAS 5.2: 56.5 to 83.5 deg over the year)")
emit(f"   eclipses in the GMAT window: {len(ecl)} ({100 * shadow.mean():.1f}% of the time); eclipses occur only when beta is below {BETA_STAR:.1f} deg, so 1 to 10 Jan 2028 is in the full-sunlight season")
emit("   eclipse duration against beta (analytic, cylindrical shadow, 750 km, 99.8 min orbit): " + ", ".join(f"{b} deg {eclipse_min(b):.1f} min" for b in (56.5, 58, 60, 62, 63.4)))
ECL_MAX = eclipse_min(56.5)
emit(f"   longest eclipse at beta = 56.5 deg: {ECL_MAX:.1f} min (MAS 5.2: 20 min), used below as the design eclipse")

# contacts with ground stations, per satellite, from the GMAT contact reports
def contacts(tag):
    res = {}
    for a in range(3):
        cur, d = None, {}
        for line in open(OUT / f"{tag}_Contacts_{chr(65 + a)}.txt", encoding="utf-8", errors="replace"):
            m = __import__("re").match(r"^Observer: (\S+)", line)
            if m:
                cur = m.group(1); d.setdefault(cur, []); continue
            m = PASS_RE.match(line)
            if m and cur:
                d[cur].append((ts(m.group(1), m.group(2)), ts(m.group(3), m.group(4))))
        res[a] = d
    return res


ct = contacts("S1E61_o0")
stations = ["GS_QC", "GS_ILOILO", "GS_DAVAO", "GS_SVALBARD", "GS_TROLL"]


def union(iv):
    iv = sorted(iv)
    tot, cs, ce = 0.0, None, None
    for s_, e_ in iv:
        if s_ >= 7 * 86400:
            continue
        e_ = min(e_, 7 * 86400)
        if cs is None:
            cs, ce = s_, e_
        elif s_ <= ce:
            ce = max(ce, e_)
        else:
            tot += ce - cs; cs, ce = s_, e_
    if cs is not None:
        tot += ce - cs
    return tot


emit("")
emit("2. Ground contact per satellite per day (GMAT contact windows, first 7 days, 10 deg minimum elevation)")
per_sat = {}
for a in range(3):
    tot = union([p for s_ in stations for p in ct[a][s_]])
    per_sat[a] = tot / 7 / 3600
    parts = ", ".join(f"{s_.replace('GS_', '').title()} {union(ct[a][s_]) / 7 / 3600:.2f} h" for s_ in stations)
    npass = sum(1 for s_ in stations for p in ct[a][s_] if p[0] < 7 * 86400) / 7
    emit(f"   AGAP-1 {chr(65 + a)}: {per_sat[a]:.2f} h/day in contact with any station ({parts}); {npass:.1f} passes/day")
CONTACT_H = float(np.mean(list(per_sat.values())))
emit(f"   mean {CONTACT_H:.2f} h/day (MAS 7.2: about 4.4 h; MAS 5.2 table assumed 2.2 h)")

# links and passes actually used by the baseline (same scoring as the sweep)
case = load("S1E61_o0")
t, use, P = case["t"], case["use"], case["P"]
anyuse = use.any(axis=1)
used = []
for k in range(NEO):
    for to in case["obs"][k]:
        i = max(int(to / 60) - 1, 0)
        while i < len(t) and t[i] < to:
            i += 1
        idx = np.nonzero(anyuse[i:, k])[0]
        if len(idx) == 0:
            continue
        j = i + idx[0]
        best, bn, bt = None, None, None
        for n in range(NAI):
            if not use[j, n, k]:
                continue
            w = nextpass(P[n], t[j] + ALLOW)
            if w is None:
                continue
            if best is None or w + ALLOW < best:
                best, bn, bt = w + ALLOW, n, t[j] + ALLOW + w
        if bn is not None:
            used.append((bn, bt))
scenes_per_sat_day = np.array([sum(1 for n, _ in used if n == a) / 7 for a in range(3)])
passes_used = {}
for n, bt in used:
    for ps, pe in sorted(P[n]):
        if ps <= bt <= pe + 1e-6:
            passes_used.setdefault(n, set()).add(ps)
            break
pass_per_day = np.array([len(passes_used.get(a, ())) / 7 for a in range(3)])
emit("")
emit("3. Use of the satellites by the baseline (51 observations in 7 days)")
emit(f"   scenes received per satellite per day: {', '.join(f'{x:.2f}' for x in scenes_per_sat_day)} (mean {scenes_per_sat_day.mean():.2f}, busiest {scenes_per_sat_day.max():.2f})")
emit(f"   ground passes used for delivery per satellite per day: {', '.join(f'{x:.2f}' for x in pass_per_day)} (busiest {pass_per_day.max():.2f})")

# link time available per satellite per day (any usable ISL), for the upper-bound case
isl_h = []
for a in range(3):
    u = use[:7 * 1440, a, :].any(axis=1)
    isl_h.append(u.sum() / 7 / 60)
emit(f"   time with a usable ISL to any EO satellite: {', '.join(f'{x:.2f}' for x in isl_h)} h/day per satellite (MAS 5.2 table assumed 4.87 h)")
ISL_FULL_H = float(np.mean(isl_h))

# ============================================================ power budget
V_GB, RATE_MBPS = 1.3, 100.0
xfer_s = 8000 * V_GB / RATE_MBPS
SC_BUSY = float(scenes_per_sat_day.max())
PASS_BUSY = float(pass_per_day.max())
FACTOR = 3.0                                              # A: allowance on the derived on-times
ACQ_MIN, ISL_MARGIN_MIN = 5.0, 3.0                        # A: acquisition allowance and margin per scene, minutes
AI_PER_SCENE_MIN = ALLOW / 60 + 3.0                       # allowance of 10 min plus 3 min warm-up (A)
ISL_PER_SCENE_MIN = ACQ_MIN + xfer_s / 60 + ISL_MARGIN_MIN
XB_OVERHEAD_S = 120.0                                     # A: pointing and handshake per used pass
product_gb = 0.03 * V_GB
loads_on = {"bus": 25.0, "srx": 2.0, "ai": 25.0, "xb": 20.0, "stx": 5.0}

def xband_min(raw_share):
    gb = SC_BUSY * (product_gb + raw_share * V_GB)
    return (gb * 8000 / 100.0 + PASS_BUSY * XB_OVERHEAD_S) / 60

on = {"ai": SC_BUSY * AI_PER_SCENE_MIN, "isl": SC_BUSY * ISL_PER_SCENE_MIN, "xb": xband_min(0.10), "stx": CONTACT_H * 60}
emit("")
emit("4. On-time per day for the busiest satellite (D from section 3; allowances A)")
emit(f"   AI module: {SC_BUSY:.2f} scenes x ({AI_PER_SCENE_MIN:.0f} min = 10 min allowance + 3 min warm-up) = {on['ai']:.0f} min/day = {100 * on['ai'] / 1440:.1f}%   (MAS table: 25%)")
emit(f"   ISL terminal: {SC_BUSY:.2f} scenes x ({ISL_PER_SCENE_MIN:.1f} min = {ACQ_MIN:.0f} acquisition + {xfer_s / 60:.1f} transfer + {ISL_MARGIN_MIN:.0f} margin) = {on['isl']:.0f} min/day = {100 * on['isl'] / 1440:.1f}%   (MAS table: 20%; all usable links: {100 * ISL_FULL_H / 24:.0f}%)")
emit(f"   X-band: products {SC_BUSY * product_gb:.2f} GB + 10% raw comparison frames {SC_BUSY * 0.1 * V_GB:.2f} GB at 100 Mbps, plus {XB_OVERHEAD_S:.0f} s on each of {PASS_BUSY:.2f} passes = {on['xb']:.1f} min/day = {100 * on['xb'] / 1440:.2f}%   (MAS table: 9%)")
emit(f"            if every scene were also downlinked raw: {xband_min(1.0):.0f} min/day = {100 * xband_min(1.0) / 1440:.1f}%")
emit(f"   S-band transmitter: during ground contact, {on['stx']:.0f} min/day = {100 * on['stx'] / 1440:.1f}%   (MAS table: 9%)")

DUTY = {k: min(1.0, FACTOR * v / 1440) for k, v in on.items()}
DUTY["stx"] = on["stx"] / 1440            # contact-limited already: it can only transmit while a station is in view
emit(f"   budgeted duty cycle = {FACTOR:.0f} x the derived on-time for the scene-driven loads (A: covers retries, unscheduled passes, tests): AI {100 * DUTY['ai']:.1f}%, ISL {100 * DUTY['isl']:.1f}%, X-band {100 * DUTY['xb']:.1f}%; S-band transmitter {100 * DUTY['stx']:.1f}% (all contact time, no factor)")


def budget(p_isl, label=""):
    avg = {"bus": loads_on["bus"], "srx": loads_on["srx"], "ai": loads_on["ai"] * DUTY["ai"], "isl": p_isl * DUTY["isl"], "xb": loads_on["xb"] * DUTY["xb"], "stx": loads_on["stx"] * DUTY["stx"]}
    peak = sum(loads_on.values()) + p_isl
    a = sum(avg.values())
    return avg, a, peak


EFF_B, MARGIN_SA, DOD, BATT = 0.9, 1.10, 0.30, 100.0       # A: battery round trip; MAS: 10% margin implied by 55 W, 30% DoD, 100 Wh
emit("")
emit("5. Power budget (one satellite)")
emit("   load                     power when on   MAS duty   MAS average   budgeted duty   budgeted average")
mas = {"bus": (25, 1.0), "srx": (2, 1.0), "ai": (25, 0.25), "isl": (15, 0.20), "xb": (20, 0.09), "stx": (5, 0.09)}
names = {"bus": "Bus (computer, ADCS, thermal, losses)", "srx": "S-band receiver", "ai": "AI module", "isl": "ISL terminal (placeholder 15 W)", "xb": "X-band transmitter", "stx": "S-band transmitter"}
avg15, a15, pk15 = budget(15.0)
duty_b = {"bus": 1.0, "srx": 1.0, "ai": DUTY["ai"], "isl": DUTY["isl"], "xb": DUTY["xb"], "stx": DUTY["stx"]}
for k in ("bus", "srx", "ai", "isl", "xb", "stx"):
    pw = 15.0 if k == "isl" else loads_on[k]
    emit(f"   {names[k]:<40} {pw:>5.0f} W   {100 * mas[k][1]:>6.0f}%   {mas[k][0] * mas[k][1]:>8.1f} W   {100 * duty_b[k]:>9.1f}%   {avg15[k]:>12.2f} W")
emit(f"   {'Total':<40} {pk15:>5.0f} W peak {'':>6}   {38.6:>8.1f} W {'':>13}   {a15:>12.2f} W")
emit("")
T_SUN = PERIOD_MIN - ECL_MAX


def need(avg_w, peak_w):
    sa = MARGIN_SA * avg_w * (T_SUN + ECL_MAX / EFF_B) / T_SUN
    return sa


emit("   The MAS table's average (38.6 W) and the budgeted average are far apart because the MAS duty cycles were placeholders; the array and battery are then set by:")
emit(f"   array at end of life = 1.10 x average x (1 + eclipse / (sunlit x 0.9)) = {need(a15, pk15):.0f} W with budgeted duty; {need(38.6, 92):.0f} W reproduces the MAS 55 W")
emit("")
emit("6. What the ISL terminal's power does to the satellite (budgeted duty; scheduled event in eclipse)")
emit("   Event in eclipse: baseline loads (bus + S-band receiver) for the 20 min eclipse, plus one scene event of 10 min with the AI module, terminal, S-band transmitter and X-band on.")
emit(f"   {'terminal power':>15} {'total peak':>11} {'average':>9} {'array EOL':>10} {'eclipse event energy':>21} {'needs battery':>14} {'heat avg':>9}")
for p in (15, 35, 60, 80):
    avg, a, pk = budget(float(p))
    ev = (loads_on['bus'] + loads_on['srx']) * ECL_MAX / 60 + (loads_on['ai'] + p + loads_on['stx'] + loads_on['xb']) * 10 / 60
    emit(f"   {p:>13} W {pk:>9.0f} W {a:>7.1f} W {need(a, pk):>8.0f} W {ev:>17.1f} Wh {ev / DOD:>11.0f} Wh {a:>7.1f} W")
p_max_arr = None
for p in np.arange(10, 200, 0.5):
    avg, a, pk = budget(float(p))
    if need(a, pk) > 55.0:
        break
    p_max_arr = p
p_max_bat = None
for p in np.arange(10, 300, 0.5):
    ev = (loads_on['bus'] + loads_on['srx']) * ECL_MAX / 60 + (loads_on['ai'] + p + loads_on['stx'] + loads_on['xb']) * 10 / 60
    if ev > DOD * BATT:
        break
    p_max_bat = p
emit(f"   Largest terminal power that keeps the 55 W array: {p_max_arr:.0f} W; that keeps the 100 Wh battery within 30% depth of discharge for the eclipse event: {p_max_bat:.0f} W.")
emit(f"   Even with the terminal on for every usable link ({100 * ISL_FULL_H / 24:.0f}% duty): the average at 35 W is {a15 - avg15['isl'] + 35 * ISL_FULL_H / 24:.1f} W, array {need(a15 - avg15['isl'] + 35 * ISL_FULL_H / 24, 0):.0f} W; at 80 W {a15 - avg15['isl'] + 80 * ISL_FULL_H / 24:.1f} W, array {need(a15 - avg15['isl'] + 80 * ISL_FULL_H / 24, 0):.0f} W.")
POW = dict(a15=a15, p_max_arr=p_max_arr, p_max_bat=p_max_bat)

# ============================================================ thermal budget
emit("")
emit("7. Thermal environment (GSFC GD-AP-2301: solar 1422 / 1318 W/m2, albedo 0.35 / 0.25, Earth emission 267 / 214 W/m2 at the surface; scaled to 750 km by (RE / r)^2 as in the MIT 16.851 lecture)")
R_ORB = 7128.14
scale = (RE / R_ORB) ** 2
rho = math.asin(RE / R_ORB)
F_E = (2 / math.pi) * (rho / 2 - math.sin(2 * rho) / 4)      # view factor of a plate whose normal is 90 deg from nadir
env = {"hot": dict(S=1422.0, alb=0.35, ir=267.0 * scale), "cold": dict(S=1318.0, alb=0.25, ir=214.0 * scale)}   # GSFC GD-AP-2301: winter 1422 / summer 1318 W/m2, albedo 0.35 hot / 0.25 cold, Earth emission 267 (winter, albedo 0.25) to 214 (summer, albedo 0.35) W/m2 at the surface
emit(f"   Earth emission at orbit: hot {env['hot']['ir']:.0f}, cold {env['cold']['ir']:.0f} W/m2 (surface value x {scale:.2f}); Earth angular radius {math.degrees(rho):.1f} deg")
emit(f"   Layout (MAS 5.3: fixed array on the sunward side, so on the orbit normal facing the Sun): radiator on the opposite face, normal 90 deg from nadir at every point of the orbit;")
emit(f"   it sees no direct Sun (beta is at most 84 deg and the Sun stays on the array side) and a view factor of {F_E:.3f} to the Earth (derived), the rest deep space (A: layout).")
EPS, ALPHA_EOL, K_ALB = 0.85, 0.25, 0.5                        # A: radiator emissivity, end-of-life solar absorptance, sunlit share of the visible Earth
for case_, e in env.items():
    e["q_abs"] = EPS * F_E * e["ir"] + ALPHA_EOL * F_E * e["alb"] * e["S"] * K_ALB
    emit(f"   {case_:>4} case: environment absorbed by the radiator {e['q_abs']:.0f} W/m2 (emissivity {EPS}, end-of-life absorptance {ALPHA_EOL}, albedo on {K_ALB:.0%} of the visible Earth)")

emit("")
emit("8. Heat to reject (electrical power becomes heat; the 1.3 W class of optical output and the RF output are neglected, conservative)")
Q_AVG_HOT = a15
rows = []
for p in (15, 35, 60, 80):
    avg, a, pk = budget(float(p))
    rows.append((p, a, pk))
emit(f"   {'terminal':>9} {'day average':>12} {'all-on peak':>12}")
for p, a, pk in rows:
    emit(f"   {p:>7} W {a:>10.1f} W {pk:>10.0f} W")
emit("")
emit("9. Radiator area (hot case, absorbed environment above; area = heat / (emission at the limit temperature - absorbed))")
emit(f"   {'heat to reject':>15} " + " ".join(f"{'T<=' + str(T) + ' C':>11}" for T in (30, 40, 50)))
for q in (30, 40, 60, 92, 112, 157):
    cells = []
    for T in (30, 40, 50):
        net = EPS * SIGMA * (T + 273.15) ** 4 - env["hot"]["q_abs"]
        cells.append(f"{q / net:>9.2f} m2")
    emit(f"   {q:>13} W " + " ".join(cells))
emit("   Size to the day-average heat, with the thermal capacity of the satellite absorbing the short peaks (section 11), not to the all-on peak.")
emit("")
emit("10. Cold case: heater power to hold a minimum temperature (minimum dissipation = bus + S-band receiver, eclipse, cold environment)")
Q_MIN = loads_on["bus"] + loads_on["srx"]
A_BODY, EPS_MLI = 1.5, 0.03                                    # A: other surface area and effective emittance of the insulation
emit(f"   other surfaces: {A_BODY} m2 of insulation at effective emittance {EPS_MLI} (A) lose heat as well; the bus 25 W already includes thermal control (MAS 5.2)")
emit(f"   {'radiator area':>14} " + " ".join(f"{'Tmin ' + str(T) + ' C':>13}" for T in (-10, 0, 10)))
for A in (0.10, 0.15, 0.20, 0.30):
    cells = []
    for T in (-10, 0, 10):
        Tk = T + 273.15
        loss = EPS * SIGMA * A * Tk ** 4 - env["cold"]["q_abs"] * A + EPS_MLI * SIGMA * A_BODY * Tk ** 4
        cells.append(f"{max(0.0, loss - Q_MIN):>10.1f} W")
    emit(f"   {A:>12.2f} m2 " + " ".join(cells))
emit("")
emit("11. Transients (lumped, adiabatic upper bound; masses are assumptions)")
C_SAT = 120 * 700.0
emit(f"   whole satellite {C_SAT / 1000:.0f} kJ/K (120 kg at 700 J/kgK, A): a 20 min eclipse with a 30 W imbalance changes the mean temperature by {30 * 1200 / C_SAT:.2f} K")
for nm, m_kg, w in (("AI module and carrier", 1.0, 25 + 5), ("ISL terminal, 5 kg", 5.0, 35 + 5), ("ISL terminal, 5 kg at 80 W", 5.0, 80)):
    de = w * 600
    emit(f"   {nm:<28} {w} W for a 10 min event: {de / 1000:.0f} kJ into {m_kg:.0f} kg x 900 J/kgK = {de / (m_kg * 900):.1f} K rise with no heat path (upper bound)")
emit("")
emit("12. Limits used and not used")
emit("   Orin NX: SoC junction -25 to 105 C and a reported cold-boot problem near -25 C (NVIDIA forum threads, secondhand; the module datasheet is not in the project, only the 2-page brief).")
emit("   Not set here: battery, laser amplifier and receiver temperature limits (assumed 0 to 40 C battery, 0 to 50 C optics for the cold-case table), radiator coating data, the terminal's mass and baseplate temperature.")
emit("")
emit("13. Figures quoted in the documents (60 W terminal allocation)")
avg60, a60, pk60 = budget(60.0)
emit(f"   average {a60:.1f} W, peak {pk60:.0f} W, array {need(a60, pk60):.1f} W at end of life (55 W kept: margin {55 - need(a60, pk60):.1f} W = {100 * (55 / need(a60, pk60) - 1):.0f}%)")
emit(f"   sustained peak through the eclipse: {pk60 * ECL_MAX / 60:.1f} Wh, battery {pk60 * ECL_MAX / 60 / DOD:.0f} Wh at 30% depth of discharge")
ready = a60 - avg60['isl'] + 60 * ISL_FULL_H / 24
emit(f"   terminal kept ready for every usable link ({100 * ISL_FULL_H / 24:.0f}% duty): average {ready:.1f} W, array {need(ready, 0):.0f} W")
def area_at(q, T):
    return q / (EPS * SIGMA * (T + 273.15) ** 4 - env['hot']['q_abs'])
emit(f"   hot-case environment on the radiator {env['hot']['q_abs']:.1f} W/m2, cold {env['cold']['q_abs']:.1f} W/m2; Earth emission at orbit hot {env['hot']['ir']:.0f}, cold {env['cold']['ir']:.0f} W/m2")
for q, lab in ((a60, "day average"), (ready, "terminal kept ready"), (pk60, "all-on peak")):
    emit(f"   radiator area for {q:.1f} W ({lab}): " + ", ".join(f"{area_at(q, T):.3f} m2 at {T} C" for T in (30, 40, 50)))
A0 = 0.10
net40 = EPS * SIGMA * 313.15 ** 4 - env['hot']['q_abs']
Tavg = ((a60 / A0 + env['hot']['q_abs']) / (EPS * SIGMA)) ** 0.25 - 273.15
emit(f"   0.10 m2: capacity at 40 C {A0 * net40:.0f} W, temperature at the day average {Tavg:.0f} C, margin {100 * (A0 * net40 / a60 - 1):.0f}%")
for A in (0.10, 0.15, 0.33):
    cells = []
    for T in (-10, 0, 10):
        Tk = T + 273.15
        loss = EPS * SIGMA * A * Tk ** 4 - env["cold"]["q_abs"] * A + EPS_MLI * SIGMA * A_BODY * Tk ** 4
        cells.append(max(0.0, loss - Q_MIN))
    emit(f"   cold-case heater at {A:.2f} m2: " + ", ".join(f"{c:.1f} W at {T} C" for c, T in zip(cells, (-10, 0, 10))))
emit(f"   transients, adiabatic: AI module 1 kg at 25 W for 10 min {25 * 600 / 900:.0f} K; ISL terminal 5 kg at 60 W for 10 min {60 * 600 / (5 * 900):.1f} K; whole satellite, 104 W excess for 10 min {(pk60 - a60) * 600 / C_SAT:.2f} K; 20 min eclipse with 30 W imbalance {30 * 1200 / C_SAT:.2f} K")
(HERE / "power_thermal_budget_results.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\nwrote analysis\\power_thermal_budget_results.txt")
