# Facts taken from the SpaceX Rideshare Payload User's Guide (Version 11, August 2026)

Source: https://storage.googleapis.com/rideshare-static/Rideshare_Payload_Users_Guide.pdf (111 pages). Section and table numbers are the guide's. Values were read from the text, and the two mass and load charts were read by eye, so those are marked approximate.
The guide gives no price, no standard drop altitude and no local time of ascending node. Pricing is on spacex.com/rideshare, and the drop-off altitude is chosen from a list of available orbits in the mission's orbit selection step (guide Appendix G, about five months before launch).

| Topic | Value | Guide reference | Used in SDD |
|---|---|---|---|
| Interfaces | 8 in, 15 in or 24 in circular, or a 4-point interface; a non-CubeSat payload is a single deployment | 1.2 | 11.2.4 |
| Mass and centre of gravity | 15 in interface carries up to about 450 kg, with a centre of gravity limit of about 640 mm for payloads under about 150 kg (approximate, read from Figure 3-1) | 3.1 | 11.2.4 |
| Minimum natural frequency | No elastic natural frequency below 40 Hz; quality factor Q between 10 and 50 | 4.1.1 | STR-04, 11.3.2 |
| Load factor applicability | Payloads over 60 kg with a primary bending mode between 40 and 100 Hz | 4.1.2.2 | 11.3.2 |
| Quasi-static test load factors, 61 to 150 kg | Axial 10.0 g; lateral 13.5 g (circular, or 4-point with footprint ratio 0.6 or more) or 15.3 g (ratio under 0.6) | Table 6-4 | STR-04 |
| Sine vibration | 1.4 g axial, 1.5 g lateral, 5 to 100 Hz (advised) | 4.1.3, Table 4-2 | 11.3.4 |
| Acoustic | OASPL 139.3 dB (advised) | 4.1.4 | 11.3.4 |
| Separation | Velocity 0.3 to 1.0 m/s; tip-off no more than 5 deg/s for a microsat; one unique deploy signal per payload | 3.3.2, 3.3.3 | 11.2.4 |
| After separation | Attitude maneuvers and appendage deployment not before 120 s; propulsive maneuvers not before 7 days; no propulsion within 1 km of other payloads | 3.3.4, 5 | 11.2.4, 12.3.3, PROP-06 |
| Qualification approach | Protoflight is preferred: each flight unit is tested fully integrated. Alternative: a non-flown qualification unit plus acceptance tests on each flight unit | 6.5, Table 6-1 | 11.3.4, STR-07 |
| Protoflight levels | Quasi-static 1.25 times the limit load; random vibration at the maximum predicted level plus 3 dB, 1 minute per axis (required); sine, acoustic and shock advised; thermal cycling 20 cycles with at least 4 in vacuum (advised); power inhibit verified during random vibration (required); leak test at the maximum expected operating pressure, 5 minutes (required) | Table 6-1 | 11.3.4, STR-07 |
| Pressure vessels | Design factors on the maximum expected operating pressure: yield 1.5, ultimate 2.0; proof 1.5 times, burst 2.0 times (non-US-DOT vessels); a vessel is anything over 20,000 J or 100 psi | 5.5, Table 5-6 | PROP-06 |
| Disposal | Payloads are expected to follow the FCC rule: disposal no later than 5 years after the end of the mission | 1.2 | 12.2.3 |
| Schedule | Mission integration inputs due about 8 months before launch; range safety submissions 6 and 4 months before | Figure 1-2 | 12.2.1 |

Worked check of the load factors against the guide's own examples: a 140 kg payload on a 4-point interface with ratio 0.5 protoflight tests to 12.5 g axial and 19.1 g lateral (10.0 and 15.3 times 1.25); a 180 kg payload tests to 10.0 g and 15.6 g.
