"""Writes positions_option_b.script: the baseline_phase00 (S1E61_o0) (3 AGAP-1 at 750 km, 6 EO in two planes) with only the states report, one 6100 s run, for the MRR figure."""
from pathlib import Path
here = Path(__file__).parent
src = (here / "baseline_phase00.script").read_text(encoding="utf-8").splitlines()
end = next(i for i, l in enumerate(src) if l.startswith("Create ContactLocator Contact_A"))
head = src[:end]
sc = ["AGAP1a", "AGAP1b", "AGAP1c", "EO_1", "EO_2", "EO_3", "EO_4", "EO_5", "EO_6"]
cols = ["AGAP1a.ElapsedSecs"] + [f"{s}.EarthMJ2000Eq.{a}" for s in sc for a in "XYZ"]
out = head + [
    "",
    "Create ReportFile rptS;",
    "rptS.Filename     = 'SNAPB_States.txt';",
    "rptS.Add          = {" + ", ".join(cols) + "};",
    "rptS.WriteHeaders = true;",
    "rptS.LeftJustify  = On;",
    "rptS.ZeroFill     = Off;",
    "rptS.ColumnWidth  = 25;",
    "rptS.WriteReport  = true;",
    "",
    "BeginMissionSequence;",
    "",
    "While AGAP1a.ElapsedSecs < 6100",
    "   Propagate LEOProp(AGAP1a, AGAP1b, AGAP1c, EO_1, EO_2, EO_3, EO_4, EO_5, EO_6) {AGAP1a.ElapsedSecs = 60};",
    "EndWhile",
    "",
]
(here / "positions_option_b.script").write_text("\n".join(out), encoding="utf-8")
print("written", len(out), "lines; head ended at line", end)
