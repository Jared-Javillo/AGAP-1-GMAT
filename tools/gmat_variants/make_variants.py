"""Generate robustness variants of the team's ring baseline for GMAT R2026a.

Variants (read from 02_Main_study, written to 04_Robustness_checks, never over the team's scripts):
  ALT600 / ALT800 : ring at 600 / 800 km (SSO inclination 97.787 / 98.602), partners unchanged
  PH20 / PH40     : whole ring shifted +20 / +40 deg in mean anomaly against the partners
  N4 / N5         : ring of 4 satellites 90 deg apart / 5 satellites 72 deg apart (nodes A-D / A-E; the rest sit at distinct unused positions: two nodes at the same spot make the script's chain code divide by zero; score with node letters)
  E30 / E35 / E40 : the partners' WPS access criterion lowered from 45 deg to 30 / 35 / 40 deg elevation (hub script only: it writes the
                    partner observations; score with the unchanged ring files, e.g. var_latency.pl <out> WPSRING_ E30HUB_ 600)
  L1030/L1330/L2230 : partners AND ring moved to LTAN 10:30 / 13:30 / 22:30 (RAAN shifted; baseline RAAN 0 = LTAN 17:16);
                      needs its own hub script run for the partner observations
Run: py make_variants.py
"""
import re
from pathlib import Path

ARCH = Path(__file__).resolve().parents[2] / "gmat_scripts"   # repo layout: tools/gmat_variants/ -> gmat_scripts/
SRC = ARCH / "02_Main_study"          # the team's ring and hub scripts (read only)
OUT = ARCH / "04_Robustness_checks"   # generated variants are written here
RING = (SRC / "AGAP1_WPS_Ring60_750km_Svalbard_10d.script").read_text(encoding="utf-8", errors="replace")
HUB = (SRC / "AGAP1_WPS_Hub_750km_Svalbard_10d.script").read_text(encoding="utf-8", errors="replace")


def sub_lines(text, pattern, repl):
    out, n = [], 0
    for line in text.splitlines(keepends=True):
        if re.match(pattern, line):
            new = repl(line)
            n += new != line
            out.append(new)
        else:
            out.append(line)
    return "".join(out), n


def set_alt(text, sma, inc):
    text, n1 = sub_lines(text, r"^AGAP1[a-f]\.BrouwerLongSMA", lambda l: re.sub(r"=\s*[\d.]+;", f"= {sma};", l))
    text, n2 = sub_lines(text, r"^AGAP1[a-f]\.BrouwerLongINC", lambda l: re.sub(r"=\s*[\d.]+;", f"= {inc};", l))
    assert n1 == 6 and n2 == 6, (n1, n2)
    return text


def shift_ma(text, off):
    def f(l):
        m = re.search(r"=\s*([\d.]+);", l)
        return re.sub(r"=\s*[\d.]+;", f"= {(float(m.group(1)) + off) % 360:g};", l)
    text, n = sub_lines(text, r"^AGAP1[a-f]\.BrouwerLongMA", f)
    assert n >= 5, n
    return text


def set_raan(text, raan):
    text, n = sub_lines(text, r"^\w+\.BrouwerLongRAAN", lambda l: re.sub(r"=\s*[\d.\-]+;", f"= {raan};", l))
    assert n >= 4, n
    return text


def set_elev(text, deg):
    text, n = sub_lines(text, r"^WPS_\w+\.MinimumElevationAngle", lambda l: re.sub(r"=\s*[\d.]+;", f"= {deg};", l))
    assert n == 3, n
    return text


def set_ma_abs(text, vals):
    """absolute mean anomalies for AGAP1a..f (extra nodes beyond the satellite count are unused by the scorer)"""
    it = iter(vals)
    text, n = sub_lines(text, r"^AGAP1[a-f]\.BrouwerLongMA", lambda l: re.sub(r"=\s*[\d.]+;", f"= {next(it):g};", l))
    assert next(it, None) is None, "all six values must be used"   # n counts only lines whose value changed
    return text


def write(name, text):
    (OUT / name).write_text(text, encoding="utf-8")
    print("wrote", name)


variants = [
    ("ALT600", lambda r: set_alt(r, 6978.14, 97.787), None, "R600_", None),
    ("ALT800", lambda r: set_alt(r, 7178.14, 98.602), None, "R800_", None),
    ("PH20", lambda r: shift_ma(r, 20), None, "RPH20_", None),
    ("PH40", lambda r: shift_ma(r, 40), None, "RPH40_", None),
    ("N4", lambda r: set_ma_abs(r, [0, 90, 180, 270, 45, 135]), None, "N4_", None),
    ("N5", lambda r: set_ma_abs(r, [0, 72, 144, 216, 288, 0]), None, "N5_", None),
    ("L1030", lambda r: set_raan(r, 258.5), lambda h: set_raan(h, 258.5), "L1030RING_", "L1030HUB_"),
    ("L1330", lambda r: set_raan(r, 303.5), lambda h: set_raan(h, 303.5), "L1330RING_", "L1330HUB_"),
    ("L2230", lambda r: set_raan(r, 78.5), lambda h: set_raan(h, 78.5), "L2230RING_", "L2230HUB_"),
]
for tag, fr, fh, rp, hp in variants:
    r = fr(RING).replace("WPSRING_", rp)
    assert rp in r and "WPSRING_" not in r
    write(f"AGAP1_VAR_{tag}_RING.script", r)
    if fh:
        h = fh(HUB).replace("WPSHUB_", hp)
        assert hp in h and "WPSHUB_" not in h
        write(f"AGAP1_VAR_{tag}_HUB.script", h)

for deg in (30, 35, 40, 55, 60):
    h = set_elev(HUB, deg).replace("WPSHUB_", f"E{deg}HUB_")
    assert f"E{deg}HUB_" in h and "WPSHUB_" not in h
    write(f"AGAP1_VAR_E{deg}_HUB.script", h)
