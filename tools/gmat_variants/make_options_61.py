"""Options B (three AGAP-1 at 500 km between EO pairs) and C (single hub at 750 km) at the 61 degree access angle of the baseline,
so that the SDD 5.2.4 comparison is like for like. Same configurations as make_v2_script.py (A to H), only the access angle changes (55 to 61).
Run: py make_options_61.py   then run the two scripts in GMAT and score them with 06_Baseline_v2/v2_latency.pl (see docs/NAMES.md for the prefixes)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_v2_script as M
L = M.L
B_AI = [(500, L, 6), (500, L, 126), (500, L, 246)]
C_AI = [(750, L, 0)]
M.generate("B61_6EO_pair3", M.PAIRS, B_AI, M.ALLX, 61, "option B at 61 deg: 6 EO in 3 close pairs + 3 AI between the pairs (500 km), 1500 km link")
M.generate("C61_6EO_hub", M.PAIRS, C_AI, M.ALLX, 61, "option C at 61 deg: 6 EO (3 pairs) + a single hub AI satellite (750 km), 1500 km link")
