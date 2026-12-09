"""How often the partners can see the WPS points, from a GMAT observation set.
usage: py coverage.py <output dir> [observation prefix, default WPSHUB_] [number of EO satellites, default 3]
Counts only the first 7 days. 'windows' merges overlapping accesses of the three partners over the three points."""
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
D = sys.argv[1]
PFX = sys.argv[2] if len(sys.argv) > 2 else "WPSHUB_"
NEO = int(sys.argv[3]) if len(sys.argv) > 3 else 3


def ts(d, hms):
    h, m, s = hms.split(":")
    return (int(d) - 1) * 86400 + int(h) * 3600 + int(m) * 60 + float(s)


rx = re.compile(r"^(\d\d) \w\w\w \d\d\d\d (\S+)\s+(\d\d) \w\w\w \d\d\d\d (\S+)")
allw = []
nobs = 0
for k in range(1, NEO + 1):
    with open(os.path.join(D, f"{PFX}Observations_EO{k}.txt"), encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = rx.match(line.replace("\r", ""))
            if m and ts(m.group(1), m.group(2)) < 7 * 86400:
                allw.append((ts(m.group(1), m.group(2)), min(ts(m.group(3), m.group(4)), 7 * 86400)))
                if ts(m.group(3), m.group(4)) < 7 * 86400:
                    nobs += 1
u = []
for a, b in sorted(allw):
    if u and a <= u[-1][1]:
        u[-1][1] = max(u[-1][1], b)
    else:
        u.append([a, b])
cov = sum(b - a for a, b in u)
gaps = [u[i + 1][0] - u[i][1] for i in range(len(u) - 1)]
# visits: windows closer than one hour count once
v = []
for a, b in u:
    if v and a - v[-1][1] <= 3600: v[-1][1] = b
    else: v.append([a, b])
vg = [v[i + 1][0] - v[i][0] for i in range(len(v) - 1)]   # start to start
print(f"{PFX:10s} visits {len(v):3d} ({len(v)/7:.1f}/day) | visit interval median {sorted(vg)[len(vg)//2]/3600:5.2f} h, longest {max(vg)/3600:5.2f} h")
print(f"{PFX:10s} observations {nobs:3d} | windows {len(u):3d} | seen {100*cov/(7*86400):5.2f}% of the week | "
      f"mean window {cov/len(u)/60:5.1f} min | gap median {sorted(gaps)[len(gaps)//2]/3600:5.2f} h, "
      f"mean {sum(gaps)/len(gaps)/3600:5.2f} h, max {max(gaps)/3600:5.2f} h")
