"""Ground station study (SDD 5.2/5.3): the live baseline (S1E61, 3 AGAP-1 at 750 km, 6 EO in two planes, 61 deg, 5000 km link)
with extra candidate ground stations added to every AGAP-1 contact report. One script per ring phasing (o0, o40, o80), prefix GSS_.
Site coordinates are approximate public values; availability, cost and X-band support are not checked."""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from names import new_script
V2 = Path(__file__).resolve().parents[2] / "gmat_scripts" / "06_Baseline_v2"
# name: (lat, lon, alt km, id, why it is a candidate)
NEW = {
    "GS_TROMSO":   (69.663, 18.940, 0.10, "TROMSO",   "KSAT polar core site, 69 N"),
    "GS_KIRUNA":   (67.890, 21.070, 0.40, "KIRUNA",   "SSC Esrange, 68 N (paired with Inuvik by SSC)"),
    "GS_FAIRBANKS": (64.859, -147.851, 0.20, "FAIRBANKS", "ASF / Viasat, 65 N; NOAA and SSC North Pole are within 0.1 deg"),
    "GS_PUNTA":    (-52.940, -70.850, 0.03, "PUNTA",   "KSAT and SSC, 53 S: southern site that is not polar"),
}
def block(nm):
    la, lo, alt, sid, _ = NEW[nm]
    return (f"Create GroundStation {nm};\n{nm}.CentralBody           = Earth;\n{nm}.StateType             = Spherical;\n{nm}.HorizonReference      = Ellipsoid;\n"
            f"{nm}.Location1             = {la};\n{nm}.Location2             = {lo};\n{nm}.Location3             = {alt};\n{nm}.Id                    = '{sid}';\n"
            f"{nm}.MinimumElevationAngle = 10;\n\n")
for ph in ("o0", "o40", "o80"):
    s = (V2 / (new_script(f"AGAP1_V2_S1E61_{ph}") + ".script")).read_text(encoding="utf-8", errors="replace").replace("\r", "")
    anchor = "Create GroundStation GS_INUVIK;"
    i = s.index(anchor); j = s.index("\n\n", i) + 2
    s = s[:j] + "".join(block(n) for n in NEW) + s[j:]
    s = s.replace("GS_DONGARA, GS_INUVIK};", "GS_DONGARA, GS_INUVIK, " + ", ".join(NEW) + "};")
    s = s.replace(f"S1E61_{ph}", f"GSS_{ph}")
    assert s.count("GS_TROMSO,") == 3 or s.count("GS_TROMSO") >= 4, s.count("GS_TROMSO")
    fname = new_script(f"AGAP1_V2_GSS_{ph}") + ".script"
    (V2 / fname).write_text(s, encoding="utf-8")
    print("wrote", fname)
