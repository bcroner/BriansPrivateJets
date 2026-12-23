# BPJ-2H: large-cabin, round-the-world hybrid

![BPJ-2H](img/bpj2h_hero.png)

> **Everything about range here rests on one assumption: the DMVE is 10 times ("10x") as efficient as a perfect conventional engine.** In cruise that means 577 kW of electricity in and 5,770 kW of thrust power out. The other 5,190 kW would have to come from a source that has not been identified or measured. Known physics does not allow it from the generators alone. No DMVE has been built. Do not quote the range without this assumption.

| | BPJ-2H |
|---|---|
| Passengers / crew | 12 on the long mission, 16 seats / 6 |
| Range, **assuming 10x** | 39,300 nm |
| Once around the Earth (21,639 nm), **assuming 10x** | about 44 hours, 13,200 lb of the 26,300 lb of fuel |
| Range on jets alone, no reserves | 4,480 nm |
| Cruise | Mach 0.85, 488 kt, 41,000 ft |
| Maximum takeoff weight | 80,000 lb |
| Operating empty weight | 51,270 lb, including 5% growth margin |
| Jets | 2 × 10,000 lbf class |
| DMVEs | 2 × 3,000 lbf, assumed |
| Generators | 1,300 kW total |
| Takeoff field, all engines / no DMVEs | 4,380 / 6,170 ft |
| Overall length / span over winglets | 114 ft 10 in / 101 ft 0 in |
| Fuselage diameter | 8 ft 10 in |

![Three-view](img/bpj2h_three_view.png)

The fuselage has the length and width typical of a large-cabin business jet. The wing is ordinary for the class (aspect ratio 8). The shape is original, not a copy of any manufacturer's.

## Why carry twice the fuel the trip needs?

The extra fuel protects against the assumption being wrong.

![Range](img/bpj2h_range.png)

- **Weaker DMVEs:** the trip still works down to 5.5x.
- **DMVE failure in flight:** the jets restart and the airplane diverts. The jets-only distance available, without reserves:

| Distance flown | Jets-only range left |
|---|---|
| 0 | 4,480 nm |
| 5,000 nm | 3,870 nm |
| 10,000 nm | 3,400 nm |
| 15,000 nm | 2,930 nm |
| 20,000 nm | 2,450 nm |

Keep the route within these distances of a suitable airport, less reserves and wind. If the DMVE turns out to be a normal engine, at or below 100%, this airplane is at best a 4,000 nm-class jet.

## Engine roles

| At 41,000 ft | Climb rate, ft/min |
|---|---|
| All four | +2,910 |
| Jets only | −850 (must descend) |
| DMVEs only | +670 |

| Takeoff at 80,000 lb | Climb gradient (2.4% is the design minimum) |
|---|---|
| All four | 21.1% |
| One jet failed | 10.1% |
| Both DMVEs failed | 13.6% |
| One jet and both DMVEs failed | 2.6% |

One DMVE alone cannot hold 41,000 ft early in the trip. Losing one means restarting a jet or descending.

## Model check at this size

The code was run on the Gulfstream G700 using published figures, with estimates for unpublished inputs.

| | Model | Published | Error |
|---|---|---|---|
| Empty weight, lb | 54,894 | 56,765 | −3% |
| Range, nm | 7,225 | 7,750 | −7% |
| Takeoff, ft | 5,641 | 5,995 | −6% |
| Landing, ft | 3,923 | 3,150 | +25% |
| Top cruise speed, kt | 545 | 516 | +6% |

Drag and fuel burn were adjusted after a first run that was 16% short on range, so this is calibration, not proof. It checks the airframe and jets only. It says nothing about the DMVE.

Published data: [Gulfstream](https://www.gulfstream.com/en/aircraft/gulfstream-g700), [Jetcraft](https://jetcraft.com/?p=101898), [GlobalAir](https://www.globalair.com/aircraft-specifications/gulfstream-aerospace/gulfstream-g700-specifications/1669).

## Open items

- **Certification moves to 14 CFR Part 25,** the airliner rules, because it is over 19,000 lb.
- Crew: 4 pilots in shifts and 2 attendants. 2,600 lb is allowed for food, water and supplies. Rest areas are not laid out.
- Nose-gear load at the aft limit is 4.5%, slightly low. The main gear or wing needs a small shift.
- Pod ground clearance, flutter, deep stall and engine restart after 40 cold hours at altitude are not analyzed.
- Limit load factor 3.0 g (gust). Cabin pressure difference 10.1 psi for a 5,000 ft cabin at 45,000 ft.

**First step: measure a DMVE.** See the bench test in [HYBRID.md](HYBRID.md). Set `mission_eta` in `design/bpj2h.json` to the measured value and rerun `python3 -m bpj.hybrid design/bpj2h.json`.
