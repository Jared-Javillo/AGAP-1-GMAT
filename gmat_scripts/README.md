# AGAP-1 GMAT scripts: what to open

Scripts are grouped in the numbered folders below.

**Two words to know:** the **ring** is the baseline (six satellites, 60 degrees apart, 750 km). The **hub** is the MCR design it replaces (one satellite, 750 km). The study compares these two.

**New: baseline v2** (3 EO becomes 6 EO in pairs, 6 AI becomes 3 AI beside them, one more ground station) is in `06_Baseline_v2`. Read `06_Baseline_v2\README_V2.md`. It is proposed, not yet in the Google Docs.

## The only scripts you need

| I want to... | Open this | Folder |
|---|---|---|
| **Watch the ring over the West Philippine Sea** (3 days, camera on the sea) | `AGAP1_Baseline_Viz_Philippines_3days.script` | `01_Watch_in_GMAT_window` |
| **Watch the hub** over the same sea | `AGAP1_Hub_Viz_Philippines_3days.script` | `01_Watch_in_GMAT_window` |
| **Watch baseline v2** (3 AI between 3 EO pairs) | `AGAP1_V2_Viz_Philippines_3days.script` | `01_Watch_in_GMAT_window` |
| **Get the study's numbers** (delivery times, 44 observations) | `AGAP1_WPS_Hub_750km_Svalbard_10d.script` (run first), then `AGAP1_WPS_Ring60_750km_Svalbard_10d.script`, then score with `wps_latency_d600.pl` | `02_Main_study` |

Everything else is supporting evidence or history. You can ignore folders 03 to 05 unless someone asks "did you try X?".

## The folders

| Folder | What is in it | Open it when |
|---|---|---|
| `01_Watch_in_GMAT_window` (7 scripts) | View-only scripts for the GMAT window. They write no files, so they are safe to run and stop. | You want to see the orbits. |
| `02_Main_study` (5 files) | The two scripts behind the study's numbers, the scorer, a per-observation dump, and a 7-day position snapshot that feeds the figures. | You want to reproduce or quote a result. |
| `03_Other_architectures_tested` (10 files) | Things we compared against the ring: string layout, two partner planes, low inclination, and three companions trailing the partners. | Someone asks "why not ...?" |
| `04_Robustness_checks` (18 files) | 16 variants of the ring and partners (the 16th adds extra ground stations): 600/800 km, ring shifted 20 and 40 degrees, partner local time 10:30/13:30/22:30, partner access angle 30/35/40 degrees, and rings of 4 and 5 satellites (1 to 3 satellites come from the same scorer by naming which satellites count). Plus the scorer. | Someone asks "does it still work if ...?" |
| `07_Disposal_lifetime` (4 files) | Decay lifetime from the 750 x 300 km disposal orbit at several solar flux and drag-area settings (SDD 12.2). | Someone asks about the five-year disposal rule. |
| `06_Baseline_v2` | The live baseline (`S1E61_*`, 61 deg access), the ground station study (`GSS_*`), and the proposed v2: option A and B, option S (serve any partner, 5000 km link), the hub comparisons, the two-plane option, a scorer and the spec. | You want the new configuration and its numbers. |
| `05_Earlier_and_supporting_work` (15 files) | The September scripts, the first hub altitude trade (600/750/800 km), and older scorers. | You need the history behind an old number. |


## The 01 folder, one line each

| Script | Shows | Plays at |
|---|---|---|
| `AGAP1_Baseline_Viz_Philippines_3days` | Ring + partners over the sea, 3 days, tracks off | 1200x |
| `AGAP1_Baseline_Viz_Philippines` | Same, one day, tracks drawn | 120x |
| `AGAP1_Hub_Viz_Philippines_3days` | Hub + partners over the sea, 3 days | 1200x |
| `AGAP1_Hub_Viz_Philippines` | Same, one day, tracks drawn | 120x |
| `AGAP1_Baseline_Viz` | The ring and partners as circles (no Philippines view) | 60x |
| `AGAP1_Baseline_GroundTrack` | World map of tracks, stations and monitoring points | fills in as it runs |`r`n| `AGAP1_V2_Viz_Philippines_3days` | Baseline v2 option B: 3 AI between 3 EO pairs over the sea, 3 days | 1200x |

## How to run

- **In the window:** `bin\GMAT.exe`, File, Open, pick the script, press the green arrow.
- **In PowerShell (analysis scripts):**
  ```powershell
  cd "<GMAT folder>\bin"
  .\GmatConsole.exe --run "<full path to the script>"
  ```
  Takes about 140 to 200 seconds for a 10-day run.
- **Score:** `& "C:\Program Files\Git\usr\bin\perl.exe" "<this folder>\02_Main_study\wps_latency_d600.pl" "<gmat folder>/output"`
  With Svalbard, the ring should read mean 2.42 h and 100% within 6 h.

## Rules that save you trouble

1. **Never stop an analysis script partway.** It leaves cut-off result files. If you did, rerun it to the end.
2. **Run only the view scripts (folder 01) when you just want to watch.** They cannot damage results.
3. **Don't run two analysis scripts that write the same file names at once.**
4. The ring script's top comment block is old (it describes an earlier layout). Trust the spacecraft blocks below it.
5. Reports go to `..\output\`. That folder has hundreds of files; the prefix tells you the case (`WPSRING_`, `WPSHUB_`, `SSOCOMP_`, `R600_`, `L1030RING_`, ...).
