# Independent check, approximate (not GMAT)

Python model (J2 secular rates, no drag, no station-keeping, simplified frames) built 2026-10-16 to test the SSO trailing-companion alternative against the six-satellite ring. It reproduces the study's ring baseline closely (see decision_ledger_2026-10-16.md), after choosing the encounter rule that matched. Season sensitivity is untested (LTAN pinned to 17:16 against the mean Sun). Treat results as indicative; confirm in GMAT.

Files: trail.py (model), run_all.py (scenarios, sensitivity, validation), results.txt (full output).
Run: py run_all.py
