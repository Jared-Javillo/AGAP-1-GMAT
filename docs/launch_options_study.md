# Launch options study (SDD 11.2.4 and 12.3)

9 December 2026. Question: can any rideshare drop the three satellites (up to 120 kg each, about 360 kg) nearer to 750 km, and does a different launch plan improve the design?
Rule agreed for adopting a change: lower delta-v and propellant, no loss of the dawn-dusk plane (LTAN window about 17:15 to 18:50, or the mirror 05:20 to 06:40), and no worse schedule or cost.
A value marked **not found** was not in the pages that could be read. Sources are listed at the end.

## 1. What fixes the drop altitude
A sun-synchronous rideshare drops satellites at the sun-synchronous inclination of the drop altitude (97.40 degrees at 500 km, 98.39 degrees at 750 km). Reaching the 750 km orbit therefore needs an altitude raise and a plane change. `analysis/launch_options.py` computes both as one combined two-burn transfer:

| Drop altitude | SSO inclination | Raise | Plane change | Sum of separate burns | Combined | Budget with phasing, disposal, 10% margin | Propellant, nominal | Propellant, 120 kg tank |
|---|---|---|---|---|---|---|---|---|
| 500 km | 97.40 deg | 135 m/s | 130 m/s | 264 m/s | 188 m/s | 348 m/s | 11.1 kg | 17.9 kg |
| 525 km | 97.50 deg | 121 m/s | 117 m/s | 238 m/s | 169 m/s | 328 m/s | 10.4 kg | 16.9 kg |
| 550 km | 97.59 deg | 107 m/s | 105 m/s | 212 m/s | 150 m/s | 307 m/s | 9.7 kg | 15.9 kg |
| 575 km | 97.69 deg | 94 m/s | 92 m/s | 185 m/s | 132 m/s | 287 m/s | 9.0 kg | 14.9 kg |
| 600 km | 97.79 deg | 80 m/s | 79 m/s | 159 m/s | 113 m/s | 266 m/s | 8.3 kg | 13.9 kg |
| 650 km | 97.99 deg | 53 m/s | 53 m/s | 106 m/s | 75 m/s | 225 m/s | 6.9 kg | 11.9 kg |
| 700 km | 98.19 deg | 26 m/s | 27 m/s | 53 m/s | 38 m/s | 183 m/s | 5.6 kg | 9.8 kg |
| 750 km | 98.39 deg | 0 | 0 | 0 | 0 | 142 m/s | 4.3 kg | 7.6 kg |

The SDD budget (290 m/s, 9.1 kg nominal, 15.1 kg for the 120 kg tank) counts the 135 m/s raise from 500 km and **no plane change**. With the plane change it covers a drop at about **575 km or higher**. A drop at 500 km needs about 348 m/s.
Disposal (123 m/s) and phasing (6 m/s) are taken unchanged from the SDD. The RAAN difference between the drop plane and the operating plane is ignored.

## 2. Options
| Option | Orbit | Evidence | Fit |
|---|---|---|---|
| SpaceX Twilight (dawn-dusk rideshare) | Dawn-dusk SSO, equator crossing about 6 am and 6 pm [2][3] | First flight 11 January 2026, 40 payloads, ten 300 kg Kepler satellites among them [1][3]. Altitude, inclination and local time **not found**; one report gives about 500 to 600 km [4]. No second Twilight announced in the pages read | The only rideshare found that matches the plane; altitude unconfirmed |
| SpaceX Transporter (SSO) | SSO from Vandenberg, typically 500 to 600 km [4] (one vendor blog: about 525 km) | Price $350,000 for 50 kg and $7,000 per kg beyond [4]; local time **not found**, so the plane may not fit | Plane unconfirmed; a daytime local time would not work |
| SpaceX Bandwagon | Mid-inclination LEO [4] | Not a sun-synchronous offer | Not applicable |
| Orbital transfer vehicle on a rideshare (D-Orbit ION, Momentus Vigoride, Firefly SUV, UARX OSSIE) | Custom altitude after release [4] | ION flew on Transporter-15; no capacity, price or 750 km delivery found; OSSIE scales to 400 kg [4] | Could reach 700 to 750 km; cost and capacity **not found** |
| ISRO PSLV rideshare | Reported 500 to 600 km (vendor blog, competitor) | NSIL pages gave no altitude, local time, mass or price [5] | **not found** |
| Vega-C SSMS | VV24 placed Sentinel-2C in a 775 km SSO [6] | One past mission, not a rideshare offer; no price or local time | **not found** |
| Firefly Alpha (dedicated) | 630 kg to SSO at 500 km [7] | No 750 km capacity or price published; payload guide not readable | 750 km capacity **not found** |
| Falcon 9 (dedicated) | Any | Catalog price about $69.85 million [4] | Too costly for a university mission |
| Rocket Lab Electron (dedicated) | Any | Page blocked; earlier source gives about $7.5 to 8.4 million, 750 km capacity **not found** | **not found** |

## 3. Availability
- A July 2026 article reports that SpaceX stopped taking new commercial bookings for Transporter SSO and mid-inclination Bandwagon beyond late 2028. It cites unnamed operators and analysts, not SpaceX [8].
- Exolaunch reports multi-year SpaceX contracts through 2028 and beyond; a booking made 12 to 15 months ahead can reliably secure a slot [4].
- The GMAT epoch (January 2028) sits inside the 2026 to 2028 window, so a slot has to be secured now or the epoch moves.

## 4. Reading
- No option found drops nearer to 750 km than the 500 to 600 km range. Only an OTV, an own-propulsion raise, or a dedicated launch reaches it, and none has a price or capacity in the sources.
- Under the adoption rule there is no change to adopt on evidence: no alternative is shown to lower delta-v at no loss of plane, schedule or cost.
- The study does show the SDD budget is optimistic at the low end: it omits the plane change. 290 m/s holds only for a drop at about 575 km or higher.

## 5. Needed to close
- The SpaceX Rideshare Payload User's Guide: Transporter and Twilight altitude, inclination and local time, loads, dispenser envelope, hazardous-propellant rules. The guide URL tried returned 404, so the current link has to come from SpaceX's page in a browser.
- A Twilight schedule and price (Exolaunch).
- OTV quotes (D-Orbit, Impulse, Firefly) for a 360 kg group to 750 km.
- PSLV and Vega-C user manuals.

## Sources
1. Spaceflight Now, "SpaceX deploys NASA's Pandora, other smallsats amid 1st Twilight rideshare mission," 10 January 2026: https://spaceflightnow.com/2026/01/10/live-coverage-spacex-to-launch-1st-twilight-rideshare-mission
2. Exolaunch, Twilight mission page: https://exolaunch.com/mission_42
3. Payload, "Exolaunch to deploy 22 sats on SpaceX Twilight mission": https://payloadspace.com/exolaunch-to-deploy-22-sats-on-spacex-twilight-mission/ ; SatNews, 12 January 2026: https://satnews.com/2026/01/12/spacex-twilight-mission-deploys-22-exolaunch-payloads-including-kepler-and-hawkeye-360-assets/
4. New Space Economy, "SpaceX rideshare pricing as of February 2026" and "Satellite ridesharing market analysis 2026": https://newspaceeconomy.ca/2026/02/27/spacex-rideshare-pricing-as-of-february-2026-what-it-costs-whats-included-and-how-buyers-budget-a-mission/ ; https://newspaceeconomy.ca/2026/02/27/satellite-ridesharing-market-analysis-2026/
5. NewSpace India Limited: https://www.nsilindia.co.in/
6. Arianespace, "Any mission to any orbit" (VV24, Sentinel-2C): https://www.arianespace.com/any-mission-to-any-orbit/
7. Firefly Aerospace, Alpha: https://fireflyspace.com/alpha/
8. SatNews, "SpaceX limits future commercial rideshare bookings past 2028": https://satnews.com/2026/07/20/spacex-limits-future-commercial-rideshare-bookings-past-2028-amid-severe-manifest-saturation/

## 6. SpaceX Rideshare Payload User's Guide, Version 11 (August 2026)
The guide was found at https://storage.googleapis.com/rideshare-static/Rideshare_Payload_Users_Guide.pdf and read in full. The facts used are in `docs/spacex_guide_facts.md`. It settles the loads, the minimum frequency (40 Hz), the interfaces, the qualification approach (protoflight, each flight unit), the pressure vessel rules and the rule that propulsive maneuvers wait 7 days after separation.
It does not give a standard drop altitude, a local time or a price: the drop-off altitude is chosen from the mission's list of available orbits about five months before launch, and the price is on spacex.com/rideshare. Those three items still have to come from SpaceX or an integrator such as Exolaunch.
Consequence for the delta-v: nothing in the guide changes the 350 m/s budget; the 7-day wait before any burn leaves about 23 of the 30 days of phasing.
