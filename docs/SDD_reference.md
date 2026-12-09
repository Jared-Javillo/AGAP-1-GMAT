# Where the SDD numbers come from

Each row names an SDD section, the claim it makes, and the script and result file that back it. Result files are in `analysis/`.
Scripts are in `gmat_scripts/`. Section numbers refer to the SDD of 9 December 2026.

| SDD section | Claim | Script | Result file |
|---|---|---|---|
| 5.2 Constellation architecture | Three 750 km ring satellites match the alternatives (hub, string, two planes, SSO companions, low inclination) | `03_Other_architectures_tested`, `05_Earlier_and_supporting_work` | `gmat_results_sso_companions.txt`, `gmat_results_v2.txt` |
| 5.2 and 5.3 Robustness | Altitude, LTAN, phasing and access-angle variants | `04_Robustness_checks`, `tools/gmat_variants/make_variants.py` | `gmat_results_robustness.txt`, `gmat_results_ltan.txt`, `gmat_results_elevation.txt`, `gmat_results_v2_altitude.txt` |
| 5.2 Ground station selection, 5.3 ground station study | Svalbard + Troll gives mean 0.77 h, worst 3.35 h, 3.7 h/day of contact; Troll + Tromso or Kiruna matches it; a third station adds nothing | `06_Baseline_v2/AGAP1_V2_GSS_o{0,40,80}.script`, `tools/gmat_variants/make_gs_study.py`, `score_gs_study.py` | `gmat_results_ground_station_study.txt` |
| 5.3 Delivery results | Every observation within 6 h, worst 3.35 h, mean 0.53 to 0.97 h across three phasings | `06_Baseline_v2/AGAP1_V2_S1E61_o{0,40,80}.script`, `v2_latency.pl` | `gmat_results_v2_serve_any.txt`, `gmat_results_isl_range.txt` |
| 5.3 Imaging and command contact | 3.7 visits a day, median gap 6.6 h, longest 12.0 h; command gap 0.4 h and 1.5 h | `tools/gmat_variants/coverage.py`, `06_Baseline_v2` S1E61 scripts | `gmat_results_v2_coverage.txt`, `gmat_results_area_coverage.txt` |
| 5.3 Platform allowance | 10-minute allowance sensitivity | `06_Baseline_v2/v2_latency.pl` | `gmat_results_v2_allowance.txt` |
| 5.3 Satellite count | 1 to 5 ring satellites | `04_Robustness_checks` | `gmat_results_satellite_count.txt` |
| 8.2 and 8.3 ISL range and link budget | Closes at 5000 km and 100 Mbps with a terminal 21.0 dB beyond the published one; mean wait 0.34 h at 5000 km | `analysis/isl_range_sweep.py`, `isl_link_budget.py`, `isl_full_link_budget.py` | `gmat_results_isl_range.txt`, `isl_link_budget_results.txt`, `isl_full_link_budget_results.txt` |
| 9.3 and 10.3 Power and thermal | 33.3 W average, 137 W peak, 47 W array, about 0.10 m2 radiator | `analysis/power_thermal_budget.py` | `power_thermal_budget_results.txt` |
| 11.3 and 12.3 Mass and delta-v | 290 m/s budget, mass budget and stress cases | `analysis/launch_mass_budget.py` | `launch_mass_budget_results.txt` |
| 12.2 Disposal | Decay from the 300 km perigee, 80 to 370 days | `07_Disposal_lifetime/LIFE_*.script` | script output (not stored) |

## Open items for the repo
- The decay results of `07_Disposal_lifetime` are not stored as a result file.
- `trail.py`, `run_all.py` and `v2_screen*.py` are an approximate model, not GMAT; they are not cited as evidence in the SDD.
- Not yet run: loss of one satellite, other epochs.
