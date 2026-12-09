"""Ring baseline with extra candidate ground stations (GMAT R2026a).

Reads 02_Main_study\AGAP1_WPS_Ring60_750km_Svalbard_10d.script and writes 04_Robustness_checks\AGAP1_VAR_GS_RING.script:
the same six-satellite ring and partners, with six extra stations added to the contact reports of every ring satellite
(output prefix GSX_). Station coordinates are approximate positions of existing government or commercial sites; whether they
can be used, and at what cost, has NOT been checked. Elevation mask 10 deg, as for the other stations.
Score station sets with 04_Robustness_checks\gs_latency.pl.
Run: py make_gs_variant.py
"""
import re
from pathlib import Path

ARCH = Path(__file__).resolve().parents[2] / "gmat_scripts"   # repo layout: tools/gmat_variants/ -> gmat_scripts/
SRC = ARCH / "02_Main_study" / "AGAP1_WPS_Ring60_750km_Svalbard_10d.script"
OUT = ARCH / "04_Robustness_checks" / "AGAP1_VAR_GS_RING.script"

STATIONS = [  # (GMAT name, latitude N, longitude E, altitude km, id)
    ("GS_OKINAWA", 26.50, 127.90, 0.05, "OKINAWA"),
    ("GS_GUAM", 13.50, 144.80, 0.10, "GUAM"),
    ("GS_DONGARA", -29.05, 115.35, 0.05, "DONGARA"),
    ("GS_ALICE", -23.70, 133.90, 0.55, "ALICE"),
    ("GS_TROLL", -72.00, 2.53, 1.27, "TROLL"),
    ("GS_INUVIK", 68.40, -133.50, 0.05, "INUVIK"),
]

s = SRC.read_text(encoding="utf-8", errors="replace").replace("\r", "")
block = "\n% ---- candidate extra ground stations (approximate sites; availability and cost unchecked)\n"
for name, la, lo, alt, sid in STATIONS:
    block += (f"Create GroundStation {name};\n{name}.CentralBody           = Earth;\n{name}.StateType             = Spherical;\n"
              f"{name}.HorizonReference      = Ellipsoid;\n{name}.Location1             = {la};\n{name}.Location2             = {lo};\n"
              f"{name}.Location3             = {alt};\n{name}.Id                    = '{sid}';\n{name}.MinimumElevationAngle = 10;\n\n")
anchor = "GS_SVALBARD.MinimumElevationAngle = 10;\n"
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + block)
names = ", ".join(n for n, *_ in STATIONS)
pat = re.compile(r"^(Contact_[A-F]\.Observers\s*=\s*\{GS_QC, GS_ILOILO, GS_DAVAO, GS_SVALBARD)\};", re.M)
s, n = pat.subn(lambda m: m.group(1) + ", " + names + "};", s)
assert n == 6, n
s = s.replace("WPSRING_", "GSX_")
assert "WPSRING_" not in s and "GSX_" in s
OUT.write_text(s, encoding="utf-8")
print("wrote", OUT.name, "with", len(STATIONS), "extra stations in", n, "contact locators")
