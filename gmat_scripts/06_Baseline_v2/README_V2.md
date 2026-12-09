> Script names changed on 9 December 2026 (for example `AGAP1_V2_S1E61_o0` is now `baseline_phase00`). See `docs/NAMES.md`; the text below uses the old names.

# Baseline v2: what it is and what GMAT shows

Built 17 Oct 2026. **Status: proposed, not yet adopted in the Google Docs.** All numbers below are from GMAT R2026a runs (10 days, observations in the first 7), single phasing, 10 minute transfer-and-processing allowance unless stated.

## The configuration (option B, recommended)

| Part | v1 baseline | **v2 option B** |
|---|---|---|
| EO satellites | 3, 500 km SSO, designed orbit | **6, same orbit, as three close pairs** (12 deg apart, about 1,440 km); ICEYE-class payload (Scan 100 x 100 km, Strip 30 x 50 km, detected GRD Level 1, onboard image formation) |
| Access angle for a pass | 45 deg | **55 deg** (steeper, as real wide-area SAR modes) |
| AI satellites | 6, ring, 750 km, 60 deg apart | **3, at 500 km in the EO plane, one between each EO pair** (6 deg from each) |
| Ground stations | 3 Philippine + Svalbard | **3 Philippine + Svalbard + Troll (Antarctica)**; Dongara (W. Australia) optional |

## Results (GMAT)

| Configuration (55 deg, stations PH3 + Svalbard + Troll unless noted) | AI | EO | Obs/week | Mean delivery | Worst | Within 30 min | Within 6 h |
|---|---|---|---|---|---|---|---|
| **v2 B: 3 AI between 3 EO pairs** | 3 | 6 | **68** | **0.34 h** | **0.46 h** | **100%** | 100% |
| v2 A: 3 AI trailing 3 EO | 3 | 3 | 34 | 0.37 h | 0.46 h | 100% | 100% |
| v1 AI layout: ring of 6 (3 EO) | 6 | 3 | 34 | 1.54 h | 3.48 h | 47.1% | 100% |
| v1 exactly (ring of 6, PH3 + Svalbard) | 6 | 3 | 34 | 2.41 h | 4.43 h | 17.6% | 100% |
| Hub (single AI, 750 km), 6 EO | 1 | 6 | 68 | 15.02 h | 28.64 h | 2.9% | 23.5% |
| Hub, 3 EO | 1 | 3 | 34 | 14.78 h | 28.61 h | 5.9% | 26.5% |
| Revisit option: 6 EO in two planes + 6 AI trailing | 6 | 6 | 68 | 0.37 h | 0.46 h | 100% | 100% |

How often the sea is imaged (GMAT observation files, 55 deg): 3 EO one plane, 4.9 observations a day, longest gap **12.2 h**. 6 EO pairs, 9.7 a day, longest gap **12.2 h** (pairs repeat the same tracks, so no new visit times). 6 EO in two planes, 9.7 a day, longest gap **7.1 h**.

## How fragile is it?

**Processing allowance (option B):**

| Allowance | PH3+SVAL | +TROLL | +DONGARA | +TROLL+DONGARA |
|---|---|---|---|---|
| 5 min | 2.28 h | 0.34 h | 0.20 h | 0.20 h |
| 10 min | 2.28 h | 0.34 h | 0.23 h | 0.23 h |
| 15 min | 2.28 h | 0.35 h | **1.98 h** | 0.33 h |
| 20 min | 2.31 h | 0.38 h | 2.31 h | 0.38 h |
| 30 min | 3.08 h | 1.55 h (worst 1.96) | 2.89 h | 1.36 h |
| 40 min | 3.08 h | 1.90 h (worst 2.01) | 2.89 h | 1.71 h |

- **Troll is robust, Dongara is not.** Dongara only helps if processing finishes within about 12 minutes, because that is when the satellite is over Western Australia. Troll keeps delivery under 2 h at any allowance up to 40 min.
- Every case stays within 6 h (worst 4.45 h without Troll).
- The processing allowance has never been benchmarked (MAS 10.2).

**Formation (AI between EO pairs), 10 days of real drag, no station-keeping:** AI-to-EO ranges stayed between 577 and 883 km (start 720 km), link usable 100% of the time. They drift about 10 to 16 km a day: the AI moves toward the EO ahead and away from the one behind. At that rate the gap to the EO ahead closes in roughly 50 days, so the AI need drag correction within a month or two. The drift rate depends on assumed ballistic coefficients.

## What this depends on (assumptions, in order of risk)

1. **PhilSA flies 6 SAR satellites in three close pairs with a compatible optical terminal.** PhilSA has no SAR satellite in plan today (the real Philippine access is NovaSAR-1 via DOST-ASTI).
2. **The AI satellites fly in the EO orbit**, launched with or near the EOs and tied to their pairs. They no longer serve any partner in the plane, as the 750 km ring does.
3. **Formation keeping** with differential drag at 500 km.
4. **A Troll ground-station contract** with X-band at 100 Mbps. Cost and availability unchecked.
5. **The 55 deg access angle** and the ICEYE-class modes (partner payload).
6. Designed orbits, one epoch, one phasing. The approximate screening model agreed with GMAT; the finalists were confirmed in GMAT.

## Files

| File | What |
|---|---|
| `AGAP1_V2_A_3EO_trail3.script` | option A |
| `AGAP1_V2_B_6EO_pair3.script` | **option B (recommended)** |
| `AGAP1_V2_C_6EO_hub.script`, `AGAP1_V2_D_3EO_hub.script` | hub comparisons |
| `AGAP1_V2_G_6EO_2planes_trail6.script` | revisit option (6 AI) |
| `v2_latency.pl <out> <tag> <nAI> <nEO> <allowance s> <stations>` | scorer |
| `..\01_Watch_in_GMAT_window\AGAP1_V2_Viz_Philippines_3days.script` | watch option B over the Philippines (3 days, 1200x) |
| `tools\gmat_variants\make_v2_script.py`, `make_v2_viz.py` | generators (change the lists at the bottom to make a new configuration) |
| `independent_check\gmat_results_v2*.txt`, `v2_screen*.txt` | full results and the screening |

Each run takes 1 to 5 minutes; do not stop one partway.

---

# Option S: serve any partner (3 AI, 750 km ring, 5000 km laser link)

Added 17 Oct 2026 after the question "what if we still want to serve any partner?". The AI satellites are **not** tied to any EO: three in a ring at 750 km (120 deg apart), as in v1, but with a **5000 km laser link** (the CubeISL class is 1500 km) and the other v2 changes (ICEYE-class EO payload at 55 deg, six EO satellites, extra ground stations). Confirmed in GMAT (scripts `AGAP1_V2_S1..S3_*.script`; results `independent_check/results_serve_any_55deg.txt`, screening `v2_serve5000_results.txt`).

| Configuration (55 deg, 10 min allowance) | Stations | Obs/week | Mean delivery | Worst | Within 30 min | Within 6 h | Longest imaging gap |
|---|---|---|---|---|---|---|---|
| **S1: 6 EO in two planes (17:16, 10:30) + 3 AI ring** | PH3+SVAL+TROLL | 68 | **0.61 to 0.87 h** | **3.35 h** | 47 to 59% | 100% | **7.1 h** |
| S1 | PH3+SVAL+INUVIK | 68 | 0.99 to 1.19 h | 4.12 h | 28 to 38% | 100% | 7.1 h |
| S1 | PH3+SVAL only | 68 | 1.32 to 1.50 h | 4.48 h | 28 to 38% | 100% | 7.1 h |
| S1 | PH3+TROLL+INUVIK (no Svalbard) | 68 | 1.25 to 1.47 h | 3.81 h | 22 to 31% | 100% | 7.1 h |
| S1 | PH3+INUVIK only | 68 | 2.61 to 2.76 h | 6.64 h | 4 to 10% | **88%** | 7.1 h |
| S3: 6 EO one plane, even + 3 AI ring | PH3+SVAL+TROLL | 68 | 0.75 h | 3.35 h | 75% | 100% | 12.0 h |
| S2: 3 EO + 3 AI ring | PH3+SVAL+TROLL | 34 | 0.62 h | 3.35 h | 82% | 100% | 12.2 h |

(The S1 ranges are over three AI phasings against the EOs: 0, 40 and 80 deg.)

**Same 3 AI with the old 1500 km link:** mean 4.1 to 4.5 h, worst 8.2 to 9.1 h, 66 to 70% within 6 h: fails. The long link is what makes 3 AI work, because the wait for an EO-to-AI link was 74% of the delivery time.

**Stations needed:** Svalbard is the one essential station (PH3 + Inuvik alone fails). A second high-latitude station is optional but cuts the mean by 38 to 54% and the worst case by about 1 h: Troll is best, Inuvik is the year-round alternative (Troll may be reachable only in the Antarctic summer; unchecked). Without Svalbard, Troll plus Inuvik still meets the requirement.

**Compared with option B:** B delivers faster (0.34 h) but ties each AI to an EO pair at 500 km (formation keeping) and keeps the 12.2 h imaging gap. S1 serves any partner, keeps the AI at 750 km (little drag), and, because a 5000 km link also reaches EOs in a second plane, gets the 7.1 h gap with only 3 AI. Its cost is the long-range terminal.

**What S depends on (in order of risk):** a 5000 km, 100 Mbps laser link (about 10.4 dB more than 1500 km; the paper calls its 1500 km budget "tight"; no link budget built yet; it could be carried on the AI receiving side); PhilSA flying 6 SAR satellites in two planes with a compatible optical terminal; a second high-latitude station; the 55 deg access angle.
---

# Access angle 61 deg (adopted 17 Oct 2026)

The baseline uses 61 deg elevation (incidence 29 deg or less, the ICEYE Scan mode). Scripts `AGAP1_V2_S1E61_o{0,40,80}`, `S2E61_o0`, `S3E61_o0`; scored with `v2_latency.pl` (10 min allowance) and the observation files.

| Layout (61 deg, PH3+SVAL+TROLL) | Obs/week | Mean to product | Worst | Within 30 min | Visits/day | Median gap | Longest gap |
|---|---|---|---|---|---|---|---|
| 6 EO two planes + 3 AI (phasings 0/40/80) | 51 | 0.53 to 0.97 h | 3.35 h | 43 to 61% | 3.7 | 6.6 h | 12.0 h |
| 6 EO one plane (even) + 3 AI | 51 | 0.67 h | 3.28 h | 82% | 2.0 | 12.2 h | 12.5 h |
| 3 EO one plane + 3 AI | 25 | 0.43 h | 3.23 h | 92% | 1.7 | 12.2 h | 24.2 h |

Stations at 61 deg (S1, three phasings): Svalbard alone 1.30 to 1.45 h, worst 4.29 h; +Inuvik 0.90 to 1.26 h, worst 4.12 h; PH3+Inuvik 2.68 to 2.85 h, 84 to 88% within 6 h; Troll+Inuvik no Svalbard 1.23 to 1.56 h, worst 3.81 h. All meet 6 h except PH3+Inuvik alone.

The second plane halves the median gap and raises visits per day, but does not shorten the longest gap (12.0 h against 12.5 h). At 55 deg the two-plane longest gap was 7.1 h.
