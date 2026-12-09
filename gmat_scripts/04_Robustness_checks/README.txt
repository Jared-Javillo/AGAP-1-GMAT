15 generated variants of the ring/partners (made by tools\gmat_variants\make_variants.py): ALT600/800, PH20/40 (ring shift), L1030/L1330/L2230 (partner local time), E30/E35/E40 (access angle), N4/N5 (ring of 4 or 5 satellites).
var_latency.pl takes optional satellite letters as its last argument, e.g. ACE = the three satellites 120 degrees apart from the six-satellite run.
Score with var_latency.pl. Run them with tools\gmat_variants\run_variants.ps1, at most three at a time.
AGAP1_VAR_GS_RING.script (made by tools\gmat_variants\make_gs_variant.py) adds six candidate ground stations to the ring's contact reports; gs_latency.pl scores any chosen set of stations (see independent_check\gmat_results_ground_stations.txt).
