# AGAP-1 GMAT analysis

GMAT R2026a scripts, generators, scorers and budget models behind the orbit, coverage, delivery-time and link analyses of the AGAP-1
System Definition Document (SDD). AGAP-1 is three small satellites in one 750 km sun-synchronous ring that process partner SAR
imagery of the West Philippine Sea on board.

**Baseline analysed:** 3 AGAP-1 satellites at 750 km (LTAN 17:16, 98.39 deg, 120 deg apart), 6 partner SAR satellites at 500 km in two planes
(LTAN 17:16 and 10:30), 61 deg access angle, 5000 km optical link, 10-minute transfer and processing allowance, ground stations Quezon City,
Iloilo, Davao, Svalbard and Troll. Epoch 1 January 2028, 7-day scoring window.

## Layout

| Folder | What it holds |
|---|---|
| `gmat_scripts/` | The GMAT scripts, in numbered folders (see `gmat_scripts/README.md`). `06_Baseline_v2` holds the live baseline (`baseline_*`) and the ground station study (`groundstations_*`); `docs/NAMES.md` maps the old names. |
| `tools/gmat_variants/` | Python generators that write the variant scripts, a batch runner and the scorer for the ground station study. Regenerating gives byte-identical scripts. |
| `analysis/` | Python models and budgets (link budget, power and thermal, launch mass, coverage, figures) and their result files (`gmat_results_*.txt`). |
| `figures/` | Figures built from GMAT output. |
| `docs/SDD_reference.md` | Which SDD section cites which script and result file, with the key numbers. **Start here when checking the SDD.** |

## Reproduce a result

1. Install GMAT R2026a, Python 3 (matplotlib, numpy, cartopy) and Perl (Git for Windows ships one).
2. Run a script headless: `GmatConsole.exe --run <script>` (10-day runs take 2 to 4 minutes). Reports go to GMAT's `output` folder.
3. Point the tools at that folder: set `GMAT_OUTPUT` to it (default `./output`).
4. Score: `perl gmat_scripts/06_Baseline_v2/v2_latency.pl <output> <tag> 3 6 600 <station list>`, or `py tools/gmat_variants/score_gs_study.py` for the ground station study.
5. Batch run: `powershell -File tools/gmat_variants/run_variants.ps1 -GmatRoot <GMAT folder> -Folder 06_Baseline_v2 -Pattern 'groundstations_*.script'`.

Check: the baseline with Svalbard + Troll must score mean 0.53 h, worst 3.23 h, 100% within 6 h for `baseline_phase00` (output prefix `S1E61_o0`, which the scorer takes as its tag).

## Rules

- Never stop an analysis script partway: it leaves truncated report files. Rerun to the end.
- Two runs must not write the same file prefix at once.
- Results are from one epoch and three ring phasings. Station coordinates are approximate; service availability, cost and X-band support are not checked.
- `trail.py`, `run_all.py` and `v2_screen*.py` are an approximate Python model, not GMAT. Confirm anything from them in GMAT before it goes into a document.
