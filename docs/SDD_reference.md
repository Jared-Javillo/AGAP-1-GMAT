# Where the SDD numbers come from

Each row names an SDD section, the claim it makes, the study (Appendix B of the SDD), the script and the result file. Result files are in `analysis/`,
scripts in `gmat_scripts/`. `docs/NAMES.md` maps the old script and result names to the new ones.

| SDD section | Study | Claim | Script | Result file |
|---|---|---|---|---|
| 5.2.2 Orbital plane | ltan | Delivery does not depend on the LTAN; power and thermal fix the window of about 17:15 to 18:50 | `06_Baseline_v2/ltan_0600_phase00`, `ltan_1030_phase00`, `ltan_1800_phase{00,20,40,80}`; `analysis/launch_mass_budget.py` section 1 | `results_ltan.txt` |
| 5.2.3 Orbit altitude | altitude | 750 km: 600 km misses the 6 h bound in one phasing, 800 km gains nothing | `06_Baseline_v2/altitude_600km_phase{00,40,80}`, `altitude_800km_phase{00,40,80}`, `baseline_phase{00,40,80}` | `results_altitude.txt` |
| 5.2.4 Constellation architecture | constellation options | Ring of three at 750 km against pairs at 500 km and a single hub; two partner planes halve the imaging gap | `06_Baseline_v2/option_b_pairs_61deg`, `option_c_hub_61deg`, `tools/gmat_variants/make_options_61.py` | `results_options_61deg.txt`, `results_constellation_options.txt` (55 degrees), `results_imaging_options.txt` |
| 5.2.4 Low inclination | low inclination | 20 degree partners with companions: 153 observations, mean 1.66 h | `03_Other_architectures_tested/lowinc_companions`, `li_latency_d600.pl` | `results_low_inclination.txt` |
| 5.2.5 Ground stations | ground stations | Svalbard + Troll: mean 0.77 h, worst 3.35 h, 3.7 h/day of contact; Troll with Tromso or Kiruna matches it; a third station adds nothing | `06_Baseline_v2/groundstations_phase{00,40,80}`, `tools/gmat_variants/make_gs_study.py`, `score_gs_study.py` | `results_ground_stations.txt` |
| 5.3.2 and 5.2.5 Baseline | baseline | Every observation within 6 h, worst 3.35 h, mean 0.53 to 0.97 h across three phasings | `06_Baseline_v2/baseline_phase{00,40,80}`, `v2_latency.pl` | `results_isl_range.txt`, `results_ltan.txt` |
| 5.2.4 Imaging coverage | imaging coverage | 3.7 visits a day, median interval 6.6 h, longest 12.0 h | `tools/gmat_variants/coverage.py` on the baseline runs | `results_imaging_coverage.txt` |
| 5.2.5 Command gaps | command gaps | 0.4 h (any satellite) and 1.5 h (a specific one); Svalbard + Kiruna gives 2.4 h and 4.5 h | `analysis/command_gaps.py` on the groundstations runs | `results_command_gaps.txt` |
| 8.2 ISL range | ISL range | Mean wait 0.34 h at 5000 km; requirements met from about 4000 km | `analysis/isl_range_sweep.py` | `results_isl_range.txt` |
| 8.2 and 8.3 ISL link budget | ISL link budget | Closes at 5000 km and 100 Mbps with a terminal 21.0 dB beyond the published one | `analysis/isl_link_budget.py`, `isl_full_link_budget.py` | `results_isl_link_budget.txt`, `results_isl_full_link_budget.txt` |
| 9.3 and 10.3 Power and thermal | power and thermal | 33.3 W average, 137 W peak, 47 W array, about 0.10 m2 radiator | `analysis/power_thermal_budget.py` | `results_power_thermal.txt` |
| 5.2.2, 11.3 and 12.3 Launch and mass | launch and mass | Sun angle and eclipse; 290 m/s budget; mass budget and stress cases | `analysis/launch_mass_budget.py` | `results_launch_mass.txt` |
| 12.2.1 Launch and drop orbit | launch options | Delta-v 350 m/s covers a 500 km sun-synchronous drop with the plane change; 290 m/s covers about 575 km and above | `analysis/launch_options.py`; `docs/launch_options_study.md` | `results_launch_options.txt` |
| 12.2 Disposal | disposal lifetime | Decay from the 300 km perigee, 80 to 370 days (solar flux 70 to 200, 1.8 m2) | `07_Disposal_lifetime/disposal_flux{70,150,200}_area1p8`, `disposal_flux150_area1p0` | `results_disposal.txt` |
| 5.3.3 Limits | robustness | Satellite count, allowance, phasing, altitude and access-angle variants | `04_Robustness_checks` | `results_satellite_count.txt`, `results_robustness.txt`, `results_allowance.txt`, `results_access_angle.txt` |

## Reproducibility check
On 9 December 2026 the analysis scripts `power_thermal_budget.py`, `launch_mass_budget.py`, `isl_link_budget.py`, `isl_full_link_budget.py` and `isl_range_sweep.py` were rerun and gave byte-identical result files. The generators regenerate all variant scripts byte for byte. The baseline scores mean 0.53 h and worst 3.23 h for phasing `o0`, and the command gaps of the baseline set are 0.40 h and 1.49 h, as in the SDD.

## Open items for the repo
- `trail.py`, `run_all.py` and `v2_screen*.py` are an approximate model, not GMAT; they are not cited as evidence in the SDD.
- Not yet run: loss of one satellite, other epochs.
- Disposal decay is sampled every 10 days, so each lifetime is good to about 10 days.
