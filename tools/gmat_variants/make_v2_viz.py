"""GMAT-window view of baseline v2 option B: 6 EO (three close pairs) + 3 AI between the pairs, Earth-fixed camera over the WPS.
Built from AGAP1_Baseline_Viz_Philippines_3days.script (same camera, frame and playback settings), replacing the spacecraft and draw lists.
Writes 01_Watch_in_GMAT_window\AGAP1_V2_Viz_Philippines_3days.script.   Run: py make_v2_viz.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import make_v2_script as M   # reuses the spacecraft block builders

ARCH = M.ARCH
src = (ARCH / "01_Watch_in_GMAT_window" / "AGAP1_Baseline_Viz_Philippines_3days.script").read_text(encoding="utf-8").replace("\r", "")
ai = [(500, M.L, 6), (500, M.L, 126), (500, M.L, 246)]
eo = M.PAIRS
a = src.index("Create Spacecraft AGAP1a;")
b = src.index("%----------------------------------------\n%---------- Ground segment")
blocks = "".join(M.ai_block(i, *spec) + "\n" for i, spec in enumerate(ai)) + "".join(M.eo_block(k, *spec) + "\n" for k, spec in enumerate(eo, 1))
s = src[:a] + blocks + src[b:]
objs = ["AGAP1a", "AGAP1b", "AGAP1c"] + [f"EO_{k}" for k in range(1, 7)] + ["GS_QC", "GS_ILOILO", "GS_DAVAO", "WPS_SCARBOROUGH", "WPS_PAGASA", "WPS_AYUNGIN", "Earth"]
n, nsat = len(objs), 9
s = s.replace("Base_Viz", "V2_Viz")
s = re.sub(r"^V2_Viz\.Add = \{.*\};", "V2_Viz.Add = {" + ", ".join(objs) + "};", s, flags=re.M)


def arr(v):
    return "[ " + " ".join(str(x) for x in v) + " ]"


lab = ["true" if i < nsat or 9 <= i <= 14 else "false" for i in range(n)]
fields = {"DrawObject": ["true"] * n, "DrawTrajectory": ["false"] * n, "DrawAxes": ["false"] * n, "DrawXYPlane": ["false"] * n, "DrawLabel": lab,
          "DrawUsePropLabel": ["false"] * n, "DrawCenterPoint": ["true"] * n, "DrawEndPoints": ["true"] * n, "DrawVelocity": ["false"] * n,
          "DrawGrid": ["false"] * n, "DrawLineWidth": [2 if i < nsat else 1 for i in range(n)], "DrawMarkerSize": [10 if i < nsat else 7 for i in range(n)],
          "DrawFontSize": [18 if i < nsat else 11 for i in range(n)]}
for k, v in fields.items():
    s, c = re.subn(rf"^V2_Viz\.{k} = \[.*\];", f"V2_Viz.{k} = {arr(v)};", s, flags=re.M)
    assert c == 1, k
s = re.sub(r"^V2_Viz\.DrawFontPosition = \{.*\};", "V2_Viz.DrawFontPosition = {" + ", ".join(["'Top-Right'"] * n) + "};", s, flags=re.M)
s, c = re.subn(r"Propagate VizProp\(AGAP1a, AGAP1b, AGAP1c, AGAP1d, AGAP1e, AGAP1f, \.\.\.\n\s+EO_1, EO_2, EO_3\) \{AGAP1a\.ElapsedSecs = (\d+)\};",
               lambda m: "Propagate VizProp(AGAP1a, AGAP1b, AGAP1c, EO_1, EO_2, EO_3, EO_4, EO_5, EO_6) {AGAP1a.ElapsedSecs = " + m.group(1) + "};", s)
assert c == 1, "propagate line"
s = s.replace("AGAP-1 baseline (ring + three PhilSA partners)", "AGAP-1 BASELINE V2 option B (3 AI satellites between 3 close pairs of EO satellites)")
s = s.replace("(A to F = ring, EO_1 to EO_3 = partners)", "(AGAP1a to c = the 3 AI satellites at 500 km, EO_1 to EO_6 = the 6 EO satellites in three pairs 12 deg apart)")
out = ARCH / "01_Watch_in_GMAT_window" / "AGAP1_V2_Viz_Philippines_3days.script"
out.write_text(s, encoding="utf-8")
print("wrote", out.name, "| leftover ring names:", len(re.findall(r"AGAP1[d-f]\b", s)))


# ---- serve-any option S1: 3 AI ring at 750 km + 6 EO in two planes (17:16 and 10:30) ----
def build_s1():
    ai1 = [(750, M.L, 0), (750, M.L, 120), (750, M.L, 240)]
    eo1 = M.TWO_PLANES
    blocks1 = "".join(M.ai_block(i, *spec) + "\n" for i, spec in enumerate(ai1)) + "".join(M.eo_block(k, *spec) + "\n" for k, spec in enumerate(eo1, 1))
    t = src[:a] + blocks1 + src[b:]
    t = t.replace("Base_Viz", "S1_Viz")
    t = re.sub(r"^S1_Viz\.Add = \{.*\};", "S1_Viz.Add = {" + ", ".join(objs) + "};", t, flags=re.M)
    for k, v in fields.items():
        t, c = re.subn(rf"^S1_Viz\.{k} = \[.*\];", f"S1_Viz.{k} = {arr(v)};", t, flags=re.M)
        assert c == 1, k
    t = re.sub(r"^S1_Viz\.DrawFontPosition = \{.*\};", "S1_Viz.DrawFontPosition = {" + ", ".join(["'Top-Right'"] * n) + "};", t, flags=re.M)
    t, c = re.subn(r"Propagate VizProp\(AGAP1a, AGAP1b, AGAP1c, AGAP1d, AGAP1e, AGAP1f, \.\.\.\n\s+EO_1, EO_2, EO_3\) \{AGAP1a\.ElapsedSecs = (\d+)\};",
                   lambda m: "Propagate VizProp(AGAP1a, AGAP1b, AGAP1c, EO_1, EO_2, EO_3, EO_4, EO_5, EO_6) {AGAP1a.ElapsedSecs = " + m.group(1) + "};", t)
    assert c == 1
    t = t.replace("AGAP-1 baseline (ring + three PhilSA partners)", "AGAP-1 BASELINE V2 option S1 (3 AI satellites in a 750 km ring serving 6 EO satellites in two planes; 5000 km laser link)")
    t = t.replace("(A to F = ring, EO_1 to EO_3 = partners)", "(AGAP1a to c = the 3 AI satellites at 750 km, 120 deg apart; EO_1 to EO_3 in the 17:16 plane, EO_4 to EO_6 in the 10:30 plane)")
    out1 = ARCH / "01_Watch_in_GMAT_window" / "AGAP1_V2S1_Viz_Philippines_3days.script"
    out1.write_text(t, encoding="utf-8")
    print("wrote", out1.name)


build_s1()
