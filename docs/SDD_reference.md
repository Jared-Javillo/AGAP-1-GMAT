# Where the SDD numbers come from

Each row names an SDD section, the claim it makes, and the script and result file that back it. Result files are in `analysis/`.
Scripts are in `gmat_scripts/`. Section numbers refer to the SDD of 9 December 2026 (chapter 5 numbering as in the document).

| SDD section | Claim | Script | Result file |
|---|---|---|---|
| 5.2.2 Orbital plane | Delivery does not depend on the LTAN; power and thermal fix the window of about 17:15 to 18:50 | `06_Baseline_v2/AGAP1_V2_S1E61LT0600_o0`, `S1E61LT1030_o0`, `S1E61LT1800_o{0,20,40,80}`; `analysis/launch_mass_budget.py` section 1 | `gmat_results_ltan.txt` |
| 5.2.3 Orbit altitude | 750 km: 600 km misses the 6 h bound in one phasing, 800 km gains nothing | `06_Baseline_v2/AGAP1_V2_S1E61_a600_o{0,40,80}`, `S1E61_a800_o{0,40,80}`, `S1E61_o{0,40,80}` | `gmat_results_v2_altitude.txt` |
| 5.2.4 Constellation architecture | Ring of three at 750 km against pairs at 500 km and a single hub; two partner planes halve the imaging gap | `06_Baseline_v2/AGAP1_V2_B_6EO_pair3`, `AGAP1_V2_C_6EO_hub`; `03_Other_architectures_tested/AGAP1_LI20_Companions500_10d` with `li_latency_d600.pl` (low inclination) | `gmat_results_v2.txt`, `gmat_results_v2_coverage.txt`, `gmat_results_li20_companions.txt` |
| 5.2.5 and 5.3.3 Ground stations | Svalbard + Troll: mean 0.77 h, worst 3.35 h, 3.7 h/day of contact; Troll with Tromso or Kiruna matches it; a third station adds nothing | `06_Baseline_v2/AGAP1_V2_GSS_o{0,40,80}`, `tools/gmat_variants/make_gs_study.py`, `score_gs_study.py` | `gmat_results_ground_station_study.txt` |
| 5.3.2 Simulation setup | Force model, epoch, access angle, ISL rule | `06_Baseline_v2/AGAP1_V2_S1E61_o{0,40,80}`, `v2_latency.pl` | |
| 5.3.3 Delivery results | Every observation within 6 h, worst 3.35 h, mean 0.53 to 0.97 h across three phasings | `06_Baseline_v2/AGAP1_V2_S1E61_o{0,40,80}`, `v2_latency.pl` | `gmat_results_isl_range.txt`, `gmat_results_ltan.txt` (S1E61 rows) |
| 5.3.4 Imaging and command contact | 3.7 visits a day, median interval 6.6 h, longest 12.0 h; command gaps 0.4 h (any satellite) and 1.5 h (a specific one); Svalbard + Kiruna gives 2.4 h and 4.5 h | `tools/gmat_variants/coverage.py` on the S1E61 runs; `analysis/command_gaps.py` on the GSS runs | `gmat_results_s1e61_coverage.txt`, `gmat_results_command_gaps.txt` |
| 5.3.5 Eclipse and Sun angle | Sun angle 56.5 to 83.5 degrees, longest eclipse 20 minutes | `analysis/launch_mass_budget.py` section 1 | `launch_mass_budget_results.txt` |
| 5.3.6 Limits (satellite count, allowance, robustness) | 1 to 5 ring satellites; 10-minute allowance; phasing, altitude and access-angle variants | `04_Robustness_checks`, `06_Baseline_v2/v2_latency.pl` | `gmat_results_satellite_count.txt`, `gmat_results_robustness.txt`, `gmat_results_v2_allowance.txt`, `gmat_results_elevation.txt` |
| 8.2 and 8.3 ISL range and link budget | Closes at 5000 km and 100 Mbps with a terminal 21.0 dB beyond the published one; mean wait 0.34 h at 5000 km | `analysis/isl_range_sweep.py`, `isl_link_budget.py`, `isl_full_link_budget.py` | `gmat_results_isl_range.txt`, `isl_link_budget_results.txt`, `isl_full_link_budget_results.txt` |
| 9.3 and 10.3 Power and thermal | 33.3 W average, 137 W peak, 47 W array, about 0.10 m2 radiator | `analysis/power_thermal_budget.py` | `power_thermal_budget_results.txt` |
| 11.3 and 12.3 Mass and delta-v | 290 m/s budget, mass budget and stress cases | `analysis/launch_mass_budget.py` | `launch_mass_budget_results.txt` |
| 12.2 Disposal | Decay from the 300 km perigee, 80 to 370 days (solar flux 70 to 200, 1.8 m2) | `07_Disposal_lifetime/LIFE_*.script` | `gmat_results_disposal_lifetime.txt` |

## Reproducibility check
On 9 December 2026 the analysis scripts `power_thermal_budget.py`, `launch_mass_budget.py`, `isl_link_budget.py`, `isl_full_link_budget.py` and `isl_range_sweep.py` were rerun and gave byte-identical result files. The generators regenerate all variant scripts byte for byte. The baseline scores mean 0.53 h and worst 3.23 h for phasing `o0`, and the command gaps of the baseline set are 0.40 h and 1.49 h, as in the SDD.

## Open items for the repo
- `trail.py`, `run_all.py` and `v2_screen*.py` are an approximate model, not GMAT; they are not cited as evidence in the SDD.
- Not yet run: loss of one satellite, other epochs.
- Disposal decay is sampled every 10 days, so each lifetime is good to about 10 days.
