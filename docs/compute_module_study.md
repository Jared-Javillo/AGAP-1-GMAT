# Compute module study (SDD 7.2.2)

Literature study, 9 December 2026. No script: the evidence is vendor datasheets and published tests. A value marked **not found** was not in the sources searched, and is not guessed.
The baseline is the NVIDIA Jetson Orin NX 16GB. The module must run inference on one 0.7 to 1.3 GB scene inside the 10-minute allowance (CDH-02), stay within 25 W (PER-PL-02) and tolerate single event upsets and a 1-year dose at 750 km (PER-PL-03, dose TBD).
Source numbers follow the reference list of the SDD ([31] to [39]).

## Candidates

| Module | Compute | Power | Radiation evidence | Flight heritage | Fit |
|---|---|---|---|---|---|
| **Jetson Orin NX 16GB** (baseline) | 100 sparse, 50 dense INT8 TOPS [31] | 10, 15 and 25 W modes [31] | Proton SEE study of the NX module exists, numbers not found [34]; the AGX Orin module is limited to 19 krad(Si) [33] | Reported on an Aethero cubesat, August 2024 and March 2026 [35] (press reports, no flight data found) | Selected |
| Jetson Orin Nano 8GB | 40 INT8 TOPS (67 in the later Super mode) [32] | 7 to 15 W (up to 25 W Super) [32] | Same family; no numbers found | none found | Fallback: lower power, about 2.5 times slower by TOPS ratio |
| Jetson AGX Orin | 275 INT8 TOPS [32] | 15 to 60 W [32] | 19 krad(Si) module limit, proton SEE tested [33] | none found | Exceeds 25 W at full performance |
| Jetson Xavier NX | 21 INT8 TOPS [32] | 10 to 20 W [32] | not found | none found | About 4.8 times slower than the Orin NX by TOPS ratio |
| Intel Movidius Myriad X (Ubotica CogniSAT-XE2) | not found | about 1.5 W (design figure) [36] | NASA GSFC TID and proton tests of Myriad X [37]; a Myriad 2 board reports 49 krad TID and no latch-up [38] | Myriad 2 flew on Phi-Sat-1; Myriad X on the ISS (benchmark) [36] | Very low power, far less compute; small models only |
| Unibap SpaceCloud iX10-101 | AMD CPU and GPU, FPGA, Myriad X [39] | 20 to 40 W [39] | Software SEU mitigation, TRL 8 claimed [39] | iX5 flew (D-Orbit ION, 2021; HyTI); iX10 flight unconfirmed [39] | 0.8 to 1.4 kg and up to 40 W; a whole space computer, not a module |

Considered and left out: the Google Coral Edge TPU and the AMD Versal AI Edge XQRVE2302. The sources searched gave neither a compute figure nor a power figure for them, so they cannot be compared. (The Versal part is Class B space qualified and radiation tolerant, and the Coral has an 8 MB on-die memory limit; both are worth a datasheet check.)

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
- The AGX Orin exceeds the power limit. The Myriad X and the Xavier NX are too slow for the larger models.
- The iX10 is a complete space computer, not a module, and exceeds 25 W and 0.8 kg.

## Not found
- Orin NX mass, and any Orin NX total ionizing dose limit (the 19 krad(Si) is for the AGX Orin module).
- Compute for the Myriad X in these sources.
- Price for every candidate.
- Flight outcome data for the Aethero missions.
- Radiation-hardened general processors (RAD750 and RAD5545 class) were not searched; they have no AI accelerator at this throughput.

## Sources
31. NVIDIA, "Jetson Orin NX Module Series Datasheet" (DS-10712-001): https://openzeka.com/wp-content/uploads/2022/03/Jetson-Orin-NX-Module-Series-Datasheet.pdf
32. NVIDIA, Jetson Orin family pages (Orin Nano, AGX Orin) and Xavier NX: https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/ ; https://nvidianews.nvidia.com/news/nvidia-jetson-orin-nano-sets-new-standard-for-entry-level-edge-ai-and-robotics-with-80x-performance-leap ; https://www.nvidia.com/en-eu/autonomous-machines/
33. Slater et al., "Single Event Effects and Total Ionizing Dose Radiation Testing of NVIDIA Jetson Orin AGX System on Module," REDW 2023: https://www.aminer.cn/pub/651f325b3fda6d7f06754b1b/single-event-effects-and-total-ionizing-dose-radiation-testing-of-nvidia-jetson
34. UPC and Barcelona Supercomputing Center, proton SEE study of the Jetson Orin NX system on module, IOLTS 2024: https://hdsdev.hebis.de/main/ubffm/EdsRecord/edsbas%252Cedsbas.F15F035
35. Futurum, "NVIDIA Jetson in Lunar Orbit Signals Commercial GPUs Are Ready for Spaceflight": https://futurumgroup.com/insights/nvidia-jetson-in-lunar-orbit-signals-commercial-gpus-are-ready-for-spaceflight/
36. Intel, Phi-Sat-1: https://www.intel.com/content/www/us/en/newsroom/news/first-satellite-ai.html ; JPL benchmarking of Myriad X on the ISS: https://ai.jpl.nasa.gov/public/documents/presentations/FSW2022-Benchmarking-DL-Buckley.pdf
37. NASA GSFC, Coral and Myriad X radiation tests, NEPP ETW 2022: https://nepp.nasa.gov/workshops/etw2022/talks/15-JUN-WED/0930-Casey-220220009215.pdf
38. ESA, CogniSAT-XE1 (Myriad 2): https://www.esa.int/ESA_Multimedia/Images/2023/06/CogniSAT-XE1
39. Unibap iX10-101 and SpaceCloud: https://satsearch.co/products/unibap-ix10-101-computer ; https://zenodo.org/records/5522872
