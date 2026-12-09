# Compute module study (SDD 7.2.2)

Literature study, 9 December 2026. No script: the evidence is vendor datasheets and published tests. A value marked **not found** was not in the sources searched, and is not guessed.
The baseline is the NVIDIA Jetson Orin NX 16GB. The module must run inference on one 0.7 to 1.3 GB scene inside the 10-minute allowance (CDH-02), stay within 25 W (PER-PL-02) and tolerate single event upsets and a 1-year dose at 750 km (PER-PL-03, dose TBD).

## Candidates

| Module | Compute | Power | Radiation evidence | Flight heritage | Fit |
|---|---|---|---|---|---|
| **Jetson Orin NX 16GB** (baseline) | 100 sparse, 50 dense INT8 TOPS [1] | 10, 15 and 25 W modes [1] | Proton SEE study of the NX module exists, numbers not found [4]; the AGX Orin module is limited to 19 krad(Si) [3] | Reported on an Aethero cubesat, Transporter-11, August 2024; Aethero 4U Phobos, Transporter-16, March 2026 [6] (press reports, no flight data found) | Meets compute and power; radiation partly known; heritage reported |
| Jetson Orin Nano 8GB | 40 INT8 TOPS (67 in the later Super mode) [2] | 7 to 15 W (up to 25 W Super) [2] | Same Orin family; no NX or Nano numbers found | none found | Lower power, about 2.5 times slower than the NX by TOPS ratio |
| Jetson AGX Orin | 275 INT8 TOPS [2] | 15 to 60 W [2] | 19 krad(Si) module limit, proton SEE tested [3] | none found | Exceeds 25 W at full performance |
| Jetson Xavier NX | 21 INT8 TOPS [2] | 10 to 20 W [2] | Radiation study listed with the Orin NX, numbers not found [4] | none found | About 4.8 times slower than the NX by TOPS ratio |
| Intel Movidius Myriad X (Ubotica CogniSAT-XE2) | TOPS **not found** | about 1.5 W (design figure) [7] | NASA GSFC TID and proton tests of Myriad X [8]; a Myriad 2 board reports 49 krad TID and no latch-up [9] | Myriad 2 flew on Phi-Sat-1 [7]; Myriad X on ISS (benchmark) and planned on CogniSAT-6 [7] | Very low power, far less compute; small models only |
| Google Coral Edge TPU | **not found** in the results; 8 MB on-die SRAM limits model size [10] | **not found** | GSFC TID and proton tests; ESA CAIRS21 study [8, 10] | none found | Small models only |
| AMD Versal AI Edge XQRVE2302 (space grade) | **not found**; the commercial Gen 2 family is up to 184 TOPS [11] | **not found** | Class B space qualified, radiation tolerant, latch-up immune [11] | Smallsat operator selection reported [11] | Strongest radiation position; compute and power need the datasheet |
| Unibap SpaceCloud iX10-101 | AMD CPU and GPU, FPGA, Myriad X [12] | 20 to 40 W [12] | Software SEU mitigation, TRL 8 claimed [12] | iX5 flew (D-Orbit ION, 2021; HyTI); iX10 flight unconfirmed [12] | 0.8 to 1.4 kg and up to 40 W; a space computer, not a module |

## Scaled model times (indicative)
The SDD estimates the time per 1.3 GB scene on the Orin NX at 8.6 s (YOLOv8s), 78 s (YOLOv8x), 84 s (ViT-B/16) and 296 s (ViT-L/16). Scaling by the INT8 TOPS ratio (sparse, crude) gives:

| Model | Orin NX | Orin Nano (40 TOPS) | Xavier NX (21 TOPS) |
|---|---|---|---|
| YOLOv8s | 8.6 s | about 22 s | about 41 s |
| YOLOv8x | 78 s | about 195 s | about 375 s (6.3 min) |
| ViT-B/16 | 84 s | about 210 s | about 400 s (6.7 min) |
| ViT-L/16 | 296 s | about 740 s (12 min, fails) | about 1400 s (fails) |

The ratio ignores memory bandwidth and FP16 versus INT8, so a benchmark replaces it.

## Reading
- The Orin NX is the only candidate that meets both the compute and the 25 W limit with room, has radiation evidence for its family, and has reported flight heritage.
- The Orin Nano is a lower-power, lower-cost fallback that still runs the small and medium detectors.
- The Versal XQRVE2302 is the radiation-qualified alternative. It needs its datasheet for TOPS and power before it can be ranked on compute.
- The AGX Orin exceeds the power limit. The Myriad X, Coral and Xavier NX are too slow for the larger models.
- The iX10 is a complete space computer, not a module, and exceeds 25 W and 0.8 kg.

## Not found
- Orin NX mass, and any Orin NX total ionizing dose limit (the 19 krad(Si) is for the AGX Orin module).
- TOPS and power for the Myriad X, the Coral and the Versal XQRVE2302 in these sources.
- Hailo-8 radiation data.
- Any flight outcome data for the Aethero missions.
- Price for every candidate.
- Radiation-hardened general processors (RAD750 and RAD5545 class) were not searched; they have no AI accelerator at this throughput.

## Sources
1. NVIDIA, "Jetson Orin NX Module Series Datasheet" (DS-10712-001), via https://openzeka.com/wp-content/uploads/2022/03/Jetson-Orin-NX-Module-Series-Datasheet.pdf and https://connecttech.com/pdf/jetson_orin_nx_datasheet.pdf
2. NVIDIA, Jetson Orin and Jetson modules pages: https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/ ; Orin Nano announcement https://nvidianews.nvidia.com/news/nvidia-jetson-orin-nano-sets-new-standard-for-entry-level-edge-ai-and-robotics-with-80x-performance-leap ; Xavier NX page https://www.nvidia.com/en-eu/autonomous-machines/
3. Slater et al., "Single Event Effects and Total Ionizing Dose Radiation Testing of NVIDIA Jetson Orin AGX System on Module," REDW 2023: https://www.aminer.cn/pub/651f325b3fda6d7f06754b1b/single-event-effects-and-total-ionizing-dose-radiation-testing-of-nvidia-jetson
4. UPC and Barcelona Supercomputing Center, proton SEE study of the Jetson Orin NX system on module (IOLTS 2024): https://hdsdev.hebis.de/main/ubffm/EdsRecord/edsbas%252Cedsbas.F15F035
5. NASA NEPP, 2023 SEE and TID compendium: https://ntrs.nasa.gov/api/citations/20230009904/downloads/2023-Compendium-Paper-NSREC-v7.pdf
6. Futurum, "NVIDIA Jetson in Lunar Orbit Signals Commercial GPUs Are Ready for Spaceflight": https://futurumgroup.com/insights/nvidia-jetson-in-lunar-orbit-signals-commercial-gpus-are-ready-for-spaceflight/ ; NVIDIA space computing: https://www.nvidia.com/en-us/edge-computing/space-computing/
7. Intel, Phi-Sat-1: https://www.intel.com/content/www/us/en/newsroom/news/first-satellite-ai.html ; JPL benchmarking: https://ai.jpl.nasa.gov/public/documents/presentations/FSW2022-Benchmarking-DL-Buckley.pdf
8. NASA GSFC, Coral and Myriad X radiation tests, NEPP ETW 2022: https://nepp.nasa.gov/workshops/etw2022/talks/15-JUN-WED/0930-Casey-220220009215.pdf
9. ESA, CogniSAT-XE1 and Myriad 2: https://www.esa.int/ESA_Multimedia/Images/2023/06/CogniSAT-XE1
10. ESA CAIRS21 study of the Edge TPU: https://nebula.esa.int/sites/default/files/neb_tec_study/1473/C4000135491ExS.pdf ; arXiv 2607.28470
11. AMD, space-grade Versal: https://www.amd.com/en/blogs/2025/available-for-order-flight-qualified-amd-versal-a.html ; https://www.amd.com/en/products/adaptive-socs-and-fpgas/versal/space-grade.html
12. Unibap iX10-101 and SpaceCloud listings: https://satsearch.co/products/unibap-ix10-101-computer ; https://zenodo.org/records/5522872 ; https://blog.satsearch.co/2024-02-19-supplier-snapshot-unibap-in-2024
