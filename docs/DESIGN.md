# BPJ-1 design report, revision 0.1

All figures come from `design/bpj1_results.json`. Method: component weight regressions (Raymer), drag build-up, step-by-step climb and cruise, and a generic engine model.

## Main choices

- **Under 19,000 lb with 8 passengers.** This keeps the airplane in the FAA normal category, 14 CFR Part 23, Level 3, high speed. Part 25 would cost far more to certify. Margin at 18,200 lb: 800 lb.
- **340 ft² wing, aspect ratio 9, 17° sweep.** At 310 ft² the wing could not hold the fuel for 2,000 nm. At 355 ft² takeoff weight rose by 200 lb.
- **3,600 lbf engines.** Going to 3,800 lbf cut takeoff distance by about 150 ft but did little for range. No engine has been selected.
- **Rear engines and T-tail.** Clean wing, quiet cabin, and the inlets stay clear of debris. The costs are centre-of-gravity travel and deep-stall risk; see below.

## How accurate is this?

The same code was run on two production jets using published sizes and weights, with our estimates for unpublished inputs.

| | CJ4 model | CJ4 published | Error | Phenom 300 model | Phenom 300 published | Error |
|---|---|---|---|---|---|---|
| Empty weight, lb | 10,280 | 10,300 | −0% | 10,544 | 11,583 | −9% |
| Range, 4 passengers, nm | 2,006 | 1,926 | +4% | 1,953 | 1,903 | +3% |
| Takeoff, ft | 3,202 | 3,410 | −6% | 3,826 | 3,138 | +22% |
| Landing, ft | 2,807 | 2,940 | −5% | 3,040 | 2,220 | +37% |
| Climb rate, ft/min | 4,019 | 3,854 | +4% | 3,415 | 4,000 | −15% |
| Top speed, kt | 456 | 451 | +1% | 462 | 453 | +2% |

- **These are calibration cases, not independent proof.** The first version overpredicted range by about 50% on both. Drag, fuel burn, thrust at altitude, and reserves were then raised until both ranges agreed. The resulting values are fitted, not measured.
- The Phenom's empty weight is underpredicted by 9%, so BPJ-1 carries an 8% weight margin.
- Field length for the Phenom is overpredicted, probably because its flaps are better than assumed. Its published landing figure may also be for a lighter weight.

Published data: [CJ4 (Textron)](https://cessna.txtav.com/cj4-gen3), [CJ4 pilot report (AIN)](https://oldain.ainonline.com/aviation-news/business-aviation/2020-01-10/pilot-report-cessna-citation-cj4), [CJ4 field lengths (Aviation Week)](https://aviationweek.com/business-aviation/aircraft-overview/aircraft-overview-cessna-citation-cj4), [Phenom 300 (Jetcraft)](https://jetcraft.com/?p=23385), [Part 23 limits](https://www.law.cornell.edu/cfr/text/14/23.2005).

## Weights

| Item | lb |
|---|---|
| Structure (wing, tails, fuselage, landing gear, nacelles) | 5,075 |
| Engines, installed | 1,478 |
| Systems, avionics, furnishings | 3,581 |
| Growth margin, 8% | 811 |
| Crew and operating items | 510 |
| **Operating empty weight** | **11,455** |
| 4 passengers | 800 |
| Fuel | 5,945 |
| **Maximum takeoff weight** | **18,200** |

![Payload-range](img/payload_range.png)

## Stability and control

![Loading cases](img/cg.png)

- Centre of gravity travels from 22% to 35% of mean chord. The neutral point is at 45%, so the smallest static margin is 10%.
- Landing at the forward limit needs a tailplane lift coefficient of −0.52. Holding one failed engine needs 0.43 from the fin. Both are within normal capability.
- **Open risk: deep stall.** At high angle of attack the wing wake can blanket a T-tail. This needs wind-tunnel data and probably a stick pusher.

## Loads, first pass

| | |
|---|---|
| Limit load factor | 3.85 g (gust governs; maneuver is 2.95 g) |
| Ultimate load factor | 5.77 g |
| Ultimate bending moment at the wing root | 311,000 ft·lb per side |
| Material needed in each wing cover at the root | about 5.1 in² of high-strength aluminum |
| Cabin pressure difference at 45,000 ft | 9.0 psi (7,500 ft cabin) |
| Skin stress at 0.050 in thickness | 6.2 ksi, before cutouts and joints |

These set starting sizes only. Buckling, fatigue, damage tolerance, flutter, landing loads, bird strike, and crash loads have not been analyzed.
The wing weight regression uses the maneuver load factor. The higher gust factor applies at light weight; at maximum takeoff weight the two are close.
