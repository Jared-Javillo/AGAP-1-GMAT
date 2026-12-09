"""Command contact gaps for the ground station sets of the study (SDD 5.3.4).
A command can be uplinked whenever an AGAP-1 satellite is in contact with a station. For each station set this reports the longest gap in contact
to ANY of the three satellites (the time until some satellite can be commanded) and the longest gap to ONE specific satellite (worst of the three).
Input: the GSS_o0, GSS_o40 and GSS_o80 contact reports (make_gs_study.py runs); first 7 days; the longest gap is between contacts inside the window.
Run: py command_gaps.py   (set GMAT_OUTPUT to the GMAT output folder; default ./output)"""
import os, re
from pathlib import Path
OUT = Path(os.environ.get("GMAT_OUTPUT", Path(__file__).resolve().parents[1] / "output"))
PH = ["GSS_o0", "GSS_o40", "GSS_o80"]
PH3 = ["QC", "ILOILO", "DAVAO"]
SETS = [("PhilSA only", []), ("+ Svalbard", ["SVALBARD"]), ("+ Svalbard + Troll (baseline)", ["SVALBARD", "TROLL"]),
        ("+ Svalbard + Kiruna (contingency, Troll lost)", ["SVALBARD", "KIRUNA"]), ("+ Troll + Kiruna (contingency, Svalbard lost)", ["TROLL", "KIRUNA"]),
        ("+ Svalbard + Inuvik", ["SVALBARD", "INUVIK"]), ("+ Troll + Tromso", ["TROLL", "TROMSO"])]
def ts(d, hms):
    h, m, s = hms.split(":"); return (int(d) - 1) * 86400 + int(h) * 3600 + int(m) * 60 + float(s)
def contacts(tag, sat):
    iv, obs = {}, None
    for l in (OUT / f"{tag}_Contacts_{sat}.txt").read_text(errors="replace").replace("\r", "").split("\n"):
        m = re.match(r"Observer: (\S+)", l)
        if m: obs = m.group(1)[3:]; iv.setdefault(obs, []); continue
        m = re.match(r"(\d\d) \w\w\w \d\d\d\d (\S+)\s+(\d\d) \w\w\w \d\d\d\d (\S+)", l)
        if m and obs:
            a, b = ts(m.group(1), m.group(2)), ts(m.group(3), m.group(4))
            if a < 7 * 86400: iv[obs].append((a, min(b, 7 * 86400)))
    return iv
def merge(l):
    out = []
    for a, b in sorted(l):
        if out and a <= out[-1][1]: out[-1][1] = max(out[-1][1], b)
        else: out.append([a, b])
    return out
def longest_gap(l):
    m = merge(l); return max((m[i + 1][0] - m[i][1] for i in range(len(m) - 1)), default=float("nan")) / 3600
lines = ["Command contact gaps (hours), baseline with the station sets of the ground station study; first 7 days; three ring phasings (o0, o40, o80).",
         "any satellite = longest gap with no contact to any of the 3 AGAP-1 satellites; one satellite = longest gap to a given satellite (worst of the 3).", "",
         f"{'station set':48s} {'any, worst phasing':>19s} {'one, worst phasing':>19s}   per phasing (any / one)"]
for name, extra in SETS:
    anyg, oneg = [], []
    for tag in PH:
        per = {s: contacts(tag, s) for s in "ABC"}
        sets = PH3 + extra
        sat_iv = {s: [x for st in sets for x in per[s].get(st, [])] for s in "ABC"}
        anyg.append(longest_gap([x for s in "ABC" for x in sat_iv[s]]))
        oneg.append(max(longest_gap(sat_iv[s]) for s in "ABC"))
    lines.append(f"{name:48s} {max(anyg):19.2f} {max(oneg):19.2f}   " + ", ".join(f"{a:.2f} / {o:.2f}" for a, o in zip(anyg, oneg)))
Path(__file__).with_name("gmat_results_command_gaps.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
