"""First-order optical ISL link budget for AGAP-1 (reference terminal = DLR CubeISL as published) and the uplift a terminal created for AGAP-1 must provide.

Sources (all from papers/Nonay_2024_CubeISL.pdf, JOCN 16(5), 2024):
  - EDFA output 1.3 W (+31 dBm); Tx aperture 1.4 cm (gain 88.2 dB in Table 2), Rx aperture 2.0 cm (gain 92.2 dB, Table 2)
  - optical loss Tx -0.3 dB, Rx -1.5 dB; pointing loss -2.0 dB (Table 2, LCT-LCT ISL tracking column)
  - APD data receiver: about 1000 photons per bit for 100 Mbps (p. 595); wavelengths 1537 and 1553 nm
Everything labelled ASSUMED is this study's, not the paper's.
No atmosphere term: both ends are in orbit. Range in km.
"""
import sys
import math
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).parent
H, C = 6.62607e-34, 299792458.0
LAM = 1.55e-6
PH_E = H * C / LAM


def dbm(w):
    return 10 * math.log10(w * 1000)


def fspl(r_km, lam=LAM):
    return 20 * math.log10(4 * math.pi * r_km * 1e3 / lam)


def need_dbm(rate_bps, photons_per_bit):
    return dbm(photons_per_bit * rate_bps * PH_E)


PT_W, G_TX, G_RX = 1.3, 88.2, 92.2
L_TX, L_RX, L_PT = 0.3, 1.5, 2.0
PPB, RATE, MARGIN = 1000, 100e6, 3.0       # MARGIN is ASSUMED (design margin)

out = []
emit = lambda s="": (print(s), out.append(s))


def received(r_km, pt=PT_W, gtx=G_TX, grx=G_RX, extra_loss=0.0):
    return dbm(pt) - L_TX + gtx - L_PT - fspl(r_km) + grx - L_RX - extra_loss


emit("ISL LINK BUDGET, first order. Reference terminal = DLR CubeISL as published; wavelength 1550 nm; no atmosphere (both ends in orbit).")
emit("")
chk = 0.0 - 0.3 + 88.2 - 2.0 - fspl(142.9) - 8.2 - 10.3 + 92.2 - 1.5 - 5.2
emit(f"0. Method check: the paper's Table 2, LCT-LCT ISL tracking column at 142.9 km (0 dBW, atmosphere -8.2, scintillation -10.3, split -5.2) gives -88.5 dBW at the detector; this script's arithmetic gives {chk:.1f} dBW (free-space loss {fspl(142.9):.1f} dB against the paper's 241.4 dB).")
emit("")
emit("1. Budget for the reference terminal at 100 Mbps (APD, about 1000 photons per bit)")
emit(f"   {'item':<42} {'1500 km':>10} {'5000 km':>10}   source")
rows = [("Transmit mean power (1.3 W)", lambda r: dbm(PT_W), "dBm", "paper, EDFA output"),
        ("Transmit optical loss", lambda r: -L_TX, "dB", "paper Table 2"),
        ("Transmit antenna gain (14 mm)", lambda r: G_TX, "dB", "paper Table 2"),
        ("Pointing loss", lambda r: -L_PT, "dB", "paper Table 2 (ISL tracking column)"),
        ("Free-space loss", lambda r: -fspl(r), "dB", "20 log10(4 pi R / lambda)"),
        ("Receive antenna gain (20 mm)", lambda r: G_RX, "dB", "paper Table 2"),
        ("Receive optical loss", lambda r: -L_RX, "dB", "paper Table 2")]
for name, f, unit, src in rows:
    emit(f"   {name:<42} {f(1500):>8.1f} {unit:<2}{f(5000):>6.1f} {unit:<2} {src}")
pr15, pr50 = received(1500), received(5000)
req = need_dbm(RATE, PPB)
emit(f"   {'Received power at the detector':<42} {pr15:>8.1f} dBm{pr50:>6.1f} dBm")
emit(f"   {'Required power, 1000 photons/bit at 100 Mbps':<42} {req:>8.1f} dBm{req:>6.1f} dBm   paper p. 595 (photon energy {PH_E * 1e19:.2f}e-19 J)")
emit(f"   {'Link margin':<42} {pr15 - req:>8.1f} dB {pr50 - req:>6.1f} dB")
emit(f"   {'Design margin (ASSUMED)':<42} {MARGIN:>8.1f} dB {MARGIN:>6.1f} dB")
emit(f"   {'Uplift the terminal must provide':<42} {MARGIN - (pr15 - req):>8.1f} dB {MARGIN - (pr50 - req):>6.1f} dB   (shortfall including the design margin)")
emit("   If the data path shared the 5.2 dB detector split of the paper's tracking path (not stated for data), every figure above is 5.2 dB worse.")
UP5 = MARGIN - (pr50 - req)
emit("")
emit("2. Uplift needed against range (100 Mbps, same loss terms, 3 dB margin)")
emit(f"   {'range':>7} {'free-space loss':>16} {'uplift needed':>14}   range requirements met (MAS 6.1 sweep)")
met = {1500: "no", 2000: "no", 2500: "no", 3000: "no", 3500: "RSP-04 only", 4000: "yes", 4500: "yes", 5000: "yes"}
for r in (1500, 2000, 2500, 3000, 3500, 4000, 4500, 5000):
    emit(f"   {r:>5} km {fspl(r):>13.1f} dB {MARGIN - (received(r) - req):>11.1f} dB   {met[r]}")
emit("")
emit("3. Uplift needed against data rate at 5000 km (receiver sensitivity scales with rate)")
emit(f"   {'rate':>9} {'required power':>15} {'uplift needed':>14}   note")
for rate, note in ((100e6, "specification"), (87e6, "shortest window, 1.3 GB in 2 min"), (50e6, ""), (25e6, ""), (10e6, "")):
    rq = need_dbm(rate, PPB)
    emit(f"   {rate / 1e6:>6.0f} Mbps {rq:>12.1f} dBm {MARGIN - (pr50 - rq):>11.1f} dB   {note}")
emit("")
emit("4. Uplift needed against receiver sensitivity at 5000 km, 100 Mbps (ASSUMED values; the paper gives only 1000 photons per bit)")
emit(f"   {'photons/bit':>12} {'required power':>15} {'uplift needed':>14}")
for ppb in (1000, 500, 250, 100, 50):
    rq = need_dbm(RATE, ppb)
    emit(f"   {ppb:>12} {rq:>12.1f} dBm {MARGIN - (pr50 - rq):>11.1f} dB")
emit("   Achievable photons per bit for a better receiver or coding at this rate are not sourced here.")
emit("")
emit("5. Return direction (AGAP-1 to the EO satellite: acknowledgements and commands), reference terminal at 5000 km")
for rate in (1e6, 100e3):
    rq = need_dbm(rate, PPB)
    emit(f"   {rate / 1e3:>7.0f} kbps: required {rq:.1f} dBm, margin {pr50 - rq:+.1f} dB (uplift against the 3 dB design margin {MARGIN - (pr50 - rq):+.1f} dB)")
emit("")
emit("6. Identities for closing the uplift at 5000 km (not a design)")
emit(f"   Required uplift {UP5:.1f} dB = a factor of {10 ** (UP5 / 10):.0f} in (transmit power x transmit aperture area x receive aperture area).")
emit("   +1 dB: optical power x1.26. +6 dB: either aperture diameter x2 (gain goes as diameter squared). +3 dB: rate halved. +1.9 dB: range 4000 km instead of 5000 km.")
k = 10 ** (UP5 / 40)
emit(f"   Example only: both apertures x{k:.1f} at 1.3 W would close it exactly (Tx {14 * k:.0f} mm, Rx {20 * k:.0f} mm); the same uplift from power alone needs {PT_W * 10 ** (UP5 / 10):.0f} W of optical output.")
d_half = 2 * LAM / (math.pi * 0.0035)  # placeholder to avoid unused
emit("")
emit("7. Not in this budget")
emit("   Acquisition and tracking (PAT) margin and time; sun in the receiver field of view; thermal and radiation drift of the amplifier (the paper: +25% electrical power after 23 krad(Si));")
emit("   FEC and bit-error-rate target (the paper does not state the BER for 1000 photons per bit); background light; the electrical power of the terminal (item 3 of the evidence list).")
emit("   Pointing loss of 2.0 dB is the paper's figure for its own aperture and beam; a narrower beam from a larger aperture tightens the pointing requirement (to be derived with the terminal).")
(HERE / "results_isl_link_budget.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\nwrote analysis\\results_isl_link_budget.txt")
